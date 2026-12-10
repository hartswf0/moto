"""THE CUTTING. Glazier + lead draughtsman (MESA:M1).

The window is cut ONCE, here, deterministically (seed 4). Every look reads the
same label map; no renderer is allowed to change it. A piece is a connected
region of glass bounded by lead. Each piece carries:
  region   what it depicts (sky, barn, robe, moat ...)
  bits     replacement-profile membership (PAE:002 replacement profiles cut
           INTO the glass: a pose is shown by lighting its pieces, never by
           moving them)
  rgb      its glass colour (fixed forever)
  lancet   0 then (barn), 1 now (Berkshire / icon), 2 after (grave)

Output (typed): Window dataclass, coordinates in px of a 960x540 frame,
origin top-left, y down.
"""
from __future__ import annotations
import functools
from dataclasses import dataclass
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

W, H = 960, 540
SILL = 430          # contact plane: bottom of the lancets
SEED = 4

# lancet: (xc, half-width, apex y)
LANCETS = [(290, 75, 70), (480, 95, 30), (670, 75, 70)]

R = dict(stone=0,
         skyL=1, barn=2, roof=4, sheaf=5, groundL=6, sun=7, door=8,
         skyC=10, granary=11, halo=12, face=13, robe=14, tibeb=15, sleeve=16,
         jar=17, flame=18, moat=19, groundC=20, hand=21, eyew=22, iris=23,
         skyR=30, mound=31, stone_h=32, star=33, groundR=34, moon=35)

COL = {
    'skyL': (0.30, 0.50, 0.90), 'barn': (0.78, 0.18, 0.10), 'roof': (0.40, 0.10, 0.30),
    'sheaf': (0.98, 0.72, 0.14), 'groundL': (0.12, 0.52, 0.24), 'sun': (1.0, 0.86, 0.40),
    'door': (0.20, 0.06, 0.06),
    'skyC': (0.10, 0.20, 0.78), 'granary': (0.90, 0.56, 0.14), 'halo': (1.0, 0.82, 0.30),
    'face': (0.62, 0.38, 0.20), 'robe': (0.97, 0.96, 0.90), 'tibeb': (0.80, 0.10, 0.16),
    'sleeve': (0.95, 0.94, 0.88), 'jar': (0.72, 0.06, 0.14), 'flame': (1.0, 0.52, 0.08),
    'moat': (0.10, 0.62, 0.66), 'groundC': (0.18, 0.40, 0.20), 'hand': (0.66, 0.42, 0.24),
    'eyew': (0.98, 0.96, 0.92), 'iris': (0.16, 0.08, 0.05),
    'skyR': (0.36, 0.14, 0.58), 'mound': (0.26, 0.32, 0.12), 'stone_h': (0.74, 0.80, 0.92),
    'star': (1.0, 0.85, 0.40), 'groundR': (0.12, 0.26, 0.16), 'moon': (0.96, 0.96, 0.82),
}
# Voronoi spacing per region (px); None = one piece per connected shape
SPACING = {'skyL': 36, 'skyC': 34, 'skyR': 36, 'groundL': 32, 'groundC': 30, 'groundR': 32,
           'barn': 30, 'roof': 32, 'granary': 26, 'robe': 46, 'moat': 15, 'mound': 32,
           'halo': 30, 'tibeb': 14, 'sleeve': 40}

# replacement-profile bits
POSE_HOARD, POSE_TORCH, POSE_GIVE = 1, 2, 4      # centre icon arms
BARN_SMALL, BARN_BIG = 1, 2                      # left lancet barn


def lancet_mask(xc, w, apex):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = 1.5 * w
    h = np.sqrt(r * r - (r - w) ** 2)
    ys = apex + h
    body = (np.abs(xx - xc) <= w) & (yy >= ys) & (yy <= SILL)
    c1 = (xx - (xc - w + r)) ** 2 + (yy - ys) ** 2 <= r * r
    c2 = (xx - (xc + w - r)) ** 2 + (yy - ys) ** 2 <= r * r
    arch = c1 & c2 & (yy < ys)
    return body | arch


def _poly(draw, pts, v):
    draw.polygon([tuple(map(float, p)) for p in pts], fill=v)


def _thick(draw, pts, width, v):
    draw.line([tuple(map(float, p)) for p in pts], fill=v, width=int(width), joint='curve')
    for p in (pts[0], pts[-1]):
        r = width / 2
        draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=v)


def _hand(draw, c, ang, v, s=1.0):
    """A hand with a separate thumb (PAE:002 bar: thumbs distinguishable)."""
    x, y = c
    ca, sa = np.cos(ang), np.sin(ang)
    def T(px, py):
        return (x + s * (px * ca - py * sa), y + s * (px * sa + py * ca))
    palm = [T(-6, -5), T(6, -6), T(9, 0), T(6, 6), T(-6, 5)]
    _poly(draw, palm, v)
    _poly(draw, [T(-2, -5), T(2, -12), T(6, -11), T(3, -4)], v)   # thumb
    for k, dy in enumerate((-3, 0, 3)):
        _poly(draw, [T(8, dy - 1.4), T(15 - k, dy - 1.2), T(15 - k, dy + 1.2), T(8, dy + 1.4)], v)


def _bezier(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3) * p0 + 3 * ((1 - t) ** 2) * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3


@dataclass
class Window:
    label: np.ndarray        # (H,W) int32, 0 = lead/stone
    lead: np.ndarray         # (H,W) bool, lead cames + bars inside the window
    inside: np.ndarray       # (H,W) bool, window opening
    lancet_px: np.ndarray    # (H,W) int8, -1 stone, 0/1/2
    region: np.ndarray       # (N+1,) int, per piece
    bits: np.ndarray         # (N+1,) int
    rgb: np.ndarray          # (N+1,3) float glass colour
    lancet: np.ndarray       # (N+1,) int
    cx: np.ndarray
    cy: np.ndarray
    area: np.ndarray
    adj: list                # list of sets
    texture: np.ndarray      # (H,W) float, fixed seedy-glass transmission
    n: int


@functools.lru_cache(maxsize=1)
def cut() -> Window:
    rng = np.random.default_rng(SEED)
    inside = np.zeros((H, W), bool)
    lanpx = np.full((H, W), -1, np.int8)
    for k, (xc, w, ap) in enumerate(LANCETS):
        m = lancet_mask(xc, w, ap)
        inside |= m
        lanpx[m] = k

    reg = Image.new('L', (W, H), 0)
    bit = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(reg)
    db = ImageDraw.Draw(bit)
    # ---------- left lancet: THEN (barn) ----------
    xc = 290
    d.rectangle([0, 0, 380, SILL], fill=R['skyL'])
    d.ellipse([xc - 20, 100, xc + 20, 140], fill=R['sun'])
    # big barn (bit BIG) drawn first, then small barn over it adds bit SMALL
    big_body = [(222, 292), (358, 292), (358, 398), (222, 398)]
    big_roof = [(214, 296), (xc, 232), (366, 296)]
    sm_body = [(250, 336), (330, 336), (330, 398), (250, 398)]
    sm_roof = [(244, 340), (xc, 300), (336, 340)]
    _poly(d, big_body, R['barn']); _poly(d, big_roof, R['roof'])
    _poly(db, big_body, BARN_BIG); _poly(db, big_roof, BARN_BIG)
    _poly(d, sm_roof, R['roof']); _poly(d, sm_body, R['barn'])
    bsm = Image.new('L', (W, H), 0); dbs = ImageDraw.Draw(bsm)
    _poly(dbs, sm_body, BARN_SMALL); _poly(dbs, sm_roof, BARN_SMALL)
    d.rectangle([278, 362, 302, 398], fill=R['door'])
    d.rectangle([200, 398, 380, SILL], fill=R['groundL'])
    for sx in (238, 342):
        d.ellipse([sx - 10, 384, sx + 10, 418], fill=R['sheaf'])
    # ---------- right lancet: AFTER (grave) ----------
    xc = 670
    d.rectangle([590, 0, 760, SILL], fill=R['skyR'])
    d.ellipse([682, 98, 714, 130], fill=R['moon'])
    d.ellipse([674, 92, 704, 124], fill=R['skyR'])
    for (sx, sy) in [(626, 150), (640, 210), (708, 190), (660, 140), (720, 250), (612, 260)]:
        d.polygon([(sx, sy - 6), (sx + 4, sy), (sx, sy + 6), (sx - 4, sy)], fill=R['star'])
    d.ellipse([580, 360, 760, 520], fill=R['mound'])
    d.rounded_rectangle([648, 288, 692, 392], radius=20, fill=R['stone_h'])
    d.rectangle([590, 412, 760, SILL], fill=R['groundR'])
    # ---------- centre lancet: NOW (Berkshire, the icon) ----------
    xc = 480
    d.rectangle([380, 0, 580, SILL], fill=R['skyC'])
    for gx0, gx1 in ((392, 440), (520, 568)):
        for gy in range(180, 380, 34):        # stacked barns = the holding company
            d.rectangle([gx0, gy + 8, gx1, gy + 32], fill=R['granary'])
            d.polygon([(gx0 - 2, gy + 10), ((gx0 + gx1) / 2, gy - 2), (gx1 + 2, gy + 10)], fill=R['granary'])
    d.ellipse([xc - 42, 74, xc + 42, 158], fill=R['halo'])
    # robe (white shamma)
    robe = [(446, 150), (514, 150), (532, 250), (546, 372), (414, 372), (428, 250)]
    _poly(d, robe, R['robe'])
    # tibeb borders: hem band and a vertical band
    _poly(d, [(414, 356), (546, 356), (548, 372), (412, 372)], R['tibeb'])
    _poly(d, [(476, 156), (484, 156), (486, 356), (474, 356)], R['tibeb'])
    d.ellipse([xc - 29, 84, xc + 29, 152], fill=R['face'])
    # large icon eyes
    for ex in (467, 493):
        d.polygon([(ex - 13, 115), (ex - 6, 108), (ex + 4, 107), (ex + 13, 114), (ex + 5, 122), (ex - 6, 122)], fill=R['eyew'])
        d.ellipse([ex - 3.8, 110.5, ex + 3.8, 118.5], fill=R['iris'])
    d.rectangle([380, 372, 580, SILL], fill=R['groundC'])
    # replacement profiles of the arms (cut once, each its own bit)
    poses = {
        POSE_HOARD: dict(arms=[[(448, 160), (436, 214), (466, 240)], [(512, 160), (524, 214), (494, 240)]],
                         hands=[((468, 238), 0.2), ((492, 238), np.pi - 0.2)], jar=True),
        POSE_TORCH: dict(arms=[[(450, 160), (422, 150), (420, 116)], [(510, 160), (528, 230), (526, 290)]],
                         hands=[((420, 112), -np.pi / 2), ((526, 294), np.pi / 2)], torch=True),
        POSE_GIVE: dict(arms=[[(448, 160), (428, 220), (404, 272)], [(512, 160), (532, 220), (556, 272)]],
                        hands=[((400, 278), 2.1), ((560, 278), 1.04)]),
    }
    for b, p in poses.items():
        pm = Image.new('L', (W, H), 0); dp = ImageDraw.Draw(pm)
        for arm in p['arms']:
            _thick(d, arm, 17, R['sleeve']); _thick(dp, arm, 17, 1)
        for c, a in p['hands']:
            _hand(d, c, a, R['hand'], 1.25); _hand(dp, c, a, 1, 1.25)
        if p.get('jar'):
            d.ellipse([464, 226, 496, 270], fill=R['jar']); dp.ellipse([464, 226, 496, 270], fill=1)
        if p.get('torch'):
            d.rectangle([418, 70, 423, 112], fill=R['hand']); dp.rectangle([418, 70, 423, 112], fill=1)
            d.polygon([(420, 40), (432, 62), (420, 74), (408, 62)], fill=R['flame'])
            dp.polygon([(420, 40), (432, 62), (420, 74), (408, 62)], fill=1)
        pa = np.array(pm) > 0
        ba = np.array(bit)
        ba[pa] |= b
        bit = Image.fromarray(ba)
        db = ImageDraw.Draw(bit)

    region = np.array(reg).astype(np.int32)
    bits = np.array(bit).astype(np.int32)
    bits[lanpx == 0] = (np.array(bit)[lanpx == 0] & 0)  # left lancet: barn bits only
    bb = np.array(bsm) > 0
    big = np.zeros((H, W), bool)
    tmp = Image.new('L', (W, H), 0); dt = ImageDraw.Draw(tmp)
    _poly(dt, big_body, 1); _poly(dt, big_roof, 1)
    big = np.array(tmp) > 0
    left = lanpx == 0
    bits[left] = (bb[left] * BARN_SMALL) | (big[left] * BARN_BIG)

    # moat: a ring band inside the centre lancet edge
    cen = lanpx == 1
    dist = ndimage.distance_transform_edt(cen)
    moat = cen & (dist >= 5) & (dist <= 19)
    region[moat] = R['moat']; bits[moat] = 0
    region[~inside] = 0

    # Voronoi sub-cutting per region
    inv = {v: k for k, v in R.items()}
    vor = np.zeros((H, W), np.int32)
    nxt = 1
    for rv in np.unique(region):
        if rv == 0:
            continue
        name = inv[rv]
        sp = SPACING.get(name)
        m = region == rv
        if sp is None:
            continue
        ys, xs = np.nonzero(m)
        gx = np.arange(xs.min(), xs.max() + sp, sp)
        gy = np.arange(ys.min(), ys.max() + sp, sp)
        sx, sy = np.meshgrid(gx, gy)
        seeds = np.c_[sx.ravel(), sy.ravel()].astype(float)
        seeds += rng.uniform(-0.42 * sp, 0.42 * sp, seeds.shape)
        if name == 'moat':  # moat pieces: radial segments, like a ring of water stones
            seeds = None
        if seeds is not None:
            tree = cKDTree(seeds)
            _, idx = tree.query(np.c_[xs, ys])
            vor[ys, xs] = idx + nxt
            nxt += len(seeds)
        else:
            ang = np.arctan2(ys - 230.0, xs - 480.0)
            per = (np.cumsum(np.ones(1)))  # placeholder
            # arc-length segments along the ring: quantise angle into 44 stones
            k = np.floor((ang + np.pi) / (2 * np.pi) * 44).astype(int)
            vor[ys, xs] = k + nxt
            nxt += 44

    combo = (region.astype(np.int64) * 8 + bits) * 100000 + vor
    combo[~inside] = -1

    # lead = boundaries between different combo ids, plus calligraphic sweeps,
    # plus structural saddle bars, plus the window border
    lead = np.zeros((H, W), bool)
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a = combo
        b = np.roll(np.roll(combo, dy, 0), dx, 1)
        lead |= (a != b)
    lead = ndimage.binary_dilation(lead, iterations=1)
    # border lead thicker
    lead |= inside & ~ndimage.binary_erosion(inside, iterations=4)
    # calligraphic sweeps (robe folds, halo rays, barn planks): variable-width lead
    sw = Image.new('L', (W, H), 0); ds = ImageDraw.Draw(sw)
    folds = [((452, 170), (440, 240), (430, 300), (426, 352)),
             ((462, 196), (458, 260), (452, 310), (450, 354)),
             ((508, 170), (520, 240), (530, 300), (534, 352)),
             ((498, 196), (502, 260), (508, 310), (510, 354))]
    for f in folds:
        pts = _bezier(*[np.array(p, float) for p in f], n=60)
        for i, (px, py) in enumerate(pts):
            r = 1.0 + 1.8 * np.sin(np.pi * i / (len(pts) - 1))
            ds.ellipse([px - r, py - r, px + r, py + r], fill=1)
    # icon face: brows, nose, mouth as lead (the face is drawn by lead, not paint)
    for ex in (467, 493):
        pts = _bezier(np.array([ex - 13, 102.]), np.array([ex - 5, 96.]), np.array([ex + 5, 96.]), np.array([ex + 13, 101.]), 20)
        for i, (px, py) in enumerate(pts):
            r = 0.6 + 1.0 * np.sin(np.pi * i / 19)
            ds.ellipse([px - r, py - r, px + r, py + r], fill=1)
    ds.line([(480, 104), (477, 130), (483, 132)], fill=1, width=2)
    ds.line([(472, 141), (480, 143), (488, 141)], fill=1, width=2)
    # barn planks
    for x in range(232, 352, 12):
        ds.line([(x, 300), (x, 396)], fill=1, width=1)
    # cross on the headstone (Ethiopian processional cross as lead)
    ds.line([(670, 300), (670, 370)], fill=1, width=3)
    ds.line([(656, 322), (684, 322)], fill=1, width=3)
    for (cx_, cy_) in ((670, 300), (656, 322), (684, 322), (670, 370)):
        ds.ellipse([cx_ - 4, cy_ - 4, cx_ + 4, cy_ + 4], outline=1, width=2)
    sweeps = (np.array(sw) > 0) & inside
    # saddle bars (straight structural iron), avoiding the face rows
    bars = np.zeros((H, W), bool)
    for yb in (176, 262, 340):
        bars[yb:yb + 3, :] = True
    bars &= inside
    lead |= sweeps | bars
    lead &= inside

    lab, n = ndimage.label(inside & ~lead)
    # absorb specks into lead
    area = np.bincount(lab.ravel(), minlength=n + 1)
    small = area < 14
    small[0] = False
    if small.any():
        lead |= small[lab]
        lab[small[lab]] = 0
        lab, n = ndimage.label(inside & ~lead)
        area = np.bincount(lab.ravel(), minlength=n + 1)

    idx = np.arange(n + 1)
    ys, xs = np.mgrid[0:H, 0:W]
    cnt = np.maximum(area, 1)
    cx = np.bincount(lab.ravel(), xs.ravel(), n + 1) / cnt
    cy = np.bincount(lab.ravel(), ys.ravel(), n + 1) / cnt
    # per-piece region / bits / lancet: majority (take value at any member pixel)
    flat = lab.ravel()
    first = np.full(n + 1, -1)
    order = np.argsort(flat, kind='stable')
    fs = flat[order]
    starts = np.searchsorted(fs, idx)
    first = order[np.minimum(starts, len(order) - 1)]
    p_region = region.ravel()[first]; p_region[0] = 0
    p_bits = bits.ravel()[first]; p_bits[0] = 0
    p_lan = lanpx.ravel()[first].astype(int); p_lan[0] = -1

    rgb = np.zeros((n + 1, 3))
    for i in range(1, n + 1):
        name = inv[int(p_region[i])]
        base = np.array(COL[name])
        if name == 'tibeb':   # tibeb: woven bands alternate red / green / gold
            base = np.array([(0.80, 0.10, 0.16), (0.10, 0.55, 0.25), (0.98, 0.75, 0.15)][i % 3])
        if name == 'moat':
            base = base * rng.uniform(0.8, 1.15)
        j = rng.uniform(-0.07, 0.07, 3) + rng.uniform(-0.06, 0.06)
        rgb[i] = np.clip(base * (1 + j), 0, 1)

    # adjacency across the lead
    adj = [set() for _ in range(n + 1)]
    for dy, dx in ((0, 4), (4, 0), (3, 3), (3, -3)):
        a = lab
        b = np.roll(np.roll(lab, dy, 0), dx, 1)
        m = (a > 0) & (b > 0) & (a != b)
        pairs = np.unique(np.c_[a[m], b[m]], axis=0)
        for u, v in pairs:
            adj[u].add(int(v)); adj[v].add(int(u))

    # fixed seedy-glass texture: streaks + bubbles, never moves
    t = rng.normal(0, 1, (H // 4, W // 2)).astype(np.float32)
    t = np.array(Image.fromarray(t).resize((W, H), Image.BICUBIC))
    t = ndimage.gaussian_filter1d(t, 3, axis=0)
    tex = 1.0 + 0.10 * t / (t.std() + 1e-6)
    tex = np.clip(tex, 0.75, 1.25).astype(np.float32)

    return Window(label=lab.astype(np.int32), lead=lead, inside=inside, lancet_px=lanpx,
                  region=p_region, bits=p_bits, rgb=rgb, lancet=p_lan, cx=cx, cy=cy,
                  area=area, adj=adj, texture=tex, n=n)


def cutting_map_png(path):
    w = cut()
    img = w.rgb[w.label]
    img[w.lead] = 0.05
    img[~w.inside] = 0.12
    Image.fromarray((img * 255).astype(np.uint8)).save(path)


if __name__ == '__main__':
    import sys
    w = cut()
    print('pieces', w.n)
    cutting_map_png(sys.argv[1] if len(sys.argv) > 1 else 'cutting.png')
