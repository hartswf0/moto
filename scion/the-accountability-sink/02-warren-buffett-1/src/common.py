"""Shared state for film 02 look tests: paths, measured cues, beat grid, archive clip cache, paper helpers.

Everything is deterministic: no wall-clock, no unseeded randomness.
"""
import json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)                       # 02-warren-buffett-1/
ROOT = os.path.dirname(FILM)                       # the-accountability-sink/
OUT = os.path.join(FILM, "out")
CACHE = os.path.join(OUT, "cache")
LOOKS = os.path.join(FILM, "looks")
MASTER = os.path.join(ROOT, ".masters", "02.ogg")
W, H = 960, 540

CUES = json.load(open(os.path.join(ROOT, "cues.json")))["02"]
LINES = [l for l in CUES["lines"] if l.get("timed")]
GRID = json.load(open(os.path.join(ROOT, "src", "beatgrids.json")))["02"]
BEATS = np.array(GRID["beat_times"], dtype=float)
SECTIONS = GRID["sections"]
DUR = float(GRID["duration_s"])

FONT_HEAVY = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_ITAL = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
FONT_LABEL = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def line_at(t):
    """Lyric line sounding at t (or the last one started), from cues.json."""
    cur = None
    for l in LINES:
        if l["t0"] <= t + 1e-6:
            cur = l
    if cur is not None and t > cur["t1"] + 1.5:
        return cur, False
    return cur, True


def beat_index(t):
    return int(np.searchsorted(BEATS, t + 1e-6) - 1)


def beat_phase(t):
    i = beat_index(t)
    if i < 0 or i + 1 >= len(BEATS):
        return 0.0
    return (t - BEATS[i]) / (BEATS[i + 1] - BEATS[i])


def first_beat_at_or_after(t):
    return float(BEATS[np.searchsorted(BEATS, t - 1e-6)])


def section_index(t):
    for i, s in enumerate(SECTIONS):
        if s["t0"] <= t < s["t1"]:
            return i
    return len(SECTIONS) - 1


# ---------------------------------------------------------------- archive clips
CLIPS = {
    "plate":  "78b2adda-d785-5630-a1c0-e22e1b4a5f6b",   # De graal pinksterzegen (1932), high-angle procession
    "band":   "cf9d58f8-3fbb-539e-8693-03b3c5b1eb00",   # Vrijheidsbond, feest in dierentuin (1922), marching band
    "camel":  "8d9a9fc4-d05a-5f28-a7bb-45410cbc535a",   # Wonderful World (Part II), camel silhouettes at sunset
    "tape":   "0755ead4-6f3c-5782-b3c6-ccfd932cbafc",   # Telegram for America (1956), paper tape streamer
    "banner": "75adee72-5d41-596d-b33c-13775f6db4c4",   # De graal pinksterzegen (1932), banner procession
}


def clip_path(key):
    return os.path.join(OUT, CLIPS[key] + ".mp4")


def load_clip(key, fps, w, h, crop=None):
    """Decode a whole archive shot to uint8 [n,h,w,3] at fixed fps, cached as .npy.
    crop = (src_w, src_h, x, y) applied after scaling to (src_w, src_h)."""
    os.makedirs(CACHE, exist_ok=True)
    tag = f"{key}_{fps}_{w}x{h}_{'-'.join(map(str, crop)) if crop else 'full'}.npy"
    p = os.path.join(CACHE, tag)
    if os.path.exists(p):
        return np.load(p, mmap_mode="r")
    if crop:
        sw, sh, x, y = crop
        vf = f"fps={fps},scale={sw}:{sh},crop={w}:{h}:{x}:{y}"
    else:
        vf = f"fps={fps},scale={w}:{h}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", clip_path(key), "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    np.save(p, a)
    return np.load(p, mmap_mode="r")


def clip_frame(arr, fps, t):
    n = arr.shape[0]
    return np.array(arr[int(t * fps) % n])


# ---------------------------------------------------------------- paper helpers
def rng(*seed):
    import zlib
    return np.random.default_rng(zlib.crc32(repr(seed).encode()))


def deckle(points, amp, seed, step=10):
    """Subdivide a polygon and jitter its edge so it reads as torn/cut paper. Deterministic."""
    r = rng("deckle", seed)
    out = []
    pts = list(points)
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        L = max(1.0, np.hypot(x1 - x0, y1 - y0))
        n = max(1, int(L / step))
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        for k in range(n):
            f = k / n
            j = r.uniform(-amp, amp) if k else 0.0
            out.append((x0 + (x1 - x0) * f + nx * j, y0 + (y1 - y0) * f + ny * j))
    return out


def rect_pts(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def text_mask(txt, fnt, spacing=0):
    """Non-antialiased text as a bool mask (keeps palettes exact)."""
    widths = [fnt.getbbox(c)[2] - fnt.getbbox(c)[0] if c != " " else fnt.size // 3 for c in txt]
    tw = int(sum(widths) + spacing * max(0, len(txt) - 1)) + 4
    asc, desc = fnt.getmetrics()
    m = Image.new("1", (max(tw, 1), asc + desc + 4), 0)
    d = ImageDraw.Draw(m)
    d.fontmode = "1"
    x = 2
    for c, wdt in zip(txt, widths):
        if c != " ":
            d.text((x - fnt.getbbox(c)[0], 2), c, font=fnt, fill=1)
        x += wdt + spacing
    return np.asarray(m, dtype=bool)


def stamp(img, mask, x, y, color):
    """Paste a bool mask in a flat colour onto an RGB uint8 array, clipped."""
    h, w = mask.shape
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = mask[y0 - y:y1 - y, x0 - x:x1 - x]
    img[y0:y1, x0:x1][sub] = color
