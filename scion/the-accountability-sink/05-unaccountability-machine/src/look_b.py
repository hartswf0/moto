"""LOOK B · THE REGULATED PICTURE (operational image, S235 x S111).

Mechanism: a closed loop in which archive footage is the plant. Four image
regions (quadrants) are MEASURED (mean luminance); each feeds one homeostat
unit; each unit's output is a GAIN applied back to its region. The picture
on screen is the actuator's output, i.e. the image after the machine has
consumed it. Every cut (on a measured lyric onset / section start) is a
luminance disturbance; the uniselector hunts for a wiring that drives every
region back to the setpoint grey. The HUD labels operations, never content:
its class list is empty, so it never "sees" a person (or anything).
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from common import W, H, FPS, NFR, font, clip_at, short
from draw import glow, PHOS, RED, uniselector, grain, frame_to_rgb, clock
import edit

SET, EB, DWELL, STEP = 0.42, 0.35, 0.80, 0.25
NPOS, SEED = 25, 1948
C_DAMP, KE, KC, GX = 2.6, 14.0, 0.4, 1.2
_S = None


def quad_means(img):
    h2, w2 = img.shape[0] // 2, img.shape[1] // 2
    return np.array([img[:h2, :w2].mean(), img[:h2, w2:].mean(), img[h2:, :w2].mean(), img[h2:, w2:].mean()])


def run():
    global _S
    if _S is not None:
        return _S
    led = edit.ledger()
    r = np.random.default_rng(SEED)
    T = r.uniform(-1, 1, size=(4, NPOS, 5))        # col 0: sign/size of own-error feedback; 1..4: couplings
    pos = np.zeros(4, int); x = np.zeros(4); v = np.zeros(4)
    since = np.zeros(4); nxt = np.zeros(4)
    rec = dict(x=[], e=[], L=[], pos=[], out=[], src=[], steps=[])
    for f in range(NFR + 1):
        t = f / FPS
        sid, ct, cur = edit.source_at(t, led)
        L = np.maximum(quad_means(clip_at(sid, ct)), 0.02)
        for _ in range(4):
            g = np.exp(GX * x)
            e = np.log(g * L / SET)
            Wt = np.array([T[i, pos[i]] for i in range(4)])
            acc = -C_DAMP * v - KE * Wt[:, 0] * e + KC * (Wt[:, 1:] @ x)
            v += acc / (FPS * 4); x += v / (FPS * 4)
            hit = np.abs(x) > 1.5; x = np.clip(x, -1.5, 1.5); v[hit] = 0
        g = np.exp(GX * x); e = np.log(g * L / SET)
        out = np.abs(e) > EB
        for i in range(4):
            if not out[i]:
                since[i] = t
            if out[i] and t - since[i] >= DWELL and t >= nxt[i]:
                pos[i] = (pos[i] + 1) % NPOS; nxt[i] = t + STEP
                rec["steps"].append(dict(frame=f, t=round(t, 3), unit=i, pos=int(pos[i])))
        rec["x"].append(x.copy()); rec["e"].append(e.copy()); rec["L"].append(L)
        rec["pos"].append(pos.copy()); rec["out"].append(out); rec["src"].append((sid, ct))
    for k in ("x", "e", "L", "pos", "out"):
        rec[k] = np.array(rec[k])
    rec["ledger"] = led
    _S = rec
    return rec


def frame(t):
    S = run()
    f = min(int(round(t * FPS)), len(S["x"]) - 1)
    sid, ct = S["src"][f]
    img = clip_at(sid, ct)
    g = np.exp(GX * S["x"][f])
    Hh, Ww = img.shape
    gm = np.ones_like(img)
    gm[:Hh // 2, :Ww // 2] = g[0]; gm[:Hh // 2, Ww // 2:] = g[1]
    gm[Hh // 2:, :Ww // 2] = g[2]; gm[Hh // 2:, Ww // 2:] = g[3]
    y = np.clip(img * gm, 0, 1)
    base = frame_to_rgb(y, tint=(0.93, 0.97, 0.92)).resize((W, H), Image.BILINEAR)
    base = grain(base, f, 7)
    bd = ImageDraw.Draw(base)
    for i in range(4):
        qx, qy = (i % 2) * W // 2, (i // 2) * H // 2
        tx = qx + (40 if i % 2 == 0 else 40)
        bd.rectangle([tx - 6, qy + 14, tx + 176, qy + 70], fill=(12, 16, 12))
    bd.rectangle([W // 2 - 214, H // 2 - 13, W // 2 + 214, H // 2 + 13], fill=(0, 0, 0))
    bd.rectangle([8, H - 22, 190, H - 6], fill=(0, 0, 0))
    lay = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(lay)
    ph = tuple(int(c * 0.85) for c in PHOS)
    d.line([W // 2, 0, W // 2, H], fill=ph, width=1); d.line([0, H // 2, W, H // 2], fill=ph, width=1)
    fs = font(12); fb = font(13, bold=True)
    for i in range(4):
        qx, qy = (i % 2) * W // 2, (i // 2) * H // 2
        out = S["out"][f][i]
        col = RED if out else PHOS
        # corner brackets of the measured region
        m = 10; L = 26
        for cx, cy, sx, sy in ((qx + m, qy + m, 1, 1), (qx + W // 2 - m, qy + m, -1, 1),
                               (qx + m, qy + H // 2 - m, 1, -1), (qx + W // 2 - m, qy + H // 2 - m, -1, -1)):
            d.line([cx, cy, cx + sx * L, cy], fill=col, width=2); d.line([cx, cy, cx, cy + sy * L], fill=col, width=2)
        # meter: measured y vs setpoint, bound band
        mx = qx + (16 if i % 2 == 0 else W // 2 - 28); my0, my1 = qy + 40, qy + H // 2 - 40
        d.rectangle([mx, my0, mx + 10, my1], outline=ph)
        def ypos(e):
            return my0 + (my1 - my0) * (0.5 - np.clip(e, -1.2, 1.2) / 2.4)
        d.rectangle([mx - 3, ypos(EB), mx + 13, ypos(-EB)], outline=ph)
        d.line([mx - 8, ypos(0), mx + 18, ypos(0)], fill=PHOS, width=1)
        ev = S["e"][f][i]
        d.polygon([(mx + 12, ypos(ev)), (mx + 22, ypos(ev) - 6), (mx + 22, ypos(ev) + 6)], fill=col)
        tx = qx + 40
        d.text((tx, qy + 18), "R%d MEAN-L %.2f" % (i + 1, S["L"][f][i]), fill=col, font=fb)
        d.text((tx, qy + 36), "-> U%d  POS %02d" % (i + 1, S["pos"][f][i] + 1), fill=ph, font=fs)
        d.text((tx, qy + 52), "-> GAIN x%.2f" % g[i], fill=ph, font=fs)
        uniselector(d, tx + 152, qy + 44, 15, int(S["pos"][f][i]), col=ph, hot=RED, lit=bool(out), w=1)
    d.rectangle([W // 2 - 214, H // 2 - 13, W // 2 + 214, H // 2 + 13], fill=(0, 0, 0))
    d.text((W // 2 - 206, H // 2 - 8), "OP mean-L > HOMEOSTAT > gain  |  CLASSES: none  |  %s" % clock(t), fill=PHOS, font=fs)
    d.text((14, H - 20), "SRC %s %.2fs" % (short(sid), ct), fill=ph, font=font(10))
    return glow(base, lay, 3, 0.9)
