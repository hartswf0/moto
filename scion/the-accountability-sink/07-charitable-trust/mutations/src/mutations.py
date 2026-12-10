"""SCION mutation layer, film 07 "The Charitable Trust".
Lead ALL:067 (nostalgia) crossed with three grafts:
  A  GATE LEDGER     x IOW:S126 (film substrate as content)      + album motif: paper strip as ledger (03)
  B  STRATA          x IOW:S184 (Harris matrix, stratigraphic state graph)
  C  ASH CONSERVED   x IOW:S265 (moving image material engine, pixel particles with conservation)
All three share one physical core: a pyrolysis model (2-D heat equation + Arrhenius char rate + exothermic
front) of paper on a hotplate coil, and one SOLVER: for every frame k the coil power P_k is found by bisection so
that the frame's legible area falls to L* = 0.12 exactly when frame k+1 is placed (placement times = measured
section boundaries of src/beatgrids.json["07"]). Decomposition is the mechanic, not a caption.
usage (from album root): python3 -I 07-charitable-trust/mutations/src/mutations.py [sheet|test|all]
deterministic; single process (ffmpeg is used only as an encoder/decoder)."""
import json, os, sys, subprocess, math, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
MUT = os.path.join(ROOT, '07-charitable-trust', 'mutations')
OUT = os.path.join(MUT, 'out')
os.chdir(ROOT)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
def F(p, s): return ImageFont.truetype(p, s)

# ---------------------------------------------------------------- measured time base
BG = json.load(open('src/beatgrids.json'))['07']
CUES = json.load(open('cues.json'))['07']
SEC = [s['t0'] for s in BG['sections']]
PLACE = SEC[:7]                      # A..G placed on the first seven section boundaries (measured)
T_H = 60.0                           # cue "I'm finna face it." t0 (measured, ASR-matched)
T_H1 = 60.92                         # its t1: the coil is complete when the line ends
ENDS = PLACE[1:] + [T_H]
BEAT = BG['grid']['period_s']
FPS = 24
LSTAR = 0.12

# ---------------------------------------------------------------- relation table (ALL:067): image k, description of k+1
SHOTS = [  # key, clip id, still time (s in clip), title, year, in, out
    ('A', '408b1444-6a81-5603-9e2f-59f33e800afc', 3.0, 'Something New From Something Old', 1958, 690.557, 697.564),
    ('B', '3ddc52a5-8170-56ba-be4d-3b2f4f7c2d43', 1.0, 'The Playhouse', 1921, 664.898, 677.644),
    ('C', '15500317-dcf8-5f53-8c58-365c2a88bb47', 1.0, 'Amateur Film European Trip 1930s (Part I)', None, 1152.72, 1156.99),
    ('D', '773e6c09-bec5-5289-a970-b0fbd16a8861', 1.0, 'Reasons Why, The (Part II)', 1959, 1033.47, 1058.459),
    ('E', '8330f904-8f33-5df1-b391-233b82212017', 1.0, 'What Is Money?', 1947, 539.639, 564.497),
    ('F', 'cfcab5f2-6f99-5eeb-8a6c-fcdd7a588fe2', 1.0, 'Front Line, The', 1965, 660.227, 677.211),
    ('G', '5b135863-3d17-54f8-b720-726e16a80d9d', 1.0, 'Het crematorium Westerveld', 1925, 181.12, 190.64),
]
DESC = {  # newly authored descriptions; each is printed while the PREVIOUS image burns (one-step offset)
    'B': 'an empty stage; a painted landscape for a backdrop; the footlights still on',
    'C': 'a stone niche; a small bronze boy on a pedestal; an iron railing in front',
    'D': 'two hands pass a pink brochure; on it, a drawn handshake',
    'E': 'a fountain pen over a dollar bill, signing a ledger',
    'F': 'an open palm held out against a green wall',
    'G': 'a sentence in black-letter: the room where the ashes are handed to the family',
    'H': 'a king, seated, looking straight at you',
}
RELATION = [{'image': s[0], 'shown_from': PLACE[i], 'burns_until': ENDS[i], 'describes': chr(ord(s[0]) + 1)}
            for i, s in enumerate(SHOTS)] + [{'image': 'H', 'display_status': 'withheld', 'describes': None}]

def lyric_at(t):
    best = None
    for l in CUES['lines']:
        if l.get('timed') and l['t0'] - 0.05 <= t <= l['t1'] + 0.05: best = l['text']
    if best: return best
    if t < 30.48: return '(You cannot make a king. / You can only ask.  8x loop, untimed)'
    if t < 60.0: return '(instrumental bars between cues)'
    return '(telephone chop, untimed)'

# ---------------------------------------------------------------- stills
SW, SH = 120, 90                      # simulation grid (4:3 sheet)
def stills():
    os.makedirs(f'{OUT}/stills', exist_ok=True)
    ims = []
    for key, cid, ts, *_ in SHOTS:
        p = f'{OUT}/stills/{key}.png'
        if not os.path.exists(p):
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(ts), '-i', f'{OUT}/clips/{cid}.mp4',
                            '-frames:v', '1', p], check=True)
        im = Image.open(p).convert('RGB')
        w, h = im.size; tw = int(h * 4 / 3)
        if w > tw: im = im.crop(((w - tw) // 2, 0, (w - tw) // 2 + tw, h))
        ims.append(im)
    return ims

# ---------------------------------------------------------------- coil + pyrolysis core
def spiral_pts(n=2400):
    th = np.linspace(0.6, 2 * np.pi * 4.0, n)
    r = 0.18 + (1.30 - 0.18) * (th - th[0]) / (th[-1] - th[0])
    x, y = r * np.cos(th), r * np.sin(th) * 0.92
    legs = np.stack([np.linspace(x[-1], x[-1], 60), np.linspace(y[-1], 1.6, 60)], 1)
    return np.concatenate([np.stack([x, y], 1), legs])          # sheet units: x in [-2,2], y in [-1.5,1.5]

SPI = spiral_pts()
def coil_field():
    gx = (np.arange(SW) + 0.5) / SW * 4 - 2; gy = (np.arange(SH) + 0.5) / SH * 3 - 1.5
    X, Y = np.meshgrid(gx, gy)
    P = np.stack([X.ravel(), Y.ravel()], 1)
    d = np.full(len(P), 9.0)
    for i in range(0, len(SPI), 200):
        d = np.minimum(d, np.sqrt(((P[:, None, :] - SPI[None, i:i + 200, :]) ** 2).sum(-1)).min(1))
    S = np.exp(-(d / 0.07) ** 2).reshape(SH, SW)
    return S / S.max()
S_COIL = coil_field()

def smooth_noise(seed, sh=(SH, SW), scale=6):
    r = np.random.RandomState(seed)
    small = r.rand(sh[0] // scale + 2, sh[1] // scale + 2).astype(np.float32)
    im = Image.fromarray(small, 'F').resize((sh[1], sh[0]), Image.BICUBIC)
    a = np.asarray(im); return (a - a.min()) / (a.max() - a.min() + 1e-9)

def fuel_of(img, seed):
    g = np.asarray(img.convert('L').resize((SW, SH), Image.BILINEAR), np.float32) / 255
    return (0.65 + 0.7 * (1 - g)) * (0.6 + 0.8 * smooth_noise(seed))   # ink chars first; paper fibre noise

GEN = dict(ns=3, D=12.0, lam=0.3, k0=0.5 * math.e ** 3, Ea=3.0, q=6.0, tau_coil=0.4, dt=1 / FPS)

def lap(T):
    Tp = np.pad(T, 1, mode='edge')
    return Tp[:-2, 1:-1] + Tp[2:, 1:-1] + Tp[1:-1, :-2] + Tp[1:-1, 2:] - 4 * T

def step(T, c, fuel, src, g=GEN, cap=None):
    h = g['dt'] / g['ns']
    for _ in range(g['ns']):
        dc = g['k0'] * np.exp(-g['Ea'] / (T + 1e-3)) * (1 - c) * fuel * h
        dc = np.minimum(dc, (1 - c) if cap is None else np.maximum(cap - c, 0))
        T = T + h * (g['D'] * lap(T) + src - g['lam'] * T) + g['q'] * dc
        c = c + dc
    return T, c

def coil_drive(P, t_since):
    return P * (1 - math.exp(-max(t_since, 0) / GEN['tau_coil']))

def legible(c): return float((c < 0.5).mean())

def run_single(fuel, P, dur, record=None):
    T = np.zeros((SH, SW), np.float32); c = np.zeros((SH, SW), np.float32)
    n = int(round(dur * FPS)); rec = {}
    for i in range(n):
        T, c = step(T, c, fuel, coil_drive(P, i / FPS) * S_COIL)
        if record is not None and (i + 1) in record: rec[i + 1] = (T.copy(), c.copy())
    return T, c, rec

def solve_power(fn_L, lo=0.02, hi=80.0, it=22):
    """bisection: smallest power whose legibility at the window end is <= L*"""
    if fn_L(hi) > LSTAR: return hi, fn_L(hi)
    for _ in range(it):
        mid = math.sqrt(lo * hi)
        if fn_L(mid) > LSTAR: lo = mid
        else: hi = mid
    return hi, fn_L(hi)

# ---------------------------------------------------------------- solve (single-sheet: looks A and C)
def solve_single(fuels):
    out = []
    for k in range(7):
        dur = ENDS[k] - PLACE[k]
        P, L = solve_power(lambda P: legible(run_single(fuels[k], P, dur)[1]))
        out.append((P, L))
    return out

# ---------------------------------------------------------------- stacked joint sim (look B)
SHIELD = 0.6
def stack_sources(cs, present, Pt):
    srcs = []; trans = np.ones((SH, SW), np.float32)
    for j in range(7):
        srcs.append(Pt * S_COIL * trans)
        if present[j]: trans = trans * (1 - SHIELD * (cs[j] < 0.97))
    return srcs

COVER_CAP = 0.55   # a print covered by an intact print is oxygen-starved: it tones and chars but cannot burn through
def stack_run(state, t0, t1, P_of_t, fuels, record_times=(), obs=None):
    Ts, cs = state; Ts = [x.copy() for x in Ts]; cs = [x.copy() for x in cs]
    rec = {}; n0 = int(round(t0 * FPS)); n1 = int(round(t1 * FPS))
    rt = {int(round(t * FPS)): t for t in record_times}
    for n in range(n0, n1):
        t = n / FPS
        present = [t >= PLACE[j] for j in range(7)]
        srcs = stack_sources(cs, present, P_of_t(t))
        covered = np.zeros((SH, SW), bool)
        for j in reversed(range(7)):
            if present[j]:
                cap = np.where(covered, np.maximum(cs[j], COVER_CAP), 1.0)
                Ts[j], cs[j] = step(Ts[j], cs[j], fuels[j], srcs[j], cap=cap)
                covered = covered | (cs[j] < 0.97)
        if obs is not None and n % 6 == 0:
            for k_, v_ in harris_obs(cs, t).items(): obs[k_] = max(obs.get(k_, 0), v_)
        if (n + 1) in rt: rec[rt[n + 1]] = ([x.copy() for x in Ts], [x.copy() for x in cs], dict(obs or {}))
    return (Ts, cs), rec

def P_schedule(Ps):
    def P(t):
        if t >= T_H: return coil_drive(max(Ps) * 1.2, t - T_H) + 0.0
        k = max(i for i in range(7) if PLACE[i] <= t)
        return coil_drive(Ps[k], t - PLACE[k])
    return P

def solve_stack(fuels):
    Ps = []; z = lambda: [np.zeros((SH, SW), np.float32) for _ in range(7)]
    state = (z(), z())
    for k in range(7):
        def L_of(P):
            sch = P_schedule(Ps + [P] + [P] * (6 - k))
            st, _ = stack_run(state, PLACE[k], ENDS[k], sch, fuels)
            return legible(st[1][k])
        P, L = solve_power(L_of, it=16)
        Ps.append(P)
        state, _ = stack_run(state, PLACE[k], ENDS[k], P_schedule(Ps + [P] * (6 - k)), fuels)
    return Ps

# ---------------------------------------------------------------- rendering helpers
def up(a, w, h):
    return np.asarray(Image.fromarray(a.astype(np.float32), 'F').resize((w, h), Image.BILINEAR))

def sstep(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

HF = {}
def hfnoise(w, h, seed):
    k = (w, h, seed)
    if k not in HF:
        r = np.random.RandomState(seed + 99)
        HF[k] = np.asarray(Image.fromarray((r.rand(h // 2 + 1, w // 2 + 1) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32) / 255 - 0.5
    return HF[k]

def blur(a, r=2):
    for ax in (0, 1):
        for _ in range(r):
            a = (np.roll(a, 1, ax) + a * 2 + np.roll(a, -1, ax)) / 4
    return a

def char_sheet(img_arr, T, c, w, h, seed):
    """returns rgb (h,w,3) and alpha (h,w) of a charring print"""
    cu = up(c, w, h) + 0.09 * hfnoise(w, h, seed) * sstep(0.2, 0.8, up(c, w, h))
    Tu = up(T, w, h)
    gy, gx = np.gradient(up(blur(c), w, h))
    # paper shrinks toward holes: displace sampling along the char gradient (curl)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sx = np.clip(xx - gx * w * 0.6, 0, w - 1).astype(int); sy = np.clip(yy - gy * h * 0.6, 0, h - 1).astype(int)
    im = img_arr[sy, sx]
    lum = im.mean(-1, keepdims=True)
    sep = np.concatenate([lum * 1.05, lum * 0.82, lum * 0.55], -1)
    t1 = sstep(0.04, 0.45, cu)[..., None]
    col = im * (1 - t1) + sep * t1
    col = col * (1 - 0.93 * sstep(0.35, 0.9, cu))[..., None]
    shade = 1 + 6 * (gx - gy) * w / 120
    col = col * np.clip(shade, 0.6, 1.5)[..., None]
    e = (sstep(0.7, 0.92, cu) * (1 - sstep(0.95, 0.985, cu)) * np.clip(Tu / 1.6, 0, 1))[..., None]
    col = col + e * np.array([1.0, 0.42, 0.08]) * 1.6
    alpha = 1 - sstep(0.94, 0.975, cu)
    return np.clip(col, 0, 1), alpha

def plate(w, h, seed=5):
    r = np.random.RandomState(seed)
    n = np.asarray(Image.fromarray((r.rand(h // 4 + 1, w // 4 + 1) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    base = 0.07 + 0.05 * n
    return np.stack([base * 1.0, base * 0.95, base * 0.9], -1)

def draw_coil(canvas, rect, glow, width_px=None):
    """canvas float (H,W,3); rect = (x0,y0,w,h) of the sheet; glow 0..1"""
    x0, y0, w, h = rect
    Hc, Wc = canvas.shape[:2]
    im = Image.new('L', (Wc, Hc), 0); d = ImageDraw.Draw(im)
    pts = [(x0 + (px + 2) / 4 * w, y0 + (py + 1.5) / 3 * h) for px, py in SPI[::4]]
    lw = width_px or max(2, int(w / 55))
    d.line(pts, fill=255, width=lw, joint='curve')
    m = np.asarray(im, np.float32)[..., None] / 255
    halo = np.asarray(im.filter(ImageFilter.GaussianBlur(lw * 2.5)), np.float32)[..., None] / 255
    metal = np.array([0.22, 0.2, 0.19]); hot = np.array([1.0, 0.33, 0.06]); white = np.array([1.0, 0.8, 0.5])
    g = float(np.clip(glow, 0, 1))
    colr = metal * (1 - g) + hot * g + white * max(0, g - 0.75) * 2
    canvas[:] = canvas * (1 - m) + colr * m
    canvas[:] = canvas + halo * hot * g * 0.9
    return canvas

def gilt(canvas, rect, mw, burn=0.0):
    x0, y0, w, h = [int(v) for v in rect]
    Hc, Wc = canvas.shape[:2]
    yy, xx = np.mgrid[0:Hc, 0:Wc]
    inner = (xx >= x0) & (xx < x0 + w) & (yy >= y0) & (yy < y0 + h)
    outer = (xx >= x0 - mw) & (xx < x0 + w + mw) & (yy >= y0 - mw) & (yy < y0 + h + mw)
    ring = outer & ~inner
    dx = np.minimum(np.abs(xx - (x0 - mw)), np.abs(xx - (x0 + w + mw))); dy = np.minimum(np.abs(yy - (y0 - mw)), np.abs(yy - (y0 + h + mw)))
    dd = np.minimum(np.minimum(dx, dy), np.minimum(np.abs(xx - x0), np.abs(yy - y0)) + 0) / max(mw, 1)
    prof = 0.55 + 0.45 * np.cos(np.minimum(dx, dy) / mw * np.pi * 2.2)
    gold = np.stack([0.78 * prof + 0.12, 0.6 * prof + 0.08, 0.25 * prof + 0.04], -1)
    gold = gold * (1 - 0.8 * burn)
    canvas[ring] = gold[ring]
    return canvas

def to_img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def wrap(text, n):
    words, lines, cur = text.split(), [], ''
    for wd in words:
        if len(cur) + len(wd) + 1 > n: lines.append(cur); cur = wd
        else: cur = (cur + ' ' + wd).strip()
    return lines + ([cur] if cur else [])

# ================================================================= state builders
class World:
    def __init__(self):
        self.ims = stills()
        self.fuels = [fuel_of(im, i) for i, im in enumerate(self.ims)]
        key = json.dumps(GEN, sort_keys=True, default=float) + str(LSTAR) + str(PLACE)
        cp = f'{OUT}/solve_cache.json'; cache = json.load(open(cp)) if os.path.exists(cp) else {}
        if key not in cache.get('single', {}):
            cache.setdefault('single', {})[key] = solve_single(self.fuels); json.dump(cache, open(cp, 'w'))
        self.single = cache['single'][key]                     # [(P_k, L_k at window end)]
        self.cache_key, self.cache_path = key, cp
        self.Ps = [p for p, _ in self.single]
        self.hist = []                                         # per frame: list of (T,c) per step, float16
        for k in range(7):
            n = int(round((ENDS[k] - PLACE[k]) * FPS))
            T = np.zeros((SH, SW), np.float32); c = np.zeros((SH, SW), np.float32); h = []
            for i in range(n):
                T, c = step(T, c, self.fuels[k], coil_drive(self.Ps[k], i / FPS) * S_COIL)
                h.append((T.astype(np.float16), c.astype(np.float16)))
            self.hist.append(h)
        self.ledger_L = [legible(self.hist[k][-1][1].astype(np.float32)) for k in range(7)]
        self.arr = {}

    def P_at(self, t):
        if t >= T_H: return coil_drive(max(self.Ps), t - T_H)
        k = self.active(t); return coil_drive(self.Ps[k], t - PLACE[k])

    def glow(self, t): return float(np.clip(math.log1p(self.P_at(t)) / math.log1p(max(self.Ps)), 0, 1))

    def active(self, t):
        return max(i for i in range(7) if PLACE[i] <= t) if t < T_H else 7

    def state(self, k, t):
        """(T,c) of frame k at time t, frozen after its window"""
        if t < PLACE[k]: return None
        i = min(int(round((t - PLACE[k]) * FPS)) - 1, len(self.hist[k]) - 1)
        if i < 0: return np.zeros((SH, SW), np.float32), np.zeros((SH, SW), np.float32)
        T, c = self.hist[k][i]; T = T.astype(np.float32)
        if t > ENDS[k]: T = T * math.exp(-(t - ENDS[k]) / 1.5)     # leaves the heat: embers die
        return T, c.astype(np.float32)

    def img_arr(self, k, w, h):
        key = (k, w, h)
        if key not in self.arr:
            self.arr[key] = np.asarray(self.ims[k].resize((w, h), Image.LANCZOS), np.float32) / 255
        return self.arr[key]

# ================================================================= LOOK A: gate ledger (x IOW:S126) + motif paper strip (03)
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def strip_pos(t):
    if t >= T_H: return 6 + ease((t - T_H) / 0.3)
    k = max(i for i in range(7) if PLACE[i] <= t)
    return (k - 1) + ease((t - PLACE[k]) / 0.3) if k > 0 else 0.0

def render_A(W_, t, Wd, Hd):
    cv = plate(Wd, Hd)
    gh = int(Hd * 0.56); gw = int(gh * 4 / 3); gx = (Wd - gw) // 2 - int(Wd * 0.12); gy = (Hd - gh) // 2
    draw_coil(cv, (gx, gy, gw, gh), W_.glow(t))
    bg = cv.copy()
    pitch = int(gh * 1.16); mL = int(gh * 0.10); mR = int(gh * 0.80)
    sx0, sx1 = gx - mL, gx + gw + mR
    paper = np.array([0.86, 0.82, 0.70])
    p = strip_pos(t)
    texts = []
    for j in range(7):
        cy = Hd / 2 + (j - p) * pitch
        y0 = int(cy - gh / 2); y1 = y0 + gh
        if y1 < -pitch or y0 > Hd + pitch: continue
        # strip paper band for this frame cell (full pitch)
        b0 = max(0, int(cy - pitch / 2)); b1 = min(Hd, int(cy + pitch / 2) + 1)
        if j == 6: b1 = min(Hd, y1 + int(gh * 0.05))           # tail of the strip after G
        if b1 > b0: cv[b0:b1, sx0:sx1] = paper * (0.95 + 0.05 * hfnoise(sx1 - sx0, b1 - b0, 3)[..., None])
        # sprocket holes (substrate as content)
        for s in range(4):
            hy = int(cy - pitch / 2 + (s + 0.5) * pitch / 4)
            if 0 <= hy - 6 and hy + 6 < Hd and b0 <= hy <= b1:
                cv[hy - int(gh * 0.025):hy + int(gh * 0.025), sx0 + int(mL * 0.3):sx0 + int(mL * 0.7)] = 0.05
        st = W_.state(j, t)
        yy0, yy1 = max(0, y0), min(Hd, y1)
        if yy1 <= yy0: continue
        if st is None:      # not yet printed: unexposed paper, only its edge description
            cv[yy0:yy1, gx:gx + gw] = paper * 0.9
        else:
            T, c = st
            col, a = char_sheet(W_.img_arr(j, gw, gh), T, c, gw, gh, j)
            under = bg[yy0:yy1, gx:gx + gw]
            aa = a[yy0 - y0:yy1 - y0, :, None]
            cv[yy0:yy1, gx:gx + gw] = under * (1 - aa) + col[yy0 - y0:yy1 - y0] * aa
        texts.append((j, y0))
    gilt(cv, (gx, gy, gw, gh), max(4, int(gh * 0.06)))
    im = to_img(cv); d = ImageDraw.Draw(im)
    fs = max(8, int(gh / 26)); f = F(MONO, fs); fb = F(FONTB, fs)
    tx = gx + gw + int(gh * 0.09)
    for j, y0 in texts:
        key = SHOTS[j][0]; nxt = chr(ord(key) + 1)
        lines = [(f'No.{j+1} {key}  IN {PLACE[j]:07.3f}', fb)]
        if t >= ENDS[j]: lines.append((f'OUT {ENDS[j]:07.3f}  L={W_.ledger_L[j]:.2f}', f))
        else: lines.append(('OUT ------  L= --', f))
        lines.append((f'P*={W_.Ps[j]:.2f}  (solved)', f))
        lines.append((f'NEXT {nxt}:', fb))
        lines += [(l, f) for l in wrap(DESC[nxt], 21)]
        if nxt == 'H': lines += [('display_status:', fb), ('  withheld', fb)]
        for i, (l, ff) in enumerate(lines):
            yy = y0 + int(gh * 0.04) + i * int(fs * 1.25)
            if 0 <= yy < Hd - fs: d.text((tx, yy), l, font=ff, fill=(60, 40, 25))
    if t >= T_H:
        d.text((gx + 8, gy + gh - fs * 2 - 6), 'No.8 H  · no print · display_status: withheld', font=F(MONO, fs), fill=(240, 200, 150))
    return im

# ================================================================= LOOK B: strata (x IOW:S184)
class Stack:
    def __init__(self, W_):
        self.W = W_
        cache = json.load(open(W_.cache_path)); key = W_.cache_key + f'|shield{SHIELD}|cap{COVER_CAP}'
        if key not in cache.get('stack', {}):
            cache.setdefault('stack', {})[key] = solve_stack(W_.fuels); json.dump(cache, open(W_.cache_path, 'w'))
        self.Ps = cache['stack'][key]
    def states(self, times):
        z = lambda: [np.zeros((SH, SW), np.float32) for _ in range(7)]
        _, rec = stack_run((z(), z()), 0.0, max(times) + 0.05, P_schedule(self.Ps), self.W.fuels, record_times=times, obs={})
        return rec

def harris_obs(cs, t):
    """directly observed relations at this instant: layer v seen through the burn-through holes of every layer j above it"""
    present = [j for j in range(7) if t >= PLACE[j]]
    obs = {}
    burnt = [cs[j] >= 0.97 for j in range(7)]
    vis = np.full((SH, SW), -1)
    for j in present: vis = np.where(~burnt[j], j, vis)
    for v in present:
        m = vis == v
        for j in present:
            if j > v:
                n = int((m & burnt[j]).sum())
                if n >= 3: obs[(j, v)] = n
    return obs

def harris(cs, t, obs):
    present = [j for j in range(7) if t >= PLACE[j]]
    burnt = [cs[j] >= 0.97 for j in range(7)]
    vis = np.full((SH, SW), -1)
    for j in present: vis = np.where(~burnt[j], j, vis)
    # linear extensions of the OBSERVED order among present layers (placement log not used)
    n_ext = 0
    for perm in itertools.permutations(present):
        pos = {x: i for i, x in enumerate(perm)}
        if all(pos[a] > pos[b] for (a, b) in obs): n_ext += 1
    # cycle check on observed + placement-log edges
    edges = set(obs) | {(present[i + 1], present[i]) for i in range(len(present) - 1)}
    indeg = {x: 0 for x in present}
    for a, b in edges: indeg[b] += 1
    q = [x for x in present if indeg[x] == 0]; seen = 0
    while q:
        x = q.pop(); seen += 1
        for a, b in edges:
            if a == x:
                indeg[b] -= 1
                if indeg[b] == 0: q.append(b)
    return dict(present=present, obs=obs, n_ext=n_ext, acyclic=seen == len(present), vis=vis)

def render_B(W_, stack_state, t, Wd, Hd):
    Ts, cs, obs_cum = stack_state
    cv = plate(Wd, Hd)
    sh = int(Hd * 0.62); sw = int(sh * 4 / 3); sx = int(Wd * 0.05); sy = (Hd - sh) // 2
    draw_coil(cv, (sx, sy, sw, sh), W_.glow(t))
    for j in range(7):
        if t < PLACE[j]: continue
        col, a = char_sheet(W_.img_arr(j, sw, sh), Ts[j], cs[j], sw, sh, j)
        # lower layers are slightly offset (each print was laid by hand)
        r = np.random.RandomState(j); ox, oy = r.randint(-4, 5, 2) * sw // 400
        sub = cv[sy:sy + sh, sx:sx + sw]
        a2 = np.roll(np.roll(a, oy, 0), ox, 1); c2 = np.roll(np.roll(col, oy, 0), ox, 1)
        cv[sy:sy + sh, sx:sx + sw] = sub * (1 - a2[..., None]) + c2 * a2[..., None]
    gilt(cv, (sx, sy, sw, sh), max(4, int(sh * 0.06)))
    H_ = harris(cs, t, obs_cum)
    im = to_img(cv); d = ImageDraw.Draw(im)
    fs = max(8, int(Hd / 40)); f = F(MONO, fs); fb = F(FONTB, fs)
    px = sx + sw + int(sh * 0.12); pw = Wd - px - int(Wd * 0.02)
    d.text((px, int(Hd * 0.05)), 'HARRIS MATRIX (recorded through holes)', font=fb, fill=(220, 200, 160))
    nodes = ['H'] + [SHOTS[j][0] for j in reversed(range(7))]
    ny0 = int(Hd * 0.12); nh = int((Hd * 0.70) / 8)
    bw = int(pw * 0.30); cxn = px + int(pw * 0.18)
    pos = {}
    for i, nm in enumerate(nodes):
        y = ny0 + i * nh; j = 6 - (i - 1) if nm != 'H' else 7
        pos[j] = y
        present = (nm == 'H' and t >= T_H) or (nm != 'H' and t >= PLACE[j])
        fill = (40, 34, 28) if present else (20, 18, 16)
        out = (230, 190, 120) if present else (80, 70, 60)
        d.rectangle([cxn - bw // 2, y, cxn + bw // 2, y + int(nh * 0.6)], fill=fill, outline=out)
        lab = nm if nm != 'H' else 'H (withheld: no deposit)'
        d.text((cxn - bw // 2 + 4, y + 2), lab, font=fb if nm != 'H' else f, fill=out)
    for (a, b), n in H_['obs'].items():
        if a - b == 1:
            d.line([cxn, pos[a] + int(nh * 0.6), cxn, pos[b]], fill=(240, 170, 80), width=max(1, fs // 5))
        else:
            off = (a - b) * int(pw * 0.035)
            xa = cxn + bw // 2 + off
            d.line([cxn + bw // 2, pos[a] + int(nh * 0.3), xa, pos[a] + int(nh * 0.3), xa, pos[b] + int(nh * 0.3), cxn + bw // 2, pos[b] + int(nh * 0.3)], fill=(200, 120, 60), width=1)
    pres = H_['present']
    for i in range(len(pres) - 1):
        a, b = pres[i + 1], pres[i]
        if (a, b) not in H_['obs']:
            for yy in range(pos[a] + int(nh * 0.6), pos[b], 5):
                d.line([cxn, yy, cxn, yy + 2], fill=(120, 110, 100))
    yb = ny0 + 8 * nh + 2
    d.text((px, yb), f'observed above/below pairs: {len(H_["obs"])}', font=f, fill=(220, 200, 160))
    d.text((px, yb + int(fs * 1.3)), f'orders the evidence allows: {H_["n_ext"]}', font=f, fill=(220, 200, 160))
    d.text((px, yb + int(fs * 2.6)), f'cycles: {"none" if H_["acyclic"] else "FOUND"}  (dashed = log only)', font=f, fill=(220, 200, 160))
    return im, H_

# ================================================================= LOOK C: ash conserved (x IOW:S265)
PG = (160, 120)
def C_layout(Wd, Hd):
    sh = int(Hd * 0.50); sw = int(sh * 4 / 3)
    return ((Wd - sw) // 2, int(Hd * 0.15), sw, sh)

class Ash:
    def __init__(self, W_):
        self.W = W_
        gx, gy = PG
        jj, ii = np.meshgrid(np.arange(gx), np.arange(gy))
        cols = []
        for k in range(7):
            a = np.asarray(W_.ims[k].resize(PG, Image.BILINEAR), np.float32) / 255
            cols.append(a.reshape(-1, 3))
        self.col = np.concatenate(cols)
        self.N = len(self.col)
        self.frame = np.repeat(np.arange(7), gx * gy)
        self.u = np.tile((jj.ravel() + 0.5) / gx, 7); self.v = np.tile((ii.ravel() + 0.5) / gy, 7)
        self.cell = np.tile((ii.ravel() * SH // gy) * SW + (jj.ravel() * SW // gx), 7)
        r = np.random.RandomState(7)
        self.rnd = r.rand(self.N, 4).astype(np.float32)

    def run(self, Wd, Hd, want, cb):
        """step the material from t=0; call cb(t, self) at each wanted time (sorted)"""
        sx, sy, sw, sh = C_layout(Wd, Hd); asp = Wd / Hd
        X = (sx + self.u * sw) / Wd; Y = (sy + self.v * sh) / Hd     # normalized canvas coords
        st = np.zeros(self.N, np.int8)      # 0 attached/unplaced, 1 air, 2 settled, 3 smoke(loss), 4 coil
        vx = np.zeros(self.N, np.float32); vy = np.zeros(self.N, np.float32); tau = np.zeros(self.N, np.float32)
        nb = 240; heap = np.zeros(nb, np.float32); floor = 0.97
        self.counts = []
        want = sorted(want); wi = 0
        n_end = int(round(want[-1] * FPS)) + 1
        dt = 1 / FPS
        tgt = None
        for n in range(n_end + 1):
            t = n / FPS
            k = self.W.active(t)
            # detachment from the burning print
            if k < 7:
                T, c = self.W.state(k, t)
                m = (self.frame == k) & (st == 0) & (c.ravel()[self.cell] > 0.95)
                st[m] = 1; tau[m] = 1.0; vy[m] = -0.05 * self.rnd[m, 0]
            for j in range(7):      # the remnant is swept off when the next print is laid
                if t >= ENDS[j] and t - dt < ENDS[j]:
                    m = (self.frame == j) & (st == 0); st[m] = 1; tau[m] = 0.35; vy[m] = 0.02
            air = st == 1
            if air.any():
                x, y = X[air], Y[air]
                cx = sx / Wd + sw / Wd / 2
                wx = 0.05 * np.sin(9 * y + 1.3 * t + 6 * self.rnd[air, 1]) + 0.12 * np.sign(x - cx) * tau[air]
                wy = 0.04 * np.cos(7 * x - 1.1 * t)
                vx[air] = vx[air] * 0.94 + dt * (wx * 2.0)
                vy[air] = vy[air] * 0.94 + dt * (-0.55 * tau[air] + 0.30 * (1 - tau[air]) + wy)
                tau[air] *= math.exp(-dt / 1.6)
                X[air] = np.clip(x + vx[air] * dt, 0.002, 0.998); Y[air] = y + vy[air] * dt
                ia = np.where(air)[0]
                gone = Y[ia] < 0.0
                st[ia[gone]] = 3
                b = np.clip((X[ia] * nb).astype(int), 0, nb - 1)
                land = (~gone) & (Y[ia] >= floor - heap[b])
                for idx in ia[land]:
                    bb = min(int(X[idx] * nb), nb - 1)
                    Y[idx] = floor - heap[bb]; heap[bb] += 0.00009
                    if bb > 0: heap[bb - 1] += 0.00003
                    if bb < nb - 1: heap[bb + 1] += 0.00003
                st[ia[land]] = 2; tau[ia[land]] = 0
            # t >= T_H: everything not lost migrates onto the coil, drawn centre-out, done at T_H1
            if t >= T_H and tgt is None:
                keep = np.where(st != 3)[0]
                order = keep[np.argsort(X[keep] + 0.001 * Y[keep], kind='stable')]
                s = (np.arange(len(order)) + 0.5) / len(order)
                L = np.concatenate([[0], np.cumsum(np.sqrt((np.diff(SPI, axis=0) ** 2).sum(1)))]); L /= L[-1]
                px = np.interp(s, L, SPI[:, 0]); py = np.interp(s, L, SPI[:, 1])
                jit = (self.rnd[order, 2] - 0.5) * 0.10; jit2 = (self.rnd[order, 3] - 0.5) * 0.10
                TX = (sx + (px + jit + 2) / 4 * sw) / Wd; TY = (sy + (py + jit2 + 1.5) / 3 * sh) / Hd
                tgt = (order, X[order].copy(), Y[order].copy(), TX, TY, s)
                st[order] = 4
            if tgt is not None:
                order, X0, Y0, TX, TY, s = tgt
                start = T_H + s * 0.45 * (T_H1 - T_H); dur = (T_H1 - T_H) - s * 0.45 * (T_H1 - T_H)
                e = np.clip((t - start) / dur, 0, 1); e = e * e * (3 - 2 * e)
                X[order] = X0 + (TX - X0) * e; Y[order] = Y0 + (TY - Y0) * e - 0.08 * np.sin(np.pi * e)
                tau[order] = np.maximum(tau[order] * math.exp(-dt / 1.6), (0.25 + 0.4 * ease((t - T_H1) / 3.0)) * e * self.W.glow(t))
            cnt = dict(t=round(t, 4), unplaced_or_on_print=int((st == 0).sum()), air=int((st == 1).sum()),
                       tray=int((st == 2).sum()), smoke_loss=int((st == 3).sum()), coil=int((st == 4).sum()))
            cnt['total'] = sum(v for kk, v in cnt.items() if kk != 't')
            self.counts.append(cnt)
            while wi < len(want) and abs(t - want[wi]) < dt / 2:
                cb(t, dict(X=X, Y=Y, st=st, tau=tau, heap=heap, cnt=cnt)); wi += 1
            if wi >= len(want): break

def render_C(W_, A, t, s, Wd, Hd):
    sx, sy, sw, sh = C_layout(Wd, Hd)
    cv = plate(Wd, Hd)
    draw_coil(cv, (sx, sy, sw, sh), W_.glow(t))
    k = W_.active(t)
    if k < 7:
        T, c = W_.state(k, t)
        col, a = char_sheet(W_.img_arr(k, sw, sh), T, c, sw, sh, k)
        sub = cv[sy:sy + sh, sx:sx + sw]
        cv[sy:sy + sh, sx:sx + sw] = sub * (1 - a[..., None]) + col * a[..., None]
    gilt(cv, (sx, sy, sw, sh), max(4, int(sh * 0.06)))
    st, X, Y, tau = s['st'], s['X'], s['Y'], s['tau']
    m = (st == 1) | (st == 2) | (st == 4)
    px = np.clip((X[m] * Wd).astype(int), 0, Wd - 1); py = np.clip((Y[m] * Hd).astype(int), 0, Hd - 1)
    ash = np.array([0.42, 0.40, 0.37])
    tt = tau[m][:, None]
    oncoil = (st[m] == 4)[:, None]
    col = np.where(oncoil, A.col[m] * 0.8 + ash * 0.12, A.col[m] * 0.55 + ash * 0.35)
    col = col * (1 - tt) + np.array([1.0, 0.45, 0.1]) * tt + np.array([1.0, 0.9, 0.6]) * np.maximum(tt - 0.8, 0) * 3
    cv[py, px] = np.clip(col, 0, 1)
    if Wd >= 700:   # two-pixel particles at full size
        cv[np.clip(py + 1, 0, Hd - 1), px] = np.clip(col * 0.8, 0, 1)
    im = to_img(cv); d = ImageDraw.Draw(im)
    fs = max(8, int(Hd / 42)); f = F(MONO, fs)
    nxt = chr(ord(SHOTS[k][0]) + 1) if k < 7 else None
    if nxt:
        d.text((sx, sy + sh + int(sh * 0.09)), f'NEXT {nxt}: ' + DESC[nxt] + (' [withheld]' if nxt == 'H' else ''), font=f, fill=(225, 205, 170))
    cn = s['cnt']
    d.text((int(Wd * 0.02), int(Hd * 0.02)), f'pixel-particles  print {cn["unplaced_or_on_print"]}  air {cn["air"]}  tray {cn["tray"]}', font=f, fill=(200, 185, 160))
    d.text((int(Wd * 0.02), int(Hd * 0.02) + int(fs * 1.3)), f'coil {cn["coil"]}  smoke(lost) {cn["smoke_loss"]}  = {cn["total"]} conserved', font=f, fill=(200, 185, 160))
    return im

# ================================================================= sheet, test, measurements
BT = BG['beat_times']
def beat_near(t): return min(BT, key=lambda b: abs(b - t))
MOMENTS = None   # set in main(): beat 26 (print E mid-burn) · cue 30.48 (G intact, H described) · beat inside 'I'm finna face it'
def moments(W_):
    hG = W_.hist[6]
    tG = next(PLACE[6] + (i + 1) / FPS for i, (T, c) in enumerate(hG) if legible(c.astype(np.float32)) <= 0.95)
    return [beat_near(17.1), 30.48, beat_near(60.6)], tG      # middle = cue t0 'I saw my frame get refined', inside G's unfilled interval
LOOKS = [
    ('A  GATE LEDGER', 'IOW:S126', 'edge lettering = the offset relation; strip = ledger (motif 03)'),
    ('B  STRATA', 'IOW:S184', 'burn-through holes -> observed relations -> Harris matrix'),
    ('C  ASH CONSERVED', 'IOW:S265', 'pixel particles, conserved; the ash draws the coil'),
]

def sheet(W_, stack, ash):
    cw, ch = 480, 270; lw = 250; top = 70; rowh = ch + 46
    Wt = lw + 3 * (cw + 10) + 10; Ht = top + 3 * rowh + 40
    S = Image.new('RGB', (Wt, Ht), (14, 13, 12)); d = ImageDraw.Draw(S)
    d.text((12, 10), 'THE ACCOUNTABILITY SINK · 07 The Charitable Trust · MUTATION SHEET (scion layer 2)', font=F(FONTB, 18), fill=(230, 200, 140))
    d.text((12, 36), 'lead ALL:067 (nostalgia) x grafts · regime Decomposition = pyrolysis solver: coil power P_k bisected so legible area hits 0.12 when the next print lands', font=F(FONT, 13), fill=(190, 180, 165))
    bst = stack.states(MOMENTS)
    acells = {}
    ash.run(cw, ch, MOMENTS, lambda t, s: acells.__setitem__(round(t, 2), render_C(W_, ash, t, s, cw, ch)))
    meas = {}
    for r, (name, gid, prim) in enumerate(LOOKS):
        y = top + r * rowh
        d.text((12, y + 6), name, font=F(FONTB, 16), fill=(240, 210, 150))
        d.text((12, y + 30), f'graft {gid}', font=F(FONTB, 13), fill=(220, 160, 90))
        for i, l in enumerate(wrap(prim, 30)): d.text((12, y + 52 + i * 17), l, font=F(FONT, 12), fill=(190, 180, 165))
        d.text((12, y + 52 + 4 * 17), 'x lead ALL:067: image k shown,', font=F(FONT, 12), fill=(150, 140, 130))
        d.text((12, y + 52 + 5 * 17), 'description of k+1 printed', font=F(FONT, 12), fill=(150, 140, 130))
        for c_, t in enumerate(MOMENTS):
            x = lw + c_ * (cw + 10)
            if r == 0: im = render_A(W_, t, cw, ch)
            elif r == 1:
                tk = min(bst, key=lambda z: abs(z - t)); im, H_ = render_B(W_, bst[tk], t, cw, ch)
                meas[f'B_t{t}'] = dict(observed_pairs=len(H_['obs']), orders_allowed=H_['n_ext'], acyclic=H_['acyclic'])
            else: im = acells[round(min(acells, key=lambda z: abs(z - t)), 2)]
            S.paste(im, (x, y))
            k = W_.active(t)
            lab = f'{t:.2f}s · {lyric_at(t)}'
            d.text((x, y + ch + 3), lab[:70], font=F(FONT, 12), fill=(220, 210, 190))
            d.text((x, y + ch + 20), f'{gid} · ' + ('print ' + SHOTS[k][0] if k < 7 else 'H withheld: coil only') + f' · coil P={W_.P_at(t):.2f}', font=F(MONO, 11), fill=(170, 150, 120))
    d.text((12, Ht - 26), 'archive: Something New From Something Old 1958 · The Playhouse 1921 · Amateur Film European Trip 1930s · Reasons Why II 1959 · What Is Money? 1947 · Front Line 1965 · Het crematorium Westerveld 1925 (candidates, rights unchecked)', font=F(FONT, 11), fill=(130, 120, 110))
    S.save(f'{MUT}/mutation-sheet.jpg', quality=90)
    return meas

def test(W_, ash, t0=52.0, dur=12.0):
    Wd, Hd = 960, 540
    times = [t0 + i / FPS for i in range(int(dur * FPS))]
    tmp = f'{OUT}/test_video.mp4'
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{Wd}x{Hd}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-threads', '1', tmp], stdin=subprocess.PIPE)
    def cb(t, s):
        im = render_C(W_, ash, t, s, Wd, Hd); d = ImageDraw.Draw(im)
        d.text((12, Hd - 22), f'{t:6.2f}s  {lyric_at(t)}', font=F(MONO, 13), fill=(200, 190, 170))
        d.text((Wd - 330, 12), 'C  ASH CONSERVED · ALL:067 x IOW:S265', font=F(MONO, 13), fill=(220, 170, 100))
        pr.stdin.write(im.tobytes())
    ash.run(Wd, Hd, times, cb)
    pr.stdin.close(); pr.wait()
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp, '-ss', str(t0), '-t', str(dur), '-i', '.masters/07.ogg',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-threads', '1',
                    f'{MUT}/mutation-test.mp4'], check=True)

def main():
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    global MOMENTS
    W_ = World(); ash = Ash(W_)
    MOMENTS, tG = moments(W_)
    meas = dict(moments=MOMENTS, G_ignition_L_below_0p95_at=tG, placements=PLACE, ends=ENDS, P_single=W_.Ps, L_at_next_placement=W_.ledger_L, Lstar=LSTAR, genome=GEN)
    if what in ('sheet', 'all'):
        stack = Stack(W_); meas['P_stack'] = stack.Ps
        meas.update(sheet(W_, stack, ash))
    if what in ('test', 'all'):
        test(W_, ash)
        c = ash.counts
        meas['ash_conservation'] = dict(steps=len(c), all_equal_total=all(x['total'] == ash.N for x in c), N=ash.N,
                                        at_60_92=[x for x in c if abs(x['t'] - 60.9167) < 0.03][:1], final=c[-1])
    # withheld boundary: no print of H exists anywhere in the asset list
    meas['H_asset_exists'] = os.path.exists(f'{OUT}/stills/H.png')
    meas['relation'] = RELATION
    json.dump(meas, open(f'{MUT}/measurements.json', 'w'), indent=1, default=float)
    print(json.dumps({k: v for k, v in meas.items() if k != 'relation'}, default=float)[:3000])

if __name__ == '__main__':
    main()
