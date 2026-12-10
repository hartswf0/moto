"""06 The Buck Stops Nowhere: SCION mutation layer.
Lead ALL:086 (one fixed tableau that accumulates pressure) crossed with three grafts:
  A  IOW:S026 Drip Music      : drip-fed ink/water flow simulation on a sloped floor that drains to a basement sink
  B  IOW:S048 Korsakov        : punched paper ledger strip + homeoscope pin comparator; wall clock bound to 03:14 + t
  C  IOW:S013 Colloquy        : ray-optics mirror relay of a press lamp; photosensitive back wall develops an archive plate
Shared: PAE:048 clerk state machines (can refuse), OUL:cercle-vicieux palindrome around one hinge (the coffin),
Stigmergy as a literal mechanic: clerks read only marks (ink, holes, exposure, slip piles), never each other.

usage (from the slate root): python3 -I 06-buck-stops-nowhere/mutations/src/mutations.py [sheet|test|all]
Single process, deterministic (no RNG except a fixed-seed terrain).
"""
import json, os, sys, subprocess, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
MUT = os.path.join(ROOT, '06-buck-stops-nowhere', 'mutations')
OUT = os.path.join(MUT, 'out')
W, H, FPS = 960, 540, 24
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'

BG = json.load(open(os.path.join(ROOT, 'src', 'beatgrids.json')))['06']
BEATS0 = np.array(BG['beat_times'])
# measured beats end at %.1f s; continue on the measured grid (t0 + n*period) to the end of the master
_g = BG['grid']; _n = np.arange(int((BG['duration_s'] - _g['t0']) / _g['period_s']) + 1)
_gt = _g['t0'] + _n * _g['period_s']
BEATS = np.concatenate([BEATS0, _gt[_gt > BEATS0[-1] + 0.2]])
DUR = BG['duration_s']
CUES = json.load(open(os.path.join(ROOT, 'cues.json')))['06']['lines']
ASR = json.load(open(os.path.join(ROOT, 'src', 'asr.json')))['06']

# ---------------------------------------------------------------- time base
HINGE_IN = 95.89      # ASR segment start "A moment of silence ..." (cues.json marks this line untimed)
HINGE_OUT = 101.63    # ASR segment start "Make it quick, make it quick"
FWD_START = 14.56     # cue "Bring the coffin in"
BWD_END = 143.67      # cue end of last timed "nobody's wrong"
TRANSIT = 0.36        # seconds a pass takes on screen

def fwd_times():
    i0 = int(np.searchsorted(BEATS, FWD_START - 0.05))
    ts = [BEATS[i] for i in range(i0, len(BEATS), 4) if BEATS[i] < HINGE_IN - 0.6]
    return ts

def bwd_times(n):
    i0 = int(np.searchsorted(BEATS, HINGE_OUT - 0.05)); i1 = int(np.searchsorted(BEATS, BWD_END - 0.3))
    idx = np.round(np.linspace(i0, i1, n)).astype(int)
    return [float(BEATS[i]) for i in idx]

# ---------------------------------------------------------------- world + camera (fixed for the whole film)
ND = 8; R = 2.55
ANG = [2 * np.pi * k / ND + np.pi / 8 for k in range(ND)]
def desk_pos(k):  # desk centre on floor
    a = ANG[k]; return np.array([R * np.cos(a), 0.0, R * np.sin(a) * 0.82 + 0.3])
def chair_pos(k):
    d = desk_pos(k); c = np.array([0, 0, 0.3]); v = d - c; v[1] = 0; v /= np.linalg.norm(v)
    return d + v * 0.62
COFFIN = np.array([0.0, 0.0, 0.3])
WALLZ, SIDEX, CEIL = 4.4, 5.4, 3.5
CAM = np.array([0.0, 3.1, -6.9]); TGT = np.array([0.0, 0.85, 1.1]); FOC = 800.0
fwd = TGT - CAM; fwd /= np.linalg.norm(fwd)
right = np.cross([0, 1, 0], fwd); right /= np.linalg.norm(right)
up = np.cross(fwd, right)
CAMERA_SIG = hashlib.sha1(np.concatenate([CAM, TGT, [FOC]]).tobytes()).hexdigest()[:12]

def proj(P, s=1.0):
    d = np.asarray(P, float) - CAM; z = d @ fwd
    return np.array([W / 2 + FOC * (d @ right) / z, H / 2 - FOC * (d @ up) / z]) * s, z

# per-pixel room geometry
yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
RAY = fwd[None, None] + ((xx - W / 2) / FOC)[..., None] * right[None, None] - ((yy - H / 2) / FOC)[..., None] * up[None, None]
def _room():
    best = np.full((H, W), 1e9); kind = np.zeros((H, W), int); P = np.zeros((H, W, 3))
    planes = [(1, 0.0, 1), (2, WALLZ, 2), (0, -SIDEX, 3), (0, SIDEX, 4), (1, CEIL, 5)]
    for ax, val, kd in planes:
        with np.errstate(divide='ignore', invalid='ignore'):
            t = (val - CAM[ax]) / RAY[..., ax]
        pt = CAM[None, None] + t[..., None] * RAY
        ok = (t > 0) & (t < best) & (pt[..., 0] >= -SIDEX - 1e-6) & (pt[..., 0] <= SIDEX + 1e-6) & (pt[..., 2] <= WALLZ + 1e-6) & (pt[..., 1] >= -1e-6) & (pt[..., 1] <= CEIL + 1e-6)
        best = np.where(ok, t, best); kind = np.where(ok, kd, kind); P = np.where(ok[..., None], pt, P)
    return kind, P, best
KIND, PW, DEPTH = _room()

# floor grid (sim domain)
GX0, GX1, GZ0, GZ1, GS = -5.4, 5.4, -3.6, 4.4, 0.05
NX, NZ = int(round((GX1 - GX0) / GS)), int(round((GZ1 - GZ0) / GS))
gz, gx = np.mgrid[0:NZ, 0:NX]
GXc = GX0 + (gx + 0.5) * GS; GZc = GZ0 + (gz + 0.5) * GS
FLOOR_IJ = np.stack([(PW[..., 2] - GZ0) / GS - 0.5, (PW[..., 0] - GX0) / GS - 0.5])
# back wall uv in metres
WALL_U = PW[..., 0]; WALL_V = PW[..., 1]

def floor_sample(grid):
    return map_coordinates(grid, FLOOR_IJ.reshape(2, -1), order=1, mode='nearest').reshape(H, W)

# ---------------------------------------------------------------- org chart on the back wall ("every box has a name")
CHART = [(0.0, 2.95, 'board')] + [(-1.3, 2.45, 'mgr'), (1.3, 2.45, 'mgr')] + [(-3.5 + k, 1.95, k) for k in range(ND)]
BOXW, BOXH = 0.78, 0.32
def chart_box_of_desk(k):
    # bottom row ordered left to right by desk x
    order = sorted(range(ND), key=lambda j: desk_pos(j)[0])
    slot = order.index(k); return np.array([-3.5 + slot, 1.95, WALLZ])

# ---------------------------------------------------------------- the clerk state machine (PAE:048) + stigmergic routing
class Ledger:
    """Generic decision core. look.mark(k) is the only input to routing (stigmergy audit records it)."""
    def __init__(self, look):
        self.look = look; self.holder = 0; self.log = []; self.stacks = [[] for _ in range(ND + 1)]  # index ND = coffin
        self.pending_other = None; self.refused_streak = 0
        self.ft = fwd_times(); self.bt = None; self.fi = 0; self.bi = 0; self.hinged = False; self.unhinged = False
        self.locs = [0]; self.anim = None
    def nb(self, k): return [(k - 1) % ND, (k + 1) % ND]
    def forward_event(self, t):
        h = self.holder; marks = {k: float(self.look.mark(k)) for k in range(ND)}
        a, b = self.nb(h)
        if self.pending_other is not None:
            j = self.pending_other
        else:
            j = a if marks[a] < marks[b] or (marks[a] == marks[b]) else b
        # receiver's guard: refuse if its own mark already exceeds the holder's (it reads its own desk only)
        refuse = marks[j] > self.look.REFUSE * marks[h] + self.look.EPS
        if self.refused_streak >= 2:
            act, to = 'file', h; self.refused_streak = 0; self.pending_other = None
        elif refuse:
            act, to = 'refuse', h; self.refused_streak += 1
            self.pending_other = b if j == a else a
        else:
            act, to = 'pass', j; self.refused_streak = 0; self.pending_other = None
        e = dict(i=len(self.log), t=round(float(t), 3), leg='fwd', act=act, frm=h, offer=int(j), to=int(to),
                 inputs={str(k): round(marks[k], 5) for k in (h, a, b)})
        self.log.append(e); self.stacks[to].append(e['i']); self.holder = to; self.locs.append(to)
        self.anim = (t, h, j, act); self.look.on_event(e)
    def hinge(self, t):
        h = self.holder
        e = dict(i=len(self.log), t=round(float(t), 3), leg='hinge', act='lay', frm=h, offer=ND, to=ND, inputs={})
        self.log.append(e); self.stacks[ND].append(e['i']); self.holder = ND; self.locs.append(ND)
        self.anim = (t, h, ND, 'pass'); self.look.on_event(e)
    def backward_event(self, t):
        h = self.holder
        top = self.stacks[h].pop()      # the holder reads the freshest slip on its own pile: stigmergy as a stack
        src = self.log[top]
        to = src['frm'] if src['act'] in ('pass', 'lay') else h
        e = dict(i=len(self.log), t=round(float(t), 3), leg='bwd', act='return' if src['act'] in ('pass', 'lay') else src['act'],
                 frm=h, offer=src['frm'] if src['act'] in ('pass', 'lay') else src['offer'], to=to, mirrors=top, inputs={'slip': top})
        self.log.append(e); self.holder = to; self.locs.append(to)
        self.anim = (t, h, e['offer'], 'pass' if e['act'] == 'return' else e['act']); self.look.on_event(e)
    def advance(self, t):
        while self.fi < len(self.ft) and self.ft[self.fi] <= t:
            self.forward_event(self.ft[self.fi]); self.fi += 1
        if not self.hinged and t >= HINGE_IN:
            self.hinged = True; self.hinge(HINGE_IN)
            nf = len([e for e in self.log if e['leg'] == 'fwd'])
            # first backward event is the coffin's own return at HINGE_OUT, then nf forward events mirrored
            self.bt = [HINGE_OUT] + bwd_times(nf + 1)[1:]
        if self.hinged and self.bt:
            while self.bi < len(self.bt) and self.bt[self.bi] <= t:
                self.backward_event(self.bt[self.bi]); self.bi += 1
    def clerk_state(self, k, t):
        """visible FSM state for clerk k at time t"""
        if HINGE_IN <= t < HINGE_OUT: return 'still', 0.0
        if self.anim:
            t0, a, b, act = self.anim; u = (t - t0) / TRANSIT
            if 0 <= u < 1.6:
                if k == a: return {'pass': 'offer', 'refuse': 'offer', 'file': 'file'}.get(act, 'offer'), u
                if k == b and act == 'refuse': return 'refuse', u
                if k == b and act == 'pass': return 'receive', u
        if k == self.holder: return 'hold', 0.0
        return 'watch', 0.0
    def buck_xyz(self, t):
        def spot(k):
            if k == ND: return COFFIN + np.array([0.15, 0.62, 0.0])
            d = desk_pos(k); c = COFFIN; v = c - d; v[1] = 0; v /= np.linalg.norm(v)
            return d + np.array([0, 0.77, 0]) + v * 0.12
        if self.anim:
            t0, a, b, act = self.anim; u = (t - t0) / TRANSIT
            if 0 <= u < 1:
                pa, pb = spot(a), spot(b)
                if act == 'refuse':
                    s = np.sin(np.pi * u) * 0.55
                elif act == 'file':
                    return spot(a) + np.array([0, -0.25 * np.sin(np.pi * u), 0])
                else:
                    s = 0.5 - 0.5 * np.cos(np.pi * u)
                p = pa + (pb - pa) * s; p[1] += 0.35 * np.sin(np.pi * s if act != 'refuse' else np.pi * u)
                return p
        return spot(self.holder)

# ---------------------------------------------------------------- drawing helpers
def shade(c, f): return tuple(int(max(0, min(255, v * f))) for v in c)

def box_faces(center, size, yaw=0.0, y0=0.0):
    cx, cy, cz = center; sx, sy, sz = size
    ca, sa = np.cos(yaw), np.sin(yaw)
    pts = []
    for dx in (-1, 1):
        for dy in (0, 1):
            for dz in (-1, 1):
                lx, lz = dx * sx / 2, dz * sz / 2
                pts.append([cx + lx * ca - lz * sa, y0 + dy * sy, cz + lx * sa + lz * ca])
    P = np.array(pts)
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    out = []
    for f in F:
        q = P[list(f)]; n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n) + 1e-9
        ctr = q.mean(0)
        if n @ (CAM - ctr) <= 0: n = -n
        if n @ (CAM - ctr) <= 0: continue
        out.append((q, n))
    return out

LIGHTDIR = np.array([0.35, 0.85, -0.4]); LIGHTDIR /= np.linalg.norm(LIGHTDIR)
def draw_box(dr, center, size, col, yaw=0.0, y0=0.0, amb=0.55, s=1.0, outline=None):
    for q, n in box_faces(center, size, yaw, y0):
        pts = [tuple(proj(p, s)[0]) for p in q]
        f = amb + (1 - amb) * max(0.0, n @ LIGHTDIR)
        dr.polygon(pts, fill=shade(col, f), outline=outline)

def yaw_to_center(k):
    d = desk_pos(k); v = COFFIN - d; return np.arctan2(v[2], v[0]) + np.pi / 2

def draw_clerk(dr, k, state, u, s, col_suit, col_head, extra=None):
    """emblematic seated clerk: chair, legs, torso trapezoid, featureless head, one working arm"""
    extra = extra or {}
    c = chair_pos(k); d = desk_pos(k); v = d - c; v[1] = 0; v /= np.linalg.norm(v)
    tang = np.array([-v[2], 0, v[0]])
    lean = extra.get('lean', 0.0); lift = extra.get('lift', 0.0)
    draw_box(dr, c - v * 0.05, (0.36, 0.42, 0.36), (104, 107, 102), yaw_to_center(k), 0, s=s)
    hip = c + np.array([0, 0.48, 0]); knee = hip + v * 0.38 + np.array([0, 0.02 + 0.18 * lift, 0])
    foot = knee + np.array([0, -0.45 + 0.30 * lift, 0]) + v * (0.05 - 0.1 * lift)
    for side in (-1, 1):
        o = tang * 0.09 * side
        dr.line([tuple(proj(hip + o, s)[0]), tuple(proj(knee + o, s)[0]), tuple(proj(foot + o, s)[0])], fill=shade(col_suit, 0.75), width=max(1, int(7 * s)))
    still = state == 'still'
    sh = hip + np.array([0, 0.55, 0]) - v * (0.06 * lean) + (v * 0.08 if state in ('offer', 'receive') else 0)
    if still: sh = sh + np.array([0, -0.04, 0]) + v * 0.05
    p0, z0 = proj(hip, s); p1, z1 = proj(sh, s)
    wpx = FOC * s * 0.21 / z0; wsh = FOC * s * 0.24 / z1
    dr.polygon([(p0[0] - wpx, p0[1]), (p0[0] + wpx, p0[1]), (p1[0] + wsh, p1[1]), (p1[0] - wsh, p1[1])], fill=col_suit)
    head = sh + np.array([0, 0.17, 0]) + (v * 0.06 if still else 0)
    if state == 'refuse': head = head - tang * 0.05 * np.sin(np.pi * min(u, 1))
    ph, zh = proj(head, s); rh = FOC * s * 0.105 / zh
    dr.ellipse([ph[0] - rh * 0.85, ph[1] - rh, ph[0] + rh * 0.85, ph[1] + rh], fill=col_head)
    # arm
    shoulder = sh + tang * 0.18 * (1 if k % 2 else -1)
    if state == 'offer':
        e = min(1.0, u * 2.2) if u < 1 else max(0.0, 1.6 - u) / 0.6
        nbk = extra.get('toward')
        tgt = (desk_pos(nbk) if nbk is not None and nbk < ND else COFFIN) + np.array([0, 0.85, 0])
        hand = shoulder + (tgt - shoulder) * 0.33 * e + (d + np.array([0, 0.8, 0]) - shoulder) * 0.5 * (1 - e)
    elif state == 'refuse':
        e = np.sin(np.pi * min(u, 1)); hand = shoulder + v * 0.32 + np.array([0, 0.15 + 0.25 * e, 0])
    elif state == 'receive':
        bob = abs(np.sin(np.pi * min(u, 1) * 2)); hand = d + np.array([0, 0.80 + 0.18 * bob, 0])  # stamp
    elif state == 'file':
        hand = d + np.array([0, 0.45, 0]) - v * 0.1
    elif state == 'hold':
        hand = d + np.array([0, 0.82, 0]) - v * 0.05
    elif still:
        hand = shoulder + np.array([0, -0.35, 0]) + v * 0.05
    else:
        hand = shoulder + np.array([0, -0.30, 0]) + v * 0.15
    hand = extra.get('hand', hand)
    dr.line([tuple(proj(shoulder, s)[0]), tuple(proj(hand, s)[0])], fill=col_suit, width=max(1, int(9 * s * 5 / z1)))
    ph2, zz = proj(hand, s); rr = FOC * s * 0.04 / zz
    dr.ellipse([ph2[0] - rr, ph2[1] - rr, ph2[0] + rr, ph2[1] + rr], fill=col_head)
    return hand

def draw_slips(dr, k, n, s, col=(236, 232, 214)):
    """the persistent pile of slips on desk k (its stack depth) -- visible stigmergic memory"""
    d = desk_pos(k); v = desk_pos(k) - chair_pos(k); v[1] = 0; v /= np.linalg.norm(v)
    tang = np.array([-v[2], 0, v[0]])
    base = d + np.array([0, 0.76, 0]) - tang * 0.3
    for i in range(n):
        p = base + np.array([0, 0.012 * i, 0]) + tang * 0.01 * ((i * 7) % 3 - 1)
        q = [p + tang * 0.1 + v * 0.07, p - tang * 0.1 + v * 0.07, p - tang * 0.1 - v * 0.07, p + tang * 0.1 - v * 0.07]
        dr.polygon([tuple(proj(x, s)[0]) for x in q], fill=shade(col, 0.92 + 0.08 * ((i % 2))), outline=(150, 146, 130))

def draw_coffin(dr, s, lid_lift=0.0, col=(96, 84, 70), glow=None):
    yaw = 0.0
    for x in (-0.7, 0.7):
        draw_box(dr, COFFIN + np.array([x, 0, 0]), (0.08, 0.45, 0.55), (60, 60, 58), yaw, 0, s=s)
    draw_box(dr, COFFIN, (2.0, 0.14, 0.62), col, yaw, 0.45, s=s)
    if lid_lift > 0 and glow is not None:
        a = proj(COFFIN + np.array([-1.0, 0.59, -0.31]), s)[0]; b = proj(COFFIN + np.array([1.0, 0.59, -0.31]), s)[0]
        dr.line([tuple(a), tuple(b)], fill=glow, width=max(1, int(2 * s)))
    draw_box(dr, COFFIN, (2.04, 0.06, 0.66), shade(col, 1.1), yaw, 0.59 + lid_lift, s=s)

def draw_desk(dr, k, s, col):
    draw_box(dr, desk_pos(k), (1.05, 0.06, 0.62), col, yaw_to_center(k), 0.72, s=s)
    d = desk_pos(k); v = d - chair_pos(k); v[1] = 0; v /= np.linalg.norm(v); tang = np.array([-v[2], 0, v[0]])
    for sd in (-1, 1):
        draw_box(dr, d + tang * 0.44 * sd, (0.12, 0.72, 0.55), shade(col, 0.85), yaw_to_center(k), 0, s=s)

def draw_buck(dr, p, s, col=(170, 186, 150)):
    c, z = proj(p, s); w = FOC * s * 0.09 / z; h = FOC * s * 0.035 / z
    dr.rectangle([c[0] - w, c[1] - h, c[0] + w, c[1] + h], fill=col, outline=shade(col, 0.6))

def draw_tableau(img, L, t, s, look, cols):
    """painter's algorithm over desks/clerks/coffin, back to front"""
    dr = ImageDraw.Draw(img)
    items = []
    for k in range(ND):
        dd = desk_pos(k); cc = chair_pos(k)
        items.append(((dd - CAM) @ fwd, 'desk', k)); items.append(((cc - CAM) @ fwd, 'clerk', k))
    items.append(((COFFIN - CAM) @ fwd, 'coffin', None))
    items.sort(key=lambda x: -x[0])
    bp = L.buck_xyz(t); bz = (bp - CAM) @ fwd; buck_drawn = False
    hands = {}
    for z, kind, k in items:
        if not buck_drawn and bz > z + 0.05:
            look.draw_buck(dr, bp, s, t); buck_drawn = True
        if kind == 'desk':
            draw_desk(dr, k, s, cols['desk']); look.desk_overlay(dr, k, s, t)
            draw_slips(dr, k, len(L.stacks[k]), s)
        elif kind == 'clerk':
            st, u = L.clerk_state(k, t)
            ex = look.clerk_extra(k, t); ex['toward'] = L.anim[2] if L.anim else None
            hands[k] = draw_clerk(dr, k, st, u, s, cols['suit'], cols['head'], ex)
        else:
            look.draw_coffin(dr, s, t)
            draw_slips_coffin(dr, len(L.stacks[ND]), s)
    if not buck_drawn: look.draw_buck(dr, bp, s, t)
    return hands

def draw_slips_coffin(dr, n, s):
    for i in range(n):
        p = COFFIN + np.array([-0.45, 0.66 + 0.012 * i, 0])
        q = [p + np.array([0.1, 0, 0.07]), p + np.array([-0.1, 0, 0.07]), p + np.array([-0.1, 0, -0.07]), p + np.array([0.1, 0, -0.07])]
        dr.polygon([tuple(proj(x, 1.0 * s)[0]) for x in q], fill=(236, 232, 214), outline=(150, 146, 130))

def lid_lift(t):
    if t < HINGE_IN + 0.6 or t > HINGE_OUT + 0.3: return 0.0
    u = min(1.0, (t - HINGE_IN - 0.6) / 1.8); return 0.010 * (0.5 - 0.5 * np.cos(np.pi * u))

def wall_chart_mask():
    m = np.zeros((H, W), np.float32); wall = KIND == 2
    for (x, y, k) in CHART:
        bx = np.abs(WALL_U - x) <= BOXW / 2; by = np.abs(WALL_V - y) <= BOXH / 2
        inner = (np.abs(WALL_U - x) <= BOXW / 2 - 0.025) & (np.abs(WALL_V - y) <= BOXH / 2 - 0.025)
        m = np.where(wall & bx & by & ~inner, 1.0, m)
        # the name line: blank, no name written
        nl = (np.abs(WALL_U - x) <= BOXW * 0.3) & (np.abs(WALL_V - (y - 0.05)) <= 0.012)
        m = np.where(wall & nl, 0.6, m)
    # connectors
    for xa, ya, xb, yb in [(0, 2.95 - BOXH / 2, 0, 2.70), (-1.3, 2.70, 1.3, 2.70), (-1.3, 2.70, -1.3, 2.45 + BOXH / 2), (1.3, 2.70, 1.3, 2.45 + BOXH / 2),
                           (-1.3, 2.45 - BOXH / 2, -1.3, 2.2), (1.3, 2.45 - BOXH / 2, 1.3, 2.2), (-3.5, 2.2, 3.5, 2.2)] + [(-3.5 + k, 2.2, -3.5 + k, 1.95 + BOXH / 2) for k in range(ND)]:
        if xa == xb: seg = (np.abs(WALL_U - xa) <= 0.012) & (WALL_V >= min(ya, yb)) & (WALL_V <= max(ya, yb))
        else: seg = (np.abs(WALL_V - ya) <= 0.012) & (WALL_U >= min(xa, xb)) & (WALL_U <= max(xa, xb))
        m = np.where(wall & seg, 1.0, m)
    return m
CHARTM = wall_chart_mask()

def base_room(cols, floor_rgb=None, wall_rgb=None):
    img = np.zeros((H, W, 3), np.float32)
    shade_k = {1: 0.82, 2: 1.0, 3: 0.88, 4: 0.80, 5: 0.92}
    for kd, f in shade_k.items():
        m = KIND == kd
        c = np.array(cols['wall'] if kd != 1 else cols['floor'], np.float32) * f
        img[m] = c
    # skirting + depth falloff (fixed light)
    sk = ((KIND == 2) | (KIND == 3) | (KIND == 4)) & (PW[..., 1] < 0.12)
    img[sk] *= 0.7
    if floor_rgb is not None: img[KIND == 1] = floor_rgb[KIND == 1]
    if wall_rgb is not None: img[KIND == 2] = wall_rgb[KIND == 2]
    img *= (1.0 - 0.018 * np.clip(DEPTH - 6, 0, 20))[..., None]
    return img

# ================================================================ LOOK A: Drip Ledger (IOW:S026)
class LookA:
    NAME = 'A  Drip Ledger'; GRAFT = 'IOW:S026 Drip Music (Brecht)'; REFUSE = 0.85; EPS = 0.02
    PRIM = 'drop event -> ink flow -> desk stain read as the only routing input'
    cols = dict(wall=(196, 201, 190), floor=(150, 153, 146), desk=(128, 131, 124), suit=(86, 90, 88), head=(224, 216, 202))
    def __init__(self):
        rng = np.random.default_rng(6)
        r = np.hypot(GXc - COFFIN[0], GZc - COFFIN[2])
        self.h = 0.03 * r + 0.012 * gaussian_filter(rng.standard_normal((NZ, NX)), 3) * 3  # floor falls to the drain
        self.Wt = np.zeros((NZ, NX)); self.I = np.zeros((NZ, NX)); self.St = np.zeros((NZ, NX))
        self.drain = r < 0.22; self.drained = 0.0; self.drops = []; self.L = None
        self.zone = [np.hypot(GXc - desk_pos(k)[0], GZc - desk_pos(k)[2]) < 0.75 for k in range(ND)]
        self.chairz = [np.hypot(GXc - chair_pos(k)[0], GZc - chair_pos(k)[2]) < 0.35 for k in range(ND)]
        self.next_beat = 0; self.ink_in = 0.0
    def mark(self, k): return (self.St[self.zone[k]].sum() + self.I[self.zone[k]].sum()) * GS * GS
    def on_event(self, e): pass
    def drip(self, t):
        h = self.L.holder
        if h == ND: p = COFFIN + np.array([0.0, 0, -0.36])
        else:
            d = desk_pos(h); v = COFFIN - d; v[1] = 0; v /= np.linalg.norm(v); p = d + v * 0.36
        g = np.exp(-((GXc - p[0]) ** 2 + (GZc - p[2]) ** 2) / (2 * 0.08 ** 2)); g /= g.sum()
        self.Wt += 0.010 * g / (GS * GS) * GS * GS * 60; self.I += 1.0 * g / (GS * GS) * 0.02
        self.ink_in += 1.0 * 0.02 / (GS * GS) * GS * GS
        self.drops.append((round(float(t), 3), int(h)))
    def step(self, t, dt):
        while self.next_beat < len(BEATS) and BEATS[self.next_beat] <= t:
            if BEATS[self.next_beat] >= 2.276: self.drip(BEATS[self.next_beat])
            self.next_beat += 1
        for _ in range(2):
            S = self.h + self.Wt; outs = []
            for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)):
                Sn = np.roll(S, -sh, axis=ax)
                f = np.clip(S - Sn, 0, None) * 2.2
                if ax == 0: f[-1 if sh == 1 else 0, :] = 0
                else: f[:, -1 if sh == 1 else 0] = 0
                outs.append(f)
            tot = sum(outs) + 1e-12; scale = np.minimum(1.0, 0.95 * self.Wt / tot)
            c = self.I / (self.Wt + 1e-9)
            dW = -self.Wt * 0; dI = np.zeros_like(self.I)
            for (ax, sh), f in zip(((0, 1), (0, -1), (1, 1), (1, -1)), outs):
                fw = f * scale; fi = fw * c
                dW -= fw; dI -= fi
                dW += np.roll(fw, sh, axis=ax); dI += np.roll(fi, sh, axis=ax)
            self.Wt = np.clip(self.Wt + dW, 0, None); self.I = np.clip(self.I + dI, 0, None)
            dep = 0.012 * self.I; self.St += dep; self.I -= dep
            self.Wt *= 0.9985
            out = self.I[self.drain].sum() * 0.2; self.drained += out * GS * GS
            self.Wt[self.drain] *= 0.8; self.I[self.drain] *= 0.8
    def clerk_extra(self, k, t):
        wet = (self.Wt[self.chairz[k]].mean() * 400 + self.St[self.chairz[k]].mean() * 2)
        return dict(lift=float(np.clip(wet, 0, 1)), lean=float(np.clip(wet, 0, 1)))
    def desk_overlay(self, dr, k, s, t): pass
    def draw_coffin(self, dr, s, t):
        draw_coffin(dr, s, lid_lift(t), glow=(250, 246, 220))
    def draw_buck(self, dr, p, s, t): draw_buck(dr, p, s, (150, 168, 150))
    def render(self, t, s=1.0):
        ink = self.St + self.I; wet = self.Wt
        fi = floor_sample(ink); fw = floor_sample(wet)
        base = np.array(self.cols['floor'], np.float32)
        a = 1 - np.exp(-fi * 4.0)
        inkc = np.array([28, 32, 52], np.float32)
        fl = base[None, None] * (1 - a[..., None]) + inkc[None, None] * a[..., None]
        sheen = np.clip(fw * 600, 0, 1)[..., None]
        fl = fl * (1 - 0.25 * sheen) + 0.25 * sheen * np.array([225, 228, 226], np.float32)
        # the basement sink: a floor drain grate under the coffin
        dd = np.hypot(PW[..., 0] - COFFIN[0], PW[..., 2] - COFFIN[2])
        grate = (KIND == 1) & (dd < 0.22)
        fl[grate] = fl[grate] * 0.45 + np.array([20, 20, 22]) * 0.55 * (((PW[grate][:, 0] * 40).astype(int) % 2) * 0.5 + 0.5)[:, None]
        img = base_room(self.cols, floor_rgb=fl)
        img[CHARTM > 0] = img[CHARTM > 0] * (1 - 0.45 * CHARTM[CHARTM > 0][:, None])
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        draw_tableau(im, self.L, t, 1.0, self, self.cols)
        dr = ImageDraw.Draw(im)
        # the drip: a falling drop from the ceiling stain above the holder, phase-locked to the beat
        j = int(np.searchsorted(BEATS, t)) - 1
        if j >= 0:
            ph = (t - BEATS[j]) / 0.42
            hp = self.L.buck_xyz(t); top = np.array([hp[0], CEIL, hp[2]])
            dr.ellipse(_disc(top + np.array([0, -0.005, 0]), 0.14), fill=(160, 162, 150))
            y = CEIL - (CEIL - hp[1]) * min(1, ph * ph * 1.0)
            if ph < 1:
                c, z = proj(np.array([hp[0], y, hp[2]])); r = FOC * 0.025 / z
                dr.ellipse([c[0] - r * 0.7, c[1] - r, c[0] + r * 0.7, c[1] + r * 1.3], fill=(214, 226, 232), outline=(120, 130, 140))
        return im

def _disc(p, r):
    c, z = proj(p); rr = FOC * r / z
    return [c[0] - rr, c[1] - rr * 0.35, c[0] + rr, c[1] + rr * 0.35]

# ================================================================ LOOK B: Comparator Tape (IOW:S048)
NCOL = 11
class LookB:
    NAME = 'B  Comparator Tape'; GRAFT = 'IOW:S048 Korsakov homeoscope'; REFUSE = 0.0; EPS = 1.5
    PRIM = 'punched row on the ledger strip; pin-card match count is the routing input'
    cols = dict(wall=(190, 196, 188), floor=(140, 143, 138), desk=(122, 126, 120), suit=(80, 84, 84), head=(222, 214, 200))
    CARDS = [sorted({k, (k + 3) % ND, ND + (k % 3)}) for k in range(ND)]
    def __init__(self):
        self.rows = []; self.L = None; self.head_pos = 0.0; self.target_pos = 0.0; self.last_move = -9
    def window(self):
        w = np.zeros(NCOL, int)
        live = [r for r in self.rows if r['live']]
        for r in live[-4:]: w |= r['holes']
        return w
    def mark(self, k):
        # Korsakov-style comparison: pins of desk k's card that drop through holes of the last 4 live rows
        w = self.window(); return float(sum(w[c] for c in self.CARDS[k]))
    def on_event(self, e):
        holes = np.zeros(NCOL, int)
        if e['leg'] == 'bwd':
            # rewind: the read head backs over the mirrored row; the row is not unpunched (paper keeps its holes)
            src = [r for r in self.rows if r['i'] == e['mirrors']][0]; src['live'] = False
            self.target_pos = src['pos']; self.last_move = e['t']; return
        if e['frm'] < ND: holes[e['frm']] = 1
        if e['offer'] < ND: holes[e['offer']] = 1
        holes[8 + {'pass': 0, 'refuse': 1, 'file': 2, 'lay': 0}[e['act']]] = 1
        pos = len(self.rows) * 0.13
        self.rows.append(dict(i=e['i'], t=e['t'], holes=holes, pos=pos, live=True, act=e['act']))
        self.target_pos = pos + 0.13; self.last_move = e['t']
    def step(self, t, dt):
        k = min(1.0, dt / 0.18); self.head_pos += (self.target_pos - self.head_pos) * k
    def clerk_extra(self, k, t): return dict(lean=min(1.0, len([r for r in self.rows if r['holes'][k]]) / 14))
    def desk_overlay(self, dr, k, s, t):
        # the homeoscope reading at each desk: lit pins = matches of its card against the strip
        m = int(self.mark(k)) if self.rows else 0
        d = desk_pos(k); v = d - chair_pos(k); v[1] = 0; v /= np.linalg.norm(v); tang = np.array([-v[2], 0, v[0]])
        for i in range(3):
            p = d + np.array([0, 0.79, 0]) + tang * (0.18 + 0.09 * i) + v * 0.12
            c, z = proj(p, s); r = FOC * s * 0.022 / z
            dr.ellipse([c[0] - r, c[1] - r * 0.6, c[0] + r, c[1] + r * 0.6], fill=(238, 196, 90) if i < m else (60, 60, 58))
    def draw_coffin(self, dr, s, t): draw_coffin(dr, s, lid_lift(t), glow=(250, 246, 220))
    def draw_buck(self, dr, p, s, t): draw_buck(dr, p, s, (150, 168, 150))
    def render(self, t, s=1.0):
        img = base_room(self.cols)
        img[CHARTM > 0] = img[CHARTM > 0] * (1 - 0.45 * CHARTM[CHARTM > 0][:, None])
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
        self.draw_clock(dr, t)
        draw_tableau(im, self.L, t, 1.0, self, self.cols)
        self.draw_tape(im, t)
        return im
    def draw_clock(self, dr, t):
        c = np.array([3.6, 2.75, WALLZ - 0.01]); r = 0.42
        pc, z = proj(c); rp = FOC * r / z
        dr.ellipse([pc[0] - rp, pc[1] - rp, pc[0] + rp, pc[1] + rp], fill=(236, 234, 226), outline=(40, 40, 40), width=2)
        for i in range(12):
            a = 2 * np.pi * i / 12
            dr.line([(pc[0] + np.sin(a) * rp * 0.82, pc[1] - np.cos(a) * rp * 0.82), (pc[0] + np.sin(a) * rp * 0.95, pc[1] - np.cos(a) * rp * 0.95)], fill=(30, 30, 30), width=2)
        secs = 3 * 3600 + 14 * 60 + t   # album rule: 03:14:00 + master running time
        hh = (secs / 3600) % 12; mm = (secs / 60) % 60; ss = secs % 60
        for frac, L_, wd, col in ((hh / 12, 0.5, 4, (20, 20, 20)), (mm / 60, 0.78, 3, (20, 20, 20)), (ss / 60, 0.85, 1, (170, 30, 30))):
            a = 2 * np.pi * frac
            dr.line([tuple(pc), (pc[0] + np.sin(a) * rp * L_, pc[1] - np.cos(a) * rp * L_)], fill=col, width=wd)
    def draw_tape(self, im, t):
        """the ledger strip lies on the floor in the foreground plane, running left from the punch head at x=0.8"""
        dr = ImageDraw.Draw(im)
        z0, z1 = -2.62, -2.30; xh = 1.2; TY = 0.32
        def P(x, z): return tuple(proj(np.array([x, TY, z]))[0])
        for xl in (-3.6, -1.2):
            draw_box(dr, np.array([xl, 0, (z0 + z1) / 2]), (0.06, TY, 0.3), (70, 70, 68), 0, 0)
        dr.polygon([P(-5.4, z0), P(xh, z0), P(xh, z1), P(-5.4, z1)], fill=(232, 228, 210), outline=(170, 165, 150))
        f = ImageFont.truetype(MONO, 10)
        for r in self.rows:
            x = xh - 0.07 - (self.head_pos - r['pos'])
            if x < -5.4 or x > xh: continue
            for c in range(NCOL):
                z = z0 + 0.03 + (z1 - z0 - 0.06) * c / (NCOL - 1)
                q = proj(np.array([x, TY, z]))[0]; rr = 2.8
                if r['holes'][c]:
                    dr.ellipse([q[0] - rr * 1.3, q[1] - rr * 0.8, q[0] + rr * 1.3, q[1] + rr * 0.8], fill=(30, 30, 28) if r['live'] else (90, 86, 78))
                elif c in (8,):
                    pass
            # time stamp of the row: 03:14 + event time (ledger)
            q = proj(np.array([x, TY, z0 - 0.02]))[0]
            st = 3 * 3600 + 14 * 60 + r['t']
            if (r['i'] % 3) == 0:
                dr.text((q[0] - 14, q[1]), '%02d:%02d:%02d' % (st // 3600, (st // 60) % 60, int(st % 60)), font=f, fill=(60, 60, 56))
        # punch head / comparator
        draw_box(dr, np.array([xh + 0.25, 0, (z0 + z1) / 2]), (0.5, TY + 0.22, 0.62), (70, 74, 72), 0, 0)

# ================================================================ LOOK C: Colloquy of Mirrors (IOW:S013)
ARCH_CLIP = os.path.join(OUT, 'clips', '6bce1199.mp4')
ARCH_IN, ARCH_OUT = 3.10, 8.95   # office shot inside the downloaded clip (measured cut points 3.0 s and 9.0 s)
def load_archive():
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ARCH_IN), '-t', str(ARCH_OUT - ARCH_IN), '-i', ARCH_CLIP,
                        '-vf', 'fps=8,scale=320:240,format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, 240, 320).astype(np.float32) / 255.0
LAMP = np.array([-4.6, 3.1, -3.4])
class LookC:
    NAME = 'C  Colloquy of Mirrors'; GRAFT = 'IOW:S013 Colloquy of Mobiles (Pask)'; REFUSE = 1.3; EPS = 0.06
    PRIM = 'law of reflection, mirror normal per clerk; wall exposure (H&D) is the routing input'
    cols = dict(wall=(150, 154, 148), floor=(92, 94, 90), desk=(96, 98, 94), suit=(52, 56, 58), head=(170, 166, 158))
    def __init__(self):
        self.E = np.zeros((H, W), np.float32)         # exposure on the back wall (screen-space, camera is fixed)
        self.frozen = np.zeros((H, W), np.float32)    # archive frame fixed into each wall pixel when it developed
        self.fixed = np.zeros((H, W), bool)
        self.arch = load_archive(); self.L = None
        wall = KIND == 2
        u = (WALL_U + SIDEX) / (2 * SIDEX); v = 1 - WALL_V / CEIL
        self.au = np.clip(u * 319, 0, 319); self.av = np.clip(v * 239, 0, 239); self.wall = wall
        self.boxpix = []
        for k in range(ND):
            b = chart_box_of_desk(k)
            self.boxpix.append(wall & (np.abs(WALL_U - b[0]) <= BOXW / 2) & (np.abs(WALL_V - b[1]) <= BOXH / 2))
        self.top = wall & (np.abs(WALL_U - 0.0) <= BOXW / 2) & (np.abs(WALL_V - 2.95) <= BOXH / 2)
        self.flash = []; self.trace = []
    def D(self, E): return 1 - np.exp(-np.clip(E - 0.05, 0, None) / 0.9)   # H&D-like curve with a toe
    def mark(self, k): return float(self.D(self.E[self.boxpix[k]]).mean())
    def on_event(self, e): pass
    def mirror_point(self, k):
        if k == ND: return COFFIN + np.array([0, 0.72, 0])
        return desk_pos(k) + np.array([0, 1.18, 0]) + (chair_pos(k) - desk_pos(k)) * 0.35
    def beam_path(self, t):
        """lamp -> holder's mirror -> target box on the photosensitive wall; refusal adds a second bounce"""
        L = self.L; h = L.holder; tgt_k = None; path = None
        if L.anim:
            t0, a, b, act = L.anim; u = (t - t0) / TRANSIT
            if 0 <= u < 1.3 and act == 'refuse' and b < ND and a < ND:
                m1, m2 = self.mirror_point(a), self.mirror_point(b)
                return [LAMP, m1, m2, chart_box_of_desk(a)], a
        if h == ND:
            return [LAMP, self.mirror_point(ND), np.array([0.0, 2.95, WALLZ])], 'top'
        # holder reflects the lamp onto its successor's box: the target it is about to implicate is the box it lights
        nxt = None
        if L.hinged and L.stacks[h]:
            src = L.log[L.stacks[h][-1]]; nxt = src['frm'] if src['act'] in ('pass', 'lay') and src['frm'] < ND else None
        if nxt is None:
            marks = [self.mark(j) for j in L.nb(h)]; nxt = L.nb(h)[int(np.argmin(marks))]
        return [LAMP, self.mirror_point(h), chart_box_of_desk(nxt)], nxt
    def mirror_normal(self, path):
        a, m, b = path[0], path[1], path[2]
        din = (m - a) / np.linalg.norm(m - a); dout = (b - m) / np.linalg.norm(b - m)
        n = dout - din; return n / np.linalg.norm(n), din, dout
    def step(self, t, dt):
        if HINGE_IN <= t < HINGE_IN + dt:
            self.flash.append(t)
        path, tk = self.beam_path(t)
        end = path[-1]; prev = path[-2]
        # spot footprint: ellipse elongated by obliquity of incidence on the wall plane (normal -z)
        dirv = (end - prev) / np.linalg.norm(end - prev); cosi = abs(dirv[2])
        sig = 0.16; sx = sig / max(cosi, 0.25) * (abs(dirv[0]) + 0.3); sy = sig / max(cosi, 0.25) * (abs(dirv[1]) + 0.3)
        g = np.exp(-((WALL_U - end[0]) ** 2) / (2 * sx ** 2) - ((WALL_V - end[1]) ** 2) / (2 * sy ** 2)).astype(np.float32)
        inten = 1.0 if t < HINGE_IN or t >= HINGE_OUT else 0.0
        self.E += (g * self.wall * dt * 1.6 * inten).astype(np.float32)
        if self.flash and HINGE_IN <= t < HINGE_IN + 0.5:
            # press flash: a uniform burst over the whole wall, except where the board box is (nobody stands there to be lit)
            fl = self.wall.astype(np.float32) * 0.9 * dt / 0.5 * (~self.top)
            self.E += fl
        newly = (self.D(self.E) > 0.35) & ~self.fixed
        if newly.any():
            fi = min(len(self.arch) - 1, int((t * 8) % len(self.arch)))
            fr = map_coordinates(self.arch[fi], [self.av[newly], self.au[newly]], order=1)
            self.frozen[newly] = fr; self.fixed |= newly
        self.trace.append((round(float(t), 3), tk if isinstance(tk, str) else int(tk)))
    def clerk_extra(self, k, t):
        return dict(lean=float(min(1.0, self.mark(k) * 1.5)))
    def desk_overlay(self, dr, k, s, t): pass
    def draw_coffin(self, dr, s, t): draw_coffin(dr, s, lid_lift(t), col=(70, 60, 52), glow=(255, 250, 225))
    def draw_buck(self, dr, p, s, t):
        c, z = proj(p, s); w = FOC * s * 0.07 / z
        dr.ellipse([c[0] - w, c[1] - w * 0.8, c[0] + w, c[1] + w * 0.8], fill=(214, 222, 228), outline=(240, 240, 240))
    def render(self, t, s=1.0):
        D = self.D(self.E)
        img = base_room(self.cols)
        # developed plate: grey wall darkens where exposed, fixed archive frame shows through in proportion to density
        wl = np.array(self.cols['wall'], np.float32)
        arc = self.frozen * 235 + 10
        dev = D[..., None]
        wallimg = wl[None, None] * (1 - dev) + arc[..., None] * np.array([0.98, 1.0, 0.96])[None, None] * dev
        img[self.wall] = wallimg[self.wall] * (1.0 - 0.018 * np.clip(DEPTH[self.wall] - 6, 0, 20))[:, None]
        img[CHARTM > 0] = img[CHARTM > 0] * (1 - 0.5 * CHARTM[CHARTM > 0][:, None])
        # the board box (top) stays a blank: the press flash never shows the man
        amb = 0.62
        img *= amb
        # flash: whole room lit for 0.3 s with an exponential decay
        fl = 0.0
        for tf in self.flash:
            if t >= tf: fl += np.exp(-(t - tf) / 0.18) * 1.4
        img = img * (1 + fl)
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
        draw_tableau(im, self.L, t, 1.0, self, self.cols)
        # beam: dust-scattered line, additive glow
        path, _ = self.beam_path(t)
        on = 1.0 if (t < HINGE_IN or t >= HINGE_OUT) else 0.25
        glow = Image.new('L', (W, H), 0); g = ImageDraw.Draw(glow)
        pts = [tuple(proj(p)[0]) for p in path]
        g.line(pts, fill=int(200 * on), width=3)
        end = proj(path[-1])[0]; g.ellipse([end[0] - 9, end[1] - 6, end[0] + 9, end[1] + 6], fill=int(255 * on))
        lp = proj(LAMP)[0]; g.ellipse([lp[0] - 7, lp[1] - 7, lp[0] + 7, lp[1] + 7], fill=255)
        gb = np.asarray(glow.filter(ImageFilter.GaussianBlur(4)), np.float32) / 255 * 1.6 + np.asarray(glow, np.float32) / 255 * 0.8
        arr = np.asarray(im, np.float32) + gb[..., None] * np.array([255, 246, 214])[None, None] * 0.75
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        # mirrors: small bright glints at each clerk's raised hand position (normal computed by the reflection law)
        dr = ImageDraw.Draw(im)
        if len(path) >= 3:
            n, _, _ = self.mirror_normal(path[:3]); m = path[1]
            tang = np.cross(n, [0, 1, 0]); tang /= np.linalg.norm(tang) + 1e-9
            q = [m + tang * 0.09 + np.array([0, 0.07, 0]), m - tang * 0.09 + np.array([0, 0.07, 0]), m - tang * 0.09 - np.array([0, 0.07, 0]), m + tang * 0.09 - np.array([0, 0.07, 0])]
            dr.polygon([tuple(proj(x)[0]) for x in q], fill=(235, 240, 245), outline=(255, 255, 255))
        return im

# ================================================================ driver
LOOKS = {'A': LookA, 'B': LookB, 'C': LookC}
MOMENTS = [(41.84, 'cue', "The buck stops nowhere, pass it along,"),
           (70.96, 'cue', "Ask the person who checked the box."),
           (98.20, 'ASR 95.89, cue untimed', "A moment of silence for the greatest...")]
TEST_T0, TEST_DUR = 93.50, 12.0

def run(look_key, want_times, want_range=None):
    lk = LOOKS[look_key](); L = Ledger(lk); lk.L = L
    frames = {}; rng_frames = []
    n = int(np.ceil(DUR * FPS)) + 1; dt = 1.0 / FPS
    want = sorted(want_times); wi = 0
    stop = max(want + ([want_range[1]] if want_range else []) + [0]) if not want_range else max(want + [want_range[1]])
    stop = DUR  # always run the full film so the state log is complete
    for i in range(n):
        t = i * dt
        if t > stop: break
        L.advance(t); lk.step(t, dt)
        while wi < len(want) and want[wi] <= t + 1e-9:
            frames[want[wi]] = lk.render(want[wi]); wi += 1
        if want_range and want_range[0] - 1e-9 <= t < want_range[1] - 1e-9:
            rng_frames.append(lk.render(t))
    return lk, L, frames, rng_frames

def is_pal(seq): return seq == seq[::-1]

def measure(lk, L, key):
    locs = L.locs
    fwd_inputs_ok = all(set(e['inputs'].keys()) <= {str(k) for k in range(ND)} for e in L.log if e['leg'] == 'fwd')
    bwd_ok = all(L.log[e['mirrors']]['i'] == e['mirrors'] for e in L.log if e['leg'] == 'bwd')
    acts = {}
    for e in L.log: acts[e['act']] = acts.get(e['act'], 0) + 1
    m = dict(look=key, graft=lk.GRAFT, events=len(L.log), locations=locs, palindrome=is_pal(locs),
             hinge_index=locs.index(ND), n_locs=len(locs), center=(len(locs) - 1) / 2, acts=acts,
             routing_inputs_are_marks_only=fwd_inputs_ok, mirrored_suffix_points_to_prefix=bwd_ok,
             final_holder=L.holder, piles_end=[len(s) for s in L.stacks], camera=CAMERA_SIG,
             lid_lift_max_m=max(lid_lift(t) for t in np.arange(90, 106, 0.01)))
    if key == 'A':
        m['ink_on_floor_end'] = round(float((lk.St + lk.I).sum() * GS * GS), 4); m['ink_drained'] = round(lk.drained, 4)
        m['ink_in'] = round(lk.ink_in, 4); m['drops'] = len(lk.drops)
    if key == 'C':
        m['wall_fraction_developed_end'] = round(float(lk.fixed[lk.wall].mean()), 4)
        m['board_box_density_end'] = round(float(lk.D(lk.E[lk.top]).mean()), 4)
    return m

def label_cell(im, look, t, kind, lyric, prim):
    im = im.resize((480, 270), Image.LANCZOS)
    cell = Image.new('RGB', (480, 270 + 58), (18, 18, 18)); cell.paste(im, (0, 0))
    d = ImageDraw.Draw(cell); f = ImageFont.truetype(FONT, 11); fb = ImageFont.truetype(FONTB, 11)
    d.text((6, 274), f"{look.NAME}  x  {look.GRAFT}", font=fb, fill=(235, 235, 225))
    d.text((6, 289), f"t={t:.2f}s [{kind}]  \"{lyric[:42 if len(kind) > 4 else 60]}\"", font=f, fill=(200, 200, 190))
    d.text((6, 304), f"primitive: {prim[:74]}", font=f, fill=(170, 190, 170))
    return cell

def main(mode='all'):
    os.makedirs(OUT, exist_ok=True)
    times = [m[0] for m in MOMENTS]
    results = {}; cells = {}
    strongest = 'C'
    for key in 'ABC':
        rng = (TEST_T0, TEST_T0 + TEST_DUR) if (key == strongest and mode in ('all', 'test')) else None
        lk, L, frames, rf = run(key, times if mode in ('all', 'sheet') else [], rng)
        results[key] = measure(lk, L, key)
        json.dump(L.log, open(os.path.join(OUT, f'statelog_{key}.json'), 'w'), indent=0)
        for t in frames: cells[(key, t)] = (lk, frames[t])
        if rf:
            fdir = os.path.join(OUT, 'frames'); os.makedirs(fdir, exist_ok=True)
            for f in os.listdir(fdir): os.remove(os.path.join(fdir, f))
            for i, im in enumerate(rf): im.save(os.path.join(fdir, f'{i:04d}.png'))
            mp4 = os.path.join(MUT, 'mutation-test.mp4')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(fdir, '%04d.png'),
                            '-ss', str(TEST_T0), '-t', str(TEST_DUR), '-i', os.path.join(ROOT, '.masters', '06.ogg'),
                            '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-threads', '1',
                            '-c:a', 'aac', '-b:a', '160k', '-shortest', mp4], check=True)
        print(key, json.dumps({k: v for k, v in results[key].items() if k != 'locations'}))
    if cells:
        prims = {'A': ['drop on the buck -> ink runs to the desk zone', 'refusal read from desk stain', 'hinge: drips fall on the coffin; ink drains to the sink'],
                 'B': ['punched row: from/offer/act holes', 'homeoscope pins lit = card matches', 'hinge: strip halts; clock keeps 03:15:38'],
                 'C': ['reflection law: holder lights next box', 'exposure fixes archive frames into the wall', 'hinge: press flash; board box stays blank']}
        sheet = Image.new('RGB', (480 * 3 + 40, (270 + 58) * 3 + 90), (10, 10, 10))
        d = ImageDraw.Draw(sheet)
        d.text((20, 14), '06 THE BUCK STOPS NOWHERE / mutation sheet  -  lead ALL:086 tableau x graft; FSM PAE:048; palindrome OUL:cercle-vicieux; regime Stigmergy',
               font=ImageFont.truetype(FONTB, 14), fill=(235, 235, 225))
        d.text((20, 36), 'rows = looks (grafted swarm), columns = the same 3 measured moments; one fixed camera (sha ' + CAMERA_SIG + '); every cell rendered by src/mutations.py',
               font=ImageFont.truetype(FONT, 11), fill=(180, 180, 170))
        for r, key in enumerate('ABC'):
            for c, (t, kind, lyr) in enumerate(MOMENTS):
                lk, im = cells[(key, t)]
                sheet.paste(label_cell(im, lk, t, kind, lyr, prims[key][c]), (20 + c * 480, 60 + r * (270 + 58)))
        for r, key in enumerate('ABC'):
            m = results[key]
            d.text((20, 60 + 3 * 328 + 4 + 0 * 14), '', fill=(0, 0, 0))
        y = 60 + 3 * 328 + 6
        txt = '   '.join(f"{k}: palindrome={results[k]['palindrome']} ({results[k]['n_locs']} locations, hinge @ {results[k]['hinge_index']})" for k in 'ABC')
        d.text((20, y), 'measured: ' + txt, font=ImageFont.truetype(FONT, 11), fill=(200, 220, 200))
        sheet.save(os.path.join(MUT, 'mutation-sheet.jpg'), quality=90)
    json.dump(results, open(os.path.join(MUT, 'invariant.json'), 'w'), indent=1)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'all')
