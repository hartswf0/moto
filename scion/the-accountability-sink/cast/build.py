"""build.py -- renders the cast sheets (cast/sheet-*.jpg) and animation tests
(cast/out/test-*.mp4 + cast/test-*.jpg 2 fps strips).

    python3 build.py sheets            # all sheets
    python3 build.py tests [name ...]  # all tests, or the named ones
"""
import os, sys, math, subprocess, time
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cast as C

OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ------------------------------------------------------------------ backgrounds per scene
SIL_BG = {
    "dusk": dict(inner="#f6d58f", outer="#a8442a"),
    "dawn": dict(inner="#fbe7c0", outer="#c9765a", cy=0.6),
    "cold": dict(inner="#dfeaf0", outer="#3f5f74"),
    "ember": dict(inner="#ffcf7a", outer="#5a1a10", r=0.6),
}

def bg(style, W, H, sil="dusk", paper=None):
    if style == "silhouette": return C.bg_glow(W, H, **SIL_BG[sil])
    if style == "glass": return glass_window_bg(W, H)
    return C.bg_paper(W, H, style, color=paper)

_GW = {}
def glass_window_bg(W, H, seed=4):
    """a dim leaded-glass field behind glass-medium characters (muted Voronoi panes)."""
    key = (W, H, seed)
    if key in _GW: return _GW[key]
    rng = np.random.default_rng(seed)
    k = 46
    sx, sy = rng.uniform(0, W, k), rng.uniform(0, H, k)
    ys, xs = np.mgrid[0:H:2, 0:W:2]
    d = (xs[None] - sx[:, None, None]) ** 2 + (ys[None] - sy[:, None, None]) ** 2
    lab = d.argmin(0)
    pal = np.array([C._c(c) for c in ("#1d3557", "#2a4d3a", "#4a2b4f", "#5a3a1e", "#22363f", "#3b2244", "#1f2f4f")])
    cols = pal[rng.integers(0, len(pal), k)] * rng.uniform(0.7, 1.1, (k, 1))
    img = cols[lab].astype(np.float32)
    img = np.repeat(np.repeat(img, 2, 0), 2, 1)[:H, :W]
    labf = np.repeat(np.repeat(lab, 2, 0), 2, 1)[:H, :W]
    edge = ((labf != np.roll(labf, 1, 0)) | (labf != np.roll(labf, 1, 1))).astype(np.uint8)
    import cv2
    edge = cv2.dilate(edge, np.ones((max(3, H // 140), max(3, H // 140)), np.uint8)).astype(np.float32)
    img *= (1 + 0.18 * C.lightfield(H, W)[..., None])
    img = img * (1 - edge[..., None]) + C._c("#141110") * edge[..., None]
    _GW[key] = img
    return img

def frame(parts, style, W, H, box, t=0.0, margin=0.06, anchor=(0.5, 0.5), sil="dusk", pal=None, opts=None,
          canvas_bg=None, view=None):
    cv = C.Canvas(W, H, bg=canvas_bg if canvas_bg is not None else bg(style, W, H, sil))
    C.render(cv, parts, style, view or C.fit(box, W, H, margin, anchor), t=t, pal=pal, opts=opts)
    C.finish(cv, style)
    return cv.array()

def lerp_box(a, b, k):
    k = k * k * (3 - 2 * k)
    return tuple(x + (y - x) * k for x, y in zip(a, b))

# ------------------------------------------------------------------ contact sheet layout
def contact(cells, path, title, sub, cols=4, cw=560, ch=315, max_kb=600):
    rows = (len(cells) + cols - 1) // cols
    cap = 34
    Wt = cols * (cw + 10) + 10; Ht = 74 + rows * (ch + cap + 8)
    im = Image.new("RGB", (Wt, Ht), (20, 18, 16)); d = ImageDraw.Draw(im)
    f1, f2 = ImageFont.truetype(FONT_B, 24), ImageFont.truetype(FONT, 14)
    d.text((12, 10), title, font=f1, fill=(238, 214, 160)); d.text((12, 44), sub, font=f2, fill=(180, 170, 150))
    for i, (img, capt) in enumerate(cells):
        x = 10 + (i % cols) * (cw + 10); y = 74 + (i // cols) * (ch + cap + 8)
        im.paste(Image.fromarray(img).resize((cw, ch), Image.LANCZOS), (x, y))
        d.text((x + 2, y + ch + 6), capt, font=f2, fill=(222, 210, 190))
    q = 90
    while True:
        im.save(path, quality=q, optimize=True)
        if os.path.getsize(path) <= max_kb * 1024 or q <= 60: break
        q -= 4
    print(path, os.path.getsize(path) // 1024, "KB q", q)

# ------------------------------------------------------------------ sheets
W, H = 1120, 630

def sheet_oracle():
    cells = []
    cells.append((frame(C.oracle(2.0, blink=0), "cutout", W, H, C.ORACLE_BOX), "(a) front 3/4 - 'watch' (the default): tilted, from below, hooded, underlit"))
    cells.append((frame(C.oracle_profile(0.3, "smile", blink=0), "cutout", W, H, C.ORACLE_BOX), "profile - cutout"))
    cells.append((frame(C.oracle_back(0.3), "cutout", W, H, C.ORACLE_BOX), "back - bald crown, wisps, arms over the ears"))
    cells.append((frame(C.oracle(2.0, "flare", blink=0), "silhouette", W, H, C.ORACLE_BOX), "front - silhouette, lenses flare"))
    cells.append((frame(C.oracle(2.0, "sly", blink=0), "line", W, H, C.ORACLE_BOX), "(c) sly 3/4 - line"))
    cells.append((frame(C.oracle_profile(0.3, "smile", blink=0), "line", W, H, C.ORACLE_BOX), "profile - line"))
    cells.append((frame(C.oracle_back(0.3), "silhouette", W, H, C.ORACLE_BOX), "back - silhouette: glasses poke out both sides"))
    cells.append((frame(C.oracle(2.0, "oracle", blink=0), "glass", W, H, C.ORACLE_BOX), "front - leaded glass, ticker lenses"))
    contact(cells, os.path.join(HERE, "sheet-oracle-turnaround.jpg"), "THE ORACLE - turnaround",
            "the man under the mask is the default view: 3/4, head tilted, shot from below, hard underlight.  Cues only, never a likeness.")

def sheet_oracle_expr():
    cells = []
    for e in ("smile", "laugh", "wink", "chew"):
        cells.append((frame(C.oracle(2.0, e, blink=0), "cutout", W, H, (170, 80, 830, 820)), f"MASK: {e} (front, level, cosy - the disguise)"))
    for i, e in enumerate(("watch", "sly", "lean", "oracle", "gold", "flare")):
        st = "line" if i in (1, 4) else "cutout"
        cells.append((frame(C.oracle(2.0, e, blink=0), st, W, H, (150, 60, 850, 860)), f"MAN: {e} - {st}"))
    cells.append((frame(C.oracle(2.0, "watch", blink=0, low=1.0), "cutout", W, H, (200, 250, 800, 1150), margin=0.0), "looming: low=1, camera at his chest, head over us"))
    cells.append((frame(C.oracle(2.0, "oracle", blink=0, low=1.0, yaw=-0.3), "cutout", W, H, (230, 260, 770, 560), margin=0.0), "the lenses fill the frame (glare)"))
    contact(cells, os.path.join(HERE, "sheet-oracle-expressions.jpg"), "THE ORACLE - the mask and the man",
            "top row: the kindly mask.  Below: the smile that never reaches the eyes - hooded flat eyes, one brow up, 3/4, from below, underlight; opaque lenses (ticker / gold / white flare).")

def sheet_oracle_parts():
    cells = []
    gl_box = (230, 250, 770, 560)
    cells.append((frame(C.oracle(1.0, "oracle", yaw=0.0, low=0.3, roll=0.0), "cutout", W, H, gl_box, margin=0.0), "the glasses - opaque ticker (invented quotes)"))
    cells.append((frame(C.oracle(1.0, "gold", yaw=0.0, low=0.3, roll=0.0), "cutout", W, H, gl_box, margin=0.0), "the glasses - gold glint"))
    cells.append((frame(C.oracle(1.0, "flare", yaw=0.0, low=0.3, roll=0.0), "line", W, H, gl_box, margin=0.0), "the glasses - flare white on a beat"))
    cells.append((frame(C.oracle_hand_can(0.5, lift=0.0), "cutout", W, H, C.HAND_BOX, margin=0.0), "the hand: long bony spotted fingers round the can"))
    cells.append((frame(C.oracle_desk(1.0, "paper"), "silhouette", W, H, (420, 150, 1500, 758), margin=0.0), "(b) from behind - the paper held in front, fists on its edges"))
    cells.append((frame(C.oracle_desk(2.0, "coke", sip=0.6), "silhouette", W, H, (520, 200, 1400, 695), margin=0.0, sil="ember"), "(b) the can lifted in a fist (rim + shine cut as light)"))
    cells.append((frame(C.oracle_desk(1.0, "paper"), "cutout", W, H, C.DESK_BOX, margin=0.0, canvas_bg=C.bg_glow(W, H, "#f6e2b0", "#d08a50")), "(b) same desk in cut paper"))
    cells.append((frame(C.oracle_hand_can(0.5, lift=0.3), "silhouette", W, H, C.HAND_BOX, margin=0.0, sil="cold"), "the hand - silhouette (fingers read past the can)"))
    props = (C.burger_bag(250, 520, 300, 380) + C.newspaper(700, 520, 520, 380, rot=0.04) +
             C.cherry_can(1060, 540, 1.0) + C.ukulele(1380, 560, 0.62, rot=-0.45))
    cells.append((frame(props, "cutout", W, H, (60, 240, 1600, 860)), "props - cut paper (bag: plain red band, no mark)"))
    cells.append((frame(props, "line", W, H, (60, 240, 1600, 860)), "props - line"))
    cells.append((frame(props, "glass", W, H, (60, 240, 1600, 860)), "props - glass"))
    cells.append((frame(props, "silhouette", W, H, (60, 240, 1600, 860), sil="dawn"), "props - silhouette"))
    contact(cells, os.path.join(HERE, "sheet-oracle-parts.jpg"), "THE ORACLE - parts and traces",
            "mostly we see parts: the glasses, the hand round the can, the back of the head at the window; bag, paper, can, ukulele.")

def shadow_frame(t, W, H, grow=0.0, glint=0.0, style="cutout"):
    cv = C.Canvas(W, H, bg=C.bg_paper(W, H, "cutout", color="#cdb48e"))
    C.render_shadow_wall(cv, t, grow=grow, glint=glint, style=style)
    C.finish(cv, style)
    return cv.array()

def sheet_oracle_hands():
    cells = []
    cells.append((frame(C.oracle_stroke_lid(0.4, heat=0.45), "cutout", W, H, C.STROKE_BOX), "his hand strokes the glass lid; the frog smiles up through it"))
    cells.append((frame(C.oracle_stroke_lid(1.9, heat=0.6), "silhouette", W, H, C.STROKE_BOX, sil="ember"), "stroking the lid - silhouette"))
    cells.append((frame(C.oracle_burner(1.0, turn=0.55), "cutout", W, H, C.BURNER_BOX), "he turns the burner up a notch"))
    cells.append((frame(C.oracle_burner(1.0, turn=0.7), "line", W, H, (280, 860, 1120, 1260), margin=0.0), "the notch - close (line)"))
    cells.append((frame(C.coins_to_palm(1.0, k=0.55), "cutout", W, H, C.PALM_BOX), "coins slide off the ledge into his palm"))
    cells.append((frame(C.coins_to_palm(1.0, k=1.0, close=0.8), "line", W, H, C.PALM_BOX), "...stack, and the fingers fold over them"))
    cells.append((shadow_frame(0.6, W, H), "his shadow on the wall behind the workers"))
    cells.append((shadow_frame(3.0, W, H, grow=1.0, glint=0.5), "the shadow looms and leans in; the lenses glint"))
    contact(cells, os.path.join(HERE, "sheet-oracle-hands.jpg"), "THE ORACLE - what his hands do (he is never seen doing anything wrong)",
            "stroke the pot lid / turn the burner up a notch / receive the coins / a shadow over the workers.")

def sheet_frog():
    cells = []
    for h in (0.0, 0.35, 0.7, 1.0):
        cells.append((frame(C.frog(1.3, heat=h, blink=0), "cutout", W, H, C.FROG_BOX if h < 0.8 else (0, -160, 1000, 1000)), f"cut paper - heat {h:.2f} (still fine)" if h < 0.8 else "heat 1.0: rolling boil, roaring flames, pinpoint pupils - same smile"))
    cells.append((frame(C.frog(1.3, heat=0.5, blink=0), "line", W, H, C.FROG_BOX), "line - heat .5"))
    cells.append((frame(C.frog(1.3, heat=0.85, pot="glass", blink=0), "glass", W, H, (0, -160, 1000, 1000)), "glass - see-through pot at .85: boiling"))
    cells.append((frame(C.frog(1.3, heat=0.4, pot="glass", blink=0), "cutout", W, H, C.FROG_BOX), "cut paper - glass pot"))
    cells.append((frame(C.frog(1.3, heat=0.92, blink=0), "silhouette", W, H, (0, -160, 1000, 1000), sil="ember"), "silhouette - rolling boil, steam column, the grin cut out"))
    for i, b in enumerate((0.0, 0.5, 1.0, 0.5)):
        cells.append((frame(C.frog(0.0, heat=0.3, blink=b), "line", W, H, (300, 240, 700, 520), margin=0.02), f"blink {b}"))
    contact(cells, os.path.join(HERE, "sheet-frog.jpg"), "THE FROG - in the pot, as the water heats",
            "heat drives skin (green -> gold -> boiled red), steam, bubbles, flame, sweat; from .62 a rolling boil and a steam column, from .6 roaring flames, from .7 pinpoint pupils.  The smile never changes.")

def sheet_support():
    cells = []
    for i, ph in enumerate((0.0, 0.25, 0.5, 0.75)):
        st = ("cutout", "silhouette", "line", "glass")[i]
        cells.append((frame(C.camel(ph, load=(0, 1, 3, 5)[i]), st, W, H, C.CAMEL_BOX), f"camel - stride {ph} - load {(0, 1, 3, 5)[i]} - {st}"))
    cells.append((frame(C.little_house(1.0, lights=0.0), "cutout", W, H, C.HOUSE_BOX), "little house - day, cut paper"))
    cells.append((frame(C.little_house(1.0, lights=1.0), "silhouette", W, H, C.HOUSE_BOX, sil="cold"), "little house - night, silhouette"))
    cells.append((frame(C.little_house(1.0, lights=1.0), "glass", W, H, C.HOUSE_BOX), "little house - glass"))
    cells.append((frame(C.little_house(1.0, lights=0.3), "line", W, H, C.HOUSE_BOX), "little house - line"))
    cells.append((frame(C.widows_coins(0.5), "cutout", W, H, C.COINS_BOX), "widow's two coins - in the palm"))
    cells.append((frame(C.widows_coins(0.5, offer=1.0, drop=0.3), "line", W, H, (60, 420, 1010, 1100)), "widow's two coins - given (spinning)"))
    cells.append((frame(C.empty_chair(0.55), "cutout", W, H, C.CHAIR_BOX), "empty chair - still rocking (forward)"))
    cells.append((frame(C.empty_chair(1.65), "silhouette", W, H, C.CHAIR_BOX, sil="dawn"), "empty chair - silhouette (back)"))
    cells.append((frame(C.sink(1.0), "cutout", W, H, C.SINK_BOX), "sink - drain swirl, cut paper"))
    cells.append((frame(C.sink(1.0, level=0.5), "glass", W, H, C.SINK_BOX), "sink - glass"))
    cells.append((frame(C.sink_front(1.0), "line", W, H, C.SINKF_BOX), "sink - front, P-trap"))
    cells.append((frame(C.sink_front(1.0), "silhouette", W, H, C.SINKF_BOX, sil="cold"), "sink - silhouette"))
    contact(cells, os.path.join(HERE, "sheet-supporting.jpg"), "SUPPORTING CAST - camel, little house, two coins, empty chair, sink",
            "every member renders in cut paper / line / glass / silhouette from the same parts.")

# ------------------------------------------------------------------ animation tests
FPS = 24

def _kitchen(t):
    """cut-paper tiled wall + stove top for the frog test."""
    parts = []
    for i in range(14):
        for j in range(6):
            x, y = -400 + i * 130, 60 + j * 130
            parts.append(C.F(f"tile{i}{j}", C.rrect(x + 4, y + 4, x + 126, y + 126, 10), "pot_rim" if (i + j) % 2 else "water_hi", tags={"flat", "noline"}, alpha=0.55))
    parts.append(C.F("stove", C.rrect(-500, 900, 1500, 1200, 6), "burner"))
    parts.append(C.F("stove_edge", C.rrect(-500, 900, 1500, 918, 4), "can_metal", tags={"flat"}))
    return parts

def T_frog_heat(i, W=1920, H=1080):
    t = i / FPS
    heat = 0.08 + 0.92 * (t / 6.0) ** 1.2
    box = lerp_box((-80, 60, 1080, 1000), (60, -60, 940, 980), t / 6.0)
    return frame(_kitchen(t) + C.frog(t, heat=heat), "cutout", W, H, box, t=t, margin=0.0)

def T_frog_glass(i, W=1920, H=1080):
    t = i / FPS
    return frame(C.frog(t, heat=0.3 + 0.08 * math.sin(t), pot="glass"), "glass", W, H, (150, 230, 850, 960), t=t, margin=0.02)

def T_frog_line(i, W=1920, H=1080):
    t = i / FPS
    return frame(C.frog(t, heat=0.3), "line", W, H, (220, 200, 780, 640), t=t, margin=0.02)

def _oracle_seq(t):
    """0-1.2 the mask: smile, a wink | 1.2-2.4 the mask slips: he turns 3/4, the head tilts, the camera
    drops below him, one brow goes up, the eyes go flat and hooded, the underlight comes on |
    2.6-3.4 the lenses go opaque with numbers | 3.9 they flare white on the beat | 4.4 gold glint."""
    if t < 0.7: return C.oracle(t, "smile")
    if t < 1.2: return C.oracle(t, "wink", blink=0)
    k = C.smoothstep(1.2, 2.4, t)
    W_ = C.EXPR["watch"]
    over = dict(yaw=W_["yaw"] * k, roll=W_["roll"] * k, low=0.7 * k, menace=k, brow_up=26 * k, raise_=-6 * k,
                tilt=0.35 - 0.8 * k, grin=1.0 + 0.2 * k, lop=0.35 * k, blink=0)
    if t < 2.6: return C.oracle(t, "watch" if k > 0.35 else "smile", **over)
    over["eyes"] = "none"
    if t < 3.4:
        g = C.smoothstep(2.6, 3.3, t)
        return C.oracle(t, "watch", glare=0.3 + 0.7 * g, lens=("ticker" if g > 0.8 else None), **over)
    fl = math.exp(-((t - 3.9) / 0.18) ** 2)
    return C.oracle(t, "watch", glare=1.0, lens=("gold" if t > 4.4 else "ticker"), flare=fl, **over)

def T_oracle_glare(i, W=1920, H=1080):
    t = i / FPS
    box = lerp_box((120, 60, 880, 1100), (250, 230, 830, 620), C.smoothstep(2.2, 4.6, t))
    return frame(_oracle_seq(t), "cutout", W, H, box, t=t, margin=0.0, canvas_bg=C.bg_paper(W, H, "cutout", color="#e9d3a8"))

def T_oracle_line(i, W=1920, H=1080):
    """the sly look, boiling line: he turns his head slowly across us, then leans in from below."""
    t = i / FPS
    yaw = -0.4 + 0.75 * C.smoothstep(0.2, 2.4, t)
    lean = C.smoothstep(2.4, 3.6, t)
    o = C.oracle(t, "sly", yaw=yaw, roll=-0.09 + 0.17 * C.smoothstep(0.2, 2.4, t), lean=lean, low=0.35 + 0.4 * lean, look=(-1.0 + 2 * C.smoothstep(0.4, 2.2, t), 0))
    box = lerp_box((150, 70, 850, 900), (220, 160, 780, 760), lean)
    return frame(o, "line", W, H, box, t=t, margin=0.03)

def T_oracle_desk(i, W=1920, H=1080):
    t = i / FPS
    if t < 3.0:
        box = lerp_box((160, 40, 1760, 940), (420, 150, 1500, 758), C.smoothstep(0.0, 3.0, t))
        return frame(C.oracle_desk(t, "paper", turn=0.6 * C.smoothstep(1.8, 2.6, t)), "silhouette", W, H, box, t=t, margin=0.0)
    s = C.smoothstep(3.3, 4.3, t) - C.smoothstep(5.0, 5.9, t)
    return frame(C.oracle_desk(t, "coke", sip=s), "silhouette", W, H, (520, 200, 1400, 695), t=t, margin=0.0, sil="ember")

def T_hand_can(i, W=1920, H=1080):
    t = i / FPS
    lift = C.smoothstep(0.8, 2.0, t) - C.smoothstep(2.8, 3.8, t)
    sq = C.smoothstep(0.2, 0.6, t) * (1 - C.smoothstep(3.6, 3.9, t))
    return frame(C.oracle_hand_can(t, lift=lift, squeeze=sq), "cutout", W, H, (200, 120, 1060, 820), t=t, margin=0.0,
                 canvas_bg=C.bg_paper(W, H, "cutout", color="#d8c49a"))

def T_stroke(i, W=1920, H=1080):
    t = i / FPS
    return frame(C.oracle_stroke_lid(t, heat=0.35 + 0.1 * t / 5, period=3.4), "cutout", W, H, C.STROKE_BOX, t=t, margin=0.02)

def T_burner(i, W=1920, H=1080):
    """three notches: click, click, click; the frog's heat follows; the camera tilts up from the knob."""
    t = i / FPS
    turn = 0.25 + sum(0.18 * C.smoothstep(a, a + 0.25, t) for a in (0.8, 2.0, 3.2))
    box = lerp_box((240, 820, 1160, 1260), (20, 100, 1180, 1250), C.smoothstep(3.4, 5.0, t))
    return frame(C.oracle_burner(t, turn=turn, heat=0.2 + 0.8 * C.smoothstep(0.8, 4.8, t)), "cutout", W, H, box, t=t, margin=0.0)

def T_coins_palm(i, W=1920, H=1080):
    t = i / FPS
    return frame(C.coins_to_palm(t, k=C.smoothstep(0.3, 3.8, t) * 1.0, close=C.smoothstep(4.0, 4.8, t)), "cutout", W, H, C.PALM_BOX, t=t, margin=0.0)

def T_shadow(i, W=1920, H=1080):
    t = i / FPS
    return shadow_frame(t, W, H, grow=C.smoothstep(0.5, 5.0, t), glint=0.6 * math.exp(-((t - 4.6) / 0.2) ** 2))

def T_camel_walk(i, W=1920, H=1080):
    t = i / FPS
    parts = C.place(C.camel(t, speed=0.9, load=3), -900 + 520 * t, 0)
    st = "silhouette" if t < 2.5 else "cutout"
    return frame(parts, st, W, H, (0, 60, 1500, 940), t=t, margin=0.0, sil="dusk")

def T_chair(i, W=1920, H=1080):
    t = i / FPS
    return frame(C.empty_chair(t, rock=1.0, decay=0.08), "silhouette", W, H, (-80, 0, 1200, 960), t=t, margin=0.02, sil="dawn")

def T_chair_cut(i, W=1920, H=1080):
    t = i / FPS
    return frame(C.empty_chair(t, rock=1.0), "cutout", W, H, (-80, 0, 1200, 960), t=t, margin=0.02)

def T_sink(i, W=1920, H=1080):
    t = i / FPS
    lv = 1.0 - 0.6 * t / 6.0
    box = lerp_box(C.SINK_BOX, (300, 230, 700, 630), C.smoothstep(0, 6, t) * 0.6)
    return frame(C.sink(t, level=lv, speed=1.3, things=("coin", "frog", "coin", "house")), "cutout", W, H, box, t=t, margin=0.0)

def T_coins(i, W=1920, H=1080):
    t = i / FPS
    offer = C.smoothstep(0.8, 1.8, t); drop = C.smoothstep(1.6, 3.4, t)
    return frame(C.widows_coins(t, offer=offer, drop=drop, floor=True), "line", W, H, (60, 420, 1010, 1100), t=t, margin=0.0)

def T_house(i, W=1920, H=1080):
    t = i / FPS
    lights = C.smoothstep(1.0, 1.15, t) * 0.5 + C.smoothstep(2.2, 2.35, t) * 0.5
    cv_bg = C.bg_glow(W, H, "#2b3f63", "#0d1424", cy=0.3)
    return frame(C.little_house(t, lights=lights, night=C.smoothstep(0.0, 1.2, t)), "cutout", W, H, C.HOUSE_BOX, t=t, canvas_bg=cv_bg)

TESTS = {   # name: (fn, seconds)
    "frog-heat": (T_frog_heat, 6.0), "frog-glass": (T_frog_glass, 4.0), "frog-line": (T_frog_line, 4.0),
    "oracle-glare": (T_oracle_glare, 5.0), "oracle-line": (T_oracle_line, 4.0), "oracle-desk": (T_oracle_desk, 6.0),
    "hand-can": (T_hand_can, 4.0), "camel-walk": (T_camel_walk, 5.0), "chair": (T_chair, 5.0),
    "sink": (T_sink, 6.0), "coins": (T_coins, 4.0), "house": (T_house, 4.0),
    "stroke-lid": (T_stroke, 5.0), "burner": (T_burner, 5.0), "coins-palm": (T_coins_palm, 5.0), "shadow-wall": (T_shadow, 6.0),
}

def _work(args):
    name, i = args
    return TESTS[name][0](i)

def run_test(name, pool):
    fn, secs = TESTS[name]
    n = int(secs * FPS)
    mp4 = os.path.join(OUT, f"test-{name}.mp4")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", mp4],
                         stdin=subprocess.PIPE)
    strip = []
    t0 = time.time()
    for i, fr in enumerate(pool.imap(_work, [(name, i) for i in range(n)], chunksize=2)):
        p.stdin.write(np.ascontiguousarray(fr).tobytes())
        if i % (FPS // 2) == 0: strip.append(Image.fromarray(fr).resize((320, 180), Image.LANCZOS))
    p.stdin.close(); p.wait()
    cols = {8: 8, 10: 5, 12: 6}.get(len(strip), 6); rows = (len(strip) + cols - 1) // cols
    im = Image.new("RGB", (cols * 324 + 4, rows * 184 + 4), (16, 14, 12))
    for k, s in enumerate(strip): im.paste(s, (4 + (k % cols) * 324, 4 + (k // cols) * 184))
    im.save(os.path.join(HERE, f"test-{name}.jpg"), quality=86)
    print(f"test-{name}: {n} frames {time.time()-t0:.0f}s  {os.path.getsize(mp4)//1024} KB")

if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("sheets", "all"):
        names = sys.argv[2:] or ["oracle", "oracle_expr", "oracle_parts", "oracle_hands", "frog", "support"]
        for n in names: globals()["sheet_" + n]()
    if what in ("tests", "all"):
        names = sys.argv[2:] if what == "tests" and len(sys.argv) > 2 else list(TESTS)
        with Pool(4) as pool:
            for n in names: run_test(n, pool)
