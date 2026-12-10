"""Shared geometry for the 09 mutation looks: a calf emblem (drawn in code, an object not a likeness)
cut into slightly convex glass shards (MESA:M2 primitive: each shard has its own normal field).

Everything is deterministic (SEED). Coordinates: pixels of a 960x540 frame, y down. Time base: seconds of the master."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from scipy.ndimage import binary_erosion

W, H = 960, 540
SEED = 9
GROUND = 432

# Parts of the emblem. Each is a polygon plus a pivot (for the keyed skeleton in look B).
PARTS = {
    'body': ([(300, 236), (330, 218), (400, 210), (470, 214), (540, 210), (592, 198), (622, 182), (646, 160), (662, 176),
              (650, 214), (640, 262), (626, 300), (616, 336), (560, 344), (470, 342), (400, 338), (340, 340), (312, 322),
              (300, 290)], (460, 280)),
    'head': ([(638, 168), (652, 150), (640, 126), (660, 134), (670, 148), (688, 148), (716, 136), (706, 160), (722, 178),
              (750, 222), (748, 242), (728, 250), (700, 242), (670, 254), (646, 248), (634, 214)], (650, 200)),
    'fore_far': ([(560, 318), (590, 318), (586, 390), (580, 432), (558, 432), (562, 390)], (575, 322)),
    'fore_near': ([(590, 312), (624, 306), (620, 380), (616, 432), (592, 432), (594, 380)], (606, 314)),
    'hind_far': ([(318, 300), (356, 304), (354, 372), (350, 432), (330, 432), (334, 372), (318, 340)], (338, 306)),
    'hind_near': ([(352, 304), (396, 310), (390, 372), (388, 432), (366, 432), (370, 372), (356, 340)], (374, 308)),
    'tail': ([(302, 238), (290, 262), (282, 312), (276, 352), (288, 356), (294, 314), (302, 272), (310, 246)], (304, 240)),
}
ORDER = ['hind_far', 'fore_far', 'tail', 'body', 'head', 'hind_near', 'fore_near']  # painter's order
N_SEEDS = {'body': 42, 'head': 12, 'fore_far': 7, 'fore_near': 7, 'hind_far': 7, 'hind_near': 7, 'tail': 5}


def part_mask(poly):
    im = Image.new('L', (W, H), 0); ImageDraw.Draw(im).polygon(poly, fill=255)
    return np.array(im) > 127


def silhouette():
    m = np.zeros((H, W), bool)
    for k in PARTS: m |= part_mask(PARTS[k][0])
    return m


class Shard:
    pass


def build_shards():
    """Voronoi-cut each part (3 Lloyd steps), then per shard: sprite mask, edge, convex normal field, area."""
    rng = np.random.default_rng(SEED)
    yy, xx = np.mgrid[0:H, 0:W]
    shards = []
    for part in ORDER:
        poly, pivot = PARTS[part]
        m = part_mask(poly)
        pts = np.stack([xx[m], yy[m]], 1).astype(float)
        seeds = pts[rng.choice(len(pts), N_SEEDS[part], replace=False)]
        for _ in range(3):  # Lloyd relaxation: shards of comparable size, still irregular
            lab = cKDTree(seeds).query(pts)[1]
            seeds = np.stack([pts[lab == i].mean(0) if (lab == i).any() else seeds[i] for i in range(len(seeds))])
        lab = cKDTree(seeds).query(pts)[1]
        for i in range(len(seeds)):
            p = pts[lab == i]
            if len(p) < 30: continue
            x0, y0 = p.min(0).astype(int); x1, y1 = p.max(0).astype(int) + 1
            sm = np.zeros((y1 - y0, x1 - x0), bool); sm[p[:, 1].astype(int) - y0, p[:, 0].astype(int) - x0] = True
            s = Shard(); s.part = part; s.pivot = np.array(pivot, float)
            s.x0, s.y0, s.mask = x0, y0, sm
            s.c = p.mean(0); s.area = len(p)
            s.edge = sm & ~binary_erosion(sm, iterations=1)
            s.edge2 = sm & ~binary_erosion(sm, iterations=2)
            gy, gx = np.mgrid[y0:y1, x0:x1].astype(float)
            r = np.sqrt(s.area / np.pi)
            # slightly convex: base tilt + curvature term (normal bends outward from the centroid)
            tilt = rng.normal(0, 0.28, 2)
            k = rng.uniform(0.25, 0.45)
            nx = tilt[0] + k * (gx - s.c[0]) / r; ny = tilt[1] + k * (gy - s.c[1]) / r
            nz = np.ones_like(nx)
            nn = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
            s.n = np.stack([nx / nn, ny / nn, nz / nn], -1)
            s.lx, s.ly = gx - s.c[0], gy - s.c[1]   # local coords about centroid
            s.tint = np.array([1.0, 0.74, 0.30]) * rng.uniform(0.75, 1.05) + rng.normal(0, 0.03, 3)
            s.rnd = rng.uniform(0, 1, 4)
            shards.append(s)
    for j, s in enumerate(shards): s.id = j
    return shards


def paste(canvas, s, cx, cy, rgb, alpha=None):
    """Paste per-pixel rgb (h,w,3) of shard s with its centroid at (cx,cy). Clipped to the frame."""
    ox = int(round(cx - s.c[0])); oy = int(round(cy - s.c[1]))
    X0, Y0 = s.x0 + ox, s.y0 + oy
    h, w = s.mask.shape
    a0, b0 = max(0, -Y0), max(0, -X0); a1, b1 = min(h, H - Y0), min(w, W - X0)
    if a1 <= a0 or b1 <= b0: return
    m = s.mask[a0:a1, b0:b1]
    reg = canvas[Y0 + a0:Y0 + a1, X0 + b0:X0 + b1]
    src = rgb[a0:a1, b0:b1]
    if alpha is None: reg[m] = src[m]
    else:
        al = alpha[a0:a1, b0:b1][m][:, None]; reg[m] = reg[m] * (1 - al) + src[m] * al


def rot_normals(n, ang):
    c, s_ = np.cos(ang), np.sin(ang)
    out = n.copy(); out[..., 0] = c * n[..., 0] - s_ * n[..., 1]; out[..., 1] = s_ * n[..., 0] + c * n[..., 1]
    return out


def specular(n, L, p=60.0):
    L = np.asarray(L, float); L = L / np.linalg.norm(L)
    Hh = L + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
    d = np.clip(n @ Hh, 0, 1)
    return d ** p, np.clip(n @ L, 0, 1)
