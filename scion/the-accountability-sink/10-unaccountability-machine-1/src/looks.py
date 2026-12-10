"""Film 10 · The Unaccountability Machine (1) · look test sheet + motion test.
Lead PAE:114 (architectural naivism) · support IOW:S093 (Perec building narrator), PAE:001 (Gilliam cut-out).
Regime: Confluence.  Apparatus: 6-storey cutaway maquette & marionettes.

usage:  python3 -I src/looks.py            (sheet + motion test + measurements)
        python3 -I src/looks.py --sheet    (sheet only)
Deterministic: no wall-clock, no unseeded randomness.  Archive clips are read from ../out/ (downloaded by
src/fetch.py)."""
import os, sys, json, math, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import genome as G

FILM = G.FILM
OUT = os.path.join(FILM, 'out'); LOOKS = os.path.join(FILM, 'looks')
os.makedirs(LOOKS, exist_ok=True)
W, Hh = 960, 540
FD = '/usr/share/fonts/truetype/dejavu/'
def font(sz, kind='DejaVuSans.ttf'):
    return ImageFont.truetype(FD + kind, sz)
F_SERIF = font(26, 'DejaVuSerif-Bold.ttf'); F_MONO = font(11, 'DejaVuSansMono.ttf'); F_MONO9 = font(9, 'DejaVuSansMono.ttf')
F_MONOB = font(10, 'DejaVuSansMono-Bold.ttf')

# exact token colours: used by nothing else in any look A frame (the measured invariant counts them)
COIN = (232, 188, 36); DROP = (36, 92, 204)

def stepped(t, hz):
    return math.floor(t * hz + 1e-9) / hz

# ============================================================ archive clips (real frames)
CLIPS = {  # id: (useful window in clip seconds, note)
    '87ac8277-47bf-5a18-9c72-7148a21245b7': (3.0, 6.4),
    '9b797003-74ac-5c25-8082-15031da58c04': (0.0, 4.9),
    '4104a81c-f689-5a3b-a55f-e42ded8c0289': (6.3, 10.6),
    '6ba0c937-c59d-5527-bc4b-28aba4fcbaca': (0.5, 9.5),
    'b3ef2f32-ea89-5744-8940-c804848c95e0': (0.2, 6.6),
    '2544cf7c-124a-5e97-ad03-8a62d15da386': (3.6, 9.9),
    '3d112400-72c3-58b8-a215-870905dcc49a': (0.0, 8.5),
    '134dc0c8-bbae-5dae-8a96-2b20232f3aaa': (0.0, 16.0),
}
SUB_SRC = ['87ac8277-47bf-5a18-9c72-7148a21245b7', '6ba0c937-c59d-5527-bc4b-28aba4fcbaca',
           '2544cf7c-124a-5e97-ad03-8a62d15da386', 'b3ef2f32-ea89-5744-8940-c804848c95e0',
           '4104a81c-f689-5a3b-a55f-e42ded8c0289', '9b797003-74ac-5c25-8082-15031da58c04']
STAGE = '3d112400-72c3-58b8-a215-870905dcc49a'; PUPPET = '134dc0c8-bbae-5dae-8a96-2b20232f3aaa'
TOWER = '2544cf7c-124a-5e97-ad03-8a62d15da386'; DRAIN = '4104a81c-f689-5a3b-a55f-e42ded8c0289'
YARD = '87ac8277-47bf-5a18-9c72-7148a21245b7'
_cache = {}
def clip(cid, fps=12, w=320, h=240):
    key = (cid, fps, w, h)
    if key not in _cache:
        a, b = CLIPS[cid]
        cmd = ['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', os.path.join(OUT, cid + '.mp4'),
               '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        raw = subprocess.run(cmd, capture_output=True, check=True).stdout
        _cache[key] = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return _cache[key]
def frame(cid, t, fps=12, w=320, h=240, phase=0.0):
    fr = clip(cid, fps, w, h); i = int((t + phase) * fps) % len(fr)
    return fr[i]
USED = {}  # shot id -> set of film times it appeared (ledger)
def use(cid, t):
    USED.setdefault(cid, set()).add(round(t, 2))

# ============================================================ shared overlay: Perec inscription cards
def inscription_cards(im, t, x0, y0, scale=1.0):
    """Three index cards for 'Here lies ...' x3.  Card i SLIDEs in at H[i]; a red X is struck 4 steps later.
    The name line is an empty slot: the inscription has no accountable subject (no name is ever written)."""
    d = ImageDraw.Draw(im)
    for i, h in enumerate(G.H):
        tq = stepped(t, 8)
        if tq < h:
            continue
        slide = min(1.0, (tq - h) / 0.375)
        cw, ch = int(196 * scale), int(116 * scale)
        x = int(x0 + i * 16 * scale + (1 - slide) * 300); y = int(y0 + i * 22 * scale)
        d.rectangle([x + 5, y + 5, x + cw + 5, y + ch + 5], fill=(60, 55, 50))
        d.rectangle([x, y, x + cw, y + ch], fill=(244, 238, 222), outline=(120, 110, 95))
        d.line([x + 4, y + int(22 * scale), x + cw - 4, y + int(22 * scale)], fill=(200, 60, 60), width=2)
        for k in range(4):
            yy = y + int((40 + 18 * k) * scale); d.line([x + 6, yy, x + cw - 6, yy], fill=(170, 190, 215))
        d.text((x + 6, y + 4), f'No. 36  ·  card {i + 1}/3', font=F_MONO9, fill=(90, 80, 70))
        d.text((x + int(12 * scale), y + int(28 * scale)), 'HERE LIES', font=font(int(20 * scale), 'DejaVuSerif-Bold.ttf'), fill=(40, 35, 30))
        nx, ny = x + int(12 * scale), y + int(62 * scale)
        for k in range(0, int(160 * scale), 8):
            d.line([nx + k, ny + int(20 * scale), nx + k + 4, ny + int(20 * scale)], fill=(60, 55, 50), width=1)
        if tq >= h + 0.5:
            d.line([x + 6, y + 6, x + cw - 6, y + ch - 6], fill=(196, 30, 30), width=max(3, int(5 * scale)))
            d.line([x + cw - 6, y + 6, x + 6, y + ch - 6], fill=(196, 30, 30), width=max(3, int(5 * scale)))

# ============================================================ LOOK A · MAQUETTE (PAE:114 primitives)
X0, RW, YT, SH = 236, 74, 132, 54       # building front: x0, room width, roof y, storey height
X1 = X0 + 6 * RW; GND = YT + 6 * SH; DX, DY = 40, 26
BAR = (X0 + 3 * RW + DX // 2, 50)          # marionette control bar (every string meets here: confluence)
CUP = (X0 + 40, YT - 34)
RISER_X = X0 - 24; STACK_X = X1 + DX + 16
SINK_BOX = (X0 + 150, GND + 14, X0 + 330, GND + 64)
SUB_COL = [(186, 92, 70), (92, 128, 160), (120, 150, 90), (196, 150, 170), (176, 140, 90), (130, 120, 170)]

def _pattern(duty, col, w, h, dim):
    """TILE: repeated texture id per duty (6 ids), colour per subsidiary. Unfiltered repetition."""
    a = np.zeros((h, w, 3), np.uint8); base = np.array(col, float) * dim; lite = np.clip(base * 1.25 + 30, 0, 255)
    a[:] = base
    yy, xx = np.mgrid[0:h, 0:w]
    m = [(xx // 5) % 2 == 0, ((xx % 8) < 2) & ((yy % 8) < 2), ((xx // 6 + yy // 6) % 2) == 0,
         ((xx + yy) // 4) % 2 == 0, ((xx % 10) == 0) | ((yy % 10) == 0), (yy // 4) % 3 == 0][duty]
    a[m] = lite
    return Image.fromarray(a)

def room_rect(r, c):
    return X0 + c * RW, YT + r * SH, X0 + (c + 1) * RW, YT + (r + 1) * SH

def coin_home(r, c):
    x0, y0, x1, y1 = room_rect(r, c); return (x0 + 6, y1 - 10)
def drop_home(r, c):
    x0, y0, x1, y1 = room_rect(r, c); return (x1 - 12, y0 + 6)
def pile(i, base, cols=7):
    return (base[0] + (i % cols) * 10, base[1] - (i // cols) * 9)
CUP_PILE = (CUP[0] + 34, YT - 12); SINK_PILE = (SINK_BOX[0] + 60, SINK_BOX[3] - 12)

def _lerp_path(pts, s):
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; tot = sum(L); d = s * tot
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if d <= l or l == 0:
            u = d / l if l else 0; return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        d -= l
    return pts[-1]

def token_positions(t):
    """Typed token state: 35 coins + 35 blame drops.  Conserved: always exactly 70, each in a room, in a
    pipe, in the cup pile or in the sink pile."""
    coins, drops = [], []
    tq = stepped(t, 8)
    for k, (r, c) in enumerate(G.TOUR[:35]):
        f = G.FLUSH[k]; s = max(0.0, min(1.0, (tq - f - 0.25) / 1.5))
        ch, dh = coin_home(r, c), drop_home(r, c)
        pk = pile(k, CUP_PILE); pd = pile(k, SINK_PILE)
        cp = [ch, (ch[0], ch[1] + 7), (RISER_X - 3, ch[1] + 7), (RISER_X - 3, YT - 64), (pk[0], YT - 64), pk]
        dp = [dh, (dh[0], dh[1] - 7), (STACK_X - 3, dh[1] - 7), (STACK_X - 3, GND + 6), (pd[0], GND + 6), pd]
        coins.append(_lerp_path(cp, s) if tq >= f + 0.25 else ch)
        drops.append(_lerp_path(dp, s) if tq >= f + 0.25 else dh)
    return coins, drops

def _poly_rot(cx, cy, w, h, ang, ox=0.0, oy=0.0):
    """Rigid rectangle (w x h) hinged at (cx,cy); the hinge sits at local (ox,oy) offset from the top-centre."""
    ca, sa = math.cos(ang), math.sin(ang); out = []
    for px, py in [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]:
        px -= ox; py -= oy
        out.append((cx + px * ca - py * sa, cy + px * sa + py * ca))
    return out

def marionette(d, foot, tq, k_state, slack, facing, col, shadow=True):
    """Primitive marionette: box torso, square head, 4 hinged limbs.  Feet are planted at `foot`; when the
    strings go slack the whole figure tips about the planted feet (scripted exception keeps contact)."""
    fx, fy = foot; L = 36.0
    beat = int(tq * 154.011 / 60 * 2) % 2   # two arm states, toggled on half-beats (stepped HINGE)
    arm = (0.5 if beat else -0.2) if not facing else -2.6
    tip = slack * 1.35                       # rotation about the feet, radians
    def P(x, y):  # local (x right, y up from feet) -> image, rotated about feet
        ca, sa = math.cos(tip), math.sin(tip)
        return (fx + x * ca + y * sa, fy - (y * ca - x * sa))
    parts = []
    hip = P(0, 14); sh_ = P(0, 27)
    parts.append(('leg', [P(-4, 0), P(-1, 0), P(-1, 14), P(-4, 14)]))
    parts.append(('leg', [P(1, 0), P(4, 0), P(4, 14), P(1, 14)]))
    parts.append(('torso', [P(-6, 13), P(6, 13), P(6, 28), P(-6, 28)]))
    parts.append(('head', [P(-5, 28), P(5, 28), P(5, 37), P(-5, 37)]))
    a_l = arm - slack * 0.9; a_r = -arm + slack * 0.9
    def armp(side, a):
        x0 = 6.5 * side; pts = []
        for px, py in [(-1.5, 0), (1.5, 0), (1.5, -12), (-1.5, -12)]:
            ca, sa = math.cos(a * side), math.sin(a * side)
            pts.append(P(x0 + px * ca - py * sa, 27 + px * sa + py * ca))
        return pts
    parts.append(('arm', armp(-1, a_l))); parts.append(('arm', armp(1, a_r)))
    if shadow:
        for nm, pts in parts:
            d.polygon([(x + 7, y - 2) for x, y in pts], fill=(0, 0, 0, 0) if False else (70, 66, 60))
    shade = {'leg': (60, 56, 52), 'torso': col, 'head': (226, 206, 170), 'arm': (200, 180, 150)}
    for nm, pts in parts:
        d.polygon(pts, fill=shade[nm], outline=(40, 36, 32))
    head = parts[3][1]; hc = (sum(p[0] for p in head) / 4, sum(p[1] for p in head) / 4)
    if facing:  # few-state face: STARE = two dots
        d.rectangle([hc[0] - 3, hc[1] - 1, hc[0] - 2, hc[1]], fill=(20, 20, 20)); d.rectangle([hc[0] + 2, hc[1] - 1, hc[0] + 3, hc[1]], fill=(20, 20, 20))
    hands = [parts[4][1][2], parts[5][1][2]]
    return [ (hc[0], head[2][1]) ] + hands

TREE = None
def _tree(d, x, y):
    d.rectangle([x - 3, y - 18, x + 3, y], fill=(110, 80, 50)); d.polygon([(x - 18, y - 16), (x + 18, y - 16), (x, y - 70)], fill=(70, 120, 70), outline=(50, 90, 50))

def render_A(t, log=None):
    tq = stepped(t, 8); k = G.state(tq)
    slack = 0.0 if tq < G.P else min(1.0, (tq - G.P) / 0.375)   # 3 stepped updates
    im = Image.new('RGB', (W, Hh), (214, 226, 232)); d = ImageDraw.Draw(im)
    # ground (TILE grass), earth poché, plainly repeated trees (MULTIPLY)
    d.rectangle([0, GND, W, Hh], fill=(150, 170, 110))
    for x in range(0, W, 12):
        for y in range(GND + 2, Hh, 10):
            d.line([x + (y // 10) % 2 * 6, y, x + 3 + (y // 10) % 2 * 6, y - 4], fill=(120, 145, 90))
    d.rectangle([X0 - 50, GND, X1 + DX + 40, Hh], fill=(120, 96, 72))
    for x in range(X0 - 50, X1 + DX + 40, 9):
        d.line([x, GND, x - 20, Hh], fill=(104, 82, 62))
    for x in (40, 110, 180, 790, 860, 930):
        _tree(d, x, GND + 2)
    # basement: the one sink every pipe meets (confluence point #1)
    d.rectangle([X0 - 10, GND + 4, X1 + DX + 30, Hh - 6], fill=(196, 190, 176), outline=(60, 56, 50))
    sx0, sy0, sx1, sy1 = SINK_BOX
    d.rectangle([sx0, sy0, sx1, sy1], fill=(230, 232, 236), outline=(60, 60, 70), width=2)
    d.ellipse([sx0 + 70, sy1 - 8, sx0 + 84, sy1 - 2], fill=(50, 50, 60))
    # building side face + roof top (EXTRUDE)
    d.polygon([(X1, YT), (X1 + DX, YT - DY), (X1 + DX, GND - DY), (X1, GND)], fill=(150, 110, 90), outline=(60, 50, 40))
    for y in range(YT, GND, 6):
        d.line([X1, y + 4, X1 + DX, y + 4 - DY], fill=(130, 95, 78))
    d.polygon([(X0, YT), (X1, YT), (X1 + DX, YT - DY), (X0 + DX, YT - DY)], fill=(176, 172, 160), outline=(60, 56, 50))
    # pipes (TILE of one pipe primitive): cash riser left, blame stack right
    d.rectangle([RISER_X - 7, YT - 68, RISER_X + 1, GND], fill=(168, 150, 110), outline=(90, 80, 60))
    d.rectangle([RISER_X - 7, YT - 68, CUP_PILE[0] + 64, YT - 60], fill=(168, 150, 110), outline=(90, 80, 60))
    d.rectangle([STACK_X - 7, YT - DY, STACK_X + 1, GND + 10], fill=(140, 146, 150), outline=(70, 74, 80))
    d.rectangle([sx0 + 50, GND + 2, STACK_X + 1, GND + 10], fill=(140, 146, 150), outline=(70, 74, 80))
    # rooms (cutaway, front wall removed)
    foot_log = []; strings = []
    for r in range(6):
        for c in range(6):
            x0, y0, x1, y1 = room_rect(r, c); a, b = G.PAIRS[(r, c)]
            office = (r, c) == G.OFFICE
            visited = (r, c) in G.TOUR[:k]
            dim = 0.55 if visited else 1.0
            if office:
                d.rectangle([x0 + DX // 2, y0 - DY // 2, x1 + DX // 2, y1 - DY // 2], fill=(52, 48, 46))
            else:
                im.paste(_pattern(b, SUB_COL[a], RW, SH, dim), (x0 + DX // 2, y0 - DY // 2))
            d.polygon([(x0, y1), (x1, y1), (x1 + DX // 2, y1 - DY // 2), (x0 + DX // 2, y1 - DY // 2)], fill=(188, 170, 140) if not office else (70, 64, 60))
            d.polygon([(x0, y0), (x0 + DX // 2, y0 - DY // 2), (x0 + DX // 2, y1 - DY // 2), (x0, y1)], fill=(206, 196, 178) if not visited else (150, 142, 130))
    for r in range(7):   # slabs (section poché), seams left uncorrected
        y = YT + r * SH; d.rectangle([X0, y - 3, X1, y + 2], fill=(110, 106, 100))
    for c in range(7):
        x = X0 + c * RW; d.rectangle([x - 2, YT, x + 1, GND], fill=(110, 106, 100))
    # the office: door shut.  Its hinge invariant is ZERO rotation for the whole film (the gate that stays closed)
    ox0, oy0, ox1, oy1 = room_rect(*G.OFFICE)
    door = [(ox0 + 22, oy1 - 4), (ox0 + 48, oy1 - 4), (ox0 + 48, oy0 + 8), (ox0 + 22, oy0 + 8)]
    d.polygon(door, fill=(120, 72, 40), outline=(30, 20, 10)); d.ellipse([ox0 + 42, oy0 + 28, ox0 + 46, oy0 + 32], fill=COIN[::-1])
    if log is not None:
        log.setdefault('door_rotation', []).append(0.0)
    # marionettes, one per narrated room
    cur = G.TOUR[k - 1] if 0 < k <= 35 else None
    for r in range(6):
        for c in range(6):
            if (r, c) == G.OFFICE:
                continue
            x0, y0, x1, y1 = room_rect(r, c)
            foot = (x0 + RW // 2 + 6, y1 - 7)
            f_idx = G.TOUR.index((r, c)); stare = (cur == (r, c) and tq - G.FLUSH[f_idx] < 2.0) or (G.H[2] <= tq < G.P)   # frontal witness
            pts = marionette(d, foot, tq, k, slack, stare, SUB_COL[G.PAIRS[(r, c)][0]])
            foot_log.append(foot); strings.extend(pts)
    if log is not None:
        log.setdefault('feet', []).append(foot_log)
    # strings: every one meets the single control bar on the roof (confluence point #2)
    bx, by = BAR
    d.rectangle([bx - 70, by - 4, bx + 70, by + 3], fill=(130, 90, 50), outline=(60, 40, 20))
    d.rectangle([bx - 3, by - 30, bx + 3, by + 3], fill=(130, 90, 50), outline=(60, 40, 20))
    for i, (px, py) in enumerate(strings):
        ax = bx - 66 + (i * 7) % 133
        if slack <= 0:
            d.line([ax, by + 3, px, py], fill=(96, 88, 80))
        else:
            sag = slack * (40 + (i % 7) * 6); pts = []
            for u in np.linspace(0, 1, 9):
                pts.append((ax + (px - ax) * u, by + 3 + (py - by - 3) * u + sag * 4 * u * (1 - u) + slack * 30 * u))
            d.line(pts, fill=(96, 88, 80))
    # the cup (rooftop): every cash riser ends here
    cx, cy = CUP
    d.polygon([(cx - 14, cy - 14), (cx + 14, cy - 14), (cx + 8, cy + 4), (cx - 8, cy + 4)], fill=(200, 160, 40), outline=(90, 70, 20))
    d.rectangle([cx - 2, cy + 4, cx + 2, cy + 12], fill=(200, 160, 40)); d.rectangle([cx - 10, cy + 12, cx + 10, cy + 16], fill=(200, 160, 40), outline=(90, 70, 20))
    # Gilliam cut-out boot (PAE:001 swap-in): stomps the room being flushed for 0.5 s
    # ...and on each "Here lies" it stomps the office: the door does not move (ESCALATE against a HOLD)
    for f, (r, c) in list(zip(G.FLUSH, G.TOUR[:35])) + [(h, G.OFFICE) for h in G.H]:
        if f - 0.25 <= tq < f + 0.375:
            x0, y0, x1, y1 = room_rect(r, c); u = 0 if tq >= f else (f - tq) / 0.25
            bx0 = x0 + 10; by1 = y0 + 10 - int(u * 120)
            boot = [(bx0, by1 - 70), (bx0 + 26, by1 - 70), (bx0 + 26, by1 - 18), (bx0 + 58, by1 - 12), (bx0 + 60, by1), (bx0 - 2, by1)]
            d.polygon([(x + 3, y + 3) for x, y in boot], fill=(60, 50, 40))
            d.polygon(boot, fill=(236, 230, 214), outline=(250, 250, 245), width=3)
            for j in range(0, 60, 4):
                d.line([bx0 + 2, by1 - 68 + j, bx0 + 24, by1 - 60 + j], fill=(80, 70, 60))
    # inscription cards (S093 card index) over the sky at the office corner
    inscription_cards(im, t, 752, 16, 0.85)
    # tokens last: exact colours, 6x6 squares, never overlapping (conserved count is measured)
    coins, drops = token_positions(t)
    for (x, y) in coins:
        d.rectangle([int(x), int(y), int(x) + 5, int(y) + 5], fill=COIN)
    for (x, y) in drops:
        d.rectangle([int(x), int(y), int(x) + 5, int(y) + 5], fill=DROP)
    return im

# ============================================================ LOOK B · THE 36 OFFICERS (S093 card index)
CW, CH = 116, 70; GX, GY = 24, 40
def _matte(shape, w, h):
    m = Image.new('L', (w, h), 0); d = ImageDraw.Draw(m)
    if shape == 0: d.rectangle([0, 0, w - 1, h - 1], fill=255)                                     # window
    elif shape == 1: d.rectangle([w // 4, 4, 3 * w // 4, h - 1], fill=255)                          # door
    elif shape == 2: d.rectangle([4, h // 3, w - 5, h - 1], fill=255); d.ellipse([4, 0, w - 5, 2 * h // 3], fill=255)  # arch
    elif shape == 3: d.ellipse([w // 2 - h // 2, 0, w // 2 + h // 2, h - 1], fill=255)              # drain
    elif shape == 4: d.ellipse([w // 2 - 12, 2, w // 2 + 12, 26], fill=255); d.polygon([(w // 2 - 8, 20), (w // 2 + 8, 20), (w // 2 + 16, h - 1), (w // 2 - 16, h - 1)], fill=255)  # keyhole
    else: d.rectangle([0, h // 2 - 6, w - 1, h // 2 + 6], fill=255)                               # letter slot
    return m
MATTES = [_matte(s, 92, 44) for s in range(6)]
CARD_BACK = Image.new('RGB', (CW - 1, CH - 1), (120, 112, 100))
_cbd = ImageDraw.Draw(CARD_BACK)
for _j in range(-CH, CW, 7):
    _cbd.line([_j, CH, _j + CH, 0], fill=(106, 98, 88))

def render_B(t):
    tq = stepped(t, 8); k = G.state(tq); conf = tq >= G.P
    im = Image.new('RGB', (W, Hh), (54, 50, 46)); d = ImageDraw.Draw(im)
    centers = {}
    for r in range(6):
        for c in range(6):
            x = GX + c * (CW + 6); y = GY + r * (CH + 6); centers[(r, c)] = (x + CW // 2, y + CH // 2)
            a, b = G.PAIRS[(r, c)]; office = (r, c) == G.OFFICE
            ch_no = G.TOUR.index((r, c)) + 1
            visited = (r, c) in G.TOUR[:k]
            lift = 4 if (k and G.TOUR[k - 1] == (r, c)) else 0
            if not visited and not conf:
                d.rectangle([x, y, x + CW, y + CH], fill=(120, 112, 100), outline=(80, 74, 66))
                im.paste(CARD_BACK, (x + 1, y + 1))
                d.text((x + 4, y + 2), f'{r * 6 + c + 1:02d}', font=F_MONO9, fill=(70, 66, 60))
                continue
            y -= lift
            d.rectangle([x + 3, y + 3, x + CW + 3, y + CH + 3], fill=(30, 28, 26))
            d.rectangle([x, y, x + CW, y + CH], fill=(240, 234, 216), outline=(120, 110, 95))
            d.line([x + 2, y + 12, x + CW - 2, y + 12], fill=(200, 60, 60))
            d.text((x + 3, y + 1), f'{r * 6 + c + 1:02d} ch.{ch_no if ch_no < 36 else "--"}', font=F_MONO9, fill=(80, 70, 60))
            d.text((x + 3, y + CH - 11), f'{G.SUBS[a]}x{G.DUTY[b]}', font=F_MONO9, fill=(60, 50, 40))
            src = STAGE if conf else SUB_SRC[a]
            fr = frame(src, tq, phase=(r * 6 + c) * 0.37); use(src, round(tq, 2))
            if src == STAGE:
                fr = fr[0:170]
            win = Image.fromarray(fr).resize((92, 44)); mk = MATTES[b] if not conf else MATTES[0]
            if office and not conf:
                win = Image.new('RGB', (92, 44), (20, 18, 16))
            im.paste(win, (x + 12, y + 13), mk)
            if (r, c) in G.DUPS:
                d.rectangle([x + CW - 22, y + 1, x + CW - 2, y + 11], fill=(196, 30, 30)); d.text((x + CW - 20, y + 1), 'x2', font=F_MONOB, fill=(255, 255, 255))
    # the knight's thread: the traversal step that organises revelation
    pts = [centers[p] for p in G.TOUR[:max(1, k)]]
    if len(pts) > 1:
        d.line(pts, fill=(200, 30, 30), width=2)
    for p in pts:
        d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(200, 30, 30))
    # exception ledger: the sink column (the two pairs no subsidiary holds; Tarry 1901 says some must exist)
    lx = GX + 6 * (CW + 6) + 14
    d.rectangle([lx, GY, W - 14, GY + 6 * (CH + 6) - 6], fill=(36, 34, 32), outline=(90, 84, 76))
    d.text((lx + 8, GY + 6), 'EXCEPTION LEDGER', font=F_MONOB, fill=(230, 220, 200))
    d.text((lx + 8, GY + 20), f'pairs assigned {G.DISTINCT}/36', font=F_MONO9, fill=(200, 190, 170))
    d.text((lx + 8, GY + 32), f'rooms doubled  {len(G.DUPS)}', font=F_MONO9, fill=(200, 190, 170))
    for i, (a, b) in enumerate(G.MISSING):
        yy = GY + 56 + i * 82
        d.rectangle([lx + 8, yy, W - 22, yy + 70], fill=(240, 234, 216), outline=(120, 110, 95))
        d.text((lx + 14, yy + 4), 'NOBODY HOLDS', font=F_MONOB, fill=(160, 30, 30))
        d.text((lx + 14, yy + 22), G.SUBS[a], font=font(14, 'DejaVuSansMono-Bold.ttf'), fill=(40, 35, 30))
        d.text((lx + 14, yy + 42), 'x ' + G.DUTY[b], font=font(14, 'DejaVuSansMono-Bold.ttf'), fill=(40, 35, 30))
    # the drain: the ledger empties into it
    dx_, dy_ = (lx + W - 14) // 2, GY + 6 * (CH + 6) - 60
    dr = Image.fromarray(frame(DRAIN, tq)).resize((120, 90)); m = Image.new('L', (120, 90), 0); ImageDraw.Draw(m).ellipse([10, 5, 110, 85], fill=255)
    im.paste(dr, (dx_ - 60, dy_ - 40), m); use(DRAIN, round(tq, 2))
    inscription_cards(im, t, GX + 5 * (CW + 6) - 150, GY + 10, 0.9)
    return im

# ============================================================ LOOK C · GILLIAM ARCHIVAL CUT-OUT (PAE:001)
_rng = np.random.default_rng(10)
PAPER = np.clip(np.array([214, 200, 168], float) + _rng.normal(0, 7, (Hh, W, 1)), 0, 255).astype(np.uint8)

def _cutout(im, src_img, box, matte=None, border=4):
    """Paste a source crop as a paper cut-out: white paper edge + hard drop shadow (intentional boundaries)."""
    x, y = box[:2]; w, h = src_img.size
    if matte is None:
        matte = Image.new('L', (w, h), 255)
    edge = matte.filter(ImageFilter.MaxFilter(2 * border + 1))
    sh = Image.new('RGB', (w, h), (40, 34, 28))
    im.paste(sh, (x + 6, y + 6), edge); im.paste(Image.new('RGB', (w, h), (246, 242, 230)), (x, y), edge)
    im.paste(src_img, (x, y), matte)

def _engraved_foot(d, x, y, s=1.0):
    """Code-engraved foot (hatched line art), Gilliam-scaled; NOT a found illustration (honest)."""
    outline = [(x, y), (x + 70 * s, y), (x + 76 * s, y - 60 * s), (x + 150 * s, y - 40 * s), (x + 200 * s, y - 20 * s),
               (x + 204 * s, y + 18 * s), (x - 6 * s, y + 18 * s)]
    leg = [(x + 4 * s, y - 300 * s), (x + 74 * s, y - 300 * s), (x + 76 * s, y - 40 * s), (x + 4 * s, y)]
    for poly in (leg, outline):
        d.polygon([(px + 6, py + 6) for px, py in poly], fill=(40, 34, 28))
        d.polygon(poly, fill=(238, 226, 200), outline=(30, 24, 20), width=2)
    for j in range(0, int(300 * s), 5):
        d.line([x + 8 * s, y - 296 * s + j, x + 40 * s, y - 290 * s + j], fill=(70, 60, 50))
    for j in range(0, int(190 * s), 6):
        d.line([x + 10 * s + j, y + 14 * s, x + 4 * s + j, y - 4 * s], fill=(90, 80, 70))
    for i in range(5):
        d.arc([x + (150 + i * 10) * s, y - 4 * s, x + (162 + i * 10) * s, y + 14 * s], 180, 360, fill=(30, 24, 20), width=2)

_PP = None
def _puppet_parts():
    global _PP
    if _PP is None:
        import scipy.ndimage as ndi
        pf = np.ascontiguousarray(frame(PUPPET, 5.0)[:, 80:280])
        m0 = ndi.binary_opening(pf.astype(int).max(2) > 48, iterations=1)
        lab, nl = ndi.label(m0); sizes = ndi.sum(m0, lab, range(1, nl + 1))
        m0 = ndi.binary_fill_holes(lab == (1 + int(np.argmax(sizes))))
        img = Image.fromarray(pf).resize((300, 360)); mk = Image.fromarray((m0 * 255).astype(np.uint8)).resize((300, 360))
        _PP = (img.crop((0, 0, 300, 170)), img.crop((0, 160, 300, 360)), mk.crop((0, 0, 300, 170)), mk.crop((0, 160, 300, 360)))
    return _PP

def render_C(t):
    tq = stepped(t, 12); k = G.state(tq)
    im = Image.fromarray(PAPER.copy()); d = ImageDraw.Draw(im)
    if tq >= G.P:  # the 1939 puppet stage drops in as the backdrop of the whole building (SLIDE, 4 steps)
        u = min(1.0, (tq - G.P) / 0.333)
        st = Image.fromarray(frame(STAGE, tq)[0:175]).resize((W - 80, 420)); use(STAGE, round(tq, 2))
        _cutout(im, st, (40, int(-420 + u * 440)))
    # squash on every flush: the foot lands on the roof
    squash = 0.0
    for f in G.FLUSH:
        if f <= tq < f + 0.25:
            squash = 0.10
        elif f + 0.25 <= tq < f + 0.42:
            squash = -0.03
    # the tower: real 1960 shake-table storey model (floors numbered), cut out
    tw = Image.fromarray(frame(TOWER, tq, fps=12, w=480, h=360)[0:360, 120:380]); use(TOWER, round(tq, 2))
    th = int(300 * (1 - squash)); tw = tw.resize((200, th))
    tx, ty = 365, 470 - th
    _cutout(im, tw, (tx, ty))
    # cash riser: a real freight yard strip turned on end, climbing (Gilliam: trains go up)
    yard = Image.fromarray(frame(YARD, tq)[70:220, 0:250]).rotate(90, expand=True).resize((84, 236)); use(YARD, round(tq, 2))
    off = int((tq * 40) % 236)
    strip = Image.new('RGB', (84, 236)); strip.paste(yard, (0, -off)); strip.paste(yard, (0, 236 - off))
    _cutout(im, strip, (250, 226))
    # rooftop cup (drawn), the riser feeds it
    d.polygon([(250, 150), (330, 150), (312, 200), (268, 200)], fill=(206, 166, 50), outline=(60, 40, 10), width=2)
    for j in range(252, 330, 5): d.line([j, 152, j - 8, 196], fill=(150, 116, 30))
    d.rectangle([284, 200, 296, 222], fill=(206, 166, 50), outline=(60, 40, 10))
    # basement sink: the real drain, an elliptic matte under the building
    dr = Image.fromarray(frame(DRAIN, tq)).resize((300, 120)); m = Image.new('L', (300, 120), 0); ImageDraw.Draw(m).ellipse([0, 0, 299, 119], fill=255)
    _cutout(im, dr, (330, 430), m); use(DRAIN, round(tq, 2))
    # marionette: a real 1939 costumed marionette, luminance-matted, hung from a drawn control bar
    # marionette: ONE real frame of a 1939 costumed marionette (clip 5.0 s), luminance-matted once and cut into
    # two cards on a hip pivot (PAE:001 pivot/card joint).  It dances on half-beats; at P the strings go slack.
    up, lo, umk, lmk = _puppet_parts(); use(PUPPET, 5.0)
    slack = 0.0 if tq < G.P else min(1.0, (tq - G.P) / 0.333)
    beat = int(tq * 154.011 / 60 * 2) % 2
    hipx, hipy = 700, 330                       # hip pivot on the page
    sway = (6 if beat else -6) * (1 - slack) + 75 * slack
    fall = 0 if slack <= 0 else 70 * slack      # lower card tips about the planted feet
    lo_r = lo.rotate(-fall, center=(lo.width // 2, lo.height - 2), expand=False); lmk_r = lmk.rotate(-fall, center=(lo.width // 2, lo.height - 2))
    _cutout(im, lo_r, (hipx - lo.width // 2, hipy - 6), lmk_r, border=3)
    ux, uy = hipx - up.width // 2 + int(math.sin(math.radians(fall)) * 60 * slack), hipy - up.height + 6 + int(40 * slack)
    up_r = up.rotate(-sway, center=(up.width // 2, up.height - 4), expand=False); umk_r = umk.rotate(-sway, center=(up.width // 2, up.height - 4))
    _cutout(im, up_r, (ux, uy), umk_r, border=3)
    px, py = hipx - 110, hipy - up.height
    bx, by = 720, 40
    d.rectangle([bx - 60, by, bx + 60, by + 8], fill=(120, 80, 40), outline=(40, 24, 10))
    for i, (sx, sy) in enumerate([(px + 80, py + 70), (px + 200, py + 70), (px + 140, py + 10), (tx + 40, ty + 4), (tx + 190, ty + 4)]):
        ax = bx - 55 + i * 27
        if slack <= 0 or i >= 3:
            d.line([ax, by + 8, sx, sy], fill=(40, 34, 28))
        else:
            d.line([(ax + (sx - ax) * u, by + 8 + (sy - by - 8) * u + slack * 140 * u * (1 - u) * 4) for u in np.linspace(0, 1, 9)], fill=(40, 34, 28))
    # the Gilliam foot stomps on each "this a sink" flush
    # idle it HOLDs hovering over the roof (a declared threat), drops in 3 steps on the flush
    lift = 70
    for f in G.FLUSH:
        if f - 0.25 <= tq < f + 0.42:
            lift = 0 if tq >= f else int((f - tq) / 0.25 * 70)
    _engraved_foot(d, tx - 4, ty - 16 - lift, 0.8)
    # chapter counter as a diegetic enamel floor-plate
    d.rectangle([40, 470, 200, 520], fill=(30, 40, 70), outline=(230, 220, 200), width=3)
    d.text((52, 478), f'ROOM {min(k, 35):02d}/36', font=font(18, 'DejaVuSansMono-Bold.ttf'), fill=(240, 230, 210))
    inscription_cards(im, t, 40, 40, 1.0)
    return im

LOOKS_DEF = [
    ('A', 'MAQUETTE', render_A, 'EXTRUDE+TILE+HINGE (PAE:114); knight-tour order (S093)', 'PAE:114 STARE/HOLD + S093 tour'),
    ('B', 'THE 36 OFFICERS', render_B, 'constraint list + exception ledger (IOW:S093)', 'S093 ledger'),
    ('C', 'GILLIAM ARCHIVE CUT-OUT', render_C, 'cut-out + pivot + substitution (PAE:001)', 'PAE:001 foot/swap'),
]
PRIM = {  # what each cell demonstrates
    ('A', 0): 'TILE + HINGE: room wallpaper = (sub,duty) texture id; tour lights rooms',
    ('A', 1): 'confluence: 70 conserved tokens, cash up riser / blame down stack',
    ('A', 2): 'HOLD: office door 0 deg; 3 cards crossed; strings SNAP slack',
    ('B', 0): 'traversal step: knight thread organises revelation, not chronology',
    ('B', 1): 'exception ledger: 34/36 pairs; 2 duties held by nobody',
    ('B', 2): 'confluence of sources: all 35 windows -> one 1939 puppet stage',
    ('C', 0): 'substitution: freight yard strip turned into a vertical cash riser',
    ('C', 1): 'HOLD: engraved foot hovers over the real 1960 storey model',
    ('C', 2): 'emerge: puppet stage drops behind tower; marionette goes slack',
}

def count_tokens(im):
    a = np.asarray(im)
    out = {}
    for nm, col in (('coin', COIN), ('drop', DROP)):
        m = np.all(a == np.array(col, np.uint8), axis=2)
        # connected components (4-neighbour) by a small union-find over runs
        lab = np.zeros(m.shape, np.int32); n = 0; parent = [0]
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            up = lab[y - 1, x] if y else 0; lf = lab[y, x - 1] if x else 0
            if up and lf:
                ru, rl = find(up), find(lf); lab[y, x] = min(ru, rl)
                if ru != rl: parent[max(ru, rl)] = min(ru, rl)
            elif up or lf:
                lab[y, x] = up or lf
            else:
                n += 1; parent.append(n); lab[y, x] = n
        out[nm] = len({find(i) for i in range(1, n + 1)})
    return out

def wrap(s, n):
    words = s.split(); lines = ['']
    for w_ in words:
        if len(lines[-1]) + len(w_) + 1 > n: lines.append(w_)
        else: lines[-1] = (lines[-1] + ' ' + w_).strip()
    return lines

def sheet():
    cw, ch = 480, 270; lab = 58; left = 170; top = 64
    S = Image.new('RGB', (left + 3 * (cw + 8), top + 3 * (ch + lab + 10)), (16, 15, 14)); d = ImageDraw.Draw(S)
    d.text((12, 10), 'THE ACCOUNTABILITY SINK · 10 · The Unaccountability Machine (1) · look test sheet', font=font(18, 'DejaVuSans-Bold.ttf'), fill=(236, 220, 190))
    d.text((12, 36), 'lead PAE:114 Niu Lai naivism · support IOW:S093 Perec building narrator, PAE:001 Gilliam cut-out · regime CONFLUENCE · every cell rendered by src/looks.py at the cue time', font=F_MONO, fill=(180, 170, 150))
    meas = {}
    for li, (L, name, fn, prim, _) in enumerate(LOOKS_DEF):
        y = top + li * (ch + lab + 10)
        d.text((10, y + 4), f'LOOK {L}', font=font(20, 'DejaVuSans-Bold.ttf'), fill=(236, 200, 120))
        for j, ln in enumerate(wrap(name, 16)):
            d.text((10, y + 32 + j * 18), ln, font=font(14, 'DejaVuSans-Bold.ttf'), fill=(236, 220, 190))
        for j, ln in enumerate(wrap(prim, 22)):
            d.text((10, y + 80 + j * 14), ln, font=F_MONO, fill=(170, 160, 140))
        for mi, (t, lyr, off) in enumerate(G.MOMENTS):
            x = left + mi * (cw + 8)
            img = fn(t + off)
            if L == 'A':
                meas[f'{t + off:.2f}'] = count_tokens(img)
            S.paste(img.resize((cw, ch), Image.LANCZOS), (x, y))
            tag = f'{L}·{name}  cue {t:.2f}s' + (f' (+{off:.2f})' if off else '') + ('  DEFINING' if mi == 2 else '')
            d.text((x, y + ch + 3), tag, font=F_MONOB, fill=(236, 200, 120))
            d.text((x, y + ch + 17), ('"' + lyr + '"')[:78], font=F_MONO, fill=(220, 210, 190))
            d.text((x, y + ch + 31), PRIM[(L, mi)][:78], font=F_MONO, fill=(150, 170, 190))
    S.save(os.path.join(LOOKS, 'test-sheet.jpg'), quality=90)
    return meas

def _render_frames(args):
    i0, i1, t0, fps, path = args
    log = {}
    counts = []
    for i in range(i0, i1):
        im = render_A(t0 + i / fps, log)
        counts.append(count_tokens(im))
        im.save(f'{path}/{i:05d}.png')
    return counts, log

def motion(t0=214.4, dur=12.0, fps=24):
    import multiprocessing as mp
    tmp = os.path.join(OUT, 'frames'); os.makedirs(tmp, exist_ok=True)
    n = int(dur * fps); half = n // 2
    with mp.Pool(2) as pool:
        res = pool.map(_render_frames, [(0, half, t0, fps, tmp), (half, n, t0, fps, tmp)])
    counts = res[0][0] + res[1][0]
    feet = res[0][1]['feet'] + res[1][1]['feet']; door = res[0][1]['door_rotation'] + res[1][1]['door_rotation']
    f0 = np.array(feet[0]); dev = max(float(np.abs(np.array(f) - f0).max()) for f in feet)
    outp = os.path.join(LOOKS, 'motion-test.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', f'{tmp}/%05d.png',
                    '-ss', str(t0), '-t', str(dur), '-i', os.path.join(G.ROOT, '.masters', '10.ogg'),
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', outp], check=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    return {'t0': t0, 'dur': dur, 'fps': fps, 'frames': n, 'token_counts_every_frame': counts,
            'foot_max_deviation_px': dev, 'body_length_px': 36, 'door_rotation_max_deg': max(door)}

if __name__ == '__main__':
    report = {'tour': G.TOUR, 'tour_legal': G.tour_legal(G.TOUR), 'office': G.OFFICE,
              'latin_A': G.LS_A, 'latin_B': G.LS_B, 'distinct_pairs': G.DISTINCT, 'dup_rooms': G.DUPS,
              'missing_pairs': [(G.SUBS[a], G.DUTY[b]) for a, b in G.MISSING], 'flush_times': G.FLUSH,
              'here_lies': G.H, 'puppet_show': G.P}
    report['sheet_token_counts'] = sheet()
    if '--sheet' not in sys.argv:
        report['motion'] = motion()
        sweep = [count_tokens(render_A(i / 2)) for i in range(int(G.BG['duration_s'] * 2))]
        report['film_sweep_2hz'] = {'frames': len(sweep), 'violations': [i / 2 for i, c in enumerate(sweep) if c != {'coin': 35, 'drop': 35}]}
        print('film sweep', report['film_sweep_2hz'])
    report['archive_used'] = {k: sorted(v)[:3] + ['...'] if len(v) > 3 else sorted(v) for k, v in USED.items()}
    json.dump(report, open(os.path.join(LOOKS, 'measurements.json'), 'w'), indent=1, default=str)
    print(json.dumps({k: report[k] for k in ('tour_legal', 'distinct_pairs', 'sheet_token_counts')}, default=str))
    if 'motion' in report:
        m = report['motion']; print('motion counts set', {json.dumps(c) for c in m['token_counts_every_frame']}, 'foot dev', m['foot_max_deviation_px'], 'door', m['door_rotation_max_deg'])
