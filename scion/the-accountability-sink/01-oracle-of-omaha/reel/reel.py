"""01 The Oracle of Omaha -- REEL.  Master 234.900 -> 284.955 s (hard cut), 1280x720, 24 fps.

Three ideas fused (from looks/LOOKS.md):
  A  hinged copperplates  -- moving archive footage re-engraved every frame as a copper plate;
                             plates swing down on hinges (deposit) and swing up past the lens (lift)
  B' the plate dissolves to the photograph it was engraved from (the little house, "Just")
  C  the dollar field     -- the house breaks into houses; the fortune is distributed, transferred,
                             perpetuated, accumulated -- 10^3 -> 10^4 -> 10^5 -> towards 10^6, cut short
Every time below is either an ASR word time (src/asr.json, word END times) or a librosa onset measured
from the master (see measure_onsets(); numbers quoted in REEL.md).  Archive = candidates, rights unchecked.
Run:  python3 reel/reel.py            (writes reel/out/reel.mp4)
      python3 reel/reel.py --still T  (one frame at master time T -> reel/out/still.png)
"""
import os, sys, json, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
sys.path.insert(0, os.path.join(FILM, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'sweep'))
from engrave import engrave  # the film's own code burin (src/engrave.py)

W, H, FPS = 1280, 720, 24
T0, T1 = 234.900, 284.955           # passage; T1 = master's last sample (hard cut)
DUR = T1 - T0
OUT = os.path.join(HERE, 'out'); CACHE = os.path.join(OUT, 'cache'); os.makedirs(CACHE, exist_ok=True)
FO = os.path.join(FILM, 'out'); NS = os.path.join(OUT, 'src')

# ---------------------------------------------------------------- sources (all candidate, rights unchecked)
SRC = {  # name: (file, start s in file, length s)
    'coins':    (f'{NS}/coins.mp4', 2.6, 2.9),      # Door to Heaven (1941)
    'dishrack': (f'{NS}/dishrack.mp4', 8.7, 2.6),   # A Film Mystery (Dreft ad, 1937) -- plates in a rack
    'vault':    (f'{NS}/vault.mp4', 5.8, 4.0),      # Twenty-Four Hours of Progress (1950) -- vault door
    'coins2':   (f'{NS}/coins2.mp4', 0.0, 2.6),     # Golden Gate City (n.d.)
    'grain':    (f'{FO}/8070ee80-7f1e-5ad8-8ea6-a3227155a815.mp4', 0.3, 4.7),   # American Frontier (1953)
    'wheat':    (f'{NS}/wheat.mp4', 0.5, 4.5),      # Luther Burbank (ca. 1917)
    'house':    (f'{FO}/2829a4c6-8860-5ed1-8075-cdc45654d31b.mp4', 5.3, 6.5),   # Boulder Dam (1931)
    'barn':     (f'{FO}/600f0eb3-15ff-5c2b-91d0-a50394708cf4.mp4', 12.3, 9.4),  # (Gilmore Bros reel) barn
    'elevator': (f'{FO}/bdcf0d5c-a998-527f-8c63-8a5a1d0cb2bb.mp4', 0.0, 4.9),   # Big Trains Rolling (1955)
    'factory':  (f'{FO}/599b1a2e-2db9-5559-a652-c28e602bb11a.mp4', 0.0, 6.1),   # Cities How They Grow (1952)
    'pylons':   (f'{FO}/c2682a79-b54a-5e92-ac4e-505f18acb538.mp4', 0.0, 3.5),   # Principles of Electricity (1945)
    'rail':     (f'{FO}/f0fa9f44-3b22-57b1-a9c8-6a56833b407a.mp4', 0.0, 9.5),   # The Big Train (1950) boxcars
    'street':   (f'{FO}/6978baee-c0ad-50fa-ae18-7fd0c628b1f8.mp4', 3.0, 8.0),   # (Family Life 1949 reel) street
    'yard':     (f'{FO}/f0fa9f44-3b22-57b1-a9c8-6a56833b407a.mp4', 14.2, 6.4),  # The Big Train -- aerial yard
    'city':     (f'{FO}/0c0f4cbf-b7fa-56fd-9cff-3abdb18c416e.mp4', 7.0, 2.6),   # California Is Climate (1958)
}


@functools.lru_cache(None)
def frames(name):
    """gray float32 (n,h,w) at 24 fps, 3 % edge junk trimmed. cached as npy."""
    fn, a, L = SRC[name]
    npy = f'{CACHE}/{name}.npy'
    if not os.path.exists(npy):
        w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                    'stream=width,height', '-of', 'csv=p=0', fn], capture_output=True, text=True).stdout.split(',')[:2])
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-i', fn, '-t', str(L), '-vf',
                              'fps=24,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
        n = len(raw) // (w * h)
        arr = np.frombuffer(raw[:n * w * h], np.uint8).reshape(n, h, w)
        my, mx = int(0.03 * h), int(0.03 * w)
        np.save(npy, arr[:, my:h - my, mx:w - mx])
    return np.load(npy, mmap_mode='r')


def src_gray(name, lt, cx=0.5, cy=0.5, zoom=1.0, speed=1.0, ow=W, oh=H):
    """frame of `name` at local time lt (s), through a camera window (centre cx,cy in [0,1], zoom>=1).
    Sub-frame time is blended, so slowed footage still moves smoothly."""
    F = frames(name); n = len(F)
    x = max(0.0, lt * speed * FPS)
    i = int(x); f = x - i
    i0, i1 = min(i, n - 1), min(i + 1, n - 1)
    g = (F[i0].astype(np.float32) * (1 - f) + F[i1].astype(np.float32) * f) / 255.0
    h, w = g.shape
    bw = min(w, h * 16 / 9); bh = bw * 9 / 16
    cw, ch = bw / zoom, bh / zoom
    x0 = np.clip(cx * w - cw / 2, 0, w - cw); y0 = np.clip(cy * h - ch / 2, 0, h - ch)
    im = Image.fromarray(g).transform((ow, oh), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)
    return np.asarray(im, np.float32)


# ---------------------------------------------------------------- materials
_rng = np.random.default_rng(7)
_BRUSH = np.asarray(Image.fromarray((_rng.random((H, W)) * 255).astype(np.uint8)).filter(
    ImageFilter.GaussianBlur(0.7)), np.float32) / 255.0
_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)
_VIG = np.clip(1.0 - 0.55 * (((_XX / W - 0.5) * 1.5) ** 2 + ((_YY / H - 0.5) * 1.7) ** 2), 0, 1)


def light_field(t, lp=0.0, level=1.0):
    """polished copper under a raking light that travels (lp shifts it); level dims everything."""
    s = 0.62 + 0.38 * np.cos((_XX / W - 0.25 - 0.18 * np.sin(t * 0.37) - lp) * 2.4 + (_YY / H) * 1.3)
    return (s * _VIG ** 0.6 + 0.06 * (_BRUSH - 0.5)) * level


def copper(ink, t, lp=0.0, level=1.0, flash=0.0):
    s = light_field(t, lp, level)[..., None]
    base = s * np.array([0.86, 0.50, 0.31], np.float32) + flash * np.array([0.5, 0.36, 0.22], np.float32)
    inc = np.array([0.07, 0.04, 0.035], np.float32) * (0.6 + 0.4 * s)
    k = ink[..., None]
    return np.clip(base * (1 - k) + inc * k, 0, 1)


def engraved(name, lt, t, cam, angle=18.0, period=6.5, lp=0.0, level=1.0, flash=0.0, speed=1.0):
    g = src_gray(name, lt, *cam, speed=speed)
    return copper(engrave(g, angle=angle, period=period, warp=3.0), t, lp, level, flash)


def sepia_photo(name, lt, cam, t, level=1.0, speed=1.0):
    g = src_gray(name, lt, *cam, speed=speed)
    lo, hi = np.percentile(g, 1), np.percentile(g, 99.5)
    g = np.clip((g - lo) / max(1e-3, hi - lo), 0, 1) ** 1.1
    grain = (np.random.default_rng(int(t * 24)).random((H, W)).astype(np.float32) - 0.5) * 0.06
    g = np.clip(g + grain, 0, 1) * (0.55 + 0.45 * _VIG)
    rgb = np.stack([g * 0.98 + 0.02, g * 0.80 + 0.03, g * 0.58 + 0.03], -1)
    return np.clip(rgb * level, 0, 1)


def ease(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)


def pulse(t, hits, decay=0.35):
    """sum of exponential accents after each measured onset."""
    v = 0.0
    for h_, a in hits:
        if t >= h_: v += a * np.exp(-(t - h_) / decay)
    return v


def lin(t, a, b, va, vb): return va + (vb - va) * float(np.clip((t - a) / (b - a), 0, 1))


# ---------------------------------------------------------------- hinge geometry (look A)
def hinge_quad(theta, side, D=3.2):
    """screen corners of a W x H plate rotated by theta (deg) about one edge toward the lens."""
    th = np.deg2rad(theta)
    P = np.array([[0, 0], [W, 0], [W, H], [0, H]], np.float64)
    out = []
    for x, y in P:
        if side == 'top':    d = y;      X, Y, Z = x, d * np.cos(th), -d * np.sin(th)
        elif side == 'bottom': d = H - y; X, Y, Z = x, H - d * np.cos(th), -d * np.sin(th)
        elif side == 'left': d = x;      X, Y, Z = d * np.cos(th), y, -d * np.sin(th)
        else:                d = W - x;  X, Y, Z = W - d * np.cos(th), y, -d * np.sin(th)
        Dz = D * H
        s = Dz / max(Dz + Z, 0.08 * Dz)
        out.append((W / 2 + (X - W / 2) * s, H / 2 + (Y - H / 2) * s))
    return out


def persp_coeffs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A), np.array(b))


def overlay_hinged(base, plate, theta, side):
    """composite `plate` (HxWx3 float) swung by theta about `side` over `base`."""
    if theta >= 179: return base
    quad = hinge_quad(theta, side)
    c = persp_coeffs(quad, [(0, 0), (W, 0), (W, H), (0, H)])
    shade = np.cos(np.deg2rad(theta))
    if theta > 90:   # we see the back of the plate: unpolished, dark copper
        pim = np.ones((H, W, 3), np.float32) * np.array([0.22, 0.12, 0.08], np.float32) * (0.5 + 0.5 * _BRUSH[..., None])
        shade = -shade * 0.8 + 0.2
    else:
        pim = plate * (0.35 + 0.65 * shade) + 0.25 * (1 - shade) * np.array([0.9, 0.55, 0.3], np.float32) * (theta > 30)
    im = Image.fromarray((np.clip(pim, 0, 1) * 255).astype(np.uint8)).transform(
        (W, H), Image.PERSPECTIVE, tuple(c), Image.BILINEAR)
    m = Image.new('L', (W, H), 255).transform((W, H), Image.PERSPECTIVE, tuple(c), Image.BILINEAR)
    m = np.asarray(m, np.float32)[..., None] / 255.0
    # the swinging plate takes light off the plate beneath (shadow grows as it closes)
    occl = 1.0 - 0.55 * max(0.0, 1 - theta / 100.0)
    base = base * occl
    return base * (1 - m) + np.asarray(im, np.float32) / 255.0 * m


# ---------------------------------------------------------------- the stack (measured times)
# deposits land on measured beats in the post-"made." gap (beat_times, src/beatgrids.json);
# lifts start on the measured onset of each "not" and finish at the ASR end of its noun.
STACK = [  # name, land, lift_start, lift_end, hinge side, engraving angle, camera(cx,cy,z0,z1)
    ('house',    244.872, 262.984, None,    'top',    14, (0.5, 0.5, 1.0, 1.3)),
    ('barn',     250.288, 262.984, 263.38,  'bottom', -22, (0.42, 0.5, 1.0, 1.7)),
    ('elevator', 250.868, 256.436, 257.08,  'left',   8, (0.45, 0.5, 1.0, 1.2)),
    ('factory',  251.426, 255.681, 256.24,  'right',  -35, (0.5, 0.55, 1.0, 1.15)),
    ('pylons',   251.960, 254.602, 255.36,  'top',    30, (0.5, 0.5, 1.0, 1.2)),
    ('rail',     252.489, 253.835, 254.58,  'left',   -12, (0.5, 0.5, 1.0, 1.25)),
]
FALL = 0.42
HOUSE_CY = 0.5


def house_lt(t):   # after "house" (263.38) the footage runs at 0.6x: a car pulls up, the house waits
    return 0.6 + max(0.0, t - 263.0) * 0.6


def house_z(t):    # slow push on the little house from "house" to "your fortune"
    return lin(t, 263.38, 272.5, 1.15, 1.75)
SPEED = {'house': 0.85, 'barn': 0.7, 'elevator': 0.7, 'factory': 1.0, 'pylons': 0.85, 'rail': 1.0}


def plate_state(t, land, ls, le):
    """theta (deg) of a plate at time t; None = absent."""
    if t < land - FALL: return None
    if t < land:  # falls under gravity onto the press
        u = (t - (land - FALL)) / FALL
        return 96 * (1 - u * u)
    if le is None or t < ls:
        d = t - land  # tiny bounce after landing
        return max(0.0, 3.5 * np.exp(-d * 9) * abs(np.sin(d * 28))) if d < 0.6 else 0.0
    if t < le:
        u = (t - ls) / (le - ls)
        return 178 * ease(u) ** 1.3
    return None


BEATS_LAND = [s[1] for s in STACK]
REBITE = [245.662, 246.625, 248.123, 249.017]  # measured onsets under "$31,500 ... documentary"


def render_stack(t):
    states = [(s, plate_state(t, s[1], s[2], s[3])) for s in STACK]
    vis = [(s, th) for s, th in states if th is not None]
    # base = top-most plate that is flat; moving plates drawn over it
    bi = 0
    for i in range(len(vis)):
        if vis[i][1] <= 4: bi = i
    def draw(s, flash=0.0):
        name, land, ls, le, side, ang, (cx, cy, z0, z1) = s
        lt = (t - (land - FALL)) * SPEED[name]
        z = lin(t, land - FALL, (le or 272.0), z0, z1)
        if name == 'house':
            k = sum(1 for r in REBITE if t >= r)
            ang = ang + [0, 24, -18, 40, -30][k]
            lt = (t - 244.872) * 0.5 if t < 252 else house_lt(t)  # the car arrives only after 'Just'
        return engraved(name, lt, t, (cx, cy, z), angle=ang, period=6.5, flash=flash,
                        lp=0.15 * np.sin(t * 0.5 + land))
    fl = pulse(t, [(b, 0.25) for b in BEATS_LAND] + [(r, 0.18) for r in REBITE] + [(255.101, 0.22), (259.338, 0.3)], 0.3)
    base = draw(vis[bi][0], fl)
    for s, th in vis[bi + 1:]:
        base = overlay_hinged(base, draw(s, 0), th, s[4])
    # landing shake (measured beats)
    sh = sum(np.exp(-(t - b) * 14) for b in BEATS_LAND if 0 <= t - b < 0.4)
    return base, sh


# ---------------------------------------------------------------- the dollar field (look C)
HOUSE_GLYPH = {}


def glyph(s):
    s = int(s)
    if s not in HOUSE_GLYPH:
        im = Image.new('L', (s * 4, s * 4), 0); d = ImageDraw.Draw(im)
        S = s * 4
        d.polygon([(S * 0.08, S * 0.48), (S * 0.5, S * 0.08), (S * 0.92, S * 0.48)], fill=255)
        d.rectangle([S * 0.18, S * 0.46, S * 0.82, S * 0.92], fill=255)
        d.rectangle([S * 0.44, S * 0.64, S * 0.58, S * 0.92], fill=60)
        HOUSE_GLYPH[s] = np.asarray(im.resize((s, s), Image.LANCZOS), np.float32) / 255.0
    return HOUSE_GLYPH[s]


NMAX = 700_000
_g = np.random.default_rng(1958)
U = _g.random((NMAX, 4)).astype(np.float32)   # fixed identity of each house: (u1,u2) quantiles, jitter


def sample(dens, n):
    """inverse-CDF sampling with fixed per-house quantiles -> identity is kept across pictures."""
    h, w = dens.shape
    d = dens + 1e-6
    cx = np.cumsum(d.sum(0)); cx /= cx[-1]
    u1, u2 = U[:n, 0], U[:n, 1]
    col = np.minimum(np.searchsorted(cx, u1), w - 1)
    cy = np.cumsum(d, 0); cy /= cy[-1:, :]
    order = np.argsort(col, kind='stable'); y = np.empty(n, np.float32)
    starts = np.searchsorted(col[order], np.arange(w + 1))
    for c in range(w):
        a, b = starts[c], starts[c + 1]
        if a < b:
            idx = order[a:b]; y[idx] = np.searchsorted(cy[:, c], u2[idx])
    x = (col + U[:n, 2]) / w * W; y = (np.minimum(y, h - 1) + U[:n, 3]) / h * H
    return np.stack([x, y], 1)


def density(name, lt, cam, power=1.6, edge=0.0):
    g = src_gray(name, lt, *cam, ow=320, oh=180)
    lo, hi = np.percentile(g, 2), np.percentile(g, 98)
    g = np.clip((g - lo) / max(1e-3, hi - lo), 0, 1)
    d = g ** power
    if edge:
        gx = np.abs(np.diff(g, axis=1, prepend=g[:, :1])); gy = np.abs(np.diff(g, axis=0, prepend=g[:1]))
        d = d + edge * np.clip((gx + gy) * 4, 0, 1)
    return d


FIELD = [  # start (measured), n, target, cam, glyph size, power
    (271.70, 1_000,   'house',  (0.5, 0.42, 1.25), 13, 3.0),   # "Your fortune"  (word end 272.16)
    (272.945, 10_000, 'pylons', (0.5, 0.5, 1.0), 4, 2.0),     # onset .32 after "fortune" -> "distributed"
    (274.977, 100_000, 'yard',  (0.5, 0.5, 1.0), 2.0, 2.2),    # onset .44 -> "capital ... transferred"
    (276.881, 100_000, 'city',  (0.5, 0.5, 1.0), 2.0, 2.2),    # onset .67 -> "perpetual"
    (281.281, 640_000, 'grain', (0.5, 0.45, 1.05), 1.0, 1.3),  # onset .81 -> "accumulating ... do-" cut short
]
TRANS = [0.0, 0.9, 1.2, 1.0, 0.4]


def field_target(k, t):
    st, n, name, cam, gs, pw = FIELD[k]
    if name == 'house':
        lt = house_lt(t)
        g = src_gray(name, lt, 0.5, HOUSE_CY, house_z(271.7), ow=320, oh=180)
        lo, hi = np.percentile(g, 2), np.percentile(g, 98); g = np.clip((g - lo) / max(1e-3, hi - lo), 0, 1)
        gx = np.abs(np.diff(g, axis=1, prepend=g[:, :1])); gy = np.abs(np.diff(g, axis=0, prepend=g[:1]))
        return sample((1 - g) ** pw + 2.0 * np.clip((gx + gy) * 5, 0, 1) ** 2, n)
    if name == 'grain': lt = (t - 279.0) * 0.8
    else: lt = (t - st) * 0.9
    if name == 'pylons':  # the houses hang on the transmission lattice: dark steel against sky
        return sample((1.0 - density(name, lt, cam, 1.0)) ** 4 + 0.003, n)
    return sample(density(name, lt, cam, pw), n)


def render_field(t):
    k = max(i for i, f in enumerate(FIELD) if t >= f[0])
    st, n, name, cam, gs, pw = FIELD[k]
    tr = TRANS[k]
    u = ease((t - st) / tr) if tr > 0 else 1.0
    if k == 4:   # accumulation: count grows to the cut, never arrives
        n = int(100_000 + (n - 100_000) * ease((t - st) / (T1 - st)) ** 1.2)
    pos = field_target(k, t)[:n]
    size = gs
    if k > 0 and u < 1:
        pn = FIELD[k - 1][1]
        prev = field_target(k - 1, st)[:pn]
        parent = prev[np.arange(n) % pn]
        # scatter: every house leaves its parent's place, flung outward, and lands in the new picture
        c = np.array([W / 2, H / 2], np.float32)
        mid = parent + (parent - c) * 0.55 * np.sin(np.pi * u)
        pos = parent * (1 - u) + pos * u + (mid - parent) * (1 - abs(2 * u - 1)) * 0.6
        size = FIELD[k - 1][4] * (1 - u) + gs * u
    # camera: slow pull back inside each picture
    z = 1.0 + 0.08 * (1 - ease((t - st) / 2.5))
    pos = (pos - [W / 2, H / 2]) * z + [W / 2, H / 2]
    acc = np.zeros((H + 40, W + 40), np.float32)
    s = max(1, int(round(size)))
    gl = glyph(s) if s >= 3 else (np.ones((2, 2), np.float32) * 0.8 if size >= 1.6 else None)
    xi = np.floor(pos[:, 0]).astype(int) + 20; yi = np.floor(pos[:, 1]).astype(int) + 20
    ok = (xi > 2) & (yi > 2) & (xi < W + 40 - s - 2) & (yi < H + 40 - s - 2)
    xi, yi = xi[ok], yi[ok]
    if gl is not None:
        for (dy, dx) in zip(*np.nonzero(gl > 0.05)):
            np.add.at(acc, (yi + dy - s // 2, xi + dx - s // 2), gl[dy, dx])
        gain = 1.0
    else:
        np.add.at(acc, (yi, xi), 1.0)
        gain = min(1.2, 0.3 + size ** 2 * 0.9)
    # exposure: keep total ink near a constant coverage whatever the count / glyph size (no blow-outs mid-scatter)
    area = float((gl > 0.05).sum()) if gl is not None else 1.0
    gain *= float(np.clip(0.42 * W * H / (max(1, len(xi)) * area), 0.12, 1.3))
    acc = acc[20:-20, 20:-20] * gain
    v = 1 - np.exp(-acc * 2.2)
    L = light_field(t, 0.3 * np.sin(t * 0.8))
    glint = 0.75 + 0.6 * L
    flash = pulse(t, [(272.945, .35), (274.977, .35), (276.881, .45), (279.795, .3), (281.281, .5), (283.743, .4)], .3)
    gold = np.array([1.0, 0.72, 0.38], np.float32)
    ground = np.array([0.075, 0.045, 0.035], np.float32) * (0.4 + 0.6 * _VIG[..., None])
    img = ground + (v * glint * (1 + 0.45 * min(flash, 0.6)))[..., None] * gold
    return np.clip(img, 0, 1)


# ---------------------------------------------------------------- the opening (footage, engraved)
OPEN = [  # start (measured onset), name, local start, cam(cx,cy,z0,z1), angle, speed
    (T0,      'coins',    0.0, (0.5, 0.5, 1.0, 1.1), 20, 1.0),
    (235.503, 'dishrack', 0.0, (0.42, 0.55, 1.0, 1.22), -16, 1.0),  # "Same empty plate" (onset .61)
    (237.558, 'vault',    0.0, (0.47, 0.5, 1.25, 1.6), 12, 1.0),   # "Different tax bracket" (onset .46)
    (239.555, 'coins2',   0.0, (0.5, 0.5, 1.0, 1.2), -28, 1.0),    # onset .32
    (241.250, 'grain',    0.0, (0.5, 0.45, 1.25, 1.0), 6, 1.0),    # onset .42
    (243.479, 'wheat',    0.0, (0.3, 0.5, 1.15, 1.15), -20, 1.0),  # onset .48
]
OPEN_END = 244.872


def render_open(t):
    k = max(i for i, o in enumerate(OPEN) if t >= o[0])
    st, name, l0, (cx, cy, z0, z1), ang, sp = OPEN[k]
    en = OPEN[k + 1][0] if k + 1 < len(OPEN) else OPEN_END
    z = lin(t, st, en, z0, z1)
    if name == 'wheat': cx = lin(t, st, en, 0.3, 0.7)
    fl = pulse(t, [(o[0], 0.35) for o in OPEN[1:]] + [(236.629, .2), (238.301, .4), (243.479, .2)], 0.28)
    return engraved(name, l0 + (t - st), t, (cx, cy, z), angle=ang, period=6.5, flash=fl, speed=sp)


# ---------------------------------------------------------------- master timeline
def render(t):
    shake = 0.0
    if t < OPEN_END:
        img = render_open(t)
    elif t < 263.38:
        img, shake = render_stack(t)
    elif t < 271.70:
        # the little house: copper lines let go of the photograph they were cut from
        lt = house_lt(t)
        z = house_z(t)
        level = lin(t, 267.965, 270.0, 1.0, 0.42)          # "rest in peace" (onset .34 -> .59 at 268.464)
        cam = (0.5, HOUSE_CY, z)
        m = ease((t - 263.9) / 2.6)
        a = engraved('house', lt, t, cam, angle=14 + 40, level=level) if m < 1 else 0
        b = sepia_photo('house', lt, cam, t, level=level * 0.95) if m > 0 else 0
        img = a * (1 - m) + b * m
        if t < 263.6: img = img + pulse(t, [(263.228, 0.25)], 0.25)
    else:
        img = render_field(t)
        if t < 272.5:   # the photograph sinks into the plate as the houses rise out of it
            u = ease((t - 271.70) / 0.8)
            ph = sepia_photo('house', house_lt(t), (0.5, HOUSE_CY, house_z(t)), t, level=0.42)
            img = ph * (1 - u) + img * u
    img = np.clip(img, 0, 1)
    # handheld drift of the rostrum + landing shake
    dx = 3.0 * np.sin(t * 0.9) + 2.0 * np.sin(t * 2.3 + 1) + shake * 9 * np.sin(t * 90)
    dy = 2.0 * np.sin(t * 0.7 + 2) + shake * 7 * np.cos(t * 77)
    im = Image.fromarray((img * 255 + 0.5).astype(np.uint8))
    sc = 1.025
    im = im.transform((W, H), Image.AFFINE, (1 / sc, 0, (W - W / sc) / 2 - dx, 0, 1 / sc, (H - H / sc) / 2 - dy),
                      Image.BILINEAR)
    return np.asarray(im)


def frame_k(k): return render(T0 + k / FPS)


def measure_onsets():
    import librosa
    y, sr = librosa.load(f'{ROOT}/.masters/01.ogg', sr=22050, offset=T0 - 5, duration=DUR + 5)
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=256, units='time')
    st = env[librosa.time_to_frames(on, sr=sr, hop_length=256)] / env.max()
    return [(round(T0 - 5 + a, 3), round(float(b), 2)) for a, b in zip(on, st) if b > 0.25]


if __name__ == '__main__':
    if '--onsets' in sys.argv:
        print(json.dumps(measure_onsets())); sys.exit()
    for n in SRC: frames(n)
    if '--still' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--still') + 1].split(',')]
        for t in ts: Image.fromarray(render(t)).save(f'{OUT}/still_{t:.2f}.png')
        sys.exit()
    from multiprocessing import Pool
    from harness import write_reel
    N = int(round(DUR * FPS))
    with Pool(4) as p:
        write_reel(p.imap(frame_k, range(N), chunksize=4), f'{OUT}/reel_hq.mp4', '01', T0, DUR)
    # size pass: two-pass x264 to ~3.3 Mb/s; the muxed master excerpt is stream-copied, untouched
    hq, fin = f'{OUT}/reel_hq.mp4', f'{OUT}/reel.mp4'
    base = ['ffmpeg', '-v', 'error', '-y', '-i', hq, '-c:v', 'libx264', '-preset', 'slow', '-b:v', '3300k',
            '-pix_fmt', 'yuv420p', '-passlogfile', f'{OUT}/x264pass']
    subprocess.run(base + ['-pass', '1', '-an', '-f', 'mp4', '/dev/null'], check=True)
    subprocess.run(base + ['-pass', '2', '-c:a', 'copy', '-movflags', '+faststart', fin], check=True)
    print('wrote', N, 'frames', os.path.getsize(fin) / 1e6, 'MB')
