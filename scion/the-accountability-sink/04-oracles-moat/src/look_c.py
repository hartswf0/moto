"""LOOK C  "THE PINHOLE WINDOW" (new mechanism; MESA:M1 x PAE:002 x PAE:005).

Mechanism: the shadow theatre is BEHIND the glass, and every leaded piece is
its own pinhole lens. A pixel p in piece i (pinhole centre c_i) sees stage
plane k at
        s_k = c_i + a_k (c_i - C0 - v) - m (p - c_i)
i.e. an inverted, minified view (m) of the stage around its own position,
shifted per plane by the plane's depth parallax a_k and the viewer offset v.
The glass never moves; the cames bound 400+ tiny cameras, each projecting the
same play upside-down in its own colour, with depth-correct parallax between
pieces (a static light field cut in lead).
Mutualism: a piece that is dark is a closed pinhole: the play cannot be seen
through it; and the glass changes (warms) only where a pinhole is looking at
a puppet (same fixed point as A, on the puppet as SEEN through the pinholes).
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import functools
import numpy as np
from PIL import Image, ImageDraw
import glass as G
import timeline as T
import common as C
import look_a

NAME = 'C  The Pinhole Window'
M = 5.0                      # minification, inverted: each pinhole sees the whole play
A_FAR, A_PUP, A_NEAR = 0.10, 0.30, 0.55
C0 = np.array([480.0, 230.0])
STAGE_SCALE = 1.0
STAGE_PIVOT = (300.0, 430.0)
VIGNETTE = 0.6


@functools.lru_cache(maxsize=1)
def skyline():
    """far plane: the holding company's barns and silos, cut in black card."""
    im = Image.new('L', (G.W * 2, G.H * 2), 0); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(7)
    x = 0
    while x < G.W * 2:
        wdt = int(rng.integers(50, 130)); h = int(rng.integers(260, 640))
        base = 2 * 470
        if rng.random() < 0.45:   # silo
            d.rectangle([x, base - h, x + wdt * 0.6, base], fill=255)
            d.ellipse([x, base - h - wdt * 0.3, x + wdt * 0.6, base - h + wdt * 0.3], fill=255)
        else:                      # barn
            d.rectangle([x, base - h * 0.6, x + wdt, base], fill=255)
            d.polygon([(x - 6, base - h * 0.6), (x + wdt / 2, base - h * 0.85), (x + wdt + 6, base - h * 0.6)], fill=255)
        x += wdt + int(rng.integers(4, 30))
    return np.asarray(im.resize((G.W, G.H), Image.BOX), np.float32) / 255.0


@functools.lru_cache(maxsize=1)
def nearplane():
    """near plane: Reiniger's gate and grass, just behind the glass."""
    im = Image.new('L', (G.W * 2, G.H * 2), 0); d = ImageDraw.Draw(im)
    for x in range(380, 1560, 70):
        d.rectangle([x, 2 * 372, x + 6, 2 * 470], fill=255)
        d.polygon([(x - 2, 2 * 372), (x + 4, 2 * 360), (x + 10, 2 * 372)], fill=255)
    d.rectangle([380, 2 * 386, 1560, 2 * 390], fill=255)
    rng = np.random.default_rng(9)
    for x in range(0, G.W * 2, 6):
        h = int(rng.integers(10, 40))
        d.polygon([(x, 2 * 470), (x + 3 + rng.integers(-6, 6), 2 * 470 - h), (x + 6, 2 * 470)], fill=255)
    d.rectangle([0, 2 * 468, G.W * 2, G.H * 2], fill=255)
    return np.asarray(im.resize((G.W, G.H), Image.BOX), np.float32) / 255.0


def stage_target(items):
    """where the pinholes look (Norstein's attention): the acting puppet, else the stage centre."""
    pts = []
    for it in items:
        if it['plane'] != 'window':
            continue
        if it['kind'] == 'god':
            pts.append((it['tip'][0], it['tip'][1] + 40))
        else:
            pts.append((it['x'] + 20, it['y'] - 70))
    if not pts:
        return np.array([480.0, 330.0])
    return np.mean(np.array(pts), 0)


def _sample(img, sx, sy):
    xi = np.clip(np.round(sx).astype(np.int32), 0, G.W - 1)
    yi = np.clip(np.round(sy).astype(np.int32), 0, G.H - 1)
    return img[yi, xi]


def render(t, puppets=True, info=None, v=(0.0, 0.0)):
    w = G.cut()
    g, broken, flare = T.light(t)
    items = T.stage(t) if puppets else []
    # the stage puppets stand behind the glass on the same contact planes
    pm = T.draw_items([dict(it, plane='window') for it in items if it['plane'] == 'window'], planes=('window',))['window']
    import look_b
    pm = look_b.place(pm, STAGE_SCALE, STAGE_PIVOT[0] * (1 - STAGE_SCALE), STAGE_PIVOT[1] * (1 - STAGE_SCALE))   # the stage is bigger than the glass
    lab = w.label
    cx = w.cx[lab].astype(np.float32); cy = w.cy[lab].astype(np.float32)
    yy, xx = np.mgrid[0:G.H, 0:G.W].astype(np.float32)
    dx, dy = xx - cx, yy - cy
    vx, vy = v
    S0 = stage_target(items)
    def coords(a):
        return (S0[0] + a * (cx - C0[0] - vx) - M * dx, S0[1] + a * (cy - C0[1] - vy) - M * dy)
    fx, fy = coords(A_FAR); px, py = coords(A_PUP); nx, ny = coords(A_NEAR)
    B = np.asarray(Image.fromarray(T.backlight(t)).resize((G.W, G.H), Image.BILINEAR))
    sky = _sample(B, fx, fy)
    tr = (1 - 0.92 * _sample(skyline(), fx, fy)) * (1 - _sample(pm, px, py)) * (1 - 0.97 * _sample(nearplane(), nx, ny))
    seen = _sample(pm, px, py) * w.inside
    g2, L, it_, touch = C.couple(g, seen)
    # each piece is a lens: brightest at its pinhole axis, falling off to its lead
    rad = np.sqrt(w.area / np.pi)[lab].astype(np.float32)
    vig = np.clip(1 - VIGNETTE * (dx * dx + dy * dy) / (rad * rad + 1), 0.15, 1)
    E = w.rgb[lab] * (g2[lab] * sky * tr * vig * w.texture * 1.25)[..., None]
    gm = w.inside & ~w.lead
    E[~gm] = 0
    bloom = 0.30 * C.blur(E, 10) + 0.45 * C.blur(E, 48)
    img = np.repeat(C.stone()[..., None], 3, 2) + bloom
    fl = 0.20 * look_a.floor_spill(E) + C.deposit_layer(t)
    img[440:] += fl[440:]
    img[gm] = E[gm] + 0.25 * bloom[gm]
    img[w.lead] = C.LEAD_RGB
    if t >= T.END:
        img[:] = 0
    if info is not None:
        info.update(iterations=it_, flood=int(L.sum()))
    return C.to8(img)


if __name__ == '__main__':
    for t in map(float, sys.argv[1:]):
        Image.fromarray(render(t)).save(f'/tmp/claude-0/s/643520473045/scratchpad/c_{t:.2f}.png')
