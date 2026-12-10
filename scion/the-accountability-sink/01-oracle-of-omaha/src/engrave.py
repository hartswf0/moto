"""Frame access and the code engraver.  Deterministic.

engrave(gray) -> ink coverage in [0,1]: a copperplate line engraving synthesised from an
archive frame.  Lines run at a plate-specific angle; their phase is displaced by the
blurred luminance (so they swell and bend over form, as burin lines do), their width is
set by local darkness, a second cross-hatch enters below 45 % luminance, and a contour
burin traces strong edges.  This is a reconstruction, not the source: every plate records
its source resolution and the stretch applied (ALL:068 'source resolution').
"""
import os, subprocess, functools
import numpy as np
from PIL import Image, ImageFilter
from genome import HERE, SHOTS

OUT = os.path.join(HERE, 'out')
CACHE = os.path.join(OUT, 'frames')
os.makedirs(CACHE, exist_ok=True)


def shot_path(role):
    return os.path.join(OUT, SHOTS[role] + '.mp4')


@functools.lru_cache(maxsize=256)
def frame(role, t, w=960, h=540):
    """RGB float array (h,w,3) in [0,1] of shot `role` at clip time t, centre-cropped to w:h."""
    tt = round(t, 2)
    fn = os.path.join(CACHE, f'{SHOTS[role][:8]}_{tt:07.2f}.png')
    if not os.path.exists(fn):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{tt:.3f}', '-i', shot_path(role),
                        '-frames:v', '1', fn], check=True)
    im = Image.open(fn).convert('RGB')
    sw, sh = im.size
    # remove letterbox / film-edge junk: trim 3 %
    m = int(0.03 * sw), int(0.03 * sh)
    im = im.crop((m[0], m[1], sw - m[0], sh - m[1]))
    sw, sh = im.size
    ar = w / h
    if sw / sh > ar:
        nw = int(sh * ar); x0 = (sw - nw) // 2; im = im.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / ar); y0 = (sh - nh) // 2; im = im.crop((0, y0, sw, y0 + nh))
    src_w = im.size[0]
    im = im.resize((w, h), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float32) / 255.0
    a.setflags(write=False)
    return a, w / src_w            # array, stretch factor


def gray(rgb):
    return rgb[..., 0] * 0.3 + rgb[..., 1] * 0.59 + rgb[..., 2] * 0.11


def blur(a, r):
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255.0


def _norm(g):
    lo, hi = np.percentile(g, 2), np.percentile(g, 98)
    return np.clip((g - lo) / max(1e-3, hi - lo), 0, 1)


def engrave(g, angle=18.0, period=5.0, warp=7.0, seed=0, contour=True):
    """g: luminance (h,w) in [0,1]. returns ink coverage (h,w) in [0,1]."""
    h, w = g.shape
    g = _norm(g)
    gb = blur(g, 2.2)
    d = (1.0 - gb) ** 1.15                      # darkness
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    th = np.deg2rad(angle)
    u = (xx * np.sin(th) + yy * np.cos(th) + warp * blur(g, 6) * period) / period
    tri = np.abs((u % 1.0) - 0.5) * 2.0          # 0 at line centre, 1 between lines
    # anti-aliased width: line where tri < d
    aa = 1.6 / period
    ink1 = np.clip((d * 0.95 - tri) / aa + 0.5, 0, 1)
    th2 = th + np.deg2rad(64)
    u2 = (xx * np.sin(th2) + yy * np.cos(th2)) / (period * 1.1)
    tri2 = np.abs((u2 % 1.0) - 0.5) * 2.0
    d2 = np.clip((d - 0.52) * 1.9, 0, 1)
    ink2 = np.clip((d2 - tri2) / aa + 0.5, 0, 1)
    ink = np.maximum(ink1, ink2)
    if contour:
        gx = np.zeros_like(gb); gy = np.zeros_like(gb)
        gx[:, 1:-1] = gb[:, 2:] - gb[:, :-2]
        gy[1:-1, :] = gb[2:, :] - gb[:-2, :]
        e = np.sqrt(gx * gx + gy * gy)
        e = np.clip((e - 0.06) * 9, 0, 1)
        ink = np.maximum(ink, e * 0.9)
    return ink


# --- materials --------------------------------------------------------------------------
def copper(ink, seed=1, tint=1.0):
    """Engraved copper plate: polished copper with incised lines holding black ink."""
    h, w = ink.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rng = np.random.default_rng(seed)
    brush = blur(rng.random((h, w)).astype(np.float32), 0.6)
    sheen = 0.78 + 0.22 * np.cos((xx / w - 0.35) * 2.6 + (yy / h) * 1.1) + 0.05 * (brush - 0.5)
    base = np.stack([0.80 * sheen, 0.47 * sheen, 0.30 * sheen], -1) * tint
    incised = np.array([0.10, 0.06, 0.05], np.float32)
    out = base * (1 - ink[..., None]) + incised * ink[..., None]
    return np.clip(out, 0, 1)


def paper(ink, seed=2, ink_rgb=(0.16, 0.09, 0.07), strength=1.0):
    h, w = ink.shape
    rng = np.random.default_rng(seed)
    fib = blur(rng.random((h, w)).astype(np.float32), 1.2)
    base = np.stack([0.93 + 0.03 * fib, 0.89 + 0.03 * fib, 0.80 + 0.03 * fib], -1)
    k = np.clip(ink * strength, 0, 1)[..., None]
    return np.clip(base * (1 - k) + np.array(ink_rgb, np.float32) * k, 0, 1)


def to_img(a):
    return Image.fromarray(np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))


def to_arr(im):
    return np.asarray(im.convert('RGB'), dtype=np.float32) / 255.0
