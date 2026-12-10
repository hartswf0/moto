"""Film 11 "The Oracle's Empty Plate": look test sheet + motion test.

Run from anywhere:  python3 -I src/looks.py          (sheet + motion test)
                    python3 -I src/looks.py --sheet  (sheet only)
Deterministic: every random draw is seeded; every time comes from ../cues.json
and ../src/beatgrids.json; every archive pixel comes from a downloaded shot in out/.
"""
import hashlib, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)                      # 11-empty-plate/
ROOT = os.path.dirname(FILM)                      # the-accountability-sink/
OUT, LOOKS = os.path.join(FILM, 'out'), os.path.join(FILM, 'looks')
os.makedirs(LOOKS, exist_ok=True)

CUES = json.load(open(os.path.join(ROOT, 'cues.json')))['11']['lines']
GRID = json.load(open(os.path.join(ROOT, 'src', 'beatgrids.json')))['11']['grid']
SHOTS = json.load(open(os.path.join(HERE, 'ledger_shots.json')))
T0B, PER = GRID['t0'], GRID['period_s']           # 0.1366 s, 0.40007 s
PAIR = 2 * PER                                    # one beat-pair = one transfer slot


def cue(prefix):
    for l in CUES:
        if l.get('timed') and l['text'].startswith(prefix):
            return l['t0'], l['t1'], l['text']
    raise KeyError(prefix)


STAKE = cue('Everybody relax, this a stake')       # 60.44
CHEF = cue('The chef prepared')                    # 69.98
FARM = cue('The farmer raised')                    # 67.00
ALL = cue('Everybody had a hand')                  # 73.14
PLATE = cue('Somehow, the richest man')            # 76.24  defining passage
MOMENTS = [STAKE, CHEF, PLATE]


def pair_ceil(t):
    """First beat-pair boundary at or after t (beat grid from beatgrids.json)."""
    k = math.ceil((t - T0B) / PAIR - 1e-9)
    return T0B + k * PAIR


# ---------------------------------------------------------------- fonts / util
FD = '/usr/share/fonts/truetype/dejavu/'
def font(sz, mono=False, bold=False):
    n = 'DejaVuSansMono' if mono else 'DejaVuSans'
    if bold: n += '-Bold'
    return ImageFont.truetype(FD + n + '.ttf', sz)


def frame(sid8, t):
    """Real frame from a downloaded archive shot (320x240 RGB uint8)."""
    p = os.path.join(OUT, sid8 + '.mp4')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', p, '-frames:v', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    w, h = (1920, 1080) if sid8 == 'e8e1c40a' else (320, 240)
    return np.frombuffer(raw, np.uint8)[:w * h * 3].reshape(h, w, 3).copy()


def rs(a, w, h):
    return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC))


PAPER = np.array([236, 228, 208], np.uint8)
RNG = lambda s: np.random.default_rng(s)


def counter(w, h, seed=11, base=(38, 34, 31)):
    """Code-drawn worn counter top (wood grain from seeded noise)."""
    r = RNG(seed)
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    g = np.sin(2 * np.pi * (y * 9 + 0.15 * np.sin(x * 7 + y * 3))) * 0.5 + 0.5
    n = r.normal(0, 1, (h // 4 + 1, w // 4 + 1))
    n = np.asarray(Image.fromarray(((n - n.min()) / (np.ptp(n)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)) / 255.
    v = 0.75 + 0.18 * g + 0.15 * n
    return np.clip(np.array(base)[None, None, :] * v[..., None], 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- hands (emblems, never likenesses)
SLEEVES = {'farmer': ((58, 76, 112), (200, 160, 120)),   # denim, bare wrist
           'butcher': ((226, 222, 214), (205, 160, 125)),
           'chef': ((246, 246, 240), (200, 150, 118)),
           'owner': ((28, 30, 40), (250, 250, 250))}       # dark suit, white cuff


def draw_hand(d, x, y, ang, s, who, grip=0.0, sleeve=260):
    """Flat Bressonian hand emblem. (x,y) = fingertip contact point; ang = reach direction (deg,
    0 = pointing right); grip 0 open .. 1 closed; sleeve length in px behind the wrist."""
    sl, skin = SLEEVES[who]
    if who == 'owner':
        cuff, skin = (250, 250, 250), (196, 150, 120)
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    def P(u, v):  # local (u along reach, v across) -> screen
        return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    poly = lambda pts: [P(u, v) for u, v in pts]
    # sleeve
    d.polygon(poly([(-70, -26), (-70 - sleeve, -34), (-70 - sleeve, 34), (-70, 26)]), fill=sl)
    if who == 'owner':
        d.polygon(poly([(-70, -25), (-86, -27), (-86, 27), (-70, 25)]), fill=(250, 250, 250))
        d.ellipse([P(-78, 10)[0] - 2.5 * s, P(-78, 10)[1] - 2.5 * s, P(-78, 10)[0] + 2.5 * s, P(-78, 10)[1] + 2.5 * s], fill=(200, 170, 80))
    # palm
    d.polygon(poly([(-70, -22), (-30, -26), (-8, -22), (-8, 22), (-30, 24), (-70, 20)]), fill=skin)
    # fingers: length shrinks with grip
    for i, (off, ln) in enumerate([(-15, 30), (-5, 34), (5, 32), (14, 26)]):
        L = ln * (1 - 0.55 * grip)
        w = 4.6
        d.polygon(poly([(-10, off - w), (-10 + L, off - w * 0.8), (-10 + L + 3, off), (-10 + L, off + w * 0.8), (-10, off + w)]), fill=skin)
    # thumb
    d.polygon(poly([(-40, -22), (-18, -34 + 8 * grip), (-10, -30 + 8 * grip), (-34, -16)]), fill=skin)
    # knuckle shading line
    d.line(poly([(-12, -18), (-12, 18)]), fill=tuple(int(c * 0.82) for c in skin), width=max(1, int(1.2 * s)))


def receipt_hash(prev, payload):
    return hashlib.sha256((prev + '|' + payload).encode()).hexdigest()[:6]


# ================================================================ LOOK D  (the pick)
# "Conservation Receipt": the dinner on the owner's plate is assembled, pixel for pixel,
# from the workers' archive shots. Each worker's insert drains to paper; the plate holds the
# exact multiset of their pixels; the owner contributes zero pixels. Reversible ledger.
WW, WH = 960, 720           # world; the pre-reveal view is world rows 0..539 (owner withheld)
PW, PH = 200, 150           # worker insert size
PANELS = [('farmer', '0c5e0923', 2.0, 80), ('butcher', '3cd1694d', 4.0, 380), ('chef', '3a4a1687', 3.0, 680)]
PY = 40
PCX, PCY, RX, RY = 480, 470, 190, 150
DINNER = ('cdf5aba3', 7.0)


class Conservation:
    def __init__(self):
        yy, xx = np.mgrid[0:WH, 0:WW]
        self.plate = ((xx - PCX) / RX) ** 2 + ((yy - PCY) / RY) ** 2 <= 1.0
        ty, tx = np.nonzero(self.plate)
        N = len(ty)                                 # target pixel count
        # target luminance structure: the steak, cropped and fitted to the plate's bbox
        dn = frame(*DINNER)[30:230, 10:300]
        dn = rs(dn, 2 * RX + 1, 2 * RY + 1).astype(np.float32)
        tl = dn[ty - (PCY - RY), tx - (PCX - RX)] @ np.array([.299, .587, .114])
        # sources: every pixel of the three worker inserts
        src_rgb, src_xy, src_who, self.panel_img = [], [], [], {}
        for k, (who, sid, t, x0) in enumerate(PANELS):
            im = rs(frame(sid, t), PW, PH)
            self.panel_img[who] = im
            py, px = np.mgrid[0:PH, 0:PW]
            src_rgb.append(im.reshape(-1, 3)); src_xy.append(np.stack([px.ravel() + x0, py.ravel() + PY], 1))
            src_who.append(np.full(PW * PH, k))
        src_rgb = np.concatenate(src_rgb); src_xy = np.concatenate(src_xy); src_who = np.concatenate(src_who)
        M = len(src_rgb)
        r = RNG(84)
        # the wage: M-N pixels never leave the inserts (split evenly, chosen at random)
        keep = np.zeros(M, bool)
        per = (M - N) // 3
        for k in range(3):
            idx = np.nonzero(src_who == k)[0]
            keep[r.choice(idx, per + (1 if k < (M - N) - 3 * per else 0), replace=False)] = True
        mv = np.nonzero(~keep)[0]
        assert len(mv) == N, (len(mv), N)
        # rank matching on luminance: dinner structure, workers' colours (Matter: identity retained)
        sl = src_rgb[mv].astype(np.float32) @ np.array([.299, .587, .114])
        sr = src_rgb[mv, 0].astype(np.float32) - src_rgb[mv, 2]          # warmth of the worker's pixel
        tr = dn[ty - (PCY - RY), tx - (PCX - RX), 0] - dn[ty - (PCY - RY), tx - (PCX - RX), 2]
        B = 24   # luminance bands of equal count; inside a band, warm pixels go to warm places
        def order(lum, warm):
            band = (np.argsort(np.argsort(lum, kind='stable'), kind='stable') * B) // len(lum)
            return np.lexsort((warm, band))
        order_s = mv[order(sl, sr)]
        order_t = order(tl, tr)
        self.N, self.M = N, M
        self.src = order_s                           # source index of i-th move
        self.tgt = np.stack([tx[order_t], ty[order_t]], 1)
        self.rgb, self.xy, self.who, self.keep = src_rgb, src_xy, src_who, keep
        # ---- transfer schedule: one hand per beat-pair (ALL:084 invariant)
        slots = []
        t = pair_ceil(FARM[0]); mid = pair_ceil((FARM[0] + CHEF[0]) / 2)
        while t < CHEF[0] - 1e-6:
            slots.append((t, 0 if t < mid else 1)); t += PAIR
        t = pair_ceil(CHEF[0])
        while t < ALL[0] - 1e-6:
            slots.append((t, 2)); t += PAIR
        t = pair_ceil(ALL[0]); j = 0
        while t + PAIR <= PLATE[0] + 1e-6:          # last batch lands by the defining onset
            slots.append((t, j % 3)); t += PAIR; j += 1
        self.slots = slots
        # assign launch times: within each panel, erode from the hand's contact point (bottom centre)
        launch = np.zeros(N)
        for k in range(3):
            mine = [s for s, w in slots if w == k]
            ii = np.nonzero(self.who[self.src] == k)[0]
            sx, sy = self.xy[self.src[ii], 0], self.xy[self.src[ii], 1]
            x0 = PANELS[k][3]
            dist = np.hypot(sx - (x0 + PW / 2), (sy - (PY + PH)) * 1.3) + RNG(100 + k).uniform(0, 25, len(ii))
            rank = np.argsort(np.argsort(dist))
            b = (rank * len(mine)) // len(ii)
            launch[ii] = np.array(mine)[b] + (rank % max(1, len(ii) // len(mine))) / max(1, len(ii) // len(mine)) * PAIR * 0.5
        self.launch = launch
        self.fly = PAIR * 0.75
        self.reveal = PLATE[0]
        self.exit0 = pair_ceil(PLATE[0] + 2.0)       # the owner carries the plate out
        # receipts: chain of reference, each names its predecessor
        self.receipts, prev = [], 'GENESIS'
        for k, (who, sid, t, x0) in enumerate(PANELS):
            n_out = int(((self.who[self.src]) == k).sum()); n_keep = int((self.who[self.keep] == k).sum())
            last = float(launch[self.who[self.src] == k].max())
            h = receipt_hash(prev, f'{who}:{sid}@{t}:{n_out}')
            self.receipts.append(dict(who=who, shot=sid, t_shot=t, px_out=n_out, px_kept=n_keep,
                                      issued=round(last + self.fly, 3), hash=h, prev=prev))
            prev = h

    def world(self, t, owner=True):
        """Render the full 960x720 world at song time t. Returns RGB uint8 + state counts."""
        img = counter(WW, WH).copy()
        # plate (owner's): ceramic ellipse, rim
        pil = Image.fromarray(img); d = ImageDraw.Draw(pil)
        dy = 0.0
        if t > self.exit0:
            u = min(1.0, (t - self.exit0) / (PAIR * 3)); dy = (u * u) * 420
        e = [PCX - RX - 22, PCY - RY - 18 + dy, PCX + RX + 22, PCY + RY + 18 + dy]
        d.ellipse([e[0] + 6, e[1] + 14, e[2] + 6, e[3] + 14], fill=(18, 16, 15))
        d.ellipse(e, fill=(226, 224, 218), outline=(150, 146, 140), width=2)
        d.ellipse([PCX - RX - 2, PCY - RY - 2 + dy, PCX + RX + 2, PCY + RY + 2 + dy], fill=(214, 212, 206))
        if owner:   # the owner's hand under the plate: only ever seen after the reveal
            draw_hand(d, PCX + 10, PCY + RY - 6 + dy, -90, 1.0, 'owner', grip=0.5, sleeve=200)
        # worker inserts: paper mount
        for k, (who, sid, ts, x0) in enumerate(PANELS):
            d.rectangle([x0 - 6, PY - 6, x0 + PW + 6, PY + PH + 30], fill=tuple(PAPER))
        img = np.asarray(pil).copy()
        # remaining source pixels
        launched = np.zeros(self.M, bool)
        lm = self.launch <= t
        launched[self.src[lm]] = True
        for k, (who, sid, ts, x0) in enumerate(PANELS):
            reg = img[PY:PY + PH, x0:x0 + PW]
            reg[:] = self.panel_img[who]
        gone = self.xy[launched]
        img[gone[:, 1], gone[:, 0]] = PAPER
        # in flight and landed
        u = np.clip((t - self.launch) / self.fly, 0, 1)
        fl = (u > 0) & (u < 1); ld = u >= 1
        s = self.xy[self.src]; g = self.tgt.astype(np.float32)
        if fl.any():
            uu = u[fl][:, None]; uu = uu * uu * (3 - 2 * uu)
            a, b = s[fl].astype(np.float32), g[fl]
            c = (a + b) / 2 + np.array([0, -120.0])  # arc up and over: a reach
            p = (1 - uu) ** 2 * a + 2 * (1 - uu) * uu * c + uu ** 2 * b
            p = np.clip(np.round(p).astype(int), 0, [WW - 1, WH - 1])
            img[p[:, 1], p[:, 0]] = self.rgb[self.src[fl]]
        if ld.any():
            q = self.tgt[ld].copy(); q[:, 1] = q[:, 1] + int(round(dy))
            ok = q[:, 1] < WH
            img[q[ok, 1], q[ok, 0]] = self.rgb[self.src[ld]][ok]
        # receipts printed on the drained paper; worker hands at the insert's lower edge
        pil = Image.fromarray(img); d = ImageDraw.Draw(pil)
        fm = font(11, mono=True)
        for k, (who, sid, ts, x0) in enumerate(PANELS):
            R = self.receipts[k]
            if t >= R['issued']:
                d.text((x0 + 8, PY + 40), f"RECEIPT {k+1}  #{R['hash']}", fill=(40, 36, 30), font=font(12, True, True))
                d.text((x0 + 8, PY + 60), f"{who}  shot {sid}", fill=(60, 54, 46), font=fm)
                d.text((x0 + 8, PY + 76), f"gave  {R['px_out']:,} px", fill=(60, 54, 46), font=fm)
                d.text((x0 + 8, PY + 92), f"kept  {R['px_kept']:,} px", fill=(140, 30, 24), font=fm)
                d.text((x0 + 8, PY + 108), f"prev  #{R['prev'][:6]}", fill=(60, 54, 46), font=fm)
            act = [s0 for s0, w in self.slots if w == k and s0 <= t < s0 + PAIR]
            reach = 0.0
            if act:
                ph = (t - act[0]) / PAIR; reach = math.sin(math.pi * ph)
            draw_hand(d, x0 + PW / 2 + 8, PY + PH + 22 + 26 * reach + (34 if t >= R['issued'] else 0), 90 - 10 * (k - 1), 1.0, who, grip=0.3 * (1 - reach), sleeve=0)
        state = dict(remaining=int(self.M - launched.sum()), flying=int(fl.sum()), landed=int(ld.sum()))
        return np.asarray(pil), state

    def view(self, t, W=960, H=540):
        """Camera/editor: inserts until the defining onset, then the withheld master shot."""
        if t < self.reveal:
            w, _ = self.world(t, owner=True)
            v = w[0:540]                              # owner's hand is below frame: withheld
        else:
            w, _ = self.world(t, owner=True)
            v = np.zeros((540, 960, 3), np.uint8)
            v[:, 120:840] = rs(w, 720, 540)          # cut wider: the plate was in his hand
        return v if (W, H) == (960, 540) else rs(v, W, H)

    def audit(self, t):
        """Measured invariant on the rendered state (no compression): plate multiset == moved multiset."""
        w, st = self.world(t, owner=False)
        landed = self.launch + self.fly <= t
        dy = 0.0
        if t > self.exit0:
            u = min(1.0, (t - self.exit0) / (PAIR * 3)); dy = (u * u) * 420
        q = self.tgt[landed].copy(); q[:, 1] += int(round(dy)); onscreen = q[:, 1] < WH
        plate_px = w[q[onscreen, 1], q[onscreen, 0]]
        if not onscreen.all():   # pixels carried out of frame stay in the ledger (owner's custody)
            pass
        moved = self.rgb[self.src[landed]][onscreen]
        key = lambda a: np.sort(a.astype(np.int32) @ np.array([65536, 256, 1]))
        same = bool(np.array_equal(key(plate_px), key(moved)))
        return dict(t=round(t, 3), **st, total=self.M, conserved=st['remaining'] + st['flying'] + st['landed'] == self.M,
                    plate_multiset_equals_moved=same, carried_offscreen=int((~onscreen).sum()), owner_px_contributed=0, N_plate=self.N)


# ================================================================ LOOK A
# "Insert Relay": code-drawn Bressonian fragments. Hands, a steak, paper. A hard cut every
# beat-pair; the master shot is withheld until 76.24 s. Each paper slip names its predecessor.
def look_A(t):
    W, H = 960, 540
    img = Image.fromarray(counter(W, H, seed=3, base=(150, 120, 88))); d = ImageDraw.Draw(img)
    def steak(cx, cy, s=1.0):
        pts = [(cx + s * 70 * math.cos(a) * (1 + 0.18 * math.sin(3 * a + 1)), cy + s * 48 * math.sin(a) * (1 + 0.12 * math.cos(2 * a))) for a in np.linspace(0, 2 * math.pi, 40)]
        d.polygon(pts, fill=(238, 226, 214)); d.polygon([((x - cx) * 0.82 + cx, (y - cy) * 0.78 + cy) for x, y in pts], fill=(150, 34, 38))
        d.line([(cx - 20 * s, cy - 30 * s), (cx - 5 * s, cy + 30 * s)], fill=(236, 230, 220), width=int(7 * s))
    def slip(x, y, txt, ang=0, w=230, h=120):
        p = Image.new('RGBA', (w, h), tuple(PAPER) + (255,)); pd = ImageDraw.Draw(p)
        for i, line in enumerate(txt.split('\n')):
            pd.text((10, 8 + 19 * i), line, fill=(40, 34, 30), font=font(14, True, i == 0))
        p = p.rotate(ang, expand=True, resample=Image.BICUBIC); img.paste(p, (int(x), int(y)), p)
    h1 = receipt_hash('GENESIS', 'farmer'); h2 = receipt_hash(h1, 'butcher'); h3 = receipt_hash(h2, 'chef')
    if t < CHEF[0]:          # insert 1: butcher's hand releases the steak; a fingertip from above slides a paper under it
        ph = ((t - STAKE[0]) / PAIR) % 1
        slip(150, 300, f'STAKE  #{h2}\nprev #{h1}\nholder: (offscreen)', ang=4)
        steak(470, 260, 1.5)
        draw_hand(d, 560, 230, 200, 1.5, 'butcher', grip=0.2 + 0.5 * ph, sleeve=500)
        draw_hand(d, 420, 330, 80, 1.2, 'owner', grip=0.1, sleeve=500)   # only fingertips + cuff enter from the top
    elif t < PLATE[0]:       # insert 2: chef's hand passes the plate right; a slip travels left into the chef's hand
        d.ellipse([360, 150, 760, 430], fill=(228, 226, 220), outline=(140, 136, 130), width=3)
        steak(560, 290, 1.25)
        draw_hand(d, 380, 300, 0, 1.6, 'chef', grip=0.6, sleeve=500)
        slip(70, 60, f'RECEIPT 3  #{h3}\nprev #{h2}\nchef: wage', ang=-6, w=210, h=80)
        draw_hand(d, 300, 130, 180, 1.2, 'owner', grip=0.2, sleeve=600)   # the hand that hands paper, cuff only
    else:                    # withheld master shot: the whole counter at once
        img = Image.fromarray(counter(W, H, seed=3, base=(150, 120, 88))); d = ImageDraw.Draw(img)
        for i, (who, h, p) in enumerate([('farmer', h1, 'GENESIS'), ('butcher', h2, h1), ('chef', h3, h2)]):
            x = 40 + i * 190
            slip(x, 300, f'R{i+1} #{h}\nprev #{p[:6]}', ang=(-1) ** i * 3, w=150, h=60)
            draw_hand(d, x + 80, 380, -90, 0.9, who, grip=0.8, sleeve=300)
        d.ellipse([640, 120, 900, 300], fill=(228, 226, 220), outline=(140, 136, 130), width=3)
        steak(770, 210, 0.95)
        draw_hand(d, 800, 300, -100, 1.3, 'owner', grip=0.75, sleeve=400)
        for i in range(3):
            d.line([(115 + i * 190, 300), (650, 230)], fill=(90, 70, 50), width=1)
    return np.asarray(img)


# ================================================================ LOOK B
# "Lossy Chain": Latour's circulating reference run on a real archive frame. Each stage is a
# real image operation; the card states its measured entropy. Each beat-pair moves the chain
# one step; at 76.24 s the specimen card is taken away and only the number remains.
def entropy_bits(a):
    h = np.bincount(a.ravel(), minlength=256).astype(float); p = h[h > 0] / h.sum()
    return float(-(p * np.log2(p)).sum() * a.size)


def chain_stages():
    f = frame('3cd1694d', 4.0)
    crop = f[90:200, 130:300]
    g = (crop.astype(float) @ [.299, .587, .114]).astype(np.uint8)
    red = (crop[..., 0].astype(int) - crop[..., 1].astype(int))
    mask = (red > 40).astype(np.uint8) * 255
    mask = np.asarray(Image.fromarray(mask).filter(ImageFilter.MedianFilter(5)))
    edge = np.asarray(Image.fromarray(mask).filter(ImageFilter.FIND_EDGES))
    area = int((mask > 0).sum())
    num = Image.new('L', crop.shape[1::-1], 236); ImageDraw.Draw(num).text((10, 40), f'{area:,} px', fill=20, font=font(22, True, True))
    num = np.asarray(num)
    st = [('specimen', f, entropy_bits((f.astype(float) @ [.299, .587, .114]).astype(np.uint8))),
          ('crop', crop, entropy_bits(g)), ('mask', mask, entropy_bits(mask)), ('contour', edge, entropy_bits(edge)),
          ('claim', num, float(math.log2(max(area, 2))))]
    return st, area


def look_B(t, ST):
    W, H = 960, 540
    img = Image.fromarray(counter(W, H, seed=5, base=(70, 66, 60))); d = ImageDraw.Draw(img)
    k = int((t - STAKE[0]) // PAIR) + 1   # stages revealed so far
    n = 5 if t >= PLATE[0] else min(4, 1 + k // 4)
    gone_specimen = t >= PLATE[0]
    cw, ch = 168, 126
    for i, (name, a, bits) in enumerate(ST[:n + 0]):
        if i >= n: break
        x = 20 + i * 188; y = 150 + (i % 2) * 40
        if i == 0 and gone_specimen:
            d.rectangle([x, y, x + cw, y + ch], outline=(120, 110, 100), width=1)
            d.text((x + 8, y + ch / 2 - 8), 'specimen withdrawn', fill=(150, 140, 125), font=font(12, True))
            draw_hand(d, x + 60, y - 30, -90, 1.0, 'owner', grip=0.8, sleeve=200)
        else:
            if a.ndim == 2: a = np.stack([a] * 3, -1)
            card = Image.fromarray(rs(a, cw, ch)); img.paste(card, (x, y))
        d.rectangle([x, y + ch, x + cw, y + ch + 46], fill=tuple(PAPER))
        d.text((x + 6, y + ch + 4), f'{i+1}. {name}', fill=(30, 28, 25), font=font(13, True, True))
        loss = '' if i == 0 else f'  kept {bits / ST[0][2] * 100:.2g}%'
        d.text((x + 6, y + ch + 24), f'{bits:,.0f} bits{loss}', fill=(140, 30, 24), font=font(12, True))
        if i < n - 1:
            d.line([(x + cw + 2, y + ch / 2), (x + 186, 150 + ((i + 1) % 2) * 40 + ch / 2)], fill=(220, 210, 190), width=2)
    # the carrying hand: whoever moves the current card
    who = ['butcher', 'butcher', 'chef', 'chef', 'owner'][n - 1]
    x = 20 + (n - 1) * 188
    draw_hand(d, x + 120, 150 + ((n - 1) % 2) * 40 + 215, -80, 1.1, who, grip=0.5, sleeve=300)
    return np.asarray(img)


# ================================================================ LOOK C
# "Paper Under Load": the steak (real archive pixels, segmented) lies on butcher paper; the paper
# is a simulated height field that sags under the load, wets with grease, and keeps a crease and a
# stain after the meat is lifted. Labelled SIMULATED: no measured material behaviour is claimed.
def look_C(t, MEAT):
    W, H = 960, 540
    rgb, m = MEAT
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t_on = STAKE[0] - 2.0                     # contact: "this a steak" (58.34 s)
    t_lift = pair_ceil(CHEF[0]) - PAIR        # the chef's hand takes it (one beat-pair before the line lands)
    lift = np.clip((t - t_lift) / (PAIR * 2), 0, 1)
    load = (1 - lift) * 1.0
    M = (np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255.).astype(np.float32)
    M = np.roll(M, W // 6, 1)   # centre the steak on the sheet
    blur = lambda a, r: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))) / 255.
    sag = blur(M, 40)
    crease = 0.35 * blur(M, 6) * (blur(M, 6) < 0.6) * (blur(M, 6) > 0.2)
    wet_r = 4 + 9 * math.sqrt(max(0, min(t, t_lift) - t_on))
    wet = blur(M, wet_r) * min(1, max(0, t - t_on) / 2)
    hgt = -40 * load * sag - 10 * crease * (t > t_lift) - 6 * (1 - load) * sag * (t > t_lift)
    gx = np.gradient(hgt, axis=1); gy = np.gradient(hgt, axis=0)
    shade = np.clip(0.85 + 0.09 * (-gx * 0.7 - gy * 0.7), 0.4, 1.2)
    fib = RNG(61).normal(0, 1, (H, W)).astype(np.float32); fib = blur((fib + 3) / 6, 0.8) * 0.06
    base = PAPER.astype(np.float32)[None, None] * (shade[..., None] + fib[..., None] - 0.03)
    stain = np.array([150, 120, 80], np.float32)
    base = base * (1 - 0.35 * wet[..., None]) + stain * 0.35 * wet[..., None]
    out = base
    if lift < 1:
        R = np.roll(np.asarray(Image.fromarray(rgb).resize((W, H), Image.BICUBIC)).astype(np.float32), W // 6, 1)
        oy = int(-lift * 300); ox = int(lift * 120)
        R = np.roll(np.roll(R, oy, 0), ox, 1); Mm = np.roll(np.roll(M, oy, 0), ox, 1)[..., None]
        sh = np.roll(np.roll(blur(M, 12), oy // 3, 0), ox // 3 + 12, 1)[..., None]
        out = out * (1 - 0.45 * sh * (1 - Mm))
        out = out * (1 - Mm) + R * Mm
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    if 0 < lift < 1:
        draw_hand(d, W // 2 + ox + 120, H // 2 + oy - 40, -120, 1.4, 'chef', grip=0.8, sleeve=250)
    if t >= PLATE[0]:
        d.text((W // 2 - 70, H - 60), 'paid in full', fill=(110, 96, 80), font=font(18, True))
        draw_hand(d, W - 120, H - 40, -150, 1.2, 'owner', grip=0.0, sleeve=300)
    d.text((10, H - 22), 'SIMULATED paper response (not measured)', fill=(120, 110, 95), font=font(11, True))
    return np.asarray(img)


def meat_cutout():
    """Segment the steak in cdf5aba3 @7.0 s: red/green ratio > 1.3, closed, largest component, holes filled."""
    from scipy import ndimage
    f = frame('cdf5aba3', 7.0)
    fl = f.astype(float)
    m = (fl[..., 0] / (fl[..., 1] + 8) > 1.3) & (fl[..., 0] > 60)
    m[:, :88] = False   # the butcher's own hand (left edge) is not the steak
    m = ndimage.binary_closing(m, iterations=4)
    lab, n = ndimage.label(m)
    big = np.argmax(np.bincount(lab.ravel())[1:]) + 1
    m = ndimage.binary_fill_holes(lab == big)
    m = np.asarray(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(1.2))) / 255.
    return f, m.astype(np.float32)


# ================================================================ sheet
LOOKDEFS = [
    ('A  Insert Relay', 'ALL:084 hand contact/release + withheld master shot'),
    ('B  Lossy Chain', 'IOW:S215 source→extraction→claim, loss measured'),
    ('C  Paper Under Load', 'ALL:061 before/contact/after, residue (simulated)'),
    ('D  Conservation Receipt (pick)', '084 relay × S215 reversible ledger × 061 pixel identity'),
]


CELLPRIM = [
    ['084 contact/release: paper slid under the steak', '084 reach vectors: plate right, slip left', '084 withheld master shot: the cuff under the plate'],
    ['S215 source fragment (specimen card)', 'S215 extraction→representation, loss printed', 'S215 claim survives, specimen withdrawn'],
    ['061 contact state: load + wetting', '061 release: lift, spring-back', '061 after state: crease + residue, no matter'],
    ['084 empty plate, inserts intact (ledger t0)', 'S215 per-pixel transfer, 1 hand per beat-pair', '084 reveal + 061 colour identity: dinner = their pixels'],
]


def build_sheet(CONS):
    ST, area = chain_stages(); MEAT = meat_cutout()
    cw, chh = 480, 270; lab = 62; left = 220; top = 70
    W = left + 3 * (cw + 10) + 10; H = top + 4 * (chh + lab + 10) + 30
    sheet = Image.new('RGB', (W, H), (14, 13, 12)); d = ImageDraw.Draw(sheet)
    d.text((14, 14), "THE ACCOUNTABILITY SINK · 11 The Oracle's Empty Plate · look test sheet (every cell rendered by src/looks.py)", fill=(225, 190, 120), font=font(20))
    d.text((14, 42), 'lead ALL:084 Pickpocket · support IOW:S215 Circulating Reference, ALL:061 Matter · regime Extraction · times from cues.json, transfers on beat-pairs from beatgrids.json', fill=(160, 150, 135), font=font(13))
    fns = [look_A, lambda t: look_B(t, ST), lambda t: look_C(t, MEAT), lambda t: CONS.view(t)]
    for r, ((name, prim), fn) in enumerate(zip(LOOKDEFS, fns)):
        y = top + r * (chh + lab + 10)
        d.text((14, y + 8), name, fill=(235, 225, 205), font=font(15, bold=True))
        for i, line in enumerate(wrap(prim, 26)):
            d.text((14, y + 34 + 17 * i), line, fill=(150, 140, 125), font=font(12))
        for c, (t0, t1, txt) in enumerate(MOMENTS):
            x = left + c * (cw + 10)
            tt = t0 + (0.9 if c == 2 else 0.3)    # sample inside the line, after its onset
            im = fn(tt)
            sheet.paste(Image.fromarray(rs(im, cw, chh)), (x, y))
            d.text((x + 4, y + chh + 4), f'{name.split()[0]} · t={tt:.2f}s · {"DEFINING PASSAGE" if c == 2 else "lyric at t"}', fill=(225, 190, 120), font=font(12, bold=True))
            d.text((x + 4, y + chh + 21), 'primitive: ' + CELLPRIM[r][c], fill=(150, 200, 170), font=font(12))
            d.text((x + 4, y + chh + 38), '“' + wrap(txt, 66)[0] + ('…' if len(wrap(txt, 66)) > 1 else '') + '”', fill=(190, 180, 165), font=font(12))
    d.text((14, H - 24), 'archive: 0c5e0923 Uruguay (1949), 3cd1694d / 3a4a1687 / cdf5aba3 Best Food In Town (n.d.) — candidates, rights unchecked. Hands are drawn emblems.', fill=(120, 112, 100), font=font(12))
    p = os.path.join(LOOKS, 'test-sheet.jpg'); sheet.save(p, quality=88); return p, area


def wrap(s, n):
    out, cur = [], ''
    for w in s.split():
        if len(cur) + len(w) + 1 > n and cur: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return out + [cur]


def motion(CONS):
    t0, t1 = CHEF[0], PLATE[1]                       # 69.98 -> 81.18 s (11.2 s)
    fps = 24; n = int(round((t1 - t0) * fps))
    tmp = os.path.join(OUT, 'motion_video.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '960x540', '-r', str(fps),
                          '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(CONS.view(t0 + i / fps).tobytes())
    p.stdin.close(); p.wait()
    dst = os.path.join(LOOKS, 'motion-test.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ss', f'{t0:.3f}', '-t', f'{n / fps:.3f}', '-i',
                    os.path.join(ROOT, '.masters', '11.ogg'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '192k', '-t', f'{n / fps:.3f}', dst], check=True)
    return dst, t0, n / fps


if __name__ == '__main__':
    CONS = Conservation()
    rep = dict(N_plate=CONS.N, M_sources=CONS.M, wage_px=CONS.M - CONS.N,
               slots=[(round(s, 3), PANELS[w][0]) for s, w in CONS.slots], receipts=CONS.receipts,
               moments=[dict(t0=a, t1=b, text=c) for a, b, c in MOMENTS])
    # one-hand-per-beat-pair: no two slots share a start time
    rep['one_hand_per_pair'] = len({s for s, _ in CONS.slots}) == len(CONS.slots)
    rep['audit'] = [CONS.audit(t) for t in (STAKE[0], CHEF[0] + 0.3, ALL[0] + 1.0, PLATE[0] + 0.9, PLATE[0] + 2.5)]
    sp, area = build_sheet(CONS); rep['sheet'] = sp; rep['lossy_chain_area_px'] = area
    if '--sheet' not in sys.argv:
        mp, a, dur = motion(CONS); rep['motion'] = dict(path=mp, audio_ss=a, dur=dur)
    json.dump(rep, open(os.path.join(LOOKS, 'measurements.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k not in ('slots',)}, indent=1)[:3000])
