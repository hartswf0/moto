"""LOOK C - THE DOLLAR FIELD (powers of ten, calibrated in houses).

Mechanism: an intaglio stipple in which every mark is one engraved house worth the lyric's
$31,500.  The field holds exactly 10^n houses; the picture they form (barn, elevator,
ledger, grain, rail yard, pylons, factory, silos, street) is the density they are sampled
from.  A zoom step is x10 in DOLLARS, not metres: 90 % of the houses leave radially (field
area / 10 -> each survivor's glyph area x 10) and the survivors walk to their places in the
next picture.  House identity is kept by a base-10 radical inverse, so the houses that
survive a step occupy the same Hilbert-order quantiles in both pictures and move locally.
House #0 is the anchor: the $31,500 house, ringed at every scale.
"""
import functools, math
import numpy as np
from PIL import Image, ImageDraw
import genome as G
from engrave import frame, gray, blur, to_img
from look_a import font, SERIF, SERIF_B, SERIF_I, MONO, plate_ink, _schematic

W, H = 960, 540
INK = np.array([0.09, 0.20, 0.14], np.float32)          # banknote green-black
PAPER = np.array([0.94, 0.91, 0.82], np.float32)
COVER = 0.16                                           # glyph area x N = COVER x field area
NMAX = 10 ** 6
TIMES = {'house': 6.3, 'barn_alt': 22.0, 'elevator': 2.5, 'city': 7.9, 'grain': 2.5,
         'railyard': 12.0, 'power': 1.8, 'factory': 3.1, 'silos': 16.0, 'street': 13.0}
LABEL = {'house': 'the little house', 'barn_alt': 'the barn', 'elevator': 'grain elevators',
         'city': 'city + factories', 'LEDGER': 'township ledger (schematic)', 'grain': 'accumulated grain',
         'railyard': 'the railroads', 'power': 'the utilities', 'factory': 'the factories',
         'silos': 'concentration (silos)', 'street': 'ten houses on a street'}


def radical_inverse10(n):
    i = np.arange(n, dtype=np.int64)
    q = np.zeros(n, np.float64)
    f = 0.1
    while i.any():
        q += f * (i % 10)
        i //= 10
        f *= 0.1
    return q


Q = radical_inverse10(NMAX)


def hilbert_d(x, y, order=10):
    n = 1 << order
    x = x.astype(np.int64).copy(); y = y.astype(np.int64).copy()
    d = np.zeros_like(x)
    s = n >> 1
    while s > 0:
        rx = ((x & s) > 0).astype(np.int64)
        ry = ((y & s) > 0).astype(np.int64)
        d += s * s * ((3 * rx) ^ ry)
        # rotate
        m = ry == 0
        flip = m & (rx == 1)
        x = np.where(flip, s - 1 - x, x); y = np.where(flip, s - 1 - y, y)
        x2 = np.where(m, y, x); y2 = np.where(m, x, y)
        x, y = x2, y2
        s >>= 1
    return d


@functools.lru_cache(maxsize=16)
def density(img):
    if img == 'LEDGER':
        ink = _schematic('C5')
        g = 1 - ink
    else:
        rgb, _ = frame(img, TIMES[img])
        g = gray(rgb)
    lo, hi = np.percentile(g, 2), np.percentile(g, 98)
    g = np.clip((g - lo) / max(1e-3, hi - lo), 0, 1)
    dens = (1 - blur(g, 1.0)) ** 1.6 + 0.004
    return dens / dens.sum()


@functools.lru_cache(maxsize=16)
def edge_density(img, coarse=False):
    """For small fields (<= 1000 houses) the houses trace the picture's contours; at <= 100
    only the big silhouette (blur 4 px, edge^3)."""
    if img == 'LEDGER':
        return density(img)
    rgb, _ = frame(img, TIMES[img])
    g = blur(gray(rgb), 4.0 if coarse else 2.0)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]; gy[1:-1, :] = g[2:, :] - g[:-2, :]
    e = np.sqrt(gx * gx + gy * gy)
    e = np.clip(e / np.percentile(e, 99.5), 0, 1) ** (3.0 if coarse else 1.5)
    d = e + (0.0 if coarse else 0.15 * density(img) * density(img).size * 0.02)
    return d / d.sum()


@functools.lru_cache(maxsize=24)
def positions(img, n):
    """n house positions for picture img, house i at the q_i quantile of Hilbert order."""
    p = (edge_density(img, n <= 100) if n <= 1000 else density(img)).ravel()
    rng = np.random.default_rng(sum(map(ord, img)) * 1000 + n)      # use a stable seed
    idx = rng.choice(p.size, size=n, p=p)
    y = idx // W + rng.random(n); x = idx % W + rng.random(n)
    key = hilbert_d(x * 1023 / W, y * 1023 / W)
    order = np.argsort(key, kind='stable')
    xs, ys = x[order], y[order]
    rank = np.minimum((Q[:n] * n).round().astype(int), n - 1)
    px, py = xs[rank], ys[rank]
    px[0], py[0] = W / 2, H / 2 + 20      # house #0 is the anchor
    if n == 10:                           # ten houses: a street of two rows; #0 in the middle
        gw = glyph_size(10) + 6
        slots = [(W / 2 + (c - 2) * gw, H / 2 + 20 + (r - 0.5) * 120) for r in range(2) for c in range(5)]
        slots.sort(key=lambda v: (abs(v[0] - W / 2) + abs(v[1] - H / 2 - 80)))
        for i, (sx, sy) in enumerate(slots):
            px[i], py[i] = sx, sy
    return px, py


def glyph_size(n):
    """Glyph WIDTH for a field of n houses; glyph AREA is exactly COVER*W*H/n (calibrated:
    a x10 step in dollars is a x10 change of each house's area)."""
    area = COVER * W * H / n
    aspect = 4.0 if n <= 10 else 1.25          # vignette 4:1, pictogram 5:4
    return math.sqrt(area * aspect)


@functools.lru_cache(maxsize=4)
def vignette_master():
    """The engraved house vignette (from PL. I, Boulder Dam 1931 frame), green intaglio."""
    ink = plate_ink('C1', G.CTX['C1']['at'])
    crop = ink[150:372, 0:880]
    h, w = crop.shape
    a = PAPER[None, None] * (1 - crop[..., None]) + INK[None, None] * crop[..., None]
    im = to_img(a)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], outline=tuple(int(v * 255) for v in INK), width=6)
    d.rectangle([12, 12, w - 13, h - 13], outline=tuple(int(v * 255) for v in INK), width=2)
    return im


@functools.lru_cache(maxsize=64)
def sprite(px):
    """Glyph of width px: vignette when large, gabled pictogram when small. Returns (alpha,rgb)."""
    px = max(2, int(round(px)))
    if px >= 100:
        v = vignette_master()
        h = max(2, int(px * v.height / v.width))
        im = v.resize((px, h), Image.LANCZOS)
        return None, im
    h = max(2, int(round(px * 0.8)))
    m = Image.new('L', (px * 4, h * 4), 0)
    d = ImageDraw.Draw(m)
    W4, H4 = px * 4, h * 4
    d.polygon([(0, H4 * 0.45), (W4 * 0.5, 0), (W4, H4 * 0.45), (W4 * 0.88, H4 * 0.45),
               (W4 * 0.88, H4), (W4 * 0.12, H4), (W4 * 0.12, H4 * 0.45)], fill=255)
    if px >= 8:
        d.rectangle([W4 * 0.42, H4 * 0.62, W4 * 0.58, H4], fill=90)
    m = m.resize((px, h), Image.LANCZOS)
    return np.asarray(m, np.float32) / 255, None


def render(t, return_count=False):
    prev, cur, u = G.dollar_state(t)
    n1, img1 = 10 ** cur[1], cur[2]
    e = G.smooth(u)
    ink = np.zeros((H, W), np.float32)
    big = []                    # (x, y, size) vignettes pasted afterwards
    drawn = 0
    if prev is None or u >= 1:
        sets = [(positions(img1, n1)[0], positions(img1, n1)[1], np.full(n1, glyph_size(n1)), np.ones(n1))]
    else:
        n0, img0 = 10 ** prev[1], prev[2]
        x0, y0 = positions(img0, n0)
        x1, y1 = positions(img1, n1)
        if n1 < n0:             # zoom IN in dollars: survivors are ids < n1
            ks = slice(0, n1)
            xs = x0[ks] * (1 - e) + x1 * e; ys = y0[ks] * (1 - e) + y1 * e
            ss = glyph_size(n0) * (1 - e) + glyph_size(n1) * e
            # the 90 % that leave: radial x sqrt(10) from the anchor, fading
            lx, ly = x0[n1:], y0[n1:]
            f = 1 + (math.sqrt(10) - 1) * e
            lx = W / 2 + (lx - W / 2) * f; ly = H / 2 + (ly - H / 2) * f
            ls = glyph_size(n0) * f
            sets = [(xs, ys, np.full(n1, ss), np.ones(n1)),
                    (lx, ly, np.full(n0 - n1, ls), np.full(n0 - n1, 1 - e))]
        else:                   # zoom OUT: newcomers arrive from outside the field
            xs = x0 * (1 - e) + x1[:n0] * e; ys = y0 * (1 - e) + y1[:n0] * e
            ss = glyph_size(n0) * (1 - e) + glyph_size(n1) * e
            f = math.sqrt(10) * (1 - e) + e
            nx = W / 2 + (x1[n0:] - W / 2) * f; ny = H / 2 + (y1[n0:] - H / 2) * f
            sets = [(xs, ys, np.full(n0, ss), np.ones(n0)),
                    (nx, ny, np.full(n1 - n0, glyph_size(n1) * f), np.full(n1 - n0, e))]
    for xs, ys, ss, al in sets:
        s = float(ss[0])
        vis = (xs > -s) & (xs < W + s) & (ys > -s) & (ys < H + s) & (al > 0.01)
        xs, ys, al = xs[vis], ys[vis], al[vis]
        drawn += int(vis.sum())
        if s >= 14:
            for x, y, a in zip(xs, ys, al):
                big.append((x, y, s, a))
        elif s >= 2.5:
            m, _ = sprite(s)
            hh, ww = m.shape
            ix = (xs - ww / 2).astype(int); iy = (ys - hh / 2).astype(int)
            for dy in range(hh):
                for dx in range(ww):
                    v = m[dy, dx]
                    if v <= 0.02:
                        continue
                    X, Y = ix + dx, iy + dy
                    ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
                    np.add.at(ink, (Y[ok], X[ok]), v * al[ok])
        else:
            area = s * s * 0.62 * al            # pictogram area fraction ~0.62
            X = np.floor(xs).astype(int); Y = np.floor(ys).astype(int)
            fx, fy = xs - X, ys - Y
            for ox, oy, wgt in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)),
                                (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
                XX, YY = X + ox, Y + oy
                ok = (XX >= 0) & (XX < W) & (YY >= 0) & (YY < H)
                np.add.at(ink, (YY[ok], XX[ok]), (area * wgt)[ok])
    ink = np.clip(ink, 0, 1)
    rng = np.random.default_rng(3)
    fib = blur(rng.random((H, W)).astype(np.float32), 1.0)
    pap = PAPER[None, None] * (0.97 + 0.03 * fib[..., None])
    arr = pap * (1 - ink[..., None]) + INK[None, None] * ink[..., None]
    img = to_img(arr)
    inkc = tuple(int(c * 255) for c in INK)
    for x, y, s, a in sorted(big, key=lambda b: b[2]):
        m, v = sprite(s)
        if v is None:
            mi = Image.fromarray((m * 255 * a).astype(np.uint8))
            img.paste(inkc, (int(x - mi.width / 2), int(y - mi.height / 2)), mi)
            continue
        if a < 0.99:
            v = Image.blend(Image.new('RGB', v.size, tuple(int(c * 255) for c in PAPER)), v, float(a))
        img.paste(v, (int(x - v.width / 2), int(y - v.height / 2)))
    d = ImageDraw.Draw(img)
    # anchor ring on house #0 (the $31,500 house) at every scale
    if prev is None or u >= 1:
        ax, ay = positions(img1, n1)[0][0], positions(img1, n1)[1][0]
        s = glyph_size(n1)
    else:
        ax = positions(prev[2], 10 ** prev[1])[0][0] * (1 - e) + positions(img1, n1)[0][0] * e
        ay = positions(prev[2], 10 ** prev[1])[1][0] * (1 - e) + positions(img1, n1)[1][0] * e
        s = glyph_size(10 ** prev[1]) * (1 - e) + glyph_size(n1) * e
    asp = 4.0 if s >= 100 else 1.25
    rx, ry = max(9, s / 2 + 10), max(8, s / asp / 2 + 10)
    d.ellipse([ax - rx, ay - ry, ax + rx, ay + ry], outline=(170, 30, 25), width=2)
    # engraved counter: the field is denominated in houses
    n_show = n1 if (prev is None or u >= 1) else None
    usd = HOUSE = G.HOUSE_USD
    nn = n1
    d.rectangle([12, H - 74, 560, H - 12], fill=(236, 230, 210), outline=tuple(int(c * 255) for c in INK), width=2)
    d.text((22, H - 70), f"FIELD = 10^{cur[1]} houses x $31,500 = ${nn * usd:,.0f}", font=font(SERIF_B, 16),
           fill=tuple(int(c * 255) for c in INK))
    d.text((22, H - 48), f"the houses form: {LABEL[img1]}" + (' (observed frame)' if img1 != 'LEDGER' else ''),
           font=font(SERIF_I, 13), fill=tuple(int(c * 255) for c in INK))
    lifted = (10 ** 6 - nn) if t >= G.W['not1'] else 0
    d.text((22, H - 30), f"glyphs stamped this frame: {drawn:,}   ring = house #0, the anchor" +
           (f"   lifted off: {lifted:,}" if lifted else ''),
           font=font(MONO, 10), fill=(120, 40, 30))
    if return_count:
        return img, drawn
    return img


def describe(t):
    prev, cur, u = G.dollar_state(t)
    if prev is not None and u < 1:
        return f"STEP 10^{prev[1]} -> 10^{cur[1]} houses: survivors walk, 90% leave x sqrt(10)"
    return f"REST: exactly 10^{cur[1]} house glyphs form '{LABEL[cur[2]]}'"
