"""03 · The Oracle's Annual Report: FINAL FILM (the whole song, 34.412 s, 1280x720, 24 fps).

    python3 -I final.py                   # render out/final.mp4 (4 processes, piped straight to ffmpeg)
    python3 -I final.py --frames 0,279    # probe stills -> out/probe-<n>.jpg
    python3 -I final.py --strip           # 1 fps strip(s) of out/final.mp4 -> final-strip*.jpg

Built on the reel (../reel/reel.py: the photographed sleeper's hand, the Tenant Hand, the tear, the
time card), which this file copies and extends; the reel's own caches are only READ. Extended with the
album motifs: money shots (night-gilt), workers (sodium), the FROG (archival pot + drawn frog, heating),
the SINK and the water, brands of the empire, and the Oracle's PRESENCE (the shared drawn cast from
../../cast/cast.py, imported: underlit, opaque glinting lenses, from below, from behind, as a shadow,
his hand turning the burner up). Every cut is on a measured onset of the unaltered master.
Palette (FINAL-BRIEF table, film 03): night blue vs sodium amber.
"""
import os, sys, math, json, subprocess, argparse, functools, glob
sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))          # .../03-annual-report/final
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
REEL = os.path.join(FILM, 'reel')                          # the earlier reel: read-only (its caches are reused, never written)
RO_CACHE = os.path.join(REEL, 'out', 'cache')
OUT = os.path.join(HERE, 'out'); CACHE = os.path.join(OUT, 'cache')
os.makedirs(CACHE, exist_ok=True)
sys.path.insert(0, os.path.join(ROOT, 'cast'))
import cast as C                 # the shared drawn cast (imported, never copied)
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
    for d in (os.path.join(FILM, 'out', 'clips'), os.path.join(REEL, 'out', 'clips')):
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
    if True:   # final: decoded in memory (the disk is full; no .npy cache)
        cr = SRC[key][1]
        if isinstance(cr, tuple):
            vf = f'fps={FPS},crop={cr[2]}:{cr[3]}:{cr[0]}:{cr[1]},scale={SW}:{SH}:flags=bicubic,format=gray'
        else:
            vf = f'fps={FPS},crop={SW}:{SH}:240:{int(cr * 1080)},format=gray'
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{c0:.3f}', '-i', src_path(key), '-t', f'{c1 - c0:.3f}',
                              '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.uint8); a = a[: len(a) // (SW * SH) * SW * SH].reshape(-1, SH, SW)
    _dec[k] = (c0, a)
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
    p = os.path.join(REEL, 'out', 'clips', PLATE_ID + '.mp4')
    if not os.path.exists(p):
        subprocess.run(['curl', '-sf', '-o', p, PLATE_URL], check=True)
    return p

def build_plate():
    """The hand's film frames (2x upscaled), its GrabCut matte (per frame, temporally smoothed) and the
    signed distance (plate px, > 0 outside the hand). Cached."""
    p = os.path.join(RO_CACHE, 'plate_v3.npz')
    if not os.path.exists(p):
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
    p = os.path.join(RO_CACHE, f'card_{n_rows}_{int(rip)}.npy')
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
    # (Repair 2) a continuous torn-paper lip -- no thresholded noise, so no speckled 'holes'
    effs = np.asarray(Image.fromarray(np.clip(eff + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) - 128
    eff = np.where(np.abs(eff) < 40, effs, eff)
    lip = np.clip(1 - np.abs(eff - 2.5) / 4.0, 0, 1) * (0.7 + 0.3 * n['fib'])
    burn = np.exp(-(np.clip(-eff, 0, None) / 14.0)) * (1 - keep)          # glowing just inside the rip
    out = base_rgb * (1 - keep[..., None]) + fz * (1 - 0.75 * char[..., None]) * keep[..., None]
    out = out + burn[..., None] * SODIUM * 1.3 * math.exp(-k / (1.5 * span))
    out = out + lip[..., None] * np.array([1.25, 1.05, 0.80], np.float32) * (0.6 + 0.4 * math.exp(-k / span))
    return out


# =========================================================================== helpers (from the reel)
def lerp(a, b, x):
    return a + (b - a) * x

def sm(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def handheld(t, amp):
    return (amp * (math.sin(t * 1.7) * 0.6 + math.sin(t * 3.1 + 1) * 0.4), amp * (math.sin(t * 1.3 + 2) * 0.6 + math.sin(t * 2.3) * 0.4))

def shake(t):
    """Damped shake after each slam attack; the last rings to the hard cut."""
    s = [x for x in SL if x <= t]
    if not s:
        return 0.0, 0.0, 0.0
    i = len(s) - 1; dt = t - s[-1]
    tau = 0.55 if i == 3 else 0.22
    k = math.exp(-dt / tau)
    return 26 * k * math.sin(dt * 71), 18 * k * math.cos(dt * 53), k

def flash(t):
    s = [x for x in SL if x <= t]
    return math.exp(-(t - s[-1]) / 0.045) if s else 0.0

def lerpcam(c0, c1, x):
    return {k: lerp(c0.get(k, 0.0), c1.get(k, 0.0), x) for k in set(c0) | set(c1)}

# strong percussive onsets in the second half: each one kicks the camera (the second half hits harder)
KICKS = [t for t, s in M['perc_onsets'] if t > SL[1] - 0.01 and s >= 0.40] + list(SL[1:])
def kick(t):
    k = [x for x in KICKS if x <= t]
    return math.exp(-(t - k[-1]) / 0.09) if k else 0.0

# =========================================================================== the shared library (archival)
LIBJ = json.load(open(os.path.join(ROOT, 'library', 'library.json')))['clips']
LIB = {c['id'][:8]: c for c in LIBJ}
_LIBF = {os.path.basename(p)[:8]: p for p in glob.glob(os.path.join(ROOT, 'library', 'out', '**', '*.mp4'), recursive=True)}
LW, LH = 960, 720                                   # library frames are decoded 4:3 at 960x720 (z 1 = fit width)

_ldec = {}
def lib_decode(id8, c0, dur, crop=None, speed=1.0):
    """RGB float frames (24 fps) of a library clip from its usable 'in' + c0 seconds. In memory only."""
    k = (id8, round(c0, 3), round(dur, 3), crop, speed)
    if k in _ldec:
        return _ldec[k]
    c = LIB[id8]
    off = c['in'] - c['clip_in'] + c0
    vf = [f'setpts=PTS/{speed}' if speed != 1.0 else None, f'fps={FPS}', crop,
          f'scale={LW}:{LH}:force_original_aspect_ratio=increase:flags=lanczos', f'crop={LW}:{LH}']
    vf = ','.join(v for v in vf if v)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{off:.3f}', '-i', _LIBF[id8], '-t', f'{(dur + 0.3) * speed:.3f}',
                          '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8)
    a = a[: len(a) // (LW * LH * 3) * LW * LH * 3].reshape(-1, LH, LW, 3)
    assert len(a), (id8, off)
    if len(_ldec) > 6:
        _ldec.pop(next(iter(_ldec)))
    _ldec[k] = a
    return a

def lum(rgb):
    return rgb[..., 0] * 0.30 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11

DEEP = np.array([0.020, 0.032, 0.070], np.float32)
def grade_moon(l, gain=1.0):
    """Night blue: the sleeper's side."""
    l = np.clip((l - 0.03) / 0.92, 0, 1)
    return (DEEP + (l ** 1.2)[..., None] * MOON * 0.95) * gain

GOLD = np.array([1.38, 0.98, 0.44], np.float32)
def grade_gilt(l, gain=1.0):
    """Money at night (Repair): COLD night blue all through, gold only in the specular highlights, so
    money = blue/gold and cuts hard against the workers' sodium amber. A smooth (not posterizing) ramp."""
    l = np.clip((l - 0.03) / 0.92, 0, 1)
    k = np.clip((l - 0.50) / 0.42, 0, 1); k = k * k * (3 - 2 * k)
    moon = DEEP + (l ** 1.1)[..., None] * MOON * 1.0
    gold = (l ** 0.9)[..., None] * GOLD * 1.05
    hot = np.clip(l - 0.86, 0, None)[..., None] * np.array([1.2, 1.1, 0.8], np.float32)
    return (moon * (1 - 0.85 * k[..., None]) + gold * 0.85 * k[..., None] + hot) * gain

def grade(rgb, mode, gain=1.0, sat=0.0):
    l = lum(rgb)
    if mode == 'sodium':
        out = grade_sodium(l, gain)
    elif mode == 'gilt':
        out = grade_gilt(l, gain)
    else:
        out = grade_moon(l, gain)
    if sat:   # let a brand's own colour (the red of a cola sign) bleed through the grade
        out = out * (1 - sat) + rgb * (0.6 + 0.6 * l[..., None]) * gain * sat
    return out

_lgam = {}
def lib_gamma(s, arr):
    k = s['i']
    if k not in _lgam:
        m = float(lum(arr[::3].astype(np.float32) / 255).mean())
        _lgam[k] = float(np.clip(math.log(s.get('target', 0.30)) / math.log(max(m, 1e-3)), 0.55, 1.3))
    return _lgam[k]

def render_lib(s, t, extra=(0, 0)):
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    e = 0.5 * sm(x) + 0.5 * x
    arr = lib_decode(s['id'], s['c0'], s['t1'] - s['t0'], s.get('crop'), s.get('speed', 1.0))
    i = int(np.clip(round((t - s['t0']) * FPS), 0, len(arr) - 1))
    hx, hy = handheld(t, 3.0)
    z = lerp(s['z'][0], s['z'][1], e)
    px = lerp(s['p0'][0], s['p1'][0], e); py = lerp(s['p0'][1], s['p1'][1], e)
    rot = s.get('rot', 0.0) + 0.004 * math.sin(t * 0.9)
    A = affine(z, px, py, rot, LW, LH, hx + extra[0], hy + extra[1])
    im = Image.fromarray(arr[i]).transform((W, H), Image.AFFINE, A, resample=Image.BICUBIC)
    if s.get('soft'):        # Repair 2: macroblocked sources are softened, never sharpened
        im = im.filter(ImageFilter.GaussianBlur(s['soft']))
    elif s.get('sharp', 0.6):   # Repair: soft 320x240 upscales get local contrast back (gentle: no macroblock ringing)
        im = im.filter(ImageFilter.GaussianBlur(0.8)).filter(ImageFilter.UnsharpMask(radius=3.0, percent=int(110 * s.get('sharp', 0.6)), threshold=3))
    rgb = (np.asarray(im, np.float32) / 255) ** lib_gamma(s, arr)
    if s.get('con'):          # S-curve contrast around mid grey
        c = s['con']; rgb = np.clip(0.5 + (rgb - 0.5) * (1 + c), 0, 1)
    return grade(rgb, s['grade'], s.get('gain', 1.0), s.get('sat', 0.0))

# =========================================================================== the Oracle and the frog (shared drawn cast)
# The cast is drawn in cut paper by cast.py and then LIT for this film: night blue from above, a hard
# sodium UNDERLIGHT from below, lenses opaque with mirrored numbers that flare white on the beat.
DARKBG = np.array([0.012, 0.018, 0.04], np.float32)

def _canvas(bg=None):
    return C.Canvas(W, H, bg=np.ones((H, W, 3), np.float32) * (DARKBG if bg is None else bg))

def keystone(img, k=0.10, fill=DARKBG):
    """Seen from below: the top of the picture recedes (head far, grin and hands near)."""
    src = [(0, 0), (W, 0), (W, H), (0, H)]
    dst = [(W * k, -H * 0.04), (W * (1 - k), -H * 0.04), (W * 1.04, H * 1.02), (-W * 0.04, H * 1.02)]
    co = _persp(dst, src)
    u8 = (np.clip(img, 0, 1.5) / 1.5 * 255).astype(np.uint8)
    f = tuple(int(c / 1.5 * 255) for c in fill)
    return np.asarray(Image.fromarray(u8).transform((W, H), Image.PERSPECTIVE, co, resample=Image.BICUBIC, fillcolor=f), np.float32) / 255 * 1.5

def underlit(rgb, cover, y_light=1.15, strength=1.0, keep=0.25, top_k=0.62, y0=0.25):
    """Night blue from above, sodium from below, on the character's own shading."""
    l = lum(rgb)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    u = np.clip(np.clip((yy - y0) / (y_light - y0), 0, 1) ** 1.6 * strength, 0, 1)
    top = DEEP + (l ** 1.3)[..., None] * MOON * top_k
    bot = (l ** 0.95)[..., None] * SODIUM * 1.55
    out = top * (1 - u[..., None]) + bot * u[..., None]
    out = out * (1 - keep) + rgb * keep * (0.35 + 0.65 * u[..., None])
    return out * cover[..., None] + rgb * (1 - cover[..., None])

def lens_mask(parts, view, t):
    names = [p for p in parts if p.name.startswith(('lens-', 'lens1', 'glare', 'tick'))]
    cv = C.Canvas(W, H, bg=np.zeros((H, W, 3), np.float32))
    C.render(cv, names, 'cutout', view, t=t)
    return np.clip(cv.alpha, 0, 1)

def beat_flare(t, s):
    """Lens flare: on each measured onset listed for the shot (and a slow breathing glint)."""
    f = 0.0
    for o in s.get('flares', []):
        if t >= o:
            f = max(f, math.exp(-(t - o) / 0.16))
    return f

def render_oracle(s, t):
    """The Oracle front, close and low: grin lit from below, the eyes gone behind glare and numbers."""
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    box = tuple(lerp(a, b, 0.4 * x + 0.6 * sm(x)) for a, b in zip(s['box0'], s['box1']))
    hx, hy = handheld(t, 2.0)
    sx, sy, _ = shake(t) if s.get('slam') is not None else (0, 0, 0)
    view = C.fit(box, W, H, 0.0)
    view = (view[0], view[1] + hx + sx, view[2] + hy + sy)
    over = dict(s.get('over', {}))
    parts = C.oracle(t, 'oracle', glare=1.0, blink=0.0, **over)
    if s.get('roll'):
        parts = C.place(parts, rot=s['roll'] * (0.6 + 0.4 * x), pivot=(500, 600))
    cv = _canvas()
    C.render(cv, parts, 'cutout', view, t=t)
    rgb = cv.rgb; cover = np.clip(cv.alpha, 0, 1)
    img = underlit(rgb, cover, y_light=s.get('yl', 1.0), strength=1.25, keep=0.06, top_k=0.26, y0=s.get('y0', 0.38))
    img = img * cover[..., None] + (1 - cover[..., None]) * bg_night(t)
    lm = lens_mask(parts, view, t)
    fl = beat_flare(t, s)
    glint = 0.25 + 0.15 * math.sin(t * 5.3) ** 2 + 1.4 * fl
    ll = lum(rgb)
    # the lenses: a cold reflected ticker (dark numbers on a gilt glare); on the beat they flare white
    lens = (0.12 + 0.75 * ll ** 2)[..., None] * np.array([1.15, 0.95, 0.55], np.float32) * (0.75 + 0.5 * fl) + np.array([1.0, 0.95, 0.85], np.float32) * fl * 0.8
    img = img * (1 - lm[..., None]) + lens * lm[..., None]
    bl = np.asarray(Image.fromarray((np.clip(lm * glint, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10 + 26 * fl)), np.float32) / 255
    img = img + bl[..., None] * np.array([1.0, 0.85, 0.55], np.float32) * (0.15 + 1.0 * fl)
    if s.get('low', True):
        img = keystone(img, s.get('k', 0.10))
    return img

_bgn2 = {}
def bg_night(t):
    if 'g' not in _bgn2:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.hypot((xx - W * 0.5) / W, (yy - H * 1.1) / H)
        _bgn2['g'] = (DARKBG + np.clip(0.9 - r, 0, 1)[..., None] ** 2 * SODIUM * 0.22).astype(np.float32)
    return _bgn2['g']

def render_desk(s, t):
    """From behind: he watches the sodium city from his window, the can raised. Night room."""
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    box = tuple(lerp(a, b, sm(x)) for a, b in zip(s['box0'], s['box1']))
    hx, hy = handheld(t, 1.5)
    view = C.fit(box, W, H, 0.0); view = (view[0], view[1] + hx, view[2] + hy)
    cv = C.Canvas(W, H, bg=C.bg_glow(W, H, inner='#f3b25a', outer='#2a1a24'))
    C.render(cv, C.oracle_desk(t + s.get('tt', 0), s.get('pose', 'coke'), turn=s.get('turn', 0.0), sip=s.get('sip')), 'silhouette', view, t=t)
    rgb = cv.rgb
    l = lum(rgb)
    # the room is night blue; only the window keeps the sodium of the city he watches
    warm = np.clip((l - 0.25) / 0.5, 0, 1)[..., None]
    return grade_moon(l, 1.1) * (1 - warm) + rgb * np.array([1.05, 0.78, 0.48], np.float32) * 1.1 * warm

def render_frog(s, t):
    """The frog in the pot: it never notices. Lit by its own burner, night all round."""
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    heat = lerp(s['heat'][0], s['heat'][1], x)
    box = tuple(lerp(a, b, sm(x)) for a, b in zip(s['box0'], s['box1']))
    hx, hy = handheld(t, 2.0)
    sx, sy, _ = (0, 0, 0)
    k = kick(t)
    view = C.fit(box, W, H, 0.0); view = (view[0] * (1 + 0.03 * k), view[1] + hx, view[2] + hy)
    parts = C.frog(t, heat=heat, pot=s.get('pot', 'enamel'))
    cv = _canvas()
    C.render(cv, parts, 'cutout', view, t=t)
    rgb = cv.rgb; cover = np.clip(cv.alpha, 0, 1)
    img = underlit(rgb, cover, y_light=0.95, strength=0.8 + 0.4 * heat, keep=0.45 + 0.3 * heat)
    return img * cover[..., None] + (1 - cover[..., None]) * bg_night(t) * (1 + heat)

def render_sink(s, t):
    """Top-down: the sink. Coins, a frog and a little house circle the drain and go down."""
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    box = tuple(lerp(a, b, sm(x)) for a, b in zip(s['box0'], s['box1']))
    hx, hy = handheld(t, 2.0)
    view = C.fit(box, W, H, 0.0); view = (view[0] * (1 + 0.03 * kick(t)), view[1] + hx, view[2] + hy)
    parts = C.sink(t * s.get('spd', 2.5) + s.get('tt', 0), swirl=1.0, level=lerp(*s['level'], x), things=('coin', 'frog', 'coin', 'house'), speed=2.0)
    if s.get('roll'):
        parts = C.place(parts, rot=s['roll'] * t, pivot=(500, 430))
    cv = _canvas()
    C.render(cv, parts, 'cutout', view, t=t)
    rgb = cv.rgb; l = lum(rgb)
    wet = np.clip((rgb[..., 2] - rgb[..., 0]) * 3, 0, 1)[..., None]       # the water keeps a cyan glint
    out = grade_moon(l, 1.25) * (1 - 0.5 * wet) + rgb * np.array([0.45, 0.75, 1.0], np.float32) * 0.9 * wet * 0.5
    gold = np.clip((rgb[..., 0] - rgb[..., 2]) * 2.5, 0, 1)[..., None]   # the coins and the house glint gold
    return out * (1 - gold) + grade_gilt(l, 1.4) * gold

# =========================================================================== Repair: the Oracle made sinister
# The critic: the reveal read as a plush grandpa (frontal, centred, soft U smile). Now: the cast's MAN
# (3/4 yaw, head roll, one brow raised, lop-sided grin, low camera), a strong keystone from below, a
# hanging sodium lamp and ceiling beams behind him, and a HARD underlight with a black fall-off above
# the brow: only the lenses (opaque ticker, flaring white on onsets) and the grin read.
_ceil = {}
def ceiling_bg(lamp):
    if lamp not in _ceil:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        vx, vy = W * 0.5, -H * 1.6                                   # beams converge far above: we look up
        ang = np.arctan2(xx - vx, yy - vy)
        beams = np.clip((np.cos(ang * 44) - 0.55) / 0.45, 0, 1)
        base = DARKBG * 0.8 + (beams * np.clip(1.15 - yy / H, 0, 1) * 0.05)[..., None] * MOON
        lx, ly = lamp
        r = np.hypot(xx - lx, yy - ly)
        halo = np.exp(-(r / 26.0) ** 2) * 2.2 + np.exp(-r / 150.0) * 0.55 + np.exp(-r / 520.0) * 0.10
        cord = np.exp(-((xx - lx) / 1.6) ** 2) * (yy < ly - 20) * 0.35
        img = base + (halo + cord)[..., None] * SODIUM
        _ceil[lamp] = (img.astype(np.float32), r)
    return _ceil[lamp]

def render_reveal(s, t):
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    e = 0.4 * x + 0.6 * sm(x)
    box = tuple(lerp(a, b, e) for a, b in zip(s['box0'], s['box1']))
    hx, hy = handheld(t, 2.0)
    sx, sy, _ = shake(t) if s.get('slam') is not None else (0, 0, 0)
    view = C.fit(box, W, H, 0.0)
    view = (view[0], view[1] + hx + sx, view[2] + hy + sy)
    fl = beat_flare(t, s)
    ov = dict(low=1.0, yaw=s.get('yaw', -0.36), roll=s.get('roll', -0.12), brow_up=46, lop=1.0, grin=1.25,
              menace=1.0, lens='ticker', lean=lerp(*s.get('lean', (0.0, 0.5)), e))
    parts = C.oracle(t, 'oracle', blink=0.0, glare=1.0, **ov)
    cv = C.Canvas(W, H, bg=np.zeros((H, W, 3), np.float32))
    C.render(cv, parts, 'cutout', view, t=t)
    rgb = np.clip(cv.rgb, 0, 1.2); cover = np.clip(cv.alpha, 0, 1)
    sc, ox, oy = view
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cxs = 500 * sc + ox
    yr = yy - (xx - cxs) * math.tan(ov['roll'])
    # brow / chin lines in screen px (after the cast's low-angle squeeze: y' = 430 + (y - 430) * k)
    brow = (430 + (300 - 430) * 0.6) * sc + oy
    chin = (430 + (760 - 430) * 1.2) * sc + oy
    # (Repair 2) the light is anchored on the lenses themselves: everything above the lens tops is black,
    # the light climbs from the jaw; only the lenses, the nose tip and the grin read
    lm0 = lens_mask(parts, view, t)
    rows = np.nonzero(lm0.max(1) > 0.5)[0]
    if len(rows):
        ltop, lbot = float(rows.min()), float(rows.max())
        brow = ltop; chin = max(chin, lbot + 2.4 * (lbot - ltop))
    u = np.clip((yr - brow) / max(1.0, chin - brow), 0, 1)
    L = 0.004 + 0.996 * (u * u * (3 - 2 * u)) ** 1.25
    L = np.where(yr > chin, 1 - 0.45 * np.clip((yr - chin) / (H * 0.5), 0, 1), L)
    l = lum(rgb)
    # the cast's own paper colours, re-lit: sodium from below (L), a cold blue-black above; contrast kept
    Lg = L[..., None] ** 1.4
    face = (rgb ** 1.15) * np.array([1.18, 0.86, 0.58], np.float32) * (0.02 + 1.15 * Lg) + DEEP * (1 - Lg) * 0.5
    # volume: the paper head turns away from the light at its edges (a thickness map from the cut-out)
    thick = np.asarray(Image.fromarray((cover * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(38 * sc)), np.float32) / 255
    face = face * (0.30 + 0.70 * np.clip(thick * 1.7 - 0.45, 0, 1) ** 0.8)[..., None]
    lamp = s.get('lamp', (W * 0.80, H * 0.10))
    bg, rl = ceiling_bg(lamp)
    # the lamp behind him rims the wisps and the skull's edge
    blur_c = np.asarray(Image.fromarray((cover * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    rim = np.clip(cover - blur_c, 0, 1) * 2.0 * np.exp(-rl / 420.0)
    img = face * cover[..., None] + bg * (1 - cover[..., None]) + rim[..., None] * SODIUM * 1.4
    # the brows (one raised high) catch the underlight on their undersides: a hard amber lip on black
    bp = [p for p in parts if p.name.startswith(('brow', 'browhair'))]
    bc = C.Canvas(W, H, bg=np.zeros((H, W, 3), np.float32))
    C.render(bc, bp, 'cutout', view, t=t)
    ba = np.clip(bc.alpha, 0, 1)
    under = np.clip(ba - np.roll(ba, int(5 + 6 * sc), axis=0), 0, 1)
    img = img * (1 - ba[..., None]) + ba[..., None] * (lum(bc.rgb) ** 1.2)[..., None] * SODIUM * 0.55 + under[..., None] * SODIUM * 1.25
    lm = lens_mask(parts, view, t)
    glint = 0.25 + 0.15 * math.sin(t * 5.3) ** 2 + 1.4 * fl
    lens = (0.10 + 0.85 * l ** 2)[..., None] * np.array([1.15, 0.95, 0.55], np.float32) * (0.75 + 0.5 * fl) \
        + np.array([1.0, 0.97, 0.9], np.float32) * (fl * 0.9 + s.get('white', 0.0))
    img = img * (1 - lm[..., None]) + lens * lm[..., None]
    bl = np.asarray(Image.fromarray((np.clip(lm * glint, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10 + 30 * fl)), np.float32) / 255
    img = img + bl[..., None] * np.array([1.0, 0.88, 0.6], np.float32) * (0.2 + 1.1 * fl + s.get('white', 0.0))
    img = keystone(img, s.get('k', 0.2), fill=tuple(DARKBG * 0.8))
    if s.get('shatter'):
        dt = t - s['t0']
        frgb, sdo, center = frozen_night(s['i'])
        if dt < 1.6:
            img = tear(img, frgb, sdo, center, dt, **TEAR[s['slam']])
    return img

def render_burner(s, t):
    """(Repair) His hand -- long bony fingers, white cuff, dark sleeve, the cast's oracle_burner -- stays on
    the knob and turns it up notch by notch on measured onsets; the camera tilts from the knob up to the
    pot as the gas leaps. The smile never needs to be seen."""
    turn = s['turn0']; prev = turn
    for ta, v in s['notches']:
        if t >= ta:
            turn = lerp(prev, v, sm((t - ta) / 0.07))
        prev = v if t >= ta else prev
    heat = lerp(s['heat'][0], s['heat'][1], (turn - s['turn0']) / max(1e-6, s['notches'][-1][1] - s['turn0']))
    parts = C.oracle_burner(t, turn=turn, heat=heat)
    ta = s['tilt_at']
    y = sm((t - ta) / max(1e-6, s['t1'] - ta)) if t > ta else 0.0
    x = (t - s['t0']) / max(1e-6, ta - s['t0'])
    b0 = tuple(lerp(a, b, 0.25 * min(1, x)) for a, b in zip(s['box0'], s['box0b']))
    box = tuple(lerp(a, b, y) for a, b in zip(b0, s['box1']))
    hx, hy = handheld(t, 2.0)
    view = C.fit(box, W, H, 0.0); view = (view[0], view[1] + hx, view[2] + hy)
    cv = _canvas()
    C.render(cv, parts, 'cutout', view, t=t)
    rgb = cv.rgb; cover = np.clip(cv.alpha, 0, 1)
    img = underlit(rgb, cover, y_light=1.15, strength=0.75, keep=0.6, top_k=0.7) * 1.35
    img = img * cover[..., None] + (1 - cover[..., None]) * bg_night(t)
    fla = ((rgb[..., 0] > 0.85) & (rgb[..., 1] < 0.62) & (rgb[..., 2] < 0.35)) | ((rgb[..., 2] > 0.8) & (rgb[..., 0] < 0.6))
    glow = np.asarray(Image.fromarray((fla * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)), np.float32) / 255
    img = img + glow[..., None] * np.array([1.0, 0.6, 0.3], np.float32) * (0.4 + 1.2 * heat)
    # the click: a white tick of light on the knob's rim on each notch
    for ta_, v in s['notches']:
        if t >= ta_:
            img = img * (1 + 0.25 * math.exp(-(t - ta_) / 0.06))
    return img

def shadow_parts(t, sip):
    """His shadow's caster: the 3/4 head from below (the big glasses read as clear holes, a temple arm over
    the ear, the wisps and tufts), the suit's shoulders, and the can raised in his fist (from the desk pose)."""
    keep = ('arm1', 'cuffc', 'hcan', 'cfist')
    can = [p for p in C.oracle_desk(t, 'coke', sip=sip, lamp=False, skyline=False) if p.name.startswith(keep)]
    head = C.oracle(t, 'watch', blink=0.0, low=0.8, yaw=0.42, roll=0.08, glare=0.0, flare=0.0, breathe=True)
    return C.place(head, 680, 236, 0.56, prefix='m_') + can

def render_shadow(s, t):
    """(Repair) HIS shadow, cast hard on the factory wall over the shift gate: the back of his head (bald
    crown, wisps and fringe, glasses arms, the lenses poking out past the skull as clear holes), the
    shoulders of the suit and the can raised in his fist. Thrown up the wall from a low light, it keystones
    (wider and softer at the top). The lenses' two glints are the only highlights."""
    base = render_lib(s, t)
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    g = lerp(*s['grow'], x ** 1.2)
    parts = shadow_parts(t, s.get('sip', 0.35))
    cxm, cym = 1040.0, 600.0                      # the head and the raised can, big on the wall
    hw, hh = 270 / g, 270 / g
    box = (cxm - hw * 1.78, cym - hh * 0.95, cxm + hw * 1.78, cym + hh * 1.05)
    view = C.fit(box, W, H, 0.0)
    view = (view[0], view[1] + s.get('dx', 0) * W, view[2])
    tmp = C.Canvas(W, H, bg=np.ones((H, W, 3), np.float32))
    C.render(tmp, parts, 'silhouette', view, t=t, pal={'ink': '#000000'}, opts={'rim_light': 0.0})
    m = np.clip(1.0 - tmp.rgb.mean(axis=2), 0, 1)
    lp = [p for p in parts if p.name.startswith(('m_lens',))]
    lc = C.Canvas(W, H, bg=np.zeros((H, W, 3), np.float32))
    C.render(lc, lp, 'cutout', view, t=t)
    lm = np.clip(lc.alpha, 0, 1)
    # thrown up the wall: the top of the shadow spreads (a low light in front of him)
    k = 0.16
    co = _persp([(-W * k, 0), (W * (1 + k), 0), (W, H), (0, H)], [(0, 0), (W, 0), (W, H), (0, H)])
    warp = lambda a, r: np.asarray(Image.fromarray((a * 255).astype(np.uint8)).transform((W, H), Image.PERSPECTIVE, co, resample=Image.BILINEAR)
                                   .filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
    ms, msoft = warp(m, 1.0), warp(m, 3.0)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    soft = np.clip(1.0 - yy * 1.4, 0, 1) ** 1.5
    mm = ms * (1 - soft) + msoft * soft
    dens = 0.92 - 0.15 * soft
    # the low light that throws him up the wall also lights it: a sodium pool round the shadow
    yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
    pool = np.exp(-(((xx2 - W * 0.5) / (W * 0.55)) ** 2 + ((yy2 - H * 0.42) / (H * 0.6)) ** 2))
    base = base * (0.75 + 1.1 * pool)[..., None]
    img = base * (1 - (dens * mm)[..., None]) + mm[..., None] * DEEP * 0.6
    fl = beat_flare(t, s)
    # the lenses are clear holes in the shadow (the wall shows through, as it would); a hard glint sits on
    # each lens's upper rim and flares on the onsets -- two points of light, not glowing eyes
    yy2, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
    for lab in ('m_lens-1', 'm_lens1'):
        q = [p for p in lp if p.name == lab]
        if not q:
            continue
        lc2 = C.Canvas(W, H, bg=np.zeros((H, W, 3), np.float32)); C.render(lc2, q, 'cutout', view, t=t)
        a2 = warp(np.clip(lc2.alpha, 0, 1), 0.0)
        if a2.sum() < 5:
            continue
        ys, xs = np.nonzero(a2 > 0.5 * a2.max())
        gx, gy = float(xs.mean() + 0.25 * (xs.max() - xs.mean())), float(ys.min() + 0.25 * (ys.max() - ys.min()))
        r = np.hypot(xx2 - gx, yy2 - gy)
        img = img + (np.exp(-(r / (3.5 + 6 * fl)) ** 2) * 1.8 + np.exp(-r / (14 + 40 * fl)) * (0.25 + 0.9 * fl))[..., None] * np.array([1.0, 0.92, 0.75], np.float32)
    return img

# =========================================================================== the edit (all cut times measured)
T_LAMP = CUES['right_in']                           # 4.226 s: section boundary (beatgrids) = beat 9
assert abs(T_LAMP - on(4.226)) < 1e-6
def L(id8, c0, grade_, z=(1.05, 1.15), p0=(0, 0), p1=(0, 0), **kw):
    return dict(key=None, id=id8, c0=c0, grade=grade_, z=z, p0=p0, p1=p1, **kw)
GLASSES = (270, 330, 730, 560)                       # the glasses, close (char units)
FACE = (170, 120, 830, 900)
ACTS = [  # (t_in, title) -- for FINAL.md and the strip
    (0.0, 'I. YOU MADE MONEY IN YOUR SLEEP: night blue, the sleeper and his money'),
    (T_LAMP, 'II. THE NIGHT SHIFT: the sodium lamp strikes; the workers live inside your hand; his hand on the burner'),
    (SL[0], 'III. LOSING SLEEP: the outline tears; money cut hard against work, faster'),
    (SL[1], 'IV. WHICH ONE OF YOU: the Oracle revealed, underlit, from below; brands; the pan catches fire'),
    (SL[2], 'V. REST IN PEACE: stamped; everything goes down the drain; his shadow on the gate; boiled; torn'),
]
EDL = [
    # ---------------------------------------------------------------- I. YOU (night blue)
    (0.0,        'night',  dict(name='N1 you, at rest (the photographed hand)', cam0=dict(z=1.06, cx=335, cy=245), cam1=dict(z=1.30, cx=362, cy=230), gold=(0, 0.1))),
    (on(0.975),  'lib',    dict(name='M1 the vault door; a man in a suit walks in, back to us (Oracle stand-in)', **L('db558592', 0.6, 'gilt', z=(1.02, 1.16), p0=(-0.2, -0.3), p1=(0.15, -0.2)))),
    (on(2.357),  'night',  dict(name='N2 "masterpiece": the gold spot strikes the hand', cam0=dict(z=1.45, cx=385, cy=220), cam1=dict(z=1.58, cx=390, cy=222), gold=(1.0, 1.0), snap=True)),
    (on(3.262),  'lib',    dict(name='M2 stamped bullion bars, close (replaces the posterized coin plunge)', **L('72f206a1', 1.0, 'gilt', z=(1.04, 1.16), p0=(0.2, 0.1), p1=(-0.1, 0.2), gain=1.1, sharp=0.8, con=0.15))),
    (on(3.959),  'oracle', dict(name='O1 the lenses, opaque, numbers; a glint (first sight of him)', box0=GLASSES, box1=(300, 360, 700, 540), flares=[on(3.959)], low=False)),
    # ---------------------------------------------------------------- II. THE NIGHT SHIFT (sodium)
    (T_LAMP,     'foot',   dict(name='F1 the sodium lamp strikes: molten iron into the mould', key='cast', c0=14.3, z=(1.04, 1.14), p0=(0.3, 0.2), p1=(0.0, 0.1), lamp=True)),
    (on(5.712),  'lib',    dict(name='W1 the night shift pours through the factory gate', **L('d2ed8576', 0.2, 'sodium', z=(1.05, 1.18), p0=(-0.3, 0), p1=(0.2, 0.1)))),
    (on(6.653),  'foot',   dict(name='F2 a spring coils, red hot', key='spring', c0=1.4, z=(1.12, 1.24), p0=(-0.3, 0.0), p1=(0.2, 0.0))),
    (on(7.616),  'tenant', dict(name='T1 your hand, rented (mirrored, turned, pulled back): sand moulds inside your outline', key='sand', c0=3.0, cam0=dict(z=1.28, cx=345, cy=240, rot=0.45), cam1=dict(z=1.38, cx=350, cy=240, rot=0.40), fz=(1.05, 1.12), flip=True)),
    (on(9.044),  'lib',    dict(name='K1 a pot on the gas ring, nobody there (the frog\'s pot heats)', **L('704b05e2', 1.0, 'moon', z=(1.1, 1.3), p0=(0.1, 0.3), p1=(0.2, 0.5), gain=1.1, sat=0.25))),
    (on(9.996),  'burner', dict(name='H1 HIS hand (cuff, sleeve, long fingers) turns the burner up, notch by notch on the onsets; tilt up to the pot', turn0=0.30, notches=[(on(10.472), 0.52), (on(10.948), 0.82)], heat=(0.3, 0.68), tilt_at=on(10.948) + 0.04, box0=(280, 860, 1120, 1260), box0b=(330, 890, 1070, 1240), box1=(40, 160, 1160, 1260))),
    (on(11.436), 'tenant', dict(name='T3 ECU on a fingertip, the outline frays', key='lathe', c0=38.13 + (on(11.436) - 11.625), cam0=dict(z=2.3, cx=300, cy=300, rot=-0.25), cam1=dict(z=2.5, cx=300, cy=300, rot=-0.27), fz=(1.1, 1.1), crack=(0.5, 1.0), cont=True)),
    # ---------------------------------------------------------------- III. LOSING SLEEP (crosscut)
    (SL[0],      'foot',   dict(name='SLAM 1: lathe contact; the outline tears', key='lathe', c0=38.13 + (SL[0] - 11.625), z=(1.1, 1.2), p0=(0, 0), p1=(0.1, -0.1), slam=0, shatter=True, cont=True)),
    (on(12.365), 'lib',    dict(name='M3 two hands tear a gold nugget in half (640x480; replaces the macroblocked Mint pour)', **L('b7e10d6b', 3.3, 'gilt', z=(1.25, 1.4), p0=(0.0, -0.2), p1=(0.0, -0.15), gain=1.1, sharp=0.7, con=0.12))),
    (on(13.317), 'lib',    dict(name='W2 the shift streams out of the hangar', **L('c2a64396', 1.5, 'sodium', z=(1.05, 1.2), p0=(0, 0.2), p1=(0, 0.4)))),
    (on(14.118), 'lib',    dict(name='M4 a bin brimming with silver dollars', **L('6f4290de', 0.3, 'gilt', z=(1.1, 1.3), p0=(0, 0.2), p1=(0.2, 0.3), gain=1.1))),
    (on(14.756), 'foot',   dict(name='F3 a hand slaps sand into the mould', key='slap', c0=1.0, z=(1.2, 1.08), p0=(0.0, -0.3), p1=(0.0, 0.3))),
    (on(15.418), 'lib',    dict(name='M5 uncut sheets of $100 bills', **L('e5836bb8', 0.5, 'gilt', z=(1.08, 1.3), p0=(-0.3, 0), p1=(0.2, 0.1), gain=1.05))),
    (on(16.184), 'frog',   dict(name='K2 the frog in the pot: warm now, still smiling', heat=(0.55, 0.7), box0=(150, 200, 850, 900), box1=(230, 260, 770, 780))),
    (on(16.672), 'card',   dict(name='C1 the time card: OUT stamped on the onset', rows=0, stamp_at=on(17.148), rip=False, cam0=dict(z=1.15, cx=760, cy=760, rot=-0.10, ox=0, oy=0), cam1=dict(z=1.7, cx=1050, cy=720, rot=-0.05, ox=0, oy=0))),
    (on(17.786), 'lib',    dict(name='M6 a hand spins the wheel of a steel safe door', **L('1dccd3c3', 1.0, 'gilt', z=(1.15, 1.3), p0=(0.3, 0.0), p1=(0.4, 0.1), gain=1.1))),
    (on(18.599), 'desk',   dict(name='O2 from behind: he watches the sodium city from his window, can raised', pose='coke', sip=0.6, box0=(200, 60, 1720, 1060), box1=(380, 120, 1540, 900))),
    # ---------------------------------------------------------------- IV. WHICH ONE OF YOU (the Oracle)
    (SL[1],      'foot',   dict(name='SLAM 2: sparks at the grinder', key='spring', c0=12.19 + (SL[1] - 19.25), z=(1.05, 1.2), p0=(0.2, 0.0), p1=(0.0, 0.2), slam=1)),
    (on(19.876), 'reveal', dict(name='O3 REVEAL: from below under a hanging lamp, 3/4, head tilted, one brow up, lop-sided grin; black above the brow, lenses opaque and flaring', box0=(-120, 200, 1120, 900), box1=(-40, 240, 1040, 848), flares=[on(19.876), on(20.016), on(20.643), on(20.805)], k=0.2, lean=(0.0, 0.6))),
    (on(20.968), 'foot',   dict(name='W3 hands feeding the punch press', key='press', c0=8.6, z=(1.25, 1.35), p0=(0.0, 0.0), p1=(0.2, 0.1))),
    (on(21.432), 'lib',    dict(name='M7 the trading floor from above', **L('f036a407', 10.0, 'gilt', z=(1.05, 1.2), p0=(0.2, -0.2), p1=(-0.1, 0.0)))),
    (on(21.920), 'lib',    dict(name='W4 the shift, closer: faces in overalls', **L('c2a64396', 4.2, 'sodium', z=(1.3, 1.5), p0=(0.0, 0.0), p1=(0.1, 0.2)))),
    (on(22.384), 'lib',    dict(name='M8 a counting room heaped with wrapped bricks of cash', **L('43c87583', 5.6, 'gilt', z=(1.15, 1.3), p0=(0.3, 0.4), p1=(0.4, 0.5), gain=1.25, target=0.36, sharp=0.8, con=0.2))),
    (on(22.860), 'oracle', dict(name='O4 the glasses, ECU: flare on the onset', box0=(250, 300, 750, 600), box1=(300, 340, 700, 560), flares=[on(22.860), on(23.081)], low=False, roll=0.04)),
    (on(23.359), 'foot',   dict(name='W5 molten iron, close', key='cast', c0=16.3, z=(1.1, 1.18), p0=(0.2, 0.3), p1=(0.0, 0.2))),
    (on(23.835), 'lib',    dict(name='B1 a Dairy Queen cone floats in a starfield (drive-in ad)', **L('b60d2e57', 5.0, 'gilt', z=(1.1, 1.22), p0=(0, -0.2), p1=(0, -0.1), gain=1.25, sat=0.15, sharp=1.0, con=0.3))),
    (on(24.300), 'lib',    dict(name='B2 DRINK Coca-Cola sign', **L('8fc42ff9', 1.0, 'gilt', z=(1.05, 1.18), p0=(0, 0), p1=(0.1, 0.1), gain=1.1))),
    (on(24.776), 'lib',    dict(name='K3 the pan bursts into flame', **L('35524093', 1.0, 'sodium', z=(1.05, 1.15), p0=(0, 0), p1=(0, 0.1), gain=1.15, sat=0.3))),
    (on(25.252), 'reveal', dict(name='O5 the grin, closer, the head tilted the other way, lit from below', box0=(40, 330, 960, 848), box1=(90, 360, 910, 821), flares=[on(25.252)], k=0.22, yaw=0.36, roll=0.12, lean=(0.6, 0.8), lamp=(1280 * 0.18, 720 * 0.08))),
    (on(25.414), 'tenant', dict(name='T4 the push: sparks inside you', key='spring', c0=16.4, cam0=dict(z=1.2, cx=340, cy=240, rot=0.22), cam1=dict(z=2.4, cx=400, cy=265, rot=0.3), fz=(1.1, 1.2), gold=(0.6, 0.2), crack=(0.0, 0.9))),
    # ---------------------------------------------------------------- V. REST IN PEACE (down the drain)
    (SL[2],      'card',   dict(name='SLAM 3: REST IN PEACE stamped', rows=2, rip=True, cam0=dict(z=1.12, cx=760, cy=1080, rot=0.05, ox=0, oy=0), cam1=dict(z=1.22, cx=760, cy=1070, rot=0.045, ox=0, oy=0), slam=2)),
    (on(27.005), 'lib',    dict(name='S1 hands under the tap; the basin drains', **L('7b113361', 1.0, 'moon', z=(1.1, 1.25), p0=(0, 0.3), p1=(0.1, 0.5), gain=1.0))),
    (on(27.376), 'sink',   dict(name='S2 the sink from above: coins, a frog, a little house go down', level=(0.9, 0.6), box0=(80, 20, 920, 780), box1=(250, 160, 750, 640), roll=0.3)),
    (on(27.957), 'lib',    dict(name='S3 the funnel swirl', **L('aebd6237', 1.0, 'moon', z=(1.1, 1.4), p0=(0, 0), p1=(0, 0), gain=1.1, rot=0.0))),
    (on(28.572), 'lib',    dict(name='S4 inside the penstock at Boulder Dam: a man small in the bore', **L('f9d2bac5', 4.0, 'moon', z=(1.05, 1.2), p0=(0, 0), p1=(0.1, 0.1), gain=1.25))),
    (on(29.025), 'shadow', dict(name='O6 HIS shadow (wisps, glasses arms, lenses, can raised) thrown up the factory wall over the shift gate; two lens glints', grow=(1.0, 1.35), sip=0.35, dx=0.0, flares=[on(29.025), on(29.513)], **L('d2ed8576', 4.0, 'sodium', z=(1.05, 1.12), p0=(0, 0), p1=(0, 0.1)))),
    (on(29.989), 'frog',   dict(name='K4 the frog, boiled red, still smiling', heat=(0.85, 1.0), box0=(220, 160, 780, 720), box1=(300, 220, 700, 620))),
    (on(30.465), 'lib',    dict(name='S5 the flood: a town smashed by the water', **L('713208f9', 3.0, 'moon', z=(1.05, 1.18), p0=(-0.3, 0), p1=(0.2, 0.1), gain=1.15, sharp=0.35, con=0.15))),
    (on(30.941), 'tenant', dict(name='T5 liners inside your outline, the hand across the whole frame, turned', key='liners', c0=0.9, cam0=dict(z=1.25, cx=420, cy=200, rot=-0.62), cam1=dict(z=1.45, cx=420, cy=210, rot=-0.66), fz=(1.3, 1.5), fp=(-0.6, 1.0), flip=True)),
    (on(31.417), 'lib',    dict(name='M9 the $100 note, giant close-up', **L('e5836bb8', 7.0, 'gilt', z=(1.1, 1.3), p0=(-0.2, 0), p1=(0.1, 0.1), gain=1.15, sharp=0.8))),
    (on(31.904), 'lib',    dict(name='M10 gold ingots heaped in an iron-bound chest', **L('c7589243', 0.2, 'gilt', z=(1.05, 1.2), p0=(0.1, 0.0), p1=(-0.1, 0.1), gain=1.1, sharp=0.8, sat=0.35))),
    (on(32.392), 'night',  dict(name='N3 you, still asleep: the gold spot on the hand again', cam0=dict(z=1.12, cx=345, cy=240), cam1=dict(z=1.34, cx=372, cy=228), gold=(0.7, 1.0), snap=True)),
    (SL[3],      'reveal', dict(name='SLAM 4: the sleeper\'s outline tears open (clean paper rip) onto HIM: the underlit grin, the lenses flaring white; hard cut on the last sample', box0=(-60, 230, 1060, 860), box1=(20, 280, 980, 820), flares=[SL[3], on(33.831), on(34.307)], k=0.2, lean=(0.5, 0.9), slam=3, shatter=True)),
]
SEGS = []
for i, (t0, kind, spec) in enumerate(EDL):
    t1 = EDL[i + 1][0] if i + 1 < len(EDL) else NFR / FPS
    f0 = fr(t0); f1 = fr(t1) if i + 1 < len(EDL) else NFR
    SEGS.append(dict(i=i, t0=t0, t1=t1, f0=f0, f1=f1, kind=kind, **spec))
    assert t1 - t0 <= 2.5 + 1e-6, ('hold > 2.5 s', spec['name'], t1 - t0)

_ranges = {}
for s in SEGS:
    if s.get('key'):
        _ranges[s['key'] + '@' + str(s['i'])] = (s['key'], round(s['c0'] - 0.1, 3), round(s['c0'] + (s['t1'] - s['t0']) + 0.25, 3))

def seg_at(f):
    for s in SEGS:
        if s['f0'] <= f < s['f1']:
            return s
    return SEGS[-1]

# =========================================================================== reel shot kinds (night, tenant, foundry, card)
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
    k = s['key'] + '@' + str(s['i'])
    if k not in _gam:
        c0, arr = decode(*_ranges[k])
        m = float(np.asarray(arr[::4], np.float32).mean() / 255)
        _gam[k] = float(np.clip(math.log(0.26) / math.log(max(m, 1e-3)), 0.62, 1.0))
    return _gam[k]

TEAR = {0: dict(power=1.0, span=0.6), 3: dict(power=1.0, span=0.55)}

_frozen = {}
def frozen_night(si):
    if si in _frozen:
        return _frozen[si]
    s = SEGS[si]; p = SEGS[si - 1]
    if p['kind'] == 'night':          # Repair: slam 4 tears the sleeper's own resting hand
        t = s['t0'] - 1e-3
        x = (t - p['t0']) / max(1e-6, p['t1'] - p['t0'])
        cam = lerpcam(p['cam0'], p['cam1'], 0.4 * x + 0.6 * sm(x))
        hx, hy = handheld(t, 1.2); cam['ox'] = hx; cam['oy'] = hy
        rgb, _, sdo = night(t, cam, gold=lerp(*p['gold'], x), want_sdf=True)
        (cx, cy), _ = to_screen(cam, *HAND_C)
        _frozen[si] = (rgb, sdo, (cx, cy))
        return _frozen[si]
    rgb, sdo, center = render_tenant(p, s['t0'] - 1e-3, want_keep=True)
    _frozen[si] = (rgb, sdo, center)
    return _frozen[si]

def render_tenant(s, t, want_keep=False, extra=(0, 0)):
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    e = 0.35 * x + 0.65 * sm(x)
    cam = lerpcam(s['cam0'], s['cam1'], e)
    hx, hy = handheld(t, 2.0)
    cam['ox'] = hx + extra[0]; cam['oy'] = hy + extra[1]
    fz = lerp(s['fz'][0], s['fz'][1], x)
    c = s['c0'] + (t - s['t0'])
    fp = s.get('fp', (0, 0))
    g = footage(s['key'], c, dict(seg=s['i'], z=fz, px=fp[0], py=fp[1], rot=0, ox=0, oy=0))
    ten = grade_sodium(g, 1.05)
    gold = lerp(*s.get('gold', (0, 0)), x)
    tear_ = lerp(*s['crack'], x) ** 1.5 if 'crack' in s else 0.0
    img, hole, sdo = night(t, cam, gold=gold, tenant=ten, tear_amt=tear_, want_sdf=True)
    (hx2, hy2), _ = to_screen(cam, *HAND_C)
    if s.get('flip'):                 # Repair: a mirrored hand breaks the one-diagonal template
        img = img[:, ::-1]; sdo = sdo[:, ::-1]; hx2 = W - hx2
    if want_keep:
        return img, sdo, (hx2, hy2)
    return img

def render_night(s, t):
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    cam = lerpcam(s['cam0'], s['cam1'], 0.4 * x + 0.6 * sm(x))
    hx, hy = handheld(t, 1.2)
    cam['ox'] = hx; cam['oy'] = hy
    gold = lerp(*s['gold'], x)
    if s.get('snap'):
        gold = gold * (1 + 0.8 * math.exp(-(t - s['t0']) / 0.12))
    img, _ = night(t, cam, gold=gold)
    if s['i'] == 0:
        img = img * sm(t / 0.30)
    return img

def render_card(s, t):
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    cam = lerpcam(s['cam0'], s['cam1'], 0.3 * x + 0.7 * sm(x))
    hx, hy = handheld(t, 1.5)
    sx, sy, k = shake(t) if s.get('slam') is not None else (0, 0, 0)
    cam['ox'] = hx + sx; cam['oy'] = hy + sy
    rip = s['rip']; rows = s['rows']
    if rip:
        cam['z'] *= 1 + 0.10 * math.exp(-(t - s['t0']) / 0.06)
    if 'stamp_at' in s and t >= s['stamp_at'] - 1e-6:
        dt = t - s['stamp_at']
        rows = rows + 1
        cam['z'] *= 1 + 0.07 * math.exp(-dt / 0.05)
        cam['oy'] += 14 * math.exp(-dt / 0.07) * math.cos(dt * 60)
        return card_view(t, cam, rows, rip, t) * (1 + 0.35 * math.exp(-dt / 0.05))
    return card_view(t, cam, rows, rip, t)

def render_foot(s, t):
    sx, sy, k = shake(t) if s.get('slam') is not None else (0, 0, 0)
    g = foot_seg(s, t, (sx, sy))
    gain = 1.0
    if s.get('lamp'):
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
    return img

KINDS = dict(night=render_night, tenant=render_tenant, card=render_card, foot=render_foot, lib=render_lib,
             oracle=render_oracle, desk=render_desk, frog=render_frog, burner=render_burner, sink=render_sink,
             shadow=render_shadow, reveal=render_reveal)

def render(f):
    t = f / FPS
    s = seg_at(f)
    img = KINDS[s['kind']](s, t)
    if s.get('slam') is not None:
        img = img + flash(t) * np.array([1.0, 0.92, 0.8], np.float32) * 0.9
    lowres = s['kind'] in ('lib', 'shadow') and LIB[s['id']]['resolution'].startswith('320')
    return finish(img, f, t, grain=1.8 if lowres else 1.0)

# =========================================================================== the 35mm surface (whole frame)
_fin = {}
def finish(img, f, t, grain=1.0):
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
    a = a / (1 + 0.35 * np.clip(a - 0.75, 0, None))
    g = _fin['grain'][f % 6] * (0.10 - 0.05 * np.clip(a.mean(2), 0, 1)) * grain
    a = a + g[..., None]
    out = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    k = kick(t)                                       # second half: the camera is kicked on each strong hit
    z = 1 + 0.045 * k
    wx = 0.6 * math.sin(f * 0.37) + 0.3 * math.sin(f * 1.13); wy = 0.5 * math.sin(f * 0.29 + 1)
    A = (1 / z, 0, W / 2 - W / 2 / z - wx, 0, 1 / z, H / 2 - H / 2 / z - wy)
    return np.asarray(Image.fromarray(out).transform((W, H), Image.AFFINE, A, resample=Image.BILINEAR))

# =========================================================================== run
def _work(rng_):
    a, b = rng_
    return b''.join(render(f).tobytes() for f in range(a, b))

def strip(path_mp4):
    """1 fps tiles of the finished film (6 per row, 320x180), timecode-free; split if large."""
    n = int(math.ceil(DUR))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path_mp4, '-vf', 'fps=1,scale=320:180', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    fr_ = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320, 3)
    cols = 6; rows = int(math.ceil(len(fr_) / cols))
    S = Image.new('RGB', (cols * 322, rows * 182), (0, 0, 0))
    for i, a in enumerate(fr_):
        S.paste(Image.fromarray(a), ((i % cols) * 322, (i // cols) * 182))
    S.save(os.path.join(HERE, 'final-strip.jpg'), quality=82)
    return len(fr_)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--procs', type=int, default=4)
    ap.add_argument('--frames', default='')
    ap.add_argument('--strip', action='store_true')
    ap.add_argument('--probe-dir', default=OUT)
    ap.add_argument('--out', default=os.path.join(OUT, 'final.mp4'))
    a = ap.parse_args()
    if a.strip:
        print('strip tiles', strip(a.out)); return
    if a.frames:
        for f in [int(x) for x in a.frames.split(',')]:
            Image.fromarray(render(f)).save(os.path.join(a.probe_dir, f'probe-{f:04d}.jpg'), quality=88)
        return
    from multiprocessing import Pool
    step = 12
    chunks = [(i, min(NFR, i + step)) for i in range(0, NFR, step)]
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-i', MASTER, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21',
                          '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
    with Pool(a.procs) as pool:
        for k, buf in enumerate(pool.imap(_work, chunks)):
            p.stdin.write(buf)
            if k % 10 == 0:
                print(f'{chunks[k][1]}/{NFR}', flush=True)
    p.stdin.close(); p.wait()
    json.dump([dict(name=s['name'], t_in=round(s['t0'], 3), t_out=round(s['t1'], 3), frame=s['f0'], kind=s['kind'],
                    src=s.get('id') or s.get('key'), clip_in=round(s['c0'], 3) if 'c0' in s else None) for s in SEGS],
              open(os.path.join(OUT, 'edl.json'), 'w'), indent=1)
    print('wrote', a.out, NFR, 'frames')

if __name__ == '__main__':
    main()
