"""REEL  04 The Oracle's Moat  (master 125.806-174.068 s, 1280x720, 24 fps).

One continuous passage: "Jesus said, for what shall it profit a man..." through the
defining "defensible economic moat" (145.12 s), the breaking that starts on
"Everybody relax, this how you save" (147.95 s), and "Same empty plate" (169.76 s).

The world is the film's own cut-once window (src/glass.py, 412 pieces) and its light
timeline (src/timeline.py). Nothing here re-cuts the glass. What the reel adds:
  * a virtual camera that renders the window at screen resolution (lead re-smoothed from
    the cutting at 4x, glass sampled per screen pixel), so close-ups stay sharp;
  * Norstein depth (look B lineage): screen-space light shafts through drifting fog,
    dust in the beams, defocused near pillars on the wide shots;
  * Reiniger puppets (look A lineage) drawn directly at screen resolution, still bound by
    the mutualism rule: visible only on lit glass / inside fallen light;
  * ALL:060 "Losers": on "visionary" the same cut-out with the same empty plate kneels
    inside the blazing centre lancet, while its twin kneels on the dark floor;
  * archival water (Creek 1, 2007, movingimagearchive.com; candidate, rights unchecked)
    as the light behind the moat glass: teal shimmer before the flood, glints on black
    water after it, and caustics on the floor;
  * the backlight breathes with the master's measured onset envelope (lamp lag 0.12 s);
    every cut sits on a measured librosa onset (see out/onsets.json).

Run:  python3 -I reel.py            -> out/reel.mp4
      python3 -I reel.py stills T.. -> out/still_T.png
"""
from __future__ import annotations
import os, sys, json, functools
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
sys.path.insert(0, os.path.join(FILM, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'sweep'))
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy import ndimage
import glass as G
import timeline as T
import common as C
import puppets as P

OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)
FPS, WO, HO = 24, 1280, 720
T0, T1 = 125.806, 174.068          # both measured librosa onsets (see onsets.json)
NFR = int(round((T1 - T0) * FPS))
K = 4                               # hi-res factor for lead / window outline
WATER_Q = 'sunlight reflecting on rippling water surface'
WATER_I = 6                         # Creek 1 (Wide Screen), 2007


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ audio ---
@functools.lru_cache(1)
def audio():
    p = os.path.join(OUT, 'onsets.json')
    if os.path.exists(p):
        d = json.load(open(p))
        d['env_t'] = np.array(d['env_t']); d['env'] = np.array(d['env'])
        return d
    import librosa
    y, sr = librosa.load(os.path.join(ROOT, '.masters', '04.ogg'), sr=22050, mono=True)
    hop = 256
    o = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    t = librosa.frames_to_time(np.arange(len(o)), sr=sr, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=o, sr=sr, hop_length=hop, units='time')
    m = (t >= T0 - 2) & (t <= T1 + 2)
    norm = float(np.percentile(o[m], 99))
    sel = on[(on >= T0 - 2) & (on <= T1 + 2)]
    d = dict(hop_s=hop / sr, norm=norm,
             onsets=[[round(float(a), 3), round(float(np.interp(a, t, o)), 2)] for a in sel],
             env_t=t[m].round(4).tolist(), env=(o[m] / norm).round(4).tolist())
    json.dump(d, open(p, 'w'))
    d['env_t'] = np.array(d['env_t']); d['env'] = np.array(d['env'])
    return d


def snap(t, win=0.3):
    """strongest measured onset within +-win s of an intended time."""
    best = max((o for o in audio()['onsets'] if abs(o[0] - t) <= win), key=lambda o: o[1])
    return best[0]


@functools.lru_cache(1)
def lamp_curve():
    """backlight multiplier: onset envelope through a 0.12 s thermal lag (a lamp, not an LED)."""
    a = audio()
    tt = np.arange(NFR + 2) / FPS + T0
    e = np.clip(np.interp(tt, a['env_t'], a['env']), 0, 1.5)
    out = np.zeros_like(e); v = 0.0; k = 1 - np.exp(-1 / FPS / 0.12)
    for i, x in enumerate(e):
        v += k * (x - v); out[i] = v
    return tt, 0.90 + 0.30 * out


def lamp(t):
    tt, c = lamp_curve()
    return float(np.interp(t, tt, c))


# ------------------------------------------------------------------ shots ---
INTENDED = [128.09, 133.83, 138.90, 141.08, 145.80, 147.95, 149.07, 151.66, 158.31, 159.67, 161.88, 165.00, 169.27]


@functools.lru_cache(1)
def cuts():
    return [T0] + [snap(x) for x in INTENDED] + [T1]


# (cx, cy, Vw) start -> end, in the window's 960x540 world; flags
SHOTS = [
    dict(name='nave, wide push', a=(480, 250, 960), b=(480, 238, 780), pillars=1),
    dict(name='tilt up the icon: moat water -> robe -> halo', a=(480, 392, 250), b=(480, 118, 250)),
    dict(name='after-lancet: moon down to the grave', a=(650, 150, 330), b=(640, 300, 380)),
    dict(name='then-lancet: the barn', a=(236, 300, 250), b=(296, 288, 236)),
    dict(name='THE MOAT: poor man walks, offers, ring floods', a=(332, 322, 430), b=(400, 338, 300)),
    dict(name='pull back: the cut-off', a=(480, 236, 640), b=(480, 250, 900), pillars=1),
    dict(name='first pieces break (then-lancet foot + floor)', a=(362, 382, 360), b=(342, 392, 320)),
    dict(name='the foot of the window: fallen light, black moat', a=(318, 418, 440), b=(352, 414, 400)),
    dict(name='the hoard, a push on every "saved"', a=(480, 300, 340), b=(480, 214, 236), punches=list(T.SAVED)),
    dict(name='medium: the sides failing', a=(420, 262, 600), b=(446, 252, 540), pillars=1),
    dict(name='"financial saint": the halo', a=(480, 150, 300), b=(480, 112, 224)),
    dict(name='"cannot afford dinner": the floor twin', a=(236, 452, 330), b=(250, 452, 290)),
    dict(name='"visionary": the same twin in the blaze', a=(480, 362, 280), b=(480, 356, 214)),
    dict(name='"same empty plate": both, pull out', a=(352, 424, 400), b=(470, 292, 900), pillars=1),
]


def shot_at(t):
    c = cuts()
    k = max(0, min(int(np.searchsorted(c, t, side='right')) - 1, len(SHOTS) - 1))
    return k, c[k], c[k + 1]


def camera(t):
    k, a, b = shot_at(t)
    S = SHOTS[k]
    u = (t - a) / max(b - a, 1e-3)
    e = sm(u) * 0.7 + 0.3 * u                    # eased but never parked
    cx, cy, vw = [S['a'][j] + (S['b'][j] - S['a'][j]) * e for j in range(3)]
    for tp in S.get('punches', []):              # a push-in on the word
        d = t - tp
        if d >= 0:
            vw *= 1 - 0.07 * sm(d / 0.25)
    # breathing hand-held drift (sub-pixel to a few px)
    cx += 0.006 * vw * np.sin(2 * np.pi * t / 5.3) + 0.003 * vw * np.sin(2 * np.pi * t / 1.9 + 1)
    cy += 0.005 * vw * np.sin(2 * np.pi * t / 4.1 + 2)
    vh = vw * HO / WO
    cx = float(np.clip(cx, vw / 2, G.W - vw / 2)); cy = float(np.clip(cy, vh / 2, G.H - vh / 2))
    return cx, cy, float(vw), k


# --------------------------------------------------------------- statics ---
@functools.lru_cache(1)
def statics():
    p = os.path.join(OUT, 'statics.npz')
    w = G.cut()
    if not os.path.exists(p):
        lab = w.label.copy()
        _, (iy, ix) = ndimage.distance_transform_edt(lab == 0, return_indices=True)
        labF = lab[iy, ix]                      # every lead pixel takes its nearest piece
        labF[~w.inside] = 0
        def hi(mask, sig):
            f = cv2.resize(mask.astype(np.float32), (G.W * K, G.H * K), interpolation=cv2.INTER_LINEAR)
            f = cv2.GaussianBlur(f, (0, 0), sig)
            return sm((f - 0.38) / 0.24).astype(np.float16)
        leadH = hi(w.lead | ~w.inside, 1.6)
        insH = hi(w.inside, 1.6)
        dist = ndimage.distance_transform_edt(w.inside & ~w.lead)
        edge = (0.62 + 0.38 * sm(dist / 6.0)).astype(np.float32)
        rng = np.random.default_rng(404)
        n = rng.normal(0, 1, (G.H, G.W * 2 // 3)).astype(np.float32)
        n = cv2.resize(n, (G.W * 2, G.H * 2), interpolation=cv2.INTER_CUBIC)
        n = cv2.GaussianBlur(n, (0, 0), sigmaX=1.0, sigmaY=6.0)
        tex = 1 + 0.07 * n / n.std()
        for _ in range(2600):                   # seed bubbles
            x, y = rng.integers(0, G.W * 2), rng.integers(0, G.H * 2)
            r = rng.uniform(0.6, 2.2)
            cv2.circle(tex, (int(x), int(y)), int(np.ceil(r)), float(rng.uniform(1.12, 1.3)), -1, cv2.LINE_AA)
        tex = (cv2.resize(w.texture, (G.W * 2, G.H * 2)) * tex).astype(np.float16)
        st = cv2.resize(C.stone(), (G.W * 2, G.H * 2), interpolation=cv2.INTER_CUBIC)
        sn = rng.normal(0, 1, (G.H * 2, G.W * 2)).astype(np.float32)
        st = (st * (1 + 0.18 * cv2.GaussianBlur(sn, (0, 0), 1.2) / 0.3)).astype(np.float16)
        np.savez(p, labF=labF, leadH=leadH, insH=insH, edge=edge, tex=tex, stone=st)
    d = dict(np.load(p))
    for k_ in ('leadH', 'insH', 'tex', 'stone'):
        d[k_] = d[k_].astype(np.float32)
    return d


@functools.lru_cache(1)
def water():
    import harness as Hh
    fr = Hh.clip('04', WATER_I, query=WATER_Q, w=640, h=360, max_s=14)
    a = np.stack(fr).astype(np.float32).mean(3) / 255.0
    a = np.clip((a - 0.30) / 0.62, 0, 1)
    return (a * 255).astype(np.uint8)


def water_frame(t):
    W_ = water(); n = len(W_)
    i = int((t - T0) * FPS) % (2 * n - 2)
    i = i if i < n else 2 * n - 2 - i           # ping-pong, footage plays
    return W_[i].astype(np.float32) / 255.0


# ------------------------------------------------------------------- stage ---
KNEEL_OFFER = dict(T.KNEEL_UP, sh_n=92, el_n=14, wr_n=-20, spine=4, neck=6)
FLOOR_X, FLOOR_Y = 232.0, 500.0
def stage(t):
    items = []
    for it in T.stage(t):
        if it['plane'] == 'floor':          # the floor twin stays where his light fell, plate held out
            k_ = sm((t - T.EV['relax_save']) / 0.8)
            it = dict(it, x=FLOOR_X, y=FLOOR_Y, pose=P.lerp_pose(T.SINK, KNEEL_OFFER, k_))
        items.append(it)
    if t >= cuts()[12] - 1e-6:                  # 'visionary': the SAME cut-out, same plate, same pose
        fl = [i for i in items if i['plane'] == 'floor']
        pose = fl[0]['pose'] if fl else KNEEL_OFFER
        items.append(dict(kind='poor', pose=pose, x=468.0, y=float(G.SILL), face=1, plane='window',
                          extra={'plate': 'n'}, twin=True))
    return items


def draw_screen(items, plane, X0, Y0, s):
    """Reiniger cut-outs rasterised straight at screen resolution (2x supersampled)."""
    ss = 2
    im = Image.new('L', (WO * ss, HO * ss), 0); d = ImageDraw.Draw(im)
    any_ = False
    for it in items:
        if it['plane'] != plane or it['kind'] == 'god':
            continue
        any_ = True
        fig = T.POOR if it['kind'] == 'poor' else T.RICH
        fig.draw(d, it['pose'], it['x'] - X0, it['y'] - Y0, it['face'], k=s * ss, extra=it.get('extra'))
    if not any_:
        return None
    return np.asarray(im.resize((WO, HO), Image.BOX), np.float32) / 255.0


# ------------------------------------------------------------------- light ---
def gains(t):
    w = G.cut()
    g, broken, flare = T.light(t)
    reg = w.region
    face = np.isin(reg, [G.R['face'], G.R['eyew'], G.R['iris']])
    g = g.copy()
    g[face] = np.minimum(g[face], 0.075)       # the oracle has no face: emblem, never a likeness
    # a crack is a flash that dies over ~0.4 s (the film's flare is 0.09 s; the reel lets it ring)
    since = t - T.schedule()['break_t']
    ring = (since >= 0) & (since < 0.6)
    g[ring] = np.maximum(g[ring], 1.7 * np.exp(-since[ring] / 0.14))
    c = cuts()
    halo = reg == G.R['halo']
    d = t - c[10]                               # 'financial saint': the halo takes the applause
    if d > -0.05:
        g[halo] *= 1 + 0.9 * np.exp(-max(d, 0) / 0.8) * sm((d + 0.05) / 0.08)
    return g


def accent(t):
    """a short backlight flare on every cut onset."""
    v = 0.0
    for tc in cuts()[1:-1]:
        d = t - tc
        if 0 <= d < 1.0:
            v += 0.22 * np.exp(-d / 0.22)
    return v


@functools.lru_cache(1)
def fog_tex():
    rng = np.random.default_rng(21)
    a = cv2.resize(rng.normal(0, 1, (12, 22)).astype(np.float32), (1200, 680), interpolation=cv2.INTER_CUBIC)
    b = cv2.resize(rng.normal(0, 1, (30, 54)).astype(np.float32), (1200, 680), interpolation=cv2.INTER_CUBIC)
    return a, b


@functools.lru_cache(1)
def motes():
    rng = np.random.default_rng(7)
    n = 650
    return dict(x=rng.uniform(0, 1, n), y=rng.uniform(0, 1, n), z=rng.uniform(0.25, 1.0, n),
                ph=rng.uniform(0, 2 * np.pi, n), sp=rng.uniform(0.5, 1.5, n))


def floor_spill(E):
    win = E[30:430]
    small = cv2.resize(win, (G.W, 100), interpolation=cv2.INTER_AREA)[::-1]
    out = np.zeros_like(E); out[440:540] = small
    return cv2.GaussianBlur(out, (0, 0), 7)


def render(t):
    w = G.cut(); st = statics()
    cx, cy, vw, k = camera(t)
    s = WO / vw; vh = vw * HO / WO
    X0, Y0 = cx - vw / 2, cy - vh / 2
    xs = (X0 + (np.arange(WO, dtype=np.float32) + 0.5) / s)
    ys = (Y0 + (np.arange(HO, dtype=np.float32) + 0.5) / s)
    MX, MY = np.meshgrid(xs, ys)
    def samp(arr, f):
        return cv2.remap(arr, MX * f - 0.5, MY * f - 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    # light: film timeline + this reel's breathing and accents
    g = gains(t)
    items = stage(t)
    m960 = T.draw_items(items, planes=('window',))['window']
    g2, L, _, _ = C.couple(g, m960)
    Bc = T.backlight(t) * (lamp(t) + accent(t))
    E960 = C.glass_emission(g2, Bc)

    # glass at screen resolution
    lab = st['labF'][np.clip(MY.astype(np.int32), 0, G.H - 1), np.clip(MX.astype(np.int32), 0, G.W - 1)]
    lead = samp(st['leadH'], K); ins = samp(st['insH'], K)
    tex = samp(st['tex'], 2); edge = samp(st['edge'], 1)
    Bs = cv2.remap(cv2.resize(Bc, (G.W, G.H)), MX - 0.5, MY - 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    gp = g2[lab]
    E = w.rgb[lab].astype(np.float32) * (gp * Bs * tex * edge)[..., None]
    # the moat glass is backlit through moving water (archival footage plays as light)
    wf = water_frame(t)
    mo = (w.region[lab] == G.R['moat']) & (lab > 0)
    if mo.any():
        wu = ((MX - 380) / 200 * 640) % 640
        wv = np.abs(((MY - 20) / 205 * 360) % 720 - 360)
        wl = cv2.remap(wf, wu.astype(np.float32), np.clip(wv, 0, 359).astype(np.float32), cv2.INTER_LINEAR)
        flooded = t >= T.schedule()['moat_t'][lab]
        live = mo & ~flooded
        E[live] *= (0.45 + 1.25 * wl[live] ** 1.5)[:, None]
        dk = mo & flooded
        E[dk] += (np.array([0.55, 0.75, 0.8], np.float32) * 0.55 * wl[dk, None] ** 4)
    # world-space soft layers
    bloom960 = 0.30 * C.blur(E960, 10) + 0.45 * C.blur(E960, 48)
    spill = floor_spill(E960)
    back960 = bloom960 + 0.30 * spill
    back = cv2.remap(back960, MX - 0.5, MY - 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    stone = samp(st['stone'], 2)
    floor = (MY >= 440).astype(np.float32)
    # floor caustics: light that came through the moat water
    caus = cv2.remap(wf, ((MX * 3.1) % 640).astype(np.float32), ((MY * 4.3) % 360).astype(np.float32), cv2.INTER_LINEAR)
    back *= (1 + floor * (0.8 * caus - 0.25))[..., None]
    # fallen light: each broken piece lies at the foot in its own colour (screen-res lozenges)
    dep = np.zeros((HO, WO, 3), np.float32)
    for (x, y, rx, ry, col) in T.deposits(t):
        px, py, Rx, Ry = (x - X0) * s, (y - Y0) * s, rx * s, ry * s
        x0, x1 = int(max(px - 1.2 * Rx, 0)), int(min(px + 1.2 * Rx + 1, WO))
        y0, y1 = int(max(py - 1.2 * Ry, 0)), int(min(py + 1.2 * Ry + 1, HO))
        if x1 <= x0 or y1 <= y0:
            continue
        sx = (np.arange(x0, x1) - px) / Rx; sy = (np.arange(y0, y1) - py) / Ry
        f = np.clip(1.0 - (np.abs(sx)[None, :] ** 1.4 + np.abs(sy)[:, None] ** 1.4), 0, 1) ** 0.8
        dep[y0:y1, x0:x1] += f[..., None] * col[None, None, :].astype(np.float32) * 1.5
    dep *= (0.75 + 0.5 * caus)[..., None]
    # bounce: the fallen light warms the foot of the wall above it
    d4 = cv2.resize(dep, (WO // 4, HO // 4), interpolation=cv2.INTER_AREA)
    sig = max(2.0, 9.0 * s / 4)
    b4 = cv2.GaussianBlur(d4, (0, 0), sig)
    sh = int(round(14 * s / 4))
    b4 = np.roll(b4, -sh, 0); b4[-sh:] = 0 if sh > 0 else b4[-sh:]
    band = (sm((MY - 370) / 70) * (MY < 446))[..., None]
    bounce = cv2.resize(b4, (WO, HO)) * band * 1.6
    img = stone[..., None] * (1 + 4 * back.mean(2, keepdims=True)) + back + dep + bounce
    glass_px = ins * (1 - lead)
    leadc = C.LEAD_RGB[None, None, :] + 0.10 * back
    win = E * (1 - lead)[..., None] + leadc * lead[..., None] + 0.22 * back * (1 - lead)[..., None]
    img = img * (1 - ins)[..., None] + win * ins[..., None]

    # puppets (mutualism): window plane only on lit glass; floor plane only inside fallen light
    pw = draw_screen(items, 'window', X0, Y0, s)
    if pw is not None:
        lit = ((gp >= C.LIT) & (lab > 0)).astype(np.float32) * ins
        vis = pw * cv2.GaussianBlur(lit, (0, 0), 0.7)
        img = img * (1 - vis[..., None]) + vis[..., None] * (0.010 + 0.006 * img)
    pf = draw_screen(items, 'floor', X0, Y0, s)
    if pf is not None:
        fl = (dep + bounce + back * floor[..., None]).mean(2)
        fv = pf * np.clip((fl - 0.012) / 0.03, 0, 1)
        img = img * (1 - 0.97 * fv[..., None])

    # Norstein: shafts through drifting fog, from the window toward the camera
    small = cv2.resize(np.ascontiguousarray(E * glass_px[..., None] + 0.4 * dep), (320, 180), interpolation=cv2.INTER_AREA)
    scx, scy = (480 - X0) * s / 4, (40 - Y0) * s / 4
    acc = np.zeros_like(small)
    n = 14
    for i in range(n):
        z = 1.0 + 0.9 * i / n
        M = np.float32([[1 / z, 0, scx * (1 - 1 / z)], [0, 1 / z, scy * (1 - 1 / z)]])
        acc += cv2.warpAffine(small, M, (320, 180), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) * (1 - i / n)
    acc /= n / 2
    fa, fb = fog_tex()
    gx = (((MX[::4, ::4] + 0.0) * 1.0 + 9 * (t - T0)) % 1200).astype(np.float32)
    gy = ((MY[::4, ::4] + 70) % 680).astype(np.float32)
    gx2 = (((MX[::4, ::4]) * 1.3 - 15 * (t - T0)) % 1200).astype(np.float32)
    fog = 0.55 + 0.28 * cv2.remap(fa, gx, gy, cv2.INTER_LINEAR) + 0.18 * cv2.remap(fb, gx2, gy * 1.0, cv2.INTER_LINEAR)
    fog = np.clip(fog + 0.25 * (MY[::4, ::4] / 540), 0.05, 1.4)
    shafts = cv2.resize(acc * fog[..., None], (WO, HO), interpolation=cv2.INTER_LINEAR)
    img += 0.42 * shafts + 0.05 * shafts * fog.mean()

    # dust in the beams (near motes larger, faster parallax)
    md = motes()
    zz = md['z']
    wx = 120 + 720 * md['x'] + 6 * np.sin(0.4 * t * md['sp'] + md['ph'])
    wy = (540 * md['y'] - 5 * (t - T0) * md['sp']) % 540
    par = 1 / zz
    sxp = (WO / 2 + (wx - cx) * s * par) % (WO + 60) - 30
    syp = (HO / 2 + (wy - cy) * s * par) % (HO + 60) - 30
    ok = (sxp >= 0) & (sxp < WO) & (syp >= 0) & (syp < HO)
    sh_l = shafts.mean(2)
    br = np.zeros(len(zz)); br[ok] = sh_l[syp[ok].astype(int), sxp[ok].astype(int)]
    tw = 0.6 + 0.4 * np.sin(3.0 * t * md['sp'] + md['ph'])
    for sel, sig, gain in (((zz > 0.6), 1.0, 6.0), ((zz <= 0.6), 2.6, 18.0)):
        bb = np.zeros((HO, WO), np.float32)
        q = ok & sel
        np.add.at(bb, (syp[q].astype(int), sxp[q].astype(int)), (br[q] * tw[q] * gain).astype(np.float32))
        img += cv2.GaussianBlur(bb, (0, 0), sig)[..., None] * np.float32([1.0, 0.92, 0.8])

    # near pillars (wide shots): defocused occluders with strong parallax
    if SHOTS[k].get('pillars'):
        fg = np.zeros((HO, WO), np.float32)
        off = float(np.clip(-(cx - 480) * s * 0.9, -90, 90))
        for base, wd in ((-200, 300), (WO - 90, 320)):
            xa = int(base + off); xb = xa + wd
            fg[:, max(xa, 0):max(min(xb, WO), 0)] = 1
        fg = cv2.GaussianBlur(fg, (0, 0), 22)
        img = img * (1 - 0.93 * fg[..., None]) + fg[..., None] * 0.004

    # screen bloom (halation), grade, vignette, grain
    hi_ = np.clip(img - 0.55, 0, None)
    sm4 = cv2.resize(hi_, (320, 180), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(sm4, (0, 0), 4) * 0.6 + cv2.GaussianBlur(sm4, (0, 0), 16) * 0.5
    img += cv2.resize(bl, (WO, HO)) * np.float32([1.0, 0.85, 0.7])
    yy, xx = np.mgrid[0:HO, 0:WO].astype(np.float32)
    vig = 1 - 0.38 * (((xx - WO / 2) / (WO / 2)) ** 2 * 0.6 + ((yy - HO / 2) / (HO / 2)) ** 2 * 0.5)
    img *= vig[..., None]
    img = img / (1 + 0.55 * img)                 # soft shoulder: highlights roll off, not clip
    img *= 1.42
    rng = np.random.default_rng(int(t * 1000))
    gr = cv2.resize(rng.normal(0, 1, (HO // 2, WO // 2)).astype(np.float32), (WO, HO))
    img += (0.006 + 0.012 * np.sqrt(np.clip(img.mean(2), 0, 1)))[..., None] * gr[..., None]
    img = np.clip(img, 0, 1) ** (1 / 1.12)
    return (img * 255 + 0.5).astype(np.uint8)


def frame(i):
    return render(T0 + i / FPS)


def main():
    import harness as Hh
    from multiprocessing import Pool
    audio(); statics(); water(); cuts()
    print('cuts', cuts())
    with Pool(4) as pool:
        it = pool.imap(frame, range(NFR), chunksize=4)
        def gen():
            for j, f in enumerate(it):
                if j % 96 == 0:
                    print('frame', j, flush=True)
                yield f
        Hh.write_reel(gen(), os.path.join(OUT, 'reel.mp4'), '04', T0, NFR / FPS)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for tt in map(float, sys.argv[2:]):
            Image.fromarray(render(tt)).save(os.path.join(OUT, f'still_{tt:.2f}.png'))
            print(tt, camera(tt))
    else:
        main()
