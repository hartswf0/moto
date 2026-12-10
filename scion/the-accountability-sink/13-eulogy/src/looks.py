"""Film 13 "Eulogy For Warren Buffett" - look test sheet + motion test. Deterministic.

  python3 -I src/cues.py            # measured cues from the master -> src/cues.json
  python3 -I src/looks.py           # test sheet, motion test, measurements
  python3 -I src/looks.py --sheet   # sheet only

Four looks, four mechanisms:
  A  TENURE SUCCESSION   the next attention-holder colonises the frame only where the current one has gone still
                         (matte = measured stillness tenure of the outgoing archival shot; seeds dormant until tenure)
  B  TWELVE EVENINGS     a fixed-frame routine (one archival worker walking away) re-performed every 16 beats;
                         it advances only as fast as the master's measured energy pays it; a slit ledger records each evening
  C  CENTRAL REGION RING a programmed nonhuman camera head (yaw/pitch/roll) inside a ring of the relay's shots;
                         yaw is monotone (no return), steered only by measured animal motion; pitch peaks on each measured refrain
  D  INTEREST ON LIGHT   the dawn is lit by a buffer of night labour's measured motion that compounds every beat;
                         labour deposits stop at the first refrain and the light keeps growing on interest alone
"""
import json, os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); ROOT = os.path.dirname(FILM)
sys.path.insert(0, HERE)
import media

CUES = json.load(open(os.path.join(HERE, 'cues.json')))
DUR = CUES['duration_s']; REPS = CUES['refrain_onsets']; PER = CUES['refrain_period_s']; R1 = REPS[0]
SEC = CUES['sections']
FPS = 24

# ---------------------------------------------------------------- relay (genome shared by A and C)
# order = Frammartino relay: structure -> bird -> light/dust -> birds' event -> the thermos-pot -> fog -> field -> tree.
# Every holder plays at 1.0x source speed, once, contiguously. The last four tenures are fixed by their real
# durations counted back from the master's last sample; the first four by measured section / refrain boundaries.
RELAY_IDS = ['5968b39b', 'd9902e1d', 'd7afd25e', '34dfbaf9', '232e5533', 'f96fce81', '7258f9e7', '2040b895']
def _relay():
    ends = [DUR]
    for cid in RELAY_IDS[:3:-1]:
        ends.insert(0, ends[0] - media.duration(cid))
    starts = [0.0, SEC[1][0], SEC[2][0], R1] + ends[:-1]
    return [dict(cid=c, t0=s, t1=e) for c, s, e in zip(RELAY_IDS, starts, starts[1:] + [DUR])]
RELAY = _relay()
def holder(t):
    for k, h in enumerate(RELAY):
        if h['t0'] <= t < h['t1']: return k
    return len(RELAY) - 1

# ---------------------------------------------------------------- shared helpers
def to_img(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
def crop169(a):
    h, w = a.shape[:2]; th = int(round(w * 9 / 16))
    if th <= h: y0 = (h - th) // 2; return a[y0:y0 + th]
    tw = int(round(h * 16 / 9)); x0 = (w - tw) // 2; return a[:, x0:x0 + tw]
def fit(a, W, H): return np.asarray(to_img(a).resize((W, H), Image.BILINEAR), np.float32) / 255
def smoothstep(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def finish(a, t, salt):
    """Natural-light 35mm finishing: halation of highlights, soft vignette, deterministic grain."""
    H, W = a.shape[:2]
    hi = np.clip(a - 0.72, 0, 1)
    small = to_img(hi).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
    hal = np.asarray(small.resize((W, H), Image.BILINEAR), np.float32) / 255
    a = a + hal * np.array([0.35, 0.16, 0.06], np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; r = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
    a = a * (1 - 0.18 * r[..., None])
    rng = np.random.default_rng(int(round(t * FPS)) * 7 + salt)
    g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)[:H, :W]
    lum = a.mean(2, keepdims=True)
    a = a + g[..., None] * 0.035 * (0.35 + lum * (1 - lum) * 2.2)
    return np.clip(a, 0, 1)

def value_noise(seed, shape=(90, 160), octaves=4):
    rng = np.random.default_rng(seed); out = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        g = rng.random((3 * 2 ** o + 1, 5 * 2 ** o + 1)).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(g).resize(shape[::-1], Image.BICUBIC)); tot += amp; amp *= 0.5
    out /= tot; r = out.ravel().argsort().argsort().reshape(shape); return r / r.size

def rank01(a): r = a.ravel().argsort(kind='stable').argsort().reshape(a.shape); return r / (r.size - 1)

# ================================================================ LOOK A - TENURE SUCCESSION
A = dict(colonise_frac=0.6, motion_thr=3.0, noise_mix=0.45, edge=0.035, rim=0.05, smooth_px=5)
def stillness_tenure(cid, src):
    m = media.motion(cid); idx = int(min(len(m) - 1, max(0, src * FPS)))
    mov = m[:idx + 1].astype(np.float32) > A['motion_thr']
    anyv = mov.any(0); last = idx - np.argmax(mov[::-1], axis=0)
    return np.where(anyv, (idx - last) / FPS, idx / FPS + 5.0)

def motion_crop(cid, a):
    """Motion fields are the full source frame squeezed to 160x90; crop the rows that crop169 keeps."""
    w, h = media.size(cid); frac = (w * 9 / 16) / h
    if frac >= 0.999: return a
    n = a.shape[0]; k = int(round(n * frac)); y0 = (n - k) // 2
    return np.asarray(Image.fromarray(a[y0:y0 + k].astype(np.float32)).resize((a.shape[1], n), Image.BILINEAR))

def look_A(t, W, H, meta=None):
    k = holder(t); h = RELAY[k]; src = t - h['t0']
    cur = fit(crop169(media.frame(h['cid'], src)), W, H)
    p = 0.0
    if k + 1 < len(RELAY):
        ws = h['t1'] - A['colonise_frac'] * (h['t1'] - h['t0'])
        p = float(smoothstep((t - ws) / (h['t1'] - ws)))
    if meta is not None: meta.update(holder=h['cid'], colonised=round(p, 3))
    if p <= 0: return cur
    nxt = RELAY[k + 1]
    seed = fit(crop169(media.frame(nxt['cid'], 0.0)), W, H)   # dormant seed: the in-point frame, held until tenure
    T = stillness_tenure(h['cid'], src)
    T = motion_crop(h['cid'], T)
    score = (1 - A['noise_mix']) * rank01(T) + A['noise_mix'] * value_noise(1000 + k, T.shape)
    score = np.asarray(Image.fromarray(score.astype(np.float32)).resize((640, 360), Image.BICUBIC), np.float32)
    score = np.asarray(to_img(score[..., None].repeat(3, 2)).filter(ImageFilter.GaussianBlur(A['smooth_px'])), np.float32)[..., 0] / 255
    score = rank01(score + 1e-4 * value_noise(2000 + k, score.shape))
    a = np.clip((score - (1 - p)) / A['edge'] + 0.5, 0, 1).astype(np.float32)
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
                   .filter(ImageFilter.GaussianBlur(max(1, W / 640))), np.float32)[..., None] / 255
    rim = (a * (1 - a) * 4) * A['rim']
    return cur * (1 - a) + seed * a + rim * np.array([1.0, 0.85, 0.6], np.float32)

# ================================================================ LOOK B - TWELVE EVENINGS
B = dict(cid='48e57102', s0=7.7, s1=15.0, slit=0.5, tint=(1.04, 0.98, 0.86))
def evenings():
    """Evening starts: the 12 measured refrain onsets, extended back to before 0 s on the measured period (structural)."""
    st = list(REPS); t = R1
    while t > 0: t -= PER; st.insert(0, t)
    return st
EVE = evenings()
_E = np.array(CUES['energy'], np.float32)
def _eref():
    tot = [(_E[int(max(0, a) * FPS):int(b * FPS)]).sum() for a, b in zip(EVE[1:], EVE[2:]) if b <= DUR]
    return float(np.median(tot))
EREF = _eref()
def routine_progress(t):
    e = max(i for i, s in enumerate(EVE) if s <= t) if t >= EVE[0] else 0
    a = int(max(0, EVE[e]) * FPS); b = int(t * FPS)
    return e, float(min(1.0, _E[a:b + 1].sum() / EREF))
_slits = None
def slits():
    global _slits
    if _slits is None:
        fr = media.decode(B['cid'], B['s0'], B['s1'], 160, 120).astype(np.float32) / 255
        c = int(B['slit'] * 160); _slits = fr[:, :, c - 1:c + 2].mean(2)    # (n, 120, 3)
    return _slits

def look_B(t, W, H, meta=None):
    e, p = routine_progress(t)
    src = B['s0'] + p * (B['s1'] - B['s0'] - 0.05)
    fw = int(round(H * 4 / 3)); lw = W - fw
    out = np.zeros((H, W, 3), np.float32)
    out[:, :fw] = fit(media.frame(B['cid'], src), fw, H) * np.array(B['tint'], np.float32)
    # ledger: one row per evening, x = phase in the evening, each column = the doorway slit at that moment
    S = slits(); n = len(EVE); rh = H / n; gap = max(1, int(lw * 0.04))
    cols = np.zeros((n, lw - 2 * gap, 3), np.float32); cw = lw - 2 * gap
    for i in range(n):
        yb = int((i + 1) * rh) - 1
        out[yb, fw + gap:W - gap] = 0.16      # the calendar: a hairline per evening, filled or not
        if EVE[i] > t: continue
        xs = [x for x in range(cw) if EVE[i] + PER * x / cw <= min(t, DUR)]
        if not xs: continue
        prog = [routine_progress(EVE[i] + PER * x / cw)[1] for x in xs]
        strip = np.stack([S[int(q * (len(S) - 1))] for q in prog], 1)  # (120, len(xs), 3)
        y0, y1 = int(i * rh) + 1, int((i + 1) * rh) - 1
        st = np.asarray(to_img(strip).resize((len(xs), max(1, y1 - y0)), Image.BILINEAR), np.float32) / 255
        out[y0:y1, fw + gap:fw + gap + len(xs)] = (st ** 0.7) * np.array(B['tint'], np.float32)
    out[:, fw:fw + 1] = 0.0
    if meta is not None: meta.update(evening=e, refrain_rep=(e - (len(EVE) - len(REPS)) + 1), routine_progress=round(p, 3))
    return out

# ================================================================ LOOK C - CENTRAL REGION RING
C = dict(sector=42.0, fov=62.0, steer_deg=6.0, pitch_verse=3.0, pitch_refrain=26.0, roll_turn=360.0,
         clock_lat=19.0, clock_r=4.6, frame_line=0.012)
C['half_lat'] = C['sector'] * 9 / 16 / 2
C['clock_lon'] = C['sector'] * 4.5           # where the thermos-pot sector hands to the fog sector
def _steer_table():
    p = os.path.join(media.OUT, 'steer.npy')
    if os.path.exists(p): return np.load(p)
    n = int(math.ceil(DUR * FPS)); s = np.zeros(n, np.float32)
    for i in range(n):
        t = i / FPS; h = RELAY[holder(t)]; m = media.motion(h['cid'])
        f = m[min(len(m) - 1, int((t - h['t0']) * FPS))].astype(np.float32)
        tot = f.sum()
        if tot > 1e-3:
            cx = (f.sum(0) * np.linspace(0, 1, f.shape[1])).sum() / tot
            s[i] = max(0.0, cx - 0.5) * f.mean()           # only rightward motion may push: yaw stays monotone
    s = np.cumsum(s); s = s / max(s[-1], 1e-6); np.save(p, s); return s
STEER = None
def camera(t):
    global STEER
    if STEER is None: STEER = _steer_table()
    mids = [0.0] + [(h['t0'] + h['t1']) / 2 for h in RELAY] + [DUR]
    yaws = [0.0] + [C['sector'] * k for k in range(len(RELAY))] + [C['sector'] * (len(RELAY) - 1) + 2]
    yaw = float(np.interp(t, mids, yaws)) + C['steer_deg'] * float(STEER[min(len(STEER) - 1, int(t * FPS))])
    # pitch phase is locked to the MEASURED refrain onsets (not a straight grid); amplitude changes only between
    # onsets with zero slope at each onset, so every upward peak lands on a measured onset.
    knots = [R1 - PER * j for j in range(8, 0, -1)] + list(REPS) + [REPS[-1] + PER]
    k = max(0, min(len(knots) - 2, int(np.searchsorted(knots, t, 'right')) - 1))
    loc = (t - knots[k]) / (knots[k + 1] - knots[k])
    ramp = lambda kk: 0.0 if knots[kk] < R1 - 1e-6 else min(1.0, (knots[kk] - R1) / (REPS[5] - R1))
    amp_of = lambda kk: C['pitch_verse'] + (C['pitch_refrain'] - C['pitch_verse']) * ramp(kk)
    amp = amp_of(k) + (amp_of(k + 1) - amp_of(k)) * float(smoothstep(loc))
    pitch = amp * math.cos(2 * math.pi * loc)
    roll = 0.0 if t < R1 else C['roll_turn'] * (t - R1) / (12 * PER)
    return yaw, pitch, roll

def _rot(yaw, pitch, roll):
    y, p, r = map(math.radians, (yaw, pitch, roll))
    Ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(p), math.sin(p)], [0, -math.sin(p), math.cos(p)]])
    Rz = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    return Ry @ Rx @ Rz

def _dir(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return np.array([math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)])

def look_C(t, W, H, meta=None):
    yaw, pitch, roll = camera(t)
    f = (W / 2) / math.tan(math.radians(C['fov'] / 2))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.stack([(xx - W / 2), -(yy - H / 2), np.full_like(xx, f)], -1)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    d = d @ _rot(yaw, pitch, roll).T
    lon = np.degrees(np.arctan2(d[..., 0], d[..., 2])); lat = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    S = C['sector']; hl = C['half_lat']
    pos = (lon + S / 2) % 360.0
    sec = np.floor(pos / S).astype(int); u = pos / S - sec
    v = 0.5 - lat / (2 * hl)
    out = np.zeros((H, W, 3), np.float32)
    # beyond the ring: an unfilled dark sector (the camera never reaches it)
    for k in np.unique(sec):
        m = sec == k
        if k >= len(RELAY): out[m] = 0.035; continue
        h = RELAY[k]; src = min(max(t, h['t0']), h['t1'] - 1 / FPS) - h['t0']  # dormant before, retained after
        img = crop169(media.frame(h['cid'], src)); ih, iw = img.shape[:2]
        uu, vv = u[m], v[m]
        vc = np.clip(vv, 0, 1)
        px = np.clip((uu * (iw - 1)).astype(int), 0, iw - 1); py = np.clip((vc * (ih - 1)).astype(int), 0, ih - 1)
        col = img[py, px]
        # beyond the image's top/bottom the shot's own edge row smears out (the sky and ground continue)
        dist = np.clip((np.abs(vv - vc)) * (2 * hl) / 18.0, 0, 1)[..., None]
        rowmean = np.where((vv < 0)[..., None], img[0].mean(0), img[-1].mean(0))
        col = col * (1 - dist) + rowmean * dist
        col = col * (1 - 0.35 * dist)
        fl = ((uu < C['frame_line']) | (uu > 1 - C['frame_line']))[..., None]
        out[m] = np.where(fl, 0.02, col)
    # the one clock of the album (03:14:00 + master time), a code-drawn emblem fixed in the world
    c = _dir(C['clock_lon'], C['clock_lat']); e1 = np.cross([0, 1, 0], c); e1 /= np.linalg.norm(e1); e2 = np.cross(c, e1)
    dc = d @ c; a = np.degrees((d @ e1) / np.maximum(dc, 1e-3)); b = np.degrees((d @ e2) / np.maximum(dc, 1e-3))
    r = np.hypot(a, b); R = C['clock_r']; vis = (dc > 0.5) & (r < R * 1.08)
    if vis.any():
        ang = (np.degrees(np.arctan2(a, b)) + 360) % 360          # 0 = up, clockwise
        face = np.where((r < R)[..., None], np.array([0.86, 0.81, 0.70], np.float32), np.array([0.10, 0.09, 0.08], np.float32))
        tick = (r > 0.80 * R) & (r < 0.94 * R) & ((ang % 30 < 2.2) | (ang % 30 > 27.8))
        secs = 3 * 3600 + 14 * 60 + t
        hands = [((secs / 3600) % 12 * 30, 0.55, 0.075), ((secs / 60) % 60 * 6, 0.82, 0.05), ((secs % 60) * 6, 0.88, 0.018)]
        ink = tick.copy()
        for hang, ln, wd in hands:
            hr = math.radians(hang); hx, hy = math.sin(hr), math.cos(hr)
            along = (a * hx + b * hy) / R; across = np.abs(a * hy - b * hx) / R
            ink |= (along > -0.08) & (along < ln) & (across < wd)
        face = np.where(ink[..., None], np.array([0.08, 0.07, 0.06], np.float32), face)
        lit = face * (0.55 + 0.45 * smoothstep(np.array(t / DUR)))
        out[vis] = lit[vis]
    if meta is not None:
        meta.update(yaw=round(yaw, 2), pitch=round(pitch, 2), roll=round(roll, 2), clock_in_view=bool(vis.any()),
                    sector=RELAY[min(holder(t), len(RELAY) - 1)]['cid'])
    return out

# ================================================================ LOOK D - INTEREST ON LIGHT
D = dict(plate='2040b895', plate_src=0.0, rate_per_beat=0.02, glow_at_r1=0.33,
         labour=[('48e57102', 0.0, 24.49), ('9a0462ff', 0.0, 4.80), ('8bc0b058', 24.40, None)])
_Dbuf = None
def _buffer():
    """Light buffer at 160x90 for every film frame: compounding each frame, labour deposits until the first refrain."""
    global _Dbuf
    if _Dbuf is not None: return _Dbuf
    beat = CUES.get('beat_s', 0.36893); g = (1 + D['rate_per_beat']) ** (1 / (FPS * beat))
    reel = []; tt = 0.0
    for cid, a, b in D['labour']:
        b = b if b is not None else a + (R1 - tt)
        reel.append((cid, tt, a, b)); tt += b - a
    n = int(math.ceil(DUR * FPS)); buf = np.zeros((n, media.MH, media.MW), np.float16); B_ = np.zeros((media.MH, media.MW), np.float32)
    for i in range(n):
        t = i / FPS; B_ *= g
        if t < R1:
            for cid, t0, a, b in reel:
                if t0 <= t < t0 + (b - a):
                    m = media.motion(cid); B_ += m[min(len(m) - 1, int((a + t - t0) * FPS))].astype(np.float32) * 0.002
        buf[i] = B_
    k = -math.log(1 - D['glow_at_r1']) / max(float(buf[int(R1 * FPS)].astype(np.float32).mean()), 1e-6)
    _Dbuf = (buf, k, reel); return _Dbuf

def look_D(t, W, H, meta=None):
    buf, k, reel = _buffer(); i = min(len(buf) - 1, int(t * FPS))
    glow = 1 - np.exp(-k * buf[i].astype(np.float32))
    gi = to_img(glow[..., None].repeat(3, 2)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(W / 400))
    gl = np.asarray(gi, np.float32)[..., :1] / 255
    plate = fit(crop169(media.frame(D['plate'], D['plate_src'])), W, H)
    out = plate * (0.22 + 1.15 * gl) + (gl ** 2) * np.array([0.55, 0.38, 0.18], np.float32)
    if meta is not None: meta.update(mean_glow=round(float(glow.mean()), 3), depositing=t < R1)
    return out

LOOKS = [
    ('A', 'TENURE SUCCESSION', look_A, 'ALL:088 handover event + Succession: colonise where still'),
    ('B', 'TWELVE EVENINGS', look_B, 'ALL:085 routine as instrument: fixed frame + task ledger'),
    ('C', 'REGION RING', look_C, 'IOW:S124 pose/axis/path; ALL:088 anchors; no return'),
    ('D', 'INTEREST ON LIGHT', look_D, 'ALL:085 deviation: labour stops, light still grows'),
]

def render(letter, t, W, H, meta=None):
    fn = {l: f for l, _, f, _ in LOOKS}[letter]
    return finish(fn(t, W, H, meta), t, ord(letter))

# ---------------------------------------------------------------- the sheet
def lyric_at(t):
    rep = [i for i, r in enumerate(REPS) if r <= t + 0.05]
    if rep and t >= R1 - 0.05:
        return '"Tell me which one of you deserves to rest in peace."  (refrain %d of 12, measured)' % (rep[-1] + 1)
    best = None
    for a, b, txt in CUES['lyric_lines']:
        if a <= t + 0.05: best = (a, txt)
    return '"%s" (cue %.2f s)' % (best[1], best[0]) if best else '(instrumental)'

MOMENTS = [(CUES['lyric_lines'][0][0], 'opening'), (CUES['lyric_lines'][2][0], 'workers'), (CUES['lyric_lines'][3][0], 'DEFINING')]

def font(sz, bold=False):
    for p in (['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if bold else []) + ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def wrap(txt, f, w, d):
    out, line = [], ''
    for word in txt.split(' '):
        if d.textlength(line + ' ' + word, font=f) > w and line: out.append(line); line = word
        else: line = (line + ' ' + word).strip()
    return out + [line]

def sheet():
    cw, ch = 480, 270; lab = 62; left = 200; top = 74; pad = 10
    Wd = left + 3 * (cw + pad) + pad; Hd = top + len(LOOKS) * (ch + lab + pad) + 40
    S = Image.new('RGB', (Wd, Hd), (12, 11, 10)); d = ImageDraw.Draw(S)
    f1, f2, f3, fb = font(20, True), font(12), font(11), font(15, True)
    d.text((pad, 12), 'THE ACCOUNTABILITY SINK  13  Eulogy For Warren Buffett  look test sheet', font=f1, fill=(235, 222, 196))
    d.text((pad, 42), 'lead ALL:088 Le Quattro Volte  support ALL:085 Jeanne Dielman, IOW:S124 La Region Centrale  regime Succession  '
           'apparatus natural-light 35mm post-satire dawn  every cell rendered by src/looks.py; archive frames are real (ids in LOOKS.md)',
           font=f3, fill=(170, 160, 140))
    meta_all = {}
    for r, (L, name, fn, prim) in enumerate(LOOKS):
        y = top + r * (ch + lab + pad)
        d.text((pad, y + 4), '%s' % L, font=font(40, True), fill=(235, 200, 140))
        d.text((pad, y + 56), name, font=fb, fill=(235, 222, 196))
        for i, ln in enumerate(wrap(MECH[L], f3, left - 2 * pad, d)[:12]):
            d.text((pad, y + 80 + i * 14), ln, font=f3, fill=(165, 155, 138))
        for c, (t, tag) in enumerate(MOMENTS):
            x = left + c * (cw + pad); meta = {}
            img = render(L, t, cw, ch, meta); S.paste(to_img(img), (x, y))
            if tag == 'DEFINING': d.rectangle([x - 2, y - 2, x + cw + 1, y + ch + 1], outline=(200, 150, 80), width=2)
            meta_all['%s@%.2f' % (L, t)] = meta
            d.text((x, y + ch + 3), '%s %s  t=%.2f s  %s' % (L, name, t, '[defining passage]' if tag == 'DEFINING' else ''), font=f2, fill=(230, 215, 185))
            for i, ln in enumerate(wrap(lyric_at(t), f3, cw, d)[:2]):
                d.text((x, y + ch + 19 + i * 13), ln, font=f3, fill=(190, 180, 160))
            d.text((x, y + ch + 45), 'primitive: ' + prim, font=f3, fill=(150, 175, 160))
            print('cell', L, t, meta, flush=True)
    d.text((pad, Hd - 26), 'Labels are measured times from cues.json (ASR) and src/cues.json (refrain template match). No text is burned into any cell; '
           'the clock in C is a code-drawn emblem bound to 03:14:00 + master time. Rights: all archive shots candidate, unchecked.',
           font=f3, fill=(140, 132, 118))
    os.makedirs(os.path.join(FILM, 'looks'), exist_ok=True)
    S.save(os.path.join(FILM, 'looks', 'test-sheet.jpg'), quality=90)
    return meta_all

MECH = {
    'A': 'Real archival shots hand the frame on. The next holder grows only into pixels where the current one has been still longest '
         '(measured stillness tenure + lichen noise). Its seed is dormant (held in-point frame) until its tenure starts. Never returns.',
    'B': 'Fixed 4:3 frame of one 1948 worker walking into a dark doorway. Every 16 beats is an evening; the walk advances only as the '
         "master's measured energy pays it. Right: slit ledger, one row per evening. The last evening never completes.",
    'C': 'Programmed camera head inside a ring of the relay shots (42 deg each). Yaw monotone, nudged only by real rightward animal motion; '
         'pitch peaks on each measured refrain; roll turns once over the 12 refrains. Finds the 03:14 clock.',
    'D': "Dawn plate lit only by a buffer of night labour's measured motion, compounding 2% per beat. Deposits stop at refrain 1; "
         'the light keeps growing on interest alone until the dawn whites out.',
}

# ---------------------------------------------------------------- motion test (strongest look on the defining passage)
def motion_test(letter='C', W=960, H=540):
    t0 = REPS[4]; t1 = REPS[6]; dur = t1 - t0
    n = int(round(dur * FPS)); tmp = os.path.join(media.OUT, 'mt_frames'); os.makedirs(tmp, exist_ok=True)
    cam = []
    for i in range(n):
        t = t0 + i / FPS; meta = {}
        to_img(render(letter, t, W, H, meta)).save(os.path.join(tmp, '%04d.png' % i)); cam.append(dict(t=round(t, 4), **meta))
        if i % 24 == 0: print('mt', i, n, meta, flush=True)
    outp = os.path.join(FILM, 'looks', 'motion-test.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(tmp, '%04d.png'),
                    '-ss', '%.3f' % t0, '-t', '%.3f' % (n / FPS), '-i', os.path.join(ROOT, '.masters', '13.ogg'),
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', outp], check=True)
    return dict(t0=t0, t1=t0 + n / FPS, frames=n, camera=cam)

# ---------------------------------------------------------------- measurements
def measure(mt=None):
    ts = np.arange(0, DUR, 1 / FPS); cam = np.array([camera(t) for t in ts])
    dyaw = np.diff(cam[:, 0])
    # angular speed of the optical axis + roll (deg/s)
    fw = np.array([_rot(*c) @ np.array([0, 0, 1.0]) for c in cam])
    ax = np.degrees(np.arccos(np.clip((fw[1:] * fw[:-1]).sum(1), -1, 1))) * FPS
    droll = np.abs(np.diff(cam[:, 2])) * FPS
    peaks = [float(ts[i]) for i in range(1, len(ts) - 1) if cam[i, 1] >= cam[i - 1, 1] and cam[i, 1] > cam[i + 1, 1] and ts[i] >= R1 - 0.1]
    peak_err = [min(abs(p - r) for r in REPS) for p in peaks]
    hold = [holder(t) for t in ts]
    eb = [routine_progress(t) for t in ts]
    finals = {}
    for e in range(len(EVE)):
        pe = [p for (ee, p) in eb if ee == e]
        if pe: finals[e] = round(max(pe), 3)
    m = dict(
        refrain=dict(period_s=PER, period_beats=CUES['refrain_period_beats'], onsets=REPS, match=CUES['refrain_match'],
                     note='12 repetitions measured from 38.174 s; the ASR timed only the 5th (61.765 s).'),
        relay=[dict(h, dur=round(h['t1'] - h['t0'], 3), clip_dur=round(media.duration(h['cid']), 3)) for h in RELAY],
        relay_monotone=bool(all(b >= a for a, b in zip(hold, hold[1:]))),
        relay_speed='1.0x source speed for every holder (structural: src = t - t0)',
        C_yaw_monotone=bool(dyaw.min() >= -1e-9), C_min_dyaw_deg=float(dyaw.min()),
        C_max_axis_speed_deg_s=round(float(ax.max()), 2), C_p95_axis_speed_deg_s=round(float(np.percentile(ax, 95)), 2),
        C_max_roll_speed_deg_s=round(float(droll.max()), 2),
        C_pitch_peaks_vs_refrain_onsets_ms=[round(e * 1000, 1) for e in peak_err],
        C_max_visible_yaw_deg=round(float(cam[:, 0].max() + C['fov'] / 2), 2),
        C_void_from_deg=round(C['sector'] * (len(RELAY) - 0.5), 2), C_first_sector_returns_at_deg=round(360 - C['sector'] / 2, 2),
        B_evening_final_progress=finals, B_eref=EREF,
        D_glow={str(round(t, 2)): look_D_glow(t) for t in [MOMENTS[0][0], MOMENTS[1][0], R1, MOMENTS[2][0], 90.0, DUR - 0.05]},
    )
    if mt:
        m['motion_test'] = dict(t0=mt['t0'], t1=mt['t1'], frames=mt['frames'],
                                clock_in_view_frames=sum(1 for c in mt['camera'] if c.get('clock_in_view')))
        m['motion_test_pixels'] = pixel_checks()
    mp = os.path.join(FILM, 'looks', 'measurements.json')
    if not mt and os.path.exists(mp):   # --sheet: keep the last motion-test measurements
        old = json.load(open(mp)); m.update({k: old[k] for k in ('motion_test', 'motion_test_pixels') if k in old})
    json.dump(m, open(mp, 'w'), indent=1)
    return m

def look_D_glow(t):
    buf, k, _ = _buffer(); i = min(len(buf) - 1, int(t * FPS)); return round(float((1 - np.exp(-k * buf[i].astype(np.float32))).mean()), 3)

def pixel_checks():
    """Decode the delivered motion test and measure frame-to-frame change (comfort) and picture/audio duration."""
    p = os.path.join(FILM, 'looks', 'motion-test.mp4')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=160:90', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                         capture_output=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(-1, 90, 160).astype(np.float32)
    dif = np.abs(np.diff(g, axis=0)).mean((1, 2))
    pr = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,duration,width,height', '-of', 'json', p],
                        capture_output=True, text=True).stdout
    return dict(frames=len(g), mean_abs_frame_diff=round(float(dif.mean()), 2), max_abs_frame_diff=round(float(dif.max()), 2),
                frames_over_25=int((dif > 25).sum()), probe=json.loads(pr)['streams'])

if __name__ == '__main__':
    meta = sheet()
    json.dump(meta, open(os.path.join(FILM, 'looks', 'sheet-cells.json'), 'w'), indent=1)
    mt = None
    if '--sheet' not in sys.argv:
        mt = motion_test('C')
    print(json.dumps(measure(mt), indent=1)[:3000])
