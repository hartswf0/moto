"""LOOK B — "Pixel Tithe": the parade pays for the camel with its own pixels.

Mechanism: a real 1932 procession plate (De graal pinksterzegen, shot 78b2adda) loops behind a fixed
frame; every loop is one more pass of the same parade. On every bar downbeat the ledger takes one token:
a 12x18 px rectangle is cut out of the *film itself* where the procession is brightest (the white-clad
marchers). The hole stays in screen space for the rest of the film, filled with bare paper, so the
plate never heals. The cut pixels fly (linear, 0.33 s) to the camel, a silhouette lifted from a real
archive camel (Wonderful World, shot 8d9a9fc4), whose body fills from the feet up with exactly the
pixels the parade lost. The camel is the smallest scaled silhouette that can hold its loot, so it swells.
On the widow's line, two coin-shaped discs are cut from the brightest marcher and go to the offering
dish, not to the camel.

Parasitism made literal and measurable: hole pixels == camel-filled pixels + offering pixels (+ in flight).
Griot (MESA:M3): after each tithe the plate jumps back 0.48 s for one beat, so the gesture that paid is
told again. Hot, worn colour: a red-ochre duotone with gate flicker and seeded scratches.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import ledger
from common import W, H, BEATS, load_clip, clip_frame, font, FONT_HEAVY, FONT_ITAL, text_mask, stamp, \
    rng, beat_phase, first_beat_at_or_after

PLATE_FPS = 12.5
HOLE = np.array([241, 233, 214], np.uint8)       # bare paper: a colour the graded plate is forbidden to use
GENOME = {"token": (12, 18), "coin_r": 12, "jump_back_s": 0.48, "camel_zone": (640, 0, 960, 250),
          "camel_feet": (812, 246), "title_y": 452, "offering": (28, 482), "duo_lo": (30, 12, 6),
          "duo_hi": (236, 176, 92), "scratches": 2, "flicker": 0.06, "flight_s": ledger.FLIGHT}

_plate = None
_camel0 = None
_cuts = None
_masks = {}
F_HEAVY = font(FONT_HEAVY, 34)
F_ITAL = font(FONT_ITAL, 46)


def plate():
    global _plate
    if _plate is None:
        _plate = load_clip("plate", PLATE_FPS, W, H, (960, 720, 0, 180))
    return _plate


def plate_time(t):
    pt = t
    for e in ledger.TITHES:                          # jump cut inside the gesture: re-tell what just paid
        if e["t"] <= t < e["t"] + (BEATS[1] - BEATS[0]):
            pt = t - GENOME["jump_back_s"]
    return pt


def grade(fr, t):
    """Hot and worn duotone. Never produces the HOLE colour or pure black."""
    L = fr.astype(np.float32).mean(2) / 255.0
    r = rng("flick", int(t * PLATE_FPS))
    L = np.clip(L * (1 + r.uniform(-GENOME["flicker"], GENOME["flicker"])), 0, 1)
    lo, hi = np.array(GENOME["duo_lo"], np.float32), np.array(GENOME["duo_hi"], np.float32)
    out = lo + (hi - lo) * (L[..., None] ** 1.15)
    for k in range(GENOME["scratches"]):
        x = int(r.uniform(0, W))
        out[:, x:x + 1] = out[:, x:x + 1] * 0.55 + 0.45 * 250
    out = np.clip(out, 6, 255).astype(np.uint8)
    eq = np.all(out == HOLE, axis=2)
    out[eq] = HOLE - 1
    return out


def graded_plate(t):
    return grade(clip_frame(plate(), PLATE_FPS, plate_time(t)), plate_time(t))


def camel_base():
    global _camel0
    if _camel0 is None:
        c = load_clip("camel", 25, 320, 240)
        L = clip_frame(c, 25, 25.5).astype(int).mean(2)[80:155, 98:200]
        m = L < 50
        lab, n = ndimage.label(m)
        sz = ndimage.sum(m, lab, range(1, n + 1))
        mm = lab == (int(np.argmax(sz)) + 1)
        ys, xs = np.nonzero(mm)
        _camel0 = mm[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return _camel0


def camel_mask(npx):
    """Smallest scaled archive camel whose area >= npx (scale floor 1.4)."""
    base = camel_base()
    s = 1.4
    while True:
        key = round(s, 3)
        if key not in _masks:
            h, w = base.shape
            m = Image.fromarray(base.astype(np.uint8) * 255).resize((int(w * s), int(h * s)), Image.NEAREST)
            _masks[key] = np.asarray(m) > 127
        if _masks[key].sum() >= npx or s > 6:
            return _masks[key]
        s += 0.05


def _circle(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (xx * xx + yy * yy) <= r * r


def cuts():
    """Deterministic list of cuts: site, shape mask, and the exact pixels removed from the film."""
    global _cuts
    if _cuts is not None:
        return _cuts
    taken = np.zeros((H, W), bool)
    zx0, zy0, zx1, zy1 = GENOME["camel_zone"]
    forbid = np.zeros((H, W), bool)
    forbid[zy0:zy1 + 8, zx0 - 8:zx1] = True
    forbid[GENOME["title_y"] - 6:, :] = True
    forbid[:150, :] = True                              # rooftops and water: only the street pays
    _cuts = []
    tw, th = GENOME["token"]
    for e in ledger.EVENTS:
        if e["kind"] == "starved":
            continue
        fr = graded_plate(e["t"])
        if e["kind"] == "tithe":
            shp = np.ones((th, tw), bool)
        else:
            shp = _circle(GENOME["coin_r"])
        sh, sw = shp.shape
        L = fr.astype(np.float32).mean(2)
        block = ndimage.uniform_filter(L, size=(sh, sw), mode="constant")
        bad = ndimage.maximum_filter((taken | forbid).astype(np.uint8), size=(sh + 6, sw + 6)) > 0
        block[bad] = -1
        if e["kind"] == "coin" and e["coin"] == 1:       # the widow's second coin is cut beside the first
            py, px = _cuts[-1]["y"] + _cuts[-1]["h"] // 2, _cuts[-1]["x"] + _cuts[-1]["w"] // 2
            win = np.full_like(block, -1)
            win[max(0, py - 30):py + 30, max(0, px - 40):px + 40] = block[max(0, py - 30):py + 30, max(0, px - 40):px + 40]
            block = win
        cy, cx = np.unravel_index(int(np.argmax(block)), block.shape)
        y, x = int(cy - sh // 2), int(cx - sw // 2)
        pix = fr[y:y + sh, x:x + sw][shp].copy()
        taken[y:y + sh, x:x + sw] |= shp
        _cuts.append({"e": e, "x": x, "y": y, "w": sw, "h": sh, "shape": shp, "pix": pix})
    return _cuts


def render(t, return_counts=False):
    fr = graded_plate(t)
    img = fr.copy()
    st = ledger.state(t)
    fl = ledger.FLIGHT
    stream = []
    offering = []
    flying = []
    for c in cuts():
        e = c["e"]
        if e["t"] > t:
            continue
        sub = img[c["y"]:c["y"] + c["h"], c["x"]:c["x"] + c["w"]]
        sub[c["shape"]] = HOLE                                     # the plate never heals
        if t < e["t"] + fl:
            flying.append((c, (t - e["t"]) / fl))
        elif e["kind"] == "tithe":
            stream.append(c["pix"])
        else:
            offering.append(c)
    # the camel: enters on its title with a linear slide, then holds its place on the rooftops
    camel_px = 0
    cm = None
    if t >= ledger.CAMEL_T:
        loot = np.concatenate(stream) if stream else np.zeros((0, 3), np.uint8)
        cm = camel_mask(len(loot))
        fx, fy = GENOME["camel_feet"]
        slide = np.clip((t - ledger.CAMEL_T) / 1.2, 0, 1)
        fx = int(W + cm.shape[1] + (fx - W - cm.shape[1]) * slide)
        x0, y0 = fx - cm.shape[1] // 2, fy - cm.shape[0]
        ys, xs = np.nonzero(cm)
        tw, th = GENOME["token"]                                    # fill tile by tile, from the feet up,
        cell_r = (cm.shape[0] - 1 - ys) // th                       # so an interior tile shows one whole token
        cell_c = xs // tw
        order = np.lexsort((xs, ys, cell_c, cell_r))
        ys, xs = ys[order] + y0, xs[order] + x0
        ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
        img[ys[ok], xs[ok]] = (0, 0, 0)
        n = len(loot)
        fill_ok = ok[:n]
        img[ys[:n][fill_ok], xs[:n][fill_ok]] = loot[fill_ok]
        camel_px = int(fill_ok.sum())
        edge = ndimage.binary_dilation(cm, iterations=2) & ~cm          # paper-cut edge, outside the body
        ey, ex = np.nonzero(edge)
        ey, ex = ey + y0, ex + x0
        ok2 = (ex >= 0) & (ex < W) & (ey >= 0) & (ey < H)
        img[ey[ok2], ex[ok2]] = (20, 8, 4)
        cm = (x0, y0, cm)
    # the offering dish: the widow's coins, with their own pixels
    ox, oy = GENOME["offering"]
    off_px = 0
    for k, c in enumerate(offering):
        X, Y = ox + k * 28, oy
        img[Y:Y + c["h"], X:X + c["w"]][c["shape"]] = c["pix"]
        off_px += int(c["shape"].sum())
    for c in cuts():                                                # the only zero: ringed in red, for good
        if c["e"]["kind"] == "coin" and c["e"]["t"] <= t:
            cy, cx = c["y"] + c["h"] // 2, c["x"] + c["w"] // 2
            yy, xx = np.mgrid[-20:21, -20:21]
            rr = np.sqrt(xx * xx + yy * yy)
            ring = (rr >= 15.5) & (rr <= 18.5)
            Y, X = np.nonzero(ring)
            Y, X = Y + cy - 20, X + cx - 20
            okr = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
            Y, X = Y[okr], X[okr]
            keep = ~np.all(img[Y, X] == HOLE, axis=1)                # never paint over another hole
            img[Y[keep], X[keep]] = (196, 30, 22)
    if offering or any(c["e"]["kind"] == "coin" for c, _ in flying):
        yy, xx = np.mgrid[0:24, 0:80]
        dish = ((xx - 40) / 40.0) ** 2 + ((yy - 4) / 20.0) ** 2 <= 1
        dish[:4] = False
        sub = img[oy + 10:oy + 34, ox - 14:ox + 66]
        sub[dish[:sub.shape[0], :sub.shape[1]]] = (24, 10, 6)
        for k, c in enumerate(offering):
            X, Y = ox + k * 28, oy
            img[Y:Y + c["h"], X:X + c["w"]][c["shape"]] = c["pix"]
    for c, f in flying:                                             # linear flight, no easing
        e = c["e"]
        if e["kind"] == "tithe":
            tx, ty = GENOME["camel_feet"][0] - 20, GENOME["camel_feet"][1] - 60
        else:
            k = len(offering) + sum(1 for cc, _ in flying if cc["e"]["kind"] == "coin" and cc["e"]["t"] < e["t"])
            tx, ty = ox + k * 28, oy
        X = int(c["x"] + (tx - c["x"]) * f)
        Y = int(c["y"] + (ty - c["y"]) * f)
        Y = min(Y, H - c["h"]); X = min(max(X, 0), W - c["w"])
        img[Y:Y + c["h"], X:X + c["w"]][c["shape"]] = c["pix"]
    _title(img, t)
    if return_counts:
        holes = int(np.all(img == HOLE, axis=2).sum())
        return img, {"hole_px": holes, "camel_px": camel_px, "offering_px": off_px,
                     "in_flight": len(flying), "load": st["load"], "cm": cm}
    return img


def _title(img, t):
    """Bass title in the bottom band only (no cut ever lands there), red bar + cream heavy + gold italic."""
    act = [ti for ti in ledger.TITLES if ti["t0"] - 0.05 <= t <= ti["t1"] + 0.9]
    if not act:
        return
    ti = act[-1]
    y = GENOME["title_y"]
    wipe = np.clip((t - ti["t0"]) / 0.45, 0, 1)
    img[y + 4:H - 4, 150:150 + int(wipe * (W - 170))] = (178, 30, 22)
    if t >= ti["t0"] + 0.2:
        m = text_mask("EVERYBODY RELAX." if "Everybody" in ti["text"] else "RELAX.", F_HEAVY,
                      spacing=int(4 + 6 * (1 - beat_phase(t))))
        stamp(img, m, 170, y + 22, (238, 226, 200))
    nb = first_beat_at_or_after(ti["t0"]) + (BEATS[1] - BEATS[0])
    if t >= nb:
        noun = {"camel": "this a camel", "ruler": "this a ruler", "capital": "this capital",
                "sow": "watch me sow"}[ti["noun"]]
        m2 = text_mask(noun, F_ITAL)
        stamp(img, m2, 170 + m.shape[1] + 24 if t >= ti["t0"] + 0.2 else 600, y + 14, (236, 176, 60))
