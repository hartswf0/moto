"""Shared optics: mutualism coupling (the fixed point), bloom, stone, floor."""
from __future__ import annotations
import functools
from collections import deque
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
import glass as G
import timeline as T

LIT = 0.22          # a piece is "lit" at or above this gain
DEAD = 0.06         # below this a piece is dead glass: no puppet can light it
HALO = 0.30         # what a visible puppet adds to the glass it stands on
LEAD_RGB = np.array([0.062, 0.058, 0.054], np.float32)


def couple(g, pmask):
    """MUTUALISM as a fixed point of two maps.

    puppet -> window : a piece the visible puppet covers is warmed (+HALO),
                       and the warmth spreads along the puppet's own body
                       piece to piece (a puppet carries light).
    window -> puppet : a puppet is visible only on lit glass.

    L_{k+1} = Seeds U (Touch  n  Adj(L_k)) \\ Dead ; iterate to stability.
    Returns coupled gains, lit-visibility per piece, iteration count, flood set.
    """
    w = G.cut()
    lab = w.label
    area = np.maximum(w.area, 1)
    cover = np.bincount(lab.ravel(), pmask.ravel(), w.n + 1) / area
    cover[0] = 0
    touch = cover > 0.02
    dead = g < DEAD
    seeds = touch & (g >= LIT) & ~dead
    L = seeds.copy()
    it = 0
    while True:
        it += 1
        new = L.copy()
        for i in np.nonzero(L)[0]:
            for j in w.adj[i]:
                if touch[j] and not dead[j]:
                    new[j] = True
        if (new == L).all():
            break
        L = new
    g2 = g.copy()
    g2[L] = np.maximum(g2[L], LIT) + HALO * np.minimum(cover[L] * 4, 1.0)
    return g2, L, it, touch


def glass_emission(g, B_coarse):
    w = G.cut()
    B = np.asarray(Image.fromarray(B_coarse).resize((G.W, G.H), Image.BILINEAR))
    E = w.rgb[w.label] * (g[w.label] * B * w.texture)[..., None]
    E[~w.inside | w.lead] = 0
    return E.astype(np.float32)


def blur(img, r):
    """fast gaussian via 4x downsample."""
    h, wd = img.shape[:2]
    small = np.asarray(Image.fromarray(np.clip(img * 64, 0, 255).astype(np.uint8)).resize((wd // 4, h // 4), Image.BOX)).astype(np.float32)
    small = ndimage.gaussian_filter(small, (r / 4, r / 4, 0) if img.ndim == 3 else r / 4)
    up = np.asarray(Image.fromarray(np.clip(small, 0, 255).astype(np.uint8)).resize((wd, h), Image.BILINEAR)).astype(np.float32)
    return up / 64.0


@functools.lru_cache(maxsize=1)
def stone():
    rng = np.random.default_rng(11)
    img = np.full((G.H, G.W), 0.055, np.float32)
    n = rng.normal(0, 1, (G.H // 6, G.W // 6)).astype(np.float32)
    n = np.asarray(Image.fromarray(n).resize((G.W, G.H), Image.BICUBIC))
    img += 0.012 * n
    # ashlar courses
    for y in range(18, 440, 36):
        img[y:y + 2, :] *= 0.55
        off = (y // 36) % 2 * 40
        for x in range(off, G.W, 80):
            img[y:y + 36, x:x + 2] *= 0.6
    # floor plane: darker, perspective joints
    fy = 440
    img[fy:, :] = 0.035 + 0.006 * n[fy:, :]
    for k in range(-12, 13):
        x0 = 480 + k * 40; x1 = 480 + k * 110
        for yy in range(fy, G.H):
            u = (yy - fy) / (G.H - fy)
            xx = int(x0 + (x1 - x0) * u)
            if 0 <= xx < G.W:
                img[yy, xx] *= 0.6
    img[fy:fy + 3, :] *= 0.5
    return img


def deposit_layer(t):
    """the light at the foot of the window, in the colours that broke it."""
    lay = np.zeros((G.H, G.W, 3), np.float32)
    yy, xx = np.mgrid[0:G.H, 0:G.W]
    for (x, y, rx, ry, col) in T.deposits(t):
        x0, x1 = int(max(x - 3 * rx, 0)), int(min(x + 3 * rx, G.W))
        y0, y1 = int(max(y - 3 * ry, 440)), int(min(y + 3 * ry, G.H))
        if x1 <= x0 or y1 <= y0:
            continue
        sx = (xx[y0:y1, x0:x1] - x) / rx
        sy = (yy[y0:y1, x0:x1] - y) / ry
        # a lozenge, not a gaussian blob: glass-shaped light (superellipse)
        f = np.clip(1.0 - (np.abs(sx) ** 1.4 + np.abs(sy) ** 1.4), 0, 1) ** 0.8
        lay[y0:y1, x0:x1] += f[..., None] * col[None, None, :]
    return lay


def to8(img):
    return (np.clip(img, 0, 1) ** (1 / 1.15) * 255 + 0.5).astype(np.uint8)
