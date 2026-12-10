"""Film 11 "The Oracle's Empty Plate" -- REEL.

One continuous passage of the master, 54.532 -> 98.840 s (song time), 1280x720, 24 fps,
the unaltered master excerpt muxed by sweep/harness.write_reel.

    python3 11-empty-plate/reel/reel.py            # render reel.mp4
    python3 11-empty-plate/reel/reel.py --onsets   # print the measured onsets used for the cuts

Lineages fused (see REEL.md):
  * ALL:084 Pickpocket / IOW:S215 / ALL:061  (LOOKS.md Look D, "Conservation Receipt"):
    the dinner on the owner's plate is built, particle by particle, from the moving pixels of the
    workers' own footage; their frames are eaten away as the pixels leave; the meal is then taken.
  * IOW:S241 The Imagetext: the lyric of record "steak" / "stake" set as type that IS the image
    (the letters are mattes full of moving meat, then of moving paper; the E and A physically swap).
  * IOW:S097 Builders' language-game (strength 3): every labour noun in the verse brings its own
    archival action on its measured onset (cattle! cut! dinner!), the owner's word brings nothing.
Everything archival is a candidate, rights unchecked (footage.py / REEL.md list the sources).
"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

REEL = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(REEL))
sys.path.insert(0, REEL); sys.path.insert(0, f"{ROOT}/sweep")
import footage as F

W, H, FPS = 1280, 720, 24
T0, T1 = 54.532, 98.840          # song time; T0 = measured onset (strength 0.83), T1 = ASR onset of "There's"
NF = int(round((T1 - T0) * FPS))
RNG = np.random.default_rng(1111)
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"

# ---------------------------------------------------------------- measured onsets (librosa)
def measure_onsets():
    import librosa
    y, sr = librosa.load(f"{ROOT}/.masters/11.ogg", sr=22050, mono=True)
    hop = 256
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units="time")
    st = env[librosa.time_to_frames(on, sr=sr, hop_length=hop)] / np.percentile(env, 99.5)
    return [(round(float(t), 3), round(float(s), 2)) for t, s in zip(on, st) if T0 - 0.1 < t < T1 and s > 0.45]

# Onsets measured with measure_onsets() (hop 256 @ 22.05 kHz, strength normalised to the 99.5th pct).
# Strong ones (>= 0.9) get an exposure accent; cuts below are quoted against this list in REEL.md.
ACCENTS = [55.322, 55.728, 56.111, 58.526, 58.932, 60.128, 60.929, 62.926, 77.729, 79.331, 80.922,
           81.328, 84.532, 85.333, 85.728, 86.529, 89.722, 90.535, 96.932, 98.534]
BEATS = [b for b in __import__("json").load(open(f"{ROOT}/src/beatgrids.json"))["11"]["beat_times"]]

# ---------------------------------------------------------------- shot list (song time)
# (start, kind, clip, src_in_s, dict(options)). Cut times are measured onsets unless marked (ASR word).
S = [
 (54.532, "clip", "7912fddc", 2.4, dict(z=(1.06, 1.16), f=(0.5, 0.55))),      # hand lays a sheet on the press
 (55.322, "clip", "f679a020", 0.3, dict(z=(1.15, 1.05), f=(0.5, 0.6))),       # paper rollers
 (56.111, "clip", "0d0d4367", 0.4, dict(z=(1.10, 1.22), f=(0.42, 0.45))),     # the paper web ("appreciation")
 (57.725, "clip", "b54ab607", 0.5, dict(z=(1.05, 1.15), f=(0.5, 0.4))),       # rollers
 (58.526, "word", None, 0, {}),                                               # STEAK ... STAKE
 (64.134, "clip", "f679a020", 2.6, dict(z=(1.05, 1.18), f=(0.4, 0.5))),       # "Thinkin' the paper..."
 (65.562, "clip", "b3faac42", 0.3, dict(z=(1.18, 1.05), f=(0.5, 0.45))),      # printed sheets: "...made the dinner"
 (67.187, "clip", "fbcce2c6", 0.2, dict(z=(1.04, 1.12), f=(0.5, 0.55))),      # farmer raised the cattle
 (68.127, "clip", "fbcce2c6", 5.5, dict(z=(1.10, 1.18), f=(0.55, 0.6))),
 (68.940, "clip", "3cd1694d", 0.2, dict(z=(1.08, 1.16), f=(0.5, 0.6))),       # butcher
 (69.567, "clip", "cdf5aba3", 5.0, dict(z=(1.12, 1.22), f=(0.45, 0.55))),     # made the cut
 (69.980, "clip", "3a4a1687", 1.6, dict(z=(1.04, 1.14), f=(0.6, 0.45))),      # chef (ASR word "The" 69.98)
 (71.343, "clip", "0d82cf5a", 1.4, dict(z=(1.06, 1.14), f=(0.5, 0.5))),       # dinner
 (72.200, "clip", "602ca4fe", 0.0, dict(z=(1.04, 1.12), f=(0.4, 0.5))),       # "...the hut" (ASR word 72.2)
 (73.140, "clip", "3cd1694d", 5.6, dict(z=(1.20, 1.30), f=(0.5, 0.62))),      # everybody had a hand (ASR 73.14)
 (73.735, "clip", "5c79cd36", 1.2, dict(z=(1.05, 1.15), f=(0.5, 0.5))),
 (74.480, "clip", "041452d6", 0.3, dict(z=(1.05, 1.14), f=(0.5, 0.55))),      # "hand" (ASR 74.48)
 (75.326, "clip", "7912fddc", 0.2, dict(z=(1.10, 1.20), f=(0.5, 0.6))),
 (76.240, "clip", "1ace8e88", 0.0, dict(z=(1.30, 1.40), f=(0.42, 0.72))),     # a hand brings an empty plate (cue 76.24)
 (77.729, "plate", None, 0, {}),                                              # the relay onto the plate; taken at 80.12
 (81.180, "clip", "7209ec0c", 0.0, dict(z=(1.00, 1.14), f=(0.5, 0.5), loop=True)),   # same little house (ASR 81.18)
 (83.440, "clip", "48f33c49", 16.4, dict(z=(1.02, 1.18), f=(0.5, 0.5), loop=True)),  # same little drink (ASR 83.44)
 (84.780, "clip", "0ac92e3c", 0.4, dict(z=(1.16, 1.02), f=(0.45, 0.5), loop=True)),  # same little lifestyle (ASR 84.78)
 (86.529, "clip", "7209ec0c", 1.0, dict(z=(1.10, 1.25), f=(0.5, 0.5), ht=(5, 9))),    # "...what they want you to think"
 (87.330, "clip", "48f33c49", 20.5, dict(z=(1.05, 1.18), f=(0.5, 0.5), ht=(7, 11))),
 (88.932, "clip", "0ac92e3c", 1.0, dict(z=(1.15, 1.30), f=(0.45, 0.5), ht=(9, 14))),
 (89.722, "clip", "c4d7380f", 0.2, dict(z=(1.06, 1.16), f=(0.45, 0.6))),       # eating breakfast
 (90.535, "clip", "5c79cd36", 6.3, dict(z=(1.05, 1.15), f=(0.5, 0.5))),
 (91.730, "clip", "041452d6", 1.0, dict(z=(1.14, 1.04), f=(0.5, 0.5))),
 (92.926, "clip", "b3faac42", 3.0, dict(z=(1.05, 1.16), f=(0.5, 0.45))),       # "that's not humility"
 (94.923, "clip", "90f58860", 0.3, dict(z=(1.10, 1.55), f=(0.24, 0.5))),       # the billboard: advertising
 (96.932, "clip", "90f58860", 2.309, dict(z=(1.55, 1.85), f=(0.24, 0.5), ht=(6, 10))),  # campaign -> print
 (98.128, "clip", "f679a020", 7.0, dict(z=(1.05, 1.12), f=(0.5, 0.5))),        # paper
]

def shot_at(t):
    k = max(i for i, s in enumerate(S) if s[0] <= t + 1e-6)
    s = S[k]; end = S[k + 1][0] if k + 1 < len(S) else T1
    return k, s, end

# ---------------------------------------------------------------- image helpers
def place(src, z, fx, fy, drift=(0, 0)):
    """src (360x640) -> 1280x720, zoom z about focus (fx, fy) in [0,1], one cubic resample."""
    sh, sw = src.shape[:2]
    s = (W / sw) * z
    cx, cy = fx * sw, fy * sh
    # keep the frame covered
    cx = min(max(cx, W / s / 2), sw - W / s / 2); cy = min(max(cy, H / s / 2), sh - H / s / 2)
    M = np.float32([[s, 0, W / 2 - s * cx + drift[0]], [0, s, H / 2 - s * cy + drift[1]]])
    return cv2.warpAffine(np.ascontiguousarray(src), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def sharpen(img, a=0.45):
    b = cv2.GaussianBlur(img, (0, 0), 2.2)
    return cv2.addWeighted(img, 1 + a, b, -a, 0)

def clipframe(cid, src_t):
    a = F.load(cid); i = int(round(src_t * FPS))
    i = i % (2 * len(a) - 2) if len(a) > 1 else 0          # ping-pong if ever past the end
    if i >= len(a): i = 2 * len(a) - 2 - i
    return np.asarray(a[i])

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

_HT = {}
def halftone(img, cell, mix=1.0):
    """Mono halftone on newsprint: dot area ~ darkness. Diegetic print matter, no text."""
    cell = round(cell * 2) / 2
    if cell not in _HT:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        c, s = math.cos(math.radians(45)), math.sin(math.radians(45))
        u, v = (x * c + y * s) / cell, (-x * s + y * c) / cell
        d = np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5)
        _HT[cell] = d
    d = _HT[cell]
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), (0, 0), cell * 0.45).astype(np.float32) / 255
    g = np.clip((g - 0.08) / 0.84, 0, 1)
    r = 0.74 * np.sqrt(1 - g)
    ink = np.clip((r - d) * cell / 1.2 + 0.5, 0, 1)[..., None]
    paper = np.array([228, 219, 198], np.float32); inkc = np.array([30, 24, 22], np.float32)
    out = paper * (1 - ink) + inkc * ink
    return (img.astype(np.float32) * (1 - mix) + out * mix).astype(np.uint8)

# ---------------------------------------------------------------- STEAK / STAKE (lyric of record as image)
_FONT = ImageFont.truetype(FONT, 330)
def letter_layout(word):
    xs, x = [], 0
    for ch in word:
        w = _FONT.getlength(ch); xs.append(x); x += w + 6
    tot = x - 6
    return [(ch, (W - tot) / 2 + xx) for ch, xx in zip(word, xs)]
L_STEAK, L_STAKE = letter_layout("STEAK"), letter_layout("STAKE")
_bb = _FONT.getbbox("STEAK"); GLY_TOP, GLY_BOT = _bb[1], _bb[3]     # ink extent inside the 420-px glyph tile
_GLYPH = {}
def glyph(ch):
    if ch not in _GLYPH:
        w = int(_FONT.getlength(ch)) + 20
        im = Image.new("L", (w, 420), 0); ImageDraw.Draw(im).text((10, 0), ch, font=_FONT, fill=255)
        _GLYPH[ch] = np.asarray(im)
    return _GLYPH[ch]

def word_frame(t):
    t_swap = 63.20                                   # ASR word onset of the second "steak/stake"
    pulse = sum(math.exp(-(t - a) / 0.12) for a in ACCENTS if 0 <= t - a < 0.6)
    # fill footage: meat in the pan, then the butcher's steak on the board (cdf5aba3) on the second "Everybody relax" (60.44 cue),
    # then running paper once the letters have become STAKE
    if t < 60.44: fill = clipframe("0d82cf5a", 0.2 + (t - 58.526))
    elif t < t_swap + 0.35: fill = clipframe("cdf5aba3", 5.3 + (t - 60.44))
    else: fill = clipframe("f679a020", 7.0 + (t - t_swap))
    z = 1.05 + 0.05 * (t - 58.526) / 5.6
    if 60.44 <= t < t_swap + 0.35: fill = place(fill, z + 0.25, 0.42, 0.5)    # the butcher's steak on the board
    else: fill = place(fill, z, 0.5, 0.5)
    lo, hi = np.percentile(fill, [2, 99.0]); hi = max(hi, lo + 40)
    fill = np.clip(10 + (fill.astype(np.float32) - lo) * 238 / (hi - lo), 0, 255).astype(np.uint8)
    bg = cv2.GaussianBlur(fill, (0, 0), 7).astype(np.float32) * 0.34
    mask = np.zeros((H, W), np.float32)
    p = ease((t - t_swap) / 0.42)
    order = {"S": 0, "T": 1, "E": 2, "A": 3, "K": 4}
    tgt = {"S": 0, "T": 1, "A": 2, "K": 3, "E": 4}
    scale = 1.0 + 0.025 * pulse + 0.012 * (t - 58.526)
    for ch in "STEAK":
        x0 = L_STEAK[order[ch]][1]; x1 = L_STAKE[tgt[ch]][1]
        x = x0 + (x1 - x0) * p
        lift = -150 * math.sin(math.pi * p) if ch == "E" else 40 * math.sin(math.pi * p) if ch in "AK" else 0
        g = glyph(ch).astype(np.float32) / 255
        gh, gw = g.shape
        if scale != 1:
            g = cv2.resize(g, (int(gw * scale), int(gh * scale)), interpolation=cv2.INTER_LINEAR); gh, gw = g.shape
        cx = (x - W / 2) * scale + W / 2
        X, Y = int(cx - 10 * scale), int(H / 2 - (GLY_TOP + GLY_BOT) / 2 * scale + lift)
        xa, ya, xb, yb = max(X, 0), max(Y, 0), min(X + gw, W), min(Y + gh, H)
        if xb > xa and yb > ya:
            mask[ya:yb, xa:xb] = np.maximum(mask[ya:yb, xa:xb], g[ya - Y:yb - Y, xa - X:xb - X])
    shadow = cv2.GaussianBlur(mask, (0, 0), 14)[..., None]
    m = mask[..., None]
    edge = np.clip(cv2.dilate(mask, np.ones((5, 5), np.uint8)) - mask, 0, 1)[..., None]   # a lit paper-cut edge
    out = bg * (1 - m) * (1 - 0.55 * shadow) + fill.astype(np.float32) * 1.1 * m
    out = out * (1 - 0.55 * edge) + np.array([235, 222, 196], np.float32) * 0.55 * edge
    return np.clip(out, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- THE PLATE (Look D, full frame)
PL_T0, PL_TAKE = 77.729, 80.120          # measured onsets: 77.729 (1.45, "the richest"), 80.120 (0.79, "brought")
PCX, PCY, PRX, PRY = 640, 395, 360, 262
STEP = 6
BANDS = [("fbcce2c6", 1.0), ("3cd1694d", 2.3), ("3a4a1687", 3.0)]   # farmer | butcher | chef

def band_frame(t):
    """Three full-height bands of moving workers' footage, side by side, full frame."""
    out = np.zeros((H, W, 3), np.uint8); bw = W // 3
    for k, (cid, s0) in enumerate(BANDS):
        f = clipframe(cid, s0 + (t - 76.24))
        big = cv2.resize(f, (1280, 720), interpolation=cv2.INTER_CUBIC)
        x0 = (1280 - bw) // 2 + (k - 1) * 120
        out[:, k * bw:(k + 1) * bw] = big[:, x0:x0 + bw]
    out[:, 3 * bw:] = out[:, 3 * bw - 1:3 * bw]
    return out

def table_and_plate(t):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    lx = 380 + 60 * math.sin(t * 0.7)
    light = np.exp(-(((x - lx) / 900) ** 2 + ((y - 120) / 700) ** 2))
    grain = TABLE_NOISE
    base = (np.array([46, 30, 20], np.float32) * (0.45 + 0.9 * light[..., None])) * (0.85 + 0.3 * grain[..., None])
    e = ((x - PCX) / PRX) ** 2 + ((y - PCY) / PRY) ** 2
    es = ((x - PCX - 18) / (PRX * 1.02)) ** 2 + ((y - PCY - 26) / (PRY * 1.02)) ** 2
    shadow = np.clip(1.15 - es, 0, 1) ** 0.6
    base *= (1 - 0.55 * shadow[..., None])
    rim = (e < 1.0) & (e >= 0.62)
    well = e < 0.62
    plate = np.zeros_like(base)
    shade = (0.78 + 0.28 * light)[..., None]
    plate_c = np.array([232, 228, 218], np.float32)
    rimshade = 1 - 0.18 * np.clip((y - PCY) / PRY, -1, 1)[..., None]
    wellshade = 0.86 + 0.14 * np.clip(-(y - PCY) / PRY, -1, 1)[..., None]
    out = base.copy()
    out[rim] = (plate_c * shade * rimshade)[rim]
    out[well] = (plate_c * shade * wellshade * 0.97)[well]
    ring = np.abs(e - 0.62) < 0.012
    out[ring] *= 0.86
    return np.clip(out, 0, 255)

class Relay:
    """Every 6x6 block of the workers' bands is one particle. It keeps playing in place until its launch,
    then flies (arc) to a place on the plate chosen by luminance rank against a real meat frame,
    so the dinner is assembled from the workers' own moving pixels in their own colours."""
    def __init__(self):
        gy, gx = np.mgrid[STEP // 2:H:STEP, STEP // 2:W:STEP]
        self.x0, self.y0 = gx.ravel().astype(np.float32), gy.ravel().astype(np.float32)
        n = self.n = len(self.x0)
        d = np.hypot((self.x0 - PCX) / PRX, (self.y0 - PCY) / PRY)
        order = d + RNG.normal(0, 0.18, n)
        r = np.argsort(np.argsort(order)) / n
        self.launch = PL_T0 + 0.05 + 1.95 * r                       # all gone by 79.73 s
        self.fly = 0.42 + 0.25 * RNG.random(n)
        ref = band_frame(PL_T0)
        self.col0 = ref[self.y0.astype(int), self.x0.astype(int)].astype(np.float32)
        lum = self.col0 @ np.array([0.3, 0.59, 0.11])
        # target: the meal -- an irregular blob inside the plate well, textured by a real cut of meat
        meat = clipframe("3cd1694d", 2.3)[60:330, 120:520]
        bw_, bh_ = 470, 330
        meat = cv2.resize(meat, (bw_, bh_)).astype(np.float32) @ np.array([0.3, 0.59, 0.11])
        ty, tx = np.mgrid[0:bh_:2.1, 0:bw_:2.1]
        tx, ty = tx.ravel(), ty.ravel()
        ang = np.arctan2(ty - bh_ / 2, tx - bw_ / 2)
        rad = np.hypot((tx - bw_ / 2) / (bw_ / 2), (ty - bh_ / 2) / (bh_ / 2))
        edge = 0.88 + 0.08 * np.sin(3 * ang + 0.6) + 0.05 * np.sin(5 * ang + 2.0)
        keep = rad < edge
        tx, ty = tx[keep], ty[keep]
        tl = meat[ty.astype(int).clip(0, bh_ - 1), tx.astype(int).clip(0, bw_ - 1)]
        # pile: if fewer places than particles, reuse places (stacked); else take the central ones
        idx = np.argsort(np.hypot(tx - bw_ / 2, ty - bh_ / 2))
        if len(idx) >= n: idx = idx[:n]
        else: idx = np.resize(idx, n)
        tx, ty, tl = tx[idx], ty[idx], tl[idx]
        a = np.argsort(lum); b = np.argsort(tl)
        self.tx = np.empty(n, np.float32); self.ty = np.empty(n, np.float32)
        self.tx[a] = tx[b] + PCX - bw_ / 2 - 10; self.ty[a] = ty[b] + PCY - bh_ / 2 - 8
        self.bx = (self.x0 // STEP).astype(int); self.by = (self.y0 // STEP).astype(int)

    def frame(self, t):
        bands = band_frame(t)
        out = table_and_plate(t)
        # holes: band blocks whose particle has launched reveal the table and the plate beneath
        vis = np.zeros((H // STEP, W // STEP + 1), bool)
        vis[self.by, self.bx] = t < self.launch
        m = np.repeat(np.repeat(vis, STEP, 0), STEP, 1)[:H, :W]
        out[m] = bands[m]
        # particle colour: sampled live from the footage at its home until launch, then carried
        live = bands[self.y0.astype(int), self.x0.astype(int)].astype(np.float32)
        u = np.clip((t - self.launch) / self.fly, 0, 1)
        flying = (t >= self.launch)
        ue = u * u * (3 - 2 * u)
        px = self.x0 + (self.tx - self.x0) * ue
        py = self.y0 + (self.ty - self.y0) * ue - 160 * np.sin(np.pi * u) * (0.5 + 0.5 * (self.y0 / H))
        if t >= PL_TAKE:                                     # the meal is taken, up and out of frame
            k = (t - PL_TAKE) / 0.30
            dx, dy = 1500 * k ** 2.2, -900 * k ** 2.2
            px = px + dx; py = py + dy
        col = np.where(flying[:, None], self.col0, live)
        sel = flying
        xs, ys = px[sel].astype(int), py[sel].astype(int); cs = col[sel]
        # draw: landed grains small, flying grains a bit larger
        sz = np.where(u[sel] >= 1, 3, 4)
        for oy in range(4):
            for ox in range(4):
                ok = (ox < sz) & (oy < sz)
                xx, yy = xs + ox, ys + oy
                ok &= (xx >= 0) & (xx < W) & (yy >= 0) & (yy < H)
                out[yy[ok], xx[ok]] = cs[ok]
        if t >= PL_TAKE and t < PL_TAKE + 0.4:              # motion smear of the taking
            k = (t - PL_TAKE) / 0.30
            out = out * 0.85 + np.roll(np.roll(out, -int(40 * k), 1), int(24 * k), 0) * 0.15
        # slow push on the whole tableau
        z = 1.0 + 0.05 * (t - PL_T0) / 3.45
        Mz = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]])
        return cv2.warpAffine(np.clip(out, 0, 255).astype(np.uint8), Mz, (W, H), flags=cv2.INTER_LINEAR)

TABLE_NOISE = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 3)
TABLE_NOISE = cv2.resize(cv2.GaussianBlur(np.random.default_rng(8).normal(0, 1, (H, W // 8)).astype(np.float32), (0, 0), 1.5), (W, H)) * 0.6 + TABLE_NOISE * 0.4
TABLE_NOISE = (TABLE_NOISE - TABLE_NOISE.min()) / (np.ptp(TABLE_NOISE) + 1e-6)

# ---------------------------------------------------------------- clip shots
_LV = {}
def levels(img, s):
    """Per-shot exposure: stretch the shot's own 1st..99.5th percentile (measured once, on its first frame)."""
    key = (s[0], s[2])
    if key not in _LV:
        lo, hi = np.percentile(img, [1, 99.5])
        _LV[key] = (lo, max(hi, lo + 40))
    lo, hi = _LV[key]
    g = 8 + (img.astype(np.float32) - lo) * (240 - 8) / (hi - lo)
    return np.clip(g, 0, 255).astype(np.uint8)

def loop_local(t, start):
    """'same little ...': the shot returns to its first frame on every second measured beat."""
    resets = [start] + [b for b in BEATS[1::2] if start + 0.3 < b <= t]
    return t - max(r for r in resets if r <= t)

def clip_frame(t, s, end):
    st, _, cid, s_in, o = s
    dur = end - st; x = (t - st) / dur
    local = loop_local(t, st) if o.get("loop") else (t - st)
    f = clipframe(cid, s_in + local)
    z0, z1 = o.get("z", (1.04, 1.12)); fx, fy = o.get("f", (0.5, 0.5))
    z = z0 + (z1 - z0) * (min(local / 0.8, 1.0) if o.get("loop") else x)
    img = place(f, z, fx, fy)
    img = levels(img, s)
    img = sharpen(img)
    if "ht" in o:
        c0, c1 = o["ht"]; mix = min(1.0, 0.35 + 1.4 * x)
        img = halftone(img, c0 + (c1 - c0) * x, mix)
    return img

# ---------------------------------------------------------------- post
GRAIN = [cv2.GaussianBlur(np.random.default_rng(100 + i).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8) * 1.6 for i in range(6)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.28 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3)[..., None]

def post(img, t, i):
    f = img.astype(np.float32)
    acc = sum(math.exp(-(t - a) / 0.09) for a in ACCENTS if 0 <= t - a < 0.4)
    f = f * (1 + 0.16 * acc) + 10 * acc
    g = GRAIN[i % 6][..., None] * 3.2
    f = f * VIG + g
    # gate weave
    dx, dy = 1.2 * math.sin(i * 1.7), 1.0 * math.sin(i * 2.3 + 1)
    out = np.clip(f, 0, 255).astype(np.uint8)
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT)

RELAY = None
def frame(i):
    global RELAY
    t = T0 + i / FPS
    k, s, end = shot_at(t)
    if s[1] == "clip": img = clip_frame(t, s, end)
    elif s[1] == "word": img = word_frame(t)
    else:
        if RELAY is None: RELAY = Relay()
        img = RELAY.frame(t)
    return post(img, t, i)

def frames():
    for i in range(NF):
        if i % 96 == 0: print(f"frame {i}/{NF}", flush=True)
        yield frame(i)

if __name__ == "__main__":
    if "--onsets" in sys.argv:
        for t, s in measure_onsets(): print(t, s)
        sys.exit()
    if "--stills" in sys.argv:          # quick check of chosen song times
        for ts in sys.argv[2:]:
            i = int(round((float(ts) - T0) * FPS)); Image.fromarray(frame(i)).save(f"{REEL}/out/still-{ts}.jpg", quality=88)
        sys.exit()
    import harness
    out = f"{REEL}/out/reel.mp4"
    harness.write_reel(frames(), out, "11", T0, T1 - T0, fps=FPS, w=W, h=H)
    print(out, os.path.getsize(out) / 1e6, "MB")
