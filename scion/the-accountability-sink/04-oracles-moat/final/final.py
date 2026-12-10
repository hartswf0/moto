"""FINAL  04 The Oracle's Moat  (whole song 0 -> 206.286 s, 1280x720, 24 fps, master unaltered).

Medium (FINAL-BRIEF table): leaded glass + Reiniger silhouettes, stained-glass colour.

Three registers, all of them glass:
  WIN   the film's own cut-once church window (src/glass.py + src/timeline.py, rendered through the
        reel's virtual camera, reel/reel.py).  The moat floods at 145.12 s, the glass breaks from
        147.95 s and the light fails piece by piece at the end; all of that is the film's timeline.
  ARC   archival footage as the LIGHT behind leaded glass: the cames are cut once per shot and never
        move; the footage moves behind them (Tekle's rule), gradient-mapped into jewel colours.
        Reiniger silhouettes (the Oracle from behind, his shadow) stand in front of it.
  CAST  the album's drawn cast (cast/cast.py, imported): the Oracle in leaded glass, underlit, opaque
        ticker/gold/white lenses; his hand on the burner, the can, the coins; the Frog in the glass
        pot; the desk silhouette; the empty chair; the sink; the little house.
  TYPE  lyric-of-record lines set in leaded glass (only three).

Run:  python3 final.py            render everything missing, concat, mux master  -> out/final.mp4
      python3 final.py stills T.. single frames -> out/still_T.jpg
      python3 final.py strip        1 fps strip -> final-strip*.jpg
      python3 final.py ledger       source-ledger.json
"""
from __future__ import annotations
import os
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import sys, json, math, hashlib, subprocess, functools
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
OUT = os.path.join(HERE, 'out')
CLIPS = os.path.join(OUT, 'clips')
SEG = os.path.join(OUT, 'seg')
for d in (OUT, CLIPS, SEG):
    os.makedirs(d, exist_ok=True)
sys.path.insert(0, os.path.join(FILM, 'reel'))
sys.path.insert(0, os.path.join(ROOT, 'cast'))
MASTER = os.path.join(ROOT, '.masters', '04.ogg')
FPS, W, H = 24, 1280, 720
DUR = 206.286
NFR = int(math.ceil(DUR * FPS))
VERSION = dict(win=3, arc=4, cast=4, type=2)

LIB = {e['id'][:8]: e for e in json.load(open(os.path.join(ROOT, 'library', 'library.json')))['clips']}
CREEK = dict(id='3ec51512', title='Creek 1 (Wide Screen)', year=2007, res='1280x720 (decoded 640x360)',
             url='https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/d109b472-d2ad-52ad-ac82-9532a0f5f601/'
                 'v4-conditional-luna-1/clips/3ec51512-6617-56c7-a3b6-ae52811f4a85.mp4',
             page='https://www.movingimagearchive.com/sources/creek-1-wide-screen-d109b472')


def sm(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ================================================================== audio ===
@functools.lru_cache(1)
def audio():
    p = os.path.join(OUT, 'onsets.json')
    if not os.path.exists(p):
        import librosa
        y, sr = librosa.load(MASTER, sr=22050, mono=True)
        hop = 256
        o = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
        t = librosa.frames_to_time(np.arange(len(o)), sr=sr, hop_length=hop)
        on = librosa.onset.onset_detect(onset_envelope=o, sr=sr, hop_length=hop, units='time')
        rms = librosa.feature.rms(y=y, hop_length=hop)[0]
        norm = float(np.percentile(o, 99))
        json.dump(dict(hop_s=hop / sr, norm=norm,
                       onsets=[[round(float(a), 3), round(float(np.interp(a, t, o)) / norm, 3)] for a in on],
                       env=(o / norm).round(3).tolist(), rms=(rms / rms.max()).round(3).tolist(), dur=len(y) / sr),
                  open(p, 'w'))
    d = json.load(open(p))
    d['env'] = np.array(d['env'], np.float32)
    d['rms'] = np.array(d['rms'], np.float32)
    return d


def snap(t, win=0.22):
    """the strongest measured onset within +-win of an intended time (else the intended time)."""
    c = [o for o in audio()['onsets'] if abs(o[0] - t) <= win]
    return max(c, key=lambda o: o[1])[0] if c else t


@functools.lru_cache(1)
def lamp_curve():
    a = audio()
    tt = np.arange(NFR + 4) / FPS
    e = np.clip(np.interp(tt, np.arange(len(a['env'])) * a['hop_s'], a['env']), 0, 1.5)
    out = np.zeros_like(e); v = 0.0; k = 1 - np.exp(-1 / FPS / 0.12)
    for i, x in enumerate(e):
        v += k * (x - v); out[i] = v
    return tt, out


def lamp(t):
    tt, c = lamp_curve()
    return 0.90 + 0.30 * float(np.interp(t, tt, c))


def onsets_in(a, b, thr=0.45):
    return [o[0] for o in audio()['onsets'] if a <= o[0] < b and o[1] >= thr]


# ================================================================== clips ===
def clip_path(cid):
    return os.path.join(CLIPS, f'{cid}.mp4')


def fetch(cid):
    p = clip_path(cid)
    if os.path.exists(p) and os.path.getsize(p) > 5000:
        return p
    if cid == 'creek':
        url, ss, dur = CREEK['url'], 0.0, 14.0
        sw, shh = 640, 360
    else:
        e = LIB[cid]
        url, ss, dur = e['source_url'], max(0.0, e['in'] - e['clip_in']), e['out'] - e['in']
        try:
            sw, shh = map(int, e['resolution'].lower().split('x'))
        except Exception:
            sw, shh = 640, 480
    # REPAIR: HD scans are kept at 1280x720 (they were thrown away at 640x360), and baked-in
    # pillarbox / letterbox bars are measured and cropped off BEFORE the 16:9 cover-crop, so
    # every archival frame is full frame.
    tw, th = (1280, 720) if sw >= 1280 else (640, 360)
    crop = bars(url, ss, dur, cid)
    vf = (f'{crop},' if crop else '') + f'fps=24,scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th},setsar=1'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{ss:.3f}', '-i', url, '-t', f'{dur:.3f}',
                    '-vf', vf, '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', p], check=True, timeout=600)
    return p


def bars(url, ss, dur, cid):
    """measure black pillar/letterbox bars over the used range; return an ffmpeg crop= or ''."""
    if cid == 'creek':
        return ''
    r = subprocess.run(['ffmpeg', '-hide_banner', '-ss', f'{ss:.3f}', '-i', url, '-t', f'{min(dur, 8):.3f}',
                        '-vf', 'cropdetect=limit=0.10:round=2:reset=0', '-an', '-f', 'null', '-'],
                       capture_output=True, text=True, timeout=600)
    import re
    m = re.findall(r'w:(\d+) h:(\d+) x:(\d+) y:(\d+)', r.stderr)
    sz = re.search(r'Stream.*Video.*?, (\d{3,4})x(\d{3,4})', r.stderr)
    if not m or not sz:
        return ''
    w, h, x, y = map(int, m[-1]); SW, SH = int(sz.group(1)), int(sz.group(2))
    cw = w < SW * 0.95 and w > SW * 0.45 and abs(x - (SW - w - x)) < SW * 0.08
    ch = h < SH * 0.95 and h > SH * 0.45 and abs(y - (SH - h - y)) < SH * 0.08
    if not (cw or ch):
        return ''
    if not cw:
        w, x = SW, 0
    if not ch:
        h, y = SH, 0
    return f'crop={w}:{h}:{x}:{y}'


def read_frames(cid, start_f, n, speed=1.0):
    """n frames from a cached clip, starting at frame start_f, at `speed`; ping-pong past the end."""
    cap = cv2.VideoCapture(fetch(cid))
    tot = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    idx = [start_f + k * speed for k in range(n)]
    period = max(2 * tot - 2, 1)
    def pp(i):
        i = int(i) % period
        return i if i < tot else period - i
    need = sorted(set(pp(i) for i in idx))
    got = {}
    cap.set(cv2.CAP_PROP_POS_FRAMES, need[0]); j = need[0]
    last = None
    while j <= need[-1]:
        ok, f = cap.read()
        if not ok:
            break
        last = f
        if j in need:
            got[j] = f[..., ::-1]
        j += 1
    for i in need:
        if i not in got:
            got[i] = (last if last is not None else np.zeros((360, 640, 3), np.uint8))[..., ::-1]
    return [got[pp(i)] for i in idx]


# ================================================================== glass ===
PALS = {
    'gold':    ['#05030a', '#360a34', '#8e1420', '#d6741a', '#ffd25a', '#fff4d6'],
    'cobalt':  ['#020410', '#0a1a5a', '#1a58a0', '#36aeb0', '#d8eac2', '#ffffff'],
    'ruby':    ['#060208', '#3a0818', '#8c1028', '#d84a20', '#f8c060', '#fff0d0'],
    'emerald': ['#020806', '#0a3020', '#16763e', '#8eae30', '#f0e080', '#ffffff'],
    'violet':  ['#050210', '#22104a', '#582a90', '#be4890', '#f8b0a0', '#fff8f0'],
    'amber':   ['#070402', '#2a1206', '#7a3a0a', '#d88a1a', '#ffe08a', '#fffaf0'],
    'night':   ['#010208', '#060c2e', '#123a78', '#3a78b8', '#e0b060', '#fff2d0'],
}


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


@functools.lru_cache(16)
def lattice(seed=1, cell=30, lw=1.0):
    p = os.path.join(OUT, f'lat_{seed}_{cell}.npz' if lw == 1.0 else f'lat_{seed}_{cell}_w{lw:g}.npz')
    if not os.path.exists(p):
        rng = np.random.default_rng(seed)
        pts = []
        for y in np.arange(-cell, H + cell, cell * 0.92):
            for x in np.arange(-cell, W + cell, cell):
                pts.append((x + rng.uniform(-.48, .48) * cell, y + rng.uniform(-.48, .48) * cell))
        P = np.array(pts)
        ok = (P[:, 0] >= 0) & (P[:, 0] < W) & (P[:, 1] >= 0) & (P[:, 1] < H)
        P = P[ok]
        img = np.ones((H, W), np.uint8)
        img[P[:, 1].astype(int), P[:, 0].astype(int)] = 0
        _, lab = cv2.distanceTransformWithLabels(img, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        lab = lab.astype(np.int32)
        e = np.zeros((H, W), bool)
        e[:, 1:] |= lab[:, 1:] != lab[:, :-1]; e[1:, :] |= lab[1:, :] != lab[:-1, :]
        if lw > 1.0:          # heavy, monumental cames (Tekle)
            k = int(round(2 * lw - 1))
            e = cv2.dilate(e.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))) > 0
        lead = cv2.GaussianBlur(e.astype(np.float32), (0, 0), 0.8 * min(lw, 1.0) + 0.2 * (lw > 1.0))
        lead = np.clip(lead * 2.2 * min(1.0, lw ** 0.5), 0, 1)
        edge = np.clip(cv2.GaussianBlur(1 - lead, (0, 0), 3.0), 0, 1)
        n = int(lab.max()) + 1
        # glass texture: streaks + seed bubbles (fixed per window)
        tx = cv2.resize(rng.normal(0, 1, (H // 2, W // 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        tx = cv2.GaussianBlur(tx, (0, 0), sigmaX=1.0, sigmaY=5.0)
        tex = 1 + 0.06 * tx / tx.std()
        for _ in range(1800):
            x, y = rng.integers(0, W), rng.integers(0, H)
            cv2.circle(tex, (int(x), int(y)), int(rng.integers(1, 3)), float(rng.uniform(1.08, 1.22)), -1, cv2.LINE_AA)
        np.savez_compressed(p, lab=lab, lead=lead.astype(np.float16), edge=edge.astype(np.float16), tex=tex.astype(np.float16),
                            gain=rng.uniform(.80, 1.16, n).astype(np.float32), hue=rng.normal(0, 1, (n, 3)).astype(np.float32),
                            order=rng.permutation(n))
    d = dict(np.load(p))
    for k in ('lead', 'edge', 'tex'):
        d[k] = d[k].astype(np.float32)
    d['n'] = int(d['lab'].max()) + 1
    # a low-frequency hue drift, quantised per piece (neighbouring pieces are related, like a real window)
    rng = np.random.default_rng(seed + 99)
    f = cv2.resize(rng.normal(0, 1, (4, 7, 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    lab = d['lab'].ravel(); cnt = np.bincount(lab, minlength=d['n']) + 1e-6
    m = np.stack([np.bincount(lab, f[..., c].ravel(), d['n']) / cnt for c in range(3)], 1) + 0.4 * d['hue']
    d['huef'] = (1 + 0.10 * m).astype(np.float32)
    d['gain'] = (1 + 0.5 * (d['gain'] - 0.98)).astype(np.float32)
    d['cnt'] = cnt
    return d


def gradmap(l, pal):
    st = np.array([hexc(c) for c in PALS[pal]]); x = np.linspace(0, 1, len(st))
    return np.stack([np.interp(l, x, st[:, c]) for c in range(3)], -1).astype(np.float32)


def glassify(F, L, pal='gold', mix=0.10, keep=0.40, dead=None, flash=None, levels=None, gamma=1.0):
    """footage F (HxWx3 float 0..1) seen as light through leaded glass L."""
    lab = L['lab']; n = L['n']; lr = lab.ravel(); cnt = L['cnt']
    mean = np.stack([np.bincount(lr, F[..., c].ravel(), n) / cnt for c in range(3)], 1).astype(np.float32)
    img = F * (1 - mix) + mean[lab] * mix
    l = img.mean(2)
    lo, hi = levels if levels is not None else (np.percentile(l[::4, ::4], 1.5), np.percentile(l[::4, ::4], 98.5))
    l = np.clip((l - lo) / (hi - lo + 1e-3), 0, 1) ** gamma
    out = gradmap(l, pal) * (1 - keep) + img * keep
    g = L['gain'].copy()
    if dead is not None:
        g = g * dead
    if flash is not None:
        g = g + flash
    out *= (L['huef'] * g[:, None])[lab]
    out *= (L['tex'] * (0.66 + 0.34 * L['edge']))[..., None]
    ld = L['lead'][..., None]
    out = out * (1 - ld) + ld * (0.020 + 0.05 * cv2.GaussianBlur(out, (0, 0), 3))
    return out


def light_field(t, pal, seed=5, speed=1.0, base=0.55):
    """a slow-moving backlight with no picture in it (behind cast scenes)."""
    rng = np.random.default_rng(seed)
    a = rng.normal(0, 1, (6, 10)).astype(np.float32)
    b = rng.normal(0, 1, (6, 10)).astype(np.float32)
    k = 0.5 + 0.5 * math.sin(t * 0.35 * speed)
    f = cv2.resize(a * k + b * (1 - k), (W, H), interpolation=cv2.INTER_CUBIC)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
    l = np.clip(base + 0.16 * f - 0.6 * r, 0, 1)
    return np.repeat(l[..., None], 3, 2)


def post(img, t, t_cut, k_flash=0.22, vig=0.30, lampk=1.0):
    """the film's shared light: lamp breathing on the onset envelope, a flare on the cut, halation,
    vignette, soft shoulder, grain."""
    img = img * (1 + lampk * (lamp(t) - 1.0))
    d = t - t_cut
    if 0 <= d < 0.8:
        img = img + k_flash * math.exp(-d / 0.16) * img
    hi_ = np.clip(img - 0.55, 0, None)
    s4 = cv2.resize(hi_, (320, 180), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(s4, (0, 0), 3) * 0.55 + cv2.GaussianBlur(s4, (0, 0), 14) * 0.5
    img = img + cv2.resize(bl, (W, H)) * np.float32([1.0, 0.88, 0.72])
    img = img * VIG[..., None] if vig else img
    img = img / (1 + 0.45 * img) * 1.40
    rng = np.random.default_rng(int(t * 1000) % (2 ** 31))
    gr = cv2.resize(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H))
    img = img + (0.006 + 0.012 * np.sqrt(np.clip(img.mean(2), 0, 1)))[..., None] * gr[..., None]
    return (np.clip(img, 0, 1) ** (1 / 1.08) * 255 + 0.5).astype(np.uint8)


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.36 * (((_xx - W / 2) / (W / 2)) ** 2 * 0.6 + ((_yy - H / 2) / (H / 2)) ** 2 * 0.55)


def warp(fr, z, cx, cy, flip=False):
    """crop a 640x360 frame around normalised (cx, cy) at zoom z and scale it to W x H."""
    sh, sw = fr.shape[:2]
    s = W / sw * z
    tx = W / 2 - s * cx * sw; ty = H / 2 - s * cy * sh
    # keep the picture covering the frame
    tx = min(0, max(W - s * sw, tx)); ty = min(0, max(H - s * sh, ty))
    M = np.float32([[s, 0, tx], [0, s, ty]])
    if flip:
        M = np.float32([[-s, 0, W - tx], [0, s, ty]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


# ================================================================== cast ====
_C = None


def C():
    global _C
    if _C is None:
        import cast as _cast
        _C = _cast
    return _C


def lerp_box(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(4))


def canvas_from(img):
    c = C()
    return c.Canvas(W, H, bg=np.ascontiguousarray(img, np.float32))


def flare_at(T, times, w=0.16):
    return max([math.exp(-((T - x) / w) ** 2) for x in times] + [0.0])


def notch(T, times, dur=0.18):
    """a burner turned in clicks: +1 per click, each click eased over dur."""
    return sum(float(sm((T - x) / dur)) for x in times)


def cast_scene(p, T, u, tl):
    c = C()
    sc = p['scene']
    pal = p.get('pal', 'violet')
    seed = p.get('seed', 7)
    L = lattice(seed, p.get('cell', 34))
    bgl = light_field(T, pal, seed, base=p.get('bgbase', 0.50))
    bg = glassify(bgl, L, pal, mix=0.6, keep=0.0, levels=(0.0, 1.0)) * p.get('bgk', 0.55)
    if sc == 'lens':
        # the Oracle in leaded glass: lenses fill the frame -> pull out to the looming bust
        box = lerp_box(p.get('b0', (250, 300, 750, 540)), p.get('b1', (200, 250, 800, 1150)), float(sm(u)))
        fl = flare_at(T, p.get('flares', []))
        kw = dict(p.get('over', {})); kw['flare'] = max(fl, kw.get('flare', 0.0))
        o = c.oracle(T, p.get('expr', 'oracle'), **kw)
        cv = canvas_from(bg)
        c.render(cv, o, 'glass', c.fit(box, W, H, 0.0), t=T)
        c.finish(cv, 'glass', bloom=0.5)
        img = cv.rgb
    elif sc == 'hand_can':
        cv = canvas_from(bg)
        lift = float(sm((u - 0.15) / 0.5)) * (1 - float(sm((u - 0.85) / 0.15)))
        box = lerp_box((230, 230, 1070, 790), (330, 250, 990, 700), u)
        c.render(cv, c.oracle_hand_can(T, lift=lift, squeeze=0.5 + 0.5 * lift), 'glass', c.fit(box, W, H, 0.0), t=T)
        c.finish(cv, 'glass', bloom=0.5)
        img = cv.rgb
    elif sc == 'frog':
        h = p['h0'] + (p['h1'] - p['h0']) * u
        box = lerp_box(p.get('b0', (60, 100, 940, 1000)), p.get('b1', (200, 200, 800, 780)), sm(u))
        cv = canvas_from(bg)
        c.render(cv, c.frog(T, heat=h, pot='glass'), 'glass', c.fit(box, W, H, 0.0), t=T)
        c.finish(cv, 'glass', bloom=0.55)
        img = cv.rgb
    elif sc == 'stroke':
        cv = canvas_from(bg)
        box = lerp_box((40, 60, 1240, 960), (140, 140, 1140, 900), u)
        c.render(cv, c.oracle_stroke_lid(T, heat=p.get('heat', 0.95)), 'glass', c.fit(box, W, H, 0.0), t=T)
        c.finish(cv, 'glass', bloom=0.55)
        img = cv.rgb
    elif sc == 'burner':
        turn = min(1.0, p.get('turn0', 0.0) + 0.22 * notch(T, p.get('clicks', [])))
        box = lerp_box(p.get('b0', (280, 860, 1120, 1260)), p.get('b1', (40, 120, 1160, 1260)), sm(p.get('tilt', 1.0) * u))
        cv = canvas_from(bg)
        c.render(cv, c.oracle_burner(T, turn=turn, heat=p.get('heat')), 'glass', c.fit(box, W, H, 0.0), t=T)
        c.finish(cv, 'glass', bloom=0.6)
        img = cv.rgb
    elif sc == 'palm':
        cv = canvas_from(bg)
        k = p.get('k0', 0.0) + (p.get('k1', 1.0) - p.get('k0', 0.0)) * u
        box = lerp_box((40, 80, 1180, 820), (160, 160, 1080, 760), u)
        c.render(cv, c.coins_to_palm(T, k=k, n=7, close=p.get('close', 0.0) * float(sm((u - 0.5) / 0.5))), 'glass',
                 c.fit(box, W, H, 0.0), t=T)
        c.finish(cv, 'glass', bloom=0.6)
        img = cv.rgb
    elif sc in ('desk', 'chair', 'back'):
        # Reiniger: a black cut-out against lit glass
        lf = light_field(T, pal, seed, base=0.85)
        lit = glassify(lf, L, pal, mix=0.6, keep=0.0, levels=(0.0, 1.0)) * 1.15
        cv = canvas_from(lit)
        if sc == 'desk':
            box = lerp_box(p.get('b0', (0, 0, 1920, 1080)), p.get('b1', (300, 120, 1620, 1000)), sm(u))
            parts = c.oracle_desk(T, pose=p.get('pose', 'paper'), turn=p.get('turn', 0.0) * float(sm(u)),
                                  lamp=False, skyline=False)
        elif sc == 'chair':
            box = lerp_box((60, 0, 1060, 1020), (180, 100, 940, 900), u)
            parts = c.empty_chair(T, rock=1.0, props=True)
        else:
            box = lerp_box(p.get('b0', (100, 200, 900, 1100)), p.get('b1', (200, 300, 800, 900)), sm(u))
            parts = c.oracle_back(T, turn=p.get('turn', 0.2))
        c.render(cv, parts, 'silhouette', c.fit(box, W, H, 0.0), t=T, pal={'ink': '#050304'})
        img = cv.rgb
    elif sc == 'sink':
        cv = canvas_from(bg)
        box = lerp_box((60, 0, 940, 800), (300, 200, 700, 660), sm(u))
        c.render(cv, c.sink(T, swirl=1.0, level=1.0 - 0.6 * u, things=('coin', 'frog', 'coin', 'coin'), speed=1.6),
                 'glass', c.fit(box, W, H, 0.0), t=T)
        c.finish(cv, 'glass', bloom=0.5)
        img = cv.rgb
    elif sc == 'house':
        cv = canvas_from(bg)
        box = lerp_box(p.get('b0', (60, 40, 1000, 880)), p.get('b1', (60, 40, 1000, 880)), sm(u))
        night = p.get('n0', 0.0) + (p.get('n1', 0.0) - p.get('n0', 0.0)) * u
        lights = p.get('l0', 0.0) + (p.get('l1', 0.0) - p.get('l0', 0.0)) * float(sm(u))
        c.render(cv, c.little_house(T, lights=lights, night=night), 'glass', c.fit(box, W, H, 0.0), t=T)
        c.finish(cv, 'glass', bloom=0.55)
        img = cv.rgb
    else:
        raise ValueError(sc)
    return img


# ===================================================== Reiniger overlays ===
def sil_mask(parts, view, T):
    """coverage of a character as one black cut-out (1 = paper), and its holes (the lenses)."""
    c = C()
    tmp = c.Canvas(W, H, bg=np.ones((H, W, 3), np.float32))
    c.render(tmp, parts, 'silhouette', view, t=T, pal={'ink': '#000000'}, opts={'rim_light': 0.0})
    m = np.clip(1.0 - tmp.rgb.mean(2), 0, 1)
    mb = (m > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats((1 - mb).astype(np.uint8), connectivity=4)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        x, y, w, h, area = st[i]
        keep[i] = x > 0 and y > 0 and x + w < W and y + h < H and 30 < area < W * H * 0.05   # enclosed: the lenses
    holes = cv2.GaussianBlur(keep[lab].astype(np.float32), (0, 0), 1.2)
    return m, holes


def glint(img, holes, g):
    if g <= 0.02 or holes.max() <= 0:
        return img
    core = holes * g * 1.6
    halo = cv2.GaussianBlur(holes, (0, 0), 14) * g * 3 + cv2.GaussianBlur(holes, (0, 0), 50) * g * 3
    return img + (core + halo)[..., None] * np.float32([1.0, 0.93, 0.78])


def overlay(img, ov, T, u):
    """Reiniger silhouettes in front of the lit glass: the Oracle from behind, or his shadow on the wall."""
    c = C()
    kind = ov['kind']
    g = flare_at(T, ov.get('glints', []), 0.13)
    if kind == 'back':
        # he rises into the bottom of frame, huge, watching the workers; his lenses catch the light
        rise = float(sm(u / 0.45))
        box = lerp_box(ov.get('b0', (-300, 600, 1300, 1500)), ov.get('b1', (-150, 330, 1150, 1060)), rise)
        view = c.fit(box, W, H, 0.0)
        parts = c.oracle_back(T, turn=ov.get('turn', 0.25))
        _, holes = sil_mask(parts, view, T)
        cv = canvas_from(img)
        c.render(cv, parts, 'silhouette', view, t=T, pal={'ink': '#040203'})
        return glint(cv.rgb, holes, g)
    if kind == 'shadow':
        # his head thrown huge across the wall behind the workers; only the lenses stay lit
        grow = float(sm(u))
        box = lerp_box(ov.get('b0', (0, 150, 1100, 1250)), ov.get('b1', (120, 260, 980, 1100)), grow)
        o = c.oracle(T, ov.get('expr', 'watch'), blink=0.0, low=0.8, glare=0.0, flare=0.0)
        m, holes = sil_mask(o, c.fit(box, W, H, 0.0), T)
        m = cv2.GaussianBlur(m, (0, 0), 5)
        img = img * (1 - 0.86 * m[..., None]) + m[..., None] * np.float32([0.02, 0.01, 0.03])
        img = img + holes[..., None] * 0.25 * img.mean()
        return glint(img, holes, g)
    return img


# ================================================================== type ====
FONT = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'


def type_frame(p, T, u, tl):
    lines = p['text'].split('\n')
    L = lattice(p.get('seed', 11), p.get('cell', 18))
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    size = p.get('size', 120)
    f = ImageFont.truetype(FONT, size)
    tot_h = len(lines) * size * 1.05
    y = H / 2 - tot_h / 2
    for ln in lines:
        w = d.textlength(ln, font=f)
        d.text((W / 2 - w / 2, y), ln, font=f, fill=255)
        y += size * 1.05
    m = np.asarray(im, np.float32) / 255
    # the letters light piece by piece, left to right, by u
    xs = np.linspace(0, 1, W)[None, :]
    reveal = np.clip((p.get('rev', 0.55) * 1.0 - xs + u * 1.6) * 6, 0, 1) if p.get('rev') else np.ones((1, W), np.float32)
    lf = light_field(T, p.get('pal', 'ruby'), 3, base=0.95)
    letters = glassify(lf, L, p.get('pal', 'ruby'), mix=0.7, keep=0.0, levels=(0.0, 1.0)) * 1.25
    Lb = lattice(p.get('seed', 11) + 1, 40)
    bg = glassify(light_field(T, 'night', 9, base=0.35), Lb, 'night', mix=0.7, keep=0, levels=(0, 1)) * 0.35
    mm = cv2.GaussianBlur(m, (0, 0), 0.7) * reveal
    edge = np.clip(cv2.dilate(m, np.ones((5, 5), np.uint8)) - cv2.erode(m, np.ones((3, 3), np.uint8)), 0, 1)
    img = bg * (1 - mm[..., None]) + letters * mm[..., None]
    img = img * (1 - 0.9 * edge[..., None])
    return img


# ================================================================== window ==
_REEL = None


def reel():
    global _REEL
    if _REEL is None:
        import reel as R
        cap = cv2.VideoCapture(fetch('creek')); fr = []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            a = f.astype(np.float32).mean(2) / 255
            fr.append((np.clip((a - 0.30) / 0.62, 0, 1) * 255).astype(np.uint8))
        WA = np.stack(fr)
        R.water = lambda: WA
        R.cuts = lambda: [0.0] * 10 + [159.672, 0.0, 168.40, 0.0]   # 'financial saint' halo, 'visionary' twin
        R.lamp = lamp
        R.OUT = OUT                      # the reel's statics cache lives in final/out, not in reel/
        repair_window(R)
        _REEL = R
    return _REEL


# ------------------------------------------------------------- REPAIR: the window -----
CODA0 = 198.45          # the last light: the window whole again, then it fails panel by panel
MOAT_A, MOAT_B = 144.25, 145.22   # the ring floods piece by piece over 'defensible economic moat'


def coda_groups(w, G):
    """the panels, in the order their light goes out (bright to dark, countable), and when."""
    reg, lan = w.region, w.lancet
    R_ = G.R
    figure = np.isin(reg, [R_['robe'], R_['tibeb'], R_['sleeve'], R_['hand'], R_['jar'], R_['flame']])
    face = reg == R_['face']
    eyes = np.isin(reg, [R_['eyew'], R_['iris']])
    halo = reg == R_['halo']
    moat = reg == R_['moat']
    left, cen, right = lan == 0, lan == 1, lan == 2
    upper = w.cy < 250
    grp = [
        (left & upper, 199.10),                      # the barn's sky
        (left & ~upper, 200.20),                     # the barn
        (right & upper, 201.20),                     # the moon (off screen: the house insert)
        (right & ~upper, 202.20),                    # the grave
        (moat, 203.25),                              # the ring
        (cen & ~(figure | face | eyes | halo | moat), 203.95),   # the granaries, the sky behind him
        (figure, 204.60),                            # the robe, the hands
        (halo, 205.15),                              # the halo
        (face, 205.60),                              # the face
        (eyes, 206.05),                              # the lenses: the last light
    ]
    out = np.full(w.n + 1, np.inf)
    for m, tt in grp:
        sel = m & ~np.isfinite(out)
        out[sel] = tt
    out[~np.isfinite(out)] = 204.0
    out[0] = np.inf
    return out


def repair_window(R):
    T_, G_ = R.T, R.G
    w = G_.cut()
    reg = w.region
    face = reg == G_.R['face']
    eyew = reg == G_.R['eyew']
    iris = reg == G_.R['iris']
    # the saint's face is lit glass (pale amber / ivory), the lens panes are opaque dark gold
    w.rgb[face] = np.array([1.0, 0.86, 0.62])
    w.rgb[eyew] = np.array([1.0, 0.78, 0.30])
    w.rgb[iris] = np.array([0.30, 0.18, 0.06])
    # the moat: the ring floods piece by piece, from the bottom round to the apex
    orig_sched = T_.schedule
    @functools.lru_cache(1)
    def schedule():
        S = dict(orig_sched())
        mt = S['moat_t'].copy()
        mo = np.nonzero(np.isfinite(mt))[0]
        ang = np.abs(np.arctan2(w.cx[mo] - 480.0, w.cy[mo] - 230.0)) / np.pi
        order = mo[np.argsort(ang)]
        mt[order] = np.linspace(MOAT_A, MOAT_B, len(order))
        S['moat_t'] = mt
        return S
    T_.schedule = schedule
    T_.EV['moat'] = MOAT_B + 0.05          # the side lancets are cut off once the ring has closed
    CT = coda_groups(w, G_)
    orig_light = T_.light
    def light(t):
        if t < CODA0:
            g, broken, flare = orig_light(t)
            if MOAT_A - 0.1 <= t < 147.9:
                g = g.copy()
                mt = T_.schedule()['moat_t']
                d = t - mt
                mo = np.isfinite(mt)
                live = mo & (d < 0)
                g[live] = np.maximum(g[live], 1.9)   # the ring glows like water until the dark takes it
                fl = (d >= 0) & (d < 0.16)          # each stone flashes white as the dark water takes it
                g[fl] = 2.3 * np.exp(-d[fl] / 0.07) + 0.02
                # the cut-off: once the ring has closed the side lancets go (nearly) black, by distance
                cut = float(sm((t - MOAT_B - 0.05) / 0.35))
                side = (w.lancet == 0) | (w.lancet == 2)
                g[side] *= 1 - 0.75 * cut
            return g, broken, flare
        g, _, _ = orig_light(134.0)          # the window whole, at full power
        g = g.copy()
        # the relight: the whole window comes back in 0.25 s on the coda's first onset
        g *= float(sm((t - CODA0) / 0.25)) * 1.15
        since = t - CT
        flare = (since >= 0) & (since < 0.12)
        broken = since >= 0.12
        g[flare] = np.maximum(g[flare], 1.8)
        g[broken] = 0.01
        if t >= DUR - 0.02:
            g[:] = 0
        return g, broken, flare
    T_.light = light
    orig_dep = T_.deposits
    def deposits(t):
        d = orig_dep(t)
        if t >= CODA0 - 0.6:   # the fallen light is swept up before the last light
            k = 1 - float(sm((t - (CODA0 - 0.6)) / 0.5))
            d = [(x, y, rx, ry, col * k) for (x, y, rx, ry, col) in d] if k > 0.01 else []
        return d
    T_.deposits = deposits
    def gains(t):
        g, broken, flare = T_.light(t)
        g = g.copy()
        if t < CODA0:
            g[face] = np.where(g[face] > 0.05, np.clip(g[face], 0.75, 1.05), g[face])   # lit, unless broken
            g[eyew] = np.minimum(g[eyew], 0.16)      # opaque lenses, a dull gold
            g[iris] = 0.015
            since = t - T_.schedule()['break_t']
            ring = (since >= 0) & (since < 0.6)
            g[ring] = np.maximum(g[ring], 1.7 * np.exp(-since[ring] / 0.14))
            halo = reg == G_.R['halo']
            d = t - R.cuts()[10]
            if d > -0.05:
                g[halo] *= 1 + 0.9 * np.exp(-max(d, 0) / 0.8) * sm((d + 0.05) / 0.08)
        else:
            # the lenses glint gold while everything else fails; they are the last light
            alive = ~broken
            g[eyew & alive] = np.maximum(g[eyew & alive], 0.5 + 1.1 * float(sm((t - 204.6) / 1.0)))
            g[iris] = 0.015
        return g
    R.gains = gains


def win_frame(p, T, u, tl, t_cut):
    R = reel()
    a, b = p['a'], p['b']
    e = sm(u) * 0.7 + 0.3 * u
    cx, cy, vw = [a[j] + (b[j] - a[j]) * e for j in range(3)]
    for tp in p.get('punch', []):
        d = T - tp
        if d >= 0:
            vw *= 1 - 0.07 * float(sm(d / 0.25))
    cx += 0.006 * vw * math.sin(2 * math.pi * T / 5.3) + 0.003 * vw * math.sin(2 * math.pi * T / 1.9 + 1)
    cy += 0.005 * vw * math.sin(2 * math.pi * T / 4.1 + 2)
    vh = vw * H / W
    cx = float(np.clip(cx, vw / 2, 960 - vw / 2)); cy = float(np.clip(cy, vh / 2, 540 - vh / 2))
    R.SHOTS = [dict(pillars=p.get('pillars', 0))]
    R.camera = lambda t: (cx, cy, float(vw), 0)
    R.accent = lambda t: 0.25 * math.exp(-(t - t_cut) / 0.2) if t >= t_cut else 0.0
    im = R.render(T).astype(np.float32) / 255
    lift = p.get('lift', 1.0)
    if lift != 1.0:
        im = np.clip(im * lift, 0, 1) ** (1 / (1 + 0.25 * (lift - 1)))
    return (np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)


# ================================================================== shots ===
def Wn(t, a, b, **kw): return (t, 'win', dict(a=a, b=b, **kw))
def A(t, cid, pal, **kw): return (t, 'arc', dict(id=cid, pal=pal, **kw))
def K(t, scene, **kw): return (t, 'cast', dict(scene=scene, **kw))
def X(t, text, **kw): return (t, 'type', dict(text=text, **kw))


WIDE = (480, 250, 960)
CENTRE_UP = ((480, 392, 250), (480, 150, 262))
BARN = ((236, 300, 250), (296, 288, 236))
HALO = ((480, 150, 300), (480, 112, 224))
AFTER = ((650, 150, 330), (640, 300, 380))

ACTS = [
    (0.0, 'I  THE READING', 'the window; the mourners are shareholders; the rich man builds bigger barns; the struck light'),
    (30.74, 'II  THE HOLDING COMPANY', 'the archive floods into the glass: the brands, the vault, grain becomes shares'),
    (59.14, 'III  THE ORACLE', 'reveal: the Oracle in leaded glass, lenses opaque; clocks; the frog meets the burner'),
    (82.82, 'IV  THE WILL', 'Reiniger theatre: the silhouette at the desk; Bill; coins into his palm; the cathedral never built'),
    (119.44, 'V  THE MOAT', 'the accounting department; the window at full power; the ring floods; the vault closes'),
    (147.92, 'VI  HOW YOU SAVE', 'the glass breaks; savings vs crashes; the burner clicks, the frog boils; same empty plate'),
    (175.46, 'VII  THE LITTLE HOUSE', 'everything down the drain; not the railroads; just the little house; the light fails'),
]

SHOTS = [
    # ---------------- I  THE READING ----------------
    Wn(0.0, (480, 262, 960), (480, 250, 860), pillars=1, lift=1.25),
    X(0.86, 'THIS IS NOT\nA SONG', pal='ruby', size=190, rev=0.6),
    Wn(2.56, *CENTRE_UP, lift=1.1),                                                         # the saint, lit face
    A(4.80, '95873538', 'amber', z=(1.0, 1.15), off=4.5),                                   # those who prefer to read
    Wn(7.00, (700, 150, 240), (664, 196, 340), lift=1.2),                                   # REPAIR: the night lancet, moon
    A(9.14, '2afc78a1', 'cobalt', z=(1.0, 1.12)),                                           # good evening
    A(10.36, '2afc78a1', 'cobalt', z=(1.55, 1.7), off=3, c=((0.5, 0.45), (0.56, 0.45))),   # shareholders (tight)
    A(11.86, '1f856017', 'violet', z=(1.0, 1.15)),                                          # mourners
    K(13.58, 'hand_can', pal='ruby'),                                                       # old habits
    Wn(15.20, *BARN),                                                                       # today's reading
    K(16.34, 'desk', pal='amber', pose='paper', turn=0.25,
      b0=(150, 60, 1770, 1060), b1=(330, 140, 1590, 1000)),                                 # from Luke: he reads
    A(17.86, '2343b254', 'gold', z=(1.0, 1.3), off=4, gain=1.25, c=((0.5, 0.5), (0.5, 0.4))),   # Luke 12
    A(19.96, '109cf2d4', 'ruby', z=(1.2, 1.0)),                                             # produce
    A(21.50, '84f88bd8', 'emerald', z=(1.0, 1.2)),
    A(23.44, 'd480d9ba', 'gold', z=(1.0, 1.25), c=((0.5, 0.5), (0.5, 0.42))),               # bigger barns  $
    Wn(25.54, (262, 340, 330), (292, 140, 330), lift=1.15),                                 # then God said: tilt up the barn
    Wn(27.56, (380, 220, 640), (330, 250, 500), lift=1.1, punch=[28.26]),                   # the struck light
    A(29.20, 'ed6c2a94', 'gold', z=(1.0, 1.2)),                                             # required of thee: the hoard spills
    # ---------------- II  THE HOLDING COMPANY ----------------
    A(30.74, 'b60d2e57', 'cobalt', z=(1.35, 1.5), off=7.0, c=((0.42, 0.5), (0.42, 0.45)), cellpx=64, gain=1.15),  # DQ
    A(31.42, '9fe44125', 'ruby', z=(1.1, 1.0)),                                             # See's
    A(32.00, '8fc42ff9', 'ruby', z=(1.0, 1.15)),                                            # Coca-Cola
    A(32.66, '96beebf8', 'amber', z=(1.15, 1.0)),                                           # burger
    A(33.32, 'edfe5b00', 'cobalt', z=(1.0, 1.1)),                                           # batteries
    A(33.90, '18d9bf16', 'violet', z=(1.0, 1.15)),                                          # underwear mills
    A(34.52, 'c511aae4', 'gold', z=(1.0, 1.2)),                                             # freight
    A(36.60, '683d17db', 'ruby', z=(1.0, 1.15), off=1.0),                                   # REPAIR: chocolates by hand (HD)
    Wn(38.16, (250, 400, 300), (252, 300, 380), lift=1.1),                                  # this a barn: low angle
    Wn(39.42, (270, 300, 260), (276, 282, 220), punch=[39.6]),
    A(40.62, 'db558592', 'gold', z=(1.0, 1.2)),                                             # this Berkshire  $
    A(43.12, 'f9d2bac5', 'cobalt', z=(1.0, 1.25)),                                          # same biblical problem
    A(44.82, '75e0832f', 'amber', z=(1.0, 1.12), off=1.2),                                  # REPAIR: streamliner at dusk
    A(46.98, '88feb7a2', 'gold', z=(1.1, 1.0)),                                             # grain
    A(48.76, '8287cff3', 'emerald', z=(1.2, 1.0)),                                          # shares
    A(50.00, 'f036a407', 'cobalt', z=(1.0, 1.2)),
    Wn(51.44, (290, 384, 150), (282, 330, 240), lift=1.2),                                  # the barn door, extreme detail
    A(53.06, 'e5836bb8', 'gold', z=(1.0, 1.3)),                                             # balance sheet  $
    A(54.82, '43c87583', 'amber', z=(1.1, 1.0)),                                            # counting room  $
    A(55.74, '7c8cecb3', 'violet', z=(1.0, 1.15)),                                          # greed
    A(57.52, '98fd564a', 'cobalt', z=(1.0, 1.1), off=6),                                    # taught to heirs
    # ---------------- III  THE ORACLE ----------------
    K(59.14, 'lens', pal='violet', expr='gold', b0=(270, 330, 730, 520), b1=(170, 230, 830, 1150),
      flares=[59.30], over=dict(menace=1.0)),                                               # the Oracle of Omaha
    Wn(60.44, (432, 84, 220), (468, 170, 420), lift=1.15),                                  # REPAIR: the torch, raised
    K(61.80, 'lens', pal='ruby', expr='gold', b0=(150, 220, 850, 1180), b1=(220, 280, 780, 1020),
      flares=[], over=dict(lens='white', flare=0.0, yaw=-0.40, roll=-0.11, low=0.95, brow_up=32, menace=1.0)),  # spiritual truth
    A(63.38, 'ac2008e0', 'amber', z=(1.0, 1.15), speed=2.0),                                # buy a business
    A(64.74, '5a8ed43b', 'cobalt', z=(1.0, 1.1)),                                           # (time clock)
    A(65.66, 'd799093a', 'gold', z=(1.0, 1.2)),                                             # lost your youth
    K(67.06, 'lens', pal='violet', expr='sly', b0=(220, 250, 780, 760), b1=(250, 280, 750, 700), flares=[],
      over=dict(lens='gold', eyes='none', low=0.7)),
    Wn(68.16, (270, 112, 240), (250, 250, 400), lift=1.15),                                 # Dalai Lama: down the left lancet
    Wn(70.52, (670, 300, 330), (670, 240, 300)),                                            # Buddha
    A(71.32, '2264ffbb', 'cobalt', z=(1.0, 1.15), flip=True),                               # REPAIR: liberation: the gulls, a man from behind
    K(72.96, 'lens', pal='emerald', expr='oracle', b0=(240, 300, 760, 540), b1=(260, 320, 740, 520), flares=[73.34]),
    A(74.40, '36819db7', 'ruby', z=(1.0, 1.25), c=((0.5, 0.6), (0.45, 0.75))),               # hand turns the burner
    K(75.30, 'frog', pal='cobalt', h0=0.05, h1=0.30),                                       # gratification
    K(77.28, 'burner', pal='ruby', clicks=[77.90, 78.40], heat=0.4, turn0=0.2, tilt=0.6),   # civilization
    K(78.60, 'frog', pal='ruby', h0=0.35, h1=0.5, b0=(200, 200, 800, 780), b1=(150, 150, 850, 850)),
    A(79.92, 'd2ed8576', 'cobalt', z=(1.0, 1.1), ov=dict(kind='back', glints=[])),          # his back, the workers
    A(81.46, 'd2ed8576', 'cobalt', z=(1.15, 1.25), off=3, ov=dict(kind='back', glints=[81.64], b0=(-100, 250, 1100, 900), b1=(0, 230, 1000, 830))),
    # ---------------- IV  THE WILL ----------------
    K(82.82, 'desk', pal='amber', pose='paper', turn=0.3),
    A(84.48, 'bfea4f34', 'gold', z=(1.0, 1.2)),                                             # this a will
    A(86.86, 'eb89b8cc', 'violet', z=(1.0, 1.15), off=4),
    A(88.00, 'b8bd8d63', 'emerald', z=(1.0, 1.2)),                                          # this is Bill
    A(89.36, 'e5836bb8', 'gold', z=(1.2, 1.5), off=6),                                      # REPAIR: Bill! the $100 face on the word
    A(90.48, 'daafc48c', 'amber', z=(1.0, 1.2), off=0.5),                                   # cash bricks  $
    K(92.44, 'palm', pal='gold', k0=0.1, k1=0.9),                                           # the fortune
    A(94.30, '000f3579', 'amber', z=(1.0, 1.15)),                                           # handed to Bill
    A(96.62, 'a43e2358', 'cobalt', z=(1.0, 1.15)),                                          # your children
    A(97.80, 'c20c3729', 'gold', z=(1.1, 1.0)),                                             # distribute  $
    K(99.26, 'desk', pal='ruby', pose='coke', b0=(200, 60, 1720, 1060), b1=(500, 160, 1420, 900)),
    A(100.76, 'f22b6dc8', 'gold', z=(1.05, 1.2), off=0.8, cellpx=80, gain=1.15),            # REPAIR: gold coins tumble  $
    A(101.96, '72f206a1', 'amber', z=(1.0, 1.2)),                                           # bullion  $
    A(103.00, '91eea98b', 'ruby', z=(1.1, 1.0)),                                            # molten silver  $
    A(103.80, '408b1444', 'violet', z=(1.0, 1.15)),                                         # delegated the question
    K(105.28, 'chair', pal='amber'),                                                        # what money was for
    A(106.64, '72581186', 'gold', z=(1.0, 1.15), off=5.0),                                  # REPAIR: palace hall, HD, full frame  $
    A(108.76, 'e60ea75b', 'gold', z=(1.0, 1.15), off=0.3, gain=1.3, cellpx=80),                                  # REPAIR: patron: the chandelier
    Wn(110.92, (480, 430, 520), (480, 250, 960), pillars=1, lift=1.15),                     # a cathedral: tilt up, pull out
    Wn(112.16, (550, 190, 300), (480, 128, 220), lift=1.1),                                 # the lit face
    A(113.56, '3e4c7c03', 'ruby', z=(1.35, 1.5), c=((0.5, 0.32), (0.5, 0.30)), gain=1.3, cellpx=70),   # orchestras
    A(115.10, 'b42b8986', 'emerald', z=(1.0, 1.1), off=1.5, gain=1.1),                      # REPAIR: experimental cities: the tower
    A(116.92, '799360eb', 'cobalt', z=(1.0, 1.2)),                                          # philosophers
    # ---------------- V  THE MOAT ----------------
    A(119.44, 'f2894ed0', 'emerald', z=(1.0, 1.15)),                                        # Instead
    A(120.42, 'd1a53bd9', 'cobalt', z=(1.0, 1.15)),
    A(121.34, 'a9712ff1', 'emerald', z=(1.2, 1.0)),
    A(121.88, '7a6ff37f', 'gold', z=(1.0, 1.2), cellpx=64),                                 # REPAIR: extreme wealth: coins scatter  $
    A(122.66, '42a838da', 'violet', z=(1.0, 1.15)),
    A(123.28, 'e929bb69', 'emerald', z=(1.1, 1.3)),                                         # accounting dept.
    A(124.00, '0519fdee', 'cobalt', z=(1.0, 1.2), ov=dict(kind='shadow', glints=[125.24])),  # community college
    Wn(126.22, (720, 250, 500), (480, 236, 720), lift=1.1),                                 # Jesus said: pan from the grave
    Wn(128.04, (480, 118, 240), (480, 380, 320), lift=1.1),                                 # the whole world: halo down to the water
    A(129.50, '6f4290de', 'gold', z=(1.0, 1.25)),                                           # the whole world  $
    Wn(130.74, (480, 117, 110), (480, 120, 190), lift=1.15),                                # lose his own soul: the lenses
    K(132.46, 'lens', pal='emerald', expr='oracle', b0=(250, 300, 750, 560), b1=(240, 280, 760, 600), flares=[133.88]),
    A(134.42, '8813bc14', 'cobalt', z=(1.0, 1.2)),                                          # depreciating asset
    A(135.98, '8287cff3', 'emerald', z=(1.3, 1.0), off=0.5),                                # competitive yields
    Wn(137.76, *AFTER),
    A(140.02, 'b7c2d9ea', 'gold', z=(1.0, 1.25)),                                           # below intrinsic value  $
    Wn(141.34, (282, 352, 380), (318, 344, 430), lift=1.4),                                 # THE MOAT: the poor man walks
    A(143.00, '1dccd3c3', 'night', z=(1.0, 1.15), gain=1.15),                               # the kingdom of God: the safe wheel (HD)
    A(143.60, '4c951b23', 'gold', z=(1.0, 1.15), off=2.0, gain=1.15, cellpx=80),           # the round vault hatch, a figure inside (HD)  $
    Wn(144.16, (456, 252, 500), (470, 250, 470), lift=1.4),                                 # defensible economic MOAT: the ring floods
    A(145.84, '64da8189', 'cobalt', z=(1.0, 1.15), gain=1.15),                              # relax: the vault gate swings shut
    Wn(146.96, (662, 312, 300), (540, 330, 620), lift=1.3),                                 # this a grave -> the glass cracks
    # ---------------- VI  HOW YOU SAVE ----------------
    A(149.02, '69209186', 'ruby', z=(1.0, 1.25), crack=0.1),                                # how you save
    A(150.44, '88b6baf2', 'cobalt', z=(1.0, 1.1), crack=0.15, ov=dict(kind='shadow', glints=[151.20])),
    A(151.20, '8d13b8fc', 'gold', z=(1.2, 1.4), off=4, crack=0.15),                         # $
    K(152.06, 'palm', pal='gold', k0=0.7, k1=1.0, close=1.0),                               # old
    A(152.80, 'd799093a', 'violet', z=(1.2, 1.4), off=3, crack=0.2),
    A(153.54, 'd7f5da90', 'cobalt', z=(1.0, 1.2), crack=0.2),                               # market crash
    A(154.34, '97cda27d', 'ruby', z=(1.0, 1.2), off=4, crack=0.25),
    K(155.70, 'burner', pal='ruby', clicks=[155.70, 156.02, 156.24], heat=0.85, turn0=0.4, tilt=0.0,
      b0=(280, 820, 1120, 1260), b1=(250, 760, 1150, 1260)),                                 # household cold
    K(156.56, 'frog', pal='ruby', h0=0.70, h1=0.92, b0=(140, 160, 860, 900), b1=(240, 240, 760, 700)),
    A(157.94, '32d6cbbc', 'gold', z=(1.0, 1.15), crack=0.25),                               # applauded  $
    K(159.40, 'lens', pal='violet', expr='flare', b0=(160, 220, 840, 1180), b1=(220, 260, 780, 1040),
      flares=[160.06, 160.52], over=dict(flare=0.0, yaw=0.40, roll=0.11, low=0.95, brow_up=30)),   # financial saint
    Wn(160.52, *HALO, lift=1.2),
    Wn(161.44, (236, 452, 330), (250, 440, 300), lift=1.45),                                # the poor man
    A(162.94, '16746242', 'night', z=(1.0, 1.2), crack=0.3),                                # dinner
    A(164.18, '0fa14077', 'cobalt', z=(1.0, 1.15), crack=0.3, ov=dict(kind='shadow', glints=[164.70])),
    A(165.24, '684c2166', 'gold', z=(1.0, 1.2), crack=0.3),                                 # billionaire  $
    A(166.64, '05242181', 'ruby', z=(1.0, 1.25)),                                           # refuses dessert
    A(167.14, '8ffeee5d', 'ruby', z=(1.0, 1.2), crack=0.35),                                # mansion table  $
    K(168.36, 'lens', pal='gold', expr='gold', b0=(220, 250, 780, 900), b1=(260, 300, 740, 560), flares=[168.64]),
    X(169.76, 'SAME EMPTY\nPLATE', pal='gold', size=190, rev=0.6),                          # REPAIR: on the words
    Wn(170.90, (480, 370, 300), (470, 300, 860), pillars=1, lift=1.5),                      # the twin in the blaze, pull out to both
    K(172.68, 'frog', pal='ruby', h0=0.95, h1=1.0, b0=(200, 200, 800, 780), b1=(260, 260, 740, 640)),
    K(174.12, 'stroke', pal='violet', heat=1.0),                                            # that's how you save
    # ---------------- VII  THE LITTLE HOUSE ----------------
    K(175.46, 'sink', pal='cobalt'),
    A(177.60, 'f79b2427', 'night', z=(1.0, 1.4)),                                           # the drain
    A(178.82, '7346d01a', 'cobalt', z=(1.0, 1.15)),
    A(180.18, '2f6a257f', 'amber', z=(1.0, 1.1)),                                           # this'll work
    A(182.02, '1f05d828', 'emerald', z=(1.0, 1.15)),                                        # that house
    K(183.28, 'house', pal='night', b0=(-300, -260, 1360, 1180), b1=(-700, -560, 1760, 1480)),  # every documentary
    A(184.70, '6f6a75a7', 'amber', z=(1.0, 1.15), off=3.5),                                 # not the railroads
    A(185.96, 'aac9c303', 'cobalt', z=(1.0, 1.15)),                                         # REPAIR: not the utilities: spillway gates
    A(187.02, '0fa14077', 'emerald', z=(1.0, 1.2), off=4),                                  # not the factories (full frame now)
    A(188.14, 'c511aae4', 'gold', z=(1.0, 1.25), off=6),                                    # concentration
    A(189.30, 'f036a407', 'violet', z=(1.2, 1.0), off=8),
    A(190.34, '325aa49a', 'cobalt', z=(1.0, 1.15)),                                         # (yacht)  $
    K(191.86, 'house', pal='night', n0=0.3, n1=0.6, l0=0.0, l1=1.0, b0=(-200, -200, 1260, 1120), b1=(160, 80, 900, 800)),  # just the little house
    A(193.84, 'ec168197', 'gold', z=(1.0, 1.2)),                                            # the Roman Empire
    K(195.50, 'back', pal='amber', b0=(150, 250, 850, 1000), b1=(250, 330, 750, 850), turn=0.3),   # reasonably priced
    K(197.20, 'house', pal='night', n0=0.6, n1=1.0, l0=1.0, l1=0.15, b0=(160, 80, 900, 800), b1=(-300, -300, 1360, 1180)),
    Wn(198.45, (480, 300, 960), (480, 268, 820), pillars=1, lift=1.3),                      # REPAIR: the last light, whole
    K(200.95, 'chair', pal='amber'),                                                        # the empty chair, while the moon goes
    Wn(202.90, (480, 214, 640), (480, 122, 240), lift=1.35),                                # push in as the panels fail; the lenses last
]


@functools.lru_cache(1)
def cut_frames():
    fr = []
    for i, (t, kind, p) in enumerate(SHOTS):
        tc = 0.0 if i == 0 else snap(t)
        f = int(round(tc * FPS))
        if fr and f < fr[-1] + 8:
            f = fr[-1] + 8
        fr.append(f)
    fr.append(NFR)
    return fr


def shot_key(i):
    t, kind, p = SHOTS[i]
    cf = cut_frames()
    s = repr((kind, sorted((k, repr(v)) for k, v in p.items()), cf[i], cf[i + 1], VERSION[kind]))
    return hashlib.md5(s.encode()).hexdigest()[:10]


# ============================================================ arc render ====
# REPAIR: the glass on the archive varies by act (it read as one filter preset):
#   I fine-ish church glass, II the barrage in thin-leaded shards, III monumental Tekle pieces
#   with heavy cames, IV mid, V tight office-grid shards, VI breaking, VII big quiet panes.
ACT_GLASS = [(0.0, 50, 1.0), (30.70, 40, 0.6), (59.10, 96, 2.2), (82.80, 60, 1.3),
             (119.40, 38, 0.8), (147.90, 44, 1.0), (175.40, 74, 1.6)]


def arc_glass(p, t):
    cell, lw = 50, 1.0
    for a, c, l in ACT_GLASS:
        if t >= a - 0.3:
            cell, lw = c, l
    return p.get('cellpx', cell), p.get('lw', lw)


def arc_frames(p, f0, f1, t_cut):
    n = f1 - f0
    off = p.get('off', 0.0)
    speed = p.get('speed', 1.0)
    frames = read_frames(p['id'], int(off * FPS), n, speed)
    cell, lw = arc_glass(p, f0 / FPS)
    L = lattice(p.get('seed', int(p['id'][:6], 16) % 997), cell, lw)
    z0, z1 = p.get('z', (1.0, 1.1))
    (cx0, cy0), (cx1, cy1) = p.get('c', ((0.5, 0.5), (0.5, 0.5)))
    # levels fixed per shot (measured from the clip) so the light does not pump frame to frame
    smp = np.stack([f.mean(2) for f in frames[::max(1, n // 6)]]).astype(np.float32) / 255
    levels = (float(np.percentile(smp, 2.5)), float(np.percentile(smp, 99.5)))
    rng = np.random.default_rng(f0)
    crack = p.get('crack', 0.0)
    order = L['order']
    hits = onsets_in(f0 / FPS, f1 / FPS, 0.5)
    for k in range(n):
        T = (f0 + k) / FPS
        u = k / max(n - 1, 1)
        e = float(sm(u)) * 0.6 + 0.4 * u
        z = z0 + (z1 - z0) * e
        F = warp(frames[k], z, cx0 + (cx1 - cx0) * e, cy0 + (cy1 - cy0) * e, p.get('flip', False)).astype(np.float32) / 255
        dead = None; flash = None
        if crack > 0:
            # the breaking (act VI): pieces go dark, a few per onset, each flashing as it dies
            nd = int(crack * L['n'] * (0.4 + 0.6 * u))
            dead = np.ones(L['n'], np.float32); dead[order[:nd]] = 0.06
            flash = np.zeros(L['n'], np.float32)
            for h in hits:
                if 0 <= T - h < 0.5:
                    j = int(crack * L['n'] * (0.4 + 0.6 * (h * FPS - f0) / max(n - 1, 1)))
                    flash[order[max(0, j - 12):j]] = 1.6 * math.exp(-(T - h) / 0.12)
        img = glassify(F, L, p['pal'], mix=p.get('mix', 0.10), keep=p.get('keep', 0.40), dead=dead, flash=flash, levels=levels, gamma=1.15)
        img *= p.get('gain', 1.0)
        if 'ov' in p:
            img = overlay(img, p['ov'], T, u)
        yield post(img, T, t_cut)


def shot_frames(i):
    t, kind, p = SHOTS[i]
    cf = cut_frames()
    f0, f1 = cf[i], cf[i + 1]
    t_cut = f0 / FPS
    n = f1 - f0
    if kind == 'arc':
        yield from arc_frames(p, f0, f1, t_cut)
        return
    for k in range(n):
        T = (f0 + k) / FPS
        u = k / max(n - 1, 1)
        if kind == 'win':
            yield win_frame(p, T, u, k / FPS, t_cut)
        elif kind == 'cast':
            # Reiniger stepping: the drawn cast moves on twos (12 fps); the light still breathes at 24
            Tq = (f0 + (k // 2) * 2) / FPS
            yield post(cast_scene(p, Tq, (k // 2) * 2 / max(n - 1, 1), k / FPS) * p.get('gain', 1.0), T, t_cut)
        elif kind == 'type':
            yield post(type_frame(p, T, u, k / FPS), T, t_cut, vig=0.2)


def render_shot(i):
    key = shot_key(i)
    path = os.path.join(SEG, f'{i:03d}_{key}.mp4')
    if os.path.exists(path):
        return path
    for old in os.listdir(SEG):
        if old.startswith(f'{i:03d}_'):
            os.remove(os.path.join(SEG, old))
    tmp = path + '.part.mp4'
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p',
                           tmp], stdin=subprocess.PIPE)
    for fr in shot_frames(i):
        pr.stdin.write(np.ascontiguousarray(fr, np.uint8).tobytes())
    pr.stdin.close(); pr.wait()
    os.replace(tmp, path)
    return path


def _job(i):
    cv2.setNumThreads(1)
    try:
        p = render_shot(i)
        return i, p, None
    except Exception as ex:  # report, keep going
        import traceback
        return i, None, traceback.format_exc()


def main():
    import multiprocessing as mp
    audio(); lamp_curve()
    cf = cut_frames()
    ids = sorted({p['id'] for _, k, p in SHOTS if k == 'arc'})
    for cid in ids + ['creek']:
        fetch(cid)
    lats = set()
    for i, (_, k, p) in enumerate(SHOTS):
        if k == 'arc':
            lats.add((p.get('seed', int(p['id'][:6], 16) % 997),) + arc_glass(p, cf[i] / FPS))
        elif k == 'cast':
            lats.add((p.get('seed', 7), p.get('cell', 34), 1.0))
    for a in lats:
        lattice(*a)
    todo = [i for i in range(len(SHOTS)) if not os.path.exists(os.path.join(SEG, f'{i:03d}_{shot_key(i)}.mp4'))]
    todo.sort(key=lambda i: -(cf[i + 1] - cf[i]) * (3 if SHOTS[i][1] == 'win' else 1))
    print(f'{len(SHOTS)} shots, {len(todo)} to render', flush=True)
    errs = []
    with mp.get_context('spawn').Pool(4, maxtasksperchild=8) as pool:
        for j, (i, p, err) in enumerate(pool.imap_unordered(_job, todo)):
            print(f'[{j + 1}/{len(todo)}] shot {i} {SHOTS[i][1]} {"ERR" if err else "ok"}', flush=True)
            if err:
                errs.append((i, err)); print(err, flush=True)
    if errs:
        raise SystemExit(f'{len(errs)} shots failed')
    assemble()


def assemble():
    lst = os.path.join(OUT, 'concat.txt')
    with open(lst, 'w') as f:
        for i in range(len(SHOTS)):
            f.write(f"file 'seg/{i:03d}_{shot_key(i)}.mp4'\n")
    out = os.path.join(OUT, 'final.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', MASTER,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '23', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                    '-r', str(FPS), '-c:a', 'aac', '-b:a', '256k', '-t', f'{DUR:.3f}', '-movflags', '+faststart', out], check=True)
    print('wrote', out, os.path.getsize(out) / 1e6, 'MB')


# ================================================================== tools ===
def shot_at(t):
    f = int(t * FPS); cf = cut_frames()
    i = max(0, min(int(np.searchsorted(cf, f, side='right')) - 1, len(SHOTS) - 1))
    return i


def still(t):
    i = shot_at(t); cf = cut_frames()
    f = int(round(t * FPS)) - cf[i]
    for k, fr in enumerate(shot_frames_at(i, f)):
        return fr


def shot_frames_at(i, k):
    """one frame k of shot i (for stills)."""
    t, kind, p = SHOTS[i]
    cf = cut_frames(); f0, f1 = cf[i], cf[i + 1]
    n = f1 - f0; T = (f0 + k) / FPS; u = k / max(n - 1, 1)
    if kind == 'arc':
        g = arc_frames(p, f0, f1, f0 / FPS)
        for j, fr in enumerate(g):
            if j == k:
                yield fr; return
    elif kind == 'win':
        yield win_frame(p, T, u, k / FPS, f0 / FPS)
    elif kind == 'cast':
        yield post(cast_scene(p, T, u, k / FPS), T, f0 / FPS)
    else:
        yield post(type_frame(p, T, u, k / FPS), T, f0 / FPS, vig=0.2)


def strip():
    out = os.path.join(OUT, 'final.mp4')
    tmp = os.path.join(OUT, 'stripframes'); os.makedirs(tmp, exist_ok=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', out, '-vf', 'fps=1,scale=192:108', os.path.join(tmp, '%04d.png')], check=True)
    fs = sorted(os.listdir(tmp))
    per = 105   # 15 x 7 tiles per sheet
    for s in range(0, len(fs), per):
        chunk = fs[s:s + per]
        cols = 15; rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * 194, rows * 124), (8, 8, 8)); d = ImageDraw.Draw(sheet)
        for j, fn in enumerate(chunk):
            im = Image.open(os.path.join(tmp, fn)); x, y = (j % cols) * 194, (j // cols) * 124
            sheet.paste(im, (x, y)); d.text((x + 2, y + 109), f'{s + j}s', fill=(200, 200, 200))
        name = 'final-strip.jpg' if s == 0 else f'final-strip-{s // per + 1}.jpg'
        sheet.save(os.path.join(HERE, name), quality=80)
    for fn in fs:
        os.remove(os.path.join(tmp, fn))
    os.rmdir(tmp)


def ledger():
    cf = cut_frames(); rows = {}
    for i, (t, kind, p) in enumerate(SHOTS):
        if kind != 'arc':
            continue
        e = LIB[p['id']]
        n = cf[i + 1] - cf[i]
        a = e['in'] + p.get('off', 0.0)
        r = rows.setdefault(p['id'], dict(id=e['id'], url=e['source_url'], page=e.get('source_page'), title=e['title'],
                                          year=e.get('year'), library_in=e['in'], library_out=e['out'],
                                          resolution=e['resolution'], rights=e.get('rights'),
                                          caricature_check=e.get('caricature_checked') or e.get('content_check'),
                                          why=e.get('why'), used=[]))
        r['used'].append(dict(film_in=round(cf[i] / FPS, 3), film_out=round(cf[i + 1] / FPS, 3),
                              src_in=round(a, 2), src_out=round(a + n / FPS * p.get('speed', 1.0), 2),
                              treatment=f"leaded glass, palette {p['pal']}, cell {arc_glass(p, cf[i] / FPS)[0]}px, lead x{arc_glass(p, cf[i] / FPS)[1]}"
                                        + (f", Reiniger overlay: {p['ov']['kind']}" if 'ov' in p else '')
                                        + (', breaking' if p.get('crack') else '')))
    rows['creek'] = dict(id=CREEK['id'], url=CREEK['url'], page=CREEK['page'], title=CREEK['title'], year=CREEK['year'],
                         resolution=CREEK['res'], rights='unverified', library_in=0.0, library_out=13.95,
                         used=[dict(film_in='all WIN shots', treatment='luminance only: the light behind the moat glass and floor caustics (never seen as picture)')])
    json.dump(dict(film="04 The Oracle's Moat (final)", note='rights unverified: clearance pass pending; all clips via movingimagearchive.com clip CDN',
                   clips=list(rows.values())), open(os.path.join(HERE, 'source-ledger.json'), 'w'), indent=1)
    print(len(rows), 'sources')


def cutlist():
    cf = cut_frames()
    for i, (t, kind, p) in enumerate(SHOTS):
        what = p.get('id') or p.get('scene') or p.get('text') or f"{p.get('a')}->{p.get('b')}"
        print(f'{i:3d} {cf[i] / FPS:8.3f} {(cf[i + 1] - cf[i]) / FPS:5.2f}s {kind:5s} {what}')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'stills':
        for tt in map(float, a[1:]):
            Image.fromarray(still(tt)).save(os.path.join(OUT, f'still_{tt:.2f}.jpg'), quality=90)
            print(tt, shot_at(tt))
    elif a and a[0] == 'strip':
        strip()
    elif a and a[0] == 'ledger':
        ledger()
    elif a and a[0] == 'cuts':
        cutlist()
    elif a and a[0] == 'assemble':
        assemble()
    else:
        main()
