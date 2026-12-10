#!/usr/bin/env python3
"""THE ACCOUNTABILITY SINK: six thumbnail VARIANTS for the full-album long cut
("Warren Buffett: The Whole Album as One Film | THE ACCOUNTABILITY SINK").

Re-runnable:  python3 release/thumbs_longcut.py          (all six + compare sheet)
              python3 release/thumbs_longcut.py A D       (only those variants; sheet is rebuilt)

Outputs (release/thumbs/longcut/):
  A-lenses.jpg     the Oracle's lenses fill the frame; tiny workers reflected in them
  B-burner.jpg     the boiling frog while his hand turns the burner to high (question hook)
  C-grid.jpg       all 13 films as a staggered 4-5-4 wall, one line of type
  D-shadow.jpg     his giant shadow on the factory wall over the line of workers
  E-poster.jpg     Saul-Bass paper cut: the needle is the I in SINK, the money camel waits
  F-drain.jpg      the 13 films spiralling down the sink's drain
  compare.jpg      all six + the current 00-longcut.jpg at 168x94 and 320x180, white + dark UI

Sources: the drawn cast (cast/cast.py), rendered fresh at 2560x1440, and single frames of the
13 films (cached PNGs; release/out/thumbsrc/ is read if present, new grabs go to
release/out/lc/src/). Never a photo of Buffett: every face here is the drawn caricature.
Rules kept: <= 4 words of big type, nothing important in the bottom-right 300x130 (duration
badge), the series tab top-left (accent square "ALL" + THE ACCOUNTABILITY SINK) as in thumbs.py,
rendered at 2x and downsampled, JPG < 2 MB.  Self-contained: does not import thumbs.py.
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = os.path.join(ROOT, 'release')
OUT = os.path.join(REL, 'thumbs', 'longcut')
TMP = os.path.join(REL, 'out', 'lc')
SRC_SHARED = os.path.join(REL, 'out', 'thumbsrc')
SRC = os.path.join(TMP, 'src')
for d in (OUT, TMP, SRC):
    os.makedirs(d, exist_ok=True)
sys.path.insert(0, os.path.join(ROOT, 'cast'))
import cast as C  # noqa: E402

S = 2
W, H = 1280 * S, 720 * S
FBLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
FBOLD = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
TAB_ACCENT = (255, 214, 64)

FOLDERS = {
    '01': '01-oracle-of-omaha', '02': '02-warren-buffett-1', '03': '03-annual-report',
    '04': '04-oracles-moat', '05': '05-unaccountability-machine', '06': '06-buck-stops-nowhere',
    '07': '07-charitable-trust', '08': '08-camel-through-the-needle', '09': '09-golden-calf',
    '10': '10-unaccountability-machine-1', '11': '11-empty-plate', '12': '12-warren-buffett',
    '13': '13-eulogy'}
# one hero frame per film, in PLAYLIST order: (folder id, scan time s, crop cx, cy, zoom, accent)
HEROES = [
    ('03', 20.5, 0.36, 0.40, 1.25, (255, 176, 60)),
    ('01', 226.0, 0.40, 0.36, 1.45, (232, 160, 72)),
    ('02', 180.0, 0.50, 0.52, 1.0, (235, 40, 44)),
    ('08', 10.0, 0.50, 0.46, 1.3, (70, 255, 120)),
    ('07', 32.0, 0.42, 0.36, 1.45, (255, 110, 20)),
    ('04', 132.0, 0.37, 0.42, 1.35, (90, 120, 255)),
    ('09', 200.0, 0.46, 0.40, 1.0, (255, 196, 40)),
    ('05', 58.0, 0.44, 0.40, 1.25, (60, 230, 255)),
    ('10', 240.0, 0.30, 0.50, 1.05, (255, 130, 200)),
    ('06', 100.5, 0.50, 0.42, 1.2, (226, 30, 36)),
    ('11', 106.0, 0.42, 0.42, 1.3, (255, 200, 60)),
    ('12', 4.0, 0.47, 0.44, 1.35, (255, 255, 255)),
    ('13', 107.0, 0.58, 0.62, 1.6, (200, 40, 60)),
]


def font(path, px):
    return ImageFont.truetype(path, int(px))


# ------------------------------------------------------------------ sources
def frame(nn, t):
    """Lossless frame of film nn at scan label t (the +0.25 s offset matches thumbs.py)."""
    name = f'{nn}_{t:07.2f}.png'
    for d in (SRC_SHARED, SRC):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return Image.open(p).convert('RGB')
    p = os.path.join(SRC, name)
    mp4 = os.path.join(ROOT, FOLDERS[nn], 'final', 'out', 'final.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{t + 0.25:.3f}', '-i', mp4,
                    '-frames:v', '1', p], check=True)
    return Image.open(p).convert('RGB')


def crop(img, cx, cy, zoom, ow, oh):
    """Crop around (cx, cy) (fractions) at zoom (1 = full source height) to ow x oh."""
    sw, sh = img.size
    bh = sh / zoom
    bw = bh * ow / oh
    if bw > sw:
        bw = sw; bh = bw * oh / ow
    x0 = min(max(cx * sw - bw / 2, 0), sw - bw)
    y0 = min(max(cy * sh - bh / 2, 0), sh - bh)
    im = img.resize((ow, oh), Image.LANCZOS, box=(x0, y0, x0 + bw, y0 + bh))
    k = ow / bw
    if k > 1.2:
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2 * k, percent=80, threshold=2))
    return im


def grade(im, contrast=1.15, color=1.2, bright=1.0):
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    if bright != 1.0:
        im = ImageEnhance.Brightness(im).enhance(bright)
    return im


def hero(i, ow, oh, boost=1.0):
    nn, t, cx, cy, z, _ = HEROES[i]
    im = crop(frame(nn, t), cx, cy, z, ow, oh)
    return grade(im, 1.2, 1.3, boost)


# ------------------------------------------------------------------ cast rendering
def paper(color, w=W, h=H, vignette=0.22):
    return C.bg_paper(w, h, 'cutout', color=color)


def cast_render(parts, view, bg, style='cutout', pal=None, t=1.0, w=W, h=H, opts=None):
    cv = C.Canvas(w, h, bg=bg)
    C.render(cv, parts, style, view, t=t, pal=pal, opts=opts)
    C.finish(cv, style)
    return cv


def part_mask(parts, view, w=W, h=H, t=1.0):
    """Coverage (0..1 float, h x w) of the given parts."""
    tmp = C.Canvas(w, h, bg=np.ones((h, w, 3), np.float32))
    ps = []
    for p in parts:   # flatten to plain opaque fills
        q = C.Part(p.name, p.geom, '#000000', p.kind, p.w, 1.0, None, {'flat', 'smooth'}, p.text, p.z)
        ps.append(q)
    C.render(tmp, ps, 'silhouette', view, t=t, pal={'ink': '#000000'}, opts={'rim_light': 0.0})
    return np.clip(1.0 - tmp.rgb.mean(axis=2), 0, 1)


def to_pil(cv):
    return cv.image().convert('RGBA')


def np_img(im):
    return np.asarray(im.convert('RGB'), np.float32) / 255.0


def from_np(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


# ------------------------------------------------------------------ type + brand
def text_block(canvas, lines, x, y, size, fill, stroke=(0, 0, 0), stroke_w=None, align='left',
               fontpath=FBLACK, leading=0.92, shadow=True, anchor_bottom=False, max_w=None,
               shadow_alpha=200):
    """Heavy display type with a hard stroke and a soft drop shadow (coords in 1280x720 units).
    Returns the bbox in 1280x720 units."""
    size = size * S
    f = font(fontpath, size)
    if max_w:
        while max(f.getlength(l) for l in lines) > max_w * S and size > 20:
            size -= 4; f = font(fontpath, size)
    sw = int(stroke_w * S) if stroke_w is not None else max(4, size // 18)
    lh = size * leading
    X, Y = x * S, y * S
    if anchor_bottom:
        Y -= lh * len(lines)
    layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    dl, ds = ImageDraw.Draw(layer), ImageDraw.Draw(sh)
    bb = [1e9, 1e9, -1e9, -1e9]
    for i, l in enumerate(lines):
        lw = f.getlength(l)
        lx = X if align == 'left' else (X - lw if align == 'right' else X - lw / 2)
        ly = Y + i * lh
        if shadow:
            ds.text((lx + size * 0.05, ly + size * 0.07), l, font=f, fill=(0, 0, 0, shadow_alpha),
                    stroke_width=sw, stroke_fill=(0, 0, 0, shadow_alpha))
        dl.text((lx, ly), l, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke if sw else None)
        b = dl.textbbox((lx, ly), l, font=f, stroke_width=sw)
        bb = [min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3])]
    if shadow:
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size * 0.06)))
    canvas.alpha_composite(layer)
    return [v / S for v in bb]


def brand(canvas, num='ALL', accent=TAB_ACCENT, numcol=(0, 0, 0)):
    """Series tab, identical to thumbs.py: accent square + black tab THE ACCOUNTABILITY SINK."""
    d = ImageDraw.Draw(canvas)
    x, y, hgt = 30 * S, 28 * S, 62 * S
    sq = hgt
    label = 'THE ACCOUNTABILITY SINK'
    fl = font(FBOLD, 22 * S)
    tw = fl.getlength(label) + 1.6 * S * (len(label) - 1)
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([x + 4 * S, y + 5 * S, x + sq + tw + 38 * S, y + hgt + 5 * S], fill=(0, 0, 0, 150))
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


def vgrad(h, w, stops):
    """Vertical gradient (h x w x 3 float) through [(pos 0..1, '#hex'), ...]."""
    ys = np.linspace(0, 1, h)
    pos = [p for p, _ in stops]
    cols = np.array([C._c(c) for _, c in stops])
    g = np.stack([np.interp(ys, pos, cols[:, k]) for k in range(3)], 1)
    return np.repeat(g[:, None, :], w, 1).astype(np.float32)


def radial(h, w, cx, cy, r):
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((X / w - cx) * w / h) ** 2 + (Y / h - cy) ** 2) / r
    return np.clip(1 - d, 0, 1)


def vignette_np(a, k=0.35, cx=0.5, cy=0.5):
    h, w = a.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((X / w - cx) * 1.3) ** 2 + ((Y / h - cy) * 1.1) ** 2)
    return a * (1 - k * np.clip(d, 0, 1.2) ** 2)[..., None]


# =====================================================================================
# A. THE LENSES: his opaque lenses fill the frame, a line of tiny workers reflected in them
# =====================================================================================
def reflection(w, h, seed=0, shift=0.0):
    """Sunset factory yard as a reflection: burning sky, black skyline, workers walking home."""
    sky = vgrad(h, w, [(0, '#3a0b12'), (0.35, '#c22a1c'), (0.62, '#ffb02e'), (0.66, '#ffe08a'),
                       (0.67, '#1a0a08'), (1, '#0a0405')])
    cv = C.Canvas(w, h, bg=sky)
    k = h / 600.0                    # units: the lens box is ~ 1000 x 600 reflection units
    hz = 0.665 * h
    rng = np.random.default_rng(seed)
    parts = []
    x = -40 + shift * w
    i = 0
    while x < w + 40:                # skyline: sheds, a tall chimney or two, saw-tooth roofs
        bw = rng.uniform(70, 160) * k; bh = rng.uniform(40, 120) * k
        if rng.random() < 0.45:
            n = int(bw // (26 * k)) + 1
            pts = [(x, hz)]
            for j in range(n):
                pts += [(x + j * bw / n, hz - bh), (x + (j + 1) * bw / n, hz - bh - 22 * k), (x + (j + 1) * bw / n, hz - bh)]
            pts += [(x + bw, hz)]
            parts.append(C.F(f'b{i}', np.array(pts), '#0b0506', tags={'flat', 'smooth'}))
        else:
            parts.append(C.F(f'b{i}', C.rrect(x, hz - bh, x + bw, hz + 4, 2), '#0b0506', tags={'flat', 'smooth'}))
        if rng.random() < 0.3:
            cw = 14 * k
            parts.append(C.F(f'c{i}', C.rrect(x + bw * 0.5, hz - bh - rng.uniform(80, 170) * k, x + bw * 0.5 + cw, hz, 2), '#0b0506', tags={'flat', 'smooth'}))
        x += bw + rng.uniform(-10, 30) * k; i += 1
    C.render(cv, parts, 'cutout', (1.0, 0.0, 0.0))
    ws = 0.6 * k                    # workers: black silhouettes walking along the horizon
    wp = []
    for j in range(7):
        xx = (60 + j * 150) * k + shift * w * 0.5
        wp += C.place(C.worker(0.3, 0.0, phase=j * 0.37, carry=(j % 3 != 2), name=f'w{j}', tone=j), xx, hz + 150 * k, ws * 1.6)
    for p in wp:
        p.role = '#000000'; p.tags = set(p.tags) | {'flat', 'smooth'}
    C.render(cv, wp, 'cutout', (1.0, 0.0, 0.0))
    return cv.rgb


def V_A():
    o = C.oracle(2.0, 'oracle', blink=0, low=0.7, yaw=-0.18, roll=0.04, lens='white', flare=0.0)
    view = C.fit((265, 300, 735, 690), W, H, 0.0, (0.62, 0.5))
    bg = vgrad(H, W, [(0, '#0d1b6e'), (1, '#1d43d8')]) * (1 + 0.04 * C.grain(H, W, 5)[..., None])
    cv = cast_render(o, view, bg)
    # underlight: dark brow, hot chin (the 'man' register)
    a = cv.rgb
    face = part_mask([p for p in o if p.name.startswith(('face', 'jowl', 'ear', 'chin', 'dchin', 'neck', 'fore'))], view)
    up = vgrad(H, W, [(0, '#7a6a78'), (0.4, '#d8cccc'), (1, '#ffffff')])
    a = a * (1 - face[..., None] * (1 - up))
    warm = radial(H, W, 0.62, 1.2, 0.95)[..., None] * C._c('#ff6a1a')[None, None, :] * 0.6
    a = a + warm * face[..., None]
    # lens reflections
    for nm in ('lens-1', 'lens1'):
        lp = [p for p in o if p.name == nm]
        m = part_mask(lp, view)
        ys, xs = np.nonzero(m > 0.02)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        rw, rh = x1 - x0, y1 - y0
        ref = reflection(rw, rh, seed=3, shift=0.0 if nm == 'lens-1' else -0.18)
        # lens curvature: darker toward the rim, a soft diagonal glare
        mm = m[y0:y1, x0:x1]
        inner = C.blur(mm, rh * 0.08)
        ref = ref * (0.55 + 0.45 * inner[..., None])
        Y, X = np.mgrid[0:rh, 0:rw].astype(np.float32)
        band = np.exp(-(((X / rw) * 0.9 + (Y / rh) * 0.7 - 0.45) / 0.05) ** 2)
        band2 = np.exp(-(((X / rw) * 0.9 + (Y / rh) * 0.7 - 0.6) / 0.018) ** 2)
        ref = ref + (0.28 * band + 0.35 * band2)[..., None]
        reg = a[y0:y1, x0:x1]
        a[y0:y1, x0:x1] = reg * (1 - mm[..., None]) + ref * mm[..., None]
    cv.rgb = a
    # frames, bridge and brows back on top of the reflections
    top = [p for p in o if p.name.startswith(('frame', 'bridge', 'brow', 'templearm'))]
    C.render(cv, top, 'cutout', view, t=2.0)
    a = vignette_np(cv.rgb, 0.35, 0.6, 0.45)
    c = from_np(a).convert('RGBA')
    text_block(c, ["YOU'RE", 'THE', 'DIVIDEND.'], 34, 700, 118, (255, 214, 40), anchor_bottom=True, max_w=560,
               leading=0.88)
    return c


# =====================================================================================
# B. THE BURNER: the frog boils, smiling; his hand has the knob on high
# =====================================================================================
def V_B():
    turn, ky = 1.0, 1070.0
    ang = math.radians(-220 + 260 * turn)
    hp = C.place(C.oracle_hand('pinch', 1.0, name='bh'), 0, 0, 0.82, 0.0)
    hs = 1.35
    panel = [C.F('panel2', C.rrect(-400, ky - 140 * hs * 0.75, 2400, ky + 400, 10), 'burner')]
    parts = C.stack(panel, C.stove_knob(500, ky, 70 * hs, turn), C.frog(1.0, heat=1.0),
                    C.place(hp, 500 + (70 + 150) * hs, ky + 10 * hs, hs, 0.12, pivot=(-220, 0)))
    s = H / 1090.0
    view = (s, 400 * S - 500 * s, -150 * s)
    bg = paper('#14928f')
    bg = bg * (1 + 0.5 * radial(H, W, 0.31, 0.55, 0.6))[..., None]
    cv = cast_render(parts, view, bg)
    a = vignette_np(cv.rgb, 0.3, 0.4, 0.45)
    c = from_np(a).convert('RGBA')
    text_block(c, ['WHO', 'TURNED', 'IT UP?'], 1250, 118, 138, (255, 228, 0), align='right', max_w=560,
               leading=0.9)
    return c


# =====================================================================================
# C. ALL 13: a staggered 4-5-4 wall of the films (yellow vault), one line of type
# =====================================================================================
def V_C():
    c = Image.new('RGBA', (W, H), (255, 206, 38, 255))
    a = np_img(c) * (1 + 0.035 * C.grain(H, W, 9)[..., None])
    c = from_np(a).convert('RGBA')
    gut = 10 * S
    tw = 258 * S
    th = int(tw * 9 / 16)
    top = 240 * S
    rows = [4, 5, 4]
    d = ImageDraw.Draw(c)
    i = 0
    for r, n in enumerate(rows):
        rowW = n * tw + (n - 1) * gut
        x0 = (W - rowW) // 2
        y = top + r * (th + gut)
        for j in range(n):
            x = x0 + j * (tw + gut)
            acc = HEROES[i][5]
            sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).rectangle([x + 5 * S, y + 7 * S, x + tw + 5 * S, y + th + 7 * S], fill=(60, 30, 0, 150))
            c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5 * S)))
            d.rectangle([x - 4 * S, y - 4 * S, x + tw + 4 * S, y + th + 4 * S], fill=(12, 10, 8))
            c.paste(hero(i, tw, th).convert('RGBA'), (x, y))
            d.rectangle([x, y + th - 7 * S, x + tw, y + th], fill=acc)
            i += 1
    text_block(c, ['13 FILMS. ONE CUT.'], 34, 96, 134, (15, 12, 10), stroke_w=0,
               shadow=False, max_w=1212)
    return c


# =====================================================================================
# D. THE SHADOW: his silhouette looms over the workers; the lenses glint
# =====================================================================================
def V_D():
    """Like cast.render_shadow_wall, but framed for a thumbnail: a crisper, darker shadow set
    higher so the whole pair of glasses clears the workers' heads."""
    cv = C.Canvas(W, H)
    s = W / 1700.0
    view = (s, -150 * s, 0.0)
    pal = {'wall_side': '#e8701e', 'wall_dark': '#3a0d08', 'step': '#6a2414'}
    C.render(cv, C.shadow_wall_bg(3.0), 'cutout', view, t=3.0, pal=pal)
    k = 1.85
    sv = (s * k, view[1] + s * (1235 - 500 * k), view[2] + s * (40 - 330 * k))
    o = C.oracle(3.0, 'watch', blink=0.0, low=0.8, glare=0.0, flare=0.0)
    C.cast_shadow(cv, o, sv, k=0.86, blur=3.0 * s * k + 2, t=3.0)
    for i in range(7):
        x = 170 + i * 300
        C.render(cv, C.place(C.worker(3.0, 0.0, phase=i * 0.37, carry=(i % 3 != 2), name=f'w{i}', tone=i), x, 960, 0.9),
                 'cutout', view, t=3.0, pal=pal)
    a = cv.rgb * (1 + 0.03 * C.grain(H, W, 4)[..., None])
    a = vignette_np(a, 0.4, 0.55, 0.4)
    c = from_np(a).convert('RGBA')
    # gold glints on the shadow's lenses (where the cast's flare stars sit)
    o = C.oracle(3.0, 'watch', blink=0.0, low=0.8, glare=0.0, flare=1.0)
    glow = Image.new('RGBA', c.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for p in o:
        if p.name.startswith('flare_star'):
            g = C.A(p.geom)
            gx, gy = g[:, 0].mean() * sv[0] + sv[1], g[:, 1].mean() * sv[0] + sv[2]
            L, w_ = 92 * S, 11 * S
            gd.polygon([(gx - L, gy), (gx - w_, gy - w_), (gx, gy - L * 0.8), (gx + w_, gy - w_), (gx + L, gy),
                        (gx + w_, gy + w_), (gx, gy + L * 0.8), (gx - w_, gy + w_)], fill=(255, 226, 120, 255))
    bloom = glow.filter(ImageFilter.GaussianBlur(14 * S))
    c.alpha_composite(bloom); c.alpha_composite(bloom); c.alpha_composite(glow)
    text_block(c, ["WHO'S", 'RESPONSIBLE?'], 36, 112, 128, (255, 255, 255), max_w=780, leading=0.9)
    return c


# =====================================================================================
# E. THE POSTER: Bass paper cut. The needle is the I in SINK; the money camel waits
# =====================================================================================
def V_E():
    red = '#d8291c'
    c0 = from_np(paper(red)).convert('RGBA')
    d = ImageDraw.Draw(c0)
    ink = (20, 16, 14)
    cream = (246, 236, 214)
    # THE ACCOUNTABILITY: one cream line under the tab
    ft = font(FBLACK, 100 * S)
    while ft.getlength('THE ACCOUNTABILITY') > 1210 * S:
        ft = font(FBLACK, ft.size - 2)
    d.text((36 * S, 112 * S), 'THE ACCOUNTABILITY', font=ft, fill=cream, anchor='lt')
    # SINK in black, the needle standing in for the I
    fs = font(FBLACK, 360 * S)
    base_y = 676 * S
    gap = 104 * S
    x = 30 * S
    pos = {}
    for ch in 'S_NK':
        if ch == '_':
            pos['needle'] = x + gap / 2; x += gap
            continue
        d.text((x, base_y), ch, font=fs, fill=ink, anchor='ls')
        x += fs.getlength(ch) + 4 * S
    cap = -fs.getbbox('N', anchor='ls')[1]
    cv = C.Canvas(W, H, bg=np_img(c0))
    top = 236 * S                          # needle eye just under the title line
    nh = base_y + 6 * S - top
    pal = {'needle': '#f6ecd6', 'needle_dark': '#b9ad94', 'camel': '#17120f', 'camel_dark': '#17120f',
           'camel_light': '#17120f', 'load': '#17120f', 'load2': '#f2b705', 'rope': '#17120f',
           'ink': '#17120f', 'bag': '#f2b705', 'bag_dark': '#c98a05'}
    C.render(cv, C.needle(pos['needle'], top + nh / 2, nh, eye=0.11), 'cutout', (1.0, 0.0, 0.0), t=1.0, pal=pal)
    cam = C.camel(0.35, load=3, blink=0.0)
    for p in cam:   # mirror: the camel faces left, toward the needle
        if p.geom is not None:
            p.geom = [np.column_stack([1000 - C.A(g)[:, 0], C.A(g)[:, 1]]) for g in p.geom] if isinstance(p.geom, list) \
                else np.column_stack([1000 - C.A(p.geom)[:, 0], C.A(p.geom)[:, 1]])
    cs = 0.50 * S
    # camel box ~ (0..1000 mirrored, 140..900): stand it right of the K, feet above the badge zone
    C.render(cv, C.place(cam, 1270 * S - 1000 * cs + 150 * cs, 584 * S - 900 * cs, cs), 'cutout', (1.0, 0.0, 0.0), t=1.0, pal=pal)
    return from_np(cv.rgb).convert('RGBA')


# =====================================================================================
# F. DOWN THE DRAIN: the 13 films spiral into the sink
# =====================================================================================
def V_F():
    parts = C.sink(0.6, swirl=1.0, things=())
    s = H / 690.0
    dcx, dcy = 500.0, 430.0
    cx, cy = 770 * S, 372 * S
    tx, ty = cx - dcx * s, cy - dcy * s
    pal = {'counter': '#ff4f9a', 'counter_dark': '#c22a6e'}
    cv = cast_render(parts, (s, tx, ty), paper('#ff4f9a'), pal=pal)
    c = from_np(vignette_np(cv.rgb, 0.25, 0.62, 0.5)).convert('RGBA')
    # a log spiral into the drain: film 1 outermost (top right), film 13 nearly gone
    n = len(HEROES)
    tiles = []
    for i in range(n):
        u = i / (n - 1)
        th = -1.0 + u * 2.9 * math.pi
        r = 400 * S * math.exp(-2.3 * u) + 10 * S
        tw = int((250 - 190 * u ** 0.7) * S)
        x = cx + r * math.cos(th) * 1.0; y = cy + r * 0.74 * math.sin(th)
        rot = -math.degrees(th) - 90 - 12
        tiles.append((i, x, y, tw, rot, u))
    for i, x, y, tw, rot, u in reversed(tiles):
        th_ = int(tw * 9 / 16)
        im = hero(i, tw, th_).convert('RGBA')
        b = max(3, int(tw * 0.045))
        fr = Image.new('RGBA', (tw + 2 * b, th_ + 2 * b), (250, 248, 240, 255))
        fr.paste(im, (b, b))
        if u > 0.55:   # the inner ones darken as they go under
            k = (u - 0.55) / 0.45
            fr = Image.composite(Image.blend(fr, Image.new('RGBA', fr.size, (20, 40, 60, 255)), 0.55 * k), fr, fr.split()[3])
        fr = fr.rotate(rot, expand=True, resample=Image.BICUBIC)
        shd = Image.new('RGBA', fr.size, (0, 0, 0, 0))
        shd.putalpha(fr.split()[3].point(lambda v: int(v * 0.5)))
        shd = shd.filter(ImageFilter.GaussianBlur(5 * S))
        px, py = int(x - fr.width / 2), int(y - fr.height / 2)
        c.alpha_composite(shd, (px + 5 * S, py + 8 * S))
        c.alpha_composite(fr, (px, py))
    vort = radial(H, W, cx / W, cy / H, 0.12) ** 1.2
    vm = Image.fromarray((np.clip(vort * 1.6, 0, 1) * 235).astype(np.uint8))
    dark = Image.new('RGBA', c.size, (10, 18, 26, 255)); dark.putalpha(vm)
    c.alpha_composite(dark)
    text_block(c, ["NOBODY'S", 'FAULT.'], 34, 704, 128, (255, 255, 255), anchor_bottom=True, max_w=560,
               leading=0.88)
    return c


VARIANTS = {
    'A': ('A-lenses', V_A, "his lenses fill the frame, the workers reflected in them: YOU'RE THE DIVIDEND."),
    'B': ('B-burner', V_B, 'the frog boils smiling while his hand holds the knob on high: WHO TURNED IT UP?'),
    'C': ('C-grid', V_C, 'all 13 films as a staggered wall on vault-yellow: 13 FILMS. ONE CUT.'),
    'D': ('D-shadow', V_D, "his giant shadow over the line of workers, lenses glinting: WHO'S RESPONSIBLE?"),
    'E': ('E-poster', V_E, 'Saul-Bass paper cut, the needle is the I in SINK and the money camel waits: the album title'),
    'F': ('F-drain', V_F, "the 13 films spiral down the sink's drain: NOBODY'S FAULT."),
}


def compare(paths, labels):
    """Each thumbnail at 168x94 and 320x180 on YouTube white (#fff) and dark (#0f0f0f)."""
    ims = [Image.open(p).convert('RGB') for p in paths]
    pad = 18
    fl = font(FBOLD, 15)
    blocks = []
    for bg, fg, nm in (((255, 255, 255), (15, 15, 15), 'white'), ((15, 15, 15), (241, 241, 241), 'dark')):
        for (w, h) in ((168, 94), (320, 180)):
            cols = len(ims)
            R = Image.new('RGB', (len(ims) * (320 + pad) + pad, h + 22 + 2 * pad + 22), bg)
            d = ImageDraw.Draw(R)
            d.text((pad, 4), f'{w}x{h} on {nm}', font=fl, fill=fg)
            for i, im in enumerate(ims):
                x = pad + i * (320 + pad); y = 22 + pad
                R.paste(im.resize((w, h), Image.LANCZOS), (x, y))
                d.text((x, y + h + 4), labels[i][:22], font=fl, fill=fg)
            blocks.append(R)
    Wd = max(b.width for b in blocks)
    sheet = Image.new('RGB', (Wd, sum(b.height for b in blocks)), (128, 128, 128))
    y = 0
    for b in blocks:
        sheet.paste(b, (0, y)); y += b.height
    out = os.path.join(OUT, 'compare.jpg')
    sheet.save(out, quality=90)
    return out


def main():
    want = [a.upper() for a in sys.argv[1:]] or list(VARIANTS)
    for k in want:
        name, fn, _ = VARIANTS[k]
        c = fn()
        brand(c)
        p = os.path.join(OUT, f'{name}.jpg')
        finish(c, p)
        print('wrote', p, os.path.getsize(p))
    paths, labels = [], []
    for k, (name, _, _) in VARIANTS.items():
        p = os.path.join(OUT, f'{name}.jpg')
        if os.path.exists(p):
            paths.append(p); labels.append(name)
    old = os.path.join(REL, 'thumbs', '00-longcut.jpg')
    if os.path.exists(old):
        paths.append(old); labels.append('old 00-longcut')
    print('wrote', compare(paths, labels))


if __name__ == '__main__':
    main()
