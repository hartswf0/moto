"""03 · The Oracle's Annual Report: look test (SCION swarm, lead OUL:un-homme-qui-dort,
support ALL:092 Hands of Bresson + ALL:090 The Clock, regime Competition).

  python3 -I src/looks.py            -> looks/test-sheet.jpg, looks/motion-test.mp4, looks/measurements.json
  python3 -I src/looks.py --sheet    -> sheet + measurements only

Deterministic: every random draw is seeded by the film frame index. Shots are fetched by shots.fetch() into out/.
The sleeper ("you") is the pilot's code-drawn panel (film.left_panel, imported unchanged). The workers are real
archive hands (edit.py: cut only on the four measured hits, contact-registered, native 24 fps).

Looks
  A  Seam Ledger        hit-registered archive diptych; the seam between panels IS the ledger difference.
  B  Stillness Rent     one frame, two images competing per pixel: still pixels are annexed by the sleeper at a
                        constant rent; the workers hold a pixel only by moving in it (cut/contact reclaims).
  C  One Roll           diptych over a single shared paper ledger on the film's clock: each 1/24 s column is
                        written by the sleeper by default, by the workers only in the 0.5 s after a hit.
  D  Tenant Hand        the sleeper's drawn hand is a matte; inside it plays the workers' footage. The matte's
                        edge is eroded where the footage moves and regrows where it is still.
"""
import os, sys, json, math, subprocess
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film, edit, shots   # film = the pilot (unchanged)

FILM = os.path.dirname(HERE); ROOT = os.path.dirname(FILM)
LOOKS = os.path.join(FILM, 'looks'); os.makedirs(LOOKS, exist_ok=True)
W, H, FPS = 960, 540, 24
CUES = film.CUES; DUR = CUES['duration_s']; NFR = edit.NFR
HITS = CUES['slams']; HITF = [int(round(h * FPS)) for h in HITS]
LAMPF = int(round(CUES['right_in'] * FPS))
SODIUM = np.array([1.10, 0.92, 0.66], np.float32)
NIGHT = np.array([0.92, 0.97, 1.08], np.float32)
PAPER = np.array([226, 218, 194], np.float32)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

# the three measured moments (same for every look)
MOMENTS = [
    dict(key='M1', t=HITS[0] + 0.067, lyric='"Your workers made money losing sleep. (Ow!)"',
         src='hit 1 = 11.633 s (percussive-RMS peak, src/cues.json) + 2 frames'),
    dict(key='M2', t=30.0, lyric='voice-free hold after "Deserves to rest in peace." (ends 27.62 s)',
         src='inside the measured rest: line end 27.62 s .. hit 4 33.088 s', defining=True),
    dict(key='M3', t=HITS[3] + 0.062, lyric='"(Ow!)" the last hit; hard cut at 34.412 s',
         src='hit 4 = 33.088 s + 1.5 frames', defining=True),
]

# ----------------------------------------------------------------------------------------- shared material
def cover(im, w, h, ax=0.5, ay=0.5):
    """Scale a PIL image to cover w x h (aspect kept), then crop around (ax, ay)."""
    k = max(w / im.width, h / im.height)
    im = im.resize((max(w, round(im.width * k)), max(h, round(im.height * k))), Image.BILINEAR)
    x = int((im.width - w) * ax); y = int((im.height - h) * ay)
    return im.crop((x, y, x + w, y + h))

@lru_cache(maxsize=64)
def _left_panel(f):
    return film.left_panel(f / FPS)

@lru_cache(maxsize=64)
def _left_panel_nohand(f):
    keep = film.draw_hand
    film.draw_hand = lambda *a, **k: None                     # the same drawn room, with the sleeper's hand left out
    try:
        return film.left_panel(f / FPS)
    finally:
        film.draw_hand = keep

def sleeper(f, w, h, ax=0.35, ay=0.62):
    """YOU, asleep: the pilot's drawn panel (blue night, bedside clock at 03:14 + t, ticker tape)."""
    return cover(_left_panel(f), w, h, ax, ay)

def crop_size(sid, key, h):
    x0, y0, x1, y1 = shots.SHOTS[sid][key]
    a = ((x1 - x0) * 1920) / ((y1 - y0) * 1080)
    return int(round(h * a / 2) * 2), h

def workers(f, w, h, key='crop', ax=0.5, ay=0.5):
    """The workers' side at film frame f: real archive, grey, cover-fit to w x h. None before the lamp."""
    r = edit.at(f)
    if r is None:
        return None
    ws, hs = crop_size(r[1], key, h)
    if ws < w:
        hs = int(math.ceil(h * w / ws / 2) * 2); ws = w
    g = edit.frame(f, ws, hs, crop=key)
    x = int((ws - w) * ax); y = int((hs - h) * ay)
    return g[y:y + h, x:x + w]

def lamp(f):
    """The sodium lamp strikes at the measured section boundary (4.226 s), flickering for 0.6 s."""
    t = f / FPS; t0 = CUES['right_in']
    if t < t0:
        return 0.0
    a = film.ramp(t, t0, t0 + 0.6)
    if t < t0 + 0.6:
        a *= 0.55 + 0.45 * (math.sin(t * 61) > 0)
    return a

def tint(g, col, gain=1.0):
    a = np.asarray(g, np.float32)
    if a.ndim == 2:
        a = a[..., None]
    return np.clip(a * col * gain, 0, 255)

def surface(a, f, k_vig=0.35, grain=6.0, halo=True):
    """35mm surface: halation from highlights, falloff, grain (seeded by frame index)."""
    a = np.asarray(a, np.float32)
    h, w = a.shape[:2]
    if halo:
        hi = np.clip(a.max(2) - 150, 0, None)
        hl = np.asarray(Image.fromarray(hi.astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)), np.float32)
        a = a + hl[..., None] * np.array([0.50, 0.18, 0.07], np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    a = a * np.clip(1 - k_vig * r ** 2.4, 0, 1)[..., None]
    a = a + np.random.default_rng(1000 + f).normal(0, grain, (h, w))[..., None]
    return np.clip(a, 0, 255)

def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def gold_frame(d, box, f):
    g = film.ramp(f / FPS, CUES['masterpiece'], CUES['masterpiece'] + 0.8)
    if g <= 0:
        return
    x0, y0, x1, y1 = box
    gc = tuple(int(c * g) for c in (196, 160, 84))
    for k in range(4):
        d.rectangle([x0 - 1 - k, y0 - 1 - k, x1 + k, y1 + k], outline=gc)
    d.rectangle([x0 + 3, y0 + 3, x1 - 4, y1 - 4], outline=tuple(int(c * g * 0.6) for c in (196, 160, 84)), width=2)

# ----------------------------------------------------------------------------------------- A · Seam Ledger
G = 8; PH = 516; PY = (H - PH) // 2; AVAIL = W - 3 * G
A_RMAX = 656

def seam_share(t):
    """Competition for the frame: the sleeper's share of the width is the ledger difference (px of paper,
    the pilot's units): left earns 26 px/s asleep, right earns 120 px per hit. Each hit's spring
    (film.recoil, the pilot's damped spring) shoves the seam back toward the sleeper."""
    L, R = film.tape_left(t), film.tape_right(t)
    s = 0.5 + (L - R) / 2000.0 - 0.035 * film.recoil(t) / 72.0
    return float(np.clip(s, 0.30, 0.72))

def look_a(f):
    t = f / FPS
    canvas = Image.new('RGB', (W, H), (5, 5, 6))
    Lw = int(round(seam_share(t) * AVAIL)); Rw = AVAIL - Lw
    L = surface(np.asarray(sleeper(f, Lw, PH), np.float32) * NIGHT, f)
    canvas.paste(to_img(L), (G, PY))
    g = workers(f, A_RMAX, PH)
    if g is None:
        R = np.zeros((PH, Rw, 3), np.float32) + np.array([10, 7, 4], np.float32)
    else:
        x = (A_RMAX - Rw) // 2
        R = tint(g[:, x:x + Rw], SODIUM, 0.2 + 0.8 * lamp(f))
    canvas.paste(to_img(surface(R, f + 7)), (2 * G + Lw, PY))
    gold_frame(ImageDraw.Draw(canvas), (G, PY, G + Lw, PY + PH), f)
    return canvas

# ----------------------------------------------------------------------------------------- B · Stillness Rent
B_GRID = (192, 108)
B_HALF_LIFE = 1.4          # s: the rent. An unmoving pixel loses half its tenancy every 1.4 s of film time
B_GAIN = 0.0025            # tenancy bought per grey level of motion above the floor, per frame
B_FLOOR = 5.0              # grey levels of frame difference that buy nothing (grain, flicker, weave)
_B = {}

def b_ownership():
    """O[f] in [0,1] per grid cell: 1 = the workers' image holds the pixel, 0 = the sleeper's.
    O <- O * 2^(-dt/half_life) + gain * max(0, blur(|frame_f - frame_{f-1}|) - floor). A cut (every cut is a
    measured hit) changes every pixel, so it sets O = 1: the hit is the only thing that retakes the whole frame.
    Simulated forward from frame 0, deterministic."""
    if 'O' in _B:
        return _B['O'], _B['share']
    gw, gh = B_GRID
    dec = 0.5 ** (1 / (B_HALF_LIFE * FPS))
    O = np.zeros((gh, gw), np.float32); prev = None
    Os = np.zeros((NFR, gh, gw), np.float16); share = np.zeros(NFR); scars = {}
    for f in range(NFR):
        g = workers(f, gw, gh, key='crop16')
        if g is None:
            O[:] = 0; prev = None
        else:
            g = np.asarray(g, np.float32) * lamp(f)
            if prev is not None and edit.at(f)[0] is not edit.at(f - 1)[0]:
                scars[f] = O.copy()                                  # where the sleeper's front stood when the hit landed
                O[:] = 1.0
            elif prev is not None:
                m = np.abs(g - prev)
                m = np.asarray(Image.fromarray(m.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32)
                O = np.clip(O * dec + B_GAIN * np.maximum(0, m - B_FLOOR), 0, 1)
            prev = g
        Os[f] = O; share[f] = O.mean()
    _B['O'], _B['share'], _B['scars'] = Os, share, scars
    return Os, share

def look_b(f):
    Os, _ = b_ownership()
    O = np.asarray(Image.fromarray((Os[f].astype(np.float32) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    O = np.clip((O - 0.5) * 1.6 + 0.5, 0, 1)                    # a firmer front between the two tenants
    S = np.asarray(sleeper(f, W, H, ax=0.35, ay=0.60), np.float32) * NIGHT
    g = workers(f, W, H, key='crop16')
    Wk = tint(g, SODIUM, 0.2 + 0.8 * lamp(f)) if g is not None else np.zeros_like(S)
    a = O[..., None] * Wk + (1 - O[..., None]) * S
    edge = np.clip(1 - np.abs(O - 0.5) * 6, 0, 1)                # the contested front burns sodium-orange
    a = a + edge[..., None] * np.array([150, 70, 18], np.float32) * 0.55
    # the scar: for 0.6 s after a hit, the line the sleeper's territory had reached stays burnt into the picture
    past = [c for c in _B['scars'] if c <= f]
    if past:
        c = max(past); k = math.exp(-(f - c) / FPS / 0.30)
        if k > 0.03:
            Sc = np.asarray(Image.fromarray((_B['scars'][c] * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
            ring = np.clip(1 - np.abs(Sc - 0.5) * 9, 0, 1)
            a = a * (1 - 0.35 * k * (Sc < 0.5)[..., None]) + ring[..., None] * np.array([255, 214, 150], np.float32) * 0.9 * k
    return to_img(surface(a, f))

# ----------------------------------------------------------------------------------------- C · One Roll
C_TOP = 352; C_STRIP_Y = 372; C_STRIP_H = 92; C_TRACE_Y = 470; C_TRACE_H = 22; C_RULE_Y = 498
C_PAID = 12                 # frames: the 0.5 s after each hit that the workers are paid in
C_X0, C_XW = 12, W - 24

def col_x(t):
    return C_X0 + t / DUR * C_XW

def col_frame(x):
    return min(NFR - 1, int((x - C_X0) / C_XW * DUR * FPS))

def paid(fc):
    return any(h <= fc < h + C_PAID for h in HITF)

@lru_cache(maxsize=1)
def c_columns():
    """Every ledger column (1 px = 1/24 s x 825/936) is a slit through the image that owns that instant:
    the sleeper's panel through the sleeping hand (it breathes: the slit records 2.5 px of breath), or the
    workers' footage through the centre of the hands crop. Also returns the workers' motion per column."""
    cols = np.zeros((C_STRIP_H, C_XW, 3), np.float32); worked = np.zeros(C_XW)
    mot = {}
    for x in range(C_XW):
        fc = col_frame(x + C_X0)
        if paid(fc):
            g = workers(fc, 128, C_STRIP_H)
            cols[:, x] = tint(g[:, 64:65], SODIUM, 1.6)[:, 0]
        else:
            p = np.asarray(_left_panel(fc), np.float32)
            sl = p[300:560, film.SLEEP_X]                           # slit through the sleeping hand and sheet
            sl = np.asarray(Image.fromarray(sl[:, None].astype(np.uint8)).resize((1, C_STRIP_H), Image.BILINEAR), np.float32)[:, 0]
            cols[:, x] = sl * NIGHT
        g1 = workers(fc, 64, 72); g0 = workers(fc - 1, 64, 72) if fc > 0 else None
        if g1 is not None and g0 is not None and edit.at(fc)[0] is edit.at(fc - 1)[0]:
            worked[x] = np.abs(np.asarray(g1, np.float32) - np.asarray(g0, np.float32)).mean()
    return cols, worked

def look_c(f):
    t = f / FPS
    canvas = Image.new('RGB', (W, H), (8, 7, 6))
    pw = (W - 3 * G) // 2
    L = surface(np.asarray(sleeper(f, pw, C_TOP - G), np.float32) * NIGHT, f)
    canvas.paste(to_img(L), (G, G))
    g = workers(f, pw, C_TOP - G)
    R = tint(g, SODIUM, 0.2 + 0.8 * lamp(f)) if g is not None else np.zeros((C_TOP - G, pw, 3), np.float32) + 8
    canvas.paste(to_img(surface(R, f + 7)), (2 * G + pw, G))
    gold_frame(ImageDraw.Draw(canvas), (G, G, G + pw, C_TOP), f)
    cols, worked = c_columns()
    xn = int(col_x(t)) - C_X0                                     # the playhead IS the declared clock (1 px ~ 1.1 frame)
    strip = np.zeros((C_STRIP_H, C_XW, 3), np.float32) + PAPER * 0.22
    strip[:, :xn] = cols[:, :xn]
    canvas.paste(to_img(surface(strip, f + 3, k_vig=0.0, grain=4, halo=False)), (C_X0, C_STRIP_Y))
    d = ImageDraw.Draw(canvas)
    # the work the ledger did not pay: workers' measured motion, printed as ink on bare paper under the strip
    tr = np.zeros((C_TRACE_H, C_XW, 3), np.float32) + PAPER * 0.30
    for x in range(min(xn, C_XW)):
        v = min(1.0, worked[x] / 14.0); hh = int(v * (C_TRACE_H - 2))
        if hh:
            tr[C_TRACE_H - hh:, x] = (np.array([150, 120, 80]) if not paid(col_frame(x + C_X0)) else np.array([235, 120, 40]))
    canvas.paste(to_img(tr), (C_X0, C_TRACE_Y))
    for b in CUES['beats']:                                       # the clock's rule: measured beats
        x = col_x(b); d.line([(x, C_RULE_Y), (x, C_RULE_Y + 6)], fill=(120, 112, 96))
    for k in range(0, int(DUR) + 1):
        x = col_x(k); d.line([(x, C_RULE_Y), (x, C_RULE_Y + (14 if k % 10 == 0 else 10))], fill=(200, 190, 170))
    for h in HITS:
        x = col_x(h); d.polygon([(x - 4, C_RULE_Y + 22), (x + 4, C_RULE_Y + 22), (x, C_RULE_Y + 15)], fill=(235, 120, 40))
    x = col_x(t)
    d.line([(x, C_STRIP_Y - 6), (x, C_RULE_Y + 24)], fill=(230, 60, 40), width=2)
    return canvas

# ----------------------------------------------------------------------------------------- D · Tenant Hand
D_S = 230   # the sleeping hand, enlarged to fill the frame
D_ERODE_GAIN = 0.7
_D = {}

def d_mask_base(f):
    t = f / FPS
    br = 2.5 * math.sin(2 * math.pi * t / 4.2)
    m, _ = film.hand_mask((W, H), W * 0.44, H * 0.56 + br, D_S, film.SLEEP_CURL, 0.04, film.SLEEP_ROT)
    return np.asarray(m, np.float32) / 255

def d_wear():
    """Erosion field E[f] (grid): accumulates the workers' motion and decays slowly; the sleeper's outline
    is worn away where they work and grows back where they are still. Competition for the hand's edge."""
    if 'E' in _D:
        return _D['E']
    gw, gh = 240, 135
    dec = 0.5 ** (1 / (2.0 * FPS)); E = np.zeros((gh, gw), np.float32); prev = None
    Es = np.zeros((NFR, gh, gw), np.float16)
    for f in range(NFR):
        g = workers(f, gw, gh, key='crop16')
        if g is None:
            prev = None
        else:
            g = np.asarray(g, np.float32) * lamp(f)
            if prev is not None and edit.at(f)[0] is edit.at(f - 1)[0]:
                m = np.asarray(Image.fromarray(np.abs(g - prev).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32)
                E = np.clip(E * dec + 0.004 * np.maximum(0, m - 4), 0, 1)
            elif prev is not None:                                  # a cut: the hit tears the outline everywhere at once
                E = np.clip(E * dec + 0.45, 0, 1)
            prev = g
        Es[f] = E
    _D['E'] = Es
    return Es

def look_d(f):
    base = d_mask_base(f)
    E = np.asarray(Image.fromarray((d_wear()[f].astype(np.float32) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    # erode: the matte is blurred and re-thresholded higher where worn, so worn edges retreat into the hand
    soft = np.asarray(Image.fromarray((base * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    thr = 0.5 + D_ERODE_GAIN * 0.45 * E
    edge_noise = np.random.default_rng(77).random((H // 6, W // 6))
    edge_noise = np.asarray(Image.fromarray((edge_noise * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    M = np.clip((soft - thr + 0.12 * (edge_noise - 0.5) * E) * 14 + 0.5, 0, 1)
    S = np.asarray(cover(_left_panel_nohand(f), W, H, 0.35, 0.60), np.float32) * NIGHT * 0.55
    # the sleeper's own drawn hand is left out of the substrate: the hand is now only a window
    g = workers(f, W, H, key='crop16')
    Wk = tint(g, SODIUM, 0.15 + 0.85 * lamp(f)) if g is not None else np.zeros_like(S) + np.array([14, 18, 26], np.float32)
    rim = np.clip(np.abs(np.gradient(M)[0]) + np.abs(np.gradient(M)[1]), 0, 1)
    a = M[..., None] * Wk + (1 - M[..., None]) * S + rim[..., None] * np.array([210, 190, 160], np.float32) * 0.5
    return to_img(surface(a, f))

LOOKS_DEF = [
    dict(key='A', name='Seam Ledger', fn=look_a, prim=['ALL:092 contact registered on the cut',
         'OUL voice-free hold: the body alone', 'Competition: the hit shoves the seam']),
    dict(key='B', name='Stillness Rent', fn=look_b, prim=['Competition: the cut reclaims every pixel',
         'OUL: stillness is annexed by "you"', 'ALL:092 contact = motion that pays']),
    dict(key='C', name='One Roll', fn=look_c, prim=['ALL:090 the playhead is the clock',
         'ALL:090 + OUL: unpaid work under the ledger', 'Competition: workers win 12 columns']),
    dict(key='D', name='Tenant Hand', fn=look_d, prim=['OUL: "you" = a pose, filled by others',
         'ALL:092 hold: still hands regrow the outline', 'Competition: the hit tears the outline']),
]

# ----------------------------------------------------------------------------------------- sheet
def font(sz, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, sz)

def sheet():
    CW, CH = 576, 324; LBL = 66; LEFT = 190; GAP = 10; TOP = 96
    n = len(LOOKS_DEF)
    S = Image.new('RGB', (LEFT + 3 * (CW + GAP) + GAP, TOP + n * (CH + LBL + GAP) + 40), (14, 13, 12))
    d = ImageDraw.Draw(S)
    d.text((12, 10), 'THE ACCOUNTABILITY SINK · 03 "The Oracle\'s Annual Report" · look test', font=font(22, True), fill=(230, 214, 170))
    d.text((12, 40), 'lead OUL:un-homme-qui-dort · support ALL:092 Hands of Bresson, ALL:090 The Clock · regime Competition · '
                     'apparatus second-person 35mm split diptych', font=font(14), fill=(190, 182, 166))
    d.text((12, 60), 'Workers: real archive (Master Hands, n.d.; candidate, unchecked), cut only on the 4 measured hits, native 24 fps. '
                     '"You": the pilot\'s code-drawn sleeper. Every cell rendered by src/looks.py.', font=font(13), fill=(150, 144, 132))
    for j, m in enumerate(MOMENTS):
        x = LEFT + GAP + j * (CW + GAP)
        d.text((x, TOP - 20), f"{m['key']}  t = {m['t']:.3f} s" + ('   [defining passage]' if m.get('defining') else ''),
               font=font(15, True), fill=(236, 150, 70) if m.get('defining') else (220, 210, 190))
    cells = []
    for i, L in enumerate(LOOKS_DEF):
        y = TOP + i * (CH + LBL + GAP)
        d.text((12, y + 4), f"{L['key']}", font=font(40, True), fill=(230, 214, 170))
        d.text((12, y + 56), L['name'], font=font(17, True), fill=(230, 214, 170))
        for j, m in enumerate(MOMENTS):
            f = int(round(m['t'] * FPS))
            im = L['fn'](f).resize((CW, CH), Image.LANCZOS)
            x = LEFT + GAP + j * (CW + GAP)
            S.paste(im, (x, y))
            seg = edit.at(f)
            src = f"{shots.SHOTS[seg[1]]['title']} {seg[1][:8]} src {seg[2] / FPS + shots.SHOTS[seg[1]]['valid'][0]:.2f}s" if seg else 'no archive'
            d.text((x, y + CH + 4), f"{L['key']}·{m['key']}  {L['name']}  @ {m['t']:.3f} s (frame {f})  ·  {src}", font=font(12, True), fill=(220, 210, 190))
            d.text((x, y + CH + 22), m['lyric'], font=font(12), fill=(196, 188, 170))
            d.text((x, y + CH + 40), 'primitive: ' + L['prim'][j], font=font(12), fill=(236, 150, 70))
            cells.append(dict(look=L['key'], moment=m['key'], t=m['t'], frame=f, archive=src, primitive=L['prim'][j]))
    d.text((12, S.height - 30), 'Lyric times: cues.json (ASR-aligned). Hits: percussive-RMS peaks (src/cues.py). No faces: hands-only crops. '
                                'Song unaltered. Drawn = code; grey/sodium = archive.', font=font(12), fill=(140, 134, 122))
    S.save(os.path.join(LOOKS, 'test-sheet.jpg'), quality=90)
    json.dump(cells, open(os.path.join(LOOKS, 'sheet-cells.json'), 'w'), indent=1)

# ----------------------------------------------------------------------------------------- motion test
MT_LOOK = 'B'
MT_T0 = 23.0

def motion_test(look=MT_LOOK, t0=MT_T0, name='motion-test.mp4'):
    fn = {L['key']: L['fn'] for L in LOOKS_DEF}[look]
    f0 = int(round(t0 * FPS)); frames = range(f0, NFR)
    master = os.path.join(ROOT, '.masters', '03.ogg')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-ss', f'{f0 / FPS:.4f}', '-t', f'{(NFR - f0) / FPS:.4f}', '-i', master, '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
           '-c:a', 'aac', '-b:a', '192k', os.path.join(LOOKS, name)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(fn(f).tobytes())
    p.stdin.close(); p.wait()

# ----------------------------------------------------------------------------------------- measurements
def measure():
    out = {}
    # A: the seam is the ledger difference; it moves toward the sleeper between hits and back on each hit
    sh = np.array([seam_share(f / FPS) for f in range(NFR)])
    out['A_seam'] = dict(share_at_0=round(sh[0], 3), share_at_end=round(sh[-1], 3),
                         share_before_hits=[round(sh[h - 1], 3) for h in HITF],
                         share_0p5s_after_hits=[round(sh[min(NFR - 1, h + 12)], 3) for h in HITF],
                         rule='share = clip(0.5 + (tape_left - tape_right)/2000 - 0.035*recoil/72, 0.30, 0.72)')
    # contact registration: source motion peak lands on the hit frame
    reg = []
    for s in edit.edl()[1:]:
        m = shots.motion(s['sid']); i = s['contact_src_f']
        win = m[max(0, i - 6):i + 7]
        reg.append(dict(hit_frame=s['film_f0'], sid=s['sid'][:8], src_peak_frame=i,
                        peak_is_local_max_pm6=bool(m[i] >= win.max()), peak_over_median=round(float(m[i] / np.median(m)), 2)))
    out['contact_registration'] = reg
    # rest: does any worker rest? motion of the workers' hands in the voice-free hold vs the sleeper's panel
    r0 = int(round((CUES['lines'][-1]['t1'] + 0.2) * FPS)); r1 = HITF[3]
    wm = []; sm = []
    for f in range(r0 + 1, r1):
        a = workers(f, 64, 72).astype(np.float32); b = workers(f - 1, 64, 72).astype(np.float32)
        wm.append(np.abs(a - b).mean())
        p = np.asarray(_left_panel(f).convert('L').resize((64, 72), Image.BILINEAR), np.float32)
        q = np.asarray(_left_panel(f - 1).convert('L').resize((64, 72), Image.BILINEAR), np.float32)
        sm.append(np.abs(p - q).mean())
    allw = []
    for sid in edit.HAND_SHOTS:
        allw.append(float(np.percentile(shots.motion(sid), 10)))
    out['rest'] = dict(window_s=[round(r0 / FPS, 3), round(r1 / FPS, 3)], workers_mean=round(float(np.mean(wm)), 2),
                       sleeper_mean=round(float(np.mean(sm)), 3), ratio=round(float(np.mean(wm) / max(1e-6, np.mean(sm))), 1),
                       stillest_decile_of_each_hand_shot=[round(v, 2) for v in allw])
    # B: share of the frame the workers hold
    _, share = b_ownership()
    out['B_tenancy'] = dict(half_life_s=B_HALF_LIFE, gain=B_GAIN,
                            share_1_frame_before_hits=[round(float(share[h - 1]), 3) for h in HITF],
                            share_at_hits_plus_2=[round(float(share[h + 2]), 3) if h + 2 < NFR else None for h in HITF],
                            share_rest_min=round(float(share[r0:r1].min()), 3), share_last_frame=round(float(share[-1]), 3),
                            share_at_moments={m['key']: round(float(share[int(round(m['t'] * FPS))]), 3) for m in MOMENTS},
                            max_rise_per_frame_on_cut_frames=round(float(max(share[c] - share[c - 1] for c in HITF)), 3),
                            max_rise_per_frame_elsewhere=round(float(max(share[f] - share[f - 1] for f in range(LAMPF + 2, NFR) if f not in HITF)), 4))
    # C: paid columns vs worked columns
    cols, worked = c_columns()
    pc = sum(1 for x in range(C_XW) if paid(col_frame(x + C_X0)))
    wc = int((worked > 2.0).sum())
    out['C_roll'] = dict(columns=C_XW, paid_columns=pc, worked_columns_motion_gt_2=wc,
                         paid_fraction_of_worked=round(pc / max(1, wc), 3),
                         playhead='x = 12 + t/34.412*936 (structural; 1 px = 0.0368 s)')
    # every cut is a hit (or the lamp)
    cuts = [s['film_f0'] for s in edit.edl()]
    out['cuts'] = dict(cut_frames=cuts, allowed=[LAMPF] + HITF, all_cuts_on_measured_cues=sorted(cuts) == sorted([LAMPF] + HITF))
    json.dump(out, open(os.path.join(LOOKS, 'measurements.json'), 'w'), indent=1)
    return out

if __name__ == '__main__':
    shots.fetch()
    edit.edl()
    sheet()
    print(json.dumps(measure(), indent=1))
    if '--sheet' not in sys.argv:
        motion_test()                                            # the pick: B, Stillness Rent
        motion_test('A', name='motion-test-A.mp4')               # extra: the plain archive diptych, for comparison
