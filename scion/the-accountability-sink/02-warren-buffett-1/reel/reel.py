"""Film 02 "Warren Buffett (1)" -- REEL: 157.965 s -> 214.738 s (the master's hard cut), 56.77 s.

Fusion of three lineages from looks/LOOKS.md, chosen for picture, not diagram:
  * MESA:M3 griot parade  -> real 1941 Kodachrome Mardi Gras parade (Krewe of Rex, Canal Street) and
    returning shots; on strong onsets the shot jumps back ~0.5 s and re-tells the gesture.
  * Look B "Pixel Tithe"  -> on every other measured beat from 162.725 s a token-sized rectangle is cut out
    of the moving picture. The hole is pinned to the image (it rides the push and leaves with the shot);
    the cut pixels fly, on screen and unbroken, to a paper camel in the corner and stick there. The camel
    starts as blank paper and is assembled from the parade's own pixels: the debt accumulates in the camel.
    In the instrumental the camel appears for real: camel silhouettes whose bodies are filled with the parade.
  * TITLE_AFTER_BASS paper -> the ending is one Bass-style paper cut that fills the frame: a needle, the
    parade-camel physically half through its eye; eye and camel grow on each measured onset; hard cut on
    the master's last sample.

All cut/accent times are librosa onsets measured from .masters/02.ogg (see measure()).
Archive: Prelinger public-domain dedications only; rights check in ../source-ledger.json.
Run: python3 -I reel.py  (from anywhere);  python3 -I reel.py 170 195  for stills.
"""
import os, sys, subprocess, json
import numpy as np
import cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
sys.path.insert(0, os.path.join(ROOT, "sweep"))
sys.path.insert(0, os.path.join(FILM, "src"))
import harness                                      # noqa: E402  write_reel()
from common import deckle                           # noqa: E402  paper edge helper from the look tests

CL = os.path.join(HERE, "clips")
W, H, FPS = 1280, 720, 24
T0 = 157.965                                         # section boundary (beatgrids.json sections[5].t0)
T1 = 214.738                                         # master duration = hard cut
DUR = T1 - T0
NF = int(np.ceil(DUR * FPS))
PAPER = np.array([241, 233, 214], np.float32)
GRID = json.load(open(os.path.join(ROOT, "src", "beatgrids.json")))["02"]
BEATS = np.array(GRID["beat_times"])


def measure():
    """librosa onsets in the passage (hop 256). Returns [(t, strength/max)]."""
    import librosa
    y, sr = librosa.load(os.path.join(ROOT, ".masters", "02.ogg"), sr=22050)
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
    fr = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=256)
    t = librosa.frames_to_time(fr, sr=sr, hop_length=256)
    s = env[fr] / env.max()
    m = (t >= T0 - 0.1) & (t <= T1)
    return [(round(float(a), 3), round(float(b), 2)) for a, b in zip(t[m], s[m])]


ONS = measure()
STRONG = [t for t, s in ONS if s >= 0.35]

# ------------------------------------------------------------------ shot list (cuts on measured onsets)
# (song_t_in, file, clip_t_in, speed, y_anchor 0..1, push, retell?, zoom)
# All sources are Prelinger Archives items carrying a public-domain dedication (see ../source-ledger.json):
#   Rex 1941 amateur film (Prelinger Home Movies), Wonderful World Part II (camelsil), Time for Coffee (ee6406de).
SHOTS = [
    # Content fix (2026-12-10): no float riders, masks or sculpted figures -- street crowds and abstract floats only.
    (157.965, "8bfdd568", 0.2, 1.0, 0.45, 0.10, False, 1.0),  # pink arch float over the Canal St crowd: "Renaissance prince"
    (160.740, "3ab00958", 0.2, 1.0, 0.40, 0.08, False, 1.0),  # onset .44  crowd, sailors, streamers
    (162.725, "7bc6e30c", 9.6, 1.0, 0.45, 0.08, False, 1.0),  # onset .42  balloon-and-pinwheel cart in the crowd; first tithe
    (165.175, "7bc6e30c", 13.0, 1.0, 0.45, 0.08, False, 1.0), # onset .32  Canal St, the palm and the crowd
    (169.111, "1c9b670c", 12.0, 1.0, 0.45, 0.10, True, 1.0),  # onset .37  the crowd and the brass band: "Michelangelo"
    (173.035, "4e207544", 0.0, 1.0, 0.45, 0.07, True, 1.0),   # onset .37  the crowd: "an annual meeting"
    (175.984, "3140091e", 0.5, 1.0, 0.50, 0.08, False, 1.0),  # onset .32  red flower float through the crowd
    (178.898, "CARAVAN_DARK", 13.0, 1.0, 0.18, 0.05, False, 2.4),  # onset .28  "Still doesn't fit": empty caravan
    (181.696, "CAMEL_DARK", 23.6, 1.0, 0.0, 0.05, False, 1.18),    # onset .35  the camel, still only shadow
    (183.612, "ee6406de", 0.0, 1.0, 0.50, 0.08, False, 1.0),  # onset .28  "most disciplined possessor": coins
    (185.435, "ee6406de", 2.2, 1.0, 0.45, 0.08, False, 1.1),  # onset .33
    (187.617, "ee6406de", 7.0, 1.0, 0.50, 0.08, False, 1.0),  # onset .32  "$100 billion and an ordinary little dresser"
    (188.743, "ee6406de", 9.0, 1.0, 0.50, 0.10, False, 1.0),  # onset .32  the tray tips: coins pour
    (191.901, "91ebc064", 1.0, 1.0, 0.50, 0.05, False, 1.0),  # onset .29  the parade again
    (193.004, "CAMEL", 20.6, 1.0, 0.0, 0.08, True, 1.18),     # onset .30  instrumental: the camel made of the parade
    (204.777, "CARAVAN", 12.2, 1.0, 0.18, 0.06, False, 2.4),  # onset .42  "your financial biography ... ending"
    (209.212, "NEEDLE", 0.0, 1.0, 0.0, 0.0, False, 1.0),      # onset .36  "increasing the size of the camel"
]
GAIN = {"7bc6e30c": 1.18, "1c9b670c": 1.25}                 # the darker Canal St crowd wides
SPECIAL = ("CAMEL", "CARAVAN", "CAMEL_DARK", "CARAVAN_DARK", "NEEDLE")

# ------------------------------------------------------------------ decoding
_cache = {}
SW, SH = 640, 480


def src(name):
    """Decode a 320x240 source. Deblock + temporal/spatial denoise BEFORE upscaling (the sources are heavily
    macroblocked; sharpening the upscale used to amplify the blocks)."""
    if name in _cache:
        return _cache[name]
    p = os.path.join(CL, name + ".mp4")
    vf = (f"fps={FPS},deblock=filter=strong:block=8:alpha=0.12:beta=0.07:gamma=0.06:delta=0.05,"
          f"hqdn3d=3:2:5:4,scale={SW}:{SH}:flags=lanczos")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3)
    _cache[name] = a
    return a


def frame_at(name, ct, pingpong=False):
    a = src(name)
    n = len(a)
    i = int(round(ct * FPS))
    if pingpong:
        i = i % (2 * n - 2)
        i = i if i < n else 2 * n - 2 - i
    return a[max(0, min(n - 1, i))]


def xform(u, y_anchor, push, zoom=1.0, w=SW, h=SH):
    """Scale + offset that cover 1280x720 with a w x h image, with a slow push (u in 0..1)."""
    s = max(W / w, H / h) * zoom * (1.0 + push * u)
    tx = -(w * s - W) * 0.5
    ty = -(h * s - H) * y_anchor
    return s, tx, ty


def place(img, u, y_anchor, push, drift_seed, zoom=1.0):
    h, w = img.shape[:2]
    s, tx, ty = xform(u, y_anchor, push, zoom, w, h)
    r = np.random.default_rng(drift_seed)
    tx += r.normal(0, 0.6); ty += r.normal(0, 0.6)     # gate weave
    M = np.float32([[s, 0, tx], [0, s, ty]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


GRAIN = [np.random.default_rng(k).normal(0, 1, (H // 2, W // 2)).astype(np.float32) for k in range(12)]
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.30 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4).astype(np.float32)[..., None]


def grade(f, k, warm=0.0, bw=False, gain=1.0):
    f = f.astype(np.float32) * gain
    if bw:
        L = f.mean(2, keepdims=True)
        f = L * np.array([1.06, 0.97, 0.84], np.float32)
    bl = cv2.GaussianBlur(f, (0, 0), 2.5)
    f = f + 0.28 * (f - bl)                                   # gentle: sources are denoised, not re-sharpened
    f = 255 * (1 / (1 + np.exp(-(f / 255 - 0.5) * 5.0)) - 0.076) / 0.848
    f *= np.array([1.0 + warm, 1.0 + warm * 0.25, 1.0 - warm], np.float32)
    fl = 1 + 0.03 * np.sin(k * 2.1) * np.cos(k * 0.7)          # projector flicker
    g = cv2.resize(GRAIN[k % 12], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    f = f * fl * VIG + g * 4
    return np.clip(f, 0, 255)


# ------------------------------------------------------------------ shots
def shot_at(t):
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t + 1e-9)
    t_end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else T1
    return i, SHOTS[i], t_end


def shot_u(i, t):
    ts = SHOTS[i][0]
    te = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else T1
    return (t - ts) / (te - ts)


# ------------------------------------------------------------------ the camel shape (from the real footage)
def _camel_shape():
    """The lone camel of Wonderful World (Part II) at 25.0 s, matted from the frame: the same animal the
    reel later fills with parade footage. Returns a float mask (h, w) cropped to the camel, head facing left."""
    a = frame_at("camelsil", 25.0)
    d = (a.astype(np.float32).mean(2) < 70).astype(np.uint8)
    rows = d.mean(1)
    gy = int(np.argmax(rows > 0.93))
    d[gy - 2:] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(d)
    best = max(range(1, n), key=lambda j: st[j, 4] if (st[j, 0] > 5 and st[j, 0] + st[j, 2] < SW - 5) else -1)
    x, y, w, h = st[best, :4]
    m = (lab[y:y + h, x:x + w] == best).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))   # drop the lead rope
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(m)
    m = (lab2 == 1 + int(np.argmax(st2[1:, 4]))).astype(np.float32)
    m = cv2.resize(m, (w * 4, h * 4), interpolation=cv2.INTER_CUBIC)
    m = cv2.GaussianBlur(m, (0, 0), 2.0)
    return np.clip((m - 0.5) * 3 + 0.5, 0, 1)


CAMEL_M = _camel_shape()
CMH, CMW = CAMEL_M.shape


def _slots(n_want):
    """Cells of a grid laid over the camel shape, legs first, hump last: where the tokens stick."""
    for c in range(60, 8, -2):
        cells = []
        for y0 in range(0, CMH - c // 2, c):
            for x0 in range(0, CMW - c // 2, c):
                cov = CAMEL_M[y0:y0 + c, x0:x0 + c].mean()
                if cov > 0.45:
                    cells.append((y0, x0, cov))
        if len(cells) >= n_want:
            cells.sort(key=lambda q: -q[2])
            cells = cells[:n_want]
            cells.sort(key=lambda q: (-q[0], q[1]))
            return [(x0 / CMW, y0 / CMH, (x0 + c) / CMW, (y0 + c) / CMH) for y0, x0, _ in cells], c
    raise RuntimeError("no slots")


# ------------------------------------------------------------------ the tithe
def beats_between(a, b):
    return [float(t) for t in BEATS if a <= t < b]


TITHE_T = beats_between(162.72, 193.0)[::2]          # one token per half bar (31)
TW, TH = 52, 72
FLIGHT = 0.45                                        # < one beat (0.49 s); linear, Bass: no easing
SLOTS, SLOT_C = _slots(len(TITHE_T))
LEDGER_T0, LEDGER_T1 = 162.725, 193.004
# the ledger camel: bottom-right, feet on the frame's lower edge region, grows as it is paid
LC_RIGHT, LC_FOOT = 1236, 700


def ledger_geom(t):
    """Screen rect of the paper camel at time t: it grows with every token that has landed."""
    n = sum(1 for tc in TITHE_T if tc + FLIGHT <= t)
    landing = [tc for tc in TITHE_T if tc + FLIGHT <= t < tc + FLIGHT + 0.33]
    grow = 0.0
    if landing:                                         # linear 0.33 s growth step after each landing
        grow = 1 - (t - landing[-1] - FLIGHT) / 0.33
    cw = 190 + 230 * (n - grow) / len(TITHE_T)
    ch = cw * CMH / CMW
    sway = 2.0 * np.sin(t * 2 * np.pi / 0.978)           # walks on the half bar
    x1 = LC_RIGHT + sway
    return x1 - cw, LC_FOOT - ch + abs(sway) * 0.6, cw, ch, n


def slot_rect(j, geom):
    x0, y0, cw, ch, _ = geom
    a, b, c, d = SLOTS[j]
    return x0 + a * cw, y0 + b * ch, (c - a) * cw, (d - b) * ch


def _holes():
    r = np.random.default_rng(5)
    out = []
    for t in TITHE_T:
        i = shot_at(t)[0]
        prev = [(x, y) for tt, ii, x, y in out if ii == i]
        for _ in range(500):
            x = r.uniform(110, W - 110 - TW); y = r.uniform(80, H - 90 - TH)
            if x > 760 and y > 300:                       # keep clear of the ledger camel
                continue
            if all(abs(x - px) > TW + 40 or abs(y - py) > TH + 40 for px, py in prev):
                break
        out.append((t, i, x, y))
    return out


HOLES = _holes()            # (t_cut, shot index, x, y) -- x, y in screen coords at the moment of the cut


def hole_rect(h, t):
    """The hole is pinned to the image: map its screen rect at cut time through the shot's push to time t."""
    tc, i, x, y = h
    _, _, _, _, ya, push, _, zoom = SHOTS[i]
    s0, tx0, ty0 = xform(shot_u(i, tc), ya, push, zoom)
    s1, tx1, ty1 = xform(shot_u(i, t), ya, push, zoom)
    qx, qy = (x - tx0) / s0, (y - ty0) / s0
    k = s1 / s0
    return qx * s1 + tx1, qy * s1 + ty1, TW * k, TH * k


HOLE_POLY = {}


def hole_mask(j, x, y, w, h):
    if j not in HOLE_POLY:
        HOLE_POLY[j] = deckle([(0, 0), (1, 0), (1, 1), (0, 1)], 0.025, j, step=0.12)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(x + px * w, y + py * h) for px, py in HOLE_POLY[j]], fill=255)
    return np.asarray(m, np.float32)[..., None] / 255.0


TOKENS = {}


def token(j):
    """The pixels taken by tithe j: the clean picture at the cut frame, under the hole."""
    if j not in TOKENS:
        tc = HOLES[j][0]
        k = int(np.ceil((tc - T0) * FPS - 1e-6))
        f = base(T0 + k / FPS, k)
        x, y, w, h = hole_rect(HOLES[j], T0 + k / FPS)
        x, y = int(round(x)), int(round(y))
        TOKENS[j] = f[y:y + TH, x:x + TW].copy()
    return TOKENS[j]


def paste_rect(out, img, x, y, w, h, alpha=None):
    w, h = max(2, int(round(w))), max(2, int(round(h)))
    x, y = int(round(x)), int(round(y))
    im = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    OH, OW = out.shape[:2]
    x0, x1 = max(0, x), min(OW, x + w); y0, y1 = max(0, y), min(OH, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = im[y0 - y:y1 - y, x0 - x:x1 - x]
    if alpha is None:
        out[y0:y1, x0:x1] = sub
    else:
        a = alpha[y0 - y:y1 - y, x0 - x:x1 - x]
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + sub * a


def apply_tithe(f, t):
    """Holes in the current shot (pinned to the image, at most 8), tokens in flight, and the ledger camel."""
    if not (LEDGER_T0 <= t < LEDGER_T1):
        return f
    out = f.copy()
    i_now = shot_at(t)[0]
    live = [j for j, h in enumerate(HOLES) if h[1] == i_now and h[0] <= t][-8:]
    if live:
        paper = np.zeros((H, W, 1), np.float32)
        for j in live:
            paper = np.maximum(paper, hole_mask(j, *hole_rect(HOLES[j], t)))
        shadow = cv2.GaussianBlur(np.roll(np.roll(paper, 4, 0), 3, 1)[..., 0], (0, 0), 3)[..., None]
        out = out * (1 - 0.45 * shadow * (1 - paper))
        out = out * (1 - paper) + paper * PAPER * (0.93 + 0.05 * np.sin(t * 9))
    # the ledger camel: cream paper, its slots covered with the parade pixels already paid in
    g = ledger_geom(t)
    x0, y0, cw, ch, n = g
    cwi, chi = int(round(cw)), int(round(ch))
    m = cv2.resize(CAMEL_M, (cwi, chi), interpolation=cv2.INTER_AREA)
    layer = np.empty((chi, cwi, 3), np.float32); layer[:] = PAPER * 0.96
    for j in range(n):
        sx, sy, sw, sh = slot_rect(j, (0, 0, cw, ch, n))
        e = 0.22 * sw                                      # tokens overlap like a collage
        tk = token(j).astype(np.float32)
        paste_rect(layer, tk, sx - e, sy - e * 1.3, sw + 2 * e, sh + 2.6 * e)
    xi, yi = int(round(x0)), int(round(y0))
    sh_m = np.zeros((H, W), np.float32)
    def put(dst, src_a, ox, oy):
        a0, a1 = max(0, ox), min(W, ox + cwi); b0, b1 = max(0, oy), min(H, oy + chi)
        dst[b0:b1, a0:a1] = np.maximum(dst[b0:b1, a0:a1], src_a[b0 - oy:b1 - oy, a0 - ox:a1 - ox])
    put(sh_m, m, xi + 7, yi + 9)
    sh_m = cv2.GaussianBlur(sh_m, (0, 0), 5)[..., None]
    out = out * (1 - 0.5 * sh_m)
    edge = np.clip(cv2.dilate(m, np.ones((5, 5), np.uint8)) , 0, 1)
    # a thin paper rim around the collage so the camel reads as one cut-out
    rim = np.zeros((H, W), np.float32); put(rim, edge, xi, yi); rim = rim[..., None]
    out = out * (1 - rim) + PAPER * 0.97 * rim
    body = np.zeros((H, W), np.float32); put(body, m, xi, yi); body = body[..., None]
    full = np.zeros((H, W, 3), np.float32)
    a0, a1 = max(0, xi), min(W, xi + cwi); b0, b1 = max(0, yi), min(H, yi + chi)
    full[b0:b1, a0:a1] = layer[b0 - yi:b1 - yi, a0 - xi:a1 - xi]
    out = out * (1 - body) + full * body
    # tokens in flight: from the hole, straight to their slot, shrinking on the way
    for j, h in enumerate(HOLES):
        tc = h[0]
        if tc <= t < tc + FLIGHT:
            u = (t - tc) / FLIGHT
            hx, hy, hw, hh = hole_rect(h, tc)
            gl = ledger_geom(tc + FLIGHT + 1e-3)
            sx, sy, sw, sh = slot_rect(j, gl)
            x = hx + (sx - hx) * u; y = hy + (sy - hy) * u
            w = hw + (sw - hw) * u; hgt = hh + (sh - hh) * u
            paste_rect(out, np.full((8, 8, 3), PAPER * 0.6, np.float32), x + 4, y + 6, w, hgt,
                       alpha=np.full((H, W, 1), 0.35, np.float32))           # its shadow
            paste_rect(out, token(j).astype(np.float32), x, y, w, hgt)
    return out


# ------------------------------------------------------------------ the camel made of the parade
# (clip, start, span): only windows checked frame by frame to hold crowds, streets and abstract floats --
# no float riders, masks or sculpted figures (content fix 2026-12-10; see REEL.md "Content fix").
FILLS = [("8bfdd568", 0.0, 3.5), ("7bc6e30c", 9.6, 2.4), ("3ab00958", 0.0, 3.3), ("7bc6e30c", 13.0, 3.5),
         ("4e207544", 0.0, 2.8), ("3140091e", 0.0, 6.5), ("91ebc064", 0.0, 2.3), ("1c9b670c", 12.0, 8.5)]


def parade_fill(t, k, fill_i):
    name, c0, span = FILLS[fill_i % len(FILLS)]
    q = t % (2 * span)
    q = q if q < span else 2 * span - q                        # ping-pong inside the checked window
    fill = place(frame_at(name, c0 + q), 0.5, 0.5, 0.1, k + 7)
    fill = grade(fill, k, warm=0.06)
    fl = fill.mean(2, keepdims=True)
    return np.clip(fl + 1.5 * (fill - fl), 0, 255)            # saturate the loot


def camel_frame(ct, t, k, fill_i, push_u, push, ya=0.0, zoom=1.18, filled=True):
    """Wonderful World (Part II) camel silhouettes, framed so the black ground sits off the bottom edge;
    every dark body above the horizon is filled with moving parade footage (or left as shadow)."""
    a = frame_at("camelsil", ct)
    base_ = place(a, push_u, ya, push, k, zoom)
    sky = grade(base_, k, warm=0.05, gain=1.04)
    if not filled:
        return sky
    L = base_.astype(np.float32).mean(2)
    body = cv2.GaussianBlur((L < 70).astype(np.float32), (0, 0), 1.2)[..., None]
    return sky * (1 - body) + parade_fill(t, k, fill_i) * body


# ------------------------------------------------------------------ the needle
NEEDLE_ON = [209.212, 209.676, 211.255, 212.126, 212.973]   # measured onsets


def _sky():
    a = frame_at("camelsil", 12.0).astype(np.float32)
    col = a[8:190].mean(1)                                   # the real dusk sky, row by row
    col = cv2.resize(col[None], (H, 1), interpolation=cv2.INTER_LINEAR)[0]
    return np.repeat(col[:, None, :], W, 1)


SKY = None


def needle_frame(t, k):
    global SKY
    if SKY is None:
        SKY = grade(_sky(), 0, warm=0.08, gain=1.08)
    d = t - NEEDLE_ON[0]
    steps = sum(1 for o in NEEDLE_ON if t >= o)
    last = max(o for o in NEEDLE_ON if t >= o)
    u = min(1.0, (t - last) / 0.33)                            # linear 0.33 s step per onset
    lv = (steps - 1) + u                                       # 0 .. 5 continuous, steps on the hits
    ew = 64 + 62 * lv + 4 * d                                  # eye width: widens on each onset
    eh = min(470, 200 + 46 * lv)
    sw = ew + 150 + 20 * lv                                    # the needle itself widens too
    # the camel grows with it ("increasing the size of the camel")
    cw = 700 * (1 + 0.06 * lv + 0.005 * d)
    ch = cw * CMH / CMW
    cx = W * 0.56 + 4 * np.sin(t * 1.3)
    ey = 305 + 3 * np.cos(t * 1.1)                             # eye centre height = camel's torso
    # camel: torso (hump) centred on the eye, half its body through; it inches forward (left)
    tor_x, tor_y = 0.58, 0.30                                  # torso centre in the camel's own box
    camx = cx - tor_x * cw - 6 * d - 4 * lv
    camy = ey - tor_y * ch
    # background: the dusk sky and, low, the parade crowd watching
    bg = SKY.copy()
    crowd = grade(place(frame_at("1c9b670c", 13.0 + d), d / 5.6, 0.6, 0.05, k), k, warm=0.15)
    band = np.clip((yy[..., None] - 520) / 120, 0, 1).astype(np.float32)
    bg = bg * (1 - 0.85 * band) + crowd * 0.55 * 0.85 * band
    # camel: paper cut filled with the parade
    cwi, chi = int(cw), int(ch)
    m = cv2.resize(CAMEL_M, (cwi, chi), interpolation=cv2.INTER_LINEAR)
    cm = np.zeros((H, W), np.float32)
    xi, yi = int(camx), int(camy)
    a0, a1 = max(0, xi), min(W, xi + cwi); b0, b1 = max(0, yi), min(H, yi + chi)
    cm[b0:b1, a0:a1] = m[b0 - yi:b1 - yi, a0 - xi:a1 - xi]
    rim = np.clip(cv2.dilate(cm, np.ones((7, 7), np.uint8)), 0, 1)[..., None]
    cm = cm[..., None]
    csh = cv2.GaussianBlur(np.roll(np.roll(rim[..., 0], 10, 0), 8, 1), (0, 0), 6)[..., None]
    fill = parade_fill(t, k, steps + 1)
    scene = bg * (1 - 0.45 * csh)
    scene = scene * (1 - rim) + PAPER * 0.95 * rim
    scene = scene * (1 - cm) + fill * cm
    # needle: a cream paper strip with a rounded head near the top, filling the frame's height
    top = ey - eh / 2 - 34 - sw * 0.5
    full = [(cx - sw / 2, top + sw / 2)] + \
           [(cx - sw / 2 * np.cos(a), top + sw / 2 - sw / 2 * np.sin(a)) for a in np.linspace(0, np.pi, 36)] + \
           [(cx + sw * 0.40, H + 60), (cx - sw * 0.40, H + 60)]
    poly = deckle(full, 1.8, 77, step=12)
    nm = Image.new("L", (W, H), 0); ImageDraw.Draw(nm).polygon(poly, fill=255)
    em = Image.new("L", (W, H), 0)
    ImageDraw.Draw(em).rounded_rectangle([cx - ew / 2, ey - eh / 2, cx + ew / 2, ey + eh / 2],
                                         radius=int(ew / 2), fill=255)
    nm = np.asarray(nm, np.float32)[..., None] / 255
    e = np.asarray(em, np.float32)[..., None] / 255
    needle = np.clip(nm - e, 0, 1)
    nsh = cv2.GaussianBlur(np.roll(np.roll(needle[..., 0], 12, 0), 10, 1), (0, 0), 7)[..., None]
    out = scene * (1 - 0.55 * nsh * (1 - needle))
    shade = (0.86 + 0.14 * np.clip(1 - np.abs(xx[..., None] - cx) / (sw / 2 + 1), 0, 1)).astype(np.float32)
    out = out * (1 - needle) + PAPER * shade * needle
    # inner rim shadow of the eye: the paper's thickness
    ring = np.clip(cv2.dilate(e, np.ones((9, 9), np.uint8))[..., None] - e, 0, 1)
    out = out * (1 - 0.45 * ring)
    # slow push on the whole paper cut, plus gate weave
    s = 1.0 + 0.05 * d / 5.6
    r = np.random.default_rng(k)
    M = np.float32([[s, 0, (1 - s) * W / 2 + r.normal(0, 0.6)], [0, s, (1 - s) * H * 0.35 + r.normal(0, 0.6)]])
    out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    g = cv2.resize(GRAIN[k % 12], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return out * VIG + g * 4


# ------------------------------------------------------------------ main
def base(t, k):
    """The picture before the tithe overlay."""
    i, (ts, name, cin, sp, ya, push, retell, zoom), te = shot_at(t)
    u = (t - ts) / (te - ts)
    ct = cin + (t - ts) * sp
    if retell:   # griot: on each strong onset inside the shot, jump back 0.48 s and tell it again
        ct -= 0.48 * sum(1 for o in STRONG if ts < o <= t)
    if name == "CAMEL":
        nret = sum(1 for o in STRONG if ts < o <= t)
        ct = 20.6 + (t - ts) * 0.62 - 0.9 * nret               # slowed walk, re-told on each hit
        ct = 20.6 + (ct - 20.6) % 6.0
        return camel_frame(ct, t, k, nret, u, push, ya, zoom)
    if name == "CARAVAN":
        return camel_frame(ct, t, k, 5, u, push, ya, zoom)
    if name in ("CAMEL_DARK", "CARAVAN_DARK"):
        return camel_frame(ct, t, k, 0, u, push, ya, zoom, filled=False)
    if name == "NEEDLE":
        return needle_frame(t, k)
    img = frame_at(name, ct)
    coins = name == "ee6406de"
    gain = 1.22 if coins else GAIN.get(name, 1.0)
    return grade(place(img, u, ya, push, k, zoom), k, warm=0.13 if coins else 0.04, gain=gain)


def render(t, k):
    f = apply_tithe(base(t, k), t)
    d = min([t - o for o in STRONG if o <= t] or [9])           # projector lamp kick on strong onsets
    if d < 0.12:
        f = f * (1.0 + 0.10 * (1 - d / 0.12))
    return np.clip(f, 0, 255).astype(np.uint8)


def frames():
    for k in range(NF):
        t = T0 + k / FPS
        if k % 96 == 0:
            print(f"{t:.2f}", flush=True)
        yield render(t, k)


if __name__ == "__main__":
    out = os.path.join(HERE, "out", "reel.mp4")
    if len(sys.argv) > 1:  # stills for checking: reel.py 170 195 ...
        for s in sys.argv[1:]:
            tt = float(s)
            k = int(round((tt - T0) * FPS))
            Image.fromarray(render(T0 + k / FPS, k)).save(os.path.join(HERE, "out", f"still_{s}.jpg"))
    else:
        harness.write_reel(frames(), out, "02", T0, DUR)   # CRF 23, master excerpt muxed untouched
        json.dump({"T0": T0, "T1": T1, "onsets_strong": STRONG, "cuts": [s[0] for s in SHOTS],
                   "tithes": len(HOLES), "needle_onsets": NEEDLE_ON}, open(os.path.join(HERE, "out", "reel-meta.json"), "w"),
                  indent=1)
        print("wrote", out)
