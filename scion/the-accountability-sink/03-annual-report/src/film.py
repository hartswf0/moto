"""03 · The Oracle's Annual Report: a second-person 35mm split diptych (round 2).

Lead swarm  OUL:un-homme-qui-dort  (second-person address; a sleeper the night goes on without)
Support     ALL:092 Hands of Bresson (only hands are evidence; no faces, no words on screen)
            ALL:090 The Clock        (one diegetic clock per panel, both bound to film time)

Thesis: the same hour, two pairs of hands. One earns by lying still; the other earns only by being hit.
The film is bland if the panels are rich/poor wallpaper. It works only if a viewer can SEE, with no
captions, that the left ledger grows with zero gesture and the right ledger grows only on impact.
Both ledgers are the same unit, a strip of paper: ticker tape on the left, a time-card strip on the right.

Everything is drawn in code. No likeness of any real person appears. The song is unaltered.
Cue times are measured (src/cues.py), not set by hand.
"""
import math, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = 1280, 720, 24
HERE = os.path.dirname(os.path.abspath(__file__))
CUES = json.load(open(os.path.join(HERE, 'cues.json')))
DUR = CUES['duration_s']
NFR = int(math.floor(DUR * FPS))            # the last frame ends at the master's last sample: a hard cut

GUT = 12
PW, PH = (W - 3 * GUT) // 2, 680            # panels fill 94% of the frame height
PY = (H - PH) // 2
LX, RX = GUT, 2 * GUT + PW
CLOCK0 = 3 * 3600 + 14 * 60                 # 03:14:00
PAPER = (226, 218, 194)
TAPE_W = 9

def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def ramp(t, a, b):
    return ease((t - a) / (b - a)) if b > a else float(t >= a)

LINES, SLAMS, BEATS = CUES['lines'], CUES['slams'], CUES['beats']

def last_slam(t):
    p = [s for s in SLAMS if s <= t]
    return p[-1] if p else None

def slam_env(t):
    s = last_slam(t)
    return math.exp(-(t - s) / 0.10) if s is not None else 0.0

def recoil(t):
    """Damped spring on the workers' hands after each hit. The last hit rings longer, so the
    hands are still unsettled at the hard cut."""
    s = last_slam(t)
    if s is None:
        return 0.0
    dt = t - s
    tau = 0.85 if s == SLAMS[-1] else 0.35
    return 72 * math.exp(-dt / tau) * math.cos(2 * math.pi * dt / 0.26)

def slams_before(t):
    return sum(1 for s in SLAMS if s <= t)

def beat_phase(t):
    prev = [b for b in BEATS if b <= t]; nxt = [b for b in BEATS if b > t]
    if not prev or not nxt:
        return 0.0
    return (t - prev[-1]) / (nxt[0] - prev[-1])

def rest_amount(t):
    """After 'rest in peace' the press idles and the gloves lie in the sleeper's pose; the last hit takes it back."""
    a = CUES['lines'][-1]['t1'] + 0.2
    return ramp(t, a, a + 1.0) * (1 - ramp(t, SLAMS[-1] - 0.06, SLAMS[-1]))

# ------------------------------------------------------------------ hands, with volume
def hand_points(cx, cy, s, curl, spread, rot):
    ca, sa = math.cos(rot), math.sin(rot)
    P = lambda x, y: (cx + s * (x * ca - y * sa), cy + s * (x * sa + y * ca))
    palm = [P(x, y) for x, y in [(-0.42, 0.55), (-0.48, 0.05), (-0.40, -0.38), (0.40, -0.42), (0.50, 0.0), (0.42, 0.58), (0.0, 0.70)]]
    fingers = []
    for i, (bx, ln) in enumerate([(-0.31, 0.78), (-0.10, 0.92), (0.11, 0.88), (0.31, 0.70)]):
        x, y, a = bx, -0.40, -math.pi / 2 + (i - 1.5) * spread
        segs = [(x, y)]
        for k, f in enumerate((0.45, 0.32, 0.23)):
            a += curl * (0.35 + 0.25 * k)
            x += ln * f * math.cos(a); y += ln * f * math.sin(a); segs.append((x, y))
        fingers.append([P(*p) for p in segs])
    tx, ty, a = 0.45, 0.20, -0.35
    th = [(tx, ty)]
    for f in (0.36, 0.30):
        a -= 0.25 + curl * 0.3
        tx += f * math.cos(a); ty += f * math.sin(a); th.append((tx, ty))
    return palm, fingers, [P(*p) for p in th]

def hand_mask(size, cx, cy, s, curl, spread, rot, grow=0):
    m = Image.new('L', size, 0); d = ImageDraw.Draw(m)
    palm, fingers, thumb = hand_points(cx, cy, s, curl, spread, rot)
    w = max(3, int(s * 0.17)) + grow
    for poly in fingers + [thumb]:
        d.line(poly, fill=255, width=w, joint='curve')
        for p in (poly[0], poly[-1]):
            d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=255)
    d.polygon(palm, fill=255)
    if grow:
        d.polygon(palm, outline=255, width=grow)
    return m, fingers

def draw_hand(im, cx, cy, s, curl, spread, rot, base, light_dir=(-0.6, -0.8), lift=0.0):
    """Contact shadow, then a lit volume: the mask's distance-to-edge shading reads as roundness."""
    size = im.size
    # contact shadow: offset and blurred more as the hand lifts off the surface
    sh, _ = hand_mask(size, cx + 10 + 26 * lift, cy + 14 + 30 * lift, s, curl, spread, rot)
    sh = sh.filter(ImageFilter.GaussianBlur(6 + 14 * lift))
    im.paste((0, 0, 0), (0, 0), sh.point(lambda v: int(v * (0.55 - 0.35 * lift))))
    m, fingers = hand_mask(size, cx, cy, s, curl, spread, rot)
    # volume: blur of the mask = how far inside the silhouette; brighter toward the light
    inner = np.asarray(m.filter(ImageFilter.GaussianBlur(s * 0.09)), dtype=np.float32) / 255
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    lit = 0.5 + 0.5 * np.clip(((xx - cx) * light_dir[0] + (yy - cy) * light_dir[1]) / (s * 0.9), -1, 1)
    shade = (0.45 + 0.55 * inner ** 0.7) * (0.75 + 0.35 * lit)
    col = np.clip(np.array(base, dtype=np.float32)[None, None] * shade[..., None], 0, 255)
    layer = Image.fromarray(col.astype(np.uint8))
    im.paste(layer, (0, 0), m)
    d = ImageDraw.Draw(im)
    for poly in fingers:                       # knuckle creases
        q = poly[1]
        d.line([(q[0] - s * 0.05, q[1]), (q[0] + s * 0.05, q[1])], fill=tuple(int(c * 0.6) for c in base), width=2)

# ------------------------------------------------------------------ paper strips: the one unit both ledgers share
def draw_strip(d, x0, y0, L, floor_y, scroll):
    drop = min(L, floor_y - y0)
    pts = [(x0 + 5 * math.sin((y0 + i) * 0.045 + 1.3), y0 + i) for i in range(0, int(drop) + 1, 6)]
    if len(pts) > 1:
        d.line(pts, fill=PAPER, width=TAPE_W)
    for i in range(0, int(drop), 14):          # printed ticks scroll as paper advances; no legible numbers, no claims
        y = y0 + i + (scroll % 14)
        if y < y0 + drop - 4:
            d.line([(x0 - 3, y), (x0 + 3, y)], fill=(96, 88, 72), width=2)
    rest = L - drop
    if rest > 0:                               # the excess pools on the floor in loops, one per 46 px of paper
        n = rest / 46.0
        for k in range(int(n) + 1):
            frac = min(1.0, n - k)
            cx = x0 - 34 + 16 * math.sin(k * 2.1); cy = floor_y + 6 - (k % 6) * 4
            rw, rh = 40 + (k * 7) % 22, 12
            d.arc([cx - rw, cy - rh, cx + rw, cy + rh], 0, 360 * frac, fill=PAPER, width=TAPE_W - 2)

def tape_left(t):
    return 60 + 26.0 * t                                   # px of paper, linear in t: earned asleep

CARD_STEP = 120
def tape_right(t):
    """The time-card strip advances only on a hit, unrolling over 0.25 s."""
    L = 60.0
    for s in SLAMS:
        L += CARD_STEP * ramp(t, s, s + 0.25)
    return L

# ------------------------------------------------------------------ diegetic clocks (The Clock)
def draw_clock_face(d, x, y, r, t, rim, face, hands):
    d.ellipse([x - r - 5, y - r - 5, x + r + 5, y + r + 5], fill=rim)
    d.ellipse([x - r, y - r, x + r, y + r], fill=face)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        d.line([(x + (r - 7) * math.sin(a), y - (r - 7) * math.cos(a)), (x + (r - 2) * math.sin(a), y - (r - 2) * math.cos(a))], fill=hands, width=2)
    s = CLOCK0 + t
    for v, ln, wd in ((s / 43200 * 2 * math.pi, 0.5, 5), ((s / 3600) % 1 * 2 * math.pi, 0.78, 3), ((s % 60) / 60 * 2 * math.pi, 0.86, 1)):
        d.line([(x, y), (x + r * ln * math.sin(v), y - r * ln * math.cos(v))], fill=hands, width=wd)
    d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=hands)

# ------------------------------------------------------------------ left: YOU, asleep
SLEEP_X, SLEEP_Y, SLEEP_ROT, SLEEP_CURL = 250, 420, -1.35, 0.42

def left_panel(t):
    im = Image.new('RGB', (PW, PH), (16, 20, 30))
    d = ImageDraw.Draw(im)
    d.polygon([(30, 0), (250, 0), (450, PH), (110, PH)], fill=(28, 34, 48))           # moonlight
    d.rounded_rectangle([20, 250, PW - 170, PH + 40], 44, fill=(56, 62, 80))           # sheet
    for k in range(11):
        y = 300 + k * 32
        d.arc([4 - k * 9, y, PW - 130 + k * 4, y + 96], 190, 340, fill=(70, 77, 98), width=2)
    br = 2.5 * math.sin(2 * math.pi * t / 4.2)                                         # breath, the only motion
    d.polygon([(340, 480 + br), (PW - 170, 600), (PW - 170, PH), (300, PH), (290, 510 + br)], fill=(42, 48, 68))  # sleeve
    draw_hand(im, SLEEP_X, SLEEP_Y + br, 100, SLEEP_CURL, 0.04, SLEEP_ROT, (214, 206, 198))
    d = ImageDraw.Draw(im)
    nx = PW - 160
    d.rectangle([nx, 300, PW, PH], fill=(24, 22, 24)); d.line([(nx, 300), (PW, 300)], fill=(60, 56, 52), width=3)
    draw_clock_face(d, nx + 80, 250, 38, t, (90, 84, 70), (190, 196, 206), (24, 26, 34))   # bedside alarm clock
    d.rectangle([nx + 30, 300 - 4, nx + 130, 300], fill=(90, 84, 70))
    d.rectangle([nx + 32, 330, nx + 128, 382], fill=(62, 56, 46), outline=(130, 112, 74), width=2)  # ticker
    d.ellipse([nx + 58, 300, nx + 102, 336], outline=(170, 150, 96), width=2)
    draw_strip(d, nx + 80, 382, tape_left(t), PH - 34, 26.0 * t)
    return im

# ------------------------------------------------------------------ right: the workers, losing sleep
BENCH = 470

def right_panel(t):
    lamp = ramp(t, CUES['right_in'], CUES['right_in'] + 0.6)
    if CUES['right_in'] <= t < CUES['right_in'] + 0.6:                                # the sodium lamp strikes, flickering
        lamp *= 0.55 + 0.45 * (math.sin(t * 61) > 0)
    amb = 0.16 + 0.84 * lamp
    im = Image.new('RGB', (PW, PH), (40, 28, 18))
    d = ImageDraw.Draw(im)
    for k in range(12):
        c = 44 + k * 5
        d.ellipse([PW / 2 - 340 + k * 22, -150 + k * 14, PW / 2 + 340 - k * 22, 360 - k * 8], fill=(c + 30, c, int(c * 0.45)))
    d.rectangle([0, BENCH, PW, PH], fill=(54, 46, 40)); d.line([(0, BENCH), (PW, BENCH)], fill=(120, 100, 70), width=3)
    # wall: the shift clock and the time-clock whose card strip is the workers' ledger
    draw_clock_face(d, PW - 80, 74, 38, t, (70, 60, 44), (214, 200, 168), (30, 22, 14))
    d.rectangle([28, 40, 128, 130], fill=(92, 84, 72), outline=(30, 24, 18), width=3)
    d.rectangle([48, 60, 108, 82], fill=(30, 26, 22))
    draw_strip(d, 78, 130, tape_right(t), BENCH - 8, tape_right(t))
    # the press
    rest = rest_amount(t); slam = slam_env(t); bt = beat_phase(t)
    ram_y = 170 + 40 * (1 - bt) ** 6 * (1 - rest) + (BENCH - 70 - 170) * slam
    d.rectangle([PW / 2 - 76, 60, PW / 2 + 76, 140], fill=(70, 66, 60), outline=(20, 18, 16), width=3)
    d.rectangle([PW / 2 - 20, 140, PW / 2 + 20, ram_y], fill=(112, 106, 98))
    d.rectangle([PW / 2 - 64, ram_y, PW / 2 + 64, ram_y + 36], fill=(150, 30, 24), outline=(20, 18, 16), width=3)
    d.rectangle([PW / 2 - 84, BENCH - 34, PW / 2 + 84, BENCH], fill=(80, 76, 70), outline=(20, 18, 16), width=3)
    # gloved hands feed the die; each hit throws them back on a damped spring
    rc = recoil(t)
    feed = 18 * math.sin(2 * math.pi * bt) * (1 - rest)
    curl = 0.30 + (SLEEP_CURL - 0.30) * rest
    for side in (-1, 1):
        x = PW / 2 + side * (150 - feed - 25 * rest + abs(rc))
        y = BENCH + 22 * rest - 0.45 * abs(rc)
        rot = (-side * 1.25) * (1 - rest) + (SLEEP_ROT if side < 0 else -SLEEP_ROT) * rest + side * rc * 0.004
        draw_hand(im, x, y, 102, curl, 0.08, rot, (156, 124, 72), lift=min(1, abs(rc) / 72))
    a = np.asarray(im, dtype=np.float32) * amb
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

# ------------------------------------------------------------------ 35mm surface: softness, halation, grain, falloff, weave
RNG = np.random.default_rng(3)
def vignette(w, h, k):
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    return np.clip(1 - k * r ** 2.4, 0, 1)[..., None]
VIG = vignette(PW, PH, 0.40)

def film_surface(im, tint):
    im = im.filter(ImageFilter.GaussianBlur(0.7))
    a = np.asarray(im, dtype=np.float32)
    hi = np.clip(a.max(2) - 150, 0, None)                                              # halation from highlights
    halo = np.asarray(Image.fromarray(hi.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), dtype=np.float32)
    a = a + halo[..., None] * np.array([0.55, 0.20, 0.08])
    a = a * VIG * np.array(tint, dtype=np.float32)
    a = a + RNG.normal(0, 7, a.shape[:2])[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def frame(i):
    t = i / FPS
    canvas = Image.new('RGB', (W, H), (5, 5, 6))
    d = ImageDraw.Draw(canvas)
    L = film_surface(left_panel(t), (0.92, 0.97, 1.08))
    R = film_surface(right_panel(t), (1.10, 0.96, 0.78))
    slam = slam_env(t)
    jx = int(round(10 * slam * math.sin(i * 2.7))); jy = int(round(7 * slam))
    canvas.paste(L, (LX, PY))
    canvas.paste(R, (RX + jx, PY + jy))
    g = ramp(t, CUES['masterpiece'], CUES['masterpiece'] + 0.8)                         # "they called it a masterpiece"
    if g > 0:
        gc = tuple(int(c * g) for c in (196, 160, 84))
        for k in range(5):
            d.rectangle([LX - 1 - k, PY - 1 - k, LX + PW + k, PY + PH + k], outline=gc)
        d.rectangle([LX + 4, PY + 4, LX + PW - 5, PY + PH - 5], outline=tuple(int(c * g * 0.6) for c in (196, 160, 84)), width=2)
    if slam > 0.05:                                                                    # a short bloom, secondary to the recoil
        box = (RX + jx, PY + jy, RX + jx + PW, PY + jy + PH)
        canvas.paste(Image.blend(canvas.crop(box), Image.new('RGB', (PW, PH), (200, 40, 24)), 0.15 * slam), box[:2])
    # gate weave: the whole strip of film drifts sub-pixel, slowly (both panels; not the slam)
    wx = 0.6 * math.sin(i * 0.37) + 0.3 * math.sin(i * 1.13); wy = 0.5 * math.sin(i * 0.29 + 1)
    return canvas.transform(canvas.size, Image.AFFINE, (1, 0, -wx, 0, 1, -wy), resample=Image.BILINEAR)
