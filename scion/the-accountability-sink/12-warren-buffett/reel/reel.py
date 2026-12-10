"""Film 12 · Warren Buffett · REEL.

Passage: master 54.044 s (librosa onset, strength 0.68) -> 112.849 s (last sample).
"There's a lot of money moving around" -> the instrumental Report loop -> the questions
build a slab wall over the empty revolving door -> "machine?" closes it -> strobe on type.

Fuses three lineages:
  * ALL:070 Report (lead): the empty Berlin revolving door returns in passes that diverge
    (first the real shot with passers-by, then the empty loop, tighter each pass), with
    1-2 frame reverse-angle inserts of the press pack.
  * Look C Flash Umbra / VID:IDENTITY_AFTER_SCHER: the questions of record become paper
    slabs (width = sung duration, ASR onsets) that occlude the door; the door is lit by
    press flashes on measured beats, each flash throwing the slabs' shadow.
  * IOW:S028 Legible City (strength 3), as camera: the type is architecture the camera
    pushes into until it fills the frame.
Archive is candidate, rights unchecked (see REEL.md).

Run:  python3 reel/reel.py [--start S --dur D]   (full render ~ few minutes)
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
sys.path.insert(0, os.path.join(FILM, 'src'))
sys.path.insert(0, os.path.join(ROOT, 'sweep'))
import looks as LK            # word timings (ASR), glyphs, beat grid, flash rig
import harness

W, H, FPS = 1280, 720, 24
T0 = 54.044                   # measured onset (librosa, strength 0.68), start of "money" bar
T1 = 112.849                  # master's last sample (duration_s)
BEATS = LK.BEATS
PAPER = np.array((236, 229, 214), np.float32)
INK = (16, 15, 14)
TONE = np.array((1.0, 0.955, 0.87), np.float32)     # one warm-silver grade for every source

ARC = os.path.join(HERE, 'archive')
OUT12 = os.path.join(FILM, 'out')
SRC = {   # key -> (path, label)
    'cash_stacker': (f'{ARC}/4_6.mp4', 'Inside the Fed (1994) c20c3729'),
    'cash_bundles': (f'{ARC}/4_4.mp4', 'Where the Bankers Bank (1989) b1a9eb9b'),
    'cash_riffle':  (f'{ARC}/4_1.mp4', 'Inside the Fed (1994) 4ac66a9f'),
    'cash_chute':   (f'{ARC}/4_7.mp4', 'Inside the Fed (1994) f221f77a'),
    'vault':        (f'{ARC}/5_1.mp4', 'Twenty-Four Hours of Progress (1950) fae13ae5'),
    'pack':         (f'{OUT12}/fd98e48d.mp4', 'Besler promo (1932) fd98e48d'),
    'moon_press':   (f'{OUT12}/35fecf1b.mp4', 'Moonwalk One (ca.1970) 35fecf1b'),
    'bulbs':        (f'{OUT12}/52e4af85.mp4', 'Photography (1946) 52e4af85'),
    'viewcam':      (f'{OUT12}/40bc6ea3.mp4', 'Photography (1946) 40bc6ea3'),
    'door':         (f'{OUT12}/182ffbfe.mp4', 'Berlin: Symphony of a Great City (1927) 182ffbfe'),
}

# ------------------------------------------------------------------ measured onsets
def measure_onsets():
    import librosa
    y, sr = librosa.load(f'{ROOT}/.masters/12.ogg', sr=22050, mono=True)
    hop = 256
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop)
    t = librosa.frames_to_time(on, sr=sr, hop_length=hop)
    s = env[on] / env.max()
    return [(float(a), float(b)) for a, b in zip(t, s) if T0 - 0.01 <= a <= T1]

ONSETS = measure_onsets()
def onset_near(t, tol=0.03):
    best = min(ONSETS, key=lambda o: abs(o[0] - t))
    assert abs(best[0] - t) < tol, (t, best)
    return best[0]

# ------------------------------------------------------------------ edit decision list
# (master in, source key, source in-point s, push direction, pass/zoom base)
# every master in-point is a librosa onset (asserted below); strengths quoted in REEL.md
EDL = [
    (54.044, 'cash_stacker', 0.0, (1, 0), 1.0),
    (58.665, 'cash_bundles', 0.9, (-1, 0), 1.0),
    (63.286, 'cash_riffle', 0.4, (0, 1), 1.0),
    (64.819, 'pack', 0.2, (1, 0), 1.0),
    (67.884, 'vault', 5.7, (0, -1), 1.0),
    (70.972, 'door', -1, (0, 0), 1.00),        # pass 1: the empty door, artist loop
    (72.504, 'vault', 12.4, (0, 1), 1.0),       # a vault door swings shut
    (75.593, 'door', -1, (0, 0), 1.05),         # pass 1b
    (77.125, 'moon_press', 0.3, (1, 0), 1.0),
    (78.658, 'door', -1, (0, 0), 1.10),         # pass 2: artist loop, empty
    (80.585, 'bulbs', 3.3, (-1, 0), 1.0),
    (81.746, 'door', -1, (0, 0), 1.20),         # pass 3
    (83.278, 'viewcam', 4.25, (1, 0), 1.0),
    (86.355, 'door', -1, (0, 0), 1.32),         # pass 4
    (87.133, 'pack', 6.0, (-1, 0), 1.05),
    (89.432, 'door', -1, (0, 0), 1.45),         # pass 5
    (90.964, 'cash_chute', 5.6, (0, 1), 1.0),   # "profit being extracted": bundles fall into the dark
    (92.42,  'wall', 0, (0, 0), 1.0),           # "Where does it go?" (cue t0) -> the wall
]
for e in EDL[:-1]:
    onset_near(e[0])
# the wall starts at the cue of record (92.42, ASR line onset); nearest onset 92.497 (0.26)

# one-frame reverse-angle inserts in the wall section, on strong measured onsets
INSERTS = [(onset_near(93.275), 'pack', 3.1), (onset_near(101.738), 'moon_press', 4.0),
           (onset_near(105.581), 'viewcam', 1.0)]

# word slams: the three nouns of record, at their ASR onsets
SLAMS = [(56.20, 'MONEY'), (66.46, 'PEOPLE'), (91.22, 'PROFIT')]

# flash pops on strong onsets during the footage half (>= 0.4, spaced >= 0.36 s -> < 3 Hz)
def pick_flashes():
    out = []
    for t, s in ONSETS:
        if t < 92.4 and s >= 0.40 and (not out or t - out[-1][0] >= 0.36):
            out.append((t, s))
    return out
FLASHES = pick_flashes()

# ------------------------------------------------------------------ decoding
_cache = {}
def decode(key, src_in, dur, w=1408, h=792):
    """Source frames resampled to 24 fps, cover-fit to w x h, luminance only (float32 0..1)."""
    k = (key, src_in, round(dur, 3))
    if k in _cache:
        return _cache[k]
    path = SRC[key][0]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(max(src_in, 0)), '-t', str(dur + 0.2), '-i', path,
                          '-vf', f'fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w)
    _cache.clear() if len(_cache) > 3 else None
    _cache[k] = a
    return a

_door = None
def door_frames():
    """182ffbfe at its own 20 fps, 320x240 gray."""
    global _door
    if _door is None:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC['door'][0], '-f', 'rawvideo',
                              '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        _door = np.frombuffer(raw, np.uint8).reshape(-1, 240, 320)
    return _door

LOOP_IN, LOOP_OUT = 2.00, 2.95     # frames 40-59 of 182ffbfe: the only fully EMPTY revolutions (checked frame by frame)
LOOP_PERIOD = LK.LOOP_PERIOD                          # two beats, 1.538 s

def door_src(t, pass_start, source_pass):
    fr = door_frames()
    base = pass_start
    ph = ((t - base) % LOOP_PERIOD) / LOOP_PERIOD
    n = int(LOOP_IN * 20) + int(ph * (LOOP_OUT - LOOP_IN) * 20)
    return fr[min(n, len(fr) - 1)]

def door_img(t, pass_start, source_pass, zoom, cx=588 / 1280, cy=345 / 720):
    """Door frame upscaled to 1280x720 with a push (zoom) about the door centre."""
    g = Image.fromarray(door_src(t, pass_start, source_pass))
    # 320x240 -> cover 1280x960, crop centre 720 -> window in source coords
    sw, sh = 320 / zoom, 180 / zoom
    x0 = cx * 320 - sw / 2; y0 = 30 + cy * 180 - sh / 2
    x0 = min(max(x0, 0), 320 - sw); y0 = min(max(y0, 0), 240 - sh)
    im = g.transform((W, H), Image.EXTENT, (x0, y0, x0 + sw, y0 + sh), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255.0

def frame_from(a, i, zoom, drift):
    """Crop a moving window out of the 1408x792 base and scale to 1280x720."""
    g = a[min(i, len(a) - 1)]
    hb, wb = g.shape
    cw, ch = wb / zoom * (W / wb) * (wb / W), hb / zoom
    cw = wb / zoom; ch = hb / zoom
    mx, my = (wb - cw) / 2, (hb - ch) / 2
    x0 = mx + drift[0] * mx * 0.9; y0 = my + drift[1] * my * 0.9
    im = Image.fromarray(g).transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
    return np.asarray(im, np.float32) / 255.0

# ------------------------------------------------------------------ grade
rng = np.random.default_rng(12)
GRAIN = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1.0 - 0.38 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3
VIG = np.clip(VIG, 0.45, 1)

def levels(g):
    lo, hi = np.percentile(g[::8, ::8], (1.5, 99.3))
    if hi - lo < 0.25:
        hi = lo + 0.25
    g = np.clip((g - lo) / (hi - lo), 0, 1)
    return g * g * (3 - 2 * g) * 0.6 + g * 0.4          # gentle S-curve: deeper blacks, cleaner mids

def finish(g, i, flash=0.0, vig=True):
    """luminance (0..1+) -> graded RGB uint8, grain, flash bloom."""
    gr = np.kron(GRAIN[i % 8], np.ones((2, 2), np.float32))
    g = g + gr * 0.016
    if flash > 0:
        g = g + flash * (0.55 * g + 0.45)
    if vig:
        g = g * (VIG * (1 - flash * 0.6) + flash * 0.6)
    rgb = np.clip(g[..., None] * TONE * 255, 0, 255)
    return rgb.astype(np.uint8)

def flash_level(t, events, tau=0.085):
    v = 0.0
    for te, s in events:
        if 0 <= t - te < 0.5:
            v = max(v, min(1.0, 0.35 + 0.9 * s) * math.exp(-(t - te) / tau))
    return v

# ------------------------------------------------------------------ type
def slam(rgbf, t, ts, word):
    """The noun of record set as the image: 3 frames paper slab, then paper letters fade."""
    dt = t - ts
    if dt < 0 or dt > 0.55:
        return rgbf
    im = Image.fromarray(rgbf)
    gw, gh = int(W * 0.94), int(H * 0.62)
    g = LK.glyph(word, gw, gh)
    ox, oy = (W - gw) // 2, (H - gh) // 2
    if dt < 0.125:
        bg = Image.new('RGB', (W, H), tuple(int(c) for c in PAPER))
        bg.paste(Image.new('RGB', g.size, INK), (ox, oy), g)
        return np.asarray(bg)
    a = (1 - (dt - 0.125) / 0.425) ** 1.5
    m = Image.new('L', (W, H), 0); m.paste(g, (ox, oy))
    m = np.asarray(m, np.float32)[..., None] / 255.0 * a
    return (rgbf * (1 - m) + PAPER * m).astype(np.uint8)

# wall model: rows from "Where does it go?" on, split at sentence ends
def build_wall():
    ws = [dict(x) for x in LK.WORDS if x['t0'] >= 92.0]
    rows, cur = [], []
    for k, x in enumerate(ws):
        cur.append(x)
        nxt_row = ws[k + 1]['row'] if k + 1 < len(ws) else None
        if x['word'].endswith('?') or x['norm'] == 'man' or nxt_row != x['row']:
            rows.append(cur); cur = []
    if cur:
        rows.append(cur)
    for x in ws:
        x['word'] = x['word'].rstrip(':')
    rh = np.array([sum(x['d'] for x in r) for r in rows])
    rh = np.clip(rh / rh.sum(), 0.11, 0.26); rh /= rh.sum()
    yb = 1.0
    for r, h in zip(rows, rh):
        tot = sum(x['d'] for x in r); xx = 0.0
        for x in r:
            f = x['d'] / tot
            x['box'] = (xx, yb - h, xx + f, yb); xx += f
        yb -= h
    return ws, rows

WALL, WROWS = build_wall()
T_CLOSE = WALL[-1]['t0']                        # 107.58, ASR onset of "machine?"
CLOSE_BEAT = LK.beat_after(T_CLOSE)             # 107.903
WRECT = (96, 22, 1184, 698)
FLY = 0.30
FINAL_POP = onset_near(110.968)

def wall_layout(t):
    """screen boxes of placed slabs; the wall pushes toward camera after closure."""
    z = 1.0 + 0.004 * max(0, t - 92.42) + (0.20 * min(1, (t - T_CLOSE) / 5.0) ** 0.8 if t > T_CLOSE else 0)
    cx, cy = W / 2, H / 2
    x0, y0, x1, y1 = [(WRECT[0] - cx) * z + cx, (WRECT[1] - cy) * z + cy,
                      (WRECT[2] - cx) * z + cx, (WRECT[3] - cy) * z + cy]
    out = []
    for x in WALL:
        if t >= x['t0']:
            a, b, c, d = x['box']
            age = t - x['t0']
            bx = (x0 + a * (x1 - x0), y0 + b * (y1 - y0), x0 + c * (x1 - x0), y0 + d * (y1 - y0))
            mx, my = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
            hw, hh = (bx[2] - bx[0]) / 2, (bx[3] - bx[1]) / 2
            if age < FLY:   # the word is sung at full-frame scale, then flies into its slot
                u = 1 - (1 - age / FLY) ** 3
                big = min(0.46 * W / hw, 0.34 * H / hh, 9.0)
                k = big + (1 - big) * u
                mx = W / 2 + (mx - W / 2) * u; my = H / 2 + (my - H / 2) * u
                hw, hh = hw * k, hh * k
            out.append((x, (mx - hw, my - hh, mx + hw, my + hh), age))
    return out

NFL = 7
LPOS = [(W * (0.06 + 0.88 * k / (NFL - 1)), H * 0.64) for k in range(NFL)]
A_OCC = 0.86

def fired(bi):
    if BEATS[bi] >= CLOSE_BEAT - 1e-6:
        return list(range(NFL))
    r = np.random.default_rng(1000 + bi)
    return sorted(r.choice(NFL, int(r.integers(2, 5)), replace=False).tolist())

def wall_frame(t, i):
    lay = wall_layout(t)
    # beat strobe (measured grid), tau 0.11 s
    bi = int(np.searchsorted(BEATS, t + 1e-9)) - 1
    s = math.exp(-(t - BEATS[bi]) / 0.11) if bi >= 0 else 0.0
    fl = fired(bi)
    after = t >= CLOSE_BEAT
    if after:   # after closure every flash fires on every beat, each one weaker
        s *= max(0.35, 1.0 - 0.13 * (bi - int(np.searchsorted(BEATS, CLOSE_BEAT - 1e-6))))
    # door, pushing in
    z = 1.0 + 0.30 * (t - 92.42) / (T1 - 92.42)
    alb = levels(door_img(t, 92.42 - 0.3, False, z))
    mask = Image.new('L', (W, H), 0)
    md = ImageDraw.Draw(mask)
    for x, (a, b, c, d), age in lay:
        md.rectangle((a, b, c, d), fill=255)
    lit = np.zeros((H, W), np.float32)
    for k in fl:
        L = LPOS[k]
        sh = mask.transform(mask.size, Image.AFFINE, (A_OCC, 0, (1 - A_OCC) * L[0], 0, A_OCC, (1 - A_OCC) * L[1]),
                            resample=Image.BILINEAR)
        lit += 1 - np.asarray(sh, np.float32) / 255.0
    lit /= max(1, len(fl))
    amb = 0.80 - 0.25 * min(1, max(0, t - 92.42) / 15.0)
    g = alb * (amb * (0.55 + 0.45 * lit) + 1.2 * s * lit)
    rgb = finish(g, i, flash=0.0)
    # slabs: paper faces, lit by the flashes (front face sees every fired flash)
    im = Image.fromarray(rgb)
    d = ImageDraw.Draw(im)
    nf = len(fl) / NFL
    for x, (a, b, c, e), age in lay:
        land = max(0.0, 1 - age / 0.2)
        k = 0.70 + 0.30 * s * (0.5 + nf) + 0.3 * land
        col = tuple(int(min(255, v * k)) for v in PAPER)
        ia, ib, ic, ie = int(a), int(b), int(math.ceil(c)), int(math.ceil(e))
        d.rectangle((ia, ib, ic, ie), fill=col)
        gl = LK.glyph(x['word'], ic - ia, ie - ib)
        im.paste(Image.new('RGB', gl.size, INK), (ia, ib), gl)
        d.rectangle((ia, ib, ic, ie), outline=(40, 37, 33), width=2)
    out = np.asarray(im).astype(np.float32)
    # closure: all seven fire -> white-hot
    if after:
        w = math.exp(-(t - CLOSE_BEAT) / 0.16) if t - CLOSE_BEAT < 1.0 else 0
        out = out * (1 - w) + 255 * w
        out = out * (0.86 + 0.25 * s)
        # last strong onset of the track (110.968 s, strength 0.87): one more full exposure
        if 0 <= t - FINAL_POP < 0.6:
            w2 = 0.85 * math.exp(-(t - FINAL_POP) / 0.12)
            out = out * (1 - w2) + 255 * w2
    gr = np.kron(GRAIN[(i + 3) % 8], np.ones((2, 2), np.float32))[..., None]
    out = out + gr * 4
    return np.clip(out, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ main render
def segment_at(t):
    k = max(j for j, e in enumerate(EDL) if e[0] <= t + 1e-9)
    return k, EDL[k], (EDL[k + 1][0] if k + 1 < len(EDL) else T1)

def render(t, i):
    for ti, key, sin in INSERTS:
        if 0 <= t - ti < 2 / FPS:
            a = decode(key, sin, 0.2)
            g = levels(frame_from(a, 0, 1.08, (0, 0)))
            return finish(g, i, flash=0.85)
    k, (ts, key, sin, drift, zb), te = segment_at(t)
    if key == 'wall':
        return wall_frame(t, i)
    u = (t - ts) / (te - ts)
    if key == 'door':
        z = zb + 0.10 * u
        g = levels(door_img(t, ts, sin == 0.0, z))
        fl = flash_level(t, FLASHES)
        rgb = finish(g * (0.92 + 0.08 * math.sin(t * 7.1)), i, flash=fl)
    else:
        a = decode(key, sin, te - ts)
        z = zb * (1.03 + 0.09 * u)
        dr = (drift[0] * (u * 2 - 1), drift[1] * (u * 2 - 1))
        g = levels(frame_from(a, int((t - ts) * FPS), z, dr))
        rgb = finish(g, i, flash=flash_level(t, FLASHES))
    for tsl, w in SLAMS:
        rgb = slam(rgb, t, tsl, w)
    return rgb

def main():
    start = T0; dur = T1 - T0
    if '--start' in sys.argv:
        start = float(sys.argv[sys.argv.index('--start') + 1])
    if '--dur' in sys.argv:
        dur = float(sys.argv[sys.argv.index('--dur') + 1])
    n = int(math.ceil(dur * FPS))
    path = os.path.join(HERE, 'out', 'reel.mp4' if start == T0 else 'test.mp4')
    def gen():
        for i in range(n):
            t = start + i / FPS
            if i % 120 == 0:
                print(f'{t:.2f}', flush=True)
            yield render(t, i)
    harness.write_reel(gen(), path, '12', start, dur)
    # write_reel encodes at crf 23; the grain pushes that past the 25 MB budget, so the
    # VIDEO stream alone is re-encoded at crf 27. The audio stream is copied untouched.
    tmp = path + '.tmp.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-map', '0', '-c:v', 'libx264', '-crf', '27',
                    '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, path)
    print(path, os.path.getsize(path) / 1e6, 'MB')

if __name__ == '__main__':
    main()
