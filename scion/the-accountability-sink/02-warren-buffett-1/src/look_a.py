"""LOOK A — "Civic Paper Ledger": a fixed Andersson tableau drawn as Saul-Bass paper.

Mechanism: pure vector, no footage. The ledger (ledger.py) is the only animator. Marchers are
cream rectangles sliding linearly on a fixed stage; each carries its stack of gold bars. The red
paper camel at stage right grows by the bars it takes (linear slides, one per bar downbeat).
Each completed pass bites a black notch out of the civic stage (recurrence with accumulating debt).
Bass titles: "EVERYBODY RELAX." in heavy cream, the noun in gold italic with a red wipe bar;
the noun is then a paper object that joins the parade for good.

Palette invariant: exactly four colours (black, cream, gold, red), no antialiasing anywhere.
"""
import numpy as np
from PIL import Image, ImageDraw
import ledger
from common import W, H, BEATS, font, FONT_HEAVY, FONT_ITAL, deckle, rect_pts, text_mask, stamp, \
    beat_phase, rng, first_beat_at_or_after

BLACK = (0, 0, 0)
CREAM = (238, 226, 200)
GOLD = (214, 160, 40)
RED = (196, 38, 28)
PALETTE = [BLACK, CREAM, GOLD, RED]

GENOME = {"floor_y": 438, "march_speed_px_s": 38.0, "spacing_px": 104, "phase_px": 195, "body": (30, 92),
          "bar": (26, 5, 2), "camel_x": 640, "needle_x": 905, "deckle_amp": 1.6,
          "title_band": (0, 0, W, 132), "flight_s": ledger.FLIGHT}

F_HEAVY = font(FONT_HEAVY, 40)
F_ITAL = font(FONT_ITAL, 54)


def marcher_x(i, t):
    g = GENOME
    lap = W + 2 * g["spacing_px"]
    return (i * g["spacing_px"] + g["march_speed_px_s"] * t + g["phase_px"]) % lap - g["spacing_px"]


def _poly(d, pts, col, seed, amp=None):
    d.polygon(deckle(pts, GENOME["deckle_amp"] if amp is None else amp, seed), fill=col)


def stack_top(i, t, n):
    g = GENOME
    x = marcher_x(i, t)
    bw, bh, gap = g["bar"]
    top = g["floor_y"] - g["body"][1] - 22
    return x + 2, top - n * (bh + gap)


def camel_geom(load):
    s = 1.0 + load / 55.0
    return s


def draw_camel(d, load, t):
    """Red paper camel built from triangles and rectangles; load is a grid of gold bars on its back."""
    g = GENOME
    s = camel_geom(load)
    cx, fy = g["camel_x"], g["floor_y"]
    bw, bh = 120 * s, 46 * s
    x0, y0 = cx - bw / 2, fy - 54 * s - bh
    _poly(d, rect_pts(x0, y0, bw, bh), RED, ("cb", 0))
    for k, lx in enumerate((0.08, 0.28, 0.66, 0.86)):           # legs: bars
        _poly(d, rect_pts(x0 + bw * lx, y0 + bh - 2, 9 * s, 56 * s), RED, ("cl", k))
    _poly(d, [(x0 + bw * 0.1, y0 + 2), (x0 + bw * 0.32, y0 - 40 * s), (x0 + bw * 0.52, y0 + 2)], RED, ("h1", 0))
    _poly(d, [(x0 + bw * 0.48, y0 + 2), (x0 + bw * 0.7, y0 - 34 * s), (x0 + bw * 0.92, y0 + 2)], RED, ("h2", 0))
    _poly(d, [(x0 + bw, y0 + 10 * s), (x0 + bw + 34 * s, y0 - 46 * s), (x0 + bw + 44 * s, y0 - 40 * s),
              (x0 + bw + 12 * s, y0 + 26 * s)], RED, ("neck", 0))
    _poly(d, rect_pts(x0 + bw + 30 * s, y0 - 58 * s, 30 * s, 16 * s), RED, ("head", 0))
    # the bounty: bars in columns rising off the humps
    bwid, bht, gap = GENOME["bar"]
    cols = max(1, int(bw * 0.8 // (bwid + 4)))
    for n in range(load):
        c, r = n % cols, n // cols
        bx = x0 + bw * 0.1 + c * (bwid + 4)
        by = y0 - 44 * s - (r + 1) * (bht + gap)
        d.rectangle([bx, by, bx + bwid, by + bht], fill=GOLD)
    return x0 + bw * 0.1, y0 - 44 * s, cols


def load_slot(load_index, t):
    """Screen position where the n-th token lands on the camel (computed with the post-landing size)."""
    s = camel_geom(load_index + 1)
    g = GENOME
    bw = 120 * s
    x0 = g["camel_x"] - bw / 2
    y0 = g["floor_y"] - 54 * s - 46 * s
    bwid, bht, gap = g["bar"]
    cols = max(1, int(bw * 0.8 // (bwid + 4)))
    c, r = load_index % cols, load_index // cols
    return x0 + bw * 0.1 + c * (bwid + 4), y0 - 44 * s - (r + 1) * (bht + gap)


def draw_stage(d, passes):
    g = GENOME
    fy = g["floor_y"]
    d.rectangle([0, fy, W, fy + 16], fill=RED)                     # the parade route: a red bar
    for k, x in enumerate((28, 192)):                                # civic columns stage left
        _poly(d, rect_pts(x, 190, 34, fy - 190), CREAM, ("col", k))
    _poly(d, [(10, 192), (122, 148), (244, 192)], CREAM, ("ped", 0))
    for k in range(14):                                              # bunting triangles
        x = 270 + k * 46
        _poly(d, [(x, 150), (x + 36, 150), (x + 18, 176)], GOLD if k % 2 else CREAM, ("bunt", k), 0.8)
    d.line([(262, 150), (262 + 14 * 46, 150)], fill=CREAM, width=2)
    # the needle at stage right; its eye has been widened once per pass
    nx = g["needle_x"]
    _poly(d, [(nx - 9, fy), (nx + 9, fy), (nx + 9, 214), (nx, 186), (nx - 9, 214)], CREAM, ("needle", 0))
    eye_w = 3 + 2.2 * passes
    d.rectangle([nx - eye_w / 2, 226, nx + eye_w / 2, 300], fill=BLACK)
    # debt: one bite per completed pass, never repaired
    r = rng("scuffs")
    for p in range(passes):
        x = r.uniform(12, 240)
        y = r.uniform(196, fy - 20)
        sz = r.uniform(7, 15)
        d.polygon([(x, y), (x + sz, y + sz * 0.4), (x + sz * 0.3, y + sz)], fill=BLACK)


def draw_joined(d, t):
    """Nouns from the Bass titles that have joined the parade."""
    fy = GENOME["floor_y"]
    for ti in ledger.TITLES:
        if t < ti["t1"]:
            continue
        if ti["noun"] == "ruler" and ti is next(x for x in ledger.TITLES if x["noun"] == "ruler"):
            x = 500 + 20 * np.sin(0.4 * t)                          # the ruler measures the camel's flank
            d.rectangle([x, fy - 150, x + 12, fy], fill=CREAM)
            for k in range(0, 150, 15):
                d.rectangle([x + 12, fy - 150 + k, x + 18 + (6 if k % 30 == 0 else 0), fy - 148 + k], fill=CREAM)
        if ti["noun"] == "capital":
            x = 420
            _poly(d, rect_pts(x, fy - 120, 26, 120), GOLD, ("capcol", 0))
            _poly(d, [(x - 16, fy - 118), (x + 42, fy - 118), (x + 13, fy - 146)], GOLD, ("cap", 0))
        if ti["noun"] == "sow" and ti is next(x for x in ledger.TITLES if x["noun"] == "sow"):
            r = rng("seeds")
            for k in range(int(min(30, (t - ti["t0"]) * 6))):
                sx, sy = r.uniform(250, 560), fy + 3 + r.uniform(0, 10)
                d.ellipse([sx, sy, sx + 5, sy + 5], fill=GOLD)


def draw_title(img, t):
    """One Bass title at a time. Elements enter one per beat, linear wipes only."""
    act = [ti for ti in ledger.TITLES if ti["t0"] - 0.05 <= t <= ti["t1"] + 0.9]
    if not act:
        return None
    ti = act[-1]
    d = ImageDraw.Draw(img)
    d.rectangle(GENOME["title_band"], fill=BLACK)
    b0 = first_beat_at_or_after(ti["t0"])
    pulse = 1.0 - beat_phase(t)                                      # width breathes with the pulse
    arr = np.asarray(img).copy()
    if t >= ti["t0"]:
        m = text_mask("EVERYBODY RELAX." if "Everybody" in ti["text"] else "RELAX.", F_HEAVY,
                      spacing=int(6 + 6 * pulse))
        stamp(arr, m, 40, 16, CREAM)
    noun = {"camel": "this a camel", "ruler": "this a ruler", "capital": "this capital",
            "sow": "watch me sow"}[ti["noun"]]
    nb = b0 + 1 * (BEATS[1] - BEATS[0])
    if t >= nb:
        m2 = text_mask(noun, F_ITAL)
        stamp(arr, m2, 44, 62, GOLD)
        wipe = np.clip((t - nb) / 0.5, 0, 1)                          # red bar wipes in under the noun
        arr[122:130, 44:44 + int(wipe * m2.shape[1])] = RED
    return arr


def render(t):
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    st = ledger.state(t)
    draw_stage(d, st["passes"])
    draw_joined(d, t)
    g = GENOME
    bwid, bht, gap = g["bar"]
    for i in range(ledger.N_TAX + 1):
        x = marcher_x(i, t)
        widow = i == ledger.WIDOW
        bw_, bh_ = (24, 74) if widow else g["body"]
        top = g["floor_y"] - bh_
        _poly(d, rect_pts(x, top, bw_, bh_), CREAM, ("m", i))
        d.ellipse([x + bw_ / 2 - 10, top - 22, x + bw_ / 2 + 10, top - 2], fill=CREAM)
        n = st["stacks"][i]
        if widow:
            for c in range(n):                                       # two coins held in front
                cxx = x + bw_ + 4 + c * 22
                d.ellipse([cxx, top + 12, cxx + 19, top + 31], fill=GOLD)
        else:
            for k in range(n):
                sx, sy = stack_top(i, t, k + 1)
                d.rectangle([sx, sy, sx + bwid, sy + bht], fill=GOLD)
    if t >= ledger.CAMEL_T:                                          # the parasite stands in front of its hosts
        draw_camel(d, st["load"], t)
    for e, f in st["flying"]:                                        # linear slides, no easing
        if e["kind"] == "tithe":
            sx, sy = stack_top(e["m"], e["t"], st["stacks"][e["m"]] + 1)
            tx, ty = load_slot(e["load"] - 1, t)
            x, y = sx + (tx - sx) * f, sy + (ty - sy) * f
            d.rectangle([x, y, x + bwid, y + bht], fill=GOLD)
        else:
            mx = marcher_x(ledger.WIDOW, e["t"]) + 28 + e["coin"] * 22
            tx, ty = 40 + e["coin"] * 24, g["floor_y"] + 24
            x, y = mx + (tx - mx) * f, (g["floor_y"] - 54) + (ty - g["floor_y"] + 54) * f
            d.ellipse([x, y, x + 19, y + 19], fill=GOLD)
    for c in range(st["offering"]):                                  # the offering: below the route
        d.ellipse([40 + c * 24, g["floor_y"] + 24, 59 + c * 24, g["floor_y"] + 43], fill=GOLD)
    arr = draw_title(img, t)
    return np.asarray(img).copy() if arr is None else arr


def palette_count(arr):
    cols = np.unique(arr.reshape(-1, 3), axis=0)
    return len(cols), [tuple(map(int, c)) for c in cols]
