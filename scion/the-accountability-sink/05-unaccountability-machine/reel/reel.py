"""05 · The Unaccountability Machine — REEL.

Passage: master 14.40 s -> 71.471 s (end of master), 57.07 s, 1280x720, 24 fps.
Run:  python3 -I reel.py            (writes out/reel.mp4, out/cuts.json)
      python3 -I reel.py --frames 30.0 54.5   (debug stills into out/dbg/)

Three lineages fused (see REEL.md):
  * IOW:S026 Drip Music x S111 (mutation I, "the drip homeostat"): the lyric is a drip
    score. Every timed line drops volume into the frame; the water level is the running
    sum of those drops (measured line RMS), a damped 2-D wave field refracts whatever is
    under the waterline, and the only way the level comes down is the drain at
    "Where does it go?".
  * IOW:S015 Musicolour (Pask): six coloured lights, one per mel band of the master,
    each habituating (leaky integral, tau 6 s). They light the black-and-white archive.
  * OUL:99-ways-subjective x IOW:S080 Mechanical Turk: "Who is responsible..." is seen
    from inside the cabinet: the door stands open on the operator's hands, lit through it.
Every cut is snapped to a librosa onset measured from the master (out/cuts.json).
Archive is candidate, rights unchecked. Hands, machines, water only: no faces.
"""
import os, sys, json, subprocess, math
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "sweep"))
import harness  # noqa: E402

FILM = "05"
FPS = 24
W, H = 1280, 720
T0 = 14.40
T1 = 71.471            # master duration (beatgrids.json)
DUR = T1 - T0
CLIPS = os.path.join(HERE, "out", "clips")
CACHE = os.path.join(HERE, "out", "cache")
os.makedirs(CACHE, exist_ok=True)
META = json.load(open(os.path.join(CLIPS, "meta.json")))
CUES = harness.CUES[FILM]["lines"]

# ------------------------------------------------------------------ audio (measured)
import librosa  # noqa: E402
Y, SR = librosa.load(os.path.join(ROOT, ".masters", "05.ogg"), sr=22050, mono=True)
HOP = 256
ENV = librosa.onset.onset_strength(y=Y, sr=SR, hop_length=HOP)
ON_T = librosa.onset.onset_detect(onset_envelope=ENV, sr=SR, hop_length=HOP, units="time")
ON_S = ENV[librosa.time_to_frames(ON_T, sr=SR, hop_length=HOP)] / np.percentile(ENV, 99.5)
RMS = librosa.feature.rms(y=Y, hop_length=HOP)[0]
RMS_T = librosa.times_like(RMS, sr=SR, hop_length=HOP)
RMSN = RMS / RMS.max()
MEL = librosa.feature.melspectrogram(y=Y, sr=SR, hop_length=512, n_mels=64)
MEL_T = librosa.times_like(MEL[0], sr=SR, hop_length=512)
BANDS = [(0, 4), (4, 10), (10, 18), (18, 28), (28, 42), (42, 64)]


def rms_at(t):
    return float(RMSN[min(len(RMSN) - 1, np.searchsorted(RMS_T, t))])


def snap(t, win=0.15):
    """Nearest-strongest measured onset within +-win of t (strength-weighted)."""
    m = np.abs(ON_T - t) <= win
    if not m.any():
        return float(t), 0.0
    idx = np.where(m)[0]
    k = idx[np.argmax(ON_S[idx] - 0.8 * np.abs(ON_T[idx] - t))]
    return float(ON_T[k]), float(ON_S[k])


# ---------------------------------------------------- Musicolour (IOW:S015), measured
def musicolour():
    e = []
    for a, b in BANDS:
        d = librosa.power_to_db(MEL[a:b].mean(0) + 1e-10)
        lo, hi = np.percentile(d, 10), np.percentile(d, 99)
        e.append(np.clip((d - lo) / (hi - lo), 0, 1))
    e = np.array(e)                                # 6 x frames
    ts = T0 + np.arange(int(DUR * FPS) + 2) / FPS
    E = np.array([np.interp(ts, MEL_T, x) for x in e])
    Hb = np.zeros_like(E)
    O = np.zeros_like(E)
    h = E[:, 0].copy() * 0.5
    for i in range(E.shape[1]):
        h += (E[:, i] - h) / (6.0 * FPS)           # leaky integral, tau = 6 s
        Hb[:, i] = h
        O[:, i] = np.minimum(0.85, E[:, i] ** 1.5 / (h + 0.18) * 0.55)  # energy / habituation
    return O


MC = musicolour()
POOL_RGB = np.array([(1.0, 0.22, 0.10), (1.0, 0.52, 0.12), (1.0, 0.82, 0.42),
                     (0.30, 0.90, 0.70), (0.28, 0.48, 1.0), (0.78, 0.38, 1.0)], np.float32)
LW, LH = 160, 90
_yy, _xx = np.mgrid[0:LH, 0:LW].astype(np.float32)


def light_map(fi, t):
    L = np.zeros((LH, LW, 3), np.float32)
    for k in range(6):
        ph = 0.11 * t * (1 + 0.17 * k) + k * 1.047
        cx = LW * (0.5 + 0.42 * math.sin(ph + 0.6 * k))
        cy = LH * (0.5 + 0.38 * math.sin(1.37 * ph + 2.1 * k))
        r = LW * (0.30 + 0.05 * math.sin(0.5 * t + k))
        g = np.exp(-((_xx - cx) ** 2 + (_yy - cy) ** 2) / (2 * r * r))
        L += (MC[k, fi] * 1.5) * g[..., None] * POOL_RGB[k]
    L += np.array([0.50, 0.47, 0.43], np.float32) * 0.36
    return cv2.resize(L, (W, H), interpolation=cv2.INTER_LINEAR)


# ------------------------------------------------------------------ the cut list
# (approx song time, clip, clip in-point s, rate, note). Cut times are SNAPPED to onsets.
PLAN = [
    (14.40, "093bcd57", 0.4, 1.0, "faucet drips (open: 'He calls it a sink')"),
    (16.88, "1f2bdd85", 0.0, 0.8, "an empty sink drain ('septic tank')"),
    (18.08, "fb98eb71", 4.0, 1.0, "beat enters: hands lacing relay wiring"),
    (20.93, "0ad9d726", 0.3, 1.0, "hand probing a relay bank"),
    (23.08, "6ba0c937", 0.5, 1.0, "tap filling a tin trough"),
    (25.03, "51f9f132", 0.0, 1.0, "hand at a lamp/jack panel"),
    (27.18, "17f3a803", 21.0, 1.0, "lever-key panel, coiled cord (repair: was keyset)"),
    (28.58, "17f3a803", 11.3, 1.0, "the whole relay rack (repair: was keyset)"),
    (29.66, "7c421a3a", 1.0, 1.0, "rushing water (accent 1.21)"),
    (30.56, "0198608c", 0.5, 1.0, "adding-machine keys (accent 1.58) -- keyset 1 of 2"),
    (31.09, "3b200206", 3.5, 1.0, "lit water channels (accent 1.62) (repair: in-point past the dark head)"),
    (32.52, "b3ef2f32", 0.0, 1.0, "black pool spreads ('And you know, Warren Buffett')"),
    (33.95, "302f6306", 2.0, 1.0, "network map ('poster child')"),
    (35.38, "39d31cbb", 0.5, 0.8, "a tap fills a pot (repair: was the muddy riveted panel)"),
    (37.18, "42430e14", 0.5, 0.8, "bubbles to the drain (quiet before the questions)"),
    (40.37, "a4109b03", 0.0, 1.0, "'Mr. Buffett, I'm sorry, I'll be brief' -- keyset 2 of 2"),
    (42.52, "ff84179e", 0.0, 1.0, "'where is responsibility?' pen at the board, then the dial"),
    (45.38, "c94eee31", 0.0, 1.0, "hands at dials"),
    (46.28, "9d994bbe", 0.0, 0.9, "'a lot of money moving around': a hand on the ticket book (repair: was keys)"),
    (47.69, "fb98eb71", 9.0, 1.0, "a hand sweeps the cable fan (repair: was keypad)"),
    (49.13, "6b8a18e6", 0.0, 1.0, "'a lot of people involved'"),
    (50.55, "302f6306", 9.5, 1.0, "the network line runs coast to coast (repair: was keyset+rack)"),
    (51.99, "4774c7f6", 0.0, 1.0, "'profit being extracted'"),
    (53.24, "48efa02c", 0.0, 1.0, "a sink takes it"),
    (54.06, "4104a81c", 14.0, 1.0, "VORTEX: 'Where does it go?' -- the real drain swirls the picture away (no type)"),
    (56.99, "5ffb1786", 0.0, 1.0, "'I know you're a busy man'"),
    (58.60, "42430e14", 9.3, 1.0, "a piston plunges into the bubbling well (repair: was keyset)"),
    (60.02, "9d994bbe", 5.3, 1.0, "'You have a lot of investments'"),
    (61.28, "7c421a3a", 3.5, 1.0, "rushing water"),
    (62.52, "3b200206", 5.0, 1.0, "'But we really need to know': the channels brim"),
    (63.51, "fb98eb71", 0.0, 0.8, "CABINET: the door is open, the operator's hands lace the wiring"),
    (66.28, "17f3a803", 16.8, 0.75, "CABINET, echo 'machine...': a hand writes beside the dial"),
]
CROPS = {"4774c7f6": (0.25, 0.0, 1.0, 1.0)}
GAIN = {"3b200206": 0.85, "4774c7f6": 1.9, "48efa02c": 1.3, "42430e14": 1.15, "b3ef2f32": 0.85}  # set by eye from reel-strip.jpg
VORTEX_ID, CABINET_START = 24, 30


def build_cuts():
    cuts = []
    for k, (t, cid, cin, rate, note) in enumerate(PLAN):
        if k == 0:
            ts, s = T0, 0.0
        else:
            ts, s = snap(t)
        cuts.append(dict(k=k, t=round(ts, 3), onset_strength=round(s, 2), clip=cid, clip_in=cin,
                         rate=rate, note=note))
    for k in range(len(cuts)):
        cuts[k]["t_end"] = cuts[k + 1]["t"] if k + 1 < len(cuts) else T1
    return cuts


CUTS = build_cuts()

# ------------------------------------------------------------------ footage
_FR = {}


def frames(cid, cin, need):
    key = f"{cid}_{cin:.2f}_{need:.2f}"
    if key in _FR:
        return _FR[key]
    p = os.path.join(CACHE, key + ".npy")
    if not os.path.exists(p):
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{cin:.3f}", "-i", os.path.join(CLIPS, cid + ".mp4"),
               "-t", f"{need:.3f}", "-vf", "scale=640:480,format=gray", "-f", "rawvideo", "-"]
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.uint8)
        a = a[: len(a) // (640 * 480) * 640 * 480].reshape(-1, 480, 640)
        np.save(p, a)
    a = np.load(p)
    fps = 25.0 if cid == "6ba0c937" else 29.97
    lo, hi = np.percentile(a[::4, ::4, ::4], 1.5), np.percentile(a[::4, ::4, ::4], 99.2)
    _FR[key] = (a, fps, float(lo), float(hi))
    return _FR[key]


def shot_frame(cut, t, zoom_extra=0.0):
    """Gray float32 1280x720 frame of a shot at song time t, with a camera push + drift."""
    dur = cut["t_end"] - cut["t"]
    a, fps, lo, hi = frames(cut["clip"], cut["clip_in"], dur * cut["rate"] + 0.6)
    lt = (t - cut["t"]) * cut["rate"]
    i = lt * fps
    i0 = int(np.clip(math.floor(i), 0, len(a) - 1)); i1 = min(i0 + 1, len(a) - 1)
    f = i - math.floor(i)
    src = a[i0].astype(np.float32) * (1 - f) + a[i1].astype(np.float32) * f  # frame blend
    cx0, cy0, cx1, cy1 = CROPS.get(cut["clip"], (0, 0, 1, 1))
    rng = np.random.default_rng(cut["k"] * 7 + 3)
    u = (t - cut["t"]) / max(dur, 1e-3)
    z0 = 1.0 + 0.04 * rng.random()
    z = z0 + 0.07 * u + zoom_extra                     # slow push through every shot
    dx, dy = rng.uniform(-1, 1, 2) * 18
    # region of the 640x480 source that fills 16:9
    sw = 640 * (cx1 - cx0) / z
    sh = sw * 9 / 16
    cx = 640 * (cx0 + cx1) / 2 + dx * (u - 0.5)
    cy = 240 + dy * (u - 0.5)
    sh = min(sh, 480 / z)
    sw = sh * 16 / 9
    wob = 0.35 * math.sin(t * 23.1) + 0.25 * math.sin(t * 37.7)  # gate weave (px of source)
    s = sw / W
    M = np.array([[s, 0, cx - sw / 2 + wob], [0, s, cy - sh / 2 + 0.6 * wob]], np.float32)
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                         borderMode=cv2.BORDER_REFLECT)
    return np.clip((out - lo) / max(30.0, hi - lo) * GAIN.get(cut["clip"], 1.0), 0, 1)


# ------------------------------------------------- the drip score and the wave field
GW, GH = 320, 180


class Water:
    def __init__(self):
        self.h = np.zeros((GH, GW), np.float32)
        self.v = np.zeros((GH, GW), np.float32)
        self.yy, self.xx = np.mgrid[0:GH, 0:GW].astype(np.float32)

    def drop(self, x, y, amp, r=2.2):
        self.v += amp * np.exp(-((self.xx - x) ** 2 + (self.yy - y) ** 2) / (2 * r * r))

    def step(self, n=3, c2=0.22, damp=0.012):
        for _ in range(n):
            lap = cv2.Laplacian(self.h, cv2.CV_32F, borderType=cv2.BORDER_REFLECT)
            self.v += c2 * lap
            self.v *= (1 - damp)
            self.h += self.v


LINE_A, LINE_B, TAP = 0.03, 0.10, 0.004


def drip_score():
    """Volume events (t, kind, amount). Lines = drops (0.035 + 0.11*RMS of the line);
    tap = onsets >= 0.55 after the tap shot (0.004 each). Drain: 54.06 -> 56.94 s."""
    ev = []
    for l in CUES:
        if l.get("timed") and T0 <= l["t0"] <= 64.0:
            seg = RMSN[(RMS_T >= l["t0"]) & (RMS_T <= l["t1"])]
            ev.append((l["t0"], "line", LINE_A + LINE_B * float(seg.mean()), l["text"]))
    for t, s in zip(ON_T, ON_S):
        if 23.0 <= t <= 63.5 and s >= 0.55:
            ev.append((float(t), "tap", TAP * min(s, 2), None))
    ev.sort(key=lambda e: e[0])
    return ev


EVENTS = drip_score()


def level_curve():
    ts = T0 + np.arange(int(DUR * FPS) + 2) / FPS
    lv = np.zeros_like(ts)
    cur = 0.04
    j = 0
    for i, t in enumerate(ts):
        while j < len(EVENTS) and EVENTS[j][0] <= t:
            cur += EVENTS[j][2]; j += 1
        if 54.06 <= t <= 56.94:  # the drain
            cur = max(0.03, cur - cur * 2.2 / FPS)
        lv[i] = min(cur, 0.92)
    # smooth (a filling surface does not jump)
    k = np.ones(9) / 9
    return np.convolve(np.pad(lv, 4, mode="edge"), k, "valid")


LEVEL = level_curve()

# Rule 5: no type. "Where does it go?" is answered by the real drain, not by lettering.
_Y, _X = np.mgrid[0:H, 0:W].astype(np.float32)


def vortex(img, t, t0, cx=0.5, cy=0.56):
    """The basin holds still for 0.8 s, then the drain takes the picture over 2.2 s."""
    u = np.clip((t - t0 - 0.8) / 2.2, 0, 1)
    X0, Y0 = W * cx, H * cy
    dx, dy = _X - X0, _Y - Y0
    r = np.sqrt(dx * dx + dy * dy) + 1e-3
    th = np.arctan2(dy, dx)
    k = 1100.0 * u ** 1.5
    ang = th - k / (r + 120)
    rr = r * (1 + 0.9 * u ** 2)
    mx = X0 + rr * np.cos(ang); my = Y0 + rr * np.sin(ang)
    out = cv2.remap(img.astype(np.float32), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR,
                    borderMode=cv2.BORDER_REFLECT)
    hole = np.clip((r - 20 - 160 * u) / (60 + 100 * u), 0, 1) ** 1.5
    return out * (1 - u * 0.85 * (1 - hole))[..., None]


# ------------------------------------------------------------------ cabinet door (Turk, 99 ways)
T_SHUT = 69.85     # last audible sound: hard black from here to the master's end


def door_width(t):
    """Fraction of the frame the open cabinet door shows. It is never a slit: it opens from 0.62 W
    (the operator's hands are already visible at the cut), swings wide on the measured loudness of
    "Who is responsible..." to 0.97 W, and pulls to a step on every measured "machine..." echo."""
    if t >= T_SHUT:
        return 0.0
    if t < 64.70:
        return 0.62 + 0.06 * (t - 63.51) / (64.70 - 63.51)
    if t < 65.76:
        seg = RMSN[(RMS_T >= 64.70) & (RMS_T <= t)].sum()
        tot = RMSN[(RMS_T >= 64.70) & (RMS_T <= 65.76)].sum()
        e = seg / tot
        return 0.68 + 0.29 * (1 - (1 - e) ** 2)
    steps = [(65.76, 0.97)] + [(snap(x)[0], w) for x, w in
                               ((66.28, 0.88), (66.99, 0.80), (67.82, 0.74), (68.23, 0.69),
                                (69.47, 0.64))]
    w = steps[0][1]
    for (ta, wa), (tb, wb) in zip(steps, steps[1:]):
        if t >= tb:   # each step eases over 0.18 s from its measured onset
            e = min(1.0, (t - tb) / 0.18)
            w = wa + (wb - wa) * (1 - (1 - e) ** 3)
    return w


# ------------------------------------------------------------------ grain, vignette
_rg = np.random.default_rng(1948)
GRAIN = [cv2.resize(_rg.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H)) for _ in range(12)]
VIG = (1 - 0.40 * (((_X - W / 2) / (W / 2)) ** 2 + ((_Y - H / 2) / (H / 2)) ** 2) ** 1.3)[..., None]
VIG = np.clip(VIG, 0.25, 1).astype(np.float32)


# ------------------------------------------------------------------ render
def render(only=None):
    water = Water()
    rng = np.random.default_rng(5)
    ev_i = 0
    nfr = int(round(DUR * FPS))
    acc_t = [(t, s) for t, s in zip(ON_T, ON_S) if s >= 1.0]
    for fi in range(nfr):
        t = T0 + fi / FPS
        # drops into the field
        while ev_i < len(EVENTS) and EVENTS[ev_i][0] <= t:
            _, kind, amt, _ = EVENTS[ev_i]
            lvl = LEVEL[fi]
            yw = GH * (1 - lvl)
            x = rng.uniform(0.15, 0.85) * GW
            y = rng.uniform(yw + 4, GH - 4) if yw < GH - 8 else GH - 4
            water.drop(x, y, 3.0 if kind == "line" else 1.0, 6.0 if kind == "line" else 3.5)
            ev_i += 1
        if t >= 63.5:  # inside the cabinet: the drain's bubbles ring on every onset
            for ot, os_ in zip(ON_T, ON_S):
                if t - 1 / FPS < ot <= t:
                    water.drop(rng.uniform(0.3, 0.7) * GW, rng.uniform(0.3, 0.7) * GH, 1.2 * os_ + 0.3, 3)
        water.step()
        if only is not None and not any(abs(t - x) < 0.5 / FPS for x in only):
            continue
        k = max(i for i, c in enumerate(CUTS) if c["t"] <= t + 1e-6)
        cut = CUTS[k]
        # accent: an exposure lift + micro-push on strong measured onsets (>= 1.0)
        acc = sum(max(0, 1 - (t - at) / 0.30) * min(s, 1.8) for at, s in acc_t if 0 <= t - at < 0.30)
        g = shot_frame(cut, t, zoom_extra=0.015 * acc)
        if k == 0:   # fade up from black over the first 0.6 s
            g = g * min(1, (t - T0) / 0.6)
        L = light_map(fi, t)
        if t >= T_SHUT:   # last audible sound: hard black, no grain, to the master's end
            yield np.zeros((H, W, 3), np.uint8), t
            continue
        if k >= CABINET_START:
            img = cabinet_frame(g, L, t, water)
        else:
            img = (g ** 1.15)[..., None] * L * (1 + 0.2 * acc)
            if k == VORTEX_ID:
                img = vortex(img, t, cut["t"])
            elif k >= 2:
                img = submerge(img, water, LEVEL[fi], t)
        img = np.where(img > 0.75, 0.75 + (img - 0.75) / (1 + (img - 0.75) * 4), img)  # highlight roll-off
        img = img * VIG + GRAIN[fi % 12][..., None] * 0.018
        yield (np.clip(img, 0, 1) ** (1 / 1.05) * 255).astype(np.uint8), t


def submerge(img, water, lvl, t):
    """A real-looking waterline over the picture. Under it the picture is refracted by the wave
    field, softened, losing contrast and light with depth, and modulated by caustics (no tint:
    water in a basin takes the colour of the light on it). At the surface: no drawn line. The
    meniscus is a specular glint whose strength follows the local surface slope and the light on
    the scene, a dark total-internal-reflection band just under it, and above it a lens of
    refraction where the meniscus climbs the glass and lifts the picture behind it."""
    h = cv2.GaussianBlur(water.h, (0, 0), 1.5)
    gy, gx = np.gradient(h)
    D = cv2.resize(np.dstack([gx, gy]), (W, H), interpolation=cv2.INTER_CUBIC) * 60
    hrow_y = int(np.clip(GH * (1 - lvl), 0, GH - 1))
    surf = cv2.resize(h[hrow_y:hrow_y + 1], (W, 1), interpolation=cv2.INTER_CUBIC)[0] * 22
    yw = (H * (1 - lvl) + surf + 4 * np.sin(_X[0] / 140 + t * 1.1) + 2 * np.sin(_X[0] / 37 - t * 2.3)).astype(np.float32)
    dy = _Y - yw[None, :]                          # + below the surface, - above
    below = np.clip(dy / 2.5 + 0.5, 0, 1)
    above_lens = np.exp(np.minimum(dy, 0) / 9.0) * (dy < 0)   # 1 at the surface, fading upwards
    mx = (_X + D[..., 0] * below + 0.25 * D[..., 0] * above_lens).astype(np.float32)
    my = (_Y + D[..., 1] * below - 6 * below + 7.0 * above_lens).astype(np.float32)
    ref = cv2.remap(img.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    soft = cv2.GaussianBlur(ref, (0, 0), 1.8)
    depth = np.clip(dy / (0.6 * H), 0, 1)[..., None]
    mean = cv2.GaussianBlur(soft, (0, 0), 25)
    under = mean + (soft - mean) * (0.78 - 0.25 * depth)          # contrast loss with depth
    caus = cv2.GaussianBlur(np.clip(-cv2.resize(cv2.Laplacian(h, cv2.CV_32F), (W, H)) * 4, 0, 1), (0, 0), 3)[..., None]
    under = under * (0.86 - 0.30 * depth) * (1 + 0.55 * caus)
    b = below[..., None]
    out = ref * (1 - b) + under * b
    # just under the surface: the total-internal-reflection band (darker, 2-10 px)
    tir = np.exp(-((dy - 6.0) ** 2) / 18.0)[..., None]
    out = out * (1 - 0.30 * tir)
    # the glint: follows the surface slope and the light already on the picture, so it breaks up
    slope = np.gradient(yw)
    glint_x = np.clip(0.25 + 1.6 * slope, 0, 1.4)[None, :]
    lum = cv2.GaussianBlur(img.mean(2), (0, 0), 6)
    glint = np.exp(-((dy + 0.8) ** 2) / 1.6) * glint_x * (0.15 + 0.85 * lum)
    out = out + glint[..., None] * 0.42 * (0.5 + 0.5 * img / (img.mean(2, keepdims=True) + 1e-3))
    return out


LEAF = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=1.5, sigmaY=40) * 8


def cabinet_frame(g, L, t, water):
    """Inside the cabinet: the door stands open (door_width) and the operator's hands are lit by
    the warm light through it. The door's inner face is not black: it carries spill and a soft
    wooden edge, so the frame never becomes a box of darkness."""
    w = door_width(t) * W
    lean = 0.03
    xl = W * 0.5 - w / 2 + (_Y - H / 2) * lean      # opening is centred, the door leaf leans
    xr = W * 0.5 + w / 2 + (_Y - H / 2) * lean
    m = np.clip((_X - xl) / 14.0 + 0.5, 0, 1) * np.clip((xr - _X) / 14.0 + 0.5, 0, 1)
    spill = cv2.GaussianBlur(m, (0, 0), 70) * 0.35
    lit = m * (0.95 + 0.20 * rms_at(t) / 0.4) + spill + 0.04
    gy, gx = np.gradient(water.h)                  # the drain outside still trembles the light
    D = cv2.resize(np.dstack([gx, gy]), (W, H)) * 6
    g2 = cv2.remap(g.astype(np.float32), (_X + D[..., 0]).astype(np.float32), (_Y + D[..., 1]).astype(np.float32),
                   cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    warm = np.array([1.0, 0.88, 0.70], np.float32)
    img = (g2 ** 1.05)[..., None] * lit[..., None] * warm * (0.75 + 0.45 * L)
    # the door leaf's lit edge (a wooden jamb catching the light), not a graphic line
    edge = (np.exp(-((_X - xl + 6) ** 2) / 30.0) + np.exp(-((_X - xr - 6) ** 2) / 30.0)) * 0.10
    leaf = (1 - m) * (0.03 + 0.05 * spill + 0.012 * LEAF)  # the door's inner face: dim, faint wood grain
    return img + (edge + leaf)[..., None] * warm


def main():
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    if "--frames" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1:]]
        dd = os.path.join(HERE, "out", "dbg"); os.makedirs(dd, exist_ok=True)
        for img, t in render(only=ts):
            cv2.imwrite(os.path.join(dd, f"f_{t:06.2f}.jpg"), img[..., ::-1])
        return
    json.dump(dict(t0=T0, t1=T1, cuts=CUTS,
                   accents=[[round(float(a), 3), round(float(s), 2)] for a, s in zip(ON_T, ON_S)
                            if s >= 1.0 and T0 <= a <= T1],
                   drip_score=[[round(float(e[0]), 3), e[1], round(float(e[2]), 4)] for e in EVENTS],
                   door_steps=[snap(x)[0] for x in (66.28, 66.99, 67.82, 68.23, 69.47)], hard_black=T_SHUT),
              open(os.path.join(HERE, "out", "cuts.json"), "w"), indent=1)
    hq = os.path.join(HERE, "out", "reel_hq.mp4")
    harness.write_reel((f for f, _ in render()), hq, FILM, T0, DUR, fps=FPS, w=W, h=H)
    # size pass: re-encode picture only; the AAC master excerpt is stream-copied untouched
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", hq, "-c:v", "libx264", "-preset", "slow", "-crf", "27",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
                    os.path.join(HERE, "out", "reel.mp4")], check=True)
    os.remove(hq)


if __name__ == "__main__":
    main()
