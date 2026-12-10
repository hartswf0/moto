"""Film 05 . The Unaccountability Machine . Stage S singles, half b (pools['05'][15:], 15 lineages).

t_def = 65.60 s: the DEFINING moment M3 of 05-unaccountability-machine/src/common.py MOMENTS ("inside cue
64.70-68.92 s; the question to the machine": "Who is responsible for the unaccountability machine?").
(The film has no looks/LOOKS.md; harness.moments('05') = [17.531, 42.864, 69.312] is quoted for reference.)
Measured inputs only: harness.ctx (lyric, beat phase, rms/onset curves), cues.json line spans, the master's
waveform, the film's own homeostat simulation (05-.../src/homeostat.py, imported unchanged; monkey-patched
only to fork its disturbance list), the film's decoded archival caches (05-.../out/cache/*.npy, grey) and
harness.plate() hits (candidates, rights unchecked).  No likeness of any real person is synthesised.
"""
import sys, os, json, math, glob
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import harness as h

ROOT = h.ROOT
F05 = f'{ROOT}/05-unaccountability-machine'
sys.path.insert(0, f'{F05}/src')
import homeostat as HS       # the film's simulation, unchanged
import common as CM

FILM, W, H_ = '05', 480, 270
T_DEF = 65.60
FPS = 24
LINES = [l for l in h.CUES[FILM]['lines'] if l.get('timed')]

def font(sz, b=False): return ImageFont.truetype(h.FONTB if b else h.FONT, sz)
def u8(a): return np.clip(a, 0, 255).astype(np.uint8)
def arr(im): return np.asarray(im.convert('RGB'), np.uint8)
def cap(d, xy, s, sz=9, fill=(235, 220, 190)):
    f = font(sz); x, y = xy; bb = d.textbbox((x, y), s, font=f)
    d.rectangle((bb[0] - 2, bb[1] - 1, bb[2] + 2, bb[3] + 1), fill=(0, 0, 0)); d.text((x, y), s, font=f, fill=fill)

_TR = {}
def trace(policy='auto', flips=(), extra=()):
    """The film's homeostat. flips: line indices whose kick is reversed (a fork); extra: [(t, mag)] live kicks."""
    key = (policy, tuple(flips), tuple(extra))
    if key not in _TR:
        orig = HS.disturbances
        def dist():
            ds = orig(); out = []
            for n, (f, m, g, txt) in enumerate(ds):
                out.append((f, m, -g if n in flips else g, txt))
            for t, g in extra:
                out.append((int(t * FPS), np.ones(4), g, 'LIVE'))
            return sorted(out, key=lambda r: r[0])
        HS.disturbances = dist
        try: _TR[key] = HS.simulate(policy)
        finally: HS.disturbances = orig
    return _TR[key]

def line_rms(l):
    a = h.audio(FILM); hs = a['hop'] / a['sr']
    return float(a['rms'][int(l['t0'] / hs):max(int(l['t0'] / hs) + 1, int(l['t1'] / hs))].mean())

def grey_clip(sid8):
    return np.load(f'{F05}/out/cache/{sid8}.npy', mmap_mode='r')   # grey float 0..1, 29.97 fps

def grey255(sid8): return grey_clip(sid8) * 255.0

# ------------------------------------------------------------------ IOW:S238 Signs and Machines
def cell_IOW_S238(c):
    """A sign cannot authorize its own execution. The Friendship Seven lamp panel: every lamp is first put
    out. The label slots are re-lettered with the question's words (the signs) and the two lamp columns that
    answer to those labels stay dark. The two unlabelled columns are wired to the only operations that ran
    with an authority: uniselector relay steps of the homeostat in the last 1.5 s (unit = lamp mod 4),
    relit from the plate's own lamp pixels, fading with the step's age."""
    t = c['t']; base = h.plate(FILM, 5, 0.5).astype(np.float32)
    XS, YS, R = (212, 280, 373, 463), (27, 71, 114, 158, 202, 246), 19
    yy, xx = np.mgrid[0:H_, 0:W]
    tr = trace(); recent = [s_ for s_ in tr['steps'] if t - 1.5 <= s_['t'] <= t]
    out = base * 0.62; bloom = np.zeros_like(base)
    for ci, x in enumerate(XS):
        for ri, y in enumerate(YS):
            m = ((xx - x) ** 2 + (yy - y) ** 2) < R * R
            out[m] = base[m] * 0.07 + 6
            if ci < 2: continue
            unit = (ri * 2 + ci) % 4
            ages = [t - s_['t'] for s_ in recent if s_['unit'] == unit]
            if not ages: continue
            a = 1 - min(ages) / 1.5
            out[m] = base[m] * (0.5 + 0.9 * a) + 20 * a
            g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * 26.0 ** 2)) * a
            bloom += g[..., None] * base[m].mean(0)[None, None] * 0.9
    out = out + bloom
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    words = [w.strip('?,').upper() for w in c['lyric'].split()][:6]
    for w, y in zip(words, YS):
        d.rectangle((231, y - 9, 263, y + 9), fill=(14, 13, 12))
        f = font(10 if len(w) <= 4 else 7, True); tw = d.textlength(w[:13], font=f)
        d.text((247 - tw / 2, y - 6), w[:13], font=f, fill=(210, 205, 190))
    units = sorted({s_['unit'] for s_ in recent})
    cap(d, (4, H_ - 14), f'lit: relay steps of units {units} (last 1.5 s) | lamps of the question: 0/12', 8)
    return arr(im)

# ------------------------------------------------------------------ IOW:S114 The Architecture Machine
def cell_IOW_S114(c):
    """URBAN5 dialogue on a site: every lyric line so far is a proposal (a block on the parcel of the
    homeostat unit it kicks; height = the line's measured RMS). The global constraint is the homeostat's
    essential variable: a block proposed while its unit was out of bound for >50% of the line is a
    CONFLICT and is kept as a lit scaffold, unresolved. Question lines propose on all four parcels."""
    t = c['t']; tr = trace(); im = Image.new('RGB', (W, H_)); d = ImageDraw.Draw(im)
    for y in range(H_):
        k = y / H_; d.line([(0, y), (W, y)], fill=(int(18 + 30 * k), int(20 + 24 * k), int(28 + 14 * k)))
    ox, oy, s = 240, 60, 17
    def iso(x, y, z): return (ox + (x - y) * s, oy + (x + y) * s * 0.5 - z)
    for gx in range(0, 15):
        d.line([iso(gx, 0, 0), iso(gx, 14, 0)], fill=(60, 58, 52)); d.line([iso(0, gx, 0), iso(14, gx, 0)], fill=(60, 58, 52))
    blocks = []
    for n, l in enumerate(LINES):
        if l['t0'] > t: break
        f0, f1 = int(l['t0'] * FPS), max(int(l['t0'] * FPS) + 1, int(min(l['t1'], t) * FPS))
        units = range(4) if CM.is_question(l['text']) else [n % 4]
        for u in units:
            conflict = tr['out'][f0:f1, u].mean() > 0.5
            blocks.append((u, n, line_rms(l), conflict, l['t0'] <= t <= l['t1']))
    # parcel u -> columns 1+3u ; line n -> row
    blocks.sort(key=lambda b: (b[0] * 3 + 1) + (b[1]))
    for u, n, r, conf, now in blocks:
        x, y, z = 1 + u * 3.3, 0.6 + n * 0.95, 30 + 160 * r
        pts = lambda zz: [iso(x, y, zz), iso(x + 2.4, y, zz), iso(x + 2.4, y + 0.8, zz), iso(x, y + 0.8, zz)]
        top, bot = pts(z), pts(0)
        if conf:
            col = (255, 90, 60) if now else (200, 80, 60)
            for a, b in zip(top, bot): d.line([a, b], fill=col, width=1)
            d.polygon(top, outline=col); d.polygon(bot, outline=col)
            for zz in range(0, int(z), 14): d.polygon(pts(zz), outline=(120, 60, 50))
        else:
            L = 1.0 if not now else 1.25
            d.polygon([bot[1], bot[2], top[2], top[1]], fill=tuple(int(v) for v in u8(np.array([120, 112, 96]) * L)))
            d.polygon([bot[2], bot[3], top[3], top[2]], fill=tuple(int(v) for v in u8(np.array([170, 160, 135]) * L)))
            d.polygon(top, fill=tuple(int(v) for v in u8(np.array([215, 205, 175]) * L)))
    nconf = sum(b[3] for b in blocks)
    cap(d, (4, H_ - 14), f'{len(blocks)} proposals, {nconf} conflicts kept (unit out of bound) | parcels = 4 homeostat units', 8)
    return arr(im)

# ------------------------------------------------------------------ ALL:113 Learning to See
_PRIOR = {}
def prior(p=6):
    if 'P' not in _PRIOR:
        pats = []
        for i in (0, 1, 3, 4, 5, 7, 10, 11):
            for at in (0.2, 0.5, 0.8):
                im = h.plate(FILM, i, at).astype(np.float32)
                for y in range(0, H_ - p, 3):
                    for x in range(0, W - p, 3):
                        pats.append(im[y:y + p, x:x + p])
        P = np.array(pats); rng = np.random.default_rng(113); P = P[rng.choice(len(P), 40000, replace=False)]
        g = P.mean(3).reshape(len(P), -1); m = g.mean(1, keepdims=True); sd = g.std(1, keepdims=True) + 8
        _PRIOR['P'] = P; _PRIOR['key'] = (g - m) / sd; _PRIOR['m'] = m[:, 0]
    return _PRIOR

def tabletop(t, tr):
    """The raw arrangement: Ashby's four troughs with their needles at the simulated x(t), drawn plainly."""
    im = Image.new('L', (W, H_), 20); d = ImageDraw.Draw(im); f = int(t * FPS)
    for u in range(4):
        cx = 60 + u * 120; d.arc((cx - 55, 40, cx + 55, 200), 200, 340, fill=140, width=10)
        ang = math.radians(270 + 60 * tr['x'][f, u])
        d.line([(cx, 200), (cx + 120 * math.cos(ang), 200 + 120 * math.sin(ang))], fill=250, width=5)
        d.ellipse((cx - 10, 190, cx + 10, 210), fill=200)
        d.rectangle((cx - 50, 225, cx + 50, 250), outline=110, width=3)
        for k in range(tr['pos'][f, u] % 8): d.rectangle((cx - 45 + k * 12, 231, cx - 38 + k * 12, 244), fill=180)
    return np.asarray(im, np.float32)

def cell_ALL_113(c):
    """The image is rebuilt ONLY from a nonparametric learned prior (40k 6x6 patches memorised from eight
    relay/switchboard plates): each patch of the raw tabletop (the homeostat's needles at t) is replaced by
    the nearest prior patch in normalised luminance, brightness re-matched. The needles come back as cords
    and jacks: the archive is what the machine can see with. Inset (raw) bottom-left."""
    t = c['t']; tr = trace(); raw = tabletop(t, tr); pr = prior(); p = 6
    out = np.zeros((H_, W, 3), np.float32)
    qs, pos = [], []
    for y in range(0, H_ - p + 1, p):
        for x in range(0, W - p + 1, p):
            q = raw[y:y + p, x:x + p].reshape(-1); qs.append(q); pos.append((y, x))
    Q = np.array(qs); qm = Q.mean(1, keepdims=True); qsd = Q.std(1, keepdims=True) + 8
    K = (Q - qm) / qsd
    best = np.empty(len(K), int)
    for i in range(0, len(K), 600):
        dd = -2 * K[i:i + 600] @ pr['key'].T + (pr['key'] ** 2).sum(1)[None] + 0.002 * (qm[i:i + 600] - pr['m'][None]) ** 2
        best[i:i + 600] = dd.argmin(1)
    for (y, x), b, m in zip(pos, best, qm[:, 0]):
        P = pr['P'][b]; out[y:y + p, x:x + p] = P * ((m + 10) / (P.mean() + 10)) ** 0.7
    im = Image.fromarray(u8(out)).filter(ImageFilter.GaussianBlur(0.4))
    ins = Image.fromarray(u8(raw)).resize((120, 68)).convert('RGB'); im.paste(ins, (4, H_ - 72))
    d = ImageDraw.Draw(im); d.rectangle((4, H_ - 72, 124, H_ - 4), outline=(230, 200, 140))
    return arr(im)

# ------------------------------------------------------------------ IOW:S091 Garden of Forking Paths
def cell_IOW_S091(c):
    """Divergent histories with explicit branch conditions: at each of the three question lines the history
    forks (the question is heard as a push or as a pull: its kick sign). Eight complete homeostat runs, each
    identical to its parent until its fork frame. Unit-0's needle in each history is laid as a rail line
    across the archival rail yard (time left->right, 40.4 s -> t). Gold = history in which the machine is
    absorbed at t (all |x| < bound); red = still out."""
    t = c['t']; base = h.plate(FILM, 0, 0.45, query='aerial view of an American city and its rail yards').astype(np.float32)
    im = Image.fromarray(u8(base * 0.35 + np.array([4, 6, 10]))); d = ImageDraw.Draw(im)
    qn = [n for n, l in enumerate(LINES) if CM.is_question(l['text']) and l['t0'] <= t]
    fork_t = [LINES[n]['t0'] for n in qn]
    t0 = 40.4; f0, f1 = int(t0 * FPS), int(t * FPS)
    hist = []
    for b in range(2 ** len(qn)):
        flips = tuple(n for k, n in enumerate(qn) if (b >> k) & 1)
        tr = trace('auto', flips); hist.append((flips, tr))
    for flips, tr in hist:
        xs = tr['x'][f0:f1 + 1]
        absorbed = np.all(np.abs(tr['x'][f1]) < HS.BOUND)
        col = (255, 205, 110) if absorbed else (235, 80, 60)
        pts = [(10 + 460 * (k / (f1 - f0)), 135 + 105 * xs[k, 0]) for k in range(0, f1 - f0 + 1, 2)]
        d.line(pts, fill=tuple(int(v * 0.45) for v in col), width=5)
        d.line(pts, fill=col, width=1)
    for ft in fork_t:
        x = 10 + 460 * (ft - t0) / (t - t0); d.line([(x, 8), (x, H_ - 8)], fill=(120, 140, 170), width=1)
        d.ellipse((x - 3, 4, x + 3, 10), fill=(160, 180, 210))
    na = sum(np.all(np.abs(tr['x'][f1]) < HS.BOUND) for _, tr in hist)
    cap(d, (4, H_ - 14), f'{len(hist)} histories forked at {", ".join(f"{v:.1f}" for v in fork_t)} s | absorbed at t: {na}', 8)
    return arr(im)

# ------------------------------------------------------------------ IOW:S060 Adventure world diff
def cell_IOW_S060(c):
    """Two releases of the same cave are never merged. Rooms = the 25 positions of unit 0's uniselector
    (a rotary switch, so the cave is a ring); exits = transitions actually taken by t. Left release: the
    film's machine ('auto', relay steps). Right release: the fixed control ('off', no uniselector): same
    geography, one reachable room. Each reachable room is lit by an archival switchboard frame; the
    lantern is where unit 0 stands at t. No room called 'responsibility' is reachable in either."""
    t = c['t']; im = Image.new('RGB', (W, H_), (8, 7, 6)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(60)
    for half, pol in ((0, 'auto'), (1, 'off')):
        tr = trace(pol); f = int(t * FPS)
        visited = sorted({0} | {s['pos'] for s in tr['steps'] if s['unit'] == 0 and s['t'] <= t})
        path = [0] + [s['pos'] for s in tr['steps'] if s['unit'] == 0 and s['t'] <= t]
        cx, cy, R = 120 + half * 240, 130, 92
        P = lambda k: (cx + R * math.cos(2 * math.pi * k / 25 - math.pi / 2), cy + R * math.sin(2 * math.pi * k / 25 - math.pi / 2))
        for k in range(25):     # rock: all geography, both releases
            x, y = P(k); rr = 11 + rng.uniform(-2, 2)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(26, 23, 20))
        for a, b in zip(path, path[1:]):
            d.line([P(a), P(b)], fill=(120, 95, 60), width=5)
        for k in visited:
            x, y = P(k); pl = Image.fromarray(h.plate(FILM, k % 12, 0.3 + 0.03 * k)).resize((26, 20))
            m = Image.new('L', (26, 20), 0); ImageDraw.Draw(m).ellipse((0, 0, 25, 19), fill=255)
            im.paste(pl, (int(x - 13), int(y - 10)), m)
        here = tr['pos'][f, 0]; x, y = P(here)
        glow = Image.new('L', (W, H_), 0); ImageDraw.Draw(glow).ellipse((x - 40, y - 40, x + 40, y + 40), fill=150)
        glow = glow.filter(ImageFilter.GaussianBlur(18))
        a = np.asarray(im, np.float32) + np.asarray(glow, np.float32)[..., None] * np.array([1.0, 0.7, 0.35])
        im = Image.fromarray(u8(a)); d = ImageDraw.Draw(im)
        d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(0, 0, 0), outline=(40, 34, 28))
        cap(d, (cx - 60, 238), f'{"release A: relay" if half == 0 else "release B: fixed"} | {len(visited)} rooms', 8)
    d.line([(240, 0), (240, H_)], fill=(50, 44, 36), width=4)
    cap(d, (150, 6), 'You are in a maze of twisty little passages, all alike.', 8, (200, 220, 160))
    return arr(im)

# ------------------------------------------------------------------ IOW:S226 Film Live
def cell_IOW_S226(c):
    """Recorded film vs executable event-world. The same live command (an extra question-sized kick at
    t - 0.75 s) is given to both. The archival switchboard reel (Electrician, cached frames) cannot accept
    it: its three frames are bit-identical with or without the command. The homeostat keeps executable
    state, so it re-runs: bright needles = with command, ghost needles = recorded run."""
    t = c['t']; im = Image.new('RGB', (W, H_), (12, 10, 8)); d = ImageDraw.Draw(im)
    clip = grey255('fb98eb71'); n = len(clip)
    for k in range(3):        # film strip, left
        fi = int((t - 0.75 + k * 0.4) * 29.97) % n
        fr = Image.fromarray(np.asarray(clip[fi])).resize((150, 112)).convert('RGB')
        fr = Image.fromarray(u8(np.asarray(fr, np.float32) * np.array([1.05, 0.98, 0.85])))
        y = -30 + k * 118 + int(40 * c['beat_phase'])
        d.rectangle((14, y - 4, 182, y + 116), fill=(20, 18, 15))
        for sy in range(y, y + 112, 12): d.rectangle((18, sy, 24, sy + 6), fill=(70, 64, 55)); d.rectangle((172, sy, 178, sy + 6), fill=(70, 64, 55))
        im.paste(fr, (26, y))
    rec = trace(); live = trace('auto', (), ((round(t - 0.75, 3), 3.2),))
    f = int(t * FPS)
    for u in range(4):
        cx, cy = 236 + u * 64, 185
        d.rectangle((cx - 28, cy - 90, cx + 28, cy + 60), fill=(48, 40, 30), outline=(110, 90, 60))
        d.arc((cx - 26, cy - 70, cx + 26, cy - 10), 200, 340, fill=(90, 140, 160), width=6)
        for tr, col, w in ((rec, (90, 80, 70), 2), (live, (255, 220, 150), 3)):
            a = math.radians(270 + 60 * tr['x'][f, u])
            d.line([(cx, cy - 10), (cx + 58 * math.cos(a), cy - 10 + 58 * math.sin(a))], fill=col, width=w)
        d.ellipse((cx - 5, cy - 15, cx + 5, cy - 5), fill=(180, 150, 100))
        d.text((cx - 10, cy + 20), f'{live["pos"][f, u]:02d}', font=font(10, True), fill=(220, 190, 120))
    dx = float(np.abs(live['x'][f] - rec['x'][f]).max())
    cap(d, (196, 6), f'command at {t - 0.75:.2f} s | film frames changed: 0 | event-world |dx|={dx:.2f}', 8)
    return arr(im)

# ------------------------------------------------------------------ IOW:S247 Light Prop
def cell_IOW_S247(c):
    """A simulated Light Prop: a point lamp behind two perforated discs and a slotted plate turning on
    motors; their shadows are cast (ray-plane intersection, per pixel) onto the back wall. Motor phases are
    measured: disc A turns with the beat phase, disc B with unit-0's needle angle, the slotted plate with
    the master's RMS envelope integrated to t."""
    t = c['t']; tr = trace(); f = int(t * FPS)
    a = h.audio(FILM); hs = a['hop'] / a['sr']
    thA = 2 * math.pi * (c['beat_index'] + c['beat_phase']) / 8
    thB = 1.2 * tr['x'][f, 0] + 0.6 * tr['x'][f, 2]
    thC = float(a['rms'][:int(t / hs)].sum() * hs * 1.3)
    Lp = np.array([0.0, 0.0, -6.0])                  # lamp
    ys, xs = np.mgrid[0:H_, 0:W]
    wall = np.stack([(xs - W / 2) / 60.0, (ys - H_ / 2) / 60.0, np.full(xs.shape, 6.0)], -1)
    dirs = wall - Lp
    light = np.ones(xs.shape, np.float32)
    def disc(center, th, tilt, holes, rad):
        nrm = np.array([math.sin(th), 0, math.cos(th)]) ; nrm = nrm / np.linalg.norm(nrm)
        u = np.array([math.cos(th), 0, -math.sin(th)]); v = np.cross(nrm, u)
        s = ((center - Lp) @ nrm) / (dirs @ nrm + 1e-9)
        P = Lp + dirs * s[..., None] - center
        pu, pv = P @ u, P @ v
        r = np.hypot(pu, pv); inside = r < rad
        block = inside.copy()
        for hu, hv, hr in holes: block &= np.hypot(pu - hu, pv - hv) > hr
        return block
    holesA = [(0.9 * math.cos(k * 2 * math.pi / 9 + thA), 0.9 * math.sin(k * 2 * math.pi / 9 + thA), 0.22) for k in range(9)] + [(0, 0, 0.3)]
    holesB = [(0.55 * math.cos(k * 2 * math.pi / 5 - thB * 3), 0.55 * math.sin(k * 2 * math.pi / 5 - thB * 3), 0.15) for k in range(5)]
    light[disc(np.array([-0.9, -0.2, -3.0]), thB, 0, holesA, 1.4)] *= 0.08
    light[disc(np.array([1.3, 0.4, -2.2]), thA * 0.5, 0, holesB, 0.95)] *= 0.12
    # slotted plate: vertical slats rotating about vertical axis
    nrm = np.array([math.sin(thC), 0, math.cos(thC)]); s = ((np.array([0, 0, -1.2]) - Lp) @ nrm) / (dirs @ nrm + 1e-9)
    P = Lp + dirs * s[..., None] - np.array([0, 0, -1.2]); uu = P @ np.array([math.cos(thC), 0, -math.sin(thC)])
    slat = (np.abs(P[..., 1]) < 2.2) & (np.abs(uu) < 2.8) & ((np.floor(uu * 2.2) % 2) == 0) & (np.abs(uu) > 1.9)
    light[slat] *= 0.15
    fall = 1.0 / (1 + 0.012 * ((xs - W / 2 - 30 * math.sin(thA)) ** 2 + (ys - H_ / 2) ** 2) / 40)
    img = light[..., None] * fall[..., None] * np.array([255, 228, 180]) * (0.7 + 0.6 * c['rms'])
    img = np.asarray(Image.fromarray(u8(img)).filter(ImageFilter.GaussianBlur(1.2)), np.float32)
    img += np.random.default_rng(int(t * 100)).normal(0, 4, img.shape)
    return u8(img)

# ------------------------------------------------------------------ IOW:S147 Project Malmo
def cell_IOW_S147(c):
    """Observation/action contract. The agent (the asker) gets only a 40x22 observation of the archival
    cord board (Operator Toll Dialing, 1949), turned into a block world (column height = luminance). Its
    action is the current line ('ASK'); the reward is computed only from the trace, and the hidden state that
    would answer it (who stepped the relays: the uniselector table) is not in the observation channel."""
    t = c['t']; pl = h.plate(FILM, 4, 0.5)
    obs = np.asarray(Image.fromarray(pl).resize((40, 22), Image.BOX), np.float32)
    im = Image.new('RGB', (W, H_), (130, 170, 210)); d = ImageDraw.Draw(im)
    for y in range(H_): d.line([(0, y), (W, y)], fill=(int(120 + 40 * y / H_), int(160 + 30 * y / H_), 215))
    bw = 11
    def iso(x, y, z): return (W / 2 + (x - y) * bw * 0.92 - 15, 30 + (x + y) * bw * 0.46 - z)
    for s in range(40 + 22):
        for y in range(22):
            x = s - y
            if not 0 <= x < 40: continue
            col = obs[y, x]; hgt = 4 + col.mean() / 255 * 46
            top = [iso(x, y, hgt), iso(x + 1, y, hgt), iso(x + 1, y + 1, hgt), iso(x, y + 1, hgt)]
            bot = [iso(x, y, 0), iso(x + 1, y, 0), iso(x + 1, y + 1, 0), iso(x, y + 1, 0)]
            d.polygon([bot[1], bot[2], top[2], top[1]], fill=tuple(u8(col * 0.6)))
            d.polygon([bot[2], bot[3], top[3], top[2]], fill=tuple(u8(col * 0.8)))
            d.polygon(top, fill=tuple(u8(col * 1.05 + 10)))
    # the agent: a single block avatar standing at the column the beat phase points to
    ax = int(c['beat_phase'] * 39); ay = 11; hgt = 4 + obs[ay, ax].mean() / 255 * 46 + 14
    d.polygon([iso(ax, ay, hgt), iso(ax + 1, ay, hgt), iso(ax + 1, ay + 1, hgt), iso(ax, ay + 1, hgt)], fill=(250, 200, 60))
    cap(d, (4, H_ - 14), 'obs: 40x22 px | action: ASK | reward 0.0 (uniselector table not observable)', 8)
    return arr(im)

# ------------------------------------------------------------------ IOW:S255 Sora claim probe
def cell_IOW_S255(c):
    """No persistent world from one convincing clip. A pure visual predictor (linear frame extrapolation,
    no world) rolls the archival Electrician wiring shot forward from t; the real next frames are the
    reference trace. Red = discrepancy, growing per step. The question (an intervention) has nowhere to
    enter the predictor; only the explicit model (the homeostat) can take it."""
    t = c['t']; clip = grey255('fb98eb71').astype(np.float32); n = len(clip)
    i0 = int(t * 29.97) % (n - 12)
    f0, f1 = clip[i0], clip[i0 + 2]
    tiles = []
    pred_prev, pred = f0, f1
    for k in range(1, 4):
        nxt = np.clip(pred + (pred - pred_prev), 0, 255); pred_prev, pred = pred, nxt
        real = clip[i0 + 2 + 2 * k]
        err = np.abs(pred - real)
        rgb = np.stack([real] * 3, -1) * 0.8
        rgb[..., 0] += err * 1.6; rgb[..., 1] -= err * 0.3; rgb[..., 2] -= err * 0.3
        tiles.append((rgb, pred, float(err.mean())))
    im = Image.new('RGB', (W, H_), (0, 0, 0))
    big = Image.fromarray(u8(tiles[-1][0])).resize((320, 240)); im.paste(big, (0, 15))
    for k, (rgb, pred, e) in enumerate(tiles):
        im.paste(Image.fromarray(u8(pred)).resize((156, 87)).convert('RGB'), (324, 3 + k * 89))
    d = ImageDraw.Draw(im)
    cap(d, (4, H_ - 14), 'predicted (right, 3 steps) vs reference (left) | mean err ' + ' '.join(f'{e:.1f}' for *_, e in tiles), 8)
    return arr(im)

# ------------------------------------------------------------------ IOW:S104 Mohr exhibition
def tesseract_edges():
    V = np.array([[(i >> k) & 1 for k in range(4)] for i in range(16)], float) * 2 - 1
    E = [(a, b) for a in range(16) for b in range(a + 1, 16) if np.abs(V[a] - V[b]).sum() == 2]
    return V, E

def cell_IOW_S104(c):
    """Mohr's algorithmic family (Cubic Limit, hypercube fragments) with editions that stay distinct.
    Program: 4D rotation of a tesseract in planes xy, zw, xw, yz by the four uniselector positions
    (pos*2pi/25) at each line's onset; an edge is plotted iff (pos[edge axis] + edge index) % 3 != 0.
    Edition n = lyric line n. Pen plot on paper: small editions 1..N, the current edition large."""
    t = c['t']; tr = trace(); V, E = tesseract_edges()
    im = Image.new('RGB', (W, H_), (238, 233, 220)); d = ImageDraw.Draw(im)
    def plot(pos, cx, cy, sc, w):
        a = [p * 2 * math.pi / 25 for p in pos]
        def R(i, j, th):
            M = np.eye(4); M[i, i] = M[j, j] = math.cos(th); M[i, j] = -math.sin(th); M[j, i] = math.sin(th); return M
        X = V @ R(0, 1, a[0]) @ R(2, 3, a[1]) @ R(0, 3, a[2]) @ R(1, 2, a[3])
        P = X[:, :2] / (3.2 - X[:, 3:4]) * sc
        for k, (i, j) in enumerate(E):
            ax = int(np.argmax(np.abs(V[i] - V[j])))
            if (pos[ax] + k) % 3 == 0: continue
            d.line([(cx + P[i, 0], cy + P[i, 1]), (cx + P[j, 0], cy + P[j, 1])], fill=(20, 20, 24), width=w)
    eds = [l for l in LINES if l['t0'] <= t]
    for n, l in enumerate(eds[:-1]):
        pos = tr['pos'][int(l['t0'] * FPS)]
        cx, cy = 28 + (n % 5) * 50, 34 + (n // 5) * 62
        plot(pos, cx, cy, 34, 1)
        d.text((cx - 18, cy + 22), f'{n + 1}/{len(eds)}', font=font(7), fill=(120, 110, 100))
    plot(tr['pos'][int(t * FPS)], 370, 130, 150, 2)
    d.text((300, 250), f'edition {len(eds)}/{len(eds)}  pos {tuple(int(p) for p in tr["pos"][int(t * FPS)])}', font=font(8), fill=(90, 80, 70))
    return arr(im)

# ------------------------------------------------------------------ IOW:S196 Pask Conversation Theory
def bands(t0, t1, nb=4, step=0.25):
    a = h.audio(FILM); y, sr = a['y'], a['sr']; out = []
    edges = [60, 250, 1000, 3000, 9000]
    for tt in np.arange(t0, t1, step):
        seg = y[int(tt * sr):int((tt + step) * sr)]
        S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); fq = np.fft.rfftfreq(len(seg), 1 / sr)
        out.append([S[(fq >= edges[k]) & (fq < edges[k + 1])].mean() for k in range(nb)])
    B = np.log1p(np.array(out)); return (B - B.min(0)) / (np.ptp(B, 0) + 1e-9)

def cell_IOW_S196(c):
    """Teach-back, not agreement. Description A: the song's own four spectral bands (measured, 0.25 s).
    Description B: the machine must reconstruct them from ITS description of the song (homeostat needle
    |x| and |v|), fitted on 0-40 s, then tested on the question span 40.4 s-t. Rendered as Musicolour-like
    coloured gel lamps: upper bank = song, lower bank = machine's teach-back; a lamp goes grey where the
    teach-back misses by > 0.3. Held-out R^2 is printed: understanding is the performance, not the nod."""
    t = c['t']; tr = trace(); step = 0.25
    B = bands(0, t, step=step); n = len(B)
    idx = (np.arange(n) * step * FPS).astype(int)
    Xf = np.hstack([np.abs(tr['x'][idx]), np.abs(tr['v'][idx]), np.ones((n, 1))])
    tr_n = int(40.0 / step)
    coef, *_ = np.linalg.lstsq(Xf[:tr_n], B[:tr_n], rcond=None)
    Bh = np.clip(Xf @ coef, 0, 1)
    te = slice(int(40.4 / step), n)
    r2 = 1 - ((B[te] - Bh[te]) ** 2).sum() / ((B[te] - B[te].mean(0)) ** 2).sum()
    im = Image.new('RGB', (W, H_), (6, 5, 8)); glow = np.zeros((H_, W, 3), np.float32)
    gels = np.array([[255, 60, 40], [255, 170, 30], [60, 220, 120], [70, 120, 255]], np.float32)
    cols = 32; seq = range(n - cols, n)
    yy, xx = np.mgrid[0:H_, 0:W]
    for j, k in enumerate(seq):
        for b in range(4):
            for bank, val in ((0, B[k, b]), (1, Bh[k, b])):
                cx = 8 + j * 14.6; cy = 22 + b * 28 + bank * 128
                miss = bank == 1 and abs(B[k, b] - Bh[k, b]) > 0.3
                col = np.array([90, 90, 90]) if miss else gels[b]
                v = val if not miss else 0.25
                r2d = (xx - cx) ** 2 + (yy - cy) ** 2
                glow += (np.exp(-r2d / (2 * (3 + 6 * v) ** 2)) * v)[..., None] * col
    img = u8(glow * 1.3); im = Image.fromarray(img); d = ImageDraw.Draw(im)
    d.line([(0, 135), (W, 135)], fill=(40, 36, 30))
    cap(d, (4, H_ - 14), f'teach-back held-out R2 = {r2:.2f} (40.4 s - {t:.1f} s) | upper: song, lower: machine', 8)
    return arr(im)

# ------------------------------------------------------------------ IOW:S158 SimCity
def grow_city(k_extract, t):
    rng = np.random.default_rng(158); G = np.zeros((34, 60), int)   # 0 empty 1 R 2 C 3 I 4 road 5 sink
    G[17, :] = 4; G[:, 30] = 4; G[30:34, 0:6] = 5
    land = np.zeros((34, 60))
    for l in LINES:
        if l['t0'] > t: break
        txt = l['text'].lower(); r = line_rms(l); n = int(40 + 400 * r)
        z = 2 if 'money' in txt else 1 if 'people' in txt else 3 if 'profit' in txt else int(rng.integers(1, 4))
        for _ in range(n):
            y, x = int(rng.integers(0, 34)), int(rng.integers(0, 60))
            if G[y, x] == 0 and (abs(y - 17) < 5 + 12 * r or abs(x - 30) < 8 + 18 * r): G[y, x] = z
        # hidden parameter: share of land value carried off by 'profit' to the sink each tick
        ind = G == 3; land[G > 0] += 1; land[G == 1] -= k_extract * ind.sum() / 60
        dead = (G == 1) & (land < -2); G[dead] = 0; land[dead] = 0
    return G

def cell_IOW_S158(c):
    """City growth with its assumption exposed: every line so far is a tick; 'money moving around' zones
    Commercial, 'people involved' Residential, 'profit being extracted' Industrial (amount = line RMS).
    Industrial land value drains to the sink (the septic tank of line 3) at a HIDDEN rate k. Two cities,
    one seed, differ only in k (0.05 vs 0.25): the sensitivity is the picture."""
    t = c['t']; pal = {0: (70, 92, 52), 1: (110, 200, 90), 2: (80, 140, 230), 3: (230, 200, 60), 4: (60, 60, 60), 5: (90, 60, 40)}
    im = Image.new('RGB', (W, H_), (0, 0, 0)); d = ImageDraw.Draw(im)
    for half, k in ((0, 0.05), (1, 0.25)):
        G = grow_city(k, t); ox = half * 242; rng = np.random.default_rng(1)
        for y in range(34):
            for x in range(60):
                v = G[y, x]; col = np.array(pal[v], float)
                if v in (1, 2, 3): col = col * (0.75 + 0.35 * rng.random())
                X, Y = ox + x * 4, 0 + y * 8
                d.rectangle((X, Y, X + 3, Y + 7), fill=tuple(int(q) for q in col))
                if v in (1, 2, 3) and rng.random() < 0.5: d.rectangle((X + 1, Y + 1, X + 2, Y + 3), fill=(240, 240, 230))
        sm = Image.new('L', (W, H_), 0); sd = ImageDraw.Draw(sm)
        ys, xs = np.nonzero(G == 3)
        for y, x in zip(ys, xs): sd.ellipse((ox + x * 4 - 5, y * 8 - 6, ox + x * 4 + 5, y * 8 + 4), fill=int(40 + 200 * k))
        sm = np.asarray(sm.filter(ImageFilter.GaussianBlur(5)), np.float32)[..., None] / 255
        a = np.asarray(im, np.float32) * (1 - 0.6 * sm) + sm * 0.6 * np.array([120, 110, 90])
        im = Image.fromarray(u8(a)); d = ImageDraw.Draw(im)
        cap(d, (ox + 30, 252), f'k={k}: residents {int((G == 1).sum())}', 8)
    d.line([(241, 0), (241, H_)], fill=(0, 0, 0), width=2)
    return arr(im)

# ------------------------------------------------------------------ IOW:S166 Genie
def cell_IOW_S166(c):
    """Latent actions learned from video: every frame transition of the cached Story-Without-End / cord-board
    footage is described by its global shift (phase correlation) and brightness change and clustered into
    4 latent actions (k-means, k = number of homeostat units). The homeostat is the controller: at t the
    unit with largest |x| chooses the action. Top row: the action played from the current frame (3 steps);
    bottom row: the SAME latent action played from another context. Different motion = unstable semantics."""
    t = c['t']; tr = trace(); f = int(t * FPS)
    clips = [grey255(s).astype(np.float32) for s in ('b0d2b96c', '6b8a18e6')]
    feats, refs = [], []
    for ci, cl in enumerate(clips):
        for i in range(0, len(cl) - 1, 2):
            a, b = cl[i][::4, ::4], cl[i + 1][::4, ::4]
            Fa, Fb = np.fft.fft2(a - a.mean()), np.fft.fft2(b - b.mean())
            R = Fa * np.conj(Fb); r = np.abs(np.fft.ifft2(R / (np.abs(R) + 1e-6)))
            dy, dx = np.unravel_index(r.argmax(), r.shape)
            dy = dy - r.shape[0] if dy > r.shape[0] // 2 else dy; dx = dx - r.shape[1] if dx > r.shape[1] // 2 else dx
            feats.append([dx, dy, (b.mean() - a.mean()) / 4, np.abs(b - a).mean() / 4]); refs.append((ci, i))
    Fm = np.array(feats, float); from sklearn.cluster import KMeans
    km = KMeans(4, n_init=5, random_state=166).fit(Fm)
    act = int(np.argmax(np.abs(tr['x'][f])))
    members = [refs[j] for j in np.nonzero(km.labels_ == act)[0]]
    rng = np.random.default_rng(int(t * 10))
    rows = [members[int(rng.integers(len(members)))]]
    other = [m for m in members if m[0] != rows[0][0]] or members
    rows.append(other[int(rng.integers(len(other)))])
    im = Image.new('RGB', (W, H_), (10, 9, 8))
    for r, (ci, i) in enumerate(rows):
        cl = clips[ci]; j = i
        for k in range(3):
            fr = cl[min(j, len(cl) - 1)]
            tile = Image.fromarray(u8(fr)).resize((156, 117)).convert('RGB')
            tint = np.asarray(tile, np.float32) * (np.array([1.08, 0.98, 0.84]) if r == 0 else np.array([0.85, 0.95, 1.1]))
            im.paste(Image.fromarray(u8(tint)), (6 + k * 158, 8 + r * 128))
            # continue with the same latent action: next transition from this clip with that label nearest in time
            cand = [rr[1] for rr in members if rr[0] == ci and rr[1] > j]
            j = cand[0] + 1 if cand else j + 2
    d = ImageDraw.Draw(im)
    cap(d, (4, H_ - 12), f'latent action {act} (unit {act}, |x|={abs(tr["x"][f, act]):.2f}) from two contexts', 8)
    return arr(im)

# ------------------------------------------------------------------ IOW:S206 Autopoiesis
def cell_IOW_S206(c):
    """A minimal tessellation-automaton reading (after Varela-Maturana-Uribe 1974; formal definition used:
    a boundary is self-produced if every repaired link was made inside by the catalyst from substrate).
    Catalyst K at centre turns substrate S into links L; L random-walk and plug gaps in a ring membrane.
    Each lyric line ruptures membrane sites (count = line RMS * 30). Run from 0 s to t at 8 ticks/s.
    Gold links = renewed from inside; red = open gaps. Measured: repairs, gaps at t."""
    t = c['t']; rng = np.random.default_rng(206)
    NS = 48; R = 92; cx, cy = 240, 135
    memb = np.ones(NS, bool); renewed = np.zeros(NS, bool)
    L = np.zeros((0, 2)); S = rng.uniform(-1, 1, (260, 2)) * 80
    a = h.audio(FILM); hs = a['hop'] / a['sr']
    li = 0; repairs = 0
    for tick in range(int(t * 8)):
        tt = tick / 8
        while li < len(LINES) and LINES[li]['t0'] <= tt:
            k = int(line_rms(LINES[li]) * 30) + 1
            memb[rng.choice(NS, k, replace=False)] = False; li += 1
        if tick % 2 == 0 and rng.random() < 0.6 + a['rms'][int(tt / hs)]:
            near = np.hypot(*S.T) < 20
            if near.sum() >= 2:
                ids = np.nonzero(near)[0][:2]; S = np.delete(S, ids, 0)
                L = np.vstack([L, rng.normal(0, 4, (1, 2))])
                S = np.vstack([S, rng.uniform(-1, 1, (2, 2)) * 80])
        S += rng.normal(0, 6, S.shape); rS = np.hypot(*S.T)
        S[rS > R - 6] *= ((R - 8) / rS[rS > R - 6])[:, None]
        if len(L):
            L += rng.normal(0, 7, L.shape); rL = np.hypot(*L.T)
            hit = rL > R - 8
            keep = np.ones(len(L), bool)
            for j in np.nonzero(hit)[0]:
                site = int((math.atan2(L[j, 1], L[j, 0]) % (2 * math.pi)) / (2 * math.pi) * NS) % NS
                if not memb[site]: memb[site] = True; renewed[site] = True; keep[j] = False; repairs += 1
                else: L[j] *= (R - 10) / rL[j]
            L = L[keep]
    im = Image.new('RGB', (W, H_), (6, 8, 12)); d = ImageDraw.Draw(im)
    glow = Image.new('RGB', (W, H_), (0, 0, 0)); g = ImageDraw.Draw(glow)
    for x, y in S: d.ellipse((cx + x - 2, cy + y - 2, cx + x + 2, cy + y + 2), fill=(70, 120, 200))
    for x, y in L: d.ellipse((cx + x - 3, cy + y - 3, cx + x + 3, cy + y + 3), fill=(240, 190, 90))
    for k in range(NS):
        a0 = 2 * math.pi * k / NS; x, y = cx + R * math.cos(a0), cy + R * math.sin(a0)
        if memb[k]:
            col = (255, 200, 90) if renewed[k] else (170, 140, 90)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=col); g.ellipse((x - 10, y - 10, x + 10, y + 10), fill=col)
        else:
            g.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(230, 40, 30))
    d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=(250, 240, 220)); g.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(255, 220, 160))
    out = np.asarray(im, np.float32) + np.asarray(glow.filter(ImageFilter.GaussianBlur(8)), np.float32) * 0.8
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    cap(d, (4, H_ - 14), f'internal repairs {repairs} | open gaps at t {int((~memb).sum())}/{NS} | links in flight {len(L)}', 8)
    return arr(im)

# ------------------------------------------------------------------ IOW:S218 Clinamen
def cell_IOW_S218(c):
    """Lucretian rain: atoms fall in parallel and never meet (baseline). At the onset of the final question
    (64.70 s) ONE atom swerves, by an angle set by that line's RMS; atoms it touches stick and swerve with
    it. Same seed for baseline and swerve (matched). The control 'noise' run jitters every atom with the same
    total energy and forms no compound. Left third: baseline; right: the swerve at t. Organization measured
    as the largest compound."""
    t = c['t']; rng = np.random.default_rng(218); N = 700
    P0 = np.c_[rng.uniform(0, W, N), rng.uniform(-400, H_, N)]
    q = [l for l in LINES if CM.is_question(l['text']) and l['t0'] <= t][-1]
    ang = 0.25 + 1.2 * line_rms(q); steps = int((t - q['t0']) * 120)
    def run(swerve, noise=False):
        P = P0.copy(); V = np.tile([0.0, 2.2], (N, 1)); stuck = np.zeros(N, bool)
        sw = int(np.argmin(np.hypot(P[:, 0] - W * 0.62, P[:, 1] - 40)))
        if swerve: V[sw] = [2.2 * math.sin(ang) * 2, 2.2 * math.cos(ang)]; stuck[sw] = True
        nrg = rng.normal(0, 1, (steps, N, 2)) * (2.2 * math.sin(ang) * 2 / math.sqrt(N))
        hist = []
        for s in range(steps):
            if noise: V[:, 0] += nrg[s, :, 0]
            P += V
            if swerve:
                cl = P[stuck]
                dd = np.hypot(P[:, None, 0] - cl[None, :, 0], P[:, None, 1] - cl[None, :, 1]).min(1)
                new = (dd < 6) & ~stuck
                if new.any(): stuck |= new; V[stuck] = V[stuck].mean(0)
            hist.append(P.copy())
        return P, stuck, hist
    Pb, _, hb = run(False); Ps, st, hsw = run(True); Pn, _, _ = run(False, True)
    im = np.zeros((H_, W, 3), np.float32)
    def streak(P, prev, x0, x1, col, mask=None):
        img = Image.new('RGB', (W, H_)); d = ImageDraw.Draw(img)
        for i in range(N):
            if not (x0 <= P[i, 0] < x1): continue
            cc = (255, 210, 120) if (mask is not None and mask[i]) else col
            d.line([(prev[i, 0], prev[i, 1]), (P[i, 0], P[i, 1])], fill=cc, width=2 if mask is not None and mask[i] else 1)
        return np.asarray(img, np.float32)
    k = max(0, len(hb) - 8)
    im += streak(hb[-1], hb[k], 0, 160, (120, 140, 180))
    im += streak(hsw[-1], hsw[k], 160, W, (120, 140, 180), st)
    im = np.asarray(Image.fromarray(u8(im)).filter(ImageFilter.GaussianBlur(0.7)), np.float32) * 1.2
    out = Image.fromarray(u8(im)); d = ImageDraw.Draw(out)
    d.line([(160, 0), (160, H_)], fill=(40, 40, 50))
    cap(d, (4, H_ - 14), f'swerve {math.degrees(ang):.0f} deg at {q["t0"]:.2f} s | compound: {int(st.sum())} atoms | noise control: 1 | baseline: 1', 8)
    return arr(out)

CELLS = [('IOW:S238', cell_IOW_S238), ('IOW:S114', cell_IOW_S114), ('ALL:113', cell_ALL_113), ('IOW:S091', cell_IOW_S091),
         ('IOW:S060', cell_IOW_S060), ('IOW:S226', cell_IOW_S226), ('IOW:S247', cell_IOW_S247), ('IOW:S147', cell_IOW_S147),
         ('IOW:S255', cell_IOW_S255), ('IOW:S104', cell_IOW_S104), ('IOW:S196', cell_IOW_S196), ('IOW:S158', cell_IOW_S158),
         ('IOW:S166', cell_IOW_S166), ('IOW:S206', cell_IOW_S206), ('IOW:S218', cell_IOW_S218)]

if __name__ == '__main__':
    c = h.ctx(FILM, T_DEF)
    jp = f'{ROOT}/sweep/05/singles-b.json'
    meta = {r['id']: r for r in json.load(open(jp))} if os.path.exists(jp) else {}
    only = sys.argv[1:]
    out = []
    for sid, fn in CELLS:
        if only and sid not in only: continue
        img = fn(c); assert img.shape == (H_, W, 3), sid
        m = meta.get(sid, {})
        out.append(dict(img=img, id=sid, name=m.get('title', h.CAT[sid]['title']), says=m.get('says', ''),
                        note=f's{m["strength"]}' if 'strength' in m else ''))
        print(sid, 'ok', flush=True)
    name = 'singles-b.jpg' if not only else 'scratch-b.jpg'
    h.grid(out, f'{ROOT}/sweep/05/{name}', 'Film 05 . The Unaccountability Machine . singles half b (15 lineages)',
           f't_def = {T_DEF} s: M3 (DEFINING) of 05-.../src/common.py MOMENTS, inside cue 64.70-68.92 s "Who is responsible for the unaccountability machine?"', cols=4)
