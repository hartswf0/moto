"""cast.py -- the recurring animated cast of THE ACCOUNTABILITY SINK, drawn in code.

One geometry, many media.  Every character is a pure function

    parts = frog(t=0.0, heat=0.2, blink=None, ...)      # -> list[Part], in character units

and one renderer turns parts into pixels in any medium:

    cv = Canvas(1920, 1080, bg=bg_paper(1920, 1080, "cutout"))
    render(cv, parts, style="cutout", view=fit(FROG_BOX, 1920, 1080), t=t)
    cv.image().save("frame.png")

styles:  "cutout"     Bass / Reiniger paper: scissor-jittered edges, layered drop shadows,
                      paper grain + fibre, lit cut rims
         "line"       bold brush-ink caricature: tapered variable-width outline that boils at
                      12 fps over a slightly mis-registered watercolour wash
         "silhouette" one black shape (union of parts), cut-lace holes of light, warm rim light
         "glass"      leaded light: glass panes with Voronoi cames, light-table luminance, bloom

Craft: every shape is rasterised at SS x supersampling (cv2 subpixel fill) and area-averaged
down, so edges are clean at 1920x1080; grain and fibre are fixed per canvas so paper does not
crawl, while 'line' boils on purpose.

Rules from FINAL-BRIEF.md honoured here: the Oracle is a drawn, emblematic caricature
(cues only: glasses, brows, hair wisps, smile, can, bag, paper, ukulele, house) -- never a
photoreal likeness; no text is put in his mouth.  Brand objects are generic-coloured props,
no logos are reproduced.
"""
import math, hashlib, functools
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

SS = 4                       # supersampling factor for every polygon / stroke
TAU = 2 * math.pi
FONTS = {
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "mono": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
}

# =====================================================================================
# geometry helpers (character units; y grows downward)
# =====================================================================================

def A(p):
    return np.asarray(p, np.float64).reshape(-1, 2)

def ellipse(cx, cy, rx, ry=None, rot=0.0, a0=0.0, a1=TAU, n=None):
    ry = rx if ry is None else ry
    full = abs(a1 - a0) >= TAU - 1e-9
    n = n or max(28, int(abs(a1 - a0) / TAU * 120))
    a = np.linspace(a0, a1, n, endpoint=not full)
    x, y = rx * np.cos(a), ry * np.sin(a)
    c, s = math.cos(rot), math.sin(rot)
    return np.stack([cx + c * x - s * y, cy + s * x + c * y], 1)

def bez(p0, p1, p2, p3, n=24):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.asarray, (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

def path(d, n=22):
    """Tiny absolute SVG-path subset: M L H V C S Q Z.  Returns one Nx2 array (first subpath)
    or, if several M's, the list of subpaths."""
    import re
    tok = re.findall(r"[MLHVCSQZ]|-?\d*\.?\d+(?:e-?\d+)?", d)
    subs, cur, i, cmd, last_c = [], [], 0, None, None
    def num():
        nonlocal i
        v = float(tok[i]); i += 1; return v
    while i < len(tok):
        if tok[i] in "MLHVCSQZ":
            cmd = tok[i]; i += 1
            if cmd == "Z":
                if cur: subs.append(A(cur)); cur = []
                continue
        if cmd == "M":
            if cur: subs.append(A(cur))
            cur = [(num(), num())]; cmd = "L"; last_c = None
        elif cmd == "L":
            cur.append((num(), num())); last_c = None
        elif cmd == "H":
            cur.append((num(), cur[-1][1])); last_c = None
        elif cmd == "V":
            cur.append((cur[-1][0], num())); last_c = None
        elif cmd == "C":
            p1, p2, p3 = (num(), num()), (num(), num()), (num(), num())
            cur += [tuple(q) for q in bez(cur[-1], p1, p2, p3, n)[1:]]; last_c = p2
        elif cmd == "S":
            p0 = cur[-1]
            p1 = (2 * p0[0] - last_c[0], 2 * p0[1] - last_c[1]) if last_c else p0
            p2, p3 = (num(), num()), (num(), num())
            cur += [tuple(q) for q in bez(p0, p1, p2, p3, n)[1:]]; last_c = p2
        elif cmd == "Q":
            p1, p2 = (num(), num()), (num(), num())
            p0 = cur[-1]
            c1 = (p0[0] + 2 / 3 * (p1[0] - p0[0]), p0[1] + 2 / 3 * (p1[1] - p0[1]))
            c2 = (p2[0] + 2 / 3 * (p1[0] - p2[0]), p2[1] + 2 / 3 * (p1[1] - p2[1]))
            cur += [tuple(q) for q in bez(p0, c1, c2, p2, n)[1:]]; last_c = None
    if cur: subs.append(A(cur))
    return subs[0] if len(subs) == 1 else subs

def rrect(x0, y0, x1, y1, r, n=10):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    out = []
    for cx, cy, a in ((x1 - r, y0 + r, -TAU / 4), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, TAU / 4),
                      (x0 + r, y0 + r, TAU / 2)):
        out.append(ellipse(cx, cy, r, r, a0=a, a1=a + TAU / 4, n=n))
    return np.concatenate(out)

def superellipse(cx, cy, rx, ry, p=3.0, n=120, rot=0.0):
    a = np.linspace(0, TAU, n, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    x = rx * np.sign(c) * np.abs(c) ** (2 / p); y = ry * np.sign(s) * np.abs(s) ** (2 / p)
    cr, sr = math.cos(rot), math.sin(rot)
    return np.stack([cx + cr * x - sr * y, cy + sr * x + cr * y], 1)

def T(p, tx=0.0, ty=0.0, s=1.0, rot=0.0, pivot=(0.0, 0.0), sx=1.0, sy=1.0):
    """scale (s*sx, s*sy) and rotate about pivot, then translate."""
    if isinstance(p, list): return [T(q, tx, ty, s, rot, pivot, sx, sy) for q in p]
    p = A(p) - pivot
    p = p * (s * sx, s * sy)
    c, sn = math.cos(rot), math.sin(rot)
    p = np.stack([c * p[:, 0] - sn * p[:, 1], sn * p[:, 0] + c * p[:, 1]], 1)
    return p + pivot + (tx, ty)

def mirror(p, cx=500.0):
    if isinstance(p, list): return [mirror(q, cx) for q in p]
    q = A(p).copy(); q[:, 0] = 2 * cx - q[:, 0]; return q[::-1]

def lerp(a, b, k):
    return a + (b - a) * k

def smoothstep(e0, e1, x):
    x = min(1.0, max(0.0, (x - e0) / (e1 - e0)));  return x * x * (3 - 2 * x)

def resample(p, step, closed=True):
    p = A(p)
    q = np.vstack([p, p[:1]]) if closed else p
    seg = np.hypot(*np.diff(q, axis=0).T)
    L = np.concatenate([[0], np.cumsum(seg)])
    if L[-1] < 1e-9: return p
    m = max(4 if closed else 2, int(L[-1] / max(step, 1e-6)))
    s = np.linspace(0, L[-1], m, endpoint=not closed)
    return np.stack([np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1])], 1)

def normals(p, closed=True):
    if closed: d = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    else: d = np.gradient(p, axis=0)
    d /= np.hypot(*d.T)[:, None] + 1e-9
    return np.stack([d[:, 1], -d[:, 0]], 1)

def noise1(n, knots, seed, closed=True):
    """smooth 1-D value noise, n samples, `knots` random knots (periodic if closed)."""
    rng = np.random.default_rng(seed & 0xFFFFFFFF)
    k = max(2, int(knots))
    v = rng.standard_normal(k + (0 if closed else 1))
    x = np.linspace(0, k if closed else k, n, endpoint=not closed)
    i0 = np.floor(x).astype(int); f = x - i0; f = f * f * (3 - 2 * f)
    if closed: a, b = v[i0 % k], v[(i0 + 1) % k]
    else: a, b = v[np.clip(i0, 0, k)], v[np.clip(i0 + 1, 0, k)]
    return a + (b - a) * f

def wobble(p, amp, wavelength, seed, closed=True):
    if amp <= 0: return A(p)
    q = resample(p, wavelength / 7.0, closed)
    if len(q) < 5: return q
    L = len(q) * wavelength / 7.0
    nz = noise1(len(q), max(2, L / wavelength), seed, closed)
    nz += 0.35 * noise1(len(q), max(3, 3 * L / wavelength), seed + 7, closed)
    return q + normals(q, closed) * (amp * nz)[:, None]

def hseed(*a):
    return int(hashlib.md5("|".join(map(str, a)).encode()).hexdigest()[:8], 16)

# =====================================================================================
# parts
# =====================================================================================

class Part:
    """A drawable piece of a character.
    kind  'fill'   geom = polygon or list of polygons (even-odd holes)
          'stroke' geom = polyline; w = width (char units) or (w0, w1) taper, or array per vertex
          'text'   text = [(string, x, y, size, font)] ; mirror flag in tags
    role  palette key, or (role_a, role_b, k) for a mix resolved per style
    tags  'detail' fine line work      'noline' no ink outline (line style)
          'nofill' outline only        'hole'   cuts light through the silhouette
          'nosil'  not part of the silhouette      'glow' additive light
          'flat'   no drop shadow      'cells'  subdivide into glass panes
          'closed' stroke is a loop    'mirror' mirrored text   'soft' feathered edge
    clip  name of an earlier part whose coverage limits this one ('!name' = outside it)
    """
    __slots__ = ("name", "geom", "role", "kind", "w", "alpha", "clip", "tags", "text", "z", "blur")

    def __init__(self, name, geom, role, kind="fill", w=0.0, alpha=1.0, clip=None, tags=(),
                 text=None, z=0.0, blur=0.0):
        self.name, self.geom, self.role, self.kind = name, geom, role, kind
        self.w, self.alpha, self.clip, self.tags = w, alpha, clip, set(tags)
        self.text, self.z, self.blur = text, z, blur

def F(name, geom, role, **kw): return Part(name, geom, role, "fill", **kw)
def S(name, geom, role, w, **kw): return Part(name, geom, role, "stroke", w=w, **kw)
def TX(name, text, role, **kw): return Part(name, None, role, "text", text=text, **kw)

def place(parts, tx=0.0, ty=0.0, s=1.0, rot=0.0, pivot=(0.0, 0.0), prefix=""):
    """Re-position a whole list of parts (used to put a prop in a hand, a cast member in a scene)."""
    out = []
    for p in parts:
        q = Part(prefix + p.name, None, p.role, p.kind, p.w, p.alpha,
                 (("!" + prefix + p.clip[1:]) if p.clip and p.clip.startswith("!") else
                  (prefix + p.clip if p.clip else None)), p.tags, None, p.z, p.blur)
        if p.geom is not None: q.geom = T(p.geom, tx, ty, s, rot, pivot)
        if p.kind == "stroke": q.w = (np.asarray(p.w) * s) if not isinstance(p.w, tuple) else (p.w[0] * s, p.w[1] * s)
        if p.text:
            q.text = []
            for (st, x, y, sz, fn) in p.text:
                (x2, y2), = T(np.array([(x, y)]), tx, ty, s, rot, pivot)
                q.text.append((st, x2, y2, sz * s, fn))
        out.append(q)
    return out

# =====================================================================================
# palettes per medium
# =====================================================================================

def _c(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255

_BASE = {  # cut paper: saturated Bass reds / oxblood / cream / mustard / teal
    "paper": "#efe4cc", "ink": "#1c1613", "shadow": "#000000",
    # oracle
    "skin": "#f0c7a0", "skin_shade": "#d99b78", "cheek": "#e98b78", "hair": "#f6f1e6",
    "hair_shade": "#c9c3b6", "brow": "#4a4038", "frame": "#231a16", "lens": "#cfe3e6",
    "lens_glare": "#ffffff", "eye": "#1c1613", "eye_white": "#fbf6ea", "mouth": "#7a2a22",
    "teeth": "#fbf6ea", "suit": "#2a3140", "suit_shade": "#1b2029", "shirt": "#f7f2e6",
    "tie": "#9e1b24", "tie_dot": "#e8c25a", "nose": "#e8ad86",
    # props
    "can": "#7b1630", "can_dark": "#4d0c1e", "can_metal": "#c9c7c2", "can_hi": "#f2efe8",
    "cherry": "#d11d2c", "leaf": "#3f7a3a", "bag": "#b88a55", "bag_dark": "#8a6238",
    "arch": "#f2b705", "bag_red": "#c8102e", "newsprint": "#e9e3d3", "news_ink": "#5b5650",
    "uke": "#c8843c", "uke_dark": "#7a4620", "uke_hole": "#2b1a10", "string": "#f4ecd8",
    "wood": "#8a5a32", "wood_dark": "#5c3a1e", "wood_hi": "#b98552", "cushion": "#8f2b2b",
    # frog / pot
    "frog": "#6dab3c", "frog_dark": "#3f7a2a", "frog_belly": "#e6e2a0", "frog_hot": "#e4573a", "frog_warm": "#d9c234", "frog_warm_dark": "#9a8420",
    "frog_hot_dark": "#a8342a", "iris": "#e6b330", "pupil": "#14110f", "glint": "#ffffff",
    "blush": "#f08a7a", "pot": "#2f6f8f", "pot_shade": "#1f4d66", "pot_rim": "#dfe6e4",
    "pot_in": "#173a4c", "handle": "#1c1613", "water": "#8fc6d6", "water_hi": "#e8f6f8",
    "water_deep": "#4f93ad", "steam": "#ffffff", "bubble": "#e8f6f8", "flame": "#2f7fe0",
    "flame_core": "#ffd24a", "burner": "#2a2522", "sweat": "#bfe6f2", "glass_pot": "#cfe8ee",
    # camel
    "camel": "#c99a5b", "camel_dark": "#9a6c38", "camel_light": "#e5c28c", "load": "#9e1b24",
    "load2": "#e8c25a", "rope": "#5c3a1e", "needle": "#bcc3c6", "needle_dark": "#6c7477",
    # house
    "wall": "#e9d9b8", "wall_side": "#c9b28a", "roof": "#7a2f2a", "roof_dark": "#55201d",
    "trim": "#f7f2e6", "door": "#2f4a3a", "window": "#2a3140", "window_lit": "#ffcf5a",
    "chimney": "#8a3b2c", "smoke": "#d8d2c4", "tree": "#3f6b35", "tree_dark": "#2b4d26",
    "trunk": "#5c3a1e", "lawn": "#6f9a45", "step": "#b9ab92",
    # coins / hand
    "coin": "#b06a33", "coin_dark": "#6f3d1a", "coin_hi": "#e0a26a", "patina": "#5f8f7a",
    "hand": "#e7b48f", "hand_shade": "#c48a66", "sleeve": "#3b3a52", "shawl": "#9a5a48", "shawl_stripe": "#d9b77a",
    # sink
    "steel": "#b9c1c4", "steel_dark": "#7d878b", "steel_hi": "#eef2f2", "drain": "#2a2f33",
    "swirl": "#e8f6f8", "counter": "#d9cbb0", "counter_dark": "#a8977a", "tap": "#c9cfd1",
    "pipe": "#8a9599",
    # silhouette scene
    "wall_dark": "#3a2a2e", "distant": "#b0603e",
    "sil_bg": "#f2c879", "sil_bg2": "#c4572e", "rim": "#ffd99a", "window_sky": "#f6d58f",
}

PAL = {
    "cutout": dict(_BASE),
    "line": dict(_BASE, **{  # lighter watercolour washes under ink
        "paper": "#f4eedf", "skin": "#f6d9bd", "hair": "#ffffff", "suit": "#5a6478",
        "suit_shade": "#46506a", "frog": "#a6cf7d", "frog_dark": "#7fae55", "pot": "#87b6c9",
        "pot_shade": "#6a9bb0", "pot_in": "#4c7d92", "water": "#bfe1ea", "camel": "#e2c08e",
        "camel_dark": "#c9a26e", "wall": "#f3e6c9", "roof": "#c2665c", "tie": "#c8404a",
        "can": "#a8344f", "lens": "#e8f2f2", "brow": "#8a8078", "frame": "#3a302a",
    }),
    "glass": dict(_BASE, **{  # saturated, light-table bright
        "paper": "#0d0b0a", "ink": "#1d1a18", "skin": "#f2b77e", "hair": "#e8f0f6",
        "suit": "#20387a", "frog": "#5fcf3a", "frog_dark": "#2e8a2a", "frog_belly": "#f2ea7a",
        "pot": "#1f6fb0", "pot_shade": "#164e80", "water": "#4fc3e6", "water_hi": "#c8f4ff",
        "camel": "#e8a23c", "wall": "#f0d890", "roof": "#c0281f", "lens": "#9fe0f0",
        "frame": "#3a2a20", "brow": "#6a5a4a", "can": "#b0123a", "steam": "#e0f4ff",
        "coin": "#d97a28", "steel": "#9fb8c8", "tie": "#d01828", "suit_shade": "#162a5c",
    }),
    "silhouette": dict(_BASE, **{"ink": "#120d0b"}),
}
LINE_INK = "#17120f"

def resolve(role, pal):
    if role is None: return None
    if isinstance(role, tuple) and len(role) == 3 and isinstance(role[2], (int, float)):
        a, b, k = role
        return lerp(resolve(a, pal), resolve(b, pal), float(k))
    if isinstance(role, np.ndarray): return role.astype(np.float32)
    if isinstance(role, str) and role.startswith("#"): return _c(role)
    return _c(pal.get(role, "#ff00ff"))

# =====================================================================================
# textures (fixed per canvas size -> paper does not crawl)
# =====================================================================================

@functools.lru_cache(8)
def grain(h, w, seed=11):
    rng = np.random.default_rng(seed)
    g = np.zeros((h, w), np.float32)
    for sc, amp in ((2, 0.45), (6, 0.35), (24, 0.35), (90, 0.25)):
        small = rng.standard_normal((max(2, h // sc + 2), max(2, w // sc + 2))).astype(np.float32)
        g += amp * cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)[:h, :w]
    # fibres: short bright/dark hairs
    fib = np.zeros((h, w), np.float32)
    n = int(h * w / 1800)
    xs, ys = rng.integers(0, w, n), rng.integers(0, h, n)
    ang = rng.uniform(0, math.pi, n); ln = rng.uniform(4, 16, n) * (h / 1080 + 0.3)
    for x, y, a, l, v in zip(xs, ys, ang, ln, rng.choice([-1.0, 1.0], n)):
        cv2.line(fib, (int(x), int(y)), (int(x + l * math.cos(a)), int(y + l * math.sin(a))), float(v), 1, cv2.LINE_AA)
    g += 0.55 * cv2.GaussianBlur(fib, (0, 0), 0.6)
    return (g / (g.std() + 1e-6)).astype(np.float32)

@functools.lru_cache(8)
def lightfield(h, w, seed=3):
    """slow luminance variation for glass (light table unevenness)."""
    rng = np.random.default_rng(seed)
    small = rng.standard_normal((6, 10)).astype(np.float32)
    g = cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)
    st = cv2.resize(rng.standard_normal((1, 64)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    return (0.6 * g / (g.std() + 1e-6) + 0.25 * st).astype(np.float32)

# =====================================================================================
# raster primitives
# =====================================================================================

class Mask:
    __slots__ = ("m", "x0", "y0")
    def __init__(self, m, x0, y0): self.m, self.x0, self.y0 = m, x0, y0
    def crop(self, x0, y0, w, h):
        out = np.zeros((h, w), np.float32)
        if self.m is None: return out
        ax0, ay0 = max(x0, self.x0), max(y0, self.y0)
        ax1, ay1 = min(x0 + w, self.x0 + self.m.shape[1]), min(y0 + h, self.y0 + self.m.shape[0])
        if ax1 > ax0 and ay1 > ay0:
            out[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0] = self.m[ay0 - self.y0:ay1 - self.y0, ax0 - self.x0:ax1 - self.x0]
        return out
    @property
    def empty(self): return self.m is None

EMPTY = Mask(None, 0, 0)

def _bbox(pts_list, W, H, pad):
    allp = np.concatenate(pts_list)
    x0 = max(0, int(math.floor(allp[:, 0].min())) - pad); y0 = max(0, int(math.floor(allp[:, 1].min())) - pad)
    x1 = min(W, int(math.ceil(allp[:, 0].max())) + pad); y1 = min(H, int(math.ceil(allp[:, 1].max())) + pad)
    return x0, y0, x1, y1

def raster_fill(polys, W, H, pad=2):
    polys = [A(p) for p in polys if len(p) >= 3]
    if not polys: return EMPTY
    x0, y0, x1, y1 = _bbox(polys, W, H, pad)
    if x1 <= x0 or y1 <= y0: return EMPTY
    buf = np.zeros(((y1 - y0) * SS, (x1 - x0) * SS), np.uint8)
    cv2.fillPoly(buf, [np.round((p - (x0, y0)) * SS * 16).astype(np.int32) for p in polys], 255, cv2.LINE_8, 4)
    m = cv2.resize(buf, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return Mask(m, x0, y0)

def raster_stroke(pts, widths, W, H, closed=False, caps=True):
    pts = A(pts)
    if len(pts) < 2: return EMPTY
    widths = np.broadcast_to(np.asarray(widths, np.float64), (len(pts),)).copy()
    pad = int(widths.max()) + 3
    x0, y0, x1, y1 = _bbox([pts], W, H, pad)
    if x1 <= x0 or y1 <= y0: return EMPTY
    buf = np.zeros(((y1 - y0) * SS, (x1 - x0) * SS), np.uint8)
    P = (pts - (x0, y0)) * SS
    wS = widths * SS / 2
    idx = list(range(len(P) - 1)) + ([len(P) - 1] if closed else [])
    quads = []
    for i in idx:
        j = (i + 1) % len(P)
        d = P[j] - P[i]; L = math.hypot(*d)
        if L < 1e-6: continue
        n = np.array([-d[1], d[0]]) / L
        quads.append(np.array([P[i] + n * wS[i], P[j] + n * wS[j], P[j] - n * wS[j], P[i] - n * wS[i]]))
    if quads:
        cv2.fillPoly(buf, [np.round(q * 16).astype(np.int32) for q in quads], 255, cv2.LINE_8, 4)
    rng_idx = range(len(P)) if (closed or caps) else range(1, len(P) - 1)
    for i in rng_idx:
        r = wS[i]
        if r * 16 >= 1:
            cv2.circle(buf, (int(round(P[i][0] * 16)), int(round(P[i][1] * 16))), int(round(r * 16)), 255, -1, cv2.LINE_8, 4)
    m = cv2.resize(buf, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return Mask(m, x0, y0)

def raster_text(items, W, H):
    """items: [(string, x_px, y_px, size_px, font)] -> Mask (centered text)."""
    if not items: return EMPTY
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for st, x, y, sz, fn in items:
        f = ImageFont.truetype(FONTS.get(fn, fn), max(4, int(sz)))
        d.text((x, y), st, font=f, fill=255, anchor="mm")
    m = np.asarray(im, np.float32) / 255
    ys, xs = np.nonzero(m > 0)
    if len(xs) == 0: return EMPTY
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    return Mask(m[y0:y1, x0:x1].copy(), int(x0), int(y0))

def mask_contours(mk, smooth=1.2):
    """outline polygons (px) of a coverage mask -- lets a stroke-drawn limb get ink / lead."""
    if mk.empty: return []
    m = (mk.m > 0.5).astype(np.uint8)
    up = cv2.resize(m * 255, (m.shape[1] * 2, m.shape[0] * 2), interpolation=cv2.INTER_LINEAR)
    cs, _ = cv2.findContours((up > 127).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in cs:
        c = c[:, 0, :].astype(np.float64) / 2 + (mk.x0, mk.y0)
        if len(c) < 8: continue
        k = max(3, int(len(c) / 60))
        ker = np.ones(k) / k
        c = np.stack([np.convolve(np.r_[c[-k:, i], c[:, i], c[:k, i]], ker, "same")[k:-k] for i in range(2)], 1)
        out.append(c)
    return out

def blur(m, sigma):
    if sigma <= 0.3: return m
    return cv2.GaussianBlur(m, (0, 0), sigma)

# =====================================================================================
# canvas + compositing
# =====================================================================================

class Canvas:
    def __init__(self, w, h, bg=None):
        self.W, self.H = w, h
        if bg is None: self.rgb = np.zeros((h, w, 3), np.float32)
        elif isinstance(bg, np.ndarray): self.rgb = bg.astype(np.float32).copy() if bg.dtype != np.uint8 else bg.astype(np.float32) / 255
        else: self.rgb = np.ones((h, w, 3), np.float32) * resolve(bg, PAL["cutout"])
        self.alpha = np.zeros((h, w), np.float32)

    def region(self, mk, pad=0):
        h, w = mk.m.shape
        if mk.x0 < 0 or mk.y0 < 0 or mk.x0 + w > self.W or mk.y0 + h > self.H:
            raise ValueError("mask outside canvas")
        return slice(mk.y0, mk.y0 + h), slice(mk.x0, mk.x0 + w)

    def over(self, mk, col, a=1.0):
        mk = clip_to_canvas(mk, self.W, self.H) if not isinstance(col, np.ndarray) or col.ndim == 1 else mk
        if mk.empty: return
        ys, xs = self.region(mk)
        m = mk.m * a
        reg = self.rgb[ys, xs]
        col = np.asarray(col, np.float32)
        if col.ndim == 1: col = col[None, None, :]
        reg += (col - reg) * m[..., None]
        self.alpha[ys, xs] += m * (1 - self.alpha[ys, xs])

    def add(self, mk, col, a=1.0):
        if np.asarray(col).ndim == 1: mk = clip_to_canvas(mk, self.W, self.H)
        if mk.empty: return
        ys, xs = self.region(mk)
        self.rgb[ys, xs] += np.asarray(col, np.float32)[None, None, :] * (mk.m * a)[..., None] if np.asarray(col).ndim == 1 else col * (mk.m * a)[..., None]

    def mul(self, mk, k):
        """darken: rgb *= 1 - k*m"""
        mk = clip_to_canvas(mk, self.W, self.H)
        if mk.empty: return
        ys, xs = self.region(mk)
        self.rgb[ys, xs] *= (1 - k * mk.m)[..., None]

    def image(self):
        return Image.fromarray(self.array())

    def array(self):
        return (np.clip(self.rgb, 0, 1) * 255 + 0.5).astype(np.uint8)

def shift_mask(mk, dx, dy, sigma=0.0, W=None, H=None):
    """shifted (and blurred) copy, grown by a pad so blur does not clip."""
    if mk.empty: return mk
    pad = int(3 * sigma + abs(dx) + abs(dy)) + 2
    m = np.pad(mk.m, pad)
    m = blur(m, sigma)
    out = Mask(m, mk.x0 - pad + int(round(dx)), mk.y0 - pad + int(round(dy)))
    if W is not None: out = clip_to_canvas(out, W, H)
    return out

def clip_to_canvas(mk, W, H):
    if mk.empty: return mk
    x0, y0 = max(0, mk.x0), max(0, mk.y0)
    x1, y1 = min(W, mk.x0 + mk.m.shape[1]), min(H, mk.y0 + mk.m.shape[0])
    if x1 <= x0 or y1 <= y0: return EMPTY
    return Mask(mk.m[y0 - mk.y0:y1 - mk.y0, x0 - mk.x0:x1 - mk.x0], x0, y0)

def mask_mul(mk, other, invert=False):
    if mk.empty: return mk
    o = other.crop(mk.x0, mk.y0, mk.m.shape[1], mk.m.shape[0])
    return Mask(mk.m * ((1 - o) if invert else o), mk.x0, mk.y0)

def mask_union(a, b):
    if a.empty: return b
    if b.empty: return a
    x0, y0 = min(a.x0, b.x0), min(a.y0, b.y0)
    x1 = max(a.x0 + a.m.shape[1], b.x0 + b.m.shape[1]); y1 = max(a.y0 + a.m.shape[0], b.y0 + b.m.shape[0])
    return Mask(np.maximum(a.crop(x0, y0, x1 - x0, y1 - y0), b.crop(x0, y0, x1 - x0, y1 - y0)), x0, y0)

# =====================================================================================
# the renderer
# =====================================================================================

def fit(box, W, H, margin=0.06, anchor=(0.5, 0.5)):
    """view (s, tx, ty) that fits char-unit box (x0,y0,x1,y1) into a W x H frame."""
    x0, y0, x1, y1 = box
    s = min(W * (1 - 2 * margin) / (x1 - x0), H * (1 - 2 * margin) / (y1 - y0))
    tx = W * anchor[0] - s * (x0 + x1) / 2; ty = H * anchor[1] - s * (y0 + y1) / 2
    return (s, tx, ty)

def _px(geom, view):
    s, tx, ty = view
    if isinstance(geom, list): return [A(g) * s + (tx, ty) for g in geom]
    return [A(geom) * s + (tx, ty)]

def _widths(p, n):
    w = p.w
    if isinstance(w, tuple):
        if len(w) == 2: return np.linspace(w[0], w[1], n)
        if len(w) == 3:  # (w0, wmax, w1): swell in the middle
            x = np.linspace(0, 1, n); return np.where(x < 0.5, lerp(w[0], w[1], np.sin(x * math.pi)), lerp(w[2], w[1], np.sin(x * math.pi)))
    w = np.asarray(w, np.float64)
    return np.broadcast_to(w, (n,)) if w.ndim == 0 else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)

def render(cv, parts, style="cutout", view=(1.0, 0.0, 0.0), t=0.0, pal=None, seed=0, opts=None):
    """Draw parts onto Canvas cv in a medium.  opts: dict of style knobs (see STYLE_DEFAULTS)."""
    o = dict(STYLE_DEFAULTS.get(style, {})); o.update(opts or {})
    P = dict(PAL[style if style in PAL else "cutout"]); P.update(pal or {})
    W, H = cv.W, cv.H
    s = view[0]
    masks = {}
    parts = sorted(parts, key=lambda p: p.z)  # stable: list order within equal z
    boil = int(t * o.get("boil_fps", 12)) if style == "line" else 0
    sil = EMPTY
    late = []

    for p in parts:
        hs = hseed(p.name, seed)
        # ---------- coverage ----------
        if p.kind == "text":
            items = [(st, x * s + view[1], y * s + view[2], sz * s, fn) for (st, x, y, sz, fn) in p.text]
            mk = raster_text(items, W, H)
            if "mirror" in p.tags and not mk.empty: mk = Mask(mk.m[:, ::-1].copy(), mk.x0, mk.y0)
            polys = None
        elif p.kind == "fill":
            polys = _px(p.geom, view)
            if style == "cutout" and "smooth" not in p.tags:
                amp = o["jitter"] * s * (0.5 if "detail" in p.tags else 1.0)
                polys = [wobble(q, amp, o["jitter_len"] * s, hs + i) for i, q in enumerate(polys)]
            elif style == "line" and "noline" not in p.tags:
                pass
            mk = raster_fill(polys, W, H)
        else:  # stroke
            polys = _px(p.geom, view)
            pts = polys[0]
            closed = "closed" in p.tags
            wpx = _widths(p, len(pts)) * s
            if style == "line":
                pts2 = wobble(pts, o["boil"] * s, o["jitter_len"] * s, hs + boil * 7919, closed) if o["boil"] > 0 else pts
                wpx = np.interp(np.linspace(0, 1, len(pts2)), np.linspace(0, 1, len(wpx)), wpx)
                wpx = wpx * (1 + 0.18 * noise1(len(pts2), 4, hs + boil, closed))
                pts = pts2
            elif style == "cutout" and "smooth" not in p.tags:
                pts2 = wobble(pts, o["jitter"] * s * 0.4, o["jitter_len"] * s, hs, closed)
                wpx = np.interp(np.linspace(0, 1, len(pts2)), np.linspace(0, 1, len(wpx)), wpx); pts = pts2
            mk = raster_stroke(pts, np.maximum(wpx, 0.0), W, H, closed=closed)
        if p.blur > 0 and not mk.empty:
            mk = shift_mask(mk, 0, 0, p.blur * s, W, H)
        if p.clip and not mk.empty:
            inv = p.clip.startswith("!"); key = p.clip.lstrip("!")
            mk = mask_mul(mk, masks.get(key, EMPTY), invert=inv)
        masks[p.name] = mk
        if mk.empty: continue
        col = resolve(p.role, P)
        if col is None: continue
        body_stroke = (p.kind == "stroke" and p.role != "ink" and "detail" not in p.tags
                       and "keepcolor" not in p.tags and style in ("line", "glass"))
        if body_stroke:  # a limb drawn as a stroke: give it a wash and an outline like any shape
            polys = mask_contours(mk)
            p = Part(p.name, None, p.role, "fill", alpha=p.alpha, tags=p.tags, z=p.z)

        # ---------- media ----------
        if style == "silhouette":
            if "nosil" in p.tags:
                if "silshow" in p.tags:
                    _sil_flush(cv, sil, o, P, s); sil = EMPTY
                    (cv.add if "glow" in p.tags else cv.over)(mk, col, p.alpha)
                elif "glow" in p.tags or "keepcolor" in p.tags:
                    late.append((mk, col, p.alpha, "glow" in p.tags))
                continue
            if "hole" in p.tags or "silhole" in p.tags: sil = mask_mul(sil, mk, invert=True)
            else: sil = mask_union(sil, Mask(mk.m * min(1.0, p.alpha * 1.0) if p.alpha < 0.999 else mk.m, mk.x0, mk.y0)) if p.alpha >= o.get("sil_alpha_min", 0.5) else sil
            continue

        if "glow" in p.tags:
            if style == "glass":
                cv.over(mk, col, p.alpha); cv.add(shift_mask(mk, 0, 0, 6 * s + 2, W, H), col, 0.35 * p.alpha)
            else:
                cv.add(mk, col, p.alpha) if style != "cutout" else cv.over(mk, _paper_tex(col, mk, hs, o), p.alpha)
            continue

        if style == "cutout":
            if "flat" not in p.tags and p.alpha > 0.5:
                d = o["shadow"] * s * (0.45 if p.kind != "fill" or "detail" in p.tags else 1.0)
                cv.mul(shift_mask(mk, d * 0.7, d, max(0.6, d * 0.6), W, H), o["shadow_k"] * p.alpha)
            cv.over(mk, _paper_tex(col, mk, hs, o), p.alpha)
            if "flat" not in p.tags and p.alpha > 0.5 and p.kind == "fill":
                e = max(0.8, o["rim"] * s)
                inner = mask_mul(mk, shift_mask(mk, e, e), invert=True)
                cv.add(inner, np.array([1, 0.97, 0.9], np.float32) * o["rim_k"], 1.0)

        elif style == "line":
            if p.kind == "fill":
                if "nofill" not in p.tags:
                    mis = o["misreg"] * s
                    m2 = shift_mask(mk, mis, -mis * 0.6, 0.0, W, H) if "noline" not in p.tags else mk
                    cv.over(m2, _wash_tex(col, m2, hs, o), p.alpha * o["wash_alpha"])
                if "noline" not in p.tags:
                    for i, q in enumerate(polys):
                        qq = wobble(q, o["boil"] * s, o["jitter_len"] * s, hs + i + boil * 7919, True)
                        if len(qq) < 3: continue
                        nrm = normals(qq, True)
                        lw = o["lw"] * s * (0.35 if "detail" in p.tags else 1.0) * o.get("lw_mul", {}).get(p.name, 1.0)
                        heavy = np.clip(nrm @ np.array([0.45, 0.89]), 0, 1)  # thicker where the outline faces down
                        wv = lw * (0.55 + 0.9 * heavy) * (1 + 0.22 * noise1(len(qq), 5, hs + boil + i, True))
                        cv.over(raster_stroke(qq, wv, W, H, closed=True), _c(o.get("ink", LINE_INK)), 1.0)
            else:
                ink = col if ("keepcolor" in p.tags or p.kind == "text") else _c(o.get("ink", LINE_INK))
                cv.over(mk, ink, p.alpha)

        elif style == "glass":
            if p.kind == "fill" and "noline" not in p.tags:
                big = mk.m.sum() > (110 * s) ** 2 and "nocells" not in p.tags and "detail" not in p.tags
                tex = _glass_tex(col, mk, hs, o, cells=("cells" in p.tags) or big)
                cv.over(mk, tex, p.alpha)
                lead = o["lead"] * s * (0.55 if "detail" in p.tags else 1.0)
                for q in polys:
                    if len(q) >= 3:
                        lm = raster_stroke(np.vstack([q, q[:1]]), max(1.2, lead), W, H, closed=True)
                        cv.over(lm, _c(o["lead_col"]), 1.0)
                        hl = shift_mask(raster_stroke(np.vstack([q, q[:1]]), max(0.6, lead * 0.22), W, H, closed=True), -lead * 0.15, -lead * 0.2)
                        cv.add(hl, np.array([0.25, 0.24, 0.22], np.float32), 0.5)
            elif p.kind == "fill":
                cv.over(mk, _glass_tex(col, mk, hs, o, cells=False), p.alpha)
            else:
                if "keepcolor" in p.tags or p.kind == "text":
                    cv.over(mk, col, p.alpha)
                else:
                    cv.over(mk, _c(o["lead_col"]), p.alpha)

    if style == "silhouette": _sil_flush(cv, sil, o, P, s)
    for mk, col, a, glow in late:
        (cv.add if glow else cv.over)(mk, col, a)
    return masks

def _sil_flush(cv, sil, o, P, s):
    if sil.empty: return
    ink = resolve(o.get("sil_ink", "ink"), P)
    if o.get("rim_light", 0) > 0:
        lx, ly = o.get("light_dir", (-1.0, -0.6))
        e = o["rim_light"] * s
        rim = mask_mul(sil, shift_mask(sil, -lx * e, -ly * e, e * 0.4), invert=True)
    cv.over(sil, ink, 1.0)
    if o.get("rim_light", 0) > 0:
        cv.add(rim, resolve(o.get("rim_col", "rim"), P), 0.55)

STYLE_DEFAULTS = {
    "cutout": dict(jitter=1.3, jitter_len=38, shadow=5.0, shadow_k=0.38, grain=0.045, fibre=0.0,
                   rim=1.2, rim_k=0.10, tone_var=0.035),
    "line": dict(lw=8.0, boil=1.1, jitter_len=60, misreg=3.0, wash_alpha=0.9, grain=0.06, boil_fps=12),
    "glass": dict(lead=9.0, lead_col="#1b1816", grain=0.05),
    "silhouette": dict(rim_light=2.2, rim_col="rim", light_dir=(-1.0, -0.4)),
}

def _paper_tex(col, mk, hs, o):
    h, w = mk.m.shape
    g = grain(1080, 1920)
    ox, oy = (hs % 400), (hs // 400) % 300
    y0, x0 = (mk.y0 + oy) % 700, (mk.x0 + ox) % 1200
    gg = np.zeros((h, w), np.float32)
    # tile the 1920x1080 grain if needed
    yy = (np.arange(h) + y0) % 1080; xx = (np.arange(w) + x0) % 1920
    gg = g[np.ix_(yy, xx)]
    tone = 1 + o["tone_var"] * ((hs % 1000) / 500.0 - 1)
    return (col[None, None, :] * tone) * (1 + o["grain"] * gg[..., None])

def _wash_tex(col, mk, hs, o):
    h, w = mk.m.shape
    g = grain(1080, 1920, 5)
    yy = (np.arange(h) + mk.y0 + hs % 300) % 1080; xx = (np.arange(w) + mk.x0 + hs % 500) % 1920
    gg = g[np.ix_(yy, xx)]
    # watercolour: pigment pools darker at the edge of the wash
    edge = 1 - blur(mk.m, 3.0)
    return col[None, None, :] * (1 + o["grain"] * gg[..., None]) * (1 - 0.18 * np.clip(edge * mk.m, 0, 1)[..., None] * 2)

def _glass_tex(col, mk, hs, o, cells=False):
    h, w = mk.m.shape
    lf = lightfield(1080, 1920)
    yy = np.clip(np.arange(h) + mk.y0, 0, 1079); xx = np.clip(np.arange(w) + mk.x0, 0, 1919)
    L = lf[np.ix_(yy, xx)]
    g = grain(1080, 1920, 9)[np.ix_(yy, xx)]
    lum = 1.0 + 0.16 * L + 0.05 * g
    tex = col[None, None, :] * lum[..., None]
    # seeds / bubbles in antique glass
    rng = np.random.default_rng(hs)
    if cells and h * w > 900:
        k = int(np.clip(h * w / 9000, 2, 9))
        sx, sy = rng.uniform(0, w, k), rng.uniform(0, h, k)
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
        d = (X[None] - sx[:, None, None]) ** 2 + (Y[None] - sy[:, None, None]) ** 2
        lab = d.argmin(0)
        var = rng.uniform(0.82, 1.18, k).astype(np.float32)
        hue = rng.normal(0, 0.04, (k, 3)).astype(np.float32)
        tex = tex * var[lab][..., None] + hue[lab]
        edge = ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, 1, 1))).astype(np.uint8)
        edge[0, :] = 0; edge[:, 0] = 0
        lw = max(1, int(o["lead"] * 0.4))
        edge = cv2.dilate(edge, np.ones((lw, lw), np.uint8)).astype(np.float32)
        edge = blur(edge, 0.7)
        tex = tex * (1 - edge[..., None]) + _c(o["lead_col"])[None, None, :] * edge[..., None]
    # brighter centre of each pane (light diffuses through)
    inner = blur(mk.m, max(2.0, min(h, w) / 6))
    tex = tex * (0.78 + 0.32 * inner[..., None])
    return tex

# =====================================================================================
# backgrounds
# =====================================================================================

def bg_paper(W, H, style="cutout", color=None, vignette=0.22, seed=0):
    P = PAL.get(style, PAL["cutout"])
    col = resolve(color or "paper", P)
    g = grain(H, W, 21 + seed)
    img = np.ones((H, W, 3), np.float32) * col * (1 + 0.035 * g[..., None])
    return _vignette(img, vignette)

def bg_glow(W, H, inner="#f6d58f", outer="#a8442a", cx=0.5, cy=0.45, r=0.75, grain_k=0.03):
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((X / W - cx) * (W / H)) ** 2 + (Y / H - cy) ** 2) / r
    k = np.clip(d, 0, 1) ** 1.3
    img = lerp(_c(inner)[None, None, :], _c(outer)[None, None, :], k[..., None])
    return img * (1 + grain_k * grain(H, W, 31)[..., None])

def bg_glass(W, H, color="#0d0b0a"):
    img = np.ones((H, W, 3), np.float32) * _c(color)
    return img * (1 + 0.15 * lightfield(H, W)[..., None])

def _vignette(img, k):
    H, W = img.shape[:2]
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((X / W - 0.5) * 1.4) ** 2 + ((Y / H - 0.5) * 1.2) ** 2)
    return img * (1 - k * np.clip(d, 0, 1) ** 2)[..., None]

def bg_for(style, W, H, **kw):
    if style == "glass": return bg_glass(W, H)
    if style == "silhouette": return bg_glow(W, H, **kw)
    return bg_paper(W, H, style)

def finish(cv, style, bloom=None):
    """post: glass bloom; light film grain for all."""
    if style == "glass":
        b = cv2.GaussianBlur(np.clip(cv.rgb - 0.55, 0, 1), (0, 0), cv.H / 90)
        cv.rgb = cv.rgb + (bloom if bloom is not None else 0.55) * b
    return cv

# =====================================================================================
# timing helpers shared by the cast
# =====================================================================================

def blink_curve(t, period=3.3, dur=0.16, offset=0.0, double_every=3):
    """0 = open, 1 = shut.  A blink every `period` s, every n-th one a double blink."""
    k = math.floor((t - offset) / period); u = (t - offset) - k * period
    def one(x):
        if x < 0 or x > dur: return 0.0
        return math.sin(math.pi * x / dur) ** 0.7
    v = one(u)
    if k % double_every == double_every - 1: v = max(v, one(u - dur * 1.6))
    return v

def cyc(t, period, phase=0.0):
    return ((t / period) + phase) % 1.0

def rng_for(*a):
    return np.random.default_rng(hseed(*a))

def teardrop(cx, cy, r, h, rot=0.0, n=48):
    """drop: round bottom of radius r centred at (cx, cy), point at height h above the centre."""
    a = np.linspace(0, TAU, n, endpoint=False)
    k = ((1 + np.cos(a)) / 2) ** 2
    x = r * np.sin(a) * (1 - 0.25 * k)
    y = -r * np.cos(a) - (h - r) * k
    return T(np.stack([x, y], 1), cx, cy, rot=rot, pivot=(cx, cy)) - (cx, cy) + (cx, cy) if False else T(np.stack([x, y], 1), rot=rot) + (cx, cy)

def flame_tongue(cx, base_y, w, h, sway=0.0, n=26):
    """a flame tongue: rounded base, flickering pointed tip."""
    u = np.linspace(0, 1, n)
    hw = w / 2 * (1 - u) ** 0.65 * (1 + 0.35 * np.sin(np.pi * u))
    right = np.stack([cx + hw + sway * u ** 2, base_y - h * u], 1)
    left = np.stack([cx - hw + sway * u ** 2, base_y - h * u], 1)[::-1]
    bot = ellipse(cx, base_y, w / 2, w * 0.25, a0=math.pi, a1=0, n=16)
    return np.vstack([bot, right[1:], left[1:-1]])

# =====================================================================================
# THE FROG -- sits in a pot as the water slowly heats.  Never notices.
# =====================================================================================

FROG_BOX = (90, 140, 910, 960)
POT = dict(cx=500.0, cy=540.0, rx=340.0, ry=72.0, bot=892.0, water=0.0)

def _pot_body(cx=500, cy=540, rx=340, ry=72, bot=892):
    left = path(f"M {cx-rx} {cy} L {cx-rx+12} {bot-42} Q {cx-rx+15} {bot} {cx-rx+55} {bot} L {cx+rx-55} {bot} "
                f"Q {cx+rx-15} {bot} {cx+rx-12} {bot-42} L {cx+rx} {cy}")
    front = ellipse(cx, cy, rx, ry, a0=0, a1=math.pi, n=60)
    return np.vstack([left, front[1:-1]])

def frog(t=0.0, heat=0.2, blink=None, lid=0.12, pot="enamel", look=(0.0, 0.0), smile=1.0,
         steam=None, flame=True, bob=None, arms=True, cheeks=None):
    """THE FROG in a pot.  heat 0..1 drives: skin tint, steam, bubbles, flame, sweat.  The smile
    never changes ("still fine").  pot = 'enamel' | 'glass' (see-through: legs + rising bubbles)
    | None (frog alone, waterline only).  blink=None -> automatic blink schedule."""
    heat = float(np.clip(heat, 0, 1))
    B = 3.0 * math.sin(t * TAU * 0.42) if bob is None else bob
    br = math.sin(t * TAU * 1.25)
    shut = blink_curve(t, 3.3, 0.17, 0.4) if blink is None else blink
    L = max(lid, shut)
    hk = smoothstep(0.25, 1.0, heat)
    skin = (("frog", "frog_warm", min(1.0, 2 * hk)), "frog_hot", max(0.0, 2 * hk - 1))
    dark = (("frog_dark", "frog_warm_dark", min(1.0, 2 * hk)), "frog_hot_dark", max(0.0, 2 * hk - 1))
    cx, cy, rx, ry, bot = POT["cx"], POT["cy"], POT["rx"], POT["ry"], POT["bot"]
    wy = cy + 18                    # water surface centre
    parts = []
    z = 0

    def add(p, zz=None):
        nonlocal z
        p.z = z if zz is None else zz; z += 1; parts.append(p)

    # ---- burner + flames (behind the pot bottom) ----
    if pot is not None and flame:
        add(F("burner", rrect(cx - 250, bot + 22, cx + 250, bot + 48, 12), "burner"))
        roar = smoothstep(0.6, 1.0, heat)
        fcol = ("flame", "#ff7a1a", min(1.0, roar * 3))   # blue gas -> roaring orange
        for k in range(9):
            x = cx - 216 + k * 54
            fl = 0.75 + 0.25 * math.sin(t * 17 + k * 2.1) * math.sin(t * 7.3 + k)
            h = (26 + 70 * heat + 260 * roar ** 1.5) * fl + 8
            sway = (8 + 22 * roar) * math.sin(t * 9 + k)
            add(F(f"flame{k}", flame_tongue(x, bot + 30, 42 + 34 * roar, h, sway), fcol, tags={"glow", "flat"}, alpha=0.95))
            add(F(f"flamec{k}", flame_tongue(x, bot + 28, 20 + 14 * roar, h * 0.5, sway * 0.6), "flame_core", tags={"glow", "flat"}, alpha=0.9 * (0.4 + heat)))
    if pot is not None:
        for sgn in (-1, 1):
            add(S(f"handle{sgn}", ellipse(cx + sgn * (rx + 6), cy + 58, 44, 24), "handle", 15, tags={"closed"}))
        add(F("rim_back", ellipse(cx, cy, rx, ry), "pot_rim"))
        add(F("interior", ellipse(cx, cy + 3, rx - 20, ry - 13), "pot_in", alpha=1.0 if pot == "enamel" else 0.35))
        add(F("water", ellipse(cx, wy, rx - 40, ry - 22), ("water", "water_deep", 0.25 + 0.2 * heat), clip="interior"))

    # ---- frog, below the waterline (only visible through a glass pot) ----
    fy = B
    if pot == "glass":
        add(F("water_vol", np.column_stack([(_pot_body() - (0, 0))[:, 0], np.maximum(_pot_body()[:, 1], wy)]), "water_deep", alpha=0.35, tags={"flat", "noline"}))
        add(F("torso", ellipse(cx, 650 + fy, 135, 100), skin))
        add(F("torso_belly", ellipse(cx, 665 + fy, 95, 75), ("frog_belly", "frog_hot", hk * 0.4), clip="torso"))
        for sgn in (-1, 1):
            add(F(f"thigh{sgn}", ellipse(cx + sgn * 120, 715 + fy, 95, 42, rot=sgn * 0.55), skin))
            add(F(f"shin{sgn}", ellipse(cx + sgn * 150, 780 + fy, 80, 24, rot=-sgn * 0.35), skin))
            fx, fyy = cx + sgn * 88, 812 + fy
            toes = []
            for j, a in enumerate((-0.55, -0.15, 0.25)):
                aa = math.pi / 2 + sgn * (a - 0.1)
                toes.append((fx + 62 * math.cos(aa) * -sgn * 0.9, fyy + 40 * math.sin(aa) * 0.6 + 10))
            web = A([(fx, fyy - 10)] + [toes[0], (lerp(toes[0][0], toes[1][0], .5), toes[0][1] - 8), toes[1],
                    (lerp(toes[1][0], toes[2][0], .5), toes[1][1] - 8), toes[2]])
            add(F(f"foot{sgn}", web, ("frog_dark", "frog_hot_dark", hk)))
            for j, (tx, ty) in enumerate(toes):
                add(F(f"toe{sgn}{j}", ellipse(tx, ty, 9, 8), skin))
        add(F("water_vol_tint", np.column_stack([_pot_body()[:, 0], np.maximum(_pot_body()[:, 1], wy)]), "water", alpha=0.32, tags={"flat", "noline"}))
        # rising bubbles in the glass
        nb = int(6 + 34 * heat)
        for i in range(nb):
            r0 = rng_for("gb", i)
            per = r0.uniform(1.4, 3.2) * (1.4 - 0.6 * heat)
            u = cyc(t, per, r0.uniform())
            x = r0.uniform(cx - rx + 50, cx + rx - 50) + 8 * math.sin(t * 5 + i)
            y = lerp(bot - 30, wy + 30, u)
            rr = (2 + 7 * heat) * (0.5 + 0.8 * u) * r0.uniform(0.6, 1.3)
            add(S(f"gbub{i}", ellipse(x, y, rr), "bubble", max(1.5, rr * 0.35), tags={"closed", "detail", "flat"}, alpha=0.85))

    # ---- steam column (behind the frog's head) at a rolling boil ----
    boil = smoothstep(0.62, 0.95, heat)
    if boil > 0 and pot is not None:
        for k in range(16):
            r0 = rng_for("col", k)
            u = cyc(t, r0.uniform(1.6, 2.4), r0.uniform())
            x0 = cx + r0.uniform(-260, 260) * (1 - 0.5 * u) + 30 * math.sin(t * 1.3 + k)
            y0 = wy - 40 - u * 620
            rr = (40 + 120 * u) * r0.uniform(0.7, 1.2)
            add(F(f"col{k}", fluff(ellipse(x0, y0, rr, rr * 0.8), rr * 0.12, hseed("col", k), scallops=8), "steam",
                  alpha=boil * 0.55 * math.sin(math.pi * u) ** 0.6, blur=4 + 6 * u, tags={"flat", "noline", "nosil", "keepcolor"}))
    # ---- frog, above the waterline ----
    i_up = len(parts)
    head = path("M 345 600 C 326 560 316 505 326 462 C 338 418 382 398 432 396 C 470 394 530 394 568 396 "
                "C 618 398 662 418 674 462 C 684 505 674 560 655 600 Z")
    head = T(head, 0, fy)
    add(F("head", head, skin))
    add(F("throat", ellipse(cx, 572 + fy, 118, 44 * (1 + 0.07 * br)), ("frog_belly", "frog_hot", hk * 0.35), clip="head", tags={"flat"}))
    for i, (sx, sy, sr) in enumerate(((462, 418, 13), (540, 426, 10), (372, 528, 15), (628, 522, 12), (590, 410, 7), (408, 470, 8))):
        add(F(f"spot{i}", ellipse(sx, sy + fy, sr, sr * 0.8, rot=i), dark, clip="head", tags={"detail"}))
    for i, sgn in enumerate((-1, 1)):
        ex, ey = cx + sgn * 82, 376 + fy
        add(F(f"dome{sgn}", ellipse(ex, ey + 4, 64, 60), skin))
        add(F(f"eyeball{sgn}", ellipse(ex, ey - 2, 46, 44), "eye_white", tags={"flat", "silhole"}))
        lx, ly = look[0] * 9, look[1] * 7
        add(F(f"iris{sgn}", ellipse(ex + lx, ey + ly, 33, 33), "iris", clip=f"eyeball{sgn}", tags={"flat", "detail"}))
        pin = smoothstep(0.7, 1.0, heat)       # the pupils shrink to pinpoints; the smile does not move
        add(F(f"pupil{sgn}", ellipse(ex + lx, ey + ly, 20 - 4 * heat - 11 * pin, 18 - 4 * heat - 10 * pin), "pupil", clip=f"eyeball{sgn}", tags={"flat", "detail"}))
        if pin > 0:
            for v in range(5):   # bloodshot
                a0 = v * 1.26 + 0.3
                add(S(f"vein{sgn}{v}", np.array([(ex + 44 * math.cos(a0), ey - 2 + 42 * math.sin(a0)), (ex + 30 * math.cos(a0 + 0.2), ey - 2 + 28 * math.sin(a0 + 0.2)), (ex + 24 * math.cos(a0 - 0.1), ey - 2 + 22 * math.sin(a0 - 0.1))]),
                      "frog_hot", (2.5, 1), alpha=pin, clip=f"eyeball{sgn}", tags={"flat", "detail", "keepcolor"}))
        add(F(f"glint{sgn}", ellipse(ex + lx - 10, ey + ly - 10, 7, 6), "glint", clip=f"eyeball{sgn}", tags={"flat", "detail", "noline"}))
        add(F(f"glint2{sgn}", ellipse(ex + lx + 9, ey + ly + 9, 3, 3), "glint", clip=f"eyeball{sgn}", tags={"flat", "detail", "noline"}))
        # upper lid: a skin cap whose edge drops with L (0 open .. 1 shut)
        top, botm = ey - 2 - 46, ey - 2 + 46
        yl = lerp(top - 2, botm + 2, L)
        circ = ellipse(ex, ey - 2, 49, 47, n=90)
        xs = circ[:, 0]; curve = yl + 10 * (1 - ((xs - ex) / 49) ** 2) * (0.3 + 0.7 * min(1, L * 2))
        cap = np.column_stack([xs, np.minimum(circ[:, 1], curve)])
        add(F(f"lid{sgn}", cap, skin, tags={"flat", "noline"}))
        lidline = np.column_stack([np.linspace(ex - 44, ex + 44, 30), None or np.zeros(30)])
        lidline[:, 1] = np.minimum(yl + 10 * (1 - ((lidline[:, 0] - ex) / 49) ** 2) * (0.3 + 0.7 * min(1, L * 2)),
                                   ey - 2 + 47 * np.sqrt(np.clip(1 - ((lidline[:, 0] - ex) / 49) ** 2, 0, 1)))
        if 0.25 < L < 0.97: add(S(f"lidline{sgn}", lidline, "ink", (1.5, 4 + 3 * min(1, L * 3), 1.5), tags={"detail", "flat"}))
        # happy lower lid (cheek pushing up)
        add(S(f"cheekline{sgn}", ellipse(ex, ey + 28, 34, 12, a0=0.35, a1=math.pi - 0.35), dark, (1.5, 4, 1.5), tags={"detail", "flat"}))
    # nostrils
    for sgn in (-1, 1):
        add(F(f"nostril{sgn}", ellipse(cx + sgn * 20, 440 + fy, 6, 4, rot=sgn * 0.4), dark, tags={"detail", "flat"}))
    # the smile -- never changes
    sm = smile
    mouth = bez((350, 478 + fy), (400, 512 + 14 * sm + fy), (600, 512 + 14 * sm + fy), (650, 478 + fy), 40)
    add(S("mouth", mouth, "ink", (3, 9, 3), tags={"flat", "silhole"}))
    for sgn in (-1, 1):
        x0 = cx + sgn * 150
        add(S(f"dimple{sgn}", bez((x0, 478 + fy), (x0 + sgn * 8, 470 + fy), (x0 + sgn * 10, 462 + fy), (x0 + sgn * 6, 455 + fy), 10), "ink", (5, 2), tags={"flat", "detail"}))
    ck = 0.25 + 0.6 * heat if cheeks is None else cheeks
    for sgn in (-1, 1):
        add(F(f"blush{sgn}", ellipse(cx + sgn * 128, 496 + fy, 30, 15), "blush", alpha=ck, tags={"flat", "noline", "nosil"}, blur=4))
    # sweat (heat > .35): drops slide from the temple
    if heat > 0.35:
        for k in range(1 + int(heat * 2.5)):
            u = cyc(t, 2.2, k * 0.37)
            sgn = -1 if k % 2 == 0 else 1
            sx, sy = cx + sgn * (168 - 4 * k), 430 + 70 * u + fy
            add(F(f"sweat{k}", teardrop(sx, sy, 9, 26), "sweat", tags={"flat"}, alpha=min(1, (heat - 0.35) * 4) * (1 - u ** 4)))

    parts[i_up:] = place(parts[i_up:], s=1.16, pivot=(500.0, 610.0))
    # ---- water in front of the frog ----
    if pot is not None:
        front = np.vstack([ellipse(cx, wy, rx - 40, ry - 22, a0=0, a1=math.pi, n=60)])
        add(F("water_front", np.vstack([front, [(cx - rx + 40, wy - 4), (cx + rx - 40, wy - 4)]]),
              ("water", "water_deep", 0.25 + 0.2 * heat), alpha=0.82, clip="interior", tags={"flat"}))
        # ripples around the frog's chest
        for k in range(3):
            u = cyc(t, 2.6, k / 3)
            rr = lerp(170, 300, u)
            add(S(f"ripple{k}", ellipse(cx, wy + 6, rr, rr * 0.16, a0=0.18 * math.pi, a1=0.82 * math.pi, n=50), "water_hi",
                  (1, 4, 1), alpha=0.75 * (1 - u), clip="interior", tags={"flat", "detail"}))
        # shimmer on the surface
        for k in range(5):
            r0 = rng_for("sh", k)
            x = cx + r0.choice([-1, 1]) * r0.uniform(190, 260) + 14 * math.sin(t * 1.3 + k)
            y = wy + r0.uniform(-20, 26)
            ln = r0.uniform(26, 50)
            add(S(f"shim{k}", np.array([(x - ln / 2, y), (x, y - 2), (x + ln / 2, y)]), "water_hi", (1, 3.5, 1),
                  alpha=0.55 + 0.4 * math.sin(t * 3 + k * 1.7), clip="interior", tags={"flat", "detail"}))
        # bubbles popping at the surface (more as it heats)
        nb = int(2 + 16 * heat)
        for i in range(nb):
            r0 = rng_for("sb", i)
            per = r0.uniform(0.9, 1.8) * (1.5 - 0.7 * heat)
            u = cyc(t, per, r0.uniform())
            side = r0.choice([-1, 1])
            x = cx + side * r0.uniform(175, 285)
            y = wy + r0.uniform(-22, 28)
            rr = (3 + 9 * heat) * r0.uniform(0.6, 1.2)
            if u < 0.8:
                add(S(f"sbub{i}", ellipse(x, y, rr * (0.4 + u), rr * (0.4 + u) * 0.7), "bubble", max(1.5, rr * 0.3),
                      tags={"closed", "detail", "flat"}, clip="interior"))
            else:
                v = (u - 0.8) / 0.2
                add(S(f"spop{i}", ellipse(x, y, rr * (1.2 + 1.5 * v), rr * (1.2 + 1.5 * v) * 0.45), "bubble", 1.5,
                      tags={"closed", "detail", "flat"}, alpha=1 - v, clip="interior"))

        if boil > 0:   # a rolling boil: domes heave up all over the surface, foam, spitting drops
            for i in range(int(10 + 16 * boil)):
                r0 = rng_for("rb", i)
                u = cyc(t, r0.uniform(0.35, 0.7), r0.uniform())
                x = cx + r0.uniform(-290, 290); y = wy + r0.uniform(-26, 30)
                if abs(x - cx) < 130 and y < wy + 10: x += 150 * np.sign(x - cx + 1e-3)
                rr = r0.uniform(18, 40) * boil * math.sin(math.pi * u)
                if rr > 2:
                    add(F(f"rbd{i}", ellipse(x, y - rr * 0.35, rr, rr * 0.55), "water_hi", alpha=0.85, clip="interior", tags={"flat", "detail"}))
                    add(S(f"rbs{i}", ellipse(x, y - rr * 0.35, rr, rr * 0.55, a0=math.pi * 1.1, a1=math.pi * 1.9), "steam", (1, 3, 1), clip="interior", tags={"flat", "detail", "keepcolor"}))
            for i in range(int(12 * boil)):
                r0 = rng_for("spit", i)
                u = cyc(t, r0.uniform(0.5, 0.9), r0.uniform())
                x = cx + r0.uniform(-300, 300) + r0.uniform(-60, 60) * u
                y = wy - 4 - 160 * r0.uniform(0.6, 1.2) * (u - u * u) * 4 * 0.5
                add(F(f"spit{i}", ellipse(x, y, 6, 8), "water_hi", alpha=boil * (1 - u), tags={"flat", "detail"}))
            add(S("foam", np.column_stack([np.linspace(cx - rx + 44, cx + rx - 44, 60), wy + 46 + 6 * np.sin(np.linspace(0, 40, 60) + t * 9)]), "steam", (3, 9, 3), alpha=0.8 * boil, clip="interior", tags={"flat", "detail", "keepcolor"}))

    # ---- the pot's front wall ----
    if pot == "enamel":
        body = _pot_body()
        add(F("pot_body", body, "pot"))
        add(F("pot_shade", path(f"M 640 540 L 860 540 L 860 900 L 610 900 Z"), "pot_shade", clip="pot_body", tags={"flat", "noline"}))
        add(F("pot_band", rrect(150, 840, 850, 900, 4), "pot_shade", clip="pot_body", tags={"flat", "noline"}))
        add(F("pot_hi", path("M 225 640 C 228 720 236 790 250 846 L 268 846 C 256 790 250 720 248 640 Z"), "pot_rim", alpha=0.55, tags={"flat", "noline"}))
        add(F("pot_chip", ellipse(712, 760, 13, 9, rot=0.4), "pot_in", tags={"detail"}))
        add(F("pot_chip2", ellipse(735, 778, 5, 4), "pot_in", tags={"detail"}))
        lip = np.vstack([ellipse(cx, cy, rx, ry, a0=0, a1=math.pi, n=70), ellipse(cx, cy + 3, rx - 20, ry - 13, a0=math.pi, a1=0, n=70)])
        add(F("rim_front", lip, "pot_rim"))
    elif pot == "glass":
        body = _pot_body()
        add(F("pot_body", body, "glass_pot", alpha=0.22, tags={"flat"}))
        add(F("pot_hi", path("M 215 600 C 220 700 228 790 245 850 L 262 850 C 250 790 244 700 240 600 Z"), "steam", alpha=0.7, tags={"flat", "noline"}))
        add(F("pot_hi2", path("M 760 620 C 764 700 766 760 770 820 L 778 820 C 776 760 774 700 770 620 Z"), "steam", alpha=0.45, tags={"flat", "noline"}))
        lip = np.vstack([ellipse(cx, cy, rx, ry, a0=0, a1=math.pi, n=70), ellipse(cx, cy + 3, rx - 14, ry - 9, a0=math.pi, a1=0, n=70)])
        add(F("rim_front", lip, "glass_pot", alpha=0.8))

    if pot is not None and flame and roar > 0:   # in FRONT of the pot: flames roar up its belly and lick round the sides
        for k in range(7):
            x = cx - 240 + k * 80
            fl = 0.65 + 0.35 * math.sin(t * 15 + k * 2.7) * math.sin(t * 5.1 + k)
            h = (60 + 300 * roar) * fl
            add(F(f"flamef{k}", flame_tongue(x, bot + 36, 64, h, 26 * math.sin(t * 8 + k)), "#ff7a1a", tags={"glow", "flat", "nosil"}, alpha=0.8 * roar))
            add(F(f"flamefc{k}", flame_tongue(x, bot + 34, 30, h * 0.55, 14 * math.sin(t * 8 + k)), "flame_core", tags={"glow", "flat", "nosil"}, alpha=0.85 * roar))
            for k, sgn in enumerate((-1, -1, 1, 1)):
                x = cx + sgn * (rx - 40 - 40 * (k % 2))
                fl = 0.7 + 0.3 * math.sin(t * 13 + k * 1.9)
                add(F(f"flamelick{k}", flame_tongue(x, bot + 10, 60, (120 + 260 * roar) * fl, 30 * math.sin(t * 7 + k) + sgn * 40), "#ff7a1a", tags={"glow", "flat", "nosil"}, alpha=0.85 * roar))
                add(F(f"flamelickc{k}", flame_tongue(x, bot + 10, 26, (60 + 140 * roar) * fl, 14 * math.sin(t * 7 + k) + sgn * 20), "flame_core", tags={"glow", "flat", "nosil"}, alpha=0.8 * roar))
    # ---- arms draped over the rim (like a bath) ----
    if arms and pot is not None:
        for sgn in (-1, 1):
            sh = (cx + sgn * 140, 572 + fy)
            el = (cx + sgn * 222, 566 + fy * 0.5)
            hx = cx + sgn * 262
            rim_y = cy + ry * math.sqrt(max(0, 1 - ((hx - cx) / rx) ** 2))
            add(S(f"arm{sgn}", np.array([sh, el, (hx, rim_y - 6)]), skin, (40, 34, 30)))
            add(F(f"palm{sgn}", ellipse(hx + sgn * 4, rim_y + 4, 30, 20, rot=sgn * 0.2), skin))
            for j in range(3):
                fx0 = hx + sgn * (-18 + 18 * j)
                tip = (fx0 + sgn * (j - 1) * 6, rim_y + 46 + 6 * (j == 1))
                add(S(f"finger{sgn}{j}", np.array([(fx0, rim_y + 6), tip]), skin, (14, 11)))
                add(F(f"pad{sgn}{j}", ellipse(tip[0], tip[1], 11, 10), skin))
    elif pot is None:
        pass

    # ---- steam ----
    ns = int(1 + 8 * heat + 10 * smoothstep(0.6, 1.0, heat)) if steam is None else steam
    for k in range(ns):
        r0 = rng_for("st", k)
        u = cyc(t, r0.uniform(2.6, 3.8), r0.uniform())
        x0 = cx + r0.uniform(-290, 290)
        if abs(x0 - cx) < 120: x0 += 160 * np.sign(x0 - cx + 1e-3)
        ys = np.linspace(0, 1, 26)
        yb = wy - 10 - u * 260
        y = yb - ys * 150
        x = x0 + 18 * np.sin(ys * 5 + t * 1.7 + k) * (0.4 + ys)
        a = math.sin(math.pi * u) * (0.25 + 0.55 * heat)
        add(S(f"steam{k}", np.column_stack([x, y]), "steam", (2, 15, 1), alpha=a, tags={"flat", "detail", "nosil", "keepcolor"}, blur=1.5))
    return parts

# =====================================================================================
# THE ORACLE -- felt, never shown.  A drawn caricature built only from cues:
# huge round-square glasses wider than the face, thick brows, white wisps, the grandfather
# grin.  Charming on top; the lenses can go blank with glare and fill with numbers.
# =====================================================================================

ORACLE_BOX = (120, 70, 880, 1100)

EXPR = {   # brow raise / tilt(+ = inner ends up = kindly; - = inner down = menace), eyes, grin, open, glare
    # --- the MASK: kindly grandpa registers, front and level (use them as the disguise) ---
    "smile":    dict(raise_=0, tilt=0.35, eyes="smile", grin=1.0, open=0.0, glare=0.15, lop=0.0),
    "laugh":    dict(raise_=16, tilt=0.6, eyes="closed", grin=1.2, open=0.8, glare=0.1, lop=0.0),
    "wink":     dict(raise_=8, tilt=0.3, eyes="wink", grin=1.1, open=0.0, glare=0.15, lop=0.25),
    "surprise": dict(raise_=28, tilt=0.5, eyes="open", grin=0.1, open=0.5, glare=0.1, lop=0.0),
    "listen":   dict(raise_=4, tilt=0.2, eyes="open", grin=0.55, open=0.0, glare=0.2, lop=0.1),
    "chew":     dict(raise_=6, tilt=0.4, eyes="smile", grin=0.5, open=0.0, glare=0.15, lop=0.0, chew=1.0),
    # --- the MAN under it (the default): 3/4, tilted, from below, hooded eyes, hard underlight ---
    "watch":    dict(raise_=-4, tilt=-0.35, eyes="hooded", grin=1.1, open=0.0, glare=0.3, lop=0.35, menace=0.85,
                     brow_up=26, yaw=0.34, roll=0.07, low=0.45),
    "sly":      dict(raise_=-10, tilt=-0.8, eyes="hooded_side", grin=1.15, open=0.0, glare=0.3, lop=0.7, menace=1.0,
                     brow_up=34, yaw=-0.4, roll=-0.09, low=0.35),
    "lean":     dict(raise_=-6, tilt=-0.5, eyes="hooded", grin=1.2, open=0.0, glare=0.45, lop=0.3, menace=0.9,
                     brow_up=20, yaw=0.22, roll=0.1, low=0.15, lean=1.0),
    "oracle":   dict(raise_=-12, tilt=-0.75, eyes="none", grin=1.3, open=0.0, glare=1.0, lop=0.25, menace=1.0,
                     brow_up=14, yaw=0.24, roll=0.05, low=0.6, lens="ticker"),
    "gold":     dict(raise_=-12, tilt=-0.75, eyes="none", grin=1.25, open=0.0, glare=1.0, lop=0.3, menace=1.0,
                     brow_up=20, yaw=-0.3, roll=-0.06, low=0.5, lens="gold"),
    "flare":    dict(raise_=-12, tilt=-0.75, eyes="none", grin=1.3, open=0.0, glare=1.0, lop=0.25, menace=1.0,
                     brow_up=14, yaw=0.1, roll=0.03, low=0.7, lens="white", flare=1.0),
}
MASK_EXPR = ("smile", "laugh", "wink", "surprise", "listen", "chew")
SINISTER_EXPR = ("watch", "sly", "lean", "oracle", "gold", "flare")

# invented, obviously fake quotes (no real ticker symbols): the cast's own market
TICKER = ["FROG  98.6 +4.0", "HEAT 212.0 +1.5", "SINK  0.00 -9.9", "  31,500  1958", "WIDOW 0.02 -0.0",
          "CAMEL 1.00 +0.1", "  +12.8%  +6.4%", "YOU   ---  -3.2", "BURN  +1 notch", "  9,999,999.99",
          "HOUSE 31.5 +0.0", "  forever  +∞"]

def brow_shape(x0, y0, x1, y1, arch, th, tufts, seed):
    c = bez((x0, y0), (lerp(x0, x1, .3), y0 - arch), (lerp(x0, x1, .7), y1 - arch), (x1, y1), 34)
    u = np.linspace(0, 1, len(c))
    nrm = normals(c, closed=False)
    if nrm[len(c) // 2, 1] > 0: nrm = -nrm          # make n point up
    prof = th * (0.35 + 0.65 * np.sin(np.pi * np.clip(0.12 + 0.95 * u, 0, 1)) ** 0.7)
    nz = np.abs(noise1(len(c), 9, seed, False)) * tufts + np.abs(noise1(len(c), 23, seed + 3, False)) * tufts * 0.5
    top = c + nrm * (prof * 0.62 + nz)[:, None]
    bot = c - nrm * (prof * 0.42)[:, None]
    return np.vstack([top, bot[::-1]])

def fluff(poly, amp, seed, sway=0.0, scallops=14):
    """tufted edge: push the outline outward by |noise| (hair, brows, foliage, smoke)."""
    q = resample(poly, 4.0)
    nz = np.abs(noise1(len(q), scallops, seed)) + 0.5 * np.abs(noise1(len(q), scallops * 2.3, seed + 1))
    nrm = normals(q)
    # orient normals outward (shoelace sign)
    area = 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
    if area < 0: nrm = -nrm
    return q - nrm * (amp * nz)[:, None] + (sway, 0) * (nz[:, None] / (nz.max() + 1e-6))

def _sym(fn):
    return [fn(-1), fn(1)]

def _head_xf(pts, depth, yaw, low, roll, lean, cx=500.0, R=205.0, eye_y=430.0):
    """2.5-D head camera.  low: seen from below (forehead recedes, jaw and chin come forward and
    widen).  yaw: 3/4 turn on a head cylinder of radius R ('surface' points wrap round it; a number is
    a flat plane that far in front of the axis: glasses, nose).  roll: head tilt about the neck.
    lean: head pushed toward the camera."""
    p = A(pts).astype(np.float64).copy()
    x, y = p[:, 0] - cx, p[:, 1]
    if low:
        y = np.where(y < eye_y, eye_y + (y - eye_y) * (1 - 0.4 * low), eye_y + (y - eye_y) * (1 + 0.2 * low))
        x = x * (1 + 0.24 * low * np.clip((y - eye_y) / 300.0, -0.8, 1.4))
    if yaw:
        if depth == "surface" or depth == "ear":
            xs = np.clip(x, -R, R); ex = x - xs
            th = np.arcsin(xs / R) + yaw
            if depth == "surface": th = np.clip(th, -math.pi / 2, math.pi / 2)
            x = R * np.sin(th) + ex * math.cos(yaw)
        else:
            x = x * math.cos(yaw) + float(depth) * math.sin(yaw)
    p[:, 0] = x + cx; p[:, 1] = y
    if lean: p = T(p, 0, 30 * lean, 1 + 0.18 * lean, pivot=(cx, 720.0))
    if roll: p = T(p, rot=roll, pivot=(cx, 720.0))
    return p

def _depth_of(name):
    if name.startswith(("nose", "nostril", "ul_nose")): return 265.0
    if name.startswith(("lens", "glare", "tick", "frame", "bridge", "flare", "gold")): return 225.0
    if name.startswith(("ear",)): return "ear"
    return "surface"

def oracle(t=0.0, expr="watch", look=(0.0, 0.0), blink=None, glare=None, ticker=None, talk=0.0,
           breathe=True, suit=True, **over):
    """THE ORACLE, front bust (variant a cut paper / c bold line, same geometry).
    expr: the MASK (smile laugh wink surprise listen chew: front, level, cosy) or the MAN
    (watch [default] sly lean oracle gold flare: 3/4, tilted, from below, hooded eyes, underlight).
    Override any field by keyword: raise_ tilt grin open glare lop menace (underlight 0..1)
    brow_up (one brow raised) yaw (3/4 turn, +- 0.45) roll (head tilt) low (camera below, 0..1)
    lean (leans in) lens (None | 'ticker' | 'white' | 'gold': opaque, the eyes are gone)
    flare (0..1 white flare on a beat).  ticker= list of strings for the lens reflection."""
    E = dict(EXPR[expr]); E.update(over)
    if glare is not None: E["glare"] = glare
    cx = 500.0
    by = 3.0 * math.sin(t * TAU * 0.25) - 26 if breathe else -26.0  # shoulders breathe
    hy = 2.0 * math.sin(t * TAU * 0.25 + 0.6) if breathe else 0.0  # head lags
    chew = E.get("chew", 0.0) * (0.5 + 0.5 * math.sin(t * TAU * 1.6))
    shut = blink_curve(t, 4.1, 0.16, 0.9) if blink is None else blink
    parts = []
    zc = [0]

    def add(p):
        p.z = zc[0]; zc[0] += 1; parts.append(p)

    # ---------------- suit ----------------
    if suit:
        add(F("suit", T(path("M 130 1100 C 140 930 210 852 330 818 C 382 804 420 790 442 772 L 558 772 "
                            "C 580 790 618 804 670 818 C 790 852 860 930 870 1100 Z"), 0, by), "suit"))
        add(F("suit_side", T(path("M 690 830 C 800 870 850 950 860 1100 L 700 1100 C 700 1000 700 900 690 830 Z"), 0, by),
              "suit_shade", clip="suit", tags={"flat", "noline"}))
        add(F("shirt", T(path("M 432 770 L 568 770 L 545 1100 L 455 1100 Z"), 0, by), "shirt"))
        add(F("tie", T(path("M 482 832 L 518 832 L 540 1040 L 500 1092 L 460 1040 Z"), 0, by), "tie"))
        for k, (dx, dy) in enumerate(((0, 880 - 26), (-16, 930), (16, 930), (0, 980), (-18, 1030), (18, 1030), (0, 1075))):
            add(F(f"tiedot{k}", ellipse(500 + dx, dy + by, 5, 5), "tie_dot", clip="tie", tags={"detail", "flat"}))
        add(F("knot", T(path("M 474 790 L 526 790 L 518 836 L 482 836 Z"), 0, by), "tie"))
        for sgn in (-1, 1):
            add(F(f"collar{sgn}", T(mirror(path("M 500 790 L 440 764 L 448 832 Z"), 500) if sgn > 0 else path("M 500 790 L 440 764 L 448 832 Z"), 0, by), "shirt"))
            lap = path("M 436 768 C 420 820 410 860 400 880 L 440 900 L 470 1100 L 392 1100 C 380 980 360 880 330 818 C 380 804 420 790 436 768 Z")
            add(F(f"lapel{sgn}", T(mirror(lap, 500) if sgn > 0 else lap, 0, by), "suit_shade"))
        add(F("pocket_sq", T(path("M 640 905 L 700 898 L 694 918 L 676 908 L 664 920 L 650 906 Z"), 0, by), "shirt", tags={"detail"}))

    # ---------------- head ----------------
    H0 = len(parts)
    add(F("neck", path("M 420 600 L 580 600 L 574 700 C 580 740 596 770 612 790 L 388 790 C 404 770 420 740 426 700 Z"), "skin_shade"))
    parts[-1].z = -1     # the neck sits behind the collar
    for sgn in (-1, 1):
        ex = cx + sgn * 196
        add(F(f"ear{sgn}", ellipse(ex, 492, 36, 66, rot=sgn * 0.16), "skin"))
        add(S(f"earin{sgn}", ellipse(ex + sgn * 4, 494, 19, 42, rot=sgn * 0.12, a0=-1.9 if sgn < 0 else -1.2, a1=1.6 if sgn < 0 else 2.6), "skin_shade", (2, 6, 2), tags={"detail"}))
    face = path("M 500 130 C 606 130 676 198 680 306 C 684 390 706 470 698 548 C 688 628 636 700 562 724 "
                "C 532 734 468 734 438 724 C 364 700 312 628 302 548 C 294 470 316 390 320 306 C 324 198 394 130 500 130 Z")
    add(F("face", face, "skin"))
    add(F("face_shade", path("M 640 300 C 700 420 690 600 600 720 L 740 760 L 760 300 Z"), "skin_shade", clip="face", tags={"flat", "noline"}, alpha=0.75))
    add(F("jowl", path("M 400 690 C 450 760 550 760 600 690 C 560 730 440 730 400 690 Z"), "skin_shade", clip="face", tags={"flat", "noline"}, alpha=0.6))
    # forehead lines
    for k in range(3):
        y = 236 + k * 22 - E["raise_"] * 0.4
        add(S(f"fore{k}", bez((410 + k * 8, y + 6), (450, y - 4), (550, y - 4), (590 - k * 8, y + 6), 20), "skin_shade", (1, 4, 1), tags={"detail", "flat"}))
    # hair: thin white cap + side wisps + crown flyaways
    add(F("hair_cap", path("M 338 300 C 334 190 410 108 500 104 C 590 108 666 190 662 300 C 652 236 622 198 590 188 "
                         "C 562 168 530 160 500 162 C 470 160 438 168 410 188 C 378 198 348 236 338 300 Z"), "hair"))
    for k in range(5):   # comb lines in the thin top
        u = (k + 1) / 6
        add(S(f"comb{k}", bez((lerp(360, 640, u) - 40, 250 - 70 * math.sin(math.pi * u)), (lerp(360, 640, u) - 20, 160),
                              (lerp(360, 640, u) + 10, 122), (lerp(360, 640, u) + 30, 114), 14), "hair_shade", (1, 3.5, 1), clip="hair_cap", tags={"detail", "flat"}))
    for sgn in (-1, 1):
        puff = path("M 342 252 C 290 258 254 300 262 346 C 244 384 254 424 280 448 C 290 470 306 478 322 470 "
                    "C 318 430 318 380 326 332 C 328 300 334 276 342 252 Z")
        puff = fluff(puff if sgn < 0 else mirror(puff, 500), 12, hseed("puff", sgn), sway=3 * math.sin(t * 1.2 + sgn))
        add(F(f"puff{sgn}", puff, "hair"))
        add(S(f"puffline{sgn}", bez((cx + sgn * 168, 280), (cx + sgn * 206, 300), (cx + sgn * 214, 360), (cx + sgn * 200, 430), 14), "hair_shade", (1, 3, 1), clip=f"puff{sgn}", tags={"detail", "flat"}))
        # flyaway hairs (fine lines, catch light)
        for k in range(3):
            x0 = cx + sgn * (190 + 10 * k); y0 = 280 + 40 * k
            add(S(f"fly{sgn}{k}", bez((x0, y0), (x0 + sgn * 50, y0 - 18), (x0 + sgn * 70, y0 + 4 + 3 * math.sin(t + k)), (x0 + sgn * 82, y0 + 26), 14), "hair", (3, 1), tags={"detail", "keepcolor"}))
    for k in range(4):   # crown wisps
        x0 = 448 + k * 32
        sw = 5 * math.sin(t * 1.1 + k * 1.3)
        add(S(f"crown{k}", bez((x0, 126), (x0 - 10 + sw, 96), (x0 + 16 + sw, 78), (x0 + 30 + sw * 1.5, 88 - 4 * (k % 2)), 14), "hair", (7, 1.5), tags={"detail", "keepcolor"}))
    # cheeks
    mn = float(E.get("menace", 0.0))
    if mn < 0.3:   # rosy cheeks belong to the mask only
        for sgn in (-1, 1):
            add(F(f"cheek{sgn}", ellipse(cx + sgn * 122, 566 - 6 * E["grin"], 44, 26), "cheek", alpha=0.45 * (1 - mn / 0.3), tags={"flat", "noline", "nosil"}, blur=6))
    # nose
    add(F("nose", path("M 478 430 C 472 480 448 520 452 552 C 458 582 542 582 548 552 C 552 520 528 480 522 430 Z"), "nose"))
    for sgn in (-1, 1):
        add(S(f"nostril{sgn}", bez((cx + sgn * 30, 540), (cx + sgn * 52, 548), (cx + sgn * 50, 574), (cx + sgn * 24, 578), 14), "skin_shade", (2, 6, 2), tags={"detail"}))
    add(F("nose_hi", ellipse(486, 540, 12, 9, rot=-0.4), "eye_white", alpha=0.5, tags={"flat", "noline", "nosil"}))
    # the grin
    g, lop, op = E["grin"], E["lop"], E["open"] + 0.5 * talk * (0.5 + 0.5 * math.sin(t * 23))
    lc = (cx - 92 - 14 * g, 618 - 26 * g * (1 - lop * 0.3) + chew * 6)
    rc = (cx + 92 + 14 * g, 618 - 26 * g * (1 + lop) + chew * 6)
    mid = 640 + 22 * g + chew * 4
    upper = bez(lc, (cx - 50, mid - 18 * g), (cx + 50, mid - 18 * g), rc, 40)
    if op > 0.05:
        lower = bez(rc, (cx + 50, mid + 70 * op), (cx - 50, mid + 70 * op), lc, 40)
        add(F("mouth_open", np.vstack([upper, lower]), "mouth"))
        add(F("teeth", np.vstack([upper, upper[::-1] + (0, 22)]), "teeth", clip="mouth_open", tags={"flat", "detail"}))
        add(F("tongue", ellipse(cx, mid + 64 * op, 60, 28 * op + 4), "cheek", clip="mouth_open", tags={"flat", "detail"}))
    add(S("mouth", upper, "ink", (3, 10, 3)))
    for sgn, c in ((-1, lc), (1, rc)):   # corner tucks
        add(S(f"tuck{sgn}", bez(c, (c[0] + sgn * 10, c[1] - 2), (c[0] + sgn * 14, c[1] - 12), (c[0] + sgn * 10, c[1] - 22), 10), "ink", (5, 1.5), tags={"detail"}))
        add(S(f"fold{sgn}", bez((cx + sgn * 56, 556), (cx + sgn * 96, 568), (cx + sgn * 112, 590 - 10 * g), (c[0] + sgn * 12, c[1] - 6), 20), "skin_shade", (2, 7, 3), tags={"detail"}))
    add(S("lip", bez((cx - 34, mid + 24 + 60 * op), (cx - 10, mid + 32 + 60 * op), (cx + 10, mid + 32 + 60 * op), (cx + 34, mid + 24 + 60 * op), 12), "skin_shade", (1.5, 5, 1.5), tags={"detail"}))
    add(S("chin", bez((cx - 40, 712), (cx - 14, 722), (cx + 14, 722), (cx + 40, 712), 12), "skin_shade", (1.5, 5, 1.5), tags={"detail"}))
    add(S("dchin", bez((cx - 110, 728), (cx - 50, 772), (cx + 50, 772), (cx + 110, 728), 20), "skin_shade", (1.5, 6, 1.5), clip="!suit" if suit else None, tags={"detail"}))

    # ---------------- hard underlight (the man under the mask) ----------------
    if mn > 0:
        UL = "#2a2238"   # cold violet shadow: reads as shadow, not as hair
        add(F("ul_top", path("M 280 80 L 720 80 L 720 452 C 620 480 380 480 280 452 Z"), UL, clip="face", alpha=0.36 * mn, blur=26, tags={"flat", "noline", "nosil"}))
        for sgn in (-1, 1):   # the sockets fall into shadow; the eyes sit in two dark pits
            add(F(f"ul_sock{sgn}", ellipse(cx + sgn * 104, 428, 84, 52), UL, clip="face", alpha=0.62 * mn, blur=14, tags={"flat", "noline", "nosil"}))
            # the brows throw their shadow UP the forehead
            add(F(f"ul_browsh{sgn}", ellipse(cx + sgn * 110, 300 - E["raise_"] - (E.get("brow_up", 0) if sgn > 0 else 0), 96, 30, rot=-sgn * 0.12), UL, clip="face", alpha=0.5 * mn, blur=12, tags={"flat", "noline", "nosil"}))
        add(F("ul_nose_sh", path("M 470 300 L 530 300 L 520 470 L 480 470 Z"), UL, clip="face", alpha=0.4 * mn, blur=14, tags={"flat", "noline", "nosil"}))
        for k, (x, y, rx_, ry_) in enumerate(((500, 706, 150, 44), (cx - 150, 640, 60, 70), (cx + 150, 640, 60, 70), (500, 600, 70, 22))):
            add(F(f"ul_lit{k}", ellipse(x, y, rx_, ry_), "#ffd79a", clip="face", alpha=0.42 * mn, blur=22, tags={"flat", "noline", "nosil"}))
        add(F("ul_hair", path("M 300 60 L 700 60 L 700 330 L 300 330 Z"), UL, clip="hair_cap", alpha=0.22 * mn, blur=20, tags={"flat", "noline", "nosil"}))
    # ---------------- eyes (small, behind the big lenses) ----------------
    eyes = E["eyes"]
    lk = (look[0] * 10, look[1] * 6)
    for sgn in (-1, 1):
        ex, ey = cx + sgn * 102, 432
        mode = eyes
        if eyes == "wink": mode = "closed" if sgn < 0 else "smile"
        if shut > 0.5 and mode in ("open", "side", "smile", "hooded", "hooded_side"): mode = "closed"
        if mode in ("hooded", "hooded_side"):   # flat heavy lid, half an iris, watching: the smile stops here
            sx = lk[0] + (13 if mode == "hooded_side" else 0)
            lid = ey - 3 + (5 if sgn > 0 and E.get("brow_up", 0) < 10 else 0)
            ew = ellipse(ex, ey + 2, 31, 15, n=60)
            ew = np.column_stack([ew[:, 0], np.maximum(ew[:, 1], lid + (ew[:, 0] - ex) * 0.05 * sgn)])
            add(F(f"eyew{sgn}", ew, "eye_white", tags={"silhole"}))
            add(F(f"pupil{sgn}", ellipse(ex + sx, ey + 4 + lk[1], 12, 12), "eye", clip=f"eyew{sgn}", tags={"detail"}))
            add(F(f"glintp{sgn}", ellipse(ex + sx + 4, ey + 1, 3, 2.5), "eye_white", clip=f"eyew{sgn}", tags={"detail", "flat", "noline"}))
            add(S(f"lidup{sgn}", np.array([(ex - 36, lid + 1 - 3 * sgn), (ex, lid), (ex + 36, lid + 1 + 3 * sgn)]), "eye", (5, 8, 5)))
            add(S(f"hood{sgn}", bez((ex - 34, lid - 12), (ex - 10, lid - 22), (ex + 14, lid - 20), (ex + 40, lid - 6), 14), "skin_shade", (1.5, 5, 2.5), tags={"detail"}))
            add(S(f"bag{sgn}", bez((ex - 26, ey + 26), (ex - 6, ey + 34), (ex + 12, ey + 34), (ex + 30, ey + 24), 12), "skin_shade", (1, 4, 1), tags={"detail"}))
        elif mode == "smile":
            add(S(f"eye{sgn}", bez((ex - 32, ey + 8), (ex - 14, ey - 18), (ex + 14, ey - 18), (ex + 32, ey + 8), 16), "eye", (4, 12, 4), tags={"silhole"}))
            add(S(f"crow{sgn}", bez((ex + sgn * 34, ey + 4), (ex + sgn * 44, ey + 14), (ex + sgn * 46, ey + 20), (ex + sgn * 44, ey + 28), 8), "skin_shade", (2, 1), tags={"detail"}))
        elif mode == "closed":
            add(S(f"eye{sgn}", bez((ex - 32, ey - 4), (ex - 14, ey + 14), (ex + 14, ey + 14), (ex + 32, ey - 4), 16), "eye", (4, 11, 4), tags={"silhole"}))
        elif mode in ("open", "side"):
            sx = lk[0] + (14 if mode == "side" else 0)
            add(F(f"eyew{sgn}", ellipse(ex, ey, 31, 19 if mode == "open" else 11), "eye_white", tags={"silhole"}))
            add(F(f"pupil{sgn}", ellipse(ex + sx, ey + lk[1], 12, 12), "eye", clip=f"eyew{sgn}", tags={"detail"}))
            add(S(f"lidup{sgn}", bez((ex - 30, ey + 2), (ex - 12, ey - 20 + (8 if mode == "side" else 0)), (ex + 12, ey - 20 + (8 if mode == "side" else 0)), (ex + 30, ey + 2), 16), "eye", (2, 6, 2), tags={"detail"}))
    # ---------------- glasses ----------------
    gl = float(E["glare"])
    lensm = E.get("lens")
    LCOL = {"ticker": "#07130c", "white": "#fffcef", "gold": "#e2a72e"}
    for sgn in (-1, 1):
        lx = cx + sgn * 104
        rot = sgn * 0.06
        if lensm in LCOL:   # opaque: no eyes at all
            add(F(f"lens{sgn}", superellipse(lx, 430, 92, 78, 3.0, 120, rot), LCOL[lensm], alpha=1.0,
                  tags={"flat", "noline", "silhole", "keepcolor"} | ({"glow"} if lensm == "white" else set())))
            if lensm == "gold":
                add(F(f"goldlow{sgn}", np.array([(lx - 120, 470), (lx + 120, 440), (lx + 120, 540), (lx - 120, 540)]), "#7a4710", alpha=0.75, clip=f"lens{sgn}", blur=8, tags={"flat", "noline", "nosil", "keepcolor"}))
                add(F(f"goldhi{sgn}", np.array([(lx - 110, 390), (lx + 120, 350), (lx + 120, 372), (lx - 110, 418)]), "#fff1b8", alpha=0.9, clip=f"lens{sgn}", blur=3, tags={"flat", "noline", "nosil", "keepcolor"}))
            continue
        add(F(f"lens{sgn}", superellipse(lx, 430, 92, 78, 3.0, 120, rot), "lens", alpha=0.14 + 0.84 * gl, tags={"flat", "noline", "silhole"}))
        if E.get("menace", 0) > 0:   # the brow's shadow falls across the lens
            add(F(f"lensshadow{sgn}", np.array([(lx - 110, 330), (lx + 110, 330), (lx + 110, 400 + 20 * E["menace"]), (lx - 110, 380 + 30 * E["menace"])]),
                  "ink", alpha=0.35 * E["menace"], clip=f"lens{sgn}", tags={"flat", "noline", "nosil"}, blur=6))
    for sgn in (-1, 1):
        lx = cx + sgn * 104
        # glare streaks
        for k, (off, wd) in enumerate(((-40, 22), (2, 9), (34, 30)) if lensm not in ("ticker", "gold") else ()):
            g0 = np.array([(lx - 120 + off, 520), (lx - 120 + off + wd, 520), (lx + 40 + off + wd, 330), (lx + 40 + off, 330)])
            add(F(f"glare{sgn}{k}", g0, "lens_glare", alpha=(0.18 + 0.55 * gl) * (0.45 if E["eyes"].startswith("hooded") else 1.0), clip=f"lens{sgn}", tags={"flat", "noline", "nosil"}))
        if lensm == "ticker" or (lensm is None and gl > 0.5):
            lines = ticker or TICKER
            sp = 40.0
            off = (t * 46) % sp
            items = []
            for k in range(6):
                s_ = lines[(k + int(t * 46 / sp) + (3 if sgn > 0 else 0)) % len(lines)]
                items.append((s_, lx, 352 + k * sp - off, 31, "mono"))
            col = "#93ffb4" if lensm == "ticker" else "#1d6a2c"
            add(TX(f"tick{sgn}", items, col, alpha=1.0 if lensm == "ticker" else min(1, (gl - 0.5) * 2.2), clip=f"lens{sgn}",
                   tags={"mirror", "flat", "nosil", "keepcolor"} | ({"glow"} if lensm == "ticker" else set())))
        fl = float(E.get("flare", 0.0))
        if fl < 0.02: fl = 0.0
        if lensm == "gold" or fl > 0:   # the glint: a four-point star on the upper rim of the lens
            k_ = max(fl, 0.55 if lensm == "gold" else 0.0)
            gx, gy = lx + 46 * (1 if sgn < 0 else 0.6), 372
            L_ = 70 + 260 * k_
            star = np.array([(gx - L_, gy), (gx - 16, gy - 12), (gx, gy - L_ * 0.45), (gx + 16, gy - 12), (gx + L_, gy), (gx + 16, gy + 12), (gx, gy + L_ * 0.45), (gx - 16, gy + 12)])
            add(F(f"flare_star{sgn}", star, "#fff6d8", alpha=min(1.0, 0.4 + k_) if lensm == "gold" else min(1.0, 1.5 * k_), tags={"glow", "flat", "noline", "keepcolor", "nosil"}))
        if fl > 0:
            add(F(f"flare_lens{sgn}", superellipse(lx, 430, 92, 78, 3.0, 120, rot), "#fffef6", alpha=fl, tags={"glow", "flat", "noline", "keepcolor", "nosil"}))
            add(F(f"flare_bloom{sgn}", superellipse(lx, 430, 150, 130, 3.0, 120, rot), "#fff2c8", alpha=0.55 * fl, blur=26, tags={"glow", "flat", "noline", "keepcolor", "nosil"}))
    for sgn in (-1, 1):
        lx = cx + sgn * 104
        rot = sgn * 0.06
        add(F(f"frame{sgn}", [superellipse(lx, 430, 104, 90, 3.0, 140, rot), superellipse(lx, 430, 90, 76, 3.0, 140, rot)], "frame"))
        add(S(f"temple{sgn}", np.array([(cx + sgn * 204, 410), (cx + sgn * 214, 404)]), "frame", 12))
    add(S("bridge", bez((cx - 22, 420), (cx - 10, 404), (cx + 10, 404), (cx + 22, 420), 12), "frame", 13))
    # ---------------- brows (on top of the frame) ----------------
    rz, tl = E["raise_"], E["tilt"]
    bu = float(E.get("brow_up", 0.0))
    for sgn in (-1, 1):
        up = bu if sgn > 0 else 0.0     # one brow raised and arched: the skeptic, the appraiser
        tl_ = tl if sgn < 0 or bu < 1 else max(tl, -0.1)
        inner = (cx + sgn * 30, 340 - rz - 26 * tl_ - up * 0.55)
        outer = (cx + sgn * 190, 352 - rz + 14 * tl_ - 8 - up * 0.8)
        pts = (inner, outer) if sgn > 0 else (outer, inner)
        add(F(f"brow{sgn}", brow_shape(pts[0][0], pts[0][1], pts[1][0], pts[1][1], 26 + up * 0.9, 30, 8, hseed("brow", sgn)), "brow"))
        for k in range(4):   # stray brow hairs
            bx = lerp(inner[0], outer[0], 0.15 + 0.2 * k); byy = lerp(inner[1], outer[1], 0.15 + 0.2 * k) - 34
            add(S(f"browhair{sgn}{k}", bez((bx, byy + 14), (bx + sgn * 6, byy), (bx + sgn * 16, byy - 6), (bx + sgn * 24, byy - 4), 8), "brow", (4, 1), tags={"detail"}))
    # head moves a hair after the body
    for p in parts[H0:]:
        if p.geom is not None: p.geom = T(p.geom, 0, hy + (by + 26) * 0.5 + 22)
        if p.text: p.text = [(st, x, y + hy + (by + 26) * 0.5 + 22, sz, fn) for st, x, y, sz, fn in p.text]
    # camera: 3/4, tilt, from below, leaning in
    yaw, low, roll, lean = (float(E.get(k, 0.0)) for k in ("yaw", "roll", "low", "lean")) if False else \
        (float(E.get("yaw", 0.0)), float(E.get("low", 0.0)), float(E.get("roll", 0.0)), float(E.get("lean", 0.0)))
    if yaw or low or roll or lean:
        for i, p in enumerate(parts):
            head_ = i >= H0
            d = _depth_of(p.name) if head_ else "suit"
            yw, rl, ln = (yaw, roll, lean) if head_ else (yaw * 0.35, roll * 0.25, 0.0)
            def xf(g, d=d, yw=yw, rl=rl, ln=ln):
                return _head_xf(g, 0.0 if d == "suit" else d, yw, low, rl, ln)
            if p.geom is not None:
                p.geom = [xf(g) for g in p.geom] if isinstance(p.geom, list) else xf(p.geom)
            if p.text:
                q = xf(np.array([(x, y) for _, x, y, _, _ in p.text]))
                p.text = [(st, float(q[j, 0]), float(q[j, 1]), sz * (1 + 0.1 * low), fn) for j, (st, x, y, sz, fn) in enumerate(p.text)]
    if yaw:
        for sgn in (-1, 1):
            hyy = 22.0
            a_ = _head_xf(np.array([(cx + sgn * 206, 410 + hyy)]), 225.0, yaw, low, roll, lean)[0]
            b_ = _head_xf(np.array([(cx + sgn * 190, 452 + hyy)]), "ear", yaw, low, roll, lean)[0]
            near = sgn * yaw < 0       # the side turned toward us shows the whole arm
            if near:
                add(S(f"templearm{sgn}", np.array([a_, lerp(a_, b_, 0.5) + (0, -4), b_]), "frame", (11, 9, 7)))
        for p in parts:
            if p.name.startswith("temple") and not p.name.startswith("templearm"): p.alpha = 0.0
    if yaw or low or roll or lean:
        if low > 0:   # from below: we see the nostrils and the underside of the chin
            for sgn in (-1, 1):
                q = _head_xf(ellipse(cx + sgn * 20, 574 + 22, 9 * (0.4 + low), 4 * (0.4 + low), rot=sgn * 0.35), 265.0, yaw, low, roll, lean)
                add(F(f"nostrilhole{sgn}", q, "skin_shade", alpha=0.9, tags={"detail", "flat", "noline"}))
    return parts

def oracle_profile(t=0.0, expr="smile", blink=None, suit=True, **over):
    """THE ORACLE in profile, facing right (turnaround / walk-ons)."""
    E = dict(EXPR[expr]); E.update(over)
    by = 3.0 * math.sin(t * TAU * 0.25) - 26
    shut = blink_curve(t, 4.1, 0.16, 0.9) if blink is None else blink
    parts, zc = [], [0]
    def add(p): p.z = zc[0]; zc[0] += 1; parts.append(p)
    if suit:
        add(F("suit", T(path("M 250 1100 C 250 960 270 860 330 820 C 380 790 430 780 470 772 L 600 772 C 640 800 664 860 680 940 "
                            "C 690 1000 694 1060 694 1100 Z"), 0, by), "suit"))
        add(F("collar", T(path("M 470 772 L 600 772 L 640 820 L 560 830 L 480 800 Z"), 0, by), "shirt"))
        add(F("lapel", T(path("M 600 772 L 640 820 L 690 1000 L 650 1010 L 600 860 Z"), 0, by), "suit_shade"))
        add(F("tie", T(path("M 604 800 L 640 812 L 676 940 L 652 950 Z"), 0, by), "tie"))
        add(F("arm", T(path("M 330 840 C 300 900 300 1000 312 1100 L 470 1100 C 470 1000 450 900 420 840 Z"), 0, by), "suit_shade"))
    P0 = len(parts)
    add(F("neck", path("M 450 620 L 600 640 L 610 790 L 460 790 Z"), "skin_shade"))
    face = path("M 470 128 C 570 128 636 196 646 296 C 650 336 652 366 660 396 C 696 444 728 498 724 536 "
                "C 720 566 690 574 664 568 C 668 586 670 600 660 612 C 668 632 670 662 652 692 C 626 732 566 744 520 734 "
                "C 476 726 450 700 440 668 C 380 650 330 600 316 520 C 300 430 300 330 318 260 C 344 170 400 128 470 128 Z")
    add(F("face", face, "skin"))
    add(F("face_shade", path("M 420 560 C 470 640 540 700 640 700 L 600 760 L 400 760 Z"), "skin_shade", clip="face", tags={"flat", "noline"}, alpha=0.6))
    add(F("hair_back", fluff(path("M 470 116 C 380 118 318 170 304 260 C 290 340 296 430 318 510 C 340 560 380 590 420 600 "
                                  "C 404 540 396 470 400 420 C 396 360 372 300 376 240 C 380 190 410 150 440 128 C 448 120 458 116 470 116 Z"),
                             10, hseed("hb"), 2 * math.sin(t * 1.2)), "hair"))
    for k in range(4):
        add(S(f"comb{k}", bez((440 - 20 * k, 150 + 20 * k), (400 - 20 * k, 170 + 30 * k), (370 - 10 * k, 230 + 50 * k), (350, 300 + 60 * k), 16), "hair_shade", (1, 3, 1), clip="hair_back", tags={"detail", "flat"}))
    for k in range(5):   # thin strands combed back over the dome
        x0 = 600 - k * 34
        add(S(f"strand{k}", bez((x0, 150 + 6 * k), (x0 - 50, 140 + 4 * k), (x0 - 110, 150 + 6 * k), (x0 - 160, 176 + 12 * k), 14), "hair", (2, 6, 3), tags={"keepcolor", "detail"}))
    for k in range(3):
        x0, y0 = 330 + 10 * k, 330 + 70 * k
        add(S(f"fly{k}", bez((x0, y0), (x0 - 50, y0 - 10), (x0 - 70, y0 + 10 + 4 * math.sin(t + k)), (x0 - 78, y0 + 34), 12), "hair", (3, 1), tags={"detail", "keepcolor"}))
    add(F("ear", ellipse(440, 478, 36, 64, rot=0.15), "skin"))
    add(S("earin", ellipse(444, 480, 18, 40, rot=0.15, a0=-1.4, a1=2.2), "skin_shade", (2, 6, 2), tags={"detail"}))
    add(F("cheek", ellipse(590, 560, 40, 26), "cheek", alpha=0.45, tags={"flat", "noline", "nosil"}, blur=6))
    g, op = E["grin"], E["open"]
    corner = (618, 600 - 22 * g)
    add(S("mouth", bez((662, 604), (650, 612 + 6 * g), (630, 612), corner, 14), "ink", (6, 3), tags={"silhole"}))
    add(S("fold", bez((650, 548), (612, 552), (596, 574), (604, 620 - 8 * g), 14), "skin_shade", (2, 6, 2), tags={"detail"}))
    add(S("dchin", bez((560, 736), (600, 752), (630, 740), (650, 712), 12), "skin_shade", (1.5, 5, 1.5), tags={"detail"}))
    for k in range(3):
        add(S(f"fore{k}", bez((560, 236 + 22 * k), (590, 230 + 22 * k), (616, 232 + 22 * k), (634, 240 + 22 * k), 10), "skin_shade", (1, 3.5, 1), tags={"detail", "flat"}))
    # eye behind lens
    mode = "closed" if shut > 0.5 else E["eyes"]
    if mode in ("smile", "wink"):
        add(S("eye", bez((610, 444), (620, 432), (634, 432), (642, 442), 10), "eye", (3, 6, 3)))
    elif mode == "closed":
        add(S("eye", bez((610, 438), (620, 448), (634, 448), (642, 438), 10), "eye", (3, 6, 3)))
    elif mode != "none":
        add(F("eyew", ellipse(630, 440, 12, 12), "eye_white"))
        add(F("pupil", ellipse(636, 440, 7, 8), "eye"))
    # glasses: lens edge-on, temple to the ear
    add(F("lens", superellipse(668, 440, 26, 84, 3.0, 80, 0.12), "lens", alpha=0.3 + 0.6 * E["glare"], tags={"flat", "noline"}))
    add(F("frame", [superellipse(668, 440, 34, 92, 3.0, 100, 0.12), superellipse(668, 440, 22, 78, 3.0, 100, 0.12)], "frame"))
    add(S("temple", np.array([(650, 398), (560, 404), (470, 420), (452, 432), (446, 460)]), "frame", (14, 12, 10)))
    rz, tl = E["raise_"], E["tilt"]
    add(F("brow", brow_shape(560, 350 - rz + 10 * tl, 664, 344 - rz - 10 * tl, 18, 32, 9, hseed("pbrow")), "brow"))
    add(F("nose", path("M 650 380 C 690 440 730 500 724 536 C 720 566 690 574 664 568 C 660 540 656 470 650 380 Z"), "nose"))
    add(S("nostril", bez((672, 550), (684, 540), (700, 546), (702, 560), 10), "skin_shade", (2, 5, 2), tags={"detail"}))
    for p in parts[P0:]:
        if p.geom is not None: p.geom = T(p.geom, 0, 22 + (by + 26) * 0.5)
    return parts

def oracle_back(t=0.0, turn=0.0, suit=True):
    """THE ORACLE from behind: a bald crown with a few combed strands, a white horseshoe fringe low
    round the back, flyaway wisps catching the light, the ears, the thin glasses arms running over
    the ears and hooking behind them, and the lenses (wider than his head) poking out both sides."""
    by = 3.0 * math.sin(t * TAU * 0.25) - 26
    parts, zc = [], [0]
    def add(p): p.z = zc[0]; zc[0] += 1; parts.append(p)
    cx = 500 + 14 * turn
    if suit:
        add(F("suit", T(path("M 130 1100 C 140 930 210 852 330 818 C 382 804 420 790 442 772 L 558 772 "
                            "C 580 790 618 804 670 818 C 790 852 860 930 870 1100 Z"), 0, by), "suit"))
        add(S("seam", T(np.array([(500, 800), (500, 1100)]), 0, by), "suit_shade", 4, tags={"detail"}))
        add(F("collar", T(path("M 382 786 C 440 800 560 800 618 786 L 640 826 C 560 846 440 846 360 826 Z"), 0, by), "shirt"))
    # glasses first: from behind the fronts are hidden by the head, only the lens ends poke out
    for sgn in (-1, 1):
        lx = cx + sgn * 166 - 16 * turn
        add(F(f"frame{sgn}", [superellipse(lx, 414, 100, 84, 3.2, 140), superellipse(lx, 414, 84, 68, 3.2, 140)], "frame"))
        add(F(f"lens{sgn}", superellipse(lx, 414, 84, 68, 3.2, 140), "lens", alpha=0.35, tags={"flat", "noline", "silhole"}))
    # the head from behind: a broad bald dome narrowing into the nape (no chin)
    skull = path("M 500 132 C 600 132 672 200 678 306 C 684 400 676 470 656 530 C 640 576 626 600 622 630 "
                 "L 628 760 L 372 760 L 378 630 C 374 600 360 576 344 530 C 324 470 316 400 322 306 C 328 200 400 132 500 132 Z")
    for sgn in (-1, 1):
        add(F(f"ear{sgn}", ellipse(cx + sgn * 186, 470, 26, 56, rot=sgn * 0.25), "skin"))
        add(S(f"earrim{sgn}", ellipse(cx + sgn * 188, 470, 17, 42, rot=sgn * 0.25, a0=-1.4 if sgn > 0 else 1.7, a1=1.4 if sgn > 0 else 4.5), "skin_shade", (1.5, 5, 1.5), tags={"detail"}))
    add(F("skull", skull, "skin"))
    add(F("crown_hi", ellipse(cx - 30, 230, 110, 70, rot=-0.2), "#fff1dc", alpha=0.45, clip="skull", blur=18, tags={"flat", "noline", "nosil"}))
    add(F("skull_shade", path("M 600 200 C 690 320 690 520 600 690 L 720 700 L 720 200 Z"), "skin_shade", alpha=0.45, clip="skull", tags={"flat", "noline"}))
    add(F("nape", path("M 360 640 L 640 640 L 640 780 L 360 780 Z"), "skin_shade", alpha=0.55, clip="skull", tags={"flat", "noline"}))
    for k in range(2):   # an old man's neck folds
        add(S(f"neckfold{k}", bez((410, 690 + 26 * k), (460, 700 + 26 * k), (540, 700 + 26 * k), (590, 690 + 26 * k), 16), "skin_shade", (1, 4, 1), tags={"detail"}))
    # white horseshoe fringe: ear to ear round the back, at ear level, ragged at the nape
    fr = path("M 310 352 C 370 318 436 304 500 302 C 564 304 630 318 690 352 C 712 400 712 470 690 520 "
              "C 676 566 650 596 632 616 L 630 652 C 560 640 440 640 370 652 L 368 616 C 350 596 324 566 310 520 C 288 470 288 400 310 352 Z")
    add(F("fringe", fluff(fr, 16, hseed("fringe"), 2 * math.sin(t * 1.2), scallops=30), "hair"))
    for sgn in (-1, 1):   # tufts puffing out over the ears: the head is WIDER at the hair than at the dome
        puff = ellipse(cx + sgn * 196, 430, 40, 70, rot=sgn * 0.3)
        add(F(f"puff{sgn}", fluff(puff, 12, hseed("bpuff", sgn), 2 * math.sin(t * 1.3 + sgn), scallops=12), "hair"))
    r_ = rng_for("fringe_lines")
    for k in range(11):   # short strokes falling down and in toward the nape
        x0 = lerp(350, 650, k / 10) + r_.uniform(-8, 8); y0 = 350 + 60 * abs(k / 10 - 0.5) ** 1.5 * 2 + r_.uniform(0, 20)
        x1 = lerp(x0, 500, 0.35)
        if k % 2: continue
        add(S(f"comb{k}", bez((x0, y0), (x0 + (x1 - x0) * 0.2, y0 + 60), (x1, y0 + 120), (x1, y0 + 160 - 40 * abs(k / 10 - 0.5)), 16), "hair_shade", (0.8, 2.2, 0.8), alpha=0.7, clip="fringe", tags={"detail", "flat"}))
    # three thin strands combed back over the bald crown
    for k in range(3):
        x0 = 462 + 38 * k
        add(S(f"strand{k}", bez((x0 - 16, 150), (x0 - 8, 220), (x0 + 6, 290), (x0 + 14 * (k - 1), 360), 16), "hair", (1.2, 3, 1.2), alpha=0.7, tags={"keepcolor", "detail"}))
    # the glasses arms: from the hinge, over the top of each ear, tip hooked down behind it
    for sgn in (-1, 1):
        ex = cx + sgn * 186
        arm = np.array([(ex + sgn * 66, 404), (ex + sgn * 30, 410), (ex + sgn * 4, 418), (ex - sgn * 12, 436), (ex - sgn * 18, 470), (ex - sgn * 14, 506)])
        add(S(f"arm{sgn}", arm, "frame", (10, 9, 8, 7, 6, 5), tags={"keepcolor"}))
    # flyaway wisps catching the light: a few off the crown, more off the fringe over the ears
    for k, (x0, a_, ln) in enumerate(((452, -0.5, 1.0), (498, 0.1, 1.3), (548, 0.6, 0.9))):
        sw = 5 * math.sin(t * 1.1 + k * 1.3)
        add(S(f"crownw{k}", bez((x0, 136), (x0 + 30 * a_ + sw, 136 - 34 * ln), (x0 + 60 * a_ + sw, 136 - 50 * ln), (x0 + 90 * a_ + sw * 1.5, 136 - 44 * ln), 14), "hair", (5, 1.2), tags={"detail", "keepcolor"}))
    for sgn in (-1, 1):
        for k in range(4):
            x0, y0 = cx + sgn * (168 + 6 * k), 380 + 46 * k
            add(S(f"fly{sgn}{k}", bez((x0, y0), (x0 + sgn * 46, y0 - 22), (x0 + sgn * 66, y0 + 2 + 4 * math.sin(t + k)), (x0 + sgn * 80, y0 + 22), 12), "hair", (3.5, 1), tags={"detail", "keepcolor"}))
    for p in parts:
        if p.name not in ("suit", "seam", "collar") and p.geom is not None: p.geom = T(p.geom, 0, 40 + (by + 26) * 0.5)
        if p.name == "collar": p.z = zc[0] + 1
    return parts

# ---------------- props of the Oracle (generic colours, no logos) ----------------

def cherry_can(cx=500.0, cy=520.0, s=1.0, rot=0.0, name="can", drops=True, t=0.0):
    """a cherry-cola can (maroon, two cherries; no trademark).  (cx, cy) = centre; s=1 -> 340 tall."""
    X, Y = cx, cy
    cx, cy, h, r = 0.0, 0.0, 340.0, 94.0
    parts = []
    top, bot = cy - h / 2, cy + h / 2
    body = path(f"M {cx-r} {top+34} C {cx-r} {top+20} {cx-r*0.86} {top+8} {cx-r*0.82} {top} L {cx+r*0.82} {top} "
                f"C {cx+r*0.86} {top+8} {cx+r} {top+20} {cx+r} {top+34} L {cx+r} {bot-22} C {cx+r} {bot-8} {cx+r*0.9} {bot} {cx+r*0.8} {bot} "
                f"L {cx-r*0.8} {bot} C {cx-r*0.9} {bot} {cx-r} {bot-8} {cx-r} {bot-22} Z")
    parts.append(F(f"{name}_body", body, "can"))
    parts.append(F(f"{name}_shade", rrect(cx + r * 0.35, top, cx + r * 1.1, bot, 4), "can_dark", clip=f"{name}_body", tags={"flat", "noline"}))
    parts.append(F(f"{name}_neck", np.vstack([ellipse(cx, top + 30, r, 10, a0=0, a1=math.pi), [(cx - r * 0.82, top), (cx + r * 0.82, top)]]), "can_metal", clip=f"{name}_body", tags={"flat"}))
    parts.append(F(f"{name}_base", rrect(cx - r, bot - 22, cx + r, bot + 2, 10), "can_metal", clip=f"{name}_body", tags={"flat"}))
    parts.append(F(f"{name}_lid", ellipse(cx, top, r * 0.82, 13), "can_metal"))
    parts.append(F(f"{name}_tab", ellipse(cx + 8, top - 1, 22, 6), "can_hi", tags={"detail", "flat"}))
    parts.append(F(f"{name}_hi", rrect(cx - r * 0.62, top + 40, cx - r * 0.46, bot - 30, 6), "can_hi", alpha=0.45, clip=f"{name}_body", tags={"flat", "noline", "nosil"}))
    # cherries on the face of the can
    for k, (dx, dy) in enumerate(((-22, 40), (16, 56))):
        dy -= 70
        parts.append(S(f"{name}_stem{k}", bez((cx + dx, cy + dy - 18), (cx + dx + 6, cy - 110), (cx + 10, cy - 140), (cx + 6, cy - 154), 12), "leaf", (5, 3), tags={"detail"}))
        parts.append(F(f"{name}_cherry{k}", ellipse(cx + dx, cy + dy, 24, 22), "cherry", tags={"detail"}))
        parts.append(F(f"{name}_cherryhi{k}", ellipse(cx + dx - 8, cy + dy - 8, 6, 5), "can_hi", tags={"detail", "flat", "noline", "nosil"}))
    parts.append(F(f"{name}_leaf", path(f"M {cx+6} {cy-154} C {cx+30} {cy-180} {cx+60} {cy-170} {cx+70} {cy-160} C {cx+50} {cy-144} {cx+24} {cy-144} {cx+6} {cy-154} Z"), "leaf", tags={"detail"}))
    parts.append(F(f"{name}_band", rrect(cx - r, cy + 110, cx + r, cy + 122, 2), "can_metal", alpha=0.8, clip=f"{name}_body", tags={"flat", "noline"}))
    if drops:  # condensation beads that catch light
        r0 = rng_for(name, "drops")
        for k in range(14):
            x = cx + r0.uniform(-r * 0.85, r * 0.3); y = r0.uniform(top + 50, bot - 40) + (t * 6 * (k % 3 == 0)) % 30
            parts.append(F(f"{name}_drop{k}", ellipse(x, y, r0.uniform(2.5, 5), r0.uniform(3.5, 7)), "can_hi", alpha=0.7, clip=f"{name}_body", tags={"detail", "flat", "noline", "nosil"}))
    return place(parts, X, Y, s, rot)

def burger_bag(cx=500.0, cy=520.0, w=300.0, h=380.0, crumple=0.0, mark=False, name="bag", band=True):
    """the breakfast bag: brown kraft paper, folded top, a plain red band (generic, no mark).
    mark=True adds a hand-drawn golden double hump that READS AS A REAL TRADEMARK: off by default,
    only for a film that has cleared it."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    parts = []
    r0 = rng_for(name)
    top = [(x0 + 4, y0 + 40)]
    for k in range(9):   # zig-zag folded crown
        x = lerp(x0 + 4, x1 - 4, (k + 0.5) / 9)
        top.append((x, y0 + (8 if k % 2 == 0 else 28) + r0.uniform(-6, 6) + crumple * r0.uniform(-20, 20)))
    top.append((x1 - 4, y0 + 40))
    body = np.vstack([A(top), [(x1, y0 + 60), (x1 + 6, y1), (x0 - 6, y1), (x0, y0 + 60)]])
    parts.append(F(f"{name}_body", body, "bag"))
    parts.append(F(f"{name}_side", np.array([(x1 - 46, y0 + 60), (x1, y0 + 60), (x1 + 6, y1), (x1 - 40, y1)]), "bag_dark", clip=f"{name}_body", tags={"flat", "noline"}))
    parts.append(F(f"{name}_fold", rrect(x0, y0 + 56, x1, y0 + 74, 3), "bag_dark", clip=f"{name}_body", alpha=0.7, tags={"flat", "noline"}))
    if band or mark:
        parts.append(F(f"{name}_band", rrect(x0 - 6, cy - 10, x1 + 6, cy + 70, 2), "bag_red", clip=f"{name}_body", tags={"flat"}))
    if mark:
        hump = np.vstack([bez((cx - 50, cy + 52), (cx - 48, cy - 10), (cx - 6, cy - 10), (cx, cy + 30), 14),
                          bez((cx, cy + 30), (cx + 6, cy - 10), (cx + 48, cy - 10), (cx + 50, cy + 52), 14)[1:]])
        parts.append(S(f"{name}_mark", hump, "arch", 12, tags={"detail", "keepcolor"}))
    for k in range(4):   # crumple creases
        x = r0.uniform(x0 + 20, x1 - 60); y = r0.uniform(y0 + 90, y1 - 40)
        parts.append(S(f"{name}_crease{k}", np.array([(x, y), (x + r0.uniform(-30, 30), y + r0.uniform(20, 60))]), "bag_dark", (1, 3, 1), tags={"detail", "flat"}))
    return parts

def newspaper(cx=500.0, cy=500.0, w=520.0, h=380.0, rot=0.0, folded=True, name="paper", seed=0, print_alpha=1.0):
    """a broadsheet: masthead bar, rules, grey columns and a photo block -- no legible words."""
    parts = []
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    sheet = np.array([(x0, y0 + 6), (x1, y0), (x1 + 4, y1), (x0 - 2, y1 + 4)])
    parts.append(F(f"{name}_sheet", sheet, "newsprint"))
    r0 = rng_for(name, seed)
    parts.append(F(f"{name}_mast", rrect(x0 + 24, y0 + 22, x1 - 24, y0 + 22 + h * 0.08, 2), "news_ink", alpha=print_alpha, tags={"detail", "flat"}))
    parts.append(S(f"{name}_rule", np.array([(x0 + 24, y0 + 30 + h * 0.1), (x1 - 24, y0 + 30 + h * 0.1)]), "news_ink", 3, alpha=print_alpha, tags={"detail", "flat", "keepcolor"}))
    ncol = 5
    cw = (w - 48) / ncol
    yb = y0 + 46 + h * 0.1
    parts.append(F(f"{name}_photo", rrect(x0 + 24 + cw * 2, yb, x0 + 24 + cw * 4 - 10, yb + h * 0.34, 2), "news_ink", alpha=0.55 * print_alpha, tags={"detail", "flat"}))
    parts.append(F(f"{name}_head", rrect(x0 + 24, yb, x0 + 24 + cw * 2 - 10, yb + h * 0.06, 2), "news_ink", alpha=0.85 * print_alpha, tags={"detail", "flat"}))
    for c in range(ncol):
        for k in range(int((y1 - yb - 30) / 13)):
            y = yb + 10 + h * 0.07 + k * 13
            if 2 <= c <= 3 and y < yb + h * 0.36: continue
            if c < 2 and y < yb + h * 0.07: continue
            ln = cw - 14 - (r0.uniform(0, cw * 0.5) if r0.random() < 0.15 else 0)
            parts.append(S(f"{name}_l{c}_{k}", np.array([(x0 + 24 + c * cw, y), (x0 + 24 + c * cw + ln, y)]), "news_ink", 3.4,
                           alpha=0.55 * print_alpha, tags={"detail", "flat", "keepcolor"}))
    if folded:
        parts.append(S(f"{name}_crease", np.array([(cx, y0 + 4), (cx + 2, y1 + 2)]), "news_ink", 2, alpha=0.35, tags={"detail", "flat"}))
    if rot: parts = place(parts, rot=rot, pivot=(cx, cy))
    return parts

def ukulele(cx=500.0, cy=520.0, s=1.0, rot=-0.5, strum=0.0, t=0.0, name="uke"):
    """a ukulele (pineapple-free: classic figure-eight).  strum>0 makes the strings shiver."""
    parts = []
    body = np.vstack([ellipse(0, 120, 130, 120, a0=-0.25 * math.pi, a1=1.25 * math.pi, n=60),
                      ellipse(0, -60, 96, 92, a0=0.72 * math.pi, a1=2.28 * math.pi, n=60)])
    parts.append(F(f"{name}_body", body, "uke"))
    parts.append(F(f"{name}_shade", ellipse(40, 140, 110, 110), "uke_dark", alpha=0.35, clip=f"{name}_body", tags={"flat", "noline"}))
    parts.append(F(f"{name}_hole", ellipse(0, 10, 40, 40), "uke_hole"))
    parts.append(F(f"{name}_neck", rrect(-22, -470, 22, -110, 6), "uke_dark"))
    parts.append(F(f"{name}_head", path("M -34 -600 L 34 -600 L 28 -470 L -28 -470 Z"), "uke_dark"))
    for k in range(4):
        y = -580 + k * 30
        for sg in (-1, 1):
            parts.append(F(f"{name}_peg{k}{sg}", ellipse(sg * 46, y, 14, 7), "can_metal", tags={"detail"}))
    for k in range(9):
        parts.append(S(f"{name}_fret{k}", np.array([(-22, -460 + k * 38), (22, -460 + k * 38)]), "can_metal", 3, tags={"detail", "flat", "keepcolor"}))
    parts.append(F(f"{name}_bridge", rrect(-50, 150, 50, 166, 4), "uke_dark", tags={"detail"}))
    for k in range(4):
        x = -15 + k * 10
        amp = strum * 5 * math.sin(t * 90 + k * 1.3) * math.exp(-0.0)
        ys = np.linspace(-590, 158, 40)
        xs = x + amp * np.sin(np.pi * (ys + 590) / 748)
        parts.append(S(f"{name}_str{k}", np.column_stack([xs, ys]), "string", 2.2, tags={"detail", "flat", "keepcolor"}))
    return place(parts, cx, cy, s, rot, pivot=(0.0, 0.0))

# ---------------- the hand with the can ----------------

HAND_BOX = (250, 262, 1050, 762)

def _bony_finger(x_root, y, length, th, curl, seed, name, role="hand", bend=0.0, dir=math.pi):
    """a long old finger lying across, root at the right, tip to the left: three phalanges that
    thin between swollen knuckles, a long nail, the tip curling round (curl) the far edge."""
    r0 = rng_for(name, seed)
    L = [0.42, 0.33, 0.25]
    xs, ys = [x_root], [y]
    for k, l in enumerate(L):   # segment ends, each bends a little more
        ang = dir + bend * (k + 1) * 0.08 + (curl if k == 2 else 0.0)
        xs.append(xs[-1] + l * length * math.cos(ang)); ys.append(ys[-1] + l * length * math.sin(ang))
    spine = np.column_stack([xs, ys])
    # sample along the spine; width swells at the joints (u = 0, .42, .75) and thins between
    n = 60
    u = np.linspace(0, 1, n)
    pts = np.column_stack([np.interp(u * 3, np.arange(4), spine[:, 0]), np.interp(u * 3, np.arange(4), spine[:, 1])])
    cum = np.concatenate([[0], np.cumsum([0.42, 0.33, 0.25])])
    joints = cum[:-1]
    w = th * (0.86 - 0.18 * u)
    for j in joints[1:]:
        w = w + th * 0.16 * np.exp(-((u - j) / 0.05) ** 2)
    w = w * (1 - 0.35 * np.clip((u - 0.9) / 0.1, 0, 1) ** 2)
    parts = [S(name, pts, role, w * 2, tags=set())]
    for k, j in enumerate(joints[1:]):   # knuckle wrinkles
        i = int(j * (n - 1))
        px, py = pts[i]
        for q in (-1, 0, 1):
            parts.append(S(f"{name}_wr{k}{q}", bez((px + 6 * q - 3, py - th * 0.7), (px + 6 * q - 7, py - th * 0.2), (px + 6 * q - 7, py + th * 0.2), (px + 6 * q - 3, py + th * 0.7), 8),
                           "hand_shade", (0.8, 2.6, 0.8), tags={"detail", "flat"}))
    tx, ty = pts[-6]
    ang = math.atan2(pts[-1][1] - pts[-8][1], pts[-1][0] - pts[-8][0])
    parts.append(F(f"{name}_nail", ellipse(tx + 4 * math.cos(ang), ty + 4 * math.sin(ang) - th * 0.15, th * 0.62, th * 0.42, rot=ang), "#efd9c4", tags={"detail"}))
    return parts

def oracle_hand_can(t=0.0, lift=0.0, tilt=0.0, squeeze=0.0):
    """the Oracle's hand round a cherry cola: long, bony, spotted old fingers wrapped across the can,
    tips curling round its far edge, thumb over the top; the can and hand fill the frame, the cuff and
    sleeve are a sliver at the right.  lift 0..1 raises and tilts toward an unseen mouth (top-left).
    In silhouette the light shows between the fingers and round the curled tips."""
    ang = -0.5 * lift + tilt
    dy = -110 * lift
    parts = []
    parts.append(F("sleeve", path("M 880 330 L 1300 250 L 1300 900 L 880 760 Z"), "suit"))
    parts.append(F("cuff", path("M 830 372 L 900 356 L 908 744 L 836 730 Z"), "shirt"))
    parts.append(F("cufflink", ellipse(868, 560, 10, 13), "tie_dot", tags={"detail"}))
    cs = 1.28
    parts += cherry_can(520, 520, cs, name="can", t=t)
    # back of the hand behind the knuckles: veined, spotted, thin skin over tendons
    back = path("M 640 446 C 680 420 720 404 760 412 C 800 420 830 440 856 470 C 866 540 866 610 852 660 "
                "C 820 690 760 712 700 706 C 670 700 650 690 640 680 Z")
    parts.append(F("hand_back", back, "hand"))
    for k in range(4):   # the big knuckles at the finger roots
        parts.append(F(f"knuckle{k}", ellipse(686 - 6 * k, 470 + 50 * k, 30, 24), "hand"))
        parts.append(S(f"knwr{k}", ellipse(690 - 6 * k, 470 + 50 * k, 16, 10, a0=2.4, a1=3.9), "hand_shade", (1, 3, 1), tags={"detail", "flat"}))
    for k in range(4):
        parts.append(S(f"tendon{k}", bez((842, 430 + 70 * k), (790, 440 + 62 * k), (730, 456 + 56 * k), (676, 470 + 52 * k), 14), "hand_shade", (1, 4, 1.5), tags={"detail", "flat"}))
    parts.append(S("vein", bez((846, 520), (800, 500), (760, 560), (712, 540), 16), "#9fb0c8", (2, 5, 2), alpha=0.6, tags={"detail", "flat", "nosil"}))
    # four long fingers stacked across the front of the can, small light gaps between them
    sp = 50
    for k in range(4):
        y = 470 + k * sp + 3 * squeeze * k
        ln = (338, 358, 346, 300)[k]
        parts += _bony_finger(686 - 6 * k, y, ln, 21 - 1.2 * k, curl=-1.1 + 0.1 * k, seed=k, name=f"finger{k}", bend=0.6)
        if k < 3:   # the gap between this finger and the next lets light through in silhouette
            gy = y + sp / 2
            parts.append(S(f"fgap{k}", np.array([(650, gy), (560, gy + 3), (400, gy + 10)]), "can_dark", (2, 5, 3), alpha=0.5, tags={"detail", "flat", "silhole"}))
    # the thumb over the top of the can, its tip toward us
    parts += _bony_finger(730, 430, 250, 25, curl=0.5, seed=9, name="thumb", bend=-0.8, dir=math.pi + 0.42)
    r0 = rng_for("spots")
    for k in range(14):   # age spots and freckles on the back of the hand and the fingers
        x = r0.uniform(470, 840); y = r0.uniform(420, 700)
        parts.append(F(f"spot{k}", ellipse(x, y, r0.uniform(3, 9), r0.uniform(3, 7), rot=r0.uniform(0, 3)), "#a8693f", alpha=0.45, tags={"detail", "flat", "noline", "nosil"}))
    return place(parts, 0, dy, 1.0, ang, pivot=(760.0, 600.0))

# ---------------- the Oracle's hands at work (he never does anything wrong) ----------------

def stack(base, *more):
    """concatenate part lists so each later list draws in front of everything before it."""
    out = list(base)
    z = max([p.z for p in out], default=0) + 1
    for m in more:
        for p in m: p.z = z + p.z
        out += m
        z = max([p.z for p in out], default=0) + 1
    return out

def oracle_hand(pose="flat", t=0.0, name="oh", cuff=True):
    """the Oracle's old hand in local units (wrist at (0,0), fingers toward -x).  pose:
    'flat'  back of the hand, fingers out long and relaxed (stroking a lid);
    'pinch' thumb and index pinching (a knob), the other fingers curled under;
    'palm'  palm up and open (receiving coins).  Long bony fingers, age spots, a white cuff and
    the navy sleeve behind the wrist."""
    parts = []
    if cuff:
        parts.append(F(f"{name}_sleeve", path("M 60 -120 L 520 -170 L 520 170 L 60 120 Z"), "suit"))
        parts.append(F(f"{name}_cuff", path("M 10 -92 L 80 -100 L 86 100 L 14 92 Z"), "shirt"))
        parts.append(F(f"{name}_link", ellipse(48, 0, 9, 11), "tie_dot", tags={"detail"}))
    if pose == "palm":
        palm = path("M 20 -70 C -60 -86 -150 -80 -200 -60 C -226 -30 -226 30 -200 64 C -140 84 -60 84 20 70 Z")
        parts.append(F(f"{name}_palm", palm, "hand"))
        parts.append(F(f"{name}_hollow", ellipse(-100, 4, 80, 40), "hand_shade", alpha=0.45, clip=f"{name}_palm", blur=8, tags={"flat", "noline", "nosil"}))
        for k, (p0, p1, p2, p3) in enumerate((((-190, -30), (-130, -10), (-60, -20), (0, -40)), ((-190, 20), (-120, 30), (-60, 20), (-10, 0)), ((-60, -60), (-80, -10), (-70, 30), (-30, 60)))):
            parts.append(S(f"{name}_pl{k}", bez(p0, p1, p2, p3, 12), "hand_shade", (1, 3.5, 1), tags={"detail", "flat"}))
        for k in range(4):   # fingers point left, tips curling up a little (cupped)
            y = -48 + 32 * k
            parts += _bony_finger(-196, y, (210, 232, 222, 180)[k], 17 - k, curl=-0.5, seed=20 + k, name=f"{name}_f{k}", bend=-0.4)
        parts += _bony_finger(-20, -66, 190, 21, curl=-0.4, seed=29, name=f"{name}_th", bend=-0.6, dir=math.pi + 0.55)
    else:
        back = path("M 20 -76 C -40 -90 -110 -84 -150 -64 C -170 -30 -170 30 -150 66 C -110 84 -40 84 20 76 Z")
        parts.append(F(f"{name}_back", back, "hand"))
        for k in range(4):
            parts.append(S(f"{name}_ten{k}", bez((10, -54 + 36 * k), (-40, -52 + 34 * k), (-90, -52 + 34 * k), (-140, -54 + 36 * k), 12), "hand_shade", (1, 3.5, 1.5), tags={"detail", "flat"}))
        parts.append(S(f"{name}_vein", bez((14, 10), (-30, -6), (-60, 30), (-100, 14), 14), "#9fb0c8", (2, 4, 2), alpha=0.6, tags={"detail", "flat", "nosil"}))
        if pose == "flat":
            for k in range(4):
                y = -54 + 36 * k
                parts.append(F(f"{name}_kn{k}", ellipse(-150, y, 22, 18), "hand"))
                parts += _bony_finger(-150, y, (260, 286, 276, 226)[k], 16 - k, curl=0.25, seed=30 + k, name=f"{name}_f{k}", bend=0.5 + 0.25 * (k - 1.5), dir=math.pi + 0.08 * (k - 1.5))
            parts += _bony_finger(-30, -74, 170, 20, curl=0.2, seed=39, name=f"{name}_th", bend=0.3, dir=math.pi + 0.5)
        else:   # pinch: index and thumb forward, the rest curled into the palm
            for k in range(1, 4):
                y = -20 + 30 * k
                parts.append(F(f"{name}_curl{k}", path(f"M -150 {y-18} C -200 {y-20} -224 {y-4} -224 {y+12} C -224 {y+30} -196 {y+34} -150 {y+20} Z"), "hand"))
                parts.append(S(f"{name}_cw{k}", np.array([(-196, y - 14), (-198, y + 20)]), "hand_shade", (1, 2.5, 1), tags={"detail", "flat"}))
            parts += _bony_finger(-150, -40, 200, 17, curl=0.55, seed=41, name=f"{name}_idx", bend=0.4)
            parts += _bony_finger(-40, -76, 210, 20, curl=0.6, seed=42, name=f"{name}_th", bend=0.2, dir=math.pi + 0.28)
    r0 = rng_for(name, "spots")
    for k in range(10):
        parts.append(F(f"{name}_sp{k}", ellipse(r0.uniform(-180, 10), r0.uniform(-60, 60), r0.uniform(3, 8), r0.uniform(3, 6)), "#a8693f", alpha=0.45, tags={"detail", "flat", "noline", "nosil"}))
    return parts

def pot_lid(cx=500.0, cy=540.0, rx=340.0, ry=72.0, glass=True, name="lid"):
    """a domed lid on the pot (glass by default, so the frog shows through), with a knob."""
    dome = np.vstack([ellipse(cx, cy, rx + 6, ry + 4, a0=0, a1=math.pi, n=60), ellipse(cx, cy - 10, rx + 6, ry + 300, a0=math.pi, a1=TAU, n=80)])
    parts = [F(f"{name}_dome", dome, "glass_pot" if glass else "pot", alpha=0.32 if glass else 1.0, tags={"flat"} if glass else set()),
             S(f"{name}_rim", ellipse(cx, cy, rx + 6, ry + 4), "frame", 10, tags={"closed"}),
             F(f"{name}_hi", path(f"M {cx-280} {cy-60} C {cx-260} {cy-220} {cx-160} {cy-330} {cx-40} {cy-360} L {cx-44} {cy-336} C {cx-150} {cy-310} {cx-236} {cy-210} {cx-258} {cy-56} Z"), "steam", alpha=0.7, tags={"flat", "noline", "nosil"}),
             S(f"{name}_edge", ellipse(cx, cy - 10, rx + 6, ry + 300, a0=math.pi, a1=TAU, n=80), "glass_pot", 5, alpha=0.9, tags={"flat", "detail"}),
             F(f"{name}_knobstem", rrect(cx - 18, cy - 396, cx + 18, cy - 366, 4), "frame"),
             F(f"{name}_knob", ellipse(cx, cy - 404, 52, 20), "frame")]
    return parts

STROKE_BOX = (40, 60, 1240, 960)

def oracle_stroke_lid(t=0.0, heat=0.5, period=3.2):
    """his hand strokes the glass lid of the frog's pot, slow and fond, while the frog smiles
    up through the glass.  Back-and-forth along the dome every `period` s."""
    u = 0.5 - 0.5 * math.cos(TAU * t / period)
    a = math.pi * lerp(1.6, 1.36, u)        # the hand rides the dome's curve, fingers along its tangent
    px, py = 500 + 346 * math.cos(a), 530 + 372 * math.sin(a)
    tx_, ty_ = 346 * math.sin(a), -372 * math.cos(a)
    rot = math.atan2(-ty_, -tx_)
    return stack(frog(t, heat=heat, arms=False), pot_lid(),
                 place(oracle_hand("flat", t, name="sh"), px + 230, py + 6, 0.95, rot, pivot=(-230.0, -6.0)))

BURNER_BOX = (40, 120, 1160, 1260)

def stove_knob(cx=500.0, cy=1120.0, r=70.0, turn=0.0, name="knob"):
    """the burner knob on the stove front: notch ticks round it and a pointer; turn 0..1 = off..high."""
    parts = [F(f"{name}_panel", rrect(cx - 600, cy - 140, cx + 700, cy + 220, 10), "burner"),
             F(f"{name}_plate", ellipse(cx, cy, r + 30, r + 30), "can_metal", tags={"flat"})]
    for k in range(9):   # notches (no words): small ticks, a tiny flame at the high end
        a = math.radians(-220 + 260 * k / 8)
        p0 = (cx + (r + 38) * math.cos(a), cy + (r + 38) * math.sin(a)); p1 = (cx + (r + 54 + 8 * (k % 2 == 0)) * math.cos(a), cy + (r + 54 + 8 * (k % 2 == 0)) * math.sin(a))
        parts.append(S(f"{name}_tick{k}", np.array([p0, p1]), "can_hi", 5, tags={"detail", "flat", "keepcolor"}))
    a = math.radians(40)
    parts += [F(f"{name}_hiflame", flame_tongue(cx + (r + 78) * math.cos(a), cy + (r + 78) * math.sin(a) + 14, 22, 34), "flame_core", tags={"flat"})]
    ang = math.radians(-220 + 260 * turn)
    knob = [F(f"{name}_body", ellipse(0, 0, r, r), "frame"), F(f"{name}_grip", rrect(-r * 0.95, -18, r * 0.95, 18, 10), "can_dark"),
            S(f"{name}_pointer", np.array([(r * 0.25, 0), (r * 0.9, 0)]), "can_hi", 8, tags={"keepcolor"})]
    parts += place(knob, cx, cy, 1.0, ang)
    return parts

def oracle_burner(t=0.0, turn=0.5, heat=None):
    """his hand turns the burner knob up a notch while the frog, above, keeps smiling.
    turn 0..1 (animate it in notches); heat follows turn unless given."""
    h = (0.15 + 0.85 * turn) if heat is None else heat
    ang = math.radians(-220 + 260 * turn)
    hp = place(oracle_hand("pinch", t, name="bh"), 0, 0, 0.82, 0.0)
    return stack(stove_knob(500, 1120, 70, turn), frog(t, heat=h),
                 place(hp, 500 + 70 + 150, 1120 + 10, 1.0, (ang - math.radians(-90)) * 0.35, pivot=(-220, 0)))

PALM_BOX = (40, 80, 1180, 820)

def coins_to_palm(t=0.0, k=0.5, n=7, close=0.0):
    """coins sliding off a ledge into his upturned palm and stacking: k 0..1 how many have arrived
    (in order), close 0..1 the fingers fold over them at the end."""
    parts = []
    parts.append(F("ledge", np.array([(-200, 200), (520, 300), (520, 330), (-200, 230)]), "wood"))
    parts.append(F("ledge_top", np.array([(-200, 186), (520, 286), (520, 300), (-200, 200)]), "wood_hi", tags={"flat"}))
    hand = oracle_hand("palm", t, name="ph")
    for p in hand:
        if close > 0 and "_f" in p.name and p.geom is not None:   # fingers fold up and back over the coins
            p.geom = T(p.geom, rot=0.5 * close, pivot=(-196, 0), sx=1 - 0.6 * close)
    parts = stack(parts, place(hand, 900, 560, 1.15, 0.0))
    for i in range(n):
        u = float(np.clip(k * n - i, 0, 1))
        if u <= 0:   # still waiting on the ledge
            x, y = 380 - 60 * (i - k * n), 268 - 8 * (i - k * n); spin, tilt = 0.4, 0.4
            if x < -150: continue
        elif u < 1:  # slide off the end, fall, land in the palm
            if u < 0.4:
                v = u / 0.4; x, y = lerp(380, 520, v), lerp(268, 290, v); spin, tilt = 0.4, 0.4
            else:
                v = (u - 0.4) / 0.6
                x, y = lerp(520, 790, v), lerp(290, 552 - 10 * i, v * v); spin, tilt = 0.4 + 6 * v, lerp(0.4, 0.42, v)
        else:        # stacked in the palm
            x, y = 790 + 6 * math.sin(i * 1.7), 552 - 10 * i; spin, tilt = 0.0, 0.38
        parts = stack(parts, coin(x, y, 40, spin=spin, tilt=tilt, seed=i, name=f"pc{i}"))
    return parts

# ---------------- his shadow on the wall behind the workers ----------------

def worker(t=0.0, x=0.0, phase=0.0, carry=True, name="w", tone=0):
    """a small working figure (hard hat, overalls), walking with a box.  Generic, dignified,
    no ethnic features: a shape and a gait."""
    skins = ("#e0b08a", "#b07a52", "#7a4e32", "#d8a070")
    u = (t * 1.4 + phase) % 1.0
    sw = math.sin(u * TAU)
    bob = 4 * abs(math.cos(u * TAU))
    y0 = 0 - bob
    parts = []
    for sgn in (-1, 1):
        hip = (x + 4 * sgn, y0 - 150)
        foot = (x + 34 * sgn * sw, 0)
        knee = (lerp(hip[0], foot[0], 0.5) + 10, -75 - bob * 0.5)
        parts.append(S(f"{name}_leg{sgn}", np.array([hip, knee, foot]), "suit_shade", (26, 22, 20)))
        parts.append(F(f"{name}_boot{sgn}", ellipse(foot[0] + 10, -6, 20, 10), "ink"))
    parts.append(F(f"{name}_body", rrect(x - 30, y0 - 270, x + 30, y0 - 140, 18), "#3e6f8c"))
    parts.append(F(f"{name}_strap", rrect(x - 22, y0 - 262, x + 22, y0 - 200, 6), "#2f5872", tags={"flat"}))
    parts.append(F(f"{name}_head", ellipse(x + 4, y0 - 300, 26, 30), skins[tone % 4]))
    parts.append(F(f"{name}_hat", np.vstack([ellipse(x + 4, y0 - 312, 32, 24, a0=math.pi, a1=TAU, n=30), [(x + 42, y0 - 310), (x - 34, y0 - 310)]]), "load2"))
    if carry:
        parts.append(F(f"{name}_box", rrect(x + 10, y0 - 250, x + 84, y0 - 190, 4), "bag"))
        parts.append(S(f"{name}_arm", np.array([(x + 4, y0 - 250), (x + 30, y0 - 214), (x + 40, y0 - 210)]), "#3e6f8c", (18, 16)))
    else:
        parts.append(S(f"{name}_arm", np.array([(x, y0 - 250), (x - 20 * sw, y0 - 200), (x - 26 * sw, y0 - 170)]), "#3e6f8c", (18, 16)))
    return parts

SHADOW_BOX = (0, 0, 1920, 1080)

def shadow_wall_bg(t=0.0):
    """a factory wall (brick courses, a high window band) and the floor."""
    parts = [F("swall", np.array([(-20, -20), (1940, -20), (1940, 860), (-20, 860)]), "wall_side", tags={"flat"}),
             F("sfloor", np.array([(-20, 860), (1940, 860), (1940, 1100), (-20, 1100)]), "step", tags={"flat"})]
    for j in range(18):
        y = 40 + j * 46
        parts.append(S(f"course{j}", np.array([(-20, y), (1940, y)]), "wall_dark", 2, alpha=0.25, tags={"detail", "flat"}))
    return parts

def cast_shadow(cv, parts, view, k=0.72, blur=5.0, col="#1d1420", glint=True, t=0.0):
    """throw a character's shadow onto whatever is already on the canvas: the union of its parts
    multiplied in (silhouette holes, such as the lenses, stay lit).  glint adds the glasses' glint."""
    tmp = Canvas(cv.W, cv.H, bg=np.ones((cv.H, cv.W, 3), np.float32))
    render(tmp, parts, "silhouette", view, t=t, pal={"ink": "#000000"}, opts={"rim_light": 0.0})
    m = 1.0 - tmp.rgb.mean(axis=2)
    if blur > 0: m = cv2.GaussianBlur(m, (0, 0), blur)
    m = np.clip(m, 0, 1)[..., None]
    cv.rgb = cv.rgb * (1 - k * m) + _c(col)[None, None, :] * k * m * 0.5
    return m

def render_shadow_wall(cv, t=0.0, view=None, grow=0.0, workers=6, style="cutout", expr="watch", glint=0.0, pal=None):
    """THE ORACLE AS A SHADOW: the factory wall, his head and shoulders thrown huge across it (3/4,
    from below, the glasses' lenses the only light in the dark), and small workers walking under it.
    grow 0..1 lets the shadow loom larger and lean in; glint 0..1 flares the lenses.  Draws straight
    onto the canvas (the shadow is a multiply, not parts)."""
    W, H = cv.W, cv.H
    view = view or fit(SHADOW_BOX, W, H, 0.0)
    render(cv, shadow_wall_bg(t), style, view, t=t, pal=pal)
    s0, tx0, ty0 = view
    k = 1.55 + 0.5 * smoothstep(0, 1, grow)
    o = oracle(t, expr, blink=0.0, low=0.8, glare=0.0, flare=0.0)
    sv = (s0 * k, tx0 + s0 * (1260 - 500 * k) - s0 * 120 * grow, ty0 + s0 * (60 - 300 * k + 90 * grow))
    m = cast_shadow(cv, o, sv, k=0.78, blur=4.0 * s0 * k + 2, t=t)
    if glint > 0.02:   # the lenses flare in the shadow
        g = [p for p in oracle(t, expr, blink=0.0, low=0.8, flare=glint) if p.name.startswith("flare")]
        render(cv, g, "silhouette", sv, t=t)
    for i in range(workers):
        x = (150 + i * 330 + 70 * t) % 2200 - 150
        render(cv, place(worker(t, 0.0, phase=i * 0.37, carry=(i % 3 != 2), name=f"w{i}", tone=i), x, 900, 1.0), style, view, t=t, pal=pal)
    return cv

def _fist(cx, cy, s=1.0, side=1, name="fist", over_edge=True, rot=0.0):
    """an old fist seen from behind (back of the hand toward us): four knuckle bumps, the fingers
    curled over an edge (paper) or round a can, the thumb on our side.  Reads in silhouette by
    its knuckle bumps and the light gap between thumb and fingers."""
    parts = []
    back = path("M -34 -6 C -36 -30 -20 -42 0 -42 C 22 -42 38 -30 36 -6 L 32 40 C 20 52 -20 52 -30 40 Z")
    parts.append(F(f"{name}_back", back, "hand"))
    for k in range(4):   # knuckles along the top, fingers curling over
        x = -24 + 16 * k
        parts.append(F(f"{name}_k{k}", ellipse(x, -40 + 3 * abs(k - 1.5), 10, 12), "hand"))
        if over_edge:
            parts.append(F(f"{name}_tip{k}", rrect(x - 7, -62, x + 7, -36, 6), "hand"))
    thumb = path("M -30 4 C -52 0 -62 -14 -58 -30 C -54 -40 -44 -38 -42 -28 C -40 -18 -34 -12 -26 -12 Z")
    parts.append(F(f"{name}_thumb", thumb if side > 0 else mirror(thumb, 0.0), "hand"))
    parts.append(S(f"{name}_tend", bez((-14, 40), (-12, 10), (-10, -10), (-8, -30), 10), "hand_shade", (1, 3, 1), tags={"detail", "flat"}))
    parts.append(S(f"{name}_tend2", bez((12, 40), (12, 10), (14, -10), (16, -30), 10), "hand_shade", (1, 3, 1), tags={"detail", "flat"}))
    parts.append(F(f"{name}_spot", ellipse(4, 10, 5, 4), "hand_shade", alpha=0.6, tags={"detail", "flat", "noline", "nosil"}))
    out = parts if side > 0 else place(parts, 0, 0, 1.0)
    return place(out, cx, cy, s, rot)

# ---------------- the silhouette at the desk (variant b) ----------------

DESK_BOX = (0, 0, 1920, 1080)

def oracle_desk(t=0.0, pose="paper", turn=0.0, lamp=True, sip=None, skyline=True):
    """THE ORACLE from behind, at his desk before a tall window.  pose: 'paper' (reading the
    broadsheet against the light), 'coke' (raises the can; sip 0..1 or automatic), 'still'.
    Built for silhouette but renders in every medium."""
    parts, zc = [], [0]
    def add(p): p.z = zc[0]; zc[0] += 1; parts.append(p)
    def addl(ps):
        for p in ps: add(p)
    win = (560, 110, 1360, 770)
    if skyline:   # Omaha far away: grain elevators, a tower, water tank -- haze-toned
        sk = [rrect(600, 600, 640, 770, 4), rrect(642, 590, 682, 770, 4), rrect(684, 604, 724, 770, 4), rrect(596, 572, 730, 604, 2),
              rrect(1180, 470, 1236, 770, 2), rrect(1196, 430, 1220, 470, 2), rrect(1100, 640, 1170, 770, 2), rrect(1250, 600, 1320, 770, 2),
              rrect(760, 680, 900, 770, 2), ellipse(960, 640, 34, 24), rrect(954, 660, 966, 770, 1), rrect(1000, 690, 1090, 770, 2)]
        for i, g in enumerate(sk):
            add(F(f"sky{i}", g, "distant", alpha=0.42, tags={"nosil", "silshow", "flat", "noline"}))
    add(F("wall", [np.array([(-10, -10), (1930, -10), (1930, 1090), (-10, 1090)]),
                   np.array([(win[0], win[1]), (win[2], win[1]), (win[2], win[3]), (win[0], win[3])])], "wall_dark", tags={"flat"}))
    for k in range(8):   # venetian blind, half lowered
        y = win[1] + 12 + k * 24
        add(F(f"slat{k}", rrect(win[0], y, win[2], y + 9, 2), "wood_dark", tags={"flat"}))
    add(S("cord", np.array([(win[2] - 60, win[1]), (win[2] - 60, 520)]), "wood_dark", 3, tags={"flat"}))
    for x in (826, 1094):
        add(F(f"mull{x}", rrect(x - 9, win[1], x + 9, win[3], 2), "wood_dark", tags={"flat"}))
    add(F("transom", rrect(win[0], 432, win[2], 450, 2), "wood_dark", tags={"flat"}))
    add(F("sill", rrect(win[0] - 30, win[3] - 6, win[2] + 30, win[3] + 30, 4), "wood_dark"))
    # the man (oracle_back, scaled) behind the chair back
    head = oracle_back(t, turn=turn, suit=True)
    k = 0.56
    hx, hy = 960 - 500 * k, 236
    man = place(head, hx, hy, k, rot=0.03 * turn, pivot=(0.0, 0.0), prefix="m_")
    if pose == "paper":   # the broadsheet held open IN FRONT of him, against the light; his fists on its edges
        rustle = 4 * math.sin(t * 2.1) * math.sin(t * 0.7)
        sag = 10 + 3 * math.sin(t * 1.3)
        pw, ptop, pbot = 400, 520 + rustle, 830
        sheet = np.array([(960 - pw, ptop + sag), (960, ptop - 4), (960 + pw, ptop + sag), (960 + pw - 8, pbot), (960, pbot + 6), (960 - pw + 8, pbot)])
        addl(newspaper(960, (ptop + pbot) / 2, 2 * pw, pbot - ptop, rot=0.0, name="np", print_alpha=0.55))
        for p in parts:
            if p.name == "np_sheet": p.geom = sheet
            if p.name.startswith("np_"): p.tags |= {"nosil", "silshow"}
        add(S("np_fold", np.array([(960, ptop - 4), (962, pbot + 6)]), "news_ink", 3, alpha=0.4, tags={"nosil", "silshow", "detail", "flat"}))
        for sgn in (-1, 1):   # sleeves: shoulder -> elbow (down and out) -> fist at the paper's edge
            sh = (960 + sgn * 170, 730); el = (960 + sgn * 300, 830); fx, fy = 960 + sgn * (pw - 26), 640 + rustle
            add(S(f"arm{sgn}", np.array([sh, lerp(np.array(sh), np.array(el), 0.5) + (sgn * 8, 0), el, lerp(np.array(el), np.array((fx, fy)), 0.6), (fx, fy + 30)]), "suit", (74, 70, 62, 54, 46)))
            add(F(f"cuffp{sgn}", ellipse(fx, fy + 40, 30, 16, rot=sgn * 0.3), "shirt"))
            addl(_fist(fx, fy, 1.0, sgn, name=f"fist{sgn}", over_edge=True, rot=sgn * 1.5708))
    addl(man)
    if pose == "coke":   # the can lifted beside his head in a fist, tipping toward his mouth; never hidden by the head
        s_ = (0.5 - 0.5 * math.cos(min(1, cyc(t, 5.0) * 2.4) * TAU)) if sip is None else sip
        hx_, hy_ = 1190 - 50 * s_, 700 - 200 * s_
        rot = -0.15 - 0.6 * s_
        add(S("arm1", np.array([(1110, 735), (1220, 790), (1270, 770 - 40 * s_), (hx_ + 26, hy_ + 64)]), "suit", (74, 66, 56, 48)))
        add(F("cuffc", ellipse(hx_ + 18, hy_ + 58, 30, 18, rot=0.5), "shirt"))
        cs = 0.42
        addl(cherry_can(hx_, hy_ - 20, cs, rot=rot, name="hcan", drops=False))
        rim = [F("hcan_lid", ellipse(0, -170, 80, 18), "can_metal", tags={"detail"}),
               S("hcan_rimhole", ellipse(0, -164, 70, 10), "can_hi", 7, tags={"detail", "silhole", "closed"}),
               S("hcan_shine", np.array([(-52, -120), (-52, 120)]), "can_hi", 14, tags={"detail", "silhole"}),
               S("hcan_base", ellipse(0, 168, 84, 14, a0=0, a1=math.pi), "can_hi", 6, tags={"detail", "silhole"})]
        addl(place(rim, hx_, hy_ - 20, cs, rot))
        addl(_fist(hx_ + 6, hy_ + 18, 1.0, 1, name="cfist", over_edge=False, rot=rot - 1.5708))
    # chair back in front of him
    add(F("chair", path("M 790 1080 L 800 720 C 800 660 840 640 960 640 C 1080 640 1120 660 1120 720 L 1130 1080 Z"), "cushion"))
    for i in range(3):
        for j in range(4):
            add(F(f"tuft{i}{j}", ellipse(850 + j * 74 + 37 * (i % 2), 700 + i * 60, 6, 6), "ink", alpha=0.6, tags={"detail", "flat", "silhole"} if False else {"detail", "flat"}))
    # desk + things on it
    add(F("desk", np.array([(150, 850), (1770, 850), (1920, 1090), (0, 1090)]), "wood"))
    add(F("desk_edge", np.array([(150, 850), (1770, 850), (1776, 868), (144, 868)]), "wood_hi", tags={"flat"}))
    if lamp:
        add(F("lamp_glow", np.array([(330, 720), (510, 720), (600, 870), (240, 870)]), "window_lit", alpha=0.35, tags={"glow", "nosil", "flat", "noline"}, blur=18))
        add(F("lamp_base", ellipse(420, 858, 70, 14), "frame"))
        add(S("lamp_stem", np.array([(420, 850), (420, 730)]), "frame", 12))
        add(F("lamp_shade", path("M 316 742 C 316 690 360 676 420 676 C 480 676 524 690 524 742 Z"), "leaf"))
        add(S("lamp_chain", np.array([(470, 742), (470, 790)]), "can_metal", 3, tags={"detail"}))
    if pose != "coke":
        addl(cherry_can(1300, 806, 0.26, name="dcan", drops=False))
    for k in range(5):
        add(F(f"stack{k}", rrect(1420 + 3 * (k % 2), 830 - 12 * k, 1620 - 2 * (k % 3), 840 - 12 * k, 2), "newsprint"))
    addl(burger_bag(1700, 790, 110, 130, name="dbag"))
    return parts

# =====================================================================================
# THE CAMEL -- a dromedary that paces (near legs move together, as camels do)
# =====================================================================================

CAMEL_BOX = (150, 140, 1010, 900)

def _leg(hip, th1, bend, L1, L2, front):
    k = (hip[0] + L1 * math.sin(th1), hip[1] + L1 * math.cos(th1))
    th2 = th1 - bend if front else th1 - bend
    f = (k[0] + L2 * math.sin(th2), k[1] + L2 * math.cos(th2))
    return k, f

def camel(t=0.0, walk=True, speed=1.0, load=0, blink=None, chew=True, head_turn=0.0):
    """THE CAMEL, side view facing right.  walk: pacing cycle at `speed` strides/s.
    load: 0 bare, 1 saddle blanket, 2+ bundles of loot (the parade bounty of film 02)."""
    ph = (t * speed) % 1.0 if walk else 0.0
    a = TAU * ph
    bob = (5 * abs(math.sin(a)) if walk else 0.0) - 3
    sway = 4 * math.sin(a) if walk else 0.0
    shut = blink_curve(t, 3.7, 0.2, 0.3) if blink is None else blink
    parts, zc = [], [0]
    def add(p): p.z = zc[0]; zc[0] += 1; parts.append(p)
    ground = 862
    def legs(near):
        col = "camel" if near else "camel_dark"
        off = 0.0 if near else 0.5
        for name, hip, front in (("hind", (352 + (0 if near else 22), 540 + bob), False), ("fore", (612 + (0 if near else 22), 540 + bob), True)):
            p = (TAU * (ph + off)) % TAU if walk else 0.5 * math.pi
            th1 = ((0.24 if front else 0.3) * math.cos(p) if walk else 0.0) + (0.02 if front else -0.06)
            swing = math.sin(p - math.pi) if (walk and p > math.pi) else 0.0
            bend = (0.85 if front else 0.6) * swing
            L1, L2 = (150, 170) if front else (160, 165)
            k = (hip[0] + L1 * math.sin(th1), hip[1] + L1 * math.cos(th1))
            th2 = th1 - bend
            f = (k[0] + L2 * math.sin(th2), k[1] + L2 * math.cos(th2))
            lift = 30 * swing
            # keep the stance foot on the ground
            dyf = ground - 16 - f[1]
            k = (k[0], k[1] + dyf * 0.5); f = (f[0], f[1] + dyf - lift)
            # ONE continuous tapered limb (thigh -> knobbly knee -> thin cannon -> fetlock): no ball joints
            n1, n2 = 12, 12
            pts = np.vstack([np.column_stack([np.linspace(hip[0], k[0], n1), np.linspace(hip[1], k[1], n1)]),
                             np.column_stack([np.linspace(k[0], f[0], n2), np.linspace(k[1], f[1], n2)])[1:]])
            u = np.linspace(0, 1, len(pts))
            w0 = 84 if not front else 64
            wd = np.interp(u, [0, 0.3, 0.47, 0.5, 0.53, 0.75, 0.95, 1.0], [w0, 44, 36, 40, 34, 25, 24, 28])
            add(S(f"{name}{near}_leg", pts, col, wd))
            add(F(f"{name}{near}_foot", ellipse(f[0] + 12, f[1] + 6, 32, 13), "camel_dark" if near else "camel_dark"))
    if True:
        add(F("shadow", ellipse(500, ground + 4, 300, 16), "ink", alpha=0.18, tags={"flat", "noline", "nosil"}, blur=6))
    legs(False)
    body = path("M 292 482 C 282 422 320 384 370 372 C 392 300 432 258 474 258 C 524 258 552 306 566 372 "
                "C 616 376 664 402 676 452 C 686 512 654 566 604 576 L 332 576 C 302 566 294 524 292 482 Z")
    body = T(body, 0, bob)
    add(F("tail", T(path("M 296 452 C 270 480 262 520 266 560 L 278 560 C 280 520 288 490 304 470 Z"), sway * 0.6, bob), "camel_dark"))
    add(F("tailtuft", T(ellipse(270, 572, 12, 22), sway, bob), "camel_dark"))
    add(F("body", body, "camel"))
    add(F("belly", T(path("M 330 540 C 420 580 560 580 640 530 L 660 600 L 320 600 Z"), 0, bob), "camel_dark", clip="body", alpha=0.6, tags={"flat", "noline"}))
    add(F("hump_hi", T(ellipse(460, 300, 50, 26, rot=-0.3), 0, bob), "camel_light", clip="body", alpha=0.7, tags={"flat", "noline"}))
    for k in range(5):  # shaggy hump fur
        x = 418 + k * 22
        add(S(f"fur{k}", T(bez((x, 276 + abs(k - 2) * 9), (x + 6, 262 + abs(k - 2) * 9), (x + 14, 258 + abs(k - 2) * 9), (x + 20, 264 + abs(k - 2) * 9), 8), 0, bob), "camel_dark", (3, 1), tags={"detail"}))
    if load >= 1:
        add(F("blanket", T(path("M 380 330 C 420 300 520 300 560 340 L 590 470 L 350 470 Z"), 0, bob), "load", clip=None))
        for k in range(6):
            x = 360 + k * 44
            add(S(f"tassel{k}", T(np.array([(x, 468), (x + 2, 500 + 4 * math.sin(a + k))]), 0, bob), "load2", (5, 2), tags={"detail"}))
            add(F(f"tasselb{k}", T(ellipse(x + 2, 504 + 4 * math.sin(a + k), 7, 9), 0, bob), "load2", tags={"detail"}))
        add(F("blanket_band", T(path("M 368 420 L 582 420 L 586 440 L 364 440 Z"), 0, bob), "load2", clip="blanket", tags={"flat"}))
    for k in range(max(0, load - 1)):   # money sacks slung over the hump, piling up
        side = -1 if k % 2 == 0 else 1
        bx = 470 + side * (70 + 26 * (k // 2)) + 3 * math.sin(a + k); by_ = 400 - 56 * (k // 2) + bob
        sack = path(f"M {bx-14} {by_-58} C {bx-30} {by_-50} {bx-62} {by_-20} {bx-60} {by_+18} C {bx-58} {by_+52} {bx+58} {by_+52} {bx+60} {by_+18} "
                    f"C {bx+62} {by_-20} {bx+30} {by_-50} {bx+14} {by_-58} C {bx+22} {by_-74} {bx+10} {by_-84} {bx} {by_-72} C {bx-10} {by_-84} {bx-22} {by_-74} {bx-14} {by_-58} Z")
        add(F(f"sack{k}", sack, "bag"))
        add(F(f"sackshade{k}", ellipse(bx + 24, by_ + 10, 40, 44), "bag_dark", clip=f"sack{k}", alpha=0.6, tags={"flat", "noline"}))
        add(S(f"sacktie{k}", np.array([(bx - 16, by_ - 56), (bx + 16, by_ - 56)]), "rope", 7, tags={"detail"}))
        add(S(f"sackS{k}", bez((bx + 12, by_ - 8), (bx - 14, by_ - 20), (bx - 16, by_ + 6), (bx, by_ + 10), 10), "load", 7, tags={"detail"}))
        add(S(f"sackS2{k}", bez((bx, by_ + 10), (bx + 16, by_ + 14), (bx + 14, by_ + 38), (bx - 12, by_ + 30), 10), "load", 7, tags={"detail"}))
        add(S(f"sackbar{k}", np.array([(bx, by_ - 30), (bx, by_ + 46)]), "load", 5, tags={"detail"}))
    # neck + head
    hb = bob + 4 * math.sin(a + 0.8)
    neck = path("M 600 396 C 650 410 712 440 742 380 C 756 350 760 320 770 296 L 812 322 C 802 360 800 420 780 470 "
                "C 760 520 720 548 650 548 C 620 540 610 470 600 396 Z")
    add(F("neck", T(neck, 0, hb * 0.6), "camel"))
    add(F("neck_dark", T(path("M 650 548 C 720 548 760 520 780 470 L 800 480 C 780 540 720 570 640 570 Z"), 0, hb * 0.6), "camel_dark", clip="neck", alpha=0.7, tags={"flat", "noline"}))
    head = path("M 756 300 C 764 260 816 250 850 270 C 882 290 904 314 902 338 C 900 360 868 364 846 356 "
                "C 824 350 796 344 776 338 C 760 330 752 316 756 300 Z")
    H0 = len(parts)
    add(F("ear", ellipse(776, 268, 10, 18, rot=-0.6), "camel_dark"))
    add(F("head", head, "camel"))
    jaw = 3 * math.sin(t * TAU * 1.7) if chew else 0.0
    add(F("lip", path(f"M 846 352 C 866 360 896 358 900 344 C 904 362 892 {380 + jaw} 870 {382 + jaw} C 856 {382 + jaw} 846 370 846 352 Z"), "camel_dark"))
    add(S("nostril", bez((884, 312), (892, 316), (896, 322), (896, 330), 8), "ink", (2, 4), tags={"detail"}))
    add(S("mouthline", bez((850, 352), (866, 354), (884, 352), (898, 346), 8), "ink", (2, 4, 2), tags={"detail"}))
    add(F("eye", ellipse(812, 288, 12, 9), "eye_white", tags={"detail", "silhole"}))
    add(F("pupil", ellipse(815, 289, 6, 7), "ink", clip="eye", tags={"detail", "flat"}))
    lid = max(0.45, shut)
    add(F("lid", np.column_stack([ellipse(812, 288, 13, 10)[:, 0], np.minimum(ellipse(812, 288, 13, 10)[:, 1], 278 + 20 * lid)]), "camel_dark", tags={"detail", "flat"}))
    for k in range(4):  # the lashes
        x = 802 + k * 6
        add(S(f"lash{k}", bez((x, 278 + 20 * lid - 2), (x + 2, 284 + 20 * lid), (x + 4, 288 + 20 * lid), (x + 2 + k, 294 + 20 * lid), 6), "ink", (2.5, 1), tags={"detail"}))
    for p in parts[H0:]:
        p.geom = T(p.geom, 0, hb, rot=0.05 * math.sin(a) + head_turn, pivot=(780, 330))
    legs(True)
    return parts

def needle(cx=500.0, cy=500.0, h=900.0, eye=0.12, rot=0.0, name="needle"):
    """a sewing needle, point down.  eye = eye width as a fraction of h (grow it to let the camel through)."""
    w = h * 0.045
    ew = h * eye * 0.5
    sh = path(f"M {cx-w} {cy-h/2+w} C {cx-w} {cy-h/2-w*0.2} {cx+w} {cy-h/2-w*0.2} {cx+w} {cy-h/2+w} L {cx+w*0.8} {cy+h*0.32} "
              f"L {cx} {cy+h/2} L {cx-w*0.8} {cy+h*0.32} Z")
    W_ = max(w * 1.3, ew + w * 0.6)
    sh = path(f"M {cx-W_} {cy-h/2+W_} C {cx-W_} {cy-h/2-W_*0.3} {cx+W_} {cy-h/2-W_*0.3} {cx+W_} {cy-h/2+W_} "
              f"L {cx+w} {cy-h/2+h*0.22} L {cx+w*0.8} {cy+h*0.32} L {cx} {cy+h/2} L {cx-w*0.8} {cy+h*0.32} L {cx-w} {cy-h/2+h*0.22} Z")
    eye_p = ellipse(cx, cy - h / 2 + h * 0.1, max(2.0, ew), h * 0.07)
    parts = [F(f"{name}_shaft", [sh, eye_p], "needle"),
             F(f"{name}_shade", np.array([(cx + 2, cy - h / 2), (cx + W_ * 1.2, cy - h / 2), (cx + W_, cy + h / 2), (cx, cy + h / 2)]), "needle_dark", clip=f"{name}_shaft", alpha=0.6, tags={"flat", "noline"}),
             S(f"{name}_glint", np.array([(cx - w * 0.5, cy - h * 0.2), (cx - w * 0.4, cy + h * 0.3)]), "can_hi", (2, 4, 1), tags={"detail", "flat", "nosil", "keepcolor"}, alpha=0.8)]
    if rot: parts = place(parts, rot=rot, pivot=(cx, cy))
    return parts

# =====================================================================================
# THE LITTLE HOUSE -- $31,500, 1958.  Lights, chimney smoke, a tree that breathes.
# =====================================================================================

HOUSE_BOX = (60, 40, 1000, 880)

def little_house(t=0.0, lights=0.0, smoke=1.0, tree=True, wind=1.0, snow=False, night=0.0):
    """night 0..1 sinks every colour toward blue dusk (lit windows stay warm)."""
    parts, zc = [], [0]
    def add(p):
        p.z = zc[0]; zc[0] += 1
        if night > 0 and isinstance(p.role, str) and p.role not in ("window_lit", "smoke") and "glow" not in p.tags:
            p.role = (p.role, "#1a2238", 0.62 * night)
        parts.append(p)
    lit = float(np.clip(lights, 0, 1))
    win_role = ("window", "window_lit", lit)
    add(F("lawn", path("M 60 770 C 200 706 800 690 1000 740 L 1000 880 L 60 880 Z"), "lawn"))
    add(F("shadow", ellipse(560, 760, 380, 26), "ink", alpha=0.18, tags={"flat", "noline", "nosil"}, blur=8))
    # smoke first (behind the chimney top)
    for k in range(int(6 * smoke)):
        u = cyc(t, 4.0, k / 6)
        x = 700 + 50 * u + 30 * math.sin(t * 0.8 + k) * u * wind + 80 * u * u * wind
        y = 200 - 260 * u
        r = 18 + 60 * u
        add(F(f"smoke{k}", fluff(ellipse(x, y, r, r * 0.8), r * 0.18, hseed("smk", k), scallops=7), "smoke",
              alpha=(1 - u) * 0.85 * min(1, u * 6), tags={"flat", "nosil", "silshow"} if False else {"flat"}))
    add(F("chimney", rrect(676, 150, 730, 330, 2), "chimney"))
    add(F("chimney_cap", rrect(668, 140, 738, 160, 2), "roof_dark"))
    for k in range(4):
        add(S(f"brick{k}", np.array([(680, 180 + k * 26), (726, 180 + k * 26)]), "roof_dark", 2.5, tags={"detail", "flat"}))
    # side wall (receding), then roof plane, then the front gable
    add(F("side", np.array([(560, 440), (840, 410), (840, 680), (560, 722)]), "wall_side"))
    for k, (x0, x1) in enumerate(((610, 680), (730, 800))):
        def wy(x, y): return y - (x - 560) * 30 / 280
        q = np.array([(x0, wy(x0, 500)), (x1, wy(x1, 500)), (x1, wy(x1, 610)), (x0, wy(x0, 610))])
        add(F(f"swin{k}", q, win_role, tags={"silhole"}))
        add(S(f"swinbar{k}", np.array([((x0 + x1) / 2, wy((x0 + x1) / 2, 500)), ((x0 + x1) / 2, wy((x0 + x1) / 2, 610))]), "trim", 5, tags={"detail"}))
        add(S(f"swinsill{k}", np.array([(x0 - 6, wy(x0 - 6, 614)), (x1 + 6, wy(x1 + 6, 614))]), "trim", 8, tags={"detail"}))
    add(F("roof", np.array([(400, 262), (690, 232), (870, 412), (560, 450)]), "roof"))
    for k in range(6):   # shingle courses
        u = (k + 1) / 7
        p0 = (lerp(400, 560, u), lerp(262, 450, u)); p1 = (lerp(690, 870, u), lerp(232, 412, u))
        add(S(f"shingle{k}", np.array([p0, p1]), "roof_dark", 3, tags={"detail", "flat"}))
    add(F("front", np.array([(240, 450), (400, 290), (560, 450), (560, 722), (240, 722)]), "wall"))
    add(F("gable_trim", path("M 226 462 L 400 270 L 574 462 L 560 470 L 400 300 L 240 470 Z"), "roof_dark"))
    add(F("found", rrect(232, 706, 568, 748, 2), "step"))
    add(F("found_side", np.array([(560, 706), (846, 668), (846, 716), (560, 748)]), "step"))
    add(F("found_side", np.array([(560, 706), (850, 668), (850, 694), (560, 734)]), "step"))
    # door with a little hood, front windows, round gable window
    add(F("door", rrect(368, 586, 432, 722, 4), "door"))
    add(F("knob", ellipse(420, 656, 5, 5), "tie_dot", tags={"detail"}))
    add(F("hood", np.array([(352, 586), (400, 552), (448, 586)]), "roof_dark"))
    add(F("step1", rrect(352, 722, 448, 738, 2), "step"))
    for k, x0 in enumerate((270, 462)):
        add(F(f"fwin{k}", rrect(x0, 520, x0 + 68, 640, 2), win_role, tags={"silhole"}))
        add(S(f"fwinbar{k}", np.array([(x0 + 34, 520), (x0 + 34, 640)]), "trim", 5, tags={"detail"}))
        add(S(f"fwinbar2{k}", np.array([(x0, 580), (x0 + 68, 580)]), "trim", 5, tags={"detail"}))
        add(F(f"shutterL{k}", rrect(x0 - 22, 516, x0 - 4, 644, 2), "door", tags={"detail"}))
        add(F(f"shutterR{k}", rrect(x0 + 72, 516, x0 + 90, 644, 2), "door", tags={"detail"}))
        add(F(f"fsill{k}", rrect(x0 - 8, 640, x0 + 76, 650, 2), "trim", tags={"detail"}))
    add(F("gwin", ellipse(400, 390, 30, 30), win_role, tags={"silhole"}))
    add(S("gwin_x", np.array([(400, 360), (400, 420)]), "trim", 4, tags={"detail"}))
    add(S("gwin_y", np.array([(370, 390), (430, 390)]), "trim", 4, tags={"detail"}))
    add(S("gwin_ring", ellipse(400, 390, 30, 30), "trim", 6, tags={"detail", "closed"}))
    if lit > 0:
        for k, (x, y) in enumerate(((304, 580), (496, 580), (400, 390))):
            add(F(f"spill{k}", ellipse(x, y, 90, 70), "window_lit", alpha=0.25 * lit, tags={"glow", "flat", "noline", "nosil"}, blur=20))
    add(F("path_walk", np.array([(372, 738), (428, 738), (470, 880), (330, 880)]), "step", tags={"flat"}))
    if tree:
        sw = wind * (6 * math.sin(t * 1.1) + 3 * math.sin(t * 2.7))
        add(F("trunk", path("M 150 790 C 160 700 168 600 164 520 L 186 520 C 184 600 190 700 204 790 Z"), "trunk"))
        add(S("branch", bez((172, 600), (150, 560), (130, 540), (120 + sw * 0.5, 520), 10), "trunk", (12, 4)))
        for k, (x, y, r) in enumerate(((176, 470, 96), (120, 520, 66), (236, 520, 70), (170, 400, 70))):
            add(F(f"leaves{k}", fluff(ellipse(x + sw * (1 + k * 0.2), y, r, r * 0.85), r * 0.16, hseed("tree", k), sway=sw * 0.3, scallops=9),
                  "tree" if k % 2 == 0 else "tree_dark"))
    if snow:
        add(F("snowroof", np.array([(400, 262), (690, 232), (700, 246), (410, 278)]), "trim"))
    return parts

# =====================================================================================
# THE WIDOW'S TWO COINS -- two lepta in an old palm (Mark 12:41-44)
# =====================================================================================

COINS_BOX = (120, 380, 1000, 840)

def coin(cx, cy, r=46.0, spin=0.0, tilt=0.42, seed=0, name="coin"):
    """a worn bronze lepton.  spin = rotation about its vertical axis (radians);
    tilt = vertical squash (1 = face-on, 0.4 = lying in a palm seen from above)."""
    c = math.cos(spin)
    sx = max(0.04, abs(c))
    rim = wobble(ellipse(0, 0, r, r, n=64), r * 0.05, r * 0.9, hseed(name, seed, "rim"))
    th = r * 0.16
    parts = []
    edge_dx = th * math.sin(spin) * (1 if c >= 0 else -1)
    parts.append(F(f"{name}_edge", T(rim, cx + edge_dx, cy + th * (1 - tilt) * 0.8, sx=sx, sy=tilt), "coin_dark"))
    face = T(rim, cx, cy, sx=sx, sy=tilt)
    parts.append(F(f"{name}_face", face, "coin"))
    parts.append(F(f"{name}_hi", T(ellipse(-r * 0.25, -r * 0.3, r * 0.45, r * 0.3, rot=-0.5), cx, cy, sx=sx, sy=tilt), "coin_hi", clip=f"{name}_face", alpha=0.6, tags={"flat", "noline"}))
    r0 = rng_for(name, seed)
    for k in range(4):
        parts.append(F(f"{name}_pat{k}", T(fluff(ellipse(r0.uniform(-r * .5, r * .5), r0.uniform(-r * .5, r * .5), r0.uniform(5, 12) * r / 46), 3, hseed(name, k), scallops=5), cx, cy, sx=sx, sy=tilt),
                       "patina", clip=f"{name}_face", alpha=0.7, tags={"flat", "noline", "detail"}))
    if sx > 0.25:   # the stamp: an anchor (Jannaeus lepton), worn soft
        anchor = [np.array([(0, -r * 0.5), (0, r * 0.35)]), np.array([(-r * 0.22, -r * 0.32), (r * 0.22, -r * 0.32)]),
                  bez((-r * 0.36, r * 0.12), (-r * 0.3, r * 0.42), (r * 0.3, r * 0.42), (r * 0.36, r * 0.12), 12)]
        for k, g in enumerate(anchor):
            parts.append(S(f"{name}_st{k}", T(g, cx, cy, sx=sx * (1 if c >= 0 else -1), sy=tilt), "coin_dark", r * 0.07, tags={"detail", "flat"}, alpha=0.75))
        parts.append(S(f"{name}_dots", T(ellipse(0, 0, r * 0.78, r * 0.78), cx, cy, sx=sx, sy=tilt), "coin_dark", r * 0.03, tags={"detail", "flat", "closed"}, alpha=0.5))
    return parts

def widows_coins(t=0.0, offer=0.0, drop=0.0, floor=None):
    """THE WIDOW'S TWO COINS in an old cupped palm.  offer 0..1 tips the hand forward;
    drop 0..1 sends both coins tumbling out (spinning) toward the bottom-left."""
    parts = []
    tipr = -0.22 * offer
    hand = []
    # an old woman's arm in a worn, fringed woollen shawl (warm faded madder with woven stripes) -- never a suit
    shawl = path("M 760 500 C 830 470 930 462 1010 470 L 1010 860 L 790 860 C 812 800 790 760 806 716 "
                 "C 784 676 796 630 772 596 C 764 560 772 530 760 500 Z")
    hand.append(F("shawl", shawl, "shawl"))
    for k in range(6):   # woven stripes
        x = 800 + 36 * k
        hand.append(S(f"stripe{k}", bez((x, 470), (x + 14, 600), (x - 6, 740), (x + 16, 860), 14), "shawl_stripe", (5, 9, 5), alpha=0.75, clip="shawl", tags={"detail", "flat"}))
    hand.append(S("hem", bez((760, 500), (780, 600), (772, 720), (790, 860), 16), "shawl_stripe", 10, tags={"detail"}))
    for k in range(14):   # knotted fringe hanging off the edge, swaying
        y = 520 + k * 24
        x = 768 + 6 * abs(math.sin(k * 0.9)) + (12 if y > 700 else 0)
        sw = 5 * math.sin(t * 2.2 + k * 0.7)
        hand.append(S(f"fringe{k}", bez((x, y), (x - 10, y + 8), (x - 22 + sw, y + 20), (x - 30 + sw, y + 34), 8), "shawl_stripe", (4, 2), tags={"detail"}))
        hand.append(F(f"knot{k}", ellipse(x - 2, y + 2, 4, 4), "shawl_stripe", tags={"detail", "flat"}))
    # the shawl's end falls in a drape below the wrist, fringed
    drape = path("M 800 690 C 790 760 760 820 716 880 L 760 900 C 800 860 850 830 900 810 L 880 700 Z")
    hand.append(F("drape", drape, "shawl"))
    for k in range(4):
        hand.append(S(f"dstripe{k}", bez((812 + 18 * k, 700), (800 + 18 * k, 770), (780 + 22 * k, 830), (750 + 30 * k, 890), 12), "shawl_stripe", (3, 6, 3), alpha=0.75, clip="drape", tags={"detail", "flat"}))
    for k in range(9):
        p = lerp(np.array((720.0, 884.0)), np.array((900.0, 810.0)), k / 8)
        sw = 4 * math.sin(t * 2.0 + k)
        hand.append(S(f"dfringe{k}", np.array([p, p + (-4 + sw, 34)]), "shawl_stripe", (4, 2), tags={"detail"}))
    # thin wrist with the wrist bone showing
    hand.append(F("wrist", path("M 690 596 C 720 584 760 580 790 586 L 798 690 C 770 700 730 702 696 696 Z"), "hand_shade"))
    hand.append(F("wristbone", ellipse(770, 600, 16, 11), "hand", tags={"detail"}))
    # four fingers, palm up, fanning left; tips curl up a little (cupped)
    for k in range(4):
        by0 = 600 + k * 34
        L = (230, 250, 236, 200)[k]
        tipx = 420 - L; tipy = by0 - 10 - 6 * (3 - k)
        f = np.array([(430, by0 + 6), (lerp(430, tipx, 0.55), by0 + 8 + 4 * k), (tipx + 18, tipy + 8), (tipx, tipy - 10)])
        fb = bez(*f, n=30)
        u = np.linspace(0, 1, 30)
        wf = (30 - 2 * k) * (1 - 0.3 * u) + 5 * np.exp(-((u - 0.45) / 0.06) ** 2) + 4 * np.exp(-((u - 0.72) / 0.05) ** 2)
        hand.append(S(f"finger{k}", fb, "hand", wf))
        for j, uu in enumerate((0.45, 0.72)):   # wrinkled joints
            p = fb[int(uu * 29)]
            for q in (-1, 1):
                hand.append(S(f"crease{k}{j}{q}", np.array([(p[0] + 3 * q - 2, p[1] - 11 + 2 * k), (p[0] + 3 * q + 2, p[1] + 11 - 2 * k)]), "hand_shade", 2.0, tags={"detail", "flat"}))
        if k == 2:   # a thin, worn wedding band
            p = fb[4]
            hand.append(S("ring", np.array([(p[0] + 3, p[1] - 13), (p[0] - 1, p[1] + 13)]), "#c9a43e", 6, tags={"detail", "keepcolor"}))
    hand.append(F("palm", path("M 400 600 C 420 570 520 566 620 572 C 680 576 720 586 740 610 C 760 650 750 690 720 708 "
                               "C 640 730 520 736 440 724 C 392 716 380 650 400 600 Z"), "hand"))
    hand.append(F("palm_hollow", ellipse(560, 646, 120, 46), "hand_shade", alpha=0.45, clip="palm", tags={"flat", "noline", "nosil"}, blur=8))
    hand.append(F("thumb", path("M 700 600 C 660 560 600 540 548 544 C 524 546 520 566 540 574 C 590 584 640 604 680 640 Z"), "hand"))
    hand.append(F("thumbpad", ellipse(548, 558, 18, 12, rot=-0.15), "hand_shade", alpha=0.5, tags={"detail", "flat", "noline"}))
    for k, (p0, p1, p2, p3) in enumerate((((430, 640), (500, 660), (600, 660), (690, 630)),
                                          ((440, 680), (520, 700), (600, 700), (660, 690)),
                                          ((600, 600), (620, 640), (650, 680), (690, 700)))):
        hand.append(S(f"line{k}", bez(p0, p1, p2, p3, 12), "hand_shade", (1, 3.5, 1), tags={"detail", "flat"}))
    r_ = rng_for("widow_spots")
    for k in range(12):   # age spots on the palm heel and the wrist
        hand.append(F(f"wspot{k}", ellipse(r_.uniform(560, 790), r_.uniform(590, 700), r_.uniform(3, 7), r_.uniform(2.5, 5)), "#a8693f", alpha=0.4, tags={"detail", "flat", "noline", "nosil"}))
    for k in range(6):    # the fine criss-cross of an old palm
        x0 = r_.uniform(460, 680); y0 = r_.uniform(610, 700)
        hand.append(S(f"wcross{k}", np.array([(x0, y0), (x0 + r_.uniform(-30, 30), y0 + r_.uniform(10, 24))]), "hand_shade", (0.8, 2, 0.8), alpha=0.8, tags={"detail", "flat"}))
    for k in range(3):
        hand.append(S(f"wvein{k}", bez((700, 610 + k * 24), (730, 608 + k * 26), (760, 612 + k * 24), (790, 620 + k * 22), 10), "hand_shade", (1, 3, 1), tags={"detail", "flat"}))
    hand = place(hand, rot=tipr, pivot=(760.0, 640.0))
    parts += hand
    # the coins: resting in the palm, then tumbling out
    for i, (x0, y0) in enumerate(((520, 636), (626, 640))):
        (x0, y0), = T(np.array([(x0, y0)]), rot=tipr, pivot=(760.0, 640.0))
        d = float(np.clip(drop * 1.25 - 0.25 * i, 0, 1))
        floor_y = 1010 + 14 * i
        if d < 0.5:      # falling, spinning
            u = d / 0.5
            x = x0 - 200 * u - 50 * i * u
            y = lerp(y0, floor_y - 40, u * u) - 50 * math.sin(math.pi * u) * (1 - u)
            spin = u * (8.5 + 2 * i) + 0.2 * i
            tilt = lerp(0.42, 1.0, min(1.0, u * 3))
        else:            # rings on the stone: wobbles down to lie flat
            v = (d - 0.5) / 0.5
            x = x0 - 200 - 50 * i - 30 * v
            y = floor_y - 40 * (1 - v) * abs(math.cos(v * 9)) * math.exp(-4 * v)
            spin = (8.5 + 2 * i) + 0.2 * i + v * 14 * math.exp(-2 * v)
            tilt = lerp(1.0, 0.32, min(1.0, v * 1.6))
        parts += coin(x, y, 50, spin=spin, tilt=tilt, seed=i, name=f"coin{i}")
    if (drop > 0) if floor is None else floor:
        parts.insert(0, F("floor", np.array([(100, 1010), (1010, 1010), (1010, 1100), (100, 1100)]), "step", tags={"flat"}))
    return parts

# =====================================================================================
# THE EMPTY CHAIR -- a rocking chair, still rocking.  Warm, recently left.
# =====================================================================================

CHAIR_BOX = (120, 60, 1000, 960)

def empty_chair(t=0.0, rock=1.0, decay=0.0, props=True, period=2.2):
    """the rocking chair, side view.  rock = amplitude (radians-ish x 0.12); decay = 1/s
    damping (0 keeps it rocking forever -- nobody stops it).  Rolls on its runners."""
    R = 950.0
    C = (520.0, 900.0 - R)
    th = 0.11 * rock * math.sin(TAU * t / period) * math.exp(-decay * t)
    parts, zc = [], [0]
    def add(p): p.z = zc[0]; zc[0] += 1; parts.append(p)
    ch = []
    # far stile + spindles (lighter, behind)
    ch.append(S("stile_far", np.array([(640, 560), (708, 140)]), "wood_dark", 24))
    for k in range(5):
        u = (k + 1) / 6
        ch.append(S(f"spindle{k}", np.array([(lerp(612, 650, 0.0) + 0 * u, 0)]) if False else
                    np.array([(lerp(604, 636, u * 0) + lerp(0, 60, u) - 30 + 30, lerp(540, 540, u)), (lerp(604, 636, u * 0) + lerp(0, 60, u) + 38, lerp(200, 200, u))]) * 0 +
                    np.array([(600 + 64 * u * 0 + 40 * u - 12, 548), (660 + 40 * u - 12, 190)]), "wood", 12))
    ch.append(S("toprail", bez((640, 160), (670, 120), (720, 118), (742, 150), 12), "wood", 30))
    ch.append(S("rocker_far", ellipse(C[0] + 30, C[1], R, R, a0=math.pi / 2 - 0.4, a1=math.pi / 2 + 0.36, n=60), "wood_dark", 24))
    ch.append(S("leg_far_f", np.array([(420, 560), (404, 880)]), "wood_dark", 22))
    ch.append(S("leg_far_b", np.array([(650, 560), (676, 880)]), "wood_dark", 22))
    # seat + cushion
    ch.append(F("seat", rrect(360, 540, 660, 576, 8), "wood"))
    ch.append(F("cushion", path("M 372 542 C 372 506 400 498 430 500 C 500 506 560 506 620 498 C 650 496 660 512 656 542 Z"), "cushion"))
    ch.append(S("dent", bez((440, 512), (490, 530), (560, 530), (610, 512), 14), "can_dark", (2, 6, 2), alpha=0.7, tags={"detail"}))
    # near stile, arm, legs, runner
    ch.append(S("stile", np.array([(612, 570), (680, 130)]), "wood", 30))
    ch.append(F("finial", ellipse(684, 112, 20, 26), "wood"))
    ch.append(S("arm", bez((380, 420), (460, 400), (560, 396), (640, 400), 16), "wood", 26))
    ch.append(F("armknob", ellipse(372, 424, 22, 18), "wood"))
    ch.append(S("armpost", np.array([(400, 430), (396, 546)]), "wood", 20))
    for k in range(3):
        ch.append(F(f"turn{k}", ellipse(398, 452 + k * 30, 16, 8), "wood_hi", tags={"detail"}))
    ch.append(S("leg_f", np.array([(390, 570), (370, 884)]), "wood", 26))
    ch.append(S("leg_b", np.array([(630, 570), (654, 884)]), "wood", 26))
    ch.append(S("stretcher", np.array([(380, 740), (642, 740)]), "wood", 14))
    # squat it: a rocker sits low, its runners long and curved (never a high chair)
    for p in ch:
        if p.geom is not None: p.geom = T(p.geom, sy=0.8, pivot=(520.0, 900.0))
    ch.append(S("rocker", ellipse(C[0], C[1], R, R, a0=math.pi / 2 - 0.41, a1=math.pi / 2 + 0.37, n=80), "wood", (22, 34, 22)))
    ch.append(S("grain", ellipse(C[0], C[1], R - 6, R - 6, a0=math.pi / 2 - 0.3, a1=math.pi / 2 + 0.2, n=40), "wood_hi", 3, tags={"detail", "flat"}))
    for sgn in (-1, 1):   # the curled toes of the runners
        a_ = math.pi / 2 + sgn * 0.39
        ch.append(F(f"runner_toe{sgn}", ellipse(C[0] + R * math.cos(a_), C[1] + R * math.sin(a_) - 6, 16, 16), "wood"))
    if props:   # the folded paper left on the seat, the can left on the floor
        ch += newspaper(520, 900 - (900 - 486) * 0.8, 190, 32, rot=-0.06, name="seatpaper", print_alpha=0.5)
    # roll: rotate about runner circle centre, slide by R*theta
    ch = place(ch, -R * th, 0, 1.0, th, pivot=C)
    # floor shadow (moves with the roll) -- underneath
    add(F("floor_shadow", ellipse(520 - R * th * 0.9, 904, 280, 18), "ink", alpha=0.22, tags={"flat", "noline", "nosil"}, blur=10))
    for p in ch: add(p)
    if props:
        for p in cherry_can(930, 856, 0.26, name="floorcan", drops=False): add(p)
    return parts

# =====================================================================================
# THE SINK -- top-down basin, water spiralling into the drain; a tap that drips.
# =====================================================================================

SINK_BOX = (80, 20, 920, 780)

def sink(t=0.0, swirl=1.0, level=1.0, drip=True, things=("coin", "coin", "frog"), speed=1.0):
    """THE SINK from above.  swirl 0..1 strength; level 0..1 how much water is left;
    things = small objects circling the drain (each takes its turn going down)."""
    parts, zc = [], [0]
    def add(p): p.z = zc[0]; zc[0] += 1; parts.append(p)
    cx, cy = 500.0, 430.0
    add(F("counter", rrect(80, 60, 920, 760, 26), "counter"))
    add(F("counter_edge", rrect(80, 730, 920, 760, 10), "counter_dark", clip="counter", tags={"flat", "noline"}))
    add(F("basin_rim", rrect(190, 150, 810, 690, 110), "steel_hi"))
    add(F("basin", rrect(212, 172, 788, 668, 92), "steel"))
    add(F("basin_wall", [rrect(212, 172, 788, 668, 92), rrect(256, 214, 744, 626, 72)], "steel_dark", alpha=0.65, tags={"flat", "noline"}))
    add(F("basin_floor", rrect(256, 214, 744, 626, 72), "steel", tags={"flat", "noline"}))
    for k in range(10):   # brushed-steel radial streaks
        a = k / 10 * TAU
        add(S(f"brush{k}", np.array([(cx + 80 * math.cos(a), cy + 80 * math.sin(a)), (cx + 230 * math.cos(a), cy + 190 * math.sin(a))]), "steel_hi", (1, 3, 1), alpha=0.35, clip="basin_floor", tags={"detail", "flat"}))
    lv = float(np.clip(level, 0, 1))
    if lv > 0.01:
        wr = (lerp(80, 300, lv), lerp(70, 220, lv))
        add(F("water", rrect(cx - wr[0] - 12, cy - wr[1] - 12, cx + wr[0] + 12, cy + wr[1] + 12, 60 + 30 * lv), "water", alpha=0.55, tags={"flat"}))
        # spiral arms (log spirals) rotating toward the drain
        ang = -t * TAU * 0.45 * speed
        for k in range(5):
            th0 = ang + k * TAU / 5
            rr = np.linspace(46, lerp(110, 290, lv), 50)
            thv = th0 + 1.6 * np.log(rr / 46.0) * swirl
            pts = np.column_stack([cx + rr * np.cos(thv), cy + rr * np.sin(thv) * 0.82])
            add(S(f"arm{k}", pts, "swirl", (2, 12, 1), alpha=0.75 * swirl, clip="water", tags={"flat", "detail", "keepcolor"}))
        for k in range(3):
            th0 = ang * 1.3 + k * TAU / 3 + 0.5
            rr = np.linspace(48, 140, 30)
            thv = th0 + 2.2 * np.log(rr / 46.0) * swirl
            pts = np.column_stack([cx + rr * np.cos(thv), cy + rr * np.sin(thv) * 0.82])
            add(S(f"arm_in{k}", pts, "water_deep", (1, 6, 1), alpha=0.6 * swirl, clip="water", tags={"flat", "detail", "keepcolor"}))
        add(F("vortex", ellipse(cx, cy, 70, 60), "water_deep", alpha=0.5, tags={"flat", "noline"}, blur=6))
    # drain
    add(F("drain_ring", ellipse(cx, cy, 52, 48), "steel_hi"))
    add(F("drain", ellipse(cx, cy, 42, 38), "drain"))
    for k in range(4):
        a = k * TAU / 8 * 2 + 0.3
        add(S(f"drainbar{k}", np.array([(cx + 40 * math.cos(a), cy + 36 * math.sin(a)), (cx - 40 * math.cos(a), cy - 36 * math.sin(a))]), "steel_dark", 6, tags={"detail"}))
    # things circling in: each spirals down in turn
    for i, kind in enumerate(things):
        per = 6.0 / max(0.2, speed)
        u = cyc(t, per, i / max(1, len(things)))
        rr = lerp(250, 10, u ** 1.4) * lerp(0.4, 1.0, lv)
        th_ = -TAU * (2.2 * u) - i * 2.1
        x, y = cx + rr * math.cos(th_), cy + rr * math.sin(th_) * 0.82
        sc = lerp(1.0, 0.25, u ** 3)
        al = 1.0 - smoothstep(0.85, 1.0, u)
        if kind == "coin":
            for p in coin(x, y, 22 * sc, spin=0.3 * math.sin(t * 3 + i), tilt=1.0, seed=i, name=f"sc{i}"):
                p.alpha *= al; add(p)
        elif kind == "frog":   # a tiny paper frog, the motif, going round
            fp = [F(f"tf{i}_b", ellipse(0, 0, 26, 20), "frog"), F(f"tf{i}_e1", ellipse(-12, -16, 9, 9), "frog"), F(f"tf{i}_e2", ellipse(12, -16, 9, 9), "frog"),
                  F(f"tf{i}_p1", ellipse(-12, -17, 4, 4), "pupil", tags={"detail"}), F(f"tf{i}_p2", ellipse(12, -17, 4, 4), "pupil", tags={"detail"}),
                  S(f"tf{i}_m", bez((-12, 2), (-5, 8), (5, 8), (12, 2), 8), "ink", 2.5, tags={"detail"})]
            for p in place(fp, x, y, sc * 1.1, th_ + math.pi / 2):
                p.alpha *= al; add(p)
        elif kind == "house":
            for p in place(little_house(0, tree=False, smoke=0), x - 500 * sc * 0.08, y - 450 * sc * 0.08, sc * 0.08, prefix=f"h{i}_"):
                p.alpha *= al; add(p)
    # tap (seen from above) + drip
    add(F("tap_base", rrect(420, 92, 580, 138, 20), "tap"))
    add(F("tap_neck", rrect(486, 104, 514, 246, 14), "tap"))
    add(F("tap_hi", rrect(492, 110, 498, 240, 3), "steel_hi", tags={"flat", "noline"}))
    for sgn in (-1, 1):
        add(F(f"handle{sgn}", ellipse(500 + sgn * 120, 114, 34, 26), "tap"))
        add(F(f"handle_x{sgn}", ellipse(500 + sgn * 120, 114, 10, 10), "steel_hi", tags={"detail"}))
    add(F("spout", ellipse(500, 246, 16, 12), "steel_dark"))
    if drip:
        u = cyc(t, 1.4)
        if u < 0.5:
            add(F("drop", ellipse(500, 252 + 8 * u, 6 + 6 * u, 6 + 6 * u), "water_hi", tags={"flat"}))
        else:
            v = (u - 0.5) / 0.5
            add(S("dripring", ellipse(500, 270, 10 + 50 * v, 6 + 30 * v), "water_hi", 3, alpha=1 - v, tags={"closed", "detail", "flat", "keepcolor"}))
    return parts

SINKF_BOX = (120, 120, 960, 960)

def sink_front(t=0.0, level=0.6, drip=True, pipe_glass=False, gurgle=1.0):
    """THE SINK, front elevation on legs, with its P-trap and the pipe into the wall.
    level = water in the basin (0..1); gurgle moves bubbles through the trap."""
    parts, zc = [], [0]
    def add(p): p.z = zc[0]; zc[0] += 1; parts.append(p)
    add(F("floor_shadow", ellipse(500, 930, 330, 16), "ink", alpha=0.2, tags={"flat", "noline", "nosil"}, blur=8))
    for x in (250, 750):
        add(S(f"leg{x}", np.array([(x, 560), (x - 10 * np.sign(x - 500), 920)]), "steel_dark", 18))
        add(F(f"foot{x}", ellipse(x - 10 * np.sign(x - 500), 922, 20, 8), "steel_dark"))
    # pipes behind the apron: tailpiece, P-trap, arm to the wall flange
    pipe = np.vstack([np.array([(500, 560), (500, 690)]), ellipse(560, 690, 60, 60, a0=math.pi, a1=0, n=30)[::-1][::-1] if False else
                      ellipse(560, 690, 60, 60, a0=math.pi, a1=2 * math.pi, n=30)[::-1] * 0 + ellipse(560, 690, 60, 60, a0=math.pi, a1=0, n=30),
                      np.array([(620, 690), (620, 640), (940, 640)])])
    pipe = np.vstack([np.array([(500, 560), (500, 690)]), ellipse(560, 690, 60, 60, a0=math.pi, a1=0, n=30) * (1, -1) + (0, 2 * 690),
                      np.array([(620, 690), (620, 640), (960, 640)])])
    add(S("pipe", pipe, "pipe", 34))
    add(S("pipe_hi", pipe + (-8, -6), "steel_hi", 5, alpha=0.6, tags={"detail", "flat", "nosil"}))
    for (x, y) in ((500, 600), (620, 660)):
        add(F(f"nut{x}", rrect(x - 26, y - 12, x + 26, y + 12, 4), "steel_dark", tags={"detail"}))
    add(F("flange", rrect(900, 600, 924, 680, 4), "steel_dark"))
    if gurgle > 0:   # air bubbles going down the trap
        for k in range(4):
            u = cyc(t, 2.4 / gurgle, k / 4)
            L = len(pipe) - 1
            idx = u * L; i0 = int(idx); f = idx - i0
            p0 = pipe[min(i0, L)]; p1 = pipe[min(i0 + 1, L)]
            x, y = lerp(p0[0], p1[0], f), lerp(p0[1], p1[1], f)
            add(S(f"pbub{k}", ellipse(x, y, 6, 6), "water_hi", 2.5, alpha=0.8 if pipe_glass else 0.0, tags={"closed", "detail", "flat", "nosil"}))
    # basin: apron + rim + water ellipse
    add(F("rim", ellipse(500, 380, 320, 46), "steel_hi"))
    add(F("bowl", ellipse(500, 384, 296, 36), "steel_dark"))
    lv = float(np.clip(level, 0, 1))
    if lv > 0:
        add(F("water", ellipse(500, 390, 280 * (0.6 + 0.4 * lv), 30 * (0.6 + 0.4 * lv)), "water", clip="bowl"))
        ang = -t * TAU * 0.5
        for k in range(3):
            rr = np.linspace(10, 220 * lv + 40, 30); thv = ang + k * TAU / 3 + 1.4 * np.log(rr / 10)
            add(S(f"swirl{k}", np.column_stack([500 + rr * np.cos(thv), 390 + rr * np.sin(thv) * 0.11]), "swirl", (1, 4, 1), alpha=0.8, clip="water", tags={"detail", "flat", "keepcolor"}))
    add(F("apron", path("M 180 380 C 180 420 190 520 210 560 L 790 560 C 810 520 820 420 820 380 C 760 420 240 420 180 380 Z"), "steel"))
    add(F("apron_hi", path("M 230 430 C 300 450 400 456 500 456 L 500 470 C 400 470 300 466 236 446 Z"), "steel_hi", alpha=0.6, tags={"flat", "noline", "nosil"}))
    add(F("apron_shade", path("M 640 420 C 720 410 800 400 820 380 C 820 450 810 520 790 560 L 640 560 Z"), "steel_dark", clip="apron", alpha=0.5, tags={"flat", "noline"}))
    # tap: gooseneck from the back
    neck = np.vstack([np.array([(500, 344), (500, 230)]), ellipse(560, 230, 60, 56, a0=math.pi, a1=2 * math.pi, n=24), np.array([(620, 230), (620, 262)])])
    add(F("tapbase", rrect(470, 330, 530, 352, 6), "tap"))
    add(S("tap", neck, "tap", 22))
    add(F("spout", ellipse(620, 266, 14, 7), "steel_dark"))
    for sgn in (-1, 1):
        add(S(f"handle{sgn}", np.array([(500 + sgn * 56, 340), (500 + sgn * 56, 312)]), "tap", 14))
        add(F(f"handlecap{sgn}", ellipse(500 + sgn * 56, 306, 22, 9), "tap"))
    if drip:
        for k in range(2):
            u = cyc(t, 1.1, k * 0.5)
            add(F(f"drip{k}", teardrop(620, 280 + 110 * u * u, 7, 16), "water_hi", tags={"flat"}, alpha=1.0 if u < 0.95 else 0))
        u = cyc(t, 1.1, 0.0)
        if u > 0.75:
            v = (u - 0.75) / 0.25
            add(S("splash", ellipse(620, 392, 14 + 40 * v, 3 + 8 * v), "water_hi", 2.5, alpha=1 - v, clip="bowl", tags={"closed", "detail", "flat", "keepcolor"}))
    return parts
