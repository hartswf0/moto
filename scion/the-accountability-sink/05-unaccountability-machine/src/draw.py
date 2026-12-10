"""Small drawing helpers (vector HUD glow, needle troughs, uniselector rings)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from common import W, H, font, FPS

PHOS = (196, 255, 170)       # P1-ish phosphor green, desaturated toward paper
AMBER = (255, 196, 110)
RED = (214, 52, 38)


def glow(base, layer, radius=3, strength=1.0):
    """Add a vector layer (RGB on black) with a blurred halo onto base (RGB)."""
    b = layer.filter(ImageFilter.GaussianBlur(radius))
    if strength != 1.0:
        b = Image.fromarray(np.clip(np.asarray(b, np.float32) * strength, 0, 255).astype(np.uint8))
    out = ImageChops.add(base, b)
    return ImageChops.add(out, layer)


def uniselector(d, cx, cy, r, pos, n=25, col=(30, 30, 35), hot=RED, lit=False, w=1):
    for k in range(n):
        a = -math.pi / 2 + 2 * math.pi * k / n
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        rr = max(1.5, r * 0.09)
        if k == pos:
            d.ellipse([x - rr * 1.6, y - rr * 1.6, x + rr * 1.6, y + rr * 1.6], fill=hot if lit else col)
        else:
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col, width=w)
    a = -math.pi / 2 + 2 * math.pi * pos / n
    d.line([cx, cy, cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a)], fill=hot if lit else col, width=max(1, w + 1))
    d.ellipse([cx - 2 * w, cy - 2 * w, cx + 2 * w, cy + 2 * w], fill=col)


def needle_angle(x, span_deg=70):
    return math.radians(x * span_deg)


def frame_to_rgb(gray, tint=(1.0, 0.96, 0.86), lift=0.0):
    g = np.clip(gray, 0, 1)
    g = lift + (1 - lift) * g
    rgb = np.stack([g * tint[0], g * tint[1], g * tint[2]], -1)
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))


def grain(img, seed, amt=10):
    r = np.random.default_rng(seed)
    a = np.asarray(img, np.int16)
    n = r.normal(0, amt, size=a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def clock(t):
    """One clock (album rule 6): 03:14:00 + master time."""
    s = int(14 * 60 + t)
    return "03:%02d:%02d" % (s // 60, s % 60)
