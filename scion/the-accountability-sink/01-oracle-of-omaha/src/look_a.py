"""LOOK A - HINGED COPPERPLATES.

Mechanism: a stack of engraved copper plates on a pegbar.  Each plate is one calibrated
field width 10^k m around one anchor (screen centre).  Each plate carries, die-cut into its
anchor, a 1/10-width inlay of the plate below it (Ernst hybrid noun: the barn with a house
for a door, the elevator yard with a barn in it).  Zooming OUT = a bigger plate swings down
on its hinge pins and covers the stack (deposition).  Zooming IN = the top plate swings up
on its pins (excavation); under it lies the next plate at exactly 1/10 scale, sitting on
the paper that took the lifted plate's mirror-reversed impression, and the lens zooms x10.
Lifted plates hang as edges in the top band; the Harris matrix in the corner keeps them.
"""
import functools, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import genome as G
from engrave import frame, gray, engrave, copper, paper, to_img, to_arr, blur

W, H = 960, 540
SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
SERIF_I = '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
SERIF_B = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'


@functools.lru_cache(maxsize=64)
def font(path, size):
    return ImageFont.truetype(path, size)


ROMAN = {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V', 6: 'VI'}
ANGLE = {'C1': 14, 'C2': -22, 'C3': 8, 'C4': -35, 'C5': 0, 'C6': 0}
GAMMA = {'C2': 0.55, 'C3': 0.8}
STEP = 1 / 8.0          # engraved footage updates 8x per second (stepped, like re-bitten plates)


FREEZE = False          # diagnostic: hold plate footage still so only the hinge/lens move


def clip_time(c, t):
    a, b = c['seg']
    if FREEZE:
        return a
    q = math.floor(t / STEP) * STEP
    return round(a + (q % (b - a)), 3)


# --- schematic plates (labelled models, not observations) ------------------------------
def _schematic(cid):
    """Engraved schematic for C5/C6, returned as ink (H,W)."""
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(5 if cid == 'C5' else 6)
    cx, cy = W / 2, H / 2
    if cid == 'C5':
        # 100 km field.  US Public Land Survey: 1-mile sections, 6-mile townships.
        px_per_mile = W / (100000 / 1609.344)            # = 15.45 px
        n = int(W / px_per_mile) + 2
        for i in range(-n, n + 1):
            x = cx + i * px_per_mile
            y = cy + i * px_per_mile
            wgt = 2 if i % 6 == 0 else 1
            val = 200 if i % 6 == 0 else 95
            d.line([(x, 0), (x, H)], fill=val, width=wgt)
            d.line([(0, y), (W, y)], fill=val, width=wgt)
        # transmission lines converging on the anchor, tower ticks every ~1.5 mi
        for ang in (8, 63, 141, 197, 252, 318):
            a = math.radians(ang)
            L = 900
            x1, y1 = cx + L * math.cos(a), cy + L * math.sin(a)
            d.line([(cx, cy), (x1, y1)], fill=255, width=2)
            for s in np.arange(20, L, px_per_mile * 1.5):
                px, py = cx + s * math.cos(a), cy + s * math.sin(a)
                nx, ny = -math.sin(a) * 5, math.cos(a) * 5
                d.line([(px - nx, py - ny), (px + nx, py + ny)], fill=255, width=2)
    else:
        # 1000 km field.  Graticule (schematic, not projected) and rail lines from the hub.
        for i in range(-8, 9):
            d.line([(cx + i * 96, 0), (cx + i * 96, H)], fill=70, width=1)
            d.line([(0, cy + i * 96), (W, cy + i * 96)], fill=70, width=1)
        for k in range(11):
            a = math.radians(k * 33 + 7)
            pts = [(cx, cy)]
            x, y, h = cx, cy, a
            for s in range(60):
                h += rng.normal(0, 0.06)
                x += 14 * math.cos(h); y += 14 * math.sin(h)
                pts.append((x, y))
            d.line(pts, fill=255, width=3)
            for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
                mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                dx, dy = x1 - x0, y1 - y0
                L = math.hypot(dx, dy) or 1
                nx, ny = -dy / L * 5, dx / L * 5
                d.line([(mx - nx, my - ny), (mx + nx, my + ny)], fill=200, width=1)
    # a river through the anchor, engraved as a double line (both schematics)
    pts = []
    for y in np.linspace(-20, H + 20, 80):
        pts.append((cx + 60 * math.sin(y / 47.0) + 25 * math.sin(y / 13.0) - 40, y))
    d.line(pts, fill=255, width=5)
    ink = np.asarray(im, np.float32) / 255.0
    # background tint hatching so the plate is not bare
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    tri = np.abs((((xx + yy * 0.3) / 6.0) % 1.0) - 0.5) * 2
    ink = np.maximum(ink, np.clip((0.18 - tri) / 0.3 + 0.5, 0, 1) * 0.55)
    return ink


# --- plates ----------------------------------------------------------------------------
@functools.lru_cache(maxsize=48)
def plate_ink(cid, ct):
    c = G.CTX[cid]
    if c['kind'] == 'model':
        return _schematic(cid)
    rgb, stretch = frame(c['shot'], ct)
    return engrave(gray(rgb) ** GAMMA.get(cid, 0.75), angle=ANGLE[cid], period=6.0, warp=3.0)


def _caption(d, c, rgb_ink):
    k = c['k']
    # engraved cartouche: a burnished (lighter) panel cut into the plate
    x0, y0, x1, y1 = 14, H - 66, 430, H - 14
    d.rectangle([x0, y0, x1, y1], fill=(226, 170, 120), outline=(60, 30, 14), width=2)
    d.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], outline=(120, 70, 40), width=1)
    f1 = font(SERIF_B, 17); f2 = font(SERIF_I, 13)
    d.text((x0 + 12, y0 + 7), f"PL. {ROMAN[k]}  -  {c['id']}  -  FIELD 10^{k} m", font=f1, fill=rgb_ink)
    if c['kind'] == 'obs':
        sub = f"observed: engraved from an archive frame, est. {c['est_m']:g} m across"
    else:
        sub = "SCHEMATIC MODEL: no observed image at this scale"
    d.text((x0 + 12, y0 + 29), sub, font=f2, fill=rgb_ink)
    # scale bar = 1/10 of the field (= the width of the inlay below)
    bx0, by0 = W - 30 - W / 10, H - 34
    d.rectangle([bx0 - 8, by0 - 24, bx0 + W / 10 + 8, by0 + 14], fill=(226, 170, 120), outline=(60, 30, 14), width=2)
    d.rectangle([bx0, by0, bx0 + W / 10, by0 + 6], outline=rgb_ink, width=1)
    d.rectangle([bx0, by0, bx0 + W / 20, by0 + 6], fill=rgb_ink)
    d.text((bx0, by0 - 20), f"10^{k-1} m", font=font(SERIF_B, 14), fill=rgb_ink)


@functools.lru_cache(maxsize=48)
def plate_img(cid, ct, ct_below):
    """Finished copper plate (RGB uint8 image) with its 1/10 inlay of the plate below."""
    c = G.CTX[cid]
    ink = plate_ink(cid, ct)
    rgb = copper(ink, seed=c['k'], tint=0.98 if c['kind'] == 'obs' else 1.12)
    im = to_img(rgb)
    d = ImageDraw.Draw(im)
    below = [x for x in G.CONTEXTS if x['k'] == c['k'] - 1]
    if below:
        b = below[0]
        sub = plate_img_noinlay(b['id'], ct_below)
        iw, ih = W // 10, H // 10
        x0, y0 = (W - iw) // 2, (H - ih) // 2
        # emphasised seam: die-cut window with bevel, then the inlay, then two hinge pins
        d.rectangle([x0 - 3, y0 - 3, x0 + iw + 2, y0 + ih + 2], fill=(42, 22, 14))
        im.paste(sub.resize((iw, ih), Image.LANCZOS), (x0, y0))
        d.rectangle([x0 - 1, y0 - 1, x0 + iw, y0 + ih], outline=(235, 190, 140), width=1)
        for px in (x0 + iw * 0.2, x0 + iw * 0.8):
            d.ellipse([px - 2.5, y0 - 5.5, px + 2.5, y0 - 0.5], fill=(240, 205, 120), outline=(60, 30, 10))
    _caption(d, c, (36, 18, 10))
    # hinge pins on the pegbar edge
    for px in (W * 0.18, W * 0.5, W * 0.82):
        d.rectangle([px - 16, 0, px + 16, 9], fill=(150, 110, 60), outline=(40, 22, 10))
        d.ellipse([px - 5, 0, px + 5, 9], fill=(235, 200, 120), outline=(40, 22, 10))
    d.rectangle([0, 0, W - 1, H - 1], outline=(70, 36, 20), width=3)
    return im


@functools.lru_cache(maxsize=48)
def plate_img_noinlay(cid, ct):
    c = G.CTX[cid]
    return to_img(copper(plate_ink(cid, ct), seed=c['k']))


@functools.lru_cache(maxsize=48)
def print_img(cid, ct):
    """Mirror-reversed impression the plate left on the paper beneath it."""
    ink = plate_ink(cid, ct)[:, ::-1]
    return to_img(paper(ink, strength=0.45))


def bed():
    rng = np.random.default_rng(9)
    n = blur(rng.random((H, W)).astype(np.float32), 1.0)
    a = np.stack([0.10 + 0.04 * n, 0.09 + 0.03 * n, 0.085 + 0.03 * n], -1)
    return to_img(a)


BED = None


def place(im, s):
    """Image placed at scale s about the screen centre, on a transparent canvas (RGBA)."""
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if s <= 1.0:
        w, h = max(1, round(W * s)), max(1, round(H * s))
        out.paste(im.resize((w, h), Image.LANCZOS).convert('RGBA'), ((W - w) // 2, (H - h) // 2))
    else:
        cw, ch = W / s, H / s
        box = ((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)
        out = im.resize((W, H), Image.BICUBIC, box=box).convert('RGBA')
    return out


def swing(im, phi):
    """Plate rotated by phi (deg) about its top edge toward the camera; RGBA + quad."""
    Dz = 4.0 * H
    th = math.radians(phi)
    def proj(x, y):
        yr, z = y * math.cos(th), -y * math.sin(th)
        f = Dz / (Dz + z)
        return (W / 2 + (x - W / 2) * f, H / 2 + (yr - H / 2) * f)
    quad = [proj(0, 0), proj(W, 0), proj(W, H), proj(0, H)]
    if phi > 90:   # we see the back of the plate
        back = Image.new('RGB', (W, H), (112, 66, 40))
        bd = ImageDraw.Draw(back)
        for y in range(0, H, 4):
            bd.line([(0, y), (W, y)], fill=(100, 58, 35))
        im = back
    shade = 1.0 - 0.45 * math.sin(th)
    im = Image.eval(im.convert('RGB'), lambda v: int(v * shade))
    # PIL perspective: find coeffs mapping output quad -> input rect
    coeffs = _persp_coeffs(quad, [(0, 0), (W, 0), (W, H), (0, H)])
    ys = [q[1] for q in quad]
    big = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    rgba = im.convert('RGBA')
    big = rgba.transform((W, H), Image.PERSPECTIVE, coeffs, Image.BICUBIC, fillcolor=(0, 0, 0, 0))
    return big, quad


def _persp_coeffs(src, dst):
    A, B = [], []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()


# --- overlays --------------------------------------------------------------------------
def lifted_band(d, t):
    """Lifted plates hang above the lens as edges, oldest lift on top (highest stratum)."""
    exc = [cid for cid in G.excavated(t)
           if t >= [w for w in G.WINDOWS if w[2] == cid and w[3] < 0][0][1]]
    for i, cid in enumerate(exc):
        y = 12 + i * 13
        a = [w[0] for w in G.WINDOWS if w[2] == cid and w[3] < 0][0]
        d.polygon([(0, y), (W, y), (W - 6, y + 11), (6, y + 11)], fill=(150, 92, 52), outline=(30, 14, 6))
        d.line([(8, y + 2), (W - 8, y + 2)], fill=(214, 160, 100))
        d.text((14, y), f"{cid}  PL.{ROMAN[G.CTX[cid]['k']]}  10^{G.CTX[cid]['k']} m  lifted {a:.2f} s",
               font=font(MONO, 10), fill=(255, 236, 200))


def matrix_card(t, w=280, h=232):
    """Harris matrix as an engraved index card: observed superposition (solid), dated
    assertion kept in its own layer (red dashed), cycle test result."""
    M = G.harris(t)
    card = Image.new('RGB', (w, h), (236, 226, 204))
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, w - 1, h - 1], outline=(60, 40, 30), width=2)
    d.text((8, 4), 'HARRIS MATRIX  - read upward', font=font(SERIF_B, 13), fill=(40, 25, 20))
    stack, active = G.state(t)
    exc = G.excavated(t)
    pos = {c['id']: (148, h - 40 - (c['k'] - 1) * 29) for c in G.CONTEXTS}
    for (a, b) in M['obs']:
        (xa, ya), (xb, yb) = pos[a], pos[b]
        d.line([(xa, ya + 10), (xb, yb - 10)], fill=(40, 25, 20), width=2)
    for c in G.CONTEXTS:
        cid = c['id']
        if cid not in M['nodes']:
            continue
        x, y = pos[cid]
        live = cid in stack or (active and active[0] == cid)
        fill = (196, 120, 70) if (live and cid not in exc) else (236, 226, 204)
        model = c['kind'] == 'model'
        d.rectangle([x - 50, y - 10, x + 50, y + 10], fill=fill, outline=(40, 25, 20), width=1 if model else 2)
        d.text((x - 46, y - 7), f"{cid} 10^{c['k']}m {'model' if model else 'obs.'}", font=font(MONO, 10), fill=(25, 15, 10))
        if cid in exc:
            ta = [w_[0] for w_ in G.WINDOWS if w_[2] == cid and w_[3] < 0][0]
            d.text((x + 56, y - 7), f"exc. {ta:.2f}", font=font(MONO, 10), fill=(90, 50, 30))
    for (a, b, why) in M['dated']:
        (xa, ya), (xb, yb) = pos[a], pos[b]
        def arc(u):
            return (xa - 56 - 34 * math.sin(math.pi * u), ya + (yb - ya) * u)
        for s in range(14):
            d.line([arc(s / 14), arc((s + 0.5) / 14)], fill=(180, 30, 20), width=2)
        d.polygon([(xb - 56, yb), (xb - 64, yb + 3), (xb - 60, yb + 9)], fill=(180, 30, 20))
        d.text((6, (ya + yb) / 2 - 40), 'dated, not\nobserved:\n1958 house\nyounger than\nthe parable', font=font(SERIF_I, 10), fill=(170, 30, 20))
    cyc = M['merged_cycle']
    d.text((8, h - 24), f"observed order acyclic: {M['acyclic']}", font=font(MONO, 9), fill=(40, 25, 20))
    if cyc:
        d.text((8, h - 13), f"merge dates -> cycle {'>'.join(cyc)}: kept apart", font=font(MONO, 9), fill=(160, 25, 20))
    return card


# --- the frame -------------------------------------------------------------------------
def render(t):
    stack, active = G.state(t)
    top_k = lambda cid: G.CTX[cid]['k']

    def pimg(cid):
        c = G.CTX[cid]
        below = [x for x in G.CONTEXTS if x['k'] == c['k'] - 1]
        ctb = clip_time(below[0], t) if below and below[0]['kind'] == 'obs' else 0.0
        ct = clip_time(c, t) if c['kind'] == 'obs' else 0.0
        return plate_img(cid, ct, ctb), ct

    out = bed().convert('RGBA')
    shadow_y = None
    if active is None:
        cid = stack[-1]
        im, _ = pimg(cid)
        out.alpha_composite(place(im, 1.0))
    else:
        cid, d, u = active
        k = top_k(cid)
        # resting stack still contains `cid` while it is being excavated
        below = (stack[-2] if len(stack) > 1 else None) if d < 0 else (stack[-1] if stack else None)
        if d < 0:
            # excavation: plate `cid` swings up; lens zooms from k to k-1
            phi = 100 * G.smooth(u / 0.5)
            c = k - G.smooth((u - 0.22) / 0.78)
            im, ct = pimg(cid)
            pr = print_img(cid, ct)
            out.alpha_composite(place(pr, 10 ** (k - c)))
            if below:
                bi, _ = pimg(below)
                s = 10 ** (k - 1 - c)
                lay = place(bi, s)
                out.alpha_composite(lay)
            if phi < 99.9:
                sw, quad = swing(im, phi)
                # cast shadow under the rising plate
                sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(sh).polygon([(q[0], q[1] + 14) for q in quad], fill=(0, 0, 0, 110))
                out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
                out.alpha_composite(sw)
        else:
            # deposition: lens zooms out k-1 -> k, then plate `cid` swings down over the stack
            c = (k - 1) + G.smooth(u / 0.6)
            phi = 100 * (1 - G.smooth((u - 0.25) / 0.75))
            if below:
                bi, _ = pimg(below)
                out.alpha_composite(place(bi, 10 ** (k - 1 - c)))
            im, _ = pimg(cid)
            if phi < 99.9:
                sw, quad = swing(im, phi)
                sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(sh).polygon([(q[0], q[1] + 14) for q in quad], fill=(0, 0, 0, 110))
                out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
                out.alpha_composite(sw)
    img = out.convert('RGB')
    d = ImageDraw.Draw(img)
    lifted_band(d, t)
    card = matrix_card(t)
    img.paste(card, (W - card.width - 10, 12 + 13 * len(G.excavated(t)) + 6))
    return img


def describe(t):
    """What the cell demonstrates (for the sheet label)."""
    stack, active = G.state(t)
    if active:
        cid, d, u = active
        return (f"{'EXCAVATE' if d < 0 else 'DEPOSIT'} {cid}: plate on hinge pins, lens x10 "
                f"({'in' if d < 0 else 'out'}), u={u:.2f}")
    return f"rest on {stack[-1]} (field 10^{G.CTX[stack[-1]]['k']} m); 1/10 inlay = plate below"
