"""SHADOW PUPPETS. Puppet cutter + hinge engineer + gesture animator (PAE:002).

Every puppet is a set of rigid cut pieces joined by PINS. A pose is a dict of
joint angles (degrees). Angles are clamped to joint limits; limbs are drawn
from forward kinematics with a pin disc at every joint, so a limb can never
detach (structural). The stance foot is pinned to a CONTACT PLANE (sill,
floor) so the point of support never drifts (structural).

Animation is an EXPOSURE SHEET: keyframes in master seconds, sampled at
12 fps (Reiniger's cadence), so a puppet moves on twos while the 24 fps film
runs on. Output: float mask (H,W) in [0,1], antialiased at 2x.
"""
from __future__ import annotations
import numpy as np
from PIL import Image, ImageDraw

W, H = 960, 540
SS = 2
FPS_PUPPET = 12.0

LIMITS = {  # degrees; 0 = limb hanging straight down, + = forward
    'neck': (-35, 40), 'spine': (-30, 45),
    'sh_n': (-80, 175), 'el_n': (0, 150), 'wr_n': (-60, 60),
    'sh_f': (-80, 175), 'el_f': (0, 150), 'wr_f': (-60, 60),
    'hip_n': (-60, 110), 'kn_n': (-150, 0), 'an_n': (-30, 40),
    'hip_f': (-60, 110), 'kn_f': (-150, 0), 'an_f': (-30, 40),
}
REST = {k: 0.0 for k in LIMITS}


def _rot(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s], [s, c]])


def _seg(draw, p0, p1, w0, w1, v):
    d = p1 - p0
    L = np.hypot(*d) + 1e-9
    n = np.array([-d[1], d[0]]) / L
    pts = [p0 + n * w0 / 2, p1 + n * w1 / 2, p1 - n * w1 / 2, p0 - n * w0 / 2]
    draw.polygon([tuple(p) for p in pts], fill=v)
    for p, w in ((p0, w0), (p1, w1)):          # pin disc: limbs cannot detach
        r = w / 2
        draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=v)


def _hand(draw, p, ang, s, v, fist=False):
    """palm + separate thumb + fingers (thumb readable in grasp poses)."""
    R = _rot(ang)
    def T(x, y):
        q = p + s * (R @ np.array([x, y]))
        return tuple(q)
    draw.polygon([T(-3, 0), T(3, 0), T(4, 7), T(-3, 8)], fill=v)
    draw.polygon([T(2, 1), T(7, 2), T(8, 4), T(3, 4)], fill=v)            # thumb, splayed
    if not fist:
        for k, dx in enumerate((-2.5, -0.5, 1.5)):
            draw.polygon([T(dx - 0.8, 7), T(dx + 0.8, 7), T(dx + 0.6, 13 - k), T(dx - 0.6, 13 - k)], fill=v)


class Human:
    """Reiniger-style profile figure. kind: 'poor' (cap, plate) or 'rich' (tall hat, coat)."""

    def __init__(self, kind='poor', scale=1.0):
        self.kind, self.s = kind, scale

    def joints(self, pose, face=1):
        s, f = self.s, face
        P = {k: np.radians(np.clip(pose.get(k, 0.0), *LIMITS[k])) for k in LIMITS}
        def dirv(a):  # angle 0 = down; + = forward (towards face)
            return np.array([f * np.sin(a), np.cos(a)])
        J = {'hip': np.zeros(2)}
        sp = P['spine']
        J['neck'] = J['hip'] + s * 46 * np.array([f * np.sin(sp), -np.cos(sp)])
        J['sh'] = J['hip'] + s * 40 * np.array([f * np.sin(sp), -np.cos(sp)])
        for side in ('n', 'f'):
            a1 = P['sh_' + side] + sp * 0.5
            J['el_' + side] = J['sh'] + s * 21 * dirv(a1)
            a2 = a1 + P['el_' + side]
            J['wr_' + side] = J['el_' + side] + s * 19 * dirv(a2)
            J['wa_' + side] = a2 + P['wr_' + side]
            h1 = P['hip_' + side]
            J['kn_' + side] = J['hip'] + s * 26 * dirv(h1)
            h2 = h1 + P['kn_' + side]
            J['an_' + side] = J['kn_' + side] + s * 26 * dirv(h2)
            J['fa_' + side] = h2 + P['an_' + side]
            J['toe_' + side] = J['an_' + side] + s * 11 * np.array([f * np.cos(J['fa_' + side] - h2 * 0 + 0.0) * 1, 0.0])
        J['_P'] = P
        return J

    def draw(self, draw, pose, x, contact_y, face=1, v=255, k=SS, extra=None):
        J = self.joints(pose, face)
        low = max(J['an_n'][1], J['an_f'][1]) + 3 * self.s
        off = np.array([x, contact_y - low])
        def Q(p):
            return (p + off) * k
        s, f = self.s * k, face
        P = J['_P']
        sp = P['spine']
        # far limbs first
        for side in ('f', 'n'):
            _seg(draw, Q(J['hip']), Q(J['kn_' + side]), 15 * s, 11 * s, v)
            _seg(draw, Q(J['kn_' + side]), Q(J['an_' + side]), 11 * s, 8 * s, v)
            a = Q(J['an_' + side])
            draw.polygon([tuple(a + np.array([-3 * f, -2]) * s), tuple(a + np.array([12 * f, 1]) * s),
                          tuple(a + np.array([12 * f, 3]) * s), tuple(a + np.array([-3 * f, 3]) * s)], fill=v)
            if side == 'f':
                self._arm(draw, J, 'f', Q, s, f, v, extra)
        # torso (coat), Reiniger flair: tail and buttons cut as negative space
        hip, nk = Q(J['hip']), Q(J['neck'])
        R = _rot(f * sp)
        def T(px, py):
            return tuple(hip + s * (R @ np.array([f * px, py])))
        if self.kind == 'rich':
            coat = [T(-16, 16), T(16, 16), T(13, -40), T(-11, -47), T(-17, -20)]
            tail = [T(-15, 6), T(-28, 32), T(-6, 24)]
        else:
            coat = [T(-14, 8), T(14, 8), T(11, -40), T(-9, -46), T(-14, -20)]
            tail = [T(-13, 4), T(-20, 18), T(-3, 12)]
        draw.polygon(coat, fill=v); draw.polygon(tail, fill=v)
        # head in profile (nose, chin) + hat
        a = P['neck'] + sp
        R2 = _rot(f * a)
        def U(px, py):
            return tuple(nk + 1.3 * s * (R2 @ np.array([f * px, py])))
        draw.polygon([U(-3, 0), U(4, 0), U(5, -4), U(9, -9), U(8, -11), U(11, -14), U(6, -16),
                      U(6, -21), U(0, -24), U(-7, -21), U(-8, -12), U(-6, -4)], fill=v)
        if self.kind == 'rich':
            draw.polygon([U(-11, -20), U(9, -20), U(9, -22), U(5, -22), U(5, -38), U(-7, -38), U(-7, -22), U(-11, -22)], fill=v)
        else:
            draw.polygon([U(-9, -20), U(-6, -26), U(3, -27), U(8, -23), U(13, -21), U(8, -19)], fill=v)
        self._arm(draw, J, 'n', Q, s, f, v, extra)
        return J, off

    def _arm(self, draw, J, side, Q, s, f, v, extra):
        _seg(draw, Q(J['sh']), Q(J['el_' + side]), 11 * s, 9 * s, v)
        _seg(draw, Q(J['el_' + side]), Q(J['wr_' + side]), 9 * s, 6.5 * s, v)
        wa = J['wa_' + side]
        ang = -f * wa if f > 0 else -f * wa
        # hand frame: x across palm, y along the forearm direction
        d = np.array([f * np.sin(wa), np.cos(wa)])
        ang = np.arctan2(d[1], d[0]) - np.pi / 2
        _hand(draw, Q(J['wr_' + side]), ang, s * 1.35, v)
        if extra and extra.get('plate') == side:   # the empty plate, held flat
            w = Q(J['wr_' + side]) + np.array(d) * 10 * s
            r = 10 * s
            draw.ellipse([w[0] - r, w[1] - 2.2 * s, w[0] + r, w[1] + 2.2 * s], fill=v)
            draw.ellipse([w[0] - 4 * s, w[1] - 1 * s, w[0] + 4 * s, w[1] + 3.5 * s], fill=v)


def hand_of_god(draw, tip, ang_deg, s=1.0, v=255, k=SS):
    """A descending hand with sleeve cloud; index finger points (+ thumb)."""
    R = _rot(np.radians(ang_deg))
    tip = np.array(tip, float)
    def T(x, y):
        return tuple((tip + s * (R @ np.array([x, y]))) * k)
    # sleeve cloud and forearm from above (short: the hand carries the gesture)
    draw.polygon([T(-11, -96), T(11, -96), T(12, -58), T(-12, -58)], fill=v)
    for cx, cy, r in ((-14, -96, 13), (3, -104, 15), (17, -93, 11), (-2, -88, 10)):
        q = T(cx, cy)
        draw.ellipse([q[0] - r * s * k, q[1] - r * s * k, q[0] + r * s * k, q[1] + r * s * k], fill=v)
    draw.polygon([T(-15, -62), T(15, -62), T(15, -56), T(-15, -56)], fill=v)                         # cuff
    draw.polygon([T(-12, -58), T(12, -58), T(13, -38), T(7, -28), T(-9, -28), T(-14, -38)], fill=v)  # palm
    draw.polygon([T(-1, -30), T(5, -30), T(4, -2), T(2, 0), T(0, -2)], fill=v)                        # index, long
    draw.polygon([T(11, -50), T(24, -46), T(28, -40), T(25, -37), T(12, -40)], fill=v)               # thumb, splayed
    for cx, cy in ((-9, -27), (-4.5, -25), (-0.5, -24)):                                              # curled fingers
        q = T(cx, cy)
        draw.ellipse([q[0] - 3.2 * s * k, q[1] - 3.2 * s * k, q[0] + 3.2 * s * k, q[1] + 3.2 * s * k], fill=v)


def lerp_pose(a, b, u):
    u = 0.5 - 0.5 * np.cos(np.pi * np.clip(u, 0, 1))      # ease
    keys = set(a) | set(b)
    return {k: (1 - u) * a.get(k, 0.0) + u * b.get(k, 0.0) for k in keys}


def sample(sheet, t):
    """exposure sheet: list of (t, dict(pose=..., x=..., y=..., face=..., vis=...)); sampled at 12 fps."""
    t = np.floor(t * FPS_PUPPET) / FPS_PUPPET
    if t <= sheet[0][0]:
        return sheet[0][1]
    for (t0, a), (t1, b) in zip(sheet, sheet[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            out = dict(a)
            out['pose'] = lerp_pose(a['pose'], b['pose'], u)
            uu = 0.5 - 0.5 * np.cos(np.pi * u)
            for key in ('x', 'y', 'ang', 'tipx', 'tipy'):
                if key in a and key in b:
                    out[key] = (1 - uu) * a[key] + uu * b[key]
            return out
    return sheet[-1][1]


def new_canvas():
    im = Image.new('L', (W * SS, H * SS), 0)
    return im, ImageDraw.Draw(im)


def finish(im):
    return np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255.0
