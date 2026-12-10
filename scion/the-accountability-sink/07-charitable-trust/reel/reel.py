"""07 The Charitable Trust -- REEL.

Passage: master 23.104 s (measured section boundary) -> 81.549 s (master's last sample), 58.445 s.

Fusion of three lineages from the film's prior layers:
  1. ALL:067 (nostalgia)  -- every image is a print laid on a hotplate and burning while it plays.
  2. OUL:exercices-de-style -- the same empty seat of power returns in different footage/grades.
  3. IOW:S265 ash / mutation look C -- what burns rises as embers; the eighth "frame" is the coil
     itself (real archival footage of red-hot wire being wound into a coil), which has been
     glowing under every print through its burn holes.

All archive is candidate, rights unchecked. Run from anywhere:  python3 -I reel.py [--preview]
"""
import os, sys, json, subprocess, hashlib, math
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
SRC = {
    'chairW': (R2 + '1d1276c0-4487-5026-817d-7839e10d784a/v4-conditional-luna-1/clips/b1c278e3-0ec0-5433-b5c7-67b1ecf44605.mp4',
               'Something New From Something Old (1958)'),
    'chairB': (R2 + '1d1276c0-4487-5026-817d-7839e10d784a/v4-conditional-luna-1/clips/408b1444-6a81-5603-9e2f-59f33e800afc.mp4',
               'Something New From Something Old (1958)'),
    'throne': (R2 + 'e621bd47-e27f-5e4e-ab45-b0690e830c25/v4-conditional-luna-1/clips/0d780483-f506-5ded-9005-04c65868ee07.mp4',
               'Tomorrow Always Comes (Part II) (1941)'),
    'frame': (R2 + 'the-photographer/clips/0001269530-0001276680.mp4', 'The Photographer (1948)'),
    'crem': (R2 + 'het-crematorium-westerveld/clips/0000181120-0000190640.mp4', 'Het crematorium Westerveld (1925)'),
    'wild': (R2 + '03feb5e2-81a6-5e63-a48c-72fb545cae37/v4-conditional-luna-1/clips/c9bdbe3b-c0ed-5a63-afcb-f9fa98425e7d.mp4',
             'Watershed Wildfire (1958)'),
    'lava': (R2 + 'bb040e45-7938-5bfa-ac64-3871388ca877/v4-conditional-luna-1/clips/ff6c70ce-1eae-5a75-adc9-f6e96b417463.mp4',
             'Lava Fountain 1 (1955)'),
    'forge': (R2 + 'master-hands/clips/0000319208-0000322292.mp4', 'Master Hands (1936)'),
    'coil': (R2 + 'd981bcb7-0407-51be-8672-b672662d1d72/v4-conditional-luna-1/clips/aab04bd9-9f59-5f4a-9b38-c5bbd11a10ed.mp4',
             'Master Hands (Part III) (1936)'),
}


def footage(key, ss, t, w=W, h=H, fit='cover'):
    """Decode [ss, ss+t] of an archive clip, letterbox/pillarbox removed, cover-cropped to w x h, 24 fps."""
    url = SRC[key][0]
    os.makedirs(CACHE, exist_ok=True)
    k = hashlib.md5(f'{url}{ss}{t}{w}{h}{fit}'.encode()).hexdigest()[:12]
    npy = f'{CACHE}/{key}_{k}.npy'
    if not os.path.exists(npy):
        # measure black borders (pillarbox) and crop them off before covering the frame
        cd = subprocess.run(['ffmpeg', '-ss', str(ss), '-t', str(min(t, 2)), '-i', url, '-vf', 'cropdetect=24:2:0',
                             '-f', 'null', '-'], capture_output=True, text=True).stderr
        crops = [l.split('crop=')[-1].strip() for l in cd.splitlines() if 'crop=' in l]
        pre = f'crop={crops[-1]},' if crops else ''
        if fit == 'cover':
            vf = f'{pre}fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}'
        else:  # contain on black (used only for the black intertitle card, so the pad is invisible)
            vf = (f'{pre}fps={FPS},scale={int(w*0.92)}:{int(h*0.92)}:force_original_aspect_ratio=decrease:flags=lanczos,'
                  f'pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black')
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-t', str(t), '-i', url, '-vf', vf,
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, timeout=600).stdout
        a = np.frombuffer(raw, np.uint8)
        n = len(a) // (w * h * 3)
        np.save(npy, a[:n * w * h * 3].reshape(n, h, w, 3))
    return np.load(npy, mmap_mode='r')


# ---------------------------------------------------------------- measured timing
# Onsets measured from the master (librosa onset_detect, hop 512 @ 22050 Hz, strength normalised to track max):
# 25.449 (.97) 26.749 (.60) 27.423 (.65) 28.050 (.97) 30.650 (.75) 32.647 (.64) 33.274 (1.00) 35.875 (.61)
# 38.475 (.62) 42.400 (.68) 43.700 (.70) 45.674 (.62) 48.924 (.91) 50.225 (.65) 51.525 (.83) 52.825 (.43)
# 54.149 (.80) 57.702 (.29) 60.024 (.29, cue "I'm finna face it" t0=60.0) 66.548 (.43) 67.849 (.42) 70.705 (.38)
ACCENTS = [26.749, 27.423, 32.647, 45.674, 57.702, 66.548, 67.849]

# shots: (t_start, t_end, key, clip_in, speed, grade, burn_max, spiral_centre)
SHOTS = [
    (23.104, 25.449, 'chairW', 0.3, 1.0, 'silver', 0.42, (0.55, 0.62)),
    (25.449, 28.050, 'chairB', 0.0, 1.0, 'sepia', 0.45, (0.42, 0.55)),
    (28.050, 30.650, 'throne', 0.0, 0.8, 'color', 0.40, (0.50, 0.45)),
    (30.650, 33.274, 'frame', 0.5, 1.0, 'silver', 0.45, (0.60, 0.50)),   # "I saw my frame get refined" (30.48)
    (33.274, 35.875, 'crem', 6.0, 1.0, 'sepialift', 0.45, (0.50, 0.60)),
    (35.875, 38.475, 'throne', 1.8, 0.8, 'neg', 0.45, (0.47, 0.40)),
    (38.475, 42.400, 'chairB', 3.0, 0.9, 'gold', 0.40, (0.52, 0.66)),
    (42.400, 43.700, 'wild', 5.0, 1.0, 'fire', 0.0, (0.5, 0.5)),
    (43.700, 48.924, 'throne', 0.0, 0.85, 'color', 0.62, (0.50, 0.50)),
    (48.924, 50.225, 'lava', 0.5, 1.0, 'fire', 0.0, (0.5, 0.5)),
    (50.225, 51.525, 'chairW', 1.5, 1.0, 'silver', 0.35, (0.45, 0.55)),
    (51.525, 52.825, 'forge', 0.3, 1.0, 'fire', 0.0, (0.5, 0.5)),
    (52.825, 54.149, 'throne', 2.5, 1.0, 'gold', 0.40, (0.55, 0.45)),
    (54.149, 60.024, 'crem', 0.0, 0.66, 'paper', 1.12, (0.50, 0.52)),     # slow toast; ignites 57.702; gone at 60.024
]
COIL_SHOTS = [  # the eighth frame: no throne, only the coil -- real footage, slowed
    (60.024, 70.705, 0.2, 4.1),   # (t_start, t_end, clip_in, clip_len) -> speed = clip_len / (t_end - t_start)
    (70.705, 78.623, 5.5, 4.2),   # 78.623 = master's last audible sound (beatgrids ending.last_audible_s)
]
TAIL_BLACK = 78.623
GHOSTS = [66.548, 67.849, 70.705, 73.329, 75.952]  # measured onsets in the quiet tail

# ---------------------------------------------------------------- utilities
rng = np.random.default_rng(7)
SW, SH = 320, 180  # burn-field resolution (upsampled with high-frequency detail)
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)


def fbm(seed, octaves=5, base=4):
    r = np.random.default_rng(seed)
    acc = np.zeros((SH, SW), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base * 2 ** o
        g = r.random((n * 9 // 16 + 2, n + 2)).astype(np.float32)
        acc += amp * cv2.resize(g, (SW, SH), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= 0.55
    acc /= tot
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)


def spiral_dist(cx, cy, turns=4.5):
    """distance (in field px) to an Archimedean spiral -- the hotplate coil under the print"""
    th = np.linspace(0, turns * 2 * np.pi, 1500)
    rmax = 0.46 * SH
    r = rmax * th / th[-1]
    px = (cx * SW + r * np.cos(th)).astype(np.float32); py = (cy * SH + r * np.sin(th) * 0.92).astype(np.float32)
    m = np.full((SH, SW), 255, np.uint8)
    pts = np.stack([px, py], 1).astype(np.int32)
    cv2.polylines(m, [pts], False, 0, 2)
    return cv2.distanceTransform(m, cv2.DIST_L2, 5)


def arrival_map(shot_idx, cx, cy, img_small):
    d = spiral_dist(cx, cy)
    d = d / (d.max() + 1e-6)
    n = fbm(100 + shot_idx)
    dark = 1 - cv2.GaussianBlur(img_small.mean(2) / 255.0, (0, 0), 3).astype(np.float32)
    A = 0.55 * d + 0.33 * n + 0.12 * (1 - dark)   # ink (dark) burns first
    # rank-normalise so the burn progress p IS the burnt fraction of the print
    r = np.empty(A.size, np.float32); r[np.argsort(A.ravel())] = np.linspace(0, 1, A.size, dtype=np.float32)
    return r.reshape(A.shape)


def grade(img, mode, t_shot):
    f = img.astype(np.float32) / 255.0
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    if mode == 'silver':
        f = np.stack([lum * 1.02, lum, lum * 0.94], 2)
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
    elif mode == 'fire':
        f = np.clip(f * 1.15, 0, 1)
    elif mode == 'color':
        f = np.clip((f - 0.04) * 1.12, 0, 1)
    return f


def blackbody(x):
    """0..1 temperature -> incandescent rgb"""
    x = np.clip(x, 0, 1)[..., None]
    return np.concatenate([np.clip(x * 2.2, 0, 1), np.clip(x * 2.0 - 0.55, 0, 1) * 0.85, np.clip(x * 2.4 - 1.6, 0, 1) * 0.7], -1)


def coil_layer(i_frame_song, glow):
    """the coil under everything: real footage of red-hot wire being coiled, colourised by temperature"""
    fr = COIL_CLIP[int(i_frame_song) % len(COIL_CLIP)]
    lum = fr.astype(np.float32).mean(2) / 255.0
    temp = np.clip((lum - 0.25) / 0.7, 0, 1) * glow
    return blackbody(temp) * 1.25


# ---------------------------------------------------------------- embers (conserved-ish particles)
class Embers:
    def __init__(s):
        s.p = np.zeros((0, 2), np.float32); s.v = np.zeros((0, 2), np.float32)
        s.life = np.zeros(0, np.float32); s.heat = np.zeros(0, np.float32)

    def spawn(s, mask, n, down=False):
        ys, xs = np.nonzero(mask)
        if len(xs) == 0 or n <= 0: return
        k = rng.integers(0, len(xs), n)
        p = np.stack([xs[k] * W / SW + rng.random(n) * 4, ys[k] * H / SH + rng.random(n) * 4], 1).astype(np.float32)
        v = np.stack([rng.normal(0, 0.8, n), rng.normal(-2.2 if not down else 0.4, 1.0, n)], 1).astype(np.float32)
        s.p = np.vstack([s.p, p]); s.v = np.vstack([s.v, v])
        s.life = np.concatenate([s.life, rng.uniform(1.0, 3.0, n).astype(np.float32)])
        s.heat = np.concatenate([s.heat, rng.uniform(0.6, 1.0, n).astype(np.float32)])

    def step(s, t, up=1.0):
        if len(s.p) == 0: return
        dt = 1 / FPS
        ph = s.p[:, 1] * 0.012 + t * 1.3
        s.v[:, 0] += np.sin(ph + s.p[:, 0] * 0.004) * 0.25
        s.v[:, 1] -= 0.10 * up * s.heat
        s.v *= 0.97
        s.p += s.v * 2.0
        s.life -= dt; s.heat *= 0.985
        k = (s.life > 0) & (s.p[:, 1] > -20) & (s.p[:, 0] > -20) & (s.p[:, 0] < W + 20) & (s.p[:, 1] < H + 20)
        s.p, s.v, s.life, s.heat = s.p[k], s.v[k], s.life[k], s.heat[k]

    def draw(s, img):
        if len(s.p) == 0: return img
        buf = np.zeros((H, W), np.float32)
        xi = np.clip(s.p[:, 0].astype(int), 0, W - 1); yi = np.clip(s.p[:, 1].astype(int), 0, H - 1)
        np.add.at(buf, (yi, xi), s.heat * np.clip(s.life, 0, 1) * 2.4)
        core = cv2.GaussianBlur(buf, (0, 0), 1.0) * 3
        halo = cv2.GaussianBlur(buf, (0, 0), 5.0) * 12
        e = blackbody(np.clip(core * 0.8 + 0.35, 0, 1)) * (core + halo)[..., None]
        return img + e


# ---------------------------------------------------------------- render
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def camera(img, t_in, dur, seed, punch):
    """slow push + drift inside the shot; a small 'laid down' settle on the cut onset"""
    u = t_in / max(dur, 1e-3)
    r = np.random.default_rng(seed)
    dx, dy = r.uniform(-1, 1, 2) * 18
    s = 1.04 + 0.06 * u + punch
    M = np.float32([[s, 0, (1 - s) * W / 2 + dx * u], [0, s, (1 - s) * H / 2 + dy * u]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


GRAIN = [(np.random.default_rng(900 + k).normal(0, 1, (H // 2, W // 2)).astype(np.float32)) for k in range(8)]
VIG = None


def finish(img, i, warm_flicker):
    global VIG
    if VIG is None:
        r = np.sqrt(((np.mgrid[0:H, 0:W][1] - W / 2) / (W / 2)) ** 2 + ((np.mgrid[0:H, 0:W][0] - H / 2) / (H / 2)) ** 2)
        VIG = (1 - 0.42 * np.clip(r - 0.35, 0, 1) ** 1.5).astype(np.float32)[..., None]
    g = cv2.resize(GRAIN[i % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    img = img * VIG * warm_flicker + g * 0.022
    # soft bloom on the hot parts
    hot = np.clip(img - 0.75, 0, None)
    img = img + cv2.GaussianBlur(hot, (0, 0), 14) * 0.9
    img = img / (1 + np.clip(img - 1, 0, None))  # soft shoulder
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


COIL_CLIP = None
GHOST_CLIP = None
GY, GX = np.mgrid[0:H, 0:W].astype(np.float32)
_HF = {}


def HF(si):
    if si not in _HF:
        _HF[si] = cv2.resize(fbm(500 + si, 3, 40), (W, H), interpolation=cv2.INTER_LINEAR)
    return _HF[si]


def main(preview=False):
    global COIL_CLIP
    n = int(round(DUR * FPS))
    # the coil runs underneath the burning prints (seen through the holes); 0.45x so it reads as slow heat
    coil_full = footage('coil', 0.0, 14.6)
    # build slowed, frame-blended coil index for the under-layer
    COIL_CLIP = coil_full[:105]
    global GHOST_CLIP
    GHOST_CLIP = footage('throne', 0.0, 4.4)
    clips = {}
    for si, (a, b, key, cin, sp, gmode, bmax, c) in enumerate(SHOTS):
        need = (b - a) * sp + 0.2
        clips[si] = footage(key, cin, need, fit='contain' if (key == 'crem' and cin < 4) else 'cover')
    em = Embers()
    frames = range(0, n, 6) if preview else range(n)
    out = []

    def gen():
        last_shot = -1; A = None; Ahi = None
        for i in frames:
            t = T0 + i / FPS
            # global accent pulse (measured onsets), decays ~0.25 s
            acc = sum(np.exp(-max(0, t - a) / 0.12) * (t >= a) for a in ACCENTS)
            if t >= SHOTS[-1][1]:
                # ---------------- the eighth frame: only the coil
                for (a, b, cin, clen) in COIL_SHOTS:
                    if a <= t < b: break
                else:
                    a, b, cin, clen = COIL_SHOTS[-1]
                u = (t - a) / (b - a)
                fpos = (cin + min(u, 1) * clen) * FPS
                f0 = int(fpos); fr = fpos - f0
                f0 = min(f0, len(coil_full) - 2)
                fa = coil_full[f0].astype(np.float32); fb = coil_full[f0 + 1].astype(np.float32)
                fr_img = (fa * (1 - fr) + fb * fr) / 255.0
                lum = fr_img.mean(2)
                # cooling with the master's tail; pulses on accents
                if t < 76.0:
                    glow = 1.0
                else:
                    glow = max(0.0, 1 - (t - 76.0) / (TAIL_BLACK - 76.0)) ** 1.4
                glow *= 1 + 0.25 * acc
                st = min(1, (t - 60.024) / 0.6)
                temp = np.clip((lum - 0.22) / 0.7, 0, 1) * glow
                img = blackbody(temp) * 1.3
                # (nostalgia) afterimage: on each measured tail accent the burnt throne flashes back inside the glow
                ghost = sum(np.exp(-max(0, t - g) / 0.35) * (t >= g) for g in GHOSTS)
                if ghost > 0.02:
                    gi = int((t - T0) * FPS) % len(GHOST_CLIP)
                    gl = np.asarray(GHOST_CLIP[gi], np.float32).mean(2) / 255.0
                    img = img + blackbody(gl * 0.85) * (ghost * 0.85) * (1 - np.clip(temp, 0, 1))[..., None]
                # the push: slow move into the coil
                s = 1.0 + 0.10 * (t - a) / (b - a)
                M = np.float32([[s, 0, (1 - s) * W / 2], [0, s, (1 - s) * H / 2]])
                img = cv2.warpAffine(img.astype(np.float32), M, (W, H))
                # heat shimmer
                ph = t * 5
                mx = GX + 2.2 * np.sin(GY * 0.035 + ph)
                my = GY + 1.4 * np.sin(GX * 0.02 + ph * 0.7)
                img = cv2.remap(img.astype(np.float32), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                # flash of the last print burning away at 60.024
                if st < 1:
                    img = img + (1 - st) ** 2 * 0.6 * np.array([1, 0.6, 0.25], np.float32)
                # ash still drifting down from the burnt prints, and new sparks off the wire
                small = cv2.resize(temp, (SW, SH))
                if t < TAIL_BLACK - 1:
                    em.spawn(small > 0.85, int(8 * glow * (1 + acc)))
                if t < 64.6:
                    em.spawn(np.ones((4, SW), bool) & True, int(10 * (1 - (t - 60) / 4.6)), down=True)
                em.step(t, up=0.4)
                img = em.draw(img)
                if t >= TAIL_BLACK:
                    img = np.zeros((H, W, 3), np.float32)
                yield finish(img, i, 1.0)
                continue
            si = max(k for k, s in enumerate(SHOTS) if s[0] <= t + 1e-6)
            a, b, key, cin, sp, gmode, bmax, (cx, cy) = SHOTS[si]
            t_in = t - a; d = b - a
            cl = clips[si]
            fpos = t_in * sp * FPS
            f0 = min(int(fpos), len(cl) - 1)
            base = grade(np.asarray(cl[f0]), gmode, t_in)
            punch = 0.035 * np.exp(-t_in / 0.15)
            base = camera(base, t_in, d, si, punch)
            if si != last_shot:
                small = cv2.resize((base * 255).astype(np.uint8), (SW, SH), interpolation=cv2.INTER_AREA)
                A = arrival_map(si, cx, cy, small)
                last_shot = si
            if bmax <= 0:
                # a flash of real fire between prints: no burn, just the footage, hot
                img = base * (1.15 + 0.3 * acc)
                em.step(t)
                img = em.draw(img)
                yield finish(img, i, 1.0)
                continue
            # burn progress: prints are laid cold, toast, then the front runs
            if si == len(SHOTS) - 1:
                # slow toast through the breakdown; ignition on the measured onset 57.702; gone at 60.024
                if t < 57.702:
                    p = -0.25 + 0.20 * (t - a) / (57.702 - a)
                else:
                    p = -0.05 + bmax * ease((t - 57.702) / (60.024 - 57.702)) ** 0.8
            else:
                p = -0.12 + (bmax + 0.12) * ease(t_in / d) ** 1.3
            p = p + 0.03 * acc
            Au = cv2.resize(A, (W, H), interpolation=cv2.INTER_CUBIC)
            Au = Au + (HF(si) - 0.5) * 0.025
            x = Au - p                       # >0 unburnt, <0 burnt
            toast = np.clip(1 - x / 0.18, 0, 1)          # browning ahead of the front
            charm = np.clip(-x / 0.035, 0, 1)            # black char
            hole = np.clip((-x - 0.05) / 0.04, 0, 1)     # burnt through
            rim = np.exp(-(x / 0.012) ** 2) * (p > -0.05)    # glowing edge
            # heat shimmer near the front
            sh = cv2.GaussianBlur(np.clip(1 - np.abs(x) / 0.1, 0, 1), (0, 0), 6)
            gy, gx = GY, GX
            mx = gx + sh * 3.0 * np.sin(gy * 0.05 + t * 9)
            my = gy + sh * 2.0 * np.sin(gx * 0.04 + t * 7)
            img = cv2.remap(base.astype(np.float32), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            brown = np.array([0.42, 0.24, 0.10], np.float32)
            tt = (toast ** 2)[..., None] * 0.75
            img = img * (1 - tt) + (img * brown * 1.4) * tt
            img = img * (1 - charm[..., None]) + charm[..., None] * np.array([0.035, 0.028, 0.024], np.float32)
            under = coil_layer(i * 0.45, 0.9 + 0.3 * acc)
            if si == len(SHOTS) - 1:
                # the card is thin: the coil underneath glows through it while it toasts
                bl = np.clip((t - a) / (57.702 - a), 0, 1) ** 1.5 * 0.22
                img = img + under * bl * (1 - charm[..., None])
            img = img * (1 - hole[..., None]) + under * hole[..., None]
            img = img + blackbody(np.clip(0.55 + rim * 0.5, 0, 1)) * (rim * 1.6)[..., None]
            # embers off the rim
            rims = cv2.resize(rim, (SW, SH)) > 0.5
            em.spawn(rims, int(min(160, rims.sum() * 0.15) * (1 + acc)))
            em.step(t)
            img = em.draw(img)
            # firelight flicker on the whole print as it burns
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
