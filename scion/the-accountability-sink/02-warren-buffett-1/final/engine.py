"""Film 02 "Warren Buffett (1)" -- FINAL: engine (sources, grade, paper, type, cast staging).

Medium/palette (FINAL-BRIEF table, row 02): full-colour Saul Bass paper cut-outs + parade archive;
saturated reds / oxblood / cream.  Colour archive stays in full saturated colour; black-and-white
archive is printed as a Bass duotone (ink -> red -> cream), never a sepia wash.
"""
import os, sys, json, subprocess, functools, hashlib, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
OUT = os.path.join(HERE, "out")
sys.path.insert(0, os.path.join(ROOT, "cast"))
import cast as C                                     # noqa: E402  (imported, never copied: revised concurrently)

W, H, FPS = 1280, 720, 24
T_END = 214.738                                      # master duration; hard cut on its last sample
NF = int(math.ceil(T_END * FPS))
MASTER = os.path.join(ROOT, ".masters", "02.ogg")

# ------------------------------------------------------------------ palette (Bass: flat inks on paper)
def hexc(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

RED, OX, CREAM, INK, MUST, TEAL = (hexc("#c8202c"), hexc("#561017"), hexc("#efe5cd"), hexc("#17100e"),
                                   hexc("#dca23a"), hexc("#1f6f78"))
GROUNDS = {"red": RED, "ox": OX, "cream": CREAM, "ink": INK, "must": MUST, "teal": TEAL}

# ------------------------------------------------------------------ measured audio
def _measure():
    cp = os.path.join(OUT, "onsets.json")
    if os.path.exists(cp):
        return json.load(open(cp))
    import librosa
    y, sr = librosa.load(MASTER, sr=22050)
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
    fr = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=256)
    t = librosa.frames_to_time(fr, sr=sr, hop_length=256)
    s = env[fr] / env.max()
    d = {"t": [round(float(a), 3) for a in t], "s": [round(float(b), 3) for b in s],
         "method": "librosa onset_strength/onset_detect, sr 22050, hop 256, strength / track max"}
    os.makedirs(OUT, exist_ok=True); json.dump(d, open(cp, "w"))
    return d

ONS = _measure()
ON_T = np.array(ONS["t"]); ON_S = np.array(ONS["s"])
STRONG = ON_T[ON_S >= 0.36]
GRID = json.load(open(os.path.join(ROOT, "src", "beatgrids.json")))["02"]
BEATS = np.array(GRID["beat_times"])

def snap(t, win=0.3, smin=0.25):
    m = (np.abs(ON_T - t) <= win) & (ON_S >= smin)
    if not m.any(): return float(t)
    i = np.where(m)[0]; j = i[np.argmax(ON_S[i] - 0.3 * np.abs(ON_T[i] - t))]
    return float(ON_T[j])

def onsets_in(a, b, smin=0.25):
    m = (ON_T > a) & (ON_T < b) & (ON_S >= smin)
    return list(zip(ON_T[m], ON_S[m]))

def since_strong(t):
    p = STRONG[STRONG <= t + 1e-6]
    return t - p[-1] if len(p) else 9.0

# ------------------------------------------------------------------ sources
LIB = {e["id"][:8]: e for e in json.load(open(os.path.join(ROOT, "library", "library.json")))["clips"]}
REEL_CL = os.path.join(FILM, "reel", "clips")
REX_TITLE = "[Amateur film: Parade of Krewe of Rex, New Orleans, February 25, 1941]"
REX_URL = {l.split()[0]: l.split()[1] for l in open(os.path.join(REEL_CL, "urls.txt")) if l.strip()}
# Rex windows checked frame by frame in the reel's content fix (no float riders, masks or sculpted figures)
REX = {"rex_arch": ("8bfdd568", 0.0, 3.5), "rex_cart": ("7bc6e30c", 9.6, 2.4), "rex_crowd": ("3ab00958", 0.0, 3.3),
       "rex_palm": ("7bc6e30c", 13.0, 3.5), "rex_red": ("4e207544", 0.0, 2.8), "rex_flower": ("3140091e", 0.0, 6.5),
       "rex_teal": ("91ebc064", 0.0, 2.3)}
OTHER_REEL = {"coffee": ("ee6406de", 0.0, 14.0, "Time For Coffee", None),
              "camelsil": ("camelsil", 0.0, 27.4, "Wonderful World (Part II)", None)}


FORCE_COLOUR = set()
# repair content check: rex_red / rex_crowd carry hanging jester street-decorations in their top third whose faces
# cannot be read at 320x240 -- cropped away at decode, so they never reach any frame, fill or matte.
REX_CROP = {"rex_red": 0.36, "rex_crowd": 0.36}


def src_info(name):
    if name in REX:
        cid, a, d = REX[name]
        return dict(path=os.path.join(REEL_CL, cid + ".mp4"), off=a, dur=d, id=cid, title=REX_TITLE, year=1941,
                    url=REX_URL.get(cid), page="https://archive.org/details/Paradeof1941", res="320x240",
                    archive_in=None)
    if name in OTHER_REEL:
        cid, a, d, ti, yr = OTHER_REEL[name]
        url = REX_URL.get(cid) or ("https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/88b26602-1cee-5b9e-8766-"
                                   "8acd565b5c55/v4-conditional-luna-1/clips/8d9a9fc4-d05a-5f28-a7bb-45410cbc535a.mp4")
        return dict(path=os.path.join(REEL_CL, cid + ".mp4"), off=a, dur=d, id="8d9a9fc4" if cid == "camelsil" else cid,
                    title=ti, year=yr, url=url, page={"ee6406de": "https://archive.org/details/TimeForCoffe",
                    "camelsil": "https://archive.org/details/wonderful_world_2"}[cid], res="320x240", archive_in=None)
    e = LIB[name]
    loc = os.path.join(ROOT, "library", "out", "clips", e["id"] + ".mp4")
    return dict(path=loc if os.path.exists(loc) else e["source_url"], off=e["in"] - e["clip_in"],
                dur=e["out"] - e["in"], id=e["id"], title=e.get("title"), year=e.get("year"), url=e["source_url"],
                page=e.get("source_page"), res=e.get("resolution"), archive_in=e["in"])


@functools.lru_cache(maxsize=10)
def dec(name):
    """Decode a source window at <= 960x540 (uint8, in memory). 320x240 sources are deblocked and denoised
    before anything is scaled (their macroblocks would otherwise be magnified). Black borders are cropped."""
    i = src_info(name)
    sw, sh = map(int, (i["res"] or "320x240").split("x"))
    vf = f"fps={FPS},"
    if sw <= 400:
        vf += "deblock=filter=strong:block=8:alpha=0.12:beta=0.07:gamma=0.06:delta=0.05,hqdn3d=3:2:5:4,"
    else:
        vf += "hqdn3d=1.5:1:3:2,"
    vf += "scale='min(960,iw)':'min(540,ih)':force_original_aspect_ratio=decrease,scale=trunc(iw/2)*2:trunc(ih/2)*2"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, i['off']):.3f}", "-t", f"{i['dur'] + 0.1:.3f}",
                          "-i", i["path"], "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", i["path"]], capture_output=True, text=True).stdout.split(",")
    w0, h0 = int(p[0]), int(p[1])
    s = min(1.0, 960 / w0, 540 / h0)
    w, h = (int(w0 * s) // 2) * 2, (int(h0 * s) // 2) * 2
    a = np.frombuffer(raw, np.uint8)
    a = a[: (len(a) // (w * h * 3)) * w * h * 3].reshape(-1, h, w, 3)
    # crop black borders (letterbox / pillarbox / scan edges)
    L = a[:: max(1, len(a) // 8)].astype(np.float32).mean(axis=(0, 3))
    rows, cols = L.mean(1), L.mean(0)
    def edge(v, lim):
        n = 0
        while n < lim and v[n] < 16: n += 1
        return n
    t0, b0 = edge(rows, h // 4), edge(rows[::-1], h // 4)
    l0, r0 = edge(cols, w // 4), edge(cols[::-1], w // 4)
    t0 += 2 if t0 else 0; b0 += 2 if b0 else 0; l0 += 2 if l0 else 0; r0 += 2 if r0 else 0
    a = a[:, t0:h - b0, l0:w - r0]
    if name in REX_CROP:   # repair: drop the street-decoration band (hanging jester figures, faces unreadable)
        a = a[:, int(a.shape[1] * REX_CROP[name]):]
    smp = a[len(a) // 2].astype(np.int16)
    chroma = float((smp.max(2) - smp.min(2)).mean())
    mono = chroma < 14 and not (name in REX or name in OTHER_REEL or name in FORCE_COLOUR)
    return dict(a=np.ascontiguousarray(a), mono=mono, n=len(a), chroma=chroma)


def frame(name, ct, mode="pingpong"):
    d = dec(name); n = d["n"]
    i = int(round(ct * FPS))
    if mode == "pingpong" and n > 1:
        i = i % (2 * n - 2); i = i if i < n else 2 * n - 2 - i
    return d["a"][max(0, min(n - 1, i))], d["mono"]

# ------------------------------------------------------------------ texture, grain, grade
_r = np.random.default_rng(7)
GRAIN = [cv2.resize(np.random.default_rng(k).normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))
         for k in range(12)]
_fib = cv2.GaussianBlur(_r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2)
_fib += 0.6 * cv2.GaussianBlur(_r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=9, sigmaY=2)   # fibres
_fib += 0.8 * cv2.GaussianBlur(_r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 40)       # mottling
PAPERTEX = (_fib / _fib.std()).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.26 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4)[..., None]


def ground(col, k=0.045, vig=True):
    c = GROUNDS[col] if isinstance(col, str) else np.asarray(col, np.float32)
    g = c[None, None, :] * (1 + k * PAPERTEX[..., None])
    return g * VIG if vig else g


DUO = {"red": [(0.0, INK), (0.42, RED * 0.92), (1.0, CREAM)],
       "ink": [(0.0, INK), (1.0, CREAM)],
       "ox":  [(0.0, INK * 0.7), (0.5, OX * 1.5), (1.0, hexc("#f3c9a8"))],
       "teal": [(0.0, INK), (0.45, TEAL), (1.0, CREAM)]}


def duotone(L, ramp="red"):
    st = DUO[ramp]
    xs = np.array([s[0] for s in st], np.float32); cs = np.stack([s[1] for s in st])
    out = np.empty(L.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(L, xs, cs[:, c])
    return out


def grade(img, mono, duo="red", sat=1.32, gain=1.0, contrast=4.6):
    f = img.astype(np.float32) * (gain / 255.0)
    if mono or duo == "force":
        L = f.mean(2)
        lo, hi = np.percentile(L[::4, ::4], (2, 98))
        L = np.clip((L - lo) / max(0.08, hi - lo), 0, 1)
        L = 1 / (1 + np.exp(-(L - 0.5) * contrast)); L = (L - L.min()) / max(1e-3, L.max() - L.min())
        return duotone(L, "red" if duo == "force" else duo)
    L = f.mean(2, keepdims=True)
    f = L + sat * (f - L)
    f = 1 / (1 + np.exp(-(f - 0.5) * contrast)); f = (f - 0.076) / 0.848
    f *= np.array([1.06, 0.98, 0.9], np.float32)
    return np.clip(f, 0, 1.1) * 255


def cover(img, w, h, u=0.0, push=0.08, zoom=1.0, ax=0.5, ay=0.5, pan=(0, 0), seed=0, weave=0.7):
    sh_, sw_ = img.shape[:2]
    s = max(w / sw_, h / sh_) * zoom * (1 + push * u)
    tx = (w - sw_ * s) * ax + pan[0] * u
    ty = (h - sh_ * s) * ay + pan[1] * u
    r = np.random.default_rng(seed)
    tx += r.normal(0, weave); ty += r.normal(0, weave)
    M = np.float32([[s, 0, tx], [0, s, ty]])
    out = cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    if s > 1.6:   # gentle unsharp after the upscale (sources were denoised first)
        bl = cv2.GaussianBlur(out, (0, 0), 1.6)
        out = cv2.addWeighted(out, 1.35, bl, -0.35, 0)
    return out


def finish_frame(f, k, t, grain=4.5, paper=0.05):
    f = f * (1 + paper * PAPERTEX[..., None]) + GRAIN[k % 12][..., None] * grain
    d = since_strong(t)
    if d < 0.1:
        f = f * (1 + 0.09 * (1 - d / 0.1))           # lamp kick on strong measured onsets
    return np.clip(f, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ paper shapes
def deckle(points, amp, seed, step=10):
    r = np.random.default_rng(seed)
    out = []
    for i in range(len(points)):
        x0, y0 = points[i]; x1, y1 = points[(i + 1) % len(points)]
        L = max(1.0, math.hypot(x1 - x0, y1 - y0)); n = max(1, int(L / step))
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        for j in range(n):
            f = j / n; d = r.uniform(-amp, amp) if j else 0.0
            out.append((x0 + (x1 - x0) * f + nx * d, y0 + (y1 - y0) * f + ny * d))
    return out


def poly_mask(pts, w, h, ss=2):
    m = Image.new("L", (w * ss, h * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return cv2.resize(np.asarray(m, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA)


@functools.lru_cache(maxsize=64)
def shape_mask(kind, w, h, seed):
    if kind == "circle":
        n = 90; r = min(w, h) / 2 - 3
        pts = [(w / 2 + r * math.cos(a), h / 2 + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
        pts = deckle(pts, 1.6, seed, step=14)
    elif kind == "arch":
        r = w / 2 - 3
        pts = [(3, h - 3)] + [(w / 2 - r * math.cos(a), r + 3 - r * math.sin(a)) for a in np.linspace(0, math.pi, 40)] + [(w - 3, h - 3)]
        pts = deckle(pts, 1.6, seed, step=14)
    else:
        pts = deckle([(3, 3), (w - 3, 3), (w - 3, h - 3), (3, h - 3)], 1.8, seed, step=16)
    return poly_mask(pts, w, h)


SHAPES = {  # name -> (x, y, w, h) at rest
    "rect": (150, 92, 980, 536), "wide": (60, 170, 1160, 380), "tall": (380, 40, 520, 640), "circle": (320, 40, 640, 640),
    "left": (70, 90, 700, 540), "right": (510, 90, 700, 540), "arch": (400, 30, 480, 660), "small": (400, 160, 480, 400),
}


def card(base, layer, rect, shape, seed, slide=(0, 0), rot=0.0, shadow=(10, 14), rim=CREAM, rim_w=7):
    """Paste `layer` (h x w float image) through a deckled paper shape onto `base`, with a cream cut rim and a
    drop shadow. slide offsets the whole card (Bass: cards slap in from off-screen, linear)."""
    x, y, w, h = rect
    x += slide[0]; y += slide[1]
    m = shape_mask(shape, w, h, seed)
    pad = rim_w + 2
    big = np.zeros((h + 2 * pad, w + 2 * pad), np.float32); big[pad:pad + h, pad:pad + w] = m
    rimm = cv2.dilate(big, np.ones((2 * rim_w + 1, 2 * rim_w + 1), np.uint8)) if rim_w else big
    lay = np.zeros((h + 2 * pad, w + 2 * pad, 3), np.float32); lay[pad:pad + h, pad:pad + w] = layer
    if rot:
        M = cv2.getRotationMatrix2D(((w + 2 * pad) / 2, (h + 2 * pad) / 2), rot, 1.0)
        big = cv2.warpAffine(big, M, big.shape[::-1]); rimm = cv2.warpAffine(rimm, M, rimm.shape[::-1])
        lay = cv2.warpAffine(lay, M, lay.shape[1::-1])
    ox, oy = int(round(x - pad)), int(round(y - pad))
    def put(dst, src, dx, dy):
        hh, ww = src.shape[:2]
        a0, a1 = max(0, dx), min(W, dx + ww); b0, b1 = max(0, dy), min(H, dy + hh)
        if a1 <= a0 or b1 <= b0: return None
        return (slice(b0, b1), slice(a0, a1)), src[b0 - dy:b1 - dy, a0 - dx:a1 - dx]
    out = base
    r = put(out, rimm, ox + shadow[0], oy + shadow[1])
    if r:
        (ys, xs), sm = r
        sm = cv2.GaussianBlur(sm, (0, 0), 6)
        out[ys, xs] *= (1 - 0.5 * sm)[..., None]
    if rim_w:
        r = put(out, rimm, ox, oy)
        if r:
            (ys, xs), mm = r
            out[ys, xs] = out[ys, xs] * (1 - mm[..., None]) + rim * 0.97 * mm[..., None]
    r = put(out, big, ox, oy)
    if r:
        (ys, xs), mm = r
        (_, _), ll = put(out, lay, ox, oy)
        out[ys, xs] = out[ys, xs] * (1 - mm[..., None]) + ll * mm[..., None]
    return out

# ------------------------------------------------------------------ Bass type (lyric of record only)
FONT_BASS = "/usr/share/fonts/opentype/inter/Inter-Black.otf"


@functools.lru_cache(maxsize=64)
def type_mask(text, size, seed):
    """Hand-cut paper letters: every glyph its own scrap, rotated a few degrees, baseline jittered,
    edge roughened. Returns (mask, glyph x-centres)."""
    fnt = ImageFont.truetype(FONT_BASS, size)
    r = np.random.default_rng(seed)
    gl = []
    x = 0
    for ch in text:
        if ch == " ":
            x += int(size * 0.32); continue
        bb = fnt.getbbox(ch)
        gw, gh = bb[2] - bb[0] + 8, int(size * 1.25)
        im = Image.new("L", (gw + 20, gh + 20), 0)
        ImageDraw.Draw(im).text((10 - bb[0] + 4, 10), ch, font=fnt, fill=255)
        im = im.rotate(r.uniform(-5, 5), resample=Image.BICUBIC, expand=False)
        gl.append((x, int(r.uniform(-0.04, 0.04) * size), np.asarray(im, np.float32) / 255))
        x += bb[2] - bb[0] + int(size * 0.05)
    tw = x + 40; th = int(size * 1.25) + 40
    m = np.zeros((th, tw), np.float32)
    for gx, gy, g in gl:
        hh, ww = g.shape
        y0 = max(0, gy + 6); m[y0:y0 + hh, gx:gx + ww] = np.maximum(m[y0:y0 + hh, gx:gx + ww], g[:th - y0, :tw - gx])
    # roughen the cut edge
    n1 = cv2.GaussianBlur(r.normal(0, 1, m.shape).astype(np.float32), (0, 0), 3) * 1.8
    n2 = cv2.GaussianBlur(r.normal(0, 1, m.shape).astype(np.float32), (0, 0), 3) * 1.8
    gx_, gy_ = np.meshgrid(np.arange(m.shape[1], dtype=np.float32), np.arange(m.shape[0], dtype=np.float32))
    m = cv2.remap(m, gx_ + n1, gy_ + n2, cv2.INTER_LINEAR)
    m = np.clip((m - 0.5) * 2.2 + 0.5, 0, 1)
    ys, xs = np.where(m > 0.05)
    m = m[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5]
    return m


def put_type(base, text, size, cx, cy, col, seed=0, shadow=True, appear=1.0, drop=0.0):
    """Paste cut-paper type centred at (cx, cy). appear 0..1 reveals letters left to right (each letter
    slaps down from `drop` px above, linear); used only for the lyric of record."""
    m = type_mask(text, size, seed)
    h, w = m.shape
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    if appear < 1.0:
        cut = int(w * appear)
        m = m.copy(); m[:, cut:] = 0
    def blend(mm, dx, dy, c, a):
        a0, a1 = max(0, x0 + dx), min(W, x0 + dx + w); b0, b1 = max(0, y0 + dy), min(H, y0 + dy + h)
        if a1 <= a0 or b1 <= b0: return
        sub = mm[b0 - y0 - dy:b1 - y0 - dy, a0 - x0 - dx:a1 - x0 - dx][..., None] * a
        base[b0:b1, a0:a1] = base[b0:b1, a0:a1] * (1 - sub) + np.asarray(c, np.float32) * sub
    if shadow:
        blend(cv2.GaussianBlur(m, (0, 0), 4), 7, 9, INK * 0.6, 0.55)
    blend(m, 0, int(-drop), col, 1.0)
    return base

# ------------------------------------------------------------------ cast staging (imports cast.py)
def cast_canvas(bg):
    if isinstance(bg, str):
        bg = ground(bg)
    return C.Canvas(W, H, bg=np.clip(bg / 255.0, 0, 1).astype(np.float32))


def cast_out(cv):
    return np.clip(cv.rgb, 0, 1).astype(np.float32) * 255


def lerp_view(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def glow(inner="#d8343c", outer="#2a0508", cx=0.5, cy=0.5, r=0.8):
    return C.bg_glow(W, H, inner=inner, outer=outer, cx=cx, cy=cy, r=r) * 255

# frog heat: each pass of the tableau is worse (Andersson/Pigeon logic); the smile never changes
HEAT_T = [40.0, 75.0, 118.0, 152.0, 194.0, 214.7]
HEAT_V = [0.05, 0.22, 0.5, 0.74, 0.95, 1.0]
def heat_at(t): return float(np.interp(t, HEAT_T, HEAT_V))
