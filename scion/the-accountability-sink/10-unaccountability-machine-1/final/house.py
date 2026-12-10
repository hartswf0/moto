"""The six-storey cutaway dollhouse (film 10 final).

World units: the house is ~1600 x 3400 units. The static layer (walls, wallpaper, furniture,
stairs, pipes) is drawn once with PIL at 2 px/unit (RGBA) plus a mip pyramid; everything that
moves (archive TVs, marionettes, strings, the buck, coins, water, lights, the facade) is drawn
per frame in screen space by draw_house().
"""
import math, os, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import clips as CL

S2 = 2                       # static px per world unit
OX = 500                     # world x offset (room for the street of little houses)
WW, WH = 2600, 3400          # world size (units)
WT, FS, RW, RH = 16, 24, 560, 300
SH = RH + FS
XL0 = 126 + OX; XR0 = 888 + OX         # interior x of left / right rooms
STX0, STX1 = 702 + OX, 872 + OX        # stairwell interior
HX0, HX1 = 110 + OX, 1464 + OX         # house outer
CX = 787 + OX                     # centre line
APEX, RB = 420, 820          # roof apex y, roof base (top of floor-6 slab)
GY = RB + 6 * SH             # ground line = top of basement slab
BY0 = GY + FS; BY1 = BY0 + 380   # basement interior
PIPE_X0, PIPE_X1 = 1492 + OX, 1540 + OX
RIS_X0, RIS_X1 = 52 + OX, 92 + OX
CUP = (CX, APEX - 4)         # foot of the rooftop cup
BAR = (CX, 120)              # the control bar (puppet rig) above the roof
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def hexc(h, a=255):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)

# ---------------------------------------------------------------- rooms
# floor (1..6, 0 = basement), side L/R: name, wallpaper, stripe, screen rect (rel. to room, units), frame kind, puppets
ROOMS = {
 (6, "L"): dict(name="omaha", wall="#f2a7bb", stripe="#e48aa3", accent="#d9b45a", frame="window", scr=(300, 40, 230, 172), puppets=0),
 (6, "R"): dict(name="board", wall="#f6c2a0", stripe="#eaa982", accent="#8a5a3c", frame="tv", scr=(330, 34, 200, 150), puppets=3, suit="#4a4f7a"),
 (5, "L"): dict(name="count", wall="#b9e8cf", stripe="#9fd8bb", accent="#4f8f6f", frame="portrait", scr=(40, 36, 200, 150), puppets=2, suit="#5f7f6a"),
 (5, "R"): dict(name="vault", wall="#c7ecdc", stripe="#a9dcc6", accent="#9aa5a8", frame="portrait", scr=(320, 36, 200, 150), puppets=2, suit="#3f5f5a"),
 (4, "L"): dict(name="rail", wall="#fbe6a2", stripe="#f2d27c", accent="#c0563c", frame="window", scr=(40, 40, 230, 172), puppets=1, suit="#c0563c"),
 (4, "R"): dict(name="crew", wall="#fdeeb9", stripe="#f3dc8d", accent="#7a6a3a", frame="tv", scr=(330, 34, 200, 150), puppets=2, suit="#6a7fa0"),
 (3, "L"): dict(name="insure", wall="#bfdaf6", stripe="#a5c6ec", accent="#3f5f8f", frame="tv", scr=(330, 34, 200, 150), puppets=3, suit="#5a6f9a"),
 (3, "R"): dict(name="claims", wall="#cfe2f8", stripe="#b4cdef", accent="#56708f", frame="portrait", scr=(40, 36, 200, 150), puppets=2, suit="#4a5a7a"),
 (2, "L"): dict(name="candy", wall="#e2cdf5", stripe="#cfb3ee", accent="#a0426a", frame="tv", scr=(40, 34, 200, 150), puppets=2, suit="#a0426a"),
 (2, "R"): dict(name="soda", wall="#f7cfe3", stripe="#ecb3d0", accent="#c0303a", frame="window", scr=(300, 40, 230, 172), puppets=2, suit="#c0303a"),
 (1, "L"): dict(name="factory", wall="#ffd6b3", stripe="#f6bf92", accent="#6a5040", frame="tv", scr=(330, 34, 200, 150), puppets=3, suit="#3e6f8c"),
 (1, "R"): dict(name="clock", wall="#ffe0c7", stripe="#f7c9a5", accent="#6a5040", frame="portrait", scr=(40, 36, 200, 150), puppets=2, suit="#3e6f8c"),
}
ORDER = [(6, "L"), (6, "R"), (5, "L"), (5, "R"), (4, "L"), (4, "R"), (3, "L"), (3, "R"), (2, "L"), (2, "R"), (1, "L"), (1, "R")]

PORT = (1170 + OX, BY0 + 24, 1400 + OX, BY0 + 196)   # basement porthole screen (4:3)

def room_rect(f, s):
    x0 = XL0 if s == "L" else XR0
    y0 = RB + (6 - f) * SH + FS
    return x0, y0, x0 + RW, y0 + RH

def screen_rect(f, s):
    if f == 0: return PORT
    x0, y0, _, _ = room_rect(f, s); r = ROOMS[(f, s)]["scr"]
    return x0 + r[0], y0 + r[1], x0 + r[0] + r[2], y0 + r[1] + r[3]

def room_centre(f, s):
    if f == 0: return (CX, (BY0 + BY1) / 2)
    x0, y0, x1, y1 = room_rect(f, s); return ((x0 + x1) / 2, (y0 + y1) / 2)

def floor_y(f):  # floor surface y of storey f
    if f == 0: return BY1
    return RB + (7 - f) * SH

# puppet home positions (world): x on floor
def puppet_slots():
    out = []
    for (f, s), r in ROOMS.items():
        n = r["puppets"]
        if not n: continue
        x0, y0, x1, y1 = room_rect(f, s)
        sx0, sy0, sx1, sy1 = screen_rect(f, s)
        # avoid standing exactly in front of the screen: spread over the room
        xs = np.linspace(x0 + 90, x1 - 90, n) if n > 1 else [ (x0 + x1) / 2 + (90 if s == "L" else -90)]
        for i, x in enumerate(xs):
            out.append(dict(room=(f, s), x=float(x), y=float(y1), suit=r["suit"], i=len(out), k=i))
    return out
SLOTS = puppet_slots()

# ---------------------------------------------------------------- static layer
def _stripes(d, x0, y0, x1, y1, base, stripe, step=26, w=10, S=S2):
    d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=hexc(base))
    x = x0 + 8
    while x < x1:
        d.rectangle([x * S, y0 * S, (x + w * 0.5) * S, y1 * S], fill=hexc(stripe))
        x += step

def _dots(d, x0, y0, x1, y1, base, dot, step=30, r=4, S=S2):
    d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=hexc(base))
    j = 0
    for y in np.arange(y0 + 14, y1, step):
        for x in np.arange(x0 + 14 + (step / 2 if j % 2 else 0), x1, step):
            d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=hexc(dot))
        j += 1

def _rr(d, box, r, fill, outline=None, w=0, S=S2):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=hexc(fill) if isinstance(fill, str) else fill,
                        outline=hexc(outline) if outline else None, width=int(w * S))

def _poly(d, pts, fill, S=S2):
    d.polygon([(x * S, y * S) for x, y in pts], fill=hexc(fill) if isinstance(fill, str) else fill)

def _line(d, pts, fill, w, S=S2):
    d.line([(x * S, y * S) for x, y in pts], fill=hexc(fill) if isinstance(fill, str) else fill, width=max(1, int(w * S)), joint="curve")

def _furniture(d, f, s, r):
    x0, y0, x1, y1 = room_rect(f, s)
    nm = r["name"]
    sx0, sy0, sx1, sy1 = screen_rect(f, s)
    # skirting + floorboards
    _rr(d, (x0, y1 - 14, x1, y1), 0, "#fffaf2")
    # screen surround by kind (screen itself is pasted per frame)
    if r["frame"] == "tv":
        _rr(d, (sx0 - 22, sy0 - 18, sx1 + 22, sy1 + 40), 14, "#c98f5f", "#7a4f32", 3)
        for kx in (sx1 - 4, sx1 + 8):
            d.ellipse([(kx) * S2, (sy1 + 18) * S2, (kx + 10) * S2, (sy1 + 28) * S2], fill=hexc("#f5e6c8"))
        _line(d, [(sx0 + 10, sy1 + 40), (sx0, sy1 + 70)], "#7a4f32", 5)
        _line(d, [(sx1 - 10, sy1 + 40), (sx1, sy1 + 70)], "#7a4f32", 5)
    elif r["frame"] == "portrait":
        _rr(d, (sx0 - 18, sy0 - 18, sx1 + 18, sy1 + 18), 4, "#e5c15c", "#a8842a", 4)
        _rr(d, (sx0 - 8, sy0 - 8, sx1 + 8, sy1 + 8), 2, "#b8922e")
    else:  # window with sill and curtains
        _rr(d, (sx0 - 14, sy0 - 14, sx1 + 14, sy1 + 14), 3, "#fffaf2", "#d7c9b6", 2)
        _rr(d, (sx0 - 26, sy1 + 10, sx1 + 26, sy1 + 22), 3, "#fffaf2")
        for cx0 in (sx0 - 40, sx1 + 8):
            _poly(d, [(cx0, sy0 - 24), (cx0 + 34, sy0 - 24), (cx0 + 26, sy1 + 30), (cx0 + 4, sy1 + 30)], r["accent"])
    fy = y1 - 14
    if nm == "omaha":   # the chairman's desk: lamp, can, newspaper, glasses; empty chair; thermostat
        _rr(d, (x0 + 60, fy - 96, x0 + 280, fy - 82), 3, "#7a4630")
        _rr(d, (x0 + 70, fy - 82, x0 + 90, fy), 2, "#6a3a26"); _rr(d, (x0 + 250, fy - 82, x0 + 270, fy), 2, "#6a3a26")
        _rr(d, (x0 + 96, fy - 80, x0 + 244, fy - 40), 3, "#8a5238")
        # chair (empty, high-backed, leather)
        _rr(d, (x0 + 150, fy - 170, x0 + 220, fy - 60), 18, "#7a1f2e", "#4d0c1e", 3)
        _rr(d, (x0 + 140, fy - 70, x0 + 230, fy - 52), 6, "#8f2b38")
        _line(d, [(x0 + 150, fy - 52), (x0 + 145, fy)], "#3a2a20", 5); _line(d, [(x0 + 220, fy - 52), (x0 + 225, fy)], "#3a2a20", 5)
        # lamp
        _line(d, [(x0 + 90, fy - 96), (x0 + 90, fy - 150)], "#3a2a20", 4)
        _poly(d, [(x0 + 70, fy - 150), (x0 + 110, fy - 150), (x0 + 100, fy - 176), (x0 + 80, fy - 176)], "#2f6a4a")
        # newspaper (grey bars only), cherry cola can, glasses
        _poly(d, [(x0 + 120, fy - 98), (x0 + 190, fy - 98), (x0 + 196, fy - 104), (x0 + 126, fy - 104)], "#e9e3d3")
        _rr(d, (x0 + 222, fy - 122, x0 + 238, fy - 96), 3, "#7b1630")
        _rr(d, (x0 + 222, fy - 124, x0 + 238, fy - 119), 1, "#c9c7c2")
        for gx in (x0 + 196, x0 + 212):
            d.ellipse([(gx - 7) * S2, (fy - 110) * S2, (gx + 7) * S2, (fy - 100) * S2], outline=hexc("#231a16"), width=2 * S2)
        # thermostat dial on the wall (needle drawn per frame)
        d.ellipse([(x0 + 40 - 22) * S2, (y0 + 80 - 22) * S2, (x0 + 40 + 22) * S2, (y0 + 80 + 22) * S2], fill=hexc("#fffaf2"), outline=hexc("#a8842a"), width=3 * S2)
    elif nm == "board":
        _rr(d, (x0 + 40, fy - 70, x0 + 520, fy - 56), 4, "#6a3a26")
        for lx in (x0 + 60, x0 + 500): _rr(d, (lx, fy - 56, lx + 14, fy), 2, "#5a3020")
    elif nm == "count":
        for i in range(2):
            bx = x0 + 280 + i * 130
            _rr(d, (bx, fy - 64, bx + 110, fy - 52), 3, "#4f6f5a"); _rr(d, (bx + 6, fy - 52, bx + 18, fy), 2, "#3f5f4a"); _rr(d, (bx + 92, fy - 52, bx + 104, fy), 2, "#3f5f4a")
            for k in range(4): _rr(d, (bx + 10 + k * 24, fy - 82, bx + 30 + k * 24, fy - 64), 2, "#9fd3a0", "#5f8f5f", 1)
    elif nm == "vault":
        vx, vy = x0 + 140, y0 + 170
        d.ellipse([(vx - 110) * S2, (vy - 110) * S2, (vx + 110) * S2, (vy + 110) * S2], fill=hexc("#aeb7ba"), outline=hexc("#6f7a7e"), width=6 * S2)
        d.ellipse([(vx - 80) * S2, (vy - 80) * S2, (vx + 80) * S2, (vy + 80) * S2], fill=hexc("#c9d1d3"), outline=hexc("#8a9599"), width=3 * S2)
        for a in range(0, 360, 45):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            _line(d, [(vx + 20 * ca, vy + 20 * sa), (vx + 62 * ca, vy + 62 * sa)], "#6f7a7e", 6)
        for i in range(5): _rr(d, (x0 + 300 + i * 40, fy - 30, x0 + 334 + i * 40, fy - 4), 3, "#e5c15c", "#a8842a", 1)
    elif nm == "rail":
        _rr(d, (x0 + 280, fy - 26, x0 + 540, fy - 16), 2, "#8a6a4a")    # track bed (train drawn per frame)
        for k in range(14): _rr(d, (x0 + 284 + k * 18, fy - 30, x0 + 292 + k * 18, fy - 14), 1, "#6a4a30")
        _rr(d, (x0 + 450, fy - 120, x0 + 530, fy - 30), 4, "#c0563c")  # station house
        _poly(d, [(x0 + 440, fy - 120), (x0 + 540, fy - 120), (x0 + 490, fy - 160)], "#7a2f2a")
    elif nm == "crew":
        for i in range(3): _rr(d, (x0 + 60 + i * 30, fy - 120 - i * 6, x0 + 66 + i * 30, fy), 2, "#7a6a3a")
    elif nm == "insure":
        for i in range(3):
            bx = x0 + 30 + i * 100
            _rr(d, (bx, fy - 58, bx + 80, fy - 48), 2, "#6a7f9f"); _rr(d, (bx + 6, fy - 48, bx + 14, fy), 1, "#4a5f7f"); _rr(d, (bx + 66, fy - 48, bx + 74, fy), 1, "#4a5f7f")
            _rr(d, (bx + 22, fy - 78, bx + 58, fy - 58), 4, "#3a3a44")
    elif nm == "claims":
        for i in range(3):
            bx = x0 + 300 + i * 80
            _rr(d, (bx, fy - 150, bx + 64, fy), 4, "#8aa0bf", "#5a708f", 2)
            for k in range(3): _rr(d, (bx + 8, fy - 140 + k * 48, bx + 56, fy - 104 + k * 48), 2, "#a5bcda", "#5a708f", 1)
    elif nm == "candy":
        _rr(d, (x0 + 260, fy - 90, x0 + 540, fy), 8, "#fff2f6", "#cf8fb0", 3)
        for k in range(6): d.ellipse([(x0 + 280 + k * 42) * S2, (fy - 110) * S2, (x0 + 310 + k * 42) * S2, (fy - 86) * S2], fill=hexc(["#a0426a", "#6a3a26", "#f2d27c"][k % 3]))
    elif nm == "soda":
        _rr(d, (x0 + 30, fy - 96, x0 + 250, fy), 8, "#fffaf2", "#c0303a", 3)
        _rr(d, (x0 + 30, fy - 110, x0 + 250, fy - 96), 4, "#c0303a")
        for k in range(4): _rr(d, (x0 + 50 + k * 50, fy - 140, x0 + 70 + k * 50, fy - 110), 4, "#7b1630")
    elif nm == "factory":
        _rr(d, (x0 + 20, fy - 50, x0 + 300, fy - 34), 4, "#7a7f86")   # conveyor
        for k in range(8): d.ellipse([(x0 + 26 + k * 36) * S2, (fy - 34) * S2, (x0 + 42 + k * 36) * S2, (fy - 18) * S2], fill=hexc("#5a5f66"))
    elif nm == "clock":
        _rr(d, (x0 + 380, y0 + 60, x0 + 470, y0 + 210), 8, "#7a4f32")
        d.ellipse([(x0 + 395) * S2, (y0 + 75) * S2, (x0 + 455) * S2, (y0 + 135) * S2], fill=hexc("#fffaf2"), outline=hexc("#3a2a20"), width=3 * S2)
        _rr(d, (x0 + 396, y0 + 150, x0 + 454, y0 + 196), 3, "#d9c6a0")
        for k in range(5): _rr(d, (x0 + 490 + (k % 2) * 26, y0 + 70 + k * 26, x0 + 512 + (k % 2) * 26, y0 + 92 + k * 26), 2, "#f5e6c8", "#a08a60", 1)

def build_static():
    W, H = WW * S2, WH * S2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # earth under the ground line (pink-brown pastel soil)
    _rr(d, (0, GY, WW, WH), 0, "#c99a8a")
    rng = np.random.default_rng(4)
    for _ in range(900):
        x = rng.uniform(0, WW); y = rng.uniform(GY + 10, WH)
        r = rng.uniform(2, 7); d.ellipse([(x - r) * S2, (y - r * 0.7) * S2, (x + r) * S2, (y + r * 0.7) * S2], fill=hexc(["#b58676", "#d8ad9c", "#a87566"][rng.integers(3)]))
    _rr(d, (0, GY - 18, WW, GY + 4), 0, "#9fd8a8")   # lawn strip
    hc = ["#bfe3f5", "#fde6a8", "#c9f0d8", "#f7c6d4", "#dcc6f2", "#ffd6b3"]
    for k, hx in enumerate(list(range(30, HX0 - 200, 150)) + list(range(HX1 + 140, WW - 120, 150))):
        sc = 0.8 + 0.25 * ((k * 7) % 3) / 2
        w, h = 100 * sc, 80 * sc
        _rr(d, (hx, GY - 18 - h, hx + w, GY - 16), 0, hc[k % 6])
        _poly(d, [(hx - 10, GY - 18 - h), (hx + w + 10, GY - 18 - h), (hx + w / 2, GY - 18 - h - 55 * sc)], "#e889a5" if k % 2 else "#a8d8f0")
        _rr(d, (hx + w * 0.4, GY - 18 - h * 0.55, hx + w * 0.6, GY - 16), 2, "#fffaf2")
        _rr(d, (hx + w * 0.12, GY - 18 - h * 0.8, hx + w * 0.32, GY - 18 - h * 0.5), 2, "#fff2b0")
        tx = hx + w + 25
        _rr(d, (tx - 4, GY - 60, tx + 4, GY - 16), 2, "#8a6a4a")
        d.ellipse([(tx - 24) * S2, (GY - 110) * S2, (tx + 24) * S2, (GY - 50) * S2], fill=hexc("#8fd0a0"))
    # basement shell
    _rr(d, (HX0, GY, HX1, BY1 + FS), 0, "#8f9aa0")
    _rr(d, (HX0 + WT, BY0, HX1 - WT, BY1), 0, "#bfe7e4")
    for x in range(HX0 + WT, HX1 - WT, 40): _line(d, [(x, BY0), (x, BY1)], "#a7d6d2", 1.5)
    for y in range(BY0, BY1, 40): _line(d, [(HX0 + WT, y), (HX1 - WT, y)], "#a7d6d2", 1.5)
    # house body: side walls + slabs
    _rr(d, (HX0, RB, HX1, GY), 0, "#f7f0e6")
    for f in range(6, 0, -1):
        y = RB + (6 - f) * SH
        _rr(d, (HX0, y, HX1, y + FS), 0, "#fffaf2")
        _line(d, [(HX0, y + FS - 3), (HX1, y + FS - 3)], "#e2d4c2", 2)
    _rr(d, (HX0, GY, HX1, GY + FS), 0, "#fffaf2")
    # rooms
    for (f, s), r in ROOMS.items():
        x0, y0, x1, y1 = room_rect(f, s)
        if f in (6, 3, 1): _stripes(d, x0, y0, x1, y1, r["wall"], r["stripe"])
        else: _dots(d, x0, y0, x1, y1, r["wall"], r["stripe"])
        # floorboards
        _rr(d, (x0, y1 - 4, x1, y1), 0, "#d8b48c")
        _furniture(d, f, s, r)
        # ceiling lamp
        _line(d, [((x0 + x1) / 2, y0), ((x0 + x1) / 2, y0 + 26)], "#6a5a4a", 2)
        _poly(d, [((x0 + x1) / 2 - 18, y0 + 40), ((x0 + x1) / 2 + 18, y0 + 40), ((x0 + x1) / 2 + 8, y0 + 26), ((x0 + x1) / 2 - 8, y0 + 26)], r["accent"])
    # stairwell with zigzag flights
    for f in range(6, 0, -1):
        y0 = RB + (6 - f) * SH + FS; y1 = y0 + RH
        _rr(d, (STX0, y0, STX1, y1), 0, "#fbf3e3")
        _line(d, [(STX0 + 6, y0), (STX0 + 6, y1)], "#e8dcc6", 2)
        a, b = (STX1 - 8, y0 + 20), (STX0 + 8, y1 - 6)
        if f % 2: a, b = (STX0 + 8, y0 + 20), (STX1 - 8, y1 - 6)
        n = 9
        pts = []
        for k in range(n + 1):
            x = a[0] + (b[0] - a[0]) * k / n; y = a[1] + (b[1] - a[1]) * k / n
            pts += [(x, y)]
        for k in range(n):
            (xa, ya), (xb, yb) = pts[k], pts[k + 1]
            _poly(d, [(xa, ya), (xb, ya), (xb, yb), (xb, y1), (xa, y1)] if False else [(xa, ya), (xb, ya), (xb, yb + 0), (xa, yb)], "#d8b48c")
        _line(d, [(a[0], a[1] - 30), (b[0], b[1] - 30)], "#a8842a", 3)  # banister
    # basement stair to the sink
    _line(d, [(STX0 + 20, BY0 + 10), (STX1 - 10, BY0 + 150)], "#d8b48c", 14)
    # inner walls
    for x in (XL0 + RW, STX1):
        _rr(d, (x, RB, x + WT, GY), 0, "#fffaf2")
    _rr(d, (HX0, RB, HX0 + WT, BY1 + FS), 0, "#fffaf2"); _rr(d, (HX1 - WT, RB, HX1, BY1 + FS), 0, "#fffaf2")
    # basement: the sink, the septic tank, the stove (frog pot drawn per frame)
    sx, sy = CX, BY1 - 110
    _rr(d, (sx - 170, sy - 10, sx + 170, sy + 20), 10, "#f4f7f8", "#9fb0b6", 3)
    _poly(d, [(sx - 160, sy + 20), (sx + 160, sy + 20), (sx + 120, sy + 90), (sx - 120, sy + 90)], "#e6eef0")
    _line(d, [(sx - 60, sy + 90), (sx - 70, BY1)], "#9fb0b6", 8); _line(d, [(sx + 60, sy + 90), (sx + 70, BY1)], "#9fb0b6", 8)
    _line(d, [(sx + 100, sy - 10), (sx + 100, sy - 70), (sx + 40, sy - 70), (sx + 40, sy - 50)], "#b9c1c4", 10)  # tap
    # septic tank
    _rr(d, (1150 + OX, BY1 - 200, 1420 + OX, BY1 - 10), 60, "#9fb8a8", "#6f8f7a", 4)
    for k in range(4): _line(d, [(1150 + OX + 30, BY1 - 170 + k * 40), (1420 + OX - 30, BY1 - 170 + k * 40)], "#7f9f8a", 2)
    # porthole over the septic tank (archive of drains plays in it)
    px0, py0, px1, py1 = PORT
    _rr(d, (px0 - 22, py0 - 22, px1 + 22, py1 + 22), 40, "#b9c1c4", "#7d878b", 5)
    for bx, by in ((px0 - 10, py0 - 10), (px1 + 10, py0 - 10), (px0 - 10, py1 + 10), (px1 + 10, py1 + 10)):
        d.ellipse([(bx - 6) * S2, (by - 6) * S2, (bx + 6) * S2, (by + 6) * S2], fill=hexc("#6f7a7e"))
    # stove
    _rr(d, (200 + OX, BY1 - 120, 420 + OX, BY1), 6, "#fffaf2", "#b8a890", 3)
    for k in range(3): d.ellipse([(232 + OX + k * 64) * S2, (BY1 - 60) * S2, (260 + OX + k * 64) * S2, (BY1 - 32) * S2], fill=hexc("#3a3a44"))
    # plumbing: pipe stack (glass), drains from each right room, into basement sink
    _rr(d, (PIPE_X0, RB + FS, PIPE_X1, BY1 - 150), 10, (190, 230, 240, 150), "#7fa8b6", 3)
    _line(d, [(PIPE_X0 + 25, BY1 - 150), (PIPE_X0 + 25, BY1 - 125), (HX1 - WT, BY1 - 125), (sx + 170, sy - 30)], "#7fa8b6", 18)
    for f in range(6, 0, -1):
        yy = floor_y(f) - 6
        _line(d, [(XR0 + RW - 60, yy), (PIPE_X0, yy)], "#7fa8b6", 10)
        _line(d, [(XL0 + RW - 60, yy + 8), (XL0 + RW + WT + 4, yy + 8)], "#7fa8b6", 6)
    # cash riser (glass) up the left side and along the roof to the cup
    _rr(d, (RIS_X0, RB - 10, RIS_X1, BY1 - 40), 10, (250, 236, 180, 140), "#c9a84a", 3)
    _line(d, [((RIS_X0 + RIS_X1) / 2, RB - 10), (CX - 30, APEX + 30)], (250, 236, 180, 200), 34)
    _line(d, [((RIS_X0 + RIS_X1) / 2, RB - 10), (CX - 30, APEX + 30)], "#c9a84a", 4)
    for f in range(6, 0, -1):
        yy = floor_y(f) - 30
        _line(d, [(RIS_X1, yy), (HX0 + WT, yy)], "#c9a84a", 8)
    # roof + attic
    _poly(d, [(HX0 - 50, RB + 4), (HX1 + 50, RB + 4), (CX, APEX)], "#e889a5")
    _poly(d, [(HX0 + 30, RB - 8), (HX1 - 30, RB - 8), (CX, APEX + 60)], "#fde6ee")
    for k in range(1, 9):
        yy = APEX + (RB - APEX) * k / 9
        half = (HX1 + 50 - CX) * k / 9
        _line(d, [(CX - half, yy), (CX + half, yy)], "#d76f8f", 3)
    d.ellipse([(CX - 60) * S2, (RB - 170) * S2, (CX + 60) * S2, (RB - 50) * S2], fill=hexc("#fffaf2"), outline=hexc("#d76f8f"), width=5 * S2)
    d.ellipse([(CX - 46) * S2, (RB - 156) * S2, (CX + 46) * S2, (RB - 64) * S2], fill=hexc("#2a2a48"))
    # chimney
    _rr(d, (1180 + OX, APEX + 60, 1240 + OX, APEX + 200), 2, "#e889a5", "#c86a88", 2)
    return im

def build_facade():
    """front wall: pastel pink clapboard with window holes (alpha 0) matching the screens, door, gable plaque."""
    W, H = WW * S2, WH * S2
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    _rr(d, (HX0 - 6, RB - 6, HX1 + 6, GY + 6), 0, "#f7c6d4")
    for y in range(RB, GY, 22): _line(d, [(HX0, y), (HX1, y)], "#eab0c2", 2)
    _poly(d, [(HX0 - 50, RB + 4), (HX1 + 50, RB + 4), (CX, APEX)], "#e889a5")
    _poly(d, [(HX0 + 40, RB - 4), (HX1 - 40, RB - 4), (CX, APEX + 50)], "#f7c6d4")
    for k in range(1, 9):
        yy = APEX + (RB - APEX) * k / 9; half = (HX1 + 50 - CX) * k / 9
        if yy < APEX + 60: _line(d, [(CX - half, yy), (CX + half, yy)], "#d76f8f", 3)
    # corner boards + floor bands
    for x in (HX0 - 6, HX1 - 14): _rr(d, (x, RB, x + 20, GY + 6), 0, "#fffaf2")
    for f in range(6, 0, -1): _rr(d, (HX0, RB + (6 - f) * SH - 4, HX1, RB + (6 - f) * SH + 10), 0, "#fffaf2")
    # windows: two per storey, transparent glass holes with white frames + shutters
    for (f, s) in ORDER:
        x0, y0, x1, y1 = room_rect(f, s)
        wx0, wy0, wx1, wy1 = x0 + 180, y0 + 60, x1 - 180, y1 - 70
        _rr(d, (wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16), 4, "#fffaf2")
        d.rectangle([wx0 * S2, wy0 * S2, wx1 * S2, wy1 * S2], fill=(0, 0, 0, 0))
        _line(d, [((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], "#fffaf2", 8)
        _line(d, [(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], "#fffaf2", 8)
        for sx in (wx0 - 70, wx1 + 20):
            _rr(d, (sx, wy0 - 10, sx + 50, wy1 + 10), 4, "#9fd8c8", "#6fb8a8", 2)
    # door at the stairwell on floor 1, with steps
    _rr(d, (STX0 + 30, GY - 200, STX1 - 30, GY), 50, "#a8d8f0", "#fffaf2", 8)
    d.ellipse([(STX1 - 70) * S2, (GY - 110) * S2, (STX1 - 54) * S2, (GY - 94) * S2], fill=hexc("#e5c15c"))
    # the gable plaque (epitaph surface)
    _rr(d, (CX - 230, RB - 190, CX + 230, RB - 40), 16, "#fffaf2", "#d9b45a", 6)
    return im

def pyramid(im):
    a = np.asarray(im).copy()
    lv = [a]
    while lv[-1].shape[1] > 500:
        b = lv[-1]
        lv.append(cv2.resize(b, (b.shape[1] // 2, b.shape[0] // 2), interpolation=cv2.INTER_AREA))
    return lv

@functools.lru_cache(None)
def layers():
    cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "house-static.png")
    cachef = cache.replace("static", "facade")
    if not os.path.exists(cache):
        build_static().save(cache); build_facade().save(cachef)
    st = Image.open(cache).convert("RGBA"); fa = Image.open(cachef).convert("RGBA")
    # premultiply alpha for clean warping
    def pm(lv):
        out = []
        for a in lv:
            a = a.astype(np.float32)
            a[..., :3] *= a[..., 3:4] / 255.0
            out.append(a.astype(np.uint8))
        return out
    return pm(pyramid(st)), pm(pyramid(fa))

def warp_layer(lv, cam, W=1280, H=720, M_extra=None):
    """cam=(cx, cy, s, rot): world->screen. Picks mip level; returns premultiplied RGBA float32 0..1."""
    cx, cy, s, rot = cam
    eff = s / S2   # screen px per static px at level 0
    k = 0
    while k + 1 < len(lv) and eff * (2 ** (k + 1)) <= 1.6:
        k += 1
    src = lv[k]; sc = S2 / (2 ** k)          # src px per world unit
    c, si = math.cos(rot), math.sin(rot)
    # screen = R*s*(world - c) + centre ; world = src/sc
    a = s / sc
    M = np.array([[a * c, -a * si, 0], [a * si, a * c, 0]], np.float32)
    M[:, 2] = np.array([W / 2, H / 2]) - (np.array([[c, -si], [si, c]]) @ np.array([cx, cy])) * s
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return out.astype(np.float32) / 255.0

def w2s(cam, pts, W=1280, H=720):
    cx, cy, s, rot = cam
    p = np.asarray(pts, np.float32).reshape(-1, 2) - [cx, cy]
    c, si = math.cos(rot), math.sin(rot)
    x = (p[:, 0] * c - p[:, 1] * si) * s + W / 2
    y = (p[:, 0] * si + p[:, 1] * c) * s + H / 2
    return np.stack([x, y], 1)

if __name__ == "__main__":
    st, fa = layers()
    Image.fromarray(st[2]).save("/tmp/claude-0/s/643520473045/scratchpad/house.png")
    Image.fromarray(fa[2]).save("/tmp/claude-0/s/643520473045/scratchpad/facade.png")
    print([l.shape for l in st])
