"""05 final - THE UNACCOUNTABILITY MACHINE, drawn in code.

A wall-sized cybernetic sink-machine in world coordinates (WW x WH px):
  intake (switchboard porthole + jack field)  ->  conveyor of small figures + pneumatic tube of
  complaint slips  ->  hopper  ->  relay bank  ->  homeostat gauges (Ashby needles in water
  troughs)  ->  sink basin with drain vortex  ->  septic tank;  a spout pays coins into the
  money porthole;  the frog's pot is the boiler;  a water clock fills with the song.
Static parts are drawn once at world resolution (out/machine_base.png).  Moving parts are
drawn per frame directly at output resolution through a camera (ox, oy, s).
Palette: institutional green / steel, water cyan; brass is reserved for money.
"""
import os, math
import numpy as np
import cv2

WW, WH = 4800, 2700
HERE = os.path.dirname(os.path.abspath(__file__))
BASE_P = os.path.join(os.environ.get("ACC05_CACHE", "/dev/shm/acc05"), "machine_base.png")


def rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


WALL = rgb("#1b3129"); WALL_D = rgb("#0c1814"); WALL_L = rgb("#2b4a3e")
STEEL = rgb("#7d8f8c"); STEEL_D = rgb("#2c3836"); STEEL_H = rgb("#d6e2df"); STEEL_M = rgb("#4f605d")
CYAN = rgb("#3fe0ff"); CYAN_D = rgb("#0f6f86"); CYAN_H = rgb("#c9f8ff")
DIAL = rgb("#c9d3c6"); INK = rgb("#0b1110"); BRASS = rgb("#c99a3d"); BRASS_H = rgb("#ffe7a6")
LAMP = rgb("#b8ffd8"); FIG = rgb("#a9c4b8"); PAPER = rgb("#d9dccb")

# ------------------------------------------------------------------ geometry (world px)
P1 = (650, 640, 380)          # intake porthole (switchboard feed)
P2 = (650, 2160, 380)         # money porthole (output)
HOPPER = [(1750, 200), (2750, 200), (2350, 760), (2150, 760)]
RELAY = (1450, 880, 3050, 1580)
RELAY_ROWS, RELAY_COLS = 4, 10
GAUGES = [(3370, 400, 190), (3830, 400, 190), (3370, 850, 190), (3830, 850, 190)]
SINK = (2250, 2170, 640, 310)
CLOCK = (4240, 200, 4600, 2380)
FROG_BOX_W = (3110, 1060, 4070, 2020)   # world box for cast FROG_BOX
KNOB = (3590, 2300, 105)
SPOUT = (1240, 1880)
TANK = (2250, 2560)

PIPES = [  # (points, radius, kind)  kind: steel | glass (water visible)
    ([(650, 260), (650, 110), (2250, 110), (2250, 200)], 34, "glass"),          # pneumatic tube intake->hopper
    ([(2250, 760), (2250, 880)], 70, "steel"),                                   # hopper neck
    ([(2250, 1580), (2250, 1860)], 60, "glass"),                                 # relays -> sink
    ([(2750, 150), (4420, 150), (4420, 200)], 30, "glass"),                      # top feed -> water clock
    ([(4420, 2380), (4420, 2600), (2950, 2600), (2800, 2380)], 44, "glass"),     # clock -> sink overflow
    ([(1450, 1300), (1240, 1300), (1240, 1840)], 52, "steel"),                   # relays -> money spout
    ([(3050, 1250), (3110, 1250), (3110, 1480)], 40, "glass"),                   # relays -> boiler pot
    ([(3590, 2190), (3590, 2120), (3700, 2120)], 22, "steel"),                   # gas line from knob
    ([(1180, 1450), (1450, 1450)], 28, "steel"),
    ([(3050, 980), (3170, 980), (3170, 620)], 18, "steel"),                      # wires to gauges
    ([(3050, 1050), (3600, 1050), (3600, 1040)], 18, "steel"),
]
VALVES = [(1240, 1560, 70), (4420, 2490, 70), (3300, 150, 60), (2250, 1720, 64)]
CONVEYOR = [(1180, 1120), (1760, 330)]   # belt from intake up into the hopper mouth


# ------------------------------------------------------------------ static drawing helpers
def _tube(img, pts, r, kind, s=1.0, off=(0, 0), lw_scale=1.0):
    pts = [((x - off[0]) * s, (y - off[1]) * s) for x, y in pts]
    r = r * s
    sh = 4; K = 1 << sh
    def P(p): return (int(round(p[0] * K)), int(round(p[1] * K)))
    for i in range(len(pts) - 1):
        a, b = np.array(pts[i], float), np.array(pts[i + 1], float)
        d = b - a; L = np.hypot(*d) + 1e-9; n = np.array([-d[1], d[0]]) / L
        if n[1] > 0 or (abs(n[1]) < 1e-6 and n[0] > 0): n = -n     # toward upper-left light
        if kind == "glass":
            layers = [(1.0, STEEL_D, 0), (0.86, (20, 46, 44), 0), (0.55, CYAN_D, 0.18), (0.16, CYAN_H, 0.55)]
        else:
            layers = [(1.0, STEEL_D, 0), (0.86, STEEL_M, 0.08), (0.55, STEEL, 0.25), (0.14, STEEL_H, 0.55)]
        for k, col, o in layers:
            aa = a + n * o * r; bb = b + n * o * r
            cv2.line(img, P(aa), P(bb), col, max(1, int(2 * r * k)), cv2.LINE_AA, sh)
            cv2.circle(img, P(aa), int(r * k * K), col, -1, cv2.LINE_AA, sh)
            cv2.circle(img, P(bb), int(r * k * K), col, -1, cv2.LINE_AA, sh)
    # flanges
    for i, p in enumerate(pts):
        if 0 < i < len(pts) - 1 or True:
            cv2.circle(img, P(p), int(r * 1.22 * K), STEEL_D, max(1, int(r * 0.22)), cv2.LINE_AA, sh)


def _rivets(img, x0, y0, x1, y1, step=60, r=7):
    xs = np.arange(x0, x1 + 1, step); ys = np.arange(y0, y1 + 1, step)
    for x in xs:
        for y in (y0, y1):
            _rivet(img, x, y, r)
    for y in ys:
        for x in (x0, x1):
            _rivet(img, x, y, r)


def _rivet(img, x, y, r):
    cv2.circle(img, (int(x), int(y)), r + 2, WALL_D, -1, cv2.LINE_AA)
    cv2.circle(img, (int(x), int(y)), r, STEEL_M, -1, cv2.LINE_AA)
    cv2.circle(img, (int(x - r * 0.3), int(y - r * 0.3)), max(1, r // 3), STEEL_H, -1, cv2.LINE_AA)


def _panel(img, x0, y0, x1, y1, col=WALL, rv=True):
    cv2.rectangle(img, (x0, y0), (x1, y1), WALL_D, -1)
    cv2.rectangle(img, (x0 + 8, y0 + 8), (x1 - 8, y1 - 8), col, -1)
    cv2.line(img, (x0 + 8, y0 + 8), (x1 - 8, y0 + 8), WALL_L, 4, cv2.LINE_AA)
    cv2.line(img, (x0 + 8, y0 + 8), (x0 + 8, y1 - 8), WALL_L, 4, cv2.LINE_AA)
    if rv: _rivets(img, x0 + 26, y0 + 26, x1 - 26, y1 - 26, 90, 8)


def _porthole(img, cx, cy, r):
    cv2.circle(img, (cx, cy), r + 70, WALL_D, -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), r + 58, STEEL_M, -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), r + 40, STEEL, 10, cv2.LINE_AA)
    cv2.ellipse(img, (cx, cy), (r + 50, r + 50), 0, 200, 290, STEEL_H, 6, cv2.LINE_AA)
    for k in range(16):
        a = k / 16 * 2 * math.pi
        _rivet(img, cx + (r + 30) * math.cos(a), cy + (r + 30) * math.sin(a), 11)
    cv2.circle(img, (cx, cy), r + 6, INK, -1, cv2.LINE_AA)


def _gauge_static(img, cx, cy, r):
    cv2.circle(img, (cx, cy), r + 34, WALL_D, -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), r + 26, STEEL_M, -1, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), r + 14, STEEL, 6, cv2.LINE_AA)
    cv2.circle(img, (cx, cy), r, DIAL, -1, cv2.LINE_AA)
    # the Ashby trough: lower third of the dial holds water
    yy = cy + int(r * 0.42)
    sub = img[yy:cy + r, cx - r:cx + r]
    m = np.zeros(sub.shape[:2], np.uint8)
    cv2.circle(m, (r, cy - yy), r - 6, 255, -1, cv2.LINE_AA)
    sub[:] = (sub * (1 - m[..., None] / 255.0) + np.array(CYAN_D) * (m[..., None] / 255.0)).astype(np.uint8)
    hw = int(math.sqrt(max(0, (r - 6) ** 2 - (yy - cy) ** 2)))
    cv2.line(img, (cx - hw, yy), (cx + hw, yy), CYAN, 4, cv2.LINE_AA)
    for k in range(41):
        a = math.radians(-150 + k * 3 + 180 + 30) if False else math.radians(210 + k * 3)
        a = math.radians(-210 + k * 6)   # -210 .. 30 deg  (top arc)
        L = 26 if k % 5 == 0 else 12
        x0 = cx + (r - 14) * math.cos(a); y0 = cy + (r - 14) * math.sin(a)
        x1 = cx + (r - 14 - L) * math.cos(a); y1 = cy + (r - 14 - L) * math.sin(a)
        cv2.line(img, (int(x0), int(y0)), (int(x1), int(y1)), INK, 4 if k % 5 == 0 else 2, cv2.LINE_AA)
    # red-zone arcs at both ends (dull)
    cv2.ellipse(img, (cx, cy), (r - 22, r - 22), 0, -210, -180, (120, 40, 34), 10, cv2.LINE_AA)
    cv2.ellipse(img, (cx, cy), (r - 22, r - 22), 0, 0, 30, (120, 40, 34), 10, cv2.LINE_AA)


def build_base(force=False):
    if os.path.exists(BASE_P) and not force:
        return cv2.cvtColor(cv2.imread(BASE_P), cv2.COLOR_BGR2RGB)
    rng = np.random.default_rng(5)
    img = np.zeros((WH, WW, 3), np.uint8); img[:] = WALL
    # wall panels: big riveted plates
    for x0 in range(0, WW, 600):
        for y0, y1 in ((0, 900), (900, 1800), (1800, WH)):
            _panel(img, x0, y0, min(WW, x0 + 600), y1, WALL)
    # grime: low-frequency + streaks
    n = rng.normal(0, 1, (WH // 30, WW // 30)).astype(np.float32)
    n = cv2.GaussianBlur(cv2.resize(n, (WW, WH)), (0, 0), 25)
    streak = cv2.resize(rng.normal(0, 1, (8, WW // 6)).astype(np.float32), (WW, WH))
    g = (1 + 0.10 * n + 0.05 * streak)[..., None]
    img = np.clip(img.astype(np.float32) * g, 0, 255).astype(np.uint8)

    wall_only = img.copy()
    _tube(img, [(2250, 2300), (2250, 2700)], 80, "steel")
    # intake cabinet + jack field
    _panel(img, 120, 160, 1180, 1660, rgb("#16271f"))
    for row in range(6):
        for col in range(12):
            x = 230 + col * 75; y = 1180 + row * 70
            cv2.circle(img, (x, y), 17, INK, -1, cv2.LINE_AA); cv2.circle(img, (x, y), 17, STEEL, 3, cv2.LINE_AA)
            cv2.circle(img, (x, y + 30), 6, rgb("#3a4a44"), -1, cv2.LINE_AA)
    for k in range(9):   # dangling cords
        x0 = 230 + rng.integers(0, 12) * 75; y0 = 1180 + rng.integers(0, 6) * 70
        x1 = 230 + rng.integers(0, 12) * 75; y1 = 1180 + rng.integers(0, 6) * 70
        pts = []
        for u in np.linspace(0, 1, 30):
            sag = 180 * math.sin(math.pi * u)
            pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag))
        cv2.polylines(img, [np.int32(pts)], False, INK, 9, cv2.LINE_AA)
        cv2.polylines(img, [np.int32(pts)], False, STEEL_M, 3, cv2.LINE_AA)
    _porthole(img, *P1)
    _porthole(img, *P2)

    # relay cabinet
    x0, y0, x1, y1 = RELAY
    cv2.rectangle(img, (x0 - 20, y0 - 20), (x1 + 20, y1 + 20), WALL_D, -1)
    cv2.rectangle(img, (x0, y0), (x1, y1), rgb("#101d18"), -1)
    _rivets(img, x0 - 6, y0 - 6, x1 + 6, y1 + 6, 80, 9)
    cw = (x1 - x0) / RELAY_COLS; ch = (y1 - y0) / RELAY_ROWS
    for r_ in range(RELAY_ROWS):
        for c_ in range(RELAY_COLS):
            cx = int(x0 + (c_ + 0.5) * cw); cy = int(y0 + (r_ + 0.5) * ch)
            cv2.rectangle(img, (cx - 52, cy - 62), (cx + 52, cy + 62), STEEL_D, -1, cv2.LINE_AA)
            cv2.rectangle(img, (cx - 46, cy - 56), (cx + 46, cy + 56), rgb("#1e2a28"), -1, cv2.LINE_AA)
            # coil
            cv2.rectangle(img, (cx - 22, cy - 40), (cx + 4, cy + 34), rgb("#5c4a2c"), -1, cv2.LINE_AA)
            for k in range(8):
                cv2.line(img, (cx - 22, cy - 34 + k * 9), (cx + 4, cy - 34 + k * 9), rgb("#7a6236"), 2, cv2.LINE_AA)
            cv2.line(img, (cx - 24, cy - 40), (cx + 6, cy - 40), STEEL, 5, cv2.LINE_AA)
            cv2.line(img, (cx - 24, cy + 36), (cx + 6, cy + 36), STEEL, 5, cv2.LINE_AA)
    # hopper funnel
    h = np.int32(HOPPER)
    cv2.fillPoly(img, [h + (0, 14)], WALL_D, cv2.LINE_AA)
    cv2.fillPoly(img, [h], STEEL_M, cv2.LINE_AA)
    inner = np.int32([(1830, 230), (2670, 230), (2320, 720), (2180, 720)])
    cv2.fillPoly(img, [inner], rgb("#0e1a17"), cv2.LINE_AA)
    cv2.polylines(img, [h], True, STEEL, 10, cv2.LINE_AA)
    cv2.line(img, (1750, 200), (2750, 200), STEEL_H, 8, cv2.LINE_AA)
    for k in range(12):
        u = k / 11; _rivet(img, 1750 + 1000 * u, 214, 9)
    # gauge panel
    _panel(img, 3120, 150, 4080, 1080, rgb("#16271f"))
    for g in GAUGES: _gauge_static(img, *g)
    # conveyor belt
    (a, b) = CONVEYOR
    cv2.line(img, a, b, INK, 70, cv2.LINE_AA)
    cv2.line(img, a, b, STEEL_D, 52, cv2.LINE_AA)
    for u in np.linspace(0, 1, 9):
        p = (int(a[0] + (b[0] - a[0]) * u), int(a[1] + (b[1] - a[1]) * u))
        cv2.circle(img, (p[0], p[1] + 30), 24, STEEL_M, -1, cv2.LINE_AA); cv2.circle(img, (p[0], p[1] + 30), 8, STEEL_H, -1, cv2.LINE_AA)
    # water clock
    x0, y0, x1, y1 = CLOCK
    cv2.rectangle(img, (x0 - 40, y0 - 50), (x1 + 40, y0 + 10), STEEL_M, -1, cv2.LINE_AA)
    cv2.rectangle(img, (x0 - 40, y1 - 10), (x1 + 40, y1 + 60), STEEL_M, -1, cv2.LINE_AA)
    cv2.rectangle(img, (x0, y0 + 10), (x1, y1 - 10), rgb("#0d1c19"), -1)
    for k in range(40):
        y = int(y0 + 40 + k * (y1 - y0 - 80) / 39)
        L = 60 if k % 5 == 0 else 26
        cv2.line(img, (x0 - 10 - L, y), (x0 - 10, y), STEEL_H if k % 5 == 0 else STEEL, 5 if k % 5 == 0 else 3, cv2.LINE_AA)
    for xx in (x0 - 34, x1 + 34):
        cv2.line(img, (xx, y0), (xx, y1), STEEL, 14, cv2.LINE_AA)
    # sink basin (oblique top view): rim + bowl
    cx, cy, rx, ry = SINK
    cv2.ellipse(img, (cx, cy + 30), (rx + 70, ry + 60), 0, 0, 360, WALL_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, (cx, cy), (rx + 60, ry + 50), 0, 0, 360, STEEL, -1, cv2.LINE_AA)
    cv2.ellipse(img, (cx, cy), (rx + 60, ry + 50), 0, 190, 300, STEEL_H, 10, cv2.LINE_AA)
    cv2.ellipse(img, (cx, cy), (rx, ry), 0, 0, 360, STEEL_D, -1, cv2.LINE_AA)
    # septic tank at the bottom
    cv2.ellipse(img, (TANK[0], TANK[1] + 260), (900, 260), 0, 180, 360, STEEL_D, -1, cv2.LINE_AA)
    cv2.ellipse(img, (TANK[0], TANK[1] + 260), (900, 260), 0, 180, 360, STEEL_M, 18, cv2.LINE_AA)
    for k in range(18):
        a = math.radians(180 + k * 10); _rivet(img, TANK[0] + 860 * math.cos(a), TANK[1] + 260 + 230 * math.sin(a), 10)
    # pipes
    for pts, r, kind in PIPES:
        _tube(img, pts, r, kind)
    # spout
    sx, sy = SPOUT
    cv2.fillPoly(img, [np.int32([(sx - 70, sy - 60), (sx + 70, sy - 60), (sx + 30, sy + 60), (sx - 120, sy + 90)])], STEEL_M, cv2.LINE_AA)
    # knob plate
    kx, ky, kr = KNOB
    cv2.circle(img, (kx, ky), kr + 60, WALL_D, -1, cv2.LINE_AA)
    cv2.circle(img, (kx, ky), kr + 48, STEEL_D, -1, cv2.LINE_AA)
    for k in range(9):
        a = math.radians(-200 + k * 25)
        cv2.line(img, (int(kx + (kr + 30) * math.cos(a)), int(ky + (kr + 30) * math.sin(a))),
                 (int(kx + (kr + 52) * math.cos(a)), int(ky + (kr + 52) * math.sin(a))), STEEL_H, 5, cv2.LINE_AA)
    # drop shadows of every component on the wall, then baked lamp light
    diff = (np.abs(img.astype(np.int16) - wall_only.astype(np.int16)).sum(2) > 6).astype(np.float32)
    sh = cv2.GaussianBlur(diff, (0, 0), 22)
    sh = np.roll(np.roll(sh, 34, 0), 22, 1)
    f = img.astype(np.float32) * (1 - 0.62 * sh * (1 - diff))[..., None]
    yy, xx = np.mgrid[0:WH:4, 0:WW:4].astype(np.float32) * 4
    L = np.full(xx.shape, 0.42, np.float32)
    for lx, ly, lr, k in ((2250, -150, 1300, 0.85), (650, 250, 900, 0.55), (3600, 300, 1000, 0.6), (2250, 2100, 900, 0.35), (4420, 900, 800, 0.35), (3590, 1700, 800, 0.4)):
        L += k * np.exp(-((xx - lx) ** 2 + (yy - ly) ** 2) / (2 * lr * lr))
    L = cv2.resize(L, (WW, WH))
    f = f * L[..., None]
    # rust/grime drips under rivet lines
    n2 = cv2.resize(rng.random((WH // 40, WW // 3)).astype(np.float32), (WW, WH), interpolation=cv2.INTER_LINEAR)
    f *= (0.92 + 0.08 * n2)[..., None]
    img = np.clip(f, 0, 255).astype(np.uint8)
    os.makedirs(os.path.dirname(BASE_P), exist_ok=True)
    cv2.imwrite(BASE_P, cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    return img


# ------------------------------------------------------------------ camera + dynamic drawing
class Cam:
    def __init__(self, cx, cy, w, W=1280, H=720, rot=0.0):
        self.s = W / w; self.W, self.H = W, H
        self.ox = cx - w / 2; self.oy = cy - (w * H / W) / 2
        self.rot = rot

    def M(self):
        s = self.s
        M = np.array([[s, 0, -self.ox * s], [0, s, -self.oy * s]], np.float64)
        if self.rot:
            R = cv2.getRotationMatrix2D((self.W / 2, self.H / 2), self.rot, 1.0)
            M = R @ np.vstack([M, [0, 0, 1]])
        return M

    def P(self, x, y):
        q = self.M() @ np.array([x, y, 1.0])
        return q

    def Pi(self, x, y):
        q = self.P(x, y); return (int(round(q[0] * 16)), int(round(q[1] * 16)))

    def L(self, v):
        return v * self.s


def base_view(base, cam):
    return cv2.warpAffine(base, cam.M()[:2], (cam.W, cam.H), flags=cv2.INTER_LINEAR if cam.s >= 0.6 else cv2.INTER_AREA,
                          borderMode=cv2.BORDER_REFLECT)


def _ln(img, cam, a, b, col, w):
    cv2.line(img, cam.Pi(*a), cam.Pi(*b), col, max(1, int(round(cam.L(w)))), cv2.LINE_AA, 4)


def _circ(img, cam, c, r, col, w=-1):
    cv2.circle(img, cam.Pi(*c), max(1, int(round(cam.L(r) * 16))), col, -1 if w < 0 else max(1, int(round(cam.L(w)))), cv2.LINE_AA, 4)


def _poly(img, cam, pts, col):
    q = np.array([cam.Pi(*p) for p in pts], np.int32)
    cv2.fillPoly(img, [q], col, cv2.LINE_AA, 4)


def glow(img, cam, c, r, col, k):
    """additive soft glow (float image 0..1)."""
    if k <= 0.003: return
    x, y = cam.P(*c); R = cam.L(r)
    if x < -3 * R or y < -3 * R or x > img.shape[1] + 3 * R or y > img.shape[0] + 3 * R: return
    x0, x1 = int(max(0, x - 3 * R)), int(min(img.shape[1], x + 3 * R))
    y0, y1 = int(max(0, y - 3 * R)), int(min(img.shape[0], y + 3 * R))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * R * R)) * k
    img[y0:y1, x0:x1] += g[..., None] * (np.array(col, np.float32) / 255.0)


def figure_poly(x, y, h, phase):
    """a small worker silhouette (cap, coat, legs walking) standing at (x, y)=feet, height h."""
    s = h / 100.0
    sw = math.sin(phase) * 10
    pts = [(-9, -100), (9, -100), (11, -92), (-11, -92)]   # cap brim area
    body = [(-14, -78), (14, -78), (18, -40), (12, -36), (12 + sw * 0.6, 0), (4 + sw * 0.6, 0), (0, -34),
            (-4 - sw * 0.6, 0), (-12 - sw * 0.6, 0), (-12, -36), (-18, -40)]
    head = (0, -86, 9)
    return [(x + px * s, y + py * s) for px, py in body], (x, y - 86 * s, 9 * s), [(x + px * s, y + py * s) for px, py in pts]


def draw_dynamic(img8, cam, st):
    """moving parts.  img8: uint8 HxWx3 (drawn in place).  st: state dict for this frame."""
    t = st["t"]
    # --- relays: armatures + lamps
    x0, y0, x1, y1 = RELAY
    cw = (x1 - x0) / RELAY_COLS; ch = (y1 - y0) / RELAY_ROWS
    for r_ in range(RELAY_ROWS):
        for c_ in range(RELAY_COLS):
            cx = x0 + (c_ + 0.5) * cw; cy = y0 + (r_ + 0.5) * ch
            on = st["relays"][r_, c_]
            ang = -0.32 if on > 0.5 else 0.0
            ax, ay = cx + 12, cy - 44
            bx, by = ax + 34 * math.cos(math.pi / 2 + ang), ay + 80 * math.sin(math.pi / 2 + ang)
            _ln(img8, cam, (ax, ay), (bx + 4, by), STEEL_H, 7)
            _circ(img8, cam, (cx + 30, cy + 40), 9, LAMP if on > 0.5 else rgb("#24332f"))
    # --- gauges: needles (homeostat)
    for i, (gx, gy, gr) in enumerate(GAUGES):
        a = math.radians(-90 + 105 * float(np.clip(st["needles"][i], -1.15, 1.15)))
        tip = (gx + (gr - 30) * math.cos(a), gy + (gr - 30) * math.sin(a))
        tail = (gx - 40 * math.cos(a), gy - 40 * math.sin(a))
        _ln(img8, cam, tail, tip, INK, 9)
        _circ(img8, cam, (gx, gy), 20, STEEL_D)
        _circ(img8, cam, (gx, gy), 8, STEEL_H)
    # --- water clock level + float
    cx0, cy0, cx1, cy1 = CLOCK
    lvl = st["clock"]
    ytop = cy1 - 10 - (cy1 - cy0 - 20) * lvl
    _poly(img8, cam, [(cx0 + 6, ytop), (cx1 - 6, ytop), (cx1 - 6, cy1 - 12), (cx0 + 6, cy1 - 12)], CYAN_D)
    wob = 6 * math.sin(t * 7)
    _ln(img8, cam, (cx0 + 6, ytop + wob * 0.3), (cx1 - 6, ytop - wob * 0.3), CYAN, 8)
    _poly(img8, cam, [(cx0 + 120, ytop - 40), (cx1 - 120, ytop - 40), (cx1 - 100, ytop + 20), (cx0 + 100, ytop + 20)], STEEL)
    _ln(img8, cam, (cx0 + 60, ytop - 10), (cx0 - 80, ytop - 10), BRASS_H if st.get("warm") else STEEL_H, 8)
    # glass highlight
    _ln(img8, cam, (cx0 + 40, cy0 + 40), (cx0 + 40, cy1 - 40), (150, 190, 190), 10)
    # drips from the top nozzle into the clock
    for d in st["drips"]:
        _circ(img8, cam, ((cx0 + cx1) / 2, cy0 + 30 + d * (ytop - cy0 - 30)), 14, CYAN_H)
    # --- valves
    for i, (vx, vy, vr) in enumerate(VALVES):
        a0 = st["valve"] * (1 if i % 2 else -1) + i
        _circ(img8, cam, (vx, vy), vr, STEEL_D, 16)
        _circ(img8, cam, (vx, vy), vr, STEEL, 9)
        for k in range(4):
            a = a0 + k * math.pi / 2
            _ln(img8, cam, (vx, vy), (vx + vr * math.cos(a), vy + vr * math.sin(a)), STEEL, 10)
        _circ(img8, cam, (vx, vy), 16, STEEL_H)
    # --- burner knob
    kx, ky, kr = KNOB
    a = math.radians(-200 + 225 * st["burner"])
    _circ(img8, cam, (kx, ky), kr, STEEL_M)
    _circ(img8, cam, (kx, ky), kr, STEEL_H, 6)
    _ln(img8, cam, (kx, ky), (kx + (kr - 12) * math.cos(a), ky + (kr - 12) * math.sin(a)), INK, 26)
    # --- slips through the glass tube and into the hopper
    for (x, y, rot, col) in st["slips"]:
        c, s_ = math.cos(rot), math.sin(rot)
        q = [(x + c * dx - s_ * dy, y + s_ * dx + c * dy) for dx, dy in ((-34, -22), (34, -22), (34, 22), (-34, 22))]
        _poly(img8, cam, q, col)
    # --- figures on the conveyor
    for (x, y, h, ph, fall) in st["figures"]:
        body, head, cap = figure_poly(x, y, h, ph)
        if fall:
            ang = fall * 2.5
            body = [(x + (px - x) * math.cos(ang) - (py - y) * math.sin(ang), y + (px - x) * math.sin(ang) + (py - y) * math.cos(ang)) for px, py in body]
        q = np.array([cam.Pi(*p) for p in body], np.int32)
        cv2.polylines(img8, [q], True, INK, max(1, int(cam.L(10))), cv2.LINE_AA, 4)
        _circ(img8, cam, head[:2], head[2] + 5, INK)
        _poly(img8, cam, body, FIG)
        _circ(img8, cam, head[:2], head[2], FIG)
    # --- coins from the spout
    for (x, y, ph) in st["coins"]:
        w = abs(math.cos(ph)) * 26 + 4
        q = cam.P(x, y)
        cv2.ellipse(img8, (int(q[0] * 16), int(q[1] * 16)), (max(16, int(cam.L(w) * 16)), max(16, int(cam.L(26) * 16))), 0, 0, 360, BRASS, -1, cv2.LINE_AA, 4)
        cv2.ellipse(img8, (int(q[0] * 16), int(q[1] * 16)), (max(16, int(cam.L(w * 0.5) * 16)), max(16, int(cam.L(12) * 16))), 0, 0, 360, BRASS_H, -1, cv2.LINE_AA, 4)


def draw_sink(img, cam, st):
    """basin water with a log-spiral vortex. img float 0..1 (in place)."""
    cx, cy, rx, ry = SINK
    lvl = st["sink"]          # 0..1 fill of the basin
    if lvl < 0.02:
        return
    q = cam.P(cx, cy); RX = cam.L(rx * (0.55 + 0.45 * lvl)); RY = cam.L(ry * (0.55 + 0.45 * lvl))
    x0, x1 = int(max(0, q[0] - RX)), int(min(img.shape[1], q[0] + RX + 1))
    y0, y1 = int(max(0, q[1] - RY)), int(min(img.shape[0], q[1] + RY + 1))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u = (xx - q[0]) / RX; v = (yy - q[1]) / RY
    r = np.sqrt(u * u + v * v) + 1e-6
    inside = np.clip((1 - r) * RX / 3, 0, 1)
    th = np.arctan2(v, u)
    sw = st["swirl"]
    arms = 0.5 + 0.5 * np.sin(5 * (th + 2.2 * np.log(r) * sw) - t_spin(st) * (2 + 6 * sw))
    hole = np.clip((r - 0.10) / 0.06, 0, 1)
    dark = np.array(CYAN_D, np.float32) / 255; lite = np.array(CYAN, np.float32) / 255; hi = np.array(CYAN_H, np.float32) / 255
    col = dark[None, None] * (1 - arms[..., None] * 0.6) + lite[None, None] * arms[..., None] * (0.35 + 0.5 * sw) * r[..., None]
    col = col + hi[None, None] * (arms ** 8)[..., None] * 0.35 * (r > 0.3)[..., None]
    col = col * hole[..., None]
    a = inside[..., None]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + col * a


def t_spin(st):
    return st["t"] * 1.0 + st.get("spin", 0.0)
