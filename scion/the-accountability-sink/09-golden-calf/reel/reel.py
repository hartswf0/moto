"""09 . The Gospel of the Golden Calf -- REEL (master 197.000 -> 256.302 s, the end of the track).

Arc (Exodus 32 run forwards then backwards): fire -> the idol comes out of the fire -> the quiet section, where
the idol stands lit by nothing but its own cooling heat and the press flashes of the notes -> the music returns,
the idol blazes, refracting the foundry/money footage -> the song takes the idol back shard by shard -> fire.

Lineages fused (from ../mutations/MUTATIONS.md):
  MESA:M2 convex-shard CG (the calf, per-shard convex normals + Blinn specular)
  x IOW:S083 Glass harmonica (resonator bank on the master decides which shards ring / leave)
  x IOW:S081 Marey plate (flash-only exposures on measured onsets in the quiet section)
  x OUL:le-chant-du-styrene (each shard is a thin lens holding an inverted image of the archive frame)
  + MESA:M4 Moebius/Otomo light trails (archive highlights smeared into speed lines)
Everything timed from the master with librosa (onsets, RMS, resonators). Archive = candidate, rights unchecked.

usage:  OMP_NUM_THREADS=1 python3 reel.py [--test T0 T1] [--still t ...]
"""
import os, sys, json, subprocess, hashlib, math
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'sweep'))
sys.path.insert(0, HERE)
import harness
import calfshape
import calf as calfmod

W, H, FPS = 1280, 720, 24
T0, T1 = 197.0, 256.302
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)

# ----------------------------------------------------------------------------------- measured audio
import librosa
from scipy.signal import iirpeak, lfilter
from scipy.ndimage import uniform_filter1d, gaussian_filter

y, sr = librosa.load(f'{ROOT}/.masters/09.ogg', sr=22050, mono=True)
HOP = 512
oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP)
on_fr = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, hop_length=HOP)
ON_T = librosa.frames_to_time(on_fr, sr=sr, hop_length=HOP)
ON_S = oenv[on_fr] / oenv.max()
rms = librosa.feature.rms(y=y, hop_length=HOP)[0]
RMS_T = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=HOP)
RMS = rms / rms.max()
SEC = [s['t0'] for s in harness.GRID['09']['sections']]   # 201.665 drop, 218.871 return
DROP, RETURN = 201.665, 218.871


def snap(t, lo=0.40, win=0.35):
    """nearest measured onset with strength >= lo within +-win of a target time"""
    m = (np.abs(ON_T - t) <= win) & (ON_S >= lo)
    if not m.any():
        return round(float(t), 3)
    k = np.where(m)[0][np.argmax(ON_S[m] - 0.3 * np.abs(ON_T[m] - t))]
    return round(float(ON_T[k]), 3)


def rms_at(t):
    return float(np.interp(t, RMS_T, RMS))


def onset_env(t, tau=0.22, lo=0.25):
    """decaying accent envelope: sum of measured onsets before t"""
    m = (ON_T <= t) & (ON_T > t - 6 * tau) & (ON_S >= lo)
    return float(np.sum(ON_S[m] * np.exp(-(t - ON_T[m]) / tau)))


# ----------------------------------------------------------------------------------- the calf + resonator bank
SH = calfshape.build_shards()
NS = len(SH)
CEN = np.array([660.0, 420.0])
areas = np.array([s.area for s in SH], float)
rank = np.argsort(np.argsort(-areas))
FREQ = 98.0 * (1568.0 / 98.0) ** (rank / (NS - 1))       # bigger shard = lower bowl (MUTATIONS A genome)
_a, _b = int(190 * sr), int(T1 * sr) + 1
_seg = y[_a:_b]
_hop = sr / FPS
_nf = int(len(_seg) / _hop)
_idx = (np.arange(_nf) * _hop).astype(int)


def _env(sig):
    c = np.concatenate([[0], np.cumsum(sig.astype(np.float64) ** 2)])
    b = np.minimum(_idx + int(_hop), len(sig))
    return np.sqrt((c[b] - c[_idx]) / np.maximum(b - _idx, 1))


E = np.zeros((NS, _nf), np.float32)
for i, f in enumerate(FREQ):
    bb, aa = iirpeak(f, 30.0, fs=sr)
    E[i] = _env(lfilter(bb, aa, _seg))
E /= np.percentile(E, 99)
# tilt-compensate (low bowls do not win by being low)
_m = E.mean(1)
_fit = np.polyfit(np.log(FREQ), np.log(_m + 1e-9), 1)
E /= np.exp(np.polyval(_fit, np.log(FREQ)))[:, None] / np.exp(np.polyval(_fit, np.log(FREQ))).mean()
E = np.clip(E / np.percentile(E, 99), 0, 2)


def ring(t):
    k = int(np.clip((t - 190) * FPS, 0, _nf - 1))
    return E[:, k]


# arrival order (act A): shards whose bowls absorb most energy 190->199.5 arrive first
_k0, _k1 = 0, int((199.5 - 190) * FPS)
ARR_RANK = np.argsort(np.argsort(-E[:, _k0:_k1].sum(1)))
ARRIVE = 197.25 + 3.0 * ARR_RANK / (NS - 1)            # 197.25 .. 200.25
ARRIVE = np.array([snap(a, lo=0.25, win=0.2) for a in ARRIVE])

# departure order (act D): at every measured onset >= 0.40 in [234.0, 246.5] the bowls ringing hardest leave
DEP_ON = [(t, s) for t, s in zip(ON_T, ON_S) if 234.0 <= t <= 246.5 and s >= 0.40]
LEAVE = np.full(NS, 1e9)
_left = set()
per = int(math.ceil(NS / max(1, len(DEP_ON))))
for t, s in DEP_ON:
    e = ring(t).copy()
    e[list(_left)] = -1
    for j in np.argsort(-e)[:per]:
        if e[j] >= 0 and len(_left) < NS:
            LEAVE[j] = t; _left.add(int(j))

RNG = np.random.default_rng(9)
for s in SH:
    s.home = s.c.copy()
    d = s.c - CEN
    s.out = d / (np.linalg.norm(d) + 1e-6)
    side = -1 if s.rnd[0] < 0.5 else 1
    s.start = np.array([W / 2 + side * (900 + 500 * s.rnd[1]), s.c[1] + (s.rnd[2] - 0.5) * 260])
    s.nz = s.n[..., 2]
    s.diff_cache = {}

# lens: each shard holds an inverted image of the whole archive frame (160x90 sample grid), with a prism offset
LW, LH = 160, 90
for s in SH:
    r = np.sqrt(s.area / np.pi)
    k = -0.55 * (LW / 2) / r
    sx = LW / 2 + s.lx * k + s.n[..., 0] * 14
    sy = LH / 2 + s.ly * k + s.n[..., 1] * 14
    s.lsx = np.clip(sx, 0, LW - 1).astype(np.int32)
    s.lsy = np.clip(sy, 0, LH - 1).astype(np.int32)

# ----------------------------------------------------------------------------------- archive (candidate, rights unchecked)
FW, FH = 640, 360
CLIPDIR = os.path.join(OUT, 'clips')
os.makedirs(CLIPDIR, exist_ok=True)


def clip_pillar(url, max_s=None):
    """same as harness.clip but first crops a 4:3 picture out of a 16:9 pillarboxed 1080p file"""
    key = hashlib.md5(f'{url}{max_s}{FW}'.encode()).hexdigest()[:12]
    npy = f'{CLIPDIR}/{key}.npy'
    if not os.path.exists(npy):
        cmd = ['ffmpeg', '-loglevel', 'error', '-i', url]
        if max_s: cmd += ['-t', str(max_s)]
        cmd += ['-vf', f'crop=1440:1080:240:0,fps={FPS},scale={FW}:{FH}:force_original_aspect_ratio=increase,crop={FW}:{FH}',
                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        raw = subprocess.run(cmd, capture_output=True, timeout=600).stdout
        a = np.frombuffer(raw, np.uint8)
        n = len(a) // (FW * FH * 3)
        np.save(npy, a[:n * FW * FH * 3].reshape(n, FH, FW, 3))
    return np.load(npy)


def _hit(q, i):
    return harness.plates('09', q)[i]


SRC = {   # key: (loader, colour?, start offset s)
    'lava_fountain': (lambda: np.stack(harness.clip('09', 5, 'molten gold pouring', w=FW, h=FH)), True, 0.0),
    'lava_flow': (lambda: np.stack(harness.clip('09', 6, 'molten gold pouring', w=FW, h=FH)), True, 0.0),
    'money_melt': (lambda: np.stack(harness.clip('09', 7, 'molten gold pouring', w=FW, h=FH)), True, 5.0),
    'sparks_pour': (lambda: clip_pillar(_hit('sparks foundry night', 0)['videoUrl']), False, 0.0),
    'ladle_pour': (lambda: np.stack(harness.clip('09', 2, 'molten steel pour ladle', w=FW, h=FH, max_s=19)), False, 10.6),
    'horse_statue': (lambda: clip_pillar(_hit('equestrian statue being made sculptor', 1)['videoUrl'], max_s=30), False, 3.0),
    'banknotes': (lambda: np.stack(harness.clip('09', 7, 'counting money banknotes machine', w=FW, h=FH)), False, 0.0),
}
FOOT = {}



def load_all():
    for k, (fn, col, off) in SRC.items():
        FOOT[k] = fn()
        print('clip', k, FOOT[k].shape, file=sys.stderr)


def ramp(l):
    """luminance -> gilt: black, umber, gold, white-gold"""
    xs = np.array([0.0, 0.25, 0.55, 0.8, 1.0])
    cs = np.array([[0.0, 0.0, 0.0], [0.20, 0.09, 0.02], [0.62, 0.38, 0.10], [1.0, 0.78, 0.36], [1.0, 0.97, 0.86]])
    return np.stack([np.interp(l, xs, cs[:, c]) for c in range(3)], -1)


def foot_frame(key, t_in_shot, speed=1.0):
    """graded archive frame (float, FHxFWx3) at shot-relative time; ping-pong instead of a visible loop"""
    arr = FOOT[key]
    col, off = SRC[key][1], SRC[key][2]
    n = len(arr)
    f = int((off + t_in_shot * speed) * FPS)
    period = 2 * (n - 1)
    f = f % period
    if f >= n: f = period - f
    fr = arr[f].astype(np.float32) / 255.0
    l = fr @ np.array([0.3, 0.59, 0.11], np.float32)
    l = np.clip((l - 0.04) / 0.9, 0, 1) ** 1.1
    g = ramp(l)
    if col:
        warm = fr * np.array([1.08, 0.92, 0.62], np.float32)
        g = 0.55 * g + 0.45 * warm
    return g.astype(np.float32)


def small(img, w=LW, h=LH):
    return np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR),
                      np.float32) / 255.0


def up(img, box=None, w=W, h=H):
    """float image -> uint8 PIL resized to w x h, optionally from a crop box (camera)"""
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if box is not None:
        return im.resize((w, h), Image.BICUBIC, box=box)
    return im.resize((w, h), Image.BICUBIC)


# ----------------------------------------------------------------------------------- shot list (cuts on measured onsets)
def build_shots():
    c = {}
    c['A1'] = snap(198.53)
    c['A2'] = snap(199.62)
    c['C1'] = snap(220.36)
    c['C2'] = snap(221.45)
    c['C3'] = snap(223.63)
    c['C4'] = snap(224.72)
    c['C5'] = snap(226.35)
    c['C6'] = snap(227.72)
    c['C7'] = snap(229.09)
    c['C8'] = snap(232.08)
    c['C9'] = snap(233.17)
    c['D1'] = snap(240.54)
    c['D2'] = snap(247.08)
    IGN = snap(218.43, lo=0.8)   # strongest onset of the return (0.87)
    S = [
        # (t0, t1, kind, footage, cam: (scale0, scale1, cx0, cy0, cx1, cy1))
        (T0, c['A1'], 'full', 'lava_fountain', (1.00, 1.12, 640, 360, 640, 330)),
        (c['A1'], c['A2'], 'full', 'ladle_pour', (1.08, 1.0, 600, 360, 680, 360)),
        (c['A2'], DROP, 'calf_forge', 'lava_flow', (1.0, 1.08, 660, 400, 660, 410)),
        (DROP, IGN, 'calf_cool', None, (1.05, 1.6, 660, 410, 880, 320)),
        (IGN, c['C1'], 'calf_blaze', 'lava_flow', (1.45, 1.10, 700, 430, 660, 400)),
        (c['C1'], c['C2'], 'full', 'horse_statue', (1.0, 1.10, 640, 360, 600, 380)),
        (c['C2'], c['C3'], 'calf_blaze', 'sparks_pour', (1.7, 1.55, 860, 300, 930, 300)),
        (c['C3'], c['C4'], 'full', 'sparks_pour', (1.12, 1.0, 640, 360, 640, 360)),
        (c['C4'], c['C5'], 'calf_blaze', 'money_melt', (1.35, 1.35, 520, 420, 780, 400)),
        (c['C5'], c['C6'], 'full', 'ladle_pour', (1.15, 1.0, 640, 360, 600, 380)),
        (c['C6'], c['C7'], 'full', 'money_melt', (1.0, 1.1, 640, 360, 680, 340)),
        (c['C7'], c['C8'], 'calf_blaze', 'banknotes', (1.0, 1.15, 640, 380, 680, 400)),
        (c['C8'], c['C9'], 'full', 'horse_statue', (1.15, 1.25, 640, 330, 640, 300)),
        (c['C9'], c['D1'], 'calf_blaze', 'lava_flow', (1.25, 1.0, 720, 400, 640, 380)),
        (c['D1'], c['D2'], 'calf_blaze', 'lava_flow', (1.3, 1.0, 760, 380, 640, 360)),
        (c['D2'], T1 + 0.1, 'full_end', 'lava_fountain', (1.0, 1.25, 640, 360, 640, 400)),
    ]
    return S, c, IGN


SHOTS, CUTS, IGN = build_shots()


def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def cam_box(t, sh):
    t0, t1, _, _, (s0, s1, x0, y0, x1, y1) = sh
    u = ease((t - t0) / max(1e-3, t1 - t0)) if sh[2] != 'calf_cool' else (t - t0) / (t1 - t0)
    sc = s0 + (s1 - s0) * u
    cx = x0 + (x1 - x0) * u + 4 * math.sin(t * 1.3) + 3 * math.sin(t * 2.9 + 1)
    cy = y0 + (y1 - y0) * u + 3 * math.sin(t * 1.7 + 2) + 2 * math.sin(t * 3.7)
    # accent: a measured onset kicks the camera by a few pixels
    k = onset_env(t, tau=0.12, lo=0.45)
    cy += 5 * k
    bw, bh = W / sc, H / sc
    cx = min(max(cx, bw / 2), W - bw / 2); cy = min(max(cy, bh / 2), H - bh / 2)
    return (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)


# ----------------------------------------------------------------------------------- layers
def speed_lines(t, gain):
    """Otomo/Moebius speed lines: a deterministic field of thin horizontal light streaks flowing right->left"""
    img = np.zeros((H, W), np.float32)
    if gain <= 0.01: return img
    r = np.random.default_rng(3)
    n = 90
    ys = r.uniform(40, H - 40, n); sp = r.uniform(900, 3200, n); ln = r.uniform(120, 700, n)
    ph = r.uniform(0, 5000, n); br = r.uniform(0.25, 1.0, n); th = r.integers(1, 3, n)
    for i in range(n):
        x = W + 800 - ((ph[i] + sp[i] * t) % (W + 1600))
        a, b = int(max(0, x)), int(min(W, x + ln[i]))
        if b <= a: continue
        ramp_ = np.linspace(1.0, 0.0, int(x + ln[i]) - int(x) + 1)[a - int(x):b - int(x)] if True else None
        yy = int(ys[i])
        img[yy:yy + th[i], a:b] += br[i] * ramp_[None, :len(range(a, b))]
    return img * gain


def trails(fsmall, t, gain):
    """light trails = the archive frame's highlights smeared along the motion (market light into streaks)"""
    l = fsmall.mean(-1)
    hi = np.clip(l - 0.45, 0, 1) * 2.2
    sh = int(t * 260) % LW
    hi = np.roll(hi, -sh, axis=1)
    st = uniform_filter1d(hi, size=48, axis=1, mode='wrap') * 3.0
    st = np.roll(st, sh, axis=1)
    im = np.asarray(Image.fromarray((np.clip(st, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR),
                    np.float32) / 255.0
    return im * gain


def embers(t, gain, origin_t):
    """sparks rising off the cooling idol (deterministic particles)"""
    img = np.zeros((H, W), np.float32)
    r = np.random.default_rng(11)
    n = 420
    sid = r.integers(0, NS, n)
    born = origin_t + r.uniform(-1.0, 16.5, n)
    life = r.uniform(1.5, 4.5, n)
    vx = r.normal(-20, 25, n); vy = r.uniform(-90, -30, n)
    for i in range(n):
        a = t - born[i]
        if a < 0 or a > life[i]: continue
        s = SH[sid[i]]
        x = s.home[0] + (r.uniform(-1, 1) * 0) + vx[i] * a + 14 * math.sin(a * 2.1 + i)
        yv = s.home[1] + vy[i] * a
        xi, yi = int(x), int(yv)
        if 1 <= xi < W - 2 and 1 <= yi < H - 2:
            v = (1 - a / life[i]) ** 1.5
            img[yi:yi + 2, xi:xi + 2] += v
    return img * gain


def blackbody(h):
    h = np.clip(h, 0, 1.2)[..., None]
    r = np.clip(h * 2.2, 0, 1); g = np.clip(h * 2.2 - 0.75, 0, 1) ** 1.3; b = np.clip(h * 2.2 - 1.6, 0, 1)
    return np.concatenate([r, g * 0.85, b * 0.7], -1) * np.clip(h, 0, 1) ** 0.8 * 1.6


def shade(s, t, mode, fsm, e, light, heat=0.0, flash=0.0, spec_gain=1.0, lens_gain=1.0):
    """per-pixel colour of shard s (h,w,3) for the given lighting mode"""
    n = s.n
    Lv = np.array(light, np.float32); Lv /= np.linalg.norm(Lv)
    Hh = Lv + np.array([0, 0, 1.0], np.float32); Hh /= np.linalg.norm(Hh)
    nd = np.clip(n @ Hh, 0, 1)
    dif = np.clip(n @ Lv, 0, 1)
    col = np.zeros(n.shape, np.float32)
    if mode in ('blaze', 'forge'):
        base = s.tint * (0.20 + 0.50 * dif[..., None] ** 1.5)
        lens = np.clip(fsm[s.lsy, s.lsx] * 1.5, 0, 1.2) ** 1.25 * (lens_gain * (0.75 + 0.8 * e))
        sp = (nd ** 50)[..., None] * np.array([1.0, 0.92, 0.72]) * spec_gain * (0.8 + 1.4 * e)
        col = base + lens + sp
    if heat > 0:
        col = col + blackbody(heat * (0.35 + 0.65 * s.nz ** 6))
    if flash > 0:
        fl = (np.clip(s.nz, 0, 1) ** 90)[..., None] * flash * (0.12 + e) * 4.0
        col = col + fl * np.array([1.0, 0.93, 0.8])
    # bevel: seams dark, inner ring catches a thin line of light
    col[s.edge] *= 0.18
    ring2 = s.edge2 & ~s.edge
    col[ring2] = col[ring2] * 1.25 + 0.04
    return col


def paste_add(canvas, s, cx, cy, rgb, alpha=1.0):
    ox = int(round(cx - s.c[0])); oy = int(round(cy - s.c[1]))
    X0, Y0 = s.x0 + ox, s.y0 + oy
    h, w = s.mask.shape
    a0, b0 = max(0, -Y0), max(0, -X0); a1, b1 = min(h, H - Y0), min(w, W - X0)
    if a1 <= a0 or b1 <= b0: return
    m = s.mask[a0:a1, b0:b1]
    reg = canvas[Y0 + a0:Y0 + a1, X0 + b0:X0 + b1]
    src = rgb[a0:a1, b0:b1]
    if alpha >= 0.999:
        reg[m] = src[m]
    else:
        reg[m] = reg[m] * (1 - alpha) + src[m] * alpha


def bloom(img, k=0.6, thr=0.7):
    sm = np.asarray(Image.fromarray((np.clip((img - thr) / (1.6 - thr), 0, 1) * 255).astype(np.uint8)).resize((W // 8, H // 8),
                    Image.BILINEAR), np.float32) / 255.0
    sm = gaussian_filter(sm, (2.5, 2.5, 0))
    big = np.asarray(Image.fromarray((np.clip(sm, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR),
                     np.float32) / 255.0
    return img + k * big


GRAIN = [np.random.default_rng(100 + i).normal(0, 1, (H // 2, W // 2)).astype(np.float32) for i in range(6)]
YY, XX = np.mgrid[0:H, 0:W]
VIG = (1 - 0.38 * (((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2) ** 1.3).astype(np.float32)


def finish(img, i, grain=0.015):
    g = GRAIN[(i // 2) % 6]
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)
    img = img * VIG[..., None] + grain * g[..., None] * (0.3 + img.mean(-1, keepdims=True))
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


# ----------------------------------------------------------------------------------- frame
def render(i):
    t = T0 + i / FPS
    sh = shot_at(t)
    t0, t1, kind, key, _ = sh
    ts = t - t0
    box = cam_box(t, sh)
    # cut flash: 2 frames of overexposure on each measured cut (accent), strongest at the ignition
    since_cut = t - t0
    cutk = max(0.0, 1 - since_cut * 12) * (0.35 if kind != 'calf_blaze' or t0 != IGN else 1.2)

    if kind in ('full', 'full_end'):
        speed = 0.85 if kind == 'full_end' else 1.0
        fr = foot_frame(key, ts, speed)
        img = np.asarray(up(fr, box=(box[0] / 2, box[1] / 2, box[2] / 2, box[3] / 2)), np.float32) / 255.0
        img = img * (1.0 + 0.35 * onset_env(t, 0.15, 0.4))
        if kind == 'full' and t < DROP:      # the idol's shards streak across the fire as they are called in
            img = img + flying_layer(t, box)
        if kind == 'full_end':
            # the last shards of the idol still falling up through the fire, then the fade with the master's tail
            img = img + flying_layer(t, box, leaving=True)
            if t > 253.3:
                img *= max(0.0, 1 - (t - 253.3) / (255.211 - 253.3))
        img = bloom(img, 0.45, 0.75)
        img = img + cutk * 0.6
        return finish(img, i)

    # ---- calf shots: scene composed in 1280x720 scene space, then the camera crop
    e = ring(t)
    scene = np.zeros((H, W, 3), np.float32)
    if kind == 'calf_cool':
        fsm = None
        light = (0, 0, 1)
    else:
        fr = foot_frame(key, ts)
        fsm = small(fr)
        bgain = 0.32
        if kind == 'calf_forge':
            bgain = 0.45 * (1 - ease((t - (DROP - 0.6)) / 0.6))
        if t >= CUTS['C9']:   # act D: the fire shows through as the idol leaves
            gone = float(np.mean(LEAVE <= t))
            bgain = 0.32 + 0.6 * gone
        bg = np.asarray(Image.fromarray((np.clip(fr, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3 if t < CUTS['C9'] else 1.5))
                        .resize((W, H), Image.BICUBIC), np.float32) / 255.0
        scene += bg * bgain
        r = rms_at(t)
        tg = 0.9 * r + 0.6 * onset_env(t, 0.2, 0.4)
        if kind == 'calf_forge': tg *= 0.6
        scene += trails(fsm, t, tg)[..., None] * np.array([1.0, 0.8, 0.45])
        scene += speed_lines(t, 0.55 * r + 0.25 * onset_env(t, 0.15, 0.4))[..., None] * np.array([1.0, 0.86, 0.6])
        ang = 0.9 * t
        light = (math.cos(ang) * 0.7, -0.55 + 0.25 * math.sin(ang * 0.7), 1.0)

    spec_gain = 0.7 + 1.3 * onset_env(t, 0.18, 0.35)
    if kind == 'calf_cool':
        heat0 = 0.16 + 0.84 * math.exp(-(t - DROP) / 6.5)   # cools to a dull ember, never to nothing
        flash = 2.6 * onset_env(t, 0.24, 0.30)
        scene += embers(t, 1.8, DROP)[..., None] * np.array([1.0, 0.55, 0.15])
    for s in SH:
        hx, hy = s.home
        alpha = 1.0
        heat = 0.0
        if kind == 'calf_forge':
            if t < ARRIVE[s.id]:
                continue  # still in flight (drawn by flying_layer)
            heat = max(0.0, 1.0 - (t - ARRIVE[s.id]) / 6.0) * 0.9 + 0.25 * ease((t - (DROP - 0.8)) / 0.8)
            col = shade(s, t, 'forge', fsm, e[s.id], light, heat=heat, spec_gain=spec_gain, lens_gain=0.8)
            # landing: an arriving shard is white-hot for a few frames
            land = max(0.0, 1 - (t - ARRIVE[s.id]) * 5)
            col = col + land * 0.9
        elif kind == 'calf_cool':
            rate = 0.7 + 0.6 * s.rnd[3]  # thin shards cool faster
            h = heat0 ** rate * 0.95
            col = shade(s, t, 'cool', None, e[s.id], light, heat=h, flash=flash)
        else:
            if t >= LEAVE[s.id]:
                continue  # drawn by the leaving pass below
            heat = 0.0
            ign = max(0.0, 1 - (t - IGN) / 1.2) if t >= IGN else 0
            col = shade(s, t, 'blaze', fsm, e[s.id], light, heat=ign, spec_gain=spec_gain)
            # vibrate the ringing bowls (S083)
            hx += 2.5 * e[s.id] * math.sin(2 * math.pi * min(FREQ[s.id], 40) * t)
        paste_add(scene, s, hx, hy, col, alpha)
    if kind == 'calf_blaze' and t >= CUTS['C9']:
        scene += leaving_scene(t, fsm, e, light)
    if kind == 'calf_forge':
        scene += flying_layer(t, None)
    img = scene
    img = np.asarray(up(img, box=box), np.float32) / 255.0
    img = bloom(img, 0.7 if kind != 'calf_cool' else 1.0, 0.6 if kind != 'calf_cool' else 0.25)
    img = img + cutk * 0.6
    return finish(img, i, 0.018)


def flying_layer(t, box, leaving=False):
    """act A: shards streaking in along horizontal light lines toward their home; act E: leftovers falling up"""
    lay = np.zeros((H, W, 3), np.float32)
    for s in SH:
        if not leaving:
            a = ARRIVE[s.id]
            dur = 1.2 + 0.6 * s.rnd[2]
            u = (t - (a - dur)) / dur
            if u < 0 or u >= 1: continue
            pts = []
            for k, du in enumerate((0.0, -0.03, -0.06, -0.09)):
                uu = max(0.0, u + du)
                p = s.start + (s.home - s.start) * (1 - (1 - uu) ** 3)
                pts.append((p, (1.0, 0.45, 0.25, 0.12)[k]))
            col = (s.tint * 0.5 + 0.6)[None, None, :] * np.ones(s.mask.shape + (3,), np.float32)
        else:
            if LEAVE[s.id] > t: continue
            pts = leave_pts(s, t)
            if not pts: continue
            col = (s.tint * 0.6 + 0.5)[None, None, :] * np.ones(s.mask.shape + (3,), np.float32)
        for p, al in pts:
            if box is not None:   # full-frame shot: map scene coords through the camera box
                sc = W / (box[2] - box[0])
                p = ((p[0] - box[0]) * sc, (p[1] - box[1]) * sc)
            paste_add(lay, s, p[0], p[1], col, 1.0) if al >= 0.999 else _add(lay, s, p, col * al)
    return lay


def _add(lay, s, p, col):
    tmp = np.zeros_like(lay)
    paste_add(tmp, s, p[0], p[1], col, 1.0)
    np.maximum(lay, tmp, out=lay)


def leave_pts(s, t):
    a = t - LEAVE[s.id]
    life = 2.2
    if a < 0 or a > life: return []
    v = s.out * (180 + 160 * s.rnd[1]) + np.array([-60.0, -140.0])
    g = np.array([-420.0, -260.0])
    out = []
    for k, da in enumerate((0.0, 0.035, 0.07, 0.105)):
        aa = max(0.0, a - da)
        p = s.home + v * aa + 0.5 * g * aa * aa
        out.append((p, (1 - a / life) * (1.0, 0.5, 0.28, 0.14)[k]))
    return out


def leaving_scene(t, fsm, e, light):
    lay = np.zeros((H, W, 3), np.float32)
    for s in SH:
        if LEAVE[s.id] > t: continue
        pts = leave_pts(s, t)
        if not pts: continue
        a = t - LEAVE[s.id]
        col = shade(s, t, 'blaze', fsm, e[s.id], light, heat=max(0.0, 1 - a / 1.4) * 1.1, spec_gain=1.5)
        for p, al in pts:
            _add(lay, s, p, col * al)
    return lay


# ----------------------------------------------------------------------------------- main
def frames(i0, i1, pool):
    for f in pool.imap(render, range(i0, i1), chunksize=4):
        yield f


def main():
    load_all()
    log = dict(t0=T0, t1=T1, cuts=CUTS, ignition=IGN, drop=DROP, return_section=RETURN,
               shots=[dict(t0=round(s[0], 3), t1=round(s[1], 3), kind=s[2], footage=s[3]) for s in SHOTS],
               arrive=[round(float(a), 3) for a in sorted(ARRIVE)],
               leave_onsets=[(round(float(t), 3), round(float(s), 2)) for t, s in DEP_ON],
               flash_onsets_quiet=[(round(float(t), 3), round(float(s), 2)) for t, s in zip(ON_T, ON_S)
                                   if DROP <= t < IGN and s >= 0.30],
               n_shards=NS)
    json.dump(log, open(os.path.join(OUT, 'reel-timing.json'), 'w'), indent=1)
    args = sys.argv[1:]
    import multiprocessing as mp
    if args and args[0] == '--still':
        for a in args[1:]:
            i = int(round((float(a) - T0) * FPS))
            Image.fromarray(render(i)).save(os.path.join(OUT, f'still_{float(a):.2f}.jpg'), quality=90)
        return
    a0, a1 = T0, T1
    if args and args[0] == '--test':
        a0, a1 = float(args[1]), float(args[2])
    i0 = int(round((a0 - T0) * FPS)); i1 = int(math.ceil((a1 - T0) * FPS)) + 1
    path = os.path.join(OUT, 'reel.mp4' if not args else 'test.mp4')
    with mp.get_context('fork').Pool(4) as pool:
        harness.write_reel(frames(i0, i1, pool), path, '09', a0, round(a1 - a0, 3))
    print('wrote', path)


if __name__ == '__main__':
    main()
