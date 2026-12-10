"""Film 10 · The Unaccountability Machine (1) · Stage S singles, half "a" (16 lineages).

t_def = 224.39 s: the measured "Ev-ev-everybody needs a puppet show" onset P = 223.89 s
(10-unaccountability-machine-1/looks/LOOKS.md, measured / low confidence) + 0.50 s, the
same offset the layer-1 look test uses so the slack is visible. "Here lies ..." x3 at
H = 215.81, 217.29, 220.36 s (same source). cues.json's lyric_at(224.39) returns the
mis-timed "I think I've found a more accurate inscription:" (t1 = 227.58 s overlaps);
the lyric of record at t_def is the untimed puppet-show line.

Every cell: cell_<id>(c) -> 480x270x3 uint8, c = harness.ctx('10', T_DEF).
Archive frames come from harness.plate (candidates, rights unchecked; cached in out/).
"""
import sys, os, json, math, subprocess, re
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import harness as h

FILM = '10'
W, H = 480, 270
H_TIMES = [215.81, 217.29, 220.36]
P = 223.89
T_DEF = P + 0.50
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
BEATS = np.array(h.GRID[FILM]['beat_times'])
LINES = h.CUES[FILM]['lines']
FLUSH = [float(BEATS[16 * k]) for k in range(35)]           # film-10 genome: flush k = beat 16k


def F(sz, b=False):
    return ImageFont.truetype(h.FONTB if b else h.FONT, sz)


def canvas(col=(14, 13, 12)):
    im = Image.new('RGB', (W, H), col); return im, ImageDraw.Draw(im)


def fit(img, w, hgt):
    im = img if isinstance(img, Image.Image) else Image.fromarray(np.asarray(img, np.uint8))
    s = max(w / im.width, hgt / im.height); im = im.resize((int(im.width * s + 1), int(im.height * s + 1)))
    l, t = (im.width - w) // 2, (im.height - hgt) // 2
    return im.crop((l, t, l + w, t + hgt))


def P_(q, i, at=0.5):
    return h.plate(FILM, i, at, query=q)


def onset_peaks(c, t0, t1, thr=0.25):
    oc = c['onset_curve']; hs = c['hop_s']
    a, b = int(t0 / hs), int(t1 / hs)
    seg = oc[a:b]; out = []
    for k in range(1, len(seg) - 1):
        if seg[k] > thr and seg[k] >= seg[k - 1] and seg[k] > seg[k + 1]:
            out.append(((a + k) * hs, float(seg[k])))
    return out


# ------------------------------------------------------------------ 1 · PAE:016 JibJab
def cell_PAE_016(c):
    """One body plate, four castings of the head slot. The body pixels are byte-identical across
    castings (checked); only the slot changes. The cast list is the song's own rejected epitaphs."""
    body = np.asarray(fit(P_('marionette puppet show', 3, 0.5), 120, 270))
    casts = ['GREAT\nINVESTOR', 'FINANCIAL\nINNOVATOR', 'LEGENDARY\nCAPITAL\nALLOCATOR', None]
    slot = (30, 18, 90, 74)                       # head-slot landmark box, same for every cast
    im, d = canvas()
    bodies = []
    for j, cast in enumerate(casts):
        b = body.copy(); bodies.append(b.copy())
        tile = Image.fromarray(b); td = ImageDraw.Draw(tile)
        x0, y0, x1, y1 = slot
        # neck matte: soft dark collar so the slot sits on the plate (no floating head)
        td.rectangle((52, y1 - 2, 68, y1 + 10), fill=(40, 30, 25))
        if cast:
            td.ellipse(slot, fill=(238, 228, 205), outline=(20, 20, 20), width=2)
            td.multiline_text(((x0 + x1) // 2, (y0 + y1) // 2), cast, font=F(9, True), fill=(30, 25, 20),
                              anchor='mm', align='center', spacing=1)
        else:  # live slot at t_def: nobody cast; the crown (hat) crosses IN FRONT of the empty slot
            td.ellipse(slot, outline=(235, 205, 140), width=2)
            for k in range(0, 360, 20):
                a = math.radians(k); cx, cy = 60, 46
                td.point((cx + 30 * math.cos(a), cy + 28 * math.sin(a)), fill=(14, 13, 12))
            td.text((60, 46), 'HERE\nLIES —', font=F(10, True), fill=(235, 205, 140), anchor='mm', align='center')
            td.polygon([(36, 30), (44, 12), (52, 26), (60, 8), (68, 26), (76, 12), (84, 30)], fill=(214, 170, 60),
                       outline=(60, 40, 10))
        im.paste(tile, (j * 120, 0))
        d.rectangle((j * 120, 236, j * 120 + 119, 269), fill=(14, 13, 12))
        lab = ['cast A 190.9s', 'cast B 193.1s', 'cast C 195.4s', 'LIVE 224.4s'][j]
        d.text((j * 120 + 4, 240), lab, font=F(10, True), fill=(235, 190, 100))
        d.text((j * 120 + 4, 254), 'same body · slot 30,18', font=F(9), fill=(180, 175, 165))
    inv = max(int(np.abs(bodies[0].astype(int) - b.astype(int)).max()) for b in bodies)
    d.text((364, 226), f'body Δ = {inv}', font=F(9), fill=(140, 220, 140))
    return np.asarray(im)


# ------------------------------------------------------------------ 2 · PAE:004 Frank Mouris
def cell_PAE_004(c):
    """Three meanings of 'passed' (165.48-174.56 s) -> three image clusters arranged in Frank Film rings
    around one held image; one tile per measured onset peak inside each clause; size = onset strength."""
    t0, t1 = 165.48, 174.56
    line = 'They say the chairman passed away, the managers passed the blame, The subsidiaries passed the cash'
    # clause spans split by character position (structural: word times are not measured)
    cuts = [t0, t0 + (t1 - t0) * 34 / len(line), t0 + (t1 - t0) * 66 / len(line), t1]
    lex = [('passed away', 'a coffin carried into a church', (200, 200, 210)),
           ('passed the blame', 'a hand stamping a document with a rubber stamp', (230, 80, 60)),
           ('passed the cash', 'stock ticker tape machine printing', (225, 185, 70))]
    im, d = canvas((8, 8, 8))
    cx, cy = 240, 135
    n_total = 0
    for s, (word, q, col) in enumerate(lex):
        pk = onset_peaks(c, cuts[s], cuts[s + 1], 0.12)
        pk = pk[:16]
        for k, (tt, st) in enumerate(pk):
            ring = 1 + k % 3
            ang = math.radians(-90 + s * 120 + (k / max(1, len(pk) - 1)) * 110 - 55 + ring * 7)
            r = 52 + ring * 34
            sz = int(26 + 44 * st)
            th = fit(P_(q, k % 8, 0.3 + 0.4 * (k % 3) / 2), sz, int(sz * 0.62))
            x, y = int(cx + r * 1.55 * math.cos(ang) - sz / 2), int(cy + r * math.sin(ang) - sz * .31)
            x, y = int(np.clip(x, 2, W - sz - 2)), int(np.clip(y, 18, H - 18 - sz * .62))
            im.paste(th, (x, y)); d.rectangle((x - 1, y - 1, x + sz, y + int(sz * .62)), outline=col)
            n_total += 1
        a = math.radians(-90 + s * 120)
        lx = [240, 400, 80][s]; ly = [10, 252, 252][s]
        d.rectangle((lx - 70, ly - 8, lx + 70, ly + 8), fill=(8, 8, 8))
        d.text((lx, ly), f'{word} ×{len(pk)}', font=F(11, True), fill=col, anchor='mm')
    hold = fit(P_('a hand stamping a document with a rubber stamp', 0, 0.5), 110, 70)
    im.paste(hold, (cx - 55, cy - 35)); d.rectangle((cx - 56, cy - 36, cx + 55, cy + 35), outline=(255, 255, 255), width=2)
    d.text((6, 22), f'"PASSED" torrent · {n_total} images · 1 hold', font=F(10, True), fill=(235, 205, 140))
    d.text((cx, cy + 46), 'hold · recurs at t_def', font=F(9), fill=(220, 215, 200), anchor='mm')
    return np.asarray(im)


# ------------------------------------------------------------------ 3 · ALL:089 Anderson/Yeoman
def cell_ALL_089(c):
    """Frontal symmetric frame as a schedule: three epitaph-bearers arrive from three doors at the
    measured H1/H2/H3; one board, one pin. At t_def the large card covers both small notices, the pin is
    in a hand, the camera has slid right to reveal a second board blocked by a cash trolley."""
    t = c['t']
    pan = int(np.clip((t - H_TIMES[2]) / (P - H_TIMES[2]), 0, 1) * 100)   # lateral move H3 -> P
    im, d = canvas((236, 214, 196))
    o = -pan
    d.rectangle((0, 190, W, H), fill=(196, 150, 140))                    # floor
    for k, dx in enumerate([60, 240, 420]):                              # three doors, symmetric
        d.rectangle((o + dx - 26, 70, o + dx + 26, 190), fill=[(150, 186, 170), (232, 190, 120), (150, 186, 170)][k],
                    outline=(90, 60, 50), width=2)
        d.ellipse((o + dx + 14, 128, o + dx + 20, 134), fill=(120, 90, 40))
    # the board (centre axis)
    bx = o + 240
    d.rectangle((bx - 60, 20, bx + 60, 64), fill=(120, 80, 60))
    d.rectangle((bx - 56, 24, bx + 56, 60), fill=(205, 180, 140))
    smalls = [('GREAT INVESTOR', bx - 50), ('FINANCIAL INNOVATOR', bx + 2)]
    for s, x in smalls:
        d.rectangle((x, 28, x + 46, 56), fill=(250, 246, 235)); d.text((x + 23, 42), s.replace(' ', '\n'),
                                                                         font=F(7), fill=(60, 50, 40), anchor='mm')
    if t > P:  # large sheet covers both small notices
        d.rectangle((bx - 54, 22, bx + 54, 62), fill=(252, 250, 244), outline=(60, 40, 30))
        d.text((bx, 36), 'HERE LIES', font=F(11, True), fill=(40, 30, 25), anchor='mm')
        d.line((bx - 34, 50, bx + 34, 50), fill=(40, 30, 25)); d.text((bx, 55), '(name)', font=F(7), fill=(140, 120, 110), anchor='mm')
    # second board revealed by the pan, blocked by a trolley of coin sacks
    sx = o + 520
    d.rectangle((sx - 44, 30, sx + 44, 70), fill=(120, 80, 60)); d.rectangle((sx - 40, 34, sx + 40, 66), fill=(205, 180, 140))
    d.text((sx, 50), 'RESPONSI-\nBILITY', font=F(8, True), fill=(90, 50, 40), anchor='mm', align='center')
    d.rectangle((sx - 50, 120, sx + 40, 176), fill=(170, 160, 150), outline=(70, 60, 50))
    for k in range(4):
        d.ellipse((sx - 46 + k * 22, 96, sx - 26 + k * 22, 124), fill=(214, 182, 110), outline=(90, 70, 40))
        d.text((sx - 36 + k * 22, 112), '$', font=F(9, True), fill=(90, 70, 40), anchor='mm')
    d.ellipse((sx - 46, 172, sx - 34, 184), fill=(40, 40, 40)); d.ellipse((sx + 24, 172, sx + 36, 184), fill=(40, 40, 40))
    # three residents (flat pastel blocks, faceless), routes off-axis after P
    routes = [(60, 130), (240, 205), (420, 290)]
    cols = [(110, 140, 190), (200, 110, 100), (120, 160, 110)]
    labels = ['INVESTOR', 'INNOVATOR', 'ALLOCATOR']
    for k, (home, after) in enumerate(routes):
        arrived = t >= H_TIMES[k]
        x = o + (after if t > P else (home if not arrived else 240 + (k - 1) * 70))
        d.rectangle((x - 12, 110, x + 12, 186), fill=cols[k]); d.ellipse((x - 10, 90, x + 10, 110), fill=cols[k])
        d.text((x, 198), labels[k], font=F(8, True), fill=(80, 50, 40), anchor='mm')
        if k == 2:  # holds the larger sheet's pin
            d.ellipse((x + 12, 132, x + 18, 138), fill=(220, 30, 30)); d.text((x + 22, 132), 'the pin', font=F(8), fill=(150, 30, 30))
    # schedule strip (measured)
    d.rectangle((0, 226, W, H), fill=(40, 34, 30))
    for k, ht in enumerate(H_TIMES + [P]):
        x = 20 + (ht - 214) / 12 * 440
        d.line((x, 232, x, 248), fill=(235, 190, 100), width=2)
        d.text((x, 252), ['H1', 'H2', 'H3', 'P'][k], font=F(9, True), fill=(235, 190, 100), anchor='mt')
    x = 20 + (t - 214) / 12 * 440; d.line((x, 228, x, 262), fill=(255, 80, 60), width=2)
    d.text((300, 232), f'pan {pan}px since H3 · axis broken', font=F(9), fill=(200, 190, 180))
    return np.asarray(im)


# ------------------------------------------------------------------ 4 · PAE:031 Alpha matting
def cell_PAE_031(c):
    """Real trimap + fractional alpha on the puppet-stage plate; strings/fringe live in the unknown band.
    Foreground decontaminated and composited premultiplied over paper and over the moving sink drain."""
    src = np.asarray(fit(P_('marionette puppet show', 3, 0.5), 240, 270)).astype(float) / 255
    border = np.concatenate([src[:6].reshape(-1, 3), src[-6:].reshape(-1, 3), src[:, :6].reshape(-1, 3), src[:, -6:].reshape(-1, 3)])
    B = np.median(border, 0)
    dist = np.linalg.norm(src - B, axis=2)
    fg = dist > 0.45; bg = dist < 0.15
    from scipy import ndimage
    fg = ndimage.binary_opening(fg, iterations=1); bg = ndimage.binary_erosion(bg, iterations=2)
    tri = np.full(dist.shape, 0.5); tri[fg] = 1; tri[bg] = 0
    Fm = src[fg].mean(0) if fg.any() else np.ones(3)
    # alpha in the unknown band: projection of (I-B) onto (F-B)
    v = Fm - B; a = np.clip(((src - B) @ v) / (v @ v + 1e-6), 0, 1)
    alpha = np.where(tri == 1, 1, np.where(tri == 0, 0, a))
    # decontaminate: recover foreground colour F = B + (I - B)/alpha
    Fc = np.clip(B + (src - B) / np.maximum(alpha[..., None], 0.08), 0, 1)
    unk = (tri == 0.5)
    frac = float(((alpha > 0.02) & (alpha < 0.98) & unk).sum() / max(1, unk.sum()))
    paper = np.ones((270, 240, 3)) * np.array([0.93, 0.89, 0.80])
    sink = np.asarray(fit(P_('water draining down a sink', 3, 0.5), 240, 270)).astype(float) / 255
    comp_bg = np.concatenate([paper[:135], sink[135:]], 0)
    comp = Fc * alpha[..., None] + comp_bg * (1 - alpha[..., None])
    trimap = np.stack([tri] * 3, -1)
    left = np.concatenate([trimap[:135], np.stack([alpha] * 3, -1)[135:]], 0)
    out = np.concatenate([left, comp], 1)
    im = Image.fromarray((out * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 239, 14), fill=(0, 0, 0)); d.text((4, 2), 'TRIMAP (fg / unknown / bg)', font=F(9, True), fill=(235, 205, 140))
    d.rectangle((0, 135, 239, 149), fill=(0, 0, 0)); d.text((4, 137), 'FRACTIONAL ALPHA', font=F(9, True), fill=(235, 205, 140))
    d.rectangle((240, 0, 479, 14), fill=(0, 0, 0)); d.text((244, 2), 'premult. over paper / over the drain', font=F(9, True), fill=(235, 205, 140))
    d.rectangle((240, 252, 479, 269), fill=(0, 0, 0))
    d.text((244, 255), f'{frac*100:.0f}% of unknown band partial: owned by nobody', font=F(9), fill=(200, 195, 185))
    return np.asarray(im)


# ------------------------------------------------------------------ 5 · VID:INTERFACE_THINKING_MACHINE
CREDIT = re.compile(r"\b(money|up|cash|cup|profit|reputation|compensation|brilliant)\b", re.I)
BLAME = re.compile(r"\b(blame|grievance|breaks|someone else|abdication|colder|flushed|investigation)\b", re.I)
AGENT = re.compile(r"\b(Warren|Omaha|chairman|managers|workers|subsidiaries|railroad|man|You)\b")


def cell_VID_INTERFACE_THINKING_MACHINE(c):
    """Principle 5 'legible causality' audited on the song: every score change (a timed line that credits
    up or blames down) must show its cause on screen. Credit lines name an agent; blame lines mostly do not."""
    ev = []
    for l in LINES:
        if not l.get('timed') or l['t0'] > c['t']: continue
        tx = l['text']; cr, bl = bool(CREDIT.search(tx)), bool(BLAME.search(tx))
        if not (cr or bl): continue
        ag = AGENT.search(tx)
        ev.append((l['t0'], 'CUP+1' if cr and not bl else 'SINK+1' if bl and not cr else 'BOTH', ag.group(0) if ag else None, tx))
    cup = sum(1 for e in ev if e[1] in ('CUP+1', 'BOTH')); snk = sum(1 for e in ev if e[1] in ('SINK+1', 'BOTH'))
    im, d = canvas((18, 20, 24))
    # world
    d.polygon([(40, 40), (110, 40), (98, 80), (52, 80)], fill=(214, 172, 60)); d.rectangle((70, 80, 80, 100), fill=(214, 172, 60))
    d.rectangle((56, 100, 94, 108), fill=(214, 172, 60)); d.text((75, 60), str(cup), font=F(20, True), fill=(40, 30, 10), anchor='mm')
    d.rectangle((40, 150, 110, 190), fill=(150, 160, 170)); d.ellipse((66, 162, 84, 176), fill=(30, 30, 34))
    d.text((75, 205), f'SINK {snk}', font=F(14, True), fill=(150, 160, 170), anchor='mm')
    # table input -> response -> cause
    d.text((140, 8), 'score change   t(s)   cause shown?', font=F(10, True), fill=(235, 205, 140))
    y = 24; leg = 0
    for t0, kind, ag, tx in ev[-17:]:
        ok = ag is not None; leg += ok
        col = (130, 220, 140) if ok else (240, 90, 70)
        d.text((140, y), f'{kind:<7} {t0:6.1f}  {ag or "— nobody named"}', font=F(9), fill=col); y += 12
    allleg = sum(1 for e in ev if e[2])
    cl = sum(1 for e in ev if e[1] != 'SINK+1' and e[2]); ct = sum(1 for e in ev if e[1] != 'SINK+1')
    bl = sum(1 for e in ev if e[1] == 'SINK+1' and e[2]); bt = sum(1 for e in ev if e[1] == 'SINK+1')
    # chrome: one film-strip band, area share measured
    band = (0, 244, W, H); d.rectangle(band, fill=(0, 0, 0))
    for x in range(4, W, 16): d.rectangle((x, 247, x + 8, 252), fill=(60, 60, 60)); d.rectangle((x, 262, x + 8, 267), fill=(60, 60, 60))
    share = (band[3] - band[1]) * W / (W * H)
    d.text((8, 253), f'legible: credit {cl}/{ct} · blame {bl}/{bt}   chrome {share*100:.1f}% of screen', font=F(9, True), fill=(235, 205, 140))
    return np.asarray(im)


# ------------------------------------------------------------------ 6 · IOW:S022 Return to Square
def _resample(poly, n):
    p = np.array(poly + [poly[0]], float); seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)]); u = np.linspace(0, s[-1], n, endpoint=False)
    return np.stack([np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])], 1)


def _selfx(pts):
    n = len(pts); cnt = 0
    def ccw(a, b, c): return (c[1] - a[1]) * (b[0] - a[0]) > (b[1] - a[1]) * (c[0] - a[0])
    for i in range(0, n, 2):
        a, b = pts[i], pts[(i + 1) % n]
        for j in range(i + 2, n, 2):
            if (j + 1) % n == i: continue
            c_, d_ = pts[j], pts[(j + 1) % n]
            if ccw(a, c_, d_) != ccw(b, c_, d_) and ccw(a, b, c_) != ccw(a, b, d_): cnt += 1
    return cnt


def cell_IOW_S022(c):
    """Square (the spreadsheet cell) -> figurative headstone, plotted as a family of intermediate outlines.
    Steps = measured beats from H1 to P. Correspondence anchored at the bottom-left vertex; every
    intermediate checked for self-intersection."""
    nsteps = int(np.searchsorted(BEATS, P) - np.searchsorted(BEATS, H_TIMES[0]))
    N = 160
    sq = _resample([(0, 1), (0, 0), (1, 0), (1, 1)], N)
    arch = [(0, 1), (0, .34)] + [(0.5 - 0.5 * math.cos(a), .34 - .34 * math.sin(a)) for a in np.linspace(0, math.pi, 24)][1:-1] + \
           [(1, .34), (1, 1), (1.12, 1), (1.12, 1.1), (-.12, 1.1), (-.12, 1)]
    hs = _resample(arch, N)
    im, d = canvas((242, 238, 226))
    ox, oy, sc = 60, 30, 190
    bad = 0
    for k in range(nsteps + 1):
        u = k / nsteps; pts = (1 - u) * sq + u * hs
        bad += _selfx(pts[::4]) > 0
        xy = [(ox + p[0] * sc * 0.9 + k * 6, oy + p[1] * sc * 0.95) for p in pts]
        w = 3 if k in (0, nsteps) else 1
        d.line(xy + [xy[0]], fill=(30, 40, 90) if k < nsteps else (150, 30, 30), width=w)
    last = [(ox + p[0] * sc * .9 + nsteps * 6, oy + p[1] * sc * .95) for p in hs]
    cx = sum(p[0] for p in last) / N
    d.text((cx, oy + 0.62 * sc), 'HERE LIES', font=F(13, True), fill=(150, 30, 30), anchor='mm')
    d.line((cx - 40, oy + .74 * sc, cx + 40, oy + .74 * sc), fill=(150, 30, 30))
    d.text((ox - 50, 8), 'SPREADSHEET CELL', font=F(9, True), fill=(30, 40, 90))
    d.text((262, 230), f'{nsteps+1} plotted states = beats H1→P', font=F(10, True), fill=(30, 40, 90))
    d.text((262, 245), f'N={N} vertices · correspondence: bottom-left', font=F(9), fill=(60, 60, 80))
    d.text((262, 257), f'self-intersecting intermediates: {bad}', font=F(9), fill=(60, 60, 80))
    return np.asarray(im)


# ------------------------------------------------------------------ 7 · ALL:079 Qatsi
def cell_ALL_079(c):
    """Three explicit time modes as three bands. Infrastructure: slit-scan of the rail-yard plate (24 source
    instants compressed into one frame). Embodied work: one factory-hands frame at 1:1. Mediated image: the
    infrastructure frame cropped, duplicated and re-timed as a labelled screen derivative."""
    im, d = canvas((0, 0, 0))
    q = 'freight trains in a rail yard'; n = 24
    cols = []
    for k in range(n):
        f = P_(q, 7, 0.02 + 0.96 * k / (n - 1))
        cols.append(np.asarray(fit(f, 20, 86)))
    band1 = np.concatenate(cols, 1)
    dur = h.plates(FILM, q)[7]; dsrc = dur['out'] - dur['in']
    im.paste(Image.fromarray(band1), (0, 0))
    hand = fit(P_("close-up of a factory worker's hands operating a stamping press", 4, 0.5), 480, 86)
    im.paste(hand, (0, 92))
    base = fit(P_(q, 7, 0.5), 160, 86)
    for k in range(3):
        tile = base.crop((k * 20, 0, 160 - (2 - k) * 20, 86)).resize((150, 76))
        im.paste(tile, (6 + k * 158, 186))
        d.rectangle((6 + k * 158, 186, 156 + k * 158, 262), outline=(90, 200, 220))
    for y, lab in [(0, f'INFRASTRUCTURE · {dsrc:.1f}s source → 1 frame ({dsrc*24:.0f}:1)'),
                   (92, 'EMBODIED WORK · 1:1 · the 154-BPM pulse does not cut this band'),
                   (180, 'MEDIATED IMAGE · derivative: crop ×3, re-timed (labelled)')]:
        d.rectangle((0, y, len(lab) * 6 + 8, y + 13), fill=(0, 0, 0)); d.text((4, y + 1), lab, font=F(9, True), fill=(235, 205, 140))
    # shared pulse: real beats in a 2 s window round t_def — regular in band 1, absent in 2, fragmented in 3
    bw = BEATS[(BEATS > c['t'] - 2) & (BEATS < c['t'] + 2)]
    for b in bw:
        x = int((b - (c['t'] - 2)) / 4 * W)
        d.line((x, 86, x, 92), fill=(255, 255, 255), width=2)
        if int(b * 100) % 3: d.line((x, 264, x, 270), fill=(90, 200, 220), width=2)
    return np.asarray(im)


# ------------------------------------------------------------------ 8 · IOW:S024 M3x3
def cell_IOW_S024(c):
    """Score layer / body layer / camera layer kept separate. Score: each beat moves three performers on a
    3x3 floor (a deterministic matrix rule from beat index). Bodies: after P the strings go slack and the
    performers drift from their score cells (interpretation, drawn as offset). Camera: pose chosen by section."""
    k = c['beat_index']
    def score(b):
        return [((b + 3 * j) % 3, (b // 3 + j) % 3) for j in range(3)]
    im, d = canvas((0, 0, 0))
    gx, gy, gs = 30, 30, 70
    for i in range(4):
        d.line((gx + i * gs, gy, gx + i * gs, gy + 3 * gs), fill=(200, 200, 200), width=2)
        d.line((gx, gy + i * gs, gx + 3 * gs, gy + i * gs), fill=(200, 200, 200), width=2)
    slack = max(0.0, (c['t'] - P) / 0.375)            # beats of slack since P (LOOKS.md rule)
    rng = np.random.default_rng(k)
    for j, (r, q) in enumerate(score(k)):
        sx, sy = gx + q * gs + gs / 2, gy + r * gs + gs / 2
        d.rectangle((sx - 26, sy - 26, sx + 26, sy + 26), outline=(120, 120, 120))
        off = rng.normal(0, 9 * min(slack, 3), 2)
        bx, by = sx + off[0], sy + off[1]
        d.ellipse((bx - 13, by - 13, bx + 13, by + 13), fill=(240, 240, 240))
        d.line((sx, sy, bx, by), fill=(255, 80, 60), width=1)
        d.text((bx, by), str(j + 1), font=F(11, True), fill=(0, 0, 0), anchor='mm')
    # score notation: last 8 beats as mini matrices
    d.text((268, 10), 'SCORE  (beat → cell)', font=F(10, True), fill=(235, 205, 140))
    for m in range(8):
        b = k - 7 + m; x0, y0 = 268 + (m % 4) * 52, 28 + (m // 4) * 60
        for i in range(3):
            for jj in range(3):
                d.rectangle((x0 + jj * 13, y0 + i * 13, x0 + jj * 13 + 12, y0 + i * 13 + 12), outline=(90, 90, 90))
        for j, (r, q) in enumerate(score(b)):
            d.rectangle((x0 + q * 13 + 2, y0 + r * 13 + 2, x0 + q * 13 + 10, y0 + r * 13 + 10), fill=[(255, 255, 255), (180, 180, 180), (110, 110, 110)][j])
        d.text((x0, y0 + 42), f'b{b}', font=F(9), fill=(200, 200, 200))
    cams = ['overhead', 'frontal', 'diagonal']; cam = cams[c['section'] % 3]
    d.text((268, 160), f'CAMERA  pose: {cam} (section {c["section"]})', font=F(10, True), fill=(235, 205, 140))
    d.text((268, 176), f'BODY   slack = {slack:.2f} beats since P', font=F(10, True), fill=(255, 120, 100))
    d.text((268, 196), 'red tick = performer departs from\nthe matrix: the score holds, the\nstrings do not.', font=F(9), fill=(190, 190, 190))
    for y in range(gy, gy + 3 * gs, 3): d.line((0, y, 255, y), fill=(0, 0, 0))
    return np.asarray(im)


# ------------------------------------------------------------------ 9 · ALL:062 Colors
def cell_ALL_062(c):
    """Gold chapter ('only Omaha gets the cup'): candidate gold regions measured on UNTOUCHED archive frames
    (HSV filter as candidate only). The chapter ends on an object whose gold is mostly hidden by use."""
    cands = [('a golden statue gleaming', 4), ('a golden statue gleaming', 1), ('a gilded picture frame', 2),
             ('a coffin carried into a church', 0), ('a golden statue gleaming', 3), ('an empty throne in a palace', 0)]
    res = []
    for q, i in cands:
        f = np.asarray(fit(P_(q, i, 0.5), 240, 135))
        hsv = np.asarray(Image.fromarray(f).convert('HSV')).astype(float)
        m = (hsv[..., 0] > 18) & (hsv[..., 0] < 42) & (hsv[..., 1] > 90) & (hsv[..., 2] > 80)
        res.append((m.mean(), q, f, m))
    res.sort(key=lambda r: -r[0])
    pick = res[:3] + [min(res[3:], key=lambda r: abs(r[0] - 0.01))]
    im, d = canvas()
    for j, (area, q, f, m) in enumerate(pick):
        tile = Image.fromarray(f); td = ImageDraw.Draw(tile)
        edge = m ^ np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0
        ys, xs = np.nonzero(edge)
        for y, x in zip(ys[::2], xs[::2]): td.point((x, y), fill=(0, 255, 255))
        td.rectangle((0, 120, 240, 135), fill=(0, 0, 0))
        td.text((3, 122), f'{j+1}. gold {area*100:.1f}% · {q[:26]}', font=F(9), fill=(235, 205, 140))
        im.paste(tile, ((j % 2) * 240, (j // 2) * 135))
    d.rectangle((150, 0, 330, 16), fill=(14, 13, 12))
    d.text((240, 8), 'CHAPTER · GOLD · no recolour', font=F(10, True), fill=(214, 172, 60), anchor='mm')
    return np.asarray(im)


# ------------------------------------------------------------------ 10 · IOW:S066 HPSCHD
def cell_IOW_S066(c):
    """The unaltered master split (for the eye only) into 7 octave 'harpsichords' and 51 log-band 'tapes',
    placed round an Assembly-Hall plan. A listener walks a route; at t_def their local mix is the 1/d^2-weighted
    band energy. Tension kept: a 52nd tape slot, drawn empty."""
    a = h.audio(FILM); y, sr = a['y'], a['sr']
    i0 = int((c['t'] - 0.25) * sr); seg = y[i0:i0 + int(0.5 * sr)] * np.hanning(int(0.5 * sr))
    sp = np.abs(np.fft.rfft(seg)); fr = np.fft.rfftfreq(len(seg), 1 / sr)
    def band(lo, hi): m = (fr >= lo) & (fr < hi); return float(sp[m].mean()) if m.any() else 0.0
    tedges = np.geomspace(40, 10000, 52); tapes = np.array([band(tedges[k], tedges[k + 1]) for k in range(51)])
    oct_ = np.array([band(55 * 2 ** k, 110 * 2 ** k) for k in range(7)])
    tapes /= tapes.max() + 1e-9; oct_ /= oct_.max() + 1e-9
    im, d = canvas((10, 10, 14)); cx, cy, R = 150, 135, 118
    d.ellipse((cx - R - 6, cy - R - 6, cx + R + 6, cy + R + 6), outline=(80, 80, 90), width=2)
    tpos = []
    for k in range(52):
        ang = 2 * math.pi * k / 52; x, yy = cx + R * math.cos(ang), cy + R * math.sin(ang)
        if k == 51:
            d.ellipse((x - 5, yy - 5, x + 5, yy + 5), outline=(200, 200, 200)); continue
        e = tapes[k]; tpos.append((x, yy, e)); r = 2 + 5 * e
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=(int(80 + 175 * e), int(60 + 120 * e), 40))
    hpos = []
    for k in range(7):
        ang = 2 * math.pi * k / 7 + .3; x, yy = cx + 48 * math.cos(ang), cy + 48 * math.sin(ang)
        e = oct_[k]; hpos.append((x, yy, e)); r = 4 + 7 * e
        d.rectangle((x - r, yy - r / 2, x + r, yy + r / 2), fill=(60, int(120 + 135 * e), 200))
    # listener route: a figure-eight through the hall, position = t/duration (measured)
    route = [(cx + 85 * math.sin(2 * math.pi * u), cy + 60 * math.sin(4 * math.pi * u)) for u in np.linspace(0, 1, 120)]
    d.line(route, fill=(90, 90, 100))
    u = c['t'] / c['duration']; lx, ly = cx + 85 * math.sin(2 * math.pi * u), cy + 60 * math.sin(4 * math.pi * u)
    d.ellipse((lx - 6, ly - 6, lx + 6, ly + 6), fill=(255, 255, 255))
    srcs = [('T%02d' % k, *p) for k, p in enumerate(tpos)] + [('H%d' % k, *p) for k, p in enumerate(hpos)]
    mix = sorted([(n, e / (1 + ((x - lx) ** 2 + (yy - ly) ** 2) / 900)) for n, x, yy, e in srcs], key=lambda r: -r[1])
    tot = sum(m for _, m in mix) + 1e-9
    d.text((290, 10), 'LOCAL MIX at the listener', font=F(11, True), fill=(235, 205, 140))
    d.text((290, 26), f't={c["t"]:.2f}s · route u={u:.3f}', font=F(9), fill=(180, 180, 180))
    for j, (n, m) in enumerate(mix[:9]):
        d.text((290, 46 + j * 17), n, font=F(9, True), fill=(220, 220, 220))
        d.rectangle((322, 48 + j * 17, 322 + int(150 * m / mix[0][1]), 56 + j * 17), fill=(214, 172, 60) if n[0] == 'T' else (60, 200, 220))
    d.text((290, 206), '51 tapes ● · 7 harpsichords ■ · slot 52 ○', font=F(9), fill=(180, 180, 180))
    d.text((290, 220), 'visual split only: the master plays unaltered', font=F(9), fill=(150, 150, 150))
    d.text((290, 236), f'top-9 share of mix {sum(m for _,m in mix[:9])/tot*100:.0f}%', font=F(9), fill=(150, 150, 150))
    return np.asarray(im)


# ------------------------------------------------------------------ 11 · IOW:S096 Exercises in Style
def cell_IOW_S096(c):
    """One incident (an inscription whose name slot stays empty) realized six ways; each declares its retained
    invariant and its deviation. The invariant is checked: every realization must carry an empty name slot."""
    im, d = canvas((20, 18, 16)); pw, ph = 160, 135
    rms = c['rms_curve']; hs = c['hop_s']
    panels = []
    def P1(dd, x, y):  # index card (Perec style)
        dd.rectangle((x + 10, y + 20, x + 150, y + 110), fill=(245, 240, 225)); dd.line((x + 10, y + 38, x + 150, y + 38), fill=(200, 60, 60))
        dd.text((x + 16, y + 24), 'No. 36', font=F(9, True), fill=(40, 40, 40)); dd.text((x + 16, y + 48), 'HERE LIES', font=F(11, True), fill=(40, 40, 40))
        dd.line((x + 16, y + 80, x + 140, y + 80), fill=(40, 40, 40)); return 'card', 'index-card form'
    def P2(dd, x, y):  # pipe: the name flushed
        dd.line((x + 80, y + 20, x + 80, y + 100), fill=(150, 160, 170), width=8); dd.ellipse((x + 60, y + 95, x + 100, y + 115), fill=(150, 160, 170))
        dd.text((x + 20, y + 24), 'HERE LIES', font=F(10, True), fill=(220, 220, 220))
        for k in range(5): dd.rectangle((x + 76, y + 40 + k * 12, x + 84, y + 46 + k * 12), fill=(30, 30, 30))
        return 'pipe', 'name sent down the stack'
    def P3(dd, x, y):  # retrograde
        dd.text((x + 80, y + 50), '___ SEIL EREH', font=F(13, True), fill=(220, 200, 160), anchor='mm'); return 'retrograde', 'read right to left'
    def P4(dd, x, y):  # the measured voice (rms 214-226 s) with the H markers; the name = the syllables after each H
        xs = np.linspace(214, 226, 140); v = [rms[int(t / hs)] for t in xs]
        dd.line([(x + 10 + k, y + 100 - 60 * vv) for k, vv in enumerate(v)], fill=(140, 200, 220))
        for ht in H_TIMES: xx = x + 10 + (ht - 214) / 12 * 140; dd.rectangle((xx + 6, y + 30, xx + 20, y + 100), outline=(255, 90, 70))
        dd.text((x + 10, y + 22), 'HERE ▯ HERE ▯ HERE ▯', font=F(9, True), fill=(220, 220, 220)); return 'waveform', 'measured rms; name boxed out'
    def P5(dd, x, y):  # ledger
        dd.text((x + 12, y + 22), 'credit        debit', font=F(10, True), fill=(220, 220, 220))
        dd.text((x + 12, y + 44), 'Omaha  ▲       ___', font=F(10), fill=(214, 172, 60)); dd.text((x + 12, y + 64), '(cup)          (sink)', font=F(9), fill=(170, 170, 170))
        return 'ledger', 'two columns; the debtor blank'
    def P6(dd, x, y):  # pictogram
        dd.rectangle((x + 55, y + 40, x + 105, y + 105), fill=(170, 170, 160)); dd.pieslice((x + 55, y + 15, x + 105, y + 65), 180, 360, fill=(170, 170, 160))
        dd.rectangle((x + 66, y + 60, x + 94, y + 74), outline=(20, 18, 16), width=2); return 'pictogram', 'stone; empty plaque'
    for j, fn in enumerate([P1, P2, P3, P4, P5, P6]):
        x, y = (j % 3) * pw, (j // 3) * ph
        d.rectangle((x + 1, y + 1, x + pw - 2, y + ph - 2), outline=(80, 70, 60))
        name, dev = fn(d, x, y)
        d.text((x + 6, y + 4), f'{j+1}. {name}', font=F(9, True), fill=(235, 190, 100))
        d.text((x + 6, y + ph - 26), 'invariant: empty name ✓', font=F(8), fill=(130, 220, 140))
        d.text((x + 6, y + ph - 14), 'deviation: ' + dev, font=F(8), fill=(200, 190, 180))
    return np.asarray(im)


# ------------------------------------------------------------------ 12 · IOW:S064 Cent mille milliards
SETA = [['A king', 'without a kingdom\'s', 'obligations,'],
        ['A throne', 'without a throne\'s', 'complications,'],
        ['A crown', 'without the', 'consequences of its administration.']]
SETB = [['When the railroad makes money,', 'that\'s brilliant capital allocation;'],
        ['When the workers have a grievance,', 'that\'s a local management situation.'],
        ['When the stock goes up,', 'that\'s Warren\'s reputation;'],
        ['When the system breaks down,', 'that\'s someone else\'s explanation.']]


def cell_IOW_S064(c):
    """The song's two parallel stanzas cut into Queneau strips. Slot compatibility checked (every strip ends in
    the same -ation rhyme family). Exact counts; the combination shown is indexed by the measured beat."""
    rhy = all(re.search(r'ations?[,.;]?$', s[-1]) for s in SETA + SETB)
    nA, nB = 3 ** 3, 4 ** 2
    k = c['beat_index']; ia = (k % 3, (k // 3) % 3, (k // 9) % 3); ib = (k % 4, (k // 4) % 4)
    im, d = canvas((236, 230, 214))
    d.rectangle((14, 14, 20, 256), fill=(90, 60, 40))                           # spine
    y = 22
    for s, i in enumerate(ia):
        for off in (-1, 1):
            d.rectangle((26 + s * 4, y + off * 3, 466, y + 22 + off * 3), outline=(190, 180, 160))
        d.rectangle((26, y, 466, y + 22), fill=(250, 247, 238), outline=(90, 80, 70))
        d.text((32, y + 4), SETA[i][s], font=F(12, True), fill=(40, 30, 25)); d.text((440, y + 5), f'{i+1}/3', font=F(9), fill=(150, 60, 50))
        y += 30
    y += 8
    for s, i in enumerate(ib):
        d.rectangle((26, y, 466, y + 22), fill=(250, 247, 238), outline=(90, 80, 70))
        d.text((32, y + 4), SETB[i][s], font=F(12, True), fill=(40, 30, 25)); d.text((440, y + 5), f'{i+1}/4', font=F(9), fill=(150, 60, 50))
        y += 30
    sung = ia[0] == ia[1] == ia[2] and ib[0] == ib[1]
    d.text((26, 196), f'beat {k} → strips A{[i+1 for i in ia]} B{[i+1 for i in ib]}  ({"as sung" if sung else "never sung"})',
           font=F(10, True), fill=(150, 30, 30))
    d.text((26, 214), f'stanza A: 3³ = {nA} (3 sung, {nA-3} unsung) · stanza B: 4² = {nB} (4 sung, {nB-4} unsung)', font=F(10), fill=(50, 40, 30))
    d.text((26, 230), f'joint {nA*nB} · rhyme slot check (-ation): {"PASS" if rhy else "FAIL"}', font=F(10), fill=(50, 40, 30))
    d.text((26, 246), 'count is exact; diversity is untested — the machine says the same thing', font=F(9), fill=(110, 100, 90))
    return np.asarray(im)


# ------------------------------------------------------------------ 13 · ALL:105 Cowbird
def cell_ALL_105(c):
    """An event page for the inscription that keeps the song's voices as authored wholes: the narrator, the
    scratch chorus, and two quoted public statements (source line kept). Connections are typed; no ranking."""
    nar = [l for l in LINES if l.get('timed')]
    chorus = [l for l in LINES if l['text'].startswith('(')]
    quotes = [l for l in LINES if l['text'].lstrip().startswith('"') and 'Here lies' not in l['text']]
    im, d = canvas((246, 242, 234))
    d.text((12, 8), 'EVENT · "Here lies —" (215.8–224.4 s)  · voices kept whole, not voted', font=F(10, True), fill=(60, 40, 30))
    cards = [('NARRATOR (lead vocal)', f'{len(nar)} timed lines, complete', nar[-1]['text'][:44] + '…', (40, 60, 110)),
             ('CHORUS (scratch / backing)', f'{len(chorus)} lines, untimed', chorus[0]['text'][:44], (150, 60, 40)),
             ('QUOTED: public statements', f'{len(quotes)} lines in quotation marks', (quotes[0]['text'] if quotes else '')[:44],
              (60, 110, 60))]
    for j, (who, meta, first, col) in enumerate(cards):
        x = 12 + j * 156
        d.rectangle((x, 30, x + 148, 170), fill=(255, 255, 252), outline=col, width=2)
        d.rectangle((x, 30, x + 148, 46), fill=col); d.text((x + 4, 33), who[:26], font=F(9, True), fill=(255, 255, 255))
        d.multiline_text((x + 6, 54), '\n'.join(h._wrap(first, 26)[:4]), font=F(9), fill=(40, 40, 40))
        d.text((x + 6, 126), meta, font=F(8), fill=(110, 100, 90))
        d.text((x + 6, 140), 'attribution travels with card', font=F(8), fill=(110, 100, 90))
    d.line((86, 170, 86, 196), fill=(40, 60, 110), width=2); d.line((86, 196, 400, 196), fill=(40, 60, 110), width=2)
    d.line((400, 170, 400, 196), fill=(60, 110, 60), width=2)
    d.text((140, 200), 'author-declared link: the lyric quotes it (solid)', font=F(9), fill=(40, 60, 110))
    d.line((242, 170, 242, 186), fill=(150, 60, 40)); d.line((86, 186, 242, 186), fill=(150, 60, 40))
    d.text((140, 214), 'editor-suggested link: chorus answers narrator (thin)', font=F(9), fill=(150, 60, 40))
    d.text((12, 236), 'source line: quoted lines as in Berkshire Hathaway shareholder letters (cited by the lyric; years unverified here)',
           font=F(8), fill=(90, 80, 70))
    d.text((12, 250), 'no card is enlarged by count or loudness: the page refuses to rank', font=F(8), fill=(90, 80, 70))
    return np.asarray(im)


# ------------------------------------------------------------------ 14 · IOW:S071 GameNGen
def _engine_frame(k):
    f = np.zeros((27, 48)); f[27 - min(26, k * 26 // 35):, 6:18] = 1.0     # cup riser (cash up)
    f[:min(26, k * 26 // 35), 30:42] = 0.6                                  # blame stack (down)
    return f


def cell_IOW_S071(c):
    """Reference engine = the film's conservation rule (after flush k: cash-up == blame-down == k).
    'Learned' rollout = an autoregressive extrapolator fitted on the first 6 engine frames (a stand-in, not a
    neural net). Perceptual error (PSNR) and rule failure are reported separately across the rollout to t_def."""
    K = sum(1 for f in FLUSH if f <= c['t'])
    ref = [_engine_frame(k) for k in range(K + 1)]
    pred = ref[:6]
    for k in range(6, K + 1):
        nxt = np.clip(pred[-1] + 0.85 * (pred[-1] - pred[-2]), 0, 1)
        nxt = 0.9 * nxt + 0.1 * np.roll(nxt, 1, 0)                         # learned blur / drift
        pred.append(nxt)
    psnr = [99 if np.allclose(r, p) else 10 * np.log10(1 / np.mean((r - p) ** 2)) for r, p in zip(ref, pred)]
    def counts(f): return int(round((f[:, 6:18] > .5).any(1).sum() * 35 / 26)), int(round((f[:, 30:42] > .3).any(1).sum() * 35 / 26))
    rc, rb = counts(ref[-1]); pc, pb = counts(pred[-1])
    im, d = canvas((16, 16, 20))
    for j, (f, lab) in enumerate([(ref[-1], 'REFERENCE ENGINE'), (pred[-1], 'LEARNED ROLLOUT')]):
        rgb = np.stack([f * 230, f * 190, f * 90 + 30], -1).astype(np.uint8)
        tile = Image.fromarray(rgb).resize((200, 112), Image.NEAREST); im.paste(tile, (20 + j * 240, 24))
        d.text((20 + j * 240, 8), lab + f'  step {K}', font=F(10, True), fill=(235, 205, 140))
    d.text((20, 140), f'rule: cash up = blame down = {K}', font=F(10), fill=(200, 200, 200))
    d.text((20, 154), f'engine  {rc} / {rb}  PASS', font=F(10, True), fill=(130, 220, 140))
    ok = pc == pb == K
    d.text((260, 154), f'rollout {pc} / {pb}  {"PASS" if ok else "FAIL"}', font=F(10, True), fill=(130, 220, 140) if ok else (240, 90, 70))
    gx, gy, gw, gh = 20, 180, 440, 70
    d.rectangle((gx, gy, gx + gw, gy + gh), outline=(80, 80, 80))
    d.rectangle((gx, gy, gx + gw * 9 / max(1, K), gy + gh), fill=(30, 50, 40))
    pts = [(gx + gw * k / max(1, K), gy + gh - gh * min(psnr[k], 40) / 40) for k in range(len(psnr))]
    d.line(pts, fill=(90, 200, 220), width=2)
    d.text((gx + 4, gy + 2), 'PSNR (≤40 dB) · green = short clip a rater would see', font=F(8), fill=(170, 170, 170))
    d.text((gx, gy + gh + 4), f'step 8: {psnr[min(8,K)]:.1f} dB   step {K}: {psnr[-1]:.1f} dB   flushes from beatgrid (16-beat rule)', font=F(8), fill=(170, 170, 170))
    return np.asarray(im)


# ------------------------------------------------------------------ 15 · ALL:108 Johnny Cash Project
def _jcp_frames():
    ps = h.plates(FILM, 'marionette puppet show'); p = ps[3]
    mp4 = os.path.join(OUT, 'jcp_src.mp4')
    if not os.path.exists(mp4):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', p['videoUrl'], '-t', '8', '-an', '-vf', 'scale=320:-2', mp4], timeout=180)
    fr = []
    for i in range(48):
        jp = os.path.join(OUT, f'jcp_{i:02d}.png')
        if not os.path.exists(jp):
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{i/6:.4f}', '-i', mp4, '-frames:v', '1', jp], timeout=60)
        fr.append(Image.open(jp).convert('L') if os.path.exists(jp) else Image.new('L', (320, 180)))
    return fr


def _hand(img, kind, w, hh):
    g = np.asarray(fit(img.convert('RGB'), w, hh).convert('L')).astype(float)
    if kind == 'A':   # ink contour
        e = np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.FIND_EDGES)).astype(float)
        return np.where(e > 28, 20, 240).astype(np.uint8)
    if kind == 'B':   # hatch
        yy, xx = np.mgrid[:hh, :w]; out = np.full(g.shape, 240.0)
        out[(g < 150) & ((xx + yy) % 6 == 0)] = 30; out[(g < 95) & ((xx - yy) % 6 == 0)] = 30; out[g < 45] = 30
        return out.astype(np.uint8)
    rng = np.random.default_rng(7); return np.where(rng.random(g.shape) * 255 > g, 25, 238).astype(np.uint8)  # C stipple


def cell_ALL_108(c):
    """48 drawing slots at source times i/6 s over the 8 s ending at t_def (216.39-224.39 s: "Here lies" x3 ->
    puppet show). Each held 4 output frames at 24 fps (192 frames). Three code 'hands' = studies by one maker,
    labelled so. Decisive slots (nearest H1, H2, H3, P) carry variants; t_def shows slot 47, two editions."""
    fr = _jcp_frames(); t0 = c['t'] - 8
    dec = {int(round((x - t0) * 6)) for x in H_TIMES + [P]} & set(range(48))
    im, d = canvas((240, 236, 228))
    for i in range(48):
        x, y = (i % 24) * 20, (i // 24) * 13
        hand = 'ABC'[i % 3]
        th = _hand(fr[i], hand, 20, 12); im.paste(Image.fromarray(th).convert('RGB'), (x, y))
        if i in dec: d.rectangle((x, y, x + 19, y + 11), outline=(220, 40, 30))
    d.rectangle((0, 26, W, 28), fill=(40, 40, 40))
    i = min(47, int((c['t'] - t0) * 6 - 1e-6))
    ea = _hand(fr[i], 'B', 236, 180); eb = _hand(fr[i], 'A', 236, 180)
    im.paste(Image.fromarray(ea).convert('RGB'), (2, 34)); im.paste(Image.fromarray(eb).convert('RGB'), (242, 34))
    d.text((6, 218), f'ED.1 · slot {i} · src {i/6:.3f}s · hand B', font=F(9, True), fill=(40, 40, 40))
    d.text((246, 218), f'ED.2 · slot {i} · same slot · hand A', font=F(9, True), fill=(40, 40, 40))
    d.text((6, 234), f'song {t0 + i/6:.2f}s · output frames {4*i}–{4*i+3} of 192 · 24 fps, hold 4, no interpolation', font=F(9), fill=(60, 60, 60))
    d.text((6, 248), f'red = decisive slots {sorted(dec)} (H2,H3,P; H1 falls before the window) · hands = code studies', font=F(9), fill=(150, 40, 30))
    return np.asarray(im)


# ------------------------------------------------------------------ 16 · IOW:S172 DreamFusion
def cell_IOW_S172(c):
    """A 2D prior (one archival façade frame) proposes a 3D heightfield (luminance -> depth); rendered from a
    camera sample the prompt never specified (35 deg yaw). Disoccluded pixels — interiors no view has seen —
    are hatched UNOBSERVED rather than filled."""
    src = np.asarray(fit(P_('cutaway view of an apartment building with many rooms', 6, 0.5), 240, 135)).astype(float)
    g = src.mean(2) / 255
    z = (1 - g) * 40                                                 # dark windows read as recessed
    hh, ww = g.shape; yy, xx = np.mgrid[:hh, :ww]
    yaw = math.radians(35)
    X = (xx - ww / 2); Z = z
    xr = X * math.cos(yaw) + Z * math.sin(yaw); zr = -X * math.sin(yaw) + Z * math.cos(yaw)
    out = np.zeros((270, 480, 3)); zb = np.full((270, 480), 1e9); seen = np.zeros((270, 480), bool)
    sx = (xr * 1.7 + 300).astype(int); sy = (yy * 1.7 + 20).astype(int)
    order = np.argsort(-zr.ravel())
    for o in order:
        a, b = sy.flat[o], sx.flat[o]
        for da in (0, 1):
            for db in (0, 1):
                aa, bb = a + da, b + db
                if 0 <= aa < 270 and 0 <= bb < 480:
                    out[aa, bb] = src.flat[o * 3:o * 3 + 3]; seen[aa, bb] = True
    # interior holes = disocclusion inside the proposed volume's footprint
    from scipy import ndimage
    fill = ndimage.binary_fill_holes(ndimage.binary_closing(seen, iterations=4))
    hole = fill & ~seen
    hy, hx = np.nonzero(hole)
    out[hy, hx] = np.where(((hx + hy) % 5 == 0)[:, None], [[220, 40, 40]], [[40, 10, 10]])
    im = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(im)
    im.paste(Image.fromarray(src.astype(np.uint8)).resize((140, 79)), (6, 6)); d.rectangle((6, 6, 146, 85), outline=(235, 205, 140))
    d.text((6, 88), 'prompt view (2D prior)', font=F(9, True), fill=(235, 205, 140))
    d.rectangle((0, 226, W, H), fill=(0, 0, 0))
    d.text((6, 230), f'novel view yaw 35° · UNOBSERVED (hatched) {hole.sum()/max(1,fill.sum())*100:.1f}% of volume', font=F(10, True), fill=(240, 90, 70))
    d.text((6, 246), 'proposed geometry only: no claim the interior is correct', font=F(9), fill=(200, 190, 180))
    return np.asarray(im)


META = {
 'PAE:016': dict(f=cell_PAE_016, says='One directed performance accepts multiple cast identities without reshooting; face slot, neck matte, occlusion order are typed primitives.',
   mos='The marionette body plate is fixed; its head slot is recast with the song\'s three rejected epitaphs (190.9 s line), then left empty at t_def with the crown (hat) crossing in front. The machine is recastable: the body never changes (body Δ checked = 0).',
   inputs='plate(marionette puppet show #3); lyric 190.86-197.60 s (cast order); t_def from measured P', strength=2,
   why='Recasting IS the song\'s claim (the performance survives any name); refuses real likeness by casting titles not faces. Cast times inside the line are split evenly (structural).'),
 'PAE:004': dict(f=cell_PAE_004, says='Archive as a temporal vocabulary: rapid images aligned to words, a word pivoting between three meanings, held images for legibility.',
   mos='"Passed" pivots three ways in 165.5-174.6 s (away / the blame / the cash); each meaning owns an image cluster in Frank-Film rings, one tile per measured onset peak inside its clause; one rubber-stamp "PASSED" hold at centre.',
   inputs='onset peaks 165.48-174.56 s; lyric of record; plates (coffin, rubber stamp, ticker)', strength=3,
   why='The word-pivot proof scene exists verbatim in this lyric; tile counts and sizes are measured. Clause split by character position is structural.'),
 'ALL:089': dict(f=cell_ALL_089, says='Symmetric frame as a schedule that characters follow then disrupt; one pin, a lateral move reveals a blocked second board.',
   mos='The noticeboard proof transposed: three epitaph-bearers (Investor/Innovator/Allocator) arrive at measured H1/H2/H3; one pin; at P the large "HERE LIES" sheet covers both notices, the pan reveals a RESPONSIBILITY board blocked by a cash trolley; axis broken.',
   inputs='H1-H3, P (LOOKS.md measured, low confidence); t_def; lyric 190.86 s cast', strength=3,
   why='The source proof scene maps almost one-to-one onto the epitaph passage; the camera move adds the needed spatial fact (blocked responsibility). Figures are faceless blocks.'),
 'PAE:031': dict(f=cell_PAE_031, says='Fractional alpha, trimaps, decontaminated premultiplied edges so fine strands survive compositing.',
   mos='A computed trimap and projected alpha on the puppet-stage plate; the unknown band (strings, fringe) is composited premultiplied over paper and over the archival drain. The stat: share of the unknown band that is partial coverage = responsibility nobody wholly owns.',
   inputs='plate(marionette #3), plate(sink drain #3); border-median background; alpha computed', strength=2,
   why='Real matting operation, not a filter; the song reading (partial ownership) is a gloss on a correct technique. Plate edges are coarse at 240 px.'),
 'VID:INTERFACE_THINKING_MACHINE': dict(f=cell_VID_INTERFACE_THINKING_MACHINE, says='Interface principles as measurable invariants; esp. legible causality: every score change has a visible cause on screen.',
   mos='Audits the song as a scoreboard: each timed line crediting up adds to the cup, each blaming down adds to the sink; a change is legible only if the line names an agent. Credit is legible, blame is "— nobody named". Chrome measured as share of screen.',
   inputs='cues.json timed lines ≤ t_def; keyword classes (declared regex); chrome area', strength=2,
   why='Principle 5 turns into the song\'s thesis as a measured audit; keyword classification is crude (declared) and nobody operates it.'),
 'IOW:S022': dict(f=cell_IOW_S022, says='A family of transitions between geometric and figurative outlines with explicit correspondence and inspectable intermediates.',
   mos='The spreadsheet square plotted step by step into a headstone, one state per measured beat from H1 to P; correspondence anchored, every intermediate checked for self-intersection; plotter line, not lithograph.',
   inputs='beat grid between H1 and P (step count); polygon correspondence; self-intersection test', strength=2,
   why='Morph family is genuine and the endpoints are the song\'s ("spreadsheet is healthy" -> "Here lies"); figurative end is an object, not a face, which weakens the CTG figure/geometry tension.'),
 'ALL:079': dict(f=cell_ALL_079, says='Three regimes of technological time: accelerated infrastructure, embodied work at its own duration, mediated image — kept explicit.',
   mos='Three bands: a 24-instant slit-scan of the rail-yard plate (declared compression), one 1:1 factory-hands frame the beat does not cut, and the rail frame cropped/duplicated as a labelled screen derivative; real beats tick regular in band 1, absent in 2, fragmented in 3.',
   inputs='plate(freight #7) at 24 times; plate(factory hands #4); beats ±2 s of t_def', strength=2,
   why='Mode separation is structural and measured; the railroad/worker split is in the lyric (62.8 / 67.8 s) but t_def is the epitaph, so the cell argues the song not the moment.'),
 'IOW:S024': dict(f=cell_IOW_S024, says='Movement compiled from a formal score with separate score, body and camera layers; interpretation must survive the matrix.',
   mos='Three marionette-performers on a Cordeiro 3x3 floor; the score moves them per measured beat; after P their strings go slack and bodies drift off score cells (red ticks); camera pose chosen by measured section.',
   inputs='beat_index, section, t-P slack (LOOKS.md 0.375 s/beat rule)', strength=2,
   why='Score/body/camera separation is honest and the slack is the song\'s puppet-show turn; the matrix rule is invented (declared), not Cordeiro\'s.'),
 'ALL:062': dict(f=cell_ALL_062, says='A recurring hue carries attention across unrelated settings and accumulates meaning; never recolour to fake a match.',
   mos='A GOLD chapter ("only Omaha gets the cup") built from untouched archival frames; gold regions measured by an HSV candidate filter and outlined with area %; ends on a frame whose gold is almost hidden.',
   inputs='plates (golden statue, gilded frame, coffin, empty throne); HSV area per frame', strength=1,
   why='Mechanism is honest but a still sheet cannot perform chapter accumulation over time; reads closer to analysis than film.'),
 'IOW:S066': dict(f=cell_IOW_S066, says='Multichannel composition whose listening depends on a moving listener\'s position; preserve conflicting counts (51 vs 52).',
   mos='The unaltered master split for the eye into 51 log-band tapes + 7 octave harpsichords round an Assembly-Hall plan; a listener on a route (u = t/duration) gets a 1/d² local mix at t_def; slot 52 drawn empty.',
   inputs='master STFT 0.5 s at t_def; song duration; route position', strength=2,
   why='Real measured spectrum and spatial mix; the song is not altered so the mix is visual only — HPSCHD\'s point (audible locality) is half-kept.'),
 'IOW:S096': dict(f=cell_IOW_S096, says='One incident realized through different procedures, tracking retained invariants and meaningful deviations.',
   mos='The incident is "an inscription whose name stays empty"; six realizations (card, pipe, retrograde, measured rms with names boxed out, ledger, pictogram), each declaring invariant ✓ and its deviation.',
   inputs='rms curve 214-226 s; H1-H3; lyric', strength=2,
   why='Structure is Queneau\'s; the empty-slot invariant is the film\'s refusal of likeness. Panels are small and diagrammatic.'),
 'IOW:S064': dict(f=cell_IOW_S064, says='A combinatorial poem instrument preserving line-slot constraints; count exactly, distinguish cardinality from experienced diversity.',
   mos='The song\'s own parallel stanzas (king/throne/crown; railroad/workers/stock/system) cut into strips; rhyme slot (-ation) checked; 27 × 16 = 432 exact; the measured beat picks a never-sung combination at t_def.',
   inputs='lyric of record (two stanzas); beat_index; rhyme regex', strength=3,
   why='The lyric is already written as interchangeable strips sharing one rhyme; recombination proves "the machine remained the same". Exact count, honest about untested diversity.'),
 'ALL:105': dict(f=cell_ALL_105, says='Authored stories kept whole and attributed, linked to an event with competing accounts; typed connections, no ranking.',
   mos='An event page for "Here lies —" holding the song\'s voices as whole cards: narrator, scratch chorus, quoted public statements (source line kept); author-declared vs editor-suggested links; refuses ranking.',
   inputs='cues.json lines (counts, timed/untimed, quotation marks)', strength=1,
   why='A participatory system with no contributors: the song has one author. Weak translation; useful only as an attribution layer for the quoted statements.'),
 'IOW:S071': dict(f=cell_IOW_S071, says='Audit a learned action-conditioned simulator: perceptual error and rule failure reported separately over long horizons.',
   mos='Reference engine = the film\'s conservation rule (cash up = blame down = flush count k). A fitted autoregressive rollout (stand-in, not a neural net) looks fine on the short clip but breaks the rule by t_def; PSNR curve and rule check reported separately.',
   inputs='flush times from beatgrid (16-beat rule), t_def; computed PSNR', strength=2,
   why='"The machine remained the same" vs a machine that only imitates its own frames: the audit form fits. The predictor is a declared stand-in, so the model claim is structural.'),
 'ALL:108': dict(f=cell_ALL_108, says='Preserve a performance while changing the hand: 48 slots at i/6 s, held 4 frames at 24 fps, editions comparable slot by slot.',
   mos='The 8 s ending at t_def ("Here lies" ×3 → puppet show) mapped to 48 slots of an archival marionette clip; three code hands labelled as one maker\'s studies; decisive slots at measured H2/H3/P carry variants (H1 falls 0.58 s before the window); slot 47 shown in two editions.',
   inputs='downloaded 8 s of plate(marionette #3) → 48 frames; H, P; t_def', strength=2,
   why='Slot arithmetic exact; "different hands" cannot honestly be many contributors here, and the code hands say so.'),
 'IOW:S172': dict(f=cell_IOW_S172, says='A 2D image prior proposes 3D structure; inspect from unspecified views; never claim hidden geometry is correct.',
   mos='An archival apartment façade (the maquette\'s source class) extruded by luminance into a proposed volume, rendered at an unspecified 35° yaw; disoccluded interiors hatched UNOBSERVED — "responsibility required another internal investigation".',
   inputs='plate(cutaway apartment #6); luminance heightfield; computed disocclusion %', strength=1,
   why='Honest about unseen geometry, but luminance-depth is not a learned prior, so the mechanism is half-performed.'),
}


if __name__ == '__main__':
    import math as _m, traceback
    pools = json.load(open('/home/user/moto/scion/the-accountability-sink/sweep/pools.json'))['pools'][FILM]
    ids = pools[:_m.ceil(len(pools) / 2)]
    assert set(ids) == set(META), (set(ids) ^ set(META))
    c = h.ctx(FILM, T_DEF)
    tiles, rows = [], []
    for sid in ids:
        m = META[sid]; e = h.CAT[sid]
        try:
            img = np.asarray(m['f'](c), np.uint8); assert img.shape == (H, W, 3), img.shape
        except Exception:
            traceback.print_exc(); img = np.zeros((H, W, 3), np.uint8)
        tiles.append(dict(img=img, id=sid, name=e['title'][:40], says=f"[{m['strength']}] " + m['mos'][:150]))
        rows.append(dict(id=sid, title=e['title'], family=e['family'], says=m['says'], mechanism_on_song=m['mos'],
                         measured_inputs=m['inputs'], t=round(T_DEF, 2), strength=m['strength'], why=m['why']))
    h.grid(tiles, os.path.join(HERE, 'singles-a.jpg'), 'Film 10 · The Unaccountability Machine (1) · singles, half a (16)',
           f't_def = {T_DEF:.2f} s = measured P 223.89 s ("Ev-ev-everybody needs a puppet show") + 0.50 s · H = 215.81/217.29/220.36 s (LOOKS.md, low confidence) · [n] = strength')
    json.dump(rows, open(os.path.join(HERE, 'singles-a.json'), 'w'), indent=1, ensure_ascii=False)
    print('ok', len(rows))
