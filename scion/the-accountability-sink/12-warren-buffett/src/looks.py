"""Film 12 "Warren Buffett": look test sheet + motion test.

Run:  python3 -I src/looks.py            (sheet + motion test + measurements)
      python3 -I src/looks.py --sheet    (sheet only)
Deterministic: every random draw is seeded; every time comes from ../cues.json,
../src/asr.json (word onsets) and ../src/beatgrids.json; every archive pixel comes
from a downloaded shot in out/ (ids in src/ledger_shots.json).

Lead ALL:070 Report (event vs broadcast divergence) · support VID:IDENTITY_AFTER_SCHER
(type is image, scale is voice, locked zones) and ALL:071 Standard Gauge (the carrier
as evidence) · regime Occlusion · apparatus: strobe press ambush & slab-type walls.

The addressee is never shown. No source we hold shows him, and none may be made.
The doorway is a real revolving door (Berlin, 1927) whose relation to the addressee
is NONE, and every look says so on its edge.
"""
import difflib, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
OUT, LOOKS = os.path.join(FILM, 'out'), os.path.join(FILM, 'looks')
os.makedirs(LOOKS, exist_ok=True)

CUEDOC = json.load(open(os.path.join(ROOT, 'cues.json')))['12']
CUES = CUEDOC['lines']
BG = json.load(open(os.path.join(ROOT, 'src', 'beatgrids.json')))['12']
ASR = json.load(open(os.path.join(ROOT, 'src', 'asr.json')))['12']
SHOTS = json.load(open(os.path.join(HERE, 'ledger_shots.json')))
BEATS = np.array(BG['beat_times'])
DUR = CUEDOC['duration_s']                      # 112.849
FPS = 24

# ------------------------------------------------------------------ palette (locked)
INK = (16, 15, 14)
PAPER = (236, 229, 214)
FLASH = (255, 255, 255)
RED = (222, 48, 30)       # artist-made: loop, strobe, insert
BLUE = (96, 128, 168)     # inferred / unavailable
GOLD = (214, 170, 72)     # measured (ASR word onset)

FD = '/usr/share/fonts/'
F_BLACK = FD + 'opentype/inter/Inter-Black.otf'
F_MONO = FD + 'truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
F_SANS = FD + 'opentype/inter/Inter-SemiBold.otf'
_fc = {}
def font(path, sz):
    k = (path, sz)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, sz)
    return _fc[k]


def cue(prefix):
    for l in CUES:
        if l['text'].startswith(prefix):
            return l
    raise KeyError(prefix)


ADDRESS = cue('Mr. Buffett')                    # 31.30 the ambush begins
WHERE = cue('Where does it go')                 # 92.42
DEFINE = cue("Who's responsible")               # 104.44 defining passage


# ------------------------------------------------------------------ word wall model
def _norm(w):
    return re.sub(r"[^a-z0-9]", '', w.lower())


def build_words():
    """Lyric tokens (words of record) timed by ASR onsets (measured) or interpolated
    between measured neighbours (inferred).  Rows = lyric lines from 37.94 s on."""
    lines = [l for l in CUES if l['t0'] >= ADDRESS['t0'] - 0.01]
    lyr = []
    for li, l in enumerate(lines):
        for w in l['text'].replace('\u2014', ' ').split():
            disp = re.sub(r"[^A-Za-z0-9'?]", '', w).upper()
            if disp in ('MR', 'BUFFETT'):      # the addressee is never a brick
                continue
            if disp:
                lyr.append(dict(word=disp, norm=_norm(w), row=li))
    asr = [(w[0], w[1]) for s in ASR for w in s['words'] if 35.5 <= w[1] <= 108.1]
    sm = difflib.SequenceMatcher(a=[x['norm'] for x in lyr], b=[_norm(a) for a, _ in asr],
                                 autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            lyr[blk.a + k]['t0'] = asr[blk.b + k][1]
            lyr[blk.a + k]['src'] = 'asr'
    # interpolate the unmatched (inferred)
    for i, x in enumerate(lyr):
        if 't0' not in x:
            prev = [j for j in range(i) if lyr[j].get('src') == 'asr']
            j0 = prev[-1] if prev else -1
            j1 = min(j for j in range(i + 1, len(lyr)) if lyr[j].get('src') == 'asr')
            a = lyr[j0]['t0'] if prev else lines[0]['t0'] - 0.01   # cue line onset (measured)
            b = lyr[j1]['t0']
            x['t0'] = a + (b - a) * (i - j0) / (j1 - j0)
            x['src'] = 'inferred'
    end = DEFINE['t1']
    for i, x in enumerate(lyr):
        nxt = lyr[i + 1]['t0'] if i + 1 < len(lyr) else end
        x['d'] = float(min(max(nxt - x['t0'], 0.12), 1.4))
    # geometry in door-normalised coords: rows stack bottom-up, height ∝ sung time
    nrows = lyr[-1]['row'] + 1
    rw = [sum(x['d'] for x in lyr if x['row'] == r) for r in range(nrows)]
    tot = sum(rw)
    ybot = 1.0
    for r in range(nrows):
        h = rw[r] / tot
        ws = [x for x in lyr if x['row'] == r]
        xx = 0.0
        for x in ws:
            wfrac = x['d'] / rw[r]                 # width follows the pulse of the voice
            x['box'] = (xx, ybot - h, xx + wfrac, ybot)
            xx += wfrac
        ybot -= h
    return lyr, nrows


WORDS, NROWS = build_words()
T_CLOSE = WORDS[-1]['t0']                         # onset of MACHINE? -> wall complete


def beat_after(t):
    i = int(np.searchsorted(BEATS, t - 1e-6))
    return float(BEATS[min(i, len(BEATS) - 1)])


# ------------------------------------------------------------------ archive frames
_fr = {}
def frames(sid8, t0, t1, fps=None):
    """Real frames (RGB uint8) from a downloaded shot, source time t0..t1."""
    k = (sid8, t0, t1, fps)
    if k in _fr:
        return _fr[k]
    p = os.path.join(OUT, sid8 + '.mp4')
    vf = 'scale=320:240' + (',fps=%g' % fps if fps else '')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', p,
                          '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 240, 320, 3)
    _fr[k] = a
    return a


DOOR_SRC = (80, 4, 214, 228)            # revolving-door opening in 182ffbfe (320x240), measured by eye
LOOP_IN, LOOP_OUT = 1.75, 3.00          # empty revolutions of the door (source seconds)
LOOP_BEATS = 2
LOOP_PERIOD = LOOP_BEATS * BG['grid']['period_s']   # 1.538 s
LOOP_SPEED = (LOOP_OUT - LOOP_IN) / LOOP_PERIOD     # 0.81x, recorded transform


def berlin_loop(t):
    """Artist loop of the empty revolving door, retimed to two beats."""
    fr = frames('182ffbfe', LOOP_IN, LOOP_OUT)
    ph = ((t - ADDRESS['t0']) % LOOP_PERIOD) / LOOP_PERIOD
    k = int(((t - ADDRESS['t0']) // LOOP_PERIOD))
    return fr[min(int(ph * len(fr)), len(fr) - 1)], k + 1


def besler(t):
    fr = frames('fd98e48d', 0.2, 12.0)
    i = int(((t - ADDRESS['t0']) * 29.97)) % len(fr)
    return fr[i], 0.2 + i / 29.97


def fit(arr, W, H, door=None):
    """Cover-fit a 320x240 frame into WxH; return image and mapped door rect."""
    im = Image.fromarray(arr)
    s = W / 320.0
    nh = int(round(240 * s))
    im = im.resize((W, nh), Image.BILINEAR)
    oy = (nh - H) // 2
    im = im.crop((0, oy, W, oy + H))
    if door:
        x0, y0, x1, y1 = door
        return im, (x0 * s, max(y0 * s - oy, H * 0.04), x1 * s, min(y1 * s - oy, H * 0.92))
    return im, None


def gray(im, tone=(1.0, 0.97, 0.9)):
    g = np.asarray(im.convert('L'), np.float32)[..., None] * np.array(tone, np.float32)
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ slab type
_gl = {}
def glyph(word, w, h):
    """Word set in Inter Black, stretched to fill a w x h block (L mask)."""
    w, h = max(int(w), 2), max(int(h), 2)
    k = (word, w, h)
    if k in _gl:
        return _gl[k]
    f = font(F_BLACK, 200)
    bb = f.getbbox(word)
    m = Image.new('L', (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), 0)
    ImageDraw.Draw(m).text((2 - bb[0], 2 - bb[1]), word, font=f, fill=255)
    pad = max(1, int(min(w, h) * 0.06))
    g = m.resize((max(w - 2 * pad, 1), max(h - 2 * pad, 1)), Image.BILINEAR)
    out = Image.new('L', (w, h), 0)
    out.paste(g, (pad, pad))
    _gl[k] = out
    return out


def wall_boxes(t, rect):
    """Visible word blocks at time t inside rect (pixel coords)."""
    x0, y0, x1, y1 = rect
    W_, H_ = x1 - x0, y1 - y0
    res = []
    for x in WORDS:
        if t >= x['t0']:
            a, b, c, d = x['box']
            res.append((x, (x0 + a * W_, y0 + b * H_, x0 + c * W_, y0 + d * H_)))
    return res


def coverage(t):
    """Measured: fraction of the door area covered by placed slabs (box geometry)."""
    return sum((x['box'][2] - x['box'][0]) * (x['box'][3] - x['box'][1])
               for x in WORDS if t >= x['t0'])


def draw_wall(im, t, rect, style='slab', flash=0.0):
    d = ImageDraw.Draw(im)
    for x, (a, b, c, e) in wall_boxes(t, rect):
        ia, ib, ic, ie = int(a), int(b), int(math.ceil(c)), int(math.ceil(e))
        age = t - x['t0']
        slam = max(0.0, 1.0 - age / 0.18)            # the slab lands; 180 ms settle
        bg = tuple(int(PAPER[i] + (FLASH[i] - PAPER[i]) * max(flash, slam * 0.6)) for i in range(3))
        d.rectangle((ia, ib, ic, ie), fill=bg)
        col = INK if x['src'] == 'asr' else BLUE
        g = glyph(x['word'], ic - ia, ie - ib)
        im.paste(Image.new('RGB', g.size, col), (ia, ib), g)
        d.line((ia, ie, ic, ie), fill=INK, width=1)


# ------------------------------------------------------------------ locked zones (Scher spec)
def hairline(im, t, col=PAPER):
    W, H = im.size
    d = ImageDraw.Draw(im)
    d.line((0, 1, int(W * t / DUR), 1), fill=col, width=2)
    for b in (ADDRESS['t0'], WHERE['t0'], DEFINE['t0']):
        x = int(W * b / DUR)
        d.line((x, 0, x, 6), fill=RED, width=1)


def edge(im, left, right=None, rcol=RED, band=0.064):
    W, H = im.size
    bh = int(H * band)
    d = ImageDraw.Draw(im)
    d.rectangle((0, H - bh, W, H), fill=INK)
    f = font(F_MONO, max(9, int(bh * 0.42)))
    d.text((int(W * 0.012), H - bh + (bh - f.size) // 2 - 1), left, font=f, fill=PAPER)
    if right:
        tw = d.textlength(right, font=f)
        x = W - tw - int(W * 0.012)
        d.rectangle((x - 6, H - bh + 3, W - int(W * 0.006), H - 3), fill=rcol)
        d.text((x, H - bh + (bh - f.size) // 2 - 1), right, font=f, fill=FLASH)


def strobe_level(t, tau=0.07):
    """Artist strobe: fires on every measured beat from the address on (<= 1.3 Hz)."""
    if t < ADDRESS['t0']:
        return 0.0, None
    i = int(np.searchsorted(BEATS, t + 1e-9)) - 1
    if i < 0 or BEATS[i] < ADDRESS['t0'] - 0.01:
        return 0.0, None
    dt = t - BEATS[i]
    return float(math.exp(-dt / tau)), i


# ================================================================== LOOK A · REPORT LOOP
def look_a(t, W, H):
    """Conner/Report: the empty revolving door looped in marked 2-beat passes; each pass
    diverges only by what has been asked since.  Beat strobe = 1-frame insert of the
    real 1932 press pack (reverse angle: the pack aims at the door, i.e. at us)."""
    s, bi = strobe_level(t, tau=0.05)
    loopfr, k = berlin_loop(t)
    im, door = fit(loopfr, W, H, DOOR_SRC)
    im = gray(im)
    insert = s > 0.45 and t < T_CLOSE
    if insert:                              # artist insert: press pack, overexposed
        pk, st = besler(t)
        pim, _ = fit(pk, W, H)
        a = np.asarray(gray(pim), np.float32) * (1.0 + 0.5 * s) + 25 * s
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    else:
        draw_wall(im, t, door, flash=s if t >= T_CLOSE else 0.0)
        if t >= T_CLOSE and s > 0:          # strobe fires on solid type
            a = np.asarray(im, np.float32)
            a = a + (255 - a) * 0.55 * s
            im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    # editorial loop bracket (artist repetition is always marked)
    bw = max(2, W // 240)
    x0, y0, x1, y1 = [int(v) for v in door]
    if not insert:
        for (xa, xb) in ((x0 - 8, x0 - 2), (x1 + 2, x1 + 8)):
            d.line((xa, max(y0, 8), xa if xa < x0 else xb, max(y0, 8)), fill=RED, width=bw)
        d.line((x0 - 8, max(y0, 8), x0 - 8, min(y1, H - 40)), fill=RED, width=bw)
        d.line((x1 + 8, max(y0, 8), x1 + 8, min(y1, H - 40)), fill=RED, width=bw)
    hairline(im, t)
    if insert:
        _, st = besler(t)
        edge(im, 'INSERT fd98e48d · BESLER PROMO 1932 · src %.2fs · press pack, subject off-frame' % st,
             'ARTIST STROBE b%03d' % bi)
    else:
        edge(im, '182ffbfe · BERLIN 1927 · src %.2f-%.2fs x%.2f · RELATION TO ADDRESSEE: NONE'
             % (LOOP_IN, LOOP_OUT, LOOP_SPEED), 'ARTIST LOOP %02d' % k)
    return im


# ================================================================== LOOK B · STANDARD GAUGE BENCH
PPM = None  # px per mm, set per render size


def look_b(t, W, H):
    """Morgan Fisher bench: a 16 mm print of the evidence lies on a lit table beside a
    ruler; it is pulled one frame per beat.  The derivative display (plainly labelled)
    shows the gate frame with the question wall composited.  The carrier is never
    occluded: what the derivative hides, the parent strip still shows."""
    ppm = H / 44.0                                   # 44 mm of table height in frame
    rng = np.random.default_rng(12)
    tab = np.full((H, W, 3), (178, 170, 154), np.float32)
    tab += rng.normal(0, 4, (H, W, 1))
    yy = np.linspace(-1, 1, H)[:, None, None]; xx = np.linspace(-1, 1, W)[None, :, None]
    tab *= 1.0 - 0.10 * (xx ** 2 + yy ** 2)
    im = Image.fromarray(np.clip(tab, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    # strip geometry (16 mm, single perf, pitch 7.62 mm, image 10.26 x 7.49 mm)
    sx = int(W * 0.10)
    sw = 16 * ppm
    pitch = 7.62 * ppm
    # pull: one pitch per beat, eased over 0.22 s (handling), rest otherwise
    i = int(np.searchsorted(BEATS, t + 1e-9)) - 1
    i0 = int(np.searchsorted(BEATS, ADDRESS['t0'] - 0.01))
    n = max(0, i - i0 + 1)
    ease = 1.0
    if i >= i0:
        u = min(1.0, (t - BEATS[i]) / 0.22)
        ease = u * u * (3 - 2 * u)
    pos = (n - 1 + ease) if n > 0 else 0.0           # frames pulled
    gate_y = H * 0.42
    d.rectangle((sx, 0, sx + sw, H), fill=(28, 24, 20))
    # frames: the print is a compiled examination reel: door, door, press pack, ...
    door_fr = frames('182ffbfe', LOOP_IN, LOOP_OUT)
    pk_fr = frames('fd98e48d', 0.2, 12.0)
    fw, fh = 10.26 * ppm, 7.49 * ppm
    fx = sx + 4.2 * ppm
    base = int(math.floor(pos))
    frac = pos - base
    gate_k = None
    for j in range(-5, 7):
        k = base + j                                # print frame number
        y = gate_y + (j - frac) * pitch
        if y < -pitch or y > H + pitch:
            continue
        if k % 3 == 2:
            arr = pk_fr[(k * 37) % len(pk_fr)]; src = ('fd98e48d', 0.2 + ((k * 37) % len(pk_fr)) / 29.97)
        else:
            arr = door_fr[(k * 5) % len(door_fr)]; src = ('182ffbfe', LOOP_IN + ((k * 5) % len(door_fr)) / 20.0)
        fim = gray(Image.fromarray(arr).resize((int(fw), int(fh)), Image.BILINEAR), (1.0, 0.93, 0.8))
        im.paste(fim, (int(fx), int(y - fh / 2)))
        # perforation (single perf, left)
        px = sx + 1.0 * ppm
        d.rounded_rectangle((px, y - 0.9 * ppm, px + 1.83 * ppm, y + 0.9 * ppm), radius=ppm * 0.3,
                            fill=(178, 170, 154))
        # edge code on the right margin: real provenance
        code = '%s %06.2f #%04d' % (src[0], src[1], k)
        ec = Image.new('RGBA', (int(pitch), int(1.4 * ppm)), (0, 0, 0, 0))
        ImageDraw.Draw(ec).text((1, 0), code, font=font(F_MONO, max(7, int(1.15 * ppm))), fill=(226, 196, 120, 255))
        ec = ec.rotate(90, expand=True)
        im.paste(ec, (int(sx + sw - 1.6 * ppm), int(y - pitch / 2)), ec)
        if abs(y - gate_y) < pitch / 2:
            gate_k = (k, src, arr)
    # ruler (mm), same calibration as the strip
    rx = sx + sw + 2.5 * ppm
    d.rectangle((rx, 0, rx + 6 * ppm, H), fill=(226, 218, 196))
    for mm in range(0, int(H / ppm) + 1):
        y = mm * ppm
        L = 3.2 if mm % 10 == 0 else (2.2 if mm % 5 == 0 else 1.2)
        d.line((rx, y, rx + L * ppm, y), fill=INK, width=1)
        if mm % 10 == 0:
            d.text((rx + 3.4 * ppm, y + 1), '%d' % (mm // 10), font=font(F_MONO, max(8, int(1.6 * ppm))), fill=INK)
    # grease-pencil bracket at the gate (trace of handling)
    gx0, gx1 = fx - 0.6 * ppm, fx + fw + 0.6 * ppm
    d.line((gx0, gate_y - fh / 2 - 3, gx0, gate_y + fh / 2 + 3), fill=RED, width=max(2, int(ppm * 0.25)))
    d.line((gx0, gate_y - fh / 2 - 3, gx0 + ppm, gate_y - fh / 2 - 3), fill=RED, width=max(2, int(ppm * 0.25)))
    d.line((gx0, gate_y + fh / 2 + 3, gx0 + ppm, gate_y + fh / 2 + 3), fill=RED, width=max(2, int(ppm * 0.25)))
    # derivative display
    mx0, my0 = int(W * 0.40), int(H * 0.08)
    mw = int(W * 0.56); mh = int(mw * 0.75)
    if my0 + mh > H * 0.86:
        mh = int(H * 0.78); mw = int(mh / 0.75)
    d.rectangle((mx0 - 6, my0 - 6, mx0 + mw + 6, my0 + mh + 6), fill=(36, 36, 40))
    k, src, arr = gate_k
    mim = gray(Image.fromarray(arr).resize((mw, mh), Image.BILINEAR))
    s = mw / 320.0
    door = (DOOR_SRC[0] * s, DOOR_SRC[1] * mh / 240, DOOR_SRC[2] * s, DOOR_SRC[3] * mh / 240)
    if src[0] == 'fd98e48d':
        door = (mw * 0.22, mh * 0.04, mw * 0.78, mh * 0.94)
    st, _ = strobe_level(t)
    draw_wall(mim, t, door, flash=st if t >= T_CLOSE else 0.0)
    im.paste(mim, (mx0, my0))
    # leader line from parent to display
    d.line((gx1 + ppm, gate_y, mx0 - 6, my0 + mh / 2), fill=RED, width=1)
    f = font(F_MONO, max(9, int(H * 0.022)))
    d.text((mx0, my0 + mh + 10), 'DISPLAY = DERIVATIVE of print #%04d (parent at gate, left)' % k, font=f, fill=INK)
    d.text((mx0, my0 + mh + 10 + f.size + 4), 'transform: question slabs composited; parent untouched', font=f, fill=INK)
    d.text((mx0, my0 + mh + 10 + 2 * (f.size + 4)), '16 mm · pitch 7.62 mm · %.1f px/mm · building: unidentified' % ppm,
           font=f, fill=(60, 56, 50))
    hairline(im, t, INK)
    return im


# ================================================================== LOOK C · FLASH UMBRA
NFL = 7          # press flashes along the pit below frame
A_OCC = 0.90     # slab plane sits at 72% of the way from the flashes to the door


def flash_pos(W, H):
    return [(W * (0.08 + 0.84 * k / (NFL - 1)), H * 0.62) for k in range(NFL)]


def fired(bi):
    """Which flashes fire on beat bi (seeded by beat index; all fire at closure)."""
    if BEATS[bi] >= beat_after(T_CLOSE) - 1e-6:
        return list(range(NFL))
    r = np.random.default_rng(1000 + bi)
    m = int(r.integers(2, 5))
    return sorted(r.choice(NFL, m, replace=False).tolist())


def occ_mask(t, W, H, rect):
    """Slab-letter occluders: glyphs fatten row by row; the last row is solid slab."""
    m = Image.new('L', (W, H), 0)
    for x, (a, b, c, e) in wall_boxes(t, rect):
        ia, ib, ic, ie = int(a), int(b), int(math.ceil(c)), int(math.ceil(e))
        w = x['row'] / max(1, NROWS - 1)
        if x['row'] == NROWS - 1 or t >= T_CLOSE:
            g = Image.new('L', (ic - ia, ie - ib), 255)
        else:
            g = glyph(x['word'], ic - ia, ie - ib)
            r = int(1 + w * w * 6) * 2 + 1
            g = g.filter(ImageFilter.MaxFilter(min(r, 9)))
        m.paste(g, (ia, ib), g)
    return m


def shadow(mask, L):
    """Shadow of the occluder plane cast by point light L onto the door plane."""
    a = A_OCC
    # wall point p  <-  occluder point a*p + (1-a)*L
    return mask.transform(mask.size, Image.AFFINE, (a, 0, (1 - a) * L[0], 0, a, (1 - a) * L[1]),
                          resample=Image.BILINEAR)


def door_c(W, H):
    s = W / 320.0; oy = (int(round(240 * s)) - H) // 2
    x0, y0, x1, y1 = DOOR_SRC
    return (x0 * s, max(y0 * s - oy, H * 0.04), x1 * s, min(y1 * s - oy, H * 0.92))


def wall_c(W, H):
    """Slab plane in C: wider than the door so its shadow can close the door."""
    x0, y0, x1, y1 = door_c(W, H)
    return (x0 - 0.07 * W, y0, x1 + 0.07 * W, y1)


_plate = {}
def look_c(t, W, H, stats=None):
    """Flash umbra.  The door is lit ONLY by the press pack's flashes (one subset per
    measured beat).  Between flash and door stand the slab letters of the questions.
    Each flash throws its own shadow of the type; where all fired flashes are blocked
    is the umbra.  A photographic plate accumulates every exposure: the record."""
    doorfr, k = berlin_loop(t)
    alb = np.asarray(fit(doorfr, W, H)[0].convert("L"), np.float32) / 255.0
    rect = wall_c(W, H)
    door = door_c(W, H)
    Ls = flash_pos(W, H)
    # the plate: sum of all exposures so far (beats from the address up to t)
    key = (W, H)
    st = _plate.get(key)
    if st is None or st['t'] > t:
        st = {'t': ADDRESS['t0'] - 1, 'plate': np.zeros((H, W), np.float32), 'bi': -1}
    i_now = int(np.searchsorted(BEATS, t + 1e-9)) - 1
    for bi in range(st['bi'] + 1, i_now + 1):
        if BEATS[bi] < ADDRESS['t0'] - 0.01:
            continue
        tb = float(BEATS[bi])
        m = occ_mask(tb + 1e-3, W, H, rect)
        lit = np.zeros((H, W), np.float32)
        for fk in fired(bi):
            lit += 1.0 - np.asarray(shadow(m, Ls[fk]), np.float32) / 255.0
        st['plate'] += np.clip(lit / 2.0, 0, 1) * 0.10
        st['bi'] = bi
    st['t'] = t
    _plate[key] = st
    # live exposure on the current beat
    s, bi = strobe_level(t, tau=0.09)
    m = occ_mask(t, W, H, rect)
    lit = np.zeros((H, W), np.float32)
    nf = 0
    if bi is not None:
        fl = fired(bi)
        nf = len(fl)
        for fk in fl:
            lit += 1.0 - np.asarray(shadow(m, Ls[fk]), np.float32) / 255.0
    lit_n = np.clip(lit / 2.2, 0, 1.25)
    plate = np.clip(st['plate'], 0, 1)
    wall = alb * (0.05 + 0.22 * plate + 1.35 * s * lit_n)
    img = np.repeat(wall[..., None], 3, 2) * np.array([1.0, 0.97, 0.9], np.float32) * 255
    # the letters' front faces (seen from the pack): lit by the same flashes, no shadow
    mf = np.asarray(m, np.float32)[..., None] / 255.0
    face = np.array(PAPER, np.float32) * (0.10 + 0.95 * s * min(1.0, nf / 3.0))
    if t >= T_CLOSE:
        face = np.array(FLASH, np.float32) * (0.12 + 0.95 * s)
    img = img * (1 - mf * 0.92) + face * mf * 0.92
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    # ink type on the slab faces so the words read (letters are the occluders)
    d = ImageDraw.Draw(im)
    if t >= T_CLOSE:                       # the slab has set solid: type printed on it
        for x, (a, b, c, e) in wall_boxes(t, rect):
            ia, ib, ic, ie = int(a), int(b), int(math.ceil(c)), int(math.ceil(e))
            g = glyph(x['word'], ic - ia, ie - ib)
            im.paste(Image.new('RGB', g.size, INK if x['src'] == 'asr' else BLUE), (ia, ib), g)
            d.line((ia, ie, ic, ie), fill=(120, 116, 108), width=1)
    # flash ticks: which of the seven fired (red = artist strobe, measured beat)
    for kk, L in enumerate(Ls):
        on = bi is not None and kk in fired(bi) and s > 0.2
        d.rectangle((L[0] - 6, H * 0.905, L[0] + 6, H * 0.915), fill=RED if on else (60, 56, 50))
    if stats is not None:
        x0, y0, x1, y1 = [int(round(v)) for v in door]
        x0 += 1; y0 += 1; x1 -= 1; y1 -= 1
        if bi is not None and nf:
            umb = (lit[y0:y1, x0:x1] < 0.02).mean()
        else:
            umb = float('nan')
        stats.update(umbra=float(umb), fired=nf, strobe=s)
    hairline(im, t)
    edge(im, '182ffbfe · BERLIN 1927 door, lit only by flashes · %d/7 fired · slab plane at %.0f%%'
         % (nf, A_OCC * 100), 'ARTIST STROBE' if s > 0.2 else 'PLATE')
    return im


# ================================================================== LOOK D · FROZEN-TIME TYPE
def look_d(t, W, H):
    """Event time vs record time.  The 1932 press pack runs live on its own clock; every
    word, the moment it is sung, freezes the pack's frame inside its own letterforms.
    The type is made of the instant of asking; frozen time occludes live time."""
    pk, stl = besler(t)
    live, _ = fit(pk, W, H)
    live = np.asarray(gray(live), np.float32) * 0.42
    img = live.copy()
    rect = (W * 0.06, H * 0.05, W * 0.94, H * 0.90)
    over = Image.new('RGB', (W, H)); mk = Image.new('L', (W, H), 0)
    tags = []
    for x, (a, b, c, e) in wall_boxes(t, rect):
        ia, ib, ic, ie = int(a), int(b), int(math.ceil(c)), int(math.ceil(e))
        fz, sts = besler(x['t0'])
        fim, _ = fit(fz, W, H)
        tone = (1.0, 0.93, 0.78) if x['src'] == 'asr' else (0.75, 0.86, 1.0)
        fim = gray(fim, tone).point(lambda v: min(255, int(v * 1.35 + 18)))
        g = glyph(x['word'], ic - ia, ie - ib)
        over.paste(fim.crop((ia, ib, ic, ie)), (ia, ib), g)
        mk.paste(g, (ia, ib), g)
        tags.append((ia, ie, x['t0'], sts, x['src']))
    m = np.asarray(mk, np.float32)[..., None] / 255.0
    img = img * (1 - m) + np.asarray(over, np.float32) * m
    s, bi = strobe_level(t, tau=0.06)
    if t >= T_CLOSE and s > 0:
        img = img + (255 - img) * 0.6 * s
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    f = font(F_MONO, max(7, int(H * 0.016)))
    for ia, ie, t0, sts, src in tags[-6:]:
        d.text((ia + 2, ie - f.size - 1), '@%.2f>%.2f' % (t0, sts), font=f, fill=GOLD if src == 'asr' else BLUE)
    hairline(im, t)
    edge(im, 'LIVE fd98e48d BESLER 1932 src %.2fs · letters = frames frozen at word onset (ASR)' % stl,
         'FROZEN %d' % len(tags), rcol=(120, 96, 40))
    return im


LOOKS_DEF = [
    ('A', 'REPORT LOOP', look_a, 'ALL:070 marked editorial loop + Scher slab wall'),
    ('B', 'STANDARD GAUGE BENCH', look_b, 'ALL:071 carrier as evidence; derivative vs parent'),
    ('C', 'FLASH UMBRA', look_c, 'Occlusion as optics: type casts 7 flash shadows'),
    ('D', 'FROZEN-TIME TYPE', look_d, 'ALL:070 event time vs record time in letterforms'),
]


def moments():
    # three measured moments: sampled on the first beat after each cue's key word
    w1 = [x for x in WORDS if x['word'] == 'BRIEF'][0]
    m1 = beat_after(w1['t0']) + 0.02                              # first slabs: the apology
    w2 = [x for x in WORDS if x['word'] == 'ACCOUNTABLE'][0]
    m2 = beat_after(w2['t0']) + 0.10
    m3 = beat_after(T_CLOSE) + 0.0                               # strobe on solid type
    return [(m1, ADDRESS), (m2, WHERE), (m3, DEFINE)]


# ================================================================== sheet
def sheet():
    CW, CH = 640, 360
    LW = 250
    LBL = 92
    ms = moments()
    Wt = LW + 3 * CW + 4 * 10
    Ht = 70 + len(LOOKS_DEF) * (CH + LBL + 12)
    S = Image.new('RGB', (Wt, Ht), (12, 12, 12))
    d = ImageDraw.Draw(S)
    d.text((14, 12), 'THE ACCOUNTABILITY SINK · 12 WARREN BUFFETT · look tests', font=font(F_BLACK, 30), fill=PAPER)
    d.text((14, 46), 'lead ALL:070 Report · support VID:IDENTITY_AFTER_SCHER, ALL:071 Standard Gauge · regime OCCLUSION · '
           'every cell rendered by src/looks.py · times measured (cues.json, asr.json, beatgrids.json) · '
           'blue type = inferred word time, ink/gold = ASR-measured, red = artist-made', font=font(F_SANS, 14), fill=(170, 165, 150))
    stats = {}
    for r, (key, name, fn, prim) in enumerate(LOOKS_DEF):
        y = 70 + r * (CH + LBL + 12)
        d.text((14, y + 6), key, font=font(F_BLACK, 64), fill=RED)
        for i, ln in enumerate(wrap(name, 16)):
            d.text((14, y + 80 + i * 22), ln, font=font(F_BLACK, 20), fill=PAPER)
        yy = y + 132
        for ln in wrap(prim, 26):
            d.text((14, yy), ln, font=font(F_SANS, 14), fill=(190, 184, 170)); yy += 18
        for c, (tm, cl) in enumerate(ms):
            x = LW + 10 + c * (CW + 10)
            if key == 'C':
                _plate.clear()
                st = {}
                im = fn(tm, CW, CH, stats=st)
                stats['C@%.2f' % tm] = st
            else:
                im = fn(tm, CW, CH)
            S.paste(im, (x, y))
            tag = '%s · t=%.2f s (cue %.2f)%s' % (key, tm, cl['t0'], '  DEFINING' if cl is DEFINE else '')
            d.text((x, y + CH + 4), tag, font=font(F_MONO, 14), fill=RED if cl is DEFINE else PAPER)
            for i, ln in enumerate(wrap('"' + cl['text'] + '"', 70)[:2]):
                d.text((x, y + CH + 24 + i * 17), ln, font=font(F_SANS, 14), fill=(214, 208, 192))
            d.text((x, y + CH + 60), 'primitive: ' + cell_prim(key, c), font=font(F_SANS, 13), fill=(150, 146, 136))
    S.save(os.path.join(LOOKS, 'test-sheet.jpg'), quality=90)
    return stats


def cell_prim(key, c):
    P = {
        'A': ['marked artist loop; apology = first slabs', 'wall grows only by sung words', 'closed wall, strobe on solid type'],
        'B': ['print pulled 1 pitch per beat; edge codes', 'derivative occludes, parent intact', 'display closed; strip still shows door'],
        'C': ['7 flashes, letters cast 7 shadows', 'umbra grows as type fattens', 'all 7 fire on solid type: door in umbra'],
        'D': ['live pack vs frozen letters', 'each word = frame at its onset', 'frozen time covers live time'],
    }
    return P[key][c]


def wrap(s, n):
    out, cur = [], ''
    for w in s.split():
        if len(cur) + len(w) + 1 > n:
            out.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        out.append(cur)
    return out


# ================================================================== motion test (look C)
M_T0 = 98.00
M_DUR = 12.0


def motion():
    W, H = 960, 540
    tmp = os.path.join(OUT, 'motion_video.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                          '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                          '-pix_fmt', 'yuv420p', '-crf', '20', tmp], stdin=subprocess.PIPE)
    _plate.clear()
    log = []
    nfr = int(round(M_DUR * FPS))
    for fi in range(nfr):
        t = M_T0 + fi / FPS
        st = {}
        im = look_c(t, W, H, stats=st)
        p.stdin.write(im.tobytes())
        log.append(dict(frame=fi, t=round(t, 4), coverage=round(coverage(t), 4),
                        umbra=None if st.get('umbra') != st.get('umbra') else round(st['umbra'], 4),
                        fired=st.get('fired'), strobe=round(st.get('strobe', 0), 3),
                        luma=round(float(np.asarray(im.convert('L')).mean()), 2)))
    p.stdin.close(); p.wait()
    master = os.path.join(ROOT, '.masters', '12.ogg')
    dst = os.path.join(LOOKS, 'motion-test.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ss', str(M_T0), '-t', str(M_DUR), '-i', master,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', dst])
    return log


def measure(log, cstats):
    cov = [(x['t'], x['coverage']) for x in log]
    mono = all(b[1] >= a[1] - 1e-9 for a, b in zip(cov, cov[1:]))
    first_full = next((x for x in log if x['coverage'] >= 0.9999), None)
    pk = [x for i, x in enumerate(log) if i > 0 and x['strobe'] > log[i - 1]['strobe'] + 1e-6]
    peaks = [x['t'] for x in pk]
    beats_in = [float(b) for b in BEATS if M_T0 <= b < M_T0 + M_DUR]
    sync = [min(abs(p - b) for b in beats_in) for p in peaks]
    fullflash = [x for x in pk if x['fired'] == NFL]
    rate = len(peaks) / M_DUR
    res = dict(
        words=[dict(word=x['word'], t0=round(x['t0'], 3), src=x['src'], row=x['row'],
                    box=[round(v, 4) for v in x['box']]) for x in WORDS],
        n_words=len(WORDS), n_inferred=sum(x['src'] == 'inferred' for x in WORDS),
        T_CLOSE=T_CLOSE, close_beat=beat_after(T_CLOSE),
        coverage_monotone=mono,
        coverage_first_full_t=first_full['t'] if first_full else None,
        umbra_at_full_flash=[x['umbra'] for x in fullflash],
        umbra_before_close=[(x['t'], x['umbra']) for x in pk if x['t'] < T_CLOSE],
        strobe_peak_times=peaks, strobe_to_beat_err_s=[round(v, 4) for v in sync],
        strobe_max_err_vs_frame_s=round(max(sync), 4) if sync else None,
        flash_rate_hz=round(rate, 3),
        loop=dict(src='182ffbfe', in_s=LOOP_IN, out_s=LOOP_OUT, period_s=LOOP_PERIOD, speed=LOOP_SPEED),
        sheet_C=cstats, motion=dict(t0=M_T0, dur=M_DUR, fps=FPS, frames=len(log)),
        log=log)
    json.dump(res, open(os.path.join(LOOKS, 'measurements.json'), 'w'), indent=1)
    return res


if __name__ == '__main__':
    cst = sheet()
    print('sheet ok', cst)
    if '--sheet' not in sys.argv:
        log = motion()
        r = measure(log, cst)
        print({k: r[k] for k in ('n_words', 'n_inferred', 'T_CLOSE', 'close_beat', 'coverage_monotone',
                                 'coverage_first_full_t', 'umbra_at_full_flash', 'flash_rate_hz',
                                 'strobe_to_beat_err_s')})
        print('umbra before close', r['umbra_before_close'])
