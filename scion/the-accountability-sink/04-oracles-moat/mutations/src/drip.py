"""LOOK D · THE DRIP WINDOW   (MESA:M1 x IOW:S026 Drip Music)  -- carries motif 10, the basement sink

Light is a liquid held behind the fixed glass. Four tanks share the window's
real geometry (volume <-> water line from the lancet masks, row by row):
  L  left lancet (then)    C  centre inside the ring (now)
  M  the moat ring         R  right lancet (after)
and below the sill, S, the basement sink.
A pixel of glass is lit iff it lies below its tank's water line. Glass never
moves; the water line is light changing.

Physics (explicit Euler, DT = 1/120 s):
  pump    S -> M, rate PUMP * dawn(t), stops when M is full (back-pressure)
  weirs   M -> L, C, R : Q = CW * h^1.5, h = head of M above its crest (weir law)
  drains  L, C, R -> S : Q = CD * sqrt(head) (Torricelli), quantised into drops
          of DROP px^2 that fall under gravity (900 px/s^2) into the sink
  ripple  the sink surface is a 1-D damped wave equation struck by each drop
  plug    after the moat the sink's plughole is open: Q = CP * sqrt(depth) leaves
          the system (the basement sink where responsibility drains)
  colour  every tank carries a dye mix (volume-weighted); water leaving a lancet
          carries half its glass colour. The light through each lancet is
          tinted by the water it holds: the barn's red reaches the grave.
MUTUALISM, literal: before the moat the circuit is closed (L,C,R -> S -> M ->
L,C,R). Every lancet's light is the others' drained water. Mass is conserved
exactly (measured).
THE MOAT: on 'defensible' the weirs to L and R are soldered shut; on 'moat' the
centre's drain is sealed and the plug is pulled. C and M fill and keep; L and R
drain through their sills into the sink and out of the system, water line
falling piece by piece.
"""
from __future__ import annotations
import functools
import numpy as np
from PIL import Image, ImageDraw
import glass as G
import score as S

DT = 1 / 120
T0 = -2.0
PUMP = 9000.0         # px^2 / s
CW = 140.0            # weir coefficient
CD = 58.0             # Torricelli drain coefficient (px^2/s per sqrt(px))
CP = 160.0            # plughole
DROP = 260.0          # px^2 of light per drop
GRAV = 900.0
CREST = 0.55          # weir crest at this fraction of M's height (from the sill)
SINK = (205, 755, 470, 534)    # x0, x1, rim y, floor y
REC = 1 / 24
SINK_SHOW = 0.35      # the sink drawing shows 0..35% of total water as rim height


@functools.lru_cache(maxsize=1)
def tanks():
    w = G.cut()
    m = w.inside
    ring = (w.region[w.label] == G.R['moat']) & m
    lan = w.lancet_px
    masks = dict(L=(lan == 0) & m, C=(lan == 1) & m & ~ring, M=ring, R=(lan == 2) & m)
    geo = {}
    for k, mk in masks.items():
        rows = mk.sum(1).astype(float)                  # pixels per row
        below = np.cumsum(rows[::-1])[::-1]             # volume below surface at row y (incl.)
        ys = np.nonzero(rows)[0]
        geo[k] = dict(mask=mk, below=below, top=ys.min(), bot=ys.max(), cap=float(rows.sum()))
    return geo


def surface(k, V):
    """water line y (px) for volume V in tank k: smallest y with below[y] <= V."""
    g = tanks()[k]
    if V <= 0:
        return g['bot'] + 1.0
    if V >= g['cap']:
        return float(g['top'])
    b = g['below']
    y = np.searchsorted(-b, -V)                         # below is non-increasing
    y = int(np.clip(y, g['top'], g['bot'] + 1))
    # sub-row interpolation
    lo = b[y] if y <= g['bot'] else 0.0
    hi = b[y - 1] if y - 1 >= 0 else lo
    frac = (V - lo) / max(hi - lo, 1e-9)
    return float(y - np.clip(frac, 0, 1))


@functools.lru_cache(maxsize=1)
def glass_mean():
    w = G.cut()
    out = {}
    for k, g in tanks().items():
        out[k] = w.rgb[w.label[g['mask'] & ~w.lead]].mean(0)
    return out


@functools.lru_cache(maxsize=1)
def simulate():
    geo = tanks()
    ev = S.EV
    gm = glass_mean()
    w = G.cut()
    V = dict(L=0.0, C=0.0, M=0.0, R=0.0)
    cap = {k: geo[k]['cap'] for k in V}
    V0 = 0.86 * sum(cap.values())
    VS = V0
    VS_CAP = V0 * 1.08
    gone = 0.0
    col = {k: np.array([0.9, 0.9, 0.85]) for k in ('L', 'C', 'M', 'R', 'S')}
    acc = dict(L=0.0, C=0.0, R=0.0)
    drops = []
    rng = np.random.default_rng(26)
    nx = SINK[1] - SINK[0]
    wave = np.zeros(nx); wv = np.zeros(nx)
    lanx = {k: (G.LANCETS[i][0], G.LANCETS[i][1]) for i, k in enumerate(('L', 'C', 'R'))}
    rec = dict(t=[], V=[], VS=[], gone=[], col=[], wave=[])
    pending = []                                    # (t_hit, x) ripple impulses
    mass_err = 0.0
    next_rec = T0
    t = T0
    n = int((S.END + 0.6 - T0) / DT)
    ring_top = geo['M']['top']; ring_bot = geo['M']['bot']
    crest_y = ring_bot - CREST * (ring_bot - ring_top)
    for it in range(n):
        t = T0 + it * DT
        dawn = S.smooth((t - ev['this0']) / 1.0)
        defended = t >= ev['defensible']
        moated = t >= ev['moat']
        # pump S -> M
        q_p = PUMP * dawn * min(1.0, VS / (0.15 * V0)) * DT
        q_p = min(q_p, VS, max(cap['M'] - V['M'], 0.0))
        # weirs M -> L, C, R
        yM = surface('M', V['M'])
        h = max(crest_y - yM, 0.0)
        targets = ['C'] if defended else ['L', 'C', 'R']
        q_w = {k: 0.0 for k in ('L', 'C', 'R')}
        for k in targets:
            room = cap[k] - V[k]
            q_w[k] = min(CW * h ** 1.5 * DT / len(targets) * 3 / 3, max(room, 0.0))
        tot_w = sum(q_w.values())
        if tot_w > V['M']:
            for k in q_w:
                q_w[k] *= V['M'] / tot_w
        # drains L, C, R -> S
        q_d = {}
        for k in ('L', 'C', 'R'):
            head = max(G.SILL - surface(k, V[k]), 0.0)
            c = CD
            if k == 'L' and ev['this_night'] <= t < ev['thee']:
                c = CD * 9                        # 'this night thy soul shall be required': the sill cracks
            if k == 'C' and moated:
                c = 0.0                            # the centre is sealed
            q_d[k] = min(c * np.sqrt(head) * DT, V[k])
        q_plug = min(CP * np.sqrt(max(VS, 0.0) / VS_CAP * 60) * DT, VS) if moated else 0.0
        # colours (volume-weighted mixing)
        def mix(k, vin, cin):
            if vin <= 0:
                return
            col[k] = (col[k] * V_[k] + cin * vin) / (V_[k] + vin)
        V_ = dict(V); V_['S'] = VS
        mix('M', q_p, col['S'])
        for k in q_w:
            mix(k, q_w[k], col['M'])
        for k in q_d:
            mix('S', q_d[k], 0.5 * col[k] + 0.5 * gm[k] / gm[k].max())
        # update volumes
        V['M'] += q_p - sum(q_w.values())
        for k in ('L', 'C', 'R'):
            V[k] += q_w[k] - q_d[k]
        VS += sum(q_d.values()) - q_p - q_plug
        gone += q_plug
        mass_err = max(mass_err, abs(sum(V.values()) + VS + gone - V0))
        # drops: quantise each drain
        for k in ('L', 'C', 'R'):
            acc[k] += q_d[k]
            while acc[k] >= DROP:
                acc[k] -= DROP
                xc, hw = lanx[k]
                x = float(xc + rng.uniform(-0.8, 0.8) * hw)
                yy = G.SILL - 4
                lab = w.label[yy, int(x)]
                c = w.rgb[lab] if lab > 0 else gm[k]
                level = SINK[3] - (SINK[3] - SINK[2]) * min(VS / (SINK_SHOW * VS_CAP), 1)
                fall = np.sqrt(2 * max(level - G.SILL, 1) / GRAV)
                drops.append((t, x, c * (0.6 + 0.4 * col[k] / col[k].max()), t + fall))
                pending.append((t + fall, x))
        # ripples: damped 1-D wave on the sink surface
        while pending and pending[0][0] <= t:
            _, x = pending.pop(0)
            i = int(np.clip(x - SINK[0], 2, nx - 3))
            wv[i - 2:i + 3] -= np.array([0.5, 1.0, 1.6, 1.0, 0.5]) * 9
        lap = np.roll(wave, 1) + np.roll(wave, -1) - 2 * wave
        lap[0] = lap[-1] = 0
        wv += DT * (6000.0 * lap - 2.4 * wv)
        wave += DT * wv
        if t >= next_rec:
            next_rec += REC
            rec['t'].append(t); rec['V'].append(dict(V)); rec['VS'].append(VS); rec['gone'].append(gone)
            rec['col'].append({k: v.copy() for k, v in col.items()}); rec['wave'].append(wave.astype(np.float32).copy())
    return dict(rec=rec, drops=drops, mass_err=mass_err, V0=V0, VS_CAP=VS_CAP, crest_y=crest_y)


def state(t):
    s = simulate()
    r = s['rec']
    i = int(np.clip(np.searchsorted(r['t'], t), 0, len(r['t']) - 1))
    return r['V'][i], r['VS'][i], r['col'][i], r['wave'][i]


@functools.lru_cache(maxsize=1)
def _yy():
    return np.mgrid[0:G.H, 0:G.W][0].astype(np.float32)


def frame(t):
    w = G.cut()
    geo = tanks()
    s = simulate()
    V, VS, col, wave = state(t)
    yy = _yy()
    lit = np.zeros((G.H, G.W), np.float32)
    tint = np.ones((G.H, G.W, 3), np.float32)
    for k, g in geo.items():
        ys = surface(k, V[k])
        mk = g['mask']
        below = np.clip((yy - ys) / 1.5, 0, 1)
        men = np.exp(-((yy - ys) / 1.6) ** 2) * 0.9 * (V[k] > 1)
        lit = np.where(mk, 0.035 + 0.965 * below + men, lit)
        c = col[k] / max(col[k].max(), 1e-6)
        tint[mk] = 0.6 + 0.4 * c
    g = S.pose_gain(t)
    E = S.emission(g, lit_px=lit) * tint
    E[w.lead | ~w.inside] = 0
    if t >= S.END:
        E[:] = 0
    img = S.compose(E)
    # the sink (section view), its water, drops in flight
    fl = Image.new('RGB', (G.W * 2, G.H * 2), (0, 0, 0))
    d = ImageDraw.Draw(fl)
    x0, x1, rim, bot = SINK
    frac = min(VS / (SINK_SHOW * s['VS_CAP']), 1.0)       # section view, depth scaled
    level = bot - (bot - rim) * frac
    d.rectangle([x0 * 2 - 8, rim * 2, x0 * 2, bot * 2 + 8], fill=(60, 56, 50))
    d.rectangle([x1 * 2, rim * 2, x1 * 2 + 8, bot * 2 + 8], fill=(60, 56, 50))
    d.rectangle([x0 * 2 - 8, bot * 2, x1 * 2 + 8, bot * 2 + 8], fill=(60, 56, 50))
    if t >= S.EV['moat']:
        cxp = (x0 + x1)
        d.ellipse([cxp - 14, bot * 2 - 3, cxp + 14, bot * 2 + 5], fill=(5, 5, 5))
    sc = col['S'] / max(col['S'].max(), 1e-6)
    wc = tuple(int(v) for v in np.clip(sc * 150 * (0.35 + 0.65 * (t < S.END)), 0, 255))
    if frac > 0.002:
        pts = [(x0 * 2 + 2 * i, (level + wave[i] * 0.03) * 2) for i in range(0, len(wave), 2)]
        poly = pts + [(x1 * 2, bot * 2), (x0 * 2, bot * 2)]
        d.polygon(poly, fill=wc)
        d.line(pts, fill=tuple(min(255, int(v * 1.6) + 30) for v in wc), width=2)
    for te, x, c, th in s['drops']:
        if te <= t < th:
            y = G.SILL + 0.5 * GRAV * (t - te) ** 2
            cc = tuple(int(v) for v in np.clip(np.asarray(c) * 255 * 1.2, 0, 255))
            v = GRAV * (t - te)
            L = max(4, min(16, v / 50))
            d.ellipse([x * 2 - 9, (y - L) * 2 - 6, x * 2 + 9, y * 2 + 9], fill=tuple(v // 3 for v in cc))
            d.ellipse([x * 2 - 5, (y - L) * 2, x * 2 + 5, y * 2 + 5], fill=cc)
    fl = np.asarray(fl.resize((G.W, G.H), Image.LANCZOS)).astype(np.float32) / 255
    m = fl.max(-1, keepdims=True) > 0.01
    img = np.where(m, np.clip(fl + 0.15 * img, 0, 1), img)
    return img
