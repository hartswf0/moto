"""01 THE ORACLE OF OMAHA -- final film.  Whole song 0 -> 284.955 s (hard cut), 1280x720, 24 fps.

Medium (FINAL-BRIEF table, row 01): copper engraving + gold grain; palette copper/gold -> full colour
at the end.  Every archival shot is re-engraved at every frame by the film's own code burin
(../src/engrave.py) and printed on a metal plate whose patina names the stratum:
    copper  = the parable, land, grain, workers          gold   = money (vaults, mints, coins, gilded)
    steel   = offices, training films, the accounting    verd   = water, sink, flood, the moat
Colour enters in stages: first only inside the Oracle's lenses and the burner flame (act III-IV),
then as hand-tinting under the burin lines (act V-VI), and at "imagine evaluating the Roman
Empire" (263.9 s) the plate lets go and the film arrives in full colour.

The drawn cast (../../cast/cast.py, imported, never copied) is rendered and then ENGRAVED by the same
burin, so the Oracle is a copperplate caricature: underlit, from below, lenses opaque.

Every cut time is snapped to a librosa onset measured on the master (out/onsets.json).
Run:
    python3 final.py                 render every shot not yet cached, concat, mux -> out/final.mp4
    python3 final.py --still 12.3,40 single frames -> out/still_T.png
    python3 final.py --list          print the cut list (with hold check)
    python3 final.py --sheet         contact sheet of every archival source used (1 fps)
"""
import os, sys, json, glob, math, hashlib, subprocess, functools, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
OUT = os.path.join(HERE, 'out')
SRCD = os.path.join(OUT, 'src')
SHOTD = os.path.join(OUT, 'shots')
for d in (OUT, SRCD, SHOTD): os.makedirs(d, exist_ok=True)
sys.path.insert(0, os.path.join(FILM, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'cast'))
sys.path.insert(0, os.path.join(ROOT, 'sweep'))
from engrave import engrave            # the film's own code burin
import cast as C                       # the album's drawn cast (being revised concurrently: import, never copy)

W, H, FPS = 1280, 720, 24
T_END = 284.955                         # master's last sample: hard cut
NFR = int(round(T_END * FPS))
MASTER = os.path.join(ROOT, '.masters', '01.ogg')
VERSION = 'v8'                          # bump to invalidate every cached shot

# =====================================================================================  measured time
def _onsets():
    fn = os.path.join(OUT, 'onsets.json')
    if not os.path.exists(fn):
        import librosa
        y, sr = librosa.load(MASTER, sr=22050)
        env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
        on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=256, units='time')
        st = env[librosa.time_to_frames(on, sr=sr, hop_length=256)] / env.max()
        json.dump([[round(float(a), 3), round(float(b), 3)] for a, b in zip(on, st)], open(fn, 'w'))
    return json.load(open(fn))
ONS = _onsets()
ON_T = np.array([o[0] for o in ONS]); ON_S = np.array([o[1] for o in ONS])


def snap(t, win=0.22, thr=0.28):
    """nearest measured onset (strength >= thr) within +-win of t; else t itself."""
    m = (np.abs(ON_T - t) <= win) & (ON_S >= thr)
    if not m.any(): return t
    i = np.argmax(np.where(m, ON_S - np.abs(ON_T - t) * 0.8, -9))
    return float(ON_T[i])


def accents(t0, t1, thr=0.40):
    m = (ON_T > t0 + 0.12) & (ON_T < t1) & (ON_S >= thr)
    return list(zip(ON_T[m], ON_S[m]))

# =====================================================================================  archive sources
LIB = {c['id'][:8]: c for c in json.load(open(os.path.join(ROOT, 'library', 'library.json')))['clips']}
_LOCAL = {}
for _f in glob.glob(os.path.join(ROOT, 'library', 'out', '**', '*.mp4'), recursive=True):
    _LOCAL.setdefault(os.path.basename(_f)[:8], _f)
for _f in glob.glob(os.path.join(FILM, 'out', '*.mp4')) + glob.glob(os.path.join(SRCD, '*.mp4')):
    _LOCAL.setdefault(os.path.basename(_f)[:8], _f)
_HITS = {}
for _fn in [os.path.join(ROOT, 'out', 'live-extra.json'), os.path.join(ROOT, 'archive', 'live.json'), os.path.join(OUT, 'live.json')]:
    if os.path.exists(_fn):
        for _q, _hs in json.load(open(_fn)).items():
            for _h in _hs:
                if isinstance(_h, dict) and 'id' in _h: _HITS.setdefault(_h['id'][:8], _h)
for _fn in [os.path.join(FILM, 'reel', 'out', 'src', 'new_shots.json')]:
    for _k, _h in json.load(open(_fn)).items():
        _HITS.setdefault(_h['id'][:8], dict(_h, _local=os.path.join(FILM, 'reel', 'out', 'src', _k + '.mp4')))
for _h in json.load(open(os.path.join(FILM, 'src', 'extra_shots.json'))):
    _HITS.setdefault(_h['id'][:8], dict(id=_h['id'], videoUrl=_h['videoUrl'], sourceTitle=_h['title'],
                                        sourceYear=_h['year'], startSeconds=_h['in'], endSeconds=_h['out']))


@functools.lru_cache(None)
def meta(i8):
    """file + usable window (local seconds) + ledger fields for an archive id (8 hex)."""
    if i8 in LIB:
        c = LIB[i8]
        url = c['source_url']; f = _LOCAL.get(i8)
        a, b = c['in'] - c['clip_in'], c['out'] - c['clip_in']
        m = dict(id=c['id'], url=url, page=c.get('source_page'), title=c['title'], year=c['year'],
                 src_in=c['clip_in'], res=c.get('resolution'), win=(a, b), lib=True)
    else:
        h = _HITS[i8]
        url = h['videoUrl']; f = h.get('_local') or _LOCAL.get(i8)
        a0 = h.get('startSeconds', h.get('in', 0.0)); b0 = h.get('endSeconds', h.get('out', 0.0))
        m = dict(id=h['id'], url=url, page='https://www.movingimagearchive.com/sources/' + h.get('sourceSlug', h.get('slug', '')),
                 title=h.get('sourceTitle', h.get('title')), year=h.get('sourceYear', h.get('year')), src_in=a0,
                 res=None, win=(0.0, b0 - a0), lib=False)
    if not f or not os.path.exists(f):
        f = os.path.join(SRCD, m['id'] + '.mp4')
        if not os.path.exists(f):
            subprocess.run(['curl', '-s', '-m', '300', '-o', f, url], check=True)
    m['file'] = f
    if not m['res']:
        p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                            '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().split(',')
        m['res'] = f'{p[0]}x{p[1]}'
    return m


def decode(i8, a, dur):
    """RGB uint8 frames (n,h,w,3) of source i8 from window-local time a for dur s at 24 fps, edge junk trimmed."""
    m = meta(i8)
    w, h = map(int, m['res'].split('x'))
    s = min(1.0, 1280 / w)                               # never decode bigger than the render
    w2, h2 = int(w * s) // 2 * 2, int(h * s) // 2 * 2
    t = m['win'][0] + a
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, t):.3f}', '-i', m['file'], '-t', f'{dur + 0.2:.3f}',
                          '-vf', f'fps=24,scale={w2}:{h2}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    n = len(raw) // (w2 * h2 * 3)
    if n == 0: raise RuntimeError(f'no frames {i8} at {t}')
    arr = np.frombuffer(raw[:n * w2 * h2 * 3], np.uint8).reshape(n, h2, w2, 3)
    my, mx = int(0.035 * h2), int(0.035 * w2)
    return arr[:, my:h2 - my, mx:w2 - mx]


class Clip:
    """an archive window decoded once per shot; frame(lt) returns float RGB through a camera."""
    def __init__(self, i8, at, dur, speed=1.0):
        self.i8 = i8
        win = meta(i8)['win']
        need = dur * abs(speed) + 0.1
        at = min(at, max(0.0, win[1] - win[0] - need))   # keep inside the usable window
        self.at = at
        self.F = decode(i8, at, need)
        self.speed = speed

    def frame(self, lt, cx=0.5, cy=0.5, zoom=1.0, rot=0.0, ow=W, oh=H):
        n = len(self.F)
        x = lt * self.speed * FPS
        if self.speed < 0: x = (n - 1) + x
        x = float(np.clip(x, 0, n - 1)); i = int(x); f = x - i; j = min(i + 1, n - 1)
        g = self.F[i].astype(np.float32) * (1 - f) + self.F[j].astype(np.float32) * f
        h, w = g.shape[:2]
        bw = min(w, h * 16 / 9); bh = bw * 9 / 16
        cw, ch = bw / zoom, bh / zoom
        x0 = np.clip(cx * w - cw / 2, 0, w - cw); y0 = np.clip(cy * h - ch / 2, 0, h - ch)
        im = Image.fromarray(g.astype(np.uint8))
        if rot:
            im = im.rotate(rot, Image.BICUBIC, center=(x0 + cw / 2, y0 + ch / 2))
        im = im.transform((ow, oh), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC)
        return np.asarray(im, np.float32) / 255.0

# =====================================================================================  materials
_rng = np.random.default_rng(7)
_BRUSH = np.asarray(Image.fromarray((_rng.random((H, W)) * 255).astype(np.uint8)).filter(
    ImageFilter.GaussianBlur(0.7)), np.float32) / 255.0
_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)
_VIG = np.clip(1.0 - 0.55 * (((_XX / W - 0.5) * 1.5) ** 2 + ((_YY / H - 0.5) * 1.7) ** 2), 0, 1)
_GRAIN = [(np.random.default_rng(100 + k).random((H, W)).astype(np.float32) - 0.5) for k in range(6)]

TINT = {   # polished plate, incised ink (both RGB), specular sparkle
    'copper': ((0.88, 0.52, 0.32), (0.07, 0.04, 0.035), 0.0),
    'gold':   ((1.00, 0.78, 0.36), (0.13, 0.08, 0.025), 0.55),
    'steel':  ((0.66, 0.68, 0.70), (0.05, 0.055, 0.07), 0.0),
    'verd':   ((0.38, 0.66, 0.58), (0.03, 0.09, 0.09), 0.0),
    'bronze': ((0.62, 0.38, 0.20), (0.05, 0.03, 0.02), 0.0),
    'ember':  ((0.98, 0.42, 0.16), (0.08, 0.02, 0.01), 0.2),
}


def light_field(t, lp=0.0, level=1.0):
    s = 0.74 + 0.30 * np.cos((_XX / W - 0.25 - 0.18 * np.sin(t * 0.37) - lp) * 2.4 + (_YY / H) * 1.3)
    return (s * _VIG ** 0.4 + 0.06 * (_BRUSH - 0.5)) * level


def plate(ink, t, tint='copper', level=1.0, flash=0.0, lp=0.0, tintsrc=None, tk=0.0, g=None):
    """print an ink map on a metal plate. tintsrc (H,W,3) + tk: hand-tinting under the lines."""
    base_c, ink_c, spark = TINT[tint]
    s = light_field(t, lp, level)[..., None]
    base = s * np.array(base_c, np.float32) + flash * np.array([0.55, 0.42, 0.25], np.float32)
    if tintsrc is not None and tk > 0:
        ts = np.clip(tintsrc * 1.25 + 0.08, 0, 1)
        base = base * (1 - tk) + ts * (0.45 + 0.75 * s) * tk
    if spark and g is not None:   # gold leaf: glints where the picture is brightest, crawling with the light
        hi = np.clip((g - 0.72) * 3.5, 0, 1) * np.clip(_BRUSH * 2.2 - 0.6, 0, 1)
        base = base + (spark * hi * (0.6 + 0.6 * s[..., 0]))[..., None] * np.array([1.0, 0.85, 0.5], np.float32)
    inc = np.array(ink_c, np.float32) * (0.6 + 0.4 * s)
    k = ink[..., None]
    return np.clip(base * (1 - k) + inc * k, 0, 1)


def lum(rgb): return rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11


def colour_film(rgb, t, level=1.0, warm=0.0):
    """full colour, hiding sub-HD sources under 35 mm grain, gate weave (in render()), halation."""
    g = lum(rgb)
    hal = np.asarray(Image.fromarray((np.clip(g - 0.6, 0, 1) * 600).clip(0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(14)), np.float32)[..., None] / 255.0
    out = rgb * 1.06 + hal * np.array([0.35, 0.12, 0.04], np.float32)
    out = out + _GRAIN[int(t * 24) % 6][..., None] * 0.075
    if warm: out = out * (1 - warm) + out * np.array([1.08, 0.95, 0.78], np.float32) * warm
    return np.clip(out * (0.72 + 0.28 * _VIG[..., None]) * level, 0, 1)


def ease(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def lin(t, a, b, va, vb): return va + (vb - va) * float(np.clip((t - a) / max(1e-6, b - a), 0, 1))


def pulse(t, hits, decay=0.3):
    v = 0.0
    for h_, a in hits:
        if t >= h_: v += a * math.exp(-(t - h_) / decay)
    return v

# =====================================================================================  hinged plates
def hinge_quad(theta, side, D=3.2):
    th = np.deg2rad(theta)
    out = []
    for x, y in [(0, 0), (W, 0), (W, H), (0, H)]:
        if side == 'top':      d = y;     X, Y, Z = x, d * np.cos(th), -d * np.sin(th)
        elif side == 'bottom': d = H - y; X, Y, Z = x, H - d * np.cos(th), -d * np.sin(th)
        elif side == 'left':   d = x;     X, Y, Z = d * np.cos(th), y, -d * np.sin(th)
        else:                  d = W - x; X, Y, Z = W - d * np.cos(th), y, -d * np.sin(th)
        Dz = D * H; s = Dz / max(Dz + Z, 0.08 * Dz)
        out.append((W / 2 + (X - W / 2) * s, H / 2 + (Y - H / 2) * s))
    return out


def persp_coeffs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A), np.array(b))


def overlay_hinged(base, top, theta, side):
    """composite plate `top` swung by theta (0 = flat on the press, 90 = edge-on) about `side` over `base`."""
    if theta >= 179: return base
    if theta <= 0.3: return top
    quad = hinge_quad(theta, side)
    c = persp_coeffs(quad, [(0, 0), (W, 0), (W, H), (0, H)])
    shade = math.cos(math.radians(theta))
    if theta > 90:
        pim = np.ones((H, W, 3), np.float32) * np.array([0.22, 0.12, 0.08], np.float32) * (0.5 + 0.5 * _BRUSH[..., None])
    else:
        pim = top * (0.35 + 0.65 * shade) + 0.3 * (1 - shade) * np.array([0.95, 0.62, 0.34], np.float32) * (theta > 25)
    im = Image.fromarray((np.clip(pim, 0, 1) * 255).astype(np.uint8)).transform((W, H), Image.PERSPECTIVE, tuple(c), Image.BILINEAR)
    m = Image.new('L', (W, H), 255).transform((W, H), Image.PERSPECTIVE, tuple(c), Image.BILINEAR)
    m = np.asarray(m, np.float32)[..., None] / 255.0
    base = base * (1.0 - 0.55 * max(0.0, 1 - theta / 100.0))
    out = base * (1 - m) + np.asarray(im, np.float32) / 255.0 * m
    # the plate's lit bevel and the hinge pins: the mechanism must read (critic: 'show the pin')
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    q = np.array(quad)
    edge = Image.new('L', (W, H), 0); de = ImageDraw.Draw(edge)
    de.line([tuple(p) for p in q] + [tuple(q[0])], fill=255, width=4)
    e = np.asarray(edge, np.float32)[..., None] / 255.0
    out = out * (1 - e) + e * np.array([1.0, 0.82, 0.55], np.float32)
    return out

# =====================================================================================  the drawn cast
# repair: the window silhouette read as a child in headphones (the lens rings + ear puffs at ear level).
# Drop the lens rings and puffs from the from-behind head and draw, over the silhouette, what the light
# really catches: fine white old-man hair fanning off the skull, the thin glasses arms over the ears,
# the outer edge of the lens frames, and a star glint.  Kept unengraved (keep mask) so it survives the burin.
def hair_overlay(rgb, view, t, glint=0.0, place=(680.0, 236.0, 0.56)):
    """rim-lit white hair wisps, the outer edge of the lens frames and a glint, drawn over the silhouette."""
    H_, W_ = rgb.shape[:2]; S = 3
    s, tx, ty = view
    def P(x, y):    # oracle_back char units -> pixels (x S)
        dx = place[0] + place[2] * x; dy = place[1] + place[2] * (y + 40)
        return ((s * dx + tx) * S, (s * dy + ty) * S)
    im = Image.new('L', (W_ * S, H_ * S), 0); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(58)
    lw = max(1, int(round(min(2.2, s * place[2] * 3.0) * S)))
    # fringe wisps: fine white hairs fanning off both sides of the skull at ear level, backlit
    for sgn in (-1, 1):
        for k in range(24):
            y0 = 250 + rng.uniform(0, 380); x0 = 500 + sgn * (172 + 12 * math.sin((y0 - 300) / 300 * math.pi) + rng.uniform(-6, 10))
            ln = rng.uniform(40, 110); ang = rng.uniform(-0.9, 0.7) + 0.25 * math.sin(t * 1.3 + k)
            pts = []
            for u in np.linspace(0, 1, 7):
                pts.append(P(x0 + sgn * ln * u * math.cos(ang), y0 + ln * u * math.sin(ang) - 18 * u * u * (k % 3 - 1)))
            d.line(pts, fill=int(110 + rng.uniform(0, 110)), width=max(1, lw // 2))
    for k in range(14):   # flyaways off the crown
        a = math.pi * (1.1 + 0.8 * k / 13); r = 186 + rng.uniform(0, 10)
        x0, y0 = 500 + r * math.cos(a) * 0.95, 330 + r * math.sin(a) * 1.05
        ln = rng.uniform(20, 55); sw = 0.3 * math.sin(t * 1.1 + k)
        pts = [P(x0 + math.cos(a + sw + 0.4 * u) * ln * u, y0 + math.sin(a + sw + 0.4 * u) * ln * u) for u in np.linspace(0, 1, 6)]
        d.line(pts, fill=int(120 + rng.uniform(0, 100)), width=max(1, lw // 2))
    # thin glasses arms catching the rim light over each ear, and the outer lens edge poking past the head
    for sgn in (-1, 1):
        ex = 500 + sgn * 186
        d.line([P(ex + sgn * 30, 408), P(ex, 414), P(ex - sgn * 14, 436), P(ex - sgn * 18, 470)], fill=200, width=lw)
        d.line([P(ex + sgn * 28, 370), P(ex + sgn * 40, 392), P(ex + sgn * 42, 430), P(ex + sgn * 34, 458)], fill=255, width=lw * 2)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(S * 0.5)).resize((W_, H_), Image.LANCZOS), np.float32) / 255.0
    col = np.array([1.0, 0.97, 0.9], np.float32)
    out = rgb * (1 - m[..., None]) + col * m[..., None]
    if glint > 0:   # a star glint on the lens edge (the side nearer the camera)
        gx, gy = P(500 + 228, 400); gx /= S; gy /= S
        yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
        r = np.hypot(xx - gx, yy - gy)
        star = np.exp(-r / 6.0) + 0.6 * np.exp(-np.abs(yy - gy) / 1.5) * np.exp(-np.abs(xx - gx) / 90) + 0.6 * np.exp(-np.abs(xx - gx) / 1.5) * np.exp(-np.abs(yy - gy) / 50)
        out = out + glint * star[..., None] * np.array([1.0, 0.95, 0.85], np.float32)
    return np.clip(out, 0, 1), np.clip(m * 1.6, 0, 1)

_BACK_DROP = ('frame', 'lens', 'puff', 'crownw', 'fly', 'strand', 'arm')


def _drop_back(parts, prefix=''):
    return [p for p in parts if not any(p.name.startswith(prefix + d) for d in _BACK_DROP)]


def desk_parts(t, pose, turn=0.0, sip=None):
    parts = _drop_back(C.oracle_desk(t, pose, turn=turn, sip=sip), 'm_')
    if pose == 'coke':     # the morning paper folded on the desk in front of him, catching the window light
        nps = C.newspaper(640, 655, 330, 190, rot=-0.18, name='np2', print_alpha=0.55)
        for q in nps: q.tags = set(q.tags) | {'nosil', 'silshow'}
        parts = parts + nps
    return parts


_UL = {}
def underlight(k):
    """hard light from below: the forehead and sockets sink into shadow, the jowls and chin catch it."""
    k = round(float(k), 2)
    if k not in _UL:
        y = _YY / H; x = _XX / W
        g = np.clip(0.10 + 1.2 * np.clip((y - 0.08) / 0.85, 0, 1) ** 1.5, 0, 1.15) * (1 - 0.45 * np.abs(x - 0.5) ** 1.5)
        _UL[k] = ((1 - k) + k * g)[..., None].astype(np.float32)
    return _UL[k]

_BG = {}
def cbg(kind):
    if kind not in _BG:
        if kind == 'dark':   _BG[kind] = C.bg_glow(W, H, "#5a3a24", "#050302", cy=0.85, r=0.8)       # underlight
        elif kind == 'ember': _BG[kind] = C.bg_glow(W, H, "#ffcf7a", "#5a1a10", r=0.6)
        elif kind == 'dusk':  _BG[kind] = C.bg_glow(W, H, "#f6d58f", "#a8442a")
        elif kind == 'night': _BG[kind] = C.bg_glow(W, H, "#2b3f63", "#0d1424", cy=0.3)
        elif kind == 'wall':  _BG[kind] = C.bg_paper(W, H, "cutout", color="#cdb48e")
        else:                 _BG[kind] = C.bg_paper(W, H, "cutout", color=kind)
    return _BG[kind]


def lbox(a, b, u):
    u = ease(u); return tuple(x + (y - x) * u for x, y in zip(a, b))


def notch(t, times, step=0.16, base=0.2):
    return base + sum(step * ease((t - a) / 0.18) for a in times)


_XKEEP = {}


def cast_scene(p, t, u, T):
    """-> (rgb float HxWx3, style) for one cast shot. t = local s, u = 0..1 through shot, T = master s."""
    sc = p['scene']; box0 = p.get('box'); box1 = p.get('box1', box0)
    style = p.get('style', 'cutout'); bg = p.get('bg', 'dark')
    if sc == 'desk':
        parts = desk_parts(t, p.get('pose', 'paper'), turn=p.get('turn', 0.0) * ease(u * 1.4), sip=p.get('sip') and ease(u * 2) * (1 - ease(u * 2 - 1)))
        style = p.get('style', 'silhouette'); bg = p.get('bg', 'ember'); box0 = box0 or (160, 40, 1760, 940)
    elif sc == 'bust':
        kw = dict(p.get('kw', {}))
        if 'flare_at' in p: kw['flare'] = math.exp(-((T - p['flare_at']) / 0.16) ** 2)
        parts = C.oracle(t, p.get('expr', 'watch'), **kw); box0 = box0 or (120, 70, 880, 1100)
    elif sc == 'back':
        parts = C.oracle_back(t, turn=p.get('turn', 0.0) * u); box0 = box0 or (100, 80, 900, 1100)
    elif sc == 'can':
        parts = C.oracle_hand_can(t, lift=ease(u * 1.6) * (1 - ease(u * 1.6 - 1.2)), squeeze=ease(u * 4)); box0 = box0 or (200, 120, 1060, 820)
    elif sc == 'stroke':
        parts = C.oracle_stroke_lid(t + p.get('t0', 0), heat=p.get('heat', 0.3), period=2.4); box0 = box0 or C.STROKE_BOX
    elif sc == 'burner':
        turn = notch(T, p.get('notches', []), base=p.get('turn0', 0.2))
        parts = C.oracle_burner(t, turn=turn, heat=p.get('heat', turn)); box0 = box0 or (240, 820, 1160, 1260)
    elif sc == 'palm':
        parts = C.coins_to_palm(t, k=ease(u * 1.3) * p.get('k', 1.0), close=ease((u - 0.75) * 4) * p.get('close', 1.0)); box0 = box0 or C.PALM_BOX
    elif sc == 'frog':
        parts = C.frog(t + 3.0, heat=p.get('heat', 0.2) + p.get('dheat', 0.0) * u, pot=p.get('pot', 'enamel')); box0 = box0 or (90, 140, 910, 960)
    elif sc == 'sink':
        parts = C.sink(t + 1.0, level=p.get('level', 1.0) - 0.4 * u, speed=1.4, things=("coin", "frog", "coin", "house")); box0 = box0 or C.SINK_BOX
    elif sc == 'chair':
        parts = C.empty_chair(t, rock=1.0, decay=0.0); box0 = box0 or (-80, 0, 1200, 960)
    elif sc == 'house':
        parts = C.little_house(t, lights=p.get('lights', 0.0), night=p.get('night', 0.0)); box0 = box0 or C.HOUSE_BOX
    elif sc == 'shadow':
        cv = C.Canvas(W, H, bg=cbg('wall'))
        C.render_shadow_wall(cv, t + 2.0, grow=p.get('grow0', 0.0) + (p.get('grow1', 0.6) - p.get('grow0', 0.0)) * ease(u),
                             glint=(math.exp(-((T - p['glint_at']) / 0.2) ** 2) if 'glint_at' in p else 0.0))
        return cv.rgb.copy(), 'cutout'
    else:
        raise KeyError(sc)
    box = lbox(box0, box1 or box0, u)
    cv = C.Canvas(W, H, bg=cbg(bg))
    view = C.fit(box, W, H, 0.0)
    C.render(cv, parts, style, view, t=t, pal={'shirt': '#bdb3a3'} if sc == 'bust' else None)
    C.finish(cv, style)
    rgb = np.clip(cv.rgb, 0, 1)
    if sc == 'desk':
        gl = math.exp(-((T - p['glint_at']) / 0.18) ** 2) if 'glint_at' in p else 0.25
        rgb, km = hair_overlay(rgb, view, t, gl, (680.0, 236.0, 0.56) if sc == 'desk' else (0.0, 0.0, 1.0))
        _XKEEP['m'] = km
    return rgb, style


def keep_mask(rgb, mode):
    """which pixels of a cast render keep their own colour through the engraving."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    m = np.zeros(rgb.shape[:2], np.float32)
    if 'lens' in mode:
        m = np.maximum(m, np.clip((g - np.maximum(r, b) - 0.08) * 6, 0, 1))            # ticker numbers
        if 'flare' in mode: m = np.maximum(m, np.clip((np.minimum(np.minimum(r, g), b) - 0.86) * 10, 0, 1))  # white flare
        m = np.maximum(m, np.clip((r - b - 0.45) * 4, 0, 1) * np.clip((g - 0.5) * 5, 0, 1))  # gold lens
    if 'fire' in mode:
        m = np.maximum(m, np.clip((r - g - 0.25) * 4, 0, 1) * np.clip((r - 0.55) * 4, 0, 1))
    if 'frog' in mode:
        m = np.maximum(m, np.clip((g - r + 0.02) * 5, 0, 1) * np.clip((g - b - 0.1) * 5, 0, 1))
    return m

# =====================================================================================  lyric of record
FONT = '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf'


@functools.lru_cache(64)
def type_mask(lines, k=99):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    sizes = [44 if i < len(lines) - 1 else 118 for i in range(len(lines))]
    if len(lines) == 1: sizes = [118]
    ys, y = [], 0
    for s in sizes: ys.append(y); y += int(s * 1.15)
    y0 = H * 0.5 - y / 2
    for ln, s, yy in list(zip(lines, sizes, ys))[:k]:
        f = ImageFont.truetype(FONT, s)
        tw = d.textlength(ln, font=f)
        while tw > 0.80 * W and s > 20:          # every line fits inside 80 % of the frame (repair: SAVE overflowed)
            s -= 2; f = ImageFont.truetype(FONT, s); tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y0 + yy + (sizes[lines.index(ln)] - s) * 0.5), ln, font=f, fill=255)
    return np.asarray(im, np.float32) / 255.0


def type_layer(img, lines, k, nl=99):
    """letters cut into the plate: a dark bevel shadow, a polished gold face with fine hatching."""
    if k <= 0: return img
    m = type_mask(tuple(lines), nl) * min(1.0, k)
    mi = Image.fromarray((m * 255).astype(np.uint8))
    # a dark counter-sunk bed round every letter (repair: gold type on a gold dollar was unreadable)
    bed = np.asarray(mi.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    img = img * (1 - 0.78 * np.clip(bed * 1.6, 0, 1)[..., None])
    sh = np.roll(np.roll(m, 5, 0), 4, 1)
    sh = np.asarray(Image.fromarray((sh * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    img = img * (1 - 0.8 * sh[..., None])
    hatch = 0.85 + 0.15 * (((_XX + _YY) % 6) < 3)
    face = np.array([1.0, 0.86, 0.52], np.float32) * hatch[..., None]
    return img * (1 - m[..., None]) + face * m[..., None]

# =====================================================================================  shots
class Shot:
    def __init__(self, t0, kind, src=None, **p):
        self.t0, self.kind, self.src, self.p = t0, kind, src, p
        self.t1 = None

    def key(self):
        s = json.dumps([VERSION, self.t0, self.t1, self.kind, self.src, self.p], sort_keys=True, default=str)
        return hashlib.md5(s.encode()).hexdigest()[:10]

    def prepare(self):
        if self.src and not hasattr(self, 'clip'):
            self.clip = Clip(self.src, self.p.get('at', 0.0), self.t1 - self.t0 + 0.6, self.p.get('sp', 1.0))
        if 'reflect' in self.p and not hasattr(self, 'rclip'):
            self.rclip = Clip(self.p['reflect'], self.p.get('rat', 0.0), self.t1 - self.t0 + 0.6)

    def render(self, T):
        self.prepare()
        p = self.p; lt = T - self.t0; u = lt / max(1e-6, self.t1 - self.t0)
        z0, z1 = p.get('z', (1.0, 1.12))
        cx0, cy0, cx1, cy1 = p.get('c', (0.5, 0.5, 0.5, 0.5))
        cam = (cx0 + (cx1 - cx0) * u, cy0 + (cy1 - cy0) * u, z0 + (z1 - z0) * ease(u) if p.get('ez') else z0 + (z1 - z0) * u)
        acc = accents(self.t0, self.t1) + [(self.t0, 0.5)]
        fl = pulse(T, [(a, 0.32 * s) for a, s in acc], 0.22) * p.get('fl', 1.0)
        lvl = p.get('lvl', 1.0)
        if 'dim' in p: lvl = lvl * lin(T, p['dim'][0], p['dim'][1], 1.0, p['dim'][2])
        tint = p.get('tint', 'copper'); ang = p.get('ang', 18.0); per = p.get('per', 6.0)
        k = self.kind
        if k == 'E':
            rgb = self.clip.frame(lt, *cam, rot=p.get('rot', 0.0))
            g = lum(rgb)
            lo, hi = np.percentile(g, 1.5), np.percentile(g, 99)
            g = np.clip((g - lo) / max(0.05, hi - lo), 0, 1) ** p.get('gam', 0.72)
            ink = engrave(g, angle=ang + p.get('dang', 0.0) * u, period=per, warp=3.0)
            img = plate(ink, T, tint, lvl, fl, 0.15 * math.sin(T * 0.5), tintsrc=rgb, tk=p.get('tk', 0.0), g=g)
        elif k == 'C':
            rgb = self.clip.frame(lt, *cam)
            img = colour_film(rgb, T, lvl * (1 + fl * 0.5), p.get('warm', 0.0))
            e = p.get('eng', 0.0)
            if isinstance(e, (list, tuple)): e = lin(u, 0, 1, e[0], e[1])
            if e > 0:
                ink = engrave(lum(rgb), angle=ang, period=per, warp=3.0)
                img = img * (1 - 0.85 * e * ink[..., None])
        elif k == 'K':
            _XKEEP.clear()
            rgb, style = cast_scene(p, lt + p.get('lt0', 0.0), u, T)
            xk = _XKEEP.get('m')
            if p.get('raw'):                                    # the cast in its own full colour (act VII)
                img = colour_film(rgb, T, lvl)
                e = p.get('eng', 0.0)
                if isinstance(e, (list, tuple)): e = lin(u, 0, 1, e[0], e[1])
                if e > 0:                                       # the burin lines let go of the picture
                    ink = engrave(lum(rgb), angle=ang, period=5.0, warp=2.0)
                    img = img * (1 - 0.85 * e * ink[..., None])
            else:
                g = lum(rgb)
                lo, hi = np.percentile(g, 1), np.percentile(g, 99.5)
                g = np.clip((g - lo) / max(0.05, hi - lo), 0, 1) ** p.get('gam', 1.0)
                ink = engrave(g, angle=ang, period=p.get('per', 5.0), warp=2.0)
                img = plate(ink, T, tint, lvl, fl * 0.6, 0.15 * math.sin(T * 0.4), tintsrc=rgb, tk=p.get('tk', 0.0))
                if p.get('ul'): img = img * underlight(p['ul'])
                km = keep_mask(rgb, p.get('keep', 'lens'))
                if xk is not None: km = np.maximum(km, xk)
                if 'reflect' in p or 'reflect_field' in p:      # the lenses reflect the money, in colour
                    kw = dict(p.get('kw', {})); kw['lens'] = 'white'; kw['flare'] = 0.0
                    p2 = dict(p, kw=kw); p2.pop('flare_at', None)
                    rw, _ = cast_scene(p2, lt + p.get('lt0', 0.0), u, T)
                    lm = np.clip((lum(rw) - g - 0.25) * 4, 0, 1)
                    if 'reflect_field' in p:   # the ending: his lenses full of the house field
                        rc = np.clip(mosaic_frame(T) * 1.25, 0, 1)
                    else:
                        rc = self.rclip.frame(lt, 0.5, 0.5, 1.1)
                        rc = np.clip(rc * 1.4 + 0.05, 0, 1)
                    img = img * (1 - lm[..., None]) + rc * lm[..., None]
                    km = km * (1 - lm)
                img = img * (1 - km[..., None]) + np.clip(rgb * 1.15, 0, 1) * km[..., None]
                if p.get('glow'):
                    gl = np.asarray(Image.fromarray((km * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)), np.float32) / 255 * 1.8
                    img = np.clip(img + gl[..., None] * np.array([1.0, 0.8, 0.45]) * p['glow'], 0, 1)
        elif k == 'F':
            img = render_field(T, self)
        elif k == 'M':
            img = mosaic_frame(T)
        else:
            raise KeyError(k)
        if p.get('counter'): img = counter_layer(img, T)
        if 'type' in p:
            lines, appear = p['type']
            kk = sum(1 for a in appear if T >= a)
            if kk: img = type_layer(img, lines, min(1.0, (T - appear[0]) / 0.08 + 0.3), kk)
        return img

# =====================================================================================  the dollar field (act VII)
HOUSE_GLYPH = {}
def glyph(s):
    s = int(s)
    if s not in HOUSE_GLYPH:
        im = Image.new('L', (s * 4, s * 4), 0); d = ImageDraw.Draw(im); S = s * 4
        d.polygon([(S * 0.08, S * 0.48), (S * 0.5, S * 0.08), (S * 0.92, S * 0.48)], fill=255)
        d.rectangle([S * 0.18, S * 0.46, S * 0.82, S * 0.92], fill=255)
        d.rectangle([S * 0.44, S * 0.64, S * 0.58, S * 0.92], fill=60)
        HOUSE_GLYPH[s] = np.asarray(im.resize((s, s), Image.LANCZOS), np.float32) / 255.0
    return HOUSE_GLYPH[s]

NMAX = 700_000
U = np.random.default_rng(1958).random((NMAX, 4)).astype(np.float32)


def sample(dens, n):
    h, w = dens.shape
    d = dens + 1e-6
    cx = np.cumsum(d.sum(0)); cx /= cx[-1]
    col = np.minimum(np.searchsorted(cx, U[:n, 0]), w - 1)
    cy = np.cumsum(d, 0); cy /= cy[-1:, :]
    order = np.argsort(col, kind='stable'); y = np.empty(n, np.float32)
    starts = np.searchsorted(col[order], np.arange(w + 1))
    for c in range(w):
        a, b = starts[c], starts[c + 1]
        if a < b:
            idx = order[a:b]; y[idx] = np.searchsorted(cy[:, c], U[idx, 1])
    x = (col + U[:n, 2]) / w * W; y = (np.minimum(y, h - 1) + U[:n, 3]) / h * H
    return np.stack([x, y], 1)


def field_pic(clip, lt, cam):
    rgb = clip.frame(lt, *cam, ow=320, oh=180)
    g = lum(rgb); lo, hi = np.percentile(g, 2), np.percentile(g, 98)
    return rgb, np.clip((g - lo) / max(1e-3, hi - lo), 0, 1)


def render_field(T, shot):
    """houses (fixed identities) re-flow from picture to picture, each house carrying the colour of
    the picture it lands in.  shot.p['steps'] = [(t, n, src, at, cam, glyph, power, invert)]"""
    steps = shot.p['steps']
    if not hasattr(shot, 'fclips'):
        shot.fclips = [Clip(s[2], s[3], 4.0) for s in steps]
    k = max(i for i, s in enumerate(steps) if T >= s[0] - 1e-6)
    def target(i, tt):
        st, n, src, at, cam, gs, pw, inv = steps[i]
        rgb, g = field_pic(shot.fclips[i], max(0, tt - st), cam)
        if inv:
            gx = np.abs(np.diff(g, axis=1, prepend=g[:, :1])); gy = np.abs(np.diff(g, axis=0, prepend=g[:1]))
            d = (1 - g) ** pw + 2.0 * np.clip((gx + gy) * 5, 0, 1) ** 2
        else: d = g ** pw
        pos = sample(d, n)
        xi = np.clip((pos[:, 0] / W * 320).astype(int), 0, 319); yi = np.clip((pos[:, 1] / H * 180).astype(int), 0, 179)
        return pos, rgb[yi, xi]
    st, n, src, at, cam, gs, pw, inv = steps[k]
    if k == len(steps) - 1:       # accumulation: count climbs to the cut, never arrives
        n = int(steps[k - 1][1] + (n - steps[k - 1][1]) * ease((T - st) / (T_END - st)) ** 1.2)
    pos, col = target(k, T); pos, col = pos[:n], col[:n]
    size = gs; tr = 0.8
    u = ease((T - st) / tr)
    if k > 0 and u < 1:
        pn = steps[k - 1][1]
        ppos, pcol = target(k - 1, st)
        par = ppos[:pn][np.arange(n) % pn]; pc = pcol[:pn][np.arange(n) % pn]
        c = np.array([W / 2, H / 2], np.float32)
        mid = par + (par - c) * 0.55 * math.sin(math.pi * u)
        pos = par * (1 - u) + pos * u + (mid - par) * (1 - abs(2 * u - 1)) * 0.6
        col = pc * (1 - u) + col * u
        size = steps[k - 1][5] * (1 - u) + gs * u
    z = 1.0 + 0.08 * (1 - ease((T - st) / 2.5))
    pos = (pos - [W / 2, H / 2]) * z + [W / 2, H / 2]
    s = max(1, int(round(size)))
    gl = glyph(s) if s >= 3 else np.ones((max(1, int(round(size))),) * 2, np.float32)
    xi = np.floor(pos[:, 0]).astype(int) + 20; yi = np.floor(pos[:, 1]).astype(int) + 20
    ok = (xi > 2) & (yi > 2) & (xi < W + 40 - s - 2) & (yi < H + 40 - s - 2)
    xi, yi, col = xi[ok], yi[ok], col[ok]
    acc = np.zeros((H + 40, W + 40), np.float32); accc = np.zeros((H + 40, W + 40, 3), np.float32)
    cm = col.mean(1, keepdims=True); col = np.clip(cm + (col - cm) * 1.8, 0, 1)
    col = np.clip(col * 1.3 + 0.1, 0, 1)
    if k == len(steps) - 1: col = col * 0.4 + np.array([1.0, 0.74, 0.36], np.float32) * 0.6 * min(1.0, (T - st) / 0.6 + 0.3)
    for (dy, dx) in zip(*np.nonzero(gl > 0.05)):
        Y = yi + dy - s // 2; X = xi + dx - s // 2
        np.add.at(acc, (Y, X), gl[dy, dx])
        for ch in range(3): np.add.at(accc[..., ch], (Y, X), gl[dy, dx] * col[:, ch])
    area = float((gl > 0.05).sum())
    gain = float(np.clip(0.42 * W * H / (max(1, len(xi)) * area), 0.15, 1.3))
    acc = acc[20:-20, 20:-20]; accc = accc[20:-20, 20:-20]
    hue = accc / np.maximum(acc[..., None], 1e-4)
    v = 1 - np.exp(-acc * gain * 2.2)
    flash = pulse(T, [(a, 0.5 * s_) for a, s_ in accents(st - 0.1, T_END, 0.4)], 0.3)
    gm = shot.p.get('gold', 0.0)
    hue = hue * (1 - gm) + np.array([1.0, 0.72, 0.38], np.float32) * gm
    ground = np.array([0.05, 0.035, 0.03], np.float32) * (0.4 + 0.6 * _VIG[..., None])
    img = ground + (v * (0.85 + 0.35 * light_field(T)) * (1 + 0.4 * min(flash, 0.6)))[..., None] * hue
    return np.clip(img + _GRAIN[int(T * 24) % 6][..., None] * 0.04, 0, 1)

# =====================================================================================  the house mosaic (ending, repair)
# The critic: the old 700,000-point field read as sand.  Now the fortune is a mosaic of LITTLE HOUSES on a
# grid (32 px -> 12 px glyphs, 880 -> 6,400 houses), each house one cell of a sharp target picture, coloured
# by it.  On each beat the houses get up and re-sort themselves into the next picture (each flies to the cell
# whose brightness matches its own colour), so the same houses become a train, jewels, an ice-cream ad,
# a gold coin, a banquet, the trading floor, a skyline.  A brass tally counter on the press counts the houses
# toward a million, and the film is cut when it reaches 100,000: one power short.
MOSAIC = []          # (t, cell px, source id | 'house', at, zoom)
_MC = {}


def _house_glyph(s):
    if s not in _MC:
        S_ = s * 4; im = Image.new('L', (S_, S_), 0); d = ImageDraw.Draw(im)
        d.polygon([(S_ * 0.06, S_ * 0.50), (S_ * 0.50, S_ * 0.10), (S_ * 0.94, S_ * 0.50)], fill=255)    # roof
        d.rectangle([S_ * 0.66, S_ * 0.16, S_ * 0.76, S_ * 0.36], fill=255)                                # chimney
        d.rectangle([S_ * 0.16, S_ * 0.48, S_ * 0.84, S_ * 0.90], fill=215)                                # walls
        d.rectangle([S_ * 0.26, S_ * 0.58, S_ * 0.42, S_ * 0.72], fill=255)                                # lit window
        d.rectangle([S_ * 0.54, S_ * 0.62, S_ * 0.70, S_ * 0.90], fill=40)                                 # door
        _MC[s] = np.asarray(im.resize((s, s), Image.LANCZOS), np.float32) / 255.0
    return _MC[s]


def _grid(s):
    nx, ny = W // s, H // s
    ox, oy = (W - nx * s) / 2, (H - ny * s) / 2
    gx, gy = np.meshgrid(np.arange(nx), np.arange(ny))
    return nx, ny, np.stack([ox + gx.ravel() * s, oy + gy.ravel() * s], 1).astype(np.float32)


def _target(k, T):
    t0, s, src, at, z = MOSAIC[k]
    nx, ny, _ = _grid(s)
    if src == 'house':
        key = ('house', int((T - t0) * 6))
        if key not in _MC:
            cv = C.Canvas(W, H, bg=cbg('dusk'))
            C.render(cv, C.little_house(T - t0, lights=1.0, night=0.3), 'cutout', C.fit(C.HOUSE_BOX, W, H, 0.04), t=T)
            _MC[key] = np.clip(cv.rgb, 0, 1)
        rgb = _MC[key]
    else:
        key = ('clip', k)
        if key not in _MC: _MC[key] = Clip(src, at, 3.5)
        rgb = _MC[key].frame(max(0.0, T - t0) * 0.6, 0.5, 0.5, z)
    small = np.asarray(Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).resize((nx, ny), Image.BOX), np.float32) / 255.0
    col = small.reshape(-1, 3)
    lo, hi = np.percentile(lum(col), 2), np.percentile(lum(col), 98)
    col = np.clip((col - lo) / max(0.08, hi - lo), 0, 1)          # every target stretched to full range
    m = col.mean(1, keepdims=True)
    col = np.clip(m + (col - m) * 1.5, 0, 1) ** 0.85              # vivid, a little lifted: every house reads
    return col


def _layout(k):
    """(pos (n,2), col (n,3), source index into step k-1) for step k: houses re-sorted by brightness."""
    key = ('lay', k)
    if key in _MC: return _MC[key]
    t0, s, src, at, z = MOSAIC[k]
    nx, ny, cells = _grid(s)
    col = _target(k, t0 + 0.4)
    n = len(cells)
    if k == 0:
        par = np.arange(n)
    else:
        pp, pc, _ = _layout(k - 1)
        npv = len(pp)
        lum_new = np.argsort(lum(col) + np.random.default_rng(k).random(n) * 0.04)
        lum_old = np.argsort(lum(pc))
        par = np.empty(n, int)
        par[lum_new] = lum_old[(np.arange(n) * npv) // n]
    _MC[key] = (cells, col, par)
    return _MC[key]


def mosaic_frame(T):
    k = max(0, max([i for i, m in enumerate(MOSAIC) if T >= m[0] - 1e-6], default=0))
    t0, s, src, at, z = MOSAIC[k]
    cells, _, par = _layout(k)
    col = _target(k, T)
    pos = cells.copy(); size = np.full(len(cells), float(s))
    TR = 0.3
    if k > 0 and T - t0 < TR + 0.12:
        pcells, pcol, _ = _layout(k - 1)
        ps = MOSAIC[k - 1][1]
        rng = np.random.default_rng(100 + k)
        delay = rng.random(len(cells)) * 0.12
        u = ease(np.clip((T - t0 - delay) / TR, 0, 1))
        a = pcells[par] + ps / 2; b = cells + s / 2
        mid = (a + b) / 2 + (rng.random((len(cells), 2)) - 0.5) * np.array([W, H]) * 0.25
        q = u[:, None]
        c = (1 - q) ** 2 * a + 2 * q * (1 - q) * mid + q ** 2 * b      # each house arcs to its new cell
        pos = c - (ps * (1 - q) + s * q) / 2
        size = ps * (1 - u) + s * u
        col = pcol[par] * (1 - q) + col * q
    img = np.zeros((H + 80, W + 80, 3), np.float32)
    img[:] = np.array([0.045, 0.032, 0.026], np.float32)
    order = np.argsort(size)
    for sz in np.unique(np.round(size[order]).astype(int)):
        sel = order[np.round(size[order]).astype(int) == sz]
        if sz < 2 or not len(sel): continue
        g = _house_glyph(int(sz))
        xi = np.round(pos[sel, 0]).astype(int) + 40; yi = np.round(pos[sel, 1]).astype(int) + 40
        ok = (xi >= 0) & (yi >= 0) & (xi < W + 80 - sz) & (yi < H + 80 - sz)
        xi, yi, cc = xi[ok], yi[ok], col[sel][ok]
        for dy, dx in zip(*np.nonzero(g > 0.04)):
            a_ = g[dy, dx]
            img[yi + dy, xi + dx] = img[yi + dy, xi + dx] * (1 - a_) + cc * a_
    img = img[40:-40, 40:-40]
    fl = pulse(T, [(a, 0.35 * s_) for a, s_ in accents(t0 - 0.05, T + 0.01, 0.4)], 0.25)
    img = img * (0.9 + 0.25 * light_field(T)[..., None]) * (1 + 0.35 * min(fl, 0.7))
    return np.clip(img + _GRAIN[int(T * 24) % 6][..., None] * 0.03, 0, 1)


CNT_T0, CNT_T1 = 271.7, 284.62
_CF = {}
def counter_layer(img, T):
    """brass tally counter on the press: 7 wheels, the millions wheel never turns."""
    u = float(np.clip((T - CNT_T0) / (CNT_T1 - CNT_T0), 0, 1))
    v = int(round(10 ** (5 * u ** 0.9))) if u < 1 else 100000
    txt = f'{v:07d}'
    if 'f' not in _CF: _CF['f'] = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 50)
    f = _CF['f']
    cw, chh, gap = 42, 62, 8
    wtot = 7 * cw + 6 * gap + 2 * 22
    x0 = (W - wtot) // 2; y0 = H - chh - 46
    out = img.copy()
    box = out[y0 - 14:y0 + chh + 14, x0 - 14:x0 + wtot + 14]
    out[y0 - 14:y0 + chh + 14, x0 - 14:x0 + wtot + 14] = box * 0.25 + np.array([0.30, 0.20, 0.10], np.float32) * 0.35
    mk = Image.new('L', (W, H), 0); d = ImageDraw.Draw(mk)
    lead = len(txt) - len(str(v))
    x = x0 + 22
    for i, ch in enumerate(txt):
        out[y0:y0 + chh, x:x + cw] = np.array([0.05, 0.035, 0.03], np.float32)       # the wheel window
        d.text((x + 6, y0 + 2), ch, font=f, fill=110 if i < lead else 255)
        x += cw + gap
        if i in (0, 3): x += 11
    for i in (0, 3):   # the comma separators, engraved
        xx = x0 + 22 + (i + 1) * (cw + gap) - gap // 2 + (11 if i == 3 else 0) + 1
        d.ellipse([xx - 3, y0 + chh - 10, xx + 4, y0 + chh - 3], fill=255)
    m = np.asarray(mk, np.float32)[..., None] / 255.0
    return out * (1 - m) + np.array([1.0, 0.84, 0.50], np.float32) * m


# =====================================================================================  THE CUT
# S(t, kind, src, **p): t is the intended cut (snapped to the nearest measured onset unless ns=1).
# kinds: E engraved archive | C colour archive | K drawn cast (engraved unless raw) | F dollar field.
# p: at (s into the usable window), z (zoom a->b), c (cx,cy -> cx,cy), tint, ang, tk (hand-tint 0..1),
#    eng (C only: burin lines over colour), hin/hout (hinged plate falls in / lifts away), type (lyric).
L = []
def S(t, kind, src=None, **p):
    if not p.pop('ns', 0): t = snap(t)
    L.append(Shot(round(t, 3), kind, src, **p))

ACTS = []
def ACT(t, name, what): ACTS.append((t, name, what))

DESK0 = (160, 40, 1760, 940); DESK1 = (420, 150, 1500, 758)
BUST = (120, 70, 880, 1100); LOW = (200, 250, 800, 1150); LENS = (230, 250, 770, 560)
KNOB = (240, 820, 1160, 1260); WIDE = (20, 100, 1180, 1250)
MENACE = dict(low=1.0, menace=1.0)
# repair: the man, not the mask -- hooded flat eyes / opaque lenses, menace brows, one brow up, 3/4 turn,
# head tilt, camera below; every bust gets its own framing and hard underlight (ul) after the burin.
EV = dict(tilt=-1.0, brow_up=38, menace=1.0, low=1.0, grin=0.5, lop=1.3)   # a smirk, one corner up
EVL = dict(EV, yaw=0.45, roll=0.14)      # turned left, tilted
EVR = dict(EV, yaw=-0.45, roll=-0.12)    # turned right, tilted the other way
WIDE_SIL = (-420, -260, 1420, 1500)      # the man small in the dark: only his lenses are lit

ACT(0.0, 'I. THE BARN', 'Luke 12 in copper: the watcher at the window, crops, barns torn down, bigger silos; '
    '"tonight your life" goes dark; the frog is put in the pot; "holding company" turns the plate to gold')
S(0.0, 'K', scene='desk', pose='coke', box=DESK0, box1=(380, 120, 1540, 773), bg='ember', per=5.0, glint_at=1.3, ns=1)
S(1.9, 'E', 'b4153531', at=1.0, z=(1.0, 1.15), lvl=0.95)
S(3.6, 'E', '9e9fce2e', at=0.5, c=(0.3, 0.5, 0.7, 0.5), z=(1.2, 1.2), ang=-20)
S(5.4, 'E', 'd13e4999', at=17.0, z=(1.0, 1.15), ang=8)
S(7.33, 'E', '81961dbe', at=0.3, ang=-12)
S(8.39, 'E', '8070ee80', at=0.3, z=(1.3, 1.0), ang=6)
S(10.14, 'E', 'fa3ded4a', at=0.5, ang=24)
S(11.44, 'E', '324c9e79', at=1.0, ang=-30)
S(12.6, 'E', 'bd7991e0', at=4.0, ang=10)
S(13.37, 'E', '13490c03', at=0.5, hin='top', z=(1.05, 1.25), ang=-16)          # the wrecking ball: tear down the barns
S(14.79, 'E', '67f1daa0', at=12.0, hin='bottom', c=(0.5, 0.7, 0.5, 0.35), z=(1.3, 1.3), ang=30)
S(15.05, 'E', '1039f3d2', at=8.5, ang=-8, z=(1.0, 1.2))                         # the wall comes down
S(16.3, 'E', '1bc218fc', at=0.5, z=(1.3, 1.0), ang=14)
S(17.77, 'E', 'bdcf0d5c', at=1.0, dim=(17.8, 19.3, 0.32), ang=-24)
S(19.55, 'E', 'd799093a', at=2.0, tint='steel', lvl=0.85, ang=12)
S(20.79, 'E', '408b1444', at=2.0, lvl=0.75, ang=-20)
S(21.9, 'E', 'ba81ec8c', at=1.0, c=(0.5, 0.40, 0.5, 0.40), z=(1.6, 1.8), lvl=0.8, ang=26)
S(23.08, 'K', scene='frog', heat=0.04, box=(90, 140, 910, 960), box1=(200, 240, 800, 800), bg='#d9c29a', keep='')
S(25.33, 'E', '8070ee80', at=2.5, tint='gold', ang=6)
S(26.41, 'E', 'db558592', at=1.0, tint='gold', ang=-14)
S(27.25, 'E', 'b7c2d9ea', at=0.3, tint='gold', ang=22)
S(28.37, 'E', '8d13b8fc', at=1.5, tint='gold', ang=-30)
S(29.25, 'E', 'aab1cec3', at=0.3, tint='gold', z=(1.3, 1.7), ang=4)
S(31.01, 'E', '8287cff3', at=0.2, tint='gold', ang=40)
S(32.18, 'E', 'e5836bb8', at=0.5, tint='gold', ang=-10)
S(33.33, 'E', '5b5fe38d', at=0.3, tint='gold', z=(1.0, 1.25), ang=18)

ACT(34.94, 'II. THIS BERKSHIRE', 'scale turn: the barn becomes the empire. Plates of every stratum slam down on '
    'their hinges; the brands of the holding company deposited one per beat; grain becomes shares; the barn '
    'lifts to show the balance sheet; greed taught to heirs in training films and sales cartoons')
REL = 'EVERYBODY RELAX.'
S(34.94, 'E', '8ba293db', at=3.0, ang=12, type=((REL, 'THIS A BARN.'), [34.94, 37.1]))
S(36.05, 'E', 'c3bc9cd6', at=8.0, ang=-18, z=(1.1, 1.3), type=((REL, 'THIS A BARN.'), [36.05, 37.1]))
S(37.1, 'E', '8ba293db', at=7.0, tint='bronze', ang=30, z=(1.5, 1.15), type=((REL, 'THIS A BARN.'), [37.1, 37.1]))
S(38.51, 'E', '600f0eb3', at=17.5, hin='top', ang=-22)
S(39.6, 'E', '67f1daa0', at=14.0, hin='left', tint='bronze', ang=30, ns=1)
S(40.55, 'E', 'bdcf0d5c', at=0.5, hin='right', ang=8, ns=1)
S(41.27, 'E', 'f0fa9f44', at=0.0, hin='top', tint='steel', ang=-12)
S(42.4, 'E', '599b1a2e', at=0.0, hin='bottom', ang=-35, fl=1.3, gam=0.8)
S(43.5, 'E', 'c2682a79', at=0.0, hin='left', tint='verd', ang=30)
S(44.61, 'E', 'f942c683', at=0.3, tint='gold', ang=-8)
S(45.78, 'E', 'c511aae4', at=1.0, tint='bronze', ang=20, type=((REL, 'THIS BERKSHIRE.'), [45.78, 46.6]))
BR = [('b60d2e57', 7.0, 'gold'), ('8fc42ff9', 0.5, 'steel'), ('683d17db', 0.0, 'copper'), ('edfe5b00', 5.0, 'steel'),
      ('b58f0372', 1.0, 'bronze'), ('18d9bf16', 0.5, 'copper'), ('e0e5ab5a', 2.0, 'steel'), ('95189fec', 1.0, 'gold'),
      ('a71b33dd', 0.0, 'steel'), ('45cc7bca', 1.0, 'gold')]
for j, (i8, at, tn) in enumerate(BR):   # the brands of the empire land one per beat (0.55 s)
    S(47.54 + 0.55 * j, 'E', i8, at=at, tint=tn, hin=['top', 'left', 'bottom', 'right'][j % 4], ang=(-1) ** j * (10 + 7 * j), ns=1)
S(53.34, 'E', 'c511aae4', at=6.0, z=(1.0, 1.35), ang=-6)
S(54.32, 'E', 'f0fa9f44', at=14.5, tint='steel', ang=24)
S(55.62, 'E', 'f9d2bac5', at=0.5, tint='verd', ang=-30, z=(1.0, 1.3))
S(56.37, 'E', 'c2682a79', at=1.5, tint='steel', ang=12)
S(57.31, 'E', '8070ee80', at=1.0, ang=4)
S(58.5, 'E', 'f036a407', at=7.0, tint='gold', ang=-20)
S(58.94, 'E', '0755ead4', at=2.0, tint='gold', ang=30, ns=1)
S(60.35, 'E', '600f0eb3', at=19.0, ang=-22, z=(1.0, 1.25))
S(61.55, 'E', 'aab1cec3', at=2.0, tint='gold', ang=14, z=(1.4, 1.1), hout=('bottom', 0.7))   # the barn becomes paper
S(62.81, 'E', '3b9d2889', at=1.0, tint='steel', ang=8)
S(63.68, 'E', '9af58e95', at=3.0, tint='steel', ang=-14)
S(64.4, 'E', '5b5fe38d', at=2.0, tint='gold', ang=26)
S(65.07, 'E', '3ad13043', at=2.0, tint='steel', ang=-28)
S(65.97, 'E', 'c8e6dab7', at=12.5, tint='bronze', ang=16, z=(1.0, 1.2))
S(67.99, 'E', 'ba572c86', at=0.5, tint='bronze', ang=-8)
S(68.58, 'E', '3b9d2889', at=9.8, tint='steel', ang=34)
S(69.62, 'E', 'b4153531', at=5.0, tint='gold', z=(1.2, 1.5), ang=-14, ns=1)

ACT(70.84, 'III. THE ORACLE', 'POV/medium turn: the engraved caricature arrives, from behind, then from below, '
    'lenses opaque with numbers; the long fingers round the can; "wait until you lost your youth" = clocks and '
    'shifts; the instrumental is the burner sequence: the frog in the pot, a hand clicks the knob up, his '
    'shadow over the workers, and the first COLOUR in the film: the money reflected in his lenses')
S(70.84, 'K', scene='back', turn=0.3, box=(100, 80, 900, 1100), box1=(200, 250, 800, 800), bg='dark')
S(72.14, 'K', scene='bust', expr='sly', kw=dict(EVR, lens='ticker'), flare_at=72.59, box=LOW, box1=LENS, glow=0.5, ul=0.8, keep='lens,flare')
S(73.76, 'E', 'c8187763', at=3.0, tint='gold', c=(0.5, 0.65, 0.5, 0.35), ang=-16)
S(75.2, 'K', scene='bust', expr='gold', kw=dict(EVR, lens='gold'), box=(60, 200, 940, 1250), box1=(160, 260, 840, 1000), glow=0.9, ul=1.0, ns=1)
S(76.16, 'E', 'b4153531', at=4.0, tint='gold', z=(1.0, 1.25), ang=20)
S(77.09, 'K', scene='desk', pose='paper', box=(560, 120, 1360, 570), box1=(660, 170, 1260, 508), bg='ember', glint_at=77.8)
S(78.83, 'K', scene='can', box=(200, 120, 1060, 820), bg='dark', tint='copper')
S(79.92, 'E', '54555588', at=0.5, ang=-10, lvl=1.1, gam=0.7)
S(80.99, 'E', 'e929bb69', at=0.0, tint='gold', ang=30)
S(82.1, 'K', scene='palm', k=1.0, close=0.5, tint='gold', bg='#2a1a10', ns=1)
S(83.28, 'E', 'ac2008e0', at=1.0, tint='steel', ang=-6)
S(84.06, 'E', '5a8ed43b', at=1.0, ang=22)
S(85.3, 'E', 'd2ed8576', at=2.0, ang=-18)
S(86.77, 'E', 'c2a64396', at=2.0, ang=8)
S(88.0, 'E', 'c7d6c14d', at=0.3, tint='steel', ang=-30, ns=1)
S(89.01, 'E', '2ffdfa49', at=1.0, tint='steel', ang=12, z=(1.0, 1.4))
S(90.11, 'K', scene='bust', kw=dict(EVL), box=(150, 250, 850, 1100), box1=(250, 280, 750, 800), tint='ember', ul=0.9)
S(91.92, 'K', scene='stroke', heat=0.15, bg='#d9c29a', keep='')
S(93.46, 'E', '623f5067', at=1.0, tint='steel', ang=-14, z=(1.0, 1.2))           # stand-in: the bespectacled man turned half away
S(94.7, 'E', 'b42b8986', at=2.0, tint='steel', c=(0.5, 0.7, 0.5, 0.3), ang=-4)
S(95.6, 'E', 'f2894ed0', at=3.0, tint='steel', ang=18)
S(97.07, 'E', '07519298', at=0.5, tint='bronze', ang=-26)
S(98.3, 'K', scene='frog', heat=0.15, bg='#d9c29a', keep='fire', ns=1)
S(99.53, 'K', scene='burner', notches=[100.38], turn0=0.2, box=KNOB, keep='fire', glow=0.3)
S(101.0, 'E', '704b05e2', at=2.0, ang=14, ns=1)
S(102.2, 'E', 'd1a53bd9', at=0.5, tint='steel', ang=-20)
S(103.3, 'E', '5470d346', at=0.2, tint='steel', ang=30, ns=1)
S(104.43, 'K', scene='palm', k=1.0, close=0.4, tint='gold', bg='#2a1a10')        # a click of the burner pays
S(105.5, 'E', '7d284657', at=1.0, tint='verd', ang=-10, ns=1)
S(106.6, 'E', '693dc5be', at=1.0, tint='steel', ang=16, ns=1)
S(107.26, 'E', '0dcb05f1', at=2.0, ang=-30)
S(108.36, 'K', scene='shadow', grow0=0.0, grow1=0.45, glint_at=109.49)
S(110.6, 'E', 'f5f048cf', at=0.3, tint='steel', ang=6, ns=1)
S(111.8, 'K', scene='burner', notches=[112.3, 113.52], turn0=0.36, box=KNOB, box1=WIDE, keep='fire', glow=0.4, ns=1)
S(114.09, 'E', '0407058f', at=1.0, ang=-16, tk=0.25)
S(115.25, 'E', 'c2a64396', at=4.0, ang=24)
S(116.34, 'K', scene='bust', kw=dict(lens='ticker', **MENACE), box=LENS, box1=(260, 300, 740, 520), reflect='8d13b8fc', rat=1.0, glow=0.3)

ACT(117.42, 'IV. THE WILL (midpoint)', 'escalation: lyric of record cut into the plates; the fortune handed '
    'down as money freight; the empty chair; the burner up two notches; the king with no kingdom in gold; '
    'his shadow now fills the wall and the lenses reflect gold in colour; the cathedrals and orchestras he '
    'never commissioned vs the accounting department; colour begins to tint the gold')
S(117.42, 'E', 'a589e5d3', at=0.5, tint='steel', ang=12, type=((REL, 'THIS A WILL.'), [117.42, 118.35]))
S(119.9, 'E', 'b8bd8d63', at=1.0, tint='gold', ang=-18, z=(1.0, 1.3), lvl=0.62, type=(('THIS IS BILL.',), [120.1]), ns=1)
S(121.3, 'E', 'e5836bb8', at=6.5, tint='gold', ang=12, z=(1.2, 1.5), ns=1)
S(122.61, 'E', 'f221f77a', at=1.0, tint='gold', ang=26)
S(123.22, 'E', 'c20c3729', at=1.0, tint='gold', ang=-8)
S(124.3, 'E', '623e9711', at=0.5, tint='gold', ang=34, ns=1)
S(125.42, 'K', scene='palm', k=1.0, close=1.0, tint='gold', bg='#2a1a10')
S(127.09, 'E', '000f3579', at=2.5, ang=-20)
S(128.4, 'E', 'c40401a6', at=2.0, tint='steel', ang=10, ns=1)
S(129.7, 'E', '6a6f1d6a', at=7.0, tint='gold', ang=-28, ns=1)
S(130.84, 'E', 'f22b6dc8', at=0.8, tint='gold', ang=18, tk=0.3)
S(132.2, 'E', 'b1c278e3', at=1.0, tint='steel', ang=-12, ns=1)
S(133.43, 'E', '91eea98b', at=1.0, tint='gold', ang=24)
S(134.52, 'E', '715d2a98', at=1.0, tint='gold', tk=0.4, z=(1.0, 1.3), ang=-6)
S(135.58, 'K', scene='bust', expr='gold', kw=dict(EVL, lens='gold'), box=(440, 320, 720, 520), box1=(400, 290, 760, 560), glow=0.8, ul=0.5)   # ECU: one gold lens
S(137.3, 'E', 'e5836bb8', at=5.0, tint='gold', ang=30, ns=1)
S(138.74, 'K', scene='chair', bg='ember', style='silhouette')
S(140.21, 'E', '408b1444', at=3.0, tint='steel', ang=-18)
S(140.77, 'K', scene='frog', heat=0.4, box=(200, 240, 800, 800), bg='#d9c29a', keep='fire', glow=0.3)
S(142.3, 'K', scene='burner', notches=[143.6], turn0=0.48, box=KNOB, keep='fire', glow=0.5, ns=1)
S(144.66, 'E', '72581186', at=3.5, tint='gold', z=(1.45, 1.65), ang=-20)
S(145.07, 'E', '799360eb', at=0.5, tint='gold', ang=14)
S(146.5, 'E', '86990282', at=1.0, tint='gold', tk=0.4, ang=-30, ns=1)
S(147.6, 'E', '8ffeee5d', at=4.0, tint='gold', tk=0.5, ang=8, ns=1)
S(149.3, 'K', scene='shadow', grow0=0.35, grow1=1.0, glint_at=150.45)
S(151.61, 'K', scene='bust', expr='sly', kw=dict(EVR, lens='gold'), box=(150, 380, 850, 1200), box1=(260, 300, 740, 600), reflect='c7589243', rat=0.2, glow=0.5, ul=0.85)
S(153.73, 'E', '8ba44aa3', at=1.0, tint='gold', c=(0.5, 0.75, 0.5, 0.3), z=(1.1, 1.3), ang=-12)
S(155.85, 'E', '14b7801e', at=1.0, ang=20)
S(156.99, 'E', '0c0f4cbf', at=7.0, tint='steel', ang=-24)
S(158.01, 'E', 'ec168197', at=0.5, tint='gold', tk=0.5, ang=6)
S(159.3, 'E', 'c8187763', at=6.0, tint='gold', tk=0.5, ang=-34, ns=1)
S(160.66, 'K', scene='desk', pose='paper', turn=0.5, box=(-1300, -900, 3200, 1900), box1=(-700, -500, 2600, 1600), bg='dark', glint_at=161.6)   # tiny at the window
S(162.81, 'K', scene='stroke', heat=0.5, lt0=1.2, bg='#d9c29a', keep='fire', tk=0.15)   # the hand on the lid again, the water warmer
S(164.13, 'E', 'f22b6dc8', at=0.3, tint='gold', tk=0.5, ang=22)
S(165.42, 'E', 'bbccfe44', at=4.0, tint='steel', ang=-10)
S(166.6, 'E', '70032bb6', at=2.0, tint='steel', ang=28)
S(167.66, 'E', '88b6baf2', at=3.0, tint='steel', ang=-22)
S(168.5, 'E', 'a9712ff1', at=6.0, tint='steel', ang=12)
S(169.73, 'E', '2ffdfa49', at=3.0, tint='steel', ang=-36, z=(1.2, 1.6))
S(171.0, 'K', scene='frog', heat=0.5, box=(220, 260, 780, 760), bg='#d9c29a', keep='fire', glow=0.4, ns=1)

ACT(172.19, 'V. THE SOUL AND THE MOAT', 'the Oracle huge, lenses flaring white on "soul"; the burner again, the '
    'water boils; the soul as a depreciating asset in green numbers; heaven in gold; eternity in an hourglass; '
    'the moat floods the little houses and everything goes down the drain; "this a grave"; "this how you save"; '
    'hand-tinting rises under the lines')
S(172.19, 'K', scene='bust', kw=dict(EVL), box=(230, 330, 770, 560), box1=(290, 360, 710, 520), ul=0.4, gam=1.2)   # the eyes behind the glass: hooded, flat
S(173.62, 'E', 'c511aae4', at=8.0, tint='gold', tk=0.3, ang=-12)
S(175.0, 'E', '8d13b8fc', at=5.0, tint='gold', tk=0.5, ang=24, ns=1)
S(175.7, 'K', scene='bust', kw=dict(EVR, lens='white'), flare_at=176.1, box=(60, 450, 940, 1300), box1=(230, 260, 770, 620), glow=0.9, ns=1, ul=0.9, keep='lens,flare')
S(177.04, 'K', scene='burner', notches=[177.62], turn0=0.6, box=KNOB, box1=WIDE, keep='fire', glow=0.5, tk=0.25)
S(178.78, 'E', 'ffa9938b', at=1.0, tk=0.2, ang=-18, gam=1.6, lvl=0.9)
S(180.0, 'E', '6e3fa731', at=1.0, tint='verd', ang=30, ns=1)
S(180.92, 'K', scene='bust', expr='sly', kw=dict(EVL, lens='ticker'), box=(290, 330, 710, 540), box1=(230, 260, 770, 600), reflect='221ee09a', rat=1.0, glow=0.3, ul=0.6)
S(182.8, 'C', '221ee09a', at=2.0, eng=0.55, ns=1)
S(183.9, 'E', 'c8187763', at=2.0, tint='gold', tk=0.6, ang=-20, ns=1)
S(184.9, 'C', '8813bc14', at=2.6, eng=0.7, warm=0.4)
S(186.72, 'K', scene='can', box=(200, 120, 1060, 820), bg='dark', tk=0.2)
S(188.9, 'E', '1f856017', at=1.0, tint='steel', ang=10, ns=1)
S(190.02, 'E', 'd799093a', at=4.0, tint='steel', ang=-26)
S(191.54, 'E', 'e929bb69', at=0.5, tint='gold', tk=0.5, ang=20)
S(192.25, 'E', '715d2a98', at=1.0, tint='gold', tk=0.7, ang=-10)
S(193.5, 'E', '85675fa1', at=0.5, tint='verd', tk=0.5, ang=26)
S(194.59, 'E', 'c0011d91', at=1.0, tint='verd', tk=0.3, ang=-14)
S(195.16, 'E', 'c3557b98', at=0.5, tint='verd', ang=8)
S(196.4, 'K', scene='sink', tint='verd', tk=0.5, keep='', ns=1)
S(198.0, 'E', 'aebd6237', at=1.0, tint='verd', ang=-30, z=(1.0, 1.4))
S(199.44, 'E', 'd4d951cf', at=14.0, tint='steel', ang=16, type=((REL, 'THIS A GRAVE.'), [199.44, 201.9]))
S(200.3, 'E', 'ba81ec8c', at=0.5, tint='steel', c=(0.5, 0.40, 0.5, 0.40), z=(1.6, 1.75), ang=-24, type=((REL, 'THIS A GRAVE.'), [200.3, 201.9]))
S(202.05, 'E', '1f856017', at=2.5, tint='steel', ang=4, z=(1.0, 1.3), type=((REL, 'THIS A GRAVE.'), [202.05, 202.05]))
S(203.3, 'K', scene='frog', heat=0.72, box=(220, 260, 780, 760), bg='#d9c29a', keep='fire', glow=0.5, tk=0.2, ns=1)
S(204.93, 'K', scene='shadow', grow0=0.6, grow1=1.0, glint_at=205.8)
S(206.08, 'K', scene='bust', kw=dict(EVR, lens='gold'), box=(260, 300, 740, 560), box1=(300, 340, 700, 500), reflect='5b5fe38d', rat=0.5, glow=0.5, ul=0.6)
S(207.18, 'E', '2b7dc36c', at=1.0, tk=0.3, ang=-16)
S(208.22, 'E', '69209186', at=0.2, tint='steel', ang=22, type=((REL, 'THIS HOW YOU SAVE.'), [208.22, 210.8]))
S(210.6, 'E', 'ed6c2a94', at=1.0, tint='gold', tk=0.6, ang=-12, type=((REL, 'THIS HOW YOU SAVE.'), [210.6, 210.8]), ns=1)
S(212.3, 'E', '2bb4feb2', at=11.0, tint='gold', tk=0.5, ang=20, z=(1.05, 1.2), c=(0.5, 0.28, 0.5, 0.32), ns=1)   # the SAVINGS window
S(214.01, 'K', scene='palm', k=1.0, close=1.0, tint='gold', bg='#2a1a10', tk=0.3)
S(215.6, 'K', scene='frog', heat=0.85, box=(160, 200, 840, 860), bg='#d9c29a', keep='fire', glow=0.5, tk=0.3, ns=1)

ACT(217.29, 'VI. YOU SAVED', 'the most intense act: a cut on nearly every onset; saving, crash, cold house, '
    'the banquet applauding, the empty plate vs the billionaire\'s dessert in full-colour ad stock; the Oracle '
    'as "financial saint" haloed in white flare; the frog reaches the boil and the pan bursts into flame')
S(217.29, 'E', '69209186', at=1.2, tint='steel', ang=-30)
S(218.45, 'E', 'adf899c9', at=1.0, tk=0.3, ang=14)
S(219.5, 'C', '4d9c1fbd', at=0.5, eng=0.5, ns=1)
S(220.17, 'E', '2bb4feb2', at=4.6, tint='steel', ang=-20, z=(1.05, 1.2))          # the BANK on the corner
S(220.97, 'E', 'c3be0375', at=0.3, tint='steel', ang=26)
S(221.88, 'E', '5d528b30', at=1.0, ang=-8, z=(1.0, 1.1))
S(222.6, 'E', 'fd923380', at=1.0, tint='verd', ang=30, ns=1)
S(223.5, 'E', '8654fdf2', at=1.5, tint='gold', tk=0.55, ang=-10, ns=1)
S(224.48, 'E', '8b94b9e1', at=3.0, tint='gold', tk=0.45, ang=-14)
S(225.27, 'K', scene='bust', expr='flare', kw=dict(EVR, lens='white'), flare_at=225.8, tint='gold', box=(100, 150, 900, 1150), box1=(180, 220, 820, 1000), glow=1.4, ul=0.7, keep='lens,flare')   # the saint's halo
S(226.41, 'E', '206f4074', at=8.5, ang=18)
S(227.45, 'E', '87cbc3ca', at=6.0, z=(1.35, 1.5), ang=-24)
S(228.03, 'E', 'a43e2358', at=0.5, tint='steel', ang=6)
S(229.06, 'E', '704b05e2', at=4.0, tk=0.4, ang=-32)
S(230.14, 'C', '05242181', at=0.0, eng=0.3)
S(231.0, 'C', 'b60d2e57', at=8.0, eng=0.3, ns=1)
S(231.62, 'K', scene='bust', expr='lean', kw=dict(EV, yaw=0.3, roll=-0.2, lean=1.0, lens='white'), flare_at=232.0, box=(200, 420, 800, 1250), box1=(120, 250, 880, 1250), glow=0.9, ul=0.9, keep='lens,flare')
S(233.36, 'C', 'c7589243', at=0.2, eng=0.4)
S(234.44, 'C', '325aa49a', at=2.0, eng=0.4)
S(235.81, 'E', '206f4074', at=9.5, ang=-12)
S(236.4, 'C', '8ffeee5d', at=8.0, eng=0.35)
S(237.55, 'E', 'fae13ae5', at=2.0, tint='gold', ang=24)
S(238.29, 'E', '988e2d32', at=1.0, tint='gold', tk=0.4, ang=-18)
S(239.4, 'E', 'db558592', at=5.0, tint='gold', tk=0.3, ang=10, ns=1)
S(240.11, 'K', scene='frog', heat=0.97, box=(160, 200, 840, 860), bg='#d9c29a', keep='fire', glow=0.7, tk=0.4)
S(240.67, 'C', '35524093', at=0.5, eng=0.4)
S(241.6, 'K', scene='burner', notches=[241.9], turn0=0.8, box=KNOB, box1=WIDE, keep='fire', glow=0.7, tk=0.4, ns=1)
S(242.9, 'E', '6e3fa731', at=3.0, tint='verd', tk=0.5, ang=-24, ns=1)
S(243.6, 'K', scene='bust', expr='lean', kw=dict(EVL, lean=1.0, lens='gold'), box=(230, 250, 770, 560), box1=(280, 320, 720, 500), reflect='8d13b8fc', rat=2.0, glow=0.5, ul=0.6, ns=1)
S(244.52, 'C', '8d13b8fc', at=0.5, eng=0.5)

ACT(244.88, 'VII. THE LITTLE HOUSE', 'the reel\'s proof scene, rebuilt to never hold: the house re-bitten as hard '
    'cuts; five strata slam down on beats; each "not" lifts a plate on its hinge; in the gap he turns the '
    'burner a last time; "Just" lifts the barn; at "imagine evaluating" the plate lets go into FULL COLOUR; '
    'the empty chair still rocking; the fortune breaks into coloured houses that re-flow from train to jewels '
    'to trading floor to skyline to gold, counted toward a million and cut one power short')
S(244.88, 'E', '2829a4c6', at=6.0, ang=14, z=(1.0, 1.1))
S(245.66, 'E', '2f6a257f', at=0.3, ang=38)
S(246.76, 'E', '2829a4c6', at=7.2, z=(1.3, 1.45), ang=-18)
S(248.13, 'E', '211e6206', at=1.0, ang=50)
S(249.02, 'E', '2829a4c6', at=8.6, z=(1.0, 1.12), ang=-30)
S(250.25, 'E', '50c3bced', at=1.0, tint='gold', ang=-22)                           # ownership: the safes
S(250.87, 'E', '0fa14077', at=1.0, hin='left', tint='steel', ang=8, ns=1)           # factories
S(251.4, 'E', 'aefd8722', at=0.5, tint='verd', ang=-35, z=(1.1, 1.3))                # utilities
S(251.96, 'E', '70d2b297', at=2.0, hin='top', tint='copper', ang=30, ns=1)          # railroads
S(252.49, 'E', '70d2b297', at=5.0, tint='copper', ang=-12, z=(1.2, 1.0), hout=('left', 0.75), ns=1)
S(254.58, 'E', 'aefd8722', at=2.5, tint='verd', ang=30, hout=('top', 0.76), ns=1)
S(255.36, 'E', '0fa14077', at=4.0, tint='steel', ang=-35, hout=('right', 0.56), ns=1)
S(256.24, 'E', '50c3bced', at=6.0, tint='gold', ang=8, hout=('bottom', 0.64), ns=1)
S(257.08, 'E', 'c511aae4', at=3.0, tint='gold', ang=-16, ns=1)
S(258.6, 'K', scene='back', turn=0.5, box=(-300, -200, 1300, 1400), box1=(250, 200, 750, 700), bg='dark', glint_at=259.9)
S(260.48, 'K', scene='burner', notches=[261.0], turn0=0.85, box=KNOB, keep='fire', glow=0.7, tk=0.3)
S(261.6, 'K', scene='frog', heat=1.0, box=(220, 260, 780, 760), bg='#d9c29a', keep='fire,frog', glow=0.8, tk=0.4)
S(262.99, 'E', '600f0eb3', at=21.0, hout=('bottom', 0.38), ang=-22, ns=1)
S(263.38, 'E', '2829a4c6', at=9.5, ang=54, z=(1.15, 1.2), ns=1)
S(263.84, 'K', scene='house', lights=0.6, night=0.1, bg='dusk', raw=1, eng=(1.0, 0.0), box=(160, 120, 900, 800), box1=(60, 40, 1000, 880))   # the plate lets go: full colour
S(265.0, 'C', 'ec168197', at=1.0, eng=0.15, ns=1)
S(266.45, 'C', '7ab1892c', at=1.0, z=(1.22, 1.32), c=(0.62, 0.56, 0.62, 0.56), ns=1)   # cropped clear of the far utility pole
S(267.04, 'K', scene='chair', bg='dusk', raw=1, box=(-80, 0, 1200, 960), box1=(100, 150, 1000, 900))
S(268.46, 'C', 'b4153531', at=5.0, z=(1.0, 1.15))
S(269.62, 'C', 'b28831bb', at=3.0)
S(270.71, 'C', 'f318ecae', at=2.0, z=(1.0, 1.15))
MOSAIC[:] = [(snap(t_), s_, src, at, z) for t_, s_, src, at, z in [
    (271.7, 32, 'house', 0.0, 1.0),          # the little house, drawn in houses
    (272.71, 24, 'f942c683', 0.3, 1.0),      # the streamliner
    (273.86, 20, '45cc7bca', 0.5, 1.0),      # jewels
    (274.74, 16, 'b60d2e57', 8.0, 1.0),      # the Dairy Queen ad
    (275.95, 16, '715d2a98', 1.2, 1.0),      # the gold eagle
    (276.87, 14, '8ffeee5d', 8.0, 1.0),      # the red banquet table
    (278.72, 12, 'f036a407', 7.0, 1.0),      # the trading floor
    (280.74, 12, 'e91dccc9', 1.0, 1.0)]]     # a skyline made of little houses
for _m in MOSAIC: S(_m[0], 'M', None, ns=1, counter=1)     # one shot per re-sort: the houses get up on the beat
S(282.3, 'K', scene='bust', expr='sly', kw=dict(EVR, lens='ticker', ticker=[' ']), box=(330, 360, 520, 470), box1=(250, 300, 750, 560), reflect_field=1, glow=0.7, ul=0.5, keep='lens', counter=1)
S(283.62, 'K', scene='bust', expr='sly', kw=dict(EVL, lens='ticker', ticker=[' ']), box=(240, 280, 760, 640), box1=(60, 180, 940, 1250), reflect_field=1, glow=0.9, ul=0.85, lvl=1.12, keep='lens', counter=1)

for _a, _b in zip(L, L[1:]): _a.t1 = _b.t0
L[-1].t1 = T_END
assert all(s.t1 > s.t0 for s in L), [(s.t0, s.t1) for s in L if s.t1 <= s.t0]

# =====================================================================================  frames
FALL = 0.30


def frame_of(i, T, cache):
    s = L[i]; p = s.p; lt = T - s.t0
    img = s.render(T); shake = 0.0
    if 'hin' in p and lt < FALL and i > 0:
        if 'prev' not in cache: cache['prev'] = L[i - 1].render(L[i - 1].t1 - 1 / FPS)
        v = lt / FALL; img = overlay_hinged(cache['prev'], img, 96 * (1 - v * v), p['hin'])
    if 'hin' in p and 0 <= lt - FALL < 0.4: shake = math.exp(-(lt - FALL) * 12)
    if 'hout' in p and i + 1 < len(L):
        side, d = p['hout']
        if T > s.t1 - d:
            if 'next' not in cache: cache['next'] = L[i + 1].render(L[i + 1].t0)
            v = (T - (s.t1 - d)) / d
            img = overlay_hinged(img, cache['next'], 0, side) if False else _lift(cache['next'], img, 178 * ease(v) ** 1.3, side)
    shake += 0.6 * pulse(T, [(a, s_) for a, s_ in accents(s.t0, s.t1, 0.5)], 0.12)
    dx = 3.0 * math.sin(T * 0.9) + 2.0 * math.sin(T * 2.3 + 1) + shake * 9 * math.sin(T * 90)
    dy = 2.0 * math.sin(T * 0.7 + 2) + shake * 7 * math.cos(T * 77)
    if s.kind == 'C': dx += 1.2 * math.sin(T * 31); dy += 1.5 * math.sin(T * 47)     # gate weave
    im = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
    sc = 1.025
    im = im.transform((W, H), Image.AFFINE, (1 / sc, 0, (W - W / sc) / 2 - dx, 0, 1 / sc, (H - H / sc) / 2 - dy), Image.BILINEAR)
    return np.asarray(im)


def _lift(under, top, theta, side):
    """the top plate swings up past the lens on its hinge, showing the plate beneath."""
    return overlay_hinged(under, top, theta, side) if theta < 179 else under


def frames_range(s):
    a = int(math.ceil(s.t0 * FPS - 1e-6)); b = int(math.ceil(s.t1 * FPS - 1e-6))
    return range(a, min(b, NFR))


def shot_file(i): return os.path.join(SHOTD, f'{i:03d}_{L[i].key()}.mp4')


def render_shot(i):
    fn = shot_file(i)
    if os.path.exists(fn): return i, 0.0
    t0 = time.time(); cache = {}
    tmp = fn + '.tmp.mp4'
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', tmp],
                          stdin=subprocess.PIPE)
    for k in frames_range(L[i]):
        pr.stdin.write(frame_of(i, k / FPS, cache).tobytes())
    pr.stdin.close(); pr.wait()
    os.replace(tmp, fn)
    return i, time.time() - t0


def shot_at(T):
    return max(i for i, s in enumerate(L) if s.t0 <= T + 1e-9)


def still(T):
    return frame_of(shot_at(T), T, {})


def cut_list():
    rows = []
    for i, s in enumerate(L):
        d = s.t1 - s.t0
        what = s.src or (s.p.get('scene') and 'cast:' + s.p['scene']) or s.kind
        rows.append((i, s.t0, s.t1, d, s.kind, what, s.p.get('tint', ''), d > 2.5))
    return rows


def main():
    if '--list' in sys.argv:
        for r in cut_list(): print('%3d %7.2f %7.2f %5.2f %s %-14s %-7s %s' % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], 'HOLD>2.5' if r[7] else ''))
        print(len(L), 'shots; mean', round(T_END / len(L), 2), 's'); return
    if '--strip' in sys.argv: make_strip(); return
    if '--ledger' in sys.argv: print(len(make_ledger()), 'sources'); return
    if '--still' in sys.argv:
        for x in sys.argv[sys.argv.index('--still') + 1].split(','):
            Image.fromarray(still(float(x))).save(os.path.join(OUT, f'still_{float(x):07.2f}.png'))
        return
    only = None
    if '--shots' in sys.argv:
        a, b = map(float, sys.argv[sys.argv.index('--shots') + 1].split(':'))
        only = [i for i, s in enumerate(L) if s.t1 > a and s.t0 < b]
    todo = [i for i in (only or range(len(L))) if not os.path.exists(shot_file(i))]
    for s in L:
        for i8 in [s.src, s.p.get('reflect')] + [st[2] for st in s.p.get('steps', [])]:
            if i8: meta(i8)
    todo.sort(key=lambda i: -(L[i].t1 - L[i].t0) * (3 if L[i].kind == 'F' else 1))
    from multiprocessing import Pool
    t0 = time.time()
    with Pool(int(os.environ.get('NPROC', 4))) as pool:
        for n, (i, dt) in enumerate(pool.imap_unordered(render_shot, todo)):
            print(f'[{n + 1}/{len(todo)}] shot {i} {L[i].t0:.2f} {dt:.0f}s  elapsed {time.time() - t0:.0f}s', flush=True)
    if only is not None: return
    keep = {os.path.basename(shot_file(i)) for i in range(len(L))}
    for f in glob.glob(os.path.join(SHOTD, '*.mp4')):
        if os.path.basename(f) not in keep: os.remove(f)
    lst = os.path.join(OUT, 'concat.txt')
    open(lst, 'w').write(''.join(f"file '{shot_file(i)}'\n" for i in range(len(L))))
    vid = os.path.join(OUT, 'video.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', vid], check=True)
    # mux the UNALTERED master (sweep/harness.write_reel: master 0 -> 284.955, AAC), video at crf 21
    fin = os.path.join(OUT, 'final.mp4')
    # the engraved line texture is high-entropy: crf 21 gives ~420 MB, so a two-pass x264 at a fixed
    # bitrate keeps the film under the 120 MB budget (the audio is the master, AAC-encoded, not edited)
    br = os.environ.get('VBR', '2900k'); pl = os.path.join(OUT, 'x264pass')
    base = ['ffmpeg', '-v', 'error', '-y', '-i', vid, '-ss', '0', '-t', f'{T_END}', '-i', MASTER, '-map', '0:v', '-map', '1:a',
            '-c:v', 'libx264', '-preset', 'slow', '-b:v', br, '-pix_fmt', 'yuv420p', '-r', '24', '-passlogfile', pl]
    subprocess.run(base + ['-pass', '1', '-an', '-f', 'mp4', '/dev/null'], check=True)
    subprocess.run(base + ['-pass', '2', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', fin], check=True)
    for f in glob.glob(pl + '*'): os.remove(f)
    print('wrote', fin, os.path.getsize(fin) / 1e6, 'MB')


def make_strip():
    """1 fps tiles of the finished film, split in two halves (each < 1.5 MB)."""
    fin = os.path.join(OUT, 'final.mp4')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', fin, '-vf', 'fps=1,scale=192:108', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 108, 192, 3)
    half = (len(fr) + 1) // 2
    for k, (a, b) in enumerate([(0, half), (half, len(fr))]):
        cols = 12; n = b - a; rows = (n + cols - 1) // cols
        im = Image.new('RGB', (cols * 194, rows * 122), (0, 0, 0)); d = ImageDraw.Draw(im)
        for j in range(n):
            x, y = (j % cols) * 194, (j // cols) * 122
            im.paste(Image.fromarray(fr[a + j]), (x, y + 12)); d.text((x + 2, y), f'{a + j}s', fill=(255, 220, 120))
        im.save(os.path.join(HERE, 'final-strip.jpg' if k == 0 else 'final-strip-2.jpg'), quality=72)


CHECK = {k: 'repair pass: native frames every 0.5 s across the used window viewed (out of the burin); no caricature, no minstrel/blackface, no gallows-like shapes'
         for k in '13490c03 1039f3d2 8ba293db aab1cec3 e0e5ab5a 623f5067 2bb4feb2 5d528b30 fd923380 8654fdf2 8b94b9e1 50c3bced 0fa14077 aefd8722 70d2b297 7ab1892c f318ecae e91dccc9 f036a407'.split()}
CHECK['7ab1892c'] += '; a far utility pole at the left edge is cropped out of frame (c=0.62, z>=1.22)'
CHECK['5d528b30'] += '; All My Babies (1953) documentary, used respectfully as the cold house'
CHECK['fd923380'] += '; All My Babies (1953) documentary, the household basin'
BRANDS = {'683d17db': 'Verkade branded chocolate box lid (verbatim mark)', '8fc42ff9': 'DRINK Coca-Cola sign (verbatim mark) - clear before release',
          'b60d2e57': 'Dairy Queen ad (verbatim mark) - clear before release', 'f036a407': 'NYSE signage (verbatim mark)',
          '2bb4feb2': 'generic BANK / SAVINGS signage (diegetic)'}


def make_ledger():
    uses = {}
    for i, s in enumerate(L):
        items = []
        if s.src: items.append((s.src, s.p.get('at', 0.0), (s.t1 - s.t0 + 0.6) * abs(s.p.get('sp', 1.0)), 'shot'))
        if s.p.get('reflect'): items.append((s.p['reflect'], s.p.get('rat', 0.0), s.t1 - s.t0, 'reflected in the Oracle\'s lenses'))
        for st in s.p.get('steps', []): items.append((st[2], st[3], 4.0, 'dollar-field target picture'))
        if s.kind == 'M':
            m_ = [m for m in MOSAIC if abs(m[0] - s.t0) < 1e-6]
            if m_ and m_[0][2] != 'house': items.append((m_[0][2], m_[0][3], 3.5, 'house-mosaic target picture (each house = one cell)'))
        for i8, at, dur, role in items:
            m = meta(i8)
            at = min(at, max(0.0, m['win'][1] - m['win'][0] - dur))
            a = (m['src_in'] or 0) + m['win'][0] + at
            uses.setdefault(i8, {'m': m, 'uses': []})['uses'].append(dict(
                film_in=round(s.t0, 3), film_out=round(s.t1, 3), kind=s.kind, role=role,
                treatment={'E': 'engraved on ' + s.p.get('tint', 'copper') + (' + hand-tint' if s.p.get('tk') else ''),
                           'C': 'colour' + (' + burin lines' if s.p.get('eng') else ''), 'K': 'colour inside cast lenses',
                           'F': 'house-glyph field', 'M': 'house mosaic target picture'}[s.kind],
                src_in=round(a, 2), src_out=round(a + dur, 2)))
    out = []
    for i8, u in sorted(uses.items(), key=lambda kv: kv[1]['uses'][0]['film_in']):
        m = u['m']
        out.append(dict(id=m['id'], url=m['url'], page=m.get('page'), title=m['title'], year=m['year'], resolution=m['res'],
                        in_=round((m['src_in'] or 0) + m['win'][0], 2), out=round((m['src_in'] or 0) + m['win'][1], 2),
                        library=bool(m.get('lib')), rights='unverified - movingimagearchive.com clip; clear per use before release',
                        content_check=CHECK.get(i8[:8], 'viewed (5 frames across the usable window + every used frame on the 1 fps strip); no caricature found'),
                        brand_marks=BRANDS.get(i8[:8]),
                        used=u['uses']))
    json.dump(out, open(os.path.join(HERE, 'source-ledger.json'), 'w'), indent=1)
    return out


if __name__ == '__main__':
    main()
