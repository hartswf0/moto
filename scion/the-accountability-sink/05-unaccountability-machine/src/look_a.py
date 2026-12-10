"""LOOK A · ASHBY PLATE. The homeostat as a live engineering drawing.

Mechanism: the S111 simulation (homeostat.simulate, policy 'auto') is drawn
every frame as ink on paper: four water troughs with magnet needles, the
couplings a_ij as wires whose weight and colour are the matrix entries,
four uniselectors, and a pen recorder that writes the needle traces on the
measured beat grid. Nothing is keyframed: every mark is a state variable.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import homeostat as hs
from common import W, H, FPS, GRID, font, LINES, is_question
from draw import uniselector, needle_angle, RED, clock

PAPER = (233, 227, 210)
INK = (28, 30, 36)
WASH = (176, 196, 204)
SS = 2

_TR = None


def trace():
    global _TR
    if _TR is None:
        _TR = hs.simulate("auto")
    return _TR


UNIT_C = [(160, 150), (450, 150), (160, 395), (450, 395)]


def frame(t):
    tr = trace()
    f = min(int(round(t * FPS)), len(tr["x"]) - 1)
    x, pos, A, out = tr["x"][f], tr["pos"][f], tr["A"][f], tr["out"][f]
    im = Image.new("RGB", (W * SS, H * SS), PAPER)
    d = ImageDraw.Draw(im)
    s = SS
    # faint drafting grid
    for gx in range(0, W, 24):
        d.line([gx * s, 0, gx * s, H * s], fill=(222, 215, 196), width=1)
    for gy in range(0, H, 24):
        d.line([0, gy * s, W * s, gy * s], fill=(222, 215, 196), width=1)
    # couplings first (under the units)
    for i in range(4):
        for j in range(4):
            if i == j:
                continue
            a = A[i, j] * hs.GAIN
            (x0, y0), (x1, y1) = UNIT_C[j], UNIT_C[i]
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            nx, ny = -(y1 - y0), (x1 - x0)
            L = math.hypot(nx, ny) + 1e-9
            off = 22 if i > j else -22
            cx, cy = mx + nx / L * off, my + ny / L * off
            pts = [((1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u * u * x1,
                    (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u * u * y1) for u in np.linspace(0, 1, 24)]
            col = RED if a < 0 else INK
            wdt = max(1, int(abs(a) * 2.2 * s))
            d.line([(px * s, py * s) for px, py in pts], fill=col, width=wdt)
            # arrowhead near target
            px, py = pts[-5]; qx, qy = pts[-3]
            ang = math.atan2(qy - py, qx - px)
            for sgn in (-1, 1):
                d.line([qx * s, qy * s, (qx - 9 * math.cos(ang + sgn * 0.5)) * s, (qy - 9 * math.sin(ang + sgn * 0.5)) * s], fill=col, width=max(1, s))
    # units
    for i, (cx, cy) in enumerate(UNIT_C):
        R = 96
        box = [cx - 125, cy - 108, cx + 125, cy + 90]
        d.rectangle([b * s for b in box], fill=PAPER, outline=INK, width=2 * s)
        px, py = cx, cy + 60
        # trough: annular sector, water wash
        span = math.radians(70)
        poly = []
        for a in np.linspace(-span, span, 40):
            poly.append(((px + (R + 10) * math.sin(a)) * s, (py - (R + 10) * math.cos(a)) * s))
        for a in np.linspace(span, -span, 40):
            poly.append(((px + (R - 14) * math.sin(a)) * s, (py - (R - 14) * math.cos(a)) * s))
        d.polygon(poly, fill=WASH, outline=INK)
        # bound marks
        for sg in (-1, 1):
            a = needle_angle(sg * hs.BOUND)
            d.line([(px + (R - 20) * math.sin(a)) * s, (py - (R - 20) * math.cos(a)) * s,
                    (px + (R + 18) * math.sin(a)) * s, (py - (R + 18) * math.cos(a)) * s], fill=RED, width=s)
        d.line([px * s, (py - R - 18) * s, px * s, (py - R + 22) * s], fill=INK, width=s)
        # needle (+ ghost of last 0.5 s)
        for k, alpha in ((12, (200, 192, 176)), (6, (170, 165, 150)), (0, INK)):
            fx = max(0, f - k)
            a = needle_angle(tr["x"][fx][i])
            d.line([px * s, py * s, (px + (R + 4) * math.sin(a)) * s, (py - (R + 4) * math.cos(a)) * s],
                   fill=alpha, width=(3 if k == 0 else 2) * s)
        a = needle_angle(x[i])
        mx, my = px + (R - 2) * math.sin(a), py - (R - 2) * math.cos(a)
        d.rectangle([(mx - 5) * s, (my - 5) * s, (mx + 5) * s, (my + 5) * s], fill=INK)
        d.ellipse([(px - 6) * s, (py - 6) * s, (px + 6) * s, (py + 6) * s], fill=INK)
        # uniselector + relay coil
        uniselector(d, (cx + 92) * s, (cy - 72) * s, 26 * s, int(pos[i]), col=INK, lit=bool(out[i]), w=s)
        coil = [(cx - 112) * s, (cy - 98) * s, (cx - 86) * s, (cy - 84) * s]
        d.rectangle(coil, fill=RED if out[i] else PAPER, outline=INK, width=s)
        d.text(((cx - 112) * s, (cy - 80) * s), "U%d" % (i + 1), fill=INK, font=font(11 * s, bold=True))
        d.text(((cx + 70) * s, (cy - 36) * s), "%02d" % (pos[i] + 1), fill=INK, font=font(10 * s))
    # pen recorder (right)
    rx0, rx1 = 610, 945
    span_s = 10.0
    d.rectangle([rx0 * s, 30 * s, rx1 * s, 505 * s], fill=(240, 236, 222), outline=INK, width=2 * s)
    for b in GRID["beat_times"]:
        if t - span_s <= b <= t:
            bx = rx1 - (t - b) / span_s * (rx1 - rx0)
            d.line([bx * s, 32 * s, bx * s, 503 * s], fill=(214, 206, 186), width=s)
    lanes = [(40 + k * 112, 40 + (k + 1) * 112) for k in range(4)]
    f0 = max(0, f - int(span_s * FPS))
    for i, (y0, y1) in enumerate(lanes):
        yc = (y0 + y1) / 2; amp = (y1 - y0) / 2 - 6
        for sg in (-1, 1):
            yb = yc - sg * hs.BOUND * amp
            for xx in range(rx0, rx1, 8):
                d.line([xx * s, yb * s, (xx + 4) * s, yb * s], fill=RED, width=s)
        pts = []
        for ff in range(f0, f + 1):
            xx = rx1 - (f - ff) / (span_s * FPS) * (rx1 - rx0)
            pts.append((xx * s, (yc - tr["x"][ff][i] * amp) * s))
        if len(pts) > 1:
            d.line(pts, fill=INK, width=2 * s)
        d.text(((rx0 + 4) * s, (y0 + 2) * s), "U%d" % (i + 1), fill=INK, font=font(10 * s))
    for st in tr["steps"]:
        if f0 <= st["frame"] <= f:
            xx = rx1 - (f - st["frame"]) / (span_s * FPS) * (rx1 - rx0)
            y0 = lanes[st["unit"]][0]
            d.line([xx * s, (y0 + 2) * s, xx * s, (y0 + 16) * s], fill=RED, width=2 * s)
    for k in tr["kicks"]:
        if f0 <= k["frame"] <= f:
            xx = rx1 - (f - k["frame"]) / (span_s * FPS) * (rx1 - rx0)
            q = is_question(k["line"])
            d.polygon([(xx * s, 505 * s), ((xx - 6) * s, 520 * s), ((xx + 6) * s, 520 * s)], fill=RED if q else INK)
            if q:
                d.text(((xx - 4) * s, 521 * s), "?", fill=RED, font=font(12 * s, bold=True))
    # title block
    d.rectangle([12 * s, 512 * s, 598 * s, 534 * s], outline=INK, width=s)
    d.text((18 * s, 515 * s), "HOMEOSTAT, SIMULATED · 4 UNITS · UNISELECTOR 25 POS · SEED %d · %s" % (tr["seed"], clock(t)),
           fill=INK, font=font(11 * s))
    return im.resize((W, H), Image.LANCZOS)
