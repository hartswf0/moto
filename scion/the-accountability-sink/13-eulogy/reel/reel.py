"""Film 13 "Eulogy For Warren Buffett" - REEL (1280x720, 24 fps, master 55.008-107.555 s, unaltered).

  python3 -I reel.py                 # onsets -> out/onsets.json, edl -> out/edl.json, render out/reel.mp4
  python3 -I reel.py --frames 0,300  # probe stills only (out/probe_<n>.jpg)

One continuous relay of attention, never returning (ALL:088 Le Quattro Volte + regime Succession):
the 1948 night-shift worker carries his crate into a dark doorway; at "Tell me which one of you" he is gone and
the dawn takes the frame. Each next holder grows into the frame ONLY where the current one has gone still
(Look A, measured stillness tenure), and the handover snaps shut on the measured downbeat hit that lands ~0.98 s
after every refrain onset. Inside each tenure one punch-in cut lands on the strongest measured onset.
Light compounds toward the end (Look D, interest on light) and the reel cuts on the master's last sample.
"""
import json, os, sys, math
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); ROOT = os.path.dirname(FILM)
sys.path.insert(0, os.path.join(FILM, 'src')); sys.path.insert(0, os.path.join(ROOT, 'sweep'))
import media, looks
from looks import smoothstep, crop169, value_noise, rank01, stillness_tenure, motion_crop

W, H, FPS = 1280, 720, 24
T0, T1 = 55.008, 107.555              # section boundary (beatgrids) -> master's last sample
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
CUES = looks.CUES; REPS = CUES['refrain_onsets']

# ------------------------------------------------------------------ measured onsets (librosa, master)
def onsets():
    p = os.path.join(OUT, 'onsets.json')
    if os.path.exists(p): return json.load(open(p))
    import librosa
    y, sr = librosa.load(os.path.join(ROOT, '.masters', '13.ogg'), sr=22050)
    hop = 256; _, yp = librosa.effects.hpss(y)
    res = {}
    for name, s in (('mix', y), ('perc', yp)):
        env = librosa.onset.onset_strength(y=s, sr=sr, hop_length=hop); env = env / env.max()
        on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units='time')
        st = env[librosa.time_to_frames(on, sr=sr, hop_length=hop)]
        res[name] = [[round(float(t), 3), round(float(v), 3)] for t, v in zip(on, st) if T0 - 1 < t < T1]
    res['params'] = 'librosa onset_strength/onset_detect, sr 22050, hop 256 (11.6 ms); perc = HPSS percussive part'
    json.dump(res, open(p, 'w'), indent=1); return res
ON = onsets()
PERC = np.array([o for o in ON['perc']], np.float32)

def nearest(t, lo=0.0, win=0.25):
    """Snap a target time to the measured percussive onset nearest to it (assert within win s)."""
    c = PERC[(PERC[:, 1] >= lo)]
    i = int(np.argmin(np.abs(c[:, 0] - t))); assert abs(c[i, 0] - t) <= win, (t, c[i])
    return float(c[i, 0]), float(c[i, 1])

# The downbeat hit sits ~0.98 s after each refrain onset (measured: 56.842 = 55.867 + 0.975, 62.740 = 61.765 + 0.975).
HITS = [nearest(r + 0.975)[0] for r in REPS[3:]]          # refrains 4..12 -> 9 hits

# ------------------------------------------------------------------ relay (no holder returns)
# cid, source in-point, grade tint
RELAY = [
    ('48e57102', 8.00, (0.82, 0.90, 1.06)),   # What Is Business? 1948: worker carries crate into the dark doorway (night)
    ('f96fce81', 0.00, (1.02, 0.96, 0.98)),   # Low-Lying Fog: first pink light
    ('d9902e1d', 4.00, (1.05, 0.98, 0.90)),   # Bird On A Wire: sunrise through cloud
    ('5968b39b', 0.00, (1.02, 1.00, 0.95)),   # Loading Tank And Railroad Spur In Morning
    ('d7afd25e', 2.00, (1.06, 0.98, 0.88)),   # Barn rafters: hard light, dust
    ('34dfbaf9', 0.00, (1.02, 1.00, 0.96)),   # Swallows chasing an intruder (the event)
    ('232e5533', 0.00, (1.00, 0.98, 0.95)),   # This is Coffee 1961: the pot, the hands, the little dial
    ('7258f9e7', 0.00, (1.02, 0.99, 0.94)),   # Foggy field time-lapse
    ('2040b895', 0.00, (1.06, 0.98, 0.86)),   # Morning Tree: light compounds to the end
]
COL = 2.4    # colonisation lead before each handover hit (s)
# holder k reigns [START[k], START[k+1]); handover k->k+1 snaps on HITS[k+1]
START = [T0] + HITS[1:]
assert len(START) == len(RELAY), (len(START), len(RELAY))
END = START[1:] + [T1]
PLAY0 = [T0] + [s - COL for s in START[1:]]   # when each holder's footage starts to play (1.0x, once, contiguous)

def src_time(k, t): return RELAY[k][1] + (t - PLAY0[k])
for k, (cid, s0, _) in enumerate(RELAY):
    need = src_time(k, END[k]); assert need <= media.duration(cid) + 1e-3, (cid, need, media.duration(cid))

# punch-in: strongest measured perc onset inside the tenure, clear of the colonisation window and the first 1.2 s
def _punch(k):
    lo, hi = START[k] + 1.2, END[k] - COL - 0.3
    c = PERC[(PERC[:, 0] > lo) & (PERC[:, 0] < hi)]
    if len(c) == 0: return None
    return float(c[np.argmax(c[:, 1]), 0]), float(c[np.argmax(c[:, 1]), 1])
PUNCH = [_punch(k) for k in range(len(RELAY))]

def _target(k):
    """Punch-in centre = measured motion-energy centroid of the holder over its tenure (160x90 field)."""
    cid = RELAY[k][0]; m = media.motion(cid).astype(np.float32)
    a, b = int(src_time(k, START[k]) * FPS), int(src_time(k, END[k]) * FPS)
    f = motion_crop(cid, m[a:max(a + 1, b)].sum(0))
    if f.sum() < 1e-3: return 0.5, 0.45
    yy, xx = np.mgrid[0:f.shape[0], 0:f.shape[1]]
    cx, cy = (f * xx).sum() / f.sum() / f.shape[1], (f * yy).sum() / f.sum() / f.shape[0]
    return float(0.5 + 0.7 * (cx - 0.5)), float(0.5 + 0.7 * (cy - 0.5))
TARGET = [_target(k) for k in range(len(RELAY))]

# ------------------------------------------------------------------ camera, light
def camera(k, t):
    """(zoom, cx, cy) for holder k at master time t: slow push + drift, punch-in on its measured onset, gate weave."""
    s = t - PLAY0[k]; span = END[k] - PLAY0[k]
    u = np.clip(s / span, 0, 1)
    z = 1.06 + 0.12 * u
    tx, ty = TARGET[k]
    cx = 0.5 + (tx - 0.5) * 0.25 * u + 0.012 * math.sin(0.7 * t + k)
    cy = 0.5 + (ty - 0.5) * 0.25 * u
    p = PUNCH[k]
    if p and t >= p[0]:
        e = 1 - math.exp(-(t - p[0]) / 0.06)          # a cut with a 1-frame settle
        z *= 1 + 0.34 * e + 0.04 * (t - p[0]) / 3.0
        cx += (tx - cx) * 0.6 * e; cy += (ty - cy) * 0.6 * e
    if k == len(RELAY) - 1:                            # last holder: long push into the light
        z = 1.05 + 0.30 * smoothstep(u)
    # gate weave (deterministic)
    n = int(round(t * FPS)); r = np.random.default_rng(n * 31 + 5)
    cx += r.normal(0, 0.0012); cy += r.normal(0, 0.0012)
    return z, cx, cy

def accent(t):
    """Light kick from measured percussive onsets (exp decay 0.22 s), plus a flash on handover hits."""
    past = PERC[(PERC[:, 0] <= t) & (PERC[:, 0] > t - 1.0)]
    g = float((past[:, 1] * np.exp(-(t - past[:, 0]) / 0.22)).sum()) if len(past) else 0.0
    fl = sum(math.exp(-(t - h) / 0.09) for h in HITS[1:] if 0 <= t - h < 0.5)
    return 0.07 * g, 0.22 * fl

def dawn(t):
    """Global exposure arc: night -> morning; then the last holder's light compounds (Look D's interest)."""
    base = 0.80 + 0.22 * smoothstep((t - 60.0) / 30.0)
    glow = 0.0
    if t >= START[-1]:
        # compounds per beat (beat ~0.369 s, 4 %/beat) from the last handover, normalised so it ends at 0.55
        b = (t - START[-1]) / 0.369; bmax = (T1 - START[-1]) / 0.369
        glow = 0.55 * (1.04 ** b - 1) / (1.04 ** bmax - 1)
    return base, glow

# ------------------------------------------------------------------ pictures
_SRCF = {}
def source(k, t):
    cid = RELAY[k][0]
    ts = min(max(src_time(k, t), 0.0), media.duration(cid) - 0.05)
    a = media.frame(cid, ts)
    if cid == '48e57102': a = np.repeat(a.mean(2, keepdims=True), 3, 2)     # true B&W
    a = crop169(a) * np.array(RELAY[k][2], np.float32)
    return np.clip(a, 0, 1)

def shot(k, t):
    a = source(k, t); h, w = a.shape[:2]
    z, cx, cy = camera(k, t)
    bw, bh = w / z, h / z
    x0 = np.clip(cx * w - bw / 2, 0, w - bw); y0 = np.clip(cy * h - bh / 2, 0, h - bh)
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8)).transform((W, H), Image.EXTENT,
                                                                     (x0, y0, x0 + bw, y0 + bh), Image.BICUBIC)
    im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    return np.asarray(im, np.float32) / 255

def matte(k, t, p):
    """Look A: which pixels the incoming holder takes first = where outgoing holder k has been still longest."""
    cid = RELAY[k][0]
    T = motion_crop(cid, stillness_tenure(cid, src_time(k, t)))
    score = 0.6 * rank01(T) + 0.4 * value_noise(1000 + k, T.shape)
    sm = Image.fromarray(score.astype(np.float32)).resize((640, 360), Image.BICUBIC)
    sm = np.asarray(sm, np.float32)
    sm = np.asarray(Image.fromarray((np.clip(sm, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    sm = rank01(sm + 1e-4 * value_noise(2000 + k, sm.shape))
    a = np.clip((sm - (1 - p)) / 0.05 + 0.5, 0, 1).astype(np.float32)
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
                   .filter(ImageFilter.GaussianBlur(2)), np.float32)[..., None] / 255
    return a

def holder_at(t):
    for k in range(len(RELAY)):
        if START[k] <= t < END[k]: return k
    return len(RELAY) - 1

def render(n):
    t = T0 + n / FPS
    k = holder_at(t)
    img = shot(k, t)
    meta = dict(n=n, t=round(t, 3), holder=RELAY[k][0], col=0.0)
    if k + 1 < len(RELAY) and t >= END[k] - COL:
        p = 0.68 * float(smoothstep((t - (END[k] - COL)) / COL)) ** 1.3
        a = matte(k, t, p)
        inc = shot(k + 1, t)
        rim = a * (1 - a) * 4
        img = img * (1 - a) + inc * a + rim * np.array([0.10, 0.075, 0.04], np.float32)
        meta['col'] = round(p, 3)
    base, glow = dawn(t); acc, fl = accent(t)
    img = img * (base + acc + fl)
    if glow > 0:
        lum = img.mean(2, keepdims=True)
        img = img + glow * (np.array([1.0, 0.93, 0.78], np.float32) - img) * (0.35 + 0.65 * lum)
    img = looks.finish(np.clip(img, 0, 1), t, 13)
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), meta

def edl():
    rows = []
    for k, (cid, s0, _) in enumerate(RELAY):
        rows.append(dict(holder=cid, title=media.CLIPS[cid]['title'], plays_from=round(PLAY0[k], 3),
                         reign=[round(START[k], 3), round(END[k], 3)], src_in=round(src_time(k, PLAY0[k]), 3),
                         src_out=round(src_time(k, END[k]), 3), punch=PUNCH[k], punch_target=TARGET[k]))
    d = dict(passage=[T0, T1], handover_hits=HITS, refrain_onsets_used=REPS[3:], colonise_lead_s=COL, relay=rows)
    json.dump(d, open(os.path.join(OUT, 'edl.json'), 'w'), indent=1); return d

if __name__ == '__main__':
    NF = int(round((T1 - T0) * FPS))
    if '--frames' in sys.argv:
        for n in map(int, sys.argv[sys.argv.index('--frames') + 1].split(',')):
            im, m = render(n); Image.fromarray(im).save(os.path.join(OUT, 'probe_%04d.jpg' % n), quality=90); print(m)
        sys.exit()
    print(json.dumps(edl(), indent=1))
    from multiprocessing import Pool
    import harness
    with Pool(4) as pool:
        metas = []
        def gen():
            for im, m in pool.imap(render, range(NF), chunksize=6):
                metas.append(m); yield im
        harness.write_reel(gen(), os.path.join(OUT, 'reel.mp4'), '13', T0, T1 - T0)
    json.dump(metas, open(os.path.join(OUT, 'frames.json'), 'w'))
    print('frames', NF)
