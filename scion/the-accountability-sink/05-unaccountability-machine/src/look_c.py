"""LOOK C · THE TURK'S CABINET (attribution split, S080 x S111).

Mechanism: the homeostat is run with policy 'operator': its uniselectors
may step ONLY on frames where the hidden archive feed (real hands, cut on
measured events) has a measured motion peak. The cabinet face shows needles
returning to centre, an apparent autonomy. The door is pried open a little
by every lyric line after 40.38 s and swings fully open on "Who is
responsible..." (64.70 s), showing the hand that supplied each step. A
two-lane ledger (CLAIM = needle steps, OPERATOR = hand peaks) links every
step to its cause: the autonomy claim is audited frame by frame.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
import homeostat as hs
import edit
from common import W, H, FPS, NFR, LINES, font, clip_at, clip_motion, CLIP_FPS, USABLE, short
from draw import glow, PHOS, AMBER, RED, needle_angle, uniselector, frame_to_rgb, clock

T_OPEN = 64.70
_S = None


def run():
    global _S
    if _S is not None:
        return _S
    led = edit.ledger(hands_only=True)
    mot = np.zeros(NFR + 1); src = []
    for f in range(NFR + 1):
        sid, ct, cur = edit.source_at(f / FPS, led)
        m = clip_motion(sid)
        mot[f] = m[min(len(m) - 1, int(round(ct * CLIP_FPS)))]
        src.append((sid, ct, cur["t0"]))
    peaks = []
    for f in range(4, NFR - 3):
        seg = mot[f - 4:f + 5]
        same = all(src[g][2] == src[f][2] for g in range(f - 4, f + 5))   # not across a cut
        if same and mot[f] == seg.max() and mot[f] > 1.6 * np.median(seg) and mot[f] > 1.5:
            peaks.append(f)
    tr = hs.simulate("operator", operator_frames=peaks)
    tr_auto = hs.simulate("auto")
    _S = dict(led=led, mot=mot, src=src, peaks=peaks, tr=tr, tr_auto=tr_auto)
    return _S


def door(t):
    if t >= T_OPEN:
        return min(1.0, 0.56 + (t - T_OPEN) / 0.8 * 0.44)
    n = sum(1 for l in LINES if 40.38 - 1e-3 <= l["t0"] <= t)
    o = 0.0
    for l in LINES:
        if 40.38 - 1e-3 <= l["t0"] <= t:
            o += 0.056 * min(1.0, (t - l["t0"]) / 0.35)
    return min(o, 0.56)


def frame(t):
    S = run(); tr = S["tr"]
    f = min(int(round(t * FPS)), NFR)
    x, pos, out = tr["x"][f], tr["pos"][f], tr["out"][f]
    base = Image.new("RGB", (W, H), (10, 11, 12))
    X0, X1, Y0, Y1 = 140, 820, 70, 410
    XM = (X0 + X1) // 2
    # hidden chamber: real archive hands (only visible through the door)
    sid, ct, _ = S["src"][f]
    img = clip_at(sid, ct)
    cw, ch = X1 - XM, Y1 - Y0
    cx0, cy0, cx1, cy1 = USABLE[sid]["crop"]
    sub = img[int(cy0 * 240):int(cy1 * 240), int(cx0 * 320):int(cx1 * 320)]
    ch_img = frame_to_rgb(sub, tint=(1.0, 0.84, 0.62), lift=0.04).resize((cw, ch), Image.BILINEAR)
    o = door(t)
    th = math.acos(max(0.0, 1.0 - o))           # swing angle whose projection reveals o of the bay
    dw = cw * math.cos(th)                     # projected door width, hinge at X1
    vis = int(cw - dw)                         # chamber revealed from the left edge of the bay
    mask = Image.new("L", (cw, ch), 0)
    md = ImageDraw.Draw(mask)
    md.rectangle([0, 0, max(0, vis), ch], fill=255)
    # light leak: even with the door shut, the operator's motion leaks through the seam
    leak = float(np.clip(S["mot"][f] / 12.0, 0, 1))
    md.rectangle([0, 0, 3 + int(5 * leak), ch], fill=int(90 + 140 * leak))
    base.paste(ch_img, (XM, Y0), mask)
    lay = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(lay)
    ph = tuple(int(c * 0.8) for c in PHOS)
    # cabinet carcass (front elevation, Racknitz-like hatching on the left)
    d.rectangle([X0, Y0, X1, Y1], outline=PHOS, width=2)
    d.line([XM, Y0, XM, Y1], fill=PHOS, width=2)
    for yy in range(Y1 + 8, Y1 + 40, 6):
        d.line([X0, yy, X1, yy], fill=(40, 60, 36))
    d.rectangle([X0, Y1, X1, Y1 + 46], outline=ph)                          # drawer
    for lx in (X0 + 12, X1 - 24):
        d.rectangle([lx, Y1 + 46, lx + 12, Y1 + 62], outline=ph)            # legs
    # face: 4 needles
    for i in range(4):
        cx = X0 + 85 + (i % 2) * 170; cy = Y0 + 120 + (i // 2) * 160; R = 62
        col = RED if out[i] else PHOS
        span = math.radians(70)
        d.arc([cx - R, cy - R, cx + R, cy + R], start=-90 - 70, end=-90 + 70, fill=ph, width=1)
        d.arc([cx - R + 10, cy - R + 10, cx + R - 10, cy + R - 10], start=-90 - 70, end=-90 + 70, fill=ph, width=1)
        for sg in (-1, 1):
            a = needle_angle(sg * hs.BOUND)
            d.line([cx + (R - 14) * math.sin(a), cy - (R - 14) * math.cos(a), cx + (R + 6) * math.sin(a), cy - (R + 6) * math.cos(a)], fill=RED)
        a = needle_angle(x[i])
        d.line([cx, cy, cx + (R + 2) * math.sin(a), cy - (R + 2) * math.cos(a)], fill=col, width=3)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=col)
        uniselector(d, cx + 58, cy - 78, 12, int(pos[i]), col=ph, hot=RED, lit=bool(out[i]))
    # the door (swings toward the viewer, hinge on the right)
    hx = X1; lx = hx - dw; persp = 26 * math.sin(th)
    poly = [(lx, Y0 - persp), (hx, Y0), (hx, Y1), (lx, Y1 + persp)]
    if dw > 2:
        dl = Image.new("L", (W, H), 0); ImageDraw.Draw(dl).polygon(poly, fill=255)
        base.paste((16, 18, 17), (0, 0), dl)
        d.polygon(poly, outline=PHOS)
        nh = 14
        for k in range(1, nh):
            u = k / nh
            d.line([lx, Y0 - persp + u * (Y1 - Y0 + 2 * persp), hx, Y0 + u * (Y1 - Y0)], fill=(44, 66, 40))
        kx = lx + dw * 0.18; ky = (Y0 + Y1) / 2
        d.ellipse([kx - 5, ky - 9, kx + 5, ky + 1], outline=PHOS); d.line([kx, ky, kx, ky + 12], fill=PHOS)
    # the seam: the operator's motion leaks as light along the door's free edge
    sx = hx - dw
    sc = tuple(int(c * (0.25 + 0.75 * leak)) for c in AMBER)
    d.line([sx, Y0 + 4, sx, Y1 - 4], fill=sc, width=2 + int(3 * leak))
    # audit ledger: last 12 s
    LX0, LX1, span = 60, 900, 12.0
    lanes = {"CLAIM": 486, "OPERATOR": 516}
    fz = font(11)
    for name, yy in lanes.items():
        d.line([LX0, yy, LX1, yy], fill=(60, 80, 56))
        d.text((LX1 + 6, yy - 7), name, fill=ph, font=fz)
    f0 = max(0, f - int(span * FPS))
    def xf(ff):
        return LX1 - (f - ff) / (span * FPS) * (LX1 - LX0)
    for p in S["peaks"]:
        if f0 <= p <= f:
            d.line([xf(p), lanes["OPERATOR"] - 6, xf(p), lanes["OPERATOR"] + 6], fill=AMBER, width=2)
    for st in tr["steps"]:
        if f0 <= st["frame"] <= f:
            xx = xf(st["frame"])
            d.line([xx, lanes["CLAIM"] - 8, xx, lanes["CLAIM"] + 8], fill=RED, width=2)
            d.line([xx, lanes["CLAIM"] + 8, xx, lanes["OPERATOR"] - 6], fill=(120, 60, 50))
    d.text((X0, Y0 - 24), "AUTOMATON  ·  DOOR %3d%%  ·  %s" % (int(round(o * 100)), clock(t)), fill=ph, font=font(12))
    if o > 0.15:
        d.text((XM + 8, Y1 - 20), "OPERATOR CH. · SRC %s" % short(sid), fill=AMBER, font=font(10))
    return glow(base, lay, 2, 0.8)
