#!/usr/bin/env python3
"""THE ACCOUNTABILITY SINK: YouTube thumbnails, album cover and mobile test sheet.

Re-runnable:  python3 release/thumbs.py            (everything)
              python3 release/thumbs.py 11 05       (only those folder ids; 00 = long cut, cover)

Sources are single frames grabbed losslessly (PNG) from each film's final/out/final.mp4 into
release/out/thumbsrc/. The scan used to choose them lives in release/out/scan/ (2 fps frames +
contact sheets in release/out/scan/sheets/).

Outputs (release/thumbs/):
  NN-slug.jpg   1280x720, one per film (NN = original folder number)
  00-longcut.jpg  1280x720, the album film
  cover.jpg     3000x3000, album / playlist cover
and release/thumbs-mobile.jpg: every thumbnail at 168x94 and 320x180 on YouTube white and dark.

Design system (so the 14 read as a set):
  * series mark top-left: a coloured square holding the PLAYLIST position (1-13, "ALL" for the
    long cut) + a black tab reading THE ACCOUNTABILITY SINK. The square's colour is the film's
    accent, so the row of thumbnails reads as a spectrum.
  * 0-4 words of Inter Display Black, never repeating the video title (titles: release.json).
  * nothing in the bottom-right 300x130 (YouTube's duration badge).
Rendering is done at 2x (2560x1440) and downsampled for clean type and edges.
"""
import os, subprocess, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.join(ROOT, 'release')
SRC = os.path.join(REL, 'out', 'thumbsrc')
OUT = os.path.join(REL, 'thumbs')
os.makedirs(SRC, exist_ok=True); os.makedirs(OUT, exist_ok=True)

S = 2                      # supersample factor
W, H = 1280 * S, 720 * S
FBLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
FBOLD = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
FSERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'

FOLDERS = {
    '01': '01-oracle-of-omaha', '02': '02-warren-buffett-1', '03': '03-annual-report',
    '04': '04-oracles-moat', '05': '05-unaccountability-machine', '06': '06-buck-stops-nowhere',
    '07': '07-charitable-trust', '08': '08-camel-through-the-needle', '09': '09-golden-calf',
    '10': '10-unaccountability-machine-1', '11': '11-empty-plate', '12': '12-warren-buffett',
    '13': '13-eulogy'}
ORDER = ['03', '01', '02', '08', '07', '04', '09', '05', '10', '06', '11', '12', '13']


def font(path, px):
    return ImageFont.truetype(path, int(px))


# ------------------------------------------------------------------ sources
def frame(nn, t):
    """Lossless frame grab of film nn at scan label t (s), cached. Scan labels come from
    the 2 fps contact sheets; the fps filter centres its samples, so the matching source
    frame sits at t + 0.25 s (verified by frame difference)."""
    p = os.path.join(SRC, f'{nn}_{t:07.2f}.png')
    if not os.path.exists(p):
        mp4 = os.path.join(ROOT, FOLDERS[nn], 'final', 'out', 'final.mp4')
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{t + 0.25:.3f}', '-i', mp4,
                        '-frames:v', '1', p], check=True)
    return Image.open(p).convert('RGB')


def crop(img, cx, cy, zoom, ow, oh, pad=False, bg='blur', bgbright=0.6, feather=30):
    """Crop around (cx, cy) (fractions of the source) at zoom (1 = full source height),
    to the aspect ow:oh, and resize to ow x oh with a clean Lanczos upscale + unsharp.
    pad=True lets the box leave the frame (to push a subject sideways or shrink it); the
    uncovered area is filled with black or a heavily blurred, darkened stretch of the frame,
    joined with a feathered edge."""
    sw, sh = img.size
    bh = sh / zoom
    bw = bh * ow / oh
    if not pad:
        if bw > sw:
            bw = sw; bh = bw * oh / ow
        x0 = min(max(cx * sw - bw / 2, 0), sw - bw)
        y0 = min(max(cy * sh - bh / 2, 0), sh - bh)
        im = img.resize((ow, oh), Image.LANCZOS, box=(x0, y0, x0 + bw, y0 + bh))
    else:
        x0, y0 = cx * sw - bw / 2, cy * sh - bh / 2
        k = ow / bw                                   # output px per source px
        fw, fh = round(sw * k), round(sh * k)
        fx, fy = round(-x0 * k), round(-y0 * k)
        big = img.resize((fw, fh), Image.LANCZOS)
        if bg == 'edge':   # flat fill: median colour of the frame's outer border
            from PIL import ImageStat
            bd = Image.new('L', img.size, 0)
            ImageDraw.Draw(bd).rectangle([0, 0, sw, sh], outline=255, width=max(4, sw // 40))
            col = tuple(int(v) for v in ImageStat.Stat(img, bd).median)
            back = Image.new('RGB', (ow, oh), col)
        elif bg == 'blur':
            back = img.resize((max(1, ow // 16), max(1, oh // 16)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
            back = ImageEnhance.Brightness(back.resize((ow, oh), Image.BILINEAR)).enhance(bgbright)
        else:
            back = Image.new('RGB', (ow, oh), bg)
        m = Image.new('L', (fw, fh), 0)
        e = max(2, int(feather * k))
        ImageDraw.Draw(m).rectangle([e, e, fw - e, fh - e], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(e / 2))
        back.paste(big, (fx, fy), m)
        im = back
    scale = ow / bw
    if scale > 1.2:      # hide upscale softness: gentle unsharp sized to the scale
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2 * scale, percent=90, threshold=2))
    return im


def grade(im, contrast=1.15, color=1.2, bright=1.0, sharp=True):
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    if bright != 1.0:
        im = ImageEnhance.Brightness(im).enhance(bright)
    if sharp:
        im = im.filter(ImageFilter.UnsharpMask(radius=3 * S, percent=60, threshold=3))
    return im


def tint(im, shadow, highlight, amount=0.5):
    """Split-tone: map luminance to a shadow->highlight duotone and blend in."""
    g = ImageOps.grayscale(im)
    duo = ImageOps.colorize(g, shadow, highlight)
    return Image.blend(im, duo, amount)


def vignette(im, strength=0.55, cx=0.5, cy=0.5):
    w, h = im.size
    m = Image.new('L', (w // 8, h // 8), 0)
    d = ImageDraw.Draw(m)
    mw, mh = m.size
    for i in range(60):
        f = i / 60
        e = int(255 * (f ** 1.6))
        rx, ry = mw * (1.05 - 0.6 * f), mh * (1.05 - 0.6 * f)
        d.ellipse([mw * cx - rx, mh * cy - ry, mw * cx + rx, mh * cy + ry], fill=e)
    m = m.resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(40 * S))
    m = m.point(lambda v: int(255 * (1 - strength) + v * strength))
    black = Image.new('RGB', (w, h), 0)
    return Image.composite(im, black, m)


def grain(im, amount=10):
    """Film grain to hide upscale softness."""
    n = Image.effect_noise((im.width // 2, im.height // 2), amount).resize(im.size, Image.BILINEAR)
    return ImageChops.add(im, Image.merge('RGB', (n, n, n)), 1.0, -128)


def glow_lines(im, grow=5, boost=1.6):
    """Thicken thin bright vector lines (CRT) so they survive at 168 px."""
    fat = im.filter(ImageFilter.MaxFilter(grow))
    bloom = fat.filter(ImageFilter.GaussianBlur(8 * S))
    out = ImageChops.lighter(im, fat)
    return ImageChops.add(out, ImageEnhance.Brightness(bloom).enhance(boost - 1))


# ------------------------------------------------------------------ type
def text_block(canvas, lines, x, y, size, fill, stroke=None, stroke_w=None, align='left',
               fontpath=FBLACK, leading=0.92, shadow=True, tracking=0, anchor_bottom=False,
               max_w=None):
    """Heavy display type with a hard stroke and a soft drop shadow. Returns bbox."""
    size = size * S
    f = font(fontpath, size)
    if max_w:   # shrink to fit
        while max(f.getlength(l) + tracking * S * len(l) for l in lines) > max_w * S and size > 20:
            size -= 4; f = font(fontpath, size)
    stroke = stroke or (0, 0, 0)
    sw = int((stroke_w if stroke_w is not None else max(4, size // 18)) * (1 if stroke_w is None else S))
    lh = size * leading
    tot_h = lh * len(lines)
    X, Y = x * S, y * S
    if anchor_bottom:
        Y -= tot_h
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    dl, ds = ImageDraw.Draw(layer), ImageDraw.Draw(sh)
    bb = [1e9, 1e9, -1e9, -1e9]
    for i, l in enumerate(lines):
        lw = f.getlength(l) + tracking * S * (len(l) - 1)
        lx = X if align == 'left' else (X - lw if align == 'right' else X - lw / 2)
        ly = Y + i * lh
        cx = lx
        for ch in (l if tracking else [l]):
            ds.text((cx + size * 0.05, ly + size * 0.07), ch, font=f, fill=(0, 0, 0, 200), stroke_width=sw, stroke_fill=(0, 0, 0, 200))
            dl.text((cx, ly), ch, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
            cx += f.getlength(ch) + tracking * S if tracking else 0
        b = dl.textbbox((lx, ly), l, font=f, stroke_width=sw)
        bb = [min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3])]
    if shadow:
        sh = sh.filter(ImageFilter.GaussianBlur(size * 0.06))
        canvas.alpha_composite(sh) if canvas.mode == 'RGBA' else None
    canvas.alpha_composite(layer)
    return [v / S for v in bb]


def brand(canvas, num, accent, numcol=(0, 0, 0)):
    """Series mark: accent square with playlist number + black tab with the album name."""
    d = ImageDraw.Draw(canvas)
    x, y, hgt = 30 * S, 28 * S, 62 * S
    sq = hgt
    label = 'THE ACCOUNTABILITY SINK'
    fl = font(FBOLD, 22 * S)
    tw = fl.getlength(label) + 1.6 * S * (len(label) - 1)
    # drop shadow
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x + 4 * S, y + 5 * S, x + sq + tw + 34 * S + 4 * S, y + hgt + 5 * S], fill=(0, 0, 0, 150))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * S)))
    d.rectangle([x + sq, y + 8 * S, x + sq + tw + 34 * S, y + hgt - 8 * S], fill=(8, 8, 8, 235))
    d.rectangle([x, y, x + sq, y + hgt], fill=accent)
    fn = font(FBLACK, (40 if len(num) <= 2 else 26) * S)
    d.text((x + sq / 2, y + hgt / 2 + 1 * S), num, font=fn, fill=numcol, anchor='mm')
    cx = x + sq + 17 * S
    for ch in label:
        d.text((cx, y + hgt / 2), ch, font=fl, fill=(245, 240, 230), anchor='lm')
        cx += fl.getlength(ch) + 1.6 * S


def finish(canvas, path, q=92):
    im = canvas.convert('RGB').resize((1280, 720), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=40, threshold=1))
    while True:
        im.save(path, quality=q, optimize=True, progressive=True, subsampling=0)
        if os.path.getsize(path) < 1_900_000 or q < 70:
            break
        q -= 4
    return im


def base(img):
    return img.convert('RGBA')


# ------------------------------------------------------------------ per-film designs
# Each builder returns an RGBA 2x canvas. Coordinates for type are in 1280x720 units.
# Keep clear of the bottom-right 300x130 (duration badge).

def T03():   # 1. The Oracle's Annual Report: underlit Oracle, lenses blazing; night blue
    f = frame('03', 20.5)
    im = crop(f, 0.17, 0.50, 1.0, W, H, pad=True, bg=(0, 0, 0))
    im = grade(im, 1.25, 1.15)
    im = tint(im, (4, 10, 36), (255, 200, 120), 0.35)
    im = vignette(im, 0.45, 0.68, 0.35)
    c = base(im)
    text_block(c, ['THEY', 'LOST', 'SLEEP.'], 52, 150, 150, (255, 184, 56))
    return c


def T01():   # 2. The Oracle of Omaha: little house | the engraved Oracle, lenses blazing gold
    a = frame('01', 264.0); b = frame('01', 226.0)
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    right = crop(b, 0.385, 0.40, 1.3, W, H, pad=True, bg=(0, 0, 0))
    right = grade(right, 1.25, 1.3, 1.05)
    c.paste(right.convert('RGBA'), (0, 0))
    lw = int(W * 0.52)
    left = crop(a, 0.47, 0.42, 1.0, lw, H)
    left = grade(left, 1.2, 1.45, 1.08)
    m = Image.new('L', (lw, H), 255)
    ImageDraw.Draw(m).polygon([(lw - 40 * S, 0), (lw, 0), (lw, H), (lw - 150 * S, H)], fill=0)
    c.paste(left.convert('RGBA'), (0, 0), m.filter(ImageFilter.GaussianBlur(2 * S)))
    seam = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(seam).line([(lw - 40 * S, 0), (lw - 150 * S, H)], fill=(255, 196, 90, 255), width=7 * S)
    c.alpha_composite(seam)
    text_block(c, ['JUST THE', 'LITTLE HOUSE.'], 36, 700, 104, (255, 255, 255), anchor_bottom=True, max_w=760)
    return c


def T02():   # 3. Warren Buffett (1): the money-bag camel beside the needle; Bass red
    f = frame('02', 180.0)
    im = crop(f, 0.50, 0.50, 1.0, W, H)
    im = grade(im, 1.2, 1.3)
    im = vignette(im, 0.35, 0.55, 0.6)
    c = base(im)
    text_block(c, ["STILL DOESN'T FIT."], 40, 108, 112, (255, 244, 220), max_w=1190)
    return c


def T08():   # 4. Camel Through the Needle: the whole vector camel (head, humps, legs) beside the needle's eye
    f = frame('08', 6.5)
    im = crop(f, 0.52, 0.52, 0.92, W, H, pad=True, bg=(0, 0, 0))
    im = glow_lines(grade(im, 1.4, 1.5, 1.3, sharp=False), grow=9, boost=1.8)
    im = vignette(im, 0.3, 0.5, 0.6)
    c = base(im)
    text_block(c, ['EASIER FOR', 'A CAMEL?'], 40, 104, 100, (255, 214, 64), max_w=600)
    return c

def T07():   # 5. The Charitable Trust: gilt portrait, lenses glowing
    f = frame('07', 32.0)
    im = crop(f, 0.40, 0.385, 1.3, W, H)
    im = grade(im, 1.3, 1.35)
    im = tint(im, (18, 4, 0), (255, 214, 150), 0.25)
    im = vignette(im, 0.55, 0.62, 0.42)
    c = base(im)
    text_block(c, ['FACE', 'IT.'], 40, 170, 200, (255, 255, 255), max_w=440)
    return c


def T04():   # 6. The Oracle's Moat: stained-glass saint
    f = frame('04', 132.0)
    im = crop(f, 0.38, 0.50, 1.2, W, H)
    im = grade(im, 1.2, 1.4, 1.05)
    im = vignette(im, 0.45, 0.64, 0.42)
    c = base(im)
    text_block(c, ['NOT A', 'SONG.'], 40, 170, 140, (255, 226, 92), max_w=470)
    return c


def T09():   # 7. The Gospel of the Golden Calf: molten shard calf on black
    f = frame('09', 200.0)
    im = crop(f, 0.44, 0.40, 0.92, W, H, pad=True, bg=(0, 0, 0))
    im = grade(im, 1.3, 1.25, 1.05)
    im = vignette(im, 0.4, 0.62, 0.5)
    c = base(im)
    text_block(c, ['KNEEL.'], 40, 690, 170, (255, 255, 255), anchor_bottom=True, max_w=560)
    return c


def T05():   # 8. The Unaccountability Machine: cyan machine in the lenses
    f = frame('05', 58.0)
    im = crop(f, 0.36, 0.48, 1.0, W, H, pad=True, bg=(0, 0, 0))
    im = grade(im, 1.3, 1.35, 1.1)
    im = vignette(im, 0.45, 0.68, 0.4)
    c = base(im)
    text_block(c, ['WHERE', 'DOES IT', 'GO?'], 40, 150, 124, (120, 245, 255), max_w=470)
    return c


def T10():   # 9. The Unaccountability Machine (1): giant Oracle with the dollhouse puppet rig
    f = frame('10', 240.0)
    im = crop(f, 0.30, 0.50, 0.92, W, H, pad=True, bg='edge', feather=110)
    im = grade(im, 1.15, 1.3, 1.05)
    im = vignette(im, 0.4, 0.62, 0.5)
    c = base(im)
    bb = text_block(c, ['PUPPET', 'SHOW.'], 40, 140, 128, (255, 150, 205), max_w=470)
    # 'A SATIRE' as a solid white label at ~2x the old 44 px size so it survives 168x94
    fs = font(FBLACK, 86 * S)
    label = 'A SATIRE'
    tw = fs.getlength(label)
    x0, y0 = 40 * S, int(bb[3] * S) + 22 * S
    d = ImageDraw.Draw(c)
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x0 + 6 * S, y0 + 8 * S, x0 + tw + 46 * S, y0 + 112 * S], fill=(0, 0, 0, 170))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * S)))
    d.rectangle([x0, y0, x0 + tw + 40 * S, y0 + 104 * S], fill=(255, 255, 255))
    d.text((x0 + 20 * S, y0 + 52 * S), label, font=fs, fill=(20, 10, 40), anchor='lm')
    return c

def T06():   # 10. The Buck Stops Nowhere: the Oracle's face, both lens rims, readout BUCK NOWHERE / WAGE 7.25
    # Source: 99.8 s (face + smile + both rims in frame). The film's readout scrolls and is clipped by
    # the lens edge, so the lens interiors are re-filled and the same readout words are re-set whole
    # in the film's monospace (DejaVu Sans Mono Bold): BUCK / NOWHERE (left), WAGE / 7.25 (right).
    p = os.path.join(SRC, '06_g0099.80.png')
    if not os.path.exists(p):
        mp4 = os.path.join(ROOT, FOLDERS['06'], 'final', 'out', 'final.mp4')
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '99.8', '-i', mp4, '-frames:v', '1', p], check=True)
    f = Image.open(p).convert('RGB').resize((2560, 1440), Image.LANCZOS)
    mono = font('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 10)
    k = 2
    lenses = [((446, 184, 742, 416), ['BUCK', 'NOWHERE']), ((758, 200, 1040, 446), ['WAGE', '7.25'])]
    lay = Image.new('RGBA', f.size, (0, 0, 0, 0))
    for (x0, y0, x1, y1), words in lenses:
        box = [x0 * k, y0 * k, x1 * k, y1 * k]
        m = Image.new('L', f.size, 0)
        ImageDraw.Draw(m).rounded_rectangle(box, radius=56 * k, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(3 * k))
        glass = Image.new('RGB', f.size, (16, 14, 15))
        f = Image.composite(glass, f, m)
        ImageDraw.Draw(f).rounded_rectangle(box, radius=56 * k, outline=(92, 30, 30), width=9 * k)
        bw, bh = box[2] - box[0], box[3] - box[1]
        sz = 200 if words[0] == 'BUCK' else 150   # right lens capped so the two lenses read as one readout
        while True:
            fm = mono.font_variant(size=sz)
            if max(fm.getlength(w) for w in words) < bw * 0.86 and sz * 1.08 * len(words) < bh * 0.86:
                break
            sz -= 4
        fm = mono.font_variant(size=sz)
        t = Image.new('RGBA', f.size, (0, 0, 0, 0))
        td = ImageDraw.Draw(t)
        cy = (box[1] + box[3]) / 2 - (len(words) - 1) * sz * 0.55
        for i, w in enumerate(words):
            td.text(((box[0] + box[2]) / 2, cy + i * sz * 1.1), w, font=fm, fill=(240, 240, 236, 255), anchor='mm')
        t.putalpha(ImageChops.multiply(t.getchannel('A'), m))
        lay.alpha_composite(t)
    f = Image.alpha_composite(f.convert('RGBA'), lay).convert('RGB')
    im = crop(f, 0.585, 0.50, 1.12, W, H)
    im = grade(im, 1.3, 1.3, 1.1)
    im = vignette(im, 0.3, 0.55, 0.45)
    c = base(im)
    st = Image.new('RGBA', (700 * S, 170 * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(st)
    fs = font(FBLACK, 104 * S)
    red = (226, 30, 36, 255)
    sd.rounded_rectangle([6 * S, 6 * S, 694 * S, 164 * S], radius=16 * S, outline=red, width=12 * S, fill=(246, 241, 232, 240))
    sd.text((350 * S, 87 * S), 'PASS IT ON', font=fs, fill=red, anchor='mm')
    st = st.rotate(6, expand=True, resample=Image.BICUBIC)
    c.alpha_composite(st, (18 * S, 500 * S))
    return c

def T11():   # 11. The Oracle's Empty Plate: the gold-lens Oracle holding up the real empty plate
    # The plate (80.5 s) is cut out on its own rim ellipse, regraded to cold white china with a dark
    # rim line and shadow, and set in front of the gold-lens Oracle (106 s): he holds the empty plate.
    p = frame('11', 80.5); o = frame('11', 106.0)
    r = crop(o, 0.33, 0.44, 1.02, W, H, pad=True, bg='edge', feather=60)
    r = grade(r, 1.2, 1.35)
    c = r.convert('RGBA')
    # plate: crop around the plate oval, regrade (neutral china, strong contrast)
    pw, ph = 1700, 860
    pl = p.crop((40, 20, 1280, 660)).resize((pw, ph), Image.LANCZOS)
    g = ImageOps.autocontrast(ImageOps.grayscale(pl), cutoff=1)
    g = ImageEnhance.Contrast(g).enhance(1.35)
    pl = Image.blend(ImageOps.colorize(g, (40, 30, 20), (255, 252, 244)), pl, 0.25)
    pl = pl.filter(ImageFilter.UnsharpMask(radius=4, percent=120, threshold=2))
    em = Image.new('L', (pw, ph), 0)
    ImageDraw.Draw(em).ellipse([30, 10, pw - 20, ph - 70], fill=255)
    em = em.filter(ImageFilter.GaussianBlur(3))
    rim = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    ImageDraw.Draw(rim).ellipse([30, 10, pw - 20, ph - 70], outline=(30, 16, 8, 255), width=14)
    plate = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    plate.paste(pl.convert('RGBA'), (0, 0), em)
    plate.alpha_composite(rim)
    plate = plate.rotate(-7, expand=True, resample=Image.BICUBIC)
    sc = 0.80
    plate = plate.resize((int(plate.width * sc), int(plate.height * sc)), Image.LANCZOS)
    px, py = -70 * S, 372 * S
    shadow = Image.new('RGBA', c.size, (0, 0, 0, 0))
    a = plate.getchannel('A').point(lambda v: int(v * 0.75))
    shadow.paste(Image.new('RGBA', plate.size, (0, 0, 0, 255)), (px + 26 * S, py + 30 * S), a)
    c.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18 * S)))
    c.alpha_composite(plate, (px, py))
    text_block(c, ['STEAK OR', 'STAKE?'], 36, 104, 118, (255, 255, 255), stroke=(90, 14, 6), max_w=560)
    return c

def T12():   # 12. Warren Buffett: the Oracle's giant glasses shadow over the workers; press flash
    f = frame('12', 49.5)          # grabs 49.75 s; the shot runs ~49.4-50.1 s
    im = crop(f, 0.45, 0.50, 1.0, W, H)
    im = grade(im, 1.5, 0.0, 1.0)
    fl = Image.new('L', (W, H), 0)
    ImageDraw.Draw(fl).ellipse([-W * 0.25, -H * 0.55, W * 0.40, H * 0.35], fill=200)
    fl = fl.filter(ImageFilter.GaussianBlur(120 * S))
    im = ImageChops.screen(im, Image.merge('RGB', (fl, fl, fl)))
    im = vignette(im, 0.35, 0.6, 0.5)
    c = base(im)
    text_block(c, ['BUSY', 'MAN?'], 40, 120, 170, (255, 232, 0), max_w=470)
    return c

def T13():   # 13. Eulogy: the cherry can on the empty red seat at dawn
    f = frame('13', 107.0)
    im = crop(f, 0.60, 0.70, 2.1, W, H)
    im = grade(im, 1.15, 1.3, 1.05)
    im = tint(im, (20, 10, 30), (255, 200, 160), 0.15)
    im = grain(im, 7)
    im = vignette(im, 0.45, 0.62, 0.6)
    c = base(im)
    text_block(c, ['EMPTY', 'SEAT.'], 40, 120, 160, (255, 255, 255), max_w=520)
    return c


def T00():   # Long cut: the Oracle in six media, title band
    tiles = [('02', 156.0, 0.55, 0.40, 1.35), ('04', 168.0, 0.50, 0.40, 1.3), ('08', 10.0, 0.52, 0.48, 1.25),
             ('10', 79.5, 0.50, 0.40, 1.3), ('11', 56.0, 0.48, 0.45, 1.25), ('05', 58.0, 0.52, 0.40, 1.3)]
    c = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    tw, th = W // 3, H // 2
    for i, (nn, t, cx, cy, z) in enumerate(tiles):
        im = grade(crop(frame(nn, t), cx, cy, z, tw, th), 1.2, 1.3)
        c.paste(im.convert('RGBA'), ((i % 3) * tw, (i // 3) * th))
    g = ImageDraw.Draw(c)
    for i in (1, 2):
        g.rectangle([i * tw - 3 * S, 0, i * tw + 3 * S, H], fill=(0, 0, 0))
    band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rectangle([0, H * 0.38, W, H * 0.62], fill=(0, 0, 0, 235))
    c.alpha_composite(band)
    text_block(c, ['13 SONGS. ONE BILLIONAIRE.'], 640, 300, 100, (255, 214, 64), align='center', max_w=1210)
    return c


FILMS = [  # (folder id, builder, accent) in PLAYLIST order
    ('03', T03, (255, 176, 60)), ('01', T01, (232, 160, 72)), ('02', T02, (235, 40, 44)),
    ('08', T08, (70, 255, 120)), ('07', T07, (255, 110, 20)), ('04', T04, (90, 120, 255)),
    ('09', T09, (255, 196, 40)), ('05', T05, (60, 230, 255)), ('10', T10, (255, 130, 200)),
    ('06', T06, (226, 30, 36)), ('11', T11, (255, 200, 60)), ('12', T12, (255, 255, 255)),
    ('13', T13, (200, 40, 60))]


def cover():
    f = frame('05', 54.0)
    N = 3000
    im = crop(f, 0.50, 0.50, 1.0, 1500, 1500)       # 720 px square -> 1500 (~2x)
    im = grade(im, 1.25, 1.3, 1.0)
    im = im.resize((N, N), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=4, percent=70, threshold=2))
    im = grain(im, 8)
    im = vignette(im, 0.55, 0.5, 0.55)
    c = im.convert('RGBA')
    d = ImageDraw.Draw(c)
    # title stack top-left, artist bottom-left
    f1 = font(FBLACK, 330)
    y = 150
    for l in ['THE', 'ACCOUNTABILITY', 'SINK']:
        fs = f1
        while fs.getlength(l) > N - 300:
            fs = font(FBLACK, fs.size - 10)
        sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((150 + 14, y + 18), l, font=fs, fill=(0, 0, 0, 200))
        c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        d.text((150, y), l, font=fs, fill=(250, 246, 236))
        y += int(fs.size * 0.95)
    fb = font(FBOLD, 110)
    d.rectangle([150, N - 330, 150 + 180, N - 150], fill=(60, 230, 255))
    d.text((150 + 90, N - 240), '13', font=font(FBLACK, 110), fill=(0, 0, 0), anchor='mm')
    d.text((380, N - 240), 'COOL RADIO', font=fb, fill=(250, 246, 236), anchor='lm')
    out = os.path.join(OUT, 'cover.jpg')
    c.convert('RGB').save(out, quality=90, optimize=True, progressive=True)
    return out


def mobile_sheet(paths):
    """Every thumbnail at 168x94 and 320x180, on YouTube white (#fff) and dark (#0f0f0f)."""
    from PIL import Image as I
    ims = [I.open(p) for p in paths]
    pad = 16
    fl = font(FBOLD, 14)
    rows = []
    for bg, fg in (((255, 255, 255), (15, 15, 15)), ((15, 15, 15), (241, 241, 241))):
        for (w, h) in ((168, 94), (320, 180)):
            cols = 7 if w == 168 else 5
            nrows = (len(ims) + cols - 1) // cols
            R = I.new('RGB', (cols * (w + pad) + pad, nrows * (h + 22 + pad) + pad + 22), bg)
            d = ImageDraw.Draw(R)
            d.text((pad, 4), f'{w}x{h} on {"white" if bg[0] > 128 else "dark"}', font=fl, fill=fg)
            for i, im in enumerate(ims):
                x = pad + (i % cols) * (w + pad); y = 22 + pad + (i // cols) * (h + 22 + pad)
                R.paste(im.resize((w, h), I.LANCZOS), (x, y))
                d.text((x, y + h + 3), os.path.basename(paths[i])[:-4][:22], font=fl, fill=fg)
            rows.append(R)
    Wd = max(r.width for r in rows)
    sheet = I.new('RGB', (Wd, sum(r.height for r in rows)), (128, 128, 128))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height
    out = os.path.join(REL, 'thumbs-mobile.jpg')
    sheet.save(out, quality=90)
    return out


def main():
    want = set(sys.argv[1:])
    paths = []
    for pos, (nn, fn, acc) in enumerate(FILMS, 1):
        p = os.path.join(OUT, f'{FOLDERS[nn]}.jpg')
        if not want or nn in want:
            c = fn()
            brand(c, str(int(nn)), acc)  # album track number, matches "Track N" in titles
            finish(c, p)
            print('wrote', p, os.path.getsize(p))
        paths.append(p)
    p0 = os.path.join(OUT, '00-longcut.jpg')
    if not want or '00' in want:
        c = T00()
        brand(c, 'ALL', (255, 214, 64))
        finish(c, p0)
        print('wrote', p0, os.path.getsize(p0))
        print('wrote', cover())
    print('wrote', mobile_sheet([p0] + paths))


if __name__ == '__main__':
    main()
