"""REEL for film 10 "The Unaccountability Machine (1)": 187.695-245.234 s of the master (57.54 s).
Epitaph passage: three gilded proposals -> "No." -> the quiet -> HERE LIES x3 cut into bare stone ->
"Ev-ev-everybody needs a puppet show" -> the strung puppet theatre and the machine that keeps running.
Cut times are measured onsets (reel/measure.py -> reel/measure.json) and ASR word starts; see REEL.md.
usage: python3 -I reel/reel.py [--preview N]  (writes reel/out/reel.mp4)"""
import os, sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); ROOT = os.path.dirname(FILM)
sys.path.insert(0, os.path.join(ROOT, 'sweep'))
import harness as H  # noqa: E402

W, HH, FPS = 1280, 720, 24
T0, T1 = 187.695, 245.234          # both measured onsets (strength 0.95 and 0.59)
DUR = T1 - T0
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
SERIFB = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'
RNG = np.random.default_rng(10)

# ---------------------------------------------------------------- archive (candidate, rights unchecked)
SRC = {  # key: (query already searched via harness.search, index, expected id prefix)
    'gears':   ('machine gears turning factory', 3, '8794dc91'),   # Precisely So (Part II) 1937
    'conveyor': ('machine gears turning factory', 7, 'affa540b'),  # Precisely So (Part II) 1937
    'biggear': ('machine gears turning factory', 6, '017608b3'),   # Master Hands
    'rail':    ('freight trains in a rail yard railroad floor', 0, '87ac8277'),  # This Is My Railroad 1940
    'carver':  ('stone carver chiseling gravestone', 0, '3be2143b'),  # Indie-materiaal Willy Mullens 1926
    'garden':  ('cemetery headstones', 0, 'd4d951cf'),            # Het crematorium Westerveld 1925
    'garden2': ('cemetery headstones', 3, '55677429'),            # same
    'ages':    ('marionettes dancing on strings', 2, '6e70452c'),  # Medicus WF 1939 reel 5 "Seven Ages of Man"
    'tower':   ('cutaway view of an apartment building with many rooms maquette reference', 5, '2544cf7c'),
    'curtain': ('puppet theater stage curtain', 2, '9494a434'),   # Medicus WF 1939 reel 3 pt II
    'stage':   ('puppet theater stage curtain', 4, '3d112400'),   # Medicus WF 1939 reel 5 pt I (Pegasus)
    'stage2':  ('puppet theater stage curtain', 0, '016b2487'),   # Medicus WF 1939 reel 3 pt II
    'acro':    ('marionette strings puppeteer hands', 3, 'a0786004'),  # Berlin: Symphony of a Great City 1927
}
_CL = {}
def footage(key):
    if key not in _CL:
        q, i, pre = SRC[key]
        for qq in (q, None):  # the query's own hit list, else the film's shortlist
            ps = H.plates('10', qq)
            j = next((j for j, h in enumerate(ps) if h['id'].startswith(pre)), None)
            if j is not None: break
        assert j is not None, key
        _CL[key] = (np.stack(H.clip('10', j, query=qq, w=320, h=240)), ps[j])
    return _CL[key][0]

# ---------------------------------------------------------------- stone + carving
SW, SH = 1700, 960
def _noise(h, w, scale, rng):
    s = rng.standard_normal((h // scale + 2, w // scale + 2)).astype(np.float32)
    im = Image.fromarray(((s - s.min()) / (np.ptp(s) + 1e-6) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255.0

def make_stone():
    rng = np.random.default_rng(3)
    base = sum(_noise(SH, SW, s, rng) * a for s, a in [(240, .45), (80, .3), (20, .15), (4, .1)])
    speck = rng.random((SH, SW)).astype(np.float32)
    g = 0.30 + 0.22 * base
    g = np.where(speck > .992, g + .25, g); g = np.where(speck < .006, g - .15, g)
    rgb = np.stack([g * 1.02, g * 1.0, g * 0.95], -1)
    return np.clip(rgb, 0, 1)
STONE = make_stone()

def text_mask(lines, size, y0, gap=1.15, font=SERIFB, track=0.12):
    m = Image.new('L', (SW, SH), 0); d = ImageDraw.Draw(m); f = ImageFont.truetype(font, size)
    y = y0
    for ln in lines:
        if ln == '__':  # the empty name line: a scored rule, nothing written on it
            d.rectangle([SW // 2 - 360, y + size * .55, SW // 2 + 360, y + size * .55 + 7], fill=255)
            y += size * gap; continue
        ws = [d.textlength(c, font=f) for c in ln]; tw = sum(ws) + track * size * (len(ln) - 1)
        x = SW / 2 - tw / 2
        for c, cw in zip(ln, ws):
            d.text((x, y), c, font=f, fill=255); x += cw + track * size
        y += size * gap
    return np.asarray(m, np.float32) / 255.0

def carve(mask, depth=1.0):
    """V-cut letters: height from blurred mask, lit from upper left."""
    hm = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    gy, gx = np.gradient(hm)
    shade = (-gx * 1.0 - gy * 1.0) * 9 * depth
    return hm, shade

EPI = {  # the lyric of record (190.86-197.60 s), offered as gilt, then scraped off at "No."
    'inv': text_mask(['GREAT', 'INVESTOR'], 190, 250),
    'fin': text_mask(['FINANCIAL', 'INNOVATOR'], 170, 260),
    'leg': text_mask(['LEGENDARY', 'CAPITAL', 'ALLOCATOR'], 140, 210),
}
EPI_C = {k: carve(v, .6) for k, v in EPI.items()}
_rm = np.maximum(np.maximum(EPI['inv'], EPI['fin']), EPI['leg'])
RESIDUE = carve(_rm, .3)  # what the scrape left: a smear of all three proposals
LIES = text_mask(['HERE LIES', '__'], 175, 250, gap=1.5)
LIES_C = carve(LIES, 1.0)

def stone_frame(lt, light, text=None, gild=0.0, scrape=None, carve_amt=1.0, glint=None, chips=0.0):
    """lt: local time; light: raking light position 0..1 (moves across); returns SHxSWx3 float."""
    img = STONE.copy()
    yy = np.linspace(0, 1, SH)[:, None]; xx = np.linspace(0, 1, SW)[None, :]
    lx = -0.3 + 1.6 * light
    rake = np.exp(-((xx - lx) ** 2) / 0.18 - ((yy - 0.35) ** 2) / 0.6)
    img *= (0.35 + 0.95 * rake)[..., None]
    if text is not None:
        hm, shade = text
        hm = hm * carve_amt
        if scrape is not None:  # a horizontal smear wipes the gilt off left->right
            keep = (xx > scrape).astype(np.float32)
            hm = hm * keep; shade = shade * keep
        cut = (1 - 0.55 * hm[..., None]) + (shade * carve_amt)[..., None] * (0.4 + rake[..., None])
        img = img * cut
        if gild > 0:
            gold = np.array([1.0, 0.76, 0.33])
            sheen = 0.55 + 0.45 * np.sin(xx * 9 + lt * 2.2 + yy * 4)
            if glint is not None:
                sheen = sheen + 1.6 * np.exp(-((xx + yy * .4 - glint) ** 2) / 0.004)
            a = (np.clip(hm * 1.6, 0, 1) * gild)[..., None]
            img = img * (1 - a) + a * gold * (0.45 + 0.55 * sheen[..., None]) * (0.6 + 0.6 * rake[..., None])
    return np.clip(img, 0, 1.4)

# ---------------------------------------------------------------- camera + grade
def cam_crop(src, z, cx, cy, out=(W, HH)):
    """src HxWx3 (uint8 or float). zoom z>=1 relative to cover-crop; centre in 0..1."""
    h, w = src.shape[:2]
    ar = out[0] / out[1]
    cw = min(w, h * ar) / z; ch = cw / ar
    x0 = np.clip(cx * w - cw / 2, 0, w - cw); y0 = np.clip(cy * h - ch / 2, 0, h - ch)
    if src.dtype != np.uint8:
        src = (np.clip(src, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(src).resize(out, Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    return np.asarray(im, np.float32) / 255.0

GRAIN = [RNG.normal(0, 1, (HH // 2, W // 2)).astype(np.float32) for _ in range(6)]
VY = np.linspace(-1, 1, HH)[:, None]; VX = np.linspace(-1, 1, W)[None, :]
VIG = np.clip(1 - 0.38 * (VX ** 2 * 0.8 + VY ** 2) ** 1.3, 0, 1)[..., None]

def grade(f, fi, warm=0.0, bw=False, gain=1.0, grain=0.02, flicker=0.03):
    if bw:
        l = f.mean(-1, keepdims=True); f = l * np.array([1.06, 1.0, 0.88])  # silver-sepia
    if warm:
        f = f * np.array([1 + warm * .12, 1 + warm * .02, 1 - warm * .14])
    fl = 1 + flicker * math.sin(fi * 2.7) * math.sin(fi * 0.71)
    g = np.repeat(np.repeat(GRAIN[(fi // 2) % 6], 2, 0), 2, 1)[..., None]
    f = f * gain * fl * VIG + grain * g
    f = np.clip(f, 0, 1)
    f = f ** 0.95
    return f

def unsharp(f):
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2)), np.float32) / 255

# ---------------------------------------------------------------- shot list (song seconds)
# Each shot: (t_start, key, src_offset_s, z0, z1, (cx0,cy0), (cx1,cy1), grade kwargs)
SHOTS = [
    (187.695, 'gears',   26.0, 1.15, 1.45, (.5, .5), (.55, .45), dict(bw=True)),
    (188.485, 'biggear',  1.5, 1.10, 1.35, (.5, .5), (.45, .5), dict(bw=True)),
    (189.251, 'rail',     0.5, 1.05, 1.30, (.4, .55), (.6, .5), dict(bw=True)),
    (190.860, 'carver',   2.0, 1.55, 1.75, (.5, .72), (.5, .70), dict(bw=True)),   # "What should we write?"
    (192.362, 'STONE_EPI', 0, 1.0, 1.0, None, None, {}),                            # three gilt epitaphs, "No."
    (198.562, 'garden',   3.0, 1.10, 1.35, (.4, .55), (.6, .55), dict(bw=True, gain=.85)),
    (200.118, 'stage2',  20.0, 1.60, 1.35, (.5, .55), (.5, .55), dict(gain=.75)),  # far off, the stage waits
    (202.277, 'ages',     2.0, 1.10, 1.45, (.5, .55), (.5, .40), dict(warm=.45)),   # "organizational configuration"
    (204.808, 'conveyor', 11.0, 1.10, 1.35, (.45, .5), (.6, .5), dict(bw=True)),
    (206.364, 'carver',   6.0, 1.45, 1.80, (.5, .70), (.47, .72), dict(bw=True)),  # "a more accurate inscription"
    (211.008, 'garden2',  2.0, 1.05, 1.30, (.45, .55), (.55, .5), dict(bw=True, gain=.8)),  # the quiet: stones in a garden
    (212.564, 'STONE_BLANK', 0, 1.0, 1.0, None, None, {}),                          # bare stone, gilt residue, light rising
    (215.675, 'STONE_LIES1', 0, 1.0, 1.0, None, None, {}),                          # H1
    (216.465, 'ages',    10.0, 1.30, 1.55, (.5, .6), (.5, .45), dict(warm=.45)),
    (217.246, 'STONE_LIES2', 0, 1.0, 1.0, None, None, {}),                          # H2
    (218.802, 'acro',     0.5, 1.05, 1.25, (.5, .45), (.5, .55), dict(bw=True)),
    (220.342, 'STONE_LIES3', 0, 1.0, 1.0, None, None, {}),                          # H3
    (221.898, 'curtain',  0.3, 1.20, 1.75, (.5, .55), (.5, .6), dict(warm=.1)),    # "Ev-ev-everybody"
    (223.454, 'stage',    0.0, 1.30, 1.05, (.5, .55), (.5, .5), dict(warm=.05)),   # "...puppet show"
    (226.565, 'ages',     0.0, 1.00, 1.25, (.5, .5), (.5, .45), dict(warm=.45)),
    (228.121, 'stage2',   4.0, 1.25, 1.45, (.5, .55), (.55, .55), dict()),
    (229.677, 'gears',   36.0, 1.10, 1.40, (.5, .5), (.5, .5), dict(bw=True)),
    (231.232, 'ages',    15.5, 1.25, 1.55, (.5, .6), (.5, .5), dict(warm=.45)),
    (232.788, 'biggear',  0.5, 1.50, 1.65, (.30, .5), (.33, .5), dict(bw=True)),
    (234.344, 'stage',   10.0, 1.15, 1.40, (.5, .6), (.5, .55), dict(warm=.05)),
    (235.900, 'acro',     3.5, 1.05, 1.30, (.5, .4), (.5, .5), dict(bw=True)),
    (237.455, 'conveyor', 6.0, 1.10, 1.35, (.5, .5), (.6, .5), dict(bw=True)),
    (239.011, 'ages',    22.0, 1.20, 1.45, (.5, .55), (.5, .45), dict(warm=.45)),
    (240.567, 'stage2',  14.0, 1.25, 1.50, (.5, .55), (.5, .5), dict()),
    (242.123, 'stage',    1.5, 1.45, 1.10, (.5, .5), (.5, .5), dict(warm=.05)),
    (243.284, 'STONE_END', 0, 1.0, 1.0, None, None, {}),                            # HERE LIES lit by the show
]
EPI_T = [193.00, 194.36, 196.28]   # ASR word starts: "Great", "Financial", "Legendary"
NO_T = 197.88                      # ASR "No."
HITS = [193.918, 195.474, 197.029]  # onset peaks inside the epitaph line (0.64, 0.99, 0.77)
QUIET_TAPS = [212.564, 214.119]     # onsets in the -40..-48 dB quiet (0.95, 0.96 normalised)

def shot_at(t):
    k = max(i for i, s in enumerate(SHOTS) if s[0] <= t + 1e-9)
    end = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else T1
    return SHOTS[k], end

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def dust(f, lt, seed, n=260, strength=1.0):
    """chips burst from the cut and fall."""
    if lt < 0 or lt > 1.6: return f
    rng = np.random.default_rng(seed)
    x0 = rng.normal(W / 2, 260, n); y0 = rng.normal(HH * .42, 60, n)
    vx = rng.normal(0, 380, n); vy = rng.normal(-260, 220, n); sz = rng.uniform(1, 4, n)
    x = x0 + vx * lt; y = y0 + vy * lt + 0.5 * 1400 * lt * lt
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    a = max(0, 1 - lt / 1.6) * strength
    for xi, yi, s in zip(x, y, sz):
        if 0 <= xi < W and 0 <= yi < HH:
            c = int(200 * a + 40)
            d.ellipse([xi - s, yi - s, xi + s, yi + s], fill=(c, c - 8, c - 20))
    return np.asarray(im, np.float32) / 255

def stone_shot(kind, t, t_s, fi):
    lt = t - t_s
    if kind == 'STONE_EPI':
        k = sum(1 for e in EPI_T if t >= e) - 1
        if k < 0:
            img = stone_frame(lt, 0.15 + 0.1 * lt)
            z, cx, cy = 1.05 + .02 * lt, .5, .45
        else:
            key = ['inv', 'fin', 'leg'][k]; e0 = EPI_T[k]
            gild = ease((t - e0) / 0.35)
            hit = [h for h in HITS if h <= t]; glint = None
            if hit and t - hit[-1] < 0.8: glint = -0.3 + 2.0 * (t - hit[-1]) / 0.8
            scrape = None
            if t >= NO_T: scrape = -0.1 + (t - NO_T) / 0.45 * 1.2
            img = stone_frame(lt, 0.25 + 0.12 * lt, EPI_C[key], gild=gild, glint=glint, scrape=scrape,
                              carve_amt=0.6 + 0.4 * gild)
            # each epitaph a new framing (jump), slow drift inside it
            fr = [(1.12, .46, .42), (1.10, .5, .45), (1.05, .5, .44)][k]
            z = fr[0] + 0.03 * (t - e0); cx = fr[1] + 0.012 * (t - e0); cy = fr[2]
            if hit and t - hit[-1] < 0.12: z += 0.03  # punch on the onset
        f = cam_crop(img, z, cx, cy)
        if t >= NO_T:  # "No." the scrape flares and the gilt dust flies
            f = f + 0.35 * max(0, 1 - (t - NO_T) / 0.3)
            f = dust(f, t - NO_T, 7, n=200, strength=.8)
        return grade(f, fi, grain=.02)
    if kind == 'STONE_BLANK':
        light = 0.15 + 0.5 * ease(lt / 3.1)
        res = max(0.0, 0.35 - 0.25 * (t - QUIET_TAPS[1]) / 1.5) if t >= QUIET_TAPS[1] else 0.35
        img = stone_frame(lt, light, RESIDUE, gild=res, carve_amt=0.18)
        f = cam_crop(img, 1.0 + 0.06 * lt, .5, .45)
        for q in QUIET_TAPS:
            if 0 <= t - q < 0.9:
                f = dust(f, t - q, int(q * 10), n=40, strength=.6)
        return grade(f, fi, gain=0.75 + 0.35 * ease(lt / 3.1), grain=.03)
    if kind.startswith('STONE_LIES'):
        n = int(kind[-1])
        light = [0.35, 0.55, 0.7][n - 1] + 0.05 * lt
        img = stone_frame(lt, light, LIES_C, carve_amt=min(1.0, 0.7 + 0.15 * n))
        sh = max(0, 1 - lt / 0.25)
        jx, jy = RNG.normal(0, .006 * sh), RNG.normal(0, .006 * sh)
        z, cx, cy = [(1.08, .5, .42), (1.55, .42, .36), (1.0, .5, .45)][n - 1]
        z = z + (0.05 * lt if n != 3 else -0.0)
        if n == 3: z = 1.18 - 0.1 * ease(lt / 1.5)
        f = cam_crop(img, z, cx + jx, cy + jy)
        f = f + 0.45 * max(0, 1 - lt / 0.12)  # strike flash
        f = dust(f, lt, 100 + n, n=300)
        return grade(f, fi, grain=.022)
    if kind == 'STONE_END':
        # the bare inscription lit by the puppet show: the stage footage is reflected in the polished face
        img = stone_frame(lt, 0.5 + 0.1 * lt, LIES_C)
        f = cam_crop(img, 1.12 - 0.05 * lt, .5, .44)
        st = footage('stage'); sf = st[min(len(st) - 1, int((12 + lt) * FPS))]
        refl = cam_crop(sf, 1.0, .5, .5)
        f = f * (0.55 + 0.9 * refl)
        fade = ease((T1 - t) / 0.25) if T1 - t < 0.25 else 1.0
        return grade(f, fi, warm=.1, grain=.03) * fade
    raise KeyError(kind)

def frame(fi):
    t = T0 + fi / FPS
    (ts, key, off, z0, z1, c0, c1, gk), te = shot_at(t)
    if key.startswith('STONE'):
        return stone_shot(key, t, ts, fi)
    clipf = footage(key)
    u = (t - ts) / max(te - ts, 1e-3)
    idx = int((off + (t - ts)) * FPS) % len(clipf)
    z = z0 + (z1 - z0) * ease(u); cx = c0[0] + (c1[0] - c0[0]) * u; cy = c0[1] + (c1[1] - c0[1]) * u
    # gate weave
    cx += 0.003 * math.sin(fi * 1.3); cy += 0.003 * math.sin(fi * 0.9 + 1)
    f = cam_crop(clipf[idx], z, cx, cy)
    f = unsharp(f)
    lt = t - ts
    if lt < 0.06: f = f * 1.25  # one-frame exposure kick on every measured cut
    return grade(f, fi, **gk)

def frames(n=None):
    N = int(round(DUR * FPS)) if n is None else n
    for fi in range(N):
        yield (np.clip(frame(fi), 0, 1) * 255).astype(np.uint8)

if __name__ == '__main__':
    out = os.path.join(HERE, 'out', 'reel.mp4')
    if '--still' in sys.argv:  # render single frames for inspection: --still t1,t2,...
        ts = [float(x) for x in sys.argv[sys.argv.index('--still') + 1].split(',')]
        ims = [Image.fromarray((np.clip(frame(int(round((t - T0) * FPS))), 0, 1) * 255).astype(np.uint8)).resize((640, 360)) for t in ts]
        sheet = Image.new('RGB', (640 * 3, 360 * ((len(ims) + 2) // 3)))
        for i, im in enumerate(ims): sheet.paste(im, (640 * (i % 3), 360 * (i // 3)))
        sheet.save(os.path.join(HERE, 'out', 'stills.jpg')); sys.exit()
    raw = os.path.join(HERE, 'out', 'reel-crf.mp4')
    H.write_reel(frames(), raw, '10', T0, DUR)
    # size cap (<25 MB): re-encode the picture only at ~3 Mb/s; the AAC master excerpt is stream-copied untouched
    import subprocess
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', raw, '-c:v', 'libx264', '-preset', 'slow',
                    '-b:v', '2900k', '-maxrate', '3600k', '-bufsize', '7000k', '-pix_fmt', 'yuv420p',
                    '-c:a', 'copy', '-movflags', '+faststart', out], check=True)
    os.remove(raw)
    print(out, os.path.getsize(out) / 1e6, 'MB')
