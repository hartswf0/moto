"""Film 06 (The Buck Stops Nowhere) - Stage S singles, half "a" (15 lineages, ceil-split of pools["06"]).
Every cell(c) -> 480x270 uint8 from measured inputs only (harness.ctx / plate / audio / src/asr.json).
t_def = 97.20 s: the hinge named in mutations/MUTATIONS.md ("A moment of silence..."); the line is timed:false in
cues.json, so the word is taken from the ASR (src/asr.json: 'silence' 96.95-97.47 s, segment 95.89-100.87 s).
Measured at t_def: beat 229, phase 0.72, section 8, rms 0.50, onset 0.03 (the quietest onset in the passage).
Archive frames are candidates, rights unchecked.   Run:  python3 -I sweep/06/cells_a.py
"""
import sys, os, json, math
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import harness as h

FILM = '06'; T_DEF = 97.20; W, H = 480, 270
HERE = os.path.dirname(os.path.abspath(__file__))
ASR = json.load(open(f'{h.ROOT}/src/asr.json'))[FILM]
BT = np.array(h.GRID[FILM]['beat_times']); PER = float(np.median(np.diff(BT)))
HINGE0, HINGE1, QUICK = 95.89, 100.87, 101.63          # ASR segment starts (measured)
CREAM, INK, GOLD, RED, GREY = (236, 228, 210), (22, 20, 18), (225, 185, 95), (205, 60, 50), (130, 125, 118)
CYAN = (90, 200, 220)

def F(s, b=False): return ImageFont.truetype(h.FONTB if b else h.FONT, s)
def P(i, at=0.5, query=None, w=W, hh=H): return h.plate(FILM, i, at, w=w, h=hh, query=query)
def arr(im): return np.asarray(im, np.uint8)
def gray(a): return np.asarray(a, np.float32) @ np.array([.299, .587, .114], np.float32)
def fit(a, w, hh):
    im = Image.fromarray(np.asarray(a, np.uint8)); s = max(w / im.width, hh / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1))); l, t = (im.width - w) // 2, (im.height - hh) // 2
    return im.crop((l, t, l + w, t + hh))
def crop(a, x0, y0, x1, y1):  # fractional crop of a plate
    a = np.asarray(a); hh, ww = a.shape[:2]
    return a[int(y0 * hh):int(y1 * hh), int(x0 * ww):int(x1 * ww)]
def tone(a, k=1.0, tint=(1, 1, 1)):
    g = gray(a)[..., None] * np.array(tint, np.float32) * k
    return np.clip(g, 0, 255).astype(np.uint8)
def word_at(t):
    for s in ASR:
        for w_, a, b in s['words']:
            if a <= t <= b: return w_
    return None
def curve(c, key, t):
    return float(c[key][min(int(t / c['hop_s']), len(c[key]) - 1)])
def small(d, xy, s, col=CREAM, size=9):
    d.text(xy, s, font=F(size), fill=col)

# ---------------------------------------------------------------- IOW:S013 Colloquy of Mobiles
def cell_IOW_S013(c):
    """Five hanging mirror-mobiles talk only to each other with light. Each beam angle is integrated from 60 s to t:
    free drift speed = onset(t); when a mobile is lit by another it turns back toward its partner at rate rms(t)
    (the colloquy). The coffin (the spectator's place) is lit only if a beam happens to land on it."""
    bg = tone(P(11, .5), .32, (1.0, .9, .75))
    im = Image.fromarray(bg); d = ImageDraw.Draw(im)
    X = np.array([60, 150, 240, 330, 420.]); Y = np.array([95, 70, 110, 65, 100.])
    rng = np.random.default_rng(13); a = rng.uniform(0, 2 * np.pi, 5); spd = rng.uniform(.6, 1.4, 5)
    lit = np.zeros(5); partner = -np.ones(5, int); links = 0; coffin_hits = 0
    dt = c['hop_s'] * 4; t = 60.0
    while t <= c['t']:
        on, rm = curve(c, 'onset_curve', t), curve(c, 'rms_curve', t)
        hit = -np.ones(5, int)
        for i in range(5):
            best, bj = .10, -1
            for j in range(5):
                if j == i: continue
                ang = math.atan2(Y[j] - Y[i], X[j] - X[i]); df = abs((a[i] - ang + np.pi) % (2 * np.pi) - np.pi)
                if df < best: best, bj = df, j
            hit[i] = bj
            if bj >= 0: lit[bj] = 1.0; partner[bj] = i; links += 1
            ca = math.atan2(235 - Y[i], 240 - X[i])
            if abs((a[i] - ca + np.pi) % (2 * np.pi) - np.pi) < .05: coffin_hits += 1
        for i in range(5):
            if partner[i] >= 0 and lit[i] > .2:
                k = partner[i]; tgt = math.atan2(Y[k] - Y[i], X[k] - X[i])
                a[i] += dt * 3.0 * rm * math.sin(tgt - a[i])
            else:
                a[i] += dt * spd[i] * (0.3 + 6 * on)
        lit *= .97; t += dt
    beams = Image.new('RGB', (W, H)); bd = ImageDraw.Draw(beams)
    for i in range(5):
        L = 600; ex, ey = X[i] + L * math.cos(a[i]), Y[i] + L * math.sin(a[i])
        if hit[i] >= 0: ex, ey = X[hit[i]], Y[hit[i]]
        col = (255, 220, 150) if hit[i] >= 0 else (110, 90, 60)
        bd.line([(X[i], Y[i]), (ex, ey)], fill=col, width=3 if hit[i] >= 0 else 1)
    glow = beams.filter(ImageFilter.GaussianBlur(4))
    im = Image.fromarray(np.clip(arr(im).astype(int) + arr(glow) * 1.4 + arr(beams) * .8, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(5):
        d.line([(X[i], 0), (X[i], Y[i] - 14)], fill=(150, 140, 120), width=1)
        r = 13; ca, sa = math.cos(a[i] + np.pi / 2), math.sin(a[i] + np.pi / 2)
        d.line([(X[i] - r * ca, Y[i] - r * sa), (X[i] + r * ca, Y[i] + r * sa)], fill=(230, 230, 240), width=4)
        g = int(120 + 135 * lit[i]); d.ellipse([X[i] - 5, Y[i] - 5, X[i] + 5, Y[i] + 5], fill=(g, int(g * .85), 80))
    small(d, (6, 256), f'colloquy integrated 60s->{c["t"]:.1f}s: {links} beam contacts, coffin lit {coffin_hits}x', GREY, 9)
    return arr(im)

# ---------------------------------------------------------------- PAE:049 Open-content atelier
ATELIER = [  # (plate idx, at, fractional crop, placement x,y,w) : 8 movable subjects from 8 item records
    (6, .5, (.05, .15, .98, .85), 150, 150, 200), (10, .5, (.0, .2, .85, 1.), 20, 170, 120),
    (12, .5, (.1, .0, .9, .9), 360, 20, 100), (13, .5, (.2, .1, .9, .9), 350, 160, 110),
    (7, .5, (.5, .0, .9, .5), 30, 20, 90), (8, .5, (.0, .0, 1., 1.), 140, 30, 90),
    (14, .5, (.2, .2, 1., 1.), 250, 40, 90), (16, .5, (.25, .1, .8, 1.), 410, 120, 60)]
def cell_PAE_049(c):
    """Rights-aware reservoir: 8 archive items cut out as actors, each layer tied to its record; the publish view
    (right of the measured seam) removes every layer whose rights are unchecked - which is all of them."""
    base = tone(P(9, .5), .25, (1, .92, .8)); stage = Image.fromarray(base); recs = h.plates(FILM)
    rng = np.random.default_rng(49); holes = Image.new('L', (W, H), 0); hd = ImageDraw.Draw(holes)
    for k, (i, at, cr, x, y, w) in enumerate(ATELIER):
        src = crop(P(i, at), *cr); hh = int(w * src.shape[0] / src.shape[1])
        piece = Image.fromarray(src).resize((w, hh))
        m = Image.new('L', (w, hh), 0); md = ImageDraw.Draw(m)
        pts = [(rng.uniform(0, 6), rng.uniform(0, 6)), (w - rng.uniform(0, 6), rng.uniform(0, 6)),
               (w - rng.uniform(0, 6), hh - rng.uniform(0, 6)), (rng.uniform(0, 6), hh - rng.uniform(0, 6))]
        md.polygon(pts, fill=255); m = m.filter(ImageFilter.GaussianBlur(1))
        sh = Image.new('RGB', (w, hh), (0, 0, 0)); stage.paste(sh, (x + 5, y + 6), m.point(lambda v: v // 2))
        stage.paste(piece, (x, y), m); holes.paste(255, (x, y), m)
        d = ImageDraw.Draw(stage); d.text((x + 2, y + 2), f'#{k+1}', font=F(8, True), fill=GOLD)
    checked = sum(1 for (i, *_ ) in ATELIER if recs[i].get('rights') not in (None, '', 'unknown'))
    seam = int(W * (0.62 + 0.38 * checked / 8))
    pub = arr(stage).copy(); hm = np.asarray(holes) > 60
    grey = np.full_like(pub, (58, 56, 54)); pub[hm] = grey[hm]
    out = arr(stage).copy(); out[:, seam:] = pub[:, seam:]
    im = Image.fromarray(out); d = ImageDraw.Draw(im)
    d.line([(seam, 0), (seam, H)], fill=RED, width=2)
    small(d, (seam + 4, 4), 'publish view', RED, 9)
    small(d, (seam + 4, 15), f'rights checked {checked}/8', RED, 9)
    small(d, (4, 258), 'staging: 8 subjects from 8 item records (#=record), rights unchecked', CREAM, 9)
    return arr(im)

# ---------------------------------------------------------------- ALL:069 A Movie
def cell_ALL_069(c):
    """Conner chain built from unrelated sources (stamp hand, coffin, office) is cut on motion; the measured silence
    is where A Movie puts its empty interval: the projector shows leader counting the beats to 'Make it quick'."""
    k = int(round((QUICK - c['t']) / PER))
    gz = (gray(P(6, .5)) * .18 + 20).astype(np.uint8)
    im = Image.fromarray(np.stack([gz] * 3, -1)); d = ImageDraw.Draw(im)
    cx, cy, R = 240, 108, 88
    sweep = 360 * c['beat_phase']
    d.pieslice([cx - R, cy - R, cx + R, cy + R], -90, -90 + sweep, fill=(70, 68, 64))
    for r in (R, R - 12): d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(210, 205, 195), width=2)
    d.line([(cx - R - 20, cy), (cx + R + 20, cy)], fill=(210, 205, 195)); d.line([(cx, cy - R - 10), (cx, cy + R + 10)], fill=(210, 205, 195))
    d.text((cx, cy), str(max(k, 0)), font=F(78, True), fill=(235, 232, 225), anchor='mm')
    # filmstrip at the bottom: the chain and where the interval sits in it
    y0 = 200; d.rectangle([0, y0, W, H], fill=(18, 14, 10))
    srcs = [(13, .3, 'stamp 1986'), (6, .5, 'coffin 1925'), (None, 0, 'leader'), (0, .5, 'office 1960'), (12, .6, 'censor 1946')]
    for j, (i, at, lab) in enumerate(srcs):
        x = 6 + j * 95
        fr = fit(P(i, at), 86, 52) if i is not None else Image.new('RGB', (86, 52), (60, 58, 55))
        im.paste(fr, (x, y0 + 9))
        if i is None: d.text((x + 43, y0 + 35), str(max(k, 0)), font=F(20, True), fill=CREAM, anchor='mm')
        for s in range(5): d.rectangle([x + 4 + s * 18, y0 + 2, x + 10 + s * 18, y0 + 6], fill=(200, 190, 170))
        d.text((x, y0 + 62), lab, font=F(8), fill=GOLD if i is None else GREY)
        if j: d.line([(x - 5, y0 + 8), (x - 5, y0 + 62)], fill=RED, width=1)
    small(d, (6, 4), f'empty interval at "{word_at(c["t"])}" (ASR) - {k} beats to "Make it quick" - every splice edge = editorial', CREAM, 9)
    return arr(im)

# ---------------------------------------------------------------- IOW:S014 Hummingbird
def edge_pts(a, n=1400, seed=0):
    g = gray(a); gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]; gy[1:-1] = g[2:] - g[:-2]; m = np.hypot(gx, gy)
    ys, xs = np.nonzero(m > np.percentile(m, 93)); rng = np.random.default_rng(seed)
    idx = rng.choice(len(xs), min(n, len(xs)), replace=False)
    return np.stack([xs[idx], ys[idx]], 1).astype(np.float32), np.arctan2(gy[ys[idx], xs[idx]], gx[ys[idx], xs[idx]])
def cell_IOW_S014(c):
    """Digitised drawing -> family of transforms: the coffin's traced contour breaks into pieces and re-forms as the
    clerk hall. Interpolant s = fraction of the measured hinge segment elapsed; scatter peaks mid-transform as in
    Csuri's bird. Previous film intervals ghosted; frames with no correspondence are flagged."""
    A, aa = edge_pts(P(11, .5), seed=1); B, ab = edge_pts(P(4, .5), seed=2)
    def order(p): ctr = p.mean(0); return np.argsort(np.arctan2(p[:, 1] - ctr[1], p[:, 0] - ctr[0]))
    oa, ob = order(A), order(B); n = min(len(oa), len(ob)); A, aa = A[oa[:n]], aa[oa[:n]]; B, ab = B[ob[:n]], ab[ob[:n]]
    rng = np.random.default_rng(14); scat = rng.normal(0, 1, (n, 2)) * 16
    s_now = (c['t'] - HINGE0) / (QUICK - HINGE0)
    im = Image.new('RGB', (W, H), (8, 10, 9)); d = ImageDraw.Draw(im)
    for gi, s in enumerate([s_now - .24, s_now - .16, s_now - .08, s_now]):
        s = float(np.clip(s, 0, 1)); e = s * s * (3 - 2 * s)
        p = A * (1 - e) + B * e + scat * math.sin(math.pi * s)
        th = aa * (1 - e) + ab * e + math.pi / 2
        col = (60, 140, 90) if gi < 3 else (190, 255, 200); L = 3 if gi < 3 else 4
        for (x, y), t_ in zip(p, th):
            d.line([(x - L * math.cos(t_), y - L * math.sin(t_)), (x + L * math.cos(t_), y + L * math.sin(t_))], fill=col)
    small(d, (6, 4), f's = {s_now:.2f} of the hinge segment; coffin contour -> clerk hall; {n} segments', (150, 220, 170), 9)
    small(d, (6, 256), 'ghosts = previous film intervals; intermediate frames are proposals, not recovered frames', (120, 170, 130), 9)
    return arr(im)

# ---------------------------------------------------------------- PAE:032 Forward kinematics
def cell_PAE_032(c):
    """The org chart IS the rig: board = root, manager = torso, two clerks = upper arm/forearm, the buck is a prop
    parented to the wrist. Each joint's local angle reads the onset one beat older than its parent's (a command
    arrives one level down per beat); root sway = rms. Bone lengths invariant, transforms multiplied root->leaf."""
    bg = tone(P(9, .5), .35, (1, .9, .78)); im = Image.fromarray(bg)
    paper = P(0, .5); k = c['beat_index']
    bones = [('BOARD', 70, 26), ('MANAGER', 62, 22), ('CLERK', 56, 18), ('CLERK', 48, 16)]
    def pose(kk, rms):
        angs = [0.25 * (rms - .5)]
        for depth in range(1, 4):
            b = max(0, kk - depth); on = curve(c, 'onset_curve', BT[b]) if b < len(BT) else 0
            angs.append((-1) ** depth * (0.35 + 1.4 * on))
        return angs
    def chain(angs):
        x, y, a = 240.0, 28.0, math.pi / 2; pts = [(x, y)]
        for (nm, L, wd), da in zip(bones, angs):
            a += da; x += L * math.cos(a); y += L * math.sin(a); pts.append((x, y))
        return pts, a
    for back in (3, 2, 1):
        pts, _ = chain(pose(k - back, curve(c, 'rms_curve', BT[max(0, k - back)])))
        dd = ImageDraw.Draw(im); dd.line(pts, fill=(90, 80, 65), width=2)
    pts, a_end = chain(pose(k, c['rms'])); d = ImageDraw.Draw(im)
    d.line([(240, 0), (240, 28)], fill=(170, 160, 140), width=1)
    for j, (nm, L, wd) in enumerate(bones):
        (x0, y0), (x1, y1) = pts[j], pts[j + 1]; ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        tex = Image.fromarray(crop(paper, .1 * j, .3, .1 * j + .3, .7)).resize((int(L), wd)).convert('RGBA')
        dr = ImageDraw.Draw(tex); dr.rectangle([0, 0, L - 1, wd - 1], outline=(30, 25, 20), width=1)
        dr.text((4, wd / 2), nm, font=F(8, True), fill=(30, 25, 20), anchor='lm')
        rt = tex.rotate(-ang, expand=True, resample=Image.BICUBIC)
        im.paste(rt, (int((x0 + x1) / 2 - rt.width / 2), int((y0 + y1) / 2 - rt.height / 2)), rt)
        d = ImageDraw.Draw(im); d.ellipse([x0 - 4, y0 - 4, x0 + 4, y0 + 4], fill=GOLD, outline=INK)
    xw, yw = pts[-1]; buck = Image.new('RGBA', (44, 20), (120, 150, 100, 255)); bd = ImageDraw.Draw(buck)
    bd.rectangle([1, 1, 42, 18], outline=(40, 60, 35)); bd.ellipse([16, 4, 28, 16], outline=(40, 60, 35))
    rb = buck.rotate(-math.degrees(a_end) - 90, expand=True); im.paste(rb, (int(xw - rb.width / 2), int(yw - rb.height / 2)), rb)
    d = ImageDraw.Draw(im); d.ellipse([xw - 4, yw - 4, xw + 4, yw + 4], fill=RED)
    small(d, (6, 256), f'beat {k}: joint d reads onset of beat k-d; ghosts = beats k-1..k-3; buck parented to wrist', CREAM, 9)
    return arr(im)

# ---------------------------------------------------------------- VID:LUDIC_ENGINE
def cell_VID_LUDIC(c):
    """Hot potato inside a chalk magic circle on the coffin's wood. Verb: pass, on a measured beat whose onset clears
    the median. A holder who cannot pass (the idler) is answered by the world: the buck heats and scorches the
    floor under him. The board (cheater) stands outside the circle and is never dealt in. Silence = control taken away."""
    wood = tone(P(9, .5, w=W, hh=H), .55, (1., .78, .55)); im = Image.fromarray(wood); d = ImageDraw.Draw(im)
    cx, cy, R = 220, 140, 100
    k1 = int(np.searchsorted(BT, 75.36)); k2 = c['beat_index']
    ons = np.array([float(c['onset_curve'][int(BT[b] / c['hop_s']) - 2:int(BT[b] / c['hop_s']) + 3].max()) for b in range(k1, min(k2 + 1, len(BT)))]); thr = float(np.quantile(ons, .65))
    holder, held, heat = 0, 0, np.zeros(8); passes = 0; latency = []
    for o in ons:
        if o > thr: latency.append(held); holder = (holder + 1) % 8; held = 0; passes += 1
        else: held += 1; heat[holder] += held
    scorch = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(scorch)
    pos = [(cx + R * math.cos(2 * math.pi * i / 8), cy + R * math.sin(2 * math.pi * i / 8)) for i in range(8)]
    for i, (x, y) in enumerate(pos):
        r = 8 + 4 * heat[i] ** .6; sd.ellipse([x - r, y - r, x + r, y + r], fill=int(min(255, 60 + 40 * heat[i])))
    scorch = scorch.filter(ImageFilter.GaussianBlur(6)); s = np.asarray(scorch, np.float32)[..., None] / 255
    im = Image.fromarray((arr(im) * (1 - .85 * s)).astype(np.uint8)); d = ImageDraw.Draw(im)
    gap = math.radians(40) if word_at(c['t']) else 0  # silence word measured -> breach in the circle
    for a in np.linspace(0, 2 * np.pi, 220):
        if gap and abs((a - math.pi / 2 + np.pi) % (2 * np.pi) - np.pi) < gap / 2: continue
        x, y = cx + (R + 26) * math.cos(a), cy + (R + 26) * math.sin(a); d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(235, 232, 220))
    for i, (x, y) in enumerate(pos):
        d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(200, 196, 185), outline=INK)
    x, y = pos[holder]; hot = min(1, held / 8)
    d.rectangle([x - 14, y - 7, x + 14, y + 7], fill=(int(120 + 135 * hot), int(150 - 100 * hot), int(100 - 80 * hot)), outline=INK)
    d.rectangle([405, 30, 445, 60], fill=(40, 38, 35), outline=(200, 196, 185)); small(d, (407, 62), 'board', GREY, 8)
    small(d, (6, 4), f'passes {passes} / beats {len(ons)}; holder held {held} beats into the silence; mean latency {np.mean(latency):.1f}', CREAM, 9)
    return arr(im)

# ---------------------------------------------------------------- PAE:033 Inverse kinematics
def cell_PAE_033(c):
    """A clerk on a stool reaches for the board's box with an analytic two-bone IK arm; feet are locked on the stool.
    Stool height = number of 'ask the board' lines heard by t (ASR); the box sits on the chart's top row.
    The reach residual is the measured gap between fingertip and box."""
    bg = tone(P(5, .5), .6, (1, .97, .9)); im = Image.fromarray(bg); d = ImageDraw.Draw(im)
    asks = sum(1 for s in ASR if s['t0'] <= c['t'] and 'board' in s['text'].lower())
    stool = 14 * asks; floor = 262
    box = (300, 18, 360, 46); d.rectangle(box, fill=(232, 226, 210), outline=INK, width=2)
    d.line([(308, 38), (352, 38)], fill=GREY)
    hip = (250, floor - stool - 70); sh = (hip[0], hip[1] - 62)
    d.rectangle([215, floor - stool, 285, floor - stool + 6], fill=(60, 45, 30))
    for lx in (222, 278): d.line([(lx, floor - stool + 6), (lx, floor)], fill=(60, 45, 30), width=4)
    d.line([(hip[0] - 10, hip[1]), (hip[0] - 14, floor - stool)], fill=INK, width=9)
    d.line([(hip[0] + 8, hip[1]), (hip[0] + 12, floor - stool)], fill=INK, width=9)
    for fx in (hip[0] - 14, hip[0] + 12): d.rectangle([fx - 8, floor - stool - 4, fx + 10, floor - stool], fill=RED)
    d.line([hip, sh], fill=INK, width=18); d.ellipse([sh[0] - 12, sh[1] - 34, sh[0] + 12, sh[1] - 8], fill=INK)
    L1, L2 = 46, 44; T = np.array([(box[0] + box[2]) / 2, box[3]], float); S = np.array(sh, float) + (6, 4)
    v = T - S; dist = np.linalg.norm(v); dd = min(dist, L1 + L2 - 1e-3)
    ca = (L1 ** 2 + dd ** 2 - L2 ** 2) / (2 * L1 * dd); base = math.atan2(v[1], v[0]); a1 = base - math.acos(np.clip(ca, -1, 1))
    E = S + L1 * np.array([math.cos(a1), math.sin(a1)]); Hd = S + v / dist * dd
    d.line([tuple(S), tuple(E)], fill=INK, width=8); d.line([tuple(E), tuple(Hd)], fill=INK, width=7)
    res = dist - (L1 + L2)
    if res > 0:
        for q in np.linspace(0, 1, 9)[::2]:
            a = Hd + (T - Hd) * q; b = Hd + (T - Hd) * min(1, q + .11); d.line([tuple(a), tuple(b)], fill=RED, width=2)
    if res <= 0:  # contact: the hand grips, the box does not come down (it is pinned to the chart)
        d.ellipse([T[0] - 6, T[1] - 4, T[0] + 6, T[1] + 8], fill=INK)
        for q in range(3): d.line([(box[0] - 4 - 6 * q, box[1] + 4 * q), (box[0] - 12 - 6 * q, box[1] + 4 * q)], fill=RED, width=2)
    small(d, (6, 4), f'"ask the board" heard {asks}x -> stool {stool}px; reach residual {res:.0f}px ' + ('(contact: box will not move)' if res <= 0 else ''), INK, 9)
    return arr(im)

# ---------------------------------------------------------------- PAE:014 Pose2Pose
def engrave(a, w, hh):
    g = gray(np.asarray(fit(a, w, hh))); g = np.clip((g - np.percentile(g, 3)) / (np.percentile(g, 97) - np.percentile(g, 3) + 1e-6), 0, 1); yy, xx = np.mgrid[0:hh, 0:w]
    h1 = ((xx + yy) % 5) < (1 - g) * 5; h2 = ((xx - yy) % 5) < (0.55 - g) * 6
    ink = h1 | h2 | (g < .12)
    out = np.empty((hh, w, 3), np.uint8); out[:] = (234, 224, 200); out[ink] = (58, 40, 28); return out
def feat(a): return np.asarray(Image.fromarray(np.asarray(a, np.uint8)).convert('L').resize((12, 7)), np.float32).ravel() / 255
def cell_PAE_014(c):
    """Performance transfer: recorded action = the stamping hand (1986 clip) sampled once per beat of the last 8 beats;
    target = a bank of 12 engravings (6 archive office/hand frames x 2 times). A Viterbi path (pose distance + transition
    penalty) chooses the engraving for each beat; the current beat's choice fills the frame."""
    kb = c['beat_index']; beats = list(range(kb - 7, kb + 1))
    perf = [P(13, (b % 12) / 12 + .02) for b in beats]
    bank_src = [(13, .1), (13, .6), (12, .3), (12, .8), (14, .4), (14, .9), (0, .3), (0, .8), (2, .3), (2, .8), (15, .5), (16, .5)]
    bank = [P(i, at) for i, at in bank_src]; fb = np.array([feat(b) for b in bank]); fp = np.array([feat(p) for p in perf])
    D = ((fp[:, None, :] - fb[None]) ** 2).sum(-1); Tm = ((fb[:, None] - fb[None]) ** 2).sum(-1) * .5
    cost = D[0].copy(); bp = []
    for t in range(1, len(perf)):
        tot = cost[:, None] + Tm; bp.append(tot.argmin(0)); cost = tot.min(0) + D[t]
    path = [int(cost.argmin())]
    for b in reversed(bp): path.append(int(b[path[-1]]))
    path = path[::-1]
    big = engrave(bank[path[-1]], W, 200); im = Image.new('RGB', (W, H), (30, 24, 20)); im.paste(Image.fromarray(big), (0, 0))
    d = ImageDraw.Draw(im)
    for j, (p, sel) in enumerate(zip(perf, path)):
        x = 4 + j * 59; im.paste(fit(p, 27, 30), (x, 206)); im.paste(Image.fromarray(engrave(bank[sel], 28, 30)), (x + 29, 206))
        d.text((x, 238), f'b{beats[j]} ->E{sel+1}', font=F(8), fill=GOLD if j == len(perf) - 1 else GREY)
    small(d, (6, 252), 'performance (left) -> chosen engraving (right), Viterbi over 12 drawings', GREY, 9)
    return arr(im)

# ---------------------------------------------------------------- PAE:038 Dynamic pose selection
POSES = {  # ten drawings of a bearer: (torso lean, head, armL, armR, knee) radians; name
    'stand': (0, 0, .2, -.2, 0), 'look down': (.1, .6, .2, -.2, 0), 'reach': (.25, .1, 1.3, -.2, .1),
    'pass': (.15, .1, 1.5, 1.2, .1), 'recoil': (-.3, -.3, -.6, -.9, .3), 'turn': (0, -.4, .4, .5, .2),
    'retreat': (-.2, .2, -.2, -.3, .5), 'shrug': (0, .1, 1.9, -1.9, 0), 'point': (.05, 0, 1.6, -.2, 0),
    'bow (silence)': (.55, .9, .05, -.05, .15)}
def draw_fig(d, x, y, s, p, col, w=3):
    lean, head, al, ar, kn = p
    hip = (x, y); neck = (x + s * math.sin(lean), y - s * math.cos(lean))
    d.line([hip, neck], fill=col, width=w); hx, hy = neck[0] + .35 * s * math.sin(lean + head), neck[1] - .35 * s * math.cos(lean + head)
    d.ellipse([hx - .16 * s, hy - .16 * s, hx + .16 * s, hy + .16 * s], outline=col, width=w)
    for a in (al, ar):
        d.line([neck, (neck[0] + .7 * s * math.sin(lean + math.pi - a), neck[1] - .7 * s * math.cos(lean + math.pi - a))], fill=col, width=w)
    for sg in (-1, 1):
        kx, ky = x + sg * .2 * s + kn * .3 * s, y + .5 * s
        d.line([hip, (kx, ky), (x + sg * .25 * s, y + s)], fill=col, width=w)
def cell_PAE_038(c):
    """DP over <=10 drawings: each beat of the last 16 asks for an energy (measured onset+rms) matched to pose energy;
    transitions cost by pose distance, min hold 2 beats, and the key surprise pose 'bow' is protected (forced) on
    beats inside the ASR word 'silence', so the optimizer cannot average it away."""
    names = list(POSES); V = np.array([POSES[n] for n in names]); En = np.abs(V).sum(1); En = En / En.max()
    kb = c['beat_index']; beats = list(range(kb - 15, kb + 1))
    want = np.array([min(1, curve(c, 'onset_curve', BT[b]) * 2 + .5 * curve(c, 'rms_curve', BT[b])) for b in beats])
    sil = [word_at(BT[b]) in ('silence', 'moment', 'of') for b in beats]
    n = len(names); INF = 1e9; S = [(i, 1) for i in range(n)] + [(i, 2) for i in range(n)]  # (pose, held>=)
    def unary(t, i):
        if sil[t]: return 0 if names[i] == 'bow (silence)' else INF
        return (En[i] - want[t]) ** 2
    cost = {s: unary(0, s[0]) for s in S if s[1] == 1}; back = []
    for t in range(1, len(beats)):
        nc, bk = {}, {}
        for (i, hld), v in cost.items():
            nxt = [((i, 2), v)]
            if hld >= 2 or sil[t]:
                nxt += [((j, 1), v + .3 * np.abs(V[i] - V[j]).sum()) for j in range(n) if j != i]
            for s2, val in nxt:
                val += unary(t, s2[0])
                if val < nc.get(s2, INF): nc[s2] = val; bk[s2] = (i, hld)
        cost = nc; back.append(bk)
    s = min(cost, key=cost.get); path = [s]
    for bk in reversed(back): s = bk[s]; path.append(s)
    path = [p[0] for p in path[::-1]]
    im = Image.new('RGB', (W, H), (232, 222, 198)); d = ImageDraw.Draw(im)
    for j, pk in enumerate(path[-4:-1]): draw_fig(d, 240, 150, 70, V[pk], (200, 185, 160), 3)
    draw_fig(d, 240, 150, 70, V[path[-1]], (40, 30, 24), 5)
    d.text((240, 12), names[path[-1]], font=F(11, True), fill=RED if sil[-1] else INK, anchor='mt')
    for j, pk in enumerate(path):
        x = 15 + j * 29.5; draw_fig(d, x, 236, 14, V[pk], RED if sil[j] else (60, 50, 40), 1)
    small(d, (4, 256), 'decoded path, 16 beats (red = protected key pose, min hold 2)', GREY, 9)
    return arr(im)

# ---------------------------------------------------------------- IOW:S103 Molnar Machine imaginaire
def cell_IOW_S103(c):
    """Rule sheet (Molnar, (Des)ordres): 'every box has a name' -> 8x4 chart of concentric squares; box k carries the
    rms of beat (now-31+k) and its corners are displaced by that disorder. Left: exact program (seeded). Right: the
    same rule through a simulated hand (tremor, labelled simulated). Boxes in the silence go nearly orderly."""
    im = Image.new('RGB', (W, H), (240, 236, 226)); d = ImageDraw.Draw(im)
    kb = c['beat_index']; rng = np.random.default_rng(103); trem = np.random.default_rng(7)
    for k in range(32):
        b = kb - 31 + k; dis = curve(c, 'rms_curve', BT[b]) ** 2 * 1.6 + curve(c, 'onset_curve', BT[b]) * 1.2
        col, row = k % 8, k // 8; cx, cy = 32 + col * 59, 38 + row * 62
        hand = col >= 4
        for r in range(26, 3, -5):
            pts = [(cx + sx * r + rng.normal(0, dis * 4), cy + sy * r + rng.normal(0, dis * 4)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            pts.append(pts[0])
            if not hand: d.line(pts, fill=(25, 25, 30), width=1)
            else:
                for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
                    q = [(x0 + (x1 - x0) * u + trem.normal(0, .6), y0 + (y1 - y0) * u + trem.normal(0, .6)) for u in np.linspace(0, 1, 9)]
                    d.line(q, fill=(40, 30, 90), width=1)
        if k == 31: d.rectangle([cx - 29, cy - 29, cx + 29, cy + 29], outline=RED)
    d.line([(239, 4), (239, 250)], fill=GREY)
    small(d, (6, 256), 'program (seeded)                         |  same rule, SIMULATED hand (tremor) - red = beat at t', GREY, 9)
    return arr(im)

# ---------------------------------------------------------------- IOW:S039 SAM 3D Objects
def cell_IOW_S039(c):
    """Partial evidence -> 3D candidates: the coffin's visible faces are measured from the plate (bright-pixel mask);
    its unseen back edges, floor face and interior are inferred and drawn as hypotheses only. The lid hypothesis opens
    by the hinge fraction. Nothing is drawn inside: the interior was never observed."""
    a = P(11, .5); g = gray(a); m = g > np.percentile(g, 70); ys, xs = np.nonzero(m[30:240, 20:460]); ys += 30; xs += 20
    s1, s2 = xs + ys, xs - ys
    tl = (xs[s1.argmin()], ys[s1.argmin()]); br = (xs[s1.argmax()], ys[s1.argmax()])
    tr = (xs[s2.argmax()], ys[s2.argmax()]); bl = (xs[s2.argmin()], ys[s2.argmin()])
    base = (a.astype(np.float32) * .55).astype(np.uint8); base[m] = a[m]
    im = Image.fromarray(base); d = ImageDraw.Draw(im)
    d.polygon([tl, tr, br, bl], outline=(255, 255, 255))
    depth = np.array([-34, -26.])
    back = [tuple(np.array(p) + depth) for p in (tl, tr, br, bl)]
    def dash(p, q, col, n=14):
        for u in np.linspace(0, 1, n)[::2]:
            a_ = np.array(p) + (np.array(q) - np.array(p)) * u; b_ = np.array(p) + (np.array(q) - np.array(p)) * (u + .5 / n)
            d.line([tuple(a_), tuple(b_)], fill=col, width=1)
    for p, q in zip(back, back[1:] + back[:1]): dash(p, q, CYAN)
    for p, q in zip((tl, tr, br, bl), back): dash(p, q, CYAN)
    s = float(np.clip((c['t'] - HINGE0) / (QUICK - HINGE0), 0, 1)); lift = 50 * s
    for k, (dx, col) in enumerate([(0, (255, 150, 60)), (8, (230, 90, 200)), (-8, (120, 230, 120))]):
        ang = lift * (1 + .5 * k)
        lt = [(tl[0] + dx, tl[1] - ang), (tr[0] + dx, tr[1] - ang * .4), tuple(np.array(tr) + depth), tuple(np.array(tl) + depth)]
        d.line(lt + [lt[0]], fill=col, width=1)
    st = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(st); sd.polygon([tl, tr] + [tuple(np.array(tr) + depth), tuple(np.array(tl) + depth)], fill=255)
    stp = (np.random.default_rng(39).random((H, W)) < .08) & (np.asarray(st) > 0)
    out = arr(im).copy(); out[stp] = CYAN; im = Image.fromarray(out); d = ImageDraw.Draw(im)
    small(d, (6, 4), 'white = observed outline   cyan dashed = inferred unseen surface   3 lid hypotheses', CREAM, 9)
    small(d, (6, 256), f'lid opening = hinge fraction {s:.2f}; interior: no observation, nothing completed', CREAM, 9)
    return arr(im)

# ---------------------------------------------------------------- ALL:064 Parabolas
def cell_ALL_064(c):
    """Three observations of the same falling phrase ('...watch it fall/flow', ASR spans) hang as bead chains, one bead per
    loudness frame; a fitted parabola guide (model overlay, never the boundary) is laid on each. The worst fit is left
    visibly departing. Evidence type stays explicit: loudness over time, not a thrown object."""
    bg = tone(P(6, .5), .3, (1, .95, .85)); im = Image.fromarray(bg); d = ImageDraw.Draw(im)
    spans = []
    for s in ASR:
        for i, (w_, a, b) in enumerate(s['words']):
            if w_.lower().startswith('watch') and a < c['t']: spans.append((a, s['words'][min(i + 2, len(s['words']) - 1)][2] + .6))
    spans = spans[:3]; cols = [(240, 210, 140), (150, 210, 240), (240, 140, 140)]; res = []
    for k, (a, b) in enumerate(spans):
        i0, i1 = int(a / c['hop_s']), int(b / c['hop_s']); r = np.asarray(c['rms_curve'][i0:i1]); r = np.convolve(r, np.ones(5) / 5, 'same')
        x = np.linspace(30 + k * 150, 30 + k * 150 + 130, len(r)); y = 40 + (1 - r) * 170
        co = np.polyfit(x, y, 2); fitv = np.polyval(co, x); res.append(float(np.abs(fitv - y).mean()))
        for xx, yy in zip(x, y): d.ellipse([xx - 2, yy - 2, xx + 2, yy + 2], fill=cols[k])
        d.line(list(zip(x, fitv)), fill=(255, 255, 255), width=1)
        small(d, (x[0], 228), f'{a:.1f}s  resid {res[-1]:.1f}px', cols[k], 9)
    if res:
        w = int(np.argmax(res)); small(d, (6, 4), f'guide {w+1} departs most from its source: the curve is not one formula', CREAM, 9)
    small(d, (6, 256), 'beads = measured rms frames; white = fitted parabola (hypothesis)', GREY, 9)
    return arr(im)

# ---------------------------------------------------------------- PAE:040 Video puppetry
def cell_PAE_040(c):
    """Overhead tabletop capture: paper pieces cut from archive prints carry fiducials; a hand matte (excluded) moves
    them; per-piece rigid transforms are timestamped on measured beats (piece j moves on beats with onset rank j).
    Right: the same transform stream replayed on a different set with new skins; the hand is gone."""
    im = Image.new('RGB', (W, H)); left = tone(P(9, .3), .7, (1, .85, .65)); right = tone(P(5, .5), .45, (.9, .95, 1))
    im.paste(Image.fromarray(left[:, :240]), (0, 0)); im.paste(Image.fromarray(right[:, 240:]), (240, 0))
    kb = c['beat_index']; ons = np.array([curve(c, 'onset_curve', BT[b]) for b in range(kb - 7, kb + 1)])
    skinsA = [crop(P(11, .5), .05, .2, .95, .8), crop(P(0, .5), .1, .3, .4, .9), crop(P(0, .5), .6, .3, .9, .9), crop(P(12, .5), .3, .2, .7, .6)]
    skinsB = [crop(P(10, .5), .0, .3, .9, .9), crop(P(4, .5), .2, .4, .5, .9), crop(P(3, .5), .5, .4, .8, .9), crop(P(14, .5), .4, .3, .8, .7)]
    sizes = [(110, 40), (40, 50), (40, 50), (34, 22)]
    for j in range(4):
        moves = np.argsort(-ons)[:j + 1]  # beats in which piece j was moved
        tx = 30 + 25 * len(moves) + 18 * j; ty = 50 + 45 * j - 10 * (moves.sum() % 3); rot = 12 * (moves[-1] - 3)
        for side, skins, ox in ((0, skinsA, 0), (1, skinsB, 240)):
            p = Image.fromarray(skins[j]).resize(sizes[j]).convert('RGBA')
            if side == 0:
                pd = ImageDraw.Draw(p); pd.rectangle([1, 1, 7, 7], fill=(0, 0, 0)); pd.rectangle([3, 3, 5, 5], fill=(255, 255, 255))
            r = p.rotate(rot, expand=True); im.paste(r, (int(ox + tx), int(ty)), r)
    d = ImageDraw.Draw(im)
    hx = 30 + 25 * 4 + 54 + 40; hy = 50 + 135 + 10
    d.polygon([(hx, hy), (hx + 60, hy + 70), (hx + 20, hy + 75), (hx - 30, hy + 35), (hx - 20, hy + 5)], fill=(150, 150, 150))
    small(d, (hx - 28, hy + 50), 'hand matte', (60, 60, 60), 8)
    d.line([(240, 0), (240, H)], fill=(10, 10, 10), width=3)
    small(d, (4, 4), 'capture table (fiducials)', CREAM, 9); small(d, (244, 4), 'replay: same transforms, new skins, no hand', CREAM, 9)
    return arr(im)

# ---------------------------------------------------------------- IOW:S107 Participation TV
def cell_IOW_S107(c):
    """The song is the participant's microphone: the broadcast picture (coffin, 1925) is torn line by line by the
    actual audio samples in the 1/24 s at t (line i displaced by y[t + i/(24*H)]); a Lissajous of y(t) vs y(t+5 ms)
    burns into the screen, its size = measured amplitude. In the silence, the broadcast almost holds."""
    a = h.audio(FILM); y = a['y']; sr = a['sr']; i0 = int(c['t'] * sr); n = int(sr / 24)
    seg = y[i0:i0 + n]; gain = 0.9 / (np.abs(y).max() + 1e-9)
    im = Image.new('RGB', (W, H), (34, 30, 26)); d = ImageDraw.Draw(im)
    sx, sy, sw, sh = 70, 22, 300, 220
    pic = np.asarray(fit(P(6, .5), sw, sh)); torn = np.empty_like(pic)
    for r in range(sh):
        v = seg[int(r / sh * (n - 1))] * gain; torn[r] = np.roll(pic[r], int(v * 160))
    torn = (gray(torn)[..., None] * np.array([.85, 1., .95])).clip(0, 255).astype(np.uint8)
    torn[::2] = (torn[::2] * .7).astype(np.uint8)
    lis = Image.new('RGB', (sw, sh)); ld = ImageDraw.Draw(lis); lag = int(.005 * sr)
    pts = [(sw / 2 + seg[k] * gain * 260, sh / 2 + y[i0 + k + lag] * gain * 200) for k in range(0, n - 1, 2)]
    ld.line(pts, fill=(120, 255, 170), width=1); lis = lis.filter(ImageFilter.GaussianBlur(1.2))
    scr = np.clip(torn.astype(int) + arr(lis) * 1.6, 0, 255).astype(np.uint8)
    m = Image.new('L', (sw, sh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, sw - 1, sh - 1], 26, fill=255)
    d.rounded_rectangle([sx - 22, sy - 14, sx + sw + 70, sy + sh + 14], 18, fill=(70, 58, 44))
    im.paste(Image.fromarray(scr), (sx, sy), m)
    for k in range(2): d.ellipse([sx + sw + 22, sy + 40 + k * 50, sx + sw + 52, sy + 70 + k * 50], fill=(30, 26, 22), outline=(150, 130, 100))
    d.rectangle([sx + sw + 30, sy + 160, sx + sw + 44, sy + 200], fill=(25, 25, 25))  # microphone grille
    small(d, (6, 256), f'raster torn by master samples at {c["t"]:.2f}s (peak {np.abs(seg).max()*gain:.2f} of song max)', GREY, 9)
    return arr(im)

# ---------------------------------------------------------------- OUL:teuf-teuf
def cell_OUL_teuf(c):
    """Animated history of a mechanism: same load (the coffin), same input force (measured rms energy since 'Bring the
    coffin in' 14.56 s), three substitute mechanisms - dragged, rolled on cylinders, wheeled bier. Distance = energy /
    friction. Only the best mechanism moves the coffin out of frame: the buck stops nowhere. One line from the object."""
    i0, i1 = int(14.56 / c['hop_s']), int(c['t'] / c['hop_s']); E = float(np.sum(c['rms_curve'][i0:i1] ** 2) * c['hop_s'])
    im = Image.new('RGB', (W, H), (20, 18, 16)); d = ImageDraw.Draw(im)
    coffin = Image.fromarray(crop(P(11, .5), .02, .22, .98, .78)).resize((120, 44))
    cart = Image.fromarray(crop(P(10, .5), .0, .55, .9, 1.)).resize((130, 34))
    floor = tone(P(9, .5), .5, (1, .85, .65))
    for k, (nm, mu) in enumerate([('dragged', .6), ('rolled on cylinders', .12), ('wheeled bier', .025)]):
        y0 = k * 88 + 2; band = Image.fromarray(floor[y0:y0 + 86]); im.paste(band, (0, y0)); d = ImageDraw.Draw(im)
        x = 20 + 1.5 * E / mu; base = y0 + 60
        ghost = Image.fromarray((arr(coffin) * .35).astype(np.uint8)); im.paste(ghost, (20, base - 44))
        if k == 1:
            for j in range(4):
                cxl = (x + 15 + j * 32) % (W + 200) - 20; d.ellipse([cxl - 8, base - 4, cxl + 8, base + 12], fill=(120, 90, 60), outline=INK)
        if k == 2 and x < W + 10: im.paste(cart, (int(x) - 5, base - 6))
        if x < W - 10:
            im.paste(coffin, (int(x), base - 44 - (8 if k else 0)))
        else:
            d.line([(W - 40, base - 20), (W - 4, base - 20)], fill=GOLD, width=2); d.polygon([(W - 4, base - 26), (W - 4, base - 14), (W, base - 20)], fill=GOLD)
        if k == 0: d.line([(int(x) + 120, base - 24), (W, base - 40)], fill=(200, 190, 160), width=2)
        d.text((6, y0 + 4), f'{nm}  mu={mu}  -> {min(x, 999):.0f}px', font=F(9, True), fill=CREAM)
        if k == 2: d.text((200, y0 + 4), 'coffin: "On wheels, nobody has to carry me."', font=F(9), fill=GOLD)
    small(d, (6, 258), f'same force: rms energy 14.56->{c["t"]:.1f}s = {E:.2f}', GREY, 9)
    return arr(im)

CELLS = [
    ('IOW:S013', cell_IOW_S013), ('PAE:049', cell_PAE_049), ('ALL:069', cell_ALL_069), ('IOW:S014', cell_IOW_S014),
    ('PAE:032', cell_PAE_032), ('VID:LUDIC_ENGINE', cell_VID_LUDIC), ('PAE:033', cell_PAE_033), ('PAE:014', cell_PAE_014),
    ('IOW:S103', cell_IOW_S103), ('IOW:S039', cell_IOW_S039), ('ALL:064', cell_ALL_064), ('PAE:038', cell_PAE_038),
    ('PAE:040', cell_PAE_040), ('IOW:S107', cell_IOW_S107), ('OUL:teuf-teuf', cell_OUL_teuf)]

if __name__ == '__main__':
    import traceback
    c = h.ctx(FILM, T_DEF); out = []
    meta = {r['id']: r for r in json.load(open(f'{HERE}/singles-a.json'))} if os.path.exists(f'{HERE}/singles-a.json') else {}
    only = sys.argv[1:]
    for sid, fn in CELLS:
        if only and sid not in only: continue
        try: img = fn(c)
        except Exception:
            traceback.print_exc(); img = np.zeros((H, W, 3), np.uint8)
        assert img.shape == (H, W, 3), (sid, img.shape)
        m = meta.get(sid, {}); nm = h.CAT.get(sid, {}).get('title', sid) if isinstance(h.CAT.get(sid), dict) else sid
        out.append(dict(img=img, id=sid, name=str(nm)[:40], says=f'S{m.get("strength","?")} | ' + m.get('says', ''), note=''))
    h.grid(out, f'{HERE}/singles-a.jpg', 'Film 06 The Buck Stops Nowhere - Stage S singles, half a (15)',
           sub=f't_def = {T_DEF}s  ASR word "{word_at(T_DEF)}" (hinge, MUTATIONS.md)  beat {c["beat_index"]} phase {c["beat_phase"]:.2f} rms {c["rms"]:.2f} onset {c["onset"]:.2f}', cols=4)
    print('ok')
