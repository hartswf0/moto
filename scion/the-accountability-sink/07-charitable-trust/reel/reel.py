"""07 The Charitable Trust -- REEL (v4, repaired after the WATCH.json critique).

Passage: master 23.104 s (measured section boundary) -> 81.549 s (master's last sample), 58.445 s.

Fusion of three lineages from the film's prior layers:
  1. ALL:067 (nostalgia)  -- every image is a print laid on a hotplate and burning while it plays.
  2. OUL:exercices-de-style -- the same empty seat of power returns in different footage/grades.
  3. IOW:S265 ash / mutation look C -- what burns rises as embers and smoke; the eighth "frame" is the
     coil itself (real archival footage of red-hot wire being wound), revealed in full only at 67.849 s.

v4 repair (see REEL.md "Repair"):
  * no footage with children (the 1941 throne clip is gone everywhere, including the tail afterimages);
  * the HAGHE-FILM credit is cropped off the intertitle card;
  * every burn reveals something different underneath (burning wastebasket paper, forge, lava, flame
    wall, or the next print); the coil is never shown under a burn hole before the intertitle;
  * burn fronts are irregular (spiral / edge / multi-point ignition), the rim width and heat vary along
    the front, there is a grey ash fringe, the burning edge lifts and casts a shadow, and smoke rises;
  * archive prints keep burning through the breakdown; the coil alone is ~8 s, cross-cut with forge and
    lava and broken by full-strength 4-5 frame flashes of a different empty seat on measured onsets;
  * the coil is re-graded for contrast (black background, white-hot core), sharpened, grained.

All archive is candidate, rights unchecked (see source-ledger.json). Run:  python3 -I reel.py [--preview]
"""
import os, sys, subprocess, hashlib
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'sweep'))
import harness  # noqa: E402

W, H, FPS = 1280, 720, 24
T0, T1 = 23.104, 81.549
DUR = T1 - T0
CACHE = os.environ.get('REEL_CACHE', os.path.join(HERE, 'out', 'cache'))

# ---------------------------------------------------------------- archive (candidate, rights unchecked)
R2 = 'https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/'
SNFSO = R2 + '1d1276c0-4487-5026-817d-7839e10d784a/v4-conditional-luna-1/clips/'
SRC = {
    'chairW': (SNFSO + 'b1c278e3-0ec0-5433-b5c7-67b1ecf44605.mp4', 'Something New From Something Old (1958)'),
    'chairB': (SNFSO + '408b1444-6a81-5603-9e2f-59f33e800afc.mp4', 'Something New From Something Old (1958)'),
    'refin': (SNFSO + '60bc215c-06e7-539a-a1cc-2ef62a53e3dc.mp4', 'Something New From Something Old (1958)'),
    'weld': (R2 + 'welding-operator-the/clips/5dfeb307.mp4', 'The Welding Operator (1942)'),  # url resolved below
    'crem': (R2 + 'het-crematorium-westerveld/clips/0000181120-0000190640.mp4', 'Het crematorium Westerveld (1925)'),
    'hall': (None, 'Het crematorium Westerveld (1925)'),
    'ash': (None, 'Fire (1946)'),
    'wild': (R2 + '03feb5e2-81a6-5e63-a48c-72fb545cae37/v4-conditional-luna-1/clips/c9bdbe3b-c0ed-5a63-afcb-f9fa98425e7d.mp4',
             'Watershed Wildfire (1958)'),
    'lava': (R2 + 'bb040e45-7938-5bfa-ac64-3871388ca877/v4-conditional-luna-1/clips/ff6c70ce-1eae-5a75-adc9-f6e96b417463.mp4',
             'Lava Fountain 1 (1955)'),
    'lavan': (None, 'Lava Flow - Night 3 (1955)'),
    'forge': (R2 + 'master-hands/clips/0000319208-0000322292.mp4', 'Master Hands (1936)'),
    'coil': (R2 + 'd981bcb7-0407-51be-8672-b672662d1d72/v4-conditional-luna-1/clips/aab04bd9-9f59-5f4a-9b38-c5bbd11a10ed.mp4',
             'Master Hands (Part III) (1936)'),
}


def _resolve():
    """clip URLs for the shots added in v4 come from the film's own archive searches (07/out/search/*.json)"""
    import json, glob
    ids = {'weld': '5dfeb307', 'hall': '82fff4f8', 'ash': 'c25f9a6f', 'lavan': 'd8189150'}
    found = {}
    for f in glob.glob(os.path.join(HERE, '..', 'out', 'search', '*.json')):
        for c in json.load(open(f))['clips']:
            found[c['id'][:8]] = c['videoUrl']
    for k, i in ids.items():
        SRC[k] = (found[i], SRC[k][1])


_resolve()


def footage(key, ss, t, w=W, h=H, fit='cover'):
    """Decode [ss, ss+t] of an archive clip, black borders removed, cover-cropped to w x h, 24 fps."""
    url = SRC[key][0]
    os.makedirs(CACHE, exist_ok=True)
    k = hashlib.md5(f'{url}{ss}{t}{w}{h}{fit}v4'.encode()).hexdigest()[:12]
    npy = f'{CACHE}/{key}_{k}.npy'
    if not os.path.exists(npy):
        if fit == 'card':
            # the black intertitle card: keep the top 78 % only, which removes the HAGHE-FILM credit line
            # (at ~93 % of the frame height), then contain on black so the pad is invisible
            vf = (f'crop=iw:ih*0.78:0:0,fps={FPS},scale={int(w*0.92)}:{int(h*0.80)}:force_original_aspect_ratio=decrease:'
                  f'flags=lanczos,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black')
        else:
            cd = subprocess.run(['ffmpeg', '-ss', str(ss), '-t', str(min(t, 2)), '-i', url, '-vf', 'cropdetect=24:2:0',
                                 '-f', 'null', '-'], capture_output=True, text=True).stderr
            crops = [l.split('crop=')[-1].strip() for l in cd.splitlines() if 'crop=' in l]
            pre = f'crop={crops[-1]},' if crops else ''
            vf = f'{pre}fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}'
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-t', str(t), '-i', url, '-vf', vf,
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, timeout=600).stdout
        a = np.frombuffer(raw, np.uint8)
        n = len(a) // (w * h * 3)
        np.save(npy, a[:n * w * h * 3].reshape(n, h, w, 3))
    return np.load(npy, mmap_mode='r')


def pingpong(cl, f):
    n = len(cl)
    if n < 2: return cl[0]
    f = int(f) % (2 * n - 2)
    return cl[f if f < n else 2 * n - 2 - f]


# ---------------------------------------------------------------- measured timing
# Onsets measured from the master (librosa onset_detect, hop 512 @ 22050 Hz, strength normalised to track max):
# 25.449 (.97) 26.749 (.60) 27.423 (.65) 28.050 (.97) 30.650 (.75) 32.647 (.64) 33.274 (1.00) 35.875 (.61)
# 38.475 (.62) 42.400 (.68) 43.700 (.70) 45.674 (.62) 48.924 (.91) 50.225 (.65) 51.525 (.83) 52.825 (.43)
# 54.149 (.80) 57.702 (.29) 60.024 (.29, cue "I'm finna face it") 62.926 (.27) 66.548 (.43) 67.849 (.42)
# tail: 69.172 (.28) 70.705 (.38) 71.773 (.21) 73.329 (.24) 74.397 (.22) 75.952 (.23); last audible 78.623
ACCENTS = [26.749, 27.423, 32.647, 45.674, 57.702, 62.926, 66.548, 69.172, 71.773, 74.397]

# Prints. under = what each burn reveals: ('ash'|'forge'|'lavan'|'wild'|'coil'|'next', clip_in, grade)
# mode = burn-front shape: spiral (the hotplate), edge (from a side, direction), spots (several ignitions)
S = lambda **k: k
SHOTS = [
    S(a=23.104, b=25.449, key='chairW', cin=0.3, sp=1.0, g='silver', bmax=0.42, mode='spiral', c=(0.55, 0.62),
      under=('ash', 0.0, 'ashwarm')),
    S(a=25.449, b=28.050, key='chairB', cin=0.0, sp=1.0, g='sepia', bmax=0.45, mode='edge', c=(0.2, 1.0),
      under=('forge', 0.3, 'hotbw')),
    S(a=28.050, b=30.650, key='weld', cin=0.2, sp=1.0, g='silver', bmax=0.40, mode='spots', c=(0.5, 0.5),
      under=('lavan', 0.0, 'fire')),                      # a chair being made: welding the frame (mask on)
    S(a=30.650, b=33.274, key='refin', cin=0.0, sp=1.0, g='gold', bmax=0.55, mode='edge', c=(1.0, 0.3),
      under=('next', None, None)),                       # "I saw my frame get refined" (30.48): gilt frame corner
    S(a=33.274, b=35.875, key='crem', cin=6.0, sp=1.0, g='sepialift', bmax=0.45, mode='spiral', c=(0.5, 0.6),
      under=('wild', 6.0, 'fire')),
    S(a=35.875, b=38.475, key='chairW', cin=1.5, sp=1.0, g='neg', bmax=0.50, mode='spots', c=(0.5, 0.5),
      under=('next', None, None)),
    S(a=38.475, b=42.400, key='refin', cin=32.0, sp=0.9, g='gold', bmax=0.45, mode='spiral', c=(0.40, 0.55),
      under=('forge', 1.4, 'hotbw')),                     # a hand smoothing refinished wood
    S(a=42.400, b=43.700, key='wild', cin=5.0, sp=1.0, g='fire', bmax=0.0),
    S(a=43.700, b=48.924, key='chairB', cin=3.0, sp=0.85, g='gold', bmax=0.62, mode='spiral', c=(0.5, 0.5),
      under=('ash', 0.6, 'ashwarm')),
    S(a=48.924, b=50.225, key='lava', cin=0.5, sp=1.0, g='fire', bmax=0.0),
    S(a=50.225, b=51.525, key='hall', cin=14.0, sp=1.0, g='silverlift', bmax=0.40, mode='edge', c=(0.0, 0.5),
      under=('lavan', 2.0, 'fire')),                     # the hall: a bier in the open door
    S(a=51.525, b=52.825, key='forge', cin=0.3, sp=1.0, g='hotbw', bmax=0.0),
    S(a=52.825, b=54.149, key='refin', cin=1.2, sp=1.0, g='neg', bmax=0.45, mode='spots', c=(0.5, 0.5),
      under=('next', None, None)),
    # the breakdown: prints keep burning (WATCH fix 1)
    S(a=54.149, b=60.024, key='refin', cin=19.8, sp=0.8, g='paper', bmax=1.05, mode='edge', c=(0.5, 0.0),
      under=('ash', 1.2, 'ashwarm'), slow=57.702),       # hands pour and wipe; ignites on 57.702
    S(a=60.024, b=66.548, key='crem', cin=0.0, sp=0.55, g='paper', bmax=1.08, mode='spiral', c=(0.5, 0.52),
      fit='card', under=('crem', 3.9, 'sepialift', 0.5), slow=62.926),   # the card burns to reveal the room it names
    S(a=66.548, b=67.849, key='crem', cin=7.15, sp=1.0, g='sepialift', bmax=1.10, mode='spots', c=(0.5, 0.5),
      under=('coil', 0.2, None)),                        # curtain opening on empty chairs; burns to the coil
]
# the eighth frame: the coil alone (67.849 -> 78.623), cross-cut and broken by flashes on measured onsets
TAIL = [  # (t0, t1, kind, key, clip_in, speed)
    (67.849, 70.705, 'coil', 'coil', 0.2, 0.9),
    (70.705, 71.773, 'hot', 'forge', 1.6, 1.0),
    (71.773, 74.397, 'coil', 'coil', 5.5, 0.9),
    (74.397, 75.952, 'hot', 'lavan', 3.0, 1.0),
    (75.952, 78.623, 'coil', 'coil', 1.4, 0.85),
]
FLASHES = [  # full-strength afterimages, a different empty seat each time: (t, frames, key, clip_in, grade)
    (69.172, 4, 'chairW', 0.8, 'silver'),
    (73.329, 4, 'crem', 7.2, 'sepialift'),
    (75.952, 5, 'chairB', 4.0, 'gold'),
]
TAIL_BLACK = 78.623
FADE0 = 76.6

# ---------------------------------------------------------------- utilities
rng = np.random.default_rng(7)
SW, SH = 320, 180
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
GY, GX = np.mgrid[0:H, 0:W].astype(np.float32)


def fbm(seed, octaves=5, base=4, w=SW, h=SH):
    r = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base * 2 ** o
        g = r.random((n * 9 // 16 + 2, n + 2)).astype(np.float32)
        acc += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= 0.55
    acc /= tot
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)


def spiral_dist(cx, cy, turns=4.5):
    th = np.linspace(0, turns * 2 * np.pi, 1500)
    r = 0.46 * SH * th / th[-1]
    px = cx * SW + r * np.cos(th); py = cy * SH + r * np.sin(th) * 0.92
    m = np.full((SH, SW), 255, np.uint8)
    cv2.polylines(m, [np.stack([px, py], 1).astype(np.int32)], False, 0, 2)
    return cv2.distanceTransform(m, cv2.DIST_L2, 5)


def arrival_map(si, sh, img_small):
    cx, cy = sh['c']
    r = np.random.default_rng(300 + si)
    if sh['mode'] == 'spiral':
        d = spiral_dist(cx, cy)
    elif sh['mode'] == 'edge':      # from a side or corner of the print
        d = np.hypot(xx / SW - cx, (yy / SH - cy) * 0.75)
    else:                          # several ignition points
        pts = r.uniform(0.15, 0.85, (4, 2))
        d = np.min([np.hypot(xx / SW - p[0], (yy / SH - p[1]) * 0.6) * (1 + 0.6 * k) for k, p in enumerate(pts)], 0)
    d = d / (d.max() + 1e-6)
    n = fbm(100 + si)
    dark = 1 - cv2.GaussianBlur(img_small.mean(2) / 255.0, (0, 0), 3).astype(np.float32)
    A = 0.52 * d + 0.36 * n + 0.12 * (1 - dark)
    rk = np.empty(A.size, np.float32); rk[np.argsort(A.ravel())] = np.linspace(0, 1, A.size, dtype=np.float32)
    return rk.reshape(A.shape)


def grade(img, mode):
    f = np.asarray(img).astype(np.float32) / 255.0
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    if mode == 'silver':
        f = np.stack([lum * 1.02, lum, lum * 0.94], 2)
    elif mode == 'silverlift':
        l2 = np.clip(lum * 1.5 + 0.02, 0, 1) ** 0.9
        f = np.stack([l2 * 1.02, l2, l2 * 0.95], 2)
    elif mode == 'sepia':
        f = np.stack([lum * 1.08 + 0.02, lum * 0.92 + 0.01, lum * 0.70], 2)
    elif mode == 'gold':
        l2 = np.clip((lum - 0.08) * 1.25, 0, 1)
        f = np.stack([l2 ** 0.8, l2 ** 1.0 * 0.82, l2 ** 1.6 * 0.45], 2)
    elif mode == 'neg':
        l2 = 1 - lum
        f = np.stack([l2 * 0.95, l2 * 0.88, l2 * 0.75], 2)
    elif mode == 'sepialift':
        l2 = np.clip(lum * 1.7 + 0.04, 0, 1) ** 0.85
        f = np.stack([l2 * 1.06, l2 * 0.9, l2 * 0.68], 2)
    elif mode == 'paper':
        f = np.stack([lum * 1.05 + 0.03, lum * 0.95 + 0.02, lum * 0.78], 2)
    elif mode == 'ashwarm':      # b/w burning wastebasket paper, firelit
        l2 = np.clip((lum - 0.1) * 1.3, 0, 1)
        f = np.stack([l2 ** 0.85, l2 ** 1.15 * 0.78, l2 ** 2.0 * 0.45], 2)
    elif mode == 'fire':
        f = np.clip(f * 1.15, 0, 1)
    elif mode == 'hotbw':        # b/w footage of fire (the forge): luminance -> incandescence, not a grey blob
        f = blackbody(np.clip((lum - 0.12) / 0.8, 0, 1) ** 1.1) * 1.2
    return f


def blackbody(x):
    x = np.clip(x, 0, 1)[..., None]
    return np.concatenate([np.clip(x * 2.2, 0, 1), np.clip(x * 2.0 - 0.55, 0, 1) * 0.85,
                           np.clip(x * 2.4 - 1.6, 0, 1) * 0.7], -1)


def coil_img(fr_u8, glow):
    """coil footage -> incandescence. v4: contrast curve (black ground, white-hot core) + unsharp on the
    320x240 upscale so it reads as hot metal, not a soft orange blob."""
    lum = fr_u8.astype(np.float32).mean(2) / 255.0
    lum = lum + 0.9 * (lum - cv2.GaussianBlur(lum, (0, 0), 2.5))
    t = np.clip((lum - 0.30) / 0.52, 0, 1) ** 1.25
    return blackbody(t * glow) * 1.35, t


# ---------------------------------------------------------------- embers + smoke
class Embers:
    def __init__(s):
        s.p = np.zeros((0, 2), np.float32); s.v = np.zeros((0, 2), np.float32)
        s.life = np.zeros(0, np.float32); s.heat = np.zeros(0, np.float32)

    def spawn(s, mask, n, down=False):
        ys, xs = np.nonzero(mask)
        if len(xs) == 0 or n <= 0: return
        k = rng.integers(0, len(xs), n)
        p = np.stack([xs[k] * W / mask.shape[1] + rng.random(n) * 4, ys[k] * H / mask.shape[0] + rng.random(n) * 4], 1)
        v = np.stack([rng.normal(0, 0.8, n), rng.normal(-2.2 if not down else 0.4, 1.0, n)], 1)
        s.p = np.vstack([s.p, p.astype(np.float32)]); s.v = np.vstack([s.v, v.astype(np.float32)])
        s.life = np.concatenate([s.life, rng.uniform(1.0, 3.0, n).astype(np.float32)])
        s.heat = np.concatenate([s.heat, rng.uniform(0.6, 1.0, n).astype(np.float32)])

    def step(s, t, up=1.0):
        if len(s.p) == 0: return
        ph = s.p[:, 1] * 0.012 + t * 1.3
        s.v[:, 0] += np.sin(ph + s.p[:, 0] * 0.004) * 0.25
        s.v[:, 1] -= 0.10 * up * s.heat
        s.v *= 0.97
        s.p += s.v * 2.0
        s.life -= 1 / FPS; s.heat *= 0.985
        k = (s.life > 0) & (s.p[:, 1] > -20) & (s.p[:, 0] > -20) & (s.p[:, 0] < W + 20) & (s.p[:, 1] < H + 20)
        s.p, s.v, s.life, s.heat = s.p[k], s.v[k], s.life[k], s.heat[k]

    def draw(s, img):
        if len(s.p) == 0: return img
        buf = np.zeros((H, W), np.float32)
        xi = np.clip(s.p[:, 0].astype(int), 0, W - 1); yi = np.clip(s.p[:, 1].astype(int), 0, H - 1)
        np.add.at(buf, (yi, xi), s.heat * np.clip(s.life, 0, 1) * 2.4)
        core = cv2.GaussianBlur(buf, (0, 0), 1.0) * 3
        halo = cv2.GaussianBlur(buf, (0, 0), 5.0) * 12
        return img + blackbody(np.clip(core * 0.8 + 0.35, 0, 1)) * (core + halo)[..., None]


class Smoke:
    """low-res density field: injected along the burning rim, rises, curls, thins"""
    def __init__(s):
        s.d = np.zeros((SH, SW), np.float32)
        s.n = [fbm(700 + k, 4, 3) for k in range(2)]

    def step(s, src, t):
        s.d = s.d * 0.955 + src * 0.10
        ox = (s.n[0] - 0.5) * 3.0 * np.sin(t * 0.7) + 0.4
        oy = 1.6 + (s.n[1] - 0.5) * 1.0
        s.d = cv2.remap(s.d, (xx - ox).astype(np.float32), (yy + oy).astype(np.float32), cv2.INTER_LINEAR,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        s.d = cv2.GaussianBlur(s.d, (0, 0), 0.8)

    def draw(s, img, warm):
        d = cv2.resize(np.clip(s.d, 0, 1.2), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
        col = np.array([0.36, 0.33, 0.31], np.float32) + warm * np.array([0.12, 0.05, 0.0], np.float32)
        a = np.clip(d * 0.6, 0, 0.55)
        return img * (1 - a) + col * a


# ---------------------------------------------------------------- render
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def camera(img, t_in, dur, seed, punch, push=0.06):
    u = t_in / max(dur, 1e-3)
    r = np.random.default_rng(seed)
    dx, dy = r.uniform(-1, 1, 2) * 18
    s = 1.04 + push * u + punch
    M = np.float32([[s, 0, (1 - s) * W / 2 + dx * u], [0, s, (1 - s) * H / 2 + dy * u]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


GRAIN = [np.random.default_rng(900 + k).normal(0, 1, (H // 2, W // 2)).astype(np.float32) for k in range(8)]
_VIG = []


def finish(img, i, warm_flicker, grain=0.022):
    if not _VIG:
        r = np.sqrt(((GX - W / 2) / (W / 2)) ** 2 + ((GY - H / 2) / (H / 2)) ** 2)
        _VIG.append((1 - 0.42 * np.clip(r - 0.35, 0, 1) ** 1.5).astype(np.float32)[..., None])
    g = cv2.resize(GRAIN[i % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    img = img * _VIG[0] * warm_flicker + g * grain
    hot = np.clip(img - 0.75, 0, None)
    img = img + cv2.GaussianBlur(hot, (0, 0), 14) * 0.9
    img = img / (1 + np.clip(img - 1, 0, None))
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


_HF = {}


def HF(si, k=0):
    if (si, k) not in _HF:
        _HF[si, k] = cv2.resize(fbm(500 + si * 7 + k, 3, 40 if k == 0 else 10), (W, H), interpolation=cv2.INTER_LINEAR)
    return _HF[si, k]


def main(preview=False):
    n = int(round(DUR * FPS))
    coil_full = footage('coil', 0.0, 14.6)
    clips, unders = {}, {}
    for si, sh in enumerate(SHOTS):
        d = sh['b'] - sh['a']
        clips[si] = footage(sh['key'], sh['cin'], d * sh['sp'] + 0.2, fit=sh.get('fit', 'cover'))
        if sh['bmax'] > 0:
            uk, uin, ug = sh['under'][:3]
            if uk == 'next':
                nx = SHOTS[si + 1]
                uin = max(0.0, nx['cin'] - d * nx['sp'])
                unders[si] = (footage(nx['key'], uin, d * nx['sp'] + 0.2, fit=nx.get('fit', 'cover')), nx['g'], nx['sp'])
            elif uk == 'coil':
                unders[si] = (None, 'coil', 1.0)
            else:
                usp = sh['under'][3] if len(sh['under']) > 3 else 1.0
                unders[si] = (footage(uk, uin, min(d * usp, 4.0) + 0.2), ug, usp)
    tails = [footage(k, cin, (b - a) * sp + 0.2) if kind == 'hot' else None for (a, b, kind, k, cin, sp) in TAIL]
    flashes = [footage(k, cin, 0.5) for (_, _, k, cin, _) in FLASHES]
    em, sm = Embers(), Smoke()
    frames = range(0, n, 6) if preview else range(n)

    def accent(t):
        return sum(np.exp(-max(0, t - a) / 0.12) * (t >= a) for a in ACCENTS)

    def gen():
        last_shot = -1; A = None; Au = None; gyx = None
        for i in frames:
            t = T0 + i / FPS
            acc = accent(t)
            if t >= SHOTS[-1]['b']:
                # ---------------- the eighth frame: the coil, cross-cut with forge and lava, broken by flashes
                if t >= TAIL_BLACK:
                    yield np.zeros((H, W, 3), np.uint8); continue
                for k, (a, b, kind, key, cin, sp) in enumerate(TAIL):
                    if a <= t < b: break
                glow = 1.0 if t < FADE0 else max(0.0, 1 - (t - FADE0) / (TAIL_BLACK - FADE0)) ** 1.3
                if kind == 'coil':
                    fpos = (cin + (t - a) * sp) * FPS
                    f0 = min(int(fpos), len(coil_full) - 2); fr = fpos - int(fpos)
                    fu = (coil_full[f0].astype(np.float32) * (1 - fr) + coil_full[f0 + 1].astype(np.float32) * fr)
                    img, temp = coil_img(fu, glow * (1 + 0.2 * acc))
                    s = 1.02 + 0.07 * (t - a) / (b - a)
                    M = np.float32([[s, 0, (1 - s) * W / 2], [0, s, (1 - s) * H / 2]])
                    img = cv2.warpAffine(img.astype(np.float32), M, (W, H))
                    ph = t * 5
                    mx = GX + 2.4 * np.sin(GY * 0.035 + ph) * HF(99, 1)
                    my = GY + 1.6 * np.sin(GX * 0.02 + ph * 0.7)
                    img = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR,
                                    borderMode=cv2.BORDER_REFLECT)
                    if k == 0 and t - a < 0.5:     # the last print's burn-out flash
                        img = img + (1 - (t - a) / 0.5) ** 2 * 0.5 * np.array([1, 0.6, 0.25], np.float32)
                    small = cv2.resize(temp, (SW, SH))
                    if t < TAIL_BLACK - 1:
                        em.spawn(small > 0.8, int(6 * glow * (1 + acc)))
                else:
                    cl = tails[k]
                    img = grade(cl[min(int((t - a) * sp * FPS), len(cl) - 1)], 'hotbw' if key == 'forge' else 'fire')
                    img = camera(img, t - a, b - a, 40 + k, 0.03 * np.exp(-(t - a) / 0.15)) * (1.1 + 0.3 * acc) * glow
                for fj, (ft, nf, fk, _, fg) in enumerate(FLASHES):
                    j = int(round((t - ft) * FPS))
                    if 0 <= j < nf:
                        fimg = grade(flashes[fj][min(j, len(flashes[fj]) - 1)], fg)
                        fimg = camera(fimg, 0, 1, 70 + fj, 0.02)
                        w = 1.0 if j < nf - 1 else 0.45
                        img = img * (1 - w) + fimg * w
                em.step(t, up=0.4)
                img = em.draw(img)
                yield finish(img, i, 1.0, grain=0.038)
                continue

            si = max(k for k, s in enumerate(SHOTS) if s['a'] <= t + 1e-6)
            sh = SHOTS[si]
            a, b = sh['a'], sh['b']; t_in = t - a; d = b - a
            cl = clips[si]
            base = grade(cl[min(int(t_in * sh['sp'] * FPS), len(cl) - 1)], sh['g'])
            base = camera(base, t_in, d, si, 0.035 * np.exp(-t_in / 0.15))
            if sh['bmax'] <= 0:
                img = base * (1.15 + 0.3 * acc)
                sm.step(np.zeros((SH, SW), np.float32), t); em.step(t)
                img = em.draw(sm.draw(img, 1.0))
                yield finish(img, i, 1.0)
                continue
            if si != last_shot:
                small = cv2.resize((np.clip(base, 0, 1) * 255).astype(np.uint8), (SW, SH), interpolation=cv2.INTER_AREA)
                A = arrival_map(si, sh, small)
                Au = cv2.resize(A, (W, H), interpolation=cv2.INTER_CUBIC) + (HF(si) - 0.5) * 0.03
                gx = cv2.Sobel(Au, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(Au, cv2.CV_32F, 0, 1, ksize=5)
                gm = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
                gyx = (gx / gm, gy / gm)
                last_shot = si
            # burn progress
            bmax = sh['bmax']
            if 'slow' in sh:
                ig = sh['slow']
                p = (-0.25 + 0.20 * (t - a) / (ig - a)) if t < ig else (-0.05 + (bmax + 0.05) * ease((t - ig) / (b - ig)) ** 0.8)
            else:
                p = -0.12 + (bmax + 0.12) * ease(t_in / d) ** 1.3
            p = p + 0.03 * acc
            x = Au - p                                       # >0 unburnt, <0 burnt
            # irregular front: rim width and heat vary along it (no constant sticker outline)
            nw = HF(si, 1)
            rw = 0.006 + 0.020 * nw
            heat = np.clip(0.25 + 1.1 * (HF(si + 30, 1) - 0.3) + 0.35 * np.sin(t * 6 + nw * 9), 0, 1.2)
            toast = np.clip(1 - x / (0.12 + 0.12 * nw), 0, 1)
            charm = np.clip(-x / (0.02 + 0.04 * nw), 0, 1)
            hole = np.clip((-x - 0.045 - 0.03 * nw) / 0.03, 0, 1)
            ashf = np.exp(-((-x - 0.045 - 0.03 * nw) / 0.010) ** 2) * (HF(si + 60) > 0.45)   # grey ash fringe
            rim = np.exp(-(x / rw) ** 2) * (p > -0.05) * heat
            # lift: the unburnt edge near the front curls up toward the camera, away from the hole
            lift = np.clip(1 - np.abs(x - 0.01) / 0.05, 0, 1) * (p > -0.05)
            lpx = 9.0 * lift
            mx = GX + gyx[0] * lpx * -1 + lift * 2.5 * np.sin(GY * 0.05 + t * 9)
            my = GY + gyx[1] * lpx * -1 - lift * 4.0
            img = cv2.remap(base.astype(np.float32), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_REFLECT)
            img = img * (1 + 0.18 * lift[..., None] * (gyx[1] < 0)[..., None])   # lifted edge catches the light
            brown = np.array([0.42, 0.24, 0.10], np.float32)
            tt = (toast ** 2)[..., None] * 0.75
            img = img * (1 - tt) + (img * brown * 1.4) * tt
            chartex = 0.03 + 0.05 * HF(si + 90)[..., None]
            img = img * (1 - charm[..., None]) + charm[..., None] * chartex * np.array([1.1, 0.95, 0.85], np.float32)
            img = img * (1 - ashf[..., None] * 0.7) + ashf[..., None] * 0.7 * np.array([0.55, 0.53, 0.5], np.float32)
            # what lies underneath (varies per print)
            uc, ug, usp = unders[si]
            if ug == 'coil':
                under, _ = coil_img(coil_full[int((0.2 + t_in) * FPS) % len(coil_full)], 1.0)
            else:
                under = grade(pingpong(uc, t_in * usp * FPS), ug)
                under = camera(under, t_in, d, 50 + si, 0.0, push=0.03)
                if ug in ('fire', 'hotbw'): under = under * (1.1 + 0.25 * acc)
            # the lifted edge casts a shadow into the hole
            shadow = cv2.GaussianBlur(1 - hole, (0, 0), 7)
            shadow = cv2.warpAffine(shadow, np.float32([[1, 0, 7], [0, 1, 10]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
            under = under * (1 - 0.65 * shadow[..., None])
            if 'slow' in sh and sh.get('fit') == 'card':
                # the card is thin: the room it names glows through it while it toasts
                bl = np.clip((t - a) / (sh['slow'] - a), 0, 1) ** 1.5 * 0.18
                img = img + under * bl * (1 - charm[..., None])
            img = img * (1 - hole[..., None]) + under * hole[..., None]
            img = img + blackbody(np.clip(0.5 + rim * 0.45, 0, 1)) * (rim * 1.3)[..., None]
            rimb = cv2.GaussianBlur(rim, (0, 0), 6)
            img = img + blackbody(np.full_like(rimb, 0.55)) * (rimb * 0.35)[..., None]
            # embers + smoke off the rim
            rims = cv2.resize(rim, (SW, SH)) > 0.5
            em.spawn(rims, int(min(140, rims.sum() * 0.12) * (1 + acc)))
            sm.step(cv2.resize(rim, (SW, SH)) * (0.7 + 0.3 * HF(si + 120)[::4, ::4][:SH, :SW]), t)
            em.step(t)
            img = sm.draw(img, 0.5)
            img = em.draw(img)
            fl = 1 + 0.05 * np.sin(t * 23.0) * np.clip(p, 0, 1) + 0.06 * acc
            yield finish(img, i, fl)

    if preview:
        os.makedirs(os.path.join(HERE, 'out', 'preview'), exist_ok=True)
        for k, f in zip(frames, gen()):
            cv2.imwrite(os.path.join(HERE, 'out', 'preview', f'{k:05d}.jpg'), f[..., ::-1])
        return
    full = os.path.join(HERE, 'out', 'reel-crf23.mp4')
    harness.write_reel(gen(), full, '07', T0, DUR, fps=FPS, w=W, h=H)
    shrink(full, os.path.join(HERE, 'out', 'reel.mp4'))


def shrink(src, dst, kbps=2900):
    """film grain makes crf23 ~49 MB; two-pass to fit the ~25 MB budget. Audio stream copied untouched."""
    pl = os.path.join(HERE, 'out', 'x264pass')
    for p in (1, 2):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-c:v', 'libx264', '-preset', 'slow',
                        '-b:v', f'{kbps}k', '-pass', str(p), '-passlogfile', pl, '-pix_fmt', 'yuv420p']
                       + (['-an', '-f', 'mp4', os.devnull] if p == 1 else ['-c:a', 'copy', '-movflags', '+faststart', dst]),
                       check=True)
    os.remove(src)


if __name__ == '__main__':
    if '--shrink' in sys.argv:
        shrink(os.path.join(HERE, 'out', 'reel-crf23.mp4'), os.path.join(HERE, 'out', 'reel.mp4')); sys.exit()
    main(preview='--preview' in sys.argv)
