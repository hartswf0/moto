"""LOOK D — "Debt Palimpsest": every pass of the parade is printed onto the same sheet and never removed.

Mechanism: temporal overprint. The frame is one sheet of cream paper. Each completed pass of the
parade (one beat-grid section, ALL:087 recurrence) leaves a print of the procession plate at the
same phase of the loop but from a different point in its history (pass k prints plate time t - k*P).
Prints multiply, so the sheet darkens with every pass: the debt is ink that does not wash out.
The present pass is printed last, at full contrast, over all the debt.
The camel is cut *through* every layer: clean paper, sized by its load (parasitism: it is the only
region the parade's ink never reaches, and it grows by what the parade loses). The widow's two coins
are the only other clean paper in the film: two discs cut on her line, ringed in red.
Wealth and the widow's gift are drawn as the only places that carry no history.
"""
import numpy as np
from PIL import Image
from scipy import ndimage
import ledger
import look_b
from common import W, H, load_clip, clip_frame

GENOME = {"pass_offset_s": 4.3, "ink_floor": 0.80, "present_floor": 0.22, "paper": (236, 226, 204),
          "ink": (38, 20, 14), "camel_feet": (790, 330)}


def render(t, return_counts=False):
    st = ledger.state(t)
    pl = look_b.plate()
    sheet = np.ones((H, W), np.float32)
    for k in range(st["passes"], 0, -1):                      # oldest debt printed first
        fr = clip_frame(pl, look_b.PLATE_FPS, t - k * GENOME["pass_offset_s"]).astype(np.float32).mean(2) / 255
        sheet *= GENOME["ink_floor"] + (1 - GENOME["ink_floor"]) * fr
    present = clip_frame(pl, look_b.PLATE_FPS, t).astype(np.float32).mean(2) / 255
    sheet = sheet * (GENOME["present_floor"] + (1 - GENOME["present_floor"]) * present ** 1.2)
    paper = np.array(GENOME["paper"], np.float32)
    ink = np.array(GENOME["ink"], np.float32)
    img = (ink + (paper - ink) * sheet[..., None]).astype(np.uint8)
    clean = 0
    if t >= ledger.CAMEL_T:
        npx = 2500 + 260 * st["load"]
        cm = look_b.camel_mask(npx)
        fx, fy = GENOME["camel_feet"]
        x0, y0 = fx - cm.shape[1] // 2, fy - cm.shape[0]
        ys, xs = np.nonzero(cm)
        ys, xs = ys + y0, xs + x0
        ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
        img[ys[ok], xs[ok]] = GENOME["paper"]
        edge = ndimage.binary_dilation(cm, iterations=1) & ~cm
        ey, ex = np.nonzero(edge)
        ey, ex = ey + y0, ex + x0
        ok2 = (ex >= 0) & (ex < W) & (ey >= 0) & (ey < H)
        img[ey[ok2], ex[ok2]] = (160, 30, 20)
        clean = int(ok.sum())
    for e in ledger.COINS:                                     # the widow's two coins: clean through every layer
        if e["t"] <= t:
            cx, cy = 70 + 46 * e["coin"], 470
            yy, xx = np.mgrid[-20:21, -20:21]
            rr = np.sqrt(xx * xx + yy * yy)
            sub = img[cy - 20:cy + 21, cx - 20:cx + 21]
            sub[rr <= 15] = GENOME["paper"]
            sub[(rr > 16.5) & (rr <= 19)] = (160, 30, 20)
    if return_counts:
        return img, {"layers": st["passes"] + 1, "mean_ink": float(1 - sheet.mean()), "camel_clean_px": clean}
    return img
