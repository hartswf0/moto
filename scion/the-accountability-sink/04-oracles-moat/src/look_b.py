"""LOOK B  "THE NAVE IN FOG" (PAE:005 Norstein multiplane leads the optics).

Mechanism: a multiplane stack seen by a moving camera. Planes (z in metres
from camera): window wall 10.0, fog volume 3-10, puppet plane 6.0 on the floor,
foreground pillars and a lamp chain 1.6. Parallax = cam_x / z. The window's
light is real in this look: it is zoom-blurred into shafts through a
non-uniform fog field, and projected (one homography) onto the floor as the
pool in which the puppets stand and into which they cast shadows. Focus is a
schedule: on the puppets, racked to the glass on 'defensible ... moat'
(the puppet loses its position), back on 'grave'.
Mutualism: a puppet is only as visible as the light behind it (silhouette
alpha = local background luminance); the window still changes only where the
puppet stands (same fixed point as A, on the puppet's projection on the glass).
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage
import glass as G
import timeline as T
import common as C

NAME = 'B  The Nave in Fog'
Z_WIN, Z_PUP, Z_FG = 10.0, 6.0, 1.6
ZOOM = 0.80


def cam(t):
    x = 60 * np.sin(2 * np.pi * t / 47.0)                     # slow lateral drift (px at z=1 per unit)
    return x


def focus(t):
    """1/z of the focal plane (diopters)."""
    pup, win = 1 / Z_PUP, 1 / Z_WIN
    k = T.smooth((t - T.EV['defensible']) / 0.6) * (1 - T.smooth((t - T.EV['grave']) / 0.8))
    return pup + (win - pup) * k


def defocus(img, z, t, kpx=42.0):
    r = abs(1 / z - focus(t)) * kpx
    if r < 0.4:
        return img
    if img.ndim == 3:
        return ndimage.gaussian_filter(img, (r, r, 0))
    return ndimage.gaussian_filter(img, r)


def place(img, scale, ox, oy, fill=0.0):
    """scale an image about the origin and offset (affine)."""
    h, w = img.shape[:2]
    inv = 1.0 / scale
    a = (inv, 0, -ox * inv, 0, inv, -oy * inv)
    if img.ndim == 3:
        out = np.stack([np.asarray(Image.fromarray(img[..., c]).transform((w, h), Image.AFFINE, a, Image.BILINEAR, fillcolor=fill)) for c in range(3)], 2)
    else:
        out = np.asarray(Image.fromarray(img).transform((w, h), Image.AFFINE, a, Image.BILINEAR, fillcolor=fill))
    return out.astype(np.float32)


def _coeffs(src, dst):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float))


def floor_project(img, ox):
    """the window (rows 30..430) thrown onto the floor: top of window lands nearest the camera."""
    src = [(215, 430), (745, 430), (745, 30), (215, 30)]
    dst = [(300 + ox * 0.9, 372), (660 + ox * 0.9, 372), (1010 + ox * 0.5, 545), (-50 + ox * 0.5, 545)]
    co = _coeffs(src, dst)
    chans = [np.asarray(Image.fromarray(img[..., c]).transform((G.W, G.H), Image.PERSPECTIVE, tuple(co), Image.BILINEAR)) for c in range(img.shape[2])] if img.ndim == 3 else None
    if img.ndim == 3:
        return np.stack(chans, 2).astype(np.float32)
    return np.asarray(Image.fromarray(img).transform((G.W, G.H), Image.PERSPECTIVE, tuple(co), Image.BILINEAR)).astype(np.float32)


def zoom_blur(E, cx, cy, n=12, k=0.55):
    h, w = E.shape[:2]
    small = np.ascontiguousarray(E[::4, ::4])
    acc = np.zeros_like(small)
    for i in range(n):
        s = 1.0 + k * i / n
        acc += place(small, s, (1 - s) * cx / 4, (1 - s) * cy / 4)
    acc /= n
    up = np.stack([np.asarray(Image.fromarray(acc[..., c]).resize((w, h), Image.BILINEAR)) for c in range(3)], 2)
    return up.astype(np.float32)


def fog_field(t):
    """non-uniform fog: two drifting noise octaves, denser low and to the sides."""
    rng = np.random.default_rng(21)
    a = rng.normal(0, 1, (14, 24)).astype(np.float32)
    b = rng.normal(0, 1, (28, 48)).astype(np.float32)
    fa = np.asarray(Image.fromarray(a).resize((G.W + 200, G.H), Image.BICUBIC))
    fb = np.asarray(Image.fromarray(b).resize((G.W + 200, G.H), Image.BICUBIC))
    o1 = int(40 + 12 * t) % 200; o2 = int(100 - 20 * t) % 200
    f = 0.6 * fa[:, o1:o1 + G.W] + 0.4 * fb[:, o2:o2 + G.W]
    yy = np.linspace(0, 1, G.H)[:, None]
    f = 0.55 + 0.35 * f + 0.25 * yy
    return np.clip(f, 0.05, 1.3).astype(np.float32)


def render(t, puppets=True, info=None):
    w = G.cut()
    cx = cam(t)
    g, broken, flare = T.light(t)
    items = T.stage(t) if puppets else []
    # puppets live on the floor of the nave in this look
    pi = []
    for it in items:
        it = dict(it)
        if it['kind'] == 'god':
            it['tip'] = (it['tip'][0], it['tip'][1] - 10)
        elif it['plane'] == 'window':
            it['y'] = 500.0
        else:
            it['y'] = 530.0
        it['plane'] = 'window'
        pi.append(it)
    pdx = -cx / Z_PUP
    pm = T.draw_items(pi, planes=('window',), dx=pdx)['window']
    # the puppet's projection onto the glass decides which pieces it warms
    wdx = -cx / Z_WIN
    proj = place(pm, 1 / ZOOM, -(wdx + 96) / ZOOM, -8 / ZOOM)
    g2, L, it_, touch = C.couple(g, proj)
    E = C.glass_emission(g2, T.backlight(t))
    wall = np.repeat(C.stone()[..., None], 3, 2) * 0.8
    wall[440:] = 0.02
    win = wall.copy()
    gm = w.inside & ~w.lead
    win[gm] = E[gm]
    win[w.lead] = C.LEAD_RGB
    # place the window plane
    ox, oy = 96 + wdx, 8
    WIN = place(win, ZOOM, ox, oy, fill=-1.0)
    WIN[WIN < 0] = 0.035
    EM = place(E, ZOOM, ox, oy)
    fog = fog_field(t)
    sx, sy, lev = T.sun(t)
    shafts = zoom_blur(C.blur(EM, 6), 480 + wdx, 60, n=14, k=0.75) * fog[..., None] * 0.9
    pool = floor_project(E, wdx) * 0.55
    pool[:372] = 0
    pool += C.deposit_layer(t) * 0.0
    dep = C.deposit_layer(t)
    depB = place(dep, 1.0, wdx * 0.6, 20)
    pool += depB
    # puppet shadows: the puppets stand in the pool; their shadow falls toward camera
    sh = place(pm, 1.0, 0, 0)
    shadow = np.zeros_like(sh)
    shp = sh[200:540]
    shadow_img = np.asarray(Image.fromarray(shp).resize((G.W, 120), Image.BILINEAR)).astype(np.float32)
    shadow[500 - 0:500 + 40] = shadow_img[::-1][:40] if shadow_img.shape[0] >= 40 else 0
    pool *= (1 - 0.85 * ndimage.gaussian_filter(shadow, 3))[..., None]
    floor_base = np.zeros_like(WIN); floor_base[372:] = 0.02
    WIN = np.where((np.arange(G.H) >= 372)[:, None, None], floor_base, WIN)
    back = defocus(WIN, Z_WIN, t) * 0.82 + 0.28 * defocus(pool, 7.0, t) + 0.30 * C.blur(EM, 30)
    back += shafts * 0.32
    # puppets: silhouettes whose alpha is the light behind them (mutualism, optical)
    lum = back.mean(2)
    pa = defocus(pm, Z_PUP, t)
    alpha = pa * np.clip((lum - 0.03) / 0.10, 0, 1)
    img = back * (1 - alpha[..., None]) + alpha[..., None] * 0.01
    # fog in front of the puppets catches the shafts too (depth audio's visual twin)
    img += 0.12 * shafts * fog[..., None]
    # foreground occluders: pillars + lamp chain, near, defocused
    fg = np.zeros((G.H, G.W), np.float32)
    fdx = int(-cx / Z_FG)
    for x0 in (-40, 860):
        xa = x0 + fdx
        fg[:, max(xa, 0):max(min(xa + 140, G.W), 0)] = 1
    cxl = 600 + fdx
    if 0 < cxl < G.W:
        fg[0:150, cxl - 2:cxl + 2] = 1
        yy, xx = np.mgrid[0:G.H, 0:G.W]
        fg[((xx - cxl) / 22.0) ** 2 + ((yy - 165) / 18.0) ** 2 <= 1] = 1
    fga = defocus(fg, Z_FG, t, kpx=24.0)
    img = img * (1 - 0.96 * fga[..., None]) + fga[..., None] * 0.006
    if t >= T.END:
        img[:] = 0
    if info is not None:
        info.update(iterations=it_, flood=int(L.sum()), focus=focus(t))
    return C.to8(img)


if __name__ == '__main__':
    for t in map(float, sys.argv[1:]):
        Image.fromarray(render(t)).save(f'/tmp/claude-0/s/643520473045/scratchpad/b_{t:.2f}.png')
