"""09 The Gospel of the Golden Calf: SCION mutation layer. Three hybrid looks, each MESA:M2 (convex glass shards,
own normals, separate specular pass, stochastic motion blur, computed rack focus, plate behind) crossed with one graft:

  A  ARMONICA   x IOW:S083 Glass Harmonica   resonator bank on the master pulls each shard home (Resonance, literal);
                                             paper-strip ledger (album motif from 03) records each lock-in.
  B  MAREY PLATE x IOW:S081 Chronophotographic gun  keyed walking calf, 12 Hz shutter + press flash on onsets onto one
                                             fixed plate that records ONLY the specular pass: the flash never shows the body
                                             (album motif from 12).
  C  STYRENE TOUR x OUL:le-chant-du-styrene  each shard is a thin convex lens imaging archive footage, edited as a
                                             reverse manufacturing tour (finish <- mold <- pour <- stock) on 6-beat hemistichs.

usage (from mutations/):  python3 -I src/mutations.py sheet | test [A|B|C] | measure
Deterministic; single process (OMP threads 1)."""
import os, sys, json, subprocess, numpy as np
os.environ.setdefault('OMP_NUM_THREADS', '1')
sys.path.insert(0, os.path.dirname(__file__))
import calf
from calf import W, H
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = '/home/user/moto/scion/the-accountability-sink'
MUT = f'{ROOT}/09-golden-calf/mutations'
FPS = 24
D = np.load(f'{MUT}/out/analysis.npz')
BG = json.load(open(f'{ROOT}/src/beatgrids.json'))['09']
BEATS = np.array(BG['beat_times']); SECS = BG['sections']
QUIET = (SECS[8]['t0'], SECS[8]['t1'])          # 201.665-218.871, -26.9 dB (measured)
SH = calf.build_shards()
N = len(SH)
FREQ = D['freqs']; En = D['En']; NF = En.shape[1]
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONTM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'

# ---------------- genome ----------------
G = dict(Q=30.0, f_lo=98.0, f_hi=1568.0, lock_quantile=0.15, scatter_r=(260, 640), ring_px=2.5,
         subframes=3, shutter=0.5, marey_hz=12.0, marey_tau=0.8, flash_min=0.30, gait_beats=2.0,
         walk_px_s=110.0, lens_cover=0.55, prism=14.0, hemistich_beats=6, seed=calf.SEED)

# ---------------- Resonance (shared by all looks; literal in A) ----------------
# tilt compensation: bowl sensitivity fitted to the master's mean spectral tilt (log-log line), so that a bowl
# locks because its pitch is played, not because it is low.
Wfin = (En ** 2).sum(1) / FPS
pf = np.polyfit(np.log(FREQ), np.log(Wfin), 1)
GAIN = np.exp(-0.5 * np.polyval(pf, np.log(FREQ)))[:, None]   # amplitude gain
Ec = En * GAIN / np.percentile(En * GAIN, 99)
Wc = np.cumsum(Ec ** 2, 1) / FPS                             # absorbed energy per bowl
THETA = np.quantile(Wc[:, int(QUIET[0] * FPS)], G['lock_quantile'])  # 85% of bowls locked by the drop
LOCK_T = np.array([np.argmax(Wc[i] >= THETA) / FPS if Wc[i, -1] >= THETA else np.inf for i in range(N)])


def fidx(t): return int(np.clip(round(t * FPS), 0, NF - 1))


def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def beat_float(t):
    i = np.searchsorted(BEATS, t) - 1
    if i < 0: return t / (BEATS[1] - BEATS[0]) - 1
    if i >= len(BEATS) - 1: return len(BEATS) - 1 + (t - BEATS[-1]) / (BEATS[-1] - BEATS[-2])
    return i + (t - BEATS[i]) / (BEATS[i + 1] - BEATS[i])


def section_of(t):
    for k, s in enumerate(SECS):
        if s['t0'] <= t < s['t1']: return k, s
    return len(SECS) - 1, SECS[-1]


# ---------------- painted plate (M2: painted plate behind; M4: vast empty ground) ----------------
def painted_plate():
    rng = np.random.default_rng(G['seed'])
    y = np.arange(H)[:, None] / H
    sky = np.stack([0.05 + 0.10 * y, 0.05 + 0.08 * y, 0.10 + 0.10 * y], -1) * np.ones((1, W, 1))
    glow = np.exp(-((np.arange(H)[:, None] - calf.GROUND) / 40.0) ** 2) * np.ones((1, W))
    sky += glow[..., None] * np.array([0.22, 0.12, 0.05])
    gr = (np.arange(H)[:, None] >= calf.GROUND) * np.ones((1, W))
    gy = np.clip((np.arange(H)[:, None] - calf.GROUND) / (H - calf.GROUND), 0, 1)
    ground = np.stack([0.20 - 0.12 * gy, 0.13 - 0.08 * gy, 0.07 - 0.04 * gy], -1) * np.ones((1, W, 1))
    img = sky * (1 - gr[..., None]) + ground * gr[..., None]
    n = np.array(Image.fromarray((rng.random((H // 8, W // 8)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255.
    img *= (0.85 + 0.3 * n[..., None])
    return np.clip(img, 0, 1)


PLATE = painted_plate()
_blur_cache = {}


def blurred(img, r, key):
    r = round(r * 2) / 2
    if r <= 0: return img
    k = (key, r)
    if k not in _blur_cache:
        if len(_blur_cache) > 24: _blur_cache.clear()
        im = Image.fromarray((img * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
        _blur_cache[k] = np.asarray(im) / 255.
    return _blur_cache[k]


def sample(img, X, Y):
    xi = np.clip(X.astype(int), 0, W - 1); yi = np.clip(Y.astype(int), 0, H - 1)
    return img[yi, xi]


def rack(t):
    """M2: rack focus as one computed event: at the drop (start of the quiet section) focus leaves the plain
    (sharp plate) and lands on the calf (plate blurs to r=6 in 1.2 s)."""
    return 6.0 * smooth((t - QUIET[0]) / 1.2)


# ================= LOOK A: ARMONICA =================
def shard_state_A(s, t):
    i = s.id; r = s.rnd
    l = smooth(Wc[i, fidx(t)] / THETA)
    ang = 2 * np.pi * r[0] + 0.04 * t * (1 if r[1] > .5 else -1)
    R = G['scatter_r'][0] + (G['scatter_r'][1] - G['scatter_r'][0]) * r[2]
    off = np.array([np.cos(ang), np.sin(ang) * 0.6]) * R * (1 - l) ** 1.5
    e = Ec[i, fidx(t)]
    vib = G['ring_px'] * min(e, 2.0) * np.sin(2 * np.pi * FREQ[i] * t) * np.array([np.cos(7 * r[3]), np.sin(7 * r[3])])
    return s.c + off + vib, l, e, (1 - l) * (3 * r[1] + 0.3 * t)


def render_A(t, sub=None):
    sub = sub or G['subframes']
    rng = np.random.default_rng(int(t * 1000))
    acc = np.zeros((H, W, 3))
    plate = blurred(PLATE, rack(t), 'P')
    L = np.array([np.cos(0.15 * t) * 0.6, -0.55, 0.6])
    for j in range(sub):
        tt = t + (j + rng.random()) / sub * G['shutter'] / FPS     # stochastic motion blur
        cv = plate.copy()
        for s in sorted(SH, key=lambda s: smooth(Wc[s.id, fidx(tt)] / THETA)):   # far (unlocked) first
            p, l, e, spin = shard_state_A(s, tt)
            n = calf.rot_normals(s.n, spin)
            spec, dif = calf.specular(n, L, 70)
            refr = sample(plate, p[0] + s.lx + n[..., 0] * G['prism'] * 1.5, p[1] + s.ly + n[..., 1] * G['prism'] * 1.5)
            glow = min(e, 2.5)
            rgb = refr * s.tint * 0.55 + s.tint * dif[..., None] * (0.10 + 0.22 * l) + s.tint * 0.35 * glow \
                + spec[..., None] * (0.25 + 1.2 * glow) * np.array([1, .95, .85])
            rgb[s.edge] *= 0.25
            al = np.where(s.mask, 0.35 + 0.65 * l, 0)
            calf.paste(cv, s, p[0], p[1], rgb, al)
        acc += cv
    img = np.clip(acc / sub, 0, 1)
    return ledger_strip(img, t)


def ledger_strip(img, t):
    """Album motif (03): the paper strip as ledger. A strip bound to running time (40 px/s, 'now' at x=880)
    where every bowl that locks is printed as a tick (height = log pitch) and the summed ring is inked as a trace."""
    im = Image.fromarray((img * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    y0, y1, nx, v = 492, 532, 880, 40.0
    d.rectangle([0, y0, W, y1], fill=(222, 212, 188))
    fnt = ImageFont.truetype(FONTM, 9)
    for sec in range(int(t - 24), int(t) + 1):
        if sec < 0 or sec % 5: continue
        x = nx - (t - sec) * v
        d.line([x, y0, x, y0 + 4], fill=(120, 110, 90)); d.text((x + 2, y0 + 1), f'{sec // 60}:{sec % 60:02d}', font=fnt, fill=(120, 110, 90))
    for i in np.where(LOCK_T <= t)[0]:
        x = nx - (t - LOCK_T[i]) * v
        if x < 0: continue
        h = 6 + 22 * np.log(FREQ[i] / G['f_lo']) / np.log(G['f_hi'] / G['f_lo'])
        d.line([x, y1 - 2, x, y1 - 2 - h], fill=(150, 30, 20), width=1)
    tr = Ec[:, max(0, fidx(t) - int(nx / v * FPS)):fidx(t) + 1].mean(0)
    xs = nx - (len(tr) - 1 - np.arange(len(tr))) * v / FPS
    pts = [(x, y1 - 3 - min(26, 26 * q / 1.2)) for x, q in zip(xs, tr)]
    if len(pts) > 1: d.line(pts, fill=(30, 30, 40), width=1)
    d.line([nx, y0, nx, y1], fill=(200, 40, 30), width=1)
    return np.asarray(im) / 255.


# ================= LOOK B: MAREY PLATE =================
_tg = np.arange(0, D['dur'] + 1, 1 / 240.)
_speed = np.where((_tg >= QUIET[0]) & (_tg < QUIET[1]), 0.0, 1.0)
_speed = np.convolve(_speed, np.ones(120) / 120, 'same')          # 0.5 s ease into / out of the keyed hold
_bf = np.interp(_tg, BEATS, np.arange(len(BEATS)))
_phase = np.cumsum(np.gradient(_bf) * _speed) / G['gait_beats']   # gait entrained to the beat (1 cycle / 2 beats)
_xw = np.cumsum(_speed) / 240. * G['walk_px_s']
_XQ = _xw[int(QUIET[0] * 240)]

KEYS = np.radians([22, 4, -20, 2])   # dope sheet: contact, passing, contact, passing (leg swing about hip)
LEGPH = {'fore_near': 0.0, 'hind_far': 0.0, 'fore_far': 0.5, 'hind_near': 0.5}


def catmull(keys, ph):
    n = len(keys); u = (ph % 1) * n; i = int(u); f = u - i
    p0, p1, p2, p3 = (keys[(i + k) % n] for k in (-1, 0, 1, 2))
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)


def pose_B(t):
    k = int(np.clip(t * 240, 0, len(_tg) - 1)); ph = _phase[k]
    x = ((_xw[k] - _XQ + 760) % 1500) - 760          # keyed so the hold lands at centre frame
    bob = -4 * abs(np.sin(2 * np.pi * ph))                 # weight: body drops on contact
    out = {}
    for part in calf.PARTS:
        a = 0.0
        if part in LEGPH: a = catmull(KEYS, ph + LEGPH[part])
        elif part == 'head': a = 0.06 * np.sin(2 * np.pi * ph + 1.0)
        elif part == 'tail': a = 0.15 * np.sin(2 * np.pi * ph * 0.5)
        out[part] = (a, np.array([x, bob]))
    return out


def shard_xform(s, pose):
    a, tr = pose[s.part]
    pv = s.pivot if s.part != 'head' else np.array(calf.PARTS['body'][1])
    d = s.c - s.pivot; c, sn = np.cos(a), np.sin(a)
    if s.part in ('head', 'tail') or s.part in LEGPH:
        p = s.pivot + np.array([c * d[0] - sn * d[1], sn * d[0] + c * d[1]])
    else: p = s.c.copy()
    return p + tr, a


def exposure_B(t, L, gain, sp=150, resonant=False):
    """One exposure of the plate: SPECULAR PASS ONLY (no beauty pass is ever computed in look B)."""
    ex = np.zeros((H, W, 3)); pose = pose_B(t)
    for s in SH:
        res = 0.15 + min(Ec[s.id, fidx(t)], 2.0) if resonant else 1.0   # flash exposes a shard by its bowl's ring
        p, a = shard_xform(s, pose)
        n = calf.rot_normals(s.n, a)
        spec, _ = calf.specular(n, L, sp)
        calf.paste(ex, s, p[0], p[1], spec[..., None] * gain * res * np.array([1.0, 0.92, 0.75]), np.where(s.mask, 1.0, 0))
    return ex


ONS = [(t, s) for t, s in zip(D['on_t'], D['on_s']) if s >= G['flash_min']]


def daylight(t):
    """The key light goes out with the drop (0.6 s) and returns at the section after: in the quiet the calf is
    exposed only by the press flash, and only where a bowl rings."""
    return 1 - smooth((t - QUIET[0]) / 0.6) + smooth((t - QUIET[1]) / 0.6)


def events_B(a, b):
    ev = [(k / G['marey_hz'], 'shutter', 0.12 * daylight(k / G['marey_hz'])) for k in range(int(np.ceil(a * G['marey_hz'])), int(np.ceil(b * G['marey_hz'])))
          if a <= k / G['marey_hz'] < b]
    ev += [(t, 'flash', 3.0 * s) for t, s in ONS if a <= t < b]
    return sorted(ev)


class MareyPlate:
    def __init__(self, t0):
        self.t = t0 - 6 * G['marey_tau']; self.P = np.zeros((H, W, 3)); self.log = []

    def advance(self, t):
        for te, kind, g in events_B(self.t, t):
            self.P *= np.exp(-(te - self.t) / G['marey_tau']); self.t = te
            L = [0.05, 0.02, 1.0] if kind == 'flash' else [-0.5, -0.7, 0.55]   # flash on the lens axis; daylight key
            self.P += exposure_B(te, L, g, 500 if kind == 'flash' else 120, kind == 'flash'); self.log.append((te, kind))
        self.P *= np.exp(-(t - self.t) / G['marey_tau']); self.t = t

    def image(self):
        P = np.asarray(Image.fromarray(np.clip(self.P * 120, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) / 120.
        img = 1 - np.exp(-1.6 * (self.P + 0.6 * P))
        img = img * np.array([1.0, 0.93, 0.78])
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for x in range(0, W, 20):      # Marey's graduated scale on the ground of the black shed
            d.line([x, calf.GROUND + 4, x, calf.GROUND + (12 if x % 100 == 0 else 7)], fill=(70, 70, 70))
        d.line([0, calf.GROUND + 4, W, calf.GROUND + 4], fill=(55, 55, 55))
        return np.asarray(im) / 255.


def render_B(t, plate=None):
    plate = plate or MareyPlate(t)
    plate.advance(t)
    return plate.image(), plate


# ================= LOOK C: STYRENE REVERSE TOUR =================
TOUR = [('finish', '762a66c8-058a-55ce-96be-4fff9fa18da9', 12.0),
        ('mold', '60a7358b-45a7-53d9-9bf4-6c092398ac18', 2.0),
        ('pour', '1fabd60a-0b0c-5b83-9fce-d3dd3917041a', 1.5),
        ('stock', 'f221f77a-fc74-5c85-b2cb-134450db29f8', 3.0)]
EDGES = {('raw_stock', 'pour'), ('pour', 'mold'), ('mold', 'finish')}   # forward process graph (direct edges)
STEP_IN = {'stock': 'raw_stock'}


# every hemistich (6 beats) of every section, in order: the edit list of look C
HEMI = []
for _k, _s in enumerate(SECS):
    _b = _s['beat0']; _h = 0
    while _b < _s['beat1'] - 1e-6:
        HEMI.append((_k, _h, _b)); _b += G['hemistich_beats']; _h += 1


def tour_step(t):
    """Step = hemistich index within the section mod 4, so each section restarts the reverse tour at 'finish'.
    A step resumes its shot where its previous visit left off (visits x hemistich length), so footage never repeats."""
    k, sec = section_of(t)
    b = beat_float(t) - sec['beat0']
    h = int(np.floor(b / G['hemistich_beats']))
    t_start = np.interp(sec['beat0'] + h * G['hemistich_beats'], np.arange(len(BEATS)), BEATS)
    st = h % 4
    gi = [j for j, (kk, hh, _) in enumerate(HEMI) if kk == k and hh == h][0]
    visits = sum(1 for kk, hh, _ in HEMI[:gi] if hh % 4 == st)
    hemi_s = G['hemistich_beats'] * float(np.median(np.diff(BEATS)))
    return st, max(0.0, t - t_start), k, h, visits * hemi_s


_frame_cache = {}


def archive_frame(clip, t):
    key = (clip, round(t * 12) / 12)          # archive read at 12 fps (a cut every hemistich, motion inside)
    if key in _frame_cache: return _frame_cache[key]
    if len(_frame_cache) > 64: _frame_cache.clear()
    src = f'{MUT}/out/clips/{clip}.mp4'
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                               capture_output=True, text=True).stdout)
    ts = key[1] % max(0.1, dur - 0.2)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ts:.3f}', '-i', src, '-frames:v', '1', '-vf',
                          f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    img = np.frombuffer(raw, np.uint8).reshape(H, W, 3) / 255.
    _frame_cache[key] = img
    return img


def render_C(t, sub=None):
    st, dt, k, h, prior = tour_step(t)
    name, clip, tin = TOUR[st]
    fr = archive_frame(clip, tin + prior + dt)
    lum = fr.mean(-1, keepdims=True)
    mono = lum * np.array([1.0, 0.82, 0.55])                 # gold-toned archive
    plate = blurred(np.clip(mono * 0.40, 0, 1), 2.0 + rack(t), 'C%d%s' % (st, round((prior + dt) * 12)))
    cv = plate.copy()
    src = np.clip(mono * 1.35, 0, 1)
    L = np.array([np.cos(0.21 * t) * 0.7, -0.5, 0.55])
    for s in SH:
        e = Ec[s.id, fidx(t)]
        r = np.sqrt(s.area / np.pi)
        # thin convex lens looking at the distant plate: each shard forms its own inverted, reduced image of the WHOLE
        # archive frame (fly's-eye). The ringing bowl (Resonance) is a stronger lens: its image grows by up to 40%.
        kk = -(G['lens_cover'] * W) / (2 * r) / (1 + 0.4 * min(e, 1.0))
        n = s.n
        X = W / 2 + s.lx * kk + n[..., 0] * G['prism']
        Y = H / 2 + s.ly * kk + n[..., 1] * G['prism']
        img = sample(src, X, Y)
        spec, dif = calf.specular(n, L, 70)
        rgb = img * (0.70 + 0.3 * dif[..., None]) + s.tint * 0.06 + spec[..., None] * np.array([1, .95, .85]) * 0.8
        rgb[s.edge] *= 0.2
        calf.paste(cv, s, s.c[0], s.c[1], rgb)
    im = Image.fromarray((np.clip(cv, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for j in range(4):                                         # tour position: four marks, no words
        x = 40 + j * 22
        d.ellipse([x, 500, x + 10, 510], outline=(200, 170, 110), fill=(230, 190, 90) if j == st else None)
    return np.asarray(im) / 255.


# ---------------- moments (measured) ----------------
def moments():
    on_t, on_s = D['on_t'], D['on_s']
    def strongest(a, b):
        m = (on_t >= a) & (on_t < b); return float(on_t[m][np.argmax(on_s[m])])
    m1 = strongest(SECS[1]['t0'], SECS[1]['t0'] + 2.5)
    m2 = strongest(SECS[7]['t0'], SECS[7]['t1'])
    m3 = strongest(QUIET[0] + 2.5, QUIET[0] + 5.0)
    return [(m1, 'section 2 entry, strongest onset in first 2.5 s'), (m2, 'section 8, strongest onset'),
            (m3, 'DEFINING: quiet section (-26.9 dB), strongest onset 2.5-5 s in')]


def mmss(t): return f'{int(t // 60)}:{t % 60:05.2f}'


LOOKS = [('A', 'ARMONICA', 'IOW:S083 Glass Harmonica', 'bowl resonator bank -> shard lock-in; ledger strip (motif 03)', render_A),
         ('B', 'MAREY PLATE', 'IOW:S081 Chronophotographic gun', '12 Hz shutter + onset flash, specular pass only (motif 12)', None),
         ('C', 'STYRENE TOUR', 'OUL:le-chant-du-styrene', 'convex shard lenses on archive; reverse tour on hemistichs', render_C)]


def render_look(code, t):
    if code == 'A': return render_A(t)
    if code == 'B': return render_B(t)[0]
    return render_C(t)


def sheet():
    MS = moments()
    cw, ch, lw, hh = 480, 270, 230, 46
    out = Image.new('RGB', (lw + 3 * cw + 4 * 6, 70 + 3 * (ch + hh + 8)), (14, 13, 12))
    d = ImageDraw.Draw(out)
    f1, f2, f3 = ImageFont.truetype(FONTB, 22), ImageFont.truetype(FONT, 13), ImageFont.truetype(FONT, 11)
    d.text((14, 12), '09 THE GOSPEL OF THE GOLDEN CALF  /  MUTATION SHEET  /  lead MESA:M2 convex shard CG x graft', font=f1, fill=(235, 205, 140))
    d.text((14, 42), 'instrumental: moments are measured onsets in beatgrids sections; same 3 moments per row; every cell rendered by src/mutations.py',
           font=f3, fill=(170, 160, 140))
    log = {}
    for r, (code, name, graft, prim, _) in enumerate(LOOKS):
        y = 70 + r * (ch + hh + 8)
        d.text((12, y + 4), f'{code}  {name}', font=f1, fill=(240, 210, 150))
        d.text((12, y + 36), 'MESA:M2 x', font=f2, fill=(190, 180, 160))
        g1, _, g2 = graft.partition(' ')
        d.text((12, y + 54), g1, font=f2, fill=(235, 190, 110)); d.text((12, y + 70), g2, font=f2, fill=(235, 190, 110))
        words, line, yy = prim.split(), '', y + 100
        for w_ in words:
            if d.textlength(line + ' ' + w_, font=f3) > lw - 20: d.text((12, yy), line.strip(), font=f3, fill=(170, 160, 140)); yy += 15; line = ''
            line += ' ' + w_
        d.text((12, yy), line.strip(), font=f3, fill=(170, 160, 140))
        for c, (t, why) in enumerate(MS):
            x = lw + c * (cw + 6)
            img = render_look(code, t)
            Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(f'{MUT}/out/cell_{code}{c}.png')
            out.paste(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((cw, ch), Image.LANCZOS), (x, y))
            sec = section_of(t)[0] + 1
            extra = ''
            if code == 'A': extra = f'bowls locked {int((LOCK_T <= t).sum())}/{N}'
            if code == 'B': extra = 'flash' if any(abs(t - o) < 1 / FPS for o, _ in ONS) else 'shutter'
            if code == 'C': st = tour_step(t); extra = f'tour step {TOUR[st[0]][0]} ({TOUR[st[0]][1][:8]})'
            d.text((x, y + ch + 3), f'{code}{c + 1}  t={t:.3f}s ({mmss(t)})  sec {sec}  {extra}', font=f2, fill=(225, 215, 195))
            d.text((x, y + ch + 21), f'[no lyric: instrumental] {why}', font=f3, fill=(150, 140, 125))
            log[f'{code}{c + 1}'] = dict(t=t, section=sec, note=extra)
            print(code, c, t, extra, flush=True)
    out.save(f'{MUT}/mutation-sheet.jpg', quality=90)
    json.dump(log, open(f'{MUT}/out/sheet_cells.json', 'w'), indent=1)


def test(code='A', t0=199.0, dur=12.0):
    tmp = f'{MUT}/out/test_{code}.y4m'
    nfr = int(dur * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-ss', f'{t0}', '-t', f'{dur}', '-i', f'{ROOT}/.masters/09.ogg', '-map', '0:v', '-map', '1:a',
                          '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'medium', '-threads', '1',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', f'{MUT}/mutation-test.mp4'], stdin=subprocess.PIPE)
    plate = None
    for f in range(nfr):
        t = t0 + f / FPS
        if code == 'B': img, plate = render_B(t, plate)
        else: img = render_look(code, t)
        p.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
        if f % 24 == 0: print('frame', f, flush=True)
    p.stdin.close(); p.wait()


def measure(t0=199.0, dur=12.0):
    from scipy.stats import spearmanr
    out = {}
    # A: does a bowl lock because its pitch is in the music? pitch class of each bowl vs master chroma
    pc = (np.round(12 * np.log2(FREQ / 440.0)) + 9) % 12
    cents = 100 * np.abs(12 * np.log2(FREQ / 440.0) - np.round(12 * np.log2(FREQ / 440.0)))
    chroma = D['chroma'] / D['chroma'].max()
    r1 = spearmanr(Wc[:, -1], chroma[pc.astype(int)]); r2 = spearmanr(Wc[:, -1], -cents)
    out['A'] = dict(n_bowls=N, theta=float(THETA), locked_by_drop=int((LOCK_T < QUIET[0]).sum()),
                    never_locked=int(np.isinf(LOCK_T).sum()), median_lock_s=float(np.median(LOCK_T[np.isfinite(LOCK_T)])),
                    spearman_energy_vs_chroma_of_pitch_class=[float(r1.correlation), float(r1.pvalue)],
                    spearman_energy_vs_in_tune=[float(r2.correlation), float(r2.pvalue)])
    # B: decode the ENCODED test and measure flash phase against the measured onsets (S020: test after encoding)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{MUT}/mutation-test.mp4', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                         capture_output=True).stdout
    V = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32) / 255.
    lum = V[:, :calf.GROUND].mean((1, 2)); dl = np.diff(lum, prepend=lum[0])
    errs = []
    for t, s_ in ONS:
        if not (t0 + 0.2 < t < t0 + dur - 0.2): continue
        f = (t - t0) * FPS; fi = int(np.ceil(f))         # first frame at or after the flash
        win = range(max(1, fi - 3), min(len(dl), fi + 4))
        iso = all(abs(t - u) * FPS > 4 for u, _ in ONS if u != t)
        errs.append((int(max(win, key=lambda k: dl[k]) - fi), iso))
    sil = calf.silhouette()
    held = [k for k in range(len(V)) if QUIET[0] + 1.0 < t0 + k / FPS < t0 + dur]
    cover = [float((V[k][sil] > 0.25).mean()) for k in held]
    # resonant flash subsets: which shards a flash exposes (gain > half max) for consecutive flashes in the quiet
    sets = []
    for t, s_ in ONS:
        if QUIET[0] < t < QUIET[1]:
            g = 0.15 + np.minimum(Ec[:, fidx(t)], 2.0); sets.append(set(np.where(g > 0.5 * g.max())[0]))
    jac = [len(a & b) / max(1, len(a | b)) for a, b in zip(sets, sets[1:])]
    ie = [e for e, iso in errs if iso]
    out['B'] = dict(flashes_in_test=len(errs), flash_phase_err_frames=[e for e, _ in errs],
                    isolated_flashes=len(ie), isolated_abs_err_le_1_frame=float(np.mean(np.abs(ie) <= 1)) if ie else None,
                    all_abs_err_le_1_frame=float(np.mean([abs(e) <= 1 for e, _ in errs])) if errs else None,
                    held_silhouette_coverage_gt025=dict(max=max(cover), median=float(np.median(cover))),
                    quiet_flashes=len(sets), consecutive_flash_jaccard_median=float(np.median(jac)) if jac else None,
                    beauty_pass_in_B='never computed (structural: exposure_B calls specular only)')
    # C: reverse-tour validity under the direct-edge rule, cut placement on the hemistich grid
    seq = [(k, h % 4) for k, h, _ in HEMI]
    bad = 0; restarts = 0
    names = [STEP_IN.get(n, n) for n, _, _ in TOUR]
    for (k1, s1), (k2, s2) in zip(seq, seq[1:]):
        if k1 != k2 or s2 == 0: restarts += 1; continue
        if (names[s2], names[s1]) not in EDGES: bad += 1
    caes = sum(1 for k, h, _ in HEMI if h % 2 == 1)
    off = sum(1 for s_ in SECS[1:] if (s_['beat0'] - SECS[0]['beat0']) % 12 > 0.5 and (s_['beat0'] - SECS[0]['beat0']) % 12 < 11.5)
    fixture = dict(pass_case=[('finish', 'mold'), ('mold', 'pour'), ('pour', 'raw_stock')],
                   fail_case=[('finish', 'raw_stock'), ('raw_stock', 'pour')])
    ok = lambda chain: all((b, a) in EDGES for a, b in chain)
    out['C'] = dict(hemistichs=len(HEMI), reverse_edge_violations=bad, tour_restarts=restarts, cuts_on_caesura=caes,
                    section_cuts_off_the_12_beat_line=off, fixture_pass=ok(fixture['pass_case']), fixture_fail_detected=not ok(fixture['fail_case']))
    out['genome'] = G
    json.dump(out, open(f'{MUT}/out/measure.json', 'w'), indent=1, default=str)
    print(json.dumps(out, indent=1, default=str))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'sheet'
    if cmd == 'all': sheet(); test('B'); measure()
    elif cmd == 'sheet': sheet()
    elif cmd == 'test': test(sys.argv[2] if len(sys.argv) > 2 else 'A')
    elif cmd == 'measure': measure()
    elif cmd == 'one':
        code, t = sys.argv[2], float(sys.argv[3])
        Image.fromarray((np.clip(render_look(code, t), 0, 1) * 255).astype(np.uint8)).save(f'{MUT}/out/one_{code}.png')
