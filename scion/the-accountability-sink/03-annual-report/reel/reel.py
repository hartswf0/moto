"""03 · The Oracle's Annual Report: REFERENCE REEL (the whole song, 34.41 s, 1280x720, 24 fps).

    python3 -I reel.py                 # render out/reel.mp4 (4 processes)
    python3 -I reel.py --procs 1
    python3 -I reel.py --frames 0,100,279    # write out/probe-<n>.jpg stills only

The sleeper ("you") is the pilot's code-drawn hand (src/film.py hand_points / hand_mask), relit as a
large moonlit figure on a drawn sheet. The workers are archival HANDS only (Master Hands, n.d./1936,
candidate, rights unchecked). The Tenant Hand idea from looks/LOOKS.md D, made into cinema: the
sleeper's outline is a window onto the workers' footage, and the sleeper's night tears into shards
on the slams. Every cut is on a measured onset of the unaltered master (computed below with librosa,
cached in out/onsets.json, quoted in REEL.md). The only type on screen is diegetic: a time card.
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
import film                      # the pilot's drawn sleeper (hand geometry), unchanged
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
    p = os.path.join(CACHE, f'{key}_{c0:.3f}_{c1:.3f}.npy')
    if not os.path.exists(p):
        y = int(SRC[key][1] * 1080)
        vf = f'fps={FPS},crop={SW}:{SH}:240:{y},format=gray'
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

# =========================================================================== the sleeper's night (drawn)
WW, WH = 2560, 1440                             # world = 2x the frame; camera zoom 1 shows all of it
HCX, HCY, HS = 1180, 760, 430                   # the pilot's sleeping hand, enlarged (pose unchanged)

def _noise(shape, sigma, seed):
    from scipy.ndimage import gaussian_filter
    r = np.random.default_rng(seed).standard_normal(shape).astype(np.float32)
    n = gaussian_filter(r, sigma)
    return (n - n.mean()) / (n.std() + 1e-6)

def _blurL(m, r):
    return np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255.0

def build_world():
    p = os.path.join(CACHE, 'world_v5.npz')
    if os.path.exists(p):
        return dict(np.load(p))
    h2, w2 = WH // 2, WW // 2                   # compute cloth at half res, upsample
    yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32)
    n1 = _noise((h2, w2), 70, 1); n2 = _noise((h2, w2), 40, 2); n3 = _noise((h2, w2), 6, 3)
    folds = np.sin((xx * 0.75 + yy * 0.45) / 55 + 2.2 * n1) * (0.6 + 0.4 * np.tanh(n2))
    folds += 0.5 * np.sin((xx * -0.3 + yy * 0.9) / 38 + 1.7 * n2) * np.clip(n1 + 0.3, 0, 1)
    hgt = folds * 9 + n3 * 0.35
    gy, gx = np.gradient(hgt)
    L = np.array([-0.55, -0.62, 0.56]); L /= np.linalg.norm(L)
    nz = 1.0 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    shade = np.clip((-gx * L[0] - gy * L[1] + L[2]) * nz, 0, 1)
    shade = 0.25 + 0.75 * shade ** 1.4
    sheet = np.asarray(Image.fromarray((shade * 255).astype(np.uint8)).resize((WW, WH), Image.BICUBIC), np.float32) / 255
    # hand: the pilot's pose (film.hand_points), drawn with tapered phalanges; per-part volume
    palm, fingers, thumb = film.hand_points(HCX, HCY, HS, film.SLEEP_CURL, 0.04, film.SLEEP_ROT)
    parts = []; creases = Image.new('L', (WW, WH), 0); dc = ImageDraw.Draw(creases)
    def capsule(d, p, q, r0, r1, n=12):
        for k in range(n + 1):
            u = k / n; x = p[0] + (q[0] - p[0]) * u; y = p[1] + (q[1] - p[1]) * u; r = r0 + (r1 - r0) * u
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    for j, poly in enumerate(fingers + [thumb]):
        m = Image.new('L', (WW, WH), 0); d = ImageDraw.Draw(m)
        base = HS * (0.105 if j < 4 else 0.125) * (0.86 if j == 3 else 1.0)
        rs = [base, base * 0.86, base * 0.76, base * 0.66][:len(poly)]
        for k in range(len(poly) - 1):
            capsule(d, poly[k], poly[k + 1], rs[k], rs[k + 1])
            if k > 0:                                   # knuckle crease across the joint
                (x0, y0), (x1, y1) = poly[k - 1], poly[k + 1]
                dx, dy = x1 - x0, y1 - y0; L_ = math.hypot(dx, dy) + 1e-6
                nx, ny = -dy / L_, dx / L_; x, y = poly[k]
                dc.line([(x - nx * rs[k] * 0.55, y - ny * rs[k] * 0.55), (x + nx * rs[k] * 0.55, y + ny * rs[k] * 0.55)], fill=255, width=5)
        parts.append((m, HS * 0.06))
    m = Image.new('L', (WW, WH), 0); ImageDraw.Draw(m).polygon(palm, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(HS * 0.035)).point(lambda v: 255 if v > 120 else 0)   # rounder palm
    parts.append((m, HS * 0.16))
    alpha = np.zeros((WH, WW), np.float32); vol = np.zeros((WH, WW), np.float32)
    for m, r in parts:
        a = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
        v = np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255 * 2 - 1, 0, 1) * a
        alpha = np.maximum(alpha, a); vol = np.maximum(vol, v ** 0.55)
    cr = np.asarray(creases.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    vol = vol * (1 - 0.45 * cr) * (1 + 0.02 * _noise((WH, WW), 2.5, 13)) * (1 + 0.05 * _noise((WH, WW), 12, 14))
    yy, xx = np.mgrid[0:WH, 0:WW].astype(np.float32)
    lit = np.clip(0.5 + 0.5 * ((xx - HCX) * -0.6 + (yy - HCY) * -0.8) / (HS * 0.9), 0, 1)
    hand_sh = (0.18 + 0.82 * vol) * (0.45 + 0.75 * lit ** 1.3)
    # sleeve (pyjama), from the wrist off the right edge, over the palm's heel
    ca, sa = math.cos(film.SLEEP_ROT), math.sin(film.SLEEP_ROT)
    P = lambda x, y: (HCX + HS * (x * ca - y * sa), HCY + HS * (x * sa + y * ca))
    sleeve = Image.new('L', (WW, WH), 0)
    ImageDraw.Draw(sleeve).polygon([P(-0.62, 0.52), P(-0.95, 3.6), P(1.05, 3.6), P(0.70, 0.55), P(0.05, 0.62)], fill=255)
    sleeve = np.asarray(sleeve.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    sl_sh = 0.30 + 0.45 * np.clip(np.sin((xx * 0.22 + yy * 0.97) / 60 + 1.2 * _noise((WH, WW), 80, 9)) * 0.5 + 0.5, 0, 1) ** 1.5
    # contact shadow of hand+sleeve on the sheet (cast away from the moon, up-left -> down-right)
    occ = np.maximum(alpha, sleeve)
    sh = np.asarray(Image.fromarray((occ * 255).astype(np.uint8)).transform((WW, WH), Image.AFFINE, (1, 0, -34, 0, 1, -46))
                    .filter(ImageFilter.GaussianBlur(22)), np.float32) / 255
    # moonlight: a window (4 panes) thrown obliquely across the bed
    win = Image.new('L', (WW, WH), 0); d = ImageDraw.Draw(win)
    q0 = [(260, -200), (1500, -200), (2240, 1640), (900, 1640)]
    d.polygon(q0, fill=255)
    d.line([(880, -200), (1570, 1640)], fill=0, width=46)          # mullion
    d.line([(380, 560), (1880, 560)], fill=0, width=40)           # transom
    moon = np.asarray(win.filter(ImageFilter.GaussianBlur(26)), np.float32) / 255
    noise = _noise((WH // 4, WW // 4), 3, 11)
    noise = np.asarray(Image.fromarray(((np.tanh(noise * 0.8) * 0.5 + 0.5) * 255).astype(np.uint8)).resize((WW, WH), Image.BICUBIC), np.float32) / 255
    w = dict(sheet=sheet, alpha=alpha, hand_sh=hand_sh, sleeve=sleeve, sl_sh=sl_sh, shadow=sh, moon=moon, tear=noise)
    w = {k: (np.clip(v, 0, 1) * 255).astype(np.uint8) for k, v in w.items()}
    np.savez(p, **w)
    return w

WORLD = {k: Image.fromarray(v) for k, v in build_world().items()}
CLOCK_W = (300, 290)                             # bedside clock, world coords (soft, out of focus)

def wview(name, A, ox=0.0, oy=0.0):
    return np.asarray(WORLD[name].transform((W, H), Image.AFFINE, A, resample=Image.BILINEAR), np.float32) / 255

def world_affine(cam):
    """cam: z (1 = whole world), cx, cy (world point at frame centre), rot."""
    sc = W / WW * cam['z']
    ca, sa = math.cos(cam.get('rot', 0)), math.sin(cam.get('rot', 0))
    a, b, d, e = ca / sc, sa / sc, -sa / sc, ca / sc
    x0, y0 = -W / 2 - cam.get('ox', 0), -H / 2 - cam.get('oy', 0)
    return (a, b, cam['cx'] + a * x0 + b * y0, d, e, cam['cy'] + d * x0 + e * y0), sc

def to_screen(cam, x, y):
    sc = W / WW * cam['z']
    ca, sa = math.cos(cam.get('rot', 0)), math.sin(cam.get('rot', 0))
    dx, dy = x - cam['cx'], y - cam['cy']
    return (W / 2 + cam.get('ox', 0) + sc * (ca * dx - sa * dy), H / 2 + cam.get('oy', 0) + sc * (sa * dx + ca * dy)), sc

def night(t, cam, gold=0.0, tenant=None, tear_amt=0.0, spill_gain=1.0):
    """The sleeper's room through the camera. tenant = sodium RGB footage (H x W x 3) to show through the
    hand's outline; tear_amt erodes the outline. Returns (rgb, hole) where hole is the tenant alpha."""
    br = 3.0 * math.sin(2 * math.pi * t / 4.2)                     # the breath (the pilot's 4.2 s)
    A, sc = world_affine(cam)
    Ah, _ = world_affine(dict(cam, cy=cam['cy'] - br, cx=cam['cx'] + 0.4 * br))
    sheet = wview('sheet', A)
    curtain = 0.5 + 0.5 * math.sin(t * 0.9 + 0.6)                  # a breeze moves the curtain shadow
    moon = wview('moon', world_affine(dict(cam, cx=cam['cx'] - 30 * curtain))[0])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    band = 0.55 + 0.45 * np.clip(np.sin((xx * 0.8 + yy * 0.6) / (260 * sc * 2) + t * 0.7), -1, 1)
    moon = moon * band
    shadow = wview('shadow', Ah)
    alpha = wview('alpha', Ah); hsh = wview('hand_sh', Ah); sleeve = wview('sleeve', Ah); slsh = wview('sl_sh', Ah)
    amb = np.array([0.08, 0.11, 0.20], np.float32)
    mooncol = np.array([0.36, 0.48, 0.78], np.float32)
    goldcol = np.array([1.25, 0.86, 0.42], np.float32)
    (hx, hy), _ = to_screen(cam, HCX - 120, HCY)
    r2 = ((xx - hx) / (W * 0.42 * cam['z'] ** 0.5)) ** 2 + ((yy - hy) / (H * 0.40 * cam['z'] ** 0.5)) ** 2
    spot = np.exp(-r2 * 1.6) * gold
    light = amb + moon[..., None] * mooncol + spot[..., None] * goldcol
    lit_sheet = sheet[..., None] * light * (1 - 0.62 * shadow[..., None] * (0.4 + 0.6 * moon[..., None] + spot[..., None]))
    skin = np.array([0.95, 0.93, 0.92], np.float32)
    hand = hsh[..., None] * skin * (amb * 1.0 + moon[..., None] * mooncol * 1.15 + spot[..., None] * goldcol * 0.75 + 0.02)
    sl = slsh[..., None] * np.array([0.30, 0.34, 0.48], np.float32) * (amb * 2 + moon[..., None] * mooncol + spot[..., None] * goldcol * 0.8)
    img = lit_sheet * (1 - sleeve[..., None]) + sl * sleeve[..., None]
    hole = None
    if tenant is not None:
        tear = wview('tear', Ah)
        hb = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5 + 3 * tear_amt)), np.float32) / 255
        near = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4 + 30 * tear_amt)), np.float32) / 255
        hole = np.clip((hb - 0.3 + (tear - 0.5) * (0.2 + 0.9 * tear_amt) * np.clip(near * 3, 0, 1)) * 7 + 0.5, 0, 1)
        hole *= (1 - sleeve * 0.98)
        lum = float(tenant.mean())
        spill = np.asarray(Image.fromarray((hole * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(70 * sc * 2)), np.float32) / 255
        img = img + spill[..., None] * SODIUM * (0.25 + 1.6 * lum) * spill_gain * sheet[..., None] * 1.6
        rim = np.clip(hole * (1 - hole) * 4, 0, 1)
        inside = tenant * (0.62 + 0.5 * hsh[..., None])            # the hand's volume still shades its tenants
        img = img * (1 - hole[..., None]) + inside * hole[..., None] + rim[..., None] * SODIUM * 0.9
        a2 = alpha * (1 - hole)                                    # remnant skin where the outline holds
        img = img * (1 - a2[..., None]) + hand * a2[..., None]
    else:
        img = img * (1 - alpha[..., None]) + hand * alpha[..., None]
    # the bedside clock: 03:14 + t (one clock, the pilot's), out of focus
    (cxs, cys), s2 = to_screen(cam, *CLOCK_W)
    r = 64 * s2 * 2
    if -2 * r < cxs < W + 2 * r and -2 * r < cys < H + 2 * r and r > 4:
        lay = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(lay)
        film.draw_clock_face(d, cxs, cys, r, t, (52, 50, 46), (26, 30, 40), (170, 215, 180))
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([cxs - r - 6, cys - r - 6, cxs + r + 6, cys + r + 6], fill=255)
        bl = 1.2 + 0.8 * cam['z']
        lay = np.asarray(lay.filter(ImageFilter.GaussianBlur(bl)), np.float32) / 255
        mm = np.asarray(m.filter(ImageFilter.GaussianBlur(bl)), np.float32)[..., None] / 255
        glow = np.asarray(m.filter(ImageFilter.GaussianBlur(r * 0.9)), np.float32)[..., None] / 255
        img = img * (1 - mm) + lay * mm * (0.9 + 0.4 * gold) + glow * np.array([0.04, 0.08, 0.07])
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

# =========================================================================== shards (the night tears)
_vor = {}
def voronoi(key, center, n, seed):
    if key in _vor:
        return _vor[key]
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    pts = []
    while len(pts) < n:              # denser near the hand: the tear starts at the outline
        p = rng.uniform([-60, -60], [W + 60, H + 60])
        d = math.hypot(p[0] - center[0], p[1] - center[1])
        if rng.uniform() < 0.25 + 0.75 * math.exp(-d / 420):
            pts.append(p)
    pts = np.array(pts)
    yy, xx = np.mgrid[0:H, 0:W]
    _, lab = cKDTree(pts).query(np.c_[xx.ravel(), yy.ravel()])
    lab = lab.reshape(H, W).astype(np.int32)
    edge = np.zeros((H, W), np.float32)
    edge[:, 1:] += lab[:, 1:] != lab[:, :-1]; edge[1:, :] += lab[1:, :] != lab[:-1, :]
    edge = np.clip(edge, 0, 1)
    _vor[key] = (pts, lab, edge)
    return _vor[key]

def crack_glow(key, center, amount, seed=5):
    pts, lab, edge = voronoi(key, center, 46, seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    near = np.exp(-(np.hypot(xx - center[0], yy - center[1]) / (140 + 380 * amount)) ** 1.5)   # cracks stay at the outline, no web
    e = edge * near * amount
    g = np.asarray(Image.fromarray((np.clip(e, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)), np.float32) / 255
    return e[..., None] * SODIUM * 2.0 + g[..., None] * SODIUM * 1.5

def shatter(base_rgb, frozen_rgb, frozen_keep, key, center, dt, seed=5, power=1.0):
    """frozen_rgb: the night at the slam frame; frozen_keep: where it is night (not the hand window).
    Cells fly outward from the hand, delayed by distance (the tear propagates), spin, fall."""
    pts, lab, edge = voronoi(key, center, 46, seed)
    rng = np.random.default_rng(seed + 100)
    out = base_rgb.copy()
    fz = Image.fromarray((np.clip(frozen_rgb, 0, 1) * 255).astype(np.uint8))
    keepL = (np.clip(frozen_keep, 0, 1) * 255).astype(np.uint8)
    order = np.argsort([-math.hypot(p[0] - center[0], p[1] - center[1]) for p in pts])
    shadow = np.zeros((H, W), np.float32)
    layers = []
    for c in order:
        p = pts[c]; d = math.hypot(p[0] - center[0], p[1] - center[1])
        delay = 0.012 + d / 2600.0
        tt = dt - delay
        cm = (lab == c)
        if tt <= 0:
            layers.append((cm.astype(np.float32) * keepL / 255, None, c)); continue
        dirx, diry = (p[0] - center[0]) / (d + 1e-3), (p[1] - center[1]) / (d + 1e-3)
        v = (500 + 900 * rng.uniform()) * power
        dx = dirx * v * tt; dy = diry * v * tt + 900 * tt * tt
        ang = (rng.uniform() - 0.5) * 5 * tt
        s = 1 + 1.3 * tt * power
        if abs(dx) > W * 1.6 or abs(dy) > H * 1.8:
            continue
        # forward map: q = p + s*R(q0 - p) + (dx,dy)  -> inverse for PIL
        ca, sa = math.cos(ang), math.sin(ang)
        a, b, dd, e = ca / s, sa / s, -sa / s, ca / s
        tx, ty = p[0] + dx, p[1] + dy
        coeff = (a, b, p[0] - a * tx - b * ty, dd, e, p[1] - dd * tx - e * ty)
        layers.append((None, coeff, c))
    rgbacc = out
    for m, coeff, c in layers:
        if coeff is None:
            m3 = m[..., None]
            rgbacc = rgbacc * (1 - m3) + frozen_rgb * m3
            continue
        cm = Image.fromarray(((lab == c) * keepL).astype(np.uint8))
        mm = np.asarray(cm.transform((W, H), Image.AFFINE, coeff, resample=Image.BILINEAR), np.float32) / 255
        if mm.max() == 0:
            continue
        sh = np.asarray(Image.fromarray((mm * 255).astype(np.uint8)).transform((W, H), Image.AFFINE, (1, 0, -18, 0, 1, -26))
                        .filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
        rgbacc = rgbacc * (1 - 0.55 * sh[..., None])
        px = np.asarray(fz.transform((W, H), Image.AFFINE, coeff, resample=Image.BILINEAR), np.float32) / 255
        edgeglow = np.clip(mm * (1 - mm) * 4, 0, 1)[..., None] * SODIUM * 1.4
        rgbacc = rgbacc * (1 - mm[..., None]) + px * mm[..., None] + edgeglow
    return rgbacc

# =========================================================================== the edit (all cut times measured)
def lerp(a, b, x):
    return a + (b - a) * x

def sm(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

T_LAMP = CUES['right_in']                         # 4.226 s: section boundary (beatgrids) = beat 9
assert abs(T_LAMP - on(4.226)) < 1e-6
# each entry: (t_in, kind, spec). t_in is measured (on() asserts it) or a slam attack.
EDL = [
    (0.0,        'night',  dict(name='N1 wide: you, asleep',              cam0=dict(z=1.0, cx=1260, cy=760), cam1=dict(z=1.32, cx=1150, cy=760), gold=(0, 0))),
    (on(2.357),  'night',  dict(name='N2 "masterpiece": the spot comes on', cam0=dict(z=1.75, cx=1080, cy=760), cam1=dict(z=1.86, cx=1040, cy=745), gold=(1.0, 1.0), snap=True)),
    (on(3.262),  'night',  dict(name='N3 gilt fingers, ECU',               cam0=dict(z=2.2, cx=900, cy=720, rot=-0.04), cam1=dict(z=2.4, cx=870, cy=705, rot=-0.035), dof=True, gold=(1.15, 1.0))),
    (T_LAMP,     'foot',   dict(name='F pour: the lamp strikes',          key='pour', c0=0.2, z=(1.04, 1.16), p0=(0.4, 0.1), p1=(0.1, 0.2), lamp=True)),
    (on(6.188),  'foot',   dict(name='F night casting',                   key='pour', c0=11.5, z=(1.25, 1.12), p0=(0.3, 0.6), p1=(0.5, 0.4))),
    (on(7.616),  'tenant', dict(name='T1 your hand, rented',              key='sand', c0=3.0, cam0=dict(z=1.15, cx=1160, cy=760), cam1=dict(z=1.32, cx=1100, cy=740), fz=(1.05, 1.12))),
    (on(9.044),  'foot',   dict(name='F spring coiling',                  key='spring', c0=1.4, z=(1.12, 1.24), p0=(-0.3, 0.0), p1=(0.2, 0.0))),
    (on(9.996),  'tenant', dict(name='T2 closer',                         key='press', c0=6.0, cam0=dict(z=1.9, cx=1020, cy=740, rot=0.03), cam1=dict(z=2.15, cx=990, cy=735, rot=0.02), fz=(1.15, 1.2))),
    (on(10.948), 'foot',   dict(name='F lathe, approach',                 key='lathe', c0=30.0, z=(1.18, 1.3), p0=(0.2, 0.3), p1=(0.0, 0.5))),
    (on(11.436), 'tenant', dict(name='T3 ECU, the night cracks',          key='lathe', c0=38.13 + (on(11.436) - 11.625), cam0=dict(z=2.8, cx=980, cy=760), cam1=dict(z=3.3, cx=960, cy=760), fz=(1.1, 1.1), crack=(0.3, 1.0), cont=True)),
    (SL[0],      'foot',   dict(name='SLAM 1: lathe contact; the night shatters', key='lathe', c0=38.13 + (SL[0] - 11.625), z=(1.1, 1.2), p0=(0, 0), p1=(0.1, -0.1), slam=0, shatter=True, cont=True)),
    (on(12.365), 'foot',   dict(name='F sand moulds',                     key='sand', c0=8.0, z=(1.1, 1.22), p0=(-0.4, 0.2), p1=(0.3, 0.0))),
    (on(14.118), 'foot',   dict(name='F a hand in the mould',             key='slap', c0=1.0, z=(1.2, 1.08), p0=(0.0, -0.3), p1=(0.0, 0.3))),
    (on(15.720), 'foot',   dict(name='F pour again',                      key='pour', c0=3.6, z=(1.3, 1.45), p0=(0.6, 0.2), p1=(0.7, 0.1))),
    (on(16.672), 'card',   dict(name='C the time card (one stamp)',       rows=1, rip=False, cam0=dict(z=1.0, cx=700, cy=900, rot=-0.12, ox=0, oy=0), cam1=dict(z=1.85, cx=1000, cy=700, rot=-0.05, ox=0, oy=0))),
    (SL[1],      'foot',   dict(name='SLAM 2: sparks',                    key='spring', c0=12.19 + (SL[1] - 19.25), z=(1.05, 1.2), p0=(0.2, 0.0), p1=(0.0, 0.2), slam=1)),
    (on(20.968), 'night',  dict(name='D1 you (gilt, still)',              cam0=dict(z=1.6, cx=1100, cy=760), cam1=dict(z=1.66, cx=1090, cy=760), gold=(0.9, 0.9))),
    (on(22.384), 'foot',   dict(name='D2 pour',                           key='pour', c0=1.6, z=(1.3, 1.4), p0=(0.2, 0.4), p1=(0.0, 0.3))),
    (on(23.371), 'night',  dict(name='D3 you, ECU',                       cam0=dict(z=2.2, cx=900, cy=720, rot=0.02), cam1=dict(z=2.32, cx=885, cy=712, rot=0.02), dof=True, gold=(0.95, 0.95))),
    (on(24.311), 'foot',   dict(name='D4 press',                          key='press', c0=8.6, z=(1.25, 1.35), p0=(0.0, 0.0), p1=(0.2, 0.1))),
    (on(24.776), 'night',  dict(name='D5 you, wide',                      cam0=dict(z=1.25, cx=1200, cy=760), cam1=dict(z=1.30, cx=1190, cy=760), gold=(0.85, 0.85))),
    (on(25.252), 'foot',   dict(name='D6 spring',                         key='spring', c0=6.0, z=(1.4, 1.5), p0=(0.0, 0.0), p1=(0.1, 0.0))),
    (on(25.414), 'tenant', dict(name='T4 the push: sparks inside you',     key='spring', c0=16.4, cam0=dict(z=1.5, cx=1100, cy=760), cam1=dict(z=3.4, cx=960, cy=750), fz=(1.1, 1.2), gold=(0.6, 0.2), crack=(0.0, 0.9))),
    (SL[2],      'card',   dict(name='SLAM 3: REST IN PEACE stamped',     rows=2, rip=True, cam0=dict(z=1.12, cx=760, cy=1080, rot=0.05, ox=0, oy=0), cam1=dict(z=1.22, cx=760, cy=1070, rot=0.045, ox=0, oy=0), slam=2)),
    (on(27.620), 'tenant', dict(name='HOLD: voice-free; you sleep, they work', key='liners', c0=0.9, cam0=dict(z=1.15, cx=1200, cy=750), cam1=dict(z=3.7, cx=1010, cy=770), fz=(1.3, 1.7), fp=(-0.6, 1.0), hold=True)),
    (SL[3],      'foot',   dict(name='SLAM 4: sand slapped; the night shatters; hard cut', key='slap', c0=8.92 + (SL[3] - 33.083), z=(1.05, 1.16), p0=(0, 0), p1=(0, 0.1), slam=3, shatter=True)),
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

_frozen = {}
def frozen_night(si):
    """The previous shot's last frame (the tenant/ECU night) frozen at the slam: what tears."""
    if si in _frozen:
        return _frozen[si]
    s = SEGS[si]; p = SEGS[si - 1]
    t = s['t0'] - 1e-3
    rgb, keep, center = render_tenant(p, t, want_keep=True)
    _frozen[si] = (rgb, keep, center)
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
    ten = grade_sodium(g, 1.05)
    gold = lerp(*s.get('gold', (0, 0)), x)
    tear = 0.15 + (0.25 * x if s.get('hold') else 0.0)
    img, hole = night(t, cam, gold=gold, tenant=ten, tear_amt=tear)
    (hx2, hy2), _ = to_screen(cam, HCX - 150, HCY - 10)
    if 'crack' in s:
        a = lerp(*s['crack'], x) ** 1.5
        img = img + crack_glow(('v', s['i'] + 1), (hx2, hy2), a) * (1 - hole[..., None])
    if s.get('hold'):
        k = sm((t - 31.2) / (SL[3] - 31.2))           # last 1.8 s before slam 4: the seams start to glow
        if k > 0:
            img = img + crack_glow(('v', s['i'] + 1), (hx2, hy2), 0.9 * k) * (1 - hole[..., None])
    if want_keep:
        return img, 1 - hole, (hx2, hy2)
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
        (fx, fy), _ = to_screen(cam, 760, 700)
        bl = np.asarray(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)), np.float32) / 255
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        k = np.clip(np.hypot(xx - fx, yy - fy) / 520 - 0.15, 0, 1)[..., None]
        img = np.clip(img, 0, 1) * (1 - k) + bl * k
    if s['i'] == 0:
        img = img * sm(t / 0.9)                     # up from black on the first line
    return img

def render_card(s, t):
    x = (t - s['t0']) / max(1e-6, s['t1'] - s['t0'])
    cam = lerpcam(s['cam0'], s['cam1'], 0.3 * x + 0.7 * sm(x))
    hx, hy = handheld(t, 1.5)
    sx, sy, k = shake(t) if s.get('slam') is not None else (0, 0, 0)
    cam['ox'] = hx + sx; cam['oy'] = hy + sy
    rip = s['rip']
    if rip:   # the stamp: lands on the slam frame with a 2-frame overshoot
        dt = t - s['t0']
        cam['z'] *= 1 + 0.10 * math.exp(-dt / 0.06)
    return card_view(t, cam, s['rows'], rip, t)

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
        img = grade_sodium(g, gain * (1 + 0.5 * k))
        if s.get('shatter'):
            dt = t - s['t0']
            rgb, keep, center = frozen_night(s['i'])
            if dt < 1.6:
                img = shatter(img, rgb, keep, ('v', s['i']), center, dt, power=1.0 if s['slam'] == 0 else 1.25)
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
    card_texture(1, False); card_texture(2, True)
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
