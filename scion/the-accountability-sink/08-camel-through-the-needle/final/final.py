"""FINAL, film 08 "Camel Through the Needle" (THE ACCOUNTABILITY SINK).

Whole song, 0 -> 228.902 s, 1280x720, 24 fps, master muxed unaltered.
Medium (FINAL-BRIEF table): needle's eye + green vector CRT.  Palette: P31 phosphor green + desert gold.
Every archival frame, every drawn cast frame and every vector stroke goes through ONE phosphor tube:
luminance -> green phosphor, warm/sunlit/gilded areas -> desert gold, scanlines, bloom, barrel glass.

Six acts (turn every 30-45 s; second half denser: diptychs -> monitor walls -> brand barrage -> drain -> beam-off):
  I    0.00- 31.54  SIGNAL      the tube warms up; the beam draws the needle and the Sketchpad camel; the Oracle's lenses
  II  31.54- 75.28  THE SOLVER  operational archive: ticker, analysts, armoured cash, needle factories, the spreadsheet
  III 75.28-115.29  THE RULER   vector ruler; gold|green diptychs (wealth against workers); breakfast; the shadow wall
  IV 115.29-160.06  THE POT     midpoint: the Oracle huge; the hand turns the burner; the frog; the widow's two coins
  V  160.06-214.81  THE EYE     growth; the vault; brand barrage; the eye again; the frog boils; the sink drains
  VI 214.81-228.90  ONE PIXEL   96 years of growth replayed; tape slow; eye = camel + 1 px; beam off; the dot
All cut times are snapped to librosa onsets measured from .masters/08.ogg.  Archive = candidate, rights unchecked.

usage:  python3 final.py fetch | preview t1 t2 ... | render | strip | ledger
"""
import sys, os, json, math, subprocess, hashlib, shutil
import numpy as np
import cv2

ROOT = '/home/user/moto/scion/the-accountability-sink'
FILM = f'{ROOT}/08-camel-through-the-needle'
FIN = f'{FILM}/final'
OUT = f'{FIN}/out'
MASTER = f'{ROOT}/.masters/08.ogg'
sys.path.insert(0, f'{ROOT}/cast'); import cast as C                      # drawn cast (shared, revised concurrently)
sys.path.insert(0, f'{FILM}/mutations/src'); import mutations as MU       # Sketchpad camel + coevolution trace

W, H, FPS = 1280, 720, 24
DUR = 228.902
NF = int(round(DUR * FPS))
CW, CH = 960, 540                    # cast render size (upscaled through the tube)

# ================================================================ measured audio
_A = f'{OUT}/audio.npz'
def _audio():
    if os.path.exists(_A):
        z = np.load(_A); return {k: z[k] for k in z.files}
    import librosa
    y, sr = librosa.load(MASTER, sr=22050)
    hop = 256
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop); env = env / env.max()
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop)
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=hop)[0]
    et = np.arange(len(env)) * hop / sr
    d = dict(et=et, env=env, on_t=on * hop / sr, on_s=env[on], db=20 * np.log10(rms[:len(et)] + 1e-9))
    os.makedirs(OUT, exist_ok=True); np.savez(_A, **d); return d
AU = _audio()
ON_T, ON_S = AU['on_t'], AU['on_s']

def snap(t, tol=.35):
    """nearest measured onset within tol (strength-weighted: prefer strong ones)."""
    if t <= 0.01: return 0.0
    m = np.abs(ON_T - t) <= tol
    if not m.any(): return t
    idx = np.where(m)[0]
    score = ON_S[idx] - .6 * np.abs(ON_T[idx] - t)
    return float(round(ON_T[idx[np.argmax(score)]], 3))

def kick(t, thr=.42, tau=.20):
    i = np.searchsorted(ON_T, t, 'right')
    v = 0.0
    for j in range(max(0, i - 8), i):
        dt = t - ON_T[j]
        if ON_S[j] >= thr and dt < 1.0: v = max(v, ON_S[j] * math.exp(-dt / tau))
    return v

def db_at(t): return float(np.interp(t, AU['et'], AU['db']))
def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

# ================================================================ sources
LIB = {c['id'][:8]: c for c in json.load(open(f'{ROOT}/library/library.json'))['clips']}
LIVE = {}
for q, hs in json.load(open(f'{ROOT}/out/live-extra.json')).items():
    for h in hs: LIVE.setdefault(h['id'][:8], dict(h, query=q))
EXTRA = {  # live-search hits (movingimagearchive.com /api/search), in-point and window chosen by eye
    '8f1c5620': (2.4, 6.0),    # Easy Does It (1940): sewing-machine needle stabbing
    '1f497bb4': (0.5, 8.0),    # National Archives Building (1937): stacks corridor
    '838a8429': (8.0, 10.0),   # The National Library of Medicine (1963): reading room
    '28d28196': (12.0, 10.0),  # The Dynamic American City (1956): multi-storey car park
}
def src_info(k):
    if k in LIB:
        c = LIB[k]
        return dict(id=c['id'], url=c['source_url'], page=c.get('source_page'), title=c['title'], year=c.get('year'),
                    off=max(0.0, c['in'] - c['clip_in']), len=c['out'] - c['in'], src_in=c['in'], src_out=c['out'],
                    res=c.get('resolution'), lib=True)
    h = LIVE[k]; off, ln = EXTRA[k]
    return dict(id=h['id'], url=h['videoUrl'], page='https://www.movingimagearchive.com/sources/' + h['sourceSlug'],
                title=h['sourceTitle'], year=h.get('sourceYear'), off=off, len=min(ln, h['durationSeconds'] - off),
                src_in=h['startSeconds'] + off, src_out=h['startSeconds'] + off + min(ln, h['durationSeconds'] - off),
                res=None, lib=False, query=h['query'])

def local(k):
    p = f'{OUT}/src/{k}.mp4'
    if not os.path.exists(p):
        os.makedirs(f'{OUT}/src', exist_ok=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src_info(k)['url'], '-c', 'copy', p], timeout=600)
    return p

_SEG = {}
def segment(k, off, dur):
    """decoded frames (native res, max 640 wide, uint8) of source k from window-offset off for dur s, at 24 fps."""
    key = (k, round(off, 2), round(dur, 2))
    if key in _SEG: return _SEG[key]
    if len(_SEG) > 10: _SEG.pop(next(iter(_SEG)))
    si = src_info(k); p = local(k)
    ss = si['off'] + off
    cap = cv2.VideoCapture(p); w0 = int(cap.get(3)); h0 = int(cap.get(4)); cap.release()
    s = min(1.0, 640 / max(w0, 1)); w, h = int(w0 * s) // 2 * 2, int(h0 * s) // 2 * 2
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{ss:.3f}', '-i', p, '-t', f'{dur + .3:.3f}',
                          '-vf', f'fps={FPS},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, timeout=600).stdout
    a = np.frombuffer(raw, np.uint8); n = len(a) // (w * h * 3)
    F = a[:n * w * h * 3].reshape(n, h, w, 3) if n else np.zeros((1, h, w, 3), np.uint8)
    _SEG[key] = F
    return F

def src_frame(k, u, speed=1.0, off=0.0, need=3.0):
    """frame of source k at shot-local time u; the usable window ping-pongs rather than freezing."""
    si = src_info(k); ln = max(.3, si['len'] - off)
    dur = min(ln, need * speed + .2)
    F = segment(k, off, dur); n = len(F)
    x = int(u * speed * FPS)
    if n < 2: return F[0]
    p = 2 * (n - 1); x %= p
    return F[p - x if x >= n else x]

# ================================================================ the tube (phosphor + glass), applied to everything
GREEN = np.array([.30, 1.0, .52], np.float32)
GOLD = np.array([1.0, .74, .30], np.float32)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
_r2 = ((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2
VIG = np.clip(1 - .38 * _r2 ** 1.5, 0, 1)[..., None].astype(np.float32)
SCAN = (np.array([1.0, .86, .62], np.float32)[np.arange(H) % 3])[:, None, None]
_k = .045                                                                # barrel (curved tube glass)
MAPX = ((XX - W / 2) * (1 - _k * _r2) * (1 + _k * .6) + W / 2).astype(np.float32)
MAPY = ((YY - H / 2) * (1 - _k * _r2) * (1 + _k * .6) + H / 2).astype(np.float32)
_rng = np.random.default_rng(8)
GRAIN = [cv2.resize(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H)) for _ in range(12)]

def phos(rgb, mode='green', lv=(0.0, 1.0), warm_k=3.0):
    """RGB float [0,1] -> emissive phosphor.  green | gold | split (warm areas gold, the rest green)."""
    lum = rgb[..., 0] * .30 + rgb[..., 1] * .59 + rgb[..., 2] * .11
    lo, hi = lv
    L = np.clip((lum - lo) / max(hi - lo, .05), 0, 1)
    g = np.stack([L ** 1.7 * .42, L ** .95, L ** 1.35 * .58], -1) + (L ** 5 * .35)[..., None]
    y = np.stack([L ** .9, L ** 1.08 * .76, L ** 1.9 * .30], -1) + (L ** 5 * .30)[..., None]
    if mode == 'green': return g
    if mode == 'gold': return y
    w = np.clip((rgb[..., 0] - rgb[..., 2]) * warm_k - .12, 0, 1) * np.clip(L * 3, 0, 1)
    w = cv2.GaussianBlur(w, (0, 0), 2.0)[..., None]
    return g * (1 - w) + y * w

def levels(img):
    lum = img[..., 0] * .30 + img[..., 1] * .59 + img[..., 2] * .11
    lo, hi = np.percentile(lum, 1.5), np.percentile(lum, 99.6)
    return (float(lo), float(max(hi, lo + .15)))

def post(img, t, expo=1.0):
    """phosphor glass: kick exposure on onsets, scanlines, bloom, rolling refresh band, grain, barrel."""
    img = img * (expo * (1 + .30 * kick(t)))
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b1 = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.0), (W, H))
    b2 = cv2.resize(cv2.GaussianBlur(small, (0, 0), 9.0), (W, H))
    band = .05 * np.exp(-(((YY[:, :1] - ((t * 160) % (H * 1.6))) / 40) ** 2))[..., None]
    out = img * SCAN * (1 + band) + b1 * .35 + b2 * .28
    out = out * VIG + GRAIN[int(t * FPS) % 12][..., None] * .014 + np.array([.006, .016, .010], np.float32)
    out = cv2.remap(np.clip(out, 0, 1.5), MAPX, MAPY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return out

def cover(img, z=1.0, px=0.0, py=0.0, rot=0.0, w=W, h=H):
    """camera on a source image: cover the w x h frame, zoom z, pan (fraction of source), rotate (deg)."""
    sh, sw = img.shape[:2]
    S = max(w / sw, h / sh) * z
    cx, cy = sw / 2 + px * sw, sh / 2 + py * sh
    M = cv2.getRotationMatrix2D((cx, cy), rot, S)
    M[0, 2] += w / 2 - cx; M[1, 2] += h / 2 - cy
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def f32(a): return a.astype(np.float32) / 255

# ================================================================ vector layer (the beam)
class Beam:
    def __init__(self): self.g = np.zeros((H, W), np.uint8); self.y = np.zeros((H, W), np.uint8)
    def lay(self, col): return self.y if col == 'gold' else self.g
    def poly(self, pts, col='green', w=2, val=255, closed=False):
        p = np.round(np.asarray(pts, np.float64) * 8).astype(np.int32)
        cv2.polylines(self.lay(col), [p], closed, val, w, cv2.LINE_AA, shift=3)
    def text(self, s, x, y, scale, col='green', th=2, font=cv2.FONT_HERSHEY_SIMPLEX, val=255):
        cv2.putText(self.lay(col), s, (int(x), int(y)), font, scale, val, th, cv2.LINE_AA)
    def circle(self, c, r, col='gold', w=2, val=255):
        cv2.circle(self.lay(col), (int(c[0] * 8), int(c[1] * 8)), int(r * 8), val, w, cv2.LINE_AA, shift=3)
    def img(self, k=1.0):
        return (f32(self.g)[..., None] * GREEN + f32(self.y)[..., None] * GOLD) * k

def partial(polys, f):
    """beam-drawing reveal: the first fraction f of the total stroke length."""
    L = [np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)) for p in polys]; tot = sum(L) * f; out = []
    for p, l in zip(polys, L):
        if tot <= 0: break
        if tot >= l: out.append(p); tot -= l; continue
        seg = np.linalg.norm(np.diff(p, axis=0), axis=1); c = np.r_[0, np.cumsum(seg)]
        j = int(np.clip(np.searchsorted(c, tot), 1, len(seg))); a = (tot - c[j - 1]) / max(seg[j - 1], 1e-6)
        out.append(np.vstack([p[:j], p[j - 1] + (p[j] - p[j - 1]) * a])); break
    return out, (out[-1][-1] if out else None)

def text_center(B, s, cy, scale, col='gold', th=3, reveal=1.0):
    n = int(math.ceil(len(s) * reveal))
    (tw, _), _ = cv2.getTextSize(s, cv2.FONT_HERSHEY_SIMPLEX, scale, th)
    B.text(s[:n], W / 2 - tw / 2, cy, scale, col, th)
    if 0 < reveal < 1:                                           # the beam spot at the writing head
        (pw, _), _ = cv2.getTextSize(s[:n], cv2.FONT_HERSHEY_SIMPLEX, scale, th)
        return (W / 2 - tw / 2 + pw, cy - 10)

def needle_poly(cx, cy, eye_h, shaft_len, tilt=0.0):
    """a needle in pixels: outline and eye.  cy = eye centre."""
    ew = eye_h * .30; bw = ew * 1.15
    th = np.linspace(0, 2 * np.pi, 64)
    eye = np.c_[ew / 2 * np.cos(th), eye_h / 2 * np.sin(th)]
    top = -eye_h / 2 - bw * .9
    out = np.array([[-bw, top + bw * .4], [0, top - bw * .2], [bw, top + bw * .4], [bw, eye_h / 2 + bw * .4],
                    [bw * .3, shaft_len - bw * 2], [0, shaft_len], [-bw * .3, shaft_len - bw * 2], [-bw, eye_h / 2 + bw * .4],
                    [-bw, top + bw * .4]])
    c, s = math.cos(tilt), math.sin(tilt)
    R = lambda p: np.c_[cx + p[:, 0] * c - p[:, 1] * s, cy + p[:, 0] * s + p[:, 1] * c]
    return R(out), R(eye)

_TR = None
def camel_polys(gi, phase, cx, gy, s):
    """Sketchpad camel (mutations.py constraint graph, solved) in pixels: generation gi of the seed-8 trace."""
    global _TR
    if _TR is None: _TR = MU.trace()
    G = _TR[min(gi, len(_TR) - 1)]; g = G['cam'][G['elite_c']]
    P, Cc = MU.camel_graph(g, phase); P, _ = MU.solve(P, Cc, 30); P = P / _TR[0]['ch']
    P = P - np.array([(P[:, 0].min() + P[:, 0].max()) / 2, P[:, 1].min()])
    return [np.c_[cx + st[:, 0] * s, gy - st[:, 1] * s] for st in MU.camel_strokes(P)], P

# ---------------------------------------------------------------- vector scenes
def v_boot(t, u, a, d):
    B = Beam()
    if u < .35:                                            # power-on dot
        r = 2 + 3 * u / .35; B.circle((W / 2, H / 2), r, 'green', -1)
        return B.img(1.5)
    if u < .75:                                            # dot -> line
        k = ease((u - .35) / .4); B.poly([(W / 2 - k * W * .48, H / 2), (W / 2 + k * W * .48, H / 2)], 'green', 3)
        return B.img(1.4)
    k = ease((u - .75) / (d - .75))                        # line opens to a raster; the beam begins the needle
    img = B.img()
    img += np.exp(-((YY - H / 2) / (4 + k * H * .5)) ** 2)[..., None] * GREEN * .10 * (1 - .6 * k)
    B2 = Beam(); o, e = needle_poly(W * .5, H * .40, 150, 900)
    ps, head = partial([o, e], k * .35)
    for p in ps: B2.poly(p, 'gold', 2)
    if head is not None: B2.circle(head, 5, 'gold', -1)
    return img + B2.img()

def v_needle(t, u, a, d):
    B = Beam()
    view = d['view']
    if view == 0:
        f = .35 + .65 * ease(a * 1.15)
        o, e = needle_poly(W * .5, H * .40, 150, 900, tilt=.04 - .08 * a)
    elif view == 2:                                         # the eye narrows as we push in; a camel tries the gap
        f = 1.0; z = 1.4 + 1.2 * ease(a)
        o, e = needle_poly(W * .5, H * .5, 150 * z * 1.6 * (1 - .55 * ease(a * 1.3)), 900 * z, tilt=.05 - .1 * a)
        cp, _ = camel_polys(0, (t / .62719) / 4 % 1, W * (.05 + .25 * a), H * .5 + 110, 230)
        for p in cp: B.poly(p, 'green', 3)
    else:
        f = 1.0; z = 1 + 1.8 * ease(a)
        o, e = needle_poly(W * .5, H * .5, 150 * z * 1.6, 900 * z, tilt=-.05 + .1 * a)
    ps, head = partial([o, e], f)
    for p in ps: B.poly(p, 'gold', 3 if view else 2)
    if head is not None and f < 1: B.circle(head, 6, 'gold', -1)
    # Sketchpad construction marks: the eye's constraint axis (no labels)
    B.poly([(W * .5, 0), (W * .5, H)], 'green', 1, 60)
    return B.img()

def v_camel(t, u, a, d):
    B = Beam(); view = d['view']
    phase = (t / .62719) / 4 % 1
    if view == 0:   s, cx, gy, ncx, eh = 210, W * .30 + 140 * a, H * .80, W * .78, 120
    elif view == 1: s, cx, gy, ncx, eh = 520, W * .45 + 60 * a, H * 1.25, W * 1.1, 300
    else:           s, cx, gy, ncx, eh = 380 - 120 * ease(a), W * .14 + 330 * ease(a), H * .95 - 60 * a, W * .78 - 60 * a, 210 * (1 - .4 * ease(a))
    cp, _ = camel_polys(0, phase, cx, gy, s)
    f = 1.0 if view else min(1.0, .25 + a * 1.6)
    ps, head = partial(cp, f)
    for p in ps: B.poly(p, 'green', 3)
    if head is not None and f < 1: B.circle(head, 5, 'green', -1)
    o, e = needle_poly(ncx, gy - eh * 1.1, eh, 1400)
    B.poly(o, 'gold', 2); B.poly(e, 'gold', 2)
    B.poly([(0, gy + 2), (W, gy + 2)], 'green', 1, 70)
    return B.img()

def v_text(t, u, a, d):
    B = Beam(); lines = d['lines']; n = len(lines); sc = d.get('scale', 2.6)
    per = .75 / n; head = None
    for i, s in enumerate(lines):
        r = ease((a - i * per) / per) if a < .78 else 1.0
        cy = H / 2 + (i - (n - 1) / 2) * sc * 42 + sc * 14
        h = text_center(B, s, cy, sc, d.get('col', 'gold'), d.get('th', 4), r)
        if h: head = h
    if head:                                                # the writing beam: a tall bar cursor, never a dot
        hx, hy = head; hh = sc * 30
        B.poly([(hx + 8, hy + 10 - hh * .5), (hx + 8, hy + 10 + hh * .5)], d.get('col', 'gold'), 4)
    img = B.img()
    if 'under' in d:                                        # a vector figure behind the type
        img = img + d['under'](t, u, a, d) * .35
    return img

def v_ruler(t, u, a, d):
    """THIS A RULER: a Sketchpad ruler measures the camel, then the eye; the camel is always more."""
    B = Beam(); view = d['view']
    phase = (t / .62719) / 4 % 1
    if view == 0:
        s, cx, gy = 300, W * .42, H * .86
        cp, P = camel_polys(40, phase, cx, gy, s)
        for p in cp: B.poly(p, 'green', 2)
        top = gy - (P[:, 1].max()) * s
        x0 = W * .80; y1 = gy; y0 = y1 - (y1 - top) * ease(a * 1.6)
        B.poly([(x0, gy), (x0, gy - H * .75)], 'gold', 2)
        for k in range(0, 40):
            yy = gy - k * H * .75 / 40; B.poly([(x0, yy), (x0 - (22 if k % 5 == 0 else 10), yy)], 'gold', 2)
        B.poly([(cx - 300, top), (x0, top)], 'gold', 1, 140)
        B.poly([(x0 + 8, y1), (x0 + 8, y0)], 'gold', 5)
    else:
        o, e = needle_poly(W * .40, H * .45, 70, 1000)
        B.poly(o, 'gold', 2); B.poly(e, 'gold', 2)
        x0 = W * .62
        B.poly([(x0, H * .1), (x0, H * .9)], 'green', 2)
        for k in range(0, 48):
            yy = H * .1 + k * H * .8 / 48; B.poly([(x0, yy), (x0 + (22 if k % 6 == 0 else 10), yy)], 'green', 2)
        B.poly([(W * .40, H * .45 - 35), (x0, H * .45 - 35)], 'gold', 1, 140)
        B.poly([(W * .40, H * .45 + 35), (x0, H * .45 + 35)], 'gold', 1, 140)
        # the camel's height on the same ruler, still climbing
        hh = H * .8 * (.4 + .6 * ease(a * 1.3))
        B.poly([(x0 - 10, H * .9), (x0 - 10, H * .9 - hh)], 'green', 6)
    text_center(B, 'THIS A RULER', H * .14, 1.6, 'gold', 3, min(1, a * 3))
    return B.img()

def v_sheet(t, u, a, d):
    """the same spreadsheet application: a grid on the tube; one cell's number goes up by one."""
    B = Beam(); z = d.get('z', 1.0)
    cols, rows = 6, 9; cw, ch = 210 * z, 58 * z
    ox = W / 2 - cols * cw / 2 + (-40 * a if z > 1 else 0); oy = H / 2 - rows * ch / 2 - 40 * a * z
    for i in range(cols + 1): B.poly([(ox + i * cw, oy), (ox + i * cw, oy + rows * ch)], 'green', 1, 120)
    for j in range(rows + 1): B.poly([(ox, oy + j * ch), (ox + cols * cw, oy + j * ch)], 'green', 1, 120)
    rng = np.random.default_rng(3)
    for j in range(rows):
        for i in range(cols):
            if (i + j) % 3 == 0: continue
            v = rng.integers(1000, 999999)
            B.text(f'{v:,}', ox + i * cw + 10 * z, oy + j * ch + 40 * z, .8 * z, 'green', 1, cv2.FONT_HERSHEY_PLAIN)
    n = 157000000000 + int(u * 24 / 6)                     # +1 every 6 frames: a slightly larger number
    hj = 4
    B.poly([(ox + cw, oy + hj * ch), (ox + 5 * cw, oy + hj * ch), (ox + 5 * cw, oy + (hj + 1) * ch), (ox + cw, oy + (hj + 1) * ch)], 'gold', 2, closed=True)
    B.text(f'{n:,}', ox + cw + 20 * z, oy + hj * ch + 44 * z, 1.5 * z, 'gold', 2, cv2.FONT_HERSHEY_SIMPLEX)
    if d.get('lyric'):
        text_center(B, 'A SLIGHTLY LARGER NUMBER', H * .92, 1.3, 'gold', 3, min(1, a * 2.2))
    return B.img()

def v_rosette(t, u, a, d):
    """Whitney: the widow's two coins as harmonic rosettes; 'sow' scatters them into many."""
    B = Beam(); n = d.get('n', 1)
    for m in range(n):
        rng = np.random.default_rng(m)
        cx = W / 2 + (0 if n == 1 else (rng.uniform(-.42, .42) * W * min(1, .3 + a * 1.4)))
        cy = H / 2 + (0 if n == 1 else (rng.uniform(-.38, .38) * H * min(1, .3 + a * 1.4)))
        R = (230 if n == 1 else 70 + 40 * rng.uniform()) * (1 + .1 * kick(t))
        p, q = (3, 7) if n == 1 else (int(rng.integers(2, 6)), int(rng.integers(5, 11)))
        T = np.linspace(0, (u * 1.4 + m + 2.0) * 2 * np.pi * .5, 700)
        x = cx + R * (.62 * np.cos(p * T * .3) + .38 * np.cos(q * T * .3 + 1.0))
        y = cy + R * (.62 * np.sin(p * T * .3) - .38 * np.sin(q * T * .3 + 1.0))
        B.poly(np.c_[x, y], 'gold' if m % 3 else 'green', 1 if n > 1 else 2, 200)
        for s in (0, 1):                                   # the two coins ride the trace
            k = len(x) - 1 - s * 40
            if k > 0:
                B.circle((x[k], y[k]), 16 if n == 1 else 7, 'gold', 2); B.circle((x[k], y[k]), 5 if n == 1 else 2, 'gold', -1)
    if d.get('lyric'): text_center(B, d['lyric'], H * .90, 1.8, 'gold', 3, min(1, a * 2.5))
    return B.img()

def v_meter(t, u, a, d):
    """the artistic ambitions of a parking meter: a vector meter whose needle runs down to nothing."""
    B = Beam(); cx, cy = W / 2 + 30 * math.sin(u), H * .40
    B.poly([(cx - 22, cy + 150), (cx - 22, H + 10)], 'green', 2); B.poly([(cx + 22, cy + 150), (cx + 22, H + 10)], 'green', 2)
    th = np.linspace(0, 2 * np.pi, 80)
    B.poly(np.c_[cx + 150 * np.cos(th), cy + 170 * np.sin(th)], 'green', 3, closed=True)
    arc = np.linspace(-2.4, -.74, 40)
    B.poly(np.c_[cx + 110 * np.cos(arc), cy + 40 + 110 * np.sin(arc)], 'gold', 2)
    for k in range(9):
        aa = -2.4 + k * (1.66 / 8); B.poly([(cx + 100 * math.cos(aa), cy + 40 + 100 * math.sin(aa)), (cx + 120 * math.cos(aa), cy + 40 + 120 * math.sin(aa))], 'gold', 2)
    ang = -.74 - 1.66 * ease(a * 1.1) + .05 * math.sin(u * 30) * (1 - a)
    B.poly([(cx, cy + 40), (cx + 105 * math.cos(ang), cy + 40 + 105 * math.sin(ang))], 'gold', 4)
    B.poly([(cx - 30, cy + 100), (cx + 30, cy + 100)], 'green', 3)                 # coin slot
    return B.img()

def v_grow(t, u, a, d):
    """what was it growing for: the camel grows generation by generation; the needle widens by hairs."""
    B = Beam()
    gi = int(30 + 200 * ease(a))
    _, P = camel_polys(gi, 0, 0, 0, 1)
    hgt = P[:, 1].max(); s = min(H * .62 / hgt, 300)
    phase = (t / .62719) / 4 % 1
    cp, _ = camel_polys(gi, phase, W * .40, H * .86, s)
    for p in cp: B.poly(p, 'green', 3)
    eh = 110 * (1 + .1 * a)
    o, e = needle_poly(W * .84, H * .86 - eh * 1.3, eh, 1200)
    B.poly(o, 'gold', 2); B.poly(e, 'gold', 2)
    B.poly([(0, H * .86 + 2), (W, H * .86 + 2)], 'green', 1, 70)
    return B.img()

VEC = dict(boot=v_boot, needle=v_needle, camel=v_camel, text=v_text, ruler=v_ruler, sheet=v_sheet,
           rosette=v_rosette, meter=v_meter, grow=v_grow)

# ================================================================ cast scenes (drawn, never photoreal)
def _bg_dark(): return C.bg_glow(CW, CH, inner="#3a3020", outer="#030303", cx=.5, cy=.62, r=.85, grain_k=.02)
def _bg_under(): return C.bg_glow(CW, CH, inner="#5a3a14", outer="#020202", cx=.5, cy=1.05, r=.9, grain_k=.02)
def _bg_window(): return C.bg_glow(CW, CH, inner="#f6d58f", outer="#7a3018", cx=.5, cy=.42, r=.8, grain_k=.02)

def lerp_box(b0, b1, k): k = ease(k); return tuple(x + (y - x) * k for x, y in zip(b0, b1))

def _draw(parts, style, box, t, bg, margin=0.0, view=None, pal=None, opts=None):
    cv = C.Canvas(CW, CH, bg=bg)
    C.render(cv, parts, style, view or C.fit(box, CW, CH, margin), t=t, pal=pal, opts=opts)
    C.finish(cv, style)
    return cv.array()

_LENS = ('lens', 'goldlow', 'goldhi', 'flare', 'frame', 'temple', 'bridge')
def oracle_wide(t, a, box0, box1, **kw):
    """the sinister wide (director's note): hooded, tilted, from below; the face sinks into shadow under a hard
    underlight and only the opaque lenses glow.  Two passes: the whole bust darkened top-down, then the lenses on top."""
    o = C.oracle(t, kw.pop('expr', 'gold'), **kw)
    box = lerp_box(box0, box1, a)
    full = f32(_draw(o, 'cutout', box, t, _bg_under()))
    ln = f32(_draw([p for p in o if p.name.startswith(_LENS)], 'cutout', box, t, np.zeros((CH, CW, 3), np.float32)))
    yy = np.linspace(0, 1, CH, dtype=np.float32)[:, None, None]
    g = np.clip(.03 + 1.1 * np.clip((yy - .15) / .85, 0, 1) ** 2.2, 0, 1)
    dark = np.clip(full, 0, 1) ** 2.4 * g
    al = np.clip(ln.max(2, keepdims=True) * 3, 0, 1)
    return dark * (1 - al) + ln * al * 1.15

def tiny_far(t, u, a, d):
    """new device: he is tiny and far off, seen from behind in a pool of light; his shadow fills the wall,
    the lenses burn in it, and the workers walking under it vanish one by one."""
    cv = C.Canvas(CW, CH, bg=_bg_dark())
    view = C.fit(C.SHADOW_BOX, CW, CH, 0.0)
    C.render(cv, C.shadow_wall_bg(t), 'cutout', view, t=t)
    s0, tx0, ty0 = view
    k = 2.05 + .25 * ease(a)
    o = C.oracle(t, 'watch', blink=0.0, low=0.8, glare=0.0, flare=0.0)
    sv = (s0 * k, tx0 + s0 * (960 - 500 * k), ty0 + s0 * (40 - 300 * k))
    C.cast_shadow(cv, o, sv, k=0.86, blur=4.0 * s0 * k + 2, t=t)
    fl = .25 + .5 * kick(t)
    C.render(cv, [p for p in C.oracle(t, 'watch', blink=0.0, low=0.8, flare=fl) if p.name.startswith('flare')], 'silhouette', sv, t=t)
    gone = d.get('gone', [])                                 # workers vanish on these shot-local times
    for i in range(6):
        if i < len(gone) and u >= gone[i]: continue
        x = (150 + i * 330 + 70 * t) % 2200 - 150
        C.render(cv, C.place(C.worker(t, 0.0, phase=i * .37, carry=(i % 3 != 2), name=f'w{i}', tone=i), x, 900, 1.0), 'cutout', view, t=t)
    img = f32(cv.array())
    # the pool of light he stands in, far off
    fx, fy = CW * .5, CH * .93
    img = img + (np.exp(-(((np.arange(CW)[None, :] - fx) / 120) ** 2 + ((np.arange(CH)[:, None] - fy) / 30) ** 2)) * .55)[..., None] * np.array([1, .85, .55], np.float32)
    cb = C.Canvas(CW, CH, bg=np.zeros((CH, CW, 3), np.float32))
    C.render(cb, C.place(C.oracle_back(t), 960 - 500 * .2, 1010 - 1000 * .2, .2), 'cutout', view, t=t)
    fg = f32(cb.array()); al = np.clip(fg.max(2, keepdims=True) * 4, 0, 1)
    img = img * (1 - al) + fg * al
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)

def cast_img(name, t, u, a, d):
    if name == 'lenses':        # "This is a song about Warren Buffett": the lenses fill the frame, numbers in them
        o = C.oracle(t, 'oracle', menace=1.0, low=.5, blink=0)
        return _draw(o, 'cutout', lerp_box((230, 250, 770, 560), (150, 140, 850, 860), a), t, _bg_under())
    if name == 'oracle_low':    # from below, hooded and tilted, face in shadow, gold lenses; flare on the measured hit
        fl = max(.2, math.exp(-((u - d.get('fl', 1.2)) / .15) ** 2))
        return (np.clip(oracle_wide(t, a, (-160, 60, 1100, 1300), (0, 120, 1000, 1180), low=1.0, menace=1.0, lens='gold', flare=fl,
                                    blink=0, brow_up=30, raise_=-20, tilt=-1.0, grin=.85, roll=.14, yaw=.32), 0, 1) * 255).astype(np.uint8)
    if name == 'oracle_flare':  # midpoint: white flare decays to gold; he leans in; the push goes into the lenses
        fl = max(.25, math.exp(-u / .35))
        return (np.clip(oracle_wide(t, a, (-160, 0, 1160, 1380), (180, 230, 860, 760), low=1.0, menace=1.0,
                                    lens='white' if u < .5 else 'gold', flare=fl, blink=0, brow_up=30, raise_=-20, tilt=-1.0,
                                    grin=.85, roll=.14, yaw=.32, lean=.6 * a), 0, 1) * 255).astype(np.uint8)
    if name == 'tiny_far':
        return tiny_far(t, u, a, d)
    if name == 'lenses_ticker': # "the most intelligent investor": ticker lenses, tilt, slow lean
        o = C.oracle(t, 'oracle', menace=1.0, low=.7, roll=-.08, lean=.5 * a, blink=0)
        return _draw(o, 'cutout', lerp_box((180, 200, 820, 700), (250, 260, 750, 540), a), t, _bg_under())
    if name in ('desk_paper', 'desk_turn', 'desk_window'):
        pose = 'paper' if name != 'desk_window' else 'still'
        turn = .6 * ease((u - .2) / 1.0) if name == 'desk_turn' else 0.0
        b0, b1 = ((160, 40, 1760, 940), (420, 150, 1500, 758)) if name != 'desk_window' else ((0, 0, 1920, 1080), (300, 80, 1620, 822))
        return _draw(C.oracle_desk(t, pose, turn=turn), 'silhouette', lerp_box(b0, b1, a), t, _bg_window())
    if name == 'desk_coke':
        s = ease(a * 1.6) - ease((a - .75) * 4)
        return _draw(C.oracle_desk(t, 'coke', sip=s), 'silhouette', (520, 200, 1400, 695), t, _bg_window())
    if name == 'hand_can':
        lift = ease(a * 1.8) * (1 - ease((a - .7) * 3)); sq = ease(a * 4)
        return _draw(C.oracle_hand_can(t, lift=lift, squeeze=sq), 'cutout', lerp_box((200, 120, 1060, 820), (330, 200, 980, 690), a), t, _bg_dark())
    if name == 'breakfast':     # the $3 breakfast: the bag on the seat, the can, under one hard lamp
        parts = C.stack(C.burger_bag(420, 560, 300, 380, crumple=.3 * a), C.cherry_can(720, 610, 1.0, rot=.05, t=t))
        return _draw(parts, 'cutout', lerp_box((130, 220, 1000, 860), (300, 330, 860, 760), a), t, _bg_dark())
    if name == 'shadow_wall':
        cv = C.Canvas(CW, CH, bg=_bg_dark())
        C.render_shadow_wall(cv, t, view=C.fit(C.SHADOW_BOX, CW, CH, 0.0), grow=d.get('g0', 0) + (d.get('g1', .6) - d.get('g0', 0)) * a,
                             workers=6, glint=math.exp(-((u - d.get('gl', 1.6)) / .2) ** 2))
        C.finish(cv, 'cutout'); return cv.array()
    if name == 'burner':        # he turns the burner up a notch, click, click, click; the smile holds above
        turn = min(1.0, .2 + .27 * int(u / .62 + 1) + .05 * ease((u % .62) / .1))
        box = lerp_box((280, 860, 1120, 1260), (40, 120, 1160, 1260), ease((a - .45) * 2))
        return _draw(C.oracle_burner(t, turn=turn), 'cutout', box, t, _bg_dark())
    if name == 'frog':
        h = d['h0'] + (d['h1'] - d['h0']) * a
        # the smile flattens as the heat rises (no cute frog): pinpoint pupils, no blush
        return _draw(C.frog(t, heat=h, pot=d.get('pot', 'glass'), smile=float(np.clip(.85 - 2.2 * h, -.45, .3)), cheeks=.0), 'cutout', lerp_box(d.get('b0', C.FROG_BOX), d.get('b1', (200, 160, 800, 700)), a), t, _bg_dark())
    if name == 'stroke_lid':
        return _draw(C.oracle_stroke_lid(t, heat=.55, period=2.4), 'cutout', lerp_box(C.STROKE_BOX, (140, 140, 1140, 900), a), t, _bg_dark())
    if name == 'widow':
        offer = ease(u / .7); drop = .1 * ease((u - .8) / .4)  # the palm offers; the fall is in the close-up
        return _draw(C.widows_coins(t, offer=offer, drop=drop), 'cutout', lerp_box(C.COINS_BOX, (80, 300, 1040, 880), a), t, _bg_dark())
    if name == 'widow_close':   # re-framed on the hit: close on the palm as the two coins fall
        drop = .08 + .32 * ease((u - .35) / .8)              # the two coins tilt, then slip off the palm
        return _draw(C.widows_coins(t, offer=1.0, drop=drop), 'cutout', lerp_box((330, 550, 800, 815), (380, 580, 760, 795), a), t, _bg_dark())
    if name == 'palm':
        k = ease(a * 1.25); cl = ease((a - .78) * 5)
        return _draw(C.coins_to_palm(t, k=k, n=9, close=cl), 'cutout', lerp_box(C.PALM_BOX, (200, 160, 1020, 760), a), t, _bg_dark())
    if name == 'house_night':
        return _draw(C.little_house(t, lights=ease(a * 1.5), night=.85), 'cutout', lerp_box(C.HOUSE_BOX, (160, 120, 900, 820), a), t, _bg_dark())
    if name == 'sink':
        return _draw(C.sink(t, swirl=1.0, level=1 - .7 * a, things=("coin", "frog", "coin"), speed=1.6), 'cutout',
                     lerp_box(C.SINK_BOX, (240, 160, 760, 640), a), t, _bg_dark())
    raise KeyError(name)

# ================================================================ the needle's eye (the reel's hook, rebuilt in the tube)
_BR = cv2.GaussianBlur(np.tile(_rng.normal(0, 1, (1, W)).astype(np.float32), (H, 1)), (0, 0), 1.2)
def eye_scene(t, u, a, d):
    src = f32(src_frame(d['src'], u, d.get('speed', .7), d.get('off', 0.0), need=4))
    eye_a = d['ea'] * (1 + .25 * ease((u - .3) / .5) * d.get('widen', 1))     # the eye widens on the hit ...
    cam_z = d['cz'] * (1 + .35 * ease((u - .3) / .5) * d.get('widen', 1)) * (1 + .03 * u)   # ... the camel grows more
    inside = f32(cover((src * 255).astype(np.uint8), cam_z, *d.get('cp', (0, 0))))
    bgsrc = f32(src_frame(d.get('bg', d['src']), u, .5, d.get('bgoff', 0.0), need=4))
    bg = cv2.GaussianBlur(f32(cover((bgsrc * 255).astype(np.uint8), 1.1 + .1 * a, -.1 + .2 * a, 0)), (0, 0), 6) * .45
    th = math.radians(d.get('tilt', 2.0) * (1 - 2 * a))
    s = 1.0 + .03 * u
    x = (XX - W / 2) / s - (d.get('cx', W / 2) - W / 2); y = (YY - H / 2) / s + H * .06
    xr = x * math.cos(th) + y * math.sin(th); yr = -x * math.sin(th) + y * math.cos(th)
    eb = H * d.get('eb', .36)
    qy = np.maximum(np.abs(yr) - (eb - eye_a), 0); d_eye = np.sqrt(xr ** 2 + qy ** 2) - eye_a
    A = eye_a * 1.9 + 34; top = -eb - A * 1.05
    d_body = np.where(yr < top + A, np.sqrt(xr ** 2 + np.minimum(yr - (top + A), 0) ** 2) - A, np.abs(xr) - A)
    body = np.clip(.5 - d_body / 1.5, 0, 1)[..., None]; hole = np.clip(.5 - d_eye / 1.2, 0, 1)[..., None]
    uu = np.clip(xr / A, -1, 1); n = np.sqrt(1 - uu ** 2)
    spec_x = -.35 + .25 * math.sin(u * .9) + .3 * kick(t)
    steel = .10 + .40 * n ** 2 + .9 * np.exp(-((uu - spec_x) / .07) ** 2) + .25 * np.exp(-((uu + .62) / .05) ** 2)
    steel = steel * (1 + .05 * _BR)
    rim = np.exp(-((d_eye - 3) / 2.2) ** 2) * (.9 + .5 * kick(t)) - .55 * np.exp(-((d_eye - 11) / 6) ** 2)
    steel = (steel + rim)[..., None] * np.array([.62, .70, .66], np.float32)      # cool steel -> green in the tube
    glow = cv2.GaussianBlur(inside * hole, (0, 0), 40) * 1.4
    shadow = 1 - .6 * cv2.GaussianBlur(body[..., 0], (0, 0), 30)[..., None]
    rgb = bg * shadow * (1 - body) + (steel + glow) * body * (1 - hole) + inside * 1.15 * hole
    return phos(np.clip(rgb, 0, 1), 'split', (0.02, .95), warm_k=4.0)

# ================================================================ walls and diptychs (second-half density)
def wall_scene(t, u, a, d, sh):
    n = d['n']; srcs = d['srcs']; modes = d.get('modes', ['gold'])
    gap = 6; cw, chh = (W - gap * (n + 1)) // n, (H - gap * (n + 1)) // n
    img = np.zeros((H, W, 3), np.float32)
    ons = [o for o, s in zip(ON_T, ON_S) if sh['t0'] <= o < t and s > .3]
    for j in range(n):
        for i in range(n):
            c = j * n + i
            k = srcs[(c * 7 + j + len(ons) * (1 + (c % 3))) % len(srcs)]
            fr = src_frame(k, u + c * .37, 1.0, 0.0, need=2.6)
            cell = f32(cover(fr, 1.05 + .08 * a, 0, 0, 0, cw, chh))
            lv = levels(cell[::4, ::4])
            md = modes[c % len(modes)]
            x0 = gap + i * (cw + gap); y0 = gap + j * (chh + gap)
            img[y0:y0 + chh, x0:x0 + cw] = phos(cell, md, lv)
    return img

def super_scene(t, u, a, d, sh):
    """double exposure in the tube: source a (pushing in) with source b burning through it more and more."""
    A = f32(cover(src_frame(d['a'], u, 1.0, d.get('aoff', 0.0), need=2.0), d.get('az', (1.3, 1.9))[0] + (d.get('az', (1.3, 1.9))[1] - d.get('az', (1.3, 1.9))[0]) * ease(a), *d.get('ap', (0, 0))))
    B = f32(cover(src_frame(d['b'], u, 1.3, d.get('boff', 0.0), need=2.0), 1.2 + .2 * a))
    k = d.get('k0', .25) + (d.get('k1', .8) - d.get('k0', .25)) * ease(a)
    img = 1 - (1 - A) * (1 - B * k)
    return phos(img, d.get('md', 'split'), levels(img[::4, ::4]), warm_k=3.0)

def dip_scene(t, u, a, d, sh):
    L = src_frame(d['l'], u, 1.0, d.get('loff', 0.0), need=2.6); R = src_frame(d['r'], u, 1.0, d.get('roff', 0.0), need=2.6)
    hw = W // 2
    l = f32(cover(L, 1.05 + .12 * a, .04 - .08 * a, 0, 0, hw, H)); r = f32(cover(R, 1.15 - .1 * a, -.04 + .08 * a, 0, 0, hw, H))
    img = np.concatenate([phos(l, 'gold', levels(l[::4, ::4])), phos(r, 'green', levels(r[::4, ::4]))], 1)
    img[:, hw - 2:hw + 2] = GOLD * (.6 + .8 * kick(t))
    return img

# ================================================================ Act VI: the CRT (reel lineage, fixed: camel stays readable; the dot lives to the end)
T_SLOW, T_FINAL, T_OFF = MU.T_SLOW, MU.T_FINAL, MU.T_FINAL_END     # 220.311 (beatgrid) / 221.46, 222.64 (cues.json)
T_BLACK = 228.60
T_SLIDE = 222.46           # measured onset: after the equality is shown, the camel slides through the eye
T_OFF = 224.62             # measured onset: the beam goes off (was 222.64: the payoff needs ~2 s to be seen)
FLASH_POOL = ['72f206a1', 'd2ed8576', 'c7589243', '88b6baf2', '91eea98b', 'ffa9938b', '1dccd3c3', 'f221f77a', '72581186',
              '5a8ed43b', 'a725e070', '6e3fa731', '99084d6e', 'c2a64396', 'f22b6dc8', '8d9a9fc4', 'c20c3729', '0dcb05f1',
              '325aa49a', '704b05e2', 'b7c2d9ea', '97e9dfbc', '5b5fe38d', '662b7668']
_FON = [(o, s_) for o, s_ in zip(ON_T, ON_S) if s_ >= .2]
class CRT:
    def __init__(self, t0): self.t0 = t0; self.prev = None; self.ghost = None; self.eye_px = (W * .6, H * .5); self.cam = None
    def draw(self, t):
        tr = MU.trace()
        a = (min(t, T_SLOW) - self.t0) / (T_SLOW - self.t0)
        gi = int(np.clip(a, 0, 1) * (len(tr) - 1))
        if t >= T_FINAL: gi = len(tr) - 1
        G = tr[gi]; g = G['cam'][G['elite_c']]; ch, eh = G['ch'], G['eh']; ch0 = tr[0]['ch']
        grow = ch / ch0
        cam_h = min(H * .26 * grow ** .30 * (1 + .06 * kick(t)), H * .60)      # capped: a camel, not line fragments
        if t > T_SLOW: cam_h = cam_h + (H * .50 - cam_h) * ease((t - T_SLOW) / (T_FINAL - T_SLOW))
        frozen = t >= T_FINAL
        phase = 0.0 if frozen else (t / .62719) / 4 % 1
        P, Cc = MU.camel_graph(g, phase); P, _ = MU.solve(P, Cc, 30); P = P / ch
        eye_h = (eh / ch) if not frozen else 1.0 + 1.0 / cam_h       # Sketchpad equality: eye = camel + 1 px
        if frozen: P = P - np.array([0, P[:, 1].min() - .05])          # the camel stands exactly in the eye's span
        m = 0.0 if frozen else 9.0 * max(MU.growth_rate(G['t']), 0.0) * .5
        nx = 1.30
        P = P + np.array([nx - .30 - P[:, 0].max(), 0])
        nc = np.array([nx, eye_h * .5 + .05])
        s = cam_h; length = (P[:, 0].max() - P[:, 0].min()) + .4
        cx = W * .5 - (nx - length / 2 + .1) * s; gy = H * .84
        if not frozen: cx += 10 * math.sin(t * .7); gy += 5 * math.sin(t * .53)
        else: cx += 10 * math.sin(T_FINAL * .7); gy += 5 * math.sin(T_FINAL * .53)
        slide = 0.0
        if t >= T_SLIDE:                                         # ... and it goes through
            slide = ease((t - T_SLIDE) / (T_OFF - .3 - T_SLIDE)) * (P[:, 0].max() - P[:, 0].min() + .55)
        Lc = np.zeros((H, W), np.uint8); Ln = np.zeros((H, W), np.uint8)
        def poly(L, pts, val, wdt):
            p = np.c_[cx + pts[:, 0] * s, gy - pts[:, 1] * s]
            cv2.polylines(L, [np.round(p * 8).astype(np.int32)], False, val, wdt, cv2.LINE_AA, shift=3)
        for st in MU.camel_strokes(P + np.array([slide, 0])):
            qq, _ = MU.precompensate(st, nc, m)
            dense = np.vstack([np.linspace(qq[k], qq[k + 1], 14) for k in range(len(qq) - 1)])
            poly(Lc, dense + MU.dipole_deflect(dense, nc, m), 255, 3)
        eye, out = MU.needle_strokes(eye_h, shaft=3.0, cx=nc[0])
        poly(Ln, eye, 255, 3); poly(Ln, out, 210, 2)
        poly(Lc, np.array([[-3.0, 0], [4.0, 0]]), 60, 1)
        self.eye_px = (cx + nc[0] * s, gy - nc[1] * s)
        ex_px = int(cx + nc[0] * s)
        if frozen:
            # the equality, shown: two gold rules from the camel's top and foot to the eye's top and foot, a ruler beside
            k = 1.0 if t < T_SLIDE + .5 else max(0.0, 1 - (t - T_SLIDE - .5) / .8)
            if k > 0:
                y0, y1 = .05, .05 + eye_h
                x0 = P[:, 0].min() + slide - .05
                for yy in (y0, P[:, 1].max(), y1):
                    poly(Ln, np.array([[x0, yy], [nc[0] + .55, yy]]), int(150 * k), 1)
                rx = nc[0] + .45
                poly(Ln, np.array([[rx, y0], [rx, y1]]), int(255 * k), 3)
                for j in range(11):
                    yy = y0 + (y1 - y0) * j / 10; poly(Ln, np.array([[rx, yy], [rx + (.08 if j % 5 == 0 else .04), yy]]), int(255 * k), 2)
            if slide > 0:                                    # what has passed the eye turns gold
                past = np.zeros_like(Lc); past[:, ex_px:] = Lc[:, ex_px:]; Lc[:, ex_px:] = 0
                Ln = np.maximum(Ln, past)
        self.cam = Lc
        return np.dstack([f32(Lc), f32(Ln)])

    def frame(self, t):
        if t < T_OFF:
            L = self.draw(t) * (1.0 + .5 * kick(t))
            if T_SLOW <= t < T_FINAL:                        # tape slow: the refresh follows the master's measured RMS
                ref = db_at(self.t0 + 1.0)
                fr = float(np.clip(1 - (ref - db_at(t)) / 18, .12, 1))
                k = int(t * FPS); rows = int(H * fr); ph = int((k * H * fr) % H)
                mask = np.zeros((H, 1, 1), np.float32); mask[(np.arange(rows) + ph) % H] = 1
                L = L * mask + (self.prev if self.prev is not None else 0) * .82 * (1 - mask)
            base = L if self.prev is None else np.maximum(L, self.prev * (.55 if t < T_FINAL else .15))   # P31 persistence trails
            self.prev = base
            img = base[..., :1] * GREEN + base[..., 1:] * GOLD
            # the loudest bars of the song: the archive flashes INSIDE the camel (every motif, cut on measured onsets)
            fade = 1.0 if t < T_SLOW else max(0.0, 1 - (t - T_SLOW) / .9)
            if fade > 0 and t >= self.t0:
                ons = [o for o, _ in _FON if self.t0 <= o <= t]
                j = len(ons); o0 = ons[-1] if ons else self.t0
                k_ = FLASH_POOL[j % len(FLASH_POOL)]
                fr = f32(cover(src_frame(k_, t - o0, 1.0, 0.0, need=1.2), 1.15 + .25 * min(1, (t - o0) / .6)))
                fl = phos(fr, ('gold', 'green', 'split')[j % 3], levels(fr[::4, ::4]))
                st_ = cv2.dilate(((self.cam > 100) * 255).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
                pts = cv2.findNonZero(st_)
                m = st_.copy()
                if pts is not None: cv2.fillConvexPoly(m, cv2.convexHull(pts), 255)   # the camel's silhouette, filled
                m = cv2.GaussianBlur(f32(m), (0, 0), 5)[..., None]
                img = img + fl * (.22 + .8 * m) * fade * (1 + .4 * kick(t))
            if T_FINAL <= t < T_FINAL + .5:                  # the equality lands: one flash
                img = img * (1 + 1.6 * math.exp(-(t - T_FINAL) / .12))
            # within the replay, re-frame on measured hits (no hold > 2.5 s): push to the eye, then back
            z = 1.0
            if snap(216.53) <= t < snap(218.56): z = 1.0 + .35 * ease((t - snap(216.53)) / .4)
            if z > 1.0:
                ex, ey = self.eye_px
                M = np.float32([[z, 0, ex - z * ex], [0, z, ey - z * ey]])
                img = cv2.warpAffine(img, M, (W, H))
            return img
        dt = t - T_OFF
        ex, ey = self.eye_px
        if self.ghost is None: self.ghost = self.prev.copy()
        if t >= T_BLACK: return np.zeros((H, W, 3), np.float32)
        sy = max(.004, math.exp(-dt / .07)); sx = max(.0025, math.exp(-max(dt - .18, 0) / .09)) if dt > .18 else 1.0
        M = np.float32([[sx, 0, ex - sx * ex], [0, sy, ey - sy * ey]])
        col = cv2.warpAffine(self.ghost, M, (W, H), flags=cv2.INTER_AREA)
        boost = 1 / max(math.sqrt(sx * sy), .02) ** .5
        line = np.clip(col * boost, 0, 1.4)
        # the dot stays alive at the needle's eye, pulsing on the tail onsets, then slips through the eye and is gone
        drift = ease((t - 226.0) / 2.4)
        dx, dy = ex + 26 * drift, ey + 4 * math.sin(dt * 2.1)
        r2 = (XX - dx) ** 2 + (YY - dy) ** 2
        pulse = 1 + 1.2 * kick(t, thr=.25, tau=.3) + .25 * math.sin(dt * 2 * math.pi / .62719) ** 2
        dot = (np.exp(-r2 / (2 * 4.5 ** 2)) + .22 * np.exp(-r2 / (2 * 22.0 ** 2))) * pulse * (dt > .25) * (1 - .55 * drift)
        # a faint afterimage of the needle's eye outline keeps the frame from reading as 'over'
        ring = self.ghost[..., 1] * .10 * max(0, 1 - dt / 3.6) * (dt > .6)
        img = line[..., :1] * GREEN + line[..., 1:] * GOLD + dot[..., None] * GREEN * 1.3 + ring[..., None] * GOLD
        return img

# ================================================================ THE CUT LIST (times snapped to measured onsets)
G_, Y_, S_ = 'green', 'gold', 'split'
def A_(k, md=G_, **kw): return ('arc', dict(src=k, md=md, **kw))
RAW = [
 # ---------------- ACT I  SIGNAL ----------------
 (0.00,  'vec', dict(f='boot')),
 (1.23,  'vec', dict(f='needle', view=0)),
 (2.44,  'vec', dict(f='needle', view=1)),
 (3.74,  'vec', dict(f='camel', view=0)),
 (4.96,  'vec', dict(f='camel', view=1)),
 (6.22,  'vec', dict(f='camel', view=2)),                 # the camel walks at the needle (no static hold)
 (7.14,  *A_('23d38b11', G_, z=(1.2, 1.45))),            # real caravan through the tube
 (7.78,  'eye', dict(src='8d9a9fc4', off=10.4, ea=46, cz=1.4, cp=(.1, .05), eb=.30, widen=0)),   # needle-eye composite 1 of 2
 (9.20,  'cast', dict(f='lenses')),
 (10.94, 'cast', dict(f='oracle_low', fl=1.1)),
 (12.12, *A_('1dccd3c3', S_, z=(1.05, 1.3), p=((.05, 0), (-.03, 0)))),   # the safe wheel spins ($157 billion)
 (12.85, *A_('72f206a1', Y_, z=(1.2, 1.6), rot=(-4, 4))),
 (13.60, *A_('f22b6dc8', Y_, z=(1.1, 1.35))),
 (14.97, *A_('8ffeee5d', S_, z=(1.1, 1.35))),
 (15.80, *A_('925ae363', Y_, z=(1.1, 1.3))),
 (16.57, *A_('72581186', Y_, z=(1.0, 1.15), off=3.0)),
 (17.90, *A_('d799093a', G_, z=(1.3, 1.6), off=3.5)),
 (19.52, *A_('2afc78a1', S_, z=(1.1, 1.3), p=((-.05, 0), (.05, 0)))),
 (21.21, *A_('933fd809', S_, z=(1.15, 1.3))),
 (22.20, *A_('933fd809', S_, z=(1.5, 1.7), off=2.5)),     # punch-in on the chorus line
 (23.09, *A_('b3794af0', S_, z=(1.2, 1.3), off=20.0)),
 (23.71, 'vec', dict(f='text', lines=['A SMALL', 'BIBLICAL', 'COMPLICATION'], scale=2.4)),
 (25.60, *A_('8d9a9fc4', Y_, z=(1.1, 1.3), off=11.0)),   # real camels, full frame (no composite)
 (26.50, 'vec', dict(f='needle', view=2)),                # the eye narrows as the camel tries it
 (27.46, *A_('7fc0a4be', Y_, z=(1.2, 1.5))),
 (28.40, *A_('81b94314', S_, z=(1.1, 1.3))),
 (29.37, 'cast', dict(f='desk_paper')),
 (30.58, 'cast', dict(f='desk_coke')),
 # ---------------- ACT II  THE SOLVER ----------------
 (31.54, *A_('8287cff3', G_, z=(1.3, 1.5))),
 (32.46, *A_('221ee09a', G_, z=(1.1, 1.3))),
 (34.33, *A_('f036a407', G_, z=(1.1, 1.35), p=((0, .05), (0, -.05)))),
 (35.60, *A_('165014b7', G_, z=(1.1, 1.35))),
 (36.83, *A_('e929bb69', G_, z=(1.3, 1.5))),
 (37.77, *A_('0519fdee', G_, z=(1.05, 1.25))),
 (38.50, *A_('d1a53bd9', G_, z=(1.1, 1.3), p=((.04, 0), (-.04, 0)))),
 (39.62, *A_('88b6baf2', G_, z=(1.1, 1.4))),
 (40.60, *A_('5470d346', G_, z=(1.2, 1.4))),
 (42.00, *A_('c40401a6', Y_, z=(1.1, 1.3))),
 (43.75, *A_('f221f77a', Y_, z=(1.15, 1.45))),
 (45.40, 'vec', dict(f='text', lines=['EASIER FOR A CAMEL'], scale=2.0)),
 (46.82, *A_('662b7668', Y_, z=(1.05, 1.25))),
 (47.90, 'vec', dict(f='needle', view=2)),
 (49.05, *A_('bedd3205', S_, z=(1.1, 1.3))),
 (49.96, *A_('8f1c5620', G_, z=(1.35, 1.6), p=((0, .1), (0, .14)))),
 (51.90, *A_('0fa14077', G_, z=(1.0, 1.2))),
 (52.80, *A_('2293f718', G_, z=(1.1, 1.3))),
 (53.90, *A_('0dcb05f1', G_, z=(1.1, 1.3))),
 (55.60, *A_('f6433334', G_, z=(1.2, 1.4))),
 (57.46, 'cast', dict(f='lenses_ticker')),
 (59.64, *A_('9af58e95', G_, z=(1.1, 1.3))),
 (61.50, *A_('ac2008e0', G_, z=(1.2, 1.3), speed=1.6)),
 (62.79, *A_('5a8ed43b', G_, z=(1.2, 1.4))),
 (63.80, *A_('f5f048cf', G_, z=(1.2, 1.45))),
 (64.96, *A_('c2a64396', G_, z=(1.05, 1.25))),
 (65.90, *A_('15241122', G_, z=(1.1, 1.3))),
 (66.90, *A_('c8187763', Y_, z=(1.1, 1.4), rot=(-6, 6))),
 (68.42, 'vec', dict(f='sheet')),
 (70.59, 'vec', dict(f='sheet', z=1.6, lyric=True)),
 (72.79, 'cast', dict(f='hand_can')),
 (74.04, 'cast', dict(f='desk_turn')),
 # ---------------- ACT III  THE RULER ----------------
 (75.28, 'vec', dict(f='text', lines=['EVERYBODY RELAX', 'THIS SOME CAPITAL'], scale=2.0)),
 (76.54, 'dip', dict(l='b7c2d9ea', r='211e6206')),
 (77.86, 'vec', dict(f='ruler', view=0, ns=True)),
 (80.29, 'vec', dict(f='ruler', view=1)),
 (82.31, *A_('98fd564a', Y_, z=(1.05, 1.3), off=3.0)),
 (83.30, *A_('3be7470b', Y_, z=(1.1, 1.3))),
 (84.33, 'dip', dict(l='c20c3729', r='a43e2358')),
 (85.30, 'dip', dict(l='9259a269', r='ac88f584')),
 (86.22, 'dip', dict(l='6f4290de', r='2f6a257f')),
 (87.46, 'dip', dict(l='7a4f7c1d', r='16746242', loff=4.0)),
 (88.40, 'dip', dict(l='be4773ce', r='c3be0375')),
 (89.37, *A_('7c8cecb3', G_, z=(1.1, 1.3))),
 (90.40, *A_('ea60da45', G_, z=(1.1, 1.3))),
 (91.50, *A_('f2894ed0', G_, z=(1.1, 1.35))),
 (93.20, *A_('aab1cec3', G_, z=(1.2, 1.5))),
 (94.00, *A_('3b9d2889', G_, z=(1.1, 1.3))),
 (94.96, *A_('96beebf8', S_, z=(1.15, 1.35))),
 (96.21, 'cast', dict(f='breakfast')),
 (98.57, *A_('b58f0372', S_, z=(1.05, 1.25))),
 (100.04, 'dip', dict(l='e9eae2e7', r='97e9dfbc')),
 (101.00, 'dip', dict(l='577575d3', r='0451f1e7')),
 (102.13, 'cast', dict(f='shadow_wall', g0=0, g1=.5, gl=1.2, push=.18, py=-.04)),
 (103.60, *A_('da47f103', G_, z=(1.1, 1.3))),
 (104.95, *A_('72581186', Y_, z=(1.05, 1.2), off=5.0)),
 (106.21, *A_('7507294e', Y_, z=(1.05, 1.2))),
 (107.15, *A_('e6f21a58', Y_, z=(1.1, 1.25))),
 (107.80, *A_('1e13e74d', Y_, z=(1.1, 1.3))),
 (108.56, *A_('1907812f', Y_, z=(1.1, 1.3))),
 (109.20, *A_('28d28196', Y_, z=(1.1, 1.3))),
 (110.29, *A_('99084d6e', Y_, z=(1.15, 1.3))),
 (111.20, *A_('919c8ebd', Y_, z=(1.0, 1.15))),
 (112.33, *A_('408b1444', G_, z=(1.1, 1.35))),
 (113.70, *A_('4fe175d4', S_, z=(1.1, 1.3))),
 # ---------------- ACT IV  THE POT (midpoint) ----------------
 (115.29, 'cast', dict(f='oracle_flare')),
 (117.46, 'cast', dict(f='shadow_wall', g0=.4, g1=1.0, gl=1.1, push=.22, py=-.05)),
 (119.83, 'wall', dict(n=2, srcs=['d2ed8576', '693dc5be', '88b6baf2', '0dcb05f1', 'f6433334', '5a8ed43b'], modes=[G_])),
 (121.00, 'wall', dict(n=2, srcs=['c2a64396', 'd1a53bd9', '2293f718', 'f5f048cf', '97e9dfbc', '0fa14077'], modes=[G_])),
 (122.32, 'wall', dict(n=3, srcs=['f221f77a', '6f4290de', '72f206a1', 'b7c2d9ea', '43c87583', 'db558592', '4ac66a9f', '220f3bfb', '47af3fa7', 'c7589243', '39d6b8c4', 'cde15650'], modes=[Y_])),
 (123.60, 'wall', dict(n=3, srcs=['72581186', '7a4f7c1d', '325aa49a', '99084d6e', '8ffeee5d', 'e9b6df36', '8b94b9e1', '799360eb', 'd0efafc1'], modes=[Y_, G_])),
 (124.96, *A_('36819db7', S_, z=(1.1, 1.35))),
 (126.21, *A_('0407058f', G_, z=(1.15, 1.35))),
 (127.33, 'cast', dict(f='burner')),
 (128.71, 'wall', dict(n=2, srcs=['36819db7', '704b05e2', '7d284657', '0407058f', '6e3fa731'], modes=[G_, S_])),
 (129.67, 'cast', dict(f='frog', h0=.30, h1=.48)),
 (130.76, *A_('3f52e211', G_, z=(1.2, 1.5))),
 (131.80, *A_('7d284657', G_, z=(1.2, 1.4))),
 (132.70, *A_('2b7dc36c', S_, z=(1.1, 1.3))),            # kettle boiling over (sharp; replaces the fog)
 (133.57, 'cast', dict(f='stroke_lid')),
 (135.59, *A_('704b05e2', S_, z=(1.2, 1.45))),
 (136.50, *A_('704b05e2', S_, z=(1.6, 1.8), off=3.0)),     # punch-in on the burner
 (137.32, *A_('32d6cbbc', S_, z=(1.1, 1.3))),
 (138.50, *A_('2afc78a1', S_, z=(1.2, 1.4), off=6.0)),
 (139.60, *A_('8fa2b113', S_, z=(1.1, 1.3))),
 (141.07, *A_('2343b254', Y_, z=(1.0, 1.2))),
 (141.80, *A_('eb89b8cc', Y_, z=(1.15, 1.4))),            # his cuffed hands toy with the money
 (142.79, 'cast', dict(f='frog', h0=.62, h1=.78, b0=(200, 160, 800, 700), b1=(280, 200, 720, 560))),
 (143.90, *A_('1454135c', S_, z=(1.2, 1.45))),            # the frog in a man's hand
 (144.82, 'cast', dict(f='widow')),
 (146.00, 'cast', dict(f='widow_close', du=1.18)),
 (147.33, 'vec', dict(f='rosette', n=1)),
 (148.57, *A_('65cc3803', Y_, z=(1.2, 1.45))),
 (149.30, *A_('715d2a98', Y_, z=(1.1, 1.3), off=.9)),
 (149.96, 'cast', dict(f='palm')),
 (151.30, *A_('7a6ff37f', Y_, z=(1.1, 1.3))),
 (152.32, 'wall', dict(n=4, srcs=['ed6c2a94', '8d13b8fc', '4ac66a9f', 'daafc48c', '623e9711', 'c20c3729', 'f22b6dc8', '6a6f1d6a', '78d2eed8', 'eafdeced', 'd480d9ba', 'e5836bb8'], modes=[Y_, Y_, G_])),
 (154.33, 'vec', dict(f='rosette', n=9, lyric='WATCH ME SOW')),
 (156.40, *A_('5d3164d0', Y_, z=(1.1, 1.35))),
 (157.78, 'vec', dict(f='rosette', n=24)),
 (159.21, *A_('a725e070', Y_, z=(1.1, 1.3), off=2.0)),
 # ---------------- ACT V  THE EYE ----------------
 (160.06, *A_('c511aae4', G_, z=(1.05, 1.2))),
 (161.00, *A_('7eab61be', G_, z=(1.1, 1.3))),
 (162.13, 'vec', dict(f='grow')),
 (163.40, *A_('7daac9f1', G_, z=(1.1, 1.4))),
 (164.46, 'cast', dict(f='tiny_far', gone=[.25, .55, .85, 1.15, 1.4, 1.65])),
 (166.60, *A_('64da8189', S_, z=(1.0, 1.2))),
 (167.78, *A_('4c951b23', S_, z=(1.0, 1.2))),
 (169.00, *A_('988e2d32', G_, z=(1.1, 1.3), rot=(0, 10))),
 (170.14, *A_('86990282', Y_, z=(1.1, 1.35), rot=(4, -4))),
 (171.20, *A_('ec168197', Y_, z=(1.1, 1.3))),
 (172.44, 'vec', dict(f='meter')),
 (173.35, *A_('e60ea75b', Y_, z=(1.1, 1.4), rot=(0, 8), off=.6)),
 (174.10, *A_('33e35faa', Y_, z=(1.1, 1.3), off=3.1)),
 (174.94, 'wall', dict(n=3, srcs=['e9b6df36', '8ffeee5d', '925ae363', '32d6cbbc', '8654fdf2', '8b94b9e1', '2afc78a1', '8fa2b113', 'e60ea75b'], modes=[Y_, S_])),
 (176.30, *A_('84eeef5e', G_, z=(1.1, 1.3))),            # counting room
 (177.10, *A_('7f6bb622', G_, z=(1.15, 1.4))),            # ONE insurance card, 0.8 s
 (177.90, *A_('b291dfb5', G_, z=(1.1, 1.3))),            # counting: the teller's hands sweep cash
 (179.06, *A_('e8288b13', G_, z=(1.1, 1.3))),
 (179.94, *A_('b3f98e03', Y_, z=(1.1, 1.3), off=5.5)),            # mint press in furnace light (replaces the repeated ceiling)
 (180.90, *A_('e2feb513', S_, z=(1.05, 1.25))),          # the chauffeured car on the estate drive (HD)
 (182.31, *A_('1f497bb4', G_, z=(1.05, 1.35))),
 (183.60, *A_('838a8429', G_, z=(1.05, 1.2))),
 (184.95, *A_('b60d2e57', S_, z=(1.1, 1.2))),        # Dairy Queen
 (185.57, *A_('683d17db', S_, z=(1.0, 1.1))),        # chocolates (See's)
 (186.20, *A_('dd6054fd', S_, z=(1.1, 1.2))),        # Coca-Cola
 (186.85, *A_('53451974', S_, z=(1.1, 1.2))),        # Heinz
 (187.45, *A_('edfe5b00', S_, z=(1.1, 1.2))),        # batteries (Duracell category)
 (188.42, *A_('f942c683', S_, z=(1.1, 1.2))),        # streamliner (BNSF category)
 (189.37, *A_('95189fec', S_, z=(1.1, 1.2))),        # mobile homes (Clayton category)
 (190.08, 'eye', dict(src='8d9a9fc4', off=11.0, ea=80, cz=2.0, cp=(.06, .03), speed=.65, widen=-1.8)),   # composite 2 of 2: the eye NARROWS
 (191.53, 'eye', dict(src='662b7668', off=4.0, ea=110, cz=2.6, cp=(-.05, -.04), speed=.7, eb=.40, widen=-2.2)),
 (193.07, *A_('b1c278e3', G_, z=(1.1, 1.35))),
 (194.63, 'cast', dict(f='lenses_ticker')),
 (196.20, *A_('c33d39ad', S_, z=(1.15, 1.4))),            # a coin passes hand to hand
 (197.20, *A_('812ea34b', S_, z=(1.2, 1.5))),            # ... and the frog sits in the open palm
 (198.55, *A_('47af3fa7', Y_, z=(1.1, 1.3))),
 (199.95, *A_('c7589243', Y_, z=(1.15, 1.35))),
 (201.20, *A_('4d9c1fbd', S_, z=(1.1, 1.3))),
 (201.90, *A_('a71b33dd', S_, z=(1.1, 1.3))),
 (202.45, 'cast', dict(f='house_night')),
 (203.70, *A_('b7c2d9ea', Y_, z=(1.15, 1.35))),
 (204.81, 'cast', dict(f='frog', h0=.88, h1=1.0, b0=(200, 160, 800, 700), b1=(300, 220, 700, 520))),
 (205.60, 'super', dict(a='b6ba55d2', b='6e3fa731', az=(1.1, 1.45), ap=(.06, -.06), k0=.1, k1=.65, md=G_)),   # the real frog's eye, boiling
 (206.54, *A_('35524093', S_, z=(1.1, 1.3))),
 (207.78, 'cast', dict(f='sink')),
 (209.19, *A_('1f856017', G_, z=(1.0, 1.2))),
 (210.00, *A_('70ca4d78', S_, z=(1.1, 1.3))),
 (210.76, *A_('adfad259', G_, z=(1.1, 1.3))),
 (211.90, *A_('aebd6237', G_, z=(1.2, 1.5), rot=(0, 25))),
 (213.25, 'wall', dict(n=4, srcs=['d2ed8576', '72f206a1', '7346d01a', '8d9a9fc4', '5a8ed43b', 'db558592', 'aebd6237', '1f05d828', 'ffa9938b', 'f221f77a', 'c2a64396', '3f52e211'], modes=[G_, Y_])),
 # ---------------- ACT VI  ONE PIXEL ----------------
 (214.81, 'crt', dict(srcs=FLASH_POOL)),
]
ACTS = [('I SIGNAL', 0.0), ('II THE SOLVER', 31.54), ('III THE RULER', 75.28), ('IV THE POT', 115.29),
        ('V THE EYE', 160.06), ('VI ONE PIXEL', 214.81)]

def build_shots():
    S = []
    for t, kind, d in RAW:
        S.append(dict(t0=t if d.get('ns') else snap(t), kind=kind, d=d, design=t))
    for i, s in enumerate(S):
        s['t1'] = S[i + 1]['t0'] if i + 1 < len(S) else DUR
        s['i'] = i
    return S
SHOTS = build_shots()
_ST = np.array([s['t0'] for s in SHOTS])
def shot_at(t): return SHOTS[int(np.searchsorted(_ST, t, 'right')) - 1]

# ================================================================ frame
_LV = {}
_CRT = {}
def render_frame(t):
    sh = shot_at(t); u = t - sh['t0']; dur = sh['t1'] - sh['t0']; a = u / max(dur, 1e-3)
    k, d = sh['kind'], sh['d']
    if k == 'arc':
        fr = src_frame(d['src'], u, d.get('speed', 1.0), d.get('off', 0.0), need=dur)
        z0, z1 = d.get('z', (1.1, 1.3)); (p0, p1) = d.get('p', ((0, 0), (0, 0))); r0, r1 = d.get('rot', (0, 0))
        e = ease(a) * .6 + a * .4
        img = f32(cover(fr, z0 + (z1 - z0) * e, p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * e, r0 + (r1 - r0) * e))
        if sh['i'] not in _LV: _LV[sh['i']] = levels(img[::4, ::4])
        img = phos(img, d['md'], _LV[sh['i']])
    elif k == 'vec':
        img = VEC[d['f']](t, u, a, dict(d, dur=dur) if d['f'] != 'boot' else dur)
    elif k == 'cast':
        c = f32(cast_img(d['f'], t, u, a, d))
        c = cv2.resize(c, (W, H), interpolation=cv2.INTER_CUBIC)
        if d.get('push'):                                  # a slow push-in (no static hold)
            c = f32(cover((np.clip(c, 0, 1) * 255).astype(np.uint8), 1.0 + d['push'] * ease(a), d.get('px', 0.0) * a, d.get('py', 0.0) * a))
        if d['f'] in ('lenses', 'lenses_ticker'):
            c = np.clip(c, 0, 1) ** 1.7 * np.clip(.45 + .75 * YY / H, 0, 1)[..., None]     # underlight: the brow sinks, the lenses stay lit
        if sh['i'] not in _LV: _LV[sh['i']] = levels(c[::4, ::4])
        img = phos(c, 'split', _LV[sh['i']], warm_k=2.6)
    elif k == 'eye':
        img = eye_scene(t, u, a, d)
    elif k == 'wall':
        img = wall_scene(t, u, a, d, sh)
    elif k == 'dip':
        img = dip_scene(t, u, a, d, sh)
    elif k == 'super':
        img = super_scene(t, u, a, d, sh)
    elif k == 'crt':
        c = _CRT.get(sh['i'])
        if c is None or c.last > t:
            c = CRT(sh['t0']); c.last = sh['t0'] - 1
            tt = sh['t0']
            while tt < t - 1e-6: c.frame(tt); tt += 1 / FPS
            _CRT[sh['i']] = c
        c.last = t
        img = c.frame(t)
        if t >= T_BLACK: return np.zeros((H, W, 3), np.uint8)
    # the beam spot across cuts: a 1-frame flash on the strongest measured hits
    if u < 1 / FPS and kick(t) > .62 and k != 'crt': img = img * 1.25 + GREEN * .05
    out = post(img, t)
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

# ================================================================ render (4 chunks in parallel, stitched, master muxed)
def _chunk(args):
    ci, f0, f1 = args
    p = f'{OUT}/chunk{ci}.mp4'
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23',
                           '-pix_fmt', 'yuv420p', p], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        pr.stdin.write(render_frame(f / FPS).tobytes())
        if (f - f0) % 240 == 0: print(f'chunk {ci}: {f}/{f1}', flush=True)
    pr.stdin.close(); pr.wait()
    return p

def render(nproc=4):
    for k in sorted(used_sources()): local(k)
    # chunk boundaries on shot starts, ~equal frames; the CRT act is never split
    crt0 = int(round([s for s in SHOTS if s['kind'] == 'crt'][0]['t0'] * FPS))
    starts = [int(round(s['t0'] * FPS)) for s in SHOTS]
    b = [0]
    for c in range(1, nproc):
        target = NF * c / nproc
        b.append(min(starts, key=lambda x: abs(x - target)))
    b = sorted(set(b + [crt0])) + [NF]
    jobs = [(i, b[i], b[i + 1]) for i in range(len(b) - 1)]
    from multiprocessing import Pool
    with Pool(min(nproc, len(jobs))) as pool: parts = pool.map(_chunk, jobs, chunksize=1)
    lst = f'{OUT}/chunks.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', MASTER,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{DUR:.3f}',
                    '-movflags', '+faststart', f'{OUT}/final.mp4'], check=True)
    for p in parts: os.remove(p)
    print('ok', f'{OUT}/final.mp4', os.path.getsize(f'{OUT}/final.mp4') // 2 ** 20, 'MB')

def used_sources():
    u = set()
    for s in SHOTS:
        d = s['d']
        for key in ('src', 'l', 'r', 'bg', 'a', 'b'):
            if key in d and isinstance(d[key], str): u.add(d[key])
        for k in d.get('srcs', []): u.add(k)
    return u

# ================================================================ strip, ledger, cut list
def strip():
    from PIL import Image
    tmp = f'{OUT}/strip'; os.makedirs(tmp, exist_ok=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{OUT}/final.mp4', '-vf', 'fps=1,scale=192:108',
                    f'{tmp}/%04d.jpg'], check=True)
    fs = sorted(os.listdir(tmp)); half = (len(fs) + 1) // 2
    for n, part in enumerate((fs[:half], fs[half:])):
        cols = 10; rows = (len(part) + cols - 1) // cols
        im = Image.new('RGB', (cols * 194, rows * 110), (0, 0, 0))
        for i, f in enumerate(part):
            im.paste(Image.open(f'{tmp}/{f}'), ((i % cols) * 194, (i // cols) * 110))
        im.save(f'{FIN}/final-strip{"" if n == 0 else "-2"}.jpg', quality=82)
    shutil.rmtree(tmp)

def ledger():
    uses = {}
    for s in SHOTS:
        d = s['d']; ks = [d[k] for k in ('src', 'l', 'r', 'bg', 'a', 'b') if k in d and isinstance(d[k], str)] + list(d.get('srcs', []))
        for k in ks:
            uses.setdefault(k, []).append(dict(film_in=s['t0'], film_out=s['t1'], kind=s['kind'],
                                               window_offset_s=d.get('off', d.get('loff', 0.0)) if k == d.get('src', d.get('l')) else 0.0))
    L = []
    for k, us in sorted(uses.items()):
        si = src_info(k); c = LIB.get(k, {})
        cap = cv2.VideoCapture(local(k)); res = f'{int(cap.get(3))}x{int(cap.get(4))}'; cap.release()
        L.append(dict(id=si['id'], url=si['url'], source_page=si['page'], title=si['title'], year=si['year'],
                      **{'in': round(si['src_in'], 2), 'out': round(si['src_out'], 2)}, resolution=res,
                      origin='library/library.json' if si['lib'] else f"movingimagearchive.com /api/search '{si.get('query')}'",
                      tags=c.get('tags'), caricature_checked=c.get('caricature_checked') or c.get('content_check') or 'checked by eye in final-strip and act-turn frames (this film)',
                      rights=c.get('rights', 'unverified - clear per use'), used=us))
    json.dump(dict(film='08-camel-through-the-needle', note='every archival clip used in final/out/final.mp4; in/out are seconds in the parent film (source_page); used[].film_in/out are seconds in this film', clips=L),
              open(f'{FIN}/source-ledger.json', 'w'), indent=1)
    print(len(L), 'clips in ledger')

def cutlist():
    for s in SHOTS:
        d = s['d']; what = d.get('src') or d.get('f') or (d.get('l', '') + '|' + d.get('r', '')) or ','.join(d.get('srcs', [])[:3])
        print(f"{s['t0']:7.2f} {s['t1'] - s['t0']:5.2f}  {s['kind']:4s}  {what}")

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'render'
    if what == 'fetch':
        for k in sorted(used_sources()): print(k, local(k))
    elif what == 'preview':
        os.makedirs(f'{OUT}/preview', exist_ok=True)
        for s in sys.argv[2:]:
            t = float(s); img = render_frame(t)
            cv2.imwrite(f'{OUT}/preview/{t:07.2f}.jpg', cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    elif what == 'render': render()
    elif what == 'strip': strip()
    elif what == 'ledger': ledger()
    elif what == 'cuts': cutlist()
