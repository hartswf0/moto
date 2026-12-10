"""09 FINAL - the golden calf as a real 3-D object: a faceted glass-shard sculpture with mass.

A low-poly bovine mesh (ellipsoids + tapered tubes), cut into ~300 glass shards (k-means of the rest-pose
triangle centroids per body part).  Each shard is a slightly convex lens: its per-pixel normal bends outward
from the shard's screen centroid, so every shard holds a small inverted image of the archive frame it reflects
(the MESA:M2 convex-shard idea, now in 3-D: it turns, walks, charges, rears, shatters).

Software renderer: painter's sort of triangles -> shard-id buffer (cv2.fillConvexPoly), then per-pixel shading in
numpy (key underlight + rim + Blinn glint + environment/lens image + blackbody heat + onset flashes), shard seams
from the id buffer, an anti-aliased coverage mask rendered at 2x, and a floor reflection pass.
Drawn in code: an object, not a likeness of anyone.
"""
import math
import numpy as np
import cv2

TAU = 2 * math.pi
RNG = np.random.default_rng(909)


# ---------------------------------------------------------------------------------------------- primitives
def _ellipsoid(c, r, nu=9, nv=14, rot=None):
    """lat-long ellipsoid; returns (verts, tris) with poles."""
    vs = [(0, 1, 0)]
    for i in range(1, nu):
        th = math.pi * i / nu
        for j in range(nv):
            ph = TAU * j / nv
            vs.append((math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)))
    vs.append((0, -1, 0))
    v = np.array(vs, float) * np.array(r, float)
    if rot is not None: v = v @ rot.T
    v = v + np.array(c, float)
    tris = []
    for j in range(nv):
        tris.append((0, 1 + (j + 1) % nv, 1 + j))
    for i in range(nu - 2):
        a0, b0 = 1 + i * nv, 1 + (i + 1) * nv
        for j in range(nv):
            j1 = (j + 1) % nv
            tris.append((a0 + j, a0 + j1, b0 + j)); tris.append((a0 + j1, b0 + j1, b0 + j))
    last = len(vs) - 1; base = 1 + (nu - 2) * nv
    for j in range(nv):
        tris.append((base + j, base + (j + 1) % nv, last))
    return v, np.array(tris, int)


def _tube_topo(npts, k):
    tris = []
    for i in range(npts - 1):
        for j in range(k):
            j1 = (j + 1) % k
            a, b, c, d = i * k + j, i * k + j1, (i + 1) * k + j, (i + 1) * k + j1
            tris.append((a, c, b)); tris.append((b, c, d))
    cap0 = npts * k; cap1 = npts * k + 1
    for j in range(k):
        tris.append((cap0, j, (j + 1) % k))
        tris.append((cap1, (npts - 1) * k + (j + 1) % k, (npts - 1) * k + j))
    return np.array(tris, int)


def _tube(pts, radii, k=7, flat=1.0):
    """tapered tube along polyline pts (n,3) with radii (n,), k sides; caps at both ends."""
    pts = np.asarray(pts, float); n = len(pts)
    out = np.zeros((n * k + 2, 3))
    up = np.array([0.0, 0.0, 1.0])
    for i in range(n):
        d = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        d /= (np.linalg.norm(d) + 1e-9)
        a = np.cross(d, up)
        if np.linalg.norm(a) < 1e-4: a = np.cross(d, np.array([1.0, 0, 0]))
        a /= np.linalg.norm(a); b = np.cross(d, a)
        for j in range(k):
            ph = TAU * j / k
            out[i * k + j] = pts[i] + radii[i] * (math.cos(ph) * a * flat + math.sin(ph) * b)
    out[n * k] = pts[0]; out[n * k + 1] = pts[-1]
    return out


def _rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def _roty(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def _rotx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


# ---------------------------------------------------------------------------------------------- the calf
LEGS = {  # joint (x, z), front?
    'fl': (0.58, 0.19, True), 'fr': (0.58, -0.19, True), 'hl': (-0.62, 0.19, False), 'hr': (-0.62, -0.19, False)}
TUBE_K = 7


def pose_parts(walk=0.0, gait=1.0, head_dip=0.0, rear=0.0, breathe=0.0, tail=0.0):
    """Return list of (part_name, verts) for the posed calf.  walk = gait phase (cycles); gait = amplitude
    (0 standing .. 1 walk .. 1.6 charge); head_dip lowers the head (charge); rear lifts the forequarters."""
    parts = []
    bob = 0.03 * gait * math.sin(TAU * walk * 2)
    pitch = -0.35 * rear
    R = _rotz(pitch)
    piv = np.array([-0.6, 1.0, 0.0])

    def body(v):  # whole-body pitch (rear) about the hind hip, plus bob
        return (v - piv) @ R.T + piv + np.array([0, bob + 0.75 * rear * 0.4, 0])

    br = 1.0 + 0.015 * breathe
    v, _ = _ellipsoid((0.0, 1.17, 0), (0.92, 0.40 * br, 0.34 * br), 8, 14); parts.append(('torso', body(v)))
    v, _ = _ellipsoid((0.52, 1.22, 0), (0.44, 0.47 * br, 0.37 * br), 8, 12); parts.append(('chest', body(v)))
    v, _ = _ellipsoid((-0.58, 1.22, 0), (0.42, 0.43, 0.36), 8, 12); parts.append(('haunch', body(v)))
    # dewlap / brisket
    v, _ = _ellipsoid((0.86, 1.0, 0), (0.2, 0.26, 0.17), 6, 9); parts.append(('dewlap', body(v)))
    # neck + head (head_dip rotates the neck down about the withers)
    hp = np.array([0.78, 1.42, 0.0])
    Rh = _rotz(-0.55 * head_dip + 0.08 * gait * math.sin(TAU * walk * 2 + 0.6))

    def head(v):
        return body((v - hp) @ Rh.T + hp)

    v = _tube([(0.70, 1.38, 0), (0.98, 1.55, 0), (1.16, 1.64, 0)], [0.27, 0.23, 0.2], 9); parts.append(('neck', head(v)))
    v, _ = _ellipsoid((1.30, 1.64, 0), (0.27, 0.2, 0.18), 7, 11, rot=_rotz(-0.35)); parts.append(('head', head(v)))
    v, _ = _ellipsoid((1.5, 1.5, 0), (0.15, 0.13, 0.14), 6, 9); parts.append(('muzzle', head(v)))
    for s, nm in ((1, 'hornl'), (-1, 'hornr')):
        hpts = [(1.22, 1.76, 0.1 * s), (1.2, 1.86, 0.25 * s), (1.27, 1.98, 0.34 * s), (1.38, 2.06, 0.3 * s),
                (1.46, 2.08, 0.21 * s)]
        v = _tube(hpts, [0.07, 0.06, 0.046, 0.03, 0.012], 6); parts.append((nm, head(v)))
        v, _ = _ellipsoid((1.15, 1.7, 0.24 * s), (0.11, 0.05, 0.13), 5, 7, rot=_rotx(0.5 * s)); parts.append(('ear' + nm[-1], head(v)))
    # legs: two segments with a knee; swing from the gait
    for nm, (x, z, front) in LEGS.items():
        ph = walk + (0.0 if nm in ('fl', 'hr') else 0.5)
        sw = math.sin(TAU * ph)
        lift = max(0.0, math.cos(TAU * ph))  # swing phase lifts the hoof
        a = 0.38 * gait * sw
        if front and rear > 0: a = a * (1 - rear) - 0.9 * rear
        knee_b = (0.55 if front else -0.5) * (0.25 + gait * lift) if gait > 0.01 else (0.08 if front else -0.08)
        if front and rear > 0: knee_b = knee_b * (1 - rear) + 1.4 * rear
        j = np.array([x, 1.0, z])
        L1, L2 = 0.46, 0.5
        d1 = np.array([math.sin(a), -math.cos(a), 0.0])
        k = j + L1 * d1
        a2 = a + knee_b
        d2 = np.array([math.sin(a2), -math.cos(a2), 0.0])
        f = k + L2 * d2
        top = j + np.array([0, 0.18, 0])
        v = _tube([top, j, k, f, f + np.array([0.02, -0.06, 0])],
                  [0.17 if not front else 0.15, 0.13, 0.085, 0.07, 0.08], TUBE_K)
        vv = body(v) if front or rear == 0 else v
        if not front: vv = body(v)
        parts.append(('leg' + nm, vv))
    tp = [(-0.93, 1.36, 0), (-1.0, 1.15, 0.02 * math.sin(tail)), (-1.04, 0.92, 0.05 * math.sin(tail + 1)),
          (-1.05, 0.72, 0.09 * math.sin(tail + 2))]
    v = _tube(tp, [0.05, 0.035, 0.03, 0.03], 5); parts.append(('tail', body(v)))
    v, _ = _ellipsoid(tp[-1] + np.array([0, -0.07, 0]), (0.06, 0.1, 0.06), 5, 7); parts.append(('tuft', body(v)))
    return parts


def _topology():
    """triangles per part (constant across poses)."""
    tops = {}
    for nm, v in pose_parts():
        if nm in ('torso',): tops[nm] = _ellipsoid((0, 0, 0), (1, 1, 1), 8, 14)[1]
        elif nm in ('chest', 'haunch'): tops[nm] = _ellipsoid((0, 0, 0), (1, 1, 1), 8, 12)[1]
        elif nm == 'dewlap': tops[nm] = _ellipsoid((0, 0, 0), (1, 1, 1), 6, 9)[1]
        elif nm == 'neck': tops[nm] = _tube_topo(3, 9)
        elif nm == 'head': tops[nm] = _ellipsoid((0, 0, 0), (1, 1, 1), 7, 11)[1]
        elif nm == 'muzzle': tops[nm] = _ellipsoid((0, 0, 0), (1, 1, 1), 6, 9)[1]
        elif nm.startswith('horn'): tops[nm] = _tube_topo(5, 6)
        elif nm.startswith('ear'): tops[nm] = _ellipsoid((0, 0, 0), (1, 1, 1), 5, 7)[1]
        elif nm.startswith('leg'): tops[nm] = _tube_topo(5, TUBE_K)
        elif nm == 'tail': tops[nm] = _tube_topo(4, 5)
        elif nm == 'tuft': tops[nm] = _ellipsoid((0, 0, 0), (1, 1, 1), 5, 7)[1]
    return tops


SHARDS_PER = {'torso': 46, 'chest': 30, 'haunch': 26, 'dewlap': 8, 'neck': 16, 'head': 18, 'muzzle': 8,
              'hornl': 5, 'hornr': 5, 'earl': 2, 'earr': 2, 'legfl': 9, 'legfr': 9, 'leghl': 9, 'leghr': 9,
              'tail': 3, 'tuft': 2}


class Model:
    def __init__(self):
        rest = pose_parts()
        tops = _topology()
        self.names = [n for n, _ in rest]
        self.vofs, self.tris, self.tshard = {}, [], []
        off = 0; sid = 0
        self.shard_part = []
        jit = []
        for nm, v in rest:
            t = tops[nm]
            self.vofs[nm] = (off, off + len(v))
            cen = v[t].mean(1)
            k = SHARDS_PER[nm]
            k = min(k, len(t))
            lab = _kmeans(cen, k, RNG)
            uniq = {l: i for i, l in enumerate(sorted(set(lab)))}
            self.tris.append(t + off)
            self.tshard.append(np.array([sid + uniq[l] for l in lab]))
            self.shard_part += [nm] * len(uniq)
            sid += len(uniq); off += len(v)
            jit.append(RNG.normal(0, 1, (len(v), 3)))
        self.tris = np.concatenate(self.tris); self.tshard = np.concatenate(self.tshard)
        self.NS = sid; self.NV = off
        self.jit = np.concatenate(jit) * 0.012       # crystalline irregularity (fixed per vertex)
        r = np.random.default_rng(91)
        self.tilt = r.normal(0, 0.22, (self.NS, 3))  # each shard's own tilt -> faceted glass
        self.kconv = r.uniform(0.35, 0.7, self.NS)   # convexity (lens strength)
        self.tint = np.clip(np.array([1.0, 0.72, 0.28]) * r.uniform(0.72, 1.08, (self.NS, 1)) + r.normal(0, 0.035, (self.NS, 3)), 0, 1.2)
        self.rnd = r.uniform(0, 1, (self.NS, 4))
        self.dirs = r.normal(0, 1, (self.NS, 3)); self.dirs /= np.linalg.norm(self.dirs, axis=1, keepdims=True)
        self.spin = r.normal(0, 1, (self.NS, 3))
        v = self.verts()
        self.rest_cen = np.array([v[self.tris[self.tshard == s]].reshape(-1, 3).mean(0) for s in range(self.NS)])
        # neighbour graph (for flash ripples)
        d = np.linalg.norm(self.rest_cen[:, None] - self.rest_cen[None], axis=2)
        self.dist = d

    def verts(self, **pose):
        return np.concatenate([v for _, v in pose_parts(**pose)]) + self.jit


def _kmeans(x, k, rng, it=8):
    c = x[rng.choice(len(x), k, replace=False)]
    for _ in range(it):
        lab = np.argmin(((x[:, None] - c[None]) ** 2).sum(2), 1)
        for i in range(k):
            m = lab == i
            if m.any(): c[i] = x[m].mean(0)
    return np.argmin(((x[:, None] - c[None]) ** 2).sum(2), 1)


# ---------------------------------------------------------------------------------------------- little houses (scale)
def house_mesh(x, z, s=0.35, rot=0.0):
    """a tiny gabled house (box + prism roof) as glass: verts, tris."""
    w, d, h, rh = 1.0, 0.8, 0.7, 0.45
    b = [(-w / 2, 0, -d / 2), (w / 2, 0, -d / 2), (w / 2, 0, d / 2), (-w / 2, 0, d / 2),
         (-w / 2, h, -d / 2), (w / 2, h, -d / 2), (w / 2, h, d / 2), (-w / 2, h, d / 2),
         (-w / 2, h + rh, 0), (w / 2, h + rh, 0)]
    v = np.array(b) * s
    v = v @ _roty(rot).T + np.array([x, 0, z])
    t = [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7),
         (4, 5, 9), (4, 9, 8), (6, 7, 8), (6, 8, 9), (5, 6, 9), (7, 4, 8)]
    return v, np.array(t)


# ---------------------------------------------------------------------------------------------- camera
def look_at(eye, target):
    f = np.asarray(target, float) - np.asarray(eye, float); f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1.0, 0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return np.stack([r, u, f]), np.asarray(eye, float)


def orbit(yaw, pitch, dist, target=(0.2, 1.1, 0.0)):
    t = np.array(target, float)
    eye = t + dist * np.array([math.cos(pitch) * math.sin(yaw), math.sin(pitch), math.cos(pitch) * math.cos(yaw)])
    return look_at(eye, t)


# ---------------------------------------------------------------------------------------------- shading helpers
def blackbody(h):
    h = np.clip(h, 0, 1.3)[..., None]
    r = np.clip(h * 2.2, 0, 1); g = np.clip(h * 2.2 - 0.75, 0, 1) ** 1.3; b = np.clip(h * 2.2 - 1.6, 0, 1)
    return np.concatenate([r, g * 0.8, b * 0.6], -1) * np.clip(h, 0, 1) ** 0.8 * 1.5


class Instance:
    """one calf (or house) placed in the world, with its shard state."""

    def __init__(self, pos=(0, 0, 0), yaw=0.0, scale=1.0, pose=None, explode=0.0, explode_dir=None,
                 present=None, heat=None, flash=None, sink=0.0, offset=None, spin=None, hide=None):
        self.pos = np.array(pos, float); self.yaw = yaw; self.scale = scale
        self.pose = pose or {}; self.explode = explode
        self.present = present      # per-shard 0..1 (assembly: 0 = still flying, 1 = home)
        self.heat = heat            # per-shard heat 0..1.3 or scalar
        self.flash = flash          # per-shard flash or None
        self.explode_dir = explode_dir
        self.offset = offset        # per-shard (NS,3) local translation (scripted trajectories)
        self.spin = spin            # per-shard spin angle (NS,)
        self.hide = hide            # per-shard bool: shard gone (fell down the drain)


def render(M, insts, cam, W, H, env=None, light=None, f=1.35, bgcol=None, spec_gain=1.0, env_gain=1.0,
           base_gain=1.0, houses=(), reflect=True, floor_y=0.0, ss_mask=2, lens=1.0, seam=1.0, fog=0.0):
    """render instances; returns (rgb float HxWx3, alpha HxW)."""
    Rm, eye = cam
    fpx = f * H
    cx0, cy0 = W / 2, H / 2
    L = np.array(light if light is not None else (0.35, -0.75, -0.55), float)  # light dir (towards light), world
    L /= np.linalg.norm(L)
    polys_w, sids, tri_items = [], [], []
    # collect all triangles of all instances in world space
    allv, alltri, allsid, sh_n, sh_attr = [], [], [], [], []
    shard_base = 0
    sh_info = []   # (instance, local shard ids)
    for ii, I in enumerate(insts):
        v = M.verts(**I.pose)
        tri = M.tris; ts = M.tshard
        V = v[tri]                                                  # (T,3,3)
        exp_ = np.broadcast_to(np.asarray(I.explode, float), (M.NS,))
        if exp_.max() > 0 or I.present is not None or I.offset is not None:
            off = np.zeros((M.NS, 3)); rot = np.zeros(M.NS)
            if I.offset is not None:
                off += I.offset
                if I.spin is not None: rot += I.spin
            if exp_.max() > 0:
                e = exp_[:, None]
                ed = M.dirs if I.explode_dir is None else I.explode_dir
                off += ed * e * (1.2 + 1.5 * M.rnd[:, :1]) + np.array([0, -1.0, 0]) * (e ** 2) * 1.4 * (M.rnd[:, 1:2])
                rot += e[:, 0] * 4.0 * M.spin[:, 0]
            if I.present is not None:
                p = np.clip(I.present, 0, 1)[:, None]
                start = M.rest_cen + M.dirs * 3.5 + np.array([0, 2.5, 0]) * M.rnd[:, 2:3]
                off += (1 - p) ** 2 * (start - M.rest_cen)
                rot += (1 - I.present) * 6.0 * M.spin[:, 1]
            # per-shard rigid motion: rotate about its centroid around a random axis (approx: z-rot), translate
            c = M.rest_cen[ts]
            ang = rot[ts]
            ca, sa = np.cos(ang)[:, None], np.sin(ang)[:, None]
            loc = V - c[:, None]
            ax = M.spin[ts] / (np.linalg.norm(M.spin[ts], axis=1, keepdims=True) + 1e-9)
            # Rodrigues rotation
            dot = (loc * ax[:, None]).sum(2, keepdims=True)
            cr = np.cross(ax[:, None].repeat(3, 1), loc)
            loc = loc * ca[:, None] + cr * sa[:, None] + ax[:, None] * dot * (1 - ca[:, None])
            V = c[:, None] + loc + off[ts][:, None]
        Ry = _roty(I.yaw)
        V = (V * I.scale) @ Ry.T + I.pos
        if I.hide is not None and np.any(I.hide):
            kt = ~np.asarray(I.hide)[ts]
            V = V[kt]; ts = ts[kt]
        allv.append(V); allsid.append(ts + shard_base)
        sh_info.append((I, shard_base))
        shard_base += M.NS
    for (hx, hz, hs, hr) in houses:
        v, t = house_mesh(hx, hz, hs, hr)
        V = v[t]
        allv.append(V); allsid.append(np.arange(len(t)) // 2 + shard_base)
        shard_base += (len(t) + 1) // 2
    NS = shard_base
    V = np.concatenate(allv); S = np.concatenate(allsid)
    # face normals (world)
    nrm = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])
    nrm /= (np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12)
    # to camera space
    Vc = (V - eye) @ Rm.T                                         # x right, y up, z forward
    z = Vc[..., 2]
    vis = (z > 0.05).all(1)
    # back-face cull: normal facing away from eye
    cen = V.mean(1)
    facing = ((eye - cen) * nrm).sum(1) > 0
    keep = vis & facing
    px = cx0 + fpx * Vc[..., 0] / np.maximum(z, 1e-3)
    py = cy0 - fpx * Vc[..., 1] / np.maximum(z, 1e-3)
    P = np.stack([px, py], -1)
    order = np.argsort(-z.mean(1))
    order = order[keep[order]]
    # shard normals (world): area-weighted mean of its faces + its own tilt (faceted glass)
    area = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1)
    sn = np.zeros((NS, 3)); np.add.at(sn, S, nrm * area[:, None])
    tilt = np.zeros((NS, 3))
    for I, b in sh_info: tilt[b:b + M.NS] = M.tilt
    sn = sn / (np.linalg.norm(sn, axis=1, keepdims=True) + 1e-9) + tilt
    sn /= (np.linalg.norm(sn, axis=1, keepdims=True) + 1e-9)
    # shard screen centroid and radius
    scx = np.zeros(NS); scy = np.zeros(NS); cnt = np.zeros(NS)
    pm = P.mean(1)
    np.add.at(scx, S[keep], pm[keep, 0]); np.add.at(scy, S[keep], pm[keep, 1]); np.add.at(cnt, S[keep], 1)
    cnt = np.maximum(cnt, 1); scx /= cnt; scy /= cnt
    sarea = np.zeros(NS)
    a2 = np.abs((P[:, 1, 0] - P[:, 0, 0]) * (P[:, 2, 1] - P[:, 0, 1]) - (P[:, 2, 0] - P[:, 0, 0]) * (P[:, 1, 1] - P[:, 0, 1])) / 2
    np.add.at(sarea, S[keep], a2[keep])
    srad = np.sqrt(np.maximum(sarea, 4) / math.pi)
    # id buffer
    idb = np.zeros((H, W), np.int32)
    Pi = np.round(P * 4).astype(np.int32)  # 2 bits subpixel
    for k in order:
        cv2.fillConvexPoly(idb, Pi[k], int(S[k]) + 1, lineType=cv2.LINE_8, shift=2)
    # anti-aliased coverage at ss_mask x
    if ss_mask > 1:
        mk = np.zeros((H * ss_mask, W * ss_mask), np.uint8)
        Ps = np.round(P[order] * ss_mask * 4).astype(np.int32)
        cv2.fillPoly(mk, list(Ps), 255, lineType=cv2.LINE_8, shift=2)
        alpha = cv2.resize(mk, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    else:
        alpha = (idb > 0).astype(np.float32)
    m = idb > 0
    out = np.zeros((H, W, 3), np.float32)
    if not m.any():
        return out, alpha, None
    ids = idb[m] - 1
    ys, xs = np.nonzero(m)
    # per-pixel convex normal (lens): in camera space
    snc = sn @ Rm.T                                                 # shard normals, camera space
    kconv = np.zeros(NS) + 0.5; tint = np.zeros((NS, 3)) + np.array([1.0, 0.72, 0.28])
    heat = np.zeros(NS); flash = np.zeros(NS); ishouse = np.ones(NS, bool)
    for I, b in sh_info:
        kconv[b:b + M.NS] = M.kconv; tint[b:b + M.NS] = M.tint; ishouse[b:b + M.NS] = False
        if I.heat is not None: heat[b:b + M.NS] = I.heat
        if I.flash is not None: flash[b:b + M.NS] = I.flash
    tint[ishouse] = np.array([0.9, 0.62, 0.25])
    dx = (xs - scx[ids]) / srad[ids]; dy = (ys - scy[ids]) / srad[ids]
    n = snc[ids].copy()
    kc = kconv[ids] * lens
    n[:, 0] += kc * dx; n[:, 1] -= kc * dy
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    # view vector (camera space) per pixel
    vx = (xs - cx0) / fpx; vy = -(ys - cy0) / fpx
    vd = np.stack([vx, vy, np.ones_like(vx)], 1); vd /= np.linalg.norm(vd, axis=1, keepdims=True)
    Lc = L @ Rm.T
    ndl = np.clip(n @ Lc, 0, 1)
    Hh = Lc - vd; Hh /= np.linalg.norm(Hh, axis=1, keepdims=True)
    spec = np.clip((n * Hh).sum(1), 0, 1) ** 60
    rim = np.clip(1 - np.abs((n * vd).sum(1)), 0, 1) ** 3
    # environment: reflection vector -> archive frame lookup (inverted lens image per shard)
    rv = vd - 2 * (n * vd).sum(1, keepdims=True) * n
    col = tint[ids] * (0.10 + 0.55 * ndl[:, None] ** 1.3) * base_gain
    if env is not None:
        eh, ew = env.shape[:2]
        u = np.clip(0.5 + 0.5 * rv[:, 0] / (np.abs(rv[:, 2]) + 0.6), 0, 1) * (ew - 1)
        w_ = np.clip(0.5 - 0.5 * rv[:, 1] / (np.abs(rv[:, 2]) + 0.6), 0, 1) * (eh - 1)
        e = env[w_.astype(np.int32), u.astype(np.int32)]
        col = col + e * (0.55 + 0.6 * tint[ids][:, :1]) * env_gain
    col = col + spec[:, None] * np.array([1.0, 0.93, 0.75]) * 2.2 * spec_gain
    col = col + rim[:, None] * np.array([1.0, 0.6, 0.2]) * 0.55
    if heat.any():
        col = col + blackbody(heat[ids] * (0.45 + 0.55 * np.clip(-n[:, 2], 0, 1) ** 2))
    if flash.any():
        fl = flash[ids] * (0.35 + 0.65 * np.clip(1 - (dx * dx + dy * dy), 0, 1))
        col = col + fl[:, None] * np.array([1.0, 0.9, 0.7]) * 1.8
    out[ys, xs] = col
    if fog > 0:
        zz = np.zeros((H, W), np.float32)
    # seams: shard boundaries dark, with a thin bright bevel inside
    if seam > 0:
        e1 = np.zeros((H, W), bool)
        e1[:, 1:] |= idb[:, 1:] != idb[:, :-1]; e1[1:, :] |= idb[1:, :] != idb[:-1, :]
        e1 &= m
        bev = cv2.dilate(e1.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & m & ~e1
        out[e1] *= (1 - 0.82 * seam)
        out[bev] = out[bev] * (1 + 0.35 * seam) + 0.05 * seam
    return out, alpha, dict(idb=idb, scx=scx, scy=scy, NS=NS)


def floor_reflection(M, insts, cam, W, H, env=None, **kw):
    """render the instances mirrored in the floor (y -> -y), half resolution, for the glossy black floor."""
    Rm, eye = cam
    # mirror the world instead: render with the camera mirrored (eye y -> -y, up flipped) is equivalent
    eye2 = eye * np.array([1, -1, 1])
    R2 = Rm * np.array([1, -1, 1])[None, :]
    rgb, a, _ = render(M, insts, (R2, eye2), W // 2, H // 2, env=env, ss_mask=1, seam=0.5, **kw)
    rgb = cv2.resize(rgb, (W, H)); a = cv2.resize(a, (W, H))
    return rgb, a
