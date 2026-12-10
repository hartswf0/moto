"""05 . THE UNACCOUNTABILITY MACHINE . FINAL

Whole song 0 -> 71.471 s, 1280x720, 24 fps, H.264, the unaltered master muxed.
  python3 final.py            render out/final.mp4 (+ out/cuts.json, strips)
  python3 final.py --frames 7.5 33.0 57.5   debug stills into out/dbg/
  python3 final.py --strip    rebuild final-strip*.jpg from out/final.mp4

A visible, running cybernetic sink-machine (machine.py: relays, pipes, valves, a water clock,
Ashby homeostat gauges, a sink with a drain vortex, a septic tank) fed by switchboard archive.
It swallows complaints and workers and pays out coins.  The frog's pot is its boiler.  The
Oracle is felt (shadow, hand on the burner, the cherry-cola can, glasses) and, at the end, the
machine turns out to be running inside his opaque lenses.
Palette: institutional green / steel, water cyan; brass only for money (and the flame).
Archive: candidate clips, rights unchecked (see source-ledger.json).
"""
import os, sys, json, math, subprocess, time
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "cast"))
import machine as M      # noqa: E402
import sources as S      # noqa: E402
import cast as C         # noqa: E402

FILM = "05"; FPS = 24; W, H = 1280, 720
DUR = 71.471
NF = int(round(DUR * FPS))
OUT = os.path.join(HERE, "out")
MASTER = os.path.join(ROOT, ".masters", "05.ogg")
END_AUDIBLE = 69.85

# ------------------------------------------------------------------ audio (measured)
_AC = os.path.join(OUT, "audio.npz")
if os.path.exists(_AC):
    _a = np.load(_AC); ON_T, ON_S, RMS_T, RMSN = _a["on_t"], _a["on_s"], _a["rms_t"], _a["rmsn"]
else:
    import librosa
    _y, _sr = librosa.load(MASTER, sr=22050, mono=True)
    _env = librosa.onset.onset_strength(y=_y, sr=_sr, hop_length=256)
    ON_T = librosa.onset.onset_detect(onset_envelope=_env, sr=_sr, hop_length=256, units="time")
    ON_S = _env[librosa.time_to_frames(ON_T, sr=_sr, hop_length=256)] / np.percentile(_env, 99.5)
    _r = librosa.feature.rms(y=_y, hop_length=256)[0]
    RMS_T = librosa.times_like(_r, sr=_sr, hop_length=256); RMSN = _r / _r.max()
    os.makedirs(OUT, exist_ok=True)
    np.savez(_AC, on_t=ON_T, on_s=ON_S, rms_t=RMS_T, rmsn=RMSN)
CUES = [l for l in json.load(open(os.path.join(ROOT, "cues.json")))[FILM]["lines"] if l.get("timed")]


def rms_at(t):
    return float(RMSN[min(len(RMSN) - 1, np.searchsorted(RMS_T, t))])


def snap(t, win=0.15):
    m = np.abs(ON_T - t) <= win
    if not m.any(): return float(t), 0.0
    idx = np.where(m)[0]
    k = idx[np.argmax(ON_S[idx] - 0.8 * np.abs(ON_T[idx] - t))]
    return float(ON_T[k]), float(ON_S[k])


def ease(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def lerp(a, b, u): return a + (b - a) * u
def sstep(a, b, x): return ease((x - a) / (b - a))


# ------------------------------------------------------------------ machine state (all measured / simulated)
def _homeostat():
    """Ashby homeostat: 4 coupled units, needle x_i in a water trough (damping).  Each timed lyric
    line is a disturbance (kick ~ line RMS); strong onsets add small kicks.  A unit whose needle
    leaves |x|>1 for 0.25 s steps its uniselector (new random weights) until the whole is stable."""
    rng = np.random.default_rng(1954)
    dt = 1 / 480; n = int(DUR / dt) + 1
    Wm = rng.uniform(-1, 1, (4, 4)); np.fill_diagonal(Wm, -1.6)
    x = np.zeros(4); v = np.zeros(4); out = np.zeros((NF + 1, 4)); over = np.zeros(4)
    kicks = []
    for l in CUES:
        kicks.append((l["t0"], 2.6 + 9 * np.mean([rms_at(l["t0"] + k * 0.1) for k in range(10)])))
    for t_, s_ in zip(ON_T, ON_S):
        if s_ > 0.75: kicks.append((t_, 1.2 * s_))
    kicks.sort(); ki = 0
    for i in range(n):
        t = i * dt
        while ki < len(kicks) and kicks[ki][0] <= t:
            v += rng.choice([-1, 1], 4) * kicks[ki][1] * rng.uniform(0.6, 1.0, 4); ki += 1
        a = Wm @ x * 9.0 - 3.2 * v           # trough water = damping
        v += a * dt; x += v * dt
        over = np.where(np.abs(x) > 1.0, over + dt, 0)
        for j in np.where(over > 0.25)[0]:
            Wm[j] = rng.uniform(-1, 1, 4); Wm[j, j] = -1.6; over[j] = 0
        if i % 20 == 0 and i // 20 <= NF: out[i // 20] = x
    return out


def _relays():
    rng = np.random.default_rng(7)
    st = np.zeros((4, 10)); out = np.zeros((NF + 1, 4, 10)); oi = 0
    for fi in range(NF + 1):
        t = fi / FPS
        while oi < len(ON_T) and ON_T[oi] <= t:
            k = int(3 + 26 * min(1.5, ON_S[oi]))
            for _ in range(k):
                st[rng.integers(4), rng.integers(10)] = rng.integers(2)
            oi += 1
        if t > END_AUDIBLE - 0.5: st[:] = 0
        out[fi] = st
    return out


_SC = os.path.join(OUT, "state.npz")
if os.path.exists(_SC):
    _s = np.load(_SC); NEEDLES, RELAYS = _s["needles"], _s["relays"]
else:
    NEEDLES, RELAYS = _homeostat(), _relays()
    np.savez(_SC, needles=NEEDLES, relays=RELAYS)

TUBE = [(650, 260), (650, 110), (2250, 110), (2250, 220), (2250, 740)]
_TL = np.cumsum([0] + [math.hypot(TUBE[i + 1][0] - TUBE[i][0], TUBE[i + 1][1] - TUBE[i][1]) for i in range(len(TUBE) - 1)])


def _along(path, cum, u):
    d = u * cum[-1]; k = int(np.clip(np.searchsorted(cum, d) - 1, 0, len(path) - 2))
    f = (d - cum[k]) / (cum[k + 1] - cum[k] + 1e-9)
    return path[k][0] + (path[k + 1][0] - path[k][0]) * f, path[k][1] + (path[k + 1][1] - path[k][1]) * f


SLIP_T = [t for t, s in zip(ON_T, ON_S) if s > 0.33 and 0.3 < t < 66]
COIN_T = [t for t, s in zip(ON_T, ON_S) if s > 0.45 and 18 < t < 64]
DRIP_T = [t for t, s in zip(ON_T, ON_S) if s > 0.3 and (t < 18.0 or t > 63.6) and t < END_AUDIBLE] + [END_AUDIBLE - 0.55]


def burner_at(t):
    b = 0.12 + 0.06 * sstep(18, 30, t)
    b += 0.30 * sstep(35.3, 36.2, t)                 # the hand turns it up (poster child)
    b += 0.18 * sstep(44, 56, t)
    b += 0.34 * sstep(62.4, 63.4, t)                 # to the stop
    return min(1.0, b)


def heat_at(t):
    return float(np.clip(0.05 + 0.95 * (burner_at(max(0, t - 0.6)) - 0.12) / 0.88, 0, 1))


def flood_at(t):
    """room water level (fraction of frame height) in act III; drained by the vortex."""
    up = 0.0
    for l in CUES:
        if 40 < l["t0"] < 54.1:
            up += 0.075 * sstep(l["t0"], l["t1"], t)
    return up * (1 - sstep(54.1, 56.9, t)) + 0.08 * sstep(60, 64, t) * (1 - sstep(64.7, 68, t))


def sink_at(t):
    lvl = 0.35 + 0.15 * sstep(14.6, 17.4, t)
    for l in CUES:
        if 40 < l["t0"] < 54.1: lvl += 0.08 * sstep(l["t0"], l["t1"], t)
    lvl *= 1 - 0.6 * sstep(54.06, 56.5, t)
    return min(1.0, lvl + 0.35 * sstep(56.5, 63, t))


def swirl_at(t):
    return 0.25 + 0.25 * sstep(14.6, 16, t) + 0.6 * sstep(53.6, 54.5, t) * (1 - sstep(56.5, 58, t)) + 0.2 * sstep(64.7, 66, t)


def state(t):
    fi = min(NF, max(0, int(round(t * FPS))))
    st = dict(t=t, relays=RELAYS[fi], needles=NEEDLES[fi], burner=burner_at(t), heat=heat_at(t))
    st["clock"] = 0.03 + 0.92 * min(1.0, t / END_AUDIBLE)
    st["drips"] = [((t - e) / 0.55) ** 2 for e in DRIP_T if 0 <= t - e < 0.55]
    st["valve"] = float(np.interp(t, RMS_T, np.cumsum(RMSN) / len(RMSN) * DUR)) * 6.0
    st["sink"] = sink_at(t); st["swirl"] = swirl_at(t); st["spin"] = 0.0
    slips = []
    for e in SLIP_T:
        u = (t - e) / 2.4
        if 0 <= u < 1:
            x, y = _along(TUBE, _TL, u)
            rot = (e * 13.1 % 6.28) + u * 7
            if y > 220: x += 90 * math.sin(u * 30 + e)
            slips.append((x, y, rot, M.PAPER))
    st["slips"] = slips
    figs = []
    if t > 17.5:
        (ax, ay), (bx, by) = M.CONVEYOR
        k0 = int((t - 17.5) / 0.26)
        for k in range(max(0, k0 - 30), k0 + 1):
            e = 17.5 + k * 0.26
            u = (t - e) / 4.2 * (1.0 + 0.4 * sstep(46, 52, t))
            if t > END_AUDIBLE - 3: u = (t - e) / 4.2
            if 0 <= u < 1.25:
                if u < 1:
                    x, y = ax + (bx - ax) * u, ay + (by - ay) * u - 26
                    figs.append((x, y, 150, (t - e) * 9, 0.0))
                else:
                    f = (u - 1) / 0.25
                    figs.append((bx + 380 * f, by - 26 + 380 * f * f, 150, 0, f))
    st["figures"] = figs
    coins = []
    for e in COIN_T:
        for j in range(3):
            dt = t - e - j * 0.06
            if 0 <= dt < 0.9:
                sx, sy = M.SPOUT
                coins.append((sx - 40 - 260 * dt - 30 * j, sy + 60 + 900 * dt * dt + 40 * dt, dt * 14 + j))
    st["coins"] = coins
    st["warm"] = False
    return st


# ------------------------------------------------------------------ grading
def _ramp(cols):
    xs = np.linspace(0, 1, len(cols)); lut = np.zeros((256, 3), np.float32)
    for c in range(3):
        lut[:, c] = np.interp(np.linspace(0, 1, 256), xs, [k[c] / 255.0 for k in cols])
    return lut


LUTS = {
    "green": _ramp([(3, 10, 8), (22, 52, 42), (80, 132, 110), (172, 206, 190), (236, 246, 240)]),
    "steel": _ramp([(4, 8, 9), (30, 44, 46), (96, 118, 120), (190, 204, 204), (240, 246, 246)]),
    "cyan": _ramp([(1, 8, 12), (6, 48, 62), (30, 140, 166), (130, 226, 245), (230, 252, 255)]),
    "brass": _ramp([(8, 5, 2), (48, 28, 8), (140, 96, 34), (232, 186, 96), (255, 244, 210)]),
}


def grade(img8, mode="green", keep=0.0, lo=2, hi=99.3, gamma=1.0):
    """luminance -> palette ramp, auto-levels by percentile (no muddy / blown shots).
    keep: fraction of the clip's own colour kept (brands, money)."""
    f = img8.astype(np.float32)
    lum = f[..., 0] * 0.299 + f[..., 1] * 0.587 + f[..., 2] * 0.114
    a, b = np.percentile(lum[::4, ::4], lo), np.percentile(lum[::4, ::4], hi)
    l = np.clip((lum - a) / max(12.0, b - a), 0, 1) ** gamma
    l = l * l * (3 - 2 * l) * 0.45 + l * 0.55              # gentle S
    out = LUTS[mode][(l * 255).astype(np.uint8)]
    if keep > 0:
        src = f / 255.0
        g = src.mean(2, keepdims=True)
        sat = np.clip(g + (src - g) * 1.4, 0, 1)
        out = out * (1 - keep) + (out * 0.4 + sat * 0.6) * keep
    return out


# ------------------------------------------------------------------ archive shots
def push_frame(fr, u, z0=1.0, z1=1.07, dx=0.0, dy=0.0, rot=0.0):
    z = lerp(z0, z1, u)
    Mx = cv2.getRotationMatrix2D((W / 2 + dx * u * W, H / 2 + dy * u * H), rot * u, z)
    return cv2.warpAffine(fr, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def arch(sh, t, u):
    a = sh["_frames"]
    k = min(len(a) - 1, int((t - sh["t0"]) * FPS * sh.get("rate", 1.0)))
    fr = np.asarray(a[k])
    fr = push_frame(fr, u, sh.get("z0", 1.0), sh.get("z1", 1.07), sh.get("dx", 0.0), sh.get("dy", 0.0), sh.get("rot", 0.0))
    return grade(fr, sh.get("grade", "green"), sh.get("keep", 0.0), gamma=sh.get("gamma", 1.0))


# ------------------------------------------------------------------ machine shots
_BASE = None
FROG_PAL = None
ORA_PAL = {"paper": "#0b1512", "skin": "#a9c2b2", "skin_shade": "#4f6c5f", "suit": "#16221f", "suit_shade": "#0d1513",
           "hair": "#e4eee9", "hair_shade": "#9fb3aa", "brow": "#1d2724", "frame": "#090c0b", "lens": "#bff6ff",
           "cheek": "#6f8e7e", "nose": "#9ab4a5", "tie": "#2f4c43", "tie_dot": "#89a99b", "shirt": "#bccbc4",
           "mouth": "#1b0f0d", "teeth": "#d9e0d4", "hand": "#a9c2b2", "ink": "#060908"}


def base():
    global _BASE
    if _BASE is None: _BASE = M.build_base()
    return _BASE


def porthole_feed(img, cam, P, feed, ft, grade_mode="green", keep=0.0):
    """paste an archive frame (square, feed[k]) into a porthole of the machine."""
    if feed is None: return
    cx, cy, r = P
    q = cam.P(cx, cy); R = cam.L(r + 4)
    if q[0] + R < 0 or q[1] + R < 0 or q[0] - R > W or q[1] - R > H or R < 4: return
    k = min(len(feed) - 1, int(ft * FPS))
    src = grade(np.asarray(feed[k]), grade_mode, keep)
    d = int(2 * R) + 2
    tile = cv2.resize(src, (d, d), interpolation=cv2.INTER_LINEAR)
    x0, y0 = int(q[0] - R), int(q[1] - R)
    mk = np.zeros((d, d), np.float32); cv2.circle(mk, (d // 2, d // 2), int(R), 1.0, -1, cv2.LINE_AA)
    # glass: darker rim, a glint
    yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
    rr = np.sqrt((xx - d / 2) ** 2 + (yy - d / 2) ** 2) / max(R, 1)
    tile = tile * (1.0 - 0.55 * np.clip(rr - 0.6, 0, 1) / 0.4)[..., None]
    gl = np.exp(-(((xx - d * 0.32) * 0.7 + (yy - d * 0.3)) ** 2) / (2 * (d * 0.05) ** 2)) * (rr < 0.95)
    tile = tile + gl[..., None] * 0.18
    xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + d), min(H, y0 + d)
    if xb <= xa or yb <= ya: return
    sub = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    m = mk[sub][..., None]
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - m) + tile[sub] * m


def frog_layer(img, cam, t, heat):
    """render the cast frog-in-pot into the boiler box (cutout medium, under the machine light)."""
    x0, y0, x1, y1 = M.FROG_BOX_W
    fb = C.FROG_BOX
    q0 = cam.P(x0, y0); q1 = cam.P(x1, y1)
    if q1[0] < 0 or q1[1] < 0 or q0[0] > W or q0[1] > H: return img
    s = (q1[0] - q0[0]) / (fb[2] - fb[0])
    view = (s, q0[0] - fb[0] * s, q0[1] - fb[1] * s)
    cv_ = C.Canvas(W, H, bg=np.clip(img, 0, 1).astype(np.float32))
    try:
        C.render(cv_, C.frog(t, heat=heat, pot="enamel", lid=0.0), "cutout", view, t=t,
                 pal={"pot": "#5d7f86", "pot_shade": "#3b565c", "pot_in": "#203236", "water": "#59d6f0", "water_hi": "#d4fbff"})
    except ValueError:
        return img
    return cv_.rgb


def hand_parts(t, grip_rot=0.0, lift=0.0, can=False):
    ps = C.oracle_hand_can(t, lift=lift)
    if not can:
        ps = [p for p in ps if not p.name.startswith("can")]
    return ps


def hand_layer(img, view, t, rot=0.0, lift=0.0, can=False, pivot=(500, 520)):
    ps = hand_parts(t, lift=lift, can=can)
    if rot: ps = C.place(ps, 0, 0, 1.0, rot, pivot)
    cv_ = C.Canvas(W, H, bg=np.clip(img, 0, 1).astype(np.float32))
    C.render(cv_, ps, "cutout", view, t=t, pal=dict(ORA_PAL, suit="#0c1412", shirt="#9fb2aa", can="#7a1f33"))
    return cv_.rgb


def machine_view(t, cam, feeds=None, st=None, frog=True):
    """the running machine through camera cam -> float HxWx3."""
    st = st or state(t)
    img8 = M.base_view(base(), cam)
    img8 = np.ascontiguousarray(img8)
    M.draw_dynamic(img8, cam, st)
    img = img8.astype(np.float32) / 255.0
    M.draw_sink(img, cam, st)
    feeds = feeds or {}
    if "p1" in feeds: porthole_feed(img, cam, M.P1, *feeds["p1"])
    if "p2" in feeds: porthole_feed(img, cam, M.P2, *feeds["p2"])
    if frog: img = frog_layer(img, cam, t, st["heat"])
    # live lamps: relay glow + burner flame light + water glints
    x0, y0, x1, y1 = M.RELAY
    on = st["relays"].mean()
    M.glow(img, cam, ((x0 + x1) / 2, (y0 + y1) / 2), 700, M.LAMP, 0.10 * on)
    M.glow(img, cam, (3590, 1990), 380, (255, 150, 60), 0.10 + 0.35 * st["heat"])
    for (x, y, ph) in st["coins"][:12]:
        M.glow(img, cam, (x, y), 60, M.BRASS_H, 0.25)
    return img


def flood(img, lvl, t):
    """the room fills: below the waterline the picture is refracted, darkened and cyan."""
    if lvl <= 0.003: return img
    yl = int(H * (1 - lvl))
    yl = max(0, min(H - 1, yl))
    sub = img[yl:]
    hh = sub.shape[0]
    yy, xx = np.mgrid[0:hh, 0:W].astype(np.float32)
    dx = 6 * np.sin(yy / 23 + t * 3.1) + 4 * np.sin(xx / 57 - t * 2.3)
    dy = 3 * np.sin(xx / 41 + t * 2.7)
    ref = cv2.remap(sub.astype(np.float32), xx + dx, np.clip(yy + dy, 0, hh - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    depth = (yy / max(1, H * 0.5))[..., None]
    cyan = np.array([0.05, 0.35, 0.42], np.float32)
    ref = ref * (0.75 - 0.35 * np.clip(depth, 0, 1)) + cyan * (0.25 + 0.2 * np.clip(depth, 0, 1))
    caust = (np.sin(xx / 17 + t * 4 + np.sin(yy / 13)) * np.sin(yy / 19 - t * 3 + np.sin(xx / 23))) ** 2
    ref += (caust * 0.08)[..., None] * np.array([0.6, 1.0, 1.0], np.float32)
    out = img.copy(); out[yl:] = ref
    # meniscus: broken glint + a dark band under it
    surf = yl + (3 * np.sin(np.arange(W) / 31 + t * 5)).astype(int)
    for x in range(0, W, 2):
        y = surf[x]
        if 0 <= y < H - 6:
            out[y:y + 2, x:x + 2] = np.clip(out[y:y + 2, x:x + 2] + 0.35 * (0.5 + 0.5 * math.sin(x * 0.11 + t * 9)), 0, 1)
            out[y + 3:y + 9, x:x + 2] *= 0.75
    return out


# ------------------------------------------------------------------ the Oracle
LENS_C = [(396.0, 452.0), (604.0, 452.0)]


def lens_polys(ps):
    """lens outlines in char units, read from the cast parts themselves (cast.py is revised
    concurrently, so the glasses' geometry is never assumed)."""
    out = {}
    for p in ps:
        if p.name in ("lens-1", "lens1"):
            g = p.geom if not isinstance(p.geom, list) else p.geom[0]
            out[-1 if p.name == "lens-1" else 1] = np.asarray(g, np.float64)
    return out


def lens_centres(t=1.0):
    lp = lens_polys(C.oracle(t, "oracle", breathe=False))
    c = {k: v.mean(0) for k, v in lp.items()}
    if not c: c = {-1: np.array([396.0, 452.0]), 1: np.array([604.0, 452.0])}
    return c


def oracle_face(t, view, lens_img=None, flare=0.0, under=1.0, persp=0.10, grin=None, bg=None):
    """the sinister bust: oracle expr (opaque lenses), lit from below by the sink water,
    the machine running in his lenses; low-angle keystone."""
    over = {}
    if grin is not None: over["grin"] = grin
    ps = C.oracle(t, "oracle", breathe=False, look=(0, 0), **over)
    bgi = bg if bg is not None else np.zeros((H, W, 3), np.float32) + np.array([0.012, 0.03, 0.026], np.float32)
    cv_ = C.Canvas(W, H, bg=bgi.astype(np.float32))
    C.render(cv_, ps, "cutout", view, t=t, pal=ORA_PAL)
    img = cv_.rgb
    s, tx, ty = view
    # lenses: the machine, mirrored, cold, plus a white flare on the beat
    LP = lens_polys(ps)
    for sgn in LP:
        pts = (LP[sgn] * s + (tx, ty)).astype(np.float32)
        x0, y0 = np.floor(pts.min(0)).astype(int); x1, y1 = np.ceil(pts.max(0)).astype(int)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if xb - xa < 4 or yb - ya < 4: continue
        mk = np.zeros((H, W), np.uint8)
        cv2.fillPoly(mk, [np.int32(pts * 16)], 255, cv2.LINE_AA, 4)
        m = (mk[ya:yb, xa:xb].astype(np.float32) / 255)[..., None]
        if lens_img is not None:
            li = cv2.resize(lens_img[:, ::-1] if sgn > 0 else lens_img, (x1 - x0, y1 - y0))
            li = li[ya - y0:yb - y0, xa - x0:xb - x0]
            cur = img[ya:yb, xa:xb]
            mix = 0.72 * li + 0.6 * cur
            img[ya:yb, xa:xb] = cur * (1 - m) + mix * m
        if flare > 0:
            img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - m * flare) + m * flare * np.array([0.92, 1.0, 1.0], np.float32)
        # glint streak (the only highlight)
        yy, xx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
        cxl, cyl = pts.mean(0)
        g = np.exp(-(((xx - cxl) + (yy - cyl) * 0.9 + 0.25 * (x1 - x0)) ** 2) / (2 * (0.05 * (x1 - x0)) ** 2))
        img[ya:yb, xa:xb] += (g[..., None] * m * 0.45)
    # underlight: bright cold from below, the top falls into the dark
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    lightk = 0.20 + 1.05 * (yy ** 1.6) * under
    tint = np.array([0.82, 1.0, 1.02], np.float32)
    img = img * lightk * tint
    if persp:
        src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        dst = np.float32([[W * persp, -H * 0.04], [W * (1 - persp), -H * 0.04], [W * (1 + persp * 0.5), H], [-W * persp * 0.5, H]])
        Pm = cv2.getPerspectiveTransform(src, dst)
        img = cv2.warpPerspective(img, Pm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                                  borderValue=(0.012, 0.03, 0.026))
    return img


_SIL = {}


def shadow_mask(t, turn=0.0):
    """the Oracle from behind as a silhouette mask in a 1000x1100 char box at 1x (cached per turn)."""
    key = round(turn, 2)
    if key not in _SIL:
        w, h = 900, 990
        cv_ = C.Canvas(w, h, bg=np.ones((h, w, 3), np.float32))
        C.render(cv_, C.oracle_back(0.0, turn=turn), "silhouette", C.fit(C.ORACLE_BOX, w, h, 0.02), t=0.0,
                 pal={"paper": "#ffffff"}, opts={"rim_light": 0.0})
        m = 1 - cv_.rgb.mean(2)
        _SIL[key] = np.clip(m * 1.3, 0, 1).astype(np.float32)
    return _SIL[key]


def apply_shadow(img, cx, cy, h, k=0.78, blur=6, turn=0.0):
    m = shadow_mask(0, turn)
    s = h / m.shape[0]
    mw, mh = int(m.shape[1] * s), int(m.shape[0] * s)
    if mw < 2 or mh < 2: return img
    mm = cv2.resize(m, (mw, mh), interpolation=cv2.INTER_AREA)
    if blur: mm = cv2.GaussianBlur(mm, (0, 0), blur)
    x0, y0 = int(cx - mw / 2), int(cy - mh / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + mw), min(H, y0 + mh)
    if xb <= xa or yb <= ya: return img
    sub = mm[ya - y0:yb - y0, xa - x0:xb - x0][..., None]
    img = img.copy(); img[ya:yb, xa:xb] *= (1 - k * sub)
    return img


# ------------------------------------------------------------------ typed card (lyric of record, diegetic)
def card_plate(t, u, text1, text2):
    from PIL import Image, ImageDraw, ImageFont
    img = np.zeros((H, W, 3), np.float32) + np.array([0.03, 0.07, 0.06], np.float32)
    v = M.Cam(700, 300, 1100)
    img = M.base_view(base(), v).astype(np.float32) / 255.0 * 0.55
    cw, ch = 980, 440
    card = Image.new("RGB", (cw, ch), (214, 216, 200))
    d = ImageDraw.Draw(card)
    f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 46)
    f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 64)
    rng = np.random.default_rng(42)
    for r in range(10):              # punched columns (data no one reads)
        for c in range(70):
            if rng.random() < 0.12:
                d.rectangle((24 + c * 13.4, 300 + r * 12, 30 + c * 13.4, 308 + r * 12), fill=(30, 40, 36))
    d.polygon([(0, 0), (40, 0), (0, 40)], fill=(10, 20, 17))
    # the line types itself, a character per measured beat-fraction
    n1 = len(text1); n2 = len(text2)
    k = int(min(1.0, u * 1.6) * (n1 + n2))
    d.text((40, 52), text1[:min(k, n1)], font=f1, fill=(28, 34, 30))
    d.text((40, 150), text2[:max(0, k - n1)], font=f2, fill=(14, 18, 16))
    arr = np.asarray(card).astype(np.float32) / 255.0
    # card slides up into the slot of the machine
    y = int(lerp(H * 0.30, -ch * 0.10, ease(max(0, (u - 0.55) / 0.45))))
    src = np.float32([[0, 0], [cw, 0], [cw, ch], [0, ch]])
    x0 = (W - cw) / 2
    dst = np.float32([[x0 + 20, y], [x0 + cw - 20, y + 8], [x0 + cw + 10, y + ch + 30], [x0 - 10, y + ch + 22]])
    Pm = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(arr, Pm, (W, H))
    mk = cv2.warpPerspective(np.ones((ch, cw), np.float32), Pm, (W, H))[..., None]
    shadow = cv2.GaussianBlur(np.roll(mk[..., 0], 18, 0), (0, 0), 14)[..., None]
    img = img * (1 - 0.6 * shadow)
    lit = 0.65 + 0.45 * np.linspace(1, 0, H, dtype=np.float32)[:, None, None]
    img = img * (1 - mk) + warped * mk * lit * np.array([0.88, 1.0, 0.95], np.float32)
    # the slot plate across the top: the card disappears into it
    img[:int(H * 0.12)] = img[:int(H * 0.12)] * 0.0 + np.array([0.10, 0.15, 0.14], np.float32)
    img[int(H * 0.12):int(H * 0.12) + 6] = np.array([0.55, 0.62, 0.6], np.float32)
    img[int(H * 0.12) + 6:int(H * 0.12) + 30] *= 0.35
    return img


# ------------------------------------------------------------------ the cut list
# (target s, kind, params).  Cut times snap to the strongest measured onset within +-0.15 s.
def CAMS(name):
    return dict(
        wide=(2400, 1350, 4800), clocktop=(4420, 330, 560), relays=(2250, 1230, 1700), relays_cu=(1900, 1010, 640),
        p1=(650, 640, 1050), tube=(1300, 300, 1500), gauges=(3600, 640, 1100), gauge0=(3370, 420, 520),
        sink=(2250, 2170, 1500), sink_cu=(2250, 2170, 800), conveyor=(1450, 720, 1000), hopper=(2250, 480, 1300),
        frog=(3590, 1560, 1250), frog_cu=(3600, 1420, 760), knob=(3590, 2240, 640), p2=(820, 2060, 1250),
        intake=(900, 900, 2200), upper=(2300, 700, 3000))[name]


def mcam(a, b, u, rot=0.0):
    A, B = CAMS(a) if isinstance(a, str) else a, CAMS(b) if isinstance(b, str) else b
    e = ease(u)
    w = math.exp(lerp(math.log(A[2]), math.log(B[2]), e))
    return M.Cam(lerp(A[0], B[0], e), lerp(A[1], B[1], e), w, rot=rot)


SHOTS = [
    # ---- ACT I . THE STRUCTURE (0 - 18.08): the machine wakes, part by part
    (0.00, "mach", dict(a=(4420, 2150, 520), b=(4420, 2190, 430), lamp_on=0.73, act="I")),
    (1.97, "mach", dict(a="relays_cu", b=(1960, 1020, 560))),
    (3.60, "mach", dict(a="p1", b=(650, 640, 860), p1=("693dc5be", 1.0))),
    (5.25, "arch", dict(cid="2ef1396a", tin=0.4, z0=1.0, z1=1.08)),
    (7.43, "mach", dict(a=(2250, 1150, 2100), b="wide", p1=("693dc5be", 3.0), p2=("8d13b8fc", 0.5, "brass", 0.25))),
    (9.07, "mach", dict(a=(800, 300, 1400), b=(2100, 330, 1400), p1=("18687afb", 1.0))),
    (11.39, "mach", dict(a="gauges", b=(3600, 640, 900))),
    (13.17, "arch", dict(cid="fb98eb71", tin=4.0, z0=1.04, z1=1.12)),
    (14.86, "mach", dict(a=(2250, 1650, 1700), b="sink")),
    (16.88, "arch", dict(cid="aebd6237", tin=1.0, grade="cyan", z0=1.0, z1=1.25, rot=25)),
    # ---- ACT II . THE MACHINE RUNS (18.08 - 40.38): the beat; it swallows workers, pays coins
    (18.08, "mach", dict(a=(1300, 900, 2600), b="upper", p1=("2a3b3410", 0.5), act="II")),
    (19.68, "arch", dict(cid="d2ed8576", tin=1.2, z1=1.10)),
    (21.20, "mach", dict(a=(1250, 980, 900), b=(1680, 470, 900))),
    (22.52, "arch", dict(cid="5a8ed43b", tin=0.8)),
    (23.79, "mach", dict(a="hopper", b=(2250, 560, 950))),
    (25.03, "arch", dict(cid="88b6baf2", tin=2.0, dx=0.03)),
    (26.64, "mach", dict(a="frog", b=(3600, 1500, 1050))),
    (28.24, "arch", dict(cid="0ad9d726", tin=0.3)),
    (29.66, "mach", dict(a="p2", b=(760, 2120, 1000), p2=("8d13b8fc", 1.0, "brass", 0.3))),
    (30.56, "arch", dict(cid="6f4290de", tin=0.3, grade="brass", keep=0.2, money=True)),
    (31.09, "mach", dict(a="relays", b=(2250, 1230, 1400), flashall=True)),
    (31.81, "arch", dict(cid="5b5fe38d", tin=0.3, grade="brass", keep=0.35, money=True)),
    (32.52, "shadow", dict(a=(2300, 1100, 3400), b=(2300, 1150, 3000))),
    (33.95, "arch", dict(cid="db558592", tin=1.0, money=True, grade="steel")),
    (34.67, "can", dict(a=(3600, 700, 1300), b=(3600, 680, 1150))),
    (35.38, "burner", dict(r0=0.0, r1=-0.9)),
    (36.27, "mach", dict(a="frog_cu", b=(3600, 1400, 640))),
    (37.18, "arch", dict(cid="b4153531", tin=1.5, z1=1.12, grade="green", keep=0.12)),
    (38.80, "arch", dict(cid="54555588", tin=1.6, z1=1.06)),
    # ---- ACT III . WHERE IS RESPONSIBILITY? (40.38 - 63.62): the question is fed in; the room floods
    (40.38, "arch", dict(cid="0198608c", tin=0.3, z1=1.1, act="III")),
    (41.45, "mach", dict(a=(650, 640, 900), b=(650, 640, 720), p1=("18687afb", 4.0))),
    (42.52, "card", dict(l1="BUT WE HAVE TO KNOW:", l2="WHERE IS RESPONSIBILITY?")),
    (44.13, "mach", dict(a="gauges", b=(3600, 640, 1000), shake=1.0)),
    (45.38, "mach", dict(a="gauge0", b=(3370, 430, 440))),
    (46.28, "arch", dict(cid="f221f77a", tin=0.5, grade="brass", keep=0.2, money=True)),
    (46.80, "mach", dict(a="p2", b=(700, 2160, 900), p2=("ed6c2a94", 0.2, "brass", 0.35))),
    (47.69, "arch", dict(cid="4ac66a9f", tin=0.5, grade="brass", keep=0.2, money=True)),
    (48.07, "arch", dict(cid="9af58e95", tin=3.0, money=True, grade="steel")),
    (48.77, "arch", dict(cid="4c951b23", tin=3.0, money=True, grade="steel", z1=1.12)),
    (49.31, "arch", dict(cid="c2a64396", tin=2.0)),
    (49.85, "mach", dict(a=(1350, 850, 1300), b=(1550, 650, 1100))),
    (50.39, "arch", dict(cid="2293f718", tin=2.0, z1=1.12)),
    (50.92, "arch", dict(cid="d1a53bd9", tin=0.5)),
    (51.46, "mach", dict(a="hopper", b=(2250, 600, 900))),
    (51.99, "arch", dict(cid="91eea98b", tin=0.5, grade="brass", keep=0.1, money=True)),
    (52.51, "mach", dict(a="wide", b=(2400, 1300, 3800))),
    (53.24, "arch", dict(cid="ed6c2a94", tin=1.0, grade="brass", keep=0.3, money=True)),
    (54.06, "drain", dict()),
    (55.37, "arch", dict(cid="f9d2bac5", tin=7.5, grade="cyan", z0=1.0, z1=1.35)),
    (56.10, "arch", dict(cid="7346d01a", tin=1.2, grade="cyan", keep=0.1)),
    (56.99, "face", dict(v0=(1.55, 0.50, 0.34), v1=(1.85, 0.50, 0.31))),
    (58.60, "sip", dict()),
    (59.13, "glasses", dict()),
    (60.02, "arch", dict(cid="b60d2e57", tin=13.0, keep=0.25, brand=True)),
    (60.38, "arch", dict(cid="8fc42ff9", tin=0.5, keep=0.3, brand=True)),
    (60.73, "arch", dict(cid="96beebf8", tin=2.5, keep=0.3, brand=True)),
    (61.09, "arch", dict(cid="f942c683", tin=17.2, keep=0.3, brand=True)),
    (61.45, "arch", dict(cid="edfe5b00", tin=5.0, keep=0.2, brand=True)),
    (61.81, "arch", dict(cid="ef293afc", tin=3.0, keep=0.3, brand=True)),
    (62.16, "arch", dict(cid="c511aae4", tin=6.0, keep=0.25, brand=True)),
    (62.52, "burner", dict(r0=-0.9, r1=-1.9, close=True)),
    (63.04, "arch", dict(cid="35524093", tin=0.6, grade="brass", keep=0.35, z1=1.12)),
    # ---- ACT IV . WHO IS RESPONSIBLE (63.62 - end): the machine is running inside his lenses
    (63.62, "mach", dict(a=(3600, 1350, 560), b=(3600, 1380, 760), act="IV")),
    (64.70, "reveal", dict()),
    (66.28, "lens", dict(z0=1.0, z1=1.6)),
    (67.83, "lensend", dict()),
    (END_AUDIBLE, "black", dict()),
]


def build_cuts():
    cuts = []
    for i, (t, kind, p) in enumerate(SHOTS):
        if i == 0 or kind == "black":
            tt, s_ = t, 0.0
        else:
            tt, s_ = snap(t)
        cuts.append(dict(p, kind=kind, t0=tt, strength=round(s_, 2), target=t))
    for i, c in enumerate(cuts):
        c["t1"] = cuts[i + 1]["t0"] if i + 1 < len(cuts) else DUR
    return cuts


CUTS = build_cuts()
ACCENTS = [float(t) for t, s in zip(ON_T, ON_S) if s >= 1.0]


def prepare():
    """decode every archive segment used (cached .npy) - archive shots and porthole feeds."""
    for c in CUTS:
        d = c["t1"] - c["t0"] + 0.1
        if c["kind"] == "arch":
            c["_frames"] = S.frames(c["cid"], c["tin"], d, W, H, rate=c.get("rate", 1.0))
        for pk in ("p1", "p2"):
            if pk in c:
                cid, tin = c[pk][0], c[pk][1]
                c["_" + pk] = S.frames(cid, tin, d + 0.2, 480, 480)


def shot_at(t):
    for c in CUTS:
        if c["t0"] <= t < c["t1"]: return c
    return CUTS[-1]


# ------------------------------------------------------------------ frame
_GRAIN = None


def grain_tile(fi):
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(3)
        _GRAIN = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7) for _ in range(6)]
    return _GRAIN[fi % 6]


def lamp_k(t, c):
    if c.get("lamp_on") is not None:
        lo = c["lamp_on"]
        if t < lo: return 0.18 + 0.1 * (t / lo)
        return 0.35 + 0.65 * sstep(lo, lo + 0.25, t) * (0.85 + 0.15 * (math.sin(t * 37) > -0.3))
    return 1.0


def feeds_for(c, t):
    f = {}
    for pk in ("p1", "p2"):
        if "_" + pk in c:
            spec = c[pk]
            f[pk] = (c["_" + pk], t - c["t0"], spec[2] if len(spec) > 2 else "green", spec[3] if len(spec) > 3 else 0.0)
    return f


def render_shot(c, t):
    u = (t - c["t0"]) / max(1e-3, c["t1"] - c["t0"])
    k = c["kind"]
    if k == "arch":
        return arch(c, t, u)
    if k == "black":
        return np.zeros((H, W, 3), np.float32)
    if k == "mach":
        cam = mcam(c["a"], c["b"], u)
        if c.get("shake"):
            sh = c["shake"] * max(0, 1 - u * 1.5)
            cam.ox += 30 * sh * math.sin(t * 61); cam.oy += 22 * sh * math.sin(t * 47)
        st = state(t)
        if c.get("flashall"): st["relays"] = (np.random.default_rng(int(t * 24)).random((4, 10)) > 0.25).astype(float)
        img = machine_view(t, cam, feeds_for(c, t), st)
        img = img * lamp_k(t, c)
        return flood(img, flood_at(t), t)
    if k == "shadow":
        cam = mcam(c["a"], c["b"], u)
        img = machine_view(t, cam, None) * 1.45
        # the shadow slides in from the right and grows as he comes to the lamp
        cx = lerp(W * 1.3, W * 0.62, ease(min(1, u * 1.6))); hh = lerp(H * 0.95, H * 1.35, ease(u))
        img = apply_shadow(img, cx, H * 0.42 + hh * 0.18, hh, k=0.86, blur=5, turn=0.15 * math.sin(u * 3))
        return img
    if k == "can":
        cam = mcam(c["a"], c["b"], u)
        img = machine_view(t, cam, None)
        # his hand comes down out of the dark with the can and sets it on the gauge cabinet
        drop = 1 - ease(min(1, u * 1.8))
        view = (0.62, W * 0.42, H * 0.02 - 420 * drop)
        img = apply_shadow(img, W * 0.18, H * 0.5, H * 1.5, k=0.55, blur=14)
        return hand_layer(img, view, t, lift=0.15 * drop, can=True)
    if k == "burner":
        close = c.get("close", False)
        cam = M.Cam(3590, 2230 if not close else 2260, 700 if not close else 520)
        st = state(t)
        img = machine_view(t, cam, None, st)
        kx, ky = cam.P(M.KNOB[0], M.KNOB[1]); s = cam.L(M.KNOB[2]) / 150.0
        rot = lerp(c["r0"], c["r1"], ease(u * 1.3))
        view = (s * 1.25, kx - 500 * s * 1.25, ky - 540 * s * 1.25)
        img = hand_layer(img, view, t, rot=rot)
        img = apply_shadow(img, W * 0.75, H * 0.3, H * 2.0, k=0.35, blur=20)
        return img
    if k == "card":
        return card_plate(t, u, c["l1"], c["l2"])
    if k == "drain":
        # straight down into the vortex: everything that went in comes round and goes down
        st = state(t); st["spin"] = 4.0 * u * u
        w = math.exp(lerp(math.log(1500), math.log(520), ease(u)))
        cam = M.Cam(2250, 2170, w, rot=-160 * u * u)
        img = machine_view(t, cam, None, st, frog=False)
        # the swallowed: slips, figures and coins spiral into the drain
        q = cam.P(2250, 2170)
        rng = np.random.default_rng(9)
        for j in range(26):
            ph = rng.random() * 6.28; r0 = rng.uniform(0.3, 1.0)
            r = r0 * (1 - u) ** 1.3 * cam.L(560)
            a = ph + (1 - r0) * 3 + u * 9 * (1.2 - r0)
            x, y = q[0] + r * math.cos(a), q[1] + r * 0.55 * math.sin(a)
            col = (0.85, 0.86, 0.79) if j % 3 == 0 else ((0.79, 0.6, 0.24) if j % 3 == 1 else (0.03, 0.05, 0.05))
            sz = max(2, cam.L(26) * (0.4 + 0.6 * r0))
            cv2.ellipse(img, (int(x), int(y)), (int(sz * 1.3), int(sz * 0.8)), math.degrees(a), 0, 360, col, -1, cv2.LINE_AA)
        return flood(img, flood_at(t), t)
    if k == "face":
        v = [lerp(a, b, ease(u)) for a, b in zip(c["v0"], c["v1"])]
        s = H / 1000 * v[0]; lc = LC_MID
        view = (s, W * v[1] - lc[0] * s, H * v[2] - lc[1] * s)
        li = machine_view(t, M.Cam(2400, 1350, 4800, W=320, H=240), None, frog=False) if False else lens_machine(t)
        fl = accent_flare(t)
        return oracle_face(t, view, li, flare=fl, under=1.0, persp=0.12)
    if k == "sip":
        img = np.zeros((H, W, 3), np.float32) + np.array([0.01, 0.025, 0.02], np.float32)
        view = (0.95, -80, -60)
        img = hand_layer(img, view, t, lift=ease(u * 1.2) * 0.9, can=True)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        return img * (0.25 + 1.0 * yy) * np.array([0.85, 1.0, 1.0], np.float32)
    if k == "glasses":
        s = H / 1000 * 3.2; lc = LC_MID
        view = (s, W * 0.5 - lc[0] * s, H * 0.47 - lc[1] * s)
        return oracle_face(t, view, lens_machine(t), flare=max(accent_flare(t), 0.9 * max(0, 1 - u * 4)), under=0.7, persp=0.04)
    if k == "reveal":
        # from the machine, pull back: it is running in his lenses
        e = ease(u)
        if u < 0.35:
            cam = mcam("wide", (2400, 1350, 5200), u / 0.35)
            img = machine_view(t, cam, None, frog=True)
            return img
        uu = (u - 0.35) / 0.65
        s = H / 1000 * lerp(7.5, 1.35, ease(uu))
        fx = lerp(LC[-1][0], LC_MID[0], ease(uu)); fy = lerp(LC[-1][1], LC_MID[1], ease(uu))
        view = (s, W * 0.5 - fx * s, H * lerp(0.5, 0.40, ease(uu)) - fy * s)
        return oracle_face(t, view, lens_machine(t), flare=0.0, under=1.0, persp=0.10 * ease(uu))
    if k == "lens":
        s = H / 1000 * lerp(1.35, 2.6, ease(u))
        fx = lerp(LC_MID[0], LC[-1][0], ease(u)); fy = lerp(LC_MID[1], LC[-1][1], ease(u))
        view = (s, W * 0.5 - fx * s, H * lerp(0.40, 0.5, ease(u)) - fy * s)
        return oracle_face(t, view, lens_machine(t), flare=echo_flare(t), under=1.0, persp=lerp(0.10, 0.04, ease(u)))
    if k == "lensend":
        s = H / 1000 * lerp(2.6, 5.5, ease(u))
        view = (s, W * 0.5 - LC[-1][0] * s, H * 0.5 - LC[-1][1] * s)
        dim = 1 - sstep(0.55, 1.0, u)
        img = oracle_face(t, view, lens_machine(t) * dim, flare=echo_flare(t), under=dim, persp=0.04)
        return img * (0.15 + 0.85 * dim)
    return np.zeros((H, W, 3), np.float32)


LC = lens_centres()
LC_MID = (LC[-1] + LC[1]) / 2
ECHOES = [66.28, 66.99, 67.83, 68.23, 69.47]


def echo_flare(t):
    f = 0.0
    for e in ECHOES:
        if 0 <= t - e < 0.6: f = max(f, 0.85 * math.exp(-(t - e) / 0.18))
    return f


def accent_flare(t):
    f = 0.0
    for e in ACCENTS:
        if 0 <= t - e < 0.5: f = max(f, 0.8 * math.exp(-(t - e) / 0.15))
    return f


_LM = {}


def lens_machine(t):
    st = state(t)
    cam = M.Cam(2400, 1350, 4800, W=480, H=480 * 9 // 16)
    img8 = np.ascontiguousarray(M.base_view(base(), cam)); M.draw_dynamic(img8, cam, st)
    img = img8.astype(np.float32) / 255.0
    M.draw_sink(img, cam, st)
    img = np.clip(img * 1.5, 0, 1)
    return img


def post(img, t, fi, c):
    # accent: exposure lift + micro push on the strongest measured onsets
    a = 0.0
    for e in ACCENTS:
        if 0 <= t - e < 0.3: a = max(a, 1 - (t - e) / 0.3)
    if a > 0 and c["kind"] not in ("black",):
        img = img * (1 + 0.22 * a)
        z = 1 + 0.015 * a
        img = cv2.warpAffine(img, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    if c["kind"] == "black":
        return np.zeros((H, W, 3), np.uint8)
    # grain (heavier on upscaled archive), vignette, gentle weave
    gk = 0.055 if c["kind"] == "arch" else 0.03
    img = img + grain_tile(fi)[..., None] * gk
    img = img * VIG
    dx = 0.6 * math.sin(fi * 1.7) ; dy = 0.5 * math.sin(fi * 2.3 + 1)
    img = cv2.warpAffine(img, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.38 * (((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2) ** 1.4)[..., None]
VIG = np.clip(VIG, 0.3, 1).astype(np.float32)


def frame(fi):
    t = fi / FPS
    c = shot_at(t)
    img = render_shot(c, t)
    return post(np.asarray(img, np.float32), t, fi, c)


# ------------------------------------------------------------------ render
_POOL_READY = False


def _init():
    prepare(); base()


def render(path):
    from multiprocessing import Pool
    prepare(); base()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = os.path.join(S.CACHE, "video.mp4")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    t0 = time.time()
    with Pool(4, initializer=_init) as pool:
        for i, fr in enumerate(pool.imap(frame, range(NF), chunksize=6)):
            p.stdin.write(fr.tobytes())
            if i % 120 == 0: print(f"  frame {i}/{NF}  {time.time() - t0:.0f}s", flush=True)
    p.stdin.close(); p.wait()
    # mux the unaltered master (whole song, 0 -> end)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-i", MASTER, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", path], check=True)
    os.remove(tmp)
    json.dump([{k: v for k, v in c.items() if not k.startswith("_")} for c in CUTS], open(os.path.join(OUT, "cuts.json"), "w"), indent=1)


def strip(path):
    """1 fps contact strip of the finished film, split so each jpg stays < ~1.5 MB."""
    from PIL import Image, ImageDraw
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", "fps=1,scale=320:180", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    n = len(raw) // (320 * 180 * 3)
    fr = np.frombuffer(raw[:n * 320 * 180 * 3], np.uint8).reshape(n, 180, 320, 3)
    per = 40; cols = 8
    for part in range(0, n, per):
        ch = fr[part:part + per]
        rows = (len(ch) + cols - 1) // cols
        im = Image.new("RGB", (cols * 324, rows * 198), (0, 0, 0)); d = ImageDraw.Draw(im)
        for i, f in enumerate(ch):
            x, y = (i % cols) * 324, (i // cols) * 198
            im.paste(Image.fromarray(f), (x, y + 16)); d.text((x + 3, y + 2), f"{part + i:02d}s", fill=(200, 230, 210))
        name = "final-strip.jpg" if part == 0 else f"final-strip-{part // per + 1}.jpg"
        im.save(os.path.join(HERE, name), quality=82)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--frames":
        prepare(); os.makedirs(os.path.join(OUT, "dbg"), exist_ok=True)
        for s_ in a[1:]:
            fi = int(round(float(s_) * FPS))
            cv2.imwrite(os.path.join(OUT, "dbg", f"f{float(s_):06.2f}.jpg"), cv2.cvtColor(frame(fi), cv2.COLOR_RGB2BGR))
    elif a and a[0] == "--strip":
        strip(os.path.join(OUT, "final.mp4"))
    else:
        render(os.path.join(OUT, "final.mp4"))
        strip(os.path.join(OUT, "final.mp4"))
