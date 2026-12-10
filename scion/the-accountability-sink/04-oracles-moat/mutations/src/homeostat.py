"""LOOK H · THE ULTRASTABLE WINDOW   (MESA:M1 x IOW:S111 Homeostat)

Three Ashby-style units, one per lancet of the fixed window, plus the trough:
  U0 then  (left lancet: barn)       own gain a=+0.08 (alone, a needle drifts)
  U1 now   (centre, inside the ring) a=+0.08
  U2 after (right lancet: grave)     a=+0.08
  the moat ring = the shared WATER TROUGH. In this model the trough is what
  damps a needle: every unit dipped in it gets -DAMP on its diagonal.

dx_i/dt = ( (a - DAMP*g_i) x_i + sum_j w_ij f_j x_j + d_i(t) ) / TAU,
x clipped to the trough walls +-WALL; g_i = 1 while unit i is dipped in the
trough; f_j = unbroken glass fraction of unit j (units couple THROUGH their
light, so broken glass weakens coupling).

Ultrastability: when |x_i| > 1 (essential variable out of bounds) for DWELL s,
unit i's uniselector steps on the next beat to the next of 25 positions; its
input weights become that row of a fixed random table (seed 1948). The
contact it leaves burns out: ceil(n/25) of its pieces go dark, top-down, one
per 0.12 s. Commissioning (t < 0) is free.

MUTUALISM, literal: no unit can damp itself; each is held in bounds only by
the shared water and by the others' (light-weighted) coupling. About 7 table
draws in 10 give a stable triple (Monte Carlo, measured).
THE MOAT: on 'defensible' U1's switch goes to manual (its inputs cut); on
'moat' the trough is drained from under U0 and U2 (g=0) and U1 keeps it.
{U0,U2} then has trace 2a = +0.16 > 0: no uniselector position can ever
stabilise it (structural). It hunts until its glass is gone.
"""
from __future__ import annotations
import functools
import numpy as np
from PIL import Image, ImageDraw
import glass as G
import score as S

A_GAIN = 0.08
DAMP = 0.50
S_W = 0.8            # uniselector weights uniform in [-S_W, S_W]
TAU = 0.40
WALL = 1.25
DWELL = 1.4          # s out of bounds before the relay lets the uniselector step
POS = 25             # uniselector positions (Ashby's had 25)
DT = 1 / 120
T0 = -25.0           # commissioning: the machine settles before the master starts
TABLE_SEED = 1948


def unit_of():
    """piece -> unit id (0..3)."""
    w = G.cut()
    u = np.full(w.n + 1, -1)
    u[w.lancet == 0] = 0
    u[w.lancet == 1] = 1
    u[w.lancet == 2] = 2
    u[w.region == G.R['moat']] = 3
    u[0] = -1
    return u


@functools.lru_cache(maxsize=1)
def break_order():
    """order in which each unit gives up its pieces: from the apex down
    (the light leaves the top of a lancet first), ties by x."""
    w = G.cut()
    u = unit_of()
    out = {}
    for k in range(3):
        idx = np.nonzero(u == k)[0]
        # the icon keeps its figure longest: figure/face/halo pieces go last
        fig = np.isin(w.region[idx], [G.R[r] for r in ('face', 'halo', 'eyew', 'iris', 'robe', 'tibeb', 'sleeve', 'hand', 'jar', 'flame')]) | (w.bits[idx] > 0)
        out[k] = list(idx[np.lexsort((w.cx[idx], w.cy[idx], fig))])
    return out


@functools.lru_cache(maxsize=1)
def simulate():
    rng = np.random.default_rng(TABLE_SEED)
    table = rng.uniform(-S_W, S_W, (3, POS, 3))
    noise_rng = np.random.default_rng(7)
    u = unit_of()
    n_units = np.array([(u == k).sum() for k in range(3)])
    order = break_order()
    pos = np.zeros(3, int)
    W = np.array([table[i, 0] for i in range(3)])
    x = np.array([0.3, -0.2, 0.1])
    g = np.ones(3)
    out_since = np.full(3, np.inf)
    broken = np.zeros(3, int)
    manual1 = severed = strike_done = False
    ev = S.EV
    beats = S.BEATS
    bi = 0
    steps, breaks = [], []
    rec = dict(t=[], x=[], pos=[], W=[], f=[], g=[])
    ou = np.zeros(3)
    relax = sorted(list(S.RELAX) + list(S.SAVED))
    ri = 0
    nsteps = int((S.END + 0.5 - T0) / DT)
    for it in range(nsteps):
        t = T0 + it * DT
        if not manual1 and t >= ev['defensible']:
            manual1 = True
            W[1] = 0                                  # U1 listens to no one
        if not severed and t >= ev['moat']:
            severed = True
            g[[0, 2]] = 0                             # the trough drains from under U0, U2
            W[0, 1] = W[2, 1] = 0                     # and U1 no longer feeds them
        f = 1 - broken / np.maximum(n_units, 1)
        A = W * f[None, :]
        np.fill_diagonal(A, A_GAIN - DAMP * g)
        ou += (-ou / 2.0) * DT + 0.05 * np.sqrt(DT) * noise_rng.normal(size=3)
        x = x + DT * (A @ x + ou) / TAU
        if not strike_done and t >= ev['this_night']:
            strike_done = True
            W[0] = -W[0]                              # the operator reverses U0's commutator
            x[0] = WALL                               # and throws its needle
        while ri < len(relax) and t >= relax[ri]:
            k = ri % 3
            x[k] += 0.9 * np.sign(x[k] + 1e-9)        # 'Everybody relax' / 'saved' knock a needle
            ri += 1
        x = np.clip(x, -WALL, WALL)
        out = np.abs(x) > 1.0
        out_since = np.where(out, np.minimum(out_since, t), np.inf)
        on_beat = False
        while bi < len(beats) and beats[bi] <= t:
            bi += 1
            on_beat = True
        if t < 0:
            on_beat = (it % int(0.42 / DT) == 0)
        if on_beat:
            for k in range(3):
                if k == 1 and manual1:
                    continue                          # a manual unit does not search
                if out[k] and t - out_since[k] >= DWELL:
                    pos[k] = (pos[k] + 1) % POS
                    row = table[k, pos[k]].copy()
                    row[k] = 0
                    if severed:
                        row[1] = 0
                    W[k] = row
                    out_since[k] = t
                    steps.append((t, k, int(pos[k])))
                    if t >= 0:
                        per = int(np.ceil(n_units[k] / POS))
                        for q in range(per):
                            if broken[k] < n_units[k]:
                                breaks.append((t + 0.12 * q, k, int(order[k][broken[k]])))
                                broken[k] += 1
        if it % 2 == 0:
            for kk, vv in (('t', t), ('x', x.copy()), ('pos', pos.copy()), ('W', W.copy()), ('f', f.copy()), ('g', g.copy())):
                rec[kk].append(vv)
    bt = np.full(G.cut().n + 1, np.inf)
    for t_, k, i in breaks:
        bt[i] = t_
    out = {k: np.array(v) for k, v in rec.items()}
    out.update(steps=steps, breaks=breaks, break_t=bt)
    return out


def state(t):
    s = simulate()
    i = int(np.clip(np.searchsorted(s['t'], t), 0, len(s['t']) - 1))
    return s['x'][i], s['pos'][i], s['W'][i], s['f'][i], s['g'][i]


def gains(t):
    w = G.cut()
    s = simulate()
    u = unit_of()
    x, pos, W, f, gg = state(t)
    dev = np.minimum(np.abs(x), WALL) / WALL
    lev = 1.0 - 0.80 * dev ** 2                       # needle centred = full light
    dawn = np.ones(3)
    for k, ev in zip((0, 1, 2), (S.EV['this0'], S.EV['song'], S.EV['youtube'])):
        dawn[k] = 0.12 + 0.88 * S.smooth((t - ev) / 0.6)
    g = np.zeros(w.n + 1)
    m = (u >= 0) & (u < 3)
    g[m] = (lev * dawn)[u[m]]
    # the trough (moat ring): its water glows for every unit still dipped in it
    ring = u == 3
    held = S.smooth((t - S.EV['defensible']) / (S.EV['moat'] - S.EV['defensible']))
    g[ring] = dawn[1] * (0.75 + 0.45 * held)
    # colour is the event: the needle's side tints the light (warm + / cool -)
    tint = np.ones((w.n + 1, 3))
    xs = np.zeros(w.n + 1)
    xs[m] = np.clip(x, -1, 1)[u[m]]
    tint[:, 0] += 0.25 * xs
    tint[:, 2] -= 0.25 * xs
    g *= S.pose_gain(t)
    since = t - s['break_t']
    g[(since >= 0) & (since < 0.09)] = 1.6
    g[since >= 0.09] = 0.012
    if t >= S.END:
        g[:] = 0
    return g, tint


def floor_layer(t):
    """the machine on the sill: three needle units under their lancets, their
    uniselector studs, the shared water trough beneath them, and the coupling
    wires (brightness = |w f|)."""
    x, pos, W, f, gg = state(t)
    SS = 2
    oy = 434
    im = Image.new('RGB', (G.W * SS, (G.H - oy) * SS), (0, 0, 0))
    d = ImageDraw.Draw(im)
    X = [290, 480, 670]
    cols = [(120, 160, 240), (245, 205, 130), (180, 130, 240)]
    Y = 494                       # needle pivots
    P = lambda px, py: (px * SS, (py - oy) * SS)
    # the trough: one channel of water under all three; after the moat only U1's stretch holds water
    for k in range(3):
        x0, x1 = X[k] - 80, X[k] + 80
        if k == 0:
            x1 = X[1] - 96
        if k == 2:
            x0 = X[1] + 96
        if k == 1:
            x0, x1 = X[1] - 96, X[1] + 96
        water = gg[k] > 0.5
        d.rectangle([*P(x0, 520), *P(x1, 532)], fill=(26, 120, 128) if water else (22, 20, 18),
                    outline=(70, 66, 60))
    # coupling wires (above the trough)
    for i in range(3):
        for j in range(3):
            if i == j:
                continue
            a = abs(W[i, j] * f[j])
            if a < 0.02:
                continue
            c = tuple(int(v * min(a / S_W, 1)) for v in (235, 200, 140))
            yb = 452 + 4 * (i + 2 * j)
            d.line([P(X[j] + 6 * (i - j), Y), P(X[j] + 6 * (i - j), yb), P(X[i] + 6 * (j - i), yb), P(X[i] + 6 * (j - i), Y)], fill=c, width=2)
    for k in range(3):
        cx, cy = P(X[k], Y)
        r = 26 * SS
        d.pieslice([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=(14, 30, 34), outline=(70, 66, 60))
        for a in np.deg2rad(270 + np.array([-40, 40])):
            d.line([cx, cy, cx + r * np.cos(a), cy + r * np.sin(a)], fill=(120, 44, 32), width=2)
        ang = np.deg2rad(270 + 40 * x[k])
        hot = abs(x[k]) > 1
        d.line([cx, cy, cx + r * np.cos(ang), cy + r * np.sin(ang)], fill=(255, 90, 60) if hot else cols[k], width=5)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(150, 140, 120))
        # 25 uniselector studs in an arc round the needle; the wiper's stud lit
        for p in range(POS):
            a = np.deg2rad(195 + 150 * p / (POS - 1))
            rr = r + 14
            sx, sy = cx + rr * np.cos(a), cy + rr * np.sin(a)
            on = p == pos[k]
            d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 215, 120) if on else (84, 72, 48))
    im = im.resize((G.W, G.H - oy), Image.LANCZOS)
    full = np.zeros((G.H, G.W, 3), np.float32)
    full[oy:] = np.asarray(im).astype(np.float32) / 255
    return full


def frame(t):
    g, tint = gains(t)
    E = S.emission(g, tint=tint)
    return S.compose(E, floor=floor_layer(t))
