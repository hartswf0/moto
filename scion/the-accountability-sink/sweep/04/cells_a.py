"""Film 04 · The Oracle's Moat · Stage S singles, half "a" (15 lineages).

t_def = 142.60 s: BIBLE.md 04 "Defining passage. 'defensible economic moat' (142.6 s)".
cues.json: line "And whether the kingdom of God had a defensible economic moat." t0 = 142.56,
t1 = 145.12; harness.ctx('04', 142.6) -> beat_index 342, beat_phase 0.514, rms 0.224, section 7.

Every cell sits in film 04's own world: the window is the film's real cut
(04-oracles-moat/src/glass.cut(), seed 4, read-only import, never modified) and the
puppets are its Reiniger rig (puppets.Human). Archival frames come from harness.plate
(candidates, rights unchecked; cached in out/plates). Film 04 is all-glass by design, so
archival plates enter only where the lineage itself is archival / footage-based.
Every cell: cell_<id>(c) -> 270x480x3 uint8, c = harness.ctx('04', T_DEF).
"""
import sys, os, json, math, re, hashlib
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/04-oracles-moat/src')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
import harness as h
import glass as G
import puppets as PP

FILM = '04'
W, H = 480, 270
T_DEF = 142.60
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
BEATS = np.array(h.GRID[FILM]['beat_times'])
LINES = [l for l in h.CUES[FILM]['lines'] if l.get('timed')]
WIN = G.cut()
REGP = WIN.region                      # region id per piece
PIECE = WIN.label                      # 540x960 piece id
CROP = (120, 25, 840, 430)             # view of the window: 720x405 -> 480x270 (x1.5)
STONE = np.array([0.055, 0.05, 0.048], np.float32)
LEADC = np.array([0.03, 0.028, 0.026], np.float32)


def F(sz, b=False):
    return ImageFont.truetype(h.FONTB if b else h.FONT, sz)


def is_reg(*names):
    return np.isin(REGP, [G.R[n] for n in names])


def gain_tdef():
    """the defining-passage state: moat flooded, side lancets cut off from the light."""
    g = np.ones(WIN.n + 1, np.float32)
    g[WIN.lancet != 1] = 0.22
    g[is_reg('moat')] = 1.55
    return g


def emit(g, tex=True):
    E = WIN.rgb[PIECE] * (g[PIECE] * (WIN.texture if tex else 1.0))[..., None]
    E = E.astype(np.float32)
    E[~WIN.inside] = STONE
    E[WIN.lead & WIN.inside] = LEADC
    return E


def bloom(E, r=10, k=0.45):
    return E + k * ndimage.gaussian_filter(E, (r, r, 0))


def view(E, bl=True):
    E = bloom(E) if bl else E
    x0, y0, x1, y1 = CROP
    im = Image.fromarray((np.clip(E[y0:y1, x0:x1], 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.resize((W, H), Image.LANCZOS))


def V(x, y):
    return ((x - CROP[0]) / 1.5, (y - CROP[1]) / 1.5)


def vmask(m):
    x0, y0, x1, y1 = CROP
    return np.asarray(Image.fromarray((m[y0:y1, x0:x1] * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)) / 255.0


def puppets(specs):
    """specs: list of (kind, x, contact_y, face, pose, scale, extra) in 960x540 coords -> mask 540x960."""
    im, d = PP.new_canvas()
    for kind, x, y, face, pose, s, extra in specs:
        p = dict(PP.REST); p.update(pose or {})
        PP.Human(kind, s).draw(d, p, x, y, face=face, extra=extra)
    return PP.finish(im)


HOLD = {'sh_n': 75, 'el_n': 15}


def fit(img, w, hgt):
    im = img if isinstance(img, Image.Image) else Image.fromarray(np.asarray(img, np.uint8))
    s = max(w / im.width, hgt / im.height); im = im.resize((int(im.width * s + 1), int(im.height * s + 1)))
    l, t = (im.width - w) // 2, (im.height - hgt) // 2
    return im.crop((l, t, l + w, t + hgt))


def plate960(q, i, at=0.5):
    return np.asarray(fit(h.plate(FILM, i, at, query=q), 960, 540), np.float32) / 255.0


def onset_peaks(c, t0, t1, thr=0.2):
    oc = c['onset_curve']; hs = c['hop_s']
    a, b = int(t0 / hs), int(t1 / hs); seg = oc[a:b]; out = []
    for k in range(1, len(seg) - 1):
        if seg[k] > thr and seg[k] >= seg[k - 1] and seg[k] > seg[k + 1]:
            out.append(((a + k) * hs, float(seg[k])))
    return out


def rms_at(c, t):
    return float(c['rms_curve'][min(int(t / c['hop_s']), len(c['rms_curve']) - 1)])


def strip_text(im, txt, y=None, sz=10, col=(235, 205, 140)):
    d = ImageDraw.Draw(im); y = H - 16 if y is None else y
    d.rectangle((0, y - 2, W, y + 14), fill=(8, 8, 8)); d.text((6, y), txt, font=F(sz), fill=col)


# centre lancet crop (960 coords) used by the triptych cells
CL = (385, 28, 576, 431)


def lancet_crop(E):
    x0, y0, x1, y1 = CL
    return E[y0:y1, x0:x1]


def tri(panes, gap=6):
    """three centre-lancet renderings side by side, each 270 tall."""
    im = Image.new('RGB', (W, H), (10, 9, 9))
    ws = []
    for p in panes:
        pi = Image.fromarray((np.clip(p, 0, 1) * 255).astype(np.uint8))
        s = H / pi.height; pi = pi.resize((int(pi.width * s), H), Image.LANCZOS); ws.append(pi)
    tot = sum(p.width for p in ws) + gap * 2; x = (W - tot) // 2
    xs = []
    for p in ws:
        im.paste(p, (x, 0)); xs.append(x); x += p.width + gap
    return im, xs, H / panes[0].shape[0]


# ------------------------------------------------------------------ 1 · IOW:S003 AnyGameRenderer
def cell_IOW_S003(c):
    """One authoritative execution (the cut + t_def gains + the rich puppet at x=480), three
    manifestations; an invention ledger compares each against the trace piece by piece."""
    g = gain_tdef()
    pm = puppets([('rich', 480, 425, -1, {'sh_n': 40}, 1.25, None)])
    trace = emit(g) * (1 - 0.92 * pm[..., None])
    A = lancet_crop(trace)
    # B: engraving manifestation -- hatch density = piece luminance; drops the puppet (missing entity)
    lum = (WIN.rgb * g[:, None]).mean(1)
    yy, xx = np.mgrid[0:540, 0:960]
    hat = ((xx + yy) % 6 < 6 * np.clip(lum[PIECE], 0, 1)).astype(np.float32)
    hat = np.maximum(hat, ((xx - yy) % 7 < 7 * np.clip(lum[PIECE] - 0.5, 0, 1)))
    Bm = np.dstack([0.93 * hat, 0.88 * hat, 0.78 * hat]); Bm[WIN.lead | ~WIN.inside] = 0.05
    B = lancet_crop(Bm)
    # C: archival-dressed manifestation -- a real stained-glass plate pushed through the lancet
    pl = plate960('stained glass window light', 0, 0.5)
    Cm = pl * (0.4 + 0.8 * g[PIECE])[..., None] * WIN.texture[..., None]
    Cm[~WIN.inside] = STONE; Cm[WIN.lead & WIN.inside] = LEADC
    Cm = Cm * (1 - 0.92 * pm[..., None] * (xx > 480)[..., None])       # the plate keeps only half the puppet
    C = lancet_crop(Cm)
    # ledger per piece: changed (luminance delta), invented (hue far from trace), missing (puppet)
    def per_piece(E):
        L = E.mean(2); return ndimage.mean(L, PIECE, np.arange(WIN.n + 1))
    lt = per_piece(trace)
    im, xs, s = tri([A, B, C])
    d = ImageDraw.Draw(im)
    lab_c = lancet_crop(PIECE)
    counts = []
    for k, (M, x0) in enumerate(zip([Bm, Cm], xs[1:])):
        lm = per_piece(M); dl = np.abs(lm - lt)
        hue_t = ndimage.mean(trace[..., 0] - trace[..., 2], PIECE, np.arange(WIN.n + 1))
        hue_m = ndimage.mean(M[..., 0] - M[..., 2], PIECE, np.arange(WIN.n + 1))
        inv = (np.abs(hue_m - hue_t) > 0.35) & (WIN.lancet == 1)
        chg = (dl > 0.18) & ~inv & (WIN.lancet == 1)
        counts.append((int(chg.sum()), int(inv.sum())))
        for ids, col in ((chg, (240, 170, 40)), (inv, (230, 40, 200))):
            m = np.isin(lab_c, np.nonzero(ids)[0])
            edge = m ^ ndimage.binary_erosion(m, iterations=2)
            ys, xs_ = np.nonzero(edge[::2, ::2])
            for y_, x_ in zip(ys * 2 * s, xs_ * 2 * s):
                d.point((x0 + x_, y_), fill=col)
        # missing entity: the puppet silhouette outlined red where it is absent
        pc = lancet_crop(pm) > 0.5
        absent = pc if k == 0 else (pc & (np.arange(pc.shape[1])[None, :] + CL[0] <= 480))
        e = absent ^ ndimage.binary_erosion(absent, iterations=2)
        ys, xs_ = np.nonzero(e)
        for y_, x_ in zip(ys * s, xs_ * s):
            d.point((x0 + x_, y_), fill=(255, 40, 30))
    f = F(9, True)
    d.text((xs[0] + 3, 3), 'TRACE', font=f, fill=(255, 230, 160))
    d.text((xs[1] + 3, 3), f'B chg{counts[0][0]} inv{counts[0][1]}', font=f, fill=(255, 230, 160))
    d.text((xs[2] + 3, 3), f'C chg{counts[1][0]} inv{counts[1][1]}', font=f, fill=(255, 230, 160))
    cell_IOW_S003.counts = counts
    return np.asarray(im)


# ------------------------------------------------------------------ 2 · OUL:les-lieux-dune-fugue
def cell_OUL_les_lieux_dune_fugue(c):
    """The place returns (the window, same camera position); the memory track jumps: the barn lancet
    as it was lit at capture 19.96-25.0 s ("build bigger barns") is laid into the centre doorway."""
    g = gain_tdef()
    E = emit(g) * 0.85
    # remembered state: the whole window lit by the rms of the Luke 12 reading (interval, not a date)
    r_then = np.mean([rms_at(c, t) for t in np.arange(19.96, 25.0, 0.25)])
    gm = np.full(WIN.n + 1, 0.6 + r_then, np.float32)
    M = emit(gm)
    barn = M[30:431, 195:386]                 # left lancet (the bench)
    mask_l = WIN.lancet_px[30:431, 195:386] == 0
    # place it over the doorway (centre lancet) -- the link is inferred: soft, dashed edge
    out = E.copy()
    tgt = out[30:431, 385:576]
    cm = WIN.lancet_px[30:431, 385:576] == 1
    m = (mask_l & cm).astype(np.float32)
    m = ndimage.gaussian_filter(m, 6) * 0.62
    tgt[:] = tgt * (1 - m[..., None]) + barn * m[..., None] * 1.15
    # the bench itself, at the present: dark, silent
    im = Image.fromarray(view(out))
    d = ImageDraw.Draw(im)
    ys, xs = np.nonzero(m > 0.25)
    edge = (m > 0.25) ^ ndimage.binary_erosion(m > 0.25, iterations=2)
    ey, ex = np.nonzero(edge)
    for k, (y_, x_) in enumerate(zip(ey, ex)):
        if (k // 9) % 2 == 0:
            px, py = V(x_ + 385, y_ + 30); d.point((px, py), fill=(250, 240, 200))
    d.text((6, 4), 'place: window (same set-up)   capture 142.60 s', font=F(9), fill=(220, 210, 190))
    d.text((6, 16), f'memory: barn, "roughly" 19.96-25.0 s  link inferred', font=F(9), fill=(220, 210, 190))
    return np.asarray(im)


# ------------------------------------------------------------------ 3 · PAE:010 MLS deformation
def mls(img, p, q, mode, alpha=1.0, step=4):
    """backward MLS: output pixel v sampled at f(v) with handles q->p (targets back to sources)."""
    hh, ww = img.shape[:2]
    gy, gx = np.mgrid[0:hh:step, 0:ww:step].astype(np.float32)
    v = gx + 1j * gy
    P = q[:, 0] + 1j * q[:, 1]; Q = p[:, 0] + 1j * p[:, 1]
    wgt = 1.0 / (np.abs(P[:, None, None] - v[None]) ** (2 * alpha) + 1e-6)
    sw = wgt.sum(0)
    ps = (wgt * P[:, None, None]).sum(0) / sw; qs = (wgt * Q[:, None, None]).sum(0) / sw
    ph = P[:, None, None] - ps; qh = Q[:, None, None] - qs
    if mode == 'affine':
        a = np.stack([ph.real, ph.imag], -1); b = np.stack([qh.real, qh.imag], -1)
        A = np.einsum('kij,kijm,kijn->ijmn', wgt, a, a); B = np.einsum('kij,kijm,kijn->ijmn', wgt, a, b)
        Mx = np.linalg.solve(A + 1e-6 * np.eye(2), B)
        dv = np.stack([(v - ps).real, (v - ps).imag], -1)
        f = np.einsum('ijm,ijmn->ijn', dv, Mx); fv = f[..., 0] + 1j * f[..., 1] + qs
    else:
        num = (wgt * np.conj(ph) * qh).sum(0); den = (wgt * np.abs(ph) ** 2).sum(0)
        if mode == 'similarity':
            fv = (v - ps) * num / den + qs
        else:
            r = (v - ps) * num; fv = np.abs(v - ps) * r / (np.abs(r) + 1e-9) + qs
    fx = np.asarray(Image.fromarray(fv.real.astype(np.float32)).resize((ww, hh), Image.BILINEAR))
    fy = np.asarray(Image.fromarray(fv.imag.astype(np.float32)).resize((ww, hh), Image.BILINEAR))
    return np.dstack([ndimage.map_coordinates(img[..., k], [fy, fx], order=1, mode='constant', cval=0.05)
                      for k in range(3)])


def cell_PAE_010(c):
    """Same handles, three MLS families. Moat handles pushed outward by rms(t_def) (the moat widens
    against the icon); face/halo/jar handles protected (zero displacement)."""
    E = lancet_crop(emit(gain_tdef()))
    hh, ww = E.shape[:2]
    cx, cy = ww / 2, hh * 0.6
    push = 25 + 140 * c['rms']                     # the moat floods INWARD onto the panel
    src, dst = [], []
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        p = np.array([cx + 0.40 * ww * np.cos(a), cy + 0.36 * hh * np.sin(a)])
        src.append(p); dst.append(p - push * np.array([np.cos(a), np.sin(a)]) * np.array([0.55, 1.0]))
    for y in (100, 140, 240):                       # protected features: face, halo, jar
        src.append(np.array([cx, y])); dst.append(np.array([cx, y]))
    src, dst = np.array(src, np.float32), np.array(dst, np.float32)
    panes = [mls(E, src, dst, m) for m in ('affine', 'similarity', 'rigid')]
    im, xs, s = tri(panes)
    d = ImageDraw.Draw(im)
    for x0, name in zip(xs, ('AFFINE', 'SIMILARITY', 'RIGID')):
        for (a, b) in zip(src, dst):
            d.line((x0 + a[0] * s, a[1] * s, x0 + b[0] * s, b[1] * s), fill=(255, 220, 120))
            d.ellipse((x0 + b[0] * s - 2, b[1] * s - 2, x0 + b[0] * s + 2, b[1] * s + 2), fill=(255, 60, 40))
        d.text((x0 + 3, 3), name, font=F(9, True), fill=(255, 235, 170))
    return np.asarray(im)


# ------------------------------------------------------------------ 4 · IOW:S010 Aspen Movie Map
def cell_IOW_S010(c):
    """Each lancet is a street node with footage (then/now/after); the moat ring is the edge into
    the 'now' node that has NO recorded transition, so it renders as void, never as fabricated street."""
    nodes = [plate960('a wooden barn full of harvested grain', 1), plate960('stock exchange trading floor crowded with traders and ticker tape', 0),
             plate960('a coffin carried into a church', 5)]
    out = np.zeros((540, 960, 3), np.float32) + STONE
    for k, P in enumerate(nodes):
        m = (WIN.lancet_px == k) & ~WIN.lead
        out[m] = P[m] * (1.0 if k == 1 else 0.45)
    moat = is_reg('moat')[PIECE] & ~WIN.lead
    yy, xx = np.mgrid[0:540, 0:960]
    hatch = ((xx + yy) % 8 < 2).astype(np.float32)
    out[moat] = (0.04 + 0.22 * hatch[moat])[..., None] * np.array([0.6, 0.75, 0.8])
    out[WIN.lead & WIN.inside] = LEADC
    im = Image.fromarray(view(out, bl=False)); d = ImageDraw.Draw(im)
    # navigation affordances: only edges with footage get an arrow
    for k, (xc, txt) in enumerate(((290, '<'), (480, '^'), (670, '>'))):
        x, y = V(xc, 405)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=(255, 230, 150), width=2)
        d.text((x, y), txt, font=F(12, True), fill=(255, 230, 150), anchor='mm')
    x, y = V(480, 40)
    d.text((x, y), 'no footage', font=F(9, True), fill=(150, 200, 210), anchor='mm')
    return np.asarray(im)


# ------------------------------------------------------------------ 5 · IOW:S026 Drip Music
def cell_IOW_S026(c):
    """Score: water drips into the moat (the vessel). Predicted drops = beats 135.0-145.12 s (score spans the moat line);
    actual drops = measured onset peaks. Water level = actual/predicted; ripples age by time."""
    t0 = 135.0
    pred = BEATS[(BEATS >= t0) & (BEATS <= 145.12)]   # score runs to the line's end
    act = onset_peaks(c, t0, T_DEF, 0.35)
    lvl = min(1.0, len(act) / max(1, len(pred)))
    g = np.full(WIN.n + 1, 0.12, np.float32)
    moatp = is_reg('moat')
    ys, xs = np.nonzero(is_reg('moat')[PIECE])
    ytop, ybot = ys.min(), ys.max()
    wl = ybot - lvl * (ybot - ytop)
    filled = moatp & (WIN.cy >= wl)
    g[filled] = 1.6; g[moatp & ~filled] = 0.03
    E = emit(g)
    im = Image.fromarray(view(E)); d = ImageDraw.Draw(im)
    _, wly = V(0, wl)
    # drops: x on the moat ring, height by age (falls in 0.35 s)
    rng = np.random.default_rng(26)
    for (ta, s_) in act:
        age = T_DEF - ta
        side = 1 if rng.random() > 0.5 else -1
        x = V(480 + side * (82 + rng.random() * 8), 0)[0]
        if age < 0.35:
            y = 5 + (wly - 5) * age / 0.35
            d.line((x, y - 10, x, y), fill=(200, 240, 245), width=2)
        r = 2 + 18 * min(age, 2.0)
        a = int(255 * max(0, 1 - age / 4))
        d.ellipse((x - r, wly - r * 0.25, x + r, wly + r * 0.25), outline=(a, a, a))
    for tb in pred:                       # predicted drops as ticks along the sill
        x = 20 + (tb - t0) / (145.12 - t0) * 440
        d.line((x, 258, x, 264), fill=(120, 110, 90))
    for (ta, s_) in act:
        x = 20 + (ta - t0) / (145.12 - t0) * 440
        d.line((x, 250, x, 258), fill=(140, 230, 240), width=2)
    d.text((6, 4), f'drops: {len(act)} actual / {len(pred)} predicted (beats)', font=F(9), fill=(200, 230, 235))
    cell_IOW_S026.n = (len(act), len(pred))
    return np.asarray(im)


# ------------------------------------------------------------------ 6 · PAE:052 Gilliam cut-outs
def cell_PAE_052(c):
    """Paper cut-out from an archival print (castle with moat), a drawbridge cut as a separate piece
    on a split-pin pivot; animated on twos: the previous exposure (1/12 s earlier) is the onion skin."""
    bg = view(emit(gain_tdef())).astype(np.float32) * 0.55
    src = np.asarray(fit(h.plate(FILM, 0, 0.5, query='castle with moat and drawbridge'), 300, 169))
    im = Image.fromarray(bg.astype(np.uint8))
    # cut a jagged silhouette (hand-scissored polygon) from the print
    rng = np.random.default_rng(52)
    pts = [(10, 168), (8, 60), (40, 40), (60, 6), (90, 30), (150, 20), (170, 2), (200, 30), (260, 25), (292, 70), (290, 168)]
    pts = [(x + rng.integers(-4, 5), y + rng.integers(-3, 4)) for x, y in pts]
    m = Image.new('L', (300, 169), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    border = m.filter(ImageFilter.MaxFilter(7))
    paper = Image.new('RGB', (300, 169), (238, 232, 214))
    piece = Image.composite(Image.fromarray(src), paper, m)
    ox, oy = 90, 60
    shadow = Image.new('RGB', (300, 169), (0, 0, 0))
    im.paste(shadow, (ox + 6, oy + 6), border.point(lambda v: v // 2))
    im.paste(piece, (ox, oy), border)
    # the drawbridge: a strip of the same print, pivoting at its base on a split pin
    br = Image.fromarray(np.clip(src[95:169, 110:175].astype(int) * 0.7, 0, 255).astype(np.uint8)).resize((60, 90))
    ImageDraw.Draw(br).rectangle((0, 0, 59, 89), outline=(245, 240, 225), width=3)
    brm = Image.new('L', br.size, 255)
    pivot = (ox + 145, oy + 165)
    def place(angle, alpha):
        r = br.rotate(angle, expand=True, resample=Image.BICUBIC); rm = brm.rotate(angle, expand=True)
        # rotate about bottom edge midpoint
        a = math.radians(angle); hx, hy = 0, 45
        cx_, cy_ = r.width / 2, r.height / 2
        bx = cx_ + hx * math.cos(a) + hy * math.sin(a); by = cy_ - hx * math.sin(a) + hy * math.cos(a)
        pos = (int(pivot[0] - bx), int(pivot[1] - by))
        im.paste(r, pos, rm.point(lambda v: int(v * alpha)))
    # drawbridge angle: measured beat phase; on twos (12 fps) the previous exposure is 2/24 s back
    ph = c['beat_phase']; per = 60 / c['tempo']
    ph_prev = (ph - (1 / 12) / per) % 1
    place(-90 + 90 * ph_prev, 0.35)
    place(-90 + 90 * ph, 1.0)
    d = ImageDraw.Draw(im)
    d.ellipse((pivot[0] - 4, pivot[1] - 4, pivot[0] + 4, pivot[1] + 4), fill=(200, 160, 60), outline=(60, 40, 10))
    return np.asarray(im)


# ------------------------------------------------------------------ 7 · IOW:S035 RoboNuggets gauntlet
def cell_IOW_S035(c):
    """The bar is frozen BEFORE any candidate: the film's own window at t_def (hash shown).
    Candidate glass = six archival stained-glass plates. A piece accepts a candidate only if its
    colour is within tolerance of the bar; the moat pieces' bar changed at 142.56 s (line onset),
    so judgments made against the 141.9 s bar are invalidated (white outline)."""
    bar = emit(gain_tdef())
    hsh = hashlib.md5(bar.tobytes()).hexdigest()[:8]
    ref = ndimage.mean(bar.mean(2), PIECE, np.arange(WIN.n + 1))
    refc = np.stack([ndimage.mean(bar[..., k], PIECE, np.arange(WIN.n + 1)) for k in range(3)], 1)
    out = bar * 0.55 + 0.05
    acc = np.zeros(WIN.n + 1, bool)
    for i in range(6):
        P = plate960('stained glass window light', i)
        pc = np.stack([ndimage.mean(P[..., k], PIECE, np.arange(WIN.n + 1)) for k in range(3)], 1)
        ok = (np.abs(pc - refc).sum(1) < 0.28) & ~acc & WIN.inside[WIN.cy.astype(int).clip(0, 539), WIN.cx.astype(int).clip(0, 959)]
        ok[0] = False
        m = np.isin(PIECE, np.nonzero(ok)[0])
        out[m] = P[m] * 1.1
        acc |= ok
    out[WIN.lead & WIN.inside] = LEADC; out[~WIN.inside] = STONE
    im = Image.fromarray(view(out, bl=True)); d = ImageDraw.Draw(im)
    inv = is_reg('moat') & acc
    m = np.isin(PIECE, np.nonzero(is_reg('moat'))[0])
    e = vmask((m ^ ndimage.binary_erosion(m, iterations=3)).astype(np.float32)) > 0.3
    a = np.asarray(im).copy(); a[e] = (255, 255, 255)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    d.text((6, 4), f'bar frozen #{hsh}  accepted {int(acc.sum())}/{WIN.n} pieces  moat judgments void', font=F(9), fill=(240, 230, 200))
    cell_IOW_S035.n = int(acc.sum())
    return np.asarray(im)


# ------------------------------------------------------------------ 8 · ALL:060 Losers
def cell_ALL_060(c):
    """Two IDENTICAL cut-outs (same puppet, same pose, same empty plate). Only the surrounding
    responses differ: the crowd turns toward the one inside the moat and away from the one outside.
    Position = who faces whom, never a property of the figure."""
    g = gain_tdef(); g[WIN.lancet == 0] = 0.55
    E = emit(g)
    spec = [('poor', 285, 428, 1, HOLD, 1.5, {'plate': 'n'}),          # outside, left lancet
            ('poor', 470, 405, 1, HOLD, 1.5, {'plate': 'n'})]          # inside the moat, centre
    crowd = []
    for x in (400, 430, 520, 560):                                   # inside ring: face the centre figure
        crowd.append(('poor', x, 428, 1 if x < 470 else -1, {'sh_n': 120, 'el_n': 40}, 1.05, None))
    for x in (220, 345, 372):                                        # around the outsider: backs turned
        crowd.append(('rich', x, 428, -1 if x < 285 else 1, {'spine': -8}, 1.05, None))
    pm = puppets(spec + crowd)
    out = E * (1 - 0.94 * pm[..., None])
    im = Image.fromarray(view(out)); d = ImageDraw.Draw(im)
    x, y = V(280, 440); d.text((x, y), '"irresponsible"', font=F(9), fill=(200, 190, 170), anchor='mm')
    x, y = V(480, 440); d.text((x, y), '"visionary"', font=F(9), fill=(240, 220, 150), anchor='mm')
    d.text((6, 4), 'same cut-out, same plate (lyric 161.4-170.7 s)', font=F(9), fill=(200, 190, 170))
    return np.asarray(im)


# ------------------------------------------------------------------ 9 · OUL:la-mort-en-ce-jardin
def cell_OUL_la_mort_en_ce_jardin(c):
    """Escape problem: the poor man must cross the flooded moat to reach the lit centre.
    Surreal interruption with a material rule: the icon's halo is taken out of the glass and floats
    as a ring-boat. Conserved: halo light leaves the window (pieces go dead) and its pixel area is
    the boat's area."""
    g = gain_tdef(); g[WIN.lancet == 0] = 0.5
    halo = is_reg('halo'); g[halo] = 0.0
    E = emit(g)
    area = int(np.isin(PIECE, np.nonzero(halo)[0]).sum())
    # ring boat with the same area (in 960 px), floating in the moat at the sill
    r_out = 62; r_in = math.sqrt(max(r_out ** 2 - 3.2 * area / math.pi, 1))
    cx, cy = 430, 412
    yy, xx = np.mgrid[0:540, 0:960]
    rr = np.hypot((xx - cx), (yy - cy) * 3.2)
    ring = (rr <= r_out) & (rr >= r_in)
    E[ring] = np.array([1.0, 0.82, 0.3]) * 1.4
    pm = puppets([('poor', cx, cy, 1, HOLD, 1.5, {'plate': 'n'})])
    E = E * (1 - 0.95 * pm[..., None])
    im = Image.fromarray(view(E)); d = ImageDraw.Draw(im)
    d.text((6, 4), f'halo removed from glass: {area} px  ->  boat {int(ring.sum())} px', font=F(9), fill=(240, 220, 160))
    cell_OUL_la_mort_en_ce_jardin.area = (area, int(ring.sum()))
    return np.asarray(im)


# ------------------------------------------------------------------ 10 · IOW:S059 ELIZA DOCTOR
DOCTOR = [  # (keyword, rank, decomposition regex, reassembly) -- subset of the 1966 DOCTOR script
    ('computer', 50, r'.*', 'DO COMPUTERS WORRY YOU'),
    ('remember', 5, r'.*remember (.*)', 'DO YOU OFTEN THINK OF {0}'),
    ('if', 3, r'.*if (.*)', 'DO YOU THINK ITS LIKELY THAT {0}'),
    ('dream', 3, r'.*', 'WHAT DOES THAT DREAM SUGGEST TO YOU'),
    ('mean', 0, r'.*', None),
    ('i', 0, r'.*\bi (.*)', 'YOU SAY YOU {0}'),
    ('you', 0, r'.*\byou (.*)', 'WE WERE DISCUSSING YOU -- NOT ME'),
    ('your', 0, r'.*\byour (.*)', 'WHY ARE YOU CONCERNED OVER MY {0}'),
    ('my', 2, r'.*\bmy (.*)', 'YOUR {0}'),
    ('why', 0, r'.*', 'WHY DO YOU ASK'),
    ('alike', 10, r'.*', 'IN WHAT WAY'),
]
NONE = ['I AM NOT SURE I UNDERSTAND YOU FULLY', 'PLEASE GO ON', 'WHAT DOES THAT SUGGEST TO YOU']
SWAP = {'my': 'your', 'your': 'my', 'i': 'you', 'you': 'i', 'me': 'you', 'am': 'are'}


def eliza(text, state):
    ws = re.findall(r"[a-z']+", text.lower())
    hits = sorted([(r, k, dec, rs) for k, r, dec, rs in DOCTOR if k in ws and rs], key=lambda z: -z[0])
    if not hits:
        if state['mem']:
            return state['mem'].pop(0), 'MEMORY', None
        state['n'] += 1; return NONE[state['n'] % 3], 'NONE', None
    r, k, dec, rs = hits[0]
    m = re.match(dec, ' '.join(ws))
    frag = ' '.join(SWAP.get(w, w) for w in (m.group(1).split() if m and m.groups() else []))[:40].upper()
    if k == 'my':
        state['mem'].append('EARLIER YOU SAID YOUR ' + frag)
    return rs.format(frag), k, frag


def cell_IOW_S059(c):
    """Run the DOCTOR rules over every line up to t_def. A line that fires a keyword makes the window
    answer (light); a line with no keyword gets the fallback and the window does not move.
    At t_def no DOCTOR keyword is present: the moat flood is NOT rendered -- the rule machine holds."""
    st = dict(mem=[], n=0); log = []
    for l in LINES:
        if l['t0'] > T_DEF: break
        resp, k, frag = eliza(l['text'], st); log.append((l, resp, k))
    last_fire = [x for x in log if x[2] not in ('NONE', 'MEMORY')][-1]
    # the window keeps the state of the last fired line (section-free: all pieces at that line's rms)
    gl = 0.25 + rms_at(c, last_fire[0]['t0'] + 0.5)
    g = np.full(WIN.n + 1, gl, np.float32)
    E = emit(g)
    # a strip of paper teletype covering the sill (<= 15%)
    im = Image.fromarray(view(E)); d = ImageDraw.Draw(im)
    d.rectangle((0, 232, W, H), fill=(226, 220, 200))
    l, resp, k = log[-1]
    d.text((6, 234), '> ' + l['text'][:74].upper(), font=F(8), fill=(40, 30, 20))
    d.text((6, 247), resp + f'   [{k}]', font=F(9, True), fill=(120, 20, 10))
    d.text((6, 259), f'last rule fired: "{last_fire[2]}" at {last_fire[0]["t0"]:.1f} s -> window holds', font=F(8), fill=(60, 50, 40))
    cell_IOW_S059.log = (resp, k, last_fire[2], last_fire[0]['t0'])
    return np.asarray(im)


# ------------------------------------------------------------------ 11 · ALL:103 We Feel Fine
CATS = {'relax': ('relax',), 'save/hoard': ('save', 'saved', 'barn', 'accumulat', 'grain'), 'god': ('god', 'lord', 'jesus', 'soul', 'heaven', 'luke'),
        'money': ('wealth', 'money', 'fortune', 'share', 'invest', 'yield', 'value', 'balance', 'moat', 'price', 'billion'),
        'death/will': ('will', 'grave', 'mourn', 'night', 'end')}
CCOL = {'relax': (0.98, 0.72, 0.14), 'save/hoard': (0.78, 0.18, 0.10), 'god': (1.0, 0.86, 0.4), 'money': (0.10, 0.62, 0.66),
        'death/will': (0.36, 0.14, 0.58), 'uncategorised': (0.6, 0.6, 0.6)}


def cat_of(t):
    s = t.lower()
    for k, ws in CATS.items():
        if any(w in s for w in ws): return k
    return 'uncategorised'


def cell_ALL_103(c):
    """Corpus = the song's own timed lines (n stated, nothing outside it). Each line is a shard cut
    from a real piece of this window (piece chosen by hash), colour = manual category, size = line
    duration; shards cluster by category; the line at t_def returns to its own wording."""
    g = np.full(WIN.n + 1, 0.08, np.float32)
    bg = view(emit(g)).astype(np.float32)
    im = Image.fromarray(bg.astype(np.uint8))
    cats = list(CCOL)
    centres = {k: (60 + 72 * i, 120 + (35 if i % 2 else -35)) for i, k in enumerate(cats)}
    rng = np.random.default_rng(103)
    big = None
    for l in LINES:
        k = cat_of(l['text'])
        pid = 1 + int(hashlib.md5(l['text'].encode()).hexdigest(), 16) % WIN.n
        ys, xs = np.nonzero(PIECE == pid)
        if len(ys) == 0: continue
        sm = (PIECE[ys.min():ys.max() + 1, xs.min():xs.max() + 1] == pid)
        sc = 0.35 + 0.12 * (l['t1'] - l['t0'])
        sh = Image.fromarray((sm * 255).astype(np.uint8)).resize((max(3, int(sm.shape[1] * sc)), max(3, int(sm.shape[0] * sc))))
        col = tuple(int(255 * v) for v in CCOL[k])
        tile = Image.new('RGB', sh.size, col)
        cx, cy = centres[k]
        x = int(cx + rng.normal(0, 18)); y = int(cy + rng.normal(0, 26))
        if l['t0'] <= T_DEF <= l['t1']:
            big = (l, sh, col, k); continue
        im.paste(tile, (x - sh.width // 2, y - sh.height // 2), sh)
    d = ImageDraw.Draw(im)
    if big:
        l, sh, col, k = big
        sh2 = sh.resize((sh.width * 3, sh.height * 3))
        im.paste(Image.new('RGB', sh2.size, col), (240 - sh2.width // 2, 205 - sh2.height // 2), sh2)
        d.text((240, 245), l['text'], font=F(9), fill=(235, 230, 210), anchor='mm')
    for k, (x, y) in centres.items():
        d.text((x, 30 if y < 120 else 175 + 0), k, font=F(8), fill=tuple(int(200 * v) + 40 for v in CCOL[k]), anchor='mm')
    d.text((6, 258), f'n = {len(LINES)} timed lines of this song only; categories hand-made', font=F(8), fill=(170, 165, 150))
    return np.asarray(im)


# ------------------------------------------------------------------ 12 · IOW:S085 Sword of Damocles
def cell_IOW_S085(c):
    """See-through HMD: the window's lead cames as 3-D vectors on the plane z=0 and the puppet plane at
    z=-1.6 m, reprojected for a head pose driven by measured beat phase (yaw) and rms (pitch, looking
    up at the moat apex). Green vector light over a dim recorded room (half-silvered)."""
    room = h.plate(FILM, 2, 0.5, query='a coffin carried into a church').astype(np.float32) * 0.28
    img = room.copy()
    edge = WIN.lead & WIN.inside
    ys, xs = np.nonzero(edge[::2, ::2]); ys, xs = ys * 2, xs * 2
    moat_e = is_reg('moat')[PIECE[ys, xs - 1].clip(0)] | is_reg('moat')[PIECE[ys, (xs + 1).clip(0, 959)]]
    X = (xs - 480) / 180.0; Y = -(ys - 270) / 180.0; Z = np.zeros_like(X)
    pm = puppets([('rich', 480, 425, -1, {'sh_n': 40}, 1.25, None)])
    py_, px_ = np.nonzero((pm > 0.5) ^ ndimage.binary_erosion(pm > 0.5, iterations=2))
    X = np.r_[X, (px_ - 480) / 180.0]; Y = np.r_[Y, -(py_ - 270) / 180.0]; Z = np.r_[Z, np.full(len(px_), -1.6)]
    tag = np.r_[np.where(moat_e, 2, 1), np.zeros(len(px_), int)]
    yaw = math.radians(28 * math.sin(2 * math.pi * c['beat_phase'])); pitch = math.radians(3 + 12 * c['rms'])
    cam = np.array([0.0, 0.1, -4.2])
    Ry = np.array([[math.cos(yaw), 0, math.sin(yaw)], [0, 1, 0], [-math.sin(yaw), 0, math.cos(yaw)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(pitch), -math.sin(pitch)], [0, math.sin(pitch), math.cos(pitch)]])
    P = np.stack([X, Y, Z], 1) - cam
    P = P @ (Rx @ Ry).T
    f = 330
    u = W / 2 + f * P[:, 0] / P[:, 2]; v = H / 2 - f * P[:, 1] / P[:, 2]
    ok = (P[:, 2] > 0.1) & (u >= 0) & (u < W) & (v >= 0) & (v < H)
    for t, col in ((1, (60, 255, 110)), (2, (190, 255, 200)), (0, (120, 255, 160))):
        sel = ok & (tag == t)
        img[v[sel].astype(int), u[sel].astype(int)] = col
    img = np.maximum(img, ndimage.gaussian_filter(img, (1.2, 1.2, 0)) * 1.6)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((6, 4), f'yaw {math.degrees(yaw):+.1f} (beat phase {c["beat_phase"]:.2f})  pitch {math.degrees(pitch):+.1f} (rms {c["rms"]:.2f})', font=F(9), fill=(120, 255, 150))
    return np.asarray(im)


# ------------------------------------------------------------------ 13 · IOW:S106 Pepsi Pavilion
def cell_IOW_S106(c):
    """Pavilion: the window's light enters a fog cloud (density = rms over the last 4 s) and falls on a
    concave mirror dome that floats a real, inverted image of the window and the visitors. Light output
    is bounded: the emitter is clipped at an operating limit (0.85)."""
    E = np.clip(emit(gain_tdef()), 0, 0.85)
    pm = puppets([('poor', 300, 430, 1, HOLD, 1.0, {'plate': 'n'}), ('rich', 660, 430, -1, {}, 1.0, None)])
    E = E * (1 - 0.95 * pm[..., None])
    small = np.asarray(Image.fromarray((np.clip(E, 0, 1) * 255).astype(np.uint8)).resize((W, H))).astype(np.float32) / 255
    img = small * 0.5
    # fog: noise field lit by the window colours, density by measured rms
    dens = float(np.mean([rms_at(c, t) for t in np.arange(T_DEF - 4, T_DEF, 0.1)]))
    rng = np.random.default_rng(106)
    fog = ndimage.gaussian_filter(rng.random((H, W)), 9); fog = (fog - fog.min()) / (fog.max() - fog.min())
    light = ndimage.gaussian_filter(small, (14, 14, 0))
    img = img + (fog[..., None] ** 1.5 * dens * 4.0) * light * 2.2
    # mirror dome: concave sphere -> inverted, radially compressed image of the scene
    cx, cy, R = 240, 205, 115
    yy, xx = np.mgrid[0:H, 0:W]
    rx, ry = (xx - cx) / R, (yy - cy) / (R * 0.55)
    rr = np.hypot(rx, ry); inside = rr < 1
    th = np.arctan2(ry, rx); rs = np.clip(rr, 0, 1) ** 0.8
    sx = W / 2 - rs * np.cos(th) * W * 0.30; sy = H * 0.42 - rs * np.sin(th) * H * 0.42
    refl = np.dstack([ndimage.map_coordinates(small[..., k], [sy, sx], order=1, mode='nearest') for k in range(3)])
    img[inside] = img[inside] * 0.25 + refl[inside] * 1.25 * (1 - 0.4 * rr[inside, None] ** 2)
    rim = (rr > 0.97) & (rr < 1.03); img[rim] = [0.8, 0.8, 0.75]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    ImageDraw.Draw(im).text((6, 4), f'fog density = mean rms 138.6-142.6 s = {dens:.2f}; emitter limit 0.85', font=F(9), fill=(200, 210, 220))
    return np.asarray(im)


# ------------------------------------------------------------------ 14 · IOW:S122 Man with a Movie Camera
def cell_IOW_S122(c):
    """The film shows its own apparatus: the backlight lamps behind the glass are revealed where the
    glass is thin, an archival camera is superimposed over the window (Vertov's double exposure), and the
    edit strip below holds this film's own frames at the measured line onsets, with source times."""
    g = gain_tdef()
    E = emit(g)
    # apparatus: the lamp bank behind the glass shows through the dead (dim) pieces
    yy, xx = np.mgrid[0:540, 0:960]
    lamps = np.zeros((540, 960), np.float32)
    for lx in range(230, 760, 60):
        for ly in range(70, 420, 70):
            lamps += np.exp(-((xx - lx) ** 2 + (yy - ly) ** 2) / 120.0)
    dim = (g[PIECE] < 0.5) & WIN.inside & ~WIN.lead
    E[dim] += lamps[dim, None] * np.array([1.0, 0.9, 0.7])
    base = view(E).astype(np.float32)
    cam = h.plate(FILM, 2, 0.5, query='movie camera on tripod cameraman filming').astype(np.float32)
    lum = cam.mean(2, keepdims=True) / 255
    img = base * (1 - 0.55 * lum) + cam * 0.55 * lum
    img[200:] *= 0.15
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    # edit strip: frames of THIS window at measured line onsets
    onsets = [l['t0'] for l in LINES if 120 < l['t0'] <= T_DEF][-4:]
    d.rectangle((0, 205, W, H), fill=(20, 16, 12))
    for k, t in enumerate(onsets):
        gk = np.full(WIN.n + 1, 0.3 + rms_at(c, t + 0.3), np.float32)
        if t >= 142.5: gk = gain_tdef()
        fr = Image.fromarray(view(emit(gk), bl=False)).resize((96, 54))
        x = 12 + k * 116
        im.paste(fr, (x, 212))
        d.text((x, 256), f'src {t:.2f} s', font=F(8), fill=(220, 200, 150))
    for x in range(4, W, 14):
        d.rectangle((x, 207, x + 6, 210), fill=(70, 60, 50)); d.rectangle((x, 266, x + 6, 269), fill=(70, 60, 50))
    return np.asarray(im)


# ------------------------------------------------------------------ 15 · IOW:S234 Operative Ekphrasis
def cell_IOW_S234(c):
    """The same description (the lyric at t_def) produces the moat by two traced pathways:
    left half = algorithmic (token 'moat' -> region id -> exact flood of the moat pieces);
    right half = connectionist retrieval (the archive's semantic search on the whole line -> plate #0,
    mapped into the same pieces). The seam is the intervention point."""
    lyric = c['lyric']
    toks = re.findall(r'[a-z]+', lyric.lower())
    rid = [G.R[t] for t in toks if t in G.R]
    g = gain_tdef(); g[is_reg('moat')] = 0.0
    E = emit(g) * 0.6
    moatpx = np.isin(WIN.region[PIECE], rid) & ~WIN.lead
    left = moatpx & (np.arange(960)[None, :] < 480)
    right = moatpx & (np.arange(960)[None, :] >= 480)
    E[left] = (np.array(G.COL['moat']) * 1.6)[None] * WIN.texture[left, None]
    P = plate960(lyric, 0)
    E[right] = np.clip(P[right] * 1.9, 0, 1.2)
    im = Image.fromarray(view(E)); d = ImageDraw.Draw(im)
    x, _ = V(480, 0); d.line((x, 0, x, 232), fill=(255, 255, 255))
    d.text((x - 6, 236), 'rule: "moat" -> region 19', font=F(9), fill=(150, 230, 235), anchor='ra')
    d.text((x + 6, 236), 'retrieval: search(line) -> #0', font=F(9), fill=(240, 210, 130), anchor='la')
    return np.asarray(im)


META = {
 'IOW:S003': dict(f=cell_IOW_S003, says='Many cinematic manifestations of ONE authoritative execution; an invention ledger flags missing / changed / invented entities.',
   mos='Authoritative trace = film 04\'s cut-once window + t_def gains + rich puppet. Three manifestations of the centre lancet (glass / engraving / archival stained-glass plate); per-piece ledger: amber=changed, magenta=invented, red=missing puppet.',
   inputs='glass.cut() label map; gain at t_def; plate("stained glass window light" #0); per-piece luminance/hue deltas', strength=2,
   why='The window is literally an execution that must not change (Tekle rule), so a renderer that may only restyle it, with every invention flagged, is the film\'s own law. Ledger is measured per piece.'),
 'OUL:les-lieux-dune-fugue': dict(f=cell_OUL_les_lieux_dune_fugue, says='A returning place orients the viewer while memory jumps; capture, remembered and screen time kept separate; inferred links stay visibly uncertain.',
   mos='Same set-up of the window at 142.6 s; the barn lancet as lit during the Luke 12 reading (interval 19.96-25.0 s, rms-averaged) is laid over the centre doorway with a dashed, inferred edge.',
   inputs='rms 19.96-25.0 s; t_def gains; lancet masks', strength=2,
   why='The window is the one place that returns all film long; laying the barn memory over the Berkshire panel says "same biblical problem" without a word. Remembered time kept as a range.'),
 'PAE:010': dict(f=cell_PAE_010, says='Drag landmark handles to reshape a historical image; compare affine / similarity / rigid MLS with features protected.',
   mos='Identical handles on the centre lancet: moat-ring handles pushed INWARD by 25+140*rms(t_def) px, face/halo/jar protected; affine, similarity and rigid MLS side by side as a triptych.',
   inputs='rms at t_def (push 25+140*rms px inward); glass crop', strength=1,
   why='Mechanism performed exactly (real MLS solver), but it bends the glass, which the film forbids (bland if the glass animates). Useful only as a counter-example or a dream insert.'),
 'IOW:S010': dict(f=cell_IOW_S010, says='Make a recorded place navigable; every transition needs footage; missing edges are labelled, never fabricated.',
   mos='Each lancet is a node with archival footage (barn / trading floor / church coffin); the moat ring is the one edge with no footage and renders as hatched void; arrows only where coverage exists.',
   inputs='plates: barn #1, stock exchange #0, coffin #5; moat region of the cut', strength=3,
   why='"Defensible moat" becomes a coverage policy: the place you cannot get into is exactly the edge nobody recorded. The mechanism and the lyric are the same statement.'),
 'IOW:S026': dict(f=cell_IOW_S026, says='Realize a minimal score under material conditions; log actual vs predicted drops; instruction is not the event.',
   mos='Score variant: water drips into the moat as vessel. Predicted drops = beats 135-145.12 s (whole moat line), actual drops so far drops = onset peaks; moat fills to actual/predicted; ripples age with time.',
   inputs='beat grid, onset peaks (thr 0.35) 135-142.6 s', strength=2,
   why='The moat is literally filled by the song\'s own measured events, and the gap between score and event is visible as water level. Brecht wording paraphrased, not quoted.'),
 'PAE:052': dict(f=cell_PAE_052, says='Reconstruct a physical cut-out workflow (cuts, pivots, frame interval, source prints) then make original scenes from usable fragments.',
   mos='A castle-and-moat archival print scissored out with paper border and shadow; its drawbridge is a separate strip on a split pin, angle = beat phase, previous exposure on twos as onion skin.',
   inputs='plate("castle with moat and drawbridge" #0); beat_phase, tempo', strength=2,
   why='Cut-out with visible pivot fits film 04\'s Reiniger hinge grammar; the drawbridge is the moat made operable. Risk: reads as Python pastiche if the foot ever appears.'),
 'IOW:S035': dict(f=cell_IOW_S035, says='Freeze an inspectable reference bar before delegating; compare before accept; a new bar voids earlier judgments.',
   mos='Bar = the film\'s own window at t_def, hashed. Six archival stained-glass plates bid per piece; only pieces within colour tolerance accept a candidate; moat pieces outlined white = judgments voided by the bar changing at the line onset.',
   inputs='gain_tdef hash; 6 plates; per-piece mean colour distance (<0.28)', strength=1,
   why='A quality gate is itself a moat, which is apt, but the frame reads as patchwork; the process is the interest, not the image.'),
 'ALL:060': dict(f=cell_ALL_060, says='Apparent social position changes when surrounding responses become visible; group geometry and access to space, no invented motives.',
   mos='Two identical cut-outs with the same empty plate; the crowd inside the moat faces the centre figure, the figures near the outsider turn their backs. The labels come from the song (161.4-170.7 s).',
   inputs='puppet rig; lyric "irresponsible / visionary / same empty plate" 161.44-170.7 s; t_def gains', strength=3,
   why='"Same empty plate" is exactly the Losers theorem: the figure is identical, only the responses position it. Drawn figures, no documentary subjects.'),
 'OUL:la-mort-en-ce-jardin': dict(f=cell_OUL_la_mort_en_ce_jardin, says='A surreal detail earns itself inside a survival/escape problem; resources conserved, it changes an allocation.',
   mos='The poor man must cross the flooded moat. The icon\'s halo is taken out of the glass (pieces go dead) and floats as a ring-boat of equal pixel area carrying him.',
   inputs='halo area from the cut (px) = ring area; t_def gains', strength=3,
   why='Conservation makes the joke: holiness is the only thing that can cross the moat, and the icon is visibly poorer for lending it. Changes an allocation, as the thesis demands.'),
 'IOW:S059': dict(f=cell_IOW_S059, says='Rule-based dialogue: keyword rank, decomposition, reassembly, memory queue; responsiveness is not understanding.',
   mos='DOCTOR rules run over every line up to t_def. The moat line has no DOCTOR keyword, so the fallback answers and the window holds the last fired state: the defining flood is refused.',
   inputs='cues.json lines to 142.56 s; DOCTOR subset; rms at last fired line', strength=2,
   why='A machine that responds without understanding refuses the defining beat, which is a pointed reading of the "Oracle". Teletype strip is about 14% of the frame.'),
 'ALL:103': dict(f=cell_ALL_103, says='An aggregate of personal expressions where each mark returns to its wording; bounded corpus, explicit denominator, category never replaces words.',
   mos='The song\'s own timed lines as shards cut from real pieces of the window (hash-chosen), coloured by hand-made category, sized by duration; the t_def line enlarged with its own words.',
   inputs='cues.json timed lines (n), durations; piece shapes from the cut', strength=1,
   why='Corpus is one author\'s lyric, not first-person expressions of many; aggregate pleasure is real but the human claim of the lineage does not hold here.'),
 'IOW:S085': dict(f=cell_IOW_S085, says='A tracked scene re-projects coherently with head pose; validate reprojection, latency, comfort.',
   mos='Lead cames as 3-D vectors (window plane z=0, puppet plane z=-1.6 m) re-projected for a head pose: yaw from beat phase, pitch up from rms; green vector light over a dim archival church (see-through).',
   inputs='beat_phase, rms at t_def; cut lead mask; plate(coffin church #2)', strength=2,
   why='The window stays frozen while the viewer moves, so the Tekle rule survives; parallax between puppet and glass is real. The head pose is a stand-in for a viewer.'),
 'IOW:S106': dict(f=cell_IOW_S106, says='Atmosphere and visitor movement jointly shape a responsive space; outputs bounded, historic apparatus kept distinct from analogue.',
   mos='Window light into fog (density = mean rms of the last 4 s) and onto a concave mirror dome that floats an inverted image of window and visitors; emitter clipped at 0.85.',
   inputs='rms 138.6-142.6 s; t_def gains; puppet rig', strength=2,
   why='The dome turns the triptych upside down, so the kingdom reads as a reflection under the floor. Visitors are passive here: the occupancy loop is missing.'),
 'IOW:S122': dict(f=cell_IOW_S122, says='A film that makes its own observation, editing and production available; source time and credits kept.',
   mos='Backlight lamp bank revealed through the dead glass; archival camera superimposed over the window; edit strip of this film\'s own frames at the measured line onsets with source times.',
   inputs='cues line onsets 126-142.6 s; rms; plate(camera #2)', strength=2,
   why='Exposes that the "church window" is a lit apparatus, which fits "This is not a song" (0.86 s). The camera plate shows an anonymous operator (archival, rights unchecked).'),
 'IOW:S234': dict(f=cell_IOW_S234, says='Compare computational pathways by which a description produces an artifact; trace interpretation vs execution.',
   mos='The lyric produces the moat twice: left = token "moat" maps to region id 19, exact flood; right = the archive\'s semantic search on the whole line returns plate #0 (a stack of bars), mapped into the same pieces.',
   inputs='lyric at t_def; glass region table; search(lyric) #0', strength=2,
   why='Retrieval answered "kingdom of God ... moat" with a stack of gold bars, so the connectionist path says what the song says. Both paths actually run. But the moat ring is thin, so the bars are not legible at this scale.'),
}


if __name__ == '__main__':
    import traceback
    pools = json.load(open('/home/user/moto/scion/the-accountability-sink/sweep/pools.json'))['pools'][FILM]
    ids = pools[:math.ceil(len(pools) / 2)]
    assert set(ids) == set(META), (set(ids) ^ set(META))
    only = sys.argv[1:]
    c = h.ctx(FILM, T_DEF)
    tiles, rows = [], []
    for sid in ids:
        m = META[sid]; e = h.CAT[sid]
        try:
            img = np.asarray(m['f'](c), np.uint8); assert img.shape == (H, W, 3), img.shape
        except Exception:
            traceback.print_exc(); img = np.zeros((H, W, 3), np.uint8)
        tiles.append(dict(img=img, id=sid, name=e['title'][:40], says=f"[{m['strength']}] " + m['mos'][:150]))
        rows.append(dict(id=sid, title=e['title'], family=e['family'], says=m['says'], mechanism_on_song=m['mos'],
                         measured_inputs=m['inputs'], t=T_DEF, strength=m['strength'], why=m['why']))
    h.grid(tiles, os.path.join(HERE, 'singles-a.jpg'), "Film 04 · The Oracle's Moat · singles, half a (15)",
           't_def = 142.60 s = BIBLE defining passage "defensible economic moat" (cues 142.56-145.12 s) · window = 04 src glass.cut() · [n] = strength')
    json.dump(rows, open(os.path.join(HERE, 'singles-a.json'), 'w'), indent=1, ensure_ascii=False)
    print('ok', len(rows))
    for f_ in ('cell_IOW_S003', 'cell_IOW_S026', 'cell_IOW_S035', 'cell_OUL_la_mort_en_ce_jardin', 'cell_IOW_S059'):
        fn = globals()[f_]; print(f_, {k: v for k, v in vars(fn).items()})
