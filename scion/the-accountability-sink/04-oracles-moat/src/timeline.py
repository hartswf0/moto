"""THE LIGHT TIMELINE (MESA:M1 light designer) and the EXPOSURE SHEETS
(PAE:002 gesture animator). Every event is an ASR word onset from
../../src/asr.json or a beat from ../../src/beatgrids.json. Nothing is
hand-timed except offsets written next to the word they follow.

light(t) -> per-piece gain (N+1,), before the puppets are coupled in.
"""
from __future__ import annotations
import functools
import json
from pathlib import Path
import numpy as np
import glass as G
import puppets as P

ROOT = Path(__file__).resolve().parents[2]
ASR = json.loads((ROOT / 'src' / 'asr.json').read_text())['04']
BEATS = np.array(json.loads((ROOT / 'src' / 'beatgrids.json').read_text())['04']['beat_times'])
CUES = json.loads((ROOT / 'cues.json').read_text())['04']['lines']
END = 206.286
LAST_AUDIBLE = 204.428


def word(w, near):
    best = None
    for line in ASR:
        for ww, a, b in line['words']:
            if ww.lower().strip('.,?!') == w.lower() and (best is None or abs(a - near) < abs(best - near)):
                best = a
    assert best is not None and abs(best - near) < 1.5, (w, near, best)
    return float(best)


def lyric_at(t):
    cur = None
    for l in CUES:
        if l['t0'] <= t + 1e-6:
            cur = l
    return cur


EV = dict(
    this0=word('This', 0.86), song=word('song', 2.02), youtube=word('YouTube', 3.82),
    bigger=word('bigger', 23.7), this_night=word('this', 27.56), night=word('night', 27.74),
    soul=word('soul', 28.26), required=word('required', 29.2), thee=word('thee', 29.92),
    relax_barn=word('Everybody', 38.16), oracle=word('oracle', 59.28), youth=word('youth', 66.56),
    kingdom=word('kingdom', 143.0), defensible=word('defensible', 144.16), moat=word('mode', 145.12),
    relax_grave=word('Everybody', 145.84), grave=word('This', 146.96), relax_save=word('Everybody', 147.92),
    save=word('save', 149.48), little=word('Just', 191.86), railroads=word('Not', 184.7), priced=word('priced', 196.7), last=LAST_AUDIBLE,
)
SAVED = [word('saved', x) for x in (150.44, 152.06, 153.54, 155.7)]

# the three measured moments (same for every look)
MOMENTS = [
    dict(key='M1', t=round(EV['soul'] + 0.34, 2), name='the struck light',
         src="ASR 'soul' 28.26 s +0.34", lyric='("...this night thy soul shall be required of thee!")'),
    dict(key='M2', t=round(EV['moat'] + 0.22, 2), name='the moat (defining)',
         src="ASR 'moat' 145.12 s +0.22", lyric='"And whether the kingdom of God had a defensible economic moat."'),
    dict(key='M3', t=round(EV['priced'] + 2.8, 2), name='the last light',
         src="ASR 'priced' 196.70 s +2.8 (solo piano)", lyric='"...by how reasonably priced..." [piano trails]'),
]
MOTION = (141.30, 12.0)    # defining passage window: 141.30-153.30 s


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


@functools.lru_cache(maxsize=1)
def schedule():
    """Static per-piece schedules: break times, moat flood times, struck deaths."""
    w = G.cut()
    n = w.n
    rng = np.random.default_rng(G.SEED + 1)
    idx = np.arange(1, n + 1)
    reg = w.region
    # moat stones flood from the bottom, two fronts meeting at the apex
    moat_t = np.full(n + 1, np.inf)
    mo = idx[reg[idx] == G.R['moat']]
    ang = np.arctan2(w.cx[mo] - 480.0, w.cy[mo] - 230.0)        # 0 = straight down
    frac = np.abs(ang) / np.pi
    moat_t[mo] = EV['defensible'] + (EV['moat'] - EV['defensible']) * frac
    # struck: left lancet dies bottom-up between 'night' and 'thee'
    struck_t = np.full(n + 1, np.inf)
    le = idx[w.lancet[idx] == 0]
    order = le[np.argsort(-w.cy[le] + rng.uniform(0, 40, len(le)))]
    struck_t[order] = np.linspace(EV['night'], EV['thee'], len(order))
    # the breaking: outside first, the icon last, the eyes on the last sound
    core = idx[np.isin(reg[idx], [G.R['eyew'], G.R['iris']])]
    rest = idx[~np.isin(idx, core) & (reg[idx] != G.R['moat'])]   # moat stones are already dead
    pri = np.where(w.lancet[rest] == 1, 1000.0, 0.0)
    pri += np.where(reg[rest] == G.R['moat'], -800.0, 0.0)
    fig = np.isin(reg[rest], [G.R['face'], G.R['halo'], G.R['robe'], G.R['sleeve'], G.R['hand'], G.R['jar'],
                               G.R['tibeb'], G.R['flame']])
    pri += np.where(fig, 600.0, 0.0)
    pri += -np.hypot(w.cx[rest] - 480, w.cy[rest] - 200) + rng.uniform(0, 60, len(rest))
    order = rest[np.argsort(pri)]
    nfig = int(fig.sum())
    break_t = np.full(n + 1, np.inf)
    # one move per beat, three pieces at most per move (MESA:M1 section 6:
    # 'let two or three pieces carry each move'). Everything but the icon
    # first, the icon last, so the figure is still there for the piano.
    beats = BEATS[(BEATS >= EV['relax_save']) & (BEATS < EV['last'] - 0.6)]
    per = int(np.ceil(len(order) / len(beats)))
    for j, p in enumerate(order):
        b, k = divmod(j, per)
        break_t[p] = beats[b] + 0.07 * k
    icon_from = float(break_t[order[-nfig]])
    pers = [per]
    per = max(pers)
    for k, p in enumerate(core):
        break_t[p] = EV['last'] - 0.25 + 0.12 * k
    return dict(moat_t=moat_t, struck_t=struck_t, break_t=break_t, per_beat=per, pers=pers, icon_from=icon_from)


def pose_weights(t):
    hoard, torch, give = 1.0, 0.0, 0.0
    u = smooth((t - EV['oracle']) / 0.3) * (1 - smooth((t - EV['youth']) / 0.3))
    torch = u; hoard = 1 - u
    lure = smooth((t - EV['kingdom']) / 0.9) * (1 - smooth((t - EV['defensible']) / 0.35))
    give = 0.75 * lure
    hoard = max(hoard - 0.6 * lure, 0.0)
    return {G.POSE_HOARD: hoard, G.POSE_TORCH: torch, G.POSE_GIVE: give}


def sun(t):
    """backlight field over the window and over time: dawn -> struck -> last light."""
    sx = 215 + 530 * (t / END)
    sy = 150 - 60 * np.sin(np.pi * t / END)
    level = 0.25 + 0.75 * smooth((t - EV['this0']) / 3.0)
    level *= 1.0 - 0.35 * smooth((t - 150) / 55)
    return sx, sy, level


def backlight(t, shape=(54, 96)):
    """coarse scalar backlight field B(x,y,t) (upsampled by the renderer)."""
    sx, sy, lev = sun(t)
    h, wd = shape
    yy, xx = np.mgrid[0:h, 0:wd].astype(np.float32)
    xx *= G.W / wd; yy *= G.H / h
    d2 = (xx - sx) ** 2 + (yy - sy) ** 2
    B = lev * (0.62 + 0.55 * np.exp(-d2 / (2 * 230.0 ** 2)))
    # the struck light: a white-hot strike behind the left lancet
    s = np.exp(-max(t - EV['this_night'], 0) / 0.45) * (t >= EV['this_night'] - 0.02) * (t < EV['thee'] + 1)
    B += 1.4 * s * np.exp(-((xx - 300) ** 2 + (yy - 60) ** 2) / (2 * 120.0 ** 2))
    return B.astype(np.float32)


def light(t):
    """per-piece gain before puppet coupling; also returns break flags."""
    w = G.cut()
    S = schedule()
    n = w.n
    g = np.full(n + 1, 0.85)
    g[0] = 0
    lan, reg, bits = w.lancet, w.region, w.bits
    # dawn: each lancet lights on a word of the spoken intro
    for k, ev in enumerate((EV['this0'], EV['song'], EV['youtube'])):
        g[lan == k] *= 0.15 + 0.85 * smooth((t - ev) / 0.6)
    # bigger barns: the big-barn pieces are dark until 'bigger'
    bigonly = (lan == 0) & ((bits & G.BARN_BIG) > 0) & ((bits & G.BARN_SMALL) == 0)
    g[bigonly] *= 0.08 + 0.92 * smooth((t - EV['bigger']) / 0.4)
    # struck: left lancet dies, relit on 'Everybody relax, this a barn'
    dead = (t >= S['struck_t']) & (t < EV['relax_barn'])
    g[dead] = 0.05
    g[(lan == 0) & ~dead] *= 1.0 + 0.0
    # icon poses (replacement profiles cut in glass)
    pw = pose_weights(t)
    figure = (lan == 1) & (bits > 0)
    for i in np.nonzero(figure)[0]:
        wmax = max(pw[b] for b in (1, 2, 4) if bits[i] & b)
        g[i] = 0.30 + 0.85 * wmax
    # hoarded light: each 'saved' makes the hoarding pose brighter
    hoard = figure & ((bits & G.POSE_HOARD) > 0)
    g[hoard] *= 1.0 + 0.10 * sum(t >= s for s in SAVED)
    # moat: water-glass, then dark glass floods round the ring
    mo = reg == G.R['moat']
    g[mo] = np.where(t >= S['moat_t'][mo], 0.02, 1.25 * g[mo] / 0.85)
    # the cut-off: once the ring closes, the side lancets lose their light by distance
    side = (lan == 0) | (lan == 2)
    dist = np.clip((np.abs(w.cx - 480) - 95) / 300, 0, 1)
    cut = smooth((t - EV['moat'] - 0.04 - 0.30 * dist) / 0.14)
    g[side] *= (1 - 0.84 * cut[side])
    # centre keeps its light (brighter: it has kept what the others lost)
    cen = (lan == 1) & ~mo
    g[cen] *= 1.0 + 0.18 * smooth((t - EV['moat']) / 0.5)
    # grave lights on 'this a grave'
    hs = reg == G.R['stone_h']
    g[hs] = np.maximum(g[hs], 1.1 * smooth((t - EV['grave']) / 0.3) * (t < S['break_t'][hs]))
    # the breaking: a crack flare, then dark
    bt = S['break_t']
    since = t - bt
    flare = (since >= 0) & (since < 0.09)
    broken = since >= 0.09
    g[flare] = np.maximum(g[flare], 1.5)
    g[broken] = 0.012
    # fade to black only on the master's last sample (no early fade)
    if t >= END:
        g[:] = 0
    return g, broken, flare


def deposits(t):
    """light lying at the foot of the window: (x, y, rx, ry, rgb*intensity) per broken piece."""
    w = G.cut()
    S = schedule()
    bt = S['break_t']
    idx = np.nonzero(t >= bt)[0]
    idx = idx[idx > 0]
    out = []
    for i in idx:
        age = t - bt[i]
        a = np.sqrt(w.area[i])
        x = 480 + (w.cx[i] - 480) * 1.22
        y = 446 + (G.SILL - w.cy[i]) / 400 * 84
        inten = 0.95 * min(age / 0.25, 1.0) * (0.55 + 0.45 * np.exp(-age / 25))
        out.append((x, y, 0.95 * a, 0.30 * a, w.rgb[i] * inten))
    return out


# ---------------------------------------------------------------- puppets --
POOR = P.Human('poor', 1.15)
RICH = P.Human('rich', 0.9)

WALK_A = dict(hip_n=28, kn_n=-10, hip_f=-18, kn_f=-30, sh_n=-22, el_n=20, sh_f=24, el_f=30, spine=6)
WALK_B = dict(hip_n=-18, kn_n=-30, hip_f=28, kn_f=-10, sh_n=24, el_n=30, sh_f=-22, el_f=20, spine=6)
STAND = dict(hip_n=4, hip_f=-4, sh_n=6, el_n=12, sh_f=-4, el_f=8)
OFFER = dict(hip_n=12, kn_n=-6, hip_f=-10, sh_n=112, el_n=12, wr_n=-25, sh_f=-10, el_f=30, spine=14, neck=18)
HESIT = dict(hip_n=12, kn_n=-8, hip_f=-10, sh_n=96, el_n=34, wr_n=-10, sh_f=-10, el_f=40, spine=8, neck=-6)
SINK = dict(hip_n=70, kn_n=-120, hip_f=40, kn_f=-110, sh_n=30, el_n=60, sh_f=10, el_f=70, spine=30, neck=-25)
KNEEL_UP = dict(hip_n=80, kn_n=-95, hip_f=-10, kn_f=-100, an_f=30, sh_n=150, el_n=10, wr_n=-30,
                sh_f=120, el_f=20, spine=-12, neck=-30)
PROUD = dict(sh_n=70, el_n=10, sh_f=-60, el_f=10, spine=-10, neck=-10)
RECOIL = dict(sh_n=160, el_n=40, sh_f=140, el_f=50, spine=-28, neck=-30, hip_n=-20, kn_n=-20, hip_f=10)
FALL = dict(sh_n=170, el_n=10, sh_f=170, el_f=20, spine=-30, neck=-35, hip_n=100, kn_n=-130, hip_f=90, kn_f=-120)


def stage(t):
    """Return list of puppet draw calls valid at t (exposure-sheet sampled at 12 fps).
    Each item: dict(kind, plane, ...). plane: 'window' (contact = sill) or 'floor'."""
    tq = np.floor(t * P.FPS_PUPPET) / P.FPS_PUPPET
    items = []
    # the parable's rich man at the barn (left lancet)
    if 19.5 <= tq < 31.5:
        if tq < EV['bigger']:
            pose = STAND
        elif tq < EV['this_night']:
            pose = P.lerp_pose(STAND, PROUD, (tq - EV['bigger']) / 0.5)
        elif tq < EV['required']:
            pose = P.lerp_pose(PROUD, RECOIL, (tq - EV['this_night']) / 0.35)
        else:
            pose = P.lerp_pose(RECOIL, FALL, (tq - EV['required']) / 0.6)
        items.append(dict(kind='rich', pose=pose, x=262.0, y=float(G.SILL), face=1, plane='window', extra=None))
    # the hand of God descends on 'this (night)'
    if EV['this_night'] - 0.6 <= tq < EV['thee'] + 1.0:
        u = smooth((tq - (EV['this_night'] - 0.6)) / 0.6)
        items.append(dict(kind='god', tip=(296.0, 70 + 150 * u), ang=6.0, plane='window'))
    # the poor man: defining passage
    if 140.0 <= tq < 147.0:
        x0, x1 = 214.0, 300.0
        if tq < EV['kingdom']:
            u = (tq - 141.0) / (EV['kingdom'] - 141.0)
            x = x0 + (x1 - x0) * np.clip(u, 0, 1)
            ph = (tq * 2.2) % 1.0
            pose = P.lerp_pose(WALK_A, WALK_B, 2 * ph if ph < 0.5 else 2 - 2 * ph)
        elif tq < EV['defensible']:
            x = x1
            pose = P.lerp_pose(STAND, OFFER, (tq - EV['kingdom']) / 0.7)
        elif tq < EV['moat']:
            x = x1
            pose = P.lerp_pose(OFFER, HESIT, (tq - EV['defensible']) / 0.6)
        else:
            x = x1
            pose = P.lerp_pose(HESIT, SINK, (tq - EV['moat']) / 0.9)
        items.append(dict(kind='poor', pose=pose, x=float(x), y=float(G.SILL), face=1, plane='window',
                          extra={'plate': 'n'}))
    if EV['relax_save'] <= tq < END:
        # at the foot, in the fallen light, holding the plate up
        x = 318.0 if tq < 170 else 470.0
        k = smooth((tq - EV['relax_save']) / 0.8)
        pose = P.lerp_pose(SINK, KNEEL_UP, k)
        items.append(dict(kind='poor', pose=pose, x=x, y=528.0, face=1, plane='floor', extra={'plate': 'n'}))
    return items


def draw_items(items, planes=('window', 'floor'), scale=1.0, dx=0.0, dy=0.0):
    """Rasterise puppets into one mask per plane. Returns dict plane -> (H,W) float."""
    out = {}
    for pl in planes:
        im, d = P.new_canvas()
        any_ = False
        for it in items:
            if it['plane'] != pl:
                continue
            any_ = True
            if it['kind'] == 'god':
                P.hand_of_god(d, (it['tip'][0] + dx, it['tip'][1] + dy), it['ang'], s=1.7)
            else:
                fig = POOR if it['kind'] == 'poor' else RICH
                fig.draw(d, it['pose'], it['x'] + dx, it['y'] + dy, it['face'], extra=it.get('extra'))
        out[pl] = P.finish(im) if any_ else np.zeros((G.H, G.W), np.float32)
    return out
