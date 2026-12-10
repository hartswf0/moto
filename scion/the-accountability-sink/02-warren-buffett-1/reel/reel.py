"""Film 02 "Warren Buffett (1)" -- REEL: 157.965 s -> 214.738 s (the master's hard cut), 56.77 s.

Fusion of three lineages from looks/LOOKS.md, chosen for picture, not diagram:
  * MESA:M3 griot parade  -> real 1941 Kodachrome Mardi Gras parade (Krewe of Rex, Canal Street) and
    returning shots; on strong onsets the shot jumps back ~0.5 s and re-tells the gesture.
  * Look B "Pixel Tithe"  -> on every measured beat from 162.725 s a token-sized rectangle is cut out of
    the moving picture itself; the cut pixels slide out toward the camel and the hole stays as bare paper,
    in screen space, for the rest of the reel (holes never heal, ALL:087 accumulating debt).
    In the instrumental the camel appears: real camel silhouettes whose bodies are filled with the parade.
  * TITLE_AFTER_BASS paper  -> the ending is one Bass-style paper cut: a needle whose eye keeps widening on
    the measured onsets, the parade-filled camel seen through it, hard cut on the master's last sample.

All cut/accent times are librosa onsets measured from .masters/02.ogg (see ONSETS below, printed by
measure()). Archive: candidate, rights unchecked (see REEL.md).
Run: python3 -I reel.py  (from anywhere)
"""
import os, sys, subprocess, json, zlib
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
# (song_t_in, file, clip_t_in, speed, y_anchor 0..1, push, retell?)
SHOTS = [
    (157.965, "c64af8dd", 2.6, 1.0, 0.45, 0.10, False),  # gold grape float: "resources of a Renaissance prince"
    (160.740, "a2b68f44", 0.2, 1.0, 0.40, 0.08, False),  # onset .44  ornate float, close
    (162.725, "7bc6e30c", 4.0, 1.0, 0.55, 0.06, False),  # onset .42  Canal Street wide; first tithe
    (165.175, "260b7ebc", 0.0, 1.0, 0.50, 0.08, False),  # onset .32  gold float passes
    (169.111, "d6f222be", 5.5, 1.0, 0.30, 0.10, True),   # onset .37  "Michelangelo gave us the ceiling"
    (173.035, "1c9b670c", 7.0, 1.0, 0.55, 0.07, True),   # onset .37  the crowd: "an annual meeting"
    (175.984, "3140091e", 0.5, 1.0, 0.50, 0.08, False),  # onset .32  red float through the crowd
    (178.898, "23d38b11", 0.3, 1.0, 0.45, 0.06, False),  # onset .28  "Still doesn't fit": the caravan
    (181.696, "23d38b11", 14.2, 1.0, 0.60, 0.05, False), # onset .35  camel legs pass
    (183.612, "6f4290de", 0.0, 1.0, 0.50, 0.10, False),  # onset .28  "most disciplined possessor": coins
    (185.435, "6a6f1d6a", 0.6, 1.0, 0.50, 0.08, False),  # onset .33
    (187.617, "8d13b8fc", 0.2, 1.0, 0.50, 0.08, False),  # onset .32  "$100 billion and an ordinary little dresser"
    (188.743, "6a6f1d6a", 5.0, 1.0, 0.50, 0.10, False),  # onset .32
    (191.901, "7bc6e30c", 10.0, 1.0, 0.55, 0.05, False), # onset .29  the parade again, riddled
    (193.004, "CAMEL", 20.6, 1.0, 0.0, 0.10, True),      # onset .30  instrumental: the camel made of the parade
    (204.777, "CARAVAN", 12.2, 1.0, 0.0, 0.12, False),   # onset .42  "your financial biography ... ending"
    (209.212, "NEEDLE", 21.5, 1.0, 0.0, 0.0, False),     # onset .36  "increasing the size of the camel"
]

# ------------------------------------------------------------------ decoding
_cache = {}


def src(name):
    if name in _cache:
        return _cache[name]
    p = os.path.join(CL, name + ".mp4")
    w, h = 640, 480
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"fps={FPS},scale={w}:{h}:flags=lanczos",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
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


def place(img, u, y_anchor, push, drift_seed, zoom=1.0):
    """Cover 1280x720 with img (4:3), slow push-in over the shot (u in 0..1) plus a little gate weave."""
    h, w = img.shape[:2]
    s = max(W / w, H / h) * zoom * (1.0 + push * u)
    r = np.random.default_rng(drift_seed)
    wx, wy = r.normal(0, 0.6), r.normal(0, 0.6)    # gate weave
    ex, ey = w * s - W, h * s - H
    tx = -ex * 0.5 + wx
    ty = -ey * y_anchor + wy
    M = np.float32([[s, 0, tx], [0, s, ty]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


GRAIN = [np.random.default_rng(k).normal(0, 1, (H // 2, W // 2)).astype(np.float32) for k in range(12)]
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.38 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4).astype(np.float32)[..., None]


def grade(f, k, warm=0.0, bw=False):
    f = f.astype(np.float32)
    if bw:  # warm silver for the black-and-white documentary shots so they sit with the Kodachrome
        L = f.mean(2, keepdims=True)
        f = L * np.array([1.06, 0.97, 0.84], np.float32)
    # gentle s-curve + warmth, unsharp to hide the 320x240 sources' softness
    bl = cv2.GaussianBlur(f, (0, 0), 2.2)
    f = f + 0.55 * (f - bl)
    f = 255 * (1 / (1 + np.exp(-(f / 255 - 0.5) * 5.2)) - 0.069) / 0.862
    f *= np.array([1.0 + warm, 1.0, 1.0 - warm], np.float32)
    fl = 1 + 0.035 * np.sin(k * 2.1) * np.cos(k * 0.7)  # projector flicker
    g = cv2.resize(GRAIN[k % 12], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    f = f * fl * VIG + g * 5
    return np.clip(f, 0, 255)


# ------------------------------------------------------------------ the tithe: holes in the picture
def beats_between(a, b):
    return [float(t) for t in BEATS if a <= t < b]


TITHE_T = beats_between(162.72, 193.0)[::2]          # one token per half bar
TW, TH = 52, 72


def tithe_holes():
    r = np.random.default_rng(2)
    holes = []
    for t in TITHE_T:
        for _ in range(400):
            x = int(r.uniform(40, W - 40 - TW)); y = int(r.uniform(40, H - 40 - TH))
            if all(abs(x - hx) > TW + 10 or abs(y - hy) > TH + 10 for _, hx, hy in holes):
                break
        holes.append((t, x, y))
    return holes


HOLES = tithe_holes()
FLIGHT = 0.33


def hole_poly(x, y, seed):
    return [tuple(p) for p in deckle([(x, y), (x + TW, y), (x + TW, y + TH), (x, y + TH)], 1.6, seed, step=7)]


HMASK = {}


def hole_mask(i):
    if i not in HMASK:
        _, x, y = HOLES[i]
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon(hole_poly(x, y, i), fill=255)
        HMASK[i] = np.asarray(m, np.float32)[..., None] / 255.0
    return HMASK[i]


TOKENS = {}   # i -> pixels taken at the cut


DROP_T0 = 193.004   # measured onset: the instrumental; the paper patches fall like ticker tape


def drop_offset(i, t):
    """After DROP_T0 each paper patch falls (staggered on 16ths of the measured beat), linear + gravity."""
    st = DROP_T0 + (i % 16) * 0.1227 + (i // 16) * 0.06
    if t < st:
        return 0.0
    d = t - st
    return 900 * d * d + 120 * d


def apply_tithe(f, t):
    """Holes cut before t are bare paper with a paper-lift shadow; tokens in flight slide to the camel."""
    if t >= DROP_T0:
        return falling_paper(f, t)
    out = f
    shadow = np.zeros((H, W, 1), np.float32)
    paper = np.zeros((H, W, 1), np.float32)
    for i, (tc, x, y) in enumerate(HOLES):
        if t < tc:
            continue
        if i not in TOKENS:
            TOKENS[i] = f[y:y + TH, x:x + TW].copy()
        m = hole_mask(i)
        paper = np.maximum(paper, m)
        shadow[y + 3:y + TH + 6, x + 3:x + TW + 5] = 1
    if paper.any():
        sh = cv2.GaussianBlur(shadow, (0, 0), 3)[..., None] * (1 - paper) * 0.35
        out = out * (1 - sh)
        # bare paper, faintly lit by the projector
        out = out * (1 - paper) + paper * (PAPER * (0.92 + 0.08 * np.sin(t * 9)))
    for i, (tc, x, y) in enumerate(HOLES):
        if tc <= t < tc + FLIGHT and i in TOKENS:
            u = (t - tc) / FLIGHT                     # linear, Bass: no easing
            nx = int(x + (W + 40 - x) * u); ny = int(y + (H * 0.30 - y) * u)
            tok = TOKENS[i]
            x0, x1 = max(0, nx), min(W, nx + TW); y0, y1 = max(0, ny), min(H, ny + TH)
            if x1 > x0 and y1 > y0:
                out[y0:y1, x0:x1] = tok[y0 - ny:y1 - ny, x0 - nx:x1 - nx]
    return out


def falling_paper(f, t):
    out = f
    for i, (tc, x, y) in enumerate(HOLES):
        dy = drop_offset(i, t)
        if y + dy > H + 20:
            continue
        m = np.roll(hole_mask(i), int(dy), axis=0)
        if dy > 0:
            m[:int(min(H, dy))] = 0
            ang = np.sin(i * 1.7) * min(1.0, dy / 200) * 18
            ys, xs = y + dy + TH / 2, x + TW / 2
            R = cv2.getRotationMatrix2D((float(xs), float(ys)), float(ang), 1.0)
            m = cv2.warpAffine(m, R, (W, H))[..., None]
        out = out * (1 - m) + m * PAPER * 0.95
    return out


# ------------------------------------------------------------------ the camel made of the parade
FILLS = ["c64af8dd", "260b7ebc", "7bc6e30c", "a2b68f44", "1c9b670c", "d6f222be", "91ebc064", "3140091e"]


def camel_frame(ct, t, k, fill_i, push_u, push, ya=0.30, zoom=1.0):
    """Real camel silhouette footage (Wonderful World, 8d9a9fc4); every dark body above the horizon
    is filled with moving parade footage."""
    a = frame_at("camelsil", ct)
    base = place(a, push_u, ya, push, k, zoom)
    L = base.astype(np.float32).mean(2)
    dark = (L < 70).astype(np.float32)
    # ground = rows that are almost all dark; keep it black
    rows = dark.mean(1)
    gy = int(np.argmax(rows > 0.93)) if (rows > 0.93).any() else H
    body = dark.copy(); body[gy:] = 0
    body = cv2.GaussianBlur(body, (0, 0), 1.2)[..., None]
    fill = place(frame_at(FILLS[fill_i % len(FILLS)], (t * 1.0) % 6 + 0.5, pingpong=True), 0.5, 0.5, 0.1, k + 7)
    fill = grade(fill, k, warm=0.06)
    fl = fill.mean(2, keepdims=True); fill = fl + 1.5 * (fill - fl)   # saturate the loot
    sky = grade(base, k, warm=0.05)
    return sky * (1 - body) + np.clip(fill, 0, 255) * body


# ------------------------------------------------------------------ the needle
def needle_frame(t, k):
    t_open = [209.212, 209.676, 211.255, 212.126, 212.973]   # measured onsets
    steps = sum(1 for o in t_open if t >= o)
    last = max([o for o in t_open if t >= o], default=209.212)
    u = min(1.0, (t - last) / 0.33)                          # linear 0.33 s slide per step
    ew_steps = [120, 120, 230, 390, 570, 780]
    ew = ew_steps[steps - 1] + (ew_steps[steps] - ew_steps[steps - 1]) * u
    ew += (t - 209.212) * 14                                 # and it keeps widening between hits
    eh = min(600, 380 + ew * 0.5)
    shaft = ew + 260 + (t - 209.212) * 8
    cx, cy = W / 2 + 6 * np.sin(t * 1.3), H / 2 + 75 + 4 * np.cos(t * 1.1)
    # through the eye: the parade camel, walking
    ct = 21.0 + (t - 209.212) * 1.0
    inside = camel_frame(ct, t, k, int((t - 209.212) / 0.98) + 2, (t - 209.212) / 5.6, 0.25 - 0.18 * min(1, (t - 209.212) / 5.6))
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    sh = Image.new("L", (W, H), 0); ds = ImageDraw.Draw(sh)
    # shaft: a tall cream paper strip, pointed off the bottom of the frame
    top = cy - eh / 2 - max(40, shaft * 0.18)            # the needle's rounded head is in frame
    head = [(cx + shaft / 2 * np.cos(a), top + shaft / 2 - shaft / 2 * np.sin(a)) for a in np.linspace(0, np.pi, 24)]
    shaft_poly = deckle([(cx - shaft / 2, top + shaft / 2), (cx - shaft * 0.47, H + 40), (cx + shaft * 0.47, H + 40),
                         (cx + shaft / 2, top + shaft / 2)] + head[::-1][:0], 2.0, 77, step=12)
    full = [(cx - shaft / 2, top + shaft / 2)] + [(cx - shaft / 2 * np.cos(a), top + shaft / 2 - shaft / 2 * np.sin(a))
            for a in np.linspace(0, np.pi, 30)] + [(cx + shaft * 0.47, H + 40), (cx - shaft * 0.47, H + 40)]
    shaft_poly = deckle(full, 1.8, 77, step=12)
    ds.polygon([(x + 9, y + 9) for x, y in shaft_poly], fill=255)
    d.polygon(shaft_poly, fill=255)
    eye = Image.new("L", (W, H), 0)
    ImageDraw.Draw(eye).rounded_rectangle([cx - ew / 2, cy - eh / 2, cx + ew / 2, cy + eh / 2],
                                          radius=int(ew / 2), fill=255)
    m = np.asarray(m, np.float32)[..., None] / 255
    e = np.asarray(eye, np.float32)[..., None] / 255
    shd = cv2.GaussianBlur(np.asarray(sh, np.float32) / 255, (0, 0), 6)[..., None]
    # night paper behind the needle: deep oxblood, lit from above, with slow light breathing
    ground = np.array([46, 12, 10], np.float32) * (0.85 + 0.15 * np.sin(t * 2.0)) * VIG
    out = ground * (1 - 0.6 * shd)
    pap = PAPER * (0.88 + 0.12 * ((yy / H)[..., None] * -1 + 1)) * VIG
    out = out * (1 - m) + pap * m
    # eye edge shadow
    eshd = cv2.GaussianBlur(e[..., 0], (0, 0), 5)[..., None]
    out = out * (1 - 0.5 * np.clip(cv2.dilate(e, np.ones((9, 9)))[..., None] - e, 0, 1))
    out = out * (1 - e) + inside * e * (0.75 + 0.25 * eshd)
    return out


# ------------------------------------------------------------------ main
def shot_at(t):
    i = max(j for j, s in enumerate(SHOTS) if s[0] <= t + 1e-9)
    t_end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else T1
    return i, SHOTS[i], t_end


def render(t, k):
    i, (ts, name, cin, sp, ya, push, retell), te = shot_at(t)
    u = (t - ts) / (te - ts)
    ct = cin + (t - ts) * sp
    if retell:   # griot: on each strong onset inside the shot, jump back 0.48 s and tell it again
        n = sum(1 for o in STRONG if ts < o <= t)
        ct -= 0.48 * n
    if name == "CAMEL":
        nret = sum(1 for o in STRONG if ts < o <= t)
        ct = 20.6 + ((t - ts) - 0.0) * 0.62 - 0.9 * nret       # slowed walk, re-told on each hit
        ct = 20.6 + (ct - 20.6) % 6.6
        f = camel_frame(ct, t, k, nret, u, push)
    elif name == "CARAVAN":
        f = camel_frame(cin + (t - ts), t, k, 5, u, push, ya=0.17, zoom=1.9)
    elif name == "NEEDLE":
        f = needle_frame(t, k)
    else:
        pp = name in ("6f4290de",)
        img = frame_at(name, ct, pingpong=pp)
        f = grade(place(img, u, ya, push, k), k, warm=0.04, bw=name in ("23d38b11", "6f4290de"))
    if name != "NEEDLE":
        f = apply_tithe(f, t)
    # accent: a short exposure kick on strong onsets (projector lamp)
    d = min([t - o for o in STRONG if o <= t] or [9])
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
            # replay tithe state up to tt so tokens exist
            for kk in range(0, int((tt - T0) * FPS), 6):
                apply_tithe(np.zeros((H, W, 3), np.float32) + 128, T0 + kk / FPS)
            Image.fromarray(render(tt, int((tt - T0) * FPS))).save(os.path.join(HERE, "out", f"still_{s}.jpg"))
    else:
        raw = os.path.join(HERE, "out", "reel-crf23.mp4")
        harness.write_reel(frames(), raw, "02", T0, DUR)
        # size pass: re-encode picture only; the muxed master excerpt stream is copied untouched
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-c:v", "libx264", "-crf", "27", "-preset", "slow",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", out], check=True)
        os.remove(raw)
        json.dump({"T0": T0, "T1": T1, "onsets_strong": STRONG, "cuts": [s[0] for s in SHOTS],
                   "tithes": len(HOLES)}, open(os.path.join(HERE, "out", "reel-meta.json"), "w"), indent=1)
        print("wrote", out)
