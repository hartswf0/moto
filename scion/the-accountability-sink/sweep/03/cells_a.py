"""Film 03 · The Oracle's Annual Report · Stage S singles, half "a" (15 lineages).

t_def = 30.000 s: M2 "defining" moment of 03-annual-report/looks/LOOKS.md, the voice-free hold
after "Deserves to rest in peace." (line ends 27.62 s, cues.json) and before hit 4 (33.088 s).
harness.ctx('03', 30.0): lyric None, beat_index 61, beat_phase 0.60, rms 0.197, onset 0.044.
The four measured hits (percussive-RMS peaks, 03-annual-report/src/cues.json 'slams'):
11.633, 19.261, 26.436, 33.088 s. At t_def three have happened; the fourth has not.

Every cell: cell_<id>(c) -> 480x270x3 uint8, c = harness.ctx('03', T_DEF).
Archive frames come from harness.plate (candidates, rights unchecked; cached in out/).
No identifiable person is satirised: sleeper plates are chosen dark / faceless.
"""
import sys, os, json, math
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from scipy import ndimage
import harness as h

FILM = '03'
W, H = 480, 270
T_DEF = 30.0
HERE = os.path.dirname(os.path.abspath(__file__))
CUES03 = json.load(open(f'{h.ROOT}/03-annual-report/src/cues.json'))
HITS = CUES03['slams']                      # [11.633, 19.261, 26.436, 33.088]
LINES = CUES03['lines']
RIGHT_IN = CUES03['right_in']               # 4.226 lamp strike

Q_HANDS = "close-up of a factory worker's hands operating a stamping press"
Q_TIME = 'worker punching a time card in a time clock'
Q_NIGHT = 'night shift factory floor under harsh lights'
Q_SLEEP = 'a person asleep in bed at night, hand on the pillow'
Q_TICK = 'stock ticker tape machine printing'
Q_BED = 'a luxurious bedroom with a canopy bed'   # replaces All My Babies hits (never used)


def F(sz, b=False):
    return ImageFont.truetype(h.FONTB if b else h.FONT, sz)


def P(q, i, at=0.5, w=W, hh=H):
    """Plate with the source's own pillarbox bars trimmed, refit to w x hh."""
    a = h.plate(FILM, i, at, query=q, w=640, h=360).astype(np.float32)
    col = a.mean(axis=(0, 2)); keep = np.where(col > 10)[0]
    if len(keep) > 20: a = a[:, keep[0]:keep[-1] + 1]
    im = Image.fromarray(a.astype(np.uint8))
    s = max(w / im.width, hh / im.height); im = im.resize((int(im.width * s + 1), int(im.height * s + 1)))
    l, t = (im.width - w) // 2, (im.height - hh) // 2
    return np.asarray(im.crop((l, t, l + w, t + hh))).astype(np.uint8)


def gray(a):
    return np.asarray(a, np.float32).mean(axis=2)


def hits_before(t):
    return [x for x in HITS if x <= t]


def rest_frac(t):
    """Fraction of the voice-free hold (27.62 -> 33.088) elapsed at t."""
    return float(np.clip((t - LINES[-1]['t1']) / (HITS[3] - LINES[-1]['t1']), 0, 1))


def glow(im, r=3, k=1.4):
    a = np.asarray(im, np.float32); b = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32)
    return np.clip(a + k * b, 0, 255).astype(np.uint8)


def curve_at(c, name, t):
    return float(c[name][min(int(t / c['hop_s']), len(c[name]) - 1)])


# ---------------------------------------------------------------- 1 · IOW:S004 Sketchpad
def cell_IOW_S004(c):
    """One master BED primitive, five instances (sleeper + 4 bunks) under one constraint:
    total bed area is conserved. Each measured hit drags a worker bunk to 55 %; the solver
    re-scales the sleeper instance to close the residual. Instances carry plates."""
    t = c['t']; n = len(hits_before(t))
    A0 = 90 * 40.0                                   # master area
    bunks = [0.55 if k < n else 1.0 for k in range(4)]
    big = (5 * A0 - sum(b * A0 for b in bunks)) / A0  # solver: conserved total
    im = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    sleep = P(Q_SLEEP, 1, 0.5); hands = P(Q_HANDS, 0, 0.5)
    ph = (0, 255, 120)

    def bed(x, y, s, tex, drag=False):
        w, hh = int(110 * math.sqrt(s)), int(50 * math.sqrt(s))
        if w > 4 and hh > 4:
            tx = Image.fromarray(tex).convert('L').resize((w, hh))
            g = np.asarray(tx, np.float32) / 255
            fill = np.zeros((hh, w, 3), np.uint8); fill[..., 1] = (g * 150).astype(np.uint8); fill[..., 2] = (g * 70).astype(np.uint8)
            fill[::2] //= 3                                   # raster lines of the CRT
            im.paste(Image.fromarray(fill), (x, y))
        d.rectangle([x, y, x + w, y + hh], outline=ph)
        d.line([x, y - hh * 0.4, x, y + hh], fill=ph, width=1)               # headboard
        d.line([x, y - hh * 0.4, x + w * 0.08, y - hh * 0.4], fill=ph)
        d.rounded_rectangle([x + 3, y + 3, x + w * 0.22, y + hh * 0.45], 3, outline=ph)  # pillow
        for lx in (x + 2, x + w - 2): d.line([lx, y + hh, lx, y + hh + 6], fill=ph)
        if drag:   # light pen on the endpoint being dragged
            d.ellipse([x + w - 5, y + hh - 5, x + w + 5, y + hh + 5], outline=(255, 255, 255))
            d.line([x + w + 5, y + hh + 5, x + w + 22, y + hh + 22], fill=(255, 255, 255), width=2)
        return w, hh
    bed(14, 70, big, sleep)
    for k in range(4):
        bed(244 + (k % 2) * 114, 50 + (k // 2) * 110, bunks[k], hands, drag=(k == n))
        d.line([14 + 110 * math.sqrt(big), 70 + 50 * math.sqrt(big) / 2, 244 + (k % 2) * 114, 50 + (k // 2) * 110 + 10],
               fill=(0, 90, 45))                     # instance links to the master
    d.text((8, H - 16), f'instances 5   total area conserved   residual {abs(big + sum(bunks) - 5):.3f}', font=F(9), fill=ph)
    a = glow(im, 2, 0.9)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.55 * (((xx - W / 2) / (W / 1.7)) ** 2 + ((yy - H / 2) / (H / 1.6)) ** 2)
    return (a * np.clip(v, 0, 1)[..., None]).astype(np.uint8)


# ---------------------------------------------------------------- 2 · IOW:S009 Poemfields
def cell_IOW_S009(c):
    """Knowlton mosaic: the sleeper plate re-set in glyph cells whose characters come only from
    the last line of record; pass 2 (optical, offset by frame index) prints REST IN PEACE in block
    cells. The fraction of cells gone to rest = measured elapsed fraction of the voice-free hold."""
    t = c['t']; txt = 'DESERVESTORESTINPEACE'
    chars = sorted(set(txt), key=lambda ch: _ink(ch)); cw, chh = 6, 9
    gx, gy = W // cw, H // chh
    src = np.asarray(ImageOps.equalize(Image.fromarray(P(Q_SLEEP, 1, 0.5)).convert('L')).resize((gx, gy)), np.float32) / 255
    rng = np.random.default_rng(61); gone = rng.random((gy, gx)) < rest_frac(t) * 0.75
    # pass 2: block letters
    blk = Image.new('L', (gx, gy), 0); ImageDraw.Draw(blk).text((3, 6), 'REST IN', font=F(11, True), fill=255)
    ImageDraw.Draw(blk).text((10, 17), 'PEACE', font=F(11, True), fill=255)
    blk = np.asarray(blk) > 100
    im = Image.new('RGB', (W, H), (4, 2, 10)); d = ImageDraw.Draw(im); f = F(8, True)
    fi = int(t * 24) % 3
    for y in range(gy):
        for x in range(gx):
            if gone[y, x]: continue
            v = src[y, x]; ch = chars[min(len(chars) - 1, int(v * len(chars)))]
            if blk[y, x]:
                d.text((x * cw + fi, y * chh), ch, font=f, fill=(255, 40, 160))
            elif v > 0.08:
                d.text((x * cw, y * chh), ch, font=f, fill=(int(40 * v), int(220 * v), int(255 * v)))
    return glow(im, 1, 0.5)


def _ink(ch):
    m = Image.new('L', (8, 10)); ImageDraw.Draw(m).text((0, 0), ch, font=F(8, True), fill=255)
    return np.asarray(m).mean()


# ---------------------------------------------------------------- 3 · ALL:076 Sacred
def cell_ALL_076(c):
    """Two sites, each in its own ritual order (prep -> threshold -> aftermath), never dissolved
    into one another; each panel keeps its witness line. Brightness of a phase = whether the song
    has reached it (prep < 4.226 lamp, threshold = hits, aftermath = voice-free hold)."""
    t = c['t']
    ph = [(Q_TIME, 2, 0.7, 'A · worker site · prep · time clock'), (Q_NIGHT, 2, 0.5, 'A · threshold · night floor'),
          (Q_HANDS, 1, 0.8, 'A · aftermath · mould'),
          (Q_BED, 2, 0.5, 'B · sleeper site · prep · room made up'), (Q_BED, 0, 0.5, 'B · threshold · canopy bed'),
          (Q_SLEEP, 1, 0.5, 'B · aftermath · dark')]
    reached = [t >= 0, t >= HITS[0], t >= LINES[-1]['t1']]
    out = np.zeros((H, W, 3), np.uint8); pw, phh = 156, 129
    for k, (q, i, at, lab) in enumerate(ph):
        r, col = k // 3, k % 3; x, y = 4 + col * (pw + 4), 4 + r * (phh + 4)
        a = P(q, i, at, pw, phh).astype(np.float32)
        a *= 1.0 if reached[col] else 0.35
        if r == 1: a = a * np.array([1.05, 0.95, 0.85])
        out[y:y + phh, x:x + pw] = np.clip(a, 0, 255).astype(np.uint8)
        im = Image.fromarray(out); d = ImageDraw.Draw(im)
        d.rectangle([x, y + phh - 12, x + pw, y + phh], fill=(0, 0, 0)); d.text((x + 3, y + phh - 12), lab, font=F(8), fill=(220, 210, 180))
        out = np.asarray(im).copy()
    # bridges: comparison, not causation — a gap with an '≈' between A and B aftermaths
    im = Image.fromarray(out); d = ImageDraw.Draw(im)
    d.text((W - 26, 126), '≈', font=F(14, True), fill=(235, 190, 100))
    return np.asarray(im)


# ---------------------------------------------------------------- 4 · IOW:S008 Spacewar!
def _orbit(dt, t_end):
    """Needle (sleeper) and wedge (worker) around a central star; worker fires retro thrust at
    every measured hit. Song seconds map 1:1 onto game seconds. Euler step = machine config."""
    GM = 30000.0; r0 = 118.0; v0 = math.sqrt(GM / r0)
    S = np.array([r0, 0, 0, v0]); Wk = np.array([-r0, 0, 0, -v0]); tr_s, tr_w = [], []
    t = RIGHT_IN; fired = set()
    while t < t_end:
        for st in (S, Wk):
            r = math.hypot(st[0], st[1]); a = -GM / r ** 3
            st[2] += a * st[0] * dt; st[3] += a * st[1] * dt; st[0] += st[2] * dt; st[1] += st[3] * dt
        for k, hx in enumerate(HITS):
            if k not in fired and t >= hx:
                fired.add(k); Wk[2:] *= 0.78         # the Ow: worker sheds 22 % of its speed
        tr_s.append(S[:2].copy()); tr_w.append(Wk[:2].copy()); t += dt
        if math.hypot(*Wk[:2]) < 10: break          # fell into the star
    return np.array(tr_s), np.array(tr_w), Wk


def cell_IOW_S008(c):
    t = c['t']; im = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(1962)
    for _ in range(160):
        x, y = rng.integers(0, W), rng.integers(0, H); b = int(rng.integers(40, 150)); d.point((x, y), fill=(b, b + 20, b))
    cx, cy = W / 2, H / 2
    for dt, col, dash in ((1 / 60, (120, 255, 200), 1), (1 / 15, (60, 140, 255), 3)):   # two machine configs
        s, w, wk = _orbit(dt, t)
        for tr, cc in ((s, (200, 255, 220)), (w, col)):
            pts = [(cx + p[0], cy + p[1] * 0.92) for p in tr]
            for k in range(0, len(pts) - 1, dash):
                fade = k / len(pts); d.line([pts[k], pts[k + 1]], fill=tuple(int(v * (0.25 + 0.75 * fade)) for v in cc), width=2)
        # ships at their final positions
        sx, sy = cx + s[-1][0], cy + s[-1][1] * 0.92; d.line([sx - 9, sy, sx + 9, sy], fill=(230, 255, 240), width=2)  # needle
        wx, wy = cx + w[-1][0], cy + w[-1][1] * 0.92
        d.polygon([(wx - 7, wy - 5), (wx + 8, wy), (wx - 7, wy + 5)], outline=col)                                       # wedge
    for k in range(10):                                    # the central star, flicker from beat phase
        a = k * math.pi / 5 + c['beat_phase']; rr = 6 + 4 * (k % 2)
        d.line([cx, cy, cx + rr * math.cos(a), cy + rr * math.sin(a)], fill=(255, 255, 255))
    d.text((6, H - 14), 'same input trace (3 Ow thrusts), two tick rates: 60 Hz solid / 15 Hz blue', font=F(8), fill=(90, 160, 120))
    return glow(im, 2, 1.2)


# ---------------------------------------------------------------- 5 · OUL:zazie-dans-le-metro
def cell_OUL_zazie_dans_le_metro(c):
    """'losing sleep' taken literally: the worker's pillow is torn and its feathers (sleep) blow
    across the seam into the sleeper's bed, where they heap. Feathers = cumulative measured onset."""
    t = c['t']; oc = c['onset_curve']; k = int(t / c['hop_s'])
    n = int(np.sum(oc[:k] > 0.2) * 0.6)                       # feathers lost so far (measured)
    L = P(Q_NIGHT, 3, 0.5).astype(np.float32) * 0.85; R = P(Q_SLEEP, 1, 0.5).astype(np.float32) * 1.25
    yy, xx = np.mgrid[0:H, 0:W]; seam = xx > 250 + (yy - H / 2) * 0.35
    a = np.where(seam[..., None], R * np.array([1.0, 0.92, 0.8]), L * np.array([0.8, 0.9, 1.1]))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    # torn pillow, lower left, with a rip facing right
    d.rounded_rectangle([30, 190, 130, 240], 14, fill=(225, 222, 210), outline=(60, 60, 60), width=2)
    d.polygon([(122, 205), (134, 212), (124, 220), (136, 228)], fill=(30, 30, 30))
    rng = np.random.default_rng(int(c['beat_index']))
    heap = []
    for i in range(n):
        u = rng.random(); x = 140 + u * 300; y = 215 - 150 * math.sin(math.pi * u) + rng.normal(0, 14)
        if u > 0.75: heap.append(i); x = 360 + rng.normal(0, 40); y = 200 + abs(rng.normal(0, 10))
        ang = rng.uniform(0, math.pi); L_ = rng.uniform(7, 13)
        x2, y2 = x + L_ * math.cos(ang), y + L_ * math.sin(ang)
        d.line([x, y, x2, y2], fill=(245, 245, 240), width=1)
        for s in range(3):
            fx, fy = x + (x2 - x) * (s + 1) / 4, y + (y2 - y) * (s + 1) / 4
            d.line([fx, fy, fx - 3 * math.sin(ang) + 2, fy + 3 * math.cos(ang)], fill=(235, 235, 230))
    return np.asarray(im)


# ---------------------------------------------------------------- 6 · PAE:012 Jacobson BBW
def cell_PAE_012(c):
    """Bounded harmonic-style weights solved on the hand plate: handle at the hand, anchors at
    the press tool (a concave hole) and the frame border. During the voice-free hold the hand
    lifts by 46 px x rest_frac; only weighted pixels move. Isolines of w drawn in amber."""
    t = c['t']; src = P(Q_HANDS, 0, 0.5).astype(np.float32)
    gh, gw = 54, 96; w = np.zeros((gh, gw)); fixed = np.zeros((gh, gw), bool)
    fixed[0, :] = fixed[-1, :] = fixed[:, 0] = fixed[:, -1] = True
    fixed[0:30, 8:32] = True                                  # the press tool: anchored, concave
    hy, hx = 38, 30; handle = (np.hypot(*np.mgrid[0:gh, 0:gw] - np.array([hy, hx])[:, None, None]) < 5)
    for _ in range(1500):
        w = 0.25 * (np.roll(w, 1, 0) + np.roll(w, -1, 0) + np.roll(w, 1, 1) + np.roll(w, -1, 1))
        w[fixed] = 0; w[handle] = 1
    w = np.clip(w, 0, 1)
    wf = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255
    dy = -46 * rest_frac(t) * wf; dx = 18 * rest_frac(t) * wf
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    out = np.stack([ndimage.map_coordinates(src[..., k], [yy + dy, xx + dx], order=1, mode='nearest') for k in range(3)], -1)
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for lv in (0.1, 0.25, 0.5, 0.75):
        m = (wf >= lv); e = m ^ ndimage.binary_erosion(m)
        ys, xs = np.where(e); a = np.asarray(im).copy(); a[ys, xs] = (255, 180, 60); im = Image.fromarray(a)
    return np.asarray(im)


# ---------------------------------------------------------------- 7 · PAE:021 Cartoon Animator
def cell_PAE_021(c):
    """Photo-to-actor on a ticker-tape plate (no person rigged): a face-landmark template is
    auto-placed; each landmark's confidence = local gradient energy under it. Low-confidence
    points are flagged red (the rig failing the source). Eyes are closed lids (it made money in its
    sleep); the mouth sprite opens by measured RMS at t."""
    t = c['t']; src = P(Q_TICK, 1, 0.5); g = gray(src)
    gm = np.hypot(*np.gradient(ndimage.gaussian_filter(g, 2))); gm /= gm.max() + 1e-6
    im = Image.fromarray(src); d = ImageDraw.Draw(im)
    cx, cy = 300, 130
    tmpl = [(-60, -30), (-40, -36), (-20, -30), (20, -30), (40, -36), (60, -30)] + \
           [(-80 + 16 * k, 40 + int(30 * math.sin(math.pi * k / 10))) for k in range(11)] + [(0, 0), (0, 15), (-30, 45), (30, 45)]
    tmpl = [(int(x * 1.6), int(y * 1.6)) for x, y in tmpl]; cx, cy = 250, 120
    mo = int(4 + 40 * c['rms'])
    # mouth sprite (replacement): the tape slot opens
    d.ellipse([cx - 48, cy + 72 - mo // 2, cx + 48, cy + 72 + mo // 2], fill=(15, 5, 5), outline=(200, 200, 190))
    for ex in (-64, 64):  # closed lids
        d.arc([cx + ex - 26, cy - 70, cx + ex + 26, cy - 40], 10, 170, fill=(240, 240, 230), width=4)
    ok = 0
    for (x, y) in tmpl:
        px, py = cx + x, cy + y; conf = gm[min(H - 1, max(0, py)), min(W - 1, max(0, px))]
        col = (60, 230, 90) if conf > 0.18 else (255, 40, 40); ok += conf > 0.18
        if conf > 0.18: d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=col)
        else: d.line([px - 3, py - 3, px + 3, py + 3], fill=col, width=2); d.line([px - 3, py + 3, px + 3, py - 3], fill=col, width=2)
    d.text((6, H - 14), f'auto-rig: {ok}/{len(tmpl)} landmarks supported by the source   mouth = rms {c["rms"]:.2f}', font=F(9), fill=(255, 230, 200))
    return np.asarray(im)


# ---------------------------------------------------------------- 8 · PAE:037 Linear blend skinning
def cell_PAE_037(c):
    """A sleeve cut from the archive (coil-spring plate) is skinned to a two-bone arm reaching for
    the time-clock slot. Elbow angle = recoil envelope of the last measured hit. Vertex weights
    blend across the elbow, except the printed ornament (a punched time stamp), weighted rigidly
    to the forearm so it is held intact (corrective region)."""
    t = c['t']; bg = P(Q_TIME, 2, 0.7).astype(np.float32) * 0.8
    tex = P(Q_HANDS, 2, 0.5, 300, 56)
    ti = Image.fromarray(tex); td = ImageDraw.Draw(ti)
    td.ellipse([196, 8, 236, 48], outline=(250, 240, 200), width=3); td.text((203, 20), '3:04', font=F(11, True), fill=(250, 240, 200))
    tex = np.asarray(ti).astype(np.float32)
    lh = hits_before(t)[-1]; env = math.exp(-(t - lh) / 2.0)
    theta = math.radians(25 + 80 * env)                       # elbow bend
    L1 = 150.0; shoulder = np.array([-40.0, 90.0])
    ys, xs = np.mgrid[0:56:0.5, 0:300:0.5]; u, v = xs.ravel(), ys.ravel() - 28
    wgt = 1 / (1 + np.exp(-(u - L1) / 12))                    # LBS weights across the elbow
    orn = (np.hypot(u - 216, v + 28 - 28) < 24); wgt[orn] = 1.0   # ornament rigid on bone 2
    p1 = np.stack([shoulder[0] + u, shoulder[1] + v], 1)
    rot = np.array([[math.cos(theta), -math.sin(theta)], [math.sin(theta), math.cos(theta)]])
    elbow = shoulder + np.array([L1, 0])
    p2 = (np.stack([u - L1, v], 1) @ rot.T) + elbow
    p = (1 - wgt)[:, None] * p1 + wgt[:, None] * p2
    cols = tex[ys.astype(int).ravel(), xs.astype(int).ravel()]
    out = bg.copy(); px, py = p[:, 0].astype(int), p[:, 1].astype(int)
    m = (px >= 0) & (px < W) & (py >= 0) & (py < H)
    out[py[m], px[m]] = cols[m] * 1.1
    # shadow edge of the sleeve
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- 9 · IOW:S018 Digital Water Yam
def cell_IOW_S018(c):
    """The song as a Fluxus box: each line of record is an event-score card whose face is a
    facsimile region from the archive; arrangement seed = beat index at t (61). Tags are asserted by
    two editors; the card 'Your workers made money losing sleep.' carries both and is contested."""
    t = c['t']; rng = np.random.default_rng(c['beat_index'])
    base = np.full((H, W, 3), (38, 28, 20), np.float32)
    base += rng.normal(0, 6, (H, W, 1)) + 10 * np.sin(np.mgrid[0:H, 0:W][0] / 3.0)[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    cards = [(l['text'], q, i) for l, (q, i) in zip(LINES, [(Q_SLEEP, 1), (Q_TICK, 1), (Q_HANDS, 0), (Q_TIME, 2), (Q_BED, 0)])]
    cards += [('Ow!', Q_HANDS, 1), ('Ow!', Q_NIGHT, 2), ('Ow!', Q_HANDS, 2)]
    order = rng.permutation(len(cards))
    tags = {0: 'S', 1: 'S', 2: 'S/W', 3: 'W', 4: '?'}
    for j, k in enumerate(order):
        txt, q, i = cards[k]
        cw, ch = 138, 100; card = Image.new('RGB', (cw, ch), (236, 230, 214)); cd = ImageDraw.Draw(card)
        card.paste(Image.fromarray(P(q, i, 0.5, cw - 12, 62)), (6, 6))
        cd.text((6, 72), txt[:26], font=F(9), fill=(30, 30, 30)); cd.text((6, 84), txt[26:52], font=F(9), fill=(30, 30, 30))
        tg = tags.get(k, 'W')
        cd.text((cw - 30, 82), tg, font=F(11, True), fill=(190, 20, 20) if '/' in tg else (20, 60, 160))
        card = card.rotate(float(rng.uniform(-14, 14)), expand=True, fillcolor=(0, 0, 0))
        mk = card.convert('L').point(lambda v: 255 if v > 0 else 0)
        x = int(10 + (j % 4) * 115 + rng.uniform(-10, 10)); y = int(8 + (j // 4) * 125 + rng.uniform(-6, 10))
        im.paste(card, (x, y), mk)
    return np.asarray(im)


# ---------------------------------------------------------------- 10 · IOW:S040 MMAudio
def cell_IOW_S040(c):
    """Every measured onset peak is emitted as a sound ring from EVERY visible candidate source
    (the slapping hand, the sleeping hand). Synchrony is identical for both; only distance
    attenuation differs. The frame cannot say who said Ow."""
    t = c['t']; oc = c['onset_curve']; hs = c['hop_s']
    L = P(Q_HANDS, 1, 0.5, 240, H); R = np.clip(P(Q_SLEEP, 1, 0.5, 240, H).astype(np.float32) * 1.6, 0, 255)
    a = np.concatenate([L, R], 1).astype(np.float32) * 0.75
    peaks = [k * hs for k in range(1, int(t / hs)) if oc[k] > 0.35 and oc[k] >= oc[k - 1] and oc[k] > oc[k + 1]]
    srcs = [(120, 150), (360, 170)]; yy, xx = np.mgrid[0:H, 0:W]
    ring = np.zeros((H, W))
    for pt in peaks:
        r = (t - pt) * 70.0
        if r > 600: continue
        for sx, sy in srcs:
            dd = np.hypot(xx - sx, yy - sy); ring += np.exp(-((dd - r) / 2.2) ** 2) * oc[int(pt / hs)] * (60 / (60 + r))
    a += ring[..., None] * np.array([255, 200, 110]) * 2.2
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for sx, sy in srcs: d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], outline=(255, 220, 120), width=2)
    d.line([240, 0, 240, H], fill=(0, 0, 0), width=2)
    return np.asarray(im)


# ---------------------------------------------------------------- 11 · ALL:082 First Position
def cell_ALL_082(c):
    """Four intact attempts at the worker's own goal (to rest), each ended by a measured hit;
    widths = the measured attempt lengths; splices left visible, never smoothed into one take.
    The current attempt is exposed only up to t (the future is unexposed leader)."""
    t = c['t']; edges = [RIGHT_IN] + HITS; tot = edges[-1] - edges[0]
    out = np.zeros((H, W, 3), np.uint8); x = 0
    src = [(Q_HANDS, 0), (Q_HANDS, 1), (Q_NIGHT, 2), (Q_NIGHT, 3)]
    for k in range(4):
        w = int(round((edges[k + 1] - edges[k]) / tot * W)) if k < 3 else W - x
        exp = 1.0 if t >= edges[k + 1] else max(0.0, (t - edges[k]) / (edges[k + 1] - edges[k]))
        a = P(src[k][0], src[k][1], 0.5, w, 210).astype(np.float32)
        ew = int(w * exp); a[:, ew:] = a[:, ew:] * 0.06 + np.array([28, 20, 8])
        out[30:240, x:x + w] = np.clip(a, 0, 255).astype(np.uint8)
        if t >= edges[k + 1]: out[30:240, x + w - 3:x + w] = (220, 30, 20)   # the Ow that ended it
        x += w
    im = Image.fromarray(out); d = ImageDraw.Draw(im)
    for sx in range(4, W, 16):
        d.rounded_rectangle([sx, 9, sx + 8, 21], 2, fill=(14, 12, 10)); d.rounded_rectangle([sx, 249, sx + 8, 261], 2, fill=(14, 12, 10))
    a = np.asarray(im).copy(); a[:30] = np.maximum(a[:30], 0); a[0:30][(a[0:30].sum(-1) == 0)] = (52, 40, 22)
    a[240:][(a[240:].sum(-1) == 0)] = (52, 40, 22)
    return a


# ---------------------------------------------------------------- 12 · IOW:S213 Epistemic things
def cell_IOW_S213(c):
    """Smoked-drum kymograph: the whole song's RMS scratched through soot; the earlier frozen
    instrument version (onset curve) remains as a ghost. 'Rest' is the epistemic thing: it is
    promoted to an instrument only where the trace stabilises (rolling std below threshold),
    i.e. inside the voice-free hold. The stylus sits at t."""
    t = c['t']; rc, oc, hs = c['rms_curve'], c['onset_curve'], c['hop_s']
    yy, xx = np.mgrid[0:H, 0:W]
    shade = 0.35 + 0.65 * np.cos((yy - H / 2) / H * 2.6) ** 2
    soot = (np.random.default_rng(3).normal(1, 0.15, (H, W)) * 32 * shade)
    tc = gray(P(Q_TIME, 2, 0.5)) * 0.18 * shade
    a = np.stack([soot + tc] * 3, -1) * np.array([1.0, 0.95, 0.85])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    dur = c['duration']; n = len(rc)
    def xy(arr, k, base, amp): return (10 + (k * hs) / dur * 460, base - amp * arr[k])
    sm = np.convolve(rc, np.ones(9) / 9, 'same')
    d.line([xy(oc, k, 230, 50) for k in range(0, n, 2)], fill=(80, 75, 70))         # frozen prior version
    kt = int(t / hs)
    d.line([xy(sm, k, 180, 120) for k in range(0, kt)], fill=(245, 240, 225), width=2)
    std = np.array([sm[max(0, k - 20):k + 20].std() for k in range(n)])
    stab = (std < 0.035) & (np.arange(n) * hs > LINES[-1]['t1']) & (np.arange(n) < kt)
    ks = np.where(stab)[0]
    if len(ks):
        x0, x1 = xy(sm, ks[0], 0, 0)[0], xy(sm, ks[-1], 0, 0)[0]
        d.line([x0, 40, x1, 40], fill=(240, 190, 80), width=2); d.line([x0, 36, x0, 44], fill=(240, 190, 80), width=2); d.line([x1, 36, x1, 44], fill=(240, 190, 80), width=2)
    sx, sy = xy(sm, kt, 180, 120)
    d.line([sx, sy, sx + 60, sy - 70], fill=(200, 170, 120), width=3); d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(255, 255, 255))
    return glow(im, 1, 0.3)


# ---------------------------------------------------------------- 13 · OUL:99-ways-template
def cell_OUL_99_ways_template(c):
    """The neutral baseline page: six equal panels, one per event of the incident in song order,
    plates only, no style. The panel the song is in at t is the one whose event has ended
    without an outcome: 'rest' (panel 6) stays an unanswered question."""
    t = c['t']
    pan = [(Q_SLEEP, 1, 'You made money in your sleep.'), (Q_TICK, 1, 'They called it a masterpiece.'),
           (Q_NIGHT, 2, 'Your workers…'), (Q_HANDS, 0, '…losing sleep. (Ow!)'),
           (Q_TIME, 2, 'Tell me which one of you'), (Q_BED, 0, 'Deserves to rest in peace.')]
    im = Image.new('RGB', (W, H), (245, 242, 232)); d = ImageDraw.Draw(im)
    pw, ph = 150, 120
    for k, (q, i, cap) in enumerate(pan):
        x, y = 10 + (k % 3) * (pw + 10), 10 + (k // 3) * (ph + 12)
        im.paste(Image.fromarray(P(q, i, 0.7 if q == Q_TIME else 0.5, pw, ph)), (x, y))
        d.rectangle([x - 1, y - 1, x + pw, y + ph], outline=(10, 10, 10), width=2)
        d.rectangle([x + 3, y + 3, x + 6 + 6 * len(cap), y + 15], fill=(250, 248, 235), outline=(10, 10, 10))
        d.text((x + 5, y + 4), cap, font=F(8), fill=(10, 10, 10))
    return np.asarray(im)


# ---------------------------------------------------------------- 14 · IOW:S087 Smalltalk-72
def _bayer(g):
    m = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
    th = np.tile(m, (g.shape[0] // 4 + 1, g.shape[1] // 4 + 1))[:g.shape[0], :g.shape[1]]
    return (g / 255 > th)


def cell_IOW_S087(c):
    """Alto bitmap: two live objects in windows, sleeper and worker, both sent the message 'rest'.
    The sleeper's method never changes: its turtle draws a smooth widening spiral. The worker's
    method is re-edited live at every measured hit (version 1..3 so far): its turtle path changes
    turn angle at each hit time."""
    t = c['t']; scr = np.ones((H, W), bool)
    def win(x, y, w, hh, plate, gain):
        g = gray(P(*plate, 0.5, w, hh)) * gain
        scr[y:y + hh, x:x + w] = _bayer(np.clip(g, 0, 255)); scr[y - 12:y, x:x + 90] = False
    win(14, 30, 250, 200, (Q_SLEEP, 1), 2.6); win(214, 60, 252, 196, (Q_HANDS, 0), 1.2)
    im = Image.fromarray((scr * 255).astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im)
    d.text((18, 18), 'sleeper rest', font=F(9, True), fill=(255, 255, 255)); d.text((218, 48), 'worker rest', font=F(9, True), fill=(255, 255, 255))
    # sleeper turtle: spiral, 1 step per beat
    x, y, a = 140.0, 130.0, 0.0; pts = [(x, y)]
    for k in range(c['beat_index'] + 1):
        a += 0.5; s = 1.2 + 0.08 * k; x += s * math.cos(a) * 3; y += s * math.sin(a) * 3; pts.append((x, y))
    d.line(pts, fill=(0, 0, 0), width=3); d.line(pts, fill=(255, 255, 255), width=1)
    # worker turtle: method version changes at each hit
    bt = h.GRID[FILM]['beat_times']; x, y, a = 300.0, 230.0, -1.2; pts = [(x, y)]
    for b in bt[:c['beat_index'] + 1]:
        ver = len(hits_before(b)); a += [0.0, 2.4, -1.9, 2.9][ver]; x += 9 * math.cos(a); y += 9 * math.sin(a)
        x, y = min(460, max(220, x)), min(250, max(66, y)); pts.append((x, y))
    d.line(pts, fill=(0, 0, 0), width=3); d.line(pts, fill=(255, 255, 255), width=1)
    for (px, py) in (pts[-1],):
        d.polygon([(px, py - 6), (px - 5, py + 4), (px + 5, py + 4)], fill=(0, 0, 0))
    return np.asarray(im)


# ---------------------------------------------------------------- 15 · IOW:S112 Machina speculatrix
def cell_IOW_S112(c):
    """Grey Walter tortoises carry candles on a dark night floor (long-exposure traces, as in
    Walter's photographs). Each scans for light: steer toward moderate light, away from bright.
    The hutch light is the sleeper's lit bed; its brightness = measured RMS. Each measured hit
    drains the tortoises' batteries; low battery tips them to seek the hutch to recharge
    (= rest), but at full song RMS the hutch is too bright to enter."""
    t = c['t']; rc, hs = c['rms_curve'], c['hop_s']
    bg = P(Q_NIGHT, 3, 0.5).astype(np.float32) * 0.35
    hut = np.array([400.0, 70.0])
    bed = P(Q_BED, 2, 0.5, 90, 56).astype(np.float32)
    bg[42:98, 355:445] = bed * 1.5
    yy0, xx0 = np.ogrid[0:H, 0:W]; L_t = curve_at(c, 'rms_curve', t)
    bg += (120 + 300 * L_t) * np.exp(-((xx0 - 400) ** 2 + (yy0 - 70) ** 2) / 4000.0)[..., None] * np.array([1.0, 0.8, 0.5])
    rng = np.random.default_rng(1949); trails = []
    for j in range(3):
        p = np.array([60.0 + 40 * j, 220.0 - 20 * j]); hd = rng.uniform(0, 6.28); bat = 1.0; tr = []
        tt = RIGHT_IN; dt = 1 / 24
        while tt < t:
            L = float(rc[min(int(tt / hs), len(rc) - 1)])
            vec = hut - p; dist = np.linalg.norm(vec) + 1; I = L * 8000 / dist ** 1.5 * (0.6 + 0.8 * (1 - bat))
            want = math.atan2(vec[1], vec[0]); scan = hd + 0.9 * math.sin(tt * 7 + j)
            if I < 0.6: hd += 0.12 * math.sin(want - hd) + 0.05 * math.sin(scan)   # seek moderate light
            else: hd -= 0.25 * math.copysign(1, math.sin(want - hd))               # too bright: veer off
            for hx in HITS:
                if tt - dt < hx <= tt: bat -= 0.25; hd += math.pi * 0.7                # bump + drain at each Ow
            p = p + 2.2 * np.array([math.cos(hd), math.sin(hd)])
            if not (10 < p[0] < W - 10): hd = math.pi - hd
            if not (10 < p[1] < H - 10): hd = -hd
            p = np.clip(p, 10, [W - 10, H - 10]); tr.append(p.copy()); tt += dt
        trails.append(tr)
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    for tr in trails:
        d.line([tuple(q) for q in tr], fill=255, width=2)
    lg = np.asarray(lay, np.float32) / 255
    lg = lg + 0.8 * ndimage.gaussian_filter(lg, 3) * 3
    a = bg + lg[..., None] * np.array([255, 190, 90])
    for tr in trails:
        x, y = tr[-1]; yy, xx = np.ogrid[0:H, 0:W]; a += 255 * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / 30)[..., None]
    return np.clip(a, 0, 255).astype(np.uint8)


CELLS = [
    ('IOW:S004', cell_IOW_S004), ('IOW:S009', cell_IOW_S009), ('ALL:076', cell_ALL_076), ('IOW:S008', cell_IOW_S008),
    ('OUL:zazie-dans-le-metro', cell_OUL_zazie_dans_le_metro), ('PAE:012', cell_PAE_012), ('IOW:S018', cell_IOW_S018),
    ('PAE:021', cell_PAE_021), ('IOW:S040', cell_IOW_S040), ('ALL:082', cell_ALL_082), ('PAE:037', cell_PAE_037),
    ('IOW:S213', cell_IOW_S213), ('OUL:99-ways-template', cell_OUL_99_ways_template), ('IOW:S087', cell_IOW_S087),
    ('IOW:S112', cell_IOW_S112),
]

if __name__ == '__main__':
    c = h.ctx(FILM, T_DEF); out = []
    for sid, fn in CELLS:
        img = np.asarray(fn(c), np.uint8); assert img.shape == (H, W, 3), (sid, img.shape)
        out.append(dict(img=img, id=sid, name=h.CAT.get(sid, {}).get('title', '')[:40]))
        print(sid, img.mean().round(1))
    h.grid(out, f'{HERE}/singles-a.jpg', 'Film 03 · The Oracle\'s Annual Report · singles a',
           sub=f't_def = {T_DEF} s (voice-free hold after "rest in peace", LOOKS.md M2); hits {HITS}', cols=4)
