"""10 . The Unaccountability Machine (1) -- FINAL.

A six-storey cutaway dollhouse. Marionettes on one rig pass the buck (a red slip) down,
floor to floor, by stairwell and pipe stack, to the sink in the basement; profit rides a
glass riser up to the cup on the roof. Above the roof: the Oracle's rig, his shadow, his
hand, and finally his face. Dollhouse pastels; archive only inside the house's own TVs,
portraits and windows (<= 2x, scanlined when pushed).

  python3 measure.py   (onsets of the master -> out/measure.json)
  python3 clips.py     (fetch the archive clips -> out/clips/)
  python3 final.py [--frames a:b] [--still t1,t2,...] [--workers 4]
Renders 1280x720 24 fps H.264, muxes the UNALTERED master 10.ogg -> out/final.mp4.
"""
import sys, os, json, math, argparse, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../.."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "cast"))
import clips as CL
import house as HS
import cast as C

W, H, FPS = 1280, 720, 24
MEAS = json.load(open(os.path.join(HERE, "out/measure.json")))
DUR = 278.222
NF = int(DUR * FPS)
ON = np.array(MEAS["onsets"]); ONS = np.array(MEAS["strength"])
ENV = np.array(MEAS["env24"]); DB = np.array(MEAS["db24"])
BEATS = np.array(json.load(open(os.path.join(ROOT, "src/beatgrids.json")))["10"]["beat_times"])
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def snap(t, win=0.22, minst=0.15):
    """nearest strong measured onset to t (within win), else t."""
    m = (np.abs(ON - t) <= win) & (ONS >= minst)
    if not m.any(): return float(t)
    idx = np.where(m)[0]
    sc = ONS[idx] - 0.8 * np.abs(ON[idx] - t) / win
    return float(ON[idx[np.argmax(sc)]])

def onsets_between(a, b, minst=0.3, gap=0.45):
    out = []
    for t, s in zip(ON, ONS):
        if a < t < b and s >= minst and (not out or t - out[-1] >= gap): out.append(float(t))
    return out

def env(t): return float(ENV[min(len(ENV) - 1, max(0, int(t * FPS)))])
def hit(t, width=0.18, minst=0.35):
    """0..1 decaying pulse after each strong onset."""
    i = np.searchsorted(ON, t) - 1
    v = 0.0
    for j in (i, i - 1):
        if 0 <= j < len(ON) and ONS[j] >= minst:
            d = t - ON[j]
            if 0 <= d < 4 * width: v = max(v, ONS[j] * math.exp(-d / width))
    return v

def ss(a, b, x):
    if b == a: return float(x >= b)
    u = min(1.0, max(0.0, (x - a) / (b - a))); return u * u * (3 - 2 * u)
def lerp(a, b, k): return a + (b - a) * k
def beat_phase(t):
    k = np.searchsorted(BEATS, t) - 1
    if k < 0 or k + 1 >= len(BEATS): return 0.0, 0
    return (t - BEATS[k]) / (BEATS[k + 1] - BEATS[k]), k

# ======================================================================== lyric times (cues.json + measured)
L = dict(machine=0.5, sink1=2.9, ink=6.54, sink2=9.72, parts=15.06, sinkA=17.58, brother=20.04, septic=26.14,
         professor=29.04, flushed=31.52, deleg=38.31, abdic=40.4, termin=41.84, comp=44.0, king=50.75, throne=53.4,
         crown=56.32, rail=62.82, griev=67.82, stock=75.28, broke=79.24, quiet=82.76, soul=89.37, metrics=113.16,
         hosp=116.74, colder=121.82, congrats=126.96, maths=129.56, relax=133.6, buck=137.72, down=142.3, cup=145.32,
         forever=150.68, undertaker=153.16, volat=157.1, six=160.38, passed=165.48, subs=170.22, dest=177.82,
         invest=183.08, write=190.86, great=193.0, finan=194.36, legend=196.28, no=197.88, trough=198.58, config=201.9,
         inscr=207.8, H1=215.81, H2=217.29, H3=220.36, ev=221.9, P=223.89, groove_end=254.19, end=277.6)
for k in ("parts", "septic", "flushed", "deleg", "king", "throne", "crown", "rail", "griev", "stock", "broke", "soul",
          "metrics", "hosp", "colder", "congrats", "maths", "buck", "down", "cup", "forever", "six", "passed", "subs",
          "dest", "invest", "write", "H1", "H2", "H3", "P"):
    L[k] = snap(L[k], 0.18)

# ======================================================================== palette / backgrounds
def _grad(top, bot, h=H, w=W):
    a = np.array(HS.hexc(top)[:3], np.float32) / 255; b = np.array(HS.hexc(bot)[:3], np.float32) / 255
    k = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    return np.broadcast_to(a + (b - a) * k, (h, w, 3)).copy()

@functools.lru_cache(None)
def sky(kind):
    rng = np.random.default_rng(7)
    if kind == "night":
        im = _grad("#1d1838", "#5a3f6e")
        for _ in range(260):
            x, y = rng.integers(0, W), rng.integers(0, int(H * 0.8)); r = rng.uniform(0.6, 1.6)
            cv2.circle(im, (int(x), int(y)), int(round(r)), (1.0, 0.95, 0.9), -1, cv2.LINE_AA)
        cv2.circle(im, (1040, 140), 70, (0.99, 0.95, 0.86), -1, cv2.LINE_AA)
        im = cv2.GaussianBlur(im, (0, 0), 0.6)
    elif kind == "dusk":
        im = _grad("#f6b7c9", "#fde7c4")
        cv2.circle(im, (1020, 520), 120, (1.0, 0.93, 0.78), -1, cv2.LINE_AA)
    elif kind == "storm":
        im = _grad("#2b2347", "#7a4f78")
    elif kind == "cold":
        im = _grad("#7fa2c9", "#d8e6f5")
    else:  # day
        im = _grad("#bfe3f5", "#fde9f0")
    return im.astype(np.float32)

def lightning(t):
    """(intensity 0..1, seed) of the lightning strike on the latest strong onset in the storm passages."""
    if not (L["passed"] - 0.2 < t < L["write"] or L["H1"] - 0.2 < t < L["groove_end"]): return 0.0, 0
    i = np.searchsorted(ON, t) - 1
    for j in (i, i - 1, i - 2):
        if 0 <= j < len(ON) and ONS[j] >= 0.55 and 0 <= t - ON[j] < 0.32:
            d = t - ON[j]
            return float(math.exp(-d / 0.09) * (0.6 + 0.4 * (int(d * 48) % 2 == 0))), j
    return 0.0, 0

def storm_sky(img, t):
    k, seed = lightning(t)
    if k <= 0.02: return
    img += k * 0.55 * np.array([0.75, 0.75, 1.0], np.float32)
    rng = np.random.default_rng(seed)
    x = rng.uniform(120, W - 120); y = -10.0; pts = [(x, y)]
    while y < H * 0.75:
        y += rng.uniform(30, 70); x += rng.normal(0, 38); pts.append((x, y))
    lay = np.zeros((H, W), np.float32)
    p_ = (np.asarray(pts) * 16).round().astype(np.int32)
    cv2.polylines(lay, [p_], False, 1.0, 3, cv2.LINE_AA, shift=4)
    glow = cv2.GaussianBlur(lay, (0, 0), 9)
    img += (k * (lay + 2.5 * glow))[..., None] * np.array([1.0, 0.98, 1.0], np.float32)

@functools.lru_cache(None)
def rain_layer():
    rng = np.random.default_rng(21)
    lay = np.zeros((H * 2, W), np.float32)
    for _ in range(900):
        x, y = rng.uniform(-200, W), rng.uniform(0, 2 * H); l = rng.uniform(30, 70)
        cv2.line(lay, (int(x), int(y)), (int(x + 0.28 * l), int(y + l)), float(rng.uniform(0.35, 0.9)), 1, cv2.LINE_AA)
    return lay

def add_rain(img, t, k=0.3):
    lay = rain_layer(); off = int(t * 1500) % H
    r = lay[off:off + H][..., None]
    img[:] = img * (1 - k * r) + k * r * np.array([0.88, 0.9, 1.0], np.float32)

@functools.lru_cache(None)
def grain_bank():
    rng = np.random.default_rng(11)
    return [cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8) for _ in range(6)]

@functools.lru_cache(None)
def vignette():
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((X / W - .5) * 1.3) ** 2 + ((Y / H - .5) * 1.1) ** 2)
    return (1 - 0.38 * np.clip(d, 0, 1) ** 2.2)[..., None]

# ======================================================================== archive treatment
@functools.lru_cache(None)
def is_bw(key):
    a = CL.frames(key)[len(CL.frames(key)) // 2]
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
    return float(hsv[..., 1].mean()) < 28

def clip_img(key, t, tint, speed=1.0):
    """archive frame as float 0..1, B&W duotoned into the room's pastel, colour lifted toward plum."""
    f = CL.frame(key, t, speed).astype(np.float32) / 255
    if is_bw(key):
        g = f.mean(2, keepdims=True)
        dark = np.array(tint, np.float32) * 0.28 + np.array([0.10, 0.06, 0.14], np.float32)
        lite = np.array([1.0, 0.97, 0.92], np.float32)
        f = dark + (lite - dark) * np.clip(g * 1.1, 0, 1)
    else:
        f = 0.06 + 0.94 * f
        f = f * np.array([1.0, 0.97, 1.0], np.float32) + np.array([0.03, 0.0, 0.04], np.float32)
    return np.clip(f, 0, 1)

# ======================================================================== state of the house over time
def facade_open(t):
    """0 shut .. 1 swung fully open (hinge on the left)."""
    if t < L["sink1"]: return 0.0
    if t < L["ink"]: return 0.22 * ss(L["sink1"], L["sink1"] + 0.35, t)
    if t < L["sink2"]: return 0.22 + 0.3 * ss(L["ink"], L["ink"] + 0.4, t)
    if t < L["write"]: return 0.52 + 0.48 * ss(L["sink2"], L["sink2"] + 0.7, t)
    if t < L["ev"]: return 1.0 - ss(L["write"], L["write"] + 0.9, t)
    if t < L["groove_end"]: return ss(L["ev"], L["P"] - 0.2, t)
    return 1.0

def lights(t, room):
    f, s = room
    i = HS.ORDER.index(room) if room in HS.ORDER else 12
    if t < 2.0: return ss(L["machine"] + 0.08 * (12 - i), L["machine"] + 0.08 * (12 - i) + 0.12, t)
    if L["broke"] < t < L["broke"] + 3.2:          # system breaks down: flicker
        return 0.35 + 0.65 * (math.sin(t * 61 + i * 2.1) > -0.2)
    if L["trough"] + 1.5 < t < L["H1"]:            # the quiet: floors go dark one by one, top first
        k = (t - (L["trough"] + 1.5)) / 2.4
        return 1.0 - ss(i * 0.9, i * 0.9 + 0.8, k) * 0.85
    if L["groove_end"] < t:
        if room == (6, "L"): return 1.0
        return 1.0 - 0.8 * ss(L["groove_end"] + 6, L["groove_end"] + 14, t)
    return 1.0

def cold(t, room):
    """thermostat passage: every room goes cold except the chairman's office."""
    if room == (6, "L"): return 0.0
    i = HS.ORDER.index(room) if room in HS.ORDER else 12
    if L["metrics"] - 0.3 < t < L["buck"]:
        a = ss(L["metrics"], L["colder"] - 1, t) * 0.45 + ss(L["colder"] + 0.25 * i, L["colder"] + 0.25 * i + 1.0, t) * 0.55
        return a * (1 - ss(L["buck"] - 1.2, L["buck"], t))
    return 0.0

def water_level(t):
    """world y of the flood surface (None = dry). The sink overflows from 'subsidiaries passed the cash'."""
    if t < L["subs"]: return None
    if t < L["write"]:
        u = ss(L["subs"], L["write"], t)
        return HS.BY1 - 60 - u * (HS.BY1 - 60 - (HS.RB + 2.4 * HS.SH))
    if t < L["groove_end"]:
        base = HS.RB + 2.4 * HS.SH
        if t > L["P"]: base -= ss(L["P"] + 6, L["groove_end"], t) * 1.9 * HS.SH
        return base
    lv = HS.RB + 0.5 * HS.SH + ss(L["groove_end"] + 1, L["groove_end"] + 9, t) * (HS.BY1 + 40 - HS.RB - 0.5 * HS.SH)
    return None if lv >= HS.BY1 else lv

def riser_flow(t):
    """0..1 coin traffic up the riser."""
    v = 0.15
    for a, b, k in ((L["termin"], L["king"], 0.6), (L["rail"], L["griev"] + 1, 0.9), (L["stock"], L["broke"], 0.8),
                    (L["soul"], L["metrics"], 0.55), (L["down"], L["forever"], 1.0), (L["subs"], L["write"], 1.0),
                    (L["P"] + 0.6, L["groove_end"], 1.0)):
        if a <= t < b: v = max(v, k)
    if t < L["parts"] or L["trough"] < t < L["P"]: v = 0.0
    return v

def cup_fill(t):
    return min(1.0, 0.1 + 0.9 * ss(10, L["write"], t) + 0.3 * ss(L["down"], L["cup"] + 2, t))

def shake(t):
    a = 0.0
    if L["passed"] <= t < L["write"]: a = 2 + 6 * ss(L["passed"], L["write"], t)
    if L["P"] + 0.5 <= t < L["groove_end"]: a = 7 + 5 * ss(L["P"], L["groove_end"], t)
    if L["H1"] <= t < L["ev"]: a = 4
    a *= 0.4 + hit(t, 0.12)
    return a

def puppet_mode(t):
    if t < L["sink2"] + 2.6: return "slack"
    if t < L["sink2"] + 3.6: return "rise"
    if L["metrics"] < t < L["buck"]: return "shiver"
    if L["broke"] <= t < L["broke"] + 3.4: return "blame"
    if L["passed"] <= t < L["write"]: return "thrash"
    if L["trough"] <= t < L["P"]: return "hang"
    if L["P"] <= t < L["P"] + 0.55: return "collapse"
    if L["P"] + 0.55 <= t < L["groove_end"]: return "dance"
    if t >= L["groove_end"]: return "sink"
    return "work"

# --------------------------------------------------------------- the buck: tracks of (t0, t1, [waypoints])
def _stair_path(f_from, f_to):
    """waypoints down the stairwell from storey f_from to f_to (zigzag along the flights)."""
    pts = []
    for f in range(f_from, f_to, -1):
        y0 = HS.RB + (6 - f) * HS.SH + HS.FS; y1 = y0 + HS.RH
        a, b = (HS.STX1 - 20, y0 + 10), (HS.STX0 + 20, y1 - 30)
        if f % 2: a, b = (HS.STX0 + 20, y0 + 10), (HS.STX1 - 20, y1 - 30)
        pts += [a, b]
    if f_to == 0: pts += [(HS.STX1 - 20, HS.BY0 + 140), (HS.CX, HS.BY1 - 120)]
    return pts

def _hand(room):
    x0, y0, x1, y1 = HS.room_rect(*room)
    return ((x0 + x1) / 2 + (110 if room[1] == "L" else -110), y1 - 110)

def _door(room):
    f, s = room
    y = HS.floor_y(f) - 40
    return (HS.STX0 + 10, y) if s == "L" else (HS.STX1 - 10, y)

def pass_route(a, b, how="stairs"):
    """waypoints from room a down to room b (b may be 0 = the sink)."""
    pts = [_hand(a)]
    if how == "pipe":
        x0, y0, x1, y1 = HS.room_rect(*a)
        pts += [(x1 - 60, y1 - 8), ((HS.PIPE_X0 + HS.PIPE_X1) / 2, y1 - 6)]
        pts += [((HS.PIPE_X0 + HS.PIPE_X1) / 2, HS.BY1 - 125), (HS.HX1 - 40, HS.BY1 - 125), (HS.CX + 40, HS.BY1 - 125)]
        return pts
    pts.append(_door(a))
    fb = 0 if b == 0 else b[0]
    if fb == a[0]:
        pts.append(_door(b)); pts.append(_hand(b)); return pts
    pts += _stair_path(a[0], fb)
    if b != 0: pts += [_door(b), _hand(b)]
    return pts

BUCKS = []   # list of tracks: dict(t0, t1, pts, flush)
def add_buck(t0, dur, a, b, how="stairs", hold=0.0, stay=True):
    BUCKS.append(dict(t0=t0, t1=t0 + dur, pts=pass_route(a, b, how), hold=hold, b=b, stay=stay))

def chain(t0, rooms, step, how="stairs"):
    t = t0
    for a, b in zip(rooms[:-1], rooms[1:]):
        add_buck(t, step, a, b, how, stay=False); t += step

def _build_bucks():
    R = lambda f, s: (f, s)
    # first flush: from the board room down the pipe to the sink ("flushed away")
    add_buck(L["flushed"] - 0.2, 3.6, R(6, "R"), 0, "pipe", stay=False)
    # 59-62: scratch; the buck tumbles one floor per beat
    chain(L["crown"] + 3.0, [R(6, "R"), R(5, "R"), R(4, "R")], 0.95)
    # grievance: handed down from the rail crew to the factory floor
    chain(L["griev"] + 0.3, [R(4, "R"), R(3, "L"), R(2, "R"), R(1, "L")], 1.15)
    # system breaks down: plunge down the stack
    add_buck(L["broke"] + 0.2, 2.6, R(6, "R"), 0, "pipe", stay=False)
    # the buck gets passed: every room at once, down the stairs
    for i, rm in enumerate(HS.ORDER[1:]):
        f, s = rm
        add_buck(L["buck"] + 0.12 * i, 3.6 + 0.2 * f, rm, 0, "stairs" if i % 2 else "pipe", stay=False)
    for i, rm in enumerate(HS.ORDER[1:]):
        add_buck(L["down"] + 0.1 * i, 2.4 + 0.15 * rm[0], rm, 0, "pipe" if i % 2 else "stairs", stay=False)
    # managers passed the blame: relay down the whole house, twice, overlapping
    seq = [R(6, "R"), R(5, "L"), R(5, "R"), R(4, "L"), R(4, "R"), R(3, "L"), R(3, "R"), R(2, "L"), R(2, "R"), R(1, "L"), R(1, "R")]
    chain(L["passed"], seq, 0.42)
    chain(L["passed"] + 1.9, seq[::-1][:1] + seq[1:], 0.45)
    chain(L["invest"], [R(1, "R"), R(1, "L"), R(2, "R"), R(2, "L")], 0.9)
    # the dance: bucks fly everywhere
    rng = np.random.default_rng(3)
    t = L["P"] + 0.8
    while t < L["groove_end"] - 1:
        a = HS.ORDER[1 + rng.integers(11)]
        add_buck(t, 1.6 + rng.uniform(0, 1.2), a, 0, ["pipe", "stairs"][rng.integers(2)], stay=False)
        t += 0.35 + rng.uniform(0, 0.4)
_build_bucks()

def _along(pts, u):
    pts = np.asarray(pts, np.float32)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); tot = seg.sum()
    d = u * tot; i = 0
    while i < len(seg) - 1 and d > seg[i]: d -= seg[i]; i += 1
    k = 0 if seg[i] == 0 else d / seg[i]
    return pts[i] + (pts[i + 1] - pts[i]) * min(1, k)

def _buck_pos(b, t):
    u = (t - b["t0"]) / (b["t1"] - b["t0"])
    u = min(1.0, max(0.0, u))
    e = u * u * (3 - 2 * u) * 0.35 + u * 0.65
    return _along(b["pts"], e)

def bucks_at(t, trails=False):
    out = []
    for b in BUCKS:
        if b["t0"] <= t <= b["t1"] + (0.6 if not b["stay"] else 1e9):
            u = (t - b["t0"]) / (b["t1"] - b["t0"])
            if u > 1:
                if b["b"] == 0:   # swirling into the drain
                    a = (u - 1) * 14; r = 30 * max(0, 1 - (u - 1) * 1.6)
                    p = np.array([HS.CX + r * math.cos(a), HS.BY1 - 120 + 0.4 * r * math.sin(a)])
                    out.append((p, a, max(0, 1 - (u - 1) * 1.6), None)); continue
                out.append((_buck_pos(b, t), t * 7 + b["t0"], 1.0, None)); continue
            tr = [_buck_pos(b, t - k * 0.035) for k in range(8, -1, -1) if t - k * 0.035 >= b["t0"]] if trails else None
            out.append((_buck_pos(b, t), t * 7 + b["t0"], 1.0, tr))
    return out

# --------------------------------------------------------------- what plays on each room's screen
PLAY = {   # room -> base playlist
 (6, "L"): ["atwindow", "carsil", "driver"], (6, "R"): ["ticker", "boardmeet", "digits"],
 (5, "L"): ["countroom", "cashbelt", "bills100"], (5, "R"): ["vaultdoor", "goldbars", "bullioncart"],
 (4, "L"): ["streamliner", "freight"], (4, "R"): ["railgang", "sledge"],
 (3, "L"): ["typing", "clerks", "rows"], (3, "R"): ["hourglass", "racingclock", "superint"],
 (2, "L"): ["enrober", "seesbox", "chocpack"], (2, "R"): ["dq", "coke", "burger"],
 (1, "L"): ["factory", "tvline", "bobbins"], (1, "R"): ["timeclock", "gate", "batteries"],
}
MONEY = ["vaultdoor", "bills100", "bullioncart", "goldbars", "goldchest", "handcoins", "coinpour", "cashbelt", "countroom",
         "vaulthatch", "safewheel", "silverbin", "nyse", "bankhall", "palace", "banquet", "castle", "yacht", "limo", "molten",
         "cashcart", "coinheap", "jewels", "ingotrack", "liner", "cufflinks"]
SHOW = ["pegasus", "chevy", "frigidaire", "acro", "batteries", "dq"]

def tv_key(room, t, override=None):
    if override and room in override: return override[room]
    i = HS.ORDER.index(room)
    if L["soul"] <= t < L["metrics"] or L["dest"] <= t < L["write"]:
        return MONEY[(i * 5 + int(t / 1.55)) % len(MONEY)]
    if L["P"] + 0.6 <= t < L["groove_end"]:
        pool = SHOW + MONEY[:8]
        return pool[(i * 3 + int(t / 1.56)) % len(pool)]
    if L["six"] <= t < L["passed"]:
        return ["littlehouse", "rowhouses", "tracthouses", "trailer"][i % 4]
    if L["volat"] <= t < L["six"]:
        return ["stopclock", "tape", "hourglass"][i % 3]
    if L["metrics"] <= t < L["buck"] and room != (6, "L"):
        return ["floodrow", "floodstreet", "rows", "clerks", "gate"][i % 5]
    pl = PLAY[room]
    return pl[int(t / 9.0 + i) % len(pl)]

# ======================================================================== drawing helpers (screen space)
def _pt(p): return (int(round(p[0] * 16)), int(round(p[1] * 16)))
def poly(img, pts, col, closed=True):
    p = (np.asarray(pts) * 16).round().astype(np.int32)
    cv2.fillPoly(img, [p], col, cv2.LINE_AA, shift=4)
def line(img, a, b, col, w):
    cv2.line(img, _pt(a), _pt(b), col, max(1, int(round(w))), cv2.LINE_AA, shift=4)
def pline(img, pts, col, w, closed=False):
    p = (np.asarray(pts) * 16).round().astype(np.int32)
    cv2.polylines(img, [p], closed, col, max(1, int(round(w))), cv2.LINE_AA, shift=4)
def circ(img, c, r, col, w=-1):
    cv2.circle(img, _pt(c), max(1, int(round(r * 16))), col, w if w < 0 else max(1, int(round(w))), cv2.LINE_AA, shift=4)
def rgbf(h): return tuple(float(v) / 255 for v in HS.hexc(h)[:3])

def puppet_fear(t, mode):
    """0 = the painted smile, 0.5 = blank, 1 = frightened. Rises with the heat and in the crises."""
    f = float(np.clip((frog_heat(t) - 0.35) / 0.55, 0, 0.7))
    if mode in ("shiver", "blame"): f = max(f, 0.55)
    if mode in ("thrash", "collapse"): f = 1.0
    if mode == "dance": f = max(f, 0.75)
    if t < L["soul"]: f = min(f, 0.25 if mode not in ("blame",) else 0.6)
    return f

def costume(img, slot, hp, r, s, tint, sh, hip, rot, P, shp, torso):
    """distinct silhouettes per floor: top hats + ties, green visors, engineer caps, bobbed hair + specs,
    paper hats + aprons, flat caps / hard hats."""
    job = HS.ROOMS[slot["room"]]["name"]; k = slot["k"]
    C_ = lambda h_: tint(np.array(rgbf(h_)))
    up = np.array([0, -1.0])
    if job in ("board", "omaha"):
        poly(img, [hp + [-1.25 * r, -0.62 * r], hp + [1.25 * r, -0.62 * r], hp + [1.25 * r, -0.8 * r], hp + [-1.25 * r, -0.8 * r]], C_("#1d1a22"))
        poly(img, [hp + [-0.75 * r, -0.75 * r], hp + [0.75 * r, -0.75 * r], hp + [0.7 * r, -2.2 * r], hp + [-0.7 * r, -2.2 * r]], C_("#1d1a22"))
        poly(img, [hp + [-0.72 * r, -0.95 * r], hp + [0.72 * r, -0.95 * r], hp + [0.72 * r, -1.15 * r], hp + [-0.72 * r, -1.15 * r]], C_("#8a1f2e"))
        poly(img, [P(sh + rot((-3, 2))), P(sh + rot((3, 2))), P(sh + rot((4, 30))), P(sh + rot((0, 36))), P(sh + rot((-4, 30)))], C_("#c0303a"))
        poly(img, [P(sh + rot((-9, 0))), P(sh + rot((9, 0))), P(sh + rot((0, 10)))], C_("#fffaf2"))
    elif job in ("count", "vault"):
        poly(img, [hp + [-1.0 * r, -0.65 * r], hp + [1.0 * r, -0.65 * r], hp + [0.85 * r, -0.95 * r], hp + [-0.85 * r, -0.95 * r]], C_("#3f2f28"))
        poly(img, [hp + [-0.3 * r, -0.45 * r], hp + [1.7 * r, -0.2 * r], hp + [1.6 * r, -0.5 * r], hp + [-0.3 * r, -0.75 * r]] if k % 2 == 0 else
             [hp + [0.3 * r, -0.45 * r], hp + [-1.7 * r, -0.2 * r], hp + [-1.6 * r, -0.5 * r], hp + [0.3 * r, -0.75 * r]], (0.25, 0.75, 0.45))
        for sx_ in (-1, 1): line(img, P(sh + rot((sx_ * 15, 22))), P(sh + rot((sx_ * 15, 30))), C_("#d9b45a"), max(1, 3 * s))
    elif job in ("rail", "crew"):
        poly(img, [hp + [-1.0 * r, -0.4 * r], hp + [1.0 * r, -0.4 * r], hp + [1.05 * r, -1.25 * r], hp + [-1.05 * r, -1.25 * r]], C_("#3a5a8a"))
        for j_ in range(3): line(img, hp + [(-0.7 + 0.7 * j_) * r, -0.45 * r], hp + [(-0.7 + 0.7 * j_) * r, -1.2 * r], C_("#f4f0e6"), max(1, 0.18 * r))
        poly(img, [hp + [0.6 * r, -0.4 * r], hp + [1.8 * r, -0.3 * r], hp + [1.7 * r, -0.55 * r], hp + [0.6 * r, -0.6 * r]], C_("#24324a"))
        poly(img, [P(sh + rot((-10, -2))), P(sh + rot((10, -2))), P(sh + rot((0, 12)))], C_("#d8402e"))   # bandana
    elif job in ("insure", "claims"):
        if job == "insure":   # bobbed hair + specs
            cv2.ellipse(img, _pt(hp + [0, -0.25 * r]), (int(1.15 * r * 16), int(1.0 * r * 16)), 0, 180, 360, C_("#5a2f24"), -1, cv2.LINE_AA, shift=4)
            for sx_ in (-1, 1): poly(img, [hp + [sx_ * 1.15 * r, -0.3 * r], hp + [sx_ * 1.2 * r, 0.6 * r], hp + [sx_ * 0.85 * r, 0.5 * r], hp + [sx_ * 0.9 * r, -0.3 * r]], C_("#5a2f24"))
            if s > 0.3:
                for sx_ in (-1, 1): circ(img, hp + [sx_ * 6 * s, -2 * s], 4.5 * s, (0.15, 0.12, 0.1), max(1, 1.2 * s))
        else:                  # bowler hats
            cv2.ellipse(img, _pt(hp + [0, -0.55 * r]), (int(0.85 * r * 16), int(0.85 * r * 16)), 0, 180, 360, C_("#2a2a30"), -1, cv2.LINE_AA, shift=4)
            poly(img, [hp + [-1.3 * r, -0.5 * r], hp + [1.3 * r, -0.5 * r], hp + [1.2 * r, -0.68 * r], hp + [-1.2 * r, -0.68 * r]], C_("#2a2a30"))
    elif job in ("candy", "soda"):
        col = "#fffaf2"
        poly(img, [hp + [-1.0 * r, -0.5 * r], hp + [1.0 * r, -0.5 * r], hp + [0.0, -1.6 * r]] if job == "candy" else
             [hp + [-1.05 * r, -0.5 * r], hp + [1.05 * r, -0.5 * r], hp + [0.8 * r, -1.2 * r], hp + [-0.8 * r, -1.2 * r]], C_(col))
        if job == "soda": line(img, hp + [-0.95 * r, -0.75 * r], hp + [0.95 * r, -0.75 * r], C_("#c0303a"), max(1, 0.22 * r))
        apron = [P(sh + rot((-13, 8))), P(sh + rot((13, 8))), P(hip + rot((16, 36))), P(hip + rot((-16, 36)))]
        poly(img, apron, C_("#fff2f6" if job == "candy" else "#fffaf2"))
        line(img, apron[0], apron[1], C_("#c0303a" if job == "soda" else "#a0426a"), max(1, 2 * s))
    else:   # factory: flat caps + leather aprons; clock room: yellow hard hats
        if job == "clock":
            cv2.ellipse(img, _pt(hp + [0, -0.35 * r]), (int(1.05 * r * 16), int(1.0 * r * 16)), 0, 180, 360, C_("#f2c230"), -1, cv2.LINE_AA, shift=4)
            poly(img, [hp + [-1.4 * r, -0.3 * r], hp + [1.4 * r, -0.3 * r], hp + [1.3 * r, -0.48 * r], hp + [-1.3 * r, -0.48 * r]], C_("#d9a520"))
        else:
            poly(img, [hp + [-1.05 * r, -0.4 * r], hp + [1.6 * r, -0.4 * r], hp + [1.0 * r, -1.0 * r], hp + [-0.9 * r, -1.0 * r]], C_("#6a5a48"))
            apron = [P(sh + rot((-12, 10))), P(sh + rot((12, 10))), P(hip + rot((15, 40))), P(hip + rot((-15, 40)))]
            poly(img, apron, C_("#7a5236"))

def draw_puppet(img, cam, slot, t, mode, room_lit=1.0, cold=0.0, out_strings=None):
    """a wooden marionette: world anchor = slot x / floor y. All geometry in world units then projected."""
    s = cam[2]
    if s < 0.08: return
    x0, fy = slot["x"], slot["y"] - 14
    i = slot["i"]; ph = i * 1.37
    bp, bk = beat_phase(t)
    lift = 0.0; sway = 6 * math.sin(t * 1.3 + ph); tilt = 0.0; head_roll = 0.0
    aL = 0.25 + 0.15 * math.sin(t * 2 + ph); aR = -0.25 - 0.15 * math.sin(t * 2.3 + ph)  # arm angles from down
    eL = 0.2; eR = -0.2; legL = 0.05; legR = -0.05; slackk = 0.0
    job = HS.ROOMS[slot["room"]]["name"]
    if mode == "work":
        sw = math.sin((bk + bp) * math.pi + ph)
        if job in ("insure", "count"):          # typing / counting: fast small hands at the desk
            q = math.sin(t * 19 + ph)
            aL = 0.9 + 0.12 * q; aR = -0.9 + 0.12 * q; eL = 1.2; eR = -1.2; lift = 0
        elif job in ("crew", "rail", "factory"):  # hammer / lever: one big overhead swing per beat
            aR = -0.3 - 2.4 * max(0, sw); eR = -0.4 * max(0, sw); aL = 0.3; lift = 3 * abs(sw); tilt = 0.08 * sw
        elif job == "board":                    # chairmen: slow pointing at the floor below
            aR = -1.2 - 0.2 * math.sin(t * 1.1 + ph); eR = 0.0; aL = 0.2; tilt = -0.05
        else:
            aL = 0.6 + 0.7 * max(0, sw); aR = -0.4 - 0.5 * max(0, -sw); eL = 0.9 * max(0, sw); lift = 4 * abs(sw)
        legL = 0.15 * sw; legR = -0.15 * sw
    elif mode == "shiver":
        j = math.sin(t * 47 + ph) * 0.18
        aL = 0.35 + j; aR = -0.35 - j; sway = 7 * math.sin(t * 43 + ph); tilt = 0.12 * math.sin(t * 31 + ph)
        eL = 2.3; eR = -2.3; lift = 3 * abs(math.sin(t * 37 + ph))   # hugging themselves, teeth chattering
    elif mode == "blame":
        side = 1 if (slot["k"] % 2 == 0) else -1          # first in the room points right, next points left
        jab = 0.12 * math.sin(t * 14 + ph)
        aR = -1.62 - jab if side > 0 else -0.3; aL = 1.62 + jab if side < 0 else 0.3; eL = eR = 0.0
        tilt = 0.12 * side; lift = 3
    elif mode == "thrash":   # yanked off their feet on every hit; some strings snap and they drop
        yk = hit(t, 0.22, 0.3)
        aL = 1.2 + 1.5 * math.sin(t * 11 + ph) + 1.2 * yk; aR = -1.2 - 1.5 * math.sin(t * 9 + ph * 1.3) - 1.2 * yk
        eL = 0.8 * math.sin(t * 13); eR = -0.8 * math.sin(t * 12 + 1)
        lift = 30 * abs(math.sin(t * 6 + ph)) + 95 * yk * (0.6 + 0.4 * math.sin(ph * 3)); sway = 26 * math.sin(t * 5 + ph); tilt = 0.4 * math.sin(t * 7 + ph)
        legL = 0.5 * math.sin(t * 9 + ph); legR = -0.5 * math.sin(t * 9 + ph)
    elif mode == "dance":
        sw = math.sin((bk + bp) * math.pi + ph * 0.3)
        sw2 = math.sin((bk + bp) * math.pi * 0.5 + ph)
        aL = 1.3 + 1.4 * sw; aR = -1.3 - 1.4 * sw2; eL = 0.6 * sw2; eR = -0.6 * sw
        lift = 10 + 26 * abs(sw) + 20 * hit(t, 0.15); sway = 18 * sw2; tilt = 0.2 * sw
        legL = 0.7 * sw; legR = -0.7 * sw2
    snapped = mode == "thrash" and i % 3 == 0 and t > L["passed"] + 1.2 + (i % 7) * 0.9
    if snapped: mode = "snapped"
    if mode in ("slack", "hang", "collapse", "rise", "sink", "snapped"):
        k = 1.0
        if mode == "rise": k = 1 - ss(L["sink2"] + 2.6, L["sink2"] + 3.3, t)
        if mode == "hang": k = 0.35 + 0.65 * ss(L["trough"], L["trough"] + 6, t)
        if mode == "collapse": k = ss(L["P"], L["P"] + 0.25, t)
        if mode == "sink": k = 1.0
        if mode == "snapped": k = 1.0
        slackk = k
        aL = lerp(aL, 0.05, k); aR = lerp(aR, -0.05, k); eL = lerp(eL, 0.1, k); eR = lerp(eR, -0.1, k)
        tilt = lerp(tilt, 0.5 * (1 if i % 2 else -1), k * 0.6); head_roll = 0.7 * k * (1 if i % 3 else -1)
        lift = lerp(0, -38, k); sway *= (1 - k)
        legL = lerp(legL, 1.3, k); legR = lerp(legR, 1.1, k)
    # skeleton (world units; y up = negative)
    hip = np.array([x0 + sway, fy - 62 - lift])
    ct, st_ = math.cos(tilt), math.sin(tilt)
    def rot(v): return np.array([v[0] * ct - v[1] * st_, v[0] * st_ + v[1] * ct])
    sh = hip + rot((0, -50)); neck = hip + rot((0, -56))
    head = neck + rot((0, -20)) + np.array([8 * math.sin(head_roll), 0])
    pts = {}
    def limb(base, ang1, ang2, l1, l2):
        a = base + l1 * np.array([math.sin(ang1), math.cos(ang1)])
        b = a + l2 * np.array([math.sin(ang1 + ang2), math.cos(ang1 + ang2)])
        return a, b
    shL = sh + rot((-14, 4)); shR = sh + rot((14, 4))
    elL, haL = limb(shL, -aL - tilt, -eL, 24, 22); elR, haR = limb(shR, -aR - tilt, -eR, 24, 22)
    hL = hip + rot((-8, 0)); hR = hip + rot((8, 0))
    knL, ftL = limb(hL, legL, -legL * 0.8 + (0.6 * slackk), 30, 30); knR, ftR = limb(hR, legR, -legR * 0.8 - (0.5 * slackk), 30, 30)
    # project
    P = lambda q: HS.w2s(cam, [q])[0]
    suit = np.array(rgbf(slot["suit"])); trou = suit * 0.7
    skin = np.array(rgbf("#f3d2b0")); wood = np.array(rgbf("#b98552"))
    lt_ = room_lit
    shade = np.array([0.25 + 0.75 * lt_, 0.25 + 0.75 * lt_, 0.4 + 0.6 * lt_]) * (1 - 0.35 * cold)   # same night-blue as the room
    tint = lambda c: tuple(float(v) for v in (np.array(c) * shade * (1 - 0.3 * cold) + np.array([0.0, 0.05, 0.12]) * cold))
    w_ = lambda u: max(1.0, u * s)
    for a, b, c in ((hL, knL, trou), (knL, ftL, trou), (hR, knR, trou), (knR, ftR, trou)):
        line(img, P(a), P(b), tint(c), w_(11))
    for f_ in (ftL, ftR): circ(img, P(f_ + np.array([3, 2])), 6 * s, tint(np.array(rgbf("#3a2a20"))))
    torso = [sh + rot((-17, 0)), sh + rot((17, 0)), hip + rot((12, 4)), hip + rot((-12, 4))]
    poly(img, [P(q) for q in torso], tint(suit))
    line(img, P(neck), P(sh), tint(skin), w_(6))
    for a, b in ((shL, elL), (elL, haL), (shR, elR), (elR, haR)):
        line(img, P(a), P(b), tint(suit * 0.92), w_(8))
    for q in (haL, haR): circ(img, P(q), 5 * s, tint(skin))
    if mode == "blame":   # the accusing finger
        for e_, h_ in ((elL, haL), (elR, haR)):
            d_ = h_ - e_; n_ = np.linalg.norm(d_)
            if n_ > 1 and abs(d_[0]) > abs(d_[1]): line(img, P(h_), P(h_ + d_ / n_ * 12), tint(skin), w_(3.5))
    for q in (elL, elR, knL, knR): circ(img, P(q), 3.2 * s, tint(wood))
    hp = P(head); r = 17 * s
    circ(img, hp, r, tint(skin))
    fear = puppet_fear(t, mode)
    ink = (0.15, 0.12, 0.1)
    if s > 0.3:
        er = max(1.0, (2.2 + 1.6 * fear) * s)
        dx = 6 * s
        if slackk > 0.6 or mode == "sink":
            for sx_ in (-1, 1): line(img, hp + [sx_ * dx - 2 * s, -2 * s], hp + [sx_ * dx + 2 * s, -2 * s], ink, max(1, s * 1.5))
        else:
            for sx_ in (-1, 1):
                circ(img, hp + [sx_ * dx, -2 * s], max(1.0, (2.2 - 0.8 * fear) * s), ink)
                # brows: level -> slanted up in the middle (worry)
                line(img, hp + [sx_ * (dx + 4 * s), (-8 - 1 * fear) * s], hp + [sx_ * (dx - 4 * s), (-8 - 5 * fear) * s], ink, max(1, 1.4 * s))
        if fear < 0.3:
            circ(img, hp + [-10 * s, 5 * s], 3 * s, tint(np.array(rgbf("#f08a9a"))))
            circ(img, hp + [10 * s, 5 * s], 3 * s, tint(np.array(rgbf("#f08a9a"))))
            cv2.ellipse(img, _pt(hp + [0, 4 * s]), (int(7 * s * 16), int(4 * s * 16)), 0, 15, 165, (0.35, 0.12, 0.12), max(1, int(1.6 * s)), cv2.LINE_AA, shift=4)
        elif fear < 0.65:   # blank, flat mouth
            line(img, hp + [-5 * s, 7 * s], hp + [5 * s, 7 * s], (0.35, 0.12, 0.12), max(1, 1.6 * s))
        else:               # frightened: a downturned frown (painted line, never a gaping mouth)
            cv2.ellipse(img, _pt(hp + [0, 11 * s]), (int(6 * s * 16), int(3.5 * s * 16)), 0, 200, 340, (0.35, 0.12, 0.12), max(1, int(1.6 * s)), cv2.LINE_AA, shift=4)
    costume(img, slot, hp, r, s, tint, sh, hip, rot, P, P(sh), torso)
    # strings (collected, drawn later): head, both hands
    if out_strings is not None:
        for q in (head + np.array([0, -17]), haL, haR):
            out_strings.append((q, -1.0 if snapped else slackk))

def draw_buck(img, cam, p, ang, alpha=1.0, glow=0.0):
    """the BUCK: a greenback -- green bill, cream border, dark-green oval with a big '$'.
    Never smaller than ~34 px on screen so the passing reads in the wides."""
    s = cam[2]
    c = HS.w2s(cam, [p])[0]
    w = max(34 * s, 17.0); h = w * 0.46
    ang = 0.35 * math.sin(ang)          # flutter, never upside-down
    ca, sa = math.cos(ang), math.sin(ang)
    Rm = np.array([[ca, sa], [-sa, ca]])
    def box(kx, ky): return np.array([[-kx, -ky], [kx, -ky], [kx, ky], [-kx, ky]]) @ Rm + c
    if glow > 0.01: soft_disc(img, c, w * 1.6, (1.0, 1.0, 0.7), 0.55 * glow)
    poly(img, box(w + max(1.5, 2 * s), h + max(1.5, 2 * s)), (0.08, 0.22, 0.12))
    poly(img, box(w, h), (0.93, 0.95, 0.80))
    poly(img, box(w * 0.88, h * 0.78), (0.36 * alpha + 0.2, 0.66, 0.40))
    cv2.ellipse(img, _pt(c), (int(w * 0.42 * 16), int(h * 0.66 * 16)), -math.degrees(ang), 0, 360, (0.12, 0.34, 0.18), -1, cv2.LINE_AA, shift=4)
    # the '$': an S of two arcs and a bar through it
    sw_ = max(1.0, h * 0.13); rr = h * 0.24; cream = (0.95, 0.97, 0.82)
    S_ = [np.array([rr * math.cos(a), -rr + rr * math.sin(a)]) for a in np.linspace(-0.25 * math.pi, -1.5 * math.pi, 10)]
    S_ += [np.array([rr * math.cos(a), rr + rr * math.sin(a)]) for a in np.linspace(-0.5 * math.pi, 0.75 * math.pi, 10)]
    pline(img, [Rm.T @ q + c for q in S_], cream, sw_)
    line(img, Rm.T @ np.array([0, -2.35 * rr]) + c, Rm.T @ np.array([0, 2.35 * rr]) + c, cream, max(1.0, sw_ * 0.7))
    for sx in (-1, 1):
        circ(img, c + Rm.T @ np.array([sx * w * 0.72, 0]) * np.array([1, 1]), h * 0.22, (0.93, 0.95, 0.80))

def soft_disc(img, c, r, col, a):
    """additive-ish soft glow disc (gaussian falloff) in a local ROI."""
    x0, y0 = int(max(0, c[0] - r)), int(max(0, c[1] - r)); x1, y1 = int(min(W, c[0] + r)), int(min(H, c[1] + r))
    if x1 <= x0 or y1 <= y0: return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-(((X - c[0]) ** 2 + (Y - c[1]) ** 2) / (0.35 * r * r)))[..., None] * a
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - g) + np.array(col, np.float32) * g

def draw_buck_trail(img, cam, pts):
    """a bright motion trail behind a moving buck (screen-space polyline of its last positions)."""
    if len(pts) < 2: return
    sp = HS.w2s(cam, pts)
    for k in range(len(sp) - 1):
        a = (k + 1) / len(sp)
        line(img, sp[k], sp[k + 1], (0.75 + 0.25 * a, 1.0, 0.6 + 0.3 * a), max(2, 10 * cam[2] * a + 3 * a))

def draw_coin(img, c, r, k=1.0):
    circ(img, c, r, (0.95 * k, 0.75 * k, 0.25 * k)); circ(img, c - [r * 0.3, r * 0.3], r * 0.35, (1.0, 0.95, 0.7))

# ======================================================================== the house frame
def cam_room(room, zoom=1.0, dx=0.0, dy=0.0):
    x, y = HS.room_centre(*room)
    wdt = (HS.RW + 60) / zoom
    return (x + dx, y + dy, wdt)
def cam_screen(room, mag=2.0, dx=0.0, dy=0.0):
    x0, y0, x1, y1 = HS.screen_rect(*room)
    natw = 320.0
    wdt = 1280 * (x1 - x0) / (natw * mag)
    return ((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, wdt)
WIDE = (HS.CX, 1900, 3000 * 16 / 9 * 0.62)
def as_cam(c):
    x, y, wdt = c[:3]; return (x, y, 1280.0 / wdt, 0.0)

def ease_cam(a, b, u):
    u = u * u * (3 - 2 * u)
    # interpolate scale logarithmically
    la, lb = math.log(a[2]), math.log(b[2])
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u), math.exp(lerp(la, lb, u)))

def draw_house(t, cam, sk="day", opts=None):
    """returns float32 HxWx3 0..1. cam=(cx,cy,s,0)."""
    opts = opts or {}
    st, fa = HS.layers()
    sh = shake(t) * opts.get("shake", 1.0)
    if sh:
        cam = (cam[0] + sh * math.sin(t * 53) / cam[2] * 1.0, cam[1] + sh * math.cos(t * 47) / cam[2], cam[2], cam[3])
    if "bg" in opts and opts["bg"] is not None: img = opts["bg"].copy()
    else:
        img = sky(sk).copy()
        if sk == "storm": storm_sky(img, t)
    # oracle shadow on the sky/roof (drawn under the house)
    sl = HS.warp_layer(st, cam)
    img = img * (1 - sl[..., 3:4]) + sl[..., :3]
    s = cam[2]
    # --- screens
    ov = opts.get("tv", None)
    for room in HS.ORDER + [(0, "C")]:
        x0, y0, x1, y1 = HS.screen_rect(*room)
        a = HS.w2s(cam, [(x0, y0), (x1, y1)])
        sx0, sy0 = a[0]; sx1, sy1 = a[1]
        if sx1 < 0 or sy1 < 0 or sx0 > W or sy0 > H or (sx1 - sx0) < 3: continue
        if room == (0, "C"):
            key = (ov or {}).get(room) or ["drainswirl", "outflow", "drainabyss", "penstock", "faucet", "basin"][int(t / 6.5) % 6]
            tint = rgbf("#3f8f9a"); ri = 13
        else:
            key = tv_key(room, t, ov); tint = rgbf(HS.ROOMS[room]["accent"]); ri = HS.ORDER.index(room)
        fr = clip_img(key, t + 3.1 * ri, tint)
        wpx, hpx = int(round(sx1 - sx0)), int(round(sy1 - sy0))
        if wpx < 2 or hpx < 2: continue
        fr = cv2.resize(fr, (wpx, hpx), interpolation=cv2.INTER_AREA if wpx < fr.shape[1] else cv2.INTER_LINEAR)
        if wpx > 1.5 * fr.shape[1] or wpx > 500:   # pushed past 1.5x: scanlines + glass glare
            yy = np.arange(hpx)[:, None, None]
            fr = fr * (0.86 + 0.14 * (np.sin(yy * math.pi / max(2.0, hpx / 180)) ** 2))
        if room[0] and HS.ROOMS[room]["frame"] == "tv":
            g = np.linspace(1.12, 0.9, hpx, dtype=np.float32)[:, None, None]; fr = np.clip(fr * g, 0, 1)
        X0, Y0 = int(round(sx0)), int(round(sy0))
        cx0, cy0 = max(0, X0), max(0, Y0); cx1, cy1 = min(W, X0 + wpx), min(H, Y0 + hpx)
        if cx1 <= cx0 or cy1 <= cy0: continue
        img[cy0:cy1, cx0:cx1] = fr[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0]
        if opts.get("static_tv") and (hash((room, int(t * 12))) % 3 == 0):
            nz = np.random.default_rng(int(t * 24) + ri).random((cy1 - cy0, cx1 - cx0, 1)).astype(np.float32)
            img[cy0:cy1, cx0:cx1] = img[cy0:cy1, cx0:cx1] * 0.3 + nz * 0.7
    dyn = img  # draw dynamic overlays straight on
    # --- thermostat needle (office)
    x0, y0, _, _ = HS.room_rect(6, "L"); c = HS.w2s(cam, [(x0 + 40, y0 + 80)])[0]
    hot = ss(L["metrics"], L["hosp"] + 1, t) * (1 - ss(L["buck"], L["buck"] + 2, t))
    ang = math.radians(-140 + 100 * hot + 3 * math.sin(t * 3))
    line(dyn, c, c + 18 * s * np.array([math.cos(ang), math.sin(ang)]), (0.8, 0.1, 0.15), max(1, 3 * s))
    if hot > 0.05: circ(dyn, c, 30 * s * (1 + 0.1 * math.sin(t * 6)), (1.0, 0.75, 0.3), max(1, 3 * s * hot))
    # --- toy train in the rail room
    x0, y0, x1, y1 = HS.room_rect(4, "L")
    tx = x0 + 290 + (math.sin(t * 0.9) * 0.5 + 0.5) * 140
    for k in range(3):
        a = HS.w2s(cam, [(tx + k * 34, y1 - 52), (tx + k * 34 + 30, y1 - 30)])
        cv2.rectangle(dyn, (int(a[0][0]), int(a[0][1])), (int(a[1][0]), int(a[1][1])), rgbf(["#c0563c", "#3f6f9f", "#e5c15c"][k]), -1, cv2.LINE_AA)
    # --- frog on the basement stove (heats over the film)
    heat = frog_heat(t)
    fc = HS.w2s(cam, [(296 + HS.OX, HS.BY1 - 150)])[0]
    if -100 < fc[0] < W + 100 and -100 < fc[1] < H + 100:
        poly(dyn, HS.w2s(cam, [(250 + HS.OX, HS.BY1 - 160), (342 + HS.OX, HS.BY1 - 160), (336 + HS.OX, HS.BY1 - 118), (256 + HS.OX, HS.BY1 - 118)]), rgbf("#7fb8d8"))
        fcol = np.array(rgbf("#6dab3c")) * (1 - heat) + np.array(rgbf("#e4573a")) * heat
        circ(dyn, fc + [0, -2 * s], 26 * s, tuple(fcol))
        for ex in (-12, 12):
            circ(dyn, fc + [ex * s, -22 * s], 9 * s, (1, 1, 0.92)); circ(dyn, fc + [ex * s, -22 * s], 4 * s * (1 - 0.6 * heat), (0.1, 0.08, 0.06))
        cv2.ellipse(dyn, _pt(fc + [0, 2 * s]), (int(14 * s * 16), int(6 * s * 16)), 0, 10, 170, (0.2, 0.1, 0.1), max(1, int(2 * s)), cv2.LINE_AA, shift=4)
        fl = 8 + 30 * heat
        for k in range(5):
            bx = 260 + HS.OX + k * 18
            poly(dyn, HS.w2s(cam, [(bx, HS.BY1 - 118), (bx + 12, HS.BY1 - 118), (bx + 6, HS.BY1 - 118 + fl * (0.6 + 0.4 * math.sin(t * 17 + k)) * -1 + 0)]), (1.0, 0.6 * (1 - heat) + 0.3, 0.2))
        for k in range(int(heat * 6)):
            sp = fc + [((k * 37) % 60 - 30) * s, (-50 - ((t * 40 + k * 23) % 60)) * s]
            circ(dyn, sp, 6 * s, (1, 1, 1), max(1, 1.5 * s))
    # --- room lights / cold
    for room in HS.ORDER:
        lt = lights(t, room); cd = cold(t, room)
        if lt > 0.98 and cd < 0.02: continue
        x0, y0, x1, y1 = HS.room_rect(*room)
        a = HS.w2s(cam, [(x0, y0), (x1, y1)])
        X0, Y0 = int(max(0, a[0][0])), int(max(0, a[0][1])); X1, Y1 = int(min(W, a[1][0])), int(min(H, a[1][1]))
        if X1 <= X0 or Y1 <= Y0: continue
        reg = dyn[Y0:Y1, X0:X1]
        if lt < 0.98: reg *= np.array([0.25 + 0.75 * lt, 0.25 + 0.75 * lt, 0.4 + 0.6 * lt], np.float32)
        if cd > 0.02:
            g = reg.mean(2, keepdims=True)
            icy = g * np.array([0.75, 0.88, 1.08], np.float32) + np.array([0.05, 0.08, 0.15], np.float32)
            reg[:] = reg * (1 - cd) + icy * cd
    # --- puppets + strings
    mode = opts.get("mode", puppet_mode(t))
    strings = []
    for sl_ in HS.SLOTS:
        x0, y0, x1, y1 = HS.room_rect(*sl_["room"])
        a = HS.w2s(cam, [(x0, y0), (x1, y1)])
        if a[1][0] < -50 or a[0][0] > W + 50 or a[1][1] < -50 or a[0][1] > H + 50: continue
        draw_puppet(dyn, cam, sl_, t, mode, lights(t, sl_["room"]), cold(t, sl_["room"]), strings)
    # --- water (flood)
    wl = water_level(t)
    if wl is not None:
        xs = np.linspace(HS.HX0 + HS.WT, HS.HX1 - HS.WT, 60)
        top = [(x, wl + 6 * math.sin(x / 60 + t * 3) + 3 * math.sin(x / 23 - t * 5)) for x in xs]
        ptsw = HS.w2s(cam, top + [(HS.HX1 - HS.WT, HS.BY1), (HS.HX0 + HS.WT, HS.BY1)])
        layer = dyn.copy(); poly(layer, ptsw, (0.45, 0.82, 0.86))
        wa = opts.get("water_a", 0.24)
        dyn[:] = dyn * (1 - wa) + layer * wa
        pline(dyn, HS.w2s(cam, top), (0.9, 0.98, 1.0), max(1, 3 * s))
    # --- coins up the riser and the cup
    fl = riser_flow(t)
    if fl > 0:
        n = int(10 + 50 * fl)
        path = [((HS.RIS_X0 + HS.RIS_X1) / 2, HS.BY1 - 40), ((HS.RIS_X0 + HS.RIS_X1) / 2, HS.RB - 10), (HS.CX - 30, HS.APEX + 30), (HS.CX, HS.APEX - 60)]
        for k in range(n):
            u = (t * (0.08 + 0.1 * fl) + k / n) % 1.0
            p = _along(path, u)
            c = HS.w2s(cam, [p])[0]
            if -20 < c[0] < W + 20 and -20 < c[1] < H + 20: draw_coin(dyn, c, 9 * s)
        for f in range(1, 7):   # feeders: coins leave every floor toward the riser
            yy = HS.floor_y(f) - 30
            for k in range(3):
                u = (t * 0.5 + k / 3 + f * 0.13) % 1.0
                c = HS.w2s(cam, [(HS.HX0 + HS.WT + 60 - u * 90, yy)])[0]
                if -20 < c[0] < W + 20 and -20 < c[1] < H + 20: draw_coin(dyn, c, 7 * s)
    draw_cup(dyn, cam, t)
    # --- bucks
    for p, ang, al, tr in bucks_at(t, trails=True):
        c = HS.w2s(cam, [p])[0]
        if -60 < c[0] < W + 60 and -60 < c[1] < H + 60:
            if tr: draw_buck_trail(dyn, cam, tr)
            draw_buck(dyn, cam, p, ang, al, glow=1.0 if tr else 0.0)
    # --- facade (hinged on the left edge)
    fo = opts.get("facade", facade_open(t))
    if fo < 0.999:
        draw_facade(dyn, cam, fo, t, opts)
    # --- strings to the rig
    bar = HS.w2s(cam, [HS.BAR])[0]
    bar_off = opts.get("bar", 0.0)
    bar = bar + [0, bar_off * s]
    if opts.get("strings", True):
        lay = np.zeros_like(dyn); cnt = 0
        for q, sk_ in strings:
            a = HS.w2s(cam, [q])[0]
            ex = bar + [(q[0] - HS.CX) * 0.05 * s, 0]
            if sk_ < 0:      # snapped: a dangling end from the bar, a curl on the puppet
                pline(lay, [ex, ex + (a - ex) * 0.35 + [6 * s * math.sin(t * 5 + q[0]), 0]], (1, 1, 1), 1)
                pline(lay, [a, a + [10 * s, -40 * s], a + [22 * s, -30 * s]], (1, 1, 1), 1)
            elif sk_ > 0.05:   # slack: sagging curve
                mid = (a + ex) / 2 + [30 * s * sk_, 260 * s * sk_]
                pts = [(1 - u) ** 2 * a + 2 * (1 - u) * u * mid + u * u * ex for u in np.linspace(0, 1, 24)]
                pline(lay, pts, (1, 1, 1), 1)
            else:
                line(lay, a, ex, (1, 1, 1), 1)
        dyn[:] = dyn * (1 - 0.45 * lay) + lay * 0.45 * np.array([0.98, 0.96, 0.9], np.float32)
    # the control bar itself
    if -200 < bar[1] < H + 200:
        line(dyn, bar - [220 * s, 0], bar + [220 * s, 0], rgbf("#8a5a32"), max(2, 16 * s))
        line(dyn, bar - [0, 120 * s], bar + [0, 120 * s], rgbf("#8a5a32"), max(2, 16 * s))
        hs = opts.get("hand", True)
        if hs: draw_hand_sprite(dyn, bar + [200 * s, 0], s * opts.get("hand_k", 1.0))
    return dyn

def frog_heat(t):
    return float(np.clip(0.1 + 0.25 * ss(20, 82, t) + 0.35 * ss(L["soul"], L["metrics"], t) + 0.2 * ss(L["relax"], L["buck"] + 2, t)
                         + 0.1 * ss(L["P"], L["groove_end"], t), 0, 1))

def draw_cup(img, cam, t):
    s = cam[2]
    base = HS.w2s(cam, [HS.CUP])[0]
    if not (-300 < base[0] < W + 300 and -400 < base[1] < H + 200): return
    gold = (0.93, 0.76, 0.3); dk = (0.7, 0.5, 0.15)
    poly(img, [base + [-60 * s, 0], base + [60 * s, 0], base + [40 * s, -20 * s], base + [-40 * s, -20 * s]], dk)
    line(img, base + [0, -20 * s], base + [0, -60 * s], gold, max(1, 16 * s))
    bowl = [base + [-75 * s, -150 * s], base + [75 * s, -150 * s], base + [55 * s, -80 * s], base + [20 * s, -60 * s], base + [-20 * s, -60 * s], base + [-55 * s, -80 * s]]
    poly(img, bowl, gold)
    for sg in (-1, 1):
        cv2.ellipse(img, _pt(base + [sg * 80 * s, -112 * s]), (int(26 * s * 16), int(30 * s * 16)), 0, 0, 360, dk, max(1, int(7 * s)), cv2.LINE_AA, shift=4)
    fl = cup_fill(t)
    cv2.ellipse(img, _pt(base + [0, -150 * s]), (int(75 * s * 16), int(14 * s * 16)), 0, 0, 360, (1.0, 0.86, 0.45) if fl > 0.5 else dk, -1, cv2.LINE_AA, shift=4)
    if fl > 0.6:
        for k in range(int(fl * 10)):
            draw_coin(img, base + [(-60 + k * 13) * s, (-158 - 8 * math.sin(k * 1.7)) * s], 8 * s)
    if fl > 0.95 and (L["cup"] < t < L["forever"] or L["dest"] < t < L["write"] or L["P"] < t < L["groove_end"]):
        for k in range(10):   # overflow, spilling down the roof
            u = (t * 0.7 + k / 10) % 1
            sd = 1 if k % 2 else -1
            draw_coin(img, base + [sd * (70 + u * 520) * s, (-150 + u * 400 + 200 * u * u) * s], 8 * s)
    g = hit(t, 0.2) if (L["king"] < t < L["rail"] or L["cup"] < t < L["forever"]) else 0
    glint = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(t * 2.5)) + g
    c = base + [-35 * s, -120 * s]
    r = (10 + 30 * glint) * s
    line(img, c - [r, 0], c + [r, 0], (1, 1, 0.95), max(1, 2 * s)); line(img, c - [0, r], c + [0, r], (1, 1, 0.95), max(1, 2 * s))

@functools.lru_cache(None)
def hand_sprite():
    """the Oracle's old hand gripping the rig (cut paper), RGBA float."""
    Wd, Hd = 600, 236
    cv = C.Canvas(Wd, Hd, bg=np.zeros((Hd, Wd, 3), np.float32))
    parts = C.oracle_hand("pinch", 0.0, name="rig")
    C.render(cv, parts, "cutout", (Wd / 1020.0, 460 * Wd / 1020.0, 200 * Wd / 1020.0), t=0.0)
    rgba = np.dstack([cv.rgb, cv.alpha])
    return np.clip(rgba, 0, 1).astype(np.float32)

def draw_hand_sprite(img, c, s):
    sp = hand_sprite()
    k = s * 1.3
    if k < 0.05: return
    sp2 = cv2.resize(sp, (max(2, int(sp.shape[1] * k)), max(2, int(sp.shape[0] * k))), interpolation=cv2.INTER_AREA)
    paste_rgba(img, sp2, int(c[0] - 0.03 * sp2.shape[1]), int(c[1] - 0.35 * sp2.shape[0]))

def paste_rgba(img, sp, x, y, a=1.0):
    h, w = sp.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    s = sp[y0 - y:y1 - y, x0 - x:x1 - x]
    al = s[..., 3:4] * a
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al

def draw_facade(img, cam, fo, t, opts):
    st, fa = HS.layers()
    lay = HS.warp_layer(fa, cam)
    if fo > 0.001:
        # hinge at the house's left edge: squeeze horizontally with perspective (far edge shrinks)
        hx = HS.w2s(cam, [(HS.HX0 - 50, 0)])[0][0]
        ang = fo * math.radians(100)
        cs = math.cos(ang)
        src = np.float32([[hx, 0], [W * 3, 0], [W * 3, H], [hx, H]])
        far = hx + (W * 3 - hx) * cs
        lift = 0.18 * math.sin(ang) * H
        dst = np.float32([[hx, 0], [far, -lift], [far, H + lift], [hx, H]])
        if fo > 0.97: return
        M = cv2.getPerspectiveTransform(src, dst)
        lay = cv2.warpPerspective(lay, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        if ang > math.pi / 2:   # we now see its inner face: darken
            lay[..., :3] *= 0.6
    # windows in the closed facade show the room light (their alpha is 0, so the interior shows through)
    al = lay[..., 3:4]
    txt = opts.get("plaque")
    img[:] = img * (1 - al) + lay[..., :3]
    if txt and fo < 0.05:
        draw_plaque(img, cam, t, txt)

# ======================================================================== text of record (gilt / carved on the plaque)
@functools.lru_cache(None)
def text_mask(txt, size, w, h):
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size)
    lines = txt.split("\n")
    tot = sum(f.getbbox(l)[3] - f.getbbox(l)[1] + size * 0.25 for l in lines)
    y = (h - tot) / 2
    for l in lines:
        bb = f.getbbox(l); lw = bb[2] - bb[0]
        d.text(((w - lw) / 2 - bb[0], y - bb[1]), l, font=f, fill=255)
        y += bb[3] - bb[1] + size * 0.25
    return np.asarray(im, np.float32) / 255

def draw_plaque(img, cam, t, spec):
    """spec: dict(text, style 'gilt'|'carve'|'scrape', k 0..1 reveal, name_line)."""
    x0, y0, x1, y1 = HS.CX - 220, HS.RB - 180, HS.CX + 220, HS.RB - 50
    a = HS.w2s(cam, [(x0, y0), (x1, y1)])
    X0, Y0 = int(a[0][0]), int(a[0][1]); X1, Y1 = int(a[1][0]), int(a[1][1])
    w, h = X1 - X0, Y1 - Y0
    if w < 20: return
    size = max(8, int(h * spec.get("size", 0.26)))
    m = text_mask(spec["text"], size, w, h)
    k = spec.get("k", 1.0)
    if k < 1:   # wipe in left->right
        xs = np.linspace(0, 1, w)[None, :]
        m = m * np.clip((k * 1.3 - xs) / 0.3, 0, 1)
    region = np.zeros((h, w, 3), np.float32)
    cx0, cy0, cx1, cy1 = max(0, X0), max(0, Y0), min(W, X1), min(H, Y1)
    if cx1 <= cx0 or cy1 <= cy0: return
    sub = img[cy0:cy1, cx0:cx1]; mm = m[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0][..., None]
    if spec["style"] == "gilt":
        gl = 0.5 + 0.5 * np.sin((np.arange(cx1 - cx0)[None, :] / max(1, w) * 6 - t * 3))[..., None]
        col = np.array([0.85, 0.65, 0.22], np.float32) + 0.3 * gl * np.array([1, 0.9, 0.6], np.float32)
        sh = np.roll(mm, (2, 2), (0, 1))
        sub[:] = sub * (1 - 0.5 * sh) ; sub[:] = sub * (1 - mm) + col * mm
    elif spec["style"] == "scrape":
        sub[:] = sub * (1 - 0.35 * mm) + np.array([0.75, 0.62, 0.4], np.float32) * 0.25 * mm
    else:  # carve: V-cut: dark core + light lower edge
        dn = np.roll(mm, (-2, -1), (0, 1)); up = np.roll(mm, (2, 1), (0, 1))
        sub[:] = sub * (1 - 0.75 * mm) + np.array([0.25, 0.15, 0.2], np.float32) * 0.0
        sub[:] = sub + 0.35 * np.clip(mm - dn, 0, 1) - 0.0 * up
    if spec.get("name_line"):
        yy = int(Y0 + h * 0.82)
        if cy0 <= yy < cy1:
            img[yy:yy + max(1, h // 60), max(0, X0 + w // 5):min(W, X1 - w // 5)] *= 0.35

# ======================================================================== cast scenes (sinister staging)
PASTEL = {"paper": "#f4dbe6", "pot": "#7fb8d8", "pot_shade": "#5f98b8", "pot_in": "#3f7898", "suit": "#2f2a4a",
          "suit_shade": "#211d36", "burner": "#3a3346", "counter": "#e9d6e6", "counter_dark": "#c9b0c6"}

def underlight(img, k=1.0, col=(0.55, 0.95, 0.75), top=0.25, lamp=None):
    """hard light from below: darken the top, a cold-green/violet lift from the bottom."""
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    mul = top + (1 - top) * g ** 0.8
    out = img * (1 - k + k * mul)
    out = out + k * 0.12 * g ** 3 * np.array(col, np.float32)
    if lamp is not None:
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt((X - lamp[0]) ** 2 + (Y - lamp[1]) ** 2) / lamp[2]
        out = out * (0.35 + 0.65 * np.exp(-d * d))[..., None]
    return out

def cast_frame(kind, t, lt, p):
    """lt = local time in shot, p = params."""
    bg = p.get("bg")
    if bg is None and kind in ("chair",): bg = C.bg_glow(W, H, inner="#f7c3d3", outer="#3a2a5a", cy=0.55)
    if bg is None: bg = C.bg_paper(W, H, "cutout", color=p.get("paper", "#f4dbe6"))
    cv = C.Canvas(W, H, bg=bg)
    pal = dict(PASTEL, **p.get("pal", {}))
    view = None
    def push(box, k0, k1):
        b0 = C.fit(box, W, H, p.get("margin", 0.04))
        z = lerp(k0, k1, min(1, lt / max(0.1, p.get("dur", 2.0))))
        s, tx, ty = b0
        return (s * z, tx * z + W / 2 * (1 - z), ty * z + H / 2 * (1 - z))
    zk = p.get("zoom", (1.0, 1.12))
    if kind == "burner":
        turn = p.get("turn", 0.5)
        if callable(turn): turn = turn(t)
        view = push(p.get("box", C.BURNER_BOX), *zk)
        C.render(cv, C.oracle_burner(t, turn=turn, heat=frog_heat(t)), "cutout", view, t=t, pal=pal)
    elif kind == "frog":
        view = push(p.get("box", C.FROG_BOX), *zk)
        C.render(cv, C.frog(t, heat=p.get("heat", frog_heat(t))), "cutout", view, t=t, pal=pal)
    elif kind == "stroke":
        view = push(C.STROKE_BOX, *zk)
        C.render(cv, C.oracle_stroke_lid(t, heat=frog_heat(t)), "cutout", view, t=t, pal=pal)
    elif kind == "palm":
        view = push(C.PALM_BOX, *zk)
        C.render(cv, C.coins_to_palm(t, k=min(1, lt / p.get("dur", 3) * 1.2), n=7, close=ss(0.75, 1.0, lt / p.get("dur", 3))), "cutout", view, t=t, pal=pal)
    elif kind == "handcan":
        view = push(C.HAND_BOX, *zk)
        C.render(cv, C.oracle_hand_can(t, lift=0.5 - 0.5 * math.cos(lt * 1.6), squeeze=0.3), "cutout", view, t=t, pal=pal)
    elif kind == "oracle":
        o = dict(p.get("o", {}))
        if callable(o.get("flare")): o["flare"] = o["flare"](t)
        expr = p.get("expr", "watch")
        view = push(p.get("box", (200, 250, 800, 1150)), *zk)
        C.render(cv, C.oracle(t, expr, **o), "cutout", view, t=t, pal=pal)
    elif kind == "desk":
        view = push(C.DESK_BOX, *zk)
        C.render(cv, C.oracle_desk(t, pose=p.get("pose", "coke"), turn=p.get("turn", 0.0)), "silhouette", view, t=t,
                 pal=dict(pal, **{"sil_bg": "#f7b7c9", "sil_bg2": "#6a3f7a", "window_sky": "#fbd3df", "rim": "#ffe0ea"}))
    elif kind == "sink":
        view = push(C.SINK_BOX, *zk)
        C.render(cv, C.sink(t, swirl=1.0, level=p.get("level", 0.8), things=("coin", "frog", "house", "coin")), "cutout", view, t=t, pal=pal)
    elif kind == "chair":
        view = push(C.CHAIR_BOX, *zk)
        C.render(cv, C.empty_chair(t, rock=1.0, decay=0.0), "silhouette", view, t=t,
                 pal=dict(pal, **{"sil_bg": "#f7b7c9", "sil_bg2": "#3a2a5a"}))
    elif kind == "shadow":
        C.render_shadow_wall(cv, t, grow=p.get("grow", lambda x: 0.5)(lt) if callable(p.get("grow")) else p.get("grow", 0.4),
                             glint=hit(t, 0.2), pal=dict(pal, wall_side="#f3c3cf", step="#d9a9b9", wall_dark="#8a5a6a"))
    C.finish(cv, "cutout")
    img = np.clip(cv.rgb, 0, 1)
    if p.get("under"): img = underlight(img, p["under"], lamp=p.get("lamp"))
    return img, cv.alpha

def giant_oracle(t, lt, p, house_cam, sk="night"):
    """the scale reveal: the Oracle huge behind the dollhouse, holding its rig."""
    bg = sky(sk).copy()
    o = dict(p.get("o", {}))
    if callable(o.get("flare")): o["flare"] = o["flare"](t)
    cv = C.Canvas(W, H, bg=bg)
    z = lerp(*p.get("zoom", (1.0, 1.0)), min(1, lt / max(0.1, p.get("dur", 2))))
    s = p.get("s", 1.15) * z
    tx = 640 + p.get("dx", 0) - 500 * s; ty = 250 + p.get("dy", 0) - 480 * s
    C.render(cv, C.oracle(t, p.get("expr", "watch"), **o), "cutout", (s, tx, ty), t=t, pal=PASTEL)
    img = np.clip(cv.rgb, 0, 1)
    # underlight only on him
    img = img * (1 - cv.alpha[..., None]) + underlight(img, 0.9)[...] * cv.alpha[..., None]
    return draw_house(t, house_cam, opts=dict(p.get("house", {}), bg=img, hand_k=5.0))

# ======================================================================== the shot list
SHOTS = []
def shot(t0, t1, kind, **p): SHOTS.append(dict(t0=t0, t1=t1, kind=kind, **p))

def H_(t0, t1, a, b=None, **p):
    shot(t0, t1, "house", a=a, b=b or a, **p)

def build_shots():
    R = lambda f, s: (f, s)
    # ---------------------------------------------------------------- I. LIGHTS IN THE DOLLHOUSE (0 - 14.7)
    night = dict(sky="night")
    H_(0.0, L["sink1"], (HS.CX, 1500, 4200), (HS.CX, 1600, 3300), sky="night", shadow=True)
    H_(L["sink1"], L["ink"], (HS.HX0 + 150, 1300, 1500), (HS.HX0 + 250, 1500, 1350), sky="night", shadow=True)
    H_(L["ink"], L["sink2"], (HS.CX + 500, 1900, 2100), (HS.CX + 300, 1800, 1800), sky="night", shadow=True)
    H_(L["sink2"], 12.2, (HS.CX, 1650, 3500), (HS.CX, 1700, 3150), sky="night")
    H_(12.2, L["parts"], (HS.CX, 160, 1000), (HS.CX, 560, 1700), sky="night", bar=lambda t: -80 * ss(12.3, 13.6, t))
    # ---------------------------------------------------------------- II. THREE HUNDRED THOUSAND MOVING PARTS (14.7 - 38.3)
    H_(L["parts"], L["sinkA"], (HS.CX, 1750, 3300), (HS.CX, 1780, 2900))
    H_(L["sinkA"], L["brother"], cam_room(R(1, "L"), 1.0, 0, 0), cam_room(R(1, "L"), 1.15, 40, 10))
    H_(L["brother"], 22.0, cam_room(R(6, "L"), 1.0, 0, 0), cam_room(R(6, "L"), 1.35, -80, 20))   # empty office
    tour = [R(5, "L"), R(4, "R"), R(3, "L"), R(2, "R"), R(5, "R")]
    cuts = [22.0] + [snap(x) for x in (23.6, 25.0)] + [L["septic"]]
    for i, (a, b) in enumerate(zip(cuts[:-1], cuts[1:])):
        rm = tour[i]
        if i % 2: H_(a, b, cam_screen(rm, 2.0), cam_screen(rm, 1.7, 30))
        else: H_(a, b, cam_room(rm, 1.0, -60), cam_room(rm, 1.0, 60))
    H_(L["septic"], snap(27.6), (HS.CX + 200, HS.BY0 + 170, 1500), (HS.CX + 400, HS.BY0 + 170, 1150))   # basement, septic tank
    H_(snap(27.6), L["professor"], cam_screen((0, "C"), 2.0), cam_screen((0, "C"), 1.6), tv={(0, "C"): "outflow"})
    H_(L["professor"], L["flushed"] - 0.2, cam_screen(R(6, "R"), 1.9), cam_screen(R(6, "R"), 1.5, -40))
    # first flush: follow the buck down the stack
    shot(L["flushed"] - 0.2, 35.4, "follow", w0=900, w1=1300, sky="day")
    H_(35.4, snap(36.9), (HS.CX + 40, HS.BY1 - 120, 700), (HS.CX, HS.BY1 - 120, 420))
    H_(snap(36.9), L["deleg"], cam_screen((0, "C"), 2.0), cam_screen((0, "C"), 1.7), tv={(0, "C"): "drainswirl"})
    # ---------------------------------------------------------------- III. DELEGATION (38.3 - 62.8): his presence
    shot(L["deleg"], L["abdic"], "cast", c="desk", p=dict(pose="coke", zoom=(1.0, 1.08), dur=2.1))
    H_(L["abdic"], L["termin"], (HS.CX, 700, 2100), (HS.CX, 900, 2600), bar=lambda t: -120 * ss(L["abdic"], L["abdic"] + 0.3, t) + 120 * ss(L["abdic"] + 0.5, L["termin"], t),
       mode="yank")
    shot(L["termin"], 44.0, "cast", c="palm", p=dict(zoom=(1.0, 1.1), dur=2.2, under=0.5))
    H_(44.0, snap(45.6), cam_screen(R(5, "L"), 2.0), cam_screen(R(5, "L"), 1.6))
    H_(snap(45.6), L["comp"] + 3.4, (HS.RIS_X1 + 200, 1500, 1500), (HS.RIS_X1 + 400, 700, 1500))   # coins ride the riser up
    H_(L["comp"] + 3.4, snap(49.2), (HS.CX, HS.APEX - 60, 700), (HS.CX, HS.APEX - 80, 520), sky="dusk")
    shot(snap(49.2), L["king"], "cast", c="shadow", p=dict(grow=lambda x: 0.2 + 0.4 * x))
    shot(L["king"], L["throne"], "cast", c="oracle", p=dict(expr="watch", o=dict(low=1.0, menace=1.0, lens="gold", brow_up=30), box=(200, 250, 800, 1150), zoom=(1.0, 1.15), dur=2.6, under=0.9, paper="#a0788f"))
    H_(L["throne"], snap(55.0), cam_room(R(6, "L"), 1.6, -90, 30), cam_room(R(6, "L"), 2.2, -90, 30))
    H_(snap(55.0), L["crown"], cam_screen(R(6, "L"), 2.0), cam_screen(R(6, "L"), 1.6), tv={R(6, "L"): "emptychair"})
    H_(L["crown"], L["crown"] + 1.6, (HS.CX, HS.APEX - 80, 650), (HS.CX, HS.APEX - 80, 420), sky="dusk")
    shot(L["crown"] + 1.6, L["crown"] + 3.0, "cast", c="oracle", p=dict(expr="flare", box=(230, 250, 770, 560), zoom=(1.0, 1.1), dur=1.4, under=0.8, paper="#a0788f"))
    shot(L["crown"] + 3.0, L["rail"], "follow", w0=1100, w1=1100, sky="day")
    # ---------------------------------------------------------------- IV. RAILROAD / GRIEVANCE / REPUTATION (62.8 - 82.8)
    H_(L["rail"], snap(64.8), cam_room(R(4, "L"), 1.0, 0, 0), cam_room(R(4, "L"), 1.3, -120, 20))
    H_(snap(64.8), L["griev"], cam_screen(R(4, "L"), 2.0), cam_screen(R(4, "L"), 1.7, 20), tv={R(4, "L"): "streamliner"})
    shot(L["griev"], L["griev"] + 4.4, "follow", w0=1000, w1=1200, sky="day")
    H_(L["griev"] + 4.4, snap(73.6), cam_screen(R(1, "R"), 2.0), cam_screen(R(1, "R"), 1.6), tv={R(1, "R"): "gate"})
    H_(snap(73.6), L["stock"], cam_room(R(1, "L"), 1.0, 0), cam_room(R(1, "L"), 1.2, 50))
    H_(L["stock"], snap(77.0), cam_screen(R(6, "R"), 2.0), cam_screen(R(6, "R"), 1.6), tv={R(6, "R"): "digits"})
    shot(snap(77.0), L["broke"], "cast", c="oracle", p=dict(expr="smile", zoom=(1.0, 1.25), dur=2.2, box=(150, 120, 850, 1050), paper="#fbe3ec"))  # the MASK (reputation)
    shot(L["broke"], snap(80.8), "cast", c="oracle", p=dict(expr="oracle", o=dict(lens="ticker"), zoom=(1.2, 1.4), dur=1.6, under=0.9, paper="#8f6a80"))
    shot(snap(80.8), L["quiet"], "follow", w0=1300, w1=1500, sky="day", start=L["broke"] + 0.2)
    # ---------------------------------------------------------------- V. THE HEATING POT (82.8 - 113.2)
    H_(L["quiet"], 85.0, (296 + HS.OX, HS.BY1 - 150, 900), (296 + HS.OX, HS.BY1 - 150, 560))
    shot(85.0, 87.3, "cast", c="frog", p=dict(zoom=(1.0, 1.15), dur=2.3, under=0.35))
    shot(87.3, L["soul"], "cast", c="stroke", p=dict(zoom=(1.0, 1.1), dur=2.1, under=0.6, lamp=(640, 300, 700)))
    # soul sample: money montage against the burner / frog / workers, every 4 beats -> 2 beats at the end
    cuts = [L["soul"]]
    t = L["soul"]
    while t < L["metrics"] - 0.5:
        step = 1.556 if t < 104 else 0.778
        t = snap(t + step, 0.15)
        cuts.append(t)
    cuts[-1] = L["metrics"]
    money_rooms = [R(5, "R"), R(5, "L"), R(6, "R"), R(3, "R"), R(2, "L"), R(4, "L"), R(1, "R"), R(2, "R"), R(6, "L")]
    mi = 0; notch = 0
    for j, (a, b) in enumerate(zip(cuts[:-1], cuts[1:])):
        kind = j % 4
        if kind == 1:
            notch += 1
            shot(a, b, "cast", c="burner", p=dict(turn=0.15 + 0.08 * notch, zoom=(1.0, 1.06), dur=b - a, under=0.7, lamp=(700, 600, 650)))
        elif kind == 3 and j % 8 == 3:
            shot(a, b, "cast", c="frog", p=dict(zoom=(1.05, 1.2), dur=b - a, under=0.3))
        else:
            rm = money_rooms[mi % len(money_rooms)]
            key = MONEY[(mi * 7) % len(MONEY)]
            mag = 2.0 if (mi % 3) else 1.3
            H_(a, b, cam_screen(rm, mag, -20), cam_screen(rm, mag * 0.86, 20), tv={rm: key})
            mi += 1
    # ---------------------------------------------------------------- VI. THERMOSTAT -> THE SCALE REVEAL (113.2 - 137.7)
    H_(L["metrics"], snap(115.0), (HS.CX, 1750, 3000), (HS.CX, 1700, 2700), sky="cold")
    H_(snap(115.0), L["hosp"], cam_room((3, "R"), 1.1, -30), cam_room((3, "R"), 1.3, 30), sky="cold")
    H_(L["hosp"], snap(119.0), cam_room(R(6, "L"), 3.2, -230, -70), cam_room(R(6, "L"), 4.0, -230, -70), sky="cold")
    H_(snap(119.0), L["colder"], cam_room(R(3, "L"), 1.0), cam_room(R(3, "L"), 1.2, 40), sky="cold")
    cc = [L["colder"], snap(123.6), snap(125.4), L["congrats"]]
    for i, (a, b) in enumerate(zip(cc[:-1], cc[1:])):
        rm = [R(1, "L"), R(4, "R"), R(2, "R")][i]
        H_(a, b, cam_room(rm, 1.05, -30), cam_room(rm, 1.15, 30), sky="cold")
    shot(L["congrats"], L["maths"], "giant", p=dict(o=dict(low=1.0, menace=1.0, lens="ticker"), zoom=(0.9, 1.05), dur=2.6),
         a=(HS.CX, 300, 6000), b=(HS.CX, 150, 7000), sky="night")
    shot(L["maths"], snap(131.4), "giant", p=dict(o=dict(low=1.0, menace=1.0, lens="white", flare=lambda t: hit(t, 0.3) + 0.3), zoom=(1.05, 1.12), dur=1.9),
         a=(HS.CX, 150, 7000), b=(HS.CX, 150, 7000), sky="night")
    shot(snap(131.4), L["relax"], "cast", c="oracle", p=dict(expr="oracle", o=dict(lens="ticker", flare=lambda t: 0.6 * hit(t, 0.2)), box=(230, 250, 770, 560), zoom=(1.0, 1.25), dur=2.2, under=0.9, paper="#8f6a80"))
    shot(L["relax"], snap(135.6), "cast", c="burner", p=dict(box=(280, 860, 1120, 1260), turn=lambda t: 0.55 + 0.12 * ss(L["relax"] + 0.3, L["relax"] + 0.6, t) + 0.12 * ss(134.9, 135.2, t), zoom=(1.0, 1.05), dur=2.0, under=0.8, lamp=(640, 420, 600)))
    shot(snap(135.6), L["buck"], "cast", c="frog", p=dict(zoom=(1.2, 1.45), dur=2.1, under=0.4))
    # ---------------------------------------------------------------- VII. BUCK DOWN, BUCKS UP (137.7 - 150.7)  midpoint peak
    H_(L["buck"], snap(140.2), (HS.CX, 1750, 3100), (HS.CX, 1900, 2800))
    H_(snap(140.2), L["down"], (HS.CX, 2500, 1600), (HS.CX, 2900, 1500))
    H_(L["down"], snap(143.6), (HS.CX, 2900, 1500), (HS.CX, 2300, 1500))     # whip down with the bucks
    H_(snap(143.6), L["cup"], (HS.RIS_X1 + 300, 1900, 1400), (HS.RIS_X1 + 400, 700, 1400))  # up with the coins
    H_(L["cup"], snap(147.0), (HS.CX, HS.APEX - 80, 900), (HS.CX, HS.APEX - 80, 620), sky="dusk")
    shot(snap(147.0), L["cup"] + 3.5, "giant", p=dict(expr="gold", o=dict(low=1.0, menace=1.0, flare=lambda t: hit(t, 0.25)), zoom=(1.0, 1.08), dur=1.9),
         a=(HS.CX, 200, 6400), b=(HS.CX, 150, 6600), sky="night")
    shot(L["cup"] + 3.5, L["forever"], "cast", c="burner", p=dict(turn=0.8, zoom=(1.0, 1.08), dur=1.9, under=0.8, lamp=(700, 600, 650)))
    # ---------------------------------------------------------------- VIII. FOREVER (150.7 - 177.8)
    H_(L["forever"], L["undertaker"], (HS.CX, 700, 1800), (HS.CX, 1200, 1800), sky="dusk")
    H_(L["undertaker"], snap(155.0), cam_room(R(6, "L"), 2.4, -100, 40), cam_room(R(6, "L"), 3.0, -100, 50), sky="dusk")
    shot(snap(155.0), L["volat"], "cast", c="desk", p=dict(pose="paper", zoom=(1.0, 1.08), dur=2.0))
    H_(L["volat"], snap(158.6), cam_screen(R(3, "R"), 2.0), cam_screen(R(3, "R"), 1.7), tv={R(3, "R"): "stopclock"}, sky="dusk")
    H_(snap(158.6), L["six"], cam_screen(R(6, "R"), 2.0), cam_screen(R(6, "R"), 1.6), tv={R(6, "R"): "tape"}, sky="dusk")
    H_(L["six"], snap(163.0), (HS.CX, HS.BY1, 1600), (HS.CX, HS.BY1 + 260, 1400), sky="dusk", grave=True)
    H_(snap(163.0), L["passed"], cam_screen(R(1, "L"), 2.0), cam_screen(R(1, "L"), 1.7), tv={R(1, "L"): "littlehouse"}, sky="dusk", grave=True)
    # chaos: managers passed the blame ... the machine remained the same
    cc = [L["passed"]] + onsets_between(L["passed"] + 0.8, L["dest"] - 0.6, 0.45, 1.05) + [L["dest"]]
    rooms_cycle = [R(5, "L"), R(4, "R"), R(3, "L"), R(2, "R"), R(1, "L"), R(6, "R"), R(3, "R"), R(2, "L")]
    for i, (a, b) in enumerate(zip(cc[:-1], cc[1:])):
        m = i % 5
        if m == 0: H_(a, b, (HS.CX, 1800, 3100), (HS.CX, 1850, 2900), sky="storm")
        elif m == 1: H_(a, b, cam_room(rooms_cycle[i % 8], 1.0, -50), cam_room(rooms_cycle[i % 8], 1.15, 50), sky="storm")
        elif m == 2: H_(a, b, cam_screen(rooms_cycle[(i + 3) % 8], 2.0), cam_screen(rooms_cycle[(i + 3) % 8], 1.6), sky="storm",
                        tv={rooms_cycle[(i + 3) % 8]: ["clerks", "rows", "gate", "tvline", "typing", "boardmeet", "rotary"][i % 7]})
        elif m == 3: shot(a, b, "follow", w0=1100, w1=1300, sky="storm")
        else: H_(a, b, (HS.CX, HS.BY1 - 200, 1500), (HS.CX, HS.BY1 - 260, 1250), sky="storm")
    # ---------------------------------------------------------------- IX. DESTINATION (177.8 - 190.9)
    cc = [L["dest"]] + onsets_between(L["dest"] + 0.8, L["write"] - 0.5, 0.45, 1.2) + [L["write"]]
    for i, (a, b) in enumerate(zip(cc[:-1], cc[1:])):
        m = i % 4
        if m == 0: H_(a, b, (HS.RIS_X1 + 300, 1900, 1300), (HS.RIS_X1 + 350, 900, 1300), sky="storm", static_tv=True)
        elif m == 1: H_(a, b, cam_screen(money_rooms[i % 9], 2.0), cam_screen(money_rooms[i % 9], 1.6), sky="storm", tv={money_rooms[i % 9]: MONEY[(i * 5 + 3) % len(MONEY)]})
        elif m == 2: H_(a, b, (HS.CX, 1900, 2900), (HS.CX, 1850, 2600), sky="storm", static_tv=True)
        else: H_(a, b, (HS.CX, HS.APEX - 80, 800), (HS.CX, HS.APEX - 60, 600), sky="storm")
    # ---------------------------------------------------------------- X. THE INSCRIPTION (190.9 - 215.8)
    pl = (HS.CX, HS.RB - 115, 760)
    H_(L["write"], L["great"], (HS.CX, 1200, 2600), (HS.CX, HS.RB - 100, 1100), sky="storm", facade=lambda t: 1 - ss(L["write"], L["write"] + 0.9, t))
    H_(L["great"], L["finan"], pl, (HS.CX, HS.RB - 115, 680), sky="storm", plaque=lambda t: dict(text="GREAT\nINVESTOR", style="gilt", k=ss(L["great"], L["great"] + 0.5, t)))
    H_(L["finan"], L["legend"], (HS.CX - 60, HS.RB - 115, 640), (HS.CX + 40, HS.RB - 115, 600), sky="storm", plaque=lambda t: dict(text="FINANCIAL\nINNOVATOR", style="gilt", k=ss(L["finan"], L["finan"] + 0.5, t)))
    H_(L["legend"], L["no"], (HS.CX, HS.RB - 300, 1500), (HS.CX, HS.RB - 200, 1250), sky="storm", plaque=lambda t: dict(text="LEGENDARY\nCAPITAL\nALLOCATOR", size=0.2, style="gilt", k=ss(L["legend"], L["legend"] + 0.6, t)))
    H_(L["no"], L["trough"] + 0.6, pl, (HS.CX, HS.RB - 115, 820), sky="storm", plaque=lambda t: dict(text="LEGENDARY\nCAPITAL\nALLOCATOR", size=0.2, style="gilt" if t < L["no"] + 0.05 else "scrape", k=1.0), scrape=True)
    # the quiet: lights go out, top to bottom; his back at the window; the chair; the frog
    q = L["trough"] + 0.6
    H_(q, q + 2.6, (HS.CX, 1900, 3000), (HS.CX, 1950, 2850), sky="night", facade=1.0)
    shot(q + 2.6, q + 5.0, "cast", c="desk", p=dict(pose="coke", zoom=(1.0, 1.06), dur=2.4))
    H_(q + 5.0, L["inscr"] - 0.2, (HS.CX, 1400, 1500), (HS.CX, 2300, 1500), sky="night", facade=1.0)   # descend the dark stairwell
    shot(L["inscr"] - 0.2, L["inscr"] + 2.4, "cast", c="chair", p=dict(zoom=(1.0, 1.08), dur=2.6))
    shot(L["inscr"] + 2.4, L["inscr"] + 4.8, "cast", c="stroke", p=dict(zoom=(1.0, 1.08), under=0.8, lamp=(640, 300, 600)))
    shot(L["inscr"] + 4.8, L["H1"], "cast", c="frog", p=dict(zoom=(1.3, 1.5), dur=3.2, under=0.5, heat=0.85))
    # ---------------------------------------------------------------- XI. HERE LIES / THE PUPPET SHOW (215.8 - 254.2)
    H_(L["H1"], L["H2"], (HS.CX, HS.RB - 115, 700), (HS.CX, HS.RB - 115, 660), sky="storm", facade=0.0, flash=L["H1"],
       plaque=lambda t: dict(text="HERE LIES", style="carve", size=0.32, name_line=True))
    H_(L["H2"], L["H3"], (HS.CX, 1500, 3300), (HS.CX, 1500, 3200), sky="storm", facade=0.0, flash=L["H2"], big_here=True)
    H_(L["H3"], L["ev"], (HS.CX, 2100, 4600), (HS.CX, 2200, 5200), sky="storm", facade=0.0, flash=L["H3"], big_here=True, grave=True)
    H_(L["ev"], L["P"], (HS.CX, 1750, 3300), (HS.CX, 1750, 3000), sky="storm")
    H_(L["P"], L["P"] + 0.9, (HS.CX, 1750, 3000), (HS.CX, 1750, 2900), sky="storm")   # strings go slack
    # the show: 4 movements, each ~7.5 s, cut on onsets
    g0 = L["P"] + 0.9
    cc = [g0] + onsets_between(g0 + 0.5, L["groove_end"] - 0.3, 0.4, 0.62) + [L["groove_end"]]
    show_rooms = HS.ORDER[1:]
    for i, (a, b) in enumerate(zip(cc[:-1], cc[1:])):
        mv = int((a - g0) / 7.6)   # movement
        if mv == 0:
            if i % 2 == 0: H_(a, b, (HS.CX, 1750, 3000 - 300 * (i % 3)), (HS.CX, 1780, 2700), sky="storm")
            else: H_(a, b, cam_room(show_rooms[i % 11], 1.0, -40), cam_room(show_rooms[i % 11], 1.2, 40), sky="storm")
        elif mv == 1:
            rm = show_rooms[(i * 4) % 11]
            H_(a, b, cam_screen(rm, 2.0), cam_screen(rm, 1.6), sky="storm", tv={rm: (SHOW + MONEY)[(i * 3) % 14]})
            if i % 4 == 3: SHOTS[-1].update(kind="cast", c="frog", p=dict(zoom=(1.2, 1.4), dur=b - a, under=0.4, heat=1.0))
        elif mv == 2:
            if i % 3 == 0:
                shot(a, b, "giant", p=dict(expr=["oracle", "gold", "flare"][i % 3], o=dict(low=1.0, menace=1.0, flare=lambda t: hit(t, 0.2)), zoom=(1.0, 1.1), dur=b - a),
                     a=(HS.CX, 150, 7000), b=(HS.CX, 250, 6200), sky="storm")
            elif i % 3 == 1: shot(a, b, "cast", c="shadow", p=dict(grow=0.8))
            else: H_(a, b, (HS.CX, 2000, 2000), (HS.CX, 1600, 2000), sky="storm")
        else:
            m = i % 4
            if m == 0: H_(a, b, (HS.CX, 1700, 3400), (HS.CX, 1750, 3000), sky="storm")
            elif m == 1: shot(a, b, "follow", w0=900, w1=1100, sky="storm")
            elif m == 2: H_(a, b, cam_room(show_rooms[i % 11], 1.1), cam_room(show_rooms[i % 11], 1.3), sky="storm")
            else: shot(a, b, "cast", c="burner", p=dict(turn=1.0, zoom=(1.0, 1.08), dur=b - a, under=0.85, lamp=(700, 600, 650)))
    # ---------------------------------------------------------------- XII. DOWN THE DRAIN (254.2 - 278.2)
    e = L["groove_end"]
    shot(e, snap(e + 2.8), "cast", c="sink", p=dict(level=0.8, zoom=(1.0, 1.15), dur=2.8))
    shot(snap(e + 2.8), e + 5.5, "cast", c="sink", p=dict(level=0.5, zoom=(1.6, 1.9), dur=2.7))
    H_(e + 5.5, e + 10.0, (HS.CX, 1700, 2600), (HS.CX, 1800, 4200), sky="night", facade=1.0, strings=False)
    shot(e + 10.0, e + 12.0, "cast", c="chair", p=dict(zoom=(1.0, 1.1), dur=2.0))
    H_(e + 12.0, e + 14.0, (HS.CX, 1300, 1400), (HS.CX, 1500, 1400), sky="night", facade=1.0, strings=False, hand=False)
    H_(e + 14.0, e + 16.2, (HS.CX, HS.APEX - 80, 700), (HS.CX, HS.APEX - 80, 900), sky="night", strings=False, hand=False)
    shot(e + 16.2, e + 18.5, "cast", c="handcan", p=dict(zoom=(1.0, 1.08), dur=2.3, under=0.8, lamp=(700, 380, 650), paper="#a0788f"))
    H_(e + 18.5, DUR + 1, cam_room((6, "L"), 2.6, -60, 40), cam_room((6, "L"), 3.4, -50, 60), sky="night", strings=False, hand=False, lamp_off=e + 22.6)
build_shots()
SHOTS.sort(key=lambda s: s["t0"])

def _split_long():
    """no hold > ~3 s while the music is up (and none > 4 s anywhere): cut long shots on their
    strongest middle onset; the second piece re-frames (tighter house / tighter follow)."""
    out = []
    for s in SHOTS:
        d = s["t1"] - s["t0"]
        db = float(np.mean(DB[int(s["t0"] * FPS):int(min(s["t1"], DUR) * FPS)]))
        if (d > 3.0 and db > -30) or d > 4.0:
            cand = [(o, st) for o, st in zip(ON, ONS) if s["t0"] + 0.4 * d < o < s["t0"] + 0.6 * d]
            m = max(cand, key=lambda x: x[1])[0] if cand else s["t0"] + d / 2
            a = dict(s); b = dict(s); a["t1"] = m; b["t0"] = m
            if s["kind"] == "house":
                mid = ease_cam(s["a"], s["b"], 0.5)
                a["b"] = mid
                b["a"] = (mid[0], mid[1], mid[2] * 0.72); b["b"] = (s["b"][0], s["b"][1], s["b"][2] * 0.66)
            elif s["kind"] == "follow":
                b["w0"] = s["w0"] * 0.7; b["w1"] = s["w1"] * 0.7; b["start"] = s.get("start", s["t0"] - 1.0)
            out += [a, b]
        else:
            out.append(s)
    SHOTS[:] = out
_split_long(); _split_long()

def shot_at(t):
    for s in reversed(SHOTS):
        if s["t0"] <= t < s["t1"]: return s
    return SHOTS[-1]

def follow_cam(t, sh):
    """the camera rides the newest moving buck; else the wide."""
    best = None
    for b in BUCKS:
        if b["t0"] - 0.1 <= t <= b["t1"] + 0.3 and b["t0"] >= sh.get("start", sh["t0"] - 1.0):
            best = b
    if best is None: return as_cam((HS.CX, 1800, 2900))
    u = min(1, max(0, (t - best["t0"]) / (best["t1"] - best["t0"])))
    e = u * u * (3 - 2 * u) * 0.35 + u * 0.65
    p = _along(best["pts"], e)
    u2 = (t - sh["t0"]) / max(0.1, sh["t1"] - sh["t0"])
    wdt = lerp(sh["w0"], sh["w1"], u2)
    return (float(p[0]) * 0.7 + HS.CX * 0.3, float(p[1]), 1280.0 / wdt, 0.0)

def resolve(v, t):
    return v(t) if callable(v) else v

def render(t):
    sh = shot_at(t)
    lt = t - sh["t0"]; u = min(1.0, lt / max(0.05, sh["t1"] - sh["t0"]))
    k = sh["kind"]
    if k == "house":
        cam = as_cam(ease_cam(sh["a"], sh["b"], u))
        opts = dict(tv=sh.get("tv"), static_tv=sh.get("static_tv"))
        if "facade" in sh: opts["facade"] = resolve(sh["facade"], t)
        if "plaque" in sh: opts["plaque"] = resolve(sh["plaque"], t)
        if "bar" in sh: opts["bar"] = resolve(sh["bar"], t)
        if "mode" in sh and sh["mode"] == "yank": opts["mode"] = "dance" if lt < 0.9 else "work"
        for kk in ("strings", "hand"):
            if kk in sh: opts[kk] = sh[kk]
        img = draw_house(t, cam, sh.get("sky", "day"), opts)
        if sh.get("shadow"): oracle_shadow(img, t, cam)
        if sh.get("grave"): draw_grave(img, cam, t)
        if sh.get("big_here"): big_here(img, cam, t)
        if sh.get("scrape"): gold_dust(img, t, L["no"])
        if "lamp_off" in sh and t > sh["lamp_off"]:
            img *= max(0.0, 1 - (t - sh["lamp_off"]) / 0.4)
        if "flash" in sh: img += 0.9 * max(0, 1 - (t - sh["flash"]) / 0.18)
    elif k == "follow":
        img = draw_house(t, follow_cam(t, sh), sh.get("sky", "day"))
    elif k == "cast":
        p = dict(sh["p"]); p.setdefault("dur", sh["t1"] - sh["t0"])
        img, _ = cast_frame(sh["c"], t, lt, p)
    elif k == "giant":
        cam = as_cam(ease_cam(sh["a"], sh["b"], u))
        img = giant_oracle(t, lt, dict(sh["p"]), cam, sh.get("sky", "night"))
    return post(img, t, sh)

def oracle_shadow(img, t, cam):
    """Act I: his shadow (glasses, wisps) thrown across the shut facade by the moon; lenses glint."""
    sp = shadow_sprite()
    s = cam[2]
    c = HS.w2s(cam, [(HS.CX + 260, 1150)])[0]
    k = s * 2.6 * (1 + 0.05 * math.sin(t))
    m = cv2.resize(sp, (max(2, int(sp.shape[1] * k)), max(2, int(sp.shape[0] * k))))
    x, y = int(c[0] - m.shape[1] / 2), int(c[1] - m.shape[0] / 2)
    h, w = m.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    mm = m[y0 - y:y1 - y, x0 - x:x1 - x]
    img[y0:y1, x0:x1] *= (1 - 0.72 * mm[..., 0:1])
    gl = (0.4 + 0.6 * hit(t, 0.25)) * mm[..., 1:2]
    img[y0:y1, x0:x1] += gl * np.array([1.0, 0.95, 0.8], np.float32)

@functools.lru_cache(None)
def shadow_sprite():
    """channel 0 = his silhouette (soft), channel 1 = the lens flare."""
    Wd, Hd = 500, 500
    cv = C.Canvas(Wd, Hd, bg=np.zeros((Hd, Wd, 3), np.float32))
    o = C.oracle(0.0, "watch", blink=0.0, low=0.8, glare=0.0, flare=0.0)
    C.render(cv, o, "silhouette", C.fit((60, 120, 940, 1100), Wd, Hd, 0.02), t=0.0)
    sil = cv2.GaussianBlur(cv.alpha, (0, 0), 3)
    cvb = C.Canvas(Wd, Hd, bg=np.zeros((Hd, Wd, 3), np.float32))
    g = [p for p in C.oracle(0.0, "watch", blink=0.0, low=0.8, flare=1.0) if p.name.startswith("flare")]
    C.render(cvb, g, "silhouette", C.fit((60, 120, 940, 1100), Wd, Hd, 0.02), t=0.0)
    fl = np.clip(cvb.rgb.mean(2), 0, 1)
    return np.dstack([sil, fl, np.zeros_like(sil)]).astype(np.float32)

def draw_grave(img, cam, t):
    """six feet of real estate: a coffin-shaped pit opens in the earth under the basement."""
    k = ss(L["six"], L["six"] + 1.2, t)
    if k <= 0: return
    cx, top = HS.CX, HS.BY1 + HS.FS + 40
    pts = [(cx - 120, top), (cx + 120, top), (cx + 160, top + 90), (cx + 110, top + 330), (cx - 110, top + 330), (cx - 160, top + 90)]
    sp = HS.w2s(cam, [(cx + (x - cx) * k, top + (y - top) * k) for x, y in pts])
    poly(img, sp, (0.3, 0.18, 0.2))
    inner = HS.w2s(cam, [(cx + (x - cx) * k * 0.85, top + 20 + (y - top - 20) * k * 0.85) for x, y in pts])
    poly(img, inner, (0.55, 0.36, 0.3))

def big_here(img, cam, t):
    """HERE LIES cut across the whole shut facade (strikes 2 and 3)."""
    a = HS.w2s(cam, [(HS.HX0 + 40, HS.RB + 1.2 * HS.SH), (HS.HX1 - 40, HS.RB + 2.6 * HS.SH)])
    X0, Y0 = int(a[0][0]), int(a[0][1]); X1, Y1 = int(a[1][0]), int(a[1][1])
    w, h = X1 - X0, Y1 - Y0
    if w < 30: return
    m = text_mask("HERE LIES", max(8, int(min(h * 0.5, w / 6.4))), w, h)
    cx0, cy0, cx1, cy1 = max(0, X0), max(0, Y0), min(W, X1), min(H, Y1)
    mm = m[cy0 - Y0:cy1 - Y0, cx0 - X0:cx1 - X0][..., None]
    sub = img[cy0:cy1, cx0:cx1]
    dn = np.roll(mm, (-2, -1), (0, 1))
    sub[:] = sub * (1 - 0.78 * mm) + 0.4 * np.clip(mm - dn, 0, 1)
    # the empty name line
    yy = int(Y1 + h * 0.15)
    if 0 <= yy < H: img[yy:yy + max(2, h // 40), max(0, X0 + w // 4):min(W, X1 - w // 4)] *= 0.3

def gold_dust(img, t, t0):
    if t < t0: return
    rng = np.random.default_rng(5)
    k = t - t0
    for i in range(140):
        x = W * (0.3 + 0.4 * rng.random()) + rng.normal(0, 40) * k * 3
        y = H * (0.35 + 0.3 * rng.random()) + 260 * k * k + rng.normal(0, 30) * k
        if 0 <= x < W and 0 <= y < H:
            circ(img, (x, y), 1.5 + rng.random() * 2, (1.0, 0.85, 0.4))

def post(img, t, sh):
    img = np.clip(img, 0, 1.5)
    fi = int(t * FPS)
    # exposure kick on cuts and hard onsets (stronger in the second half)
    kick = 0.0
    if t - sh["t0"] < 2.0 / FPS: kick = 0.10
    if t > L["buck"]: kick += 0.08 * hit(t, 0.08, 0.5)
    img = img * (1 + kick)
    g = grain_bank()[fi % 6][..., None]
    img = img * vignette() + g * 0.011
    if L["P"] + 0.6 < t < L["groove_end"] or L["passed"] < t < L["write"]:   # saturate the chaos
        m = img.mean(2, keepdims=True); img = m + (img - m) * 1.18
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)

# ======================================================================== run
def _init(): HS.layers(); hand_sprite(); shadow_sprite()
def _frame(i): return render(i / FPS)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default=None); ap.add_argument("--still", default=None)
    ap.add_argument("--workers", type=int, default=4); ap.add_argument("--out", default=os.path.join(HERE, "out/final.mp4"))
    a = ap.parse_args()
    _init()
    if a.still:
        os.makedirs(os.path.join(HERE, "out/stills"), exist_ok=True)
        for tt in a.still.split(","):
            Image.fromarray(render(float(tt))).save(os.path.join(HERE, f"out/stills/s{float(tt):07.2f}.jpg"), quality=88)
        return
    f0, f1 = 0, NF
    if a.frames: f0, f1 = map(int, a.frames.split(":"))
    import multiprocessing as mp
    vid = a.out.replace(".mp4", ".video.mp4")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    with mp.get_context("fork").Pool(a.workers) as pool:
        for k, fr in enumerate(pool.imap(_frame, range(f0, f1), chunksize=12)):
            p.stdin.write(fr.tobytes())
            if k % 480 == 0: print("frame", f0 + k, flush=True)
    p.stdin.close(); p.wait()
    if f0 == 0 and f1 == NF:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", vid, "-i", os.path.join(ROOT, ".masters/10.ogg"),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out], check=True)
        os.remove(vid)
    print("done", a.out)

if __name__ == "__main__":
    main()
