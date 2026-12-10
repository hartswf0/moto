"""Film 11 (The Oracle's Empty Plate) - Stage S singles, half "a" (16 lineages).
Every cell(c) -> 480x270 uint8, from measured inputs only (harness.ctx / plate / search).
t_def = 77.14 s: inside the measured line 76.24-81.18 "Somehow, the richest man was the one who brought
an empty plate." (LOOKS.md defining passage, sampled point). Archive frames are candidates, rights unchecked.
Run:  python3 -I sweep/11/cells_a.py
"""
import sys, os, json, hashlib, math
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import harness as h

FILM = '11'; T_DEF = 77.14; W, H = 480, 270
HERE = os.path.dirname(os.path.abspath(__file__))
LINES = [l for l in h.CUES[FILM]['lines'] if l.get('timed')]
CREAM, INK, GOLD, RED, GREY = (236, 228, 210), (24, 22, 20), (225, 185, 95), (200, 60, 50), (130, 125, 118)

def F(s, b=False): return ImageFont.truetype(h.FONTB if b else h.FONT, s)
def P(i, at=0.5, query=None, w=W, hh=H): return h.plate(FILM, i, at, w=w, h=hh, query=query)
def canvas(col=INK): im = Image.new('RGB', (W, H), col); return im, ImageDraw.Draw(im)
def fit(a, w, hh):
    im = Image.fromarray(np.asarray(a, np.uint8)); s = max(w / im.width, hh / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1))); l, t = (im.width - w) // 2, (im.height - hh) // 2
    return im.crop((l, t, l + w, t + hh))
def gray(a): return np.asarray(a, np.float32) @ np.array([.299, .587, .114], np.float32)
def line_at(t):
    for k, l in enumerate(LINES):
        if l['t0'] <= t <= l['t1'] + .4: return k, l
    return None, None
def beat_period(c):
    bt = np.array(h.GRID[FILM]['beat_times']); return float(np.median(np.diff(bt)))
def arr(im): return np.asarray(im, np.uint8)

# ---------------------------------------------------------------- ALL:055 Words - polysemic relay
WORDS_CHAIN = [  # (plate index or query, at, sense id, visible action) - organizing word never displayed
    (18, .8, None, 's1 tableware', 'hand sets a dish down'),
    (8, .2, None, 's2 beef cut', 'hands press the cut'),
    (2, .5, 'church offering collection plate', 's3 silver tray', 'polished, passed, held out'),
    (0, .5, 'silver plating metal electroplating', 's4 money die', 'hand engraves a die'),
    (2, .5, 'printing press plate', 's5 press', 'hand locks the type that prints paper'),
]
WORDS_EDGES = ['hand descends in both (match on downward hand)', 'flat object carried/presented',
               'metal surface catches light', 'engraving becomes printing: the die makes paper']
def cell_ALL_055(c):
    im, d = canvas((16, 14, 12))
    # measured: which sense is "on air" = beats elapsed since the line onset, one sense per beat
    k, l = line_at(c['t']); bt = np.array(h.GRID[FILM]['beat_times'])
    b0 = int(np.searchsorted(bt, l['t0'])); on = max(0, c['beat_index'] - b0) % 5
    pw = 92
    for j, (i, at, q, sense, act) in enumerate(WORDS_CHAIN):
        x = 6 + j * (pw + 2); big = (j == on)
        tile = fit(P(i, at, q), pw, 150)
        if not big: tile = Image.fromarray((arr(tile) * .45).astype(np.uint8))
        im.paste(tile, (x, 26))
        if big: d.rectangle([x - 2, 24, x + pw + 1, 177], outline=GOLD, width=2)
        d.text((x, 180), sense, font=F(9, True), fill=GOLD if big else GREY)
        d.text((x, 192), act[:22], font=F(8), fill=CREAM if big else GREY)
        if len(act) > 22: d.text((x, 202), act[22:44], font=F(8), fill=CREAM if big else GREY)
    for j, e in enumerate(WORDS_EDGES):
        x = 6 + j * (pw + 2) + pw - 4
        d.polygon([(x, 95), (x + 8, 101), (x, 107)], fill=GOLD)
    d.text((6, 6), 'SENSE GRAPH  s1 -> s5   (organizing word withheld)', font=F(10, True), fill=GOLD)
    y = 218
    for j, e in enumerate(WORDS_EDGES):
        d.text((6, y + 11 * (j % 2) if j < 2 else y + 22 + 11 * (j - 2)), f'e{j+1}: {e}', font=F(8), fill=(190, 180, 160))
    d.text((300, 218), 'pivot e4: the meal-sense turns', font=F(9, True), fill=RED)
    d.text((300, 230), 'into the sense that prints paper', font=F(9), fill=CREAM)
    d.text((300, 244), f'on air: s{on+1} = beat {c["beat_index"]-b0} of line mod 5', font=F(8), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- ALL:083 Berlin - unequal pulses
BERLIN = [(2, .5, None, 'farmer  Uruguay 1949', 16), (8, .2, None, 'butcher  Best Food In Town n.d.', 1),
          (12, .5, None, 'chef  Best Food In Town n.d.', 2), (18, .8, None, 'table  When You Grow Up n.d.', 0)]
def cell_ALL_083(c):
    im, d = canvas((12, 12, 12))
    bt = np.array(h.GRID[FILM]['beat_times']); k = c['beat_index']; hs = c['hop_s']
    onset = c['onset_curve']
    for r, (i, at, q, lab, per) in enumerate(BERLIN):
        y = 4 + r * 66
        tile = arr(fit(P(i, at, q), 150, 62)).astype(np.float32)
        if per:  # each pulse fires on its own subdivision of the measured beat grid; brightness = recency
            last = k - (k % per); age = (c['t'] - bt[last]) / (per * beat_period(c))
            tile = tile * (0.55 + 0.45 * math.exp(-3 * age))
        else: tile = tile * 0.8
        im.paste(Image.fromarray(tile.clip(0, 255).astype(np.uint8)), (4, y))
        d.text((158, y), lab, font=F(9, True), fill=GOLD if per else (150, 200, 230))
        d.text((158, y + 12), (f'pulse = 1 per {per} beat(s)' if per else 'HOLD: no pulse - resists the beat'), font=F(8), fill=CREAM)
        # raster: 12 s of history, ticks where this pulse fired, onset curve behind
        x0, x1, ya = 158, 474, y + 56
        t0 = c['t'] - 12
        i0, i1 = int(t0 / hs), int(c['t'] / hs); seg = onset[i0:i1]
        xs = np.linspace(x0, x1, len(seg))
        d.line(list(zip(xs, ya - seg * 26)), fill=(60, 58, 54), width=1)
        if per:
            for b in range(max(0, k - 80), k + 1):
                if b % per == 0 and bt[b] >= t0:
                    xx = x0 + (bt[b] - t0) / 12 * (x1 - x0); d.line([(xx, ya - 30), (xx, ya)], fill=GOLD, width=2 if per > 1 else 1)
        else:
            d.line([(x0, ya - 15), (x1, ya - 15)], fill=(150, 200, 230), width=3)
        d.line([(x1, y + 24), (x1, ya)], fill=RED)
    d.text((300, 260), 'dates differ: no single day is implied', font=F(8), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- IOW:S016 Nake - generator & counterprogram
def nake_plate(rng, d, cx, cy, r, strokes, col):
    for _ in range(strokes):
        a = rng.uniform(0, 2 * np.pi); rr = r * math.sqrt(rng.uniform()); x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * .6
        b = rng.uniform(0, np.pi); L = rng.uniform(2, r * .5)
        d.line([(x, y), (x + L * math.cos(b), y + L * math.sin(b) * .6)], fill=col)
    d.ellipse([cx - r, cy - r * .6, cx + r, cy + r * .6], outline=(60, 60, 60))
def run_rule(rule, seed, cut):
    rng = np.random.default_rng(seed); labour = rng.integers(20, 60, 3)   # farmer, butcher, chef strokes made
    if rule == 'A': kept = np.round(labour * (1 - cut)).astype(int); owner = int(labour.sum() - kept.sum())
    else: kept = labour.copy(); owner = 0  # counter-rule: strokes stay with whoever drew them
    return labour, kept, owner
def cell_IOW_S016(c):
    im, d = canvas((244, 240, 230)); cut = round(c['rms'], 2)  # measured parameter: RMS at t
    for side, rule in enumerate('AB'):
        ox = side * 240
        d.text((ox + 6, 3), ('RULE A: owner plate += cut of every stroke' if rule == 'A'
                             else 'COUNTER-RULE B: strokes stay with who drew'), font=F(7, True), fill=INK)
        for s in range(6):
            lab, kept, own = run_rule(rule, s, cut); rng = np.random.default_rng(100 + s)
            gx, gy = ox + 8 + (s % 3) * 77, 16 + (s // 3) * 74
            for w in range(3): nake_plate(rng, d, gx + 12 + w * 24, gy + 22, 11, int(kept[w]) // 3, (40, 40, 40))
            nake_plate(rng, d, gx + 36, gy + 52, 18, own // 3, RED)
            d.text((gx, gy + 64), f'seed {s}', font=F(7), fill=GREY)
        # distribution over 400 seeds: owner's share of all strokes
        sh = np.array([run_rule(rule, s, cut)[2] / run_rule(rule, s, cut)[0].sum() for s in range(400)])
        hist, _ = np.histogram(sh, bins=20, range=(0, 1)); hist = hist / hist.max()
        for b, v in enumerate(hist):
            x = ox + 10 + b * 11; d.rectangle([x, 262 - v * 92 + 0, x + 9, 262], fill=RED if rule == 'A' else (40, 40, 40))
        d.text((ox + 10, 164), f'owner share, 400 seeds: mean {sh.mean():.2f}', font=F(8, True), fill=INK)
    d.line([(240, 0), (240, 270)], fill=GREY)
    d.text((300, 180), f'cut = rms(t) = {cut}', font=F(8), fill=INK)
    d.text((300, 192), 'A: share = cut for EVERY seed -', font=F(8), fill=GREY); d.text((300, 204), 'the rule, not chance, decides', font=F(8, True), fill=RED)
    return arr(im)

# ---------------------------------------------------------------- ALL:097 Pine Point - scrapbook, lift reveals date
def cell_ALL_097(c):
    im, d = canvas((205, 190, 160))
    rng = np.random.default_rng(97); paper = (np.asarray(im, np.float32) + rng.normal(0, 6, (H, W, 1))).clip(0, 255)
    im = Image.fromarray(paper.astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((10, 6), 'Chapter 2 of 3 - "the hut"   (narrator: the song)', font=F(10, True), fill=(70, 50, 30))
    # photo 1: the table of empty plates; photo 2: the farmer
    for (i, at, x, y, rot, cap, under) in [(18, .8, 14, 28, -3, 'a table set for dinner', 'When You Grow Up (n.d.)\nthe table is laid; nobody\nsits down to eat in this shot'),
                                            (2, .5, 250, 40, 2, 'the farmer raised the cattle', 'Uruguay, 1949 - not Nebraska.\nthe cattle on this page were\nnever near Omaha')]:
        ph = fit(P(i, at), 210, 140); fr = Image.new('RGB', (222, 168), (245, 242, 232)); fr.paste(ph, (6, 6))
        ImageDraw.Draw(fr).text((8, 150), cap, font=F(9), fill=(60, 50, 40))
        under_card = Image.new('RGB', (222, 168), (250, 235, 160)); ud = ImageDraw.Draw(under_card)
        for n, t in enumerate(under.split('\n')): ud.text((10, 104 + 16 * n), t, font=F(10, n == 0), fill=(80, 30, 20))
        # measured lift: the flap is lifted by beat phase (0..1) -> reveals the annotation from the bottom
        lift = c['beat_phase'] * 0.65 if x < 200 else 0.35 + 0.3 * c['rms']
        cut = int(168 * (1 - lift)); comp = under_card.copy(); comp.paste(fr.crop((0, 0, 222, cut)), (0, 0))
        cd = ImageDraw.Draw(comp); cd.rectangle([0, cut - 3, 222, cut], fill=(150, 140, 120))
        comp = comp.rotate(rot, expand=True, fillcolor=(205, 190, 160)); im.paste(comp, (x, y))
        d = ImageDraw.Draw(im); d.rectangle([x + 80, y - 4, x + 140, y + 8], fill=(230, 225, 190))
    d.text((12, 240), 'recollection: none recorded - not reconstructed (protected)', font=F(9), fill=(120, 40, 30))
    d.text((12, 254), f'lift = beat phase {c["beat_phase"]:.2f} / rms {c["rms"]:.2f}', font=F(8), fill=(90, 70, 50))
    return arr(im)

# ---------------------------------------------------------------- ALL:094 Chuck Jones - constraint changes performance
def hand(d, x, y, a, s, sleeve, cuff=(240, 240, 235)):
    ca, sa = math.cos(a), math.sin(a)
    def p(u, v): return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    d.polygon([p(-60, -9), p(-14, -9), p(-14, 9), p(-60, 9)], fill=sleeve)
    d.polygon([p(-14, -9), p(-8, -9), p(-8, 9), p(-14, 9)], fill=cuff)
    d.polygon([p(-8, -8), p(10, -7), p(14, -2), p(14, 3), p(-8, 8)], fill=(214, 182, 150))
    d.line([p(10, -2), p(26, -2)], fill=(214, 182, 150), width=max(1, int(4 * s)))
def cell_ALL_094(c):
    im, d = canvas((30, 28, 26)); bp = beat_period(c); fr = 24
    hold = round(bp * fr * 2)  # measured: 2 beats at 150 bpm = frames held
    titles = ['1 BUSY: fidgets', '2 REDUCED: hold, one move', '3 RULE: never touches food']
    ph = c['beat_phase']
    for v in range(3):
        x0 = 4 + v * 159; d.rectangle([x0, 20, x0 + 154, 200], fill=(60, 52, 44))
        d.ellipse([x0 + 40, 120, x0 + 115, 150], fill=(238, 236, 228), outline=(160, 150, 140))  # same empty plate
        d.text((x0 + 2, 4), titles[v], font=F(8, True), fill=GOLD)
        if v == 0:
            for k in range(7):  # 7 overlapping poses inside one beat: business, no decision
                hand(d, x0 + 70 + 18 * math.sin(k * 1.9), 120 - 10 * math.cos(k * 1.3), 0.4 * math.sin(k), .9, (40 + 8 * k, 40 + 8 * k, 50 + 8 * k))
        elif v == 1:
            hand(d, x0 + 75, 110, 0.5, .9, (35, 35, 45)); d.text((x0 + 92, 60), '...', font=F(18, True), fill=CREAM)
        else:
            hand(d, x0 + 60 + 30 * ph, 128, 0.0, .9, (35, 35, 45))   # one finger slides the plate - rule obeyed
            d.line([(x0 + 118, 135), (x0 + 150, 135)], fill=RED, width=2); d.polygon([(x0 + 150, 130), (x0 + 154, 135), (x0 + 150, 140)], fill=RED)
            d.text((x0 + 6, 160), 'decision: push the empty plate', font=F(8), fill=CREAM); d.text((x0 + 6, 172), 'forward - for others to fill', font=F(8), fill=CREAM)
        # timing ribbon in frames over 4 beats
        y = 212; n = int(round(4 * bp * fr)); d.text((x0, y - 2), f'{n} fr', font=F(7), fill=GREY)
        for f in range(n):
            xx = x0 + 22 + f * 130 / n
            if v == 0: col = GOLD if f % 3 == 0 else (90, 80, 60)
            elif v == 1: col = (90, 200, 220) if hold // 2 <= f < hold // 2 + hold else (90, 80, 60)
            else: col = RED if f == n // 2 else (90, 80, 60)
            d.line([(xx, y + 2), (xx, y + 14)], fill=col, width=2)
        d.text((x0, y + 18), ['accent every 3 fr', f'hold {hold} fr (=2 beats)', 'one accent, on the beat'][v], font=F(8), fill=CREAM)
    d.text((4, 252), f'same desk, plate, pose; beat = {bp*fr:.1f} fr @24fps (measured grid). Experiments, not Jones scenes.', font=F(8), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- OUL:renzo-e-luciana - meeting window under institutional rule
def cell_OUL_renzo(c):
    im, d = canvas((232, 226, 212))
    # floor plan of the hut
    d.rectangle([20, 20, 300, 180], outline=INK, width=3); d.line([(160, 20), (160, 120)], fill=INK, width=3)
    d.text((40, 26), 'KITCHEN', font=F(9, True), fill=INK); d.text((190, 26), 'DINING ROOM', font=F(9, True), fill=INK)
    d.rectangle([150, 120, 170, 140], fill=(232, 226, 212)); d.text((120, 142), 'pass door', font=F(8), fill=INK)
    # measured clocks: each actor's shift = the measured line in which the song names them
    L = {l['text'][:12]: l for l in LINES}
    butcher = next(l for l in LINES if 'butcher made' in l['text']); chef = next(l for l in LINES if 'chef prepared' in l['text'])
    owner = next(l for l in LINES if 'empty plate' in l['text'])
    bp = beat_period(c)
    sh = {'butcher': (butcher['t0'], butcher['t1'] + 4 * bp), 'chef': (chef['t0'], chef['t1'] + 4 * bp), 'owner sightline': (owner['t0'], owner['t1'])}
    win = (max(sh['butcher'][0], sh['chef'][0]), min(sh['butcher'][1], sh['chef'][1]))
    # "late bell": the owner's sightline starts at his line; window = shared time minus exposure
    safe = (win[0], min(win[1], sh['owner sightline'][0]))
    t = c['t']; exposed = sh['owner sightline'][0] <= t <= sh['owner sightline'][1]
    # sightline cone from dining door
    ox, oy = 296, 160; col = (220, 80, 60) if exposed else (200, 200, 190)
    d.polygon([(ox, oy), (140, 60), (140, 175)], fill=col + (0,) if False else ((245, 200, 190) if exposed else (225, 222, 210)), outline=col)
    d.text((240, 165), 'OWNER', font=F(8, True), fill=RED)
    d.ellipse([ox - 6, oy - 6, ox + 6, oy + 6], fill=(30, 30, 40))
    # two workers: at t outside safe window they stand apart; inside, they meet at the pass
    if safe[0] <= t <= safe[1]: pb, pc = (150, 110), (172, 110)
    else: pb, pc = (60, 70), (110, 150)
    for (x, y), n in [(pb, 'butcher'), (pc, 'chef')]:
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(40, 90, 160)); d.text((x - 16, y + 8), n, font=F(8), fill=INK)
    d.text((310, 24), 'MeetingWindow =', font=F(10, True), fill=INK)
    d.text((310, 38), 'time n place n access n not-seen', font=F(8), fill=INK)
    # timeline
    t0, t1 = 64, 82; X = lambda tt: 20 + (tt - t0) / (t1 - t0) * 440
    for r, (n, (a, b)) in enumerate(sh.items()):
        y = 196 + r * 14; d.text((310 if False else 20, y - 1), n, font=F(8), fill=INK)
        d.rectangle([X(a), y + 2, X(b), y + 9], fill=(220, 80, 60) if 'owner' in n else (40, 90, 160))
    y = 196 + 3 * 14; d.text((20, y - 1), 'safe window', font=F(8, True), fill=INK)
    if safe[1] > safe[0]: d.rectangle([X(safe[0]), y + 2, X(safe[1]), y + 9], fill=(60, 160, 80))
    d.line([(X(t), 190), (X(t), 262)], fill=INK, width=2)
    d.text((310, 60), f'butcher {sh["butcher"][0]:.1f}-{sh["butcher"][1]:.1f}s', font=F(8), fill=INK)
    d.text((310, 72), f'chef {sh["chef"][0]:.1f}-{sh["chef"][1]:.1f}s', font=F(8), fill=INK)
    d.text((310, 84), f'owner looks {sh["owner sightline"][0]:.2f}s', font=F(8), fill=RED)
    d.text((310, 100), f'safe: {safe[0]:.1f}-{safe[1]:.1f}s', font=F(9, True), fill=(30, 120, 60))
    d.text((310, 120), 'at t: ' + ('EXPOSED - window closed;' if exposed else 'unseen'), font=F(9, True), fill=RED if exposed else INK)
    if exposed: d.text((310, 134), 'they stand apart, working', font=F(8), fill=INK)
    return arr(im)

# ---------------------------------------------------------------- PAE:013 Willett - secondary motion
def simulate_receipt(c, mode, n=7, L=10.0):
    """primary: the plate is carried bar by bar - its target jumps to +-120 px at every bar line of the measured
    beat grid (4 beats), approached with a stiff critically-damped follow whose gain is the measured RMS; then it stops.
    secondary: a hanging paper receipt (Verlet chain, spring-damper, gravity) on the plate rim. Returns x(t), chain, trail."""
    bt = np.array(h.GRID[FILM]['beat_times']); t = c['t']; hs = 1 / 240.0; rms = c['rms_curve']
    def target(tt):
        k = int(np.searchsorted(bt, tt)) - 1; return 120.0 if (k // 4) % 2 == 0 else -120.0
    x, v = target(t - 4), 0.0
    pts = np.array([[x, k * L] for k in range(n + 1)], float); prev = pts.copy(); xs = []
    damp = 0.06; tt = t - 4
    while tt < t:
        g = 40 + 260 * rms[min(len(rms) - 1, int(tt / c['hop_s']))]
        a = g * (target(tt) - x) - 2 * math.sqrt(g) * v; v += a * hs; x += v * hs; xs.append(x); tt += hs
        if mode == 'tuned':
            pts[0] = [x, 0]; nxt = pts + (pts - prev) * (1 - damp) + np.array([0, 600.0]) * hs * hs; nxt[0] = [x, 0]; prev = pts; pts = nxt
            for _ in range(4):
                for k in range(1, n + 1):
                    dv = pts[k] - pts[k - 1]; ln = np.linalg.norm(dv) + 1e-9
                    pts[k] = pts[k - 1] + dv / ln * L * (0.98 if ln < L else 1.0) if k else pts[k]
    if mode == 'none': pts = np.array([[x, k * L] for k in range(n + 1)])
    if mode == 'generic': pts = np.array([[x + 9 * math.sin(t * 7 + k * .8) * k / n, k * L] for k in range(n + 1)])
    return x, pts, np.array(xs)
def cell_PAE_013(c):
    im, d = canvas((22, 22, 26))
    for r, mode in enumerate(['none', 'generic', 'tuned']):
        y = 4 + r * 84; x, pts, xs = simulate_receipt(c, mode)
        cx = 240 + x
        d.text((6, y), {'none': 'A  no secondary motion', 'generic': 'B  generic sine wobble', 'tuned': 'C  tuned paper receipt (Verlet, gravity, damping)'}[mode], font=F(8, True), fill=GOLD if mode == 'tuned' else GREY)
        for k, xx in enumerate(xs[::40]):  # ghost trail of the primary trajectory, last 4 s
            d.ellipse([240 + xx - 3, y + 22, 240 + xx + 3, y + 26], fill=(55 + k // 2, 55 + k // 2, 65 + k // 2))
        d.ellipse([cx - 34, y + 18, cx + 34, y + 30], fill=(236, 234, 226), outline=(150, 150, 150))
        hp = [(cx + 30 + p[0] - pts[0][0], y + 26 + p[1]) for p in pts]
        for p0, p1 in zip(hp[:-1], hp[1:]): d.line([p0, p1], fill=(245, 225, 160), width=6)
        d.text((hp[-1][0] + 5, hp[-1][1] - 6), 'receipt', font=F(7), fill=(245, 225, 160))
    d.text((6, 250), 'primary: plate stepped bar-by-bar on the measured grid, gain = rms(t); the empty plate carries', font=F(7), fill=GREY)
    d.text((6, 260), 'nothing - only the workers\' receipt shows it was moved, lagging and settling', font=F(7), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- OUL:monsieur-ripois - interested confession
def cell_OUL_ripois(c):
    im, d = canvas((18, 17, 16))
    # TELLING (perspective): the speaker's flashback - the dinner as he'd have it remembered
    fl = np.asarray(fit(P(20, .2), 230, 150), np.float32); g = gray(fl)[..., None]
    fl = (g * np.array([1.05, .95, .78]))  # sepia = marked as recollection
    im.paste(Image.fromarray(fl.clip(0, 255).astype(np.uint8)), (8, 30))
    for k in range(0, 230, 8): d.line([(8 + k, 30), (12 + k, 30)], fill=CREAM); d.line([(8 + k, 180), (12 + k, 180)], fill=CREAM)
    d.text((8, 6), 'TELLING (perspective, unsupported)', font=F(9, True), fill=CREAM)
    d.text((8, 18), 'claim c7: "I brought the plate."', font=F(9), fill=GOLD)
    d.text((8, 184), 'recollected image: Foundation Foods n.d.', font=F(8), fill=GREY)
    # EVENT LEDGER independent of telling: material traces, each an archive interval
    d.text((250, 6), 'EVENT LEDGER (traces, independent)', font=F(9, True), fill=CREAM)
    rows = [(2, .5, 'e1 cattle raised', 'Uruguay 435.2-443.6s'), (8, .2, 'e2 cut made', 'Best Food 245.7-256.3s'),
            (12, .5, 'e3 dinner cooked', 'Best Food 626.2-639.7s'), (None, 0, 'e4 plate brought', 'trace: the plate only - empty')]
    for r, (i, at, ev, src) in enumerate(rows):
        y = 24 + r * 40
        if i is not None: im.paste(fit(P(i, at), 56, 36), (250, y))
        else: d.ellipse([254, y + 6, 302, y + 30], outline=CREAM)
        d.text((312, y + 2), ev, font=F(9, True), fill=CREAM); d.text((312, y + 16), src, font=F(8), fill=GREY)
    # the hidden consequential gesture & listener state
    d.rectangle([8, 200, 472, 264], outline=GOLD)
    d.text((14, 204), 'hidden gesture: the telling cuts from e1 straight to the table; e2, e3 are skipped', font=F(8), fill=CREAM)
    d.text((14, 218), 'LISTENER  hears: "brought an empty plate"  sees: three hands in the ledger', font=F(8), fill=CREAM)
    d.text((14, 232), 'infers: the plate was the only thing he carried -> claim c7 is true and damning', font=F(8, True), fill=GOLD)
    d.text((14, 246), f'(lyric at t={c["t"]:.2f}s, measured; a confession that works as an accusation)', font=F(8), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- ALL:081 Human - two complete accounts, interval of scale
def cell_ALL_081(c):
    im, d = canvas((8, 8, 8))
    mid = fit(P(3, .5), 200, 270); im.paste(mid, (140, 0))
    A = [l['text'] for l in LINES if 64 <= l['t0'] < 81]  # workers' account, complete, as sung
    claim = next(l['text'] for l in LINES if 'paper made the dinner' in l['text'])
    def wr(txt, x, w, col):
        y = 10
        for line in txt:
            for s in h._wrap(line, w): d.text((x, y), s, font=F(8), fill=col); y += 11
            y += 5
    wr(A, 4, 26, CREAM)
    d.text((344, 10), 'the counter-account', font=F(8, True), fill=GOLD)
    d.text((344, 22), '(named by the song;', font=F(8), fill=GREY); d.text((344, 33), ' never spoken in first', font=F(8), fill=GREY)
    d.text((344, 44), ' person - refused to', font=F(8), fill=GREY); d.text((344, 55), ' invent it):', font=F(8), fill=GREY)
    d.text((344, 75), '"the paper made', font=F(10, True), fill=GOLD); d.text((344, 89), ' the dinner"', font=F(10, True), fill=GOLD)
    bp = beat_period(c); d.text((150, 252), f'interval: wide, unrelated, 12 s = {12/bp:.0f} beats', font=F(8), fill=CREAM)
    d.text((150, 4), 'Uruguay 1949 (wide)', font=F(8), fill=CREAM)
    d.text((344, 236), 'no testimony exists in', font=F(8), fill=RED); d.text((344, 248), 'corpus: STRENGTH 1', font=F(8), fill=RED)
    return arr(im)

# ---------------------------------------------------------------- IOW:S119 Library of Babel
BAB = ' abcdefghijklmnopqrstuvwxyz,.'
def babel_addr(s, L):
    s = (s.lower() + ' ' * L)[:L]; n = 0
    for ch in s: n = n * len(BAB) + BAB.index(ch if ch in BAB else ' ')
    return n
def babel_text(n, L):
    out = []
    for _ in range(L): out.append(BAB[n % len(BAB)]); n //= len(BAB)
    return ''.join(reversed(out))
def cell_IOW_S119(c):
    im, d = canvas((30, 26, 20)); L = 64
    line = c['lyric'] or ''; a = babel_addr(line, L); assert babel_text(a, L).rstrip() == (line.lower()).rstrip()
    # hexagon gallery wall: shelves of books, each a neighbouring address
    for y in range(6):
        d.rectangle([6, 20 + y * 34, 474, 22 + y * 34], fill=(90, 70, 40))
        for x in range(42):
            b = (x * 7 + y * 13) % 5; d.rectangle([10 + x * 11, 24 + y * 34 + b, 18 + x * 11, 52 + y * 34], fill=(70 + 10 * b, 50 + 6 * b, 30))
    shelf = [('book #0', babel_text(0, L)), ('lyric(t) - 1', babel_text(a - 1, L)), ('lyric(t)', babel_text(a, L)),
             ('lyric(t) + 29^20', babel_text(a + 29 ** 20, L)), ('random', babel_text(int(np.random.default_rng(119).integers(0, 2**62)) * 29 ** 30, L))]
    d.rectangle([4, 100, 476, 214], fill=(238, 230, 210))
    for r, (lab, tx) in enumerate(shelf):
        y = 104 + r * 22; col = RED if lab == 'lyric(t)' else INK
        d.text((8, y), lab, font=F(8, True), fill=col)
        d.text((92, y), '|' + tx.replace(' ', '·')[:64] + '|', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 9), fill=col)
    d.text((92, 104 + 11), 'the empty plate: every symbol blank. The richest book is address 0.', font=F(8), fill=GREY)
    digits = len(str(a))
    d.text((6, 3), f'address(lyric) = {str(a)[:18]}...  ({digits} digits, base 29, L={L}: bijective)', font=F(9, True), fill=GOLD)
    d.text((6, 220), f'random-traversal hit probability for this line: 29^-{L} = 10^-{L*math.log10(29):.0f}', font=F(9), fill=CREAM)
    d.text((6, 234), 'search cost: an index finds it in 1 lookup, a walker never. Neighbours (+-1) are coincidence,', font=F(8), fill=CREAM)
    d.text((6, 246), 'not meaning. The address encodes the line; it does not know it.', font=F(8), fill=CREAM)
    return arr(im)

# ---------------------------------------------------------------- OUL:moins-d'un-quart - same art bytes x4, balloons change it
def cell_OUL_moins(c):
    im, d = canvas((250, 248, 240))
    art = fit(P(18, .8), 112, 150); raw = np.asarray(art).tobytes(); hsh = hashlib.sha1(raw).hexdigest()[:10]
    k, cur = line_at(c['t'])
    bal = [l['text'] for l in LINES if 'farmer raised' in l['text'] or 'Everybody had a hand' in l['text']]
    texts = [None, 'The farmer raised the cattle, the butcher made the cut,', 'Everybody had a hand in making something great;', cur['text'] if cur else '']
    hashes = []
    for p in range(4):
        x = 6 + p * 118; panel = art.copy(); hashes.append(hashlib.sha1(np.asarray(panel).tobytes()).hexdigest()[:10])
        im.paste(panel, (x, 56)); d.rectangle([x - 1, 55, x + 112, 206], outline=INK, width=2)
        if texts[p]:
            lines = h._wrap(texts[p], 20); bh = 12 * len(lines) + 8
            d.rounded_rectangle([x, 4, x + 112, 4 + bh], radius=8, fill='white', outline=INK, width=2 if p == 3 else 1)
            d.polygon([(x + 50, 4 + bh), (x + 60, 4 + bh), (x + 70, 60)], fill='white', outline=INK)
            for n, s in enumerate(lines): d.text((x + 5, 7 + 12 * n), s, font=F(8, p == 3), fill=RED if p == 3 else INK)
        else: d.text((x + 30, 20), '(wordless)', font=F(8), fill=GREY)
    d.text((6, 212), f'art raster sha1 per panel: {" ".join(hashes)}', font=F(8), fill=INK)
    d.text((6, 224), 'equal: ' + str(len(set(hashes)) == 1) + ' - the picture never changes; the hands at the table', font=F(8, True), fill=INK)
    d.text((6, 236), 'were always laying plates for someone else. Last balloon = lyric of record at t.', font=F(8), fill=INK)
    d.text((6, 250), 'art: When You Grow Up n.d. (archive candidate, rights unchecked)', font=F(7), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- IOW:S036 VideoRAG - interval citations, false links
def cell_IOW_S036(c):
    im, d = canvas((14, 16, 20))
    q = 'an empty dinner plate on a table'
    hits = [p for p in h.plates(FILM) if p['query'] == q]
    d.text((6, 4), f'query(lyric t={c["t"]:.2f}): "who brought an empty plate"  -> entity: plate, man', font=F(8, True), fill=GOLD)
    judged = {'When You Grow Up': 'plate: YES  man: no', 'Great Railroad at Work, A (Part I)': 'FALSE LINK (rail yard)',
              'Foundation Foods': 'plate: yes, full  man: diner', 'POTTERY, ca. 1926': 'plate: ware, not dinner',
              'Challenge of the Future': 'FALSE LINK (derrick)', 'Best Food In Town': 'plate: crackers, not empty'}
    for j, p in enumerate(hits[:6]):
        x = 6 + (j % 3) * 158; y = 20 + (j // 3) * 112
        i = h.plates(FILM).index(p); im.paste(fit(P(i, .5), 150, 76), (x, y))
        v = judged.get(p['title'], '?'); bad = 'FALSE' in v
        d.rectangle([x, y, x + 149, y + 75], outline=RED if bad else (90, 160, 90), width=2)
        d.text((x, y + 78), f'{p["title"][:26]}', font=F(8, True), fill=CREAM)
        d.text((x, y + 89), f'[{p["in"]:.1f}-{p["out"]:.1f}s] score {p.get("score", 0):.3f}', font=F(7), fill=GREY)
        d.text((x, y + 99), v, font=F(8), fill=RED if bad else (140, 210, 140))
    nf = sum('FALSE' in judged.get(p['title'], '') for p in hits[:6])
    d.text((6, 246), f'false joins {nf}/6.  missed evidence: 0 intervals show the man who brought the plate.', font=F(8, True), fill=GOLD)
    d.text((6, 258), 'the archive answers the plate; the owner is absent from every cited interval', font=F(8), fill=CREAM)
    return arr(im)

# ---------------------------------------------------------------- PAE:027 Remotion - film = f(scene, t, seed)
def comp(scene, frame, w, hh):
    im = Image.new('RGB', (w, hh), tuple(scene['bg'])); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(scene['seed'] + frame); r = min(w, hh) * .32
    cx, cy = w / 2, hh * .55; d.ellipse([cx - r, cy - r * .55, cx + r, cy + r * .55], fill=(240, 238, 230), outline=(120, 120, 120))
    for _ in range(scene['crumbs']): d.point((cx + rng.normal(0, r * .3), cy + rng.normal(0, r * .1)), fill=(90, 70, 50))
    for n, s in enumerate(h._wrap(scene['text'], 22 if w < hh else 40)): d.text((8, 8 + 13 * n), s, font=F(10, True), fill=GOLD)
    return im
def cell_PAE_027(c):
    im, d = canvas((20, 20, 24)); fr = int(round(c['t'] * 24))
    scene = dict(seed=27, bg=[30, 26, 22], crumbs=0, text=c['lyric'] or '')
    a1 = comp(scene, fr, 192, 108); a2 = comp(scene, fr, 192, 108); p1 = comp(scene, fr, 76, 135)
    im.paste(a1, (6, 22)); im.paste(p1, (206, 22))
    h1 = hashlib.sha1(a1.tobytes()).hexdigest()[:12]; h2 = hashlib.sha1(a2.tobytes()).hexdigest()[:12]
    d.text((6, 4), f'frame {fr} = round(t*24)   composition(scene, frame, seed=27)', font=F(9, True), fill=GOLD)
    d.text((6, 134), f'landscape render #1 sha1 {h1}', font=F(8), fill=CREAM); d.text((6, 146), f'landscape render #2 sha1 {h2}  ' + ('MATCH' if h1 == h2 else 'DIFF'), font=F(8), fill=(140, 210, 140))
    man = json.dumps(dict(seed=27, crumbs=0, text='lyric@t', cuts=[int(round(l['t0'] * 24)) for l in LINES if 67 <= l['t0'] <= 82]))
    for n, s in enumerate(h._wrap(man, 34)): d.text((292, 22 + 11 * n), s, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 8), fill=CREAM)
    d.text((292, 120), 'crumbs: 0 -- by manifest,', font=F(8, True), fill=RED); d.text((292, 132), 'for every seed and size', font=F(8), fill=RED)
    d.text((6, 170), 'cuts land on specified frames (measured line onsets):', font=F(8), fill=CREAM)
    cuts = [(int(round(l['t0'] * 24)), l['text'][:20]) for l in LINES if 67 <= l['t0'] <= 82]
    for n, (f, s) in enumerate(cuts): d.text((6 + (n % 2) * 236, 184 + 12 * (n // 2)), f'f{f}  {s}', font=F(8), fill=GOLD if f <= fr else GREY)
    d.text((6, 250), 'the empty plate is a deterministic constant: no seed can put food on it', font=F(8, True), fill=CREAM)
    return arr(im)

# ---------------------------------------------------------------- IOW:S043 Seeing Double - original vs emulation, separate equivalences
def cell_IOW_S043(c):
    im, d = canvas((240, 236, 226))
    orig = fit(P(8, .2), 228, 150); og = gray(orig)
    # emulation: the dinner rebuilt from paper - each 6x6 block replaced by a printed price numeral sized by its luminance
    emu = Image.new('L', (228, 150), 245); ed = ImageDraw.Draw(emu)
    for y in range(0, 150, 8):
        for x in range(0, 228, 7):
            v = og[y:y + 8, x:x + 7].mean(); ed.text((x, y - 1), '$' if v < 70 else ('5' if v < 120 else ('1' if v < 180 else '.')), font=F(7), fill=int(min(170, v * .7)))
    emu = emu.convert('RGB')
    im.paste(orig, (6, 22)); im.paste(emu, (246, 22))
    a = og[::6, ::6]; b = gray(emu)[::6, ::6]
    b2 = np.asarray(emu.convert('L').filter(ImageFilter.GaussianBlur(4)), np.float32)[::6, ::6]
    corr = float(np.corrcoef(a.ravel(), b2.ravel())[0, 1])
    d.text((6, 4), 'ORIGINAL  Best Food In Town 245.7s', font=F(9, True), fill=INK); d.text((246, 4), 'EMULATION  "the paper made the dinner"', font=F(9, True), fill=INK)
    rows = [('perceptual (blur-4 luminance corr.)', f'{corr:.2f}', 'measured'), ('runtime: feeds a person', 'original yes / emulation no', 'behavioural'),
            ('provenance: whose hands', 'butcher / printer', 'contextual'), ('visitor verdict', '- not collected -', 'left open')]
    for r, (k, v, kind) in enumerate(rows):
        y = 182 + r * 20; d.rectangle([6, y, 474, y + 18], outline=(170, 165, 150))
        d.text((10, y + 3), k, font=F(9, True), fill=INK); d.text((230, y + 3), v, font=F(9), fill=RED if 'no' in v else INK); d.text((410, y + 3), kind, font=F(8), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- IOW:S072 SceneScript - frame -> architectural commands
def cell_IOW_S072(c):
    src = np.asarray(fit(P(14, .2), 300, 200), np.float32); g = gray(src)
    gx = np.abs(np.diff(g, axis=1, prepend=g[:, :1])); gy = np.abs(np.diff(g, axis=0, prepend=g[:1]))
    im = Image.new('RGB', (W, H), (12, 14, 18)); im.paste(Image.fromarray((src * .55).astype(np.uint8)), (0, 0)); d = ImageDraw.Draw(im)
    # "point cloud" = strong-gradient pixels (pseudo-geometry, no depth: hypothesis only)
    ys, xs = np.where((gx + gy) > 60)
    for x, y in list(zip(xs, ys))[::9]: d.point((int(x), int(y)), fill=(90, 200, 230))
    colp = gx.sum(0); rowp = gy.sum(1)
    def peaks(p, n, sep):
        out = []
        for i in np.argsort(p)[::-1]:
            if all(abs(i - o) > sep for o in out): out.append(int(i))
            if len(out) == n: break
        return sorted(out)
    vx = peaks(colp[5:-5], 4, 25); hy = peaks(rowp[5:-5], 2, 30)
    cmds = []
    for k, x in enumerate(vx): x += 5; d.line([(x, 0), (x, 200)], fill=GOLD, width=2); cmds.append(f'make_wall(id={k}, x={x}, h=200)')
    for k, y in enumerate(hy): y += 5; d.line([(0, y), (300, y)], fill=(230, 120, 60), width=2); cmds.append(f'make_edge(id={k}, y={y})')
    cmds.append('make_door(wall=1, ...)  # hypothesis')
    cmds.append('make_owner(...)        # NO SUCH COMMAND')
    for n, s in enumerate(cmds): d.text((306, 6 + 13 * n), s, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 8), fill=RED if 'NO SUCH' in s else CREAM)
    # top-down plan
    d.rectangle([306, 150, 474, 262], outline=CREAM)
    for x in vx: d.line([(306 + x * 168 / 300, 150), (306 + x * 168 / 300, 262)], fill=GOLD)
    d.text((310, 240), '"Warren owned the hut":', font=F(8, True), fill=RED); d.text((310, 251), 'ownership has no geometry', font=F(8), fill=RED)
    d.text((4, 204), 'Best Food In Town 171.0-190.4s: chef at range', font=F(8), fill=CREAM)
    d.text((4, 218), f'{len(xs)} gradient points (pseudo-cloud, no depth), {len(vx)} walls, {len(hy)} edges', font=F(8), fill=GREY)
    d.text((4, 232), 'inferred room = hypothesis; closure not tested (single view)', font=F(8), fill=GREY)
    d.text((4, 246), 'the language can rebuild the kitchen the chef works in,', font=F(8), fill=CREAM)
    d.text((4, 257), 'but cannot write down who owns it.', font=F(8), fill=CREAM)
    return arr(im)

# ---------------------------------------------------------------- ALL:109 Global Remake - distributed shot score
SCORE = [('1 approach: hand to the animal/meat', [(2, .5, 'Uruguay'), (5, .5, 'Legacy for Wings')]),
         ('2 alter: the cut', [(8, .2, 'Best Food (cut)'), (11, .5, 'Master Hands')]),
         ('3 prepare: heat', [(12, .5, 'Best Food (chef)'), (15, .5, 'Incredible Egg')]),
         ('4 present: the plate', [(18, .8, 'When You Grow Up'), (23, .5, 'Best Food (plate)')])]
def cell_ALL_109(c):
    im, d = canvas((20, 18, 16))
    # recorded selection rule (measured): edition = parity of the beat index at each shot's line onset
    bt = np.array(h.GRID[FILM]['beat_times'])
    onsets = [l['t0'] for l in LINES if 67 <= l['t0'] < 77][:4] + [l['t0'] for l in LINES if l['t0'] >= 76.2][:1]
    for s, (act, alts) in enumerate(SCORE):
        x = 4 + s * 119; tt = onsets[min(s, len(onsets) - 1)]; bi = int(np.searchsorted(bt, tt)); pick = bi % 2
        d.text((x, 2), act[:24], font=F(8, True), fill=GOLD)
        for a, (i, at, nm) in enumerate(alts):
            tile = fit(P(i, at), 114, 84)
            if a != pick: tile = Image.fromarray((arr(tile) * .35).astype(np.uint8))
            y = 16 + a * 104; im.paste(tile, (x, y))
            if a == pick: d.rectangle([x - 1, y - 1, x + 114, y + 84], outline=GOLD, width=2)
            d.text((x, y + 86), nm, font=F(8), fill=CREAM if a == pick else GREY)
        d.text((x, 226), f'beat {bi} -> ed.{"AB"[pick]}', font=F(8), fill=CREAM)
    d.text((4, 242), 'score: same 4 actions, sources from different films; selection rule = beat parity at line onset', font=F(8), fill=GREY)
    d.text((4, 254), 'every edition ends on a plate nobody in the score brought', font=F(8, True), fill=RED)
    return arr(im)

CELLS = [
    ('ALL:055', cell_ALL_055), ('ALL:083', cell_ALL_083), ('IOW:S016', cell_IOW_S016), ('ALL:097', cell_ALL_097),
    ('ALL:094', cell_ALL_094), ('OUL:renzo-e-luciana', cell_OUL_renzo), ('PAE:013', cell_PAE_013),
    ('OUL:monsieur-ripois', cell_OUL_ripois), ('ALL:081', cell_ALL_081), ('IOW:S119', cell_IOW_S119),
    ('OUL:moins-dun-quart-de-seconde-pour-vivre', cell_OUL_moins), ('IOW:S036', cell_IOW_S036),
    ('PAE:027', cell_PAE_027), ('IOW:S043', cell_IOW_S043), ('IOW:S072', cell_IOW_S072), ('ALL:109', cell_ALL_109)]

if __name__ == '__main__':
    import traceback
    c = h.ctx(FILM, T_DEF); out = []
    meta = {r['id']: r for r in json.load(open(f'{HERE}/singles-a.json'))} if os.path.exists(f'{HERE}/singles-a.json') else {}
    for sid, fn in CELLS:
        try: img = fn(c)
        except Exception:
            traceback.print_exc(); img = np.zeros((H, W, 3), np.uint8)
        assert img.shape == (H, W, 3), (sid, img.shape)
        m = meta.get(sid, {})
        out.append(dict(img=img, id=sid, name=h.CAT[sid]['title'][:40], says=f'S{m.get("strength","?")} | ' + m.get('says', ''), note=''))
    h.grid(out, f'{HERE}/singles-a.jpg', 'Film 11 The Oracle\'s Empty Plate - Stage S singles, half a (16)',
           sub=f't_def = {T_DEF}s  "{c["lyric"]}"  beat {c["beat_index"]} phase {c["beat_phase"]:.2f} rms {c["rms"]:.2f}  (LOOKS.md defining passage, measured)', cols=4)
    print('ok')
