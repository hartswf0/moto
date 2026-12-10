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
VERSION = 'v7'                          # bump to invalidate every cached shot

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
for _fn in [os.path.join(ROOT, 'out', 'live-extra.json'), os.path.join(ROOT, 'archive', 'live.json')]:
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
        m = dict(id=h['id'], url=url, page='https://www.movingimagearchive.com/sources/' + h.get('sourceSlug', ''),
                 title=h.get('sourceTitle'), year=h.get('sourceYear'), src_in=h.get('startSeconds'),
                 res=None, win=(0.0, h['endSeconds'] - h['startSeconds']), lib=False)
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
    s = 0.62 + 0.38 * np.cos((_XX / W - 0.25 - 0.18 * np.sin(t * 0.37) - lp) * 2.4 + (_YY / H) * 1.3)
    return (s * _VIG ** 0.6 + 0.06 * (_BRUSH - 0.5)) * level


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
