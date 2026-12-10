"""Film 11 "The Oracle's Empty Plate" -- FINAL (the whole song, 0 -> 144.846 s).

    python3 final.py render            # full film -> out/final.mp4 (master muxed unaltered)
    python3 final.py render T0 T1      # a preview piece -> out/preview.mp4 (with the master excerpt)
    python3 final.py still T [T ...]   # single frames -> out/still-T.jpg
    python3 final.py strip             # 1 fps tiles of out/final.mp4 -> final-strip.jpg, final-strip-2.jpg
    python3 final.py ledger            # source-ledger.json from the shot list
    python3 final.py cuts              # print the cut list (song time, kind, source)

Medium (FINAL-BRIEF table, film 11): "workers' pixels become the meal; brands/ads; Kodachrome food
colour". Colour archive is graded as Kodachrome food photography (dense blacks, ketchup reds, mustard,
mint); black-and-white archive is printed as a two-ink food-advertisement duotone (black + one ink per
shot: ketchup, mustard, mint, teal, cherry, tangerine). The workers' footage is shown through a visible
pixel grid, and the grid is the film's engine: its blocks fly, rearranged by brightness, to become the
profit, the meal, the advertisement; in the choir they leave the money again ("take away the workers").
The Oracle is drawn (cast/cast.py, imported, never copied): underlit, from below, lenses opaque.
"""
import os, sys, json, math, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

FINAL = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(FINAL))
sys.path.insert(0, FINAL); sys.path.insert(0, f"{ROOT}/cast")
import sources as S
import cast as C

W, H, FPS = 1280, 720, 24
DUR = 144.846
NF = int(round(DUR * FPS))
OUT = f"{FINAL}/out"
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
if not os.path.exists(FONT): FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

# ------------------------------------------------------------------ measured music
def _onsets():
    p = f"{OUT}/onsets-all.json"
    if not os.path.exists(p):
        import librosa
        y, sr = librosa.load(f"{ROOT}/.masters/11.ogg", sr=22050, mono=True)
        env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
        on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=256, units="time")
        st = env[librosa.time_to_frames(on, sr=sr, hop_length=256)] / np.percentile(env, 99.5)
        json.dump([(round(float(a), 3), round(float(b), 2)) for a, b in zip(on, st)], open(p, "w"))
    return json.load(open(p))
ONS = _onsets()
BEATS = json.load(open(f"{ROOT}/src/beatgrids.json"))["11"]["beat_times"]
ACCENTS = [t for t, s in ONS if s >= 0.95]
SNAP = sorted([t for t, s in ONS if s >= 0.3] + list(BEATS))

def snap(t, tol=0.09):
    a = np.asarray(SNAP); j = int(np.argmin(np.abs(a - t)))
    return float(a[j]) if abs(a[j] - t) <= tol else t

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def lbox(a, b, k): return tuple(lerp(a[i], b[i], k) for i in range(4))

# ------------------------------------------------------------------ grade: Kodachrome / two-ink duotone
INK = dict(ketchup=(205, 38, 30), mustard=(228, 168, 26), mint=(58, 168, 126), teal=(18, 122, 146),
           cherry=(160, 18, 54), tangerine=(240, 112, 28), cobalt=(36, 74, 176), plum=(124, 44, 104))
PAPER = np.array([250, 240, 216], np.float32); BLACK = np.array([14, 10, 14], np.float32)

def is_bw(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    return float(hsv[..., 1].mean()) < 26

def levels(img, lv):
    lo, hi = lv
    return np.clip((img.astype(np.float32) - lo) / (hi - lo), 0, 1)

def kodachrome(img, lv, sat=1.5, warm=1.0):
    f = levels(img, lv)
    f = f * 0.45 + (f * f * (3 - 2 * f)) * 0.55                 # dense Kodachrome S-curve
    l = f @ np.array([0.3, 0.59, 0.11], np.float32)
    f = l[..., None] + (f - l[..., None]) * sat
    f = f * np.array([1.0 + 0.05 * warm, 1.0 + 0.01 * warm, 1.0 - 0.06 * warm], np.float32)
    return np.clip(f * 255, 0, 255)

def duotone(img, lv, ink):
    """black + one coloured ink on cream stock: a 1950s two-colour food ad."""
    g = levels(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY), (lv[0], lv[1]))
    g = g * 0.5 + (g * g * (3 - 2 * g)) * 0.5
    ink = np.asarray(INK[ink], np.float32)
    a = np.clip(g / 0.5, 0, 1)[..., None]; b = np.clip((g - 0.5) / 0.5, 0, 1)[..., None]
    return np.where(g[..., None] < 0.5, BLACK + (ink - BLACK) * a, ink + (PAPER - ink) * b)

_CROP = {}
def autocrop(k, fr):
    """trim pillar/letterbox bars (HD scans are pillarboxed 4:3 inside 16:9)."""
    if k not in _CROP:
        g = fr.mean(2)
        cols = np.where(g.mean(0) > 16)[0]; rows = np.where(g.mean(1) > 16)[0]
        if len(cols) < 10 or len(rows) < 10: _CROP[k] = (0, fr.shape[1], 0, fr.shape[0])
        else: _CROP[k] = (int(cols[0]) + 2, int(cols[-1]) - 1, int(rows[0]) + 2, int(rows[-1]) - 1)
    x0, x1, y0, y1 = _CROP[k]
    return fr[y0:y1, x0:x1]

def place(src, z, fx, fy, rot=0.0):
    """src -> W x H, cover the frame, zoom z about focus (fx, fy)."""
    sh, sw = src.shape[:2]
    s = max(W / sw, H / sh) * z
    cx, cy = fx * sw, fy * sh
    cx = min(max(cx, W / s / 2), sw - W / s / 2); cy = min(max(cy, H / s / 2), sh - H / s / 2)
    M = cv2.getRotationMatrix2D((float(cx), float(cy)), rot, s)
    M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
    return cv2.warpAffine(np.ascontiguousarray(src), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def sharpen(img, a=0.5):
    b = cv2.GaussianBlur(img, (0, 0), 2.0)
    return np.clip(img * (1 + a) - b * a, 0, 255)

_GAP = {}
def mosaic(img, b, gap=0.16, bevel=0.10):
    """the workers' pixels: block-average to b-px tiles with a dark grout line and a lit top-left bevel."""
    b = int(round(b))
    if b < 3: return img
    nw, nh = (W + b - 1) // b, (H + b - 1) // b
    pad = np.pad(img, ((0, nh * b - H), (0, nw * b - W), (0, 0)), mode="edge")
    sm = pad.reshape(nh, b, nw, b, 3).mean((1, 3))
    big = np.repeat(np.repeat(sm, b, 0), b, 1)[:H, :W]
    if b not in _GAP:
        y, x = np.mgrid[0:H, 0:W]; u, v = x % b, y % b
        gw = max(1, int(round(b * gap)))
        m = np.ones((H, W), np.float32)
        m[(u < gw) | (v < gw)] = 0.45
        m[((u == gw) | (v == gw)) & (m > 0.5)] = 1.0 + bevel
        _GAP[b] = m[..., None]
    return big * _GAP[b]

def halftone(img, cell, ink="teal", mix=1.0):
    cell = max(3.0, cell)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    c, s = 0.7071, 0.7071
    u, v = (x * c + y * s) / cell, (-x * s + y * c) / cell
    d = np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5)
    g = cv2.GaussianBlur(cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY), (0, 0), cell * 0.4).astype(np.float32) / 255
    r = 0.74 * np.sqrt(1 - np.clip(g, 0, 1))
    k = np.clip((r - d) * cell / 1.2 + 0.5, 0, 1)[..., None]
    out = PAPER * (1 - k) + np.asarray(INK[ink], np.float32) * 0.35 * k + BLACK * 0.65 * k
    return img * (1 - mix) + out * mix

# ------------------------------------------------------------------ clip access per shot
class Clip:
    """frames of one archival clip for one shot, graded once per shot (levels measured on its first frame)."""
    def __init__(self, k, s, dur, g="auto", ink="mustard", maxw=640):
        self.k = k
        hd = S.probe(k)[0] >= 1000
        self.a = S.decode(k, s, dur + 0.1, maxw=1280 if hd else maxw)
        self.a = np.stack([autocrop(k, f) for f in self.a])
        f0 = self.a[0]
        self.bw = (g == "bw") or (g == "auto" and is_bw(f0))
        self.ink = ink
        s0 = float(cv2.cvtColor(f0, cv2.COLOR_RGB2HSV)[..., 1].mean())
        self.satk = float(np.clip(1.0 - (s0 - 70) / 160, 0.62, 1.0))   # already-saturated colour is not pushed further
        lo, hi = np.percentile(f0, [1.0, 99.5]); self.lv = (float(lo), float(max(hi, lo + 50)))
    def raw(self, tl):
        i = min(int(tl * FPS), len(self.a) - 1)
        return self.a[max(i, 0)]
    def graded(self, tl, z=1.08, fx=0.5, fy=0.5, rot=0.0, sat=1.5):
        img = place(self.raw(tl), z, fx, fy, rot).astype(np.float32)
        img = sharpen(img)
        if self.bw: return duotone(img, self.lv, self.ink)
        return kodachrome(img, self.lv, sat * self.satk)

# ------------------------------------------------------------------ type (lyric of record only)
_TF = {}
def tfont(px):
    if px not in _TF: _TF[px] = ImageFont.truetype(FONT, px)
    return _TF[px]

def layout(word, px, track=0.02):
    f = tfont(px); xs, x = [], 0.0
    for ch in word:
        xs.append(x); x += f.getlength(ch) + px * track
    tot = x - px * track
    return [(ch, (W - tot) / 2 + xx) for ch, xx in zip(word, xs)], tot

_GL = {}
def glyph(ch, px):
    if (ch, px) not in _GL:
        f = tfont(px); w = int(f.getlength(ch)) + 20
        im = Image.new("L", (w, int(px * 1.3)), 0); ImageDraw.Draw(im).text((10, 0), ch, font=f, fill=255)
        _GL[ch, px] = np.asarray(im).astype(np.float32) / 255
    return _GL[ch, px]

def word_mask(word_a, word_b, p, px, yc=None, lift=150, scale=1.0, drop_in=True):
    """mask of word_a morphing into word_b: shared letters glide (the E leaps), letters that are not
    in B fall out, new letters drop in from above.  p 0..1."""
    la, _ = layout(word_a, px); lb, _ = layout(word_b, px)
    bb = tfont(px).getbbox("H"); top, bot = bb[1], bb[3]
    yc = H / 2 if yc is None else yc
    used = set(); moves = []
    for j, (ch, xb) in enumerate(lb):
        cand = [i for i, (c, _) in enumerate(la) if c == ch and i not in used]
        if cand:
            i = min(cand, key=lambda i: abs(i - j)); used.add(i); moves.append((ch, la[i][1], xb, "move", i != j))
        else: moves.append((ch, None, xb, "in", True))
    for i, (ch, xa) in enumerate(la):
        if i not in used: moves.append((ch, xa, None, "out", True))
    mask = np.zeros((H, W), np.float32)
    for ch, xa, xb, kind, jumps in moves:
        if kind == "move":
            x = lerp(xa, xb, ease(p)); dy = (-lift * math.sin(math.pi * ease(p)) if jumps else 0.0); a = 1.0
        elif kind == "in":
            x = xb; q = ease((p - 0.35) / 0.65); dy = -H * 0.9 * (1 - q); a = 1.0 if drop_in or q > 0 else 0
            if q <= 0: continue
        else:
            x = xa; q = ease(p / 0.6); dy = H * 0.9 * q ** 1.6; a = 1.0 - q * 0.3
        g = glyph(ch, px)
        if scale != 1.0: g = cv2.resize(g, (int(g.shape[1] * scale), int(g.shape[0] * scale)))
        gh, gw = g.shape
        cx = (x - W / 2) * scale + W / 2
        X, Y = int(cx - 10 * scale), int(yc - (top + bot) / 2 * scale + dy)
        xa_, ya_, xb_, yb_ = max(X, 0), max(Y, 0), min(X + gw, W), min(Y + gh, H)
        if xb_ > xa_ and yb_ > ya_:
            mask[ya_:yb_, xa_:xb_] = np.maximum(mask[ya_:yb_, xa_:xb_], g[ya_ - Y:yb_ - Y, xa_ - X:xb_ - X] * a)
    return mask

def type_comp(fill, mask, bg_dark=0.30, edge_col=(250, 236, 205)):
    bg = cv2.GaussianBlur(fill, (0, 0), 9) * bg_dark
    m = mask[..., None]
    sh = cv2.GaussianBlur(np.roll(np.roll(mask, 10, 0), 8, 1), (0, 0), 10)[..., None]
    edge = np.clip(cv2.dilate(mask, np.ones((5, 5), np.uint8)) - mask, 0, 1)[..., None]
    out = bg * (1 - 0.6 * sh) * (1 - m) + fill * 1.08 * m
    return out * (1 - 0.7 * edge) + np.asarray(edge_col, np.float32) * 0.7 * edge

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)

# ------------------------------------------------------------------ the cast (imported, staged sinister)
def glow_bg(inner, outer, cx=0.5, cy=0.45, r=0.8):
    return C.bg_glow(W, H, inner=inner, outer=outer, cx=cx, cy=cy, r=r)

_BGC = {}
def bgc(key, fn):
    if key not in _BGC: _BGC[key] = fn()
    return _BGC[key]

def draw(parts, style, box, t, bg, margin=0.0, anchor=(0.5, 0.5), pal=None, opts=None):
    cv = C.Canvas(W, H, bg=bg)
    C.render(cv, parts, style, C.fit(box, W, H, margin, anchor), t=t, pal=pal, opts=opts)
    C.finish(cv, style)
    return cv.rgb * 255

def underlight(img, k=0.5):
    """hard light from below: the top of the frame sinks into shadow."""
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    return img * (1 - k * (1 - y) ** 1.6) + k * 30 * y ** 3 * np.array([1.0, 0.6, 0.3], np.float32)

_UL = {}
def hardlight(img, k=1.0, cx=0.5):
    """a hard light from below the frame: the chin and jowls lit, the top of the head and the room falling
    into shadow.  Brightness only (no hue shift), so the face keeps its own paper colour."""
    if cx not in _UL:
        d = np.hypot((XX - W * cx) / W, (YY - H * 1.25) / H)
        L = np.clip(1.45 - d * 1.0, 0, 1) ** 1.2
        _UL[cx] = (0.50 + 0.62 * L)[..., None]
    g = _UL[cx]
    return img * (1 + (g - 1) * k)

def flare_at(t, times, tau=0.16):
    v = 0.0
    for tf in times:
        if t >= tf: v = max(v, math.exp(-(t - tf) / tau))
    return min(1.0, v)

def cast_frame(kw, t, u):
    n = kw["c"]
    if n == "oracle":      # the bust: from below, underlit, lenses opaque; box push b0 -> b1
        box = lbox(kw.get("b0", C.ORACLE_BOX), kw.get("b1", C.ORACLE_BOX), ease(u))
        over = {k: v for k, v in kw.items() if k in ("lens", "low", "lean", "brow_up", "yaw", "roll", "menace")}
        fl = flare_at(t, kw.get("flare", ()))
        expr = kw.get("expr", "watch")
        if "expr2" in kw and t >= kw["t2"]: expr = kw["expr2"]
        bg = bgc(("obg", kw.get("bg", "ox")), lambda: glow_bg(*{"ox": ("#7a2a1c", "#1a0a0c"), "teal": ("#16505a", "#05090c"),
                                                                 "gold": ("#c08a22", "#2a0d08"), "mint": ("#3f8a6a", "#081410")}[kw.get("bg", "ox")], cy=0.75))
        img = draw(C.oracle(t, expr, flare=fl, **over), "cutout", box, t, bg)
        return hardlight(img, kw.get("hl", 1.0))
    if n == "desk":        # from behind at the window: paper or can
        bg = bgc(("dbg", kw.get("bg", "dusk")), lambda: glow_bg(*{"dusk": ("#f3c25a", "#8a2c1e"), "cold": ("#9fd3d0", "#163a4a"),
                                                                  "red": ("#ff7a3a", "#3a0a10")}[kw.get("bg", "dusk")], cy=0.4, r=0.9))
        sip = ease(u) if kw.get("pose") == "coke" else None
        box = lbox(kw.get("b0", C.DESK_BOX), kw.get("b1", C.DESK_BOX), ease(u))
        return draw(C.oracle_desk(t, kw.get("pose", "paper"), turn=kw.get("turn", 0.0) * u, sip=sip), "silhouette", box, t, bg)
    if n == "shadow":      # his shadow huge on the factory wall over the workers
        cv = C.Canvas(W, H, bg=np.full((H, W, 3), 0.6, np.float32))
        g = lerp(kw.get("g0", 0.0), kw.get("g1", 1.0), ease(u))
        C.render_shadow_wall(cv, t, C.fit(C.SHADOW_BOX, W, H, 0.0), grow=g, workers=kw.get("n", 6), glint=flare_at(t, kw.get("flare", ()), 0.25),
                             pal=kw.get("pal"))
        return underlight(cv.rgb * 255, 0.3)
    if n == "shadow2":     # the second wall shadow: the workers stop, and their pixels are drawn up into his lenses
        return shadow_absorb(kw, t, u)
    if n == "burner":
        tk = lerp(kw["k0"], kw["k1"], ease((u - 0.25) / 0.3))
        box = lbox(kw.get("b0", C.BURNER_BOX), kw.get("b1", C.BURNER_BOX), ease(u))
        bg = bgc("bbg", lambda: glow_bg("#e8c070", "#6a2416", cy=0.6))
        return underlight(draw(C.oracle_burner(t, turn=float(tk), heat=kw.get("heat", 0.3 + 0.3 * tk)), "cutout", box, t, bg), 0.35)
    if n == "frog":
        heat = lerp(kw.get("h0", 0.2), kw.get("h1", 0.3), u)
        box = lbox(kw.get("b0", C.FROG_BOX), kw.get("b1", (240, 220, 760, 700)), ease(u))
        bg = bgc(("fbg", kw.get("bg", "mint")), lambda: glow_bg(*{"mint": ("#bfe3c8", "#2e6a58"), "hot": ("#ffb050", "#6a1a10")}[kw.get("bg", "mint")], cy=0.55))
        return draw(C.frog(t, heat=heat, pot=kw.get("pot", "enamel")), "cutout", box, t, bg)
    if n == "lid":
        bg = bgc("lbg", lambda: glow_bg("#f0b060", "#5a1810", cy=0.55))
        box = lbox(C.STROKE_BOX, (160, 160, 1100, 900), ease(u))
        return underlight(draw(C.oracle_stroke_lid(t, heat=kw.get("heat", 0.6)), "cutout", box, t, bg), 0.4)
    if n == "can":
        bg = bgc("cbg", lambda: glow_bg("#b81e2a", "#2a0608", cy=0.6))
        lift = lerp(kw.get("l0", 0.0), kw.get("l1", 1.0), ease(u))
        return underlight(draw(C.oracle_hand_can(t, lift=lift, squeeze=0.4 * u), "cutout", C.HAND_BOX, t, bg), 0.4)
    if n == "palm":
        bg = bgc("pbg", lambda: glow_bg("#e7b23a", "#3a1206", cy=0.6))
        return underlight(draw(C.coins_to_palm(t, k=0.15 + 0.85 * u, close=max(0.0, u - 0.75) * 4), "cutout", C.PALM_BOX, t, bg), 0.35)
    if n == "house":
        bg = bgc("hbg", lambda: glow_bg("#9fd3e8", "#2a6aa0", cy=0.3))
        box = lbox(C.HOUSE_BOX, kw.get("b1", (160, 120, 900, 800)), ease(u))
        return draw(C.little_house(t, lights=kw.get("lights", 0.0), night=kw.get("night", 0.0)), "cutout", box, t, bg)
    if n == "sink":
        bg = bgc("sbg", lambda: glow_bg("#d9efe8", "#1d5a66", cy=0.5))
        box = lbox(C.SINK_BOX, (300, 210, 700, 610), ease(u) * 0.8)
        return draw(C.sink(t * 1.6, level=1.0 - 0.6 * u, things=kw.get("things", ("coin", "frog", "house", "coin"))), "cutout", box, t, bg)
    if n == "chair":
        bg = bgc("chbg", lambda: glow_bg("#ffcf70", "#5a1a18", cy=0.45))
        tl = t - kw.get("t0c", 128.53)
        return draw(C.empty_chair(tl + 0.6, rock=kw.get("rock", 1.0), decay=kw.get("decay", 0.9)), "silhouette",
                    lbox(C.CHAIR_BOX, (260, 200, 880, 860), ease(u)), t, bg, margin=0.04)
    if n == "props":       # his breakfast: the bag, the cherry can, the folded paper, on the desk under the lamp
        bg = bgc("prbg", lambda: glow_bg("#f2c46a", "#3a1408", cx=0.45, cy=0.35, r=0.75))
        parts = C.stack(C.newspaper(330, 640, 520, 300, rot=-0.12), C.burger_bag(560, 500, 300, 380, crumple=0.3),
                        C.cherry_can(840, 600, 1.0, rot=0.05, t=t))
        box = lbox((40, 200, 1100, 860), (240, 300, 1000, 780), ease(u))
        img = underlight(draw(parts, "cutout", box, t, bg), 0.5)
        if kw.get("dim"): img = img * (1 - 0.75 * ease(u))
        return img
    raise KeyError(n)

# ------------------------------------------------------------------ the shadow that eats the workers (Act V reveal)
def _wall(t, n, gl, g):
    cv = C.Canvas(W, H, bg=np.full((H, W, 3), 0.6, np.float32))
    C.render_shadow_wall(cv, t, C.fit(C.SHADOW_BOX, W, H, 0.0), grow=g, workers=n, glint=gl)
    return cv.rgb * 255

_ABS = {}
def shadow_absorb(kw, t, u):
    """walk until t_stop; then the workers freeze and their pixels are pulled up into the shadow's two lenses
    (8 px blocks, staggered, shrinking as they go in); the lenses flare whiter the more they swallow."""
    ts = kw["t_stop"]; g = lerp(kw.get("g0", 0.6), kw.get("g1", 1.0), ease(u))
    tw = min(t, ts)
    key = (kw["t_stop"],)
    if key not in _ABS:
        a, b = _wall(ts, kw.get("n", 7), 0.0, lerp(kw.get("g0", 0.6), kw.get("g1", 1.0), ease((ts - kw["t0"]) / (kw["t1"] - kw["t0"])))), None
        b = _wall(ts, 0, 0.0, lerp(kw.get("g0", 0.6), kw.get("g1", 1.0), ease((ts - kw["t0"]) / (kw["t1"] - kw["t0"]))))
        d = np.abs(a - b).sum(2) > 30
        bm = d.reshape(H // STEP, STEP, W // STEP, STEP).mean((1, 3)) > 0.08
        by, bx = np.nonzero(bm)
        rng = np.random.default_rng(5)
        n = len(by)
        x0 = bx * STEP + STEP / 2; y0 = by * STEP + STEP / 2
        col = a[(by * STEP + STEP // 2), (bx * STEP + STEP // 2)]
        lens = np.where(x0 < 640 + rng.normal(0, 120, n), 0, 1)
        tx = np.where(lens == 0, 735.0, 1025.0) + rng.normal(0, 30, n); ty = 300.0 + rng.normal(0, 22, n)
        order = np.argsort(np.argsort(-y0 + rng.normal(0, 60, n))) / max(n, 1)     # feet first
        launch = ts + 0.15 + kw.get("spread", 0.75) * order
        _ABS[key] = (a, b, bm, x0, y0, col, tx, ty, launch, rng.uniform(0.35, 0.55, n))
    a, b0, bm, x0, y0, col, tx, ty, launch, fly = _ABS[key]
    swallowed = float(np.mean(t >= launch + fly)) if len(launch) else 0.0
    gl = max(flare_at(t, kw.get("flare", ()), 0.25), 0.9 * swallowed ** 0.7 * (1 if t >= ts else 0))
    if t < ts:
        img = _wall(tw, kw.get("n", 7), gl, g)
    else:
        img = _wall(tw, 0, gl, g)
        vis = np.zeros_like(bm)
        waiting = t < launch
        vis[(y0[waiting] // STEP).astype(int), (x0[waiting] // STEP).astype(int)] = True
        m = np.repeat(np.repeat(vis, STEP, 0), STEP, 1)
        img[m] = mosaic(a, STEP)[m] if kw.get("pix", True) else a[m]
        uu = np.clip((t - launch) / fly, 0, 1); fl = (t >= launch) & (uu < 1)
        e = uu ** 2.2
        px = (x0 + (tx - x0) * e)[fl].astype(int); py = (y0 + (ty - y0) * e - 60 * np.sin(np.pi * uu))[fl].astype(int)
        sz = np.maximum(1, STEP * (1 - 0.8 * uu[fl])).astype(int); cs = col[fl]
        for oy in range(STEP):
            for ox in range(STEP):
                ok = (ox < sz) & (oy < sz); xx, yy = px + ox, py + oy
                ok &= (xx >= 0) & (xx < W) & (yy >= 0) & (yy < H)
                if ok.any(): img[yy[ok], xx[ok]] = cs[ok]
    # a colder, redder wall than the first time: night shift
    img = img * np.array([1.08, 0.80, 0.74], np.float32)
    return underlight(img, 0.45)

# ------------------------------------------------------------------ the pixel relay (the film's engine)
STEP = 8
class Relay:
    """Every STEP x STEP block of a source picture is one particle.  It plays in place until its launch,
    then flies.  mode 'image': the blocks are re-sorted by brightness so that, landed, they form a target
    picture in the source's own colours (the workers' pixels become the profit / the meal / the ad).
    mode 'drain': they swirl down a drain point.  mode 'away': they fly out of frame and leave the grid empty.
    region: None (whole frame) or (cx, cy, rx, ry) ellipse (the meal on the plate)."""
    def __init__(self, src_fn, t0, t1, mode="image", target=None, region=None, drain=(640, 650), seed=7, fly=(0.45, 0.75),
                 order="near", focus=None):
        rng = np.random.default_rng(seed)
        gy, gx = np.mgrid[STEP // 2:H:STEP, STEP // 2:W:STEP]
        self.x0, self.y0 = gx.ravel().astype(np.float32), gy.ravel().astype(np.float32)
        n = self.n = len(self.x0)
        self.src_fn, self.mode, self.region, self.t0 = src_fn, mode, region, t0
        ref = src_fn(t0)
        self.col0 = ref[self.y0.astype(int), self.x0.astype(int)].astype(np.float32)
        lum = self.col0 @ np.array([0.3, 0.59, 0.11], np.float32)
        if mode == "image":
            tgt = target.astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32)
            if region is None:
                tx, ty = self.x0.copy(), self.y0.copy()
                tl = tgt[ty.astype(int), tx.astype(int)]
            else:
                cx, cy, rx, ry = region
                yy, xx = np.mgrid[cy - ry:cy + ry:STEP * 0.42, cx - rx:cx + rx:STEP * 0.42]
                xx, yy = xx.ravel(), yy.ravel()
                ang = np.arctan2(yy - cy, xx - cx)
                rad = np.hypot((xx - cx) / rx, (yy - cy) / ry)
                keep = rad < 0.86 + 0.08 * np.sin(3 * ang + 0.6) + 0.05 * np.sin(5 * ang + 2)
                xx, yy = xx[keep], yy[keep]
                idx = np.argsort(np.hypot((xx - cx) / rx, (yy - cy) / ry))
                idx = idx[:n] if len(idx) >= n else np.resize(idx, n)
                tx, ty = xx[idx], yy[idx]
                tl = tgt[np.clip(ty.astype(int), 0, H - 1), np.clip(tx.astype(int), 0, W - 1)]
            a = np.argsort(lum); b = np.argsort(tl)
            self.tx = np.empty(n, np.float32); self.ty = np.empty(n, np.float32)
            self.tx[a] = tx[b]; self.ty[a] = ty[b]
        if order == "near" and region is not None:
            d = np.hypot((self.x0 - region[0]) / region[2], (self.y0 - region[1]) / region[3])
        elif mode == "drain":
            d = -self.y0 / H + 0.5 * np.abs(self.x0 - drain[0]) / W         # bottom rows near the drain go first
        elif order == "centre":
            fx, fy = focus or (W / 2, H / 2)
            d = np.hypot(self.x0 - fx, self.y0 - fy) / W
        else:
            d = rng.random(n)
        r = np.argsort(np.argsort(d + rng.normal(0, 0.12, n))) / n
        self.launch = t0 + (t1 - t0) * 0.80 * r
        self.fly = fly[0] + (fly[1] - fly[0]) * rng.random(n)
        self.drain = drain
        self.ang = rng.uniform(0, 2 * np.pi, n); self.sp = rng.uniform(0.7, 1.4, n)
        self.bx, self.by = (self.x0 // STEP).astype(int), (self.y0 // STEP).astype(int)

    def frame(self, t, base, take=None):
        src = self.src_fn(t)
        out = base.copy()
        vis = np.zeros((H // STEP, W // STEP), bool)
        vis[self.by, self.bx] = t < self.launch
        m = np.repeat(np.repeat(vis, STEP, 0), STEP, 1)
        out[m] = src[m]
        live = src[self.y0.astype(int), self.x0.astype(int)].astype(np.float32)
        u = np.clip((t - self.launch) / self.fly, 0, 1); ue = u * u * (3 - 2 * u)
        flying = t >= self.launch
        if self.mode == "image":
            px = self.x0 + (self.tx - self.x0) * ue
            py = self.y0 + (self.ty - self.y0) * ue - 170 * np.sin(np.pi * u) * (0.4 + 0.6 * self.y0 / H)
            sz = np.where(u >= 1, STEP if self.region is None else 4, STEP - 2)
        elif self.mode == "drain":
            dx, dy = self.drain
            r0 = np.hypot(self.x0 - dx, self.y0 - dy); a0 = np.arctan2(self.y0 - dy, self.x0 - dx)
            r = r0 * (1 - ue); a = a0 + 5.0 * ue ** 1.5
            px = dx + r * np.cos(a); py = dy + r * np.sin(a) * 0.45
            sz = np.maximum(1, (STEP * (1 - ue) ** 0.7)).astype(int)
            flying = flying & (u < 1)
        else:   # away
            k = (np.maximum(t - self.launch, 0) / self.fly) ** 1.8
            px = self.x0 + np.cos(self.ang) * 900 * k * self.sp
            py = self.y0 + np.sin(self.ang) * 520 * k * self.sp + 300 * k ** 1.3
            sz = np.full(self.n, STEP - 1)
        if take is not None and t >= take:
            k = (t - take) / 0.32
            px = px + 1500 * k ** 2.2; py = py - 950 * k ** 2.2
        col = np.where(flying[:, None], self.col0, live)
        sel = flying
        xs, ys, cs, ss = px[sel].astype(int), py[sel].astype(int), col[sel], np.asarray(sz)[sel]
        for oy in range(STEP):
            for ox in range(STEP):
                ok = (ox < ss) & (oy < ss)
                xx, yy = xs + ox, ys + oy
                ok &= (xx >= 0) & (xx < W) & (yy >= 0) & (yy < H)
                if ok.any():
                    shade = 0.55 if (ox == 0 or oy == 0) and STEP > 4 else 1.0
                    out[yy[ok], xx[ok]] = cs[ok] * shade
        return out

def empty_grid(t, k=1.0):
    """what is left when the workers are taken away: the bare grout of the pixel grid."""
    g = np.full((H, W, 3), 10, np.float32)
    y, x = np.mgrid[0:H, 0:W]
    line = ((x % STEP) == 0) | ((y % STEP) == 0)
    g[line] = np.array([42, 30, 28], np.float32) * k
    return g

# ------------------------------------------------------------------ the shot list (song time)
# kinds: clip(k, s, z, f, px, ink, g, ht) | type | relay | cast | stamp-over-clip (word=)
L = []
def sh(t, kind, **kw): L.append((t, kind, kw))

# ===== ACT I · GRACE (0 - 36.88): the funeral banquet; who gets paid; the hand on the burner; PROFIT -> PROPHET
sh(0.00, "clip", k="8ffeee5d", s=17.0, z=(1.32, 1.10), f=(0.5, 0.58))                      # "Dearly beloved": the table laid in red
sh(1.73, "clip", k="408b1444", s=1.0, ink="cherry", z=(1.05, 1.15))                     # the empty chair at the head of the table
sh(2.57, "clip", k="2afc78a1", s=14.5, z=(1.05, 1.16), f=(0.5, 0.5))                       # the banquet hall
sh(3.48, "cast", c="desk", pose="paper", bg="dusk", b1=(200, 80, 1720, 980))              # "to celebrate a man": from behind, at the window
sh(4.82, "cast", c="desk", pose="coke", bg="red", b0=(560, 120, 1500, 650), b1=(680, 180, 1400, 585))   # closer: he lifts the can (cut on 4.82)
sh(5.94, "clip", k="d2ed8576", s=1.0, ink="mustard", z=(1.10, 1.20), px=(0, 0))           # "paid when other people worked"
sh(6.88, "clip", k="43c87583", s=2.0, z=(1.05, 1.18), f=(0.5, 0.55))                      # the counting room
sh(7.75, "clip", k="5a8ed43b", s=0.8, ink="teal", z=(1.15, 1.25), f=(0.55, 0.45))         # the time clock
sh(8.68, "clip", k="c2a64396", s=0.8, ink="ketchup", z=(1.05, 1.15))                      # "and work when other people paid"
sh(9.72, "clip", k="c2a64396", s=4.2, ink="mustard", z=(1.35, 1.20), f=(0.4, 0.55))       # tighter on the crowd (cut on 9.72)
sh(10.82, "clip", k="8d13b8fc", s=0.6, z=(1.15, 1.05))                                    # coins pour
sh(11.16, "clip", k="36819db7", s=0.0, z=(1.12, 1.30), f=(0.42, 0.62))                    # the hand turns the burner up
sh(13.10, "type", a="PROFIT", b="PROFIT", px=300, fill=[(13.10, "5b5fe38d", 0.4, 1.15)])  # "this a profit"
sh(14.92, "clip", k="f036a407", s=25.0, z=(1.10, 1.25))                                   # NYSE floor
sh(16.10, "clip", k="8287cff3", s=0.0, z=(1.05, 1.18), f=(0.5, 0.5), px=(5, 7))           # ticker (crisp numerals, gridded)
sh(17.33, "clip", k="9af58e95", s=4.0, ink="cherry", z=(1.08, 1.20))                      # brokerage board room
sh(18.53, "cast", c="frog", h0=0.12, h1=0.2, b0=C.FROG_BOX, b1=(200, 200, 800, 760))       # the frog, warm, smiling
sh(19.56, "type", a="PROFIT", b="PROPHET", px=250, t_m=20.55, dur_m=0.8,
   fill=[(19.56, "cast:oracle", 0, 1.0)])                                                 # "this a prophet": the lenses fill the letters
sh(21.73, "cast", c="oracle", expr="sly", lens="ticker", low=1.0, brow_up=34, roll=-0.1, b0=(200, 170, 800, 880), b1=(270, 210, 750, 730), flare=(22.51,), bg="ox", hl=1.6)
sh(23.20, "clip", k="14aa57e5", s=0.3, ink="plum", z=(1.05, 1.15))                        # a stout man in a bowler walks away (stand-in, from behind)
sh(24.28, "clip", k="54555588", s=1.5, ink="teal", z=(1.10, 1.22))                        # at the wheel, from behind
sh(25.24, "clip", k="1700deec", s=6.0, g="bw", ink="mint", z=(1.05, 1.15))                # "Hold on, my brother": the line
sh(27.33, "clip", k="3e0c591a", s=0.5, z=(1.10, 1.25))                                    # the product
sh(28.08, "clip", k="10c52146", s=1.0, ink="cherry", z=(1.10, 1.25), f=(0.5, 0.6), px=(4, 7))   # "the workers made the product" (pixels appear)
sh(28.73, "clip", k="4523e39a", s=4.6, z=(1.05, 1.18), px=(7, 8))                         # bottling line
sh(29.52, "relay", src=[("0dcb05f1", 10.0, "bw", "tangerine")], mode="image", target=("e5836bb8", 12.6), t1=30.90, fly=(0.3, 0.5),
   reveal=("e5836bb8", 12.6), zt=1.15)                                                              # "the shareholders got the profit": their pixels become the gold
sh(31.74, "clip", k="7346d01a", s=0.4, z=(1.05, 1.20))                                    # "a moving stream of money"
sh(32.94, "clip", k="f221f77a", s=0.6, z=(1.10, 1.20), px=(4, 6))                                    # money on the conveyor
sh(34.00, "clip", k="cb181078", s=0.5, ink="teal", z=(1.05, 1.16))                        # "his little bucket underneath the faucet"
sh(35.14, "clip", k="c20c3729", s=0.4, z=(1.10, 1.22), px=(5, 7))                                    # bills shovelled into the cart
sh(35.99, "cast", c="sink", things=("coin", "coin", "frog"))                              # the drain

# ===== ACT II · APPRECIATION (36.88 - 57.73): loud. Every worker is now pixels; they drain; the money gleams
sh(36.88, "cast", c="shadow", g0=0.1, g1=0.8, flare=(36.95, 38.42), n=6)                 # the drop: his shadow on the wall over the workers
sh(38.53, "clip", k="0dcb05f1", s=12.0, g="bw", ink="tangerine", z=(1.05, 1.15), px=(3, 14))   # the line, read first, then it turns to tiles
sh(39.73, "clip", k="d1a53bd9", s=0.3, ink="mustard", z=(1.05, 1.15), px=(4, 14))           # Graeber: the typing pool
sh(40.94, "clip", k="5a8ed43b", s=2.0, ink="ketchup", z=(1.25, 1.35), f=(0.5, 0.45), px=(6, 12))
sh(42.49, "relay", src=[("c2a64396", 2.0, "bw", "mint")], mode="drain", t1=43.72, drain=(640, 700))   # "the less you get paid for it"
sh(43.72, "clip", k="edb2bcbc", s=15.0, ink="mint", z=(1.10, 1.20), f=(0.5, 0.55), px=(10, 12))    # "the nurse saves a life"
sh(44.93, "clip", k="5ad0e0ad", s=2.0, ink="mustard", z=(1.05, 1.15), px=(10, 12))          # "the teacher educates a nation"
sh(46.51, "clip", k="8f42e3ed", s=3.0, ink="mustard", z=(1.10, 1.18), px=(12, 16))
sh(47.34, "relay", src=[("8f42e3ed", 3.8, "bw", "mustard")], mode="drain", t1=48.13, drain=(640, 700), fly=(0.3, 0.5))
sh(48.13, "clip", k="56a9af80", s=1.0, z=(1.05, 1.18), px=(10, 12))                         # "the engineer builds a bridge"
sh(49.33, "clip", k="0bf9bcec", s=2.0, z=(1.10, 1.22), px=(12, 16))
sh(50.13, "clip", k="db558592", s=8.0, ink="teal", z=(1.05, 1.18))                        # "Warren changes his financial designation": the vault
sh(51.73, "clip", k="e5836bb8", s=6.6, z=(1.10, 1.25))                                    # $100 sheets
sh(52.53, "clip", k="69209186", s=0.2, ink="mint", z=(1.10, 1.20), px=(8, 10))            # "everybody else gets a salary": the piggy bank
sh(53.33, "clip", k="72f206a1", s=0.4, ink="mustard", z=(1.15, 1.30), sat=1.7)            # "Warren gets appreciation": bars
sh(53.73, "clip", k="b7c2d9ea", s=0.4, ink="mustard", z=(1.05, 1.15))                     # the bullion cart
sh(54.13, "clip", k="91eea98b", s=0.6, ink="tangerine", z=(1.10, 1.20))                   # molten silver
sh(54.53, "clip", k="6f4290de", s=0.3, ink="mustard", z=(1.15, 1.30))                     # silver dollars
sh(55.32, "clip", k="c7589243", s=25.2, z=(1.15, 1.25), f=(0.5, 0.4))                     # the gold chest
sh(55.73, "cast", c="oracle", expr="gold", low=1.0, yaw=-0.4, brow_up=34, roll=0.12, b0=(180, 160, 820, 900), b1=(270, 220, 740, 640), flare=(56.11,), bg="gold", lens="gold", hl=1.5)
sh(56.53, "cast", c="palm")                                                               # coins slide into his palm
sh(57.33, "clip", k="4ac66a9f", s=0.6, z=(1.10, 1.25))                                    # the counting machine

# ===== ACT III · THE MEAL (57.73 - 80.92): STEAK -> STAKE; the paper; the relay of hands; the plate
sh(57.73, "clip", k="e9ae57f7", s=5.6, z=(1.10, 1.45), f=(0.5, 0.55), sat=1.7)          # the turn: meat hits the pan, push in
sh(58.53, "type", a="STEAK", b="STEAK", px=330, fill=[(58.53, "b0050466", 7.6, 1.35)])     # "this a steak": the butcher's steak in the letters
sh(60.13, "clip", k="0d82cf5a", s=4.4, z=(1.15, 1.30))                                    # the fork lifts it (cut on 60.13)
sh(61.72, "type", a="STEAK", b="STAKE", px=330, t_m=62.15, dur_m=0.8,
   fill=[(61.72, "b0050466", 6.6, 1.10), (62.95, "f679a020", 6.5, 1.1)])                  # "this a stake": the E leaps, the meat becomes paper
sh(64.13, "clip", k="169b76b7", s=1.0, ink="plum", z=(1.05, 1.18))                        # "thinking the paper made the dinner"
sh(65.56, "clip", k="7912fddc", s=2.4, ink="teal", z=(1.10, 1.20))
sh(67.19, "clip", k="fbcce2c6", s=0.3, z=(1.05, 1.15))                                    # "the farmer raised the cattle"
sh(68.13, "clip", k="18cbd463", s=2.0, z=(1.05, 1.15))
sh(68.94, "clip", k="3cd1694d", s=0.3, z=(1.10, 1.20))                                    # "the butcher made the cut"
sh(69.57, "clip", k="cdf5aba3", s=7.8, z=(1.12, 1.22))
sh(69.98, "clip", k="3a4a1687", s=1.6, z=(1.05, 1.15))                                    # "the chef prepared the dinner"
sh(71.34, "clip", k="0d82cf5a", s=1.4, z=(1.08, 1.16))
sh(72.20, "cast", c="oracle", expr="lean", lens="ticker", b0=(120, 120, 880, 1000), b1=(330, 250, 690, 560), low=1.0, yaw=0.4, roll=0.14, brow_up=38, flare=(72.55, 72.80), bg="teal", hl=1.8)  # "Warren owned the hut"
sh(73.14, "clip", k="bb8901bc", s=1.0, z=(1.10, 1.20), px=(0, 5))                         # "everybody had a hand"
sh(73.73, "clip", k="5c79cd36", s=1.2, z=(1.05, 1.15), px=(5, 6))
sh(74.48, "clip", k="041452d6", s=0.3, z=(1.05, 1.14), px=(6, 6))
sh(75.33, "clip", k="1700deec", s=8.0, g="bw", ink="ketchup", z=(1.05, 1.15), px=(6, 8))
sh(76.24, "clip", k="1ace8e88", s=0.0, z=(1.25, 1.35), f=(0.42, 0.7))                     # "brought an empty plate": a hand sets it down
sh(77.73, "relay", src=[("fbcce2c6", 1.0, "auto", None), ("3cd1694d", 2.3, "auto", None), ("3a4a1687", 3.0, "auto", None)],
   mode="image", target=("meat", "3cd1694d", 2.3), region=(660, 440, 330, 150), t1=79.73, take=80.12,
   base=("8cae8044", 32.0))                                                               # the workers' pixels become the meal on a real plate; taken at 80.12

# ===== ACT IV · THE CAMPAIGN (80.92 - 101.33): SAME / SAME / SAME; the brands; the ad barrage
sh(80.92, "clip", k="2f6a257f", s=0.3, ink="mint", z=(1.05, 1.15), word="SAME", wt=81.18)  # "same little house"
sh(81.53, "cast", c="house")
sh(82.13, "clip", k="1f05d828", s=1.0, z=(1.05, 1.18))
sh(82.53, "clip", k="b28831bb", s=1.0, z=(1.05, 1.20), px=(0, 6))                         # the same little houses
sh(83.44, "cast", c="can", l0=0.0, l1=1.0, word="SAME", wt=83.44)                         # "same little drink": his fingers round the cherry can
sh(84.53, "clip", k="8fc42ff9", s=0.4, ink="ketchup", z=(1.05, 1.15), word="SAME", wt=84.78)   # "same little lifestyle"
sh(85.33, "clip", k="b60d2e57", s=14.0, z=(1.10, 1.20))                                   # Dairy Queen
sh(85.73, "clip", k="96beebf8", s=2.6, z=(1.10, 1.20))                                    # the burger
sh(86.53, "cast", c="oracle", expr="oracle", lens="ticker", b0=(200, 230, 800, 760), b1=(230, 250, 770, 560), flare=(86.92, 87.33), bg="teal")  # "that's what they want you to think"
sh(87.72, "clip", k="dd6054fd", s=4.4, z=(1.30, 1.55), f=(0.62, 0.5), ht=(5, 10), ink="ketchup")   # Coca-Cola billboard to halftone
sh(88.93, "clip", k="90f58860", s=2.7, z=(1.10, 1.40), f=(0.3, 0.5), ht=(6, 11), ink="mustard")
sh(89.72, "clip", k="c4d7380f", s=0.5, ink="mustard", z=(1.10, 1.18))                     # "eating breakfast like a man on minimum wage"
sh(90.53, "clip", k="5c79cd36", s=6.3, z=(1.05, 1.15))
sh(91.73, "cast", c="props")                                                              # his breakfast bag, the can, the paper
sh(92.53, "clip", k="b58f0372", s=14.5, ink="ketchup", z=(1.10, 1.25))                    # BURGERS 23c
sh(92.93, "clip", k="b3794af0", s=16.0, z=(1.10, 1.20))                                   # "the cheapest advertising campaign": Frigidaire
sh(93.33, "clip", k="933fd809", s=12.0, z=(1.05, 1.15))                                   # chorus line
sh(93.73, "clip", k="edfe5b00", s=5.5, ink="cobalt", z=(1.05, 1.15))                      # marching batteries
sh(94.13, "clip", k="53451974", s=4.6, z=(1.30, 1.45), f=(0.45, 0.45))                    # Heinz
sh(94.53, "clip", k="fa83d4fa", s=12.0, z=(1.05, 1.15))                                   # drive-in food
sh(94.92, "clip", k="d850addd", s=1.0, z=(1.05, 1.15))                                    # Technicolor food
sh(95.33, "clip", k="e19c52da", s=4.0, z=(1.05, 1.12))                                    # refreshments card
sh(95.73, "clip", k="cabde826", s=1.0, z=(1.05, 1.18))                                    # the spread
sh(96.13, "clip", k="933fd809", s=17.0, z=(1.15, 1.25), px=(0, 8))
sh(96.93, "relay", src=[("1700deec", 12.0, "bw", "ketchup")], mode="image", target=("dd6054fd", 5.3), t1=97.85, fly=(0.3, 0.5),
   reveal=("dd6054fd", 5.3), zt=1.45, ft=(0.62, 0.5))                                     # the campaign is built from the workers' pixels
sh(98.53, "clip", k="4cfa0101", s=1.0, ink="cherry", z=(1.05, 1.15))                      # "class warfare, all right"
sh(99.32, "cast", c="oracle", expr="flare", b0=(150, 130, 850, 950), b1=(260, 200, 760, 700), low=1.0, brow_up=34, yaw=-0.35, roll=-0.1, lens="white", flare=(99.35, 100.14,), bg="ox", hl=1.6)
sh(100.53, "clip", k="c2a64396", s=3.5, ink="mint", z=(1.10, 1.20), px=(8, 10))          # "but it's my class"
sh(101.33, "clip", k="2afc78a1", s=15.0, z=(1.10, 1.20))                                  # "the rich class"

# ===== ACT V · STANDING OVATION (101.74 - 128.5): the scale goes vast; the choir; take away the workers
sh(101.74, "cast", c="shadow2", g0=0.7, g1=1.0, t0=101.74, t1=103.92, t_stop=102.32, flare=(101.75,), n=7)   # "that's making war": the workers stop; his lenses drink them
sh(103.92, "clip", k="47af3fa7", s=20.0, ink="mustard", z=(1.10, 1.25))                   # silver ingots
sh(104.66, "type", a="WE'RE WINNING", b="WE'RE WINNING", px=150, fill=[(104.66, "5b5fe38d", 2.5, 1.1)])
sh(105.73, "cast", c="oracle", expr="gold", lens="gold", b0=(230, 250, 770, 600), b1=(300, 300, 700, 520), flare=(106.44, 107.26), bg="gold")  # "straight from the Oracle"
sh(107.52, "clip", k="86990282", s=21.5, z=(1.10, 1.25))                                  # gilded ceiling
sh(108.45, "clip", k="72581186", s=4.5, ink="mustard", z=(1.05, 1.20))                    # the palace staircase (HD)
sh(109.82, "clip", k="799360eb", s=0.5, ink="cherry", z=(1.05, 1.20))                     # the rotunda
sh(111.28, "clip", k="2afc78a1", s=18.4, z=(1.02, 1.22))                                  # "and they gave you": the Rotary ballroom, full scale
sh(112.06, "clip", k="32d6cbbc", s=3.0, g="bw", ink="mustard", z=(1.05, 1.18))             # "a standing ovation": the banquet on its feet
sh(112.80, "clip", k="88592cd3", s=0.2, ink="teal", z=(1.05, 1.15))
sh(113.18, "clip", k="8654fdf2", s=1.2, g="bw", ink="cherry", z=(1.05, 1.18))             # the gentlemen raise their glasses (HD)
sh(114.02, "cast", c="desk", pose="coke", bg="red", b1=(200, 80, 1720, 1000))             # he sips at the window, watching
sh(115.32, "cast", c="frog", h0=0.55, h1=0.72, bg="hot", b0=(160, 160, 840, 900), b1=(260, 260, 740, 700))
sh(116.53, "clip", k="4c951b23", s=4.0, g="bw", ink="mustard", z=(1.05, 1.20), px=(4, 5))            # "they called you a genius": the vault hatch, a halo
sh(117.74, "clip", k="db558592", s=14.0, ink="teal", z=(1.10, 1.25))
sh(118.53, "cast", c="lid", heat=0.75)                                                    # "a saint": his hand strokes the pot lid
sh(119.73, "clip", k="e5836bb8", s=12.4, z=(1.15, 1.35))                                  # Franklin
sh(120.53, "clip", k="1dccd3c3", s=1.5, ink="tangerine", z=(1.05, 1.18))                  # the safe wheel (HD)
sh(121.73, "clip", k="95873538", s=6.0, ink="cherry", z=(1.05, 1.15))                     # "your philosophy on every financial page"
sh(122.53, "clip", k="8287cff3", s=0.6, z=(1.10, 1.25), px=(6, 8))
sh(123.33, "cast", c="burner", k0=0.55, k1=0.95, heat=0.85, b0=C.BURNER_BOX, b1=(280, 760, 1120, 1260))   # he turns it up again
sh(124.13, "relay", src=[("6f4290de", 0.3, "bw", "mustard")], mode="away", t1=125.74, order="centre", hold=0.35)    # "take away the workers": the money leaves
sh(125.74, "relay", src=[("0dcb05f1", 15.0, "bw", "ketchup")], mode="away", t1=126.93, order="random", hold=0.3)    # the factories
sh(126.93, "relay", src=[("7eab61be", 0.5, "auto", None)], mode="away", t1=128.53, order="centre", focus=(700, 300), hold=0.35)  # the freight

# ===== CODA · WHAT DOES THE ORACLE MANUFACTURE? (128.53 - 144.85)
sh(128.53, "cast", c="chair", rock=1.6)                                                    # the empty chair, rocking hard, creaking down
sh(130.20, "cast", c="sink", things=("coin", "frog", "house", "coin"))                    # down the drain
sh(132.30, "clip", k="8cae8044", s=31.2, z=(1.05, 1.25), f=(0.5, 0.6))                    # the real empty plate
sh(133.90, "cast", c="props", dim=True)                                                   # his breakfast left on the desk, the lamp going down
sh(135.35, "cast", c="oracle", expr="watch", expr2="oracle", t2=136.3, low=1.0, yaw=0.3, roll=0.08, brow_up=34, b0=(160, 140, 840, 900), b1=(290, 230, 720, 600), flare=(136.3,), bg="ox", hl=1.7)
sh(137.33, "cast", c="frog", h0=0.95, h1=1.0, bg="hot", b0=(240, 220, 760, 700), b1=(300, 300, 700, 620))   # boiled, still smiling
sh(139.42, "clip", k="7912fddc", s=4.2, ink="teal", z=(1.05, 1.15))                       # the press
sh(140.62, "clip", k="4cfa0101", s=3.0, ink="cherry", z=(1.05, 1.18))                     # "another annual report"
sh(141.72, "clip", k="f679a020", s=6.0, ink="mustard", z=(1.05, 1.18), px=(5, 8))                    # "about why the annual report"
sh(142.85, "cast", c="desk", pose="paper", bg="cold", b1=(300, 120, 1620, 960), fade=144.3)   # "was great": he folds the paper; black

SHOTS = []
for i, (t, kind, kw) in enumerate(L):
    t = 0.0 if i == 0 else snap(t)
    SHOTS.append([t, kind, kw])
for i in range(len(SHOTS)):
    SHOTS[i].append(SHOTS[i + 1][0] if i + 1 < len(SHOTS) else DUR)

# ------------------------------------------------------------------ shot renderers
def ramp(v, x):
    if v is None: return None
    return lerp(v[0], v[1], x)

def render_clip(t0, t1, kw, ts):
    d = t1 - t0
    c = Clip(kw["k"], kw["s"], d, g=kw.get("g", "auto"), ink=kw.get("ink", "mustard"))
    out = []
    for t in ts:
        x = (t - t0) / d
        z = ramp(kw.get("z", (1.04, 1.12)), x); fx, fy = kw.get("f", (0.5, 0.5))
        img = c.graded(t - t0, z, fx, fy, sat=kw.get("sat", 1.5))
        if "ht" in kw:
            img = halftone(img, ramp(kw["ht"], x), kw.get("ink", "teal"), min(1.0, 0.3 + 1.5 * x))
        b = ramp(kw.get("px"), x)
        if b: img = mosaic(img, b)
        if "word" in kw: img = stamp(img, kw["word"], t - kw.get("wt", t0), kw.get("stamp_ink", "ketchup"))
        out.append(img)
    return out

def stamp(img, word, tl, ink):
    """SAME: the lyric of record stamped over the picture in pixel type, popping on its word onset."""
    if tl < 0 or tl > 0.75: return img
    sc = 1.0 + 0.35 * math.exp(-tl / 0.06)
    a = 1.0 if tl < 0.45 else 1 - (tl - 0.45) / 0.3
    m = word_mask(word, word, 0, 300, scale=sc)
    m = mosaic(np.repeat(m[..., None], 3, 2) * 255, 8)[..., 0] / 255 * a
    col = np.asarray(INK[ink], np.float32)
    return img * (1 - m[..., None]) + col * m[..., None]

def render_type(t0, t1, kw, ts):
    fills = []
    for j, (tf, k, s, z) in enumerate(kw["fill"]):
        te = kw["fill"][j + 1][0] if j + 1 < len(kw["fill"]) else t1
        if k.startswith("cast:"): fills.append((tf, te, None, z))
        else: fills.append((tf, te, Clip(k, s, te - tf + 0.1), z))
    out = []
    for t in ts:
        cand = [f for f in fills if f[0] <= t + 0.05]
        tf, te, c, z = cand[-1] if cand else fills[0]
        if c is None:
            fill = cast_frame(dict(c="oracle", expr="oracle", lens="ticker", b0=(230, 250, 770, 560), b1=(250, 270, 750, 540),
                                   flare=(21.12,), bg="teal"), t, (t - t0) / (t1 - t0))
        else:
            fill = c.graded(t - tf, z + 0.06 * (t - tf), 0.5, 0.5, sat=1.6)
        p = ease((t - kw["t_m"]) / kw["dur_m"]) if "t_m" in kw else 0.0
        pulse = sum(math.exp(-(t - a) / 0.1) for a in ACCENTS if 0 <= t - a < 0.5)
        sc = 1.0 + 0.02 * pulse + 0.012 * (t - t0)
        m = word_mask(kw["a"], kw["b"], p, kw["px"], scale=sc)
        out.append(type_comp(fill, m))
    return out

def render_cast(t0, t1, kw, ts):
    out = []
    for t in ts:
        img = cast_frame(kw, t, (t - t0) / (t1 - t0))
        if "word" in kw: img = stamp(img, kw["word"], t - kw["wt"], "mustard")
        if "fade" in kw and t > kw["fade"]: img = img * max(0.0, 1 - (t - kw["fade"]) / (DUR - kw["fade"]))
        out.append(img)
    return out

def render_relay(t0, t1, kw, ts):
    d = t1 - t0
    bands = [Clip(k, s, d + 1.0, g=g, ink=ink or "mustard") for k, s, g, ink in kw["src"]]
    def src(t):
        tl = t - t0
        if len(bands) == 1:
            return mosaic(bands[0].graded(tl, 1.10), STEP)
        bw = W // 3; o = np.zeros((H, W, 3), np.float32)
        for j, b in enumerate(bands):
            f = b.graded(tl, 1.0, 0.5 + (j - 1) * 0.12, 0.5)
            o[:, j * bw:(j + 1) * bw] = f[:, (W - bw) // 2:(W - bw) // 2 + bw]
        o[:, 3 * bw:] = o[:, 3 * bw - 1:3 * bw]
        return mosaic(o, STEP)
    mode = kw["mode"]
    base_clip = Clip(kw["base"][0], kw["base"][1], d + 0.5) if "base" in kw else None
    reveal = Clip(kw["reveal"][0], kw["reveal"][1], d + 0.5) if "reveal" in kw else None
    target = None
    if mode == "image":
        tg = kw["target"]
        if tg[0] == "meat":
            meat = Clip(tg[1], tg[2], 0.2).graded(0, 1.6, 0.4, 0.45)
            target = meat
        else:
            target = Clip(tg[0], tg[1], 0.2).graded(0, kw.get("zt", 1.10), *kw.get("ft", (0.5, 0.5)))
    R = Relay(src, t0 + kw.get("hold", 0.04), kw["t1"], mode=mode, target=target, region=kw.get("region"), drain=kw.get("drain", (640, 650)),
              fly=kw.get("fly", (0.45, 0.75)), order=kw.get("order", "near"), focus=kw.get("focus"))
    ghost = mosaic(reveal.graded(0.0, kw.get("zt", 1.10), *kw.get("ft", (0.5, 0.5))), STEP) if reveal is not None else None
    out = []
    for t in ts:
        tl = t - t0
        if base_clip is not None:
            # the real archival plate under the relay: frozen while the meal is built, plays again once it is taken
            bt = 0.0 if t < kw.get("take", 1e9) else (t - kw["take"]) * 0.8
            base = base_clip.graded(bt, 1.05 + 0.02 * tl, 0.5, 0.6)
        elif mode == "drain":
            base = empty_grid(t) * 0.8 + np.asarray(INK["teal"], np.float32) * 0.08
        else:
            base = empty_grid(t)
        if ghost is not None:      # the target is already there, faint, under the flying blocks: forming, not noise
            base = base * 0.35 + ghost * 0.65
        img = R.frame(t, base, take=kw.get("take"))
        if ghost is not None and t <= kw["t1"]:
            gk = 0.22 + 0.38 * ease((t - t0) / (kw["t1"] - t0 + 1e-6))
            img = img * (1 - gk) + ghost * gk
        if reveal is not None and t > kw["t1"]:        # the landed mosaic comes alive as the real target picture
            k = ease((t - kw["t1"]) / 0.35)
            rv = reveal.graded(t - kw["t1"], kw.get("zt", 1.10) + 0.03 * (t - kw["t1"]), *kw.get("ft", (0.5, 0.5)))
            img = img * (1 - k) + mosaic(rv, max(3, int(STEP * (1 - k) + 2))) * k
        if mode == "away" and t > kw["t1"] - 0.2:
            img = img * max(0.25, 1 - (t - kw["t1"] + 0.2) / 0.6)
        out.append(img)
    return out

RENDER = dict(clip=render_clip, type=render_type, cast=render_cast, relay=render_relay)

# ------------------------------------------------------------------ post (one film stock for everything)
GRAIN = [cv2.GaussianBlur(np.random.default_rng(300 + i).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.9) for i in range(8)]
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.30 * (((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2) ** 1.4)[..., None]

def post(img, t, i):
    f = img.astype(np.float32)
    acc = sum(math.exp(-(t - a) / 0.09) for a in ACCENTS if 0 <= t - a < 0.4)
    f = f * (1 + 0.14 * acc) + 8 * acc
    hl = cv2.GaussianBlur(np.clip(f - 200, 0, 255), (0, 0), 9)                      # Kodachrome halation
    f = f + hl * np.array([0.35, 0.18, 0.08], np.float32)
    f = f * VIG + GRAIN[i % 8][..., None] * 4.0
    dx, dy = 0.9 * math.sin(i * 1.7), 0.7 * math.sin(i * 2.3 + 1)
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(np.clip(f, 0, 255).astype(np.uint8), M, (W, H), borderMode=cv2.BORDER_REFLECT)

def shot_job(args):
    j, i0, i1 = args
    t0, kind, kw, t1 = SHOTS[j]
    ts = [i / FPS for i in range(i0, i1)]
    try:
        fr = RENDER[kind](t0, t1, kw, ts)
    except Exception as e:
        import traceback; traceback.print_exc()
        raise RuntimeError(f"shot {j} {kind} {t0}: {e}")
    return [post(f, t, i) for f, t, i in zip(fr, ts, range(i0, i1))]

def jobs(fa, fb):
    out = []
    for j, (t0, kind, kw, t1) in enumerate(SHOTS):
        i0, i1 = max(fa, int(round(t0 * FPS))), min(fb, int(round(t1 * FPS)))
        if i1 > i0: out.append((j, i0, i1))
    return out

def write(path, fa, fb):
    from multiprocessing import Pool
    t_a, t_b = fa / FPS, fb / FPS
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-ss", f"{t_a:.4f}", "-t", f"{t_b - t_a:.4f}", "-i", f"{ROOT}/.masters/11.ogg",
                          "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    n = 0
    with Pool(4) as pool:
        for fr in pool.imap(shot_job, jobs(fa, fb)):
            for f in fr: p.stdin.write(np.ascontiguousarray(f).tobytes()); n += 1
            print(f"\rframes {n}/{fb - fa}", end="", flush=True)
    p.stdin.close(); p.wait(); print()

def cuts():
    for j, (t0, kind, kw, t1) in enumerate(SHOTS):
        src = kw.get("k") or kw.get("c") or (",".join(s[0] for s in kw["src"]) if "src" in kw else kw.get("a"))
        print(f"{j:3d} {t0:8.3f} {t1 - t0:5.2f}s {kind:6s} {src}")

def strip(path):
    tmp = f"{OUT}/strip"; os.makedirs(tmp, exist_ok=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", "fps=1,scale=192:108", f"{tmp}/s%04d.png"])
    fs = sorted(os.listdir(tmp)); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    cols, per = 12, 84
    for part in range(0, len(fs), per):
        chunk = fs[part:part + per]; rows = (len(chunk) + cols - 1) // cols
        im = Image.new("RGB", (cols * 194, rows * 122), (0, 0, 0)); d = ImageDraw.Draw(im)
        for k, fn in enumerate(chunk):
            x, y = (k % cols) * 194, (k // cols) * 122
            im.paste(Image.open(f"{tmp}/{fn}"), (x, y)); d.text((x + 2, y + 109), f"{part + k}s", font=f, fill=(255, 220, 120))
        name = "final-strip.jpg" if part == 0 else f"final-strip-{part // per + 1}.jpg"
        im.save(f"{FINAL}/{name}", quality=80)
    for fn in fs: os.remove(f"{tmp}/{fn}")
    os.rmdir(tmp)

def ledger():
    uses = {}
    for j, (t0, kind, kw, t1) in enumerate(SHOTS):
        items = []
        if kind == "clip": items.append((kw["k"], kw["s"], t1 - t0))
        if kind == "type":
            for jj, (tf, k, s, z) in enumerate(kw["fill"]):
                te = kw["fill"][jj + 1][0] if jj + 1 < len(kw["fill"]) else t1
                if not k.startswith("cast:"): items.append((k, s, te - tf))
        if kind == "relay":
            for k, s, g, ink in kw["src"]: items.append((k, s, t1 - t0))
            for key in ("reveal", "base"):
                if key in kw: items.append((kw[key][0], kw[key][1], t1 - t0))
            tg = kw.get("target")
            if tg: items.append((tg[1], tg[2], 0.05) if tg[0] == "meat" else (tg[0], tg[1], 0.05))
        for k, s, d in items:
            uses.setdefault(k, []).append(dict(song_in=round(t0, 3), song_out=round(t1, 3), clip_in_s=round(s, 2),
                                               clip_out_s=round(s + d, 2), shot=j, kind=kind))
    rows = []
    for k, us in uses.items():
        m = S.meta(k); w, h, dur = S.probe(k)
        rows.append(dict(id=m["id"], id8=k, url=m["url"], source_page=m.get("page"), title=m["title"], year=m.get("year"),
                         parent_clip_in_s=m.get("clip_in"), resolution=f"{w}x{h}", from_library=m["lib"],
                         library_check=m.get("checked"), rights="unverified - clear per use", uses=us,
                         note="in/out are seconds inside the clip mp4; add parent_clip_in_s for the time in the parent film"))
    rows.sort(key=lambda r: r["uses"][0]["song_in"])
    json.dump(dict(film="11 The Oracle's Empty Plate", clips=len(rows), sources=rows), open(f"{FINAL}/source-ledger.json", "w"), indent=1)
    print(len(rows), "clips")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "render"
    if cmd == "cuts": cuts()
    elif cmd == "still":
        for a in sys.argv[2:]:
            i = int(round(float(a) * FPS))
            for j, i0, i1 in jobs(i, i + 1):
                Image.fromarray(shot_job((j, i0, i1))[0]).save(f"{OUT}/still-{a}.jpg", quality=88)
    elif cmd == "render":
        if len(sys.argv) > 3:
            fa, fb = int(round(float(sys.argv[2]) * FPS)), int(round(float(sys.argv[3]) * FPS))
            write(f"{OUT}/preview.mp4", fa, fb)
        else:
            write(f"{OUT}/final.mp4", 0, NF)
    elif cmd == "strip": strip(sys.argv[2] if len(sys.argv) > 2 else f"{OUT}/final.mp4")
    elif cmd == "ledger": ledger()
