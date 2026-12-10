"""09 . The Gospel of the Golden Calf -- FINAL (whole song 0 -> 256.302 s, master unaltered).

Wordless (the track is instrumental; there is no lyric of record).  Medium (FINAL-BRIEF table): a glass-shard
golden calf that MOVES, TURNS and has MASS -- a real 3-D faceted sculpture (calf3d.py) that assembles from the
offering, turns on its plinth, walks, grows giant among little houses, multiplies into a stampede, cools in the
album's only quiet, blazes and shatters.  Archive is only ever seen through glass: shattered-pane mosaics and the
lens-images inside the calf's shards.  Palette: gold / black / foundry orange.

The Oracle is felt, never shown straight: the cast caricature (cast/cast.py, imported) staged sinister -- loom from
below, hard underlight, opaque gold lenses that hold the calf's reflection and flare on the beat, the hand turning
the burner a notch, coins into his palm, his shadow over the workers, his back at the window watching the idol --
and archival from-behind stand-ins.  All cuts snap to librosa onsets measured on the master.

Run:   python3 final.py                 render everything (chunks cached in out/chunks, keyed by spec + VERSION)
       python3 final.py stills 12 40.5   full-res stills -> out/stills/
       python3 final.py strip            1 fps strips -> final-strip.jpg, final-strip-2.jpg
       python3 final.py ledger           source-ledger.json + out/shots.json
"""
import os, sys, json, math, hashlib, subprocess, glob, functools
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(HERE, 'out')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'cast'))
import calf3d as C3
import cast as CA

os.environ.setdefault('OMP_NUM_THREADS', '1')
cv2.setNumThreads(1)
W, H, FPS = 1280, 720, 24
DUR = 256.302
MASTER = os.path.join(ROOT, '.masters', '09.ogg')
VERSION = 'v4'
for d in ('cache', 'chunks', 'stills'):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

# =============================================================================================== measured audio
_A = os.path.join(OUT, 'onsets.json')
if not os.path.exists(_A):
    import librosa
    y, sr = librosa.load(MASTER, sr=22050, mono=True)
    oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=512)
    fr = librosa.onset.onset_detect(onset_envelope=oenv, sr=sr, hop_length=512)
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    json.dump(dict(on_t=[round(float(t), 3) for t in librosa.frames_to_time(fr, sr=sr, hop_length=512)],
                   on_s=[round(float(s), 3) for s in oenv[fr] / oenv.max()],
                   rms=[round(float(r), 4) for r in rms / rms.max()], hop_s=512 / sr), open(_A, 'w'))
_a = json.load(open(_A))
ON_T, ON_S = np.array(_a['on_t']), np.array(_a['on_s'])
RMS = np.array(_a['rms']); HOP = _a['hop_s']
RMS_T = np.arange(len(RMS)) * HOP
SECTIONS = [0.0, 37.895, 50.968, 55.356, 103.352, 131.773, 140.504, 144.846, 201.665, 218.871, DUR]
DROP, RETURN, IGN = 201.665, 218.871, 218.43     # IGN: strongest onset of the return (0.87), 0.44 s before it


def snap(t, win=0.3):
    """nearest strong measured onset within +-win (strength minus a distance penalty)."""
    m = np.abs(ON_T - t) <= win
    if not m.any(): return round(float(t), 3)
    sc = ON_S[m] - 0.6 * np.abs(ON_T[m] - t)
    return round(float(ON_T[m][np.argmax(sc)]), 3)


def rms_at(t): return float(np.interp(t, RMS_T, RMS))


def onset_env(t, tau=0.2, lo=0.2):
    m = (ON_T <= t) & (ON_T > t - 6 * tau) & (ON_S >= lo)
    return float(np.sum(ON_S[m] * np.exp(-(t - ON_T[m]) / tau)))


def local_strength(t, win=4.0):
    """onset strength relative to its neighbourhood (sections differ a lot in absolute level)."""
    m = np.abs(ON_T - t) <= win
    return ON_S[m].max() if m.any() else 1.0


def accent(t, tau=0.12):
    """decaying accent from the latest onsets, normalised to the local loudest onset (0..~1.2)."""
    m = (ON_T <= t) & (ON_T > t - 5 * tau)
    if not m.any(): return 0.0
    ref = local_strength(t)
    return float(np.max(ON_S[m] / ref * np.exp(-(t - ON_T[m]) / tau)))


def ease(u):
    u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)


def lerp(a, b, u):
    if isinstance(a, (tuple, list)): return tuple(lerp(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u


def rng_of(*a):
    return np.random.default_rng(int(hashlib.md5(repr(a).encode()).hexdigest()[:8], 16))


# =============================================================================================== sources (library)
LIBJ = json.load(open(os.path.join(ROOT, 'library', 'library.json')))['clips']
LIB = {c['id'][:8]: c for c in LIBJ}
# key -> (library id8, offset into the checked window s, max seconds); every clip was content-checked by the library
# (1 fps over the window, caricature sweep) and re-viewed here on the strips.
SRC = {
    # money shots
    'gold_pour': ('a725e070', 1.0, 6.0), 'silver_pour': ('91eea98b', 0.0, 4.4), 'bars': ('72f206a1', 0.0, 4.0),
    'bar_cart': ('b7c2d9ea', 0.0, 4.3), 'coin_fall': ('8d13b8fc', 0.0, 6.0), 'coin_hand': ('5b5fe38d', 0.0, 4.2),
    'hundreds': ('e5836bb8', 0.0, 6.0), 'vault': ('db558592', 0.0, 8.0), 'vault_walk': ('db558592', 14.0, 6.0),
    'silver_bin': ('6f4290de', 0.0, 2.7), 'ingot_chest': ('c7589243', 0.0, 2.4), 'gold_coins': ('f22b6dc8', 0.0, 2.1),
    'ingot_racks': ('47af3fa7', 0.0, 5.0), 'conveyor': ('f221f77a', 0.0, 6.0), 'shovel': ('c20c3729', 0.0, 4.9),
    'counting': ('43c87583', 0.0, 6.0), 'safe': ('1dccd3c3', 0.0, 7.0), 'hatch': ('4c951b23', 2.0, 6.0),
    'staircase': ('72581186', 3.0, 6.0), 'banquet_table': ('8ffeee5d', 2.0, 6.0), 'banquet_hall': ('32d6cbbc', 2.0, 6.0),
    'restaurant': ('e9b6df36', 8.0, 6.0), 'nyse': ('f036a407', 2.0, 6.0), 'amex': ('f036a407', 3.7, 1.5), 'floor': ('8813bc14', 2.0, 6.0),
    'brokerage': ('9af58e95', 2.0, 6.0), 'ticker': ('8287cff3', 0.0, 2.6), 'digits': ('221ee09a', 0.0, 6.0),
    'yacht': ('325aa49a', 1.0, 5.0), 'limo': ('99084d6e', 2.0, 6.0), 'jet': ('577575d3', 3.0, 5.0),
    'liner': ('919c8ebd', 0.0, 2.8), 'watches': ('39d6b8c4', 2.0, 5.0), 'jewels': ('45cc7bca', 0.0, 5.9),
    # brands / ads / corporate
    'dq': ('b60d2e57', 1.0, 6.0), 'coke_bill': ('dd6054fd', 0.0, 4.2), 'coke_sign': ('8fc42ff9', 0.0, 3.4),
    'batteries': ('edfe5b00', 1.0, 6.0), 'streamliner': ('6f6a75a7', 2.0, 6.0), 'freight': ('c511aae4', 1.0, 6.0),
    'chocolate': ('9fe44125', 1.0, 6.0), 'burger': ('96beebf8', 0.0, 4.2), 'chocbox': ('683d17db', 3.0, 6.0),
    'chorus': ('933fd809', 3.0, 6.0), 'rotary': ('2afc78a1', 2.0, 6.0),
    # workers
    'desks': ('88b6baf2', 1.0, 6.0), 'clerks': ('f2894ed0', 1.0, 6.0), 'gate': ('d2ed8576', 0.0, 6.0),
    'timeclock': ('5a8ed43b', 0.0, 4.7), 'machines': ('0fa14077', 1.0, 6.0), 'foundry': ('e2da5e75', 1.0, 6.0),
    'rail_gang': ('97e9dfbc', 1.0, 6.0), 'line': ('0dcb05f1', 1.0, 6.0),
    # frog / sink / water
    'burner_knob': ('36819db7', 0.0, 6.3), 'saucepan': ('704b05e2', 0.0, 6.0), 'simmer': ('7d284657', 1.0, 6.0),
    'boil': ('ffa9938b', 0.0, 4.9), 'boil_top': ('6e3fa731', 0.0, 5.1), 'pan_fire': ('35524093', 0.0, 2.6),
    'frog_real': ('3f52e211', 0.0, 4.7), 'drain': ('aebd6237', 0.0, 5.9), 'outflow': ('7346d01a', 0.0, 4.0),
    'penstock': ('f9d2bac5', 0.0, 3.9), 'basin': ('7b113361', 0.0, 5.1), 'flood_boat': ('c0011d91', 0.0, 6.0),
    'flood': ('4bc92290', 1.0, 6.0),
    # the Oracle, from behind
    'driver': ('54555588', 0.0, 2.7), 'bank_walk': ('45b6dc95', 0.0, 4.1), 'window': ('b4153531', 1.0, 6.0),
}


def src_info(key):
    i8, off, mx = SRC[key]
    e = LIB[i8]
    p = glob.glob(os.path.join(ROOT, 'library', 'out', 'clips', e['id'] + '.mp4')) + \
        glob.glob(os.path.join(ROOT, 'library', 'out', 'motif', 'clips', e['id'] + '.mp4'))
    path = p[0] if p else e['source_url']
    a = e['in'] - e['clip_in'] + off
    d = min(mx, e['out'] - e['in'] - off)
    return dict(path=path, off=a, dur=d, e=e)


@functools.lru_cache(maxsize=24)
def dec(key):
    """decode the checked window once (<= 640x360 keep aspect, deblocked + denoised for 320x240), border-cropped,
    cached as uint8 .npy (memory-mapped, shared by the render workers)."""
    npy = os.path.join(OUT, 'cache', key + '.npy')
    if not os.path.exists(npy):
        i = src_info(key)
        sw = int((i['e'].get('resolution') or '320x240').split('x')[0])
        vf = f'fps={FPS},'
        vf += ('deblock=filter=strong:block=8,hqdn3d=3:2:5:4,' if sw <= 400 else 'hqdn3d=1.5:1:3:2,')
        vf += "scale='min(640,iw)':'min(480,ih)':force_original_aspect_ratio=decrease,scale=trunc(iw/2)*2:trunc(ih/2)*2"
        cmd = ['ffmpeg', '-v', 'error', '-ss', f"{max(0, i['off']):.3f}", '-t', f"{i['dur']:.3f}", '-i', i['path'],
               '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout
        pr = subprocess.run(cmd[:9] + ['-vf', vf, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                            capture_output=True).stdout
        im = cv2.imdecode(np.frombuffer(pr, np.uint8), cv2.IMREAD_COLOR)
        h, w = im.shape[:2]
        a = np.frombuffer(raw, np.uint8); a = a[:(len(a) // (w * h * 3)) * w * h * 3].reshape(-1, h, w, 3)
        L = a[::max(1, len(a) // 8)].astype(np.float32).mean(axis=(0, 3))
        def edge(v, lim):
            n = 0
            while n < lim and v[n] < 18: n += 1
            return n + (3 if n else 0)
        t0, b0 = edge(L.mean(1), h // 4), edge(L.mean(1)[::-1], h // 4)
        l0, r0 = edge(L.mean(0), w // 4), edge(L.mean(0)[::-1], w // 4)
        a = np.ascontiguousarray(a[:, t0:h - b0, l0:w - r0])
        np.save(npy, a)
    return np.load(npy, mmap_mode='r')


def sframe(key, ct):
    a = dec(key); n = len(a)
    i = int(round(ct * FPS))
    if n > 1:
        i = i % (2 * n - 2); i = i if i < n else 2 * n - 2 - i
    return np.asarray(a[max(0, min(n - 1, i))])


# =============================================================================================== grade: gold / black / foundry orange
RAMP_X = np.array([0.0, 0.16, 0.36, 0.58, 0.8, 1.0])
RAMP_C = np.array([[0.0, 0.0, 0.0], [0.035, 0.008, 0.0], [0.42, 0.12, 0.01], [0.92, 0.45, 0.06], [1.0, 0.78, 0.3],
                   [1.0, 0.96, 0.82]], np.float32)
LUT = np.stack([np.interp(np.linspace(0, 1, 256), RAMP_X, RAMP_C[:, c]) for c in range(3)], 1).astype(np.float32)


def gold(img, keep=0.22, contrast=1.3, lift=0.0, auto=False):
    """uint8/float RGB -> float gold grade.  keep = fraction of the source's own colour (warmed) kept.
    auto: stretch the frame's 2-98 percentile luminance first (flat 1940s prints and pale video read as metal)."""
    f = img.astype(np.float32) / 255.0 if img.dtype == np.uint8 else img
    l = f @ np.array([0.3, 0.59, 0.11], np.float32)
    if auto:
        lo, hi = np.percentile(l[::4, ::4], (2, 98))
        l = np.clip((l - lo) / max(0.12, hi - lo), 0, 1)
    l = np.clip((l - 0.5) * contrast + 0.5 + lift, 0, 1) ** 0.85
    g = LUT[(l * 255).astype(np.uint8)]
    if keep > 0:
        warm = f * np.array([1.1, 0.8, 0.4], np.float32)
        g = g * (1 - keep) + warm * keep * (0.4 + 0.6 * l[..., None])
    return g


# =============================================================================================== shattered-pane mosaic
@functools.lru_cache(maxsize=16)
def layout(n, seed):
    """Voronoi panes over the frame: labels, centroids, seam + bevel masks, per-pane random numbers."""
    r = np.random.default_rng(seed)
    pts = np.stack([r.uniform(-60, W + 60, n), r.uniform(-60, H + 60, n)], 1)
    # bias: a few big panes, many smaller ones (Lloyd-free, glassy irregularity)
    from scipy.spatial import cKDTree
    yy, xx = np.mgrid[0:H // 2, 0:W // 2]
    lab = cKDTree(pts / 2).query(np.stack([xx.ravel(), yy.ravel()], 1))[1].reshape(H // 2, W // 2).astype(np.int16)
    lab = cv2.resize(lab, (W, H), interpolation=cv2.INTER_NEAREST)
    e = np.zeros((H, W), bool)
    e[:, 1:] |= lab[:, 1:] != lab[:, :-1]; e[1:, :] |= lab[1:, :] != lab[:-1, :]
    e = cv2.dilate(e.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    bev = cv2.dilate(e.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~e
    cx = np.array([xx.ravel()[lab[::2, ::2].ravel() == i].mean() * 2 if (lab == i).any() else pts[i, 0] for i in range(n)])
    cy = np.array([yy.ravel()[lab[::2, ::2].ravel() == i].mean() * 2 if (lab == i).any() else pts[i, 1] for i in range(n)])
    return dict(n=n, lab=lab, e=e, bev=bev, cx=np.nan_to_num(cx, nan=W / 2), cy=np.nan_to_num(cy, nan=H / 2),
                rnd=r.uniform(0, 1, (n, 8)))


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def mosaic(t, sp, u, ts):
    """sp: dict(src=[keys], ct=start, n=panes, seed, refr=px of refraction, eye=fraction of 'compound-eye' panes
    showing a whole small frame, push, zoom, keep, crack=(t_a, t_b) panes arriving, drift)."""
    srcs = sp['src'] if isinstance(sp['src'], list) else [sp['src']]
    Lo = layout(sp.get('n', 14), sp.get('seed', 1))
    lab, rnd = Lo['lab'], Lo['rnd']; n = Lo['n']
    zoom = sp.get('zoom', 1.0) * (1 + sp.get('push', 0.06) * ease(u))
    refr = sp.get('refr', 14.0) * (1 + 1.5 * accent(t, 0.15))
    out = np.zeros((H, W, 3), np.float32)
    # per-pane parameters
    eye = rnd[:, 0] < sp.get('eye', 0.0)
    kz = np.where(eye, 0.5 + 0.25 * rnd[:, 1], 1.0 + 0.06 * (rnd[:, 1] - 0.5))
    drift = sp.get('drift', 18.0)
    ph = TAU_ * rnd[:, 2]
    ox = refr * np.cos(ph) + drift * (rnd[:, 3] - 0.5) * u * 2
    oy = refr * np.sin(ph) + drift * (rnd[:, 4] - 0.5) * u * 2
    anchor = np.where(eye, 1.0, 0.0)
    which = (np.arange(n) % len(srcs)) if sp.get('split', 'alt') == 'alt' else (rnd[:, 5] * len(srcs)).astype(int)
    for k, key in enumerate(srcs):
        fr = sframe(key, sp.get('ct', 0.0) + (ts * sp.get('sp', 1.0)) + 0.37 * k * (len(srcs) > 1))
        g = gold(fr, sp.get('keep', 0.22), sp.get('contrast', 1.15), auto=True)
        sh, sw = g.shape[:2]
        s0 = max(W / sw, H / sh) * zoom
        sc = s0 * kz[lab]
        ax = anchor[lab]
        cxl, cyl = Lo['cx'][lab], Lo['cy'][lab]
        mx = sw / 2 + ((XX - W / 2) * (1 - ax) + (XX - cxl) * ax + ox[lab]) / sc + sp.get('pan', (0, 0))[0] * u * sw
        my = sh / 2 + ((YY - H / 2) * (1 - ax) + (YY - cyl) * ax + oy[lab]) / sc + sp.get('pan', (0, 0))[1] * u * sh
        im = cv2.remap(g, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        sel = (which[lab] == k)
        out[sel] = im[sel]
    # pane brightness + a specular sweep (each pane tilted differently; the sweep runs on onsets)
    gain = 0.82 + 0.35 * rnd[:, 6]
    gain = np.where(rnd[:, 5] < sp.get('dark', 0.08), 0.3, gain)          # black-glass panes: only a glint
    pos = (t * 0.35 + rnd[:, 7]) % 1.0
    band = np.exp(-(((XX + YY * 0.6) / (W + H * 0.6) - pos[lab]) / 0.06) ** 2) * (0.25 + 0.9 * accent(t, 0.2))
    out = out * gain[lab][..., None] + band[..., None] * np.array([1.0, 0.85, 0.55], np.float32) * 0.35
    if 'crack' in sp:   # panes arrive one by one on the measured onsets
        a, b = sp['crack']
        arr = a + (b - a) * rnd[:, 1]
        arr = np.array([snap(x, 0.2) for x in arr])
        arr = np.maximum(arr, t - ts); arr[np.argmin(arr)] = t - ts - 1.0     # one pane is there at the cut
        vis = np.clip((t - arr) / 0.12, 0, 1)
        out *= vis[lab][..., None]
        out += (1 - vis[lab][..., None]) * 0.02
    out[Lo['e']] *= 0.12
    out[Lo['bev']] = out[Lo['bev']] * 1.2 + np.array([0.03, 0.018, 0.005], np.float32) * (out[Lo['bev']].mean(1, keepdims=True) > 0.05)
    return out


# =============================================================================================== clean plates (v4 repair)
# Money and workers are no longer buried under the pane mosaic: full frame, sharpened, one thin crack at most.
# Money in bright gold; workers in ASH (black -> umber -> bone: the same palette with the gold drained out),
# so a cut from bullion to clerks reads as a hard contrast.
ASH_X = np.array([0.0, 0.12, 0.4, 0.7, 1.0])
ASH_C = np.array([[0.0, 0.0, 0.0], [0.03, 0.02, 0.012], [0.22, 0.16, 0.10], [0.55, 0.46, 0.34], [0.93, 0.88, 0.78]], np.float32)
ASH_LUT = np.stack([np.interp(np.linspace(0, 1, 256), ASH_X, ASH_C[:, c]) for c in range(3)], 1).astype(np.float32)


def ash(img, contrast=1.25):
    f = img.astype(np.float32) / 255.0 if img.dtype == np.uint8 else img
    l = f @ np.array([0.3, 0.59, 0.11], np.float32)
    lo, hi = np.percentile(l[::4, ::4], (2, 98))
    l = np.clip((np.clip((l - lo) / max(0.12, hi - lo), 0, 1) - 0.5) * contrast + 0.5, 0, 1)
    return ASH_LUT[(l * 255).astype(np.uint8)]


def cover(fr, zoom=1.0, pan=(0.0, 0.0), rot=0.0):
    """scale a source frame to cover 1280x720 (zoom >= 1 pushes in), pan in fractions of the overflow."""
    sh, sw = fr.shape[:2]
    s = max(W / sw, H / sh) * zoom
    ang = math.degrees(rot)
    M = cv2.getRotationMatrix2D((sw / 2, sh / 2), ang, s)
    M[0, 2] += W / 2 - sw / 2 + pan[0] * max(0.0, sw * s - W) / 2
    M[1, 2] += H / 2 - sh / 2 + pan[1] * max(0.0, sh * s - H) / 2
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def sharpen(img, k=0.8, sig=1.6):
    return np.clip(img + k * (img - cv2.GaussianBlur(img, (0, 0), sig)), 0, None)


def plate_img(key, ct, tone='gold', zoom=1.0, pan=(0, 0), keep=0.3, lift=0.04, rot=0.0):
    fr = sframe(key, ct)
    big = cover(fr, zoom, pan, rot)
    if tone == 'ash':
        g = ash(big)
    else:   # deeper gold than the mosaic grade: mids sink to amber, only the real highlights go pale
        g = gold(big, keep, 1.38, lift=lift - 0.05, auto=True)
        g = g * np.array([1.0, 0.93, 0.8], np.float32)
    return sharpen(g, 0.7)


def plate(t, sp, u, ts):
    """sp: src (key), tone gold|ash, push, pan ((x0,y0),(x1,y1)), crack (n thin glass cracks), keep, lift."""
    pan0, pan1 = sp.get('pan', ((0, 0), (0, 0)))
    zoom = sp.get('zoom', 1.04) * (1 + sp.get('push', 0.07) * ease(u)) + 0.02 * accent(t, 0.12)
    img = plate_img(sp['src'], sp.get('ct', 0.0) + ts * sp.get('sp', 1.0), sp.get('tone', 'gold'), zoom,
                    lerp(pan0, pan1, ease(u)), sp.get('keep', 0.3), sp.get('lift', 0.04), sp.get('rot', 0.0) * (u - 0.5))
    nc = sp.get('crack', 0)
    if nc:   # a few thin cracks of the glass the idol is made of: hairlines, never a mosaic
        Lo = layout(nc, sp.get('seed', 1) + 500)
        e = Lo['e'].astype(np.float32)
        img = img * (1 - 0.55 * e[..., None]) + e[..., None] * np.array([1.0, 0.8, 0.45], np.float32) * (0.10 + 0.5 * accent(t, 0.15))
    # one soft specular sweep on the onsets
    band = np.exp(-(((XX + YY * 0.6) / (W + H * 0.6) - (t * 0.3) % 1.4 + 0.2) / 0.08) ** 2) * accent(t, 0.25) * 0.25
    return img + band[..., None] * np.array([1.0, 0.85, 0.55], np.float32)


def smash_bg(t, sp, u, ts):
    """plate A cracks and bursts (panes fly toward the camera and fall) on a measured onset, revealing plate B."""
    t0 = t - ts
    tb = sp.get('_tb')
    a = dict(src=sp['a'], tone=sp.get('tone_a', 'gold'), push=0.05, keep=0.35, ct=sp.get('ct', 0.0))
    b = dict(src=sp['b'], tone=sp.get('tone_b', 'gold'), push=0.08, keep=0.35, ct=sp.get('ct', 0.0))
    if t < tb:
        img = plate(t, a, u, ts)
        Lo = layout(sp.get('n', 22), sp.get('seed', 3))
        k = np.clip((t - (tb - 0.45)) / 0.45, 0, 1)
        if k > 0:
            e = Lo['e'].astype(np.float32) * (Lo['rnd'][Lo['lab'], 0] < k)
            img = img * (1 - 0.7 * e[..., None]) + e[..., None] * np.array([1.0, 0.85, 0.5], np.float32) * 0.6
        return img
    img = plate(t, b, u, ts)
    A = plate(tb, a, (tb - t0) / max(1e-3, sp['_te'] - t0), tb - t0)
    Lo = layout(sp.get('n', 22), sp.get('seed', 3))
    lab, rnd = Lo['lab'], Lo['rnd']
    age = t - tb
    cx0, cy0 = sp.get('burst', (W * 0.5, H * 0.55))
    for i in range(Lo['n']):
        ys, xs = np.nonzero(lab[::4, ::4] == i)
        if len(xs) == 0: continue
        x0, x1, y0, y1 = xs.min() * 4, min(W, xs.max() * 4 + 4), ys.min() * 4, min(H, ys.max() * 4 + 4)
        fade = np.clip(1 - age / (0.5 + 0.6 * rnd[i, 2]), 0, 1)
        if fade <= 0: continue
        cx, cy = Lo['cx'][i], Lo['cy'][i]
        sc = 1 + age * (1.0 + 1.6 * rnd[i, 3])
        vx, vy = (cx - cx0) * (1.4 + rnd[i, 4]), (cy - cy0) * (1.4 + rnd[i, 4]) - 200
        dx, dy = vx * age, vy * age + 1400 * age * age
        ang = (rnd[i, 5] - 0.5) * 300 * age
        crop = A[y0:y1, x0:x1]
        m = (lab[y0:y1, x0:x1] == i).astype(np.float32)
        M = cv2.getRotationMatrix2D((float(cx - x0), float(cy - y0)), ang, sc)
        M[0, 2] += x0 + dx; M[1, 2] += y0 + dy
        pc = cv2.warpAffine(crop, M, (W, H), borderMode=cv2.BORDER_CONSTANT)
        pm = (cv2.warpAffine(m, M, (W, H), borderMode=cv2.BORDER_CONSTANT) * np.float32(fade))[..., None]
        edge = np.clip(cv2.Laplacian(pm[..., 0], cv2.CV_32F), 0, 1)[..., None]
        img = img * (1 - pm) + (pc * 1.15 + 0.06) * pm + edge * np.array([1.0, 0.85, 0.5], np.float32) * 0.8 * fade
    flash = np.exp(-age / 0.12) * 0.5
    return img * (1 + flash)


TAU_ = 2 * math.pi

# =============================================================================================== the calf
MODEL = C3.Model()
NS = MODEL.NS
_order_y = np.argsort(MODEL.rest_cen[:, 1] + 0.15 * MODEL.rnd[:, 0])        # builds from the hooves up
_build_on = [t for t, s in zip(ON_T, ON_S) if 4.0 <= t <= 36.8]
ARRIVE = np.zeros(NS)
for r, i in enumerate(_order_y):
    ARRIVE[i] = _build_on[int(r / NS * len(_build_on))]
FLY = 1.1
# departures: at every onset >= 0.4 in 234-247.5 a batch of shards (the ringing ones: top-first) leaves
_dep_on = [t for t, s in zip(ON_T, ON_S) if 234.0 <= t <= 247.5 and s >= 0.40]
LEAVE = np.full(NS, 1e9)
_ord_leave = np.argsort(-(MODEL.rest_cen[:, 1] + 0.4 * MODEL.rnd[:, 1]))
for r, i in enumerate(_ord_leave):
    LEAVE[i] = _dep_on[int(r / NS * len(_dep_on))]


# v4: the RECKONING hero -- per onset a batch of shards peels off and falls INTO A DRAIN in the floor under the idol;
# top first, so the bodiless legs stand last.
DRAIN = np.array([0.15, -0.6, 0.35])          # local target (below the floor: they go through the drain mouth)
DRAIN_MOUTH = np.array([0.15, 0.0, 0.35])
_fall_on = [t for t, s in zip(ON_T, ON_S) if 234.0 <= t <= 251.5 and s >= 0.40]
FALL = np.full(NS, 1e9)
for r, i in enumerate(_ord_leave):
    FALL[i] = _fall_on[int(r / NS * len(_fall_on))]
FALL_T = 0.75 + 0.5 * MODEL.rnd[:, 2]


def fall_state(t):
    a = t - FALL
    act = a > 0
    off = np.zeros((NS, 3)); spin = np.zeros(NS); hide = np.zeros(NS, bool)
    if not act.any(): return off, spin, hide
    c = MODEL.rest_cen
    peel = MODEL.dirs * 0.22 * np.clip(a / 0.2, 0, 1)[:, None] + np.array([0, 0.12, 0]) * np.clip(a / 0.2, 0, 1)[:, None]
    f = np.clip((a - 0.15) / FALL_T, 0, 1)
    f2 = f * f
    sw = 0.25 * (1 - f) * f * 4
    swirl = np.stack([np.cos(a * 9 + MODEL.rnd[:, 0] * 6), np.zeros(NS), np.sin(a * 9 + MODEL.rnd[:, 0] * 6)], 1) * sw[:, None]
    pos = (c + peel) * (1 - f2[:, None]) + DRAIN * f2[:, None] + swirl
    off = np.where(act[:, None], pos - c, 0.0)
    spin = np.where(act, a * (4 + 6 * MODEL.rnd[:, 3]), 0.0)
    hide = act & ((pos[:, 1] < -0.02) | (f >= 1))
    return off, spin, hide


def project(cam, P, fl):
    Rm, eye = cam
    Vc = (np.atleast_2d(P) - eye) @ Rm.T
    z = np.maximum(Vc[:, 2], 1e-3)
    return np.stack([W / 2 + fl * H * Vc[:, 0] / z, H / 2 - fl * H * Vc[:, 1] / z], 1), Vc[:, 2]


def draw_drain(img, cam, fl, centre, t, r=0.38, glow=1.0):
    th = np.linspace(0, 2 * math.pi, 96)
    ring = np.stack([centre[0] + r * np.cos(th), np.zeros_like(th), centre[2] + r * np.sin(th)], 1)
    p, z = project(cam, ring, fl)
    if (z <= 0.05).any(): return img
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(p * 4).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=2)
    mf = m.astype(np.float32)[..., None] / 255
    rim = np.zeros((H, W), np.uint8)
    cv2.polylines(rim, [np.round(p * 4).astype(np.int32)], True, 255, 2, lineType=cv2.LINE_AA, shift=2)
    rimf = cv2.GaussianBlur(rim.astype(np.float32) / 255, (0, 0), 1.2)[..., None]
    # the grate: spokes turning slowly, catching the light
    sp_ = np.zeros((H, W), np.uint8)
    c0, _ = project(cam, centre, fl)
    for k in range(8):
        a = t * 0.6 + k * math.pi / 4
        q, _ = project(cam, np.array([centre[0] + 0.85 * r * math.cos(a), 0, centre[2] + 0.85 * r * math.sin(a)]), fl)
        cv2.line(sp_, tuple(np.round(c0[0] * 4).astype(int)), tuple(np.round(q[0] * 4).astype(int)), 255, 1, cv2.LINE_AA, shift=2)
    spf = sp_.astype(np.float32)[..., None] / 255
    (ex, ey), (ea, eb), eang = cv2.fitEllipse(p.astype(np.float32))
    ca, sa = math.cos(math.radians(eang)), math.sin(math.radians(eang))
    dx, dy = XX - ex, YY - ey
    xr = (dx * ca + dy * sa) / (ea / 2 + 1e-3); yr = (-dx * sa + dy * ca) / (eb / 2 + 1e-3)
    rr = np.sqrt(xr * xr + yr * yr); th_ = np.arctan2(yr, xr)
    swirl = (0.5 + 0.5 * np.cos(3 * th_ + 9 * rr - t * 5.0)) ** 2
    molten = (np.clip(1 - rr, 0, 1) ** 1.2 * (0.35 + 0.65 * swirl))[..., None] * np.array([1.0, 0.55, 0.12], np.float32) * 1.3
    img = img * (1 - mf * 0.97) + mf * (molten * glow + spf * np.array([0.25, 0.14, 0.04], np.float32))
    # its light spills on the glossy floor around the mouth
    halo = np.exp(-np.clip(rr - 1, 0, None) / 0.5) * (rr > 1)
    img = img + halo[..., None] * np.array([0.35, 0.16, 0.03], np.float32) * glow
    return img + rimf * np.array([1.0, 0.7, 0.3], np.float32) * 0.9 * glow


def present_at(t):
    return np.clip((t - (ARRIVE - FLY)) / FLY, 0, 1)


def flash_ripple(t, lo=0.2, tau=0.7, v=2.4):
    """each measured onset strikes one shard; the flash runs outward across the body as a ripple."""
    f = np.zeros(NS)
    m = (ON_T <= t) & (ON_T > t - 2.0) & (ON_S >= lo)
    ref = local_strength(t)
    for tk, sk in zip(ON_T[m], ON_S[m]):
        s0 = int(tk * 1000) % NS
        dt = t - tk
        d = MODEL.dist[s0]
        f += (sk / ref) * np.exp(-((d - v * dt) / 0.18) ** 2) * math.exp(-dt / tau)
    return np.clip(f, 0, 2.5)


HOUSES = [(x, z, 0.16 + 0.05 * ((i * 7) % 3), ((i * 37) % 11) * 0.3)
          for i, (x, z) in enumerate([(a * 0.62 + 0.21 * (b % 2), b * 0.62) for a in range(-7, 8) for b in range(-5, 6)])
          if abs(z) > 0.45 or abs(x) > 2.6]


def ember_layer(t, gain, seed=11, n=260, area=(200, 1080, 150, 660)):
    img = np.zeros((H, W), np.float32)
    if gain <= 0.01: return img
    r = np.random.default_rng(seed)
    bx = r.uniform(area[0], area[1], n); by = r.uniform(area[2], area[3], n)
    born = r.uniform(0, 5, n); life = r.uniform(1.5, 4.5, n)
    vx = r.normal(-12, 18, n); vy = r.uniform(-80, -25, n)
    a = (t - born) % 5.0
    alive = a < life
    x = (bx + vx * a + 10 * np.sin(a * 2.1 + np.arange(n))).astype(int); y = (by + vy * a).astype(int)
    ok = alive & (x > 1) & (x < W - 2) & (y > 1) & (y < H - 2)
    v = (1 - a / life) ** 1.5
    for xi, yi, vi in zip(x[ok], y[ok], v[ok]):
        img[yi:yi + 2, xi:xi + 2] += vi
    return cv2.GaussianBlur(img, (0, 0), 0.8) * gain


def speed_lines(t, gain, seed=3):
    img = np.zeros((H, W), np.float32)
    if gain <= 0.01: return img
    r = np.random.default_rng(seed)
    n = 70
    ys = r.uniform(30, H - 30, n); sp = r.uniform(900, 3000, n); ln = r.uniform(120, 600, n)
    ph = r.uniform(0, 5000, n); br = r.uniform(0.25, 1.0, n)
    for i in range(n):
        x = int(W + 800 - ((ph[i] + sp[i] * t) % (W + 1600)))
        a, b = max(0, x), min(W, x + int(ln[i]))
        if b <= a: continue
        yy = int(ys[i])
        img[yy:yy + 2, a:b] += br[i] * np.linspace(1, 0, x + int(ln[i]) - x)[a - x:b - x]
    return img * gain


def calf_scene(t, sp, u, ts):
    """the 3-D calf shot."""
    cam_ = sp.get('cam', {})
    ue = ease(u) if sp.get('ease', True) else u
    yaw = lerp(*cam_.get('yaw', (0.6, 0.9)), ue); pitch = lerp(*cam_.get('pitch', (0.08, 0.08)), ue)
    dist = lerp(*cam_.get('dist', (5.0, 4.6)), ue); tgt = np.array(lerp(*cam_.get('tgt', ((0.2, 1.1, 0), (0.2, 1.1, 0))), ue))
    fl = cam_.get('f', 1.25)
    # camera kick on strong onsets
    kick = accent(t, 0.1) * sp.get('kick', 0.04)
    pitch += kick * 0.5
    # calf(s)
    walk_v = sp.get('walk', 0.0)          # world units / s
    gait = sp.get('gait', 1.0 if walk_v else 0.0)
    phase = ts * (walk_v / 1.25 if walk_v else 0) + sp.get('phase', 0.0)
    pose = dict(walk=phase, gait=gait, head_dip=sp.get('dip', 0.0), rear=lerp(*sp.get('rear', (0, 0)), ease(u)),
                breathe=math.sin(t * 1.3), tail=t * 2.0)
    head = sp.get('heading', 0.0)          # calf yaw (0: faces +x / screen right in the side view)
    fwd = np.array([math.cos(head), 0, -math.sin(head)])
    base = np.array(sp.get('pos', (0, 0, 0)), float) + fwd * walk_v * ts
    tgt = tgt + (base if sp.get('track', True) else 0)
    cam = C3.orbit(yaw, pitch, dist, tgt)
    # shard state
    present = None; heat = sp.get('heat', 0.0); explode = 0.0
    if sp.get('build'):
        present = present_at(t)
        heat = np.clip(1.15 * np.exp(-np.maximum(t - ARRIVE, 0) / 3.5), 0, 1.15) * (present > 0)
    if isinstance(heat, tuple): heat = lerp(heat[0], heat[1], u)
    if sp.get('cool'):
        heat = 0.3 + 0.75 * math.exp(-(t - DROP) / 7.0)
        heat = heat * (0.75 + 0.5 * MODEL.rnd[:, 3])
    if sp.get('ignite'):
        heat = heat + 1.2 * max(0.0, 1 - (t - IGN) / 1.4) * (t >= IGN)
    if sp.get('leave'):
        explode = np.clip((t - LEAVE) / 2.2, 0, 1.6) ** 1.1 * 2.2
    flash = flash_ripple(t, sp.get('flash_lo', 0.2)) * sp.get('flash', 0.0) if sp.get('flash') else None
    insts = []
    herd = sp.get('herd', 0)
    if herd:
        r = rng_of('herd', herd)
        k = 0
        for row in range(herd):
            for col in range(-row, row + 1):
                if k >= sp.get('herd_n', 9): break
                p = base + np.array([-row * 2.1 * math.cos(head) + col * 1.2 * math.sin(head), 0,
                                     row * 2.1 * math.sin(head) + col * 1.5 * math.cos(head)])
                p = p + np.array([r.uniform(-0.3, 0.3), 0, r.uniform(-0.25, 0.25)])
                insts.append(C3.Instance(p, head + r.uniform(-0.08, 0.08), 1.0,
                                         dict(pose, walk=phase + r.uniform(0, 1)), heat=heat, flash=flash))
                k += 1
    else:
        off = spin = hide = None
        if sp.get('fall'):
            off, spin, hide = fall_state(t)
            if sp.get('fall') == 'gone': hide = np.ones(NS, bool)
        insts.append(C3.Instance(base, head, sp.get('scale', 1.0), pose, explode=explode, present=present,
                                 heat=heat, flash=flash, offset=off, spin=spin, hide=hide))
    # environment (what the shards reflect)
    env = None
    if sp.get('env'):
        e = sframe(sp['env'], sp.get('env_ct', 0.0) + ts)
        env = cv2.resize(sharpen(gold(e, sp.get('env_keep', 0.3), auto=True), 0.6), sp.get('env_res', (320, 180)))
    houses = HOUSES if sp.get('houses') else ()
    L = sp.get('light', (0.4, -0.8, 0.6))
    rgb, a, _ = C3.render(MODEL, insts, cam, W, H, env=env, light=L, f=fl, houses=houses,
                          spec_gain=sp.get('spec', 1.0) * (0.8 + 1.3 * accent(t, 0.18)),
                          env_gain=sp.get('env_gain', 1.0), base_gain=sp.get('base', 1.0))
    # background
    bgk = sp.get('bg', 'void')
    if bgk == 'mosaic':
        bg = mosaic(t, sp['bgsp'], u, ts) * sp.get('bg_gain', 0.4)
    elif bgk == 'plate':
        bg = plate(t, sp['bgsp'], u, ts) * sp.get('bg_gain', 0.8)
    elif bgk == 'smash':
        bg = smash_bg(t, dict(sp['bgsp'], _tb=sp['_tb'], _te=sp['te']), u, ts) * sp.get('bg_gain', 0.9)
    elif bgk == 'fire':
        bg = mosaic(t, dict(src=sp.get('bgsrc', 'gold_pour'), n=9, seed=4, refr=24, keep=0.4), u, ts)
        bg = cv2.GaussianBlur(bg, (0, 0), 3) * sp.get('bg_gain', 0.45)
    else:
        bg = np.zeros((H, W, 3), np.float32)
    # glossy black floor: horizon glow + reflection + contact shadow
    hz = sp.get('floor', 0.62)
    glow = np.exp(-((YY - H * hz) / (H * 0.22)) ** 2)[..., None] * np.array([0.10, 0.04, 0.008], np.float32)
    bg = bg + glow * sp.get('glow', 1.0)
    if sp.get('drain'):
        bg = draw_drain(bg, cam, fl, base + DRAIN_MOUTH, t, glow=sp.get('drain_glow', 1.0))
    if sp.get('reflect', True) and bgk not in ('mosaic', 'plate', 'smash'):
        fr, fa = C3.floor_reflection(MODEL, insts, cam, W, H, env=env, light=L, f=fl, houses=houses)
        bg = bg * (1 - 0.6 * fa[..., None]) + fr * 0.33
    if sp.get('embers', 0):
        bg += ember_layer(t, sp['embers'])[..., None] * np.array([1.0, 0.5, 0.12], np.float32)
    if sp.get('lines', 0):
        g = sp['lines'] * (0.5 * rms_at(t) + 0.6 * accent(t, 0.15))
        bg += speed_lines(t, g)[..., None] * np.array([1.0, 0.78, 0.4], np.float32)
    img = bg * (1 - a[..., None]) + rgb
    return img, a


# =============================================================================================== the cast (Oracle, frog, hands, sink, chair)
def heat_of(t):
    return float(np.interp(t, [0, 37, 79, 103, 131, 145, 175, 195, 256], [0.06, 0.12, 0.3, 0.48, 0.62, 0.74, 0.9, 1.0, 1.0]))


def notch(t, a, b, n0, n1):
    """the burner turned up one click per strong onset between a and b"""
    m = (ON_T >= a) & (ON_T <= min(t, b)) & (ON_S >= 0.3)
    k = int(m.sum())
    return n0 + (n1 - n0) * min(1.0, k / 4.0)


def _cv(bg):
    return CA.Canvas(W, H, bg=bg)


def lens_masks(parts, view):
    """one AA mask per lens (the opaque gold lenses of the cast Oracle)."""
    out = []
    for p in parts:
        if p.name.startswith('lens') and 'shadow' not in p.name:
            m = np.zeros((H, W), np.uint8)
            for q in CA._px(p.geom, view):
                cv2.fillPoly(m, [np.round(np.asarray(q) * 4).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=2)
            if m.any(): out.append(m.astype(np.float32) / 255.0)
    return out


def calf_thumb(t, yaw, dist=5.2, heat=0.0, env='gold_pour', bgk='void'):
    img, a = calf_scene(t, dict(cam=dict(yaw=(yaw, yaw), dist=(dist, dist), pitch=(0.05, 0.05)), env=env, reflect=False,
                                heat=heat, glow=0.4), 0.0, 0.0)
    return img


def lens_content(t, kind, env, u, ts):
    """what the Oracle's lenses hold: a different revelation each time he appears."""
    if kind == 'herd':
        img, _ = calf_scene(t, dict(cam=cam((0.5, 0.5), (0.05, 0.05), (8.0, 8.0)), walk=2.4, gait=1.5, herd=3, herd_n=9,
                                    heading=-0.5, env=env, reflect=False, glow=0.4), 0.0, ts)
        return img
    if kind == 'houses':
        img, _ = calf_scene(t, dict(cam=cam((0.3, 0.3), (0.0, 0.0), (2.2, 2.2), ((-1.2, 0.35, 1.4), (-1.2, 0.35, 1.4)), f=0.85),
                                    walk=0.6, houses=True, env=env, reflect=False, glow=0.4), 0.0, ts)
        return img
    if kind == 'mos':
        return mosaic(t, dict(src=[env], n=10, seed=7, refr=8, dark=0.0), u, ts) * 0.9
    if kind == 'frog':
        cv = _cv(CA.bg_glow(W, H, inner='#5a2606', outer='#040201'))
        CA.render(cv, CA.frog(t, heat=heat_of(t), pot='glass'), 'cutout', CA.fit((150, 160, 850, 900), W, H), t=t)
        return gold(np.clip(cv.rgb, 0, 1), 0.5, 1.15)
    return calf_thumb(t, 0.9 + 0.5 * math.sin(t * 0.7), 5.4, 0.25, env)


# ----------------------------------------------------------------------------------------------- the Oracle, staged (v4)
LENS_GOLD = np.array([0.62, 0.36, 0.06], np.float32)
STAGES = {
    # push: the one push-in (bridge, 51 s): from below, into the lenses
    'push': dict(low=1.0, yaw=(0.3, 0.12), roll=0.05, brow=22, lean=0.0, view=((1.0, 0.0, 0.42), (1.75, 0.0, 0.30)), key=0.22,
                 keystone=0.08),
    # worm: a true worm's-eye -- chin and the underside of the glasses fill the top of the frame, the body a wall below
    'worm': dict(low=1.0, yaw=(0.22, 0.32), roll=0.12, brow=30, lean=0.3, view=((1.55, 0.0, 0.1), (1.68, 0.02, 0.08)), key=0.08,
                 keystone=0.45),
    # under: hard underlight, the face mostly black: only the grin, the chin and the lens glint read
    'under': dict(low=0.8, yaw=(0.38, 0.30), roll=-0.08, brow=26, lean=0.2, view=((1.25, 0.06, 0.2), (1.35, 0.06, 0.18)), key=0.03,
                  keystone=0.12),
    # tilt: 3/4, head tilted, one eyebrow cocked, leaning in from the edge of frame
    'tilt': dict(low=0.6, yaw=(0.45, 0.42), roll=0.22, brow=38, lean=0.45, view=((1.2, 0.13, 0.26), (1.3, 0.11, 0.24)), key=0.12,
                 keystone=0.1),
}


def oracle_shot(t, sp, u, ts):
    st = dict(STAGES[sp.get('stage', 'worm')]); st.update(sp.get('over', {}))
    side = sp.get('side', 1)
    acc = accent(t, 0.22)
    fl = min(1.0, 1.4 * acc)
    yawv = side * lerp(*st['yaw'], ease(u))
    parts = CA.oracle(t, 'watch', lens='gold', menace=1.0, low=st['low'], brow_up=st['brow'], yaw=yawv, roll=side * st['roll'],
                      flare=0.0, lean=st['lean'])
    # view: (scale, x shift as a fraction of W, y so that the lens line sits at that fraction of H)
    (s0, x0, y0), (s1, x1, y1) = st['view']
    ue = ease(u) if sp.get('stage') == 'push' else u
    sc_, xs_, ys_ = lerp(s0, s1, ue), side * lerp(x0, x1, ue), lerp(y0, y1, ue)
    sc = sc_ * H / 720 * 0.85
    view = (sc, W * (0.5 + xs_) - sc * 590, H * ys_ - sc * 470)
    cv = _cv(np.zeros((H, W, 3), np.float32))
    CA.render(cv, parts, 'cutout', view, t=t)
    base = gold(np.clip(cv.rgb, 0, 1) * 0.8, 0.04, 1.35)
    lms = lens_masks(parts, view)
    # hard underlight: a pool from below on the chin and the grin; everything above the mouth drops to black
    mo = [p for p in parts if p.name in ('mouth', 'chin')]
    pts = np.concatenate([np.concatenate([np.asarray(q).reshape(-1, 2) for q in CA._px(p.geom, view)]) for p in mo])
    mx, my = pts[:, 0].mean(), pts[:, 1].max()
    rad = 0.55 * sc * 260
    d = YY - my
    band = np.where(d < 0, np.exp(-(d / (0.9 * rad)) ** 2), np.exp(-(d / (1.6 * rad)) ** 2))
    light = st['key'] + 1.05 * band * np.exp(-((XX - mx) / (rad * 1.6)) ** 2)
    img = base * light[..., None]
    # rim of cold gold along the jaw/ear edge (the calf's light from the side)
    alpha = np.clip(cv.rgb.max(2) * 4, 0, 1)
    rim = np.clip(alpha - np.roll(alpha, -side * 7, axis=1), 0, 1)
    img += cv2.GaussianBlur(rim, (0, 0), 1.5)[..., None] * np.array([1.0, 0.62, 0.2], np.float32) * 0.45
    if lms:   # opaque GOLD lenses: a gold mirror holding the scene; they blow to white on the downbeat
        th = lens_content(t, sp.get('lens', 'calf'), sp.get('env', 'gold_pour'), u, ts)
        white = float(np.clip(acc * sp.get('flare_k', 1.0) * 1.5 - 0.35, 0, 1))
        for lm in lms:
            ys, xs = np.nonzero(lm > 0.5)
            if len(xs) == 0: continue
            lx0, lx1, ly0, ly1 = xs.min(), xs.max(), ys.min(), ys.max()
            k = (lx1 - lx0) / (W * 0.55)
            M = np.float32([[k, 0, (lx0 + lx1) / 2 - k * W / 2], [0, k, (ly0 + ly1) / 2 - k * H / 2 + 0.05 * (ly1 - ly0)]])
            tw = cv2.warpAffine(th, M, (W, H))
            twl = tw.mean(2, keepdims=True)
            streak = np.clip(1 - np.abs((XX - lx0) / max(1, lx1 - lx0) - 0.3 - 0.4 * (YY - ly0) / max(1, ly1 - ly0)) * 8, 0, 1)
            lens = LENS_GOLD * (0.55 + 1.6 * twl) + tw * 0.9 + streak[..., None] * np.array([1.0, 0.85, 0.5], np.float32) * 0.45
            lens = lens * (1 - white) + white * np.array([1.6, 1.5, 1.3], np.float32)
            img = img * (1 - lm[..., None]) + lens * lm[..., None]
        if white > 0:   # the flare spills past the frames
            allm = np.clip(sum(lms), 0, 1)
            sm = cv2.GaussianBlur(cv2.resize(allm, (W // 8, H // 8)), (0, 0), 4)
            img += cv2.resize(sm, (W, H))[..., None] * np.array([1.0, 0.85, 0.55], np.float32) * 1.4 * white
    # worm's-eye keystone: the bottom of frame is nearer the lens than the top
    ks = st.get('keystone', 0.0)
    if ks > 0:
        src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        dst = np.float32([[W * ks * 0.5, -H * 0.02], [W * (1 - ks * 0.5), -H * 0.02], [W * (1 + ks * 0.35), H * 1.04], [-W * ks * 0.35, H * 1.04]])
        img = cv2.warpPerspective(img, cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_LINEAR)
    return img


def cast_scene(t, sp, u, ts):
    fn = sp['fn']
    keep = sp.get('keep', 0.3)
    glow_bg = CA.bg_glow(W, H, inner=sp.get('inner', '#5a2606'), outer='#040201', cx=sp.get('gx', 0.5), cy=sp.get('gy', 0.75), r=0.85)
    if fn == 'oracle':
        return oracle_shot(t, sp, u, ts)
    if fn == 'burner':
        turn = notch(t, sp['a'], sp['b'], *sp.get('notch', (0.3, 0.8)))
        cv = _cv(glow_bg)
        bx = lerp(sp.get('box0', CA.BURNER_BOX), sp.get('box1', (280, 760, 1120, 1260)), ease(u))
        CA.render(cv, CA.oracle_burner(t, turn=turn, heat=heat_of(t)), 'cutout', CA.fit(bx, W, H), t=t)
        return gold(np.clip(cv.rgb, 0, 1), 0.42, 1.2)
    if fn == 'frog':
        h = heat_of(t) if 'heat' not in sp else lerp(*sp['heat'], u)
        cv = _cv(glow_bg)
        bx = lerp(*sp.get('box', ((90, 140, 910, 960), (210, 200, 790, 700))), ease(u))
        CA.render(cv, CA.frog(t, heat=h, pot=sp.get('pot', 'glass')), 'cutout', CA.fit(bx, W, H), t=t)
        return gold(np.clip(cv.rgb, 0, 1), sp.get('keep', 0.5), 1.15)
    if fn == 'stroke':
        cv = _cv(glow_bg)
        CA.render(cv, CA.oracle_stroke_lid(t, heat=heat_of(t)), 'cutout', CA.fit(lerp(CA.STROKE_BOX, (240, 160, 1040, 760), ease(u) * 0.6), W, H), t=t)
        return gold(np.clip(cv.rgb, 0, 1), 0.45, 1.2)
    if fn == 'wall':
        cv = _cv(np.zeros((H, W, 3), np.float32))
        nw = 6
        if sp.get('fold'):
            m = (ON_T >= sp['ts'] + 0.2) & (ON_T <= t) & (ON_S >= 0.35)
            nw = max(0, int(round(6 * (1 - ease(u)))) - int(m.sum()))
        CA.render_shadow_wall(cv, t, grow=lerp(*sp.get('grow', (0.2, 0.8)), ease(u)), glint=min(1.0, 1.3 * accent(t, 0.25)), workers=nw)
        if sp.get('fold'):   # the newspaper's shadow, held up in his shadow-hands, folds shut
            f = ease(u)
            pw = lerp(980, 260, f)
            npp = CA.newspaper(1150 - 0.5 * pw * 0, 520, pw, 520, rot=-0.08 - 0.2 * f, folded=True, name='snp')
            CA.cast_shadow(cv, npp, CA.fit(CA.SHADOW_BOX, W, H, 0.0), k=0.8, blur=3.0, t=t)
        img = gold(np.clip(cv.rgb, 0, 1), 0.12, 1.3)
        # the calf's light from off-frame left
        img *= (0.5 + 0.7 * np.exp(-((XX - 0) / (W * 0.7)) ** 2))[..., None]
        return img
    if fn == 'desk':
        # his back at the window, off-centre left; the blazing idol fills the right half of the glass
        parts = CA.oracle_desk(t, pose=sp.get('pose', 'coke'), turn=sp.get('turn', 0.0))
        man_names = ('m_', 'chair', 'tuft', 'arm', 'cuff', 'hcan', 'cfist', 'np', 'fist')
        dxm = sp.get('dx', -300)
        for p in parts:
            if p.name.startswith(man_names) and p.geom is not None:
                p.geom = [CA.T(g, dxm, 0) for g in p.geom] if isinstance(p.geom, list) else CA.T(p.geom, dxm, 0)
        view = CA.fit(lerp((420, 60, 1500, 660), (520, 110, 1400, 605), ease(u)), W, H, 0.0)
        cv = _cv(CA.bg_glow(W, H, inner='#ffffff', outer='#ffffff'))
        CA.render(cv, parts, 'silhouette', view, t=t, opts={'rim_light': 0.0})
        lum = np.clip(cv.rgb.mean(2), 0, 1)
        win = np.clip((lum - 0.35) / 0.5, 0, 1)
        man = _cv(np.ones((H, W, 3), np.float32))
        CA.render(man, [p for p in parts if p.name.startswith(man_names)], 'silhouette', view, t=t, pal={'ink': '#000000'},
                  opts={'rim_light': 0.0})
        mm = 1 - np.clip(man.rgb.mean(2), 0, 1)
        sc, _ = calf_scene(t, dict(cam=dict(yaw=(1.25, 0.95), dist=(4.0, 3.7), pitch=(-0.1, -0.06), f=1.15,
                                            tgt=((-0.9, 1.35, 0), (-0.9, 1.4, 0))),
                                   env=sp.get('env', 'gold_pour'), bg='fire', bgsrc='foundry', bg_gain=0.6,
                                   walk=0.0, embers=0.7, heat=sp.get('heat', 0.0)), u, ts)
        spill = cv2.GaussianBlur(cv2.resize(sc, (W // 8, H // 8)), (0, 0), 6)
        img = sc * win[..., None] + cv2.resize(spill, (W, H)) * 0.22 * (1 - win[..., None])
        # rim light from the window on his head, ear, glasses arm, shoulder (the side toward the idol)
        rim = np.clip(mm - np.roll(mm, 6, axis=1), 0, 1) + 0.6 * np.clip(mm - np.roll(mm, 4, axis=0), 0, 1)
        rim = cv2.GaussianBlur(rim, (0, 0), 1.3) * (0.7 + 0.8 * accent(t, 0.25))
        img = img * (1 - 0.92 * mm[..., None]) + rim[..., None] * np.array([1.0, 0.72, 0.32], np.float32) * 1.3
        return img
    if fn == 'back':
        # the back of HIS head, huge in the foreground: glasses arms and lens rims catching the idol's glow, white
        # wisps rim-lit, a Cherry Coke can raised in his fist; the idol tiny and far away, cooling
        sc, _ = calf_scene(t, sp['calf'], u, ts)
        parts = CA.oracle_back(t, turn=0.15 * math.sin(t * 0.4))
        hx, hy = sp.get('can_at', (870, 500))
        cs = 0.5; rot = -0.3 - 0.12 * math.sin(t * 0.8)
        sc = cv2.warpAffine(sc, np.float32([[1, 0, sp.get('calf_dx', 0.2) * W], [0, 1, 0]]), (W, H))
        can = CA.cherry_can(hx, hy - 30, cs, rot=rot, name='bcan', drops=False)
        arm = [CA.S('barm', np.array([(680, 900), (740, 800), (hx + 20, hy + 150), (hx + 10, hy + 70)]), 'suit', (80, 72, 64, 56))]
        fist = CA._fist(hx + 4, hy + 30, 1.0, 1, name='bfist', over_edge=False, rot=rot - 1.5708)
        allp = parts + arm + can + fist
        b0, b1 = sp.get('box', ((140, 100, 1060, 620), (210, 130, 1090, 625)))
        view = CA.fit(lerp(b0, b1, ease(u)), W, H, 0.0)
        def mask_of(ps):
            c = _cv(np.ones((H, W, 3), np.float32))
            CA.render(c, ps, 'silhouette', view, t=t, pal={'ink': '#000000'}, opts={'rim_light': 0.0})
            return 1 - np.clip(c.rgb.mean(2), 0, 1)
        m = mask_of(allp)
        lit = mask_of([p for p in parts if p.name.startswith(('crownw', 'strand'))])          # the white wisps on the crown
        ears = mask_of([p for p in parts if p.name.startswith(('ear-', 'ear1', 'puff'))])
        frames = mask_of([p for p in parts if p.name.startswith('frame')])
        canm = mask_of(can)
        glow = 0.6 + 0.9 * accent(t, 0.3)
        col = np.array([1.0, 0.62, 0.2], np.float32)
        rim = np.clip(m - np.roll(m, 5, axis=1), 0, 1) + 0.5 * np.clip(m - np.roll(m, 4, axis=0), 0, 1)
        img = sc * (1 - m[..., None])
        img += cv2.GaussianBlur(rim, (0, 0), 1.2)[..., None] * col * 0.9 * glow
        img += lit[..., None] * np.array([1.0, 0.86, 0.62], np.float32) * 0.75 * glow           # white wisps + arms catch it
        img += np.clip(ears - np.roll(ears, 5, axis=1), 0, 1)[..., None] * col * 0.7 * glow              # ears + fringe rim
        fe = np.clip(frames - cv2.erode(frames, np.ones((5, 5), np.uint8)), 0, 1)
        img += fe[..., None] * col * 0.45 * glow                                                   # lens rims
        ce = np.clip(canm - np.roll(canm, 6, axis=1), 0, 1)
        img += cv2.GaussianBlur(ce, (0, 0), 1.0)[..., None] * np.array([1.0, 0.35, 0.18], np.float32) * 1.2 * glow   # the can's red edge
        return img
    if fn == 'can':
        cv = _cv(glow_bg)
        lift = 0.5 + 0.5 * math.sin(ts * 1.8 - 1.2)
        crush = sp.get('crush')
        if crush:   # the second time: the fist closes and the can buckles, a dent per onset
            m = (ON_T >= sp['ts']) & (ON_T <= t) & (ON_S >= 0.3)
            k = min(1.0, 0.15 + 0.22 * m.sum() + 0.3 * u)
            parts = CA.oracle_hand_can(t, lift=0.0, tilt=0.3, squeeze=1.0)
            for p in parts:
                if p.name.startswith('can') and p.geom is not None:
                    def pinch(g, k=k):
                        g = np.asarray(g, float).copy()
                        wy = np.exp(-((g[:, 1] - 520) / 120) ** 2)
                        g[:, 0] = 520 + (g[:, 0] - 520) * (1 - 0.6 * k * wy) + 40 * k * np.sin(g[:, 1] / 37.0) * wy
                        g[:, 1] = 540 + (g[:, 1] - 540) * (1 - 0.18 * k)
                        return g
                    p.geom = [pinch(g) for g in p.geom] if isinstance(p.geom, list) else pinch(p.geom)
            bx = lerp((60, 60, 1260, 980), (160, 120, 1160, 920), ease(u))
            CA.render(cv, parts, 'cutout', CA.fit(bx, W, H), t=t)
            img = gold(np.clip(cv.rgb, 0, 1), 0.5, 1.3)
            return img * (0.35 + 0.9 * np.exp(-((YY - H) / (H * 0.7)) ** 2))[..., None]
        CA.render(cv, CA.oracle_hand_can(t, lift=lift, squeeze=min(1, accent(t, 0.3))), 'cutout',
                  CA.fit(lerp(CA.HAND_BOX, (380, 300, 980, 700), ease(u)), W, H), t=t)
        return gold(np.clip(cv.rgb, 0, 1), 0.5, 1.2)
    if fn == 'palm':
        cv = _cv(glow_bg)
        if sp.get('drain'):
            CA.render(cv, CA.sink(t, swirl=2.5 + 2 * u, level=lerp(0.6, 0.0, u), things=('coin', 'coin', 'frog'), speed=3.0),
                      'cutout', CA.fit(CA.SINK_BOX, W, H, 0.0), t=t)
            cv.rgb *= 0.55
        CA.render(cv, CA.coins_to_palm(t, k=lerp(*sp.get('kk', (0.1, 1.0)), u), close=lerp(*sp.get('close', (0, 0.9)), ease(u))),
                  'cutout', CA.fit(CA.PALM_BOX, W, H), t=t)
        return gold(np.clip(cv.rgb, 0, 1), 0.4, 1.2)
    if fn == 'widow':
        cv = _cv(glow_bg)
        CA.render(cv, CA.widows_coins(t, offer=lerp(*sp.get('offer', (0.0, 0.6)), u), drop=lerp(*sp.get('drop', (0, 0)), u)),
                  'cutout', CA.fit(lerp(CA.COINS_BOX, (260, 420, 860, 780), ease(u) * 0.6), W, H), t=t)
        return gold(np.clip(cv.rgb, 0, 1), 0.45, 1.2)
    if fn == 'sink':
        cv = _cv(np.zeros((H, W, 3), np.float32) + 0.02)
        CA.render(cv, CA.sink(t, swirl=1.0 + 2 * u, level=lerp(*sp.get('level', (1.0, 0.5)), u),
                              things=sp.get('things', ('coin', 'coin', 'frog')), speed=sp.get('speed', 1.5)),
                  'cutout', CA.fit(lerp(CA.SINK_BOX, (240, 160, 760, 640), ease(u)), W, H), t=t)
        return gold(np.clip(cv.rgb, 0, 1), 0.25, 1.3)
    if fn == 'chair':
        cv = _cv(CA.bg_glow(W, H, inner='#ffb040', outer='#3a0c02', cx=0.5, cy=0.55, r=0.8))
        CA.render(cv, CA.empty_chair(t, rock=sp.get('rock', 1.0), decay=0.0, props=True), 'silhouette',
                  CA.fit(lerp(CA.CHAIR_BOX, (200, 160, 920, 960), ease(u)), W, H), t=t)
        return gold(np.clip(cv.rgb, 0, 1), 0.5, 1.2)
    raise ValueError(fn)


# =============================================================================================== shot specs
def CALF(**kw): return dict(k='calf', **kw)
def MOS(src, **kw): return dict(k='mos', src=src, **kw)
def CAST(fn, **kw): return dict(k='cast', fn=fn, **kw)


def cam(yaw, pitch=(0.08, 0.08), dist=(5.0, 4.6), tgt=((0.2, 1.1, 0), (0.2, 1.1, 0)), f=1.25):
    return dict(yaw=yaw, pitch=pitch, dist=dist, tgt=tgt, f=f)


B = dict(build=True, embers=0.8, glow=1.2)          # act I build state
SIDE = 1.5708
# ------------------------------------------------------------------------------ the film
# scenes: (t0, t1, [shots]) -- inside a scene the cuts sit on the strongest onsets nearest equal divisions.
def PL(src, tone='gold', **kw): return dict(k='plate', src=src, tone=tone, **kw)
def ASHP(src, **kw): return dict(k='plate', src=src, tone='ash', **kw)


def INSIDE(env, **kw):
    """the brand / market plate refracted INSIDE the idol's shards (not behind it): big calf on black."""
    d = dict(env=env, env_gain=1.9, base=0.45, env_res=(640, 360), env_keep=0.45, spec=0.7, glow=0.6, reflect=True)
    d.update(kw)
    return CALF(**d)


def SMASH(a, b, cam_=None, **kw):
    """the idol charges through a pane of plate a: it bursts on the onset and plate b is behind it."""
    d = dict(cam=cam_ or cam((0.0, 0.0), (0.02, 0.0), (6.5, 3.4), ((0, 1.0, 0), (0, 1.1, 0))), walk=2.4, gait=1.4, dip=0.5,
             heading=-SIDE, env=b, bg='smash', bgsp=dict(a=a, b=b), bg_gain=0.85, lines=0.7, kick=0.15, spec=1.3)
    d.update(kw)
    return CALF(**d)


def HERO(c=None, **kw):
    """THE RECKONING: the idol lit clean against black, shards peeling off on the onsets and falling into the drain."""
    d = dict(cam=c, fall=True, drain=True, env='bars', bg='void', glow=0.7, base=1.6, spec=1.7, embers=0.5, heat=0.3,
             light=(0.35, 0.75, 0.55), kick=0.06, ease=True, env_gain=0.8)
    d.update(kw)
    return CALF(**d)


SCENES = [
    # ====== ACT I  THE OFFERING (0 - 37.9): the people's gold goes into the fire; the idol assembles from the hooves up
    (0.0, 4.35, [CALF(cam=cam((0.9, 1.25), (0.02, 0.06), (2.4, 2.1), ((0.5, 0.35, 0), (0.5, 0.5, 0))), env='gold_pour', **B),
                 MOS(['gold_pour'], n=9, seed=3, refr=10, push=0.1, crack=(2.3, 3.6))]),
    (4.35, 13.4, [CAST('widow', offer=(0.0, 0.7)),
                  PL('coin_hand', push=0.1),
                  CALF(cam=cam((2.2, 1.7), (0.15, 0.05), (3.6, 3.2), ((0.0, 0.5, 0), (0.0, 0.6, 0))), env='coin_fall', **B),
                  ASHP('timeclock', push=0.08),
                  PL('silver_pour', push=0.08, crack=4),
                  CALF(cam=cam((0.4, 0.9), (-0.05, 0.02), (3.4, 3.0), ((-0.4, 0.6, 0), (0.2, 0.8, 0))), env='silver_pour', **B)]),
    (13.4, 24.3, [ASHP('gate', push=0.06, pan=((-0.5, 0), (0.5, 0))),
                  MOS(['coin_fall'], n=14, seed=11, refr=12, eye=0.3, dark=0.04),
                  CALF(cam=cam((SIDE, SIDE - 0.4), (0.1, 0.12), (4.4, 4.0)), env='gold_pour', **B),
                  PL('foundry', push=0.12),
                  MOS(['desks', 'coin_hand'], n=16, seed=13, refr=12, dark=0.04),
                  CALF(cam=cam((3.6, 3.1), (0.2, 0.12), (4.2, 3.8)), env='coin_fall', **B)]),
    (24.3, 31.3, [CAST('frog', heat=(0.08, 0.12), box=((90, 140, 910, 960), (200, 160, 800, 760))),
                  PL('saucepan', push=0.08),
                  CALF(cam=cam((0.2, 0.7), (0.3, 0.18), (4.6, 4.2)), env='silver_pour', **B),
                  ASHP('driver', push=0.1)]),
    (31.3, 37.895, [PL('burner_knob', push=0.14, keep=0.35),
                    CALF(cam=cam((2.6, 2.0), (0.0, 0.1), (3.8, 4.4)), env='gold_pour', **B),
                    MOS(['gold_pour', 'line'], n=16, seed=17, refr=12, dark=0.04),
                    CALF(cam=cam((1.2, 0.9), (-0.06, 0.02), (4.8, 4.0), ((0.2, 1.0, 0), (0.6, 1.3, 0))), env='gold_pour', **B)]),
    # ====== ACT II  THE IDOL TURNS (37.9 - 55.4): complete; it turns on its plinth; the money, clean and full frame
    (37.895, 50.968, [CALF(cam=cam((0.0, 1.6), (0.25, 0.08), (6.0, 4.8)), env='bars', bg='fire', bgsrc='gold_pour', ignite=False,
                           heat=(0.9, 0.0), embers=0.6, spec=1.4),
                      PL('bars', push=0.1, lift=0.08, keep=0.2),
                      CALF(cam=cam((1.6, 3.0), (0.05, 0.12), (4.6, 4.2)), env='vault', spec=1.3, embers=0.4),
                      PL('vault', push=0.08, lift=0.06),
                      CALF(cam=cam((3.0, 4.4), (0.18, 0.04), (4.2, 3.6), ((0.6, 1.4, 0), (1.0, 1.6, 0))), env='bar_cart', spec=1.5),
                      PL('bar_cart', push=0.08, lift=0.06),
                      PL('hundreds', push=0.12, lift=0.08, keep=0.2),
                      CALF(cam=cam((4.4, 5.6), (-0.08, 0.1), (5.0, 4.4)), env='hundreds', spec=1.4, bg='fire', bgsrc='silver_pour'),
                      PL('silver_bin', push=0.08, lift=0.04),
                      PL('ingot_chest', push=0.1, keep=0.45),
                      CALF(cam=cam((5.6, 6.6), (0.02, 0.14), (3.4, 3.0), ((1.1, 1.6, 0), (1.25, 1.7, 0))), env='ingot_chest', spec=1.6)]),
    (50.968, 55.356, [CAST('oracle', stage='push', env='bars', lens='calf'),
                      CAST('oracle', stage='worm', env='hundreds', lens='calf')]),
    # ====== ACT III  THE MARKET DANCES (55.4 - 79): the idol WALKS -- the market inside its shards; it smashes through
    # the ads; each brand plate is clean and full frame; the floor gives way to the line
    (55.356, 66.2, [INSIDE('nyse', cam=cam((0.25, 0.0), (0.04, 0.06), (3.3, 3.0), ((0.4, 1.1, 0), (0.4, 1.1, 0))), walk=1.1, lines=0.4),
                    PL('amex', push=0.12, lift=0.05),
                    SMASH('floor', 'dq', ct=2.4),
                    INSIDE('chorus', cam=cam((SIDE - 0.2, SIDE - 0.05), (0.02, 0.05), (3.4, 3.1), ((0.3, 1.0, 0), (0.5, 1.0, 0))), walk=1.0),
                    PL('batteries', push=0.1, lift=0.04),
                    SMASH('coke_bill', 'coke_sign', cam_=cam((0.35, 0.2), (0.04, 0.0), (6.0, 3.6), ((0, 1.0, 0), (0, 1.1, 0))), ct=1.5),
                    ASHP('line', push=0.08)]),
    (66.2, 79.0, [PL('brokerage', push=0.1, tone='ash'),
                  SMASH('streamliner', 'freight'),
                  INSIDE('digits', cam=cam((-0.5, -0.2), (0.1, 0.04), (3.0, 2.8), ((0.4, 1.2, 0), (0.5, 1.2, 0))), walk=1.2, env_keep=0.6),
                  PL('chocolate', push=0.12, keep=0.45),
                  ASHP('desks', push=0.06, pan=((0.5, 0), (-0.5, 0))),
                  SMASH('burger', 'jewels', cam_=cam((-0.3, -0.1), (0.03, 0.0), (6.0, 3.4), ((0, 1.0, 0), (0, 1.1, 0)))),
                  INSIDE('jewels', cam=cam((0.0, 0.0), (0.06, 0.02), (4.4, 3.4), ((0, 1.1, 0), (0, 1.2, 0))), walk=1.4, heading=-SIDE, dip=0.3,
                         lines=0.6),
                  PL('watches', push=0.12, lift=0.05)]),
    # ====== ACT III-b  THE WATCHER (79 - 103.4): POV turns to his room: shadow, window, can, burner, palm
    (79.0, 91.4, [CAST('wall', grow=(0.1, 0.7)),
                  ASHP('bank_walk', push=0.06),
                  CAST('desk', pose='coke', env='hundreds'),
                  ASHP('clerks', push=0.08),
                  CAST('can'),
                  PL('banquet_hall', push=0.1, lift=0.06),
                  CAST('burner', a=86.0, b=91.4, notch=(0.25, 0.45)),
                  CAST('frog', box=((150, 160, 850, 900), (220, 220, 780, 640)))]),
    (91.4, 103.352, [ASHP('desks', push=0.08, zoom=1.2, pan=((-0.6, 0.3), (0.6, 0.3))),
                     PL('banquet_table', push=0.1, keep=0.45),
                     CALF(cam=cam((0.9, 1.3), (0.1, 0.05), (5.0, 4.4)), walk=0.9, env='banquet_table', bg='fire', bgsrc='foundry'),
                     CAST('palm', kk=(0.05, 1.0), close=(0.0, 0.7)),
                     PL('rotary', push=0.1, keep=0.4, lift=0.05),
                     ASHP('gate', push=0.08, zoom=1.15),
                     CAST('oracle', stage='tilt', env='desks', lens='mos'),
                     CALF(cam=cam((2.4, 1.8), (0.05, 0.25), (4.6, 5.6)), walk=1.0, env='rotary', embers=0.5)]),
    # ====== ACT IV  THE GIANT (103.4 - 131.8): MIDPOINT -- the scale breaks: the idol towers over the little houses
    (103.352, 117.6, [CALF(cam=cam((0.25, 0.45), (-0.02, 0.05), (2.4, 2.1), ((-1.4, 0.3, 1.6), (-1.0, 0.45, 1.2)), f=0.85), walk=0.6,
                           houses=True, env='flood_boat', embers=0.5, kick=0.12, glow=1.4),
                      ASHP('flood_boat', push=0.08),
                      PL('conveyor', push=0.1, lift=0.05),
                      CALF(cam=cam((-0.9, -0.7), (-0.06, -0.02), (1.9, 1.7), ((1.6, 0.25, 0.8), (1.9, 0.3, 0.6)), f=0.8), walk=0.6,
                           houses=True, env='gate', kick=0.15),
                      CAST('stroke'),
                      ASHP('counting', push=0.08),
                      CALF(cam=cam((1.6, 1.2), (0.55, 0.45), (5.5, 5.0), ((0, 0.2, 0), (0.6, 0.3, 0)), f=1.0), walk=0.7,
                           houses=True, env='counting', embers=0.4),
                      MOS(['shovel', 'rail_gang'], n=14, seed=64, refr=12, dark=0.04)]),
    (117.6, 131.773, [CALF(cam=cam((0.0, 0.0), (-0.1, -0.08), (1.6, 1.3), ((2.0, 0.2, 0), (2.4, 0.22, 0)), f=0.75), walk=0.9,
                           heading=0.0, houses=True, env='ingot_racks', kick=0.2, track=False, pos=(-1.5, 0, 0)),
                      PL('ingot_racks', push=0.1, lift=0.05),
                      CAST('oracle', stage='worm', env='ingot_racks', lens='houses', side=-1),
                      ASHP('machines', push=0.1),
                      CALF(cam=cam((2.8, 3.4), (0.05, -0.04), (2.3, 2.0), ((-0.5, 0.4, -0.6), (0.2, 0.6, -0.4)), f=0.85), walk=0.8,
                           houses=True, env='machines', kick=0.15),
                      CAST('frog', box=((120, 140, 880, 940), (260, 220, 740, 620))),
                      PL('safe', push=0.12, tone='ash'),
                      CALF(cam=cam((0.6, 0.9), (0.2, 0.35), (3.0, 4.2), ((0, 0.8, 0), (0, 1.1, 0)), f=0.9), walk=0.6, houses=True,
                           env='safe', embers=0.8, lines=0.4)]),
    # ====== ACT V-a  THE HERD (131.8 - 144.8): the idol multiplies (the subsidiaries); luxury, lit; the lens flare
    (131.773, 140.504, [CALF(cam=cam((0.6, 0.4), (0.02, 0.06), (6.0, 5.0), ((0, 1.0, 0), (0, 1.0, 0))), walk=2.2, gait=1.4, heading=-0.6,
                             herd=3, herd_n=7, env='yacht', lines=0.9, embers=0.4, kick=0.08),
                        PL('yacht', push=0.1, lift=0.12, keep=0.3),
                        PL('limo', push=0.1, lift=0.14, zoom=1.15),
                        CALF(cam=cam((0.0, 0.0), (0.0, 0.03), (5.2, 4.6)), walk=2.6, gait=1.5, dip=0.5, heading=-SIDE, herd=3, herd_n=8,
                             env='limo', lines=1.0, kick=0.1),
                        PL('jet', push=0.1, lift=0.12),
                        PL('liner', push=0.12, lift=0.1)]),
    (140.504, 144.846, [CAST('oracle', stage='under', env='yacht', lens='herd'),
                        CALF(cam=cam((SIDE, SIDE), (0.02, 0.02), (6.5, 5.5)), walk=2.8, gait=1.6, dip=0.5, herd=3, herd_n=9,
                             env='gold_coins', lines=1.2, kick=0.1)]),
    # ====== ACT V  THE BOIL (144.8 - 201.7): everything at once, faster; the frog at full boil; the idol rears
    (144.846, 158.5, [CALF(cam=cam((0.0, 0.0), (0.02, -0.02), (5.0, 3.2), ((0, 1.0, 0), (0, 1.1, 0))), walk=2.6, gait=1.5, dip=0.6,
                           heading=-SIDE, env='gold_coins', lines=1.2, embers=0.6, kick=0.12),
                      PL('gold_coins', push=0.12, ct=1.2, lift=0.05),
                      CAST('burner', a=144.8, b=158.5, notch=(0.45, 0.7), box0=(280, 760, 1120, 1260), box1=(40, 120, 1160, 1260)),
                      MOS(['coin_fall', 'gate'], n=18, seed=82, refr=14, dark=0.04),
                      PL('boil_top', push=0.1),
                      CALF(cam=cam((1.0, 1.4), (0.1, 0.05), (3.8, 3.4)), walk=2.4, gait=1.4, dip=0.4, herd=2, herd_n=4,
                           env='hundreds', lines=1.0, kick=0.1),
                      PL('hundreds', push=0.14, lift=0.08),
                      ASHP('clerks', push=0.1, zoom=1.2),
                      CAST('frog', box=((100, 120, 900, 940), (250, 220, 750, 640))),
                      ASHP('vault_walk', push=0.08),
                      PL('outflow', push=0.1),
                      CALF(cam=cam((-0.5, -0.9), (0.0, 0.08), (3.6, 3.2)), walk=2.4, gait=1.5, dip=0.5, heading=-0.2,
                           env='bars', lines=1.1, kick=0.12),
                      MOS(['bars', 'clerks'], n=18, seed=87, refr=12, dark=0.04)]),
    (158.5, 172.5, [CAST('wall', grow=(0.7, 1.0), fold=True),
                    PL('drain', push=0.14, tone='ash'),
                    CAST('sink', things=('coin', 'coin', 'coin', 'frog'), level=(1.0, 0.4)),
                    PL('boil_top', push=0.12, ct=2.0),
                    CALF(cam=cam((0.3, 0.0), (-0.1, -0.05), (3.4, 2.8)), walk=0.0, rear=(0.0, 1.0), env='gold_pour', bg='fire',
                         bgsrc='foundry', lines=0.7, kick=0.14, heat=(0.0, 0.5)),
                    ASHP('flood', push=0.1),
                    MOS(['silver_pour', 'machines'], n=18, seed=91, refr=14, dark=0.04),
                    CAST('oracle', stage='tilt', side=-1, env='gold_pour', lens='frog'),
                    PL('penstock', push=0.16),
                    CALF(cam=cam((2.2, 2.6), (0.1, 0.0), (5.0, 4.0)), walk=2.6, gait=1.5, herd=3, herd_n=9, heading=-0.4,
                         env='coin_hand', lines=1.2, kick=0.12),
                    MOS(['coin_hand', 'timeclock'], n=18, seed=93, refr=14, dark=0.04)]),
    (172.5, 187.0, [CAST('frog', heat=(0.92, 1.0), box=((200, 160, 800, 780), (300, 240, 700, 560))),
                    PL('pan_fire', push=0.12),
                    MOS(['ingot_chest', 'rail_gang'], n=18, seed=95, refr=14, dark=0.04),
                    CALF(cam=cam((0.0, 0.0), (0.0, 0.0), (6.0, 2.6), ((0, 1.0, 0), (0, 1.2, 0))), walk=3.0, gait=1.6, dip=0.7,
                         heading=-SIDE, env='ingot_chest', lines=1.4, kick=0.15),
                    PL('nyse', push=0.12, ct=4.2),
                    CAST('can', crush=True),
                    PL('gold_pour', push=0.14),
                    CAST('burner', a=172.5, b=187.0, notch=(0.7, 1.0), box0=(280, 760, 1120, 1260), box1=(380, 860, 1020, 1200)),
                    ASHP('shovel', push=0.1),
                    CALF(cam=cam((1.3, 0.9), (0.3, 0.15), (7.5, 6.0), ((0, 1.0, 0), (0, 1.0, 0))), walk=2.8, gait=1.5, herd=4, herd_n=12,
                         heading=-0.3, env='shovel', lines=1.2, kick=0.12),
                    MOS(['pan_fire', 'boil_top'], n=14, seed=99, refr=14, dark=0.04),
                    CAST('palm', kk=(0.55, 1.0), close=(0.3, 1.0), drain=True)]),
    (187.0, 201.665, [MOS(['coin_fall', 'desks'], n=20, seed=101, refr=16, eye=0.25, dark=0.04),
                      CALF(cam=cam((0.2, -0.2), (-0.12, -0.06), (3.0, 2.6)), rear=(0.0, 1.0), env='gold_pour', bg='fire', bgsrc='gold_pour',
                           lines=1.0, kick=0.18, heat=(0.2, 0.8)),
                      PL('hatch', push=0.15),
                      CAST('oracle', stage='under', side=-1, env='coin_fall', lens='calf', flare_k=2.2),
                      MOS(['boil_top', 'line'], n=18, seed=103, refr=16, dark=0.04),
                      CALF(cam=cam((0.0, 0.0), (0.0, 0.0), (4.0, 2.2), ((0, 1.2, 0), (0, 1.5, 0))), walk=3.0, gait=1.6, dip=0.8, heading=-SIDE,
                           env='hundreds', lines=1.5, kick=0.2),
                      MOS(['vault', 'gate'], n=18, seed=104, refr=16, dark=0.04),
                      CAST('desk', pose='paper', env='coin_fall', heat=0.6, dx=-330),
                      MOS(['silver_bin', 'boil'], n=18, seed=105, refr=16, dark=0.04),
                      CALF(cam=cam((0.4, 0.2), (-0.15, -0.1), (2.8, 2.4)), rear=(0.3, 1.0), env='gold_pour', bg='fire', bgsrc='foundry',
                           lines=1.2, kick=0.2, heat=(0.5, 1.1))]),
    # ====== ACT VI  LIT BY NOTHING (201.7 - 218.4): the quiet; the idol alone, cooling; every note a ripple
    (201.665, 205.9, [CALF(cam=cam((0.4, 0.75), (0.12, 0.08), (5.4, 4.9)), cool=True, flash=1.0, flash_lo=0.15, embers=1.2, glow=1.6, ease=False),
                      CALF(cam=cam((1.9, 1.6), (0.02, 0.05), (3.2, 2.9), ((0.4, 0.9, 0), (0.5, 1.0, 0))), cool=True, flash=1.0, flash_lo=0.15,
                           embers=1.0, glow=1.5, ease=False)]),
    (205.9, 209.9, [CALF(cam=cam((5.6, 5.0), (-0.02, 0.0), (3.6, 3.3), ((-0.2, 0.25, 0), (0.3, 0.3, 0))), cool=True, flash=1.0, flash_lo=0.15,
                         embers=0.8, glow=1.6, ease=False),
                    CALF(cam=cam((2.2, 1.6), (-0.08, -0.02), (3.0, 2.6), ((0.9, 1.5, 0), (1.2, 1.7, 0))), cool=True, flash=1.0, flash_lo=0.15,
                         embers=1.0, glow=1.4, ease=False)]),
    (209.9, 214.2, [CAST('back', calf=dict(cam=cam((1.3, 1.0), (0.06, 0.04), (14.0, 12.5), ((0.6, 1.0, 0), (0.6, 1.1, 0))), cool=True,
                                             flash=1.2, flash_lo=0.15, embers=0.8, glow=1.6, ease=False)),
                    CALF(cam=cam((0.6, 0.45), (0.02, 0.06), (2.0, 1.8), ((1.2, 1.7, 0), (1.3, 1.75, 0))), cool=True, flash=1.3,
                         flash_lo=0.15, embers=0.8, glow=1.4, ease=False)]),
    (214.2, IGN, [CALF(cam=cam((0.15, 0.35), (0.0, 0.03), (2.3, 2.1), ((1.3, 1.85, 0), (1.45, 1.95, 0))), cool=True, flash=1.3,
                       flash_lo=0.15, embers=0.6, glow=1.4, ease=False),
                  CALF(cam=cam((4.4, 3.6), (0.3, 0.1), (6.2, 4.2)), cool=True, flash=1.2, flash_lo=0.15, embers=1.0, glow=1.6, ease=False)]),
    # ====== ACT VII  THE RECKONING (218.4 - 256.3): ignition; the blaze (cuts ~1.1 s); the idol peels apart into the drain
    (IGN, 234.0, [CALF(cam=cam((0.9, 1.3), (0.05, 0.08), (4.4, 4.8)), ignite=True, env='gold_pour', bg='fire', bgsrc='foundry', lines=1.2,
                       embers=1.0, spec=1.6, kick=0.15),
                  PL('bars', push=0.16, lift=0.1, keep=0.2),
                  ASHP('line', push=0.12),
                  CALF(cam=cam((2.6, 2.1), (0.15, 0.05), (3.6, 3.2)), env='coin_fall', lines=1.2, spec=1.6, kick=0.15, walk=1.0, heat=0.5),
                  PL('hundreds', push=0.16, lift=0.1, ct=2.0),
                  ASHP('clerks', push=0.12, zoom=1.15),
                  CAST('oracle', stage='worm', env='gate', lens='mos', side=1, flare_k=1.6),
                  PL('silver_pour', push=0.14),
                  CALF(cam=cam((0.0, 0.0), (0.0, 0.0), (5.0, 2.8)), walk=3.0, gait=1.6, dip=0.7, heading=-SIDE, env='vault', herd=3, herd_n=7,
                       lines=1.5, kick=0.18, heat=0.6),
                  ASHP('timeclock', push=0.12),
                  MOS(['conveyor', 'gate'], n=16, seed=114, refr=14, dark=0.04),
                  CALF(cam=cam((0.3, 0.1), (-0.15, -0.1), (2.9, 2.5)), rear=(0.2, 1.0), env='gold_pour', bg='fire', bgsrc='foundry',
                       lines=1.0, kick=0.2, heat=(0.8, 1.2)),
                  PL('vault', push=0.14, lift=0.06),
                  CALF(cam=cam((3.8, 3.3), (0.1, 0.2), (4.6, 4.0)), env='hundreds', bg='fire', bgsrc='gold_pour', lines=1.0,
                       spec=1.7, kick=0.15, heat=1.0)]),
    (234.0, 246.6, [HERO(cam((0.9, 1.1), (0.18, 0.22), (5.4, 4.9), ((0.2, 0.85, 0), (0.2, 0.8, 0)))),
                    PL('drain', push=0.16, tone='ash'),
                    HERO(cam((SIDE + 0.15, SIDE - 0.1), (0.04, 0.08), (4.2, 3.8), ((0.2, 0.75, 0.2), (0.2, 0.7, 0.2)))),
                    CAST('sink', things=('coin', 'coin', 'frog', 'coin'), level=(0.9, 0.2), speed=2.5),
                    HERO(cam((3.6, 3.3), (0.2, 0.26), (4.2, 3.8), ((0.2, 0.8, 0.2), (0.2, 0.75, 0.2)))),
                    PL('outflow', push=0.14),
                    HERO(cam((0.4, 0.6), (0.55, 0.7), (4.2, 3.8), ((0.15, 0.6, 0.3), (0.15, 0.5, 0.35)))),
                    ASHP('gate', push=0.12, zoom=1.15),
                    HERO(cam((2.2, 2.0), (0.06, 0.1), (3.6, 3.3), ((0.2, 0.55, 0.2), (0.2, 0.5, 0.25)))),
                    PL('penstock', push=0.16)]),
    (246.6, DUR, [CAST('chair', rock=1.0),
                  HERO(at=247.9, c=cam((1.2, 1.0), (0.12, 0.2), (4.0, 3.6), ((0.15, 0.5, 0.3), (0.15, 0.4, 0.35)))),
                  HERO(at=250.1, c=cam((0.6, 0.8), (0.95, 1.1), (4.2, 3.4), ((0.15, 0.2, 0.35), (0.15, 0.05, 0.35)))),
                  HERO(at=252.4, c=cam((0.8, 1.0), (1.15, 1.3), (2.3, 1.25), ((0.15, 0.0, 0.35), (0.15, -0.1, 0.35))), fall='gone', embers=0.8,
                       drain_glow=1.4)]),
]

ACTS = [
    ('I', 'THE OFFERING', 0.0, 37.895, 'Wages, coins and molten metal go into the fire; the glass idol assembles from the hooves up, '
     'one shard per measured onset, each landing white-hot. The frog sits in cool water. The man from behind at the wheel; '
     'a hand turns a gas knob.'),
    ('II', 'THE IDOL TURNS', 37.895, 55.356, 'Complete: it turns on its plinth (a real 3-D orbit), its shards holding bullion, the '
     'vault door, uncut $100 sheets. Bridge 51-55: the Oracle from below, underlit, his opaque gold lenses holding the idol.'),
    ('III', 'THE MARKET DANCES', 55.356, 79.0, 'The idol WALKS for the first time, through the trading floor, the ticker, the '
     'sales-convention chorus line, Dairy Queen, Coca-Cola, Auto-Lite batteries, the streamliner, chocolate, jewels.'),
    ('III-b', 'THE WATCHER', 79.0, 103.352, "POV turn into his world: his shadow over the workers, his back at the window with "
     "the idol huge outside, the hand on the Cherry Coke can, the burner turned a notch per onset, coins into his palm; "
     "banquets against desks."),
    ('IV', 'THE GIANT (midpoint)', 103.352, 131.773, 'The scale breaks: from the ground the idol towers and walks through a town '
     'of little glass houses; the floods, the cash conveyor, the counting room; his hand strokes the frog\'s lid.'),
    ('V-a', 'THE HERD', 131.773, 144.846, 'The idol multiplies into a stampede of calves (the subsidiaries); yacht, limousine, '
     'private plane, liner; the lens flare at 140.5.'),
    ('V', 'THE BOIL', 144.846, 201.665, 'Everything at once and faster: head-on charge, the burner to the top, sink and drain, '
     'the frog at full boil still smiling, his shadow fills the wall, the idol rears twice into the drop.'),
    ('VI', 'LIT BY NOTHING', 201.665, 218.43, 'The album\'s only quiet: the idol alone, cooling white -> orange -> red over a '
     'glossy floor, every note a ripple across its shards; his silhouette in the foreground, watching it from far away.'),
    ('VII', 'THE RECKONING', 218.43, DUR, 'Ignition on the strongest onset of the return; the blaze; from 234 s the idol leaves '
     'shard by shard (a batch per onset); the drain; the frog boiled and smiling; the empty chair rocking; the fire; fade.'),
]


def idolise(sp, a, j):
    """every third archive mosaic after act I becomes the walking idol in front of that archive (its shards reflect it)"""
    r = rng_of('idol', a, j)
    srcs = sp['src'] if isinstance(sp['src'], list) else [sp['src']]
    hot = a >= 131.7
    y0 = r.uniform(-0.8, 3.9)
    return CALF(cam=cam((y0, y0 + r.choice([-0.5, 0.5])), (r.uniform(-0.08, 0.05), r.uniform(0.0, 0.2)), (r.uniform(3.8, 4.8), r.uniform(3.2, 4.2))),
                walk=(2.4 if hot else 1.0) * (a >= 55.3), gait=1.5 if hot else 1.0, dip=0.5 if hot else 0.0,
                heading=r.uniform(-0.4, 0.4), bg='mosaic', bgsp=dict(sp, src=srcs), bg_gain=0.62, env=srcs[0],
                lines=1.0 if hot else 0.4, kick=0.12 if hot else 0.05, spec=1.4)


def build_shots():
    shots = []
    j = 0
    for (a, b, lst) in SCENES:
        if 144.8 <= a < 201.7:      # act V only: some pane mosaics carry the charging idol in front of them
            nl = []
            for sp in lst:
                if sp['k'] == 'mos':
                    j += 1
                    if j % 3 == 0: sp = idolise(sp, a, j)
                nl.append(sp)
            lst = nl
        n = len(lst)
        cuts = [a]
        for k in range(1, n):
            if 'at' in lst[k]: cuts.append(snap(lst[k]['at'], 0.2))
            else: cuts.append(snap(a + (b - a) * k / n, win=min(0.35, (b - a) / n * 0.3)))
        cuts.append(b)
        for k, sp in enumerate(lst):
            s = dict(sp); s['ts'], s['te'] = round(cuts[k], 3), round(cuts[k + 1], 3)
            s.pop('at', None)
            if s.get('bg') == 'smash':
                s['_tb'] = snap(s['ts'] + 0.42 * (s['te'] - s['ts']), 0.25)
            shots.append(s)
    return shots


SHOTS = build_shots()
_SH_T = np.array([s['ts'] for s in SHOTS])


def shot_at(t):
    i = int(np.searchsorted(_SH_T, t, side='right')) - 1
    return SHOTS[max(0, i)]


# =============================================================================================== finishing
_G = [cv2.resize(np.random.default_rng(k).normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H)) for k in range(8)]
VIG = (1 - 0.32 * (((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2) ** 1.4)[..., None]


def bloom(img, k=0.5, thr=0.75):
    sm = cv2.resize(np.clip(img - thr, 0, None), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 2.5)
    return img + k * cv2.resize(sm, (W, H))


def render_frame(i):
    t = i / FPS
    sp = shot_at(t)
    ts = t - sp['ts']; u = ts / max(1e-3, sp['te'] - sp['ts'])
    k = sp['k']
    if k == 'calf':
        img, _ = calf_scene(t, sp, u, ts)
        img = bloom(img, 0.6, 0.7)
    elif k == 'mos':
        img = mosaic(t, sp, u, ts)
        img = bloom(img, 0.35, 0.8)
    elif k == 'plate':
        img = plate(t, sp, u, ts)
        img = bloom(img, 0.3, 0.82)
    else:
        img = cast_scene(t, sp, u, ts)
        img = bloom(img, 0.35, 0.85)
    # cut accent (v4): a gold additive FLARE on the first 2 frames of a cut -- a gain on what is already lit plus a
    # gold bloom from the highlights; black stays black (no milky lift)
    since = t - sp['ts']
    if since < 2.0 / FPS and sp['ts'] > 0:
        k_ = (0.35 + (0.35 if t > 103 else 0.0)) * (1 - since * FPS / 2)
        hi = cv2.GaussianBlur(cv2.resize(np.clip(img - 0.45, 0, None), (W // 8, H // 8)), (0, 0), 3)
        img = img * (1 + k_) + cv2.resize(hi, (W, H)) * np.array([1.0, 0.78, 0.4], np.float32) * 2.0 * k_
    if t < 1.2:
        img *= ease(t / 1.2)
    if t > 253.3:
        img *= max(0.0, 1 - (t - 253.3) / (255.211 - 253.3))
    img = img * VIG + 0.012 * _G[(i // 2) % 8][..., None] * (0.25 + img.mean(2, keepdims=True))
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


# =============================================================================================== render driver
NFR = int(math.ceil(DUR * FPS))


def chunk_ranges(size=240):
    return [(a, min(NFR, a + size)) for a in range(0, NFR, size)]


def chunk_key(a, b):
    sh = [s for s in SHOTS if s['te'] * FPS > a and s['ts'] * FPS < b]
    code = ''.join(open(os.path.join(HERE, f)).read() for f in ('calf3d.py',)) + VERSION
    return hashlib.md5((json.dumps(sh, sort_keys=True, default=str) + code + f'{a}-{b}').encode()).hexdigest()[:10]


def render_chunk(a, b, pool):
    path = os.path.join(OUT, 'chunks', f'c{a:05d}-{chunk_key(a, b)}.mp4')
    if os.path.exists(path): return path
    tmp = path + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-pix_fmt', 'yuv420p', tmp],
                         stdin=subprocess.PIPE)
    for f in pool.imap(render_frame, range(a, b), chunksize=2):
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    os.rename(tmp, path)
    for old in glob.glob(os.path.join(OUT, 'chunks', f'c{a:05d}-*.mp4')):
        if old != path: os.remove(old)
    return path


def main_render():
    import multiprocessing as mp
    for k in SRC:  # decode sources once, before forking
        if any(k in json.dumps(s) for s in SHOTS): dec(k)
    paths = []
    with mp.get_context('fork').Pool(4) as pool:
        for a, b in chunk_ranges():
            paths.append(render_chunk(a, b, pool)); print('chunk', a, b, flush=True)
    lst = os.path.join(OUT, 'chunks', 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in paths))
    out = os.path.join(OUT, 'final.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', MASTER, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{DUR:.3f}', out], check=True)
    json.dump([dict((k, v) for k, v in s.items()) for s in SHOTS], open(os.path.join(OUT, 'shots.json'), 'w'), indent=0, default=str)
    print('wrote', out)


def stills(ts_):
    for a in ts_:
        i = int(round(float(a) * FPS))
        cv2.imwrite(os.path.join(OUT, 'stills', f'still_{float(a):07.2f}.jpg'), render_frame(i)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])


def strip():
    src = os.path.join(OUT, 'final.mp4')
    tmp = os.path.join(OUT, 'stripframes'); os.makedirs(tmp, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'fps=1,scale=192:108', os.path.join(tmp, 'f%04d.png')], check=True)
    fs = sorted(glob.glob(os.path.join(tmp, '*.png')))
    per = 132
    for part in range(0, len(fs), per):
        sel = fs[part:part + per]
        cols = 12; rows = (len(sel) + cols - 1) // cols
        sheet = np.zeros((rows * 120, cols * 196, 3), np.uint8)
        for j, f in enumerate(sel):
            im = cv2.imread(f); r, c = divmod(j, cols)
            sheet[r * 120:r * 120 + 108, c * 196:c * 196 + 192] = im
            cv2.putText(sheet, str(part + j), (c * 196 + 2, r * 120 + 118), cv2.FONT_HERSHEY_PLAIN, 0.8, (90, 170, 230), 1)
        name = 'final-strip.jpg' if part == 0 else f'final-strip-{part // per + 1}.jpg'
        cv2.imwrite(os.path.join(HERE, name), sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])
    for f in fs: os.remove(f)
    os.rmdir(tmp)


def ledger():
    uses = {}
    for s in SHOTS:
        keys = []
        if s['k'] == 'mos': keys = [(k, 'shattered-pane mosaic') for k in (s['src'] if isinstance(s['src'], list) else [s['src']])]
        if s['k'] == 'plate': keys = [(s['src'], 'clean full-frame plate (%s grade)' % s.get('tone', 'gold'))]
        if s['k'] == 'calf':
            if s.get('env'): keys.append((s['env'], 'reflected / lens image in the calf\'s shards'))
            if s.get('bg') == 'mosaic': keys += [(k, 'mosaic behind the calf') for k in s['bgsp']['src']]
            if s.get('bg') == 'fire': keys.append((s.get('bgsrc', 'gold_pour'), 'blurred fire panes behind the calf'))
            if s.get('bg') == 'plate': keys.append((s['bgsp']['src'], 'clean plate behind the calf'))
            if s.get('bg') == 'smash': keys += [(s['bgsp']['a'], 'pane the calf smashes through'), (s['bgsp']['b'], 'plate revealed behind the burst pane')]
        if s['k'] == 'cast':
            if s['fn'] in ('oracle',): keys.append((s.get('env', 'gold_pour'), 'reflected in the Oracle\'s gold lenses'))
            if s['fn'] == 'desk': keys += [(s.get('env', 'gold_pour'), 'calf reflection outside his window'), ('foundry', 'fire behind the calf in his window')]
            if s['fn'] == 'back': keys += [(s['calf'].get('env'), 'calf env')] if s['calf'].get('env') else []
        for k, how in keys:
            uses.setdefault(k, []).append(dict(film_t=[s['ts'], s['te']], how=how))
    out = []
    for k, us in uses.items():
        i = src_info(k); e = i['e']
        out.append(dict(key=k, id=e['id'], url=e['source_url'], source_page=e.get('source_page'), title=e.get('title'),
                        year=e.get('year'), archive_in=round(e['in'] + SRC[k][1], 2),
                        archive_out=round(e['in'] + SRC[k][1] + i['dur'], 2), resolution=e.get('resolution'),
                        tags=e.get('tags'), rights=e.get('rights'),
                        content_check=e.get('caricature_checked') or e.get('content_check'),
                        film_check='viewed on the 1 fps strips and full frames by the film-09 agent; no caricature',
                        used=us))
    json.dump(dict(film='09 The Gospel of the Golden Calf - FINAL', count=len(out),
                   note='archive_in/out are seconds in the archive film (library window + offset). Every archival image is '
                        'shown as clean full-frame plates (gold or ash grade, at most a few hairline cracks), pane mosaics, smashed panes or '
                        'images refracted inside the calf\'s shards. Every source window was re-checked frame by frame at source '
                        'resolution in the v4 repair (no caricature). Rights unverified unless stated; '
                        'clearance pass still required.', sources=out),
              open(os.path.join(HERE, 'source-ledger.json'), 'w'), indent=1)
    print(len(out), 'sources')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'stills': stills(a[1:])
    elif a and a[0] == 'strip': strip()
    elif a and a[0] == 'ledger': ledger()
    else: main_render()
