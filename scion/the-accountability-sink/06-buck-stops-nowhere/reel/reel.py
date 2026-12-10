"""06 The Buck Stops Nowhere -- REEL.  master 89.30-144.40 s (55.1 s), 1280x720, 24 fps.

Fusion of three lineages from this film's layers, made to be watched:
  * Colloquy of Mirrors (mutation C, IOW:S013 x ALL:086): the buck is a hot spot of reflected
    lamp light that jumps desk to desk across real archival offices on measured onsets; it only
    ever comes to rest on the coffin, and a press flash opens "A moment of silence".
  * Stigmergy / Drip Ledger marks (mutation A, regime): the lyric of record "NOWHERE" is struck
    as red rubber-stamp ink onto the picture at each sung "nowhere"; the marks accumulate across
    cuts and never reverse.
  * OUL:cercle-vicieux: after the last chorus the reel runs its own shots BACKWARDS in reverse
    order (coffin carried back out, the paper handed back), ending on the first shot -- while the
    ink stays and the stamp runs dry.
Archive: per-clip rights record in source-ledger.json (see REEL.md "Repair"). Master unaltered (harness.write_reel).
"""
import os, sys, json, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
sys.path.insert(0, os.path.join(ROOT, 'sweep'))
import harness  # noqa: E402

W, H, FPS = 1280, 720, 24
T0, T1 = 89.30, 144.40
CLIPDIRS = [os.path.join(FILM, 'out', 'clips'), os.path.join(HERE, 'out', 'clips')]

# ------------------------------------------------------------------ measured audio
def measure():
    import librosa
    y, sr = librosa.load(os.path.join(ROOT, '.masters', '06.ogg'), sr=22050, mono=True)
    hop = 512
    oe = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=oe, sr=sr, hop_length=hop, units='time')
    st = oe[librosa.time_to_frames(on, sr=sr, hop_length=hop)] / oe.max()
    rms = librosa.feature.rms(y=y, hop_length=hop)[0]
    return dict(onsets=on, strength=st, rms=rms / rms.max(), hop_s=hop / sr)

AU = measure()
ON = AU['onsets']

def snap(t, tol=0.15):
    """nearest measured librosa onset within tol, else t (logged)."""
    k = int(np.argmin(np.abs(ON - t)))
    return float(ON[k]) if abs(ON[k] - t) <= tol else t

def rms_at(t):
    return float(AU['rms'][min(len(AU['rms']) - 1, int(t / AU['hop_s']))])

# ASR word times (src/asr.json) for every sung "nowhere" in the passage
ASR = json.load(open(os.path.join(ROOT, 'src', 'asr.json')))['06']
NOWHERE = [w[1] for s in ASR for w in s['words']
           if w[0].lower().strip(',.') == 'nowhere' and T0 <= w[1] <= T1]

# ------------------------------------------------------------------ shot list
# (src, in_s, speed, T_start, spots[(T, x, y)], push(z0, z1), centre(cx, cy), flags)
# T_start values are measured onsets (librosa, printed by `python3 reel.py cuts`).
# speed < 0 plays the footage backwards (cercle vicieux leg). speed 0 = freeze.
S = []
def shot(src, i, sp, t, spots=(), z=(1.0, 1.08), c=(0.5, 0.5), dx=0.0, **kw):
    S.append(dict(src=src, i=i, sp=sp, t=t, spots=list(spots), z=z, c=c, dx=dx, **kw))

# A  "Ask the manager, ask the board" x2 -- the light (the buck) hops desk to desk
shot('f2894ed0', 0.3, 1, T0, [(89.466, .52, .70), (90.488, .30, .80)], (1.02, 1.12), (.5, .55), dx=.02, lit=1, g=0.65)
shot('8a28a139', 14.5, 1, 91.371, [(91.371, .64, .72), (91.812, .40, .80)], (1.04, 1.12), (.5, .55), dx=-.03, lit=1, g=0.75)
shot('6bce1199', 3.2, 1, 93.042, [(93.042, .44, .74), (93.878, .70, .66)], (1.02, 1.10), (.5, .55), dx=.03, lit=1, g=0.8)
shot('bbccfe44', 1.5, 1, 94.737, [(94.737, .60, .58), (95.202, .40, .86)], (1.02, 1.08), (.5, .5), lit=1, freeze_at=95.89, g=0.85)
# B  "A moment of silence" -- press flash; the light finally comes to rest, on a shipping crate
#    (repair: the 1925 Westerveld funeral footage is withdrawn -- see REEL.md "Repair")
shot('e915961c', 0.3, 0.5, 96.223, [(96.223, .52, .50), (96.897, .48, .48)], (1.0, 1.14), (.5, .5), lit=1, flash=1, rest=1)
shot('985dc1bc', 9.0, 0.5, 98.917, [(98.917, .62, .62)], (1.04, 1.14), (.5, .5), dx=.02, lit=1, rest=1, g=1.6, spk=0.35)
# C  "Make it quick, make it quick" -- stamps, on every onset
shot('0c08c64c', 0.0, 1, 101.982, z=(1.14, 1.02), c=(.45, .5))
shot('33b03161', 0.3, 1, 102.632, z=(1.14, 1.02))
shot('8d1a8969', 0.5, 1, 103.213, z=(1.16, 1.03), c=(.45, .4))
shot('be0dce77', 0.2, 1, 103.677, z=(1.14, 1.02))
shot('fd5e545e', 0.8, 1, 104.304, z=(1.12, 1.02))
# D  "The people who made his fortune are still getting paid an hourly wage"
#    Bookbinders framed on hands and paper only (rows below the workers' faces)
shot('98d06e73', 9.0, 1, 104.722, z=(1.95, 2.10), c=(.62, .92), dx=.04)
shot('8a28a139', 37.2, 1, 106.998, z=(1.02, 1.10), dx=-.03)
shot('46ec5e38', 0.4, 1, 108.484, z=(1.0, 1.08))
# E  last chorus -- NOWHERE is stamped on the picture at each sung "nowhere"
shot('53af49c2', 8.0, 1, 109.784, z=(1.0, 1.10), c=(.5, .5))                 # bills handed over
shot('9332b65c', 1.2, 1, 112.477, z=(1.10, 1.0))                             # a dollar unfolded
shot('9332b65c', 4.0, 1, 114.173, z=(1.0, 1.08))                             # coin falls ("watch it fall")
shot('2efe7bdb', 4.5, 1, 115.868, z=(1.0, 1.08), c=(.5, .5))                 # cargo lifted
shot('b7c2d9ea', 0.3, 1, 117.563, z=(1.0, 1.10), c=(.5, .55), dx=.02)        # cart of bars ("pass it along")
shot('76552ec7', 13.0, 1, 119.234, z=(1.0, 1.08))
shot('f2894ed0', 4.0, 1, 120.930, z=(1.12, 1.02))
shot('0c08c64c', 0.05, 1, 121.998, z=(1.16, 1.04), c=(.45, .5))
shot('e915961c', 1.0, 0.6, 122.625, z=(1.0, 1.10), c=(.5, .5))              # the crate ("nobody's wrong")
# F  outro (quiet, -27 dB): the reel runs back on itself, recognisable shots first; the ink does not.
#    No onsets in 123.25-133.68, so the reverse leg changes by dissolves on measured beats
#    (beatgrids 125.597, 127.292, 128.987, 130.728, 132.400), then cuts on onsets again.
shot('e915961c', 6.5, -1.0, 125.597, [(125.597, .50, .45)], (1.10, 1.0), (.5, .5), lit=1, xfade=0.8, g=0.7)   # crate rises back out
shot('b7c2d9ea', 4.0, -1.0, 127.292, [(127.292, .55, .55)], (1.10, 1.0), (.5, .55), lit=1, xfade=0.6, g=0.8)  # cart rolls back
shot('2efe7bdb', 9.0, -1.0, 128.987, [(128.987, .50, .45)], (1.08, 1.0), (.5, .5), lit=1, xfade=0.6)   # cargo lowers back
shot('9332b65c', 5.6, -1.0, 130.728, [(130.728, .55, .40)], (1.08, 1.0), (.5, .5), lit=1, xfade=0.5, g=0.65)   # coin flies back up
shot('9332b65c', 3.2, -1.0, 132.400, [(132.400, .50, .55)], (1.08, 1.0), (.5, .5), lit=1, xfade=0.4, g=0.75)   # dollar folds back
shot('53af49c2', 10.6, -1, 133.677, [(133.677, .50, .50)], (1.10, 1.04), (.5, .5), lit=1, g=0.85)               # bills taken back
shot('98d06e73', 11.0, -1, 134.072, [(134.072, .50, .60)], (2.10, 1.95), (.62, .92), lit=1, g=0.8)             # hands, paper back
shot('6bce1199', 8.4, -1, 134.490, [(134.490, .70, .66), (135.3, .44, .74)], (1.10, 1.02), (.5, .55), lit=1, g=0.75)
shot('8a28a139', 20.0, -0.8, 136.139, [(136.139, .40, .80), (138.5, .64, .72)], (1.12, 1.0), (.5, .55), lit=1, g=0.8)
shot('bbccfe44', 7.0, -1, 140.481, [(140.481, .40, .86)], (1.08, 1.02), (.5, .5), lit=1, g=0.8)
shot('f2894ed0', 9.4, -0.6, 140.875, [(140.875, .30, .80), (141.49, .52, .70)], (1.14, 1.0), (.5, .55), lit=1, out_at=143.33, g=0.7)
for k, s in enumerate(S):
    s['t1'] = S[k + 1]['t'] if k + 1 < len(S) else T1

# ------------------------------------------------------------------ footage
_cache = {}
def src_frames(sid):
    if sid not in _cache:
        p = next(os.path.join(d, sid + '.mp4') for d in CLIPDIRS if os.path.exists(os.path.join(d, sid + '.mp4')))
        w0, h0 = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                     'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip().split(','))
        if h0 > 720: w0, h0 = int(w0 * 720 / h0) // 2 * 2, 720
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-vf', f'fps={FPS},scale={w0}:{h0}',
                              '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        n = len(raw) // (w0 * h0)
        _cache[sid] = np.frombuffer(raw[:n * w0 * h0], np.uint8).reshape(n, h0, w0)
    return _cache[sid]

def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

rng = np.random.default_rng(6)
GRAIN = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8) for _ in range(12)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.42 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3
VIG = np.clip(VIG, 0.35, 1).astype(np.float32)

def shot_image(s, T, fi):
    fr = src_frames(s['src'])
    if s.get('freeze_at') and T >= s['freeze_at']:
        Te = s['freeze_at']
    else:
        Te = T
    st = s['i'] + s['sp'] * (Te - s['t'])
    k = int(np.clip(round(st * FPS), 0, len(fr) - 1))
    img = fr[k].astype(np.float32) / 255.0
    h0, w0 = img.shape
    u = (T - s['t']) / max(1e-3, s['t1'] - s['t'])
    if s['z'][0] > s['z'][1]:    # punch-in on the cut that relaxes fast (accent on the onset)
        zz = s['z'][1] + (s['z'][0] - s['z'][1]) * math.exp(-(T - s['t']) / 0.18)
    else:
        zz = s['z'][0] + (s['z'][1] - s['z'][0]) * ease(u)
    # cover 16:9 from the source, zoom zz, drift dx, weave
    sc = max(W / w0, H / h0) * zz
    cx = s['c'][0] * w0 + s['dx'] * w0 * (u - 0.5)
    cy = s['c'][1] * h0
    cx = np.clip(cx, W / sc / 2, w0 - W / sc / 2); cy = np.clip(cy, H / sc / 2, h0 - H / sc / 2)
    wx, wy = rng_weave(fi)
    M = np.float32([[sc, 0, W / 2 - sc * cx + wx], [0, sc, H / 2 - sc * cy + wy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def rng_weave(fi):
    r = np.random.default_rng(1000 + fi)
    return r.normal(0, 0.7), r.normal(0, 0.9)

def autolevel(L):
    lo, hi = np.percentile(L[::8, ::8], (1.5, 99.3))
    L = np.clip((L - lo) / max(0.15, hi - lo), 0, 1)
    return L ** 0.92

# ------------------------------------------------------------------ the buck: reflected lamp light
def spot_pos(s, T):
    sp = s['spots']
    if not sp: return None
    p = sp[0][1:]
    for k in range(1, len(sp)):
        if T >= sp[k][0]:
            u = ease((T - sp[k][0]) / 0.14)   # mirror glint snaps across in ~3 frames
            a, b = sp[k - 1][1:], sp[k][1:]
            p = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    return p

def spot_mask(p, rad):
    d2 = ((xx - p[0] * W) ** 2 + ((yy - p[1] * H) * 1.25) ** 2) / (rad * rad)
    return np.exp(-d2).astype(np.float32)

# ------------------------------------------------------------------ the ink: NOWHERE rubber stamps
FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 120)
def stamp_patch(seed):
    r = np.random.default_rng(seed)
    tw = int(FONT.getlength('NOWHERE'))
    pw, ph = tw + 90, 210
    im = Image.new('L', (pw, ph), 0); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, pw - 8, ph - 8), 18, outline=255, width=12)
    d.rounded_rectangle((28, 28, pw - 28, ph - 28), 10, outline=255, width=4)
    d.text((45, 32), 'NOWHERE', font=FONT, fill=255)
    a = np.asarray(im, np.float32) / 255
    # uneven rubber: low-freq pressure x speckle
    lf = cv2.resize(r.random((6, 14)).astype(np.float32), (pw, ph), interpolation=cv2.INTER_CUBIC)
    sp = cv2.GaussianBlur(r.random((ph, pw)).astype(np.float32), (0, 0), 1.2)
    a = a * np.clip(0.55 + 0.6 * lf, 0, 1) * (sp > 0.38)
    a = cv2.GaussianBlur(a, (0, 0), 0.9)
    return a

PILE = 3       # repair: the 29-31 s pile-up hid the picture; keep it readable
STRIKES = []   # (time, x, y, angle, scale, strength, seed)
_r = np.random.default_rng(66)
POS = [(.27, .25), (.73, .76), (.72, .26), (.27, .75), (.50, .82),
       (.22, .22), (.78, .80), (.78, .20), (.22, .80), (.50, .16), (.50, .86)]
for j, t in enumerate(NOWHERE):
    ts = snap(t, 0.12)
    late = t > 125
    strength = 0.95 if not late else max(0.12, 0.42 - 0.06 * sum(1 for q in NOWHERE if 125 < q < t))
    x, y = POS[j % len(POS)]
    x += _r.uniform(-.03, .03); y += _r.uniform(-.03, .03)
    STRIKES.append((ts, x, y, _r.uniform(-14, 14), (0.95 if j == 4 else _r.uniform(0.62, 0.78)), strength, 100 + j))
PATCH = {s[6]: stamp_patch(s[6]) for s in STRIKES}

def ink_layer(T):
    a = np.zeros((H, W), np.float32)
    shake = 0.0
    for (ts, x, y, ang, scl, stren, seed) in STRIKES:
        if T < ts: continue
        age = T - ts
        sc = scl * (1 + 0.22 * math.exp(-age / 0.035))          # slam
        p = PATCH[seed]
        M = cv2.getRotationMatrix2D((p.shape[1] / 2, p.shape[0] / 2), ang, sc)
        M[0, 2] += x * W - p.shape[1] / 2; M[1, 2] += y * H - p.shape[0] / 2
        warped = cv2.warpAffine(p, M, (W, H))
        k = stren
        if T > 123.3 and ts < 123.3:                              # old ink soaks into the picture
            k *= 0.10 + 0.90 * math.exp(-(T - 123.3) / 2.0)
        later = [q[0] for q in STRIKES if ts < q[0] <= T]
        if len(later) >= PILE:                                    # repair: at most PILE fresh impressions;
            k *= 0.12 + 0.88 * math.exp(-(T - later[PILE - 1]) / 0.3)   # older ones sink to a ghost
        a = np.maximum(a, warped * k)
        shake = max(shake, 14 * stren * math.exp(-age / 0.09))
    return a, shake

INK = np.array([0.66, 0.08, 0.06], np.float32)

# ------------------------------------------------------------------ frame
_burn = {'k': None, 'm': None}
def frame(fi):
    T = T0 + fi / FPS
    k = max(j for j, s in enumerate(S) if s['t'] <= T + 1e-9)
    s = S[k]
    L = autolevel(shot_image(s, T, fi)) ** s.get('g', 1.0)   # repair: per-shot gamma (dark sources lifted)
    if s.get('xfade') and T - s['t'] < s['xfade'] and k > 0:      # slow dissolve where no onset exists
        u = ease((T - s['t']) / s['xfade'])
        L = u * L + (1 - u) * autolevel(shot_image(S[k - 1], T, fi)) ** S[k - 1].get('g', 1.0)
    ink, shake = ink_layer(T)
    lum = L
    if s.get('lit'):
        p = spot_pos(s, T)
        rest = s.get('rest')
        rad = (210 if rest else 150) * (1 + 0.04 * math.sin(T * 7.0))
        m = spot_mask(p, rad)
        if _burn['k'] != k: _burn['k'], _burn['m'] = k, np.zeros((H, W), np.float32)
        _burn['m'] = np.maximum(_burn['m'] * 0.985, m * 0.55)     # where blame was pointed stays exposed
        on = 1.0
        if s.get('out_at') and T >= s['out_at']:
            on = math.exp(-(T - s['out_at']) / 0.25)
        dim = 0.62 if T < 123.3 else 0.80   # repair: was 0.40 / 0.52 (outro read at luma ~45-55)
        light = dim + (1 - dim) * np.maximum(m * on, _burn['m'] * on)
        kk = s.get('spk', 1.0)
        lum = L * light + kk * (0.42 * m * on * (0.5 + 0.5 * L) + 0.45 * spot_mask(p, rad * 0.25) * on)   # hotter buck
    # grade: warm silver
    rgb = np.stack([lum * 1.03, lum * 0.985, lum * 0.90], -1)
    if s.get('flash'):
        f = math.exp(-(T - s['t']) / 0.45)
        rgb = rgb + f * 1.4
    # freeze: the room stops -- the picture holds, the light breathes down
    if s.get('freeze_at') and T >= s['freeze_at']:
        rgb = rgb * (1 - 0.5 * ease((T - s['freeze_at']) / 0.33))
    rgb = rgb * VIG[..., None]
    a = ink[..., None]
    rgb = rgb * (1 - a) + (INK * (0.30 + 0.85 * rgb.mean(-1, keepdims=True))) * a
    rgb = rgb + (GRAIN[fi % 12] * 0.03)[..., None]
    rgb *= 1 + 0.025 * math.sin(fi * 2.1)                          # projector flicker
    if T > 143.33:                                                 # last word "wrong." -> black at 144.10
        rgb *= max(0.0, 1 - (T - 143.33) / 0.77)
    out = np.clip(rgb * 255, 0, 255).astype(np.uint8)
    if shake > 0.5:
        r = np.random.default_rng(fi)
        out = np.roll(out, (int(r.normal(0, shake)), int(r.normal(0, shake * 0.6))), (1, 0))
    return out

def frames():
    n = int(round((T1 - T0) * FPS))
    for fi in range(n):
        if fi % 120 == 0: print(f'  frame {fi}/{n}', flush=True)
        yield frame(fi)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'cuts':
        for s in S:
            print(f"{s['t']:8.3f}  snap={snap(s['t']):8.3f}  {s['src']}  in={s['i']} sp={s['sp']}")
        print('nowhere strikes', [(round(a, 3), round(b[0], 3)) for a, b in zip(NOWHERE, STRIKES)])
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for t in sys.argv[2:]:
            Image.fromarray(frame(int((float(t) - T0) * FPS))).save(os.path.join(HERE, 'out', f'still_{t}.jpg'))
        sys.exit()
    harness.write_reel(frames(), os.path.join(HERE, 'out', 'reel.mp4'), '06', T0, T1 - T0, fps=FPS, w=W, h=H)
