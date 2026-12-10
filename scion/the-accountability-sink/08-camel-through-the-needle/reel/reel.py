"""REEL, film 08 "Camel Through the Needle" (THE ACCOUNTABILITY SINK).

One continuous passage of the master, 179.506 s -> 228.902 s (end of file), 1280x720, 24 fps.
Fuses three ideas from the film's own lineages:
  1. Lead PAE:008 Sutherland / mutation Look C "Magnet Needle": the vector-CRT camel (Sketchpad constraint
     graph from mutations.py, GA trace seed 8) whose beam is bent by the magnetised needle, ending with the
     eye = camel + 1 px, the tape-slow refresh collapse and the CRT switch-off dot.
  2. Coevolution (BIBLE regime) as a picture, not a chart: a macro steel needle whose eye is the only window
     onto archival camels. The eye widens on measured onsets; the camel (footage push) grows faster.
  3. Whitney (PAE:006) harmonic figures via a real 1974 oscilloscope Lissajous shot; the Jacquard/needle
     graft (IOW:S047) via real needle-and-thread footage.
All cut times are librosa onsets measured from .masters/08.ogg (see ONSETS below and REEL.md).
Archive = candidate, rights unchecked.

usage:  python3 08-camel-through-the-needle/reel/reel.py [render|preview t1 t2 ...]
"""
import sys, os, json, math, subprocess, hashlib
import numpy as np
import cv2

ROOT = '/home/user/moto/scion/the-accountability-sink'
FILM = f'{ROOT}/08-camel-through-the-needle'
REEL = f'{FILM}/reel'
sys.path.insert(0, f'{ROOT}/sweep'); import harness as HN                      # search(), write_reel()
sys.path.insert(0, f'{FILM}/mutations/src'); import mutations as MU           # Sketchpad camel + GA trace

W, H, FPS = 1280, 720, 24
T0, T1 = 179.506, 228.902          # onset at 179.506 s .. last sample of the master
DUR = T1 - T0
NF = int(math.ceil(DUR * FPS))

# ---------------------------------------------------------------- measured audio
import librosa
_y, _sr = librosa.load(f'{ROOT}/.masters/08.ogg', sr=22050, offset=T0 - 1, duration=DUR + 1)
_hop = 256
_env = librosa.onset.onset_strength(y=_y, sr=_sr, hop_length=_hop); _env = _env / _env.max()
_et = T0 - 1 + np.arange(len(_env)) * _hop / _sr
_rms = librosa.feature.rms(y=_y, frame_length=2048, hop_length=_hop)[0]
_db = 20 * np.log10(_rms + 1e-9)
_on = librosa.onset.onset_detect(onset_envelope=_env, sr=_sr, hop_length=_hop)
ONSETS = [(round(float(_et[i]), 3), round(float(_env[i]), 2)) for i in _on if _et[i] >= T0 - .01]

def onset_near(t, tol=.08):
    """snap a design time to the strongest measured onset within tol (asserts one exists)."""
    c = [(s, o) for o, s in ONSETS if abs(o - t) <= tol]
    assert c, f'no measured onset near {t}'
    return max(c)[1]

def env_at(t): return float(np.interp(t, _et, _env))
def db_at(t): return float(np.interp(t, _et, _db))

# cut list: every boundary is a measured onset (strength in REEL.md)
C = dict(ceiling=onset_near(179.506), library=onset_near(182.444), coins=onset_near(184.812),
         eye1=onset_near(189.944), eye1b=onset_near(191.197), hands=onset_near(194.808),
         sewing=onset_near(198.558), scope=onset_near(201.53), coins2=onset_near(204.944),
         eye2=onset_near(208.554), eye2b=onset_near(209.191), legs=onset_near(213.558), crt=onset_near(214.812),
         hit1=onset_near(218.562), hit2=onset_near(219.189))
T_SLOW, T_FINAL, T_OFF = MU.T_SLOW, MU.T_FINAL, MU.T_FINAL_END     # 220.311 (beatgrid), 221.46 / 222.64 (cues.json)
T_LAST = 226.836                                                   # beatgrids ending.last_audible_s

def kick(t, cuts=None, tau=.22):
    """decaying accent from the most recent measured onset (strength-weighted)."""
    v = 0.0
    for o, s in ONSETS:
        if s >= .45 and o <= t and t - o < 1.2: v = max(v, s * math.exp(-(t - o) / tau))
    return v

# ---------------------------------------------------------------- archive (movingimagearchive.com, candidate, rights unchecked)
SRC = {  # key: (query, index in search results, source in-point s, seconds needed)
    'ceiling': ('cathedral ceiling painting', 0, 39.6, 3.2),     # Years of Grandeur (2007), Custom House rotunda murals
    'library': ('public library reading room books', 5, 0.0, 2.5),  # The National Library of Medicine (1963), stacks
    'coins':   ('coins pouring', 4, 0.0, 5.6),                    # Door to Heaven (1941), coins into a tray
    'camel1':  ('camel caravan desert', 0, 21.1, 6.2),           # Wonderful World (Part II), sunset caravan, close (both eye shots, 0.65x)
    'hands':   ('threading a needle close up', 5, 1.0, 4.0),      # A Fortune in Two Old Trunks (1951), hands only
    'sewing':  ('sewing machine needle close up', 7, 2.4, 3.2),   # Easy Does It (1940), machine needle
    'scope':   ('oscilloscope screen glowing trace', 1, 0.0, 2.9),  # Mobile Lab: Any Questions? (1974), Lissajous
    'coins2':  ('coins pouring', 2, 0.0, 4.0),                    # The Money Story (2000), coin glints
    'legs':    ('camel caravan desert', 2, 16.2, 1.6),            # Afghanistan (1973), camel legs in dust
}
SW, SH = 1344, 756
_CL = {}
def clip(key):
    """moving archival frames at 24 fps (like harness.clip, plus an in-point). Cached in reel/out/clips."""
    if key in _CL: return _CL[key]
    q, i, ss, need = SRC[key]
    hit = HN.search(q)[i]
    d = f'{REEL}/out/clips'; os.makedirs(d, exist_ok=True)
    npy = f'{d}/{key}_{hashlib.md5((hit["videoUrl"] + str(ss) + str(need)).encode()).hexdigest()[:8]}.npy'
    if not os.path.exists(npy):
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(ss), '-i', hit['videoUrl'], '-t', str(need),
                              '-vf', f'fps={FPS},scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH}',
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, timeout=600).stdout
        a = np.frombuffer(raw, np.uint8); n = len(a) // (SW * SH * 3)
        np.save(npy, a[:n * SW * SH * 3].reshape(n, SH, SW, 3))
    _CL[key] = (np.load(npy, mmap_mode='r'), hit)
    return _CL[key]

def frame_at(key, u):
    F, _ = clip(key); n = len(F); x = u * FPS
    def idx(k):                        # ping-pong rather than freeze
        p = 2 * (n - 1); k = k % p; return p - k if k >= n else k
    k = int(x); f = x - k
    a = np.asarray(F[idx(k)], np.float32) / 255
    if f < .02: return a
    return a * (1 - f) + np.asarray(F[idx(k + 1)], np.float32) / 255 * f   # frame blend for slow motion

def move(img, z, px=0.0, py=0.0, rot=0.0):
    """camera: zoom z (1 = fill), pan in fractions of the source, small rotation (deg)."""
    h, w = img.shape[:2]
    S = z * W / w
    cx, cy = w / 2 + px * w, h / 2 + py * h
    M = cv2.getRotationMatrix2D((cx, cy), rot, S)
    M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .42 * (((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2) ** 1.4).clip(0, 1)[..., None]
_rng = np.random.default_rng(8)
_GRAIN = [cv2.resize(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H)) for _ in range(12)]

def grade(img, t, tone=None, sat=1.0, gain=1.0, lift=0.0, gamma=1.0):
    if tone is not None:                                   # B&W stock -> warm silver
        g = img.mean(-1, keepdims=True); img = g * np.asarray(tone, np.float32)
    elif sat != 1.0:
        g = img.mean(-1, keepdims=True); img = g + (img - g) * sat
    img = np.clip(img * gain + lift, 0, 1) ** gamma
    img = img * (1 + .22 * kick(t))                        # exposure accent on measured onsets
    img = img * VIG + _GRAIN[int(t * FPS) % 12][..., None] * .013
    return img

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- plain archival shots
def shot(key, t, ts, te, z0, z1, p0=(0, 0), p1=(0, 0), r0=0.0, r1=0.0, speed=1.0, **gr):
    u = t - ts; a = u / (te - ts)
    img = frame_at(key, u * speed)
    img = move(img, z0 + (z1 - z0) * a, p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a, r0 + (r1 - r0) * a)
    return grade(img, t, **gr)

# ---------------------------------------------------------------- the needle's eye (coevolution as a picture)
_BRUSH = cv2.GaussianBlur(np.tile(_rng.normal(0, 1, (1, W)).astype(np.float32), (H, 1)), (0, 0), 1.2)

def needle_eye(t, key, ts, te, cx, eye_a, eye_b, cam_z, cam_p, tilt, push, tone=None, gamma=1.0, speed=1.0, off=0.0):
    """steel needle in macro; the eye is the only sharp window onto the camel footage.
    eye_a: eye half-width px, eye_b: eye half-height px, cam_z: footage zoom inside the eye."""
    u = t - ts
    src = frame_at(key, off + u * speed)
    if tone is not None: src = np.clip(src.mean(-1, keepdims=True) * np.asarray(tone, np.float32) * 1.15 - .04, 0, 1) ** gamma
    inside = move(src, cam_z, *cam_p)
    bg = cv2.GaussianBlur(move(src, cam_z * .8, cam_p[0], cam_p[1]), (0, 0), 18) * .30
    # coordinates in needle space (tilt + slow push)
    s = push
    th = math.radians(tilt)
    x = (XX - W / 2) / s + W / 2 - cx; y = (YY - H / 2) / s + H / 2 - H * .44
    xr = x * math.cos(th) + y * math.sin(th); yr = -x * math.sin(th) + y * math.cos(th)
    def capsule(xx, yy, a, b):
        qy = np.maximum(np.abs(yy) - (b - a), 0); return np.sqrt(xx ** 2 + qy ** 2) - a
    d_eye = capsule(xr, yr, eye_a, eye_b)
    A = eye_a * 1.9 + 34
    top = -eye_b - A * 1.05                              # rounded needle head above the eye, shank runs off frame
    d_body = np.where(yr < top + A, np.sqrt(xr ** 2 + (np.minimum(yr - (top + A), 0)) ** 2) - A, np.abs(xr) - A)
    body = np.clip(.5 - d_body / 1.5, 0, 1)[..., None]
    hole = np.clip(.5 - d_eye / 1.2, 0, 1)[..., None]
    # cylindrical steel shading + travelling specular stripe (moves with measured onsets)
    uu = np.clip(xr / A, -1, 1); n = np.sqrt(1 - uu ** 2)
    spec_x = -.35 + .25 * math.sin(u * .9) + .25 * kick(t)
    steel = .10 + .42 * n ** 2 + .9 * np.exp(-((uu - spec_x) / .07) ** 2) + .25 * np.exp(-((uu + .62) / .05) ** 2)
    steel = steel * (1 + .05 * _BRUSH) * (.85 + .15 * np.clip(1 - np.abs(yr) / (H * .9), 0, 1))
    # bevel of the eye: dark lip then bright rim
    rim = np.exp(-((d_eye - 3) / 2.2) ** 2) * (.9 + .5 * kick(t)) - .55 * np.exp(-((d_eye - 11) / 6) ** 2)
    steel = (steel + rim)[..., None] * np.array([.80, .84, .90], np.float32)
    # warm the steel with the sunset light inside the eye
    glow_in = cv2.GaussianBlur(inside * hole, (0, 0), 40) * 1.6
    shadow = 1 - .65 * cv2.GaussianBlur(body[..., 0], (0, 0), 30)[..., None]
    img = bg * shadow * (1 - body) + (steel + glow_in) * body * (1 - hole) + inside * 1.05 * hole
    return grade(img, t)

# ---------------------------------------------------------------- vector CRT (lead PAE:008, Look C reused without its HUD)
P31 = np.array([.40, 1.0, .58], np.float32)
class CRT:
    def __init__(self): self.prev = None; self.ghost = None
    def draw(self, t):
        tr = MU.trace()
        # 96 years in 5.5 s: the whole seeded GA trace (353 generations) replays from the cut to the tape slow
        a = (min(t, T_SLOW) - C['crt']) / (T_SLOW - C['crt'])
        gi = int(np.clip(a, 0, 1) * (len(tr) - 1))
        if t >= T_FINAL: gi = len(tr) - 1
        G = tr[gi]; g = G['cam'][G['elite_c']]; ch, eh = G['ch'], G['eh']; ch0 = tr[0]['ch']
        grow = (ch / ch0)                                   # x1 .. x80
        hstep = 1 + .06 * kick(t)                           # onsets 218.562 / 219.189 kick the camel bigger
        # camel screen height: grows until it overfills, camera pulls back in the tape slow to show the whole relation
        cam_h = H * .30 * grow ** .33 * hstep
        if t > T_SLOW: cam_h = cam_h + (H * .52 - cam_h) * ease((t - T_SLOW) / (T_FINAL - T_SLOW))
        frozen = t >= T_FINAL
        phase = 0.0 if frozen else (t / .62719) / 4 % 1
        P, Cc = MU.camel_graph(g, phase); P, _ = MU.solve(P, Cc, 30)
        P = P / ch
        eye_h = (eh / ch) if not frozen else 1.0 + 1.0 / cam_h       # Sketchpad equality: eye = camel + 1 px
        m = 0.0 if frozen else 9.0 * max(MU.growth_rate(G['t']), 0.0) * .55
        nx = 1.30
        P = P + np.array([nx - .26 - P[:, 0].max(), 0])
        nc = np.array([nx, eye_h * .5 + .05])
        s = cam_h; cx = W * .5 - (nx - .45) * s; gy = H * .80 + (H * .0 if t > T_SLOW else H * .06 * a)
        cx += 14 * math.sin(t * .7); gy += 6 * math.sin(t * .53)
        L = np.zeros((H * 2, W * 2), np.uint8)
        def poly(pts, val, wdt):
            p = np.c_[cx + pts[:, 0] * s, gy - pts[:, 1] * s] * 2
            cv2.polylines(L, [np.round(p * 4).astype(np.int32)], False, val, wdt * 2, cv2.LINE_AA, shift=2)
        for st in MU.camel_strokes(P):
            qq, _ = MU.precompensate(st, nc, m)
            dense = np.vstack([np.linspace(qq[k], qq[k + 1], 14) for k in range(len(qq) - 1)])
            poly(dense + MU.dipole_deflect(dense, nc, m), 255, 2)
        eye, out = MU.needle_strokes(eye_h, shaft=3.0, cx=nc[0])
        poly(eye, 255, 2); poly(out, 200, 2)
        poly(np.array([[-3.0, 0], [4.0, 0]]), 60, 1)                     # ground trace
        return cv2.resize(L, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, nc, cx, gy, s, eye_h

    def frame(self, t):
        if t < T_OFF:
            L, nc, cx, gy, s, eh = self.draw(t)
            self.eye_px = (cx + nc[0] * s, gy - nc[1] * s)
            lvl = 1.0 + .6 * kick(t)
            new = L * lvl
            if t >= T_SLOW:                                    # tape slow: refresh fraction follows the master's RMS
                ref = db_at(C['crt'] + 1.0)
                fr = float(np.clip(1 - (ref - db_at(t)) / 18, .12, 1))
                k = int(t * FPS); rows = int(H * fr); ph = int((k * H * fr) % H)
                mask = np.zeros((H, 1), np.float32); mask[(np.arange(rows) + ph) % H] = 1
                new = new * mask + (self.prev if self.prev is not None else 0) * .80 * (1 - mask)
            # P31 persistence: walking trails
            base = new if self.prev is None else np.maximum(new, self.prev * .55)
            self.prev = base
            img = self._bloom(base)
        else:
            # beam off = CRT switch-off: the picture collapses to a line, then to the dot, at the needle's eye
            dt = t - T_OFF
            ex, ey = self.eye_px
            if self.ghost is None: self.ghost = self.prev.copy()
            sy = max(.004, math.exp(-dt / .07)); sx = max(.0025, math.exp(-max(dt - .18, 0) / .09)) if dt > .18 else 1.0
            M = np.float32([[sx, 0, ex - sx * ex], [0, sy, ey - sy * ey]])
            col = cv2.warpAffine(self.ghost, M, (W, H), flags=cv2.INTER_AREA)
            boost = 1 / max(math.sqrt(sx * sy), .02) ** .5
            r2 = (XX - ex) ** 2 + (YY - ey) ** 2
            dot = (np.exp(-r2 / (2 * 5.0 ** 2)) + .25 * np.exp(-r2 / (2 * 22.0 ** 2))) * (1 + .8 * kick(t))   # tail onsets 224.946 / 225.283 pulse the dot
            fade = max(0.0, 1 - (t - T_OFF) / (T_LAST - T_OFF)) ** 1.6
            line = np.clip(col * boost, 0, 1.4)
            img = self._bloom(np.maximum(line, dot * (dt > .25) * 1.2) * fade)
        img = self._glass(img, t)
        return img

    def _bloom(self, L):
        b1 = cv2.GaussianBlur(L, (0, 0), 2.5); b2 = cv2.GaussianBlur(L, (0, 0), 12); b3 = cv2.GaussianBlur(L, (0, 0), 45)
        v = L * 1.0 + b1 * 1.3 + b2 * 1.6 + b3 * 1.2
        return v[..., None] * P31[None, None]

    def _glass(self, img, t):
        # tube glass: faint green floor, curved reflection, barrel vignette, grain
        k = .022 + .01 * math.sin(t * 1.3)
        refl = np.exp(-(((XX - W * .28) / (W * .35)) ** 2 + ((YY - H * .18) / (H * .22)) ** 2)) * .035
        img = img + np.array([.010, .028, .018], np.float32) * (1 if t < T_OFF + .3 else 0) + refl[..., None] * (t < T_OFF)
        img = img * VIG + _GRAIN[int(t * FPS) % 12][..., None] * .010
        return img

CRTS = CRT()

# ---------------------------------------------------------------- the reel: shot list on measured onsets
WARM = (1.0, .90, .76); COOL = (.86, .93, 1.0)
def render_frame(t):
    if t < C['library']:      # "Michelangelo gave us the ceiling": tilt across the rotunda murals
        return shot('ceiling', t, C['ceiling'], C['library'], 1.05, 1.50, (-.05, .08), (.05, -.06), -8, 7, gain=1.08)
    if t < C['coins']:        # "Carnegie gave us libraries": push down the stacks
        return shot('library', t, C['library'], C['coins'], 1.05, 1.35, (0, 0), (.02, .03), tone=WARM, gain=1.1, gamma=1.1)
    if t < C['eye1']:         # "Warren gave us an annual meeting ...": coins, push in
        return shot('coins', t, C['coins'], C['eye1'], 1.10, 1.55, (.0, .05), (.05, -.02), 0, -4, tone=(1.0, .86, .62), gain=1.15, gamma=1.15)
    if t < C['hands']:        # "Still doesn't fit.": the eye, narrow; at 191.197 the needle widens, the camel grows more
        st = ease((t - C['eye1b']) / .5)
        return needle_eye(t, 'camel1', C['eye1'], C['hands'], cx=W * .5,
                          eye_a=70 + 18 * st + 4 * (t - C['eye1']), eye_b=H * .36,
                          cam_z=1.55 + .45 * st + .05 * (t - C['eye1']), cam_p=(.06, .03), speed=.65,
                          tilt=2.5 - 1.2 * (t - C['eye1']) / 4.9, push=1.0 + .012 * (t - C['eye1']))
    if t < C['sewing']:       # "most intelligent investor, most disciplined possessor": hands at a needle
        return shot('hands', t, C['hands'], C['sewing'], 1.15, 1.40, (.02, 0), (-.02, .02), sat=.85, gain=1.05)
    if t < C['scope']:        # the machine needle, stabbing
        return shot('sewing', t, C['sewing'], C['scope'], 1.30, 1.55, (.0, .10), (.0, .14), tone=COOL, gain=1.1, gamma=1.1)
    if t < C['coins2']:       # "$100 billion and an ordinary little dresser": Whitney figure on a real scope
        return shot('scope', t, C['scope'], C['coins2'], 1.20, 1.45, (0, 0), (0, 0), -2, 2, gain=1.15)
    if t < C['eye2']:         # "making money without spending"
        return shot('coins2', t, C['coins2'], C['eye2'], 1.10, 1.40, (-.03, 0), (.03, .02), gain=1.0)
    if t < C['legs']:         # "your financial biography has reached its inevitable ending": wider eye, bigger camel
        st = ease((t - C['eye2b']) / .5)
        return needle_eye(t, 'camel1', C['eye2'], C['legs'], cx=W * .52, speed=.62, off=.65 * (C['hands'] - C['eye1']),
                          eye_a=118 + 30 * st + 3 * (t - C['eye2']), eye_b=H * .40,
                          cam_z=2.0 + .45 * st + .06 * (t - C['eye2']), cam_p=(-.04 - .055 * (t - C['eye2']), -.06),
                          tilt=-1.5 + .8 * (t - C['eye2']) / 5, push=1.03 + .015 * (t - C['eye2']))
    if t < C['crt']:          # the camel itself, full frame, striding
        return shot('legs', t, C['legs'], C['crt'], 1.15, 1.30, (0, .05), (.02, .05), tone=WARM, gain=1.25, lift=-.05, gamma=1.25)
    # 214.812 ->: "You spent 96 years increasing the size of the camel ... making the needle any wider."
    img = CRTS.frame(t)
    if t < C['crt'] + 1.0:    # the last archival camel burns in as a phosphor afterimage under the vector camel
        a = 1 - (t - C['crt']) / 1.0
        ghost = frame_at('legs', C['crt'] - C['legs']).mean(-1)
        ghost = move(np.dstack([ghost] * 3), 1.30, .02, .05)[..., 1:2] * P31 * .55 * a ** 2
        img = np.maximum(img, ghost)
    return img

def frames():
    for k in range(NF):
        t = T0 + k / FPS
        img = render_frame(t)
        yield (np.clip(img, 0, 1) * 255).astype(np.uint8)

if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'render'
    if what == 'onsets':
        print(json.dumps(C, indent=1)); print(ONSETS)
    elif what == 'preview':
        os.makedirs(f'{REEL}/out/preview', exist_ok=True)
        for s in sys.argv[2:]:
            t = float(s)
            if t >= C['crt']:                                   # CRT is stateful: run it up from the cut
                CRTS.__init__(); tt = C['crt']
                while tt < t: CRTS.frame(tt); tt += 1 / FPS
            img = render_frame(t)
            cv2.imwrite(f'{REEL}/out/preview/{t:.2f}.jpg', cv2.cvtColor((np.clip(img, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    else:
        for k in SRC: clip(k)
        HN.write_reel(frames(), f'{REEL}/out/reel.mp4', '08', T0, DUR, fps=FPS)
        print('ok', f'{REEL}/out/reel.mp4', NF, 'frames')
