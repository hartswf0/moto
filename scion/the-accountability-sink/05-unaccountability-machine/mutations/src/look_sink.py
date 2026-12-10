"""LOOK I · THE DRIP HOMEOSTAT (S111 x IOW:S026 Drip Music). Album motif: the
basement sink (film 10).

Mechanism: plan view of a basement bench. Four water troughs (Ashby's units
really did use troughs of water) and, below them, the basement sink. The
water surface is a damped 2-D wave equation on a 240x135 grid (4 px cells),
rendered by an optical model: the floor texture is refracted through the
surface normal (offset = depth * grad h) and lit by one specular light.
Every drop of the drip score (homeo.drip_score) is an impulse in the wave
field AND a volume added to a trough. Needles are the homeostat's x_i
(homeo.simulate), dragged through the water (they leave a wake). When a
relay steps, its drain opens and the trough's water runs to the sink:
the sink's level is the integral of every return to centre. Nothing is
keyframed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import map_coordinates, zoom
import homeo
from mcommon import W, H, FPS, font

CELL = 4
GW, GH = W // CELL, H // CELL                    # 240 x 135
TR = [(10 + i * 56, 14, 10 + i * 56 + 50, 58) for i in range(4)]   # grid rects (x0,y0,x1,y1)
SK = (40, 84, 200, 128)
WAVE_C2, DAMP, STEPS = 0.22, 0.006, 3

GENOME = dict(grid="240x135 (4 px)", wave_c2=WAVE_C2, damping=DAMP, steps_per_frame=STEPS,
              refraction_px_per_unit_depth=7.0, drip_score="tap every 2nd beat (0.035) + lyric drops",
              drain="opens while a relay steps; q = 1.1 (L - 0.55) per s", band_B=homeo.B)


def _mask():
    m = np.zeros((GH, GW), bool)
    for x0, y0, x1, y1 in TR + [SK]:
        m[y0:y1, x0:x1] = True
    return m


MASK = _mask()


def _texture(under=False):
    """Floor of the world, in full resolution RGB float. under=True extends
    each vessel's floor 14 px past its wall (what refraction may sample)."""
    e = 14 if under else 0
    rng = np.random.default_rng(7)
    img = Image.new("RGB", (W, H), (34, 36, 38))
    d = ImageDraw.Draw(img)
    # basement concrete
    n = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    n = zoom(n, 2, order=1)[:H, :W]
    base = np.array(img, np.float32) + n[..., None] * 5
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    f = font(10)
    for i, (x0, y0, x1, y1) in enumerate(TR):
        X0, Y0, X1, Y1 = x0 * CELL, y0 * CELL, x1 * CELL, y1 * CELL
        d.rectangle([X0 - e, Y0 - e, X1 + e, Y1 + e], fill=(150, 112, 70))          # copper-lined trough
        for k in range(-e, X1 - X0 + e, 8):                                # electrode scale
            d.line([X0 + k, Y0 - e, X0 + k, Y1 + e], fill=(128, 94, 58), width=1)
        for k in range(-e - 2, Y1 - Y0 + e, 24):
            d.line([X0 - e, Y0 + k, X1 + e, Y0 + k], fill=(170, 132, 88), width=1)
        cx = (X0 + X1) // 2
        d.line([cx, Y0 - e, cx, Y1 + e], fill=(220, 200, 160), width=1)      # centre mark
        if not under:
            d.rectangle([X0 - 3, Y0 - 3, X1 + 3, Y1 + 3], outline=(18, 18, 20), width=3)
    X0, Y0, X1, Y1 = [v * CELL for v in SK]
    d.rounded_rectangle([X0 - 6, Y0 - 6, X1 + 6, Y1 + 6], 22, fill=(205, 203, 190), outline=(14, 14, 16), width=3)
    d.rounded_rectangle([X0 - e, Y0 - e, X1 + e, Y1 + e], 16, fill=(226, 224, 212))
    for k in range(X0 + 20, X1 - 10, 46):                             # enamel stains
        d.ellipse([k, Y0 + 30 + (k % 23), k + 30, Y0 + 52 + (k % 17)], fill=(206, 196, 168))
    cx, cy = (X0 + X1) // 2, (Y0 + Y1) // 2
    for r, c in ((22, (120, 116, 108)), (16, (40, 38, 36)), (6, (10, 10, 10))):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    for a in range(0, 360, 45):
        d.line([cx, cy, cx + 16 * math.cos(math.radians(a)), cy + 16 * math.sin(math.radians(a))], fill=(90, 88, 84), width=2)
    a = np.array(img, np.float32) / 255.0
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1.0 - 0.45 * (((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.35) / H) ** 2) * 2.2   # one bulb overhead
    return a * np.clip(vig, 0.35, 1)[..., None]


TEX = None
TEXU = None


def tap_pos(unit, k):
    x0, y0, x1, y1 = TR[unit]
    r = np.random.default_rng(1000 + k)
    return x0 + 8 + r.uniform(0, x1 - x0 - 16), y0 + 6 + r.uniform(0, 14)


def needle_geom(unit, x):
    x0, y0, x1, y1 = TR[unit]
    px, py = (x0 + x1) / 2 * CELL, y1 * CELL + 10          # pivot below the trough rim
    ang = math.radians(x * 52)
    L = (y1 - y0) * CELL * 0.92
    return (px, py), (px + L * math.sin(ang), py - L * math.cos(ang))


class Sim:
    def __init__(self):
        global TEX, TEXU
        if TEX is None:
            TEX = _texture(); TEXU = _texture(under=True)
        self.r = homeo.run()
        self.h = np.zeros((GH, GW)); self.hp = np.zeros((GH, GW))
        self.f = -1
        self.di = 0
        self.prev_tip = [None] * 4
        yy, xx = np.mgrid[0:GH, 0:GW]
        self.yy, self.xx = yy, xx

    def _impulse(self, gx, gy, amp, rad=1.6):
        x0, x1 = int(max(0, gx - 6)), int(min(GW, gx + 7))
        y0, y1 = int(max(0, gy - 6)), int(min(GH, gy + 7))
        g = np.exp(-((self.xx[y0:y1, x0:x1] - gx) ** 2 + (self.yy[y0:y1, x0:x1] - gy) ** 2) / (2 * rad ** 2))
        self.h[y0:y1, x0:x1] -= amp * g

    def advance(self, f):
        r = self.r
        while self.f < f:
            self.f += 1
            t1 = (self.f + 1) / FPS
            drops = r["drops"]
            while self.di < len(drops) and drops[self.di]["t"] < t1:
                d = drops[self.di]
                gx, gy = tap_pos(d["unit"], self.di if d["kind"] != "tap" else d["unit"])
                self._impulse(gx, gy, 22.0 * d["vol"] + 1.2, rad=1.2 + 3 * d["vol"])
                self.di += 1
            s = min(self.f * homeo.SUB, len(r["S"]) - 1)
            for i in range(4):                                # drain outflow into the sink
                if r["drain"][s, i]:
                    q = homeo.QDRAIN * max(r["L"][s, i] - homeo.LMIN, 0)
                    ix = SK[0] + 20 + i * 40
                    self._impulse(ix + 3 * math.sin(self.f * 1.7 + i), SK[1] + 3, 0.5 + 1.6 * q, rad=1.4)
                (bx, by), (tx, ty) = needle_geom(i, r["x"][s, i])  # needle wake
                if self.prev_tip[i] is not None:
                    sp = math.hypot(tx - self.prev_tip[i][0], ty - self.prev_tip[i][1])
                    if sp > 0.5:
                        for u in (0.55, 0.8, 1.0):
                            gx = (bx + u * (tx - bx)) / CELL; gy = (by + u * (ty - by)) / CELL
                            if MASK[int(min(GH - 1, gy)), int(min(GW - 1, gx))]:
                                self._impulse(gx, gy, 0.05 * sp, rad=1.3)
                self.prev_tip[i] = (tx, ty)
            for _ in range(STEPS):
                lap = (np.roll(self.h, 1, 0) + np.roll(self.h, -1, 0) + np.roll(self.h, 1, 1) + np.roll(self.h, -1, 1) - 4 * self.h)
                hn = (2 - DAMP) * self.h - (1 - DAMP) * self.hp + WAVE_C2 * lap
                hn[~MASK] = 0
                self.hp, self.h = self.h, hn

    def render(self, f, hud=True):
        self.advance(f)
        r = self.r
        s = min(f * homeo.SUB, len(r["S"]) - 1)
        L = r["L"][s]; S = r["S"][s]
        # depth map (full res): trough depth ~ L, sink depth ~ S
        depth = np.zeros((GH, GW))
        for i, (x0, y0, x1, y1) in enumerate(TR):
            depth[y0:y1, x0:x1] = L[i]
        depth[SK[1]:SK[3], SK[0]:SK[2]] = 0.05 + 0.30 * S
        hs = zoom(self.h, CELL, order=1)
        dp = zoom(depth, CELL, order=0)
        mk = zoom(MASK.astype(float), CELL, order=0) > 0.5
        gy, gx = np.gradient(hs)
        k = 7.0 * dp
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        oy = np.clip(k * gy * 6, -9, 9); ox = np.clip(k * gx * 6, -9, 9)
        sy = np.clip(yy + oy, 0, H - 1); sx = np.clip(xx + ox, 0, W - 1)
        ref = np.stack([map_coordinates(TEXU[..., c], [sy, sx], order=1) for c in range(3)], -1)
        # water body colour: absorbs red with depth (greenish basement water)
        absorb = np.exp(-dp[..., None] * np.array([0.60, 0.28, 0.36]))
        tint = np.array([0.16, 0.24, 0.20])
        water = ref * absorb + tint * (1 - absorb) * 0.6
        nz = 1.0 / np.sqrt(1 + (gx * 6) ** 2 + (gy * 6) ** 2)
        lx, ly, lz = -0.45, -0.55, 0.70
        spec = np.clip((-gx * 6 * lx - gy * 6 * ly + lz) * nz, 0, 1) ** 40
        diff = np.clip((-gx * 6 * lx - gy * 6 * ly + lz) * nz / lz, 0.55, 1.5)
        water = water * diff[..., None] + spec[..., None] * 0.8
        img = np.where(mk[..., None], water, TEX)
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        fs = font(11); fb = font(12, bold=True)
        # drain pipes trough -> sink
        for i, (x0, y0, x1, y1) in enumerate(TR):
            px0, py0 = x1 * CELL - 14, y1 * CELL + 4
            ix = (SK[0] + 20 + i * 40) * CELL
            pts = [(px0, py0), (px0, py0 + 28), (ix, py0 + 28), (ix, SK[1] * CELL + 6)]
            d.line(pts, fill=(70, 72, 74), width=7)
            if r["drain"][s, i]:
                ph = (f * 6) % 16
                seg = [(px0, py0 + k2) for k2 in range(int(ph), 28, 16)]
                for (a, b) in seg:
                    d.line([a, b, a, b + 7], fill=(150, 190, 170), width=3)
                for k2 in range(int(ph), int(SK[1] * CELL + 6 - py0 - 28), 16):
                    d.line([ix, py0 + 28 + k2, ix, py0 + 35 + k2], fill=(150, 190, 170), width=3)
            # valve
            d.ellipse([px0 - 6, py0 + 22, px0 + 6, py0 + 34], fill=(200, 60, 40) if r["drain"][s, i] else (60, 60, 60))
        # needles + essential band marks
        for i, (x0, y0, x1, y1) in enumerate(TR):
            for sgn in (-1, 1):
                (bx, by), (tx, ty) = needle_geom(i, sgn * homeo.B)
                d.line([tx - 3, ty, tx + 3, ty], fill=(240, 230, 200), width=2)
            (bx, by), (tx, ty) = needle_geom(i, r["x"][s, i])
            d.line([bx + 3, by + 3, tx + 3, ty + 3], fill=(10, 14, 12), width=3)
            d.line([bx, by, tx, ty], fill=(236, 236, 228), width=2)
            d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(30, 30, 32), outline=(200, 200, 190))
            if hud:
                ok = abs(r["x"][s, i]) < homeo.B
                lab = "U%d pos%02d x%+.2f %s" % (i + 1, r["pos"][s, i], r["x"][s, i], "OK" if ok else "STEP")
                d.text((x0 * CELL, y0 * CELL - 14), lab, font=fs, fill=(210, 210, 200) if ok else (240, 110, 80))
                d.text((x0 * CELL + 2, y1 * CELL - 14), "L %.2f" % L[i], font=fs, fill=(240, 236, 220))
        if hud:
            X0, Y0, X1, Y1 = [v * CELL for v in SK]
            d.text((X0, Y1 + 10), "BASEMENT SINK  %.2f  (every return to centre ends here)" % S, font=fb, fill=(226, 220, 196))
            dr = sum(dd["vol"] for dd in r["drops"] if dd["t"] <= f / FPS)
            d.text((X1 + 22, Y0 + 4), "dripped %.2f" % dr, font=fs, fill=(190, 190, 180))
            d.text((X1 + 22, Y0 + 20), "troughs %.2f" % L.sum(), font=fs, fill=(190, 190, 180))
            d.text((X1 + 22, Y0 + 36), "sink    %.2f" % S, font=fs, fill=(190, 190, 180))
            d.text((X1 + 22, Y0 + 52), "balance %+.0e" % r["cons"][s], font=fs, fill=(140, 200, 160))
            d.text((10, H - 18), "t %.2f s   steps %d" % (f / FPS, sum(1 for st in r["steps"] if st["t"] <= f / FPS)),
                   font=fs, fill=(150, 150, 140))
        return im
