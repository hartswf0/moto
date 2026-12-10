"""03 · The Oracle's Annual Report: REFERENCE REEL (the whole song, 34.41 s, 1280x720, 24 fps).

    python3 -I reel.py                 # render out/reel.mp4 (4 processes)
    python3 -I reel.py --procs 1
    python3 -I reel.py --frames 0,100,279    # write out/probe-<n>.jpg stills only

"You" is PHOTOGRAPHED (revision 3): a 35mm close-up of a man's ringed hand resting at the rail
of a gaming table (Hi Diddle Diddle, 1943, movingimagearchive.com clip 0f4dd907, candidate, rights
unchecked; hand only, no face), matted with GrabCut and a signed distance field. The workers are
archival HANDS only (Master Hands, n.d./1936, candidate, rights unchecked). The Tenant Hand idea from
looks/LOOKS.md D, made into cinema: the real hand's outline is a window onto the workers' footage,
and on slams 1 and 4 the night tears open along that
outline (paper / burning emulsion), not a glass shatter. Every cut is on a measured onset of the
unaltered master (computed below with librosa, cached in out/onsets.json, quoted in REEL.md). The
only type on screen is diegetic: a time card.
"""
import os, sys, math, json, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
OUT = os.path.join(HERE, 'out'); CACHE = os.path.join(OUT, 'cache')
os.makedirs(CACHE, exist_ok=True)
sys.path.insert(0, os.path.join(FILM, 'src')); sys.path.insert(0, os.path.join(ROOT, 'sweep'))
import film                      # cues, beat phase, clock origin (the drawn hand is no longer used)
import harness                   # write_reel: muxes the UNALTERED master

W, H, FPS = 1280, 720, 24
MASTER = os.path.join(ROOT, '.masters', '03.ogg')
CUES = film.CUES
DUR = CUES['duration_s']                        # 34.412 s, master ends at full level: hard cut
NFR = int(math.ceil(DUR * FPS))                 # 826 frames; ffmpeg -shortest ends the file on the last sample

# =========================================================================== measured audio
def measure():
    p = os.path.join(OUT, 'onsets.json')
    if os.path.exists(p):
        return json.load(open(p))
    import librosa
    y, sr = librosa.load(MASTER, sr=22050, mono=True)
    hop = 256
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units='time')
    st = env[librosa.time_to_frames(on, sr=sr, hop_length=hop)]; st = st / st.max()
    _, perc = librosa.effects.hpss(y)
    penv = librosa.onset.onset_strength(y=perc, sr=sr, hop_length=hop)
    pon = librosa.onset.onset_detect(onset_envelope=penv, sr=sr, hop_length=hop, units='time')
    pst = penv[librosa.time_to_frames(pon, sr=sr, hop_length=hop)]; pst = pst / pst.max()
    # slam ATTACKS: the pilot's 4 hits are percussive-RMS peaks; the picture cut goes on the attack,
    # i.e. the first 5 ms window before the peak whose percussive RMS reaches half the peak's.
    win = int(0.005 * sr); att = []
    for s in CUES['slams']:
        a, b = int((s - 0.25) * sr), int((s + 0.03) * sr)
        r = np.sqrt(np.convolve(perc[a:b] ** 2, np.ones(win) / win, 'same'))
        pk = int(np.argmax(r)); k = pk
        while k > 0 and r[k] > 0.5 * r[pk]:
            k -= 1
        att.append(round((a + k) / sr, 3))
    d = dict(method='librosa 0.x onset_strength/onset_detect, sr 22050, hop 256; percussive = librosa.effects.hpss',
             onsets=[[round(float(t), 3), round(float(s), 3)] for t, s in zip(on, st)],
             perc_onsets=[[round(float(t), 3), round(float(s), 3)] for t, s in zip(pon, pst)],
             slams_rms_peak=CUES['slams'], slam_attacks=att, duration=round(len(y) / sr, 3))
    json.dump(d, open(p, 'w'), indent=1)
    return d

M = measure()
ONS = [t for t, s in M['onsets']] + [t for t, s in M['perc_onsets']]
BEATS = CUES['beats']

def on(t):
    """A cut time must be a measured onset (full mix or percussive) or a measured beat, within 15 ms."""
    c = min(ONS + BEATS, key=lambda x: abs(x - t))
    assert abs(c - t) < 0.015, (t, c)
    return c

SL = M['slam_attacks']                          # ~[11.57, 19.2, 26.38, 33.01]
SLAM_PEAK = CUES['slams']

def fr(t):
    return int(round(t * FPS))

# =========================================================================== archive (hands only)
R2 = 'https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/'
SRC = {   # key: (file, 16:9 crop y-offset inside the 4:3 picture as a fraction of 1080, what the hands do)
    'pour':   ('98bec736-20c7-5c6b-9d27-29ab8fc40861', 0.10, 'Master Hands: molten metal poured at night, silhouettes only'),
    'sand':   ('db4f1c89', 0.12, 'Master Hands: bare forearms packing sand moulds'),
    'slap':   ('1702537b-cb85-53f4-b4bc-213cb1207920', 0.15, 'Master Hands: a hand slapping sand into a mould'),
    'spring': ('92378b16-5aa1-57c3-8678-fed5d106aec5', 0.12, 'Master Hands: spring-coiling machine / gloved hand at the grinder'),
    'lathe':  ('eadc1a8a-6989-5d12-915d-920f2c1493a2', 0.25, 'Master Hands: hand on a turret-lathe chuck'),
    'press':  ('e45bdf96-35aa-5ce1-9673-28df7d6e5e53', 0.25, 'Master Hands: hands feeding a punch press'),
    'liners': ('d74bbb01-9435-54e3-af6c-076e2ac2e115', 0.25, 'Master Hands: hands seating cylinder liners'),
    # Revision 2: hands/metal-only pour shots replace the whole-body silhouettes (crop = x, y, w, h in source px)
    'rod':    ('e2da5e75-aac3-567c-84c8-0b7e570ed647', (640, 0, 1040, 585), 'Master Hands: a hand with a skimming rod over the molten spout (face cropped out)'),
    'cast':   ('98bec736-20c7-5c6b-9d27-29ab8fc40861', (900, 440, 720, 405), 'Master Hands: molten iron into the mould, sparks (machinery only)'),
    'stream': ('55312ab2', (0, 50, 320, 180), 'Master Hands (Part II): the molten stream into the mould, close'),
}
SW, SH = 1440, 810                              # 16:9 window inside the 1440x1080 4:3 picture (no pillarbox)

def src_path(key):
    f = SRC[key][0]
    for d in (os.path.join(FILM, 'out', 'clips'), os.path.join(OUT, 'clips')):
        p = os.path.join(d, f + '.mp4')
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f)

_dec = {}
def decode(key, c0, c1):
    """Grey frames at 24 fps of clip time [c0, c1), cropped to the 16:9 window. Cached .npy (mmap)."""
    c0 = max(0.0, c0)
    k = (key, round(c0, 3), round(c1, 3))
    if k in _dec:
        return _dec[k]
    p = os.path.join(CACHE, f'{key}_{c0:.3f}_{c1:.3f}.npy')   # key names its crop
    if not os.path.exists(p):
        cr = SRC[key][1]
        if isinstance(cr, tuple):
            vf = f'fps={FPS},crop={cr[2]}:{cr[3]}:{cr[0]}:{cr[1]},scale={SW}:{SH}:flags=bicubic,format=gray'
        else:
            vf = f'fps={FPS},crop={SW}:{SH}:240:{int(cr * 1080)},format=gray'
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{c0:.3f}', '-i', src_path(key), '-t', f'{c1 - c0:.3f}',
                              '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.uint8); a = a[: len(a) // (SW * SH) * SW * SH].reshape(-1, SH, SW)
        np.save(p, a)
    _dec[k] = (c0, np.load(p, mmap_mode='r'))
    return _dec[k]

def affine(z, px, py, rot, sw, sh, ox=0.0, oy=0.0):
    """PIL AFFINE coefficients mapping output (W x H) to a source (sw x sh): zoom z (1 = fit width),
    pan px,py in [-1,1] of the available margin, rotation rot (rad), extra output-pixel offset ox,oy."""
    sc = W / sw * z
    cx = sw / 2 + px * (sw - W / sc) / 2
    cy = sh / 2 + py * max(0.0, sh - H / sc) / 2
    ca, sa = math.cos(rot), math.sin(rot)
    a, b, d, e = ca / sc, sa / sc, -sa / sc, ca / sc
    x0, y0 = -W / 2 - ox, -H / 2 - oy
    return (a, b, cx + a * x0 + b * y0, d, e, cy + d * x0 + e * y0)

def footage(key, c, cam):
    """One grey frame of the shot at clip time c, through the camera; float32 0..1, H x W."""
    c0, arr = decode(*_ranges[key + '@' + str(cam['seg'])])
    i = int(np.clip(round((c - c0) * FPS), 0, len(arr) - 1))
    im = Image.fromarray(np.asarray(arr[i]))
    im = im.transform((W, H), Image.AFFINE, affine(cam['z'], cam['px'], cam['py'], cam['rot'], SW, SH, cam['ox'], cam['oy']),
                      resample=Image.BILINEAR)
    return np.asarray(im, np.float32) / 255.0

SODIUM = np.array([1.06, 0.74, 0.44], np.float32)
def grade_sodium(g, gain=1.0):
    """Archive grey -> sodium night: crushed amber shadows, hot near-white highlights."""
    g = np.clip((g - 0.035) / 0.9, 0, 1)
    g = 0.55 * g + 0.45 * g * g * (3 - 2 * g)
    rgb = np.stack([g ** 0.85 * 1.06, g ** 1.12 * 0.76, g ** 1.7 * 0.50], -1)
    hot = np.clip(g - 0.72, 0, None)[..., None] * np.array([0.3, 0.6, 1.1], np.float32)
    return (rgb + hot) * gain

# =========================================================================== "you": the hand (PHOTOGRAPHED)
# Revision 3: the Revision-2 plate (Mental Hospital, 1953: a patient's hands) is REMOVED. Patients and
# private people in vulnerable settings are not material for satire. "You" is now a man's ringed hand
# resting at the padded rail of a gaming table, a chip under one fingertip (Hi Diddle Diddle, 1943,
# a studio feature; movingimagearchive.com clip 0f4dd907, candidate, rights unchecked; public-domain
# marked on archive.org). Hand only: no face, no identifiable person. The 320x240 file is upscaled 2x
# (Lanczos, light unsharp) to a 640x480 plate, matted with GrabCut seeded by a hand polygon, then
# temporally smoothed and turned into a signed distance field; the workers play inside that outline.
def _noise(shape, sigma, seed):
    from scipy.ndimage import gaussian_filter
    r = np.random.default_rng(seed).standard_normal(shape).astype(np.float32)
    n = gaussian_filter(r, sigma)
    return (n - n.mean()) / (n.std() + 1e-6)

PLATE_ID = '0f4dd907'
PLATE_URL = R2 + 'df507914-fbb7-5b4a-815e-1de974224243/v4-conditional-luna-1/clips/0f4dd907-3ad7-5e5c-905c-174711b8c7f6.mp4'
PLATE_SPAN = (1, 51)                            # film frames used: frame 0 is a dissolve in, 51-52 the next shot (a face)
PW, PH = 640, 480                               # plate pixels (the 320x240 file upscaled 2x)
PVIEW = 600.0                                   # plate pixels across the frame at camera z = 1
HAND_C = (450.0, 200.0)                         # the hand's mass (matte centroid, knuckles)
# seed polygon for GrabCut (plate px): the hand, wrist off the top/right edges, fingertips on the rail
HAND_POLY = [(180, 240), (200, 265), (240, 322), (290, 332), (340, 342), (380, 347), (470, 334), (520, 324),
             (600, 292), (640, 272), (640, 0), (410, 0), (330, 55), (260, 125)]

def _plate_src():
    p = os.path.join(OUT, 'clips', PLATE_ID + '.mp4')
    if not os.path.exists(p):
        subprocess.run(['curl', '-sf', '-o', p, PLATE_URL], check=True)
    return p

def build_plate():
    """The hand's film frames (2x upscaled), its GrabCut matte (per frame, temporally smoothed) and the
    signed distance (plate px, > 0 outside the hand). Cached."""
    p = os.path.join(CACHE, 'plate_v3.npz')
    if os.path.exists(p):
        d = np.load(p)
        return d['g'], d['m'], d['sdf']
    import cv2
    from scipy import ndimage as nd
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', _plate_src(), '-vf', f'scale={PW}:{PH}:flags=lanczos,unsharp=5:5:0.6',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, PH, PW)[PLATE_SPAN[0]:PLATE_SPAN[1]].copy()
    base = np.zeros((PH, PW), np.uint8); cv2.fillPoly(base, [np.array(HAND_POLY, np.int32)], 1)
    ker = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    seed = np.full((PH, PW), cv2.GC_BGD, np.uint8)
    seed[cv2.dilate(base, ker(18)) > 0] = cv2.GC_PR_BGD
    seed[base > 0] = cv2.GC_PR_FGD
    core = cv2.erode(base, ker(28)) > 0
    hard = []
    for f in a:
        gf = f.astype(np.float32) / 255
        bl = cv2.GaussianBlur(gf, (0, 0), 2)
        sd = np.sqrt(np.maximum(cv2.GaussianBlur(gf * gf, (0, 0), 3) - cv2.GaussianBlur(gf, (0, 0), 3) ** 2, 0))
        im = np.dstack([f, (bl * 255).astype(np.uint8), np.clip(sd * 1275, 0, 255).astype(np.uint8)])   # grey, smooth grey, felt texture
        m = seed.copy()
        m[core & (bl > 70 / 255)] = cv2.GC_FGD
        m[bl < 35 / 255] = cv2.GC_BGD
        cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
        hard.append(((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.float32))
    k = nd.gaussian_filter1d(np.array(hard), 1.2, axis=0)          # breathes, does not boil
    ms, sdfs = [], []
    for f in k:
        b = nd.gaussian_filter(f, 1.0) > 0.5
        lab, n = nd.label(b)
        if n:
            sz = nd.sum(b, lab, range(1, n + 1))
            b = lab == (1 + int(np.argmax(sz)))
        b = nd.binary_opening(b, iterations=2)
        b = nd.binary_fill_holes(b)
        sd = nd.distance_transform_edt(~b) - nd.distance_transform_edt(b)
        sd = nd.gaussian_filter(sd.astype(np.float32), 1.5)
        ms.append(np.clip(0.5 - sd / 1.6, 0, 1)); sdfs.append(sd)
    g = a; m = (np.array(ms) * 255).astype(np.uint8); sdf = np.array(sdfs).astype(np.float16)
    np.savez(p, g=g, m=m, sdf=sdf)
    return g, m, sdf

PLATE_G, PLATE_M, PLATE_SDF = build_plate()
NPL = len(PLATE_G)
PLATE_FPS = 24.0
_pn = {}
def plate_noise(name):
    """Fixed noise in plate coordinates (it sticks to the hand): low = tear front, fib = paper fibres."""
    if name not in _pn:
        if name == 'low':
            _pn[name] = (np.tanh(_noise((PH, PW), 9, 11) * 0.9) * 0.5 + 0.5).astype(np.float32)
        else:
            _pn[name] = (np.tanh((_noise((PH, PW), 0.8, 12) + 0.6 * _noise((PH, PW), 3, 13)) * 1.2) * 0.5 + 0.5).astype(np.float32)
    return _pn[name]

def plate_time(t):
    """Global time -> plate frame (float). The 2.1 s take is played forward and back on a slow sine,
    so the hand's own small movements read as breathing at rest (no visible reversal: speed -> 0 there)."""
    span = NPL - 1.0
    return span * (0.5 - 0.5 * math.cos(2 * math.pi * t / 9.0 + 0.4))

def plate_affine(cam):
    sc = W / PVIEW * cam['z']
    ca, sa = math.cos(cam.get('rot', 0)), math.sin(cam.get('rot', 0))
    a, b, d, e = ca / sc, sa / sc, -sa / sc, ca / sc
    x0, y0 = -W / 2 - cam.get('ox', 0), -H / 2 - cam.get('oy', 0)
    return (a, b, cam['cx'] + a * x0 + b * y0, d, e, cam['cy'] + d * x0 + e * y0), sc

def to_screen(cam, x, y):
    sc = W / PVIEW * cam['z']
    ca, sa = math.cos(cam.get('rot', 0)), math.sin(cam.get('rot', 0))
    dx, dy = x - cam['cx'], y - cam['cy']
    return (W / 2 + cam.get('ox', 0) + sc * (ca * dx - sa * dy), H / 2 + cam.get('oy', 0) + sc * (sa * dx + ca * dy)), sc

def _warp(arr, A, mode='L', res=Image.BICUBIC, fill=0):
    if mode == 'F':
        im = Image.fromarray(np.ascontiguousarray(arr, np.float32), 'F')
        return np.asarray(im.transform((W, H), Image.AFFINE, A, resample=Image.BILINEAR, fillcolor=fill), np.float32)
    im = Image.fromarray(np.ascontiguousarray(arr))
    return np.asarray(im.transform((W, H), Image.AFFINE, A, resample=res, fillcolor=fill), np.float32) / 255

def plate_frame(t):
    """Blend of the two nearest film frames at plate time; returns grey, matte, sdf in plate px."""
    ft = plate_time(t); i = int(ft); u = ft - i; j = min(i + 1, NPL - 1)
    g = PLATE_G[i] * (1 - u) + PLATE_G[j] * u
    m = PLATE_M[i] * (1 - u) + PLATE_M[j] * u
    sd = PLATE_SDF[i].astype(np.float32) * (1 - u) + PLATE_SDF[j].astype(np.float32) * u
    return g.astype(np.uint8), m.astype(np.uint8), sd

MOON = np.array([0.74, 0.84, 1.02], np.float32)
GILT = np.array([1.30, 0.90, 0.46], np.float32)

def night(t, cam, gold=0.0, tenant=None, tear_amt=0.0, spill_gain=1.0, want_sdf=False):
    """The photographed resting hand through the camera, toned as moonlit night. tenant = sodium
    footage to show inside the hand's real outline; tear_amt frays the outline outward (ragged,
    fibrous, along the matte edge). Returns (rgb, hole[, sdf_out in output px])."""
    A, sc = plate_affine(cam)
    g8, m8, sd = plate_frame(t)
    g = _warp(g8, A)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    (hx, hy), _ = to_screen(cam, *HAND_C)
    r2 = ((xx - hx) / (W * 0.55 * cam['z'] ** 0.4)) ** 2 + ((yy - hy) / (H * 0.6 * cam['z'] ** 0.4)) ** 2
    spot = np.exp(-r2 * 1.4) * gold
    # night key: the moon falls on the hand; the felt and the rail fall away into blue-black
    # (a soft pool built from the hand's own matte, so the photograph is only re-lit, nothing painted)
    pool = _warp(np.asarray(Image.fromarray(m8).filter(ImageFilter.GaussianBlur(26)), np.uint8), A, res=Image.BILINEAR)
    mm = _warp(m8, A, res=Image.BILINEAR)
    lit = g * (0.36 + 0.34 * pool + 0.30 * mm)
    # moonlight toning of the real B&W emulsion: blue-black shadows, cool silver skin
    base = (lit ** 1.15)[..., None] * MOON * 1.08 + np.array([0.008, 0.012, 0.026], np.float32)
    gilt = (np.clip(lit * 1.3, 0, 1.4) ** 0.85)[..., None] * GILT
    img = base * (1 - spot[..., None]) + gilt * spot[..., None]
    hole = None
    sdo = None
    if tenant is not None or want_sdf:
        sdo = _warp(sd, A, 'F', fill=60.0) * sc          # signed distance in OUTPUT px
    if tenant is not None:
        low = _warp((plate_noise('low') * 255).astype(np.uint8), A, res=Image.BILINEAR)
        fib = _warp((plate_noise('fib') * 255).astype(np.uint8), A, res=Image.BILINEAR)
        rim = 3.2 * sc                                   # a band of real skin stays at the edge (the fingers' outline)
        reach = tear_amt * sc * (5 + 30 * low ** 2) + tear_amt * sc * 4 * (fib - 0.5)
        eff = sdo + rim - reach                          # < 0: the footage shows
        hole = np.clip(0.5 - eff / (1.0 + 0.6 * sc), 0, 1)
        # skin texture carried into the tenant: wrinkles and grain of the real hand
        gb = np.asarray(Image.fromarray(g8).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
        tex = _warp(np.clip((g8.astype(np.float32) / 255 + 0.03) / (gb + 0.03) * 128, 0, 255).astype(np.uint8), A, res=Image.BILINEAR) / 0.502
        tex = np.clip(tex, 0.6, 1.5)
        # a double exposure: the workers inside, the real hand's skin still printed over them
        inside = tenant * (0.62 + 0.38 * tex[..., None]) * (0.5 + 0.8 * g[..., None]) + (g ** 1.5)[..., None] * MOON * 0.14   # the hand's own shading (finger creases) prints through
        # the creases between touching fingers (index and middle meet in this take) print as dark valleys
        gw = _warp(np.asarray(Image.fromarray(g8).filter(ImageFilter.GaussianBlur(9)), np.uint8), A, res=Image.BILINEAR)
        crease = np.clip((gw - g) / 0.07, 0, 1) ** 1.2
        inside = inside * (1 - 0.7 * crease)[..., None]
        # the outline must read as FINGERS whatever the footage does: the footage is shaded down just
        # inside the edge (a dark contour, like the hand's own thickness) ...
        depth = np.clip(-eff, 0, None) / (7.0 * sc)
        inside = inside * (0.38 + 0.62 * (1 - np.exp(-depth ** 1.3)))[..., None]
        lum = float(tenant.mean())
        spill = np.asarray(Image.fromarray((hole * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40 * sc ** 0.5)), np.float32) / 255
        img = img + spill[..., None] * SODIUM * (0.10 + 0.9 * lum) * spill_gain * (0.25 + 0.9 * g[..., None])
        img = img * (1 - hole[..., None]) + inside * hole[..., None]
        # ... and the skin rim outside it carries a cool edge light (moon on the fingers' sides)
        edge = np.exp(-((sdo + 0.45 * rim) / (0.55 * rim + 1.0)) ** 2) * (1 - hole) * (1 - min(1.0, tear_amt * 1.5))
        img = img + edge[..., None] * MOON * (0.30 + 0.45 * lum) * (0.5 + 0.8 * g[..., None])
        # the seam: a burning, fibrous line where the outline gives (only while it frays)
        seam = np.exp(-(eff / (0.8 + 0.5 * sc)) ** 2) * (0.35 + 0.65 * fib)
        img = img + seam[..., None] * SODIUM * (0.25 + 2.6 * tear_amt) * min(1.0, 0.25 + 3 * tear_amt)
    if want_sdf:
        return img, hole, sdo
    return img, hole

# =========================================================================== the time card (diegetic type)
FT_PRINT = '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf'
FT_SANS = '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'
FT_MONO = '/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf'
CW, CH = 1500, 2100

def clock_str(t):
    s = int(film.CLOCK0 + t)
    return f'{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}'

def ink(img_L, seed, amt=0.45):
    """Rubber-stamp coverage: uneven ink, broken edges."""
    n = _noise(img_L.shape, 1.2, seed) * 0.6 + _noise(img_L.shape, 9, seed + 1)
    cov = np.clip(img_L * (0.75 + amt * np.tanh(n)), 0, 1)
    return np.asarray(Image.fromarray((cov * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)), np.float32) / 255

_card = {}
def card_texture(n_rows, rip):
    k = (n_rows, rip)
    if k in _card:
        return _card[k]
    p = os.path.join(CACHE, f'card_{n_rows}_{int(rip)}.npy')
    if os.path.exists(p):
        _card[k] = np.load(p); return _card[k]
    paper = 0.86 + 0.05 * _noise((CH, CW), 40, 21) + 0.025 * _noise((CH, CW), 1.5, 22)
    paper = np.clip(paper, 0, 1)
    base = np.stack([paper * 0.97, paper * 0.93, paper * 0.80], -1)
    pr = Image.new('L', (CW, CH), 0); d = ImageDraw.Draw(pr)
    f1 = ImageFont.truetype(FT_PRINT, 92); f2 = ImageFont.truetype(FT_SANS, 46); f3 = ImageFont.truetype(FT_SANS, 40)
    d.text((CW / 2, 120), 'TIME CARD', font=f1, fill=255, anchor='mm')
    d.text((110, 250), 'No.', font=f2, fill=255); d.line([(200, 298), (700, 298)], fill=255, width=4)
    d.text((780, 250), 'NIGHT', font=f2, fill=255); d.line([(940, 298), (1390, 298)], fill=255, width=4)
    d.rectangle([90, 360, CW - 90, CH - 120], outline=255, width=6)
    cols = [90, 380, 885, CW - 90]
    for x in cols[1:-1]:
        d.line([(x, 360), (x, CH - 120)], fill=255, width=4)
    d.text(((cols[0] + cols[1]) / 2, 420), 'DAY', font=f3, fill=255, anchor='mm')
    d.text(((cols[1] + cols[2]) / 2, 420), 'IN', font=f3, fill=255, anchor='mm')
    d.text(((cols[2] + cols[3]) / 2, 420), 'OUT', font=f3, fill=255, anchor='mm')
    for r in range(1, 9):
        y = 470 + r * 175
        d.line([(90, y), (CW - 90, y)], fill=255, width=3)
    printed = ink(np.asarray(pr.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255, 31, 0.15)
    col_print = np.array([0.30, 0.44, 0.48], np.float32)
    img = base * (1 - printed[..., None] * (1 - col_print))
    # stamped clock times: one row per slam (IN 03:14:00 = the film's first frame)
    st = Image.new('L', (CW, CH), 0); d = ImageDraw.Draw(st)
    fm = ImageFont.truetype(FT_MONO, 92); fd = ImageFont.truetype(FT_MONO, 70)
    d.text(((cols[0] + cols[1]) / 2, 560), 'MON', font=fd, fill=255, anchor='mm')
    d.text(((cols[1] + cols[2]) / 2 + 6, 560), clock_str(0), font=fm, fill=255, anchor='mm')
    for i in range(n_rows):
        y = 560 + (i + 1) * 175
        d.text(((cols[0] + cols[1]) / 2, y), 'MON', font=fd, fill=255, anchor='mm')
        d.text(((cols[2] + cols[3]) / 2 + 8 * (i % 2), y), clock_str(SLAM_PEAK[i]), font=fm, fill=255, anchor='mm')
    sti = ink(np.asarray(st, np.float32) / 255, 41)
    img = img * (1 - sti[..., None] * (1 - np.array([0.33, 0.20, 0.42], np.float32)))
    if rip:   # the lyric of record, as a rubber stamp: the only lyric on screen
        sz = (1500, 420)
        s = Image.new('L', sz, 0); d = ImageDraw.Draw(s)
        d.rounded_rectangle([12, 12, sz[0] - 12, sz[1] - 12], 30, outline=255, width=22)
        d.rounded_rectangle([46, 46, sz[0] - 46, sz[1] - 46], 18, outline=255, width=7)
        f = ImageFont.truetype(FT_SANS, 168)
        d.text((sz[0] / 2, sz[1] / 2 + 6), 'REST IN PEACE', font=f, fill=255, anchor='mm')
        s = s.rotate(9, expand=True, resample=Image.BICUBIC)
        canvas = Image.new('L', (CW, CH), 0); canvas.paste(s, ((CW - s.width) // 2 + 10, 1080 - s.height // 2))
        rs = ink(np.asarray(canvas, np.float32) / 255, 51, 0.6)
        img = img * (1 - rs[..., None] * (1 - np.array([0.62, 0.08, 0.06], np.float32)))
    img = np.clip(img, 0, 1).astype(np.float32)
    np.save(p, img)
    _card[k] = img
    return img

_bgc = {}
def _bgn():
    if 'n' not in _bgc:
        _bgc['n'] = np.clip(_noise((H, W), 30, 61) * 0.5 + 0.5, 0, 1)
    return _bgc['n']

def _persp(dst, src):
    """Coefficients for PIL PERSPECTIVE: output point (dst) -> source point (src)."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def card_coeffs(cam):
    """Output (screen) corners -> card texture coords, via the inverse of proj."""
    sc = cam['z'] * 0.62
    ca, sa = math.cos(cam['rot']), math.sin(cam['rot'])
    def proj(u, v):
        x = (u - cam['cx']) * sc; y = (v - cam['cy']) * sc
        k = 1 + 0.00018 * y
        x, y = x * k, y * (0.92 + 0.00006 * y)
        return (W / 2 + cam['ox'] + ca * x - sa * y, H / 2 + cam['oy'] + sa * x + ca * y)
    src = [(0, 0), (CW, 0), (CW, CH), (0, CH)]
    dst = [proj(u, v) for u, v in src]
    return _persp(dst, src)

def card_view(t, cam, n_rows, rip, light_t):
    tex = card_texture(n_rows, rip)
    im = Image.fromarray((tex * 255).astype(np.uint8))
    coeffs = card_coeffs(cam)
    out = im.transform((W, H), Image.PERSPECTIVE, coeffs, resample=Image.BICUBIC, fillcolor=(0, 0, 0))
    m = Image.new('L', (CW, CH), 255).transform((W, H), Image.PERSPECTIVE, coeffs, resample=Image.BILINEAR, fillcolor=0)
    a = np.asarray(out, np.float32) / 255; ma = np.asarray(m, np.float32)[..., None] / 255
    bl = np.asarray(out.filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    f = np.clip(np.abs(yy - (H * 0.5 + cam.get('focus', 0))) / (H * 0.45), 0, 1)[..., None] ** 1.4
    a = a * (1 - f) + bl * f
    rake = np.clip(1.2 - np.hypot(xx - W * 0.2, yy + H * 0.25) / (W * 1.0), 0.10, 1)
    ph = film.beat_phase(light_t)
    sweep = 1 - 0.5 * np.exp(-((xx * 0.7 + yy * 0.7 - (ph * 2600 - 500)) / 160) ** 2)
    bg = (0.04 + 0.05 * _bgn())[..., None] * np.array([0.9, 0.7, 0.5], np.float32)
    a = a * ma + bg * (1 - ma)
    flick = 0.93 + 0.07 * math.sin(light_t * 37) * math.sin(light_t * 13)
    return a * (rake * sweep)[..., None] * SODIUM * 1.3 * flick

# =========================================================================== the tear (the outline rips open)
_tn = {}
def _tear_noise():
    if not _tn:
        _tn['low'] = (np.tanh(_noise((H, W), 14, 71)) * 0.5 + 0.5).astype(np.float32)
        _tn['fib'] = (np.tanh((_noise((H, W), 0.9, 72) + 0.7 * _noise((H, W), 2.5, 73)) * 1.3) * 0.5 + 0.5).astype(np.float32)
        rng = np.random.default_rng(74)
        _tn['rips'] = [(rng.uniform(-math.pi, math.pi), rng.uniform(0.5, 1.0), rng.uniform(0.02, 0.05)) for _ in range(7)]
    return _tn

def tear(base_rgb, frozen_rgb, sdo, center, dt, power=1.0, span=0.6):
    """The frozen night (the last frame of the hand shot) tears open ALONG THE HAND'S OUTLINE:
    sdo is that frame's signed distance to the real matte (output px). The rip starts at the edge
    of the hand and runs outward with a ragged front and a few long tear lines, like paper or a film
    emulsion burning in the gate: a white-hot fibrous lip, an amber burn just behind it, a char
    margin on the paper side. Torn-away night reveals the new shot."""
    n = _tear_noise()
    cx, cy = center
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    th = np.arctan2(yy - cy, xx - cx)
    k = max(0.0, dt - 0.01)
    R = power * 900 * min(k / span, 1.6) ** 1.6           # accelerating, like a rip running: front distance from the outline
    rip = np.zeros((H, W), np.float32)
    for a0, amp, wd in n['rips']:
        d = np.angle(np.exp(1j * (th - a0)))
        rip = np.maximum(rip, amp * np.exp(-(d / (wd * (1 + 2 * k))) ** 2))
    rip_len = power * 700 * min(k / (0.58 * span), 1.8) ** 1.2         # tear lines run ahead of the front
    eff = sdo - R * (0.55 + 0.45 * n['low']) - rip * rip_len * (0.7 + 0.3 * n['fib']) - 10 * (n['fib'] - 0.5)
    # a slight outward lift of the remaining paper near the front (it curls away)
    s = 1 + 0.05 * min(1.0, k / (0.5 * span))
    A = (1 / s, 0, cx - cx / s, 0, 1 / s, cy - cy / s)
    fz = np.asarray(Image.fromarray((np.clip(frozen_rgb, 0, 1) * 255).astype(np.uint8)).transform((W, H), Image.AFFINE, A, resample=Image.BILINEAR), np.float32) / 255
    keep = np.clip(eff / 1.5, 0, 1)                                     # 1 = the night still there
    char = np.exp(-(np.clip(eff, 0, None) / 9.0) ** 1.5) * keep            # scorched paper side
    lip = np.clip(1 - np.abs(eff - 2.5) / (2.5 + 3 * n['fib']), 0, 1) * (n['fib'] > 0.42)
    burn = np.exp(-(np.clip(-eff, 0, None) / 14.0)) * (1 - keep)          # glowing just inside the rip
    out = base_rgb * (1 - keep[..., None]) + fz * (1 - 0.75 * char[..., None]) * keep[..., None]
    out = out + burn[..., None] * SODIUM * 1.3 * math.exp(-k / (1.5 * span))
    out = out + lip[..., None] * np.array([1.25, 1.05, 0.80], np.float32) * (0.6 + 0.4 * math.exp(-k / span))
    return out

# =========================================================================== the edit (all cut times measured)
def lerp(a, b, x):
    return a + (b - a) * x

def sm(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

T_LAMP = CUES['right_in']                         # 4.226 s: section boundary (beatgrids) = beat 9
assert abs(T_LAMP - on(4.226)) < 1e-6
# each entry: (t_in, kind, spec). t_in is measured (on() asserts it) or a slam attack.
EDL = [   # night cameras are in PLATE pixels (640x480 plate; z 1 = 600 px across the frame; views stay inside the plate)
    (0.0,        'night',  dict(name='N1 you, at rest (the photographed hand)', cam0=dict(z=1.06, cx=335, cy=245), cam1=dict(z=1.28, cx=360, cy=230), gold=(0, 0))),
    (on(2.357),  'night',  dict(name='N2 "masterpiece": the spot comes on', cam0=dict(z=1.45, cx=385, cy=220), cam1=dict(z=1.55, cx=390, cy=222), gold=(1.0, 1.0), snap=True)),
    (on(3.262),  'night',  dict(name='N3 gilt fingertip on the chip, ECU', cam0=dict(z=1.95, cx=290, cy=262, rot=-0.04), cam1=dict(z=2.1, cx=298, cy=262, rot=-0.035), dof=True, focus=(225, 255), gold=(1.15, 1.0))),
    (T_LAMP,     'foot',   dict(name='F pour: the lamp strikes (metal only, no figure)', key='cast', c0=14.3, z=(1.04, 1.14), p0=(0.3, 0.2), p1=(0.0, 0.1), lamp=True)),
    (on(6.188),  'foot',   dict(name='F a hand and a rod over the molten spout', key='rod', c0=11.5, z=(1.05, 1.15), p0=(-0.3, -0.3), p1=(-0.2, -0.2), gain=1.45)),
    (on(7.616),  'tenant', dict(name='T1 your hand, rented',              key='sand', c0=3.0, cam0=dict(z=1.06, cx=335, cy=245), cam1=dict(z=1.22, cx=350, cy=240), fz=(1.05, 1.12))),
    (on(9.044),  'foot',   dict(name='F spring coiling',                  key='spring', c0=1.4, z=(1.12, 1.24), p0=(-0.3, 0.0), p1=(0.2, 0.0))),
    (on(9.996),  'tenant', dict(name='T2 closer',                         key='press', c0=6.0, cam0=dict(z=1.7, cx=395, cy=235, rot=0.03), cam1=dict(z=1.95, cx=400, cy=240, rot=0.02), fz=(1.15, 1.2))),
    (on(10.948), 'foot',   dict(name='F lathe, approach',                 key='lathe', c0=30.0, z=(1.18, 1.3), p0=(0.2, 0.3), p1=(0.0, 0.5))),
    (on(11.436), 'tenant', dict(name='T3 ECU, the outline frays',         key='lathe', c0=38.13 + (on(11.436) - 11.625), cam0=dict(z=1.5, cx=375, cy=245), cam1=dict(z=1.75, cx=370, cy=250), fz=(1.1, 1.1), crack=(0.4, 1.0), cont=True)),
    (SL[0],      'foot',   dict(name='SLAM 1: lathe contact; the outline tears', key='lathe', c0=38.13 + (SL[0] - 11.625), z=(1.1, 1.2), p0=(0, 0), p1=(0.1, -0.1), slam=0, shatter=True, cont=True)),
    (on(12.365), 'foot',   dict(name='F sand moulds',                     key='sand', c0=8.0, z=(1.1, 1.22), p0=(-0.4, 0.2), p1=(0.3, 0.0))),
    (on(14.118), 'foot',   dict(name='F a hand in the mould',             key='slap', c0=1.0, z=(1.2, 1.08), p0=(0.0, -0.3), p1=(0.0, 0.3))),
    (on(15.720), 'foot',   dict(name='F pour again: the stream, close', key='stream', c0=18.95, z=(1.05, 1.12), p0=(0.0, 0.1), p1=(0.1, 0.0))),
    (on(16.672), 'card',   dict(name='C the time card: OUT stamped on the onset', rows=0, stamp_at=on(17.148), rip=False, cam0=dict(z=1.15, cx=760, cy=760, rot=-0.10, ox=0, oy=0), cam1=dict(z=1.7, cx=1050, cy=720, rot=-0.05, ox=0, oy=0))),
    (on(17.786), 'night',  dict(name='N4 you, still at rest',              cam0=dict(z=1.25, cx=350, cy=232), cam1=dict(z=1.36, cx=355, cy=235), gold=(0.0, 0.25))),
    (SL[1],      'foot',   dict(name='SLAM 2: sparks',                    key='spring', c0=12.19 + (SL[1] - 19.25), z=(1.05, 1.2), p0=(0.2, 0.0), p1=(0.0, 0.2), slam=1)),
    (on(20.968), 'night',  dict(name='D1 you (gilt, still)',              cam0=dict(z=1.4, cx=370, cy=225), cam1=dict(z=1.46, cx=372, cy=227), gold=(0.9, 0.9))),
    (on(22.384), 'foot',   dict(name='D2 pour (metal only)',              key='cast', c0=16.3, z=(1.1, 1.18), p0=(0.2, 0.3), p1=(0.0, 0.2))),
    (on(23.371), 'night',  dict(name='D3 you, the ring, ECU',             cam0=dict(z=1.95, cx=478, cy=205, rot=0.02), cam1=dict(z=2.05, cx=482, cy=207, rot=0.02), dof=True, focus=(605, 190), gold=(0.95, 0.95))),
    (on(24.311), 'foot',   dict(name='D4 press',                          key='press', c0=8.6, z=(1.25, 1.35), p0=(0.0, 0.0), p1=(0.2, 0.1))),
    (on(24.776), 'night',  dict(name='D5 you, wide',                      cam0=dict(z=1.06, cx=335, cy=245), cam1=dict(z=1.1, cx=338, cy=244), gold=(0.85, 0.85))),
    (on(25.252), 'foot',   dict(name='D6 spring',                         key='spring', c0=6.0, z=(1.4, 1.5), p0=(0.0, 0.0), p1=(0.1, 0.0))),
    (on(25.414), 'tenant', dict(name='T4 the push: sparks inside you',     key='spring', c0=16.4, cam0=dict(z=1.2, cx=340, cy=240), cam1=dict(z=2.4, cx=400, cy=265), fz=(1.1, 1.2), gold=(0.6, 0.2), crack=(0.0, 0.9))),
    (SL[2],      'card',   dict(name='SLAM 3: REST IN PEACE stamped',     rows=2, rip=True, cam0=dict(z=1.12, cx=760, cy=1080, rot=0.05, ox=0, oy=0), cam1=dict(z=1.22, cx=760, cy=1070, rot=0.045, ox=0, oy=0), slam=2)),
    (on(27.620), 'tenant', dict(name='HOLD: voice-free; you rest, they work', key='liners', c0=0.9, cam0=dict(z=1.06, cx=335, cy=245), cam1=dict(z=1.6, cx=370, cy=300), fz=(1.3, 1.7), fp=(-0.6, 1.0), hold=True)),
    (SL[3],      'foot',   dict(name='SLAM 4: sand slapped; the outline tears; hard cut', key='slap', c0=8.92 + (SL[3] - 33.083), z=(1.05, 1.16), p0=(0, 0), p1=(0, 0.1), slam=3, shatter=True)),
]
SEGS = []
for i, (t0, kind, spec) in enumerate(EDL):
    t1 = EDL[i + 1][0] if i + 1 < len(EDL) else NFR / FPS
    f0 = fr(t0); f1 = fr(t1) if i + 1 < len(EDL) else NFR
    SEGS.append(dict(i=i, t0=t0, t1=t1, f0=f0, f1=f1, kind=kind, **spec))

_ranges = {}
for s in SEGS:
    if 'key' in s:
        _ranges[s['key'] + '@' + str(s['i'])] = (s['key'], round(s['c0'] - 0.1, 3), round(s['c0'] + (s['t1'] - s['t0']) + 0.25, 3))

def seg_at(f):
    for s in SEGS:
        if s['f0'] <= f < s['f1']:
            return s
    return SEGS[-1]

def lerpcam(c0, c1, x):
    return {k: lerp(c0.get(k, 0.0), c1.get(k, 0.0), x) for k in set(c0) | set(c1)}

def handheld(t, amp):
    return (amp * (math.sin(t * 1.7) * 0.6 + math.sin(t * 3.1 + 1) * 0.4), amp * (math.sin(t * 1.3 + 2) * 0.6 + math.sin(t * 2.3) * 0.4))

def shake(t):
    """Damped shake after each slam peak; the last rings to the hard cut (the pilot's recoil spring)."""
    s = [x for x in SL if x <= t]
    if not s:
        return 0.0, 0.0, 0.0
    i = len(s) - 1; dt = t - s[-1]
    tau = 0.55 if i == 3 else 0.22
    k = math.exp(-dt / tau)
    return 26 * k * math.sin(dt * 71), 18 * k * math.cos(dt * 53), k

def flash(t):
    s = [x for x in SL if x <= t]
    if not s:
        return 0.0
    dt = t - s[-1]
    return math.exp(-dt / 0.045)

# =========================================================================== one frame
def foot_seg(s, t, extra=(0, 0)):
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    e = sm(x) * 0.5 + x * 0.5
    z = lerp(s['z'][0], s['z'][1], e)
    px = lerp(s['p0'][0], s['p1'][0], e); py = lerp(s['p0'][1], s['p1'][1], e)
    hx, hy = handheld(t, 3.0)
    cam = dict(seg=s['i'], z=z, px=px, py=py, rot=0.004 * math.sin(t * 0.9), ox=hx + extra[0], oy=hy + extra[1])
    c = s['c0'] + (t - s['t0'])
    return footage(s['key'], c, cam) ** seg_gamma(s)

_gam = {}
def seg_gamma(s):
    """Per-shot exposure (constant over the shot, so no pumping): lift dark night shots toward a mean
    of 0.26 with a gamma in [0.62, 1], keeping the sparks' highlights where they are."""
    k = s['key'] + '@' + str(s['i'])
    if k not in _gam:
        c0, arr = decode(*_ranges[k])
        m = float(np.asarray(arr[::4], np.float32).mean() / 255)
        _gam[k] = float(np.clip(math.log(0.26) / math.log(max(m, 1e-3)), 0.62, 1.0))
    return _gam[k]

# slam 1 rips in ~0.4 s; slam 4 (rev 3) is slower so the rip is still running at the hard cut (master end)
TEAR = {0: dict(power=1.0, span=0.6), 3: dict(power=0.25, span=1.8)}   # slam 4: ~10 % of the night still there on the last frame

_frozen = {}
def frozen_night(si):
    """The previous shot's last frame (the tenant/ECU night) frozen at the slam: what tears."""
    if si in _frozen:
        return _frozen[si]
    s = SEGS[si]; p = SEGS[si - 1]
    t = s['t0'] - 1e-3
    rgb, sdo, center = render_tenant(p, t, want_keep=True)
    _frozen[si] = (rgb, sdo, center)
    return _frozen[si]

def render_tenant(s, t, want_keep=False, extra=(0, 0)):
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    e = sm(x) if s.get('hold') else (0.35 * x + 0.65 * sm(x))
    if s.get('hold'):
        e = x ** 1.6 * 0.7 + sm(x) * 0.3          # the long push accelerates toward the last slam
    cam = lerpcam(s['cam0'], s['cam1'], e)
    hx, hy = handheld(t, 2.0)
    cam['ox'] = hx + extra[0]; cam['oy'] = hy + extra[1]
    fz = lerp(s['fz'][0], s['fz'][1], x)
    c = s['c0'] + (t - s['t0'])
    fp = s.get('fp', (0, 0))
    g = footage(s['key'], c, dict(seg=s['i'], z=fz, px=fp[0], py=fp[1], rot=0, ox=0, oy=0))
    ten = grade_sodium(g, 1.3 if s.get('hold') else 1.05)
    gold = lerp(*s.get('gold', (0, 0)), x)
    tear = 0.0
    if 'crack' in s:                              # the outline frays toward the slam (ragged, fibrous, glowing)
        tear = lerp(*s['crack'], x) ** 1.5
    if s.get('hold'):
        tear = 0.5 * sm((t - 31.2) / (SL[3] - 31.2))   # last 1.8 s before slam 4: the seams start to give (rev 3: less, so slam 4 has night left to tear)
    img, hole, sdo = night(t, cam, gold=gold, tenant=ten, tear_amt=tear, want_sdf=True)
    (hx2, hy2), _ = to_screen(cam, *HAND_C)
    if want_keep:
        return img, sdo, (hx2, hy2)
    return img

def render_night(s, t):
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    cam = lerpcam(s['cam0'], s['cam1'], 0.4 * x + 0.6 * sm(x))
    hx, hy = handheld(t, 1.2)
    cam['ox'] = hx; cam['oy'] = hy
    g0, g1 = s['gold']
    gold = lerp(g0, g1, x)
    if s.get('snap'):                               # the spot strikes on the onset, overshoots, settles
        dt = t - s['t0']
        gold = gold * (1 + 0.8 * math.exp(-dt / 0.12))
    img, _ = night(t, cam, gold=gold)
    if s.get('dof'):                                # shallow focus: sharp on the fingertips, soft elsewhere
        (fx, fy), _ = to_screen(cam, *s['focus'])
        bl = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)), np.float32) / 255
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        k = np.clip(np.hypot(xx - fx, yy - fy) / 520 - 0.15, 0, 1)[..., None]
        img = np.clip(img, 0, 1) * (1 - k) + bl * k
    if s['i'] == 0:
        img = img * sm(t / 0.35)                    # up from black on the first line (short: no slow start)
    return img

def render_card(s, t):
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    cam = lerpcam(s['cam0'], s['cam1'], 0.3 * x + 0.7 * sm(x))
    hx, hy = handheld(t, 1.5)
    sx, sy, k = shake(t) if s.get('slam') is not None else (0, 0, 0)
    cam['ox'] = hx + sx; cam['oy'] = hy + sy
    rip = s['rip']; rows = s['rows']
    if rip:   # the stamp: lands on the slam frame with a 2-frame overshoot
        dt = t - s['t0']
        cam['z'] *= 1 + 0.10 * math.exp(-dt / 0.06)
    if 'stamp_at' in s and t >= s['stamp_at'] - 1e-6:   # the clock-out lands on a measured onset: jolt + ink
        dt = t - s['stamp_at']
        rows = rows + 1
        cam['z'] *= 1 + 0.07 * math.exp(-dt / 0.05)
        cam['oy'] += 14 * math.exp(-dt / 0.07) * math.cos(dt * 60)
        return card_view(t, cam, rows, rip, t) * (1 + 0.35 * math.exp(-dt / 0.05))
    return card_view(t, cam, rows, rip, t)

def render(f):
    t = f / FPS
    s = seg_at(f)
    if s['kind'] == 'night':
        img = render_night(s, t)
    elif s['kind'] == 'tenant':
        img = render_tenant(s, t)
    elif s['kind'] == 'card':
        img = render_card(s, t)
    else:
        sx, sy, k = shake(t) if s.get('slam') is not None else (0, 0, 0)
        g = foot_seg(s, t, (sx, sy))
        gain = 1.0
        if s.get('lamp'):                         # the sodium lamp strikes: flicker for 0.5 s, then holds
            dt = t - s['t0']
            gain = 0.25 + 0.75 * sm(dt / 0.5)
            if dt < 0.5:
                gain *= 0.55 + 0.45 * (math.sin(t * 61) > 0)
        img = grade_sodium(g, gain * s.get('gain', 1.0) * (1 + 0.5 * k))
        if s.get('shatter'):
            dt = t - s['t0']
            rgb, sdo, center = frozen_night(s['i'])
            if dt < 1.6:
                img = tear(img, rgb, sdo, center, dt, **TEAR[s['slam']])
    if s.get('slam') is not None or s['kind'] == 'card' and s.get('slam') is not None:
        fl = flash(t)
        img = img + fl * np.array([1.0, 0.92, 0.8], np.float32) * 0.9
    return finish(img, f)

# =========================================================================== the 35mm surface (whole frame)
_fin = {}
def finish(img, f):
    if 'vig' not in _fin:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
        _fin['vig'] = np.clip(1 - 0.38 * r ** 2.2, 0, 1)[..., None]
        rng = np.random.default_rng(7)
        _fin['grain'] = [np.asarray(Image.fromarray(((rng.standard_normal((H, W)) * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8))
                         .filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255 - 0.5 for _ in range(6)]
    a = np.clip(img, 0, 4) * _fin['vig']
    hi = np.clip(a.max(2) - 0.62, 0, None)
    halo = np.asarray(Image.fromarray((np.clip(hi, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    a = a + halo[..., None] * np.array([0.9, 0.32, 0.12], np.float32)
    a = a / (1 + 0.35 * np.clip(a - 0.75, 0, None))          # soft shoulder instead of hard clipping
    g = _fin['grain'][f % 6] * (0.10 - 0.05 * np.clip(a.mean(2), 0, 1))
    a = a + g[..., None]
    out = (np.clip(a, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8)
    wx = 0.6 * math.sin(f * 0.37) + 0.3 * math.sin(f * 1.13); wy = 0.5 * math.sin(f * 0.29 + 1)
    return np.asarray(Image.fromarray(out).transform((W, H), Image.AFFINE, (1, 0, -wx, 0, 1, -wy), resample=Image.BILINEAR))

# =========================================================================== run
def _work(args):
    a, b, path = args
    with open(path, 'wb') as fh:
        for f in range(a, b):
            fh.write(render(f).tobytes())
    return path

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--procs', type=int, default=4)
    ap.add_argument('--frames', default='')
    ap.add_argument('--out', default=os.path.join(OUT, 'reel.mp4'))
    a = ap.parse_args()
    for s in SEGS:                                   # warm the decode cache serially
        if 'key' in s:
            decode(*_ranges[s['key'] + '@' + str(s['i'])])
    card_texture(0, False); card_texture(1, False); card_texture(2, True)
    if a.frames:
        for f in [int(x) for x in a.frames.split(',')]:
            Image.fromarray(render(f)).save(os.path.join(OUT, f'probe-{f:04d}.jpg'), quality=90)
        return
    from multiprocessing import Pool
    n = a.procs; step = (NFR + n * 4 - 1) // (n * 4)
    chunks = [(i, min(NFR, i + step), os.path.join(CACHE, f'chunk_{i:04d}.raw')) for i in range(0, NFR, step)]
    with Pool(n) as pool:
        paths = pool.map(_work, chunks)
    def frames():
        for p in paths:
            raw = np.fromfile(p, np.uint8).reshape(-1, H, W, 3)
            for fr_ in raw:
                yield fr_
            os.remove(p)
    harness.write_reel(frames(), a.out, '03', 0.0, NFR / FPS)
    json.dump([dict(name=s['name'], t_in=round(s['t0'], 3), frame=s['f0'], kind=s['kind'], key=s.get('key'),
                    clip_in=round(s['c0'], 3) if 'c0' in s else None) for s in SEGS],
              open(os.path.join(OUT, 'edl.json'), 'w'), indent=1)
    print('wrote', a.out, NFR, 'frames')

if __name__ == '__main__':
    main()
