"""Film 12 . WARREN BUFFETT . FINAL (whole song, 0 -> 112.849 s, master unaltered).

Medium (FINAL-BRIEF table): the empty revolving door, press flashes, a Scher type wall.
Palette: black / white + flash.  Every archival frame is reduced to neutral luminance; the
drawn cast is rendered by cast/cast.py and converted to the same luminance, lit like a
flash photograph.

Acts (see FINAL.md):
  I    0.00-19.32  THE STRUCTURE      door in the dark -> corporate/training/worker stock ->
                                      the machine -> the sink (scale ladder basin -> dam)
  II  19.32-31.30  THE POSTER CHILD   traces (Coke, burgers, DQ, newspaper, driver) -> a wheat-
                                      pasted wall of the drawn Oracle, shot from below, flashes
  III 31.30-55.28  THE AMBUSH / THE BURNER  press pack vs the drawn revolving door; each pass
                                      reveals something different (Report divergence); then the
                                      frog and the hand that turns the burner up
  IV  55.28-92.42  MONEY / PEOPLE / PROFIT  money shots 1-up -> 2-up -> 3x3 walls, cross-cut with
                                      workers, the boil and the looming Oracle (most intense)
  V   92.42-112.85 THE WALL           the questions of record become a slab wall over the door;
                                      closure strobe; afterimage of his glasses

Run:  python3 final.py            (full render, 4 processes)
      python3 final.py --t0 30 --t1 40 --out test.mp4   (a window, for checking)
      python3 final.py --strip    (1 fps contact strips from out/final.mp4)
"""
import math, os, sys, json, subprocess, functools, hashlib
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
OUT = os.path.join(HERE, 'out')
SRCD = os.path.join(OUT, 'src')
sys.path.insert(0, os.path.join(ROOT, 'cast'))
sys.path.insert(0, os.path.join(FILM, 'src'))
import cast as C          # the shared drawn cast (imported, never copied)
import looks as LK        # this film's measured word timings (ASR) for the wall

W, H, FPS = 1280, 720, 24
T_END = 112.849
NFR = int(math.ceil(T_END * FPS))
MASTER = os.path.join(ROOT, '.masters', '12.ogg')
F_BLACK = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
cv2.setNumThreads(1)

# =====================================================================================
# measured timing
# =====================================================================================
def _measure():
    cp = os.path.join(OUT, 'onsets.json')
    if os.path.exists(cp):
        return json.load(open(cp))
    import librosa
    y, sr = librosa.load(MASTER, sr=22050, mono=True)
    hop = 256
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop)
    t = librosa.frames_to_time(on, sr=sr, hop_length=hop)
    s = env[on] / env.max()
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    d = dict(onsets=[[float(a), float(b)] for a, b in zip(t, s)], rms=(rms / rms.max()).round(4).tolist(),
             rms_hop=512 / sr)
    os.makedirs(OUT, exist_ok=True)
    json.dump(d, open(cp, 'w'))
    return d

MEAS = _measure()
ONS = [tuple(o) for o in MEAS['onsets']]
ONT = np.array([o[0] for o in ONS]); ONS_S = np.array([o[1] for o in ONS])
BEATS = np.array(json.load(open(os.path.join(ROOT, 'src', 'beatgrids.json')))['12']['beat_times'])

def snap(t, tol=0.15):
    """nearest measured onset to t (within tol), else t."""
    i = int(np.argmin(np.abs(ONT - t)))
    return float(ONT[i]) if abs(ONT[i] - t) <= tol else t

def onsets_in(a, b, thr=0.0):
    return [(t, s) for t, s in ONS if a < t < b and s >= thr]

def cutpoints(a, b, minlen=0.38, maxlen=1.6, thr=0.32):
    """cut times between a and b on measured onsets: strong onsets first, spaced >= minlen,
    gaps > maxlen filled with the strongest weaker onset inside them."""
    cand = sorted(onsets_in(a + minlen * 0.8, b - minlen * 0.8), key=lambda o: -o[1])
    pts = [a, b]
    for t, s in cand:
        if s < thr: break
        if all(abs(t - p) >= minlen for p in pts):
            pts.append(t)
    pts.sort()
    changed = True
    while changed:
        changed = False
        for i in range(len(pts) - 1):
            if pts[i + 1] - pts[i] > maxlen:
                inside = [(t, s) for t, s in ONS if pts[i] + minlen * 0.7 < t < pts[i + 1] - minlen * 0.7]
                if inside:
                    pts.append(max(inside, key=lambda o: o[1])[0])
                else:
                    pts.append((pts[i] + pts[i + 1]) / 2)
                pts.sort(); changed = True
                break
    return pts

def beat_env(t, tau=0.12):
    i = int(np.searchsorted(BEATS, t + 1e-9)) - 1
    return math.exp(-(t - BEATS[i]) / tau) if i >= 0 else 0.0

# word onsets of record (ASR, src/asr.json)
ASRW = [(w[0], w[1]) for s in json.load(open(os.path.join(ROOT, 'src', 'asr.json')))['12'] for w in s['words']]
def word_t(word, after=0.0):
    for w, t in ASRW:
        if t >= after - 1e-6 and w.lower().strip('.,?').replace('-', '') == word:
            return t
    raise KeyError(word)

# =====================================================================================
# sources (archival, candidate, rights unchecked -> source-ledger.json)
# =====================================================================================
SEL = {c['id'][:8]: c for c in json.load(open(os.path.join(OUT, 'sel.json')))}
# repair pass: sharper library alternates (HD vault / safes / factory, coins, clerks, an HD stand-in from behind)
for _c in json.load(open(os.path.join(ROOT, 'library', 'library.json')))['clips']:
    if _c['id'][:8] in ('2343b254', '64da8189', '50c3bced', '0fa14077', '7a6ff37f', '0519fdee', '1f856017', '69209186'):
        SEL.setdefault(_c['id'][:8], _c)
EXTRA = json.load(open(os.path.join(OUT, 'extra.json')))
REELSRC = json.load(open(os.path.join(FILM, 'src', 'ledger_shots.json')))
USED = {}       # key -> list of (clip_in, clip_out, where)  (filled while building the EDL)

def src_window(key):
    """usable window inside the downloaded clip file (clip-relative seconds)."""
    if key in SEL:
        c = SEL[key]; return c['in'] - c['clip_in'], c['out'] - c['clip_in']
    if key in EXTRA:
        return 0.0, float(EXTRA[key]['probe'][1])
    return 0.0, 99.0

def use(key, off, dur, where):
    a, b = src_window(key)
    o = a + off
    if o + dur > b: o = max(a, b - dur)
    USED.setdefault(key, []).append((round(o, 2), round(min(o + dur, b), 2), where))

_dec = {}
def decode(key, off, dur):
    """gray uint8 frames at 24 fps, native size (HD scaled to <= 960 wide)."""
    k = (key, round(off, 2), round(dur, 2))
    if k in _dec:
        return _dec[k]
    if len(_dec) > 60:
        _dec.pop(next(iter(_dec)))
    path = os.path.join(SRCD, key + '.mp4')
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height',
                         '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    sw, sh = int(pr[0]), int(pr[1])
    if sw > 960:
        sh = int(round(sh * 960 / sw / 2) * 2); sw = 960
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(off, 0):.3f}', '-t', f'{dur + 0.25:.3f}', '-i', path,
                          '-vf', f'fps={FPS},scale={sw}:{sh}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8)
    n = len(a) // (sw * sh)
    a = a[:n * sw * sh].reshape(n, sh, sw) if n else np.zeros((1, sh, sw), np.uint8)
    _dec[k] = a
    return a

# pillarboxed HD scans: picture area inside the file (x0, x1 as fraction of width)
PICT = {'72581186': (0.125, 0.875), '4c951b23': (0.06, 0.94), '35e162d4': (0.0, 1.0),
        '64da8189': (0.13, 0.87), '0fa14077': (0.13, 0.87), '50c3bced': (0.13, 0.87)}

# =====================================================================================
# grade (black / white + flash)
# =====================================================================================
_rng = np.random.default_rng(12)
GRAIN = [cv2.resize(_rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
         for _ in range(10)]
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.0 - 0.42 * (((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2) ** 1.25, 0.35, 1)
UNDER = np.clip(0.35 + 0.9 * (_yy / H) ** 1.4, 0, 1.2) * np.clip(1.15 - 0.5 * np.abs(_xx - W / 2) / (W / 2), 0, 1)
CLAHE = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(4, 4))

def real_off(key, off, dur):
    """offsets in the EDL are relative to the clip's usable window (library in/out); clamp inside it."""
    a, b = src_window(key)
    o = a + off
    if o + dur > b: o = max(a, b - dur)
    return o

def plate(key, off, tl, w=W, h=H, zoom=1.0, drift=(0.0, 0.0), dur=2.0, speed=1.0, loop=True, cx=0.5, cy=0.5):
    """archival frame at local time tl, cover-cropped to w x h, graded to luminance 0..1."""
    a = decode(key, real_off(key, off, dur * speed), dur * speed + 0.1)
    i = int(tl * FPS * speed)
    i = i % len(a) if loop else min(i, len(a) - 1)
    g = a[i]
    sh, sw = g.shape
    px0, px1 = PICT.get(key, (0.0, 1.0))
    ax0, aw = px0 * sw, (px1 - px0) * sw
    asp = w / h
    cw, ch = (aw, aw / asp) if aw / sh < asp else (sh * asp, sh)
    cw /= zoom; ch /= zoom
    mx = (aw - cw) / 2; my = (sh - ch) / 2
    x0 = ax0 + mx + (cx - 0.5) * 2 * mx + drift[0] * mx * 0.9
    y0 = my + (cy - 0.5) * 2 * my + drift[1] * my * 0.9
    x0 = float(np.clip(x0, ax0, ax0 + aw - cw)); y0 = float(np.clip(y0, 0, sh - ch))
    M = np.array([[w / cw, 0, -x0 * w / cw], [0, h / ch, -y0 * h / ch]], np.float32)
    if sw <= 400: g = cv2.GaussianBlur(g, (0, 0), 0.7)       # deblock 320x240 before contrast
    g = CLAHE.apply(g)
    up = cv2.warpAffine(g, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    f = up.astype(np.float32) / 255.0
    bl = cv2.GaussianBlur(f, (0, 0), 1.6 * w / 1280 + 0.6)
    f = f + 0.55 * (f - bl)                                # unsharp
    lo, hi = np.percentile(f[::9, ::9], (1.0, 99.4))
    hi = max(hi, lo + 0.3)
    f = np.clip((f - lo) / (hi - lo), 0, 1)
    return f * f * (3 - 2 * f) * 0.65 + f * 0.35           # S-curve: hard blacks, clean whites

def finish(f, i, flash=0.0, vig=1.0, grain=0.035):
    """luminance -> uint8 gray, with grain, vignette, gate weave and flash bloom."""
    if flash > 0:
        f = f + flash * (0.7 * f + 0.55)
    f = f * (VIG * vig + (1 - vig)) if vig else f
    f = f + GRAIN[i % 10] * grain
    dx, dy = (i * 7919) % 3 - 1, (i * 104729) % 3 - 1     # 1 px gate weave
    f = np.roll(f, (dy, dx), (0, 1))
    return np.clip(f * 255, 0, 255).astype(np.uint8)

# =====================================================================================
# type (lyric of record only)
# =====================================================================================
_font = {}
def font(sz):
    if sz not in _font: _font[sz] = ImageFont.truetype(F_BLACK, sz)
    return _font[sz]

@functools.lru_cache(256)
def glyph(word, w, h, pad=0.05):
    """word in Inter Black stretched to fill w x h (float mask 0..1)."""
    w, h = max(int(w), 2), max(int(h), 2)
    f = font(220)
    bb = f.getbbox(word)
    m = Image.new('L', (bb[2] - bb[0] + 6, bb[3] - bb[1] + 6), 0)
    ImageDraw.Draw(m).text((3 - bb[0], 3 - bb[1]), word, font=f, fill=255)
    p = max(1, int(min(w, h) * pad))
    tw, th = max(w - 2 * p, 1), max(h - 2 * p, 1)
    sx, sy = tw / m.size[0], th / m.size[1]
    gw = int(min(tw, m.size[0] * sy * 1.7)) if sx > 1.7 * sy else tw    # never smear a narrow word into a block
    g = m.resize((max(gw, 1), th), Image.LANCZOS)
    out = np.zeros((h, w), np.float32)
    x0 = p + (tw - gw) // 2
    out[p:p + g.size[1], x0:x0 + g.size[0]] = np.asarray(g, np.float32) / 255
    return out

def word_mask(word, box, s=1.0, c=(W / 2, H / 2)):
    """word stretched into box, then scaled by s about c (bounded memory at any scale)."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    g = glyph(word, x1 - x0, y1 - y0, 0.0)
    M = np.array([[s, 0, (x0 - c[0]) * s + c[0]], [0, s, (y0 - c[1]) * s + c[1]]], np.float32)
    return cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)

def slab(f, word, box, ink=0.04, paper=0.95, a=1.0):
    """a paper slab with the word in black ink (Scher wall brick)."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    xa, ya = max(x0, 0), max(y0, 0); xb, yb = min(x1, W), min(y1, H)
    if xb <= xa or yb <= ya: return f
    g = glyph(word, x1 - x0, y1 - y0)
    sub = g[ya - y0:yb - y0, xa - x0:xb - x0]
    reg = f[ya:yb, xa:xb]
    v = paper * (1 - sub) + ink * sub
    f[ya:yb, xa:xb] = reg * (1 - a) + v * a
    # hairline edge
    f[ya:yb, xa:min(xa + 2, xb)] *= 0.3; f[ya:min(ya + 2, yb), xa:xb] *= 0.3
    return f

# =====================================================================================
# the drawn cast -> luminance
# =====================================================================================
LUMA = np.array([0.299, 0.587, 0.114], np.float32)

def cast_lum(draw, box, style='cutout', bg=0.06, t=0.0, margin=0.06, anchor=(0.5, 0.5), pal=None, w=W, h=H, opts=None):
    """render parts (or a callable(cv, view)) to luminance on a dark ground."""
    cv = C.Canvas(w, h, bg=np.full((h, w, 3), bg, np.float32))
    view = C.fit(box, w, h, margin, anchor) if not isinstance(box, tuple) or len(box) == 4 else box
    if callable(draw):
        draw(cv, view)
    else:
        C.render(cv, draw, style, view, t=t, pal=pal, opts=opts)
    C.finish(cv, style)
    return np.clip(cv.rgb @ LUMA, 0, 1.2)

def cast_sprite(parts, box, style, t, w, h, pal=None):
    cv = C.Canvas(w, h)
    C.render(cv, parts, style, C.fit(box, w, h, 0.02), t=t, pal=pal)
    a = np.clip(cv.alpha, 0, 1)
    return np.clip(cv.rgb @ LUMA, 0, 1), a

def punch(f, lo=0.04, hi=0.85):
    f = np.clip((f - lo) / (hi - lo), 0, 1.3)
    return f * f * (3 - 2 * np.clip(f, 0, 1)) * 0.7 + f * 0.3

def flashlit(f, k=1.0):
    """the flash-photograph light on a drawn subject: hot centre, hard fall-off, underlight."""
    return f * (0.45 + 0.75 * VIG ** 2 * k) * (0.7 + 0.45 * UNDER)

DARKPAL = {"paper": "#0c0c0c"}

# =====================================================================================
# the drawn revolving door (crisp at 720p; each pass can reveal something different)
# =====================================================================================
_stone = None
def stone():
    global _stone
    if _stone is None:
        r = np.random.default_rng(5)
        n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 2.5)
        s = 0.13 + 0.03 * n
        for y in range(0, H, 64):                      # ashlar courses
            s[y:y + 2] *= 0.55
            off = 0 if (y // 64) % 2 else 110
            for x in range(off, W, 220):
                s[y:y + 64, x:x + 2] *= 0.6
        _stone = s.astype(np.float32)
    return _stone

def _poly(mask, pts, v=255):
    cv2.fillPoly(mask, [np.round(np.asarray(pts) * 4).astype(np.int32)], v, lineType=cv2.LINE_AA, shift=2)

def _line(mask, p0, p1, w, v=255):
    cv2.line(mask, tuple(int(round(c * 4)) for c in p0), tuple(int(round(c * 4)) for c in p1), v, max(1, int(w)),
             lineType=cv2.LINE_AA, shift=2)

def comp(f, m8, v, a=1.0):
    m = m8.astype(np.float32) / 255 * a
    return f * (1 - m) + v * m

_spr = {}
def sprite(name, t=0.0):
    """small cast sprites placed inside the door compartment."""
    if name == 'can':
        k = name
        if k not in _spr: _spr[k] = cast_sprite(C.cherry_can(500, 520, 1.0, 0.15, drops=False), (380, 300, 620, 760), 'cutout', 0, 140, 260)
        return _spr[k]
    if name == 'bag':
        if 'bag' not in _spr: _spr['bag'] = cast_sprite(C.burger_bag(500, 520, crumple=0.3), (330, 300, 670, 740), 'cutout', 0, 200, 260)
        return _spr['bag']
    if name == 'frog':
        return cast_sprite(C.frog(t, heat=0.55), C.FROG_BOX, 'cutout', t, 300, 300)
    if name == 'paper':
        if 'paper' not in _spr: _spr['paper'] = cast_sprite(C.newspaper(500, 500, 520, 380, 0.08), (220, 290, 780, 710), 'cutout', 0, 280, 210)
        return _spr['paper']
    raise KeyError(name)

def door(t, phase=0.0, speed=0.16, zoom=1.0, content=None, light=0.0, cxo=0.0, cyo=0.0, refl=0.0, shadow=0.0):
    """the empty revolving door, front elevation, seen from the press pit.  The lobby behind is lit,
    so the four wings read as dark frames sweeping across it; light = flash level."""
    f = stone().copy() * (1 + 1.6 * light)
    z = zoom
    def P(x, y):
        return ((x - 640) * z + 640 + cxo * W * (z - 1) * 0.5, (y - 360) * z + 360 + cyo * H * (z - 1) * 0.5)
    cx, R, yt, yb, ry = 640, 270, 120, 640, 34
    m = np.zeros((H, W), np.uint8)
    # recess
    _poly(m, [P(cx - R - 60, yt - 80), P(cx + R + 60, yt - 80), P(cx + R + 60, yb + 70), P(cx - R - 60, yb + 70)])
    f = comp(f, m, 0.015 + 0.2 * light)
    # the lit lobby behind the drum (marble floor bands, a far wall)
    m[:] = 0
    _poly(m, [P(cx - R, yt), P(cx + R, yt), P(cx + R, yb), P(cx - R, yb)])
    yy0 = int(P(0, yt)[1]); yy1 = int(P(0, yb)[1])
    lob = np.zeros((H, W), np.float32)
    span = max(1, yy1 - yy0)
    rows = np.clip((np.arange(H) - yy0) / span, 0, 1)
    col = 0.82 - 0.35 * np.abs(rows - 0.42) * 2
    lob[:] = col[:, None]
    bands = ((np.arange(H) - yy0) % max(6, int(26 * z)) < max(2, int(4 * z))) & (rows > 0.72)
    lob[bands] *= 0.6
    lob *= np.clip(1.25 - 0.8 * np.abs(_xx - P(cx, 0)[0]) / (R * z), 0.3, 1)
    mm = m.astype(np.float32) / 255
    f = f * (1 - mm) + lob * (1 + 0.5 * light) * mm
    # canopy + floor disc
    m[:] = 0
    pts = [P(cx + R * math.cos(a), yb + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 72)]
    _poly(m, pts); f = comp(f, m, 0.30 + 0.5 * light, 0.5)
    m[:] = 0
    _poly(m, [P(cx - R - 60, yt - 80), P(cx + R + 60, yt - 80), P(cx + R + 60, yt), P(cx - R - 60, yt)])
    pts = [P(cx + R * math.cos(a), yt + ry * math.sin(a)) for a in np.linspace(0, math.pi, 36)]
    _poly(m, [P(cx + R, yt)] + pts + [P(cx - R, yt)])
    f = comp(f, m, 0.04 + 0.5 * light)
    m[:] = 0
    _line(m, P(cx - R - 60, yt - 80), P(cx + R + 60, yt - 80), 3 * z)
    _line(m, P(cx - R - 60, yt - 4), P(cx - R, yt - 4), 3 * z); _line(m, P(cx + R, yt - 4), P(cx + R + 60, yt - 4), 3 * z)
    f = comp(f, m, 0.55 + 0.45 * light)
    ph = phase + 2 * math.pi * speed * t
    wings = []
    for k in range(4):
        th = ph + k * math.pi / 2
        wings.append((math.cos(th), th, cx + R * math.sin(th)))
    def wing(ze, th, xe, front):
        nonlocal f
        yte, ybe = yt + ry * ze, yb + ry * ze
        quad = [P(cx, yt), P(xe, yte), P(xe, ybe), P(cx, yb)]
        mm = np.zeros((H, W), np.uint8); _poly(mm, quad)
        f = comp(f, mm, 0.02, 0.22 if front else 0.14)         # tinted glass darkens the lobby behind it
        u = 0.25 + 0.5 * (0.5 + 0.5 * math.sin(th * 2 + 1))   # a sliding reflection streak
        xs = cx + (xe - cx) * u
        mm[:] = 0; _poly(mm, [P(xs - 8, yt + 10), P(xs + 16, yt + 10), P(xs + 4, yb - 10), P(xs - 20, yb - 10)])
        f = comp(f, cv2.GaussianBlur(mm, (0, 0), 2.5), 1.0, (0.18 + 0.7 * light) * abs(math.sin(th)))
        lw = (11 if front else 7) * z
        mm[:] = 0
        _line(mm, P(xe, yte), P(xe, ybe), lw)
        _line(mm, P(cx, yt), P(xe, yte), lw); _line(mm, P(cx, yb), P(xe, ybe), lw * 1.6)
        _line(mm, P(cx, yb - 150), P(xe, ybe - 150), lw * 0.7)
        f = comp(f, mm, 0.03 + 0.25 * light)                    # dark frame against the lobby
        mm[:] = 0                                               # its lit edge (brass catching the flash)
        d = 0.35 * lw / z * (1 if math.sin(th) > 0 else -1)
        _line(mm, (P(xe, yte)[0] + d, P(xe, yte)[1]), (P(xe, ybe)[0] + d, P(xe, ybe)[1]), max(1, lw * 0.25))
        _line(mm, P(cx + (xe - cx) * 0.15, (yt + yb) / 2 + 20), P(cx + (xe - cx) * 0.85, (yte + ybe) / 2 + 20), lw * 0.8)
        f = comp(f, mm, (0.65 if front else 0.35) + 0.4 * light)
    for ze, th, xe in sorted(wings):
        if ze < 0: wing(ze, th, xe, False)
    # axis post
    m[:] = 0; _line(m, P(cx, yt), P(cx, yb), 9 * z); f = comp(f, m, 0.05 + 0.4 * light)
    if content:
        name, kw = content
        if name == 'shadow':           # his shadow thrown across the door from behind us
            o = C.oracle(t, 'watch', low=0.8, blink=0.0)
            sv = C.fit((120, 70, 880, 1100), W, H, -0.25, (0.62 + 0.05 * math.sin(t), 0.62))
            tmp = C.Canvas(W, H, bg=np.ones((H, W, 3), np.float32))
            C.render(tmp, o, 'silhouette', sv, t=t, pal={"ink": "#000000"}, opts={"rim_light": 0.0})
            sm = cv2.GaussianBlur(1 - tmp.rgb.mean(axis=2), (0, 0), 6)
            f = f * (1 - kw.get('k', 0.8) * sm)
        else:
            lum, a = sprite(name, t)
            sc = kw.get('s', 1.0) * z
            hh, ww = int(lum.shape[0] * sc), int(lum.shape[1] * sc)
            lum = cv2.resize(lum, (ww, hh)); a = cv2.resize(a, (ww, hh))
            x, y = P(cx + kw.get('dx', 0), yb + ry * 0.2)
            x0, y0 = int(x - ww / 2), int(y - hh)
            xa, ya, xb, yb2 = max(x0, 0), max(y0, 0), min(x0 + ww, W), min(y0 + hh, H)
            if xb > xa and yb2 > ya:
                l = lum[ya - y0:yb2 - y0, xa - x0:xb - x0] * (0.55 + 0.7 * light)
                al = a[ya - y0:yb2 - y0, xa - x0:xb - x0]
                f[ya:yb2, xa:xb] = f[ya:yb2, xa:xb] * (1 - al) + l * al
    for ze, th, xe in sorted(wings):
        if ze >= 0: wing(ze, th, xe, True)
    m[:] = 0
    for xx in (cx - R - 16, cx + R + 16):
        _poly(m, [P(xx - 14, yt - 4), P(xx + 14, yt - 4), P(xx + 14, yb + 46), P(xx - 14, yb + 46)])
    f = comp(f, m, 0.06 + 0.5 * light)
    m[:] = 0
    for xx in (cx - R - 6, cx + R + 26):
        _line(m, P(xx, yt), P(xx, yb + 40), 2 * z)
    f = comp(f, m, 0.6 + 0.4 * light)
    if refl > 0:     # his reflection in the glass: he is standing on our side, among the press
        o = C.oracle(t, 'oracle', lens='white', flare=min(1, refl), blink=0.0)
        lum, a = cast_sprite(o, (120, 70, 880, 1100), 'cutout', t, 520, 660)
        lum = cv2.flip(lum, 1); a = cv2.flip(a, 1) * 0.32 * min(1, refl * 2)
        x0, y0 = 640 - 260 + int(60 * math.sin(t * 0.7)), 60
        reg = f[y0:y0 + 660, x0:x0 + 520]
        f[y0:y0 + 660, x0:x0 + 520] = reg * (1 - a) + np.maximum(lum, reg) * a
    if shadow > 0:
        f = f * (1 - shadow * np.clip(1.2 - _xx / W, 0, 1))
    return f

# =====================================================================================
# the poster wall (II): the drawn Oracle wheat-pasted, shot from below
# =====================================================================================
_post = {}
def poster(kind, flare=0.0):
    k = (kind, round(flare, 1))
    if k not in _post:
        pw, ph = 420, 540
        # repair: every poster is the MAN, not the mask -- opaque ticker / gold lenses, 3/4, brow up
        if kind == 'watch':
            parts = C.oracle(1.0, 'sly', low=1.0, menace=1.0, lens='ticker', brow_up=40, blink=0.0, flare=flare)
        elif kind == 'ticker':
            parts = C.oracle(1.0, 'oracle', low=1.0, menace=1.0, lens='ticker', brow_up=36, blink=0.0, flare=flare)
        else:
            parts = C.oracle(1.0, 'gold', low=1.0, menace=1.0, lens='gold', brow_up=38, blink=0.0, flare=flare)
        cv = C.Canvas(pw, ph, bg=C.bg_paper(pw, ph, 'cutout'))
        C.render(cv, parts, 'cutout', C.fit((150, 110, 850, 1100), pw, ph, 0.02, (0.5, 0.55)), t=1.0)
        g = cv.rgb @ LUMA
        g = np.clip((g - 0.15) / 0.75, 0, 1)
        yy = np.linspace(0, 1, ph, dtype=np.float32)[:, None]
        g = g * (0.35 + 0.8 * yy ** 1.3)          # lit from the street below: the brow sinks into shadow
        # halftone-ish newsprint texture + torn edge
        r = np.random.default_rng(len(kind))
        g = g * (0.92 + 0.08 * cv2.GaussianBlur(r.normal(0, 1, g.shape).astype(np.float32), (0, 0), 1.2))
        edge = np.ones_like(g)
        n = np.cumsum(r.normal(0, 1.5, pw)); edge[:max(2, int(6 + n.std()))] = 0
        _post[k] = g.astype(np.float32)
    return _post[k]

def poster_wall(t, tl, layout='single', kind='watch', push=0.0, flare=0.0, light=0.0, tilt=0.18):
    """flat wall (bricks + posters) -> keystoned from below."""
    FW, FH = 1600, 1000
    wall = cv2.resize(stone(), (FW, FH)) * 0.9
    P0 = poster(kind, 0.0); P1 = poster(kind, 1.0) if flare > 0.05 else P0
    pst = P0 * (1 - flare) + P1 * flare
    ph, pw = pst.shape
    if layout == 'single':
        sc = 1.6; slots = [(FW / 2, FH / 2 + 40)]
    else:
        sc = 0.62; slots = [(FW / 2 + (i - 2) * pw * sc * 1.02, FH / 2 + (j - 1) * ph * sc * 1.02) for j in range(3) for i in range(5)]
    pp = cv2.resize(pst, (int(pw * sc), int(ph * sc)))
    for k, (x, y) in enumerate(slots):
        x0, y0 = int(x - pp.shape[1] / 2), int(y - pp.shape[0] / 2)
        xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + pp.shape[1], FW), min(y0 + pp.shape[0], FH)
        if xb > xa and yb > ya:
            wall[ya:yb, xa:xb] = pp[ya - y0:yb - y0, xa - x0:xb - x0] * (0.85 + 0.15 * ((k * 37) % 5) / 4)
    z = 1.0 + push
    src = np.float32([[0, 0], [FW, 0], [FW, FH], [0, FH]])
    k = tilt
    dst = np.float32([[W * (0.5 - 0.62 * z + k), -H * 0.18 * z], [W * (0.5 + 0.62 * z - k), -H * 0.18 * z],
                      [W * (0.5 + 0.62 * z + 0.06), H * (1.08 + 0.1 * z)], [W * (0.5 - 0.62 * z - 0.06), H * (1.08 + 0.1 * z)]])
    M = cv2.getPerspectiveTransform(src, dst)
    f = cv2.warpPerspective(wall, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return f * (0.55 + 0.6 * UNDER) * (0.8 + 0.7 * light)

# =====================================================================================
# shot renderers: each returns luminance (H, W) float
# =====================================================================================
def r_arc(t, tl, d, p):
    u = tl / max(d, 1e-3)
    z = p.get('z', 1.04) + p.get('push', 0.08) * u
    dr = p.get('drift', (0, 0))
    return plate(p['k'], p['o'], tl, zoom=z, drift=(dr[0] * (2 * u - 1), dr[1] * (2 * u - 1)), dur=d,
                 speed=p.get('sp', 1.0), cx=p.get('cx', 0.5), cy=p.get('cy', 0.5))

def r_split(t, tl, d, p):
    """two (or three) panels side by side: wealth | worker."""
    ks = p['ks']; n = len(ks); gut = 8
    pw = (W - gut * (n - 1)) // n
    f = np.zeros((H, W), np.float32)
    for j, (k, o) in enumerate(ks):
        fr = plate(k, o, tl, w=pw, h=H, zoom=1.02 + 0.06 * tl / d, dur=d)
        x0 = j * (pw + gut)
        f[:, x0:x0 + pw] = fr
    return f

def r_grid(t, tl, d, p):
    """n x m wall of screens; each panel switches clip on its own onsets; panels flash."""
    nx, ny = p['n']; gut = 6; pool = p['pool']
    pw = (W - gut * (nx - 1)) // nx; ph = (H - gut * (ny - 1)) // ny
    f = np.zeros((H, W), np.float32)
    ons = [o for o in p['ons'] if o[0] <= t]
    npn = nx * ny
    for j in range(npn):
        mine = [o for i2, o in enumerate(ons) if i2 % npn == j]
        cnt = len(mine)
        k, o = pool[(j * 5 + cnt * 3) % len(pool)]
        t0 = mine[-1][0] if mine else p['t0']
        fr = plate(k, o, t - t0, w=pw, h=ph, zoom=1.05, dur=1.6)
        fl = math.exp(-(t - t0) / 0.08) if mine and t - t0 < 0.5 else 0.0
        fr = fr + fl * (0.6 * fr + 0.5)
        x0 = (j % nx) * (pw + gut); y0 = (j // nx) * (ph + gut)
        f[y0:y0 + ph, x0:x0 + pw] = fr
    return f

def r_letters(t, tl, d, p):
    """the word of record as the image: archive inside the letters on white paper, then the
    camera pushes into the letters until the footage fills the frame."""
    inner = plate(p['k'], p['o'], tl, zoom=1.06 + 0.1 * tl / d, dur=d)
    box = p.get('box', (40, 110, W - 40, H - 110))
    open_t = p.get('open', 0.45)
    s = 1.0 + (max(0.0, tl - open_t) / max(d - open_t, 0.1)) ** 2 * p.get('zoomk', 14) if tl > open_t else 1.0 + 0.03 * tl
    cx, cy = p.get('fx', W / 2), p.get('fy', H / 2)
    if s > 30:
        return inner
    m = word_mask(p['w'], box, s, (cx, cy))
    ground = p.get('ground', 0.94)
    inner = inner * p.get('gain', 1.0) + p.get('lift', 0.0)
    return inner * m + ground * (1 - m)

def r_door(t, tl, d, p):
    z = p.get('z', 1.0) + p.get('push', 0.06) * tl / d
    return door(t, p.get('ph', 0.0), p.get('sp', 0.16), z, p.get('content'), p.get('light', 0.0) + FLASH(t) * 0.8,
                p.get('cxo', 0.0), p.get('cyo', 0.0), p.get('refl', 0.0), p.get('shadow', 0.0))

def r_poster(t, tl, d, p):
    fl = max(p.get('flare', 0.0), beat_env(t, 0.1) * p.get('beatflare', 0.0))
    return poster_wall(t, tl, p.get('layout', 'single'), p.get('kind', 'watch'), p.get('push0', 0.0) + p.get('push', 0.1) * tl / d,
                       fl, FLASH(t), p.get('tilt', 0.18))

def r_oracle(t, tl, d, p):
    """the man under the mask, from below, underlit; lenses opaque; flare on beats."""
    fl = max(p.get('flare', 0.0), beat_env(t, 0.09) * p.get('beatflare', 0.6))
    kw = dict(p.get('kw', {}))
    parts = C.oracle(t, p.get('expr', 'oracle'), flare=fl, **kw)
    box = p.get('box', (200, 250, 800, 1150))
    b0 = np.array(box, np.float32); b1 = np.array(p.get('box1', box), np.float32)
    bb = tuple((b0 + (b1 - b0) * min(1, tl / d)).tolist())
    f = cast_lum(parts, bb, p.get('style', 'cutout'), 0.03, t, margin=0.0, pal=DARKPAL)
    rot = p.get('rot', 0.0) + p.get('rot1', 0.0) * min(1, tl / max(d, 1e-3))
    if rot or 'shift' in p:     # dutch angle, off-centre: the camera is low and to one side, never level
        sx, sy = p.get('shift', (0, 0))
        M = cv2.getRotationMatrix2D((W / 2, H * 0.62), rot, 1.0); M[0, 2] += sx; M[1, 2] += sy
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0.03)
    return punch(f * (0.18 + 0.75 * UNDER) * (0.6 + 0.5 * VIG), 0.02, 0.8)       # hard underlight: forehead sinks, jowls lit

def r_cast(t, tl, d, p):
    """frog / burner / lid / palm / can / sink / desk / chair: the cast in flash-photo light."""
    kind = p['kind']; u = tl / max(d, 1e-3)
    heat = p.get('heat0', 0.3) + (p.get('heat1', p.get('heat0', 0.3)) - p.get('heat0', 0.3)) * u
    st = p.get('style', 'cutout')
    if kind == 'frog':
        parts, box = C.frog(t, heat=heat, pot=p.get('pot', 'enamel')), p.get('box', C.FROG_BOX)
    elif kind == 'burner':
        n = sum(1 for o in p.get('ons', []) if o[0] <= t)
        turn = min(1.0, p.get('turn0', 0.3) + 0.12 * n)
        parts, box = C.oracle_burner(t, turn=turn), p.get('box', C.BURNER_BOX)
    elif kind == 'knob':
        n = sum(1 for o in p.get('ons', []) if o[0] <= t)
        turn = min(1.0, p.get('turn0', 0.3) + 0.12 * n)
        parts, box = C.oracle_burner(t, turn=turn), (160, 960, 1240, 1340)
    elif kind == 'lid':
        parts, box = C.oracle_stroke_lid(t, heat=heat), C.STROKE_BOX
    elif kind == 'palm':
        parts, box = C.coins_to_palm(t, k=min(1, 0.15 + u * 0.95), close=max(0, u * 2 - 1.2)), C.PALM_BOX
    elif kind == 'can':
        parts, box = C.oracle_hand_can(t, lift=0.5 - 0.5 * math.cos(math.pi * min(1, u * 1.6)), squeeze=u), C.HAND_BOX
    elif kind == 'sink':
        parts, box = C.sink(t * 1.6, swirl=1.0, level=1 - 0.6 * u, things=p.get('things', ('coin', 'frog', 'coin'))), C.SINK_BOX
    elif kind == 'chair':
        parts, box = C.empty_chair(t), C.CHAIR_BOX
    elif kind == 'desk':
        def drw(cv, view):
            cv.rgb[:] = C.bg_glow(W, H, inner="#f4f0e8", outer="#3a3634")
            C.render(cv, C.oracle_desk(t, pose=p.get('pose', 'coke'), turn=0.25 * math.sin(t)), 'silhouette', view, t=t)
        f = cast_lum(drw, C.DESK_BOX, 'silhouette', 0.1, t, margin=0.0)
        return f * (0.8 + 0.4 * UNDER)
    elif kind == 'shadow':
        def drw(cv, view):
            C.render_shadow_wall(cv, t, view=view, grow=min(1, p.get('grow0', 0.2) + u * p.get('growk', 0.5)),
                                 glint=max(beat_env(t, 0.1) * p.get('glint', 0.5), 0))
        f = cast_lum(drw, C.fit(C.SHADOW_BOX, W, H, 0.0), 'cutout', 0.1, t)
        return np.clip((f - 0.12) * 1.35, 0, 1.2) * (0.75 + 0.35 * UNDER)
    else:
        raise KeyError(kind)
    b0 = np.array(box, np.float32)
    if 'push' in p:     # push in about the box centre
        c = (b0[:2] + b0[2:]) / 2; hw = (b0[2:] - b0[:2]) / 2 / (1 + p['push'] * u)
        b0 = np.concatenate([c - hw, c + hw])
    f = cast_lum(parts, tuple(b0.tolist()), st, 0.05, t, margin=p.get('margin', 0.04), pal=DARKPAL)
    return punch(flashlit(f, 1.0), 0.05, 0.85)

_aft = {}
def r_after(t, tl, d, p):
    """afterimage: after the last flash the glasses and the grin stay burned into the dark, as a
    glowing line (the edges of the drawn Oracle), then fade.  No face, only what the flash kept."""
    if 'img' not in _aft:
        parts = C.oracle(1.0, 'oracle', lens='white', flare=0.0, blink=0.0)
        lum = cast_lum(parts, (200, 240, 800, 840), 'cutout', 0.0, 1.0, margin=0.0)
        gx = cv2.Sobel(lum, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(lum, cv2.CV_32F, 0, 1, ksize=3)
        e = np.sqrt(gx * gx + gy * gy); e = np.clip(e / np.percentile(e, 99.3), 0, 1)
        lens = (lum > 0.93).astype(np.float32)
        _aft['img'] = np.clip(0.9 * cv2.GaussianBlur(e, (0, 0), 1.2) + 0.55 * cv2.GaussianBlur(lens, (0, 0), 3), 0, 1.2)
    k = max(0.0, 1 - tl / d) ** 1.4
    f = _aft['img']
    f = f + cv2.GaussianBlur(f, (0, 0), 8 + 10 * tl / d) * 0.8
    return f * 1.2 * k

RENDER = dict(arc=r_arc, split=r_split, grid=r_grid, letters=r_letters, door=r_door, poster=r_poster,
              oracle=r_oracle, cast=r_cast, after=r_after)

# =====================================================================================
# the edit (every cut on a measured onset unless it is a lyric onset of record)
# =====================================================================================
EDL = []            # (t0, t1, kind, params, act)
FLASHES = []        # (t, strength) press-flash pops (kept >= 0.34 s apart, < 3 Hz)
SLABS = []          # (t_in, t_out, word, box)  lyric-of-record slabs over the picture
INSERTS = []        # (t, kind, params, nframes)

def add(ta, tb, kd_, act, **p):
    kind = kd_
    EDL.append((ta, tb, kind, p, act))
    for k, o in ([(p['k'], p['o'])] if 'k' in p else []) + list(p.get('ks', [])) + list(p.get('pool', [])):
        use(k, o, (tb - ta) if kind != 'grid' else 1.6, f'{act} {ta:.2f}-{tb:.2f} {kind}')

def montage(a, b, act, pool, minlen=0.38, maxlen=1.5, thr=0.32, **kw):
    pts = cutpoints(a, b, minlen, maxlen, thr)
    for i in range(len(pts) - 1):
        k, o, *rest = pool[i % len(pool)]
        q = dict(kw); q.update(rest[0] if rest else {})
        q.setdefault('drift', ((-1) ** i * 0.6, 0.2 * (-1) ** (i // 2)))
        add(pts[i], pts[i + 1], 'arc', act, k=k, o=o, **q)
    return pts

def flashes(a, b, thr=0.45, gap=0.36, scale=1.0):
    for t, s in onsets_in(a, b, thr):
        if all(abs(t - x) >= gap for x, _ in FLASHES):
            FLASHES.append((t, min(1.0, (0.35 + 0.8 * s) * scale)))
    FLASHES.sort()

def FLASH(t, tau=0.075):
    v = 0.0
    i = int(np.searchsorted([x for x, _ in FLASHES], t + 1e-9))
    for te, s in FLASHES[max(0, i - 3):i]:
        if 0 <= t - te < 0.6:
            v = max(v, s * math.exp(-(t - te) / tau))
    return v

def build():
    w = word_t
    # ---------------------------------------------------------------- I. THE STRUCTURE
    A = 'I'
    t_str = w('structure'); t_resp = w('responsibility'); t_org = w('organize')
    # repair: the prologue door is cut to 2.35 s + 1.67 s and lit by slow press flashes; between them the
    # HD empty hall (rows of empty seats: nobody in the chair of record)
    add(0.0, snap(2.35), 'door', A, sp=0.06, z=1.0, push=0.08, light=0.0)       # near-silent: the door in the dark
    add(snap(2.35), snap(3.17), 'arc', A, k='1f856017', o=0.5, z=1.0, push=0.12)
    add(snap(3.17), t_str, 'door', A, sp=0.12, z=1.55, push=0.2, cxo=0.3, light=0.05, content=('shadow', {'k': 0.6}))
    for tt, ss in ((0.21, 0.55), (1.81, 0.7), (3.17, 0.9), (3.58, 0.6), (4.03, 1.0)):
        FLASHES.append((tt, ss))
    add(t_str, t_resp, 'letters', A, w='STRUCTURE', k='88b6baf2', o=1.0, open=0.25, zoomk=40)
    add(t_resp, snap(6.6), 'arc', A, k='d1a53bd9', o=0.2, z=1.02)
    SLABS.append((t_resp, snap(6.6), 'RESPONSIBILITY', (60, 470, W - 60, 640)))
    montage(snap(6.6), t_org, A, [('e3d16032', 3.0, {'z': 1.0}), ('7c8cecb3', 1.5), ('5a8ed43b', 0.5), ('c2a64396', 1.0)])
    add(t_org, w('and', 9.0), 'grid', A, n=(2, 2), t0=t_org, ons=onsets_in(t_org, 9.4, 0.0),
        pool=[('d2ed8576', 0.5), ('c2a64396', 2.0), ('88b6baf2', 5.0), ('d1a53bd9', 1.5), ('e3d16032', 8.0), ('061ce367', 1.0)])
    t_un = w('un'); t_mach = w('machine')
    montage(w('and', 9.0), t_un, A, [('4ac66a9f', 0.3), ('8287cff3', 2.0), ('98d1535d', 5.5), ('061ce367', 2.5),
                                     ('988e2d32', 2.0), ('1dccd3c3', 0.5), ('221ee09a', 1.0), ('edfe5b00', 4.0)])
    add(t_un, t_mach, 'arc', A, k='c20c3729', o=0.3, z=1.1)
    SLABS.append((t_un, t_mach, 'UNACCOUNTABILITY', (30, 250, W - 30, 470)))
    add(t_mach, snap(14.98), 'letters', A, w='MACHINE', k='edfe5b00', o=6.5, open=0.3, zoomk=30)
    montage(snap(14.98), w('he', 15.5), A, [('988e2d32', 4.0), ('4ac66a9f', 2.0)])
    # the sink: basin -> funnel -> SINK -> drawn drain -> penstock -> outflow
    t_he = w('he', 15.5); t_sink = w('sink'); t_sep = w('septic'); t_tank = w('tank')
    add(t_he, snap(16.55), 'arc', A, k='7b113361', o=0.5, z=1.0)
    add(snap(16.55), t_sink, 'arc', A, k='aebd6237', o=1.0, z=1.15, push=0.2)
    add(t_sink, snap(18.0), 'letters', A, w='SINK', k='aebd6237', o=2.0, open=0.35, zoomk=25, box=(120, 80, W - 120, H - 80))
    add(snap(18.0), t_sep, 'cast', A, kind='sink', style='line', push=0.25, things=('coin', 'coin', 'frog'))
    add(t_sep, t_tank, 'arc', A, k='f9d2bac5', o=0.2, z=1.0, push=0.25)
    add(t_tank, 19.32, 'arc', A, k='7346d01a', o=0.3, z=1.05)
    flashes(t_str, 19.3, thr=0.75, gap=0.9, scale=0.6)
    # ---------------------------------------------------------------- II. THE POSTER CHILD
    A = 'II'
    t_war = w('warren'); t_buf = w('buffett'); t_like = w('like', 24.0); t_talk = w('talk')
    # repair: the drive-in sign is cropped to BURGERS/MALTS/FRIES (its cartoon head stays out of frame); the
    # unreadable comics page is replaced by an HD 1923 group of bankers seen from behind
    montage(19.32, t_war, A, [('8fc42ff9', 0.4, {'z': 1.0}), ('b58f0372', 0.5, {'z': 1.45, 'cy': 1.0, 'cx': 0.4, 'drift': (0, 0)}),
                              ('b60d2e57', 9.0, {'z': 1.0}), ('2343b254', 3.0, {'z': 1.0}), ('54555588', 0.2)], minlen=0.4, maxlen=0.9)
    add(t_war, t_buf, 'poster', A, layout='single', kind='watch', push0=0.0, push=0.05)
    FLASHES.append((t_war, 1.0)); FLASHES.append((t_buf, 0.9))
    add(t_buf, snap(23.9), 'poster', A, layout='wall', kind='watch', push0=0.1, push=0.25, beatflare=0.0)
    seg = cutpoints(snap(23.9), t_talk, 0.45, 1.5, 0.35)
    plan = [('arc', dict(k='45b6dc95', o=0.3, z=1.0)), ('poster', dict(layout='single', kind='ticker', push0=0.2, push=0.2, beatflare=0.9)),
            ('arc', dict(k='db558592', o=4.0, z=1.0)), ('poster', dict(layout='wall', kind='gold', push0=0.4, push=0.3, beatflare=0.7, tilt=0.24)),
            ('arc', dict(k='139eb689', o=0.0, z=1.0)), ('cast', dict(kind='desk', pose='coke')),
            ('arc', dict(k='14aa57e5', o=0.3)), ('poster', dict(layout='single', kind='watch', push0=0.5, push=0.35, beatflare=0.8, tilt=0.26)),
            ('arc', dict(k='0f96f83c', o=0.2)), ('cast', dict(kind='desk', pose='paper')),
            ('poster', dict(layout='wall', kind='ticker', push0=0.8, push=0.5, beatflare=1.0, tilt=0.3))]
    for i in range(len(seg) - 1):
        kd, q = plan[i % len(plan)]
        add(seg[i], seg[i + 1], kd, A, **q)
    flashes(snap(23.9), t_talk, thr=0.55, gap=0.6, scale=0.8)
    # repair: no centred eye-level grin -- from below, dutch angle, off-centre, ticker lenses, one brow up,
    # pushing in until the glasses fill the frame
    add(t_talk, snap(30.5, 0.3), 'oracle', A, expr='oracle', kw=dict(low=1.0, menace=1.0, lens='ticker', brow_up=40, roll=0.12),
        flare=0.0, beatflare=0.9, box=(200, 260, 820, 1100), box1=(300, 300, 800, 800), rot=-9, rot1=-3, shift=(170, 40))
    add(snap(30.5, 0.3), 31.3, 'oracle', A, expr='gold', kw=dict(low=1.0, menace=1.0, lens='gold', brow_up=40),
        flare=0.0, beatflare=1.0, box=(280, 270, 820, 800), box1=(320, 300, 780, 700), rot=7, shift=(-170, 30))
    # ---------------------------------------------------------------- III. THE AMBUSH
    A = 'III'
    t_bf = w('buffett', 35.0); t_we = w('we', 37.5); t_resp2 = w('responsibility', 41.0); t_end3 = 42.44
    # repair: the midpoint escalates.  Press-pack and newsreel cuts against door passes that never run over ~0.9 s;
    # every pass carries ONE big, instantly legible thing filling the glass (the can, the bag, the frog, the paper,
    # his shadow, his reflection).  The pace tightens toward "Mr. Buffett!", which is a flash-bulb barrage.
    press = [('fd98e48d', 0.4), ('7dde1f58', 2.0), ('40bc6ea3', 4.3), ('35fecf1b', 0.5), ('182ffbfe', 0.3, {'z': 1.0}),
             ('10d69650', 0.3), ('52e4af85', 3.3), ('35e162d4', 0.2, {'z': 1.0})]
    passes = [dict(sp=0.22, z=1.3, light=0.45, content=('can', {'s': 1.75})),
              dict(sp=-0.25, z=1.15, light=0.3, content=('shadow', {'k': 0.9})),
              dict(sp=0.28, z=1.35, light=0.5, content=('frog', {'s': 1.55}), cyo=0.2),
              dict(sp=0.3, z=1.3, light=0.45, content=('bag', {'s': 1.75})),
              dict(sp=0.45, z=1.25, light=0.5, refl=1.0, content=('paper', {'s': 2.1})),
              dict(sp=0.35, z=1.45, light=0.5, content=('can', {'s': 1.9, 'dx': 30}))]
    seg = cutpoints(31.3, t_bf, 0.4, 0.85, 0.33)
    pi = 0
    for i in range(len(seg) - 1):
        if i % 2 == 0:
            k, o, *r = press[(i // 2) % len(press)]
            add(seg[i], seg[i + 1], 'arc', A, k=k, o=o, **(r[0] if r else {}))
        else:
            add(seg[i], seg[i + 1], 'door', A, **passes[pi % len(passes)]); pi += 1
    flashes(31.3, t_end3, thr=0.36, gap=0.34, scale=1.0)
    FLASHES.append((31.3, 1.0))
    # "Mr. Buffett!": the barrage -- flash bulbs, flash guns, a burst, the door spinning hard with his reflection
    seg = cutpoints(t_bf, t_we, 0.34, 0.55, 0.22)
    burst = [('door', dict(sp=0.9, z=1.0, push=0.3, light=0.6, content=None)), ('arc', dict(k='231a2461', o=0.3, z=1.0)),
             ('arc', dict(k='52e4af85', o=2.0, z=1.15)), ('door', dict(sp=1.1, z=1.3, push=0.3, light=0.7, refl=1.0, content=None)),
             ('arc', dict(k='3786adfe', o=0.2, z=1.0)), ('arc', dict(k='fd98e48d', o=2.0, z=1.2)),
             ('door', dict(sp=1.3, z=1.5, push=0.3, light=0.8, content=('shadow', {'k': 0.95}))), ('arc', dict(k='40bc6ea3', o=1.0, z=1.2))]
    for i in range(len(seg) - 1):
        kd, q = burst[i % len(burst)]
        add(seg[i], seg[i + 1], kd, A, **q)
        FLASHES.append((seg[i], 1.0))
    # "we have to know: where's the responsibility?"  slabs build over door passes and the press, 1:1
    seg = cutpoints(t_we, t_end3, 0.4, 0.9, 0.33)
    for i in range(len(seg) - 1):
        if i % 2 == 1:
            k, o, *r = press[(i // 2 + 3) % len(press)]
            add(seg[i], seg[i + 1], 'arc', A, k=k, o=o, **(r[0] if r else {}))
        else:
            add(seg[i], seg[i + 1], 'door', A, **passes[pi % len(passes)]); pi += 1
    yrow = [(H - 150, H - 30), (H - 290, H - 160)]
    words = [('WE', w('we', 37.5)), ('HAVE', w('have', 39.0)), ('TO', w('to', 39.3)), ('KNOW', w('know', 39.5)),
             ("WHERE'S", w("where's", 39.9)), ('THE', w('the', 41.3)), ('RESPONSIBILITY?', t_resp2)]
    xs = np.cumsum([0] + [len(x[0]) + 1.5 for x in words[:5]])
    for i, (wd, tw) in enumerate(words[:5]):
        x0 = 40 + (W - 80) * xs[i] / xs[-1]; x1 = 40 + (W - 80) * xs[i + 1] / xs[-1] - 6
        SLABS.append((tw, t_end3, wd, (x0, yrow[0][0], x1, yrow[0][1])))
    SLABS.append((words[5][1], t_end3, 'THE', (40, yrow[1][0], 220, yrow[1][1])))
    SLABS.append((t_resp2, t_end3, 'RESPONSIBILITY?', (226, yrow[1][0], W - 40, yrow[1][1])))
    INSERTS.append((t_end3 - 1 / 24, 'white', {}, 2))
    # ---------------------------------------------------------------- III'. THE BURNER (instrumental)
    t_money = w('there\'s', 55.0)
    seg = cutpoints(t_end3, t_money, 0.6, 2.2, 0.38)
    ons = onsets_in(t_end3, t_money, 0.45)
    plan = [('arc', dict(k='36819db7', o=0.4, z=1.0, push=0.12)),
            ('cast', dict(kind='knob', turn0=0.2, ons=ons[:3], style='line', push=0.15)),
            ('cast', dict(kind='frog', heat0=0.15, heat1=0.3, push=0.2)),
            ('arc', dict(k='704b05e2', o=1.0, z=1.05)),
            ('cast', dict(kind='lid', heat0=0.3, heat1=0.4)),
            ('cast', dict(kind='shadow', grow0=0.0, growk=0.6, glint=0.8)),
            ('arc', dict(k='7d284657', o=1.0, z=1.0)),
            ('oracle', dict(expr='watch', kw=dict(low=1.0, menace=1.0, brow_up=38), beatflare=0.0, box=(220, 230, 780, 1000), box1=(260, 260, 740, 820),
                            rot=-7, shift=(150, 30))),
            ('cast', dict(kind='burner', turn0=0.45, ons=ons, push=0.1)),
            ('cast', dict(kind='can', style='cutout')),
            ('arc', dict(k='408b1444', o=1.0, z=1.0)),
            ('cast', dict(kind='frog', heat0=0.4, heat1=0.55, style='line', push=0.35)),
            ('arc', dict(k='eb89b8cc', o=5.0, z=1.0)),
            ('cast', dict(kind='palm')),
            ('oracle', dict(expr='sly', kw=dict(low=1.0, menace=1.0, lens='gold', brow_up=40), beatflare=0.7, box=(200, 220, 800, 900), box1=(230, 280, 770, 620),
                            rot=8, shift=(-160, 30))),
            ('cast', dict(kind='shadow', grow0=0.5, growk=0.5, glint=1.0))]
    for i in range(len(seg) - 1):
        kd, q = plan[i % len(plan)]
        add(seg[i], seg[i + 1], kd, 'III', **q)
    flashes(t_end3, t_money, thr=0.70, gap=0.7, scale=0.55)
    # ---------------------------------------------------------------- IV. MONEY / PEOPLE / PROFIT
    A = 'IV'
    t_mon = w('money'); t_ppl0 = w("there's", 65.0); t_ppl = w('people'); t_x = w("there's", 67.5)
    money = [('db558592', 1.0), ('b7c2d9ea', 0.2), ('72f206a1', 0.3), ('6f4290de', 0.2), ('8d13b8fc', 2.5), ('5b5fe38d', 1.0),
             ('91eea98b', 0.3), ('e5836bb8', 6.0), ('f221f77a', 0.5), ('43c87583', 2.0), ('8287cff3', 2.0), ('f036a407', 25.0),
             ('9af58e95', 4.0), ('72581186', 4.5), ('799360eb', 0.5), ('8a16625d', 27.0), ('b2077a9a', 0.3), ('47af3fa7', 20.5),
             ('86990282', 22.0), ('4c951b23', 3.0), ('e9b6df36', 15.0), ('1dccd3c3', 2.0), ('c20c3729', 0.5), ('4ac66a9f', 1.0),
             ('a725e070', 4.0), ('ed6c2a94', 0.3)]
    workers = [('d2ed8576', 1.0), ('c2a64396', 2.5), ('97e9dfbc', 1.0), ('5a8ed43b', 1.0), ('88b6baf2', 3.0), ('10c52146', 2.0),
               ('d1a53bd9', 0.5), ('061ce367', 4.0), ('98d1535d', 1.0), ('e3d16032', 10.0), ('97cda27d', 6.0), ('b28831bb', 1.0),
               ('211e6206', 1.5), ('2f6a257f', 0.2)]
    def cyc(pool, seed):
        order = list(np.random.default_rng(seed).permutation(len(pool))); st = [0]
        def nxt():
            v = pool[order[st[0] % len(order)]]; st[0] += 1; return v
        return nxt
    mc, wc = cyc(money, 3), cyc(workers, 4)
    # full-frame single shots draw from the sharper plates (HD / 640); the 320x240 ones go into splits and grids
    mhd = cyc([('72581186', 4.5), ('4c951b23', 3.0), ('1dccd3c3', 1.5), ('64da8189', 3.0), ('50c3bced', 5.0),
               ('7a6ff37f', 0.5), ('799360eb', 0.5), ('e5836bb8', 6.0), ('8d13b8fc', 2.5)], 5)
    whd = cyc([('10c52146', 2.0), ('d1a53bd9', 0.5), ('061ce367', 4.0), ('0fa14077', 2.0), ('0519fdee', 4.0)], 6)
    add(t_money, t_mon, 'arc', A, k='db558592', o=0.8, z=1.0, push=0.1)
    add(t_mon, snap(57.3), 'letters', A, w='MONEY', k='8d13b8fc', o=0.3, open=0.3, zoomk=30)
    # repair: the soft 320x240 bullion cart / coin hoppers are replaced full-frame by sharper plates (HD vault gate
    # and safe works, 640 coin scatter); the soft ones live on only as small grid cells
    montage(snap(57.3), snap(60.6), A, [('7a6ff37f', 0.2), money[2], ('64da8189', 1.0), money[7], ('1dccd3c3', 0.5),
                                        money[13], ('50c3bced', 2.0), money[19]], minlen=0.4, maxlen=1.0)
    seg = cutpoints(snap(60.6), snap(63.3), 0.45, 1.0, 0.35)
    for i in range(len(seg) - 1):     # 2-up: wealth | wealth
        add(seg[i], seg[i + 1], 'split', A, ks=[mc(), mc()])
    add(snap(63.3), t_ppl0, 'grid', A, n=(2, 2), t0=snap(63.3), ons=onsets_in(snap(63.3), t_ppl0, 0.0), pool=money[10:22])
    add(t_ppl0, t_ppl, 'arc', A, k='0519fdee', o=2.0, z=1.0)
    add(t_ppl, t_x, 'letters', A, w='PEOPLE', k='c2a64396', o=1.5, open=0.35, zoomk=20)
    flashes(t_money, t_x, thr=0.55, gap=0.45, scale=0.8)
    # EXTRACTION: three waves, each tighter and hotter than the last
    # wave 1: wealth | worker split screens, frog inserts, the looming Oracle on the track's biggest hit
    t_w2, t_w3, t_prof0 = snap(75.6), snap(83.3), w('a', 90.5)
    t_max = snap(70.97)
    # repair: PROFIT lands where the line of record starts ("There's ..." 67.66), like MONEY and PEOPLE;
    # the letters stay inside the frame (no zoom-through)
    t_pf1 = snap(68.9, 0.3)
    add(t_x, t_pf1, 'letters', A, w='PROFIT', k='e5836bb8', o=6.0, open=0.35, zoomk=0.12, ground=0.03, gain=0.8, lift=0.25, box=(110, 140, W - 110, H - 140))
    seg = cutpoints(t_pf1, t_max, 0.4, 1.0, 0.35)
    for i in range(len(seg) - 1):
        add(seg[i], seg[i + 1], 'split', A, ks=[mc(), wc()])
    add(t_max, snap(72.5), 'oracle', A, expr='oracle', kw=dict(low=1.0, menace=1.0, lens='ticker', brow_up=40), beatflare=1.0,
        box=(200, 250, 800, 1150), box1=(300, 290, 780, 700), rot=-6, rot1=-4, shift=(140, 40))
    FLASHES.append((t_max, 1.0))
    seg = cutpoints(snap(72.5), t_w2, 0.38, 0.9, 0.35)
    plan = [lambda i: ('split', dict(ks=[wc(), mc()])),
            lambda i: ('cast', dict(kind='frog', heat0=0.55 + 0.02 * i, heat1=0.6 + 0.02 * i, push=0.4)),
            lambda i: ('split', dict(ks=[mc(), wc()])),
            lambda i: ('arc', dict(zip(('k', 'o'), mhd()), z=1.06))]
    for i in range(len(seg) - 1):
        kd, q = plan[i % 4](i)
        add(seg[i], seg[i + 1], kd, A, **q)
    # wave 2: the 3x3 wall of screens; the shadow over the workers; the sink takes the little house
    seg = cutpoints(t_w2, t_w3, 0.4, 2.3, 0.4)
    gp = money[:12] + workers[:9]
    plan = [('grid', dict(n=(3, 3), pool=gp)), ('cast', dict(kind='shadow', grow0=0.6, growk=0.4, glint=1.0)),
            ('grid', dict(n=(3, 3), pool=workers + money[12:])), ('cast', dict(kind='sink', style='line', things=('house', 'coin', 'frog'), push=0.3)),
            ('cast', dict(kind='knob', turn0=0.6, ons=onsets_in(t_w2, t_w3, 0.45), style='line', push=0.1)),
            ('grid', dict(n=(3, 3), pool=money[6:] + workers[4:]))]
    for i in range(len(seg) - 1):
        kd, q = plan[i % len(plan)]
        if kd == 'grid':
            q = dict(q, t0=seg[i], ons=onsets_in(seg[i], seg[i + 1], 0.0))
        add(seg[i], seg[i + 1], kd, A, **q)
    # wave 3: the boil -- fastest cutting; boil, molten gold, lenses flaring, the frog at full heat
    seg = cutpoints(t_w3, t_prof0, 0.3, 0.75, 0.3)
    boil = [('ffa9938b', 0.5), ('6e3fa731', 0.5), ('a725e070', 3.0), ('91eea98b', 0.5), ('7d284657', 6.0), ('5b5fe38d', 2.0)]
    for i in range(len(seg) - 1):
        u = i / max(1, len(seg) - 2)
        m = i % 5
        if m == 0:
            add(seg[i], seg[i + 1], 'cast', A, kind='frog', heat0=0.75 + 0.25 * u, heat1=0.8 + 0.2 * u, push=0.3 + 0.6 * u)
        elif m == 1:
            k, o = boil[i % len(boil)]; add(seg[i], seg[i + 1], 'arc', A, k=k, o=o, z=1.02 + 0.06 * u, push=0.04)
        elif m == 2:
            add(seg[i], seg[i + 1], 'oracle', A, expr='oracle', kw=dict(lens=['ticker', 'gold', 'white'][i % 3], menace=1.0, low=0.6),
                beatflare=1.0, box=(230, 250, 770, 560), box1=(260, 280, 740, 520))
        elif m == 3:
            add(seg[i], seg[i + 1], 'split', A, ks=[mc(), wc(), mc()])
        else:
            k, o = whd(); add(seg[i], seg[i + 1], 'arc', A, k=k, o=o, z=1.08)
    flashes(t_x, t_prof0, thr=0.55, gap=0.36, scale=1.0)
    # PROFIT ... being extracted: the bricks of cash slide into the dark
    t_prof = w('profit'); t_ext = w('extracted'); t_where = w('where', 92.0)
    add(t_prof0, t_prof, 'arc', A, k='f221f77a', o=0.0, z=1.0)
    add(t_prof, t_ext, 'letters', A, w='PROFIT', k='f221f77a', o=1.5, open=0.3, zoomk=0.12, ground=0.03, gain=0.8, lift=0.25, box=(110, 140, W - 110, H - 140))
    add(t_ext, t_where, 'cast', A, kind='sink', style='line', things=('coin', 'coin', 'house'), push=0.6)
    # ---------------------------------------------------------------- V. THE WALL
    add(t_where, T_END, 'wall', 'V')
    # repair: the wall is lit by press flashes on the measured onsets, and money / Oracle images cut through it
    # for 4-6 frames on the strongest onsets (they were single frames before)
    flashes(t_where, 104.3, thr=0.3, gap=0.36, scale=0.85)
    for j, (tt, nf) in enumerate(((93.27, 5), (95.75, 5), (98.66, 5), (100.21, 5), (101.74, 6), (105.58, 5),
                                  (109.42, 5), (110.41, 4))):
        INSERTS.append((snap(tt, 0.1), 'pick', {'j': j}, nf))

build()
# keep press flashes < 3 Hz: at most one pop per 0.33 s (the stronger wins)
_fl = []
for te, st in sorted(FLASHES):
    if _fl and te - _fl[-1][0] < 0.33:
        if st > _fl[-1][1]: _fl[-1] = (te, st)
    else:
        _fl.append((te, st))
FLASHES[:] = _fl

# ------------------------------------------------------------------ insert picks in the wall
WALL_INS = [('oracle', dict(expr='oracle', kw=dict(lens='ticker', low=1.0, menace=1.0, brow_up=40), flare=0.0, beatflare=0.0,
                             box=(330, 300, 780, 700), rot=-8, shift=(120, 20))),
            ('arc', dict(k='4c951b23', o=3.0, z=1.0)),
            ('cast', dict(kind='shadow', grow0=0.9, growk=0.1, glint=1.0)),
            ('arc', dict(k='e5836bb8', o=6.0, z=1.1)),
            ('oracle', dict(expr='gold', kw=dict(lens='gold', low=1.0, menace=1.0, brow_up=40), flare=0.0, beatflare=0.0,
                            box=(330, 300, 760, 640), rot=7, shift=(-140, 20))),
            ('arc', dict(k='8d13b8fc', o=2.5, z=1.05)),
            ('oracle', dict(expr='oracle', kw=dict(lens='white', low=1.0, menace=1.0, brow_up=40), flare=1.0, beatflare=0.0,
                            box=(360, 330, 740, 600), rot=-6, shift=(0, 30))),
            ('arc', dict(k='72581186', o=4.5, z=1.0))]
for kd, q in WALL_INS:
    if kd == 'arc': use(q['k'], q['o'], 0.25, 'V insert')


# =====================================================================================
# V. the wall (Scher slabs from the questions of record over the empty door)
# =====================================================================================
DEFINE_T = 104.4     # "Who's responsible for the unaccountability machine?" -- the defining passage

def build_wall():
    ws = [dict(x) for x in LK.WORDS if x['t0'] >= 92.0]
    for x in ws:
        x['word'] = x['word'].rstrip(':')
        x['d'] = max(x['d'], 0.16 * (1 + len(x['word']) / 4))    # keep short-time long words legible
    early = [x for x in ws if x['t0'] < DEFINE_T]
    defin = [x for x in ws if x['t0'] >= DEFINE_T]
    rows, cur = [], []
    for k, x in enumerate(early):
        cur.append(x)
        nxt_row = early[k + 1]['row'] if k + 1 < len(early) else None
        if x['word'].endswith('?') or x['norm'] == 'man' or nxt_row != x['row']:
            rows.append(cur); cur = []
    if cur: rows.append(cur)
    # repair: the defining passage is the LARGEST type on the wall -- two tall rows across the top 44 %
    # (WHO'S RESPONSIBLE / FOR THE UNACCOUNTABILITY MACHINE?), widths by letter count so nothing is condensed
    TOPH = 0.44
    rh = np.array([sum(x['d'] for x in r) for r in rows])
    rh = np.clip(rh / rh.sum(), 0.09, 0.2); rh = rh / rh.sum() * (1 - TOPH)
    yb = 1.0
    for r, h in zip(rows, rh):
        tot = sum(x['d'] for x in r); xx = 0.0
        for x in r:
            fr = x['d'] / tot
            x['box'] = (xx, yb - h, xx + fr, yb); xx += fr
        yb -= h
    dA = [x for x in defin if x['norm'] in ('whos', 'responsible')]
    dB = [x for x in defin if x not in dA]
    for r, h in ((dB, 0.235), (dA, TOPH - 0.235)):
        tot = sum(len(x['word']) + 1.2 for x in r); xx = 0.0
        for x in r:
            fr = (len(x['word']) + 1.2) / tot
            x['box'] = (xx, yb - h, xx + fr, yb); xx += fr
        yb -= h
    return ws

WALL = build_wall()
# full-frame punch-ins on the spoken onsets of the defining passage; each word docks into the wall when the
# next one is spoken.  They alternate black-on-white / white-on-black: a hard inversion on every onset.
_wt = {x['norm']: x['t0'] for x in WALL if x['t0'] >= DEFINE_T}
PUNCH = [(_wt['whos'], 105.2, "WHO'S"), (_wt['responsible'], _wt['for'], 'RESPONSIBLE'),
         (_wt['for'], _wt['unaccountability'], 'FOR THE'), (_wt['unaccountability'], _wt['machine'], 'UNACCOUNTABILITY'),
         (_wt['machine'], 107.89, 'MACHINE?')]
for x in WALL:     # a punched word lands in the wall when its punch ends
    for a_, b_, wd in PUNCH:
        if x['word'] in wd.split() and a_ - 0.01 <= x['t0'] <= b_:
            x['t0'] = b_
T_CLOSE = 107.89                    # measured onset after MACHINE?: the true whiteout
CLOSE_BEAT = T_CLOSE
FINAL_POP = snap(110.968, 0.05)
# hard inversions of the closed wall on measured onsets (kept >= 0.34 s apart, < 3 Hz)
INVERT = []
for _t, _s in onsets_in(T_CLOSE + 0.3, FINAL_POP - 0.1, 0.2):
    if not INVERT or _t - INVERT[-1] >= 0.34:
        INVERT.append(_t)
WRECT = (70, 18, 1210, 702)
FLY = 0.28
# behind the wall: a new image on each strong measured onset (door / money / shadow wall / ticker lenses),
# seen through the gaps until the wall closes
_bgk = [('door', {}), ('arc', dict(k='72581186', o=4.0, z=1.0)), ('cast', dict(kind='shadow', grow0=0.7, growk=0.3, glint=1.0)),
        ('arc', dict(k='64da8189', o=2.0, z=1.0)),
        ('oracle', dict(expr='oracle', kw=dict(lens='ticker', low=1.0, menace=1.0, brow_up=40), beatflare=0.0,
                        box=(300, 300, 800, 760), rot=-8, shift=(140, 30))),
        ('arc', dict(k='4c951b23', o=1.0, z=1.0)), ('arc', dict(k='e5836bb8', o=4.0, z=1.0)), ('door', {}),
        ('arc', dict(k='1dccd3c3', o=0.8, z=1.0)), ('cast', dict(kind='shadow', grow0=1.0, growk=0.0, glint=1.0)),
        ('arc', dict(k='50c3bced', o=3.0, z=1.0)),
        ('oracle', dict(expr='gold', kw=dict(lens='gold', low=1.0, menace=1.0, brow_up=40), beatflare=0.0,
                        box=(330, 300, 760, 640), rot=7, shift=(-150, 30)))]
WBG = [(92.42, 0)]
for _t, _s in onsets_in(92.9, DEFINE_T, 0.3):
    if _t - WBG[-1][0] >= 0.75:
        WBG.append((_t, len(WBG) % len(_bgk)))
for _j, (_tb, _ki) in enumerate(WBG):
    if _bgk[_ki][0] == 'arc':
        _te = WBG[_j + 1][0] if _j + 1 < len(WBG) else DEFINE_T
        use(_bgk[_ki][1]['k'], _bgk[_ki][1]['o'], _te - _tb, f'V {_tb:.2f}-{_te:.2f} wall ground')

def wall_bg(t, s):
    k = max(j for j, (tb, _) in enumerate(WBG) if tb <= t + 1e-9) if t >= WBG[0][0] else 0
    tb, ki = WBG[k]; te = WBG[k + 1][0] if k + 1 < len(WBG) else T_END
    kd, q = _bgk[ki]
    if kd == 'door':
        zd = 1.0 + 0.35 * (t - 92.42) / (T_END - 92.42)
        return door(t, 0.4, 0.14, zd, None, 0.55 * s)
    return RENDER[kd](t, t - tb, te - tb, q) * (0.8 + 0.4 * s)

def wall_frame(t, i):
    # the defining passage: full-frame punch-ins, alternating inversions
    for j, (a_, b_, wd) in enumerate(PUNCH):
        if a_ <= t < b_:
            u = (t - a_) / max(b_ - a_, 1e-3)
            sc = 1.12 - 0.12 * min(1, u * 3)
            inv = j % 2 == 1
            f = np.full((H, W), 0.02 if inv else 0.97, np.float32)
            n = len(wd)
            bh = min(560, int(1.9 * (W - 80) / max(n, 3)) + 120)
            m = word_mask(wd, (40, H / 2 - bh / 2, W - 40, H / 2 + bh / 2), sc)
            f = f * (1 - m) + (0.98 if inv else 0.02) * m
            if t - a_ < 2 / FPS:   # the hit: one flash frame on the onset
                f = f * 0.4 + 0.75
            return f
    z = 1.0 + 0.004 * (t - 92.42) + (0.1 * min(1, (t - T_CLOSE) / 3.0) ** 0.8 if t > T_CLOSE else 0)
    trx = 3 * math.sin(t * 37) * (t > CLOSE_BEAT); tr_y = 2 * math.sin(t * 29 + 1) * (t > CLOSE_BEAT)
    cx, cy = W / 2 + trx, H / 2 + tr_y
    x0, y0, x1, y1 = [(WRECT[0] - W / 2) * z + cx, (WRECT[1] - H / 2) * z + cy, (WRECT[2] - W / 2) * z + cx, (WRECT[3] - H / 2) * z + cy]
    bi = int(np.searchsorted(BEATS, t + 1e-9)) - 1
    s = math.exp(-(t - BEATS[bi]) / 0.11)
    s = max(s, FLASH(t))
    f = wall_bg(t, s)
    f = f * (0.62 - 0.2 * min(1, (t - 92.42) / 12))
    occl = np.zeros((H, W), np.float32)
    lay = []
    for x in WALL:
        if t < x['t0']: continue
        a, b, c, e = x['box']; age = t - x['t0']
        bx = (x0 + a * (x1 - x0), y0 + b * (y1 - y0), x0 + c * (x1 - x0), y0 + e * (y1 - y0))
        mx, my = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2; hw, hh = (bx[2] - bx[0]) / 2, (bx[3] - bx[1]) / 2
        if age < FLY:
            u = 1 - (1 - age / FLY) ** 3
            big = min(0.47 * W / hw, 0.36 * H / hh, 9.0)
            k = big + (1 - big) * u
            mx = W / 2 + (mx - W / 2) * u; my = H / 2 + (my - H / 2) * u
            hw, hh = hw * k, hh * k
        lay.append((x, (mx - hw, my - hh, mx + hw, my + hh), age))
    for x, (a, b, c, e), age in lay:
        if age >= FLY:
            dx = 18 if bi % 2 else -18
            xa, ya, xb, yb = int(max(a + dx, 0)), int(max(b + 14, 0)), int(min(c + dx, W)), int(min(e + 14, H))
            if xb > xa and yb > ya: occl[ya:yb, xa:xb] = 1
    f = f * (1 - 0.7 * occl)
    for x, box, age in lay:
        land = max(0.0, 1 - age / 0.2)
        paper = min(1.0, 0.82 + 0.15 * s + 0.2 * land)
        f = slab(f, x['word'], box, 0.03, paper)
    if t >= T_CLOSE:
        dt = t - T_CLOSE
        wv = 1.0 if dt < 3 / FPS else math.exp(-(dt - 3 / FPS) / 0.22)       # a true whiteout, then the wall returns
        f = f * (1 - wv) + 1.3 * wv
        for ti in INVERT:                                                   # hard inversions on the closed type
            if 0 <= t - ti < 3 / FPS:
                f = 1.0 - np.clip(f, 0, 1)
        if t >= FINAL_POP:
            dt = t - FINAL_POP
            w2 = math.exp(-dt / 0.14)
            k = min(1, dt / 0.35)
            aft = r_after(t, dt, T_END - FINAL_POP, {})
            f = (f * (1 - k) * (1 - w2) + w2 * 1.3) * (1 - k) + aft * k + w2 * k * 0.6
    return f

# =====================================================================================
# frame
# =====================================================================================
EDL.sort(key=lambda e: e[0])
_T0S = np.array([e[0] for e in EDL])

def shot_at(t):
    k = int(np.searchsorted(_T0S, t + 1e-9)) - 1
    return EDL[max(k, 0)]

def render_insert(kind, p, t, i):
    if kind == 'white':
        return np.full((H, W), 1.25, np.float32)
    if kind == 'pick':
        kd, q = WALL_INS[p['j'] % len(WALL_INS)]
        return RENDER[kd](t, 0.05, 0.25, q) * 1.1 + 0.08
    return RENDER[kind](t, 0.0, 0.2, p)

def frame(i):
    t = i / FPS
    for ti, kind, p, nf in INSERTS:
        if 0 <= t - ti < nf / FPS - 1e-6:
            return finish(render_insert(kind, p, t, i), i, flash=0.3)
    t0, t1, kind, p, act = shot_at(t)
    if kind == 'wall':
        f = wall_frame(t, i)
        pun = any(a_ <= t < b_ for a_, b_, _ in PUNCH) or t >= T_CLOSE
        return finish(f, i, 0.0 if pun else FLASH(t) * 0.45, vig=0.6, grain=0.03)
    f = RENDER[kind](t, t - t0, t1 - t0, p)
    fl = FLASH(t) if kind not in ('door', 'poster') else FLASH(t) * 0.35
    for ts, te, wd, box in SLABS:
        if ts <= t < te:
            age = t - ts
            a, b, c, d = box
            if age < FLY:      # sung at full-frame scale, then lands in its slot
                u = 1 - (1 - age / FLY) ** 3
                mx, my = (a + c) / 2, (b + d) / 2; hw, hh = (c - a) / 2, (d - b) / 2
                big = min(0.47 * W / hw, 0.4 * H / hh, 6.0); k = big + (1 - big) * u
                mx = W / 2 + (mx - W / 2) * u; my = H / 2 + (my - H / 2) * u
                box = (mx - hw * k, my - hh * k, mx + hw * k, my + hh * k)
            f = slab(f, wd, box, 0.03, 0.95)
    return finish(f, i, fl)

# =====================================================================================
# render
# =====================================================================================
def render_chunk(args):
    a, b, path = args
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-pix_fmt', 'yuv420p',
                          '-x264-params', 'keyint=48', path], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(np.ascontiguousarray(frame(i)).tobytes())
    p.stdin.close(); p.wait()
    return path

def main():
    from multiprocessing import Pool
    args = sys.argv[1:]
    t0 = float(args[args.index('--t0') + 1]) if '--t0' in args else 0.0
    t1 = float(args[args.index('--t1') + 1]) if '--t1' in args else T_END
    out = os.path.join(OUT, args[args.index('--out') + 1] if '--out' in args else 'final.mp4')
    nproc = int(args[args.index('--j') + 1]) if '--j' in args else 4
    a, b = int(round(t0 * FPS)), min(NFR, int(math.ceil(t1 * FPS)))
    ck = os.path.join(OUT, 'chunks'); os.makedirs(ck, exist_ok=True)
    n = max(1, min(12, (b - a) // 48))
    edges = np.linspace(a, b, n + 1).astype(int)
    jobs = [(int(edges[k]), int(edges[k + 1]), os.path.join(ck, f'c{k:03d}.mp4')) for k in range(n)]
    with Pool(nproc) as pool:
        for pth in pool.imap(render_chunk, jobs):
            print('done', os.path.basename(pth), flush=True)
    lst = os.path.join(ck, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{j[2]}'\n" for j in jobs))
    # mux: the master's Opus stream is copied bit for bit (no re-encode), cut to the picture window
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-ss', f'{a / FPS:.4f}',
                    '-t', f'{(b - a) / FPS:.4f}', '-i', MASTER, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy',
                    '-movflags', '+faststart', out], check=True)
    for j in jobs: os.remove(j[2])
    os.remove(lst)
    print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')
    write_ledger()

def write_ledger():
    led = []
    for k, uses in sorted(USED.items()):
        if k in SEL:
            c = SEL[k]
            meta = dict(id=c['id'], url=c['source_url'], page=c.get('source_page'), title=c['title'], year=c.get('year'),
                        clip_in_parent=c['clip_in'], resolution=c['resolution'], library_window=[c['in'], c['out']],
                        caricature_checked=c.get('caricature_checked'), rights=c.get('rights'))
        elif k in EXTRA:
            c = EXTRA[k]
            meta = dict(id=c['id'], url=c['url'], title=c['title'], year=c['year'], clip_in_parent=c['clip_in'],
                        resolution=c['probe'][0].replace(',', 'x'), search_query=c['query'],
                        rights='unverified (movingimagearchive.com clip); clear per use')
        else:
            c = REELSRC[k]
            meta = dict(id=c['id'], url=c['url'], title=c['title'], year=c['year'], clip_in_parent=c['in'],
                        resolution={'35e162d4': '1440x1080', '35fecf1b': '720x480'}.get(k, '320x240'), rights=c['rights'])
        meta['uses'] = [dict(clip_in=a, clip_out=b, parent_in=round(meta['clip_in_parent'] + a, 2),
                             parent_out=round(meta['clip_in_parent'] + b, 2), where=wh) for a, b, wh in uses]
        led.append(meta)
    json.dump(dict(film='12 Warren Buffett (final)', note='every archival clip used; in/out are seconds inside the '
                   'downloaded clip file (clip_in/clip_out) and in the parent film (parent_in/out). Rights unverified.',
                   clips=led), open(os.path.join(HERE, 'source-ledger.json'), 'w'), indent=1)
    edl = [dict(t0=round(e[0], 3), t1=round(e[1], 3), kind=e[2], act=e[4],
                src=e[3].get('k') or [x[0] for x in e[3].get('ks', [])] or e[3].get('kind') or e[3].get('w') or '')
           for e in EDL]
    json.dump(dict(edl=edl, flashes=FLASHES, slabs=[s[:3] for s in SLABS], inserts=[x[:2] for x in INSERTS]),
              open(os.path.join(OUT, 'edl.json'), 'w'), indent=0)

def strip():
    src = os.path.join(OUT, 'final.mp4')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'fps=1,scale=192:108', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 108, 192, 3)
    per = 60; cols = 10
    for s in range(0, len(fr), per):
        sub = fr[s:s + per]; rows = (len(sub) + cols - 1) // cols
        im = Image.new('RGB', (cols * 196, rows * 124), (30, 30, 30)); d = ImageDraw.Draw(im)
        for j, a in enumerate(sub):
            x, y = (j % cols) * 196, (j // cols) * 124
            im.paste(Image.fromarray(a), (x + 2, y + 2)); d.text((x + 4, y + 110), f'{s + j}s', fill=(255, 220, 80))
        name = 'final-strip.jpg' if s == 0 else f'final-strip-{s // per + 1}.jpg'
        im.save(os.path.join(HERE, name), quality=82)
        print(name)

if __name__ == '__main__':
    if '--strip' in sys.argv:
        strip()
    elif '--ledger' in sys.argv:
        write_ledger()
    elif '--frames' in sys.argv:     # stills for checking: --frames t1,t2,...
        ts = [float(x) for x in sys.argv[sys.argv.index('--frames') + 1].split(',')]
        ims = [Image.fromarray(frame(int(round(t * FPS)))).convert('RGB').resize((640, 360)) for t in ts]
        cols = 3; rows = (len(ims) + cols - 1) // cols
        sh = Image.new('RGB', (cols * 644, rows * 380), (20, 20, 20)); d = ImageDraw.Draw(sh)
        for j, (t, im) in enumerate(zip(ts, ims)):
            sh.paste(im, ((j % cols) * 644, (j // cols) * 380)); d.text(((j % cols) * 644 + 4, (j // cols) * 380 + 362), f'{t:.2f}', fill=(255, 220, 80))
        p = sys.argv[sys.argv.index('--save') + 1] if '--save' in sys.argv else os.path.join(OUT, 'frames.jpg')
        sh.save(p, quality=85); print(p)
    else:
        main()
