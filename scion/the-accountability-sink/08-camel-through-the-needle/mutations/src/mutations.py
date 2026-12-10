"""SCION mutation layer, film 08 "Camel Through the Needle".
Lead PAE:008 (Sutherland constraint sketchpad) crossed with three grafts:
  A  x IOW:S205  An Evolutionary Architecture  -> competitive coevolution GA (camel vs needle populations)
  B  x IOW:S047  Jacquard punched-card loom    -> weave compiler with needle bank + float-length solver (paper-strip ledger motif, film 03)
  C  x IOW:S108  Magnet TV                     -> magnetised needle bends the vector beam; solver pre-compensates the drive
All three read the SAME coevolution trace (run once, seeded), so "Coevolution" is the shared mechanic, not a caption.
usage (from album root):  python3 -I 08-camel-through-the-needle/mutations/src/mutations.py [sheet|video|all]
Deterministic. Single process."""
import json, os, sys, math, subprocess, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = '/home/user/moto/scion/the-accountability-sink'
FILM = f'{ROOT}/08-camel-through-the-needle'
MUT = f'{FILM}/mutations'
OUT = f'{MUT}/out'
W, H = 960, 540
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n, f=MONO): return ImageFont.truetype(f, n)

CUES = json.load(open(f'{ROOT}/cues.json'))['08']
BG = json.load(open(f'{ROOT}/src/beatgrids.json'))['08']
BEATS = np.array(BG['beat_times'])
LINES = [l for l in CUES['lines'] if l.get('timed')]
T_FINAL = 221.46            # "(pitched-down tape slow) ...making the needle any wider."  t0 (cues.json)
T_FINAL_END = 222.64        # its t1: the beam goes off here
T_CAMEL = 214.46            # "You spent 96 years increasing the size of the camel..."
T_SLOW = 220.311            # beatgrid section boundary, -22.4 dB section (tape slow begins)
MOMENTS = [(23.76, "I'd like to introduce a small biblical complication."),
           (129.68, '"My family and I will give up nothing we need or want"'),
           (221.90, "(pitched-down tape slow) ...making the needle any wider.")]

def lyric_at(t):
    cur = ''
    for l in LINES:
        if l['t0'] <= t: cur = l['text']
    return cur

# ---------------------------------------------------------------- PAE:008 constraint graph (camel)
# points
HIP, SHO, BK1, BH1, FK1, FH1, BK2, BH2, FK2, FH2, HU1, HU2, NT, HD, TL, SN = range(16)
BASE = dict(thigh=.42, shin=.46, body=1.05, hump=.40, neck=.70, head=.30, tail=.36)
GENES = ['size', 'leg', 'body', 'hump', 'neck', 'head', 'tail']

def lengths(g):
    e = np.exp(g[1:] + g[0])                                 # gene 0 = overall size (valuation), genes 1-6 = proportions
    return dict(thigh=BASE['thigh'] * e[0], shin=BASE['shin'] * e[0], body=BASE['body'] * e[1],
                hump=BASE['hump'] * e[2], neck=BASE['neck'] * e[3], head=BASE['head'] * e[4], tail=BASE['tail'] * e[5])

def camel_template(L):
    """rest pose (standing) from segment lengths; every distance constraint is read off this template,
    so the rest pose satisfies the graph exactly and residuals come only from gait pins (contact)."""
    leg = L['thigh'] + L['shin']; hy = .95 * leg; bd = L['body']
    P = np.zeros((16, 2))
    P[HIP] = 0, hy; P[SHO] = bd, hy + .04 * bd
    for k, h, top, s in ((BK1, BH1, HIP, -1), (BK2, BH2, HIP, -1), (FK1, FH1, SHO, 1), (FK2, FH2, SHO, 1)):
        st = .06 * leg if k in (BK2, FK2) else -.03 * leg
        P[k] = P[top, 0] + .16 * s * leg + st, hy - L['thigh'] * .95
        P[h] = P[top, 0] + .02 * s + st, 0.0
    P[HU1] = .30 * bd, hy + L['hump']; P[HU2] = .66 * bd, hy + .9 * L['hump']
    P[NT] = bd + .55 * L['neck'], hy + .80 * L['neck']
    P[HD] = P[NT] + (.95 * L['head'], .12 * L['head'])
    P[SN] = P[HD] + (.15 * L['head'], -.35 * L['head'])
    P[TL] = -.25 * L['tail'], hy - .9 * L['tail']
    return P

EDGES = [(HIP, SHO), (HIP, HU1), (SHO, HU1), (HU1, HU2), (HIP, HU2), (SHO, HU2), (SHO, NT), (HIP, NT), (NT, HD), (SHO, HD),
         (HD, SN), (NT, SN), (HIP, TL), (SHO, TL)] + \
        [e for k, h, top in ((BK1, BH1, HIP), (BK2, BH2, HIP), (FK1, FH1, SHO), (FK2, FH2, SHO)) for e in ((top, k), (k, h), (top, h))]

def camel_graph(g, phase=0.0, x0=0.0):
    """typed constraint graph: list of ('dist',i,j,L) and ('pin',i,x,y). Ground y=0, camel faces +x."""
    L = lengths(g)
    T = camel_template(L) + np.array([x0, 0])
    leg = L['thigh'] + L['shin']
    stride = 0.10 * leg
    def hoof(i, ph):
        s = math.sin(2 * math.pi * ph)
        return T[i, 0] + stride * s, 0.0
    pins = [(BH1, *hoof(BH1, phase)), (BH2, *hoof(BH2, phase + .5)), (FH1, *hoof(FH1, phase + .5)), (FH2, *hoof(FH2, phase))]
    C = [('dist', i, j, float(np.linalg.norm(T[i] - T[j]))) for i, j in EDGES]
    C += [('pin', i, x, y) for i, x, y in pins]
    P = T.copy()
    for i, x, y in pins: P[i] = x, y
    return P, C

def solve(P, C, iters=60):
    """Gauss-Seidel projection (Sketchpad-style relaxation). Pins have infinite mass. Returns P, max residual."""
    P = P.copy()
    pinned = {c[1] for c in C if c[0] == 'pin'}
    dists = [c for c in C if c[0] == 'dist']
    for _ in range(iters):
        for _, i, j, Lc in dists:
            d = P[j] - P[i]; l = math.hypot(d[0], d[1]) + 1e-12
            wi = 0.0 if i in pinned else 1.0; wj = 0.0 if j in pinned else 1.0
            if wi + wj == 0: continue
            corr = (l - Lc) / l * d / (wi + wj)
            P[i] += wi * corr; P[j] -= wj * corr
    res = max(abs(math.hypot(*(P[j] - P[i])) - Lc) / Lc for _, i, j, Lc in dists)
    res = max(res, max(abs(P[c[1], 1] - c[3]) for c in C if c[0] == 'pin'))
    return P, res

def camel_strokes(P):
    """vector strokes (polylines) for the CRT: double-hump back, belly, U-neck, head, tail, four legs."""
    def bez(a, b, c, n=10):
        t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * (1 - t) * t * b + t ** 2 * c
    hy = (P[HIP, 1] + P[SHO, 1]) / 2
    dip = (P[HU1] + P[HU2]) / 2; dip[1] = hy + .35 * (P[HU1, 1] - hy)
    back = np.vstack([bez(P[HIP], np.array([P[HIP, 0] - .02, P[HU1, 1] + .02]), P[HU1]),
                      bez(P[HU1], np.array([P[HU1, 0] + .12 * (P[HU2, 0] - P[HU1, 0]), P[HU1, 1]]), dip)[1:],
                      bez(dip, np.array([P[HU2, 0] - .12 * (P[HU2, 0] - P[HU1, 0]), P[HU2, 1]]), P[HU2])[1:],
                      bez(P[HU2], np.array([P[SHO, 0], P[HU2, 1]]), P[SHO])[1:]])
    belly = bez(P[HIP] - (0, .05), (P[HIP] + P[SHO]) / 2 - (0, .22), P[SHO] - (0, .08))
    nk = bez(P[SHO], np.array([P[NT, 0] + .05, P[SHO, 1] - .05]), P[NT], 12)
    S = [back, belly, nk, np.array([P[NT], P[HD], P[SN]]), bez(P[HIP], P[HIP] + (-.12, -.05), P[TL], 6)]
    for top, k, h in ((HIP, BK1, BH1), (HIP, BK2, BH2), (SHO, FK1, FH1), (SHO, FK2, FH2)):
        S.append(np.array([P[top] - (0, .1), P[k], P[h]]))
    return S

def camel_height(g):
    P, C = camel_graph(g, 0.0); P, r = solve(P, C, 40)
    return P[:, 1].max() - P[:, 1].min(), r, P

def camel_length(P): return P[:, 0].max() - P[:, 0].min()

# ---------------------------------------------------------------- IOW:S205 competitive coevolution (shared trace)
def coevolve(seed=8, NP=24):
    rng = np.random.default_rng(seed)
    cam = np.c_[np.zeros(NP), rng.normal(0, .03, (NP, 6))]
    h0 = camel_height(np.zeros(7))[0]
    eye = np.log(h0 * .55) + rng.normal(0, .05, NP)          # needle genome: log eye height
    gens = []
    n = len(BEATS)
    for g in range(n):
        t = BEATS[g]
        frozen = t >= T_FINAL                                  # the camel stops growing: "inevitable ending"
        hs, rs, ls = np.zeros(NP), np.zeros(NP), np.zeros(NP)
        for i in range(NP):
            hs[i], rs[i], Pi = camel_height(cam[i]); ls[i] = camel_length(Pi)
        E = np.exp(eye)
        admit = (E[None, :] >= hs[:, None])                    # camel i passes needle j
        # camel fitness: valuation (size) plus a small wish to pass; unsolved linkages are culled
        fc = 1.5 * np.log(hs * ls) + .15 * admit.mean(1) - 50 * (rs > .03)
        # needle fitness: camels it admits minus the cost of widening (a needle must stay a needle)
        fn = (E[None, :] / hs[:, None]).clip(0, 1).mean(0) + .1 * admit.mean(0) - 6.0 * (E / hs.mean() - .9).clip(0)
        ec, en = int(np.argmax(fc)), int(np.argmax(fn))
        gens.append(dict(t=float(t), gen=g, cam=cam.copy(), eye=E.copy(), hs=hs.copy(), res=rs.copy(),
                         elite_c=ec, elite_n=en, ch=float(hs[ec]), eh=float(E[en]), frozen=frozen,
                         passes=int(admit.sum())))
        # selection + mutation (truncation, top third breeds)
        if not frozen:
            oc = np.argsort(-fc)[:NP // 3]
            cam = cam[rng.choice(oc, NP)] + rng.normal(0, .010, (NP, 7)) * np.r_[1.0, [.25] * 6]
            cam[0] = gens[-1]['cam'][ec]
        on = np.argsort(-fn)[:NP // 3]
        eye = eye[rng.choice(on, NP)] + rng.normal(0, .02 if not frozen else .04, NP)
        eye[0] = np.log(E[en])
    return gens

_TRACE = None
def trace():
    global _TRACE
    if _TRACE is None:
        import pickle, inspect
        key = hashlib.sha1((inspect.getsource(coevolve) + inspect.getsource(camel_graph) + inspect.getsource(camel_template) + inspect.getsource(solve) + repr(BASE)).encode()).hexdigest()[:12]
        cache = f'{OUT}/coevo_{key}.pkl'
        if os.path.exists(cache): _TRACE = pickle.load(open(cache, 'rb'))
        else:
            _TRACE = coevolve(); pickle.dump(_TRACE, open(cache, 'wb'))
    return _TRACE

def gen_at(t):
    tr = trace(); i = int(np.searchsorted(BEATS, t, 'right') - 1)
    return tr[max(0, min(i, len(tr) - 1))]

def state(t):
    """camel genome + ratio at time t.  Final constraint (Sketchpad equality) after T_FINAL: eye = camel + 1px."""
    G = gen_at(t)
    g = G['cam'][G['elite_c']]
    ch, eh = G['ch'], G['eh']
    return G, g, ch, eh

def growth_rate(t, span=8):
    """smoothed d(log camel height)/d(generation) of the elite, over the last `span` generations (0 once frozen)."""
    tr = trace(); i = gen_at(t)['gen']; j = max(0, i - span)
    if i == j: return 0.0
    return (math.log(tr[i]['ch']) - math.log(tr[j]['ch'])) / (i - j)

def valuation(t):
    tr = trace(); G = gen_at(t)
    return G['ch'] / tr[0]['ch'], G['eh'] / tr[0]['eh']

# ---------------------------------------------------------------- CRT render helpers
P31 = np.array([.38, 1.0, .55])
def glow(layer, col=P31, k=(1.0, .55, .35)):
    """layer: PIL 'L'. returns float HxWx3 with phosphor bloom."""
    a = np.asarray(layer, np.float32) / 255
    b1 = np.asarray(layer.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255
    b2 = np.asarray(layer.filter(ImageFilter.GaussianBlur(9)), np.float32) / 255
    v = k[0] * a + k[1] * b1 * 2.2 + k[2] * b2 * 3.0
    return v[..., None] * np.asarray(col)[None, None]

def crt_finish(img, t=0.0):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    vig = 1 - .55 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) ** 1.6
    img = img * vig[..., None].clip(0, 1)
    img = img + np.array([.012, .03, .02])                    # faint phosphor floor
    rng = np.random.default_rng(int(t * 1000) % 2 ** 31)
    img = img + rng.normal(0, .012, img.shape[:2])[..., None]
    return img.clip(0, 1)

def to_px(pts, cx, cy, s):
    pts = np.asarray(pts, float)
    return np.c_[cx + pts[:, 0] * s, cy - pts[:, 1] * s]

def draw_poly(d, pts, fill=255, width=2):
    d.line([tuple(p) for p in pts], fill=fill, width=width, joint='curve')

def needle_strokes(eye_h, shaft=None, cx=0.0):
    """needle in world units: vertical, eye centred at (cx, ey) with height eye_h, width eye_h*.28"""
    shaft = shaft or max(2.6, eye_h * 3.2)
    ew = eye_h * .28; ey = eye_h * .5 + .05
    th = np.linspace(0, 2 * np.pi, 60)
    eye = np.c_[cx + ew / 2 * np.cos(th), ey + eye_h / 2 * np.sin(th)]
    bw = ew * 1.0
    top = ey + eye_h / 2 + bw * .6; bot = ey - shaft
    outline = np.array([[cx - bw, top - bw * .4], [cx, top], [cx + bw, top - bw * .4], [cx + bw, ey - eye_h / 2 - bw * .3],
                        [cx + bw * .35, bot + bw * 2], [cx, bot], [cx - bw * .35, bot + bw * 2], [cx - bw, ey - eye_h / 2 - bw * .3],
                        [cx - bw, top - bw * .4]])
    return eye, outline

def text(d, xy, s, f, fill=255): d.text(xy, s, font=f, fill=fill)

# ---------------------------------------------------------------- LOOK A: coevolution specimen tray (PAE:008 x IOW:S205)
def look_A(t, refresh=1.0):
    G, g, ch, eh = state(t)
    final = t >= T_FINAL
    L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L)
    D = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(D)   # dim layer
    # central duel: elite camel walking at the elite needle. Camera normalises the camel to 46% of screen height.
    s = .46 * H / ch
    phase = (t / (BEATS[1] - BEATS[0])) / 4 % 1
    P, C = camel_graph(g, phase, 0.0); P, res = solve(P, C)
    xmin = P[:, 0].min()
    cx0, gy = 90 - xmin * s, H * .70
    for st in camel_strokes(P): draw_poly(d, to_px(st, cx0, gy, s), 255, 3)
    eye_h = eh
    if final: eye_h = ch + 1.0 / s                           # Sketchpad equality: eye = camel + exactly one pixel
    ex = P[:, 0].max() + eye_h * .28 + .22 * ch
    eye, out = needle_strokes(eye_h, cx=0)
    ox = cx0 + ex * s
    # gen-0 ghost: the camel and needle of 23 s ago at today's scale (the 96 years made visible)
    tr = trace(); P0, C0 = camel_graph(tr[0]['cam'][tr[0]['elite_c']], 0.0); P0, _ = solve(P0, C0)
    for st in camel_strokes(P0): draw_poly(dd, to_px(st, W - 300, gy, s), 255, 1)
    e0, o0 = needle_strokes(tr[0]['eh'], cx=0); draw_poly(dd, to_px(e0, W - 300 + 2.0 * s * tr[0]['ch'] + 10, gy, s), 255, 1)
    vc, ve = valuation(t)
    text(d, (W - 330, gy + 14), 'GEN 0 CAMEL + EYE, SAME SCALE', font(13), 150)
    text(d, (44, gy + 14), 'CAMEL x%.1f   EYE x%.1f   since gen 0' % (vc, ve), font(17), 230)
    # place needle so its eye sits on the ground line baseline
    draw_poly(d, to_px(eye, ox, gy, s), 255, 2); draw_poly(d, to_px(out, ox, gy, s), 200, 2)
    # ground constraint line, and the measured gap
    dd.line([(20, gy), (W - 20, gy)], fill=120, width=1)
    yt = gy - ch * s; ye = gy - (eye_h * .5 + .05 + eye_h / 2) * s
    for y, lab in ((yt, 'CAMEL %.0fpx' % (ch * s)), (ye, 'EYE %.0fpx' % (eye_h * s))):
        dd.line([(cx0 + xmin * s, y), (ox + 40, y)], fill=110, width=1)
    # populations (Frazer): 24 camels along the bottom, 24 needles along the top, each at its own scale vs the elite
    for i in range(len(G['cam'])):
        hs = G['hs'][i]; ss = 26 / G['ch']
        Pi, Ci = camel_graph(G['cam'][i], 0.0); Pi, _ = solve(Pi, Ci, 25)
        bx = 22 + i * 38.5
        for st in camel_strokes(Pi): draw_poly(dd, to_px(st, bx, H - 14, ss), 255 if i == G['elite_c'] else 150, 1)
        e, o = needle_strokes(G['eye'][i], shaft=G['eye'][i] * 2.2)
        col = 255 if i == G['elite_n'] else 150
        draw_poly(dd, to_px(e, bx + 12, 66, ss), col, 1)
    # oscilloscope trace of the arms race: elite camel height and elite eye height over generations, log scale
    tr = trace(); gi = G['gen']
    xs = np.linspace(W - 330, W - 20, len(tr))
    ch_all = np.log([x['ch'] for x in tr]); eh_all = np.log([x['eh'] for x in tr])
    lo, hi = min(ch_all.min(), eh_all.min()), max(ch_all.max(), eh_all.max())
    def yv(v): return 170 - (v - lo) / (hi - lo + 1e-9) * 80
    dd.line([(xs[k], yv(ch_all[k])) for k in range(gi + 1)] or [(0, 0)], fill=230, width=1)
    d.line([(xs[k], yv(eh_all[k])) for k in range(gi + 1)] or [(0, 0)], fill=170, width=1)
    f = font(17)
    text(d, (W - 330, 92), 'GEN %03d  CAMEL vs EYE (log)' % gi, font(14), 200)
    text(d, (44, 92), 'RATIO EYE/CAMEL %.3f   PASSES %d/576   RESID %.1e' % (eye_h / ch, G['passes'], res), font(15), 210)
    if final: text(d, (44, 114), 'CAMEL FROZEN. EYE := CAMEL + 1 px   SAT', f, 255)
    img = glow(L) + glow(D, P31 * .55)
    return img, dict(ratio=eye_h / ch, gap_px=(eye_h - ch) * s, res=res, gen=gi)

# ---------------------------------------------------------------- LOOK B: Jacquard weave compiler (PAE:008 x IOW:S047), paper-strip ledger
_WARP = None
def warp_frames():
    """real frames of archive shot 0b465162 (How Textile Mills Are Modernizing, 1948), warp-thread close-up 12.5-16 s"""
    global _WARP
    if _WARP is None:
        clip = f'{OUT}/clips/0b465162.mp4'
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '12.6', '-t', '3.2', '-i', clip, '-vf', 'fps=10,format=gray',
                              '-f', 'rawvideo', '-'], capture_output=True).stdout
        _WARP = np.frombuffer(raw, np.uint8).reshape(-1, 240, 320).astype(np.float32) / 255
    return _WARP

def camel_bitmap(g, ncols, nrows, phase=0.0):
    """rasterise the solved linkage into a pick x end grid (the design paper). Returns mask, first/last camel end, residual."""
    P, C = camel_graph(g, phase); P, res = solve(P, C)
    x0, x1 = P[:, 0].min(), P[:, 0].max(); y0, y1 = P[:, 1].min(), P[:, 1].max()
    s = min((nrows - 6) / (y1 - y0), (ncols - 30) / (x1 - x0))
    ox = 4; oy = nrows - 3
    im = Image.new('L', (ncols, nrows), 0); d = ImageDraw.Draw(im)
    tf = lambda p: (ox + (p[0] - x0) * s, oy - (p[1] - y0) * s)
    S = camel_strokes(P)
    for st in S: d.line([tf(p) for p in st], fill=255, width=max(2, int(nrows * .05)))
    d.polygon([tf(p) for p in np.vstack([S[0], S[1][::-1]])], fill=255)
    m = np.asarray(im) > 127
    cols = np.where(m.any(0))[0]
    return m, int(cols.min()), int(cols.max()), res

def satin(rows, cols, warp_faced):
    """5-end satin (move 2): warp-faced lifts 4 of 5, weft-faced lifts 1 of 5. Max float 4 by construction."""
    r, c = np.mgrid[0:rows, 0:cols]
    bind = (2 * c + r) % 5 == 0
    return ~bind if warp_faced else bind

def float_violations(grid, F=5):
    """loom-compatibility check: count threads (warp columns + weft rows) that float over more than F crossings."""
    n = 0
    for A in (grid, grid.T):
        for row in A:
            run = 1
            for c in range(1, len(row)):
                run = run + 1 if row[c] == row[c - 1] else 1
                if run == F + 1: n += 1
    return n

def float_repair(grid, F=5):
    """constraint solve: wherever a thread floats over more than F crossings, toggle the crossing (insert a binding point)."""
    g = grid.copy(); n = 0
    for A in (g, g.T):
        for r in range(A.shape[0]):
            run = 1
            for c in range(1, A.shape[1]):
                run = run + 1 if A[r, c] == A[r, c - 1] else 1
                if run > F:
                    A[r, c] = ~A[r, c]; run = 1; n += 1
    return g, n

def look_B(t, refresh=1.0):
    G, g, ch, eh = state(t)
    final = t >= T_FINAL
    vc, ve = valuation(t)
    rows = int(34 + 16 * math.log(vc))                        # resolution of the design paper grows with the valuation
    d0, a0, a1, _ = camel_bitmap(g, 600, rows)
    design, c0, c1, res = camel_bitmap(g, a1 - a0 + 1 + 34, rows)
    ncols = c1 + 2                                            # cloth = left selvedge + camel + one end
    design = design[:, :ncols]
    camel_ends = c1 - c0 + 1
    ratio = eh / ch
    # the needle bank: the head has as many needles as the eye allows (eye/camel from the coevolution trace)
    needles = int(round(camel_ends * ratio)) if not final else camel_ends + 1
    bank = np.zeros(ncols, bool); bank[:c0 + needles] = True
    # damask compile: camel = warp-faced satin, ground = weft-faced satin; a column with no needle can never lift
    lifted = np.where(design, satin(rows, ncols, True), satin(rows, ncols, False))
    # constraint solve inside the bank: figure/ground edges can create floats > 5; insert binding points until none remain
    sub = lifted[:, bank]; binders = 0
    for _ in range(4):
        sub, n = float_repair(sub, F=5); binders += n
        if float_violations(sub) == 0: break
    lifted[:, bank] = sub; lifted[:, ~bank] = False           # no needle, no lift
    viol = float_violations(lifted[:, bank]); unbound = int((~bank).sum())
    bp = BEATS[1] - BEATS[0]
    pick = int(((t - 0.34) / bp) * 8) % (rows + 16) if not final else rows
    pick = min(pick, rows)
    img = np.zeros((H, W, 3), np.float32)
    fr = warp_frames(); fi = int(t * 10) % len(fr)
    cw, chh = 600, 432; ox, oy = 344, 76
    warp = np.asarray(Image.fromarray((fr[fi] * 255).astype(np.uint8)).resize((cw, chh)), np.float32) / 255
    weft = np.asarray(Image.fromarray((fr[(fi + 7) % len(fr)] * 255).astype(np.uint8)).rotate(90, expand=True).resize((cw, chh)), np.float32) / 255
    cell_w = cw / ncols; cell_h = chh / rows
    yy, xx = np.mgrid[0:chh, 0:cw]
    ci = np.minimum((xx / cell_w).astype(int), ncols - 1); ri = np.minimum((yy / cell_h).astype(int), rows - 1)
    pr = rows - 1 - ri
    up = lifted[ri, ci]
    woven = pr < pick
    fx = (xx % cell_w) / cell_w; fy = (yy % cell_h) / cell_h
    relief = np.where(up, .55 + .45 * np.sin(np.pi * fx), .55 + .45 * np.sin(np.pi * fy))
    lum = np.where(up, (.42 + .75 * warp), (.06 + .30 * weft)) * relief
    bare = (.04 + .55 * warp) * (np.sin(np.pi * fx) ** 2)
    L = np.where(woven, lum, bare)
    rgb = np.stack([L * .97, L * .88, L * .70], -1)
    nn = ~bank[ci]
    rgb[nn] = rgb[nn] * np.array([1.0, .42, .36]) + np.array([.10, 0, 0])
    img[oy:oy + chh, ox:ox + cw] = rgb.clip(0, 1)
    fy_ = oy + chh - int(pick * cell_h)
    img[max(oy, fy_ - 2):fy_ + 1, ox:ox + cw] = (.95, .85, .55)
    # the card chain: a paper strip ledger (album motif from film 03) running through the needle bank
    pim = Image.new('RGB', (330, H), (0, 0, 0)); pd = ImageDraw.Draw(pim)
    f = font(11); card_h = 14
    off = ((t * 8 / bp) % 1) * card_h if not final else 0
    step = ncols / 72
    for k in range(H // card_h + 2):
        p = pick - 1 - k
        y = H - 40 - k * card_h + off
        if y < -card_h: break
        pd.rectangle([8, y, 322, y + card_h - 2], fill=(226, 216, 190) if k % 2 else (216, 206, 180))
        if p < 0 or p >= rows: continue
        row = lifted[rows - 1 - p]; want = np.where(design[rows - 1 - p], satin(rows, ncols, True)[rows - 1 - p], satin(rows, ncols, False)[rows - 1 - p])
        for j in range(72):
            c = int(j * step)
            if want[c]:
                hx = 12 + j * 2.9
                pd.rectangle([hx, y + 4, hx + 1.6, y + 8], fill=(24, 20, 16) if bank[c] else (190, 30, 24))
        lost = int((want & ~bank).sum())
        pd.text((226, y + 1), 'P%03d %s' % (p, ('-%d' % lost) if lost else 'ok'), font=f, fill=(150, 25, 20) if lost else (40, 36, 30))
    nb = 12 + (c0 + needles) / step * 2.9
    pd.line([(nb, 0), (nb, H)], fill=(230, 60, 40) if not final else (90, 200, 120), width=2)
    img[:, :330] = np.maximum(img[:, :330], np.asarray(pim, np.float32) / 255)
    lab = Image.new('L', (W, H), 0); ld = ImageDraw.Draw(lab)
    fb = font(17)
    text(ld, (ox, 10), 'JACQUARD HEAD: %d NEEDLES FOR A CAMEL OF %d ENDS' % (needles, camel_ends), fb, 255)
    text(ld, (ox, 34), (('DEFICIT %d ENDS UNWOVEN' % unbound) if unbound else 'SURPLUS %d END' % (needles - camel_ends)) + '   BINDERS %d   FLOATS>5 %d' % (binders, viol), fb, 255)
    img = np.maximum(img, (np.asarray(lab, np.float32) / 255)[..., None] * np.array([.98, .90, .72]))
    return img.clip(0, 1), dict(needles=needles, camel_ends=camel_ends, unwoven=unbound, binders=binders, float_viol=viol, pick=pick)

# ---------------------------------------------------------------- LOOK C: magnetised needle bends the beam (PAE:008 x IOW:S108)
def dipole_deflect(q, c, m, soft=.25, dmax=.45):
    """in-plane field of a dipole (moment m along +y) at c; the beam is displaced perpendicular to B (v x B, v into screen)."""
    r = q - c; r2 = (r ** 2).sum(-1, keepdims=True) + soft ** 2; rn = np.sqrt(r2)
    mv = np.array([0.0, m]); rh = r / rn
    B = (3 * (rh @ mv)[..., None] * rh - mv) / r2 ** 1.5
    D = np.stack([B[..., 1], -B[..., 0]], -1)              # v x B with v = -z
    n = np.linalg.norm(D, axis=-1, keepdims=True)
    return D / (1 + n / dmax)                                 # finite beam energy: deflection saturates at dmax

def precompensate(p, c, m, iters=40):
    """Sketchpad solve for drive q with q + D(q) = p (fixed point). Returns q, converged mask."""
    q = p.copy()
    for _ in range(iters): q = p - dipole_deflect(q, c, m)
    err = np.linalg.norm(q + dipole_deflect(q, c, m) - p, axis=-1)
    return q, err < 1e-3

def look_C(t, refresh=1.0, phosphor=None):
    G, g, ch, eh = state(t)
    final = t >= T_FINAL
    phase = (t / (BEATS[1] - BEATS[0])) / 4 % 1
    # the camel walks toward the needle over each 8-bar phrase; normalised camera
    P, Cc = camel_graph(g, phase); P, res = solve(P, Cc)
    P = P / ch                                                # world: camel height = 1
    eye_h = eh / ch if not final else 1.0 + 1.0 / (.46 * H)
    # Coevolution made physical: the needle's magnetisation answers the camel's growth (m ~ camel/eye - 1, the deficit)
    # Coevolution made physical: the needle's magnetisation answers the camel's growth rate (Red Queen); a frozen camel = no field
    m = 9.0 * max(growth_rate(t), 0.0) if not final else 0.0
    P = P + np.array([1.35 - .30 - P[:, 0].max(), 0])         # the camel presses its nose to the eye, walking in place
    nc = np.array([1.35, eye_h * .5 + .05])                  # dipole sits in the eye
    s = .46 * H; cx, gy = W * .30, H * .78
    L = Image.new('L', (W, H), 0); d = ImageDraw.Draw(L)
    R = Image.new('L', (W, H), 0); rd = ImageDraw.Draw(R)
    D = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(D)
    # solved joints: drive voltages that land exactly; strokes between them are interpolated in DRIVE space and bent by the field
    q, ok = precompensate(P, nc, m)
    unsat = 0
    for st in camel_strokes(P):
        # each stroke's endpoints are constrained; interior samples are where the field shows
        qq, okk = precompensate(st, nc, m)
        dense = np.vstack([np.linspace(qq[k], qq[k + 1], 14) for k in range(len(qq) - 1)])
        shown = dense + dipole_deflect(dense, nc, m)
        draw_poly(d, to_px(shown, cx, gy, s), 255, 3)
        unsat += int((~okk).sum())
        for k in np.where(~okk)[0]:
            x, y = to_px(st[k:k + 1], cx, gy, s)[0]; rd.line([(x - 6, y - 6), (x + 6, y + 6)], fill=255, width=2); rd.line([(x - 6, y + 6), (x + 6, y - 6)], fill=255, width=2)
    # field lines (Paik's hidden signal path made visible): streamlines of the beam displacement field
    if m > 1e-4:
        for a in np.linspace(-1.2, 1.2, 9):
            p0 = nc + np.array([a * .9, -.9]); pts = [p0]
            for _ in range(70):
                v = dipole_deflect(pts[-1][None], nc, 1.0)[0]; v = v / (np.linalg.norm(v) + 1e-9)
                pts.append(pts[-1] + .035 * np.array([v[1], -v[0]]))
            draw_poly(dd, to_px(np.array(pts), cx, gy, s), 150, 1)
    eye, out = needle_strokes(eye_h, shaft=2.2, cx=nc[0])
    draw_poly(d, to_px(eye, cx, gy, s), 255, 2); draw_poly(d, to_px(out, cx, gy, s), 210, 2)
    dd.line([(20, gy), (W - 20, gy)], fill=110, width=1)
    f = font(17)
    text(d, (60, 44), 'NEEDLE MOMENT m=%.3f   EYE/CAMEL %.3f   UNSAT JOINTS %d' % (m, eye_h, unsat), f, 200)
    text(dd, (60, 68), 'drive solved so every joint lands; the lines between them bend', f, 160)
    if final: text(d, (60, 92), 'DEMAGNETISED. EYE = CAMEL + 1 px', f, 255)
    img = glow(L) + glow(D, P31 * .5) + glow(R, np.array([1.0, .25, .2]))
    return img, dict(m=m, unsat=unsat, ratio=eye_h, res=res)

LOOKS = [('A', 'Specimen Tray', 'IOW:S205', 'competitive coevolution GA: 24 camel linkages x 24 needles, 1 generation per beat; gen-0 ghost at same scale', look_A),
         ('B', 'Needle Bank', 'IOW:S047', 'damask compiler: camel=warp satin, ground=weft satin; needles=eye; float check; 1948 warp footage; card strip = ledger (03)', look_B),
         ('C', 'Magnet Needle', 'IOW:S108', 'magnetised needle: dipole bends the vector beam; m = camel growth rate; solver pre-compensates joints, X = unsolvable', look_C)]

def render(look, t):
    img, info = look(t)
    if look is not look_B: img = crt_finish(img, t)
    return img, info

# ---------------------------------------------------------------- sheet
def sheet():
    cw, chh = 480, 270; lw = 250; hh = 74; top = 64
    S = Image.new('RGB', (lw + 3 * cw + 8, top + 3 * (chh + hh) + 10), (12, 12, 12)); d = ImageDraw.Draw(S)
    d.text((10, 10), 'CAMEL THROUGH THE NEEDLE  - mutation sheet  - lead PAE:008 Sutherland constraint sketchpad x grafted swarm; regime: Coevolution (shared GA trace drives all three)', font=font(15, SANS), fill=(230, 230, 230))
    d.text((10, 34), 'cells rendered by src/mutations.py at 960x540, shown at half size; times from cues.json["08"]', font=font(12, SANS), fill=(150, 150, 150))
    log = []
    for r, (k, name, gid, prim, fn) in enumerate(LOOKS):
        y = top + r * (chh + hh)
        d.text((10, y + 6), f'LOOK {k}', font=font(22, SANS), fill=(240, 240, 240))
        d.text((10, y + 36), name, font=font(16, SANS), fill=(200, 230, 200))
        d.text((10, y + 60), f'PAE:008 x {gid}', font=font(13), fill=(240, 200, 120))
        yy = y + 82
        for line in wrap(prim, 30):
            d.text((10, yy), line, font=font(12, SANS), fill=(170, 170, 170)); yy += 16
        for c, (t, lyr) in enumerate(MOMENTS):
            img, info = render(fn, t)
            im = Image.fromarray((img * 255).astype(np.uint8)).resize((cw, chh), Image.LANCZOS)
            x = lw + c * (cw + 4)
            S.paste(im, (x, y))
            d.text((x + 2, y + chh + 4), f'{t:.2f}s  ' + ('DEFINING PASSAGE' if c == 2 else ''), font=font(12), fill=(240, 200, 120))
            for i, line in enumerate(wrap(lyr, 64)[:2]):
                d.text((x + 2, y + chh + 20 + i * 15), line, font=font(11, SANS), fill=(210, 210, 210))
            d.text((x + 2, y + chh + 52), ', '.join(f'{a}={v:.3g}' if isinstance(v, float) else f'{a}={v}' for a, v in info.items() if a not in ('pick', 'gen')), font=font(10), fill=(140, 140, 140))
            log.append(dict(look=k, t=t, **{a: (float(v) if isinstance(v, (float, np.floating)) else int(v)) for a, v in info.items()}))
    S.save(f'{MUT}/mutation-sheet.jpg', quality=90)
    json.dump(log, open(f'{MUT}/sheet-measures.json', 'w'), indent=1)
    print('sheet ok')

def wrap(s, n):
    out, cur = [], ''
    for w in s.split():
        if len(cur) + len(w) + 1 > n: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return out + [cur]

# ---------------------------------------------------------------- measured invariant over the whole song
def invariant():
    tr = trace()
    pre = [x for x in tr if x['t'] < T_FINAL]
    ratios = np.array([x['eh'] / x['ch'] for x in pre])
    res = max(float(x['res'].max()) for x in tr)
    out = dict(generations=len(tr), gens_before_final=len(pre), max_ratio_before_final=float(ratios.max()),
               argmax_t=float(pre[int(ratios.argmax())]['t']), min_ratio=float(ratios.min()),
               camel_growth=float(tr[-1]['ch'] / tr[0]['ch']), eye_growth=float(pre[-1]['eh'] / tr[0]['eh']),
               max_linkage_residual=res, violations=int((ratios >= 1).sum()))
    # final frame of look A: gap in pixels
    _, info = look_A(T_FINAL + .3)
    out['final_gap_px'] = float(info['gap_px'])
    json.dump(out, open(f'{MUT}/invariant.json', 'w'), indent=1)
    print(out)
    return out

# ---------------------------------------------------------------- motion test
def video(look_key='C', t0=212.0, dur=12.0, fps=24):
    fn = {k: f for k, _, _, _, f in LOOKS}[look_key]
    # measured refresh: RMS of the master drives the CRT refresh during the tape slow; beam off at T_FINAL_END
    import librosa
    y, sr = librosa.load(f'{ROOT}/.masters/08.ogg', sr=22050, offset=t0, duration=dur)
    hop = 512; rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]
    rt = t0 + np.arange(len(rms)) * hop / sr
    db = 20 * np.log10(rms + 1e-9)
    ref = np.median(db[rt < T_SLOW])
    frames_dir = f'{OUT}/frames_{look_key}'; os.makedirs(frames_dir, exist_ok=True)
    prev = None
    n = int(dur * fps)
    for k in range(n):
        t = t0 + k / fps
        if t < T_FINAL_END:
            img, _ = render(fn, t)
            if t >= T_SLOW:
                # refresh fraction from measured loudness drop: slow tape -> beam revisits fewer strokes per frame
                cur = np.interp(t, rt, db); fr = float(np.clip(1 - (ref - cur) / 18, .12, 1))
                rows = int(H * fr); phase = int((k * H * fr) % H)
                mask = np.zeros((H, 1, 1), np.float32); idx = (np.arange(rows) + phase) % H; mask[idx] = 1
                img = img * mask + (prev * .80 if prev is not None else 0) * (1 - mask)
        else:
            img = prev * .86                                  # beam off: phosphor decay only
            img = crt_finish(img * 0 + img, t) if False else img
        prev = img
        Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(f'{frames_dir}/{k:04d}.png')
    out = f'{MUT}/mutation-test.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '1', '-framerate', str(fps), '-i', f'{frames_dir}/%04d.png',
                    '-ss', str(t0), '-t', str(dur), '-i', f'{ROOT}/.masters/08.ogg',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                    '-c:a', 'aac', '-b:a', '160k', '-shortest', out], check=True)
    print('video ok', out)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('inv', 'all'): invariant()
    if what in ('sheet', 'all'): sheet()
    if what in ('video', 'all'): video(sys.argv[2] if len(sys.argv) > 2 else 'C')
