"""Film 06 . The Buck Stops Nowhere . Stage S singles, half b (pools['06'][15:], 15 lineages).

t_def = 96.50 s: the hinge of 06-buck-stops-nowhere/mutations/MUTATIONS.md ("A moment of silence...", ASR segment
95.89-100.87 s; cues.json marks the line untimed), 0.61 s after HINGE_IN = 95.89, when the buck lies on the coffin,
the flash has developed the back wall and the coffin lid starts to lift. Measured beat 228, section 8, rms 0.544.

Measured inputs only: harness.ctx (beat, section, rms/onset curves), cues.json line times, the film's own look-C
picture (mutations/out/frames, 93.50-105.50 s at 24 fps, fixed camera), its decision trace statelog_C.json / _A.json,
its world geometry (mutations.py imported unchanged: proj, desk_pos, CHART, KIND), and harness.plate() archive hits
(candidates, rights unchecked).  Close-up office plates #2/#3 (identifiable private individuals) are not used.
No likeness of any real person is synthesised; the coffin's occupant is never shown or named.
"""
import sys, os, json, math, hashlib, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import harness as h

ROOT = h.ROOT
MUT = f'{ROOT}/06-buck-stops-nowhere/mutations'
sys.path.insert(0, f'{MUT}/src')
import mutations as M  # the film's own world, imported unchanged

FILM, W, H_ = '06', 480, 270
T_DEF = 96.50
HINGE_IN, HINGE_OUT = M.HINGE_IN, M.HINGE_OUT
LOGC = json.load(open(f'{MUT}/out/statelog_C.json'))
LOGA = json.load(open(f'{MUT}/out/statelog_A.json'))
CUES = h.CUES[FILM]['lines']
GRIDB = np.array(h.GRID[FILM]['beat_times'])
S = 0.5  # 960x540 world -> 480x270 cell

def font(sz, b=False): return ImageFont.truetype(h.FONTB if b else h.FONT, sz)
def u8(a): return np.clip(a, 0, 255).astype(np.uint8)
def P2(p): return M.proj(p, S)[0]

def frame(t, full=False):
    """The film's own look-C picture at film time t (fixed camera); 960x540 if full."""
    f = int(round((t - 93.5) * 24)); f = max(0, min(287, f))
    im = Image.open(f'{MUT}/out/frames/{f:04d}.png').convert('RGB')
    return np.asarray(im if full else im.resize((W, H_), Image.LANCZOS)).astype(np.float32)

def small_text(img, xy, s, sz=10, fill=(235, 215, 160), bg=(0, 0, 0)):
    d = ImageDraw.Draw(img); f = font(sz)
    x, y = xy; bb = d.textbbox((x, y), s, font=f)
    d.rectangle([bb[0] - 2, bb[1] - 1, bb[2] + 2, bb[3] + 1], fill=bg); d.text((x, y), s, font=f, fill=fill)

def events_until(log, t): return [e for e in log if e['t'] <= t]

def buck_note(w=26, hh=11, col=(170, 186, 150)):
    """One banknote sprite (same pixels everywhere it is used)."""
    im = Image.new('RGBA', (w, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, hh - 1], fill=col + (255,), outline=(90, 104, 80, 255))
    d.ellipse([w // 2 - 3, hh // 2 - 3, w // 2 + 3, hh // 2 + 3], outline=(90, 104, 80, 255))
    return im

# ------------------------------------------------------------------ 1 PAE:044 multiplane parallax
def cell_PAE_044(c):
    """Six cut-out planes; camera glides laterally across the moment of silence; near planes move most.
    Behind the org-chart sign hides the buck; the far valley is the coffin (archival)."""
    u = (c['t'] - HINGE_IN) / (HINGE_OUT - HINGE_IN)          # measured glide: 0 at hinge, 1 at "make it quick"
    cx = -1.0 + 2.0 * min(1, max(0, u)) + 0.9                  # camera x in plane units (reveal underway at t_def)
    Z = [40.0, 12.0, 6.0, 4.0, 2.6, 1.4]                       # plane depths
    par = [1.0 / z for z in Z]; k = 220.0
    can = np.zeros((H_, W, 3), np.float32)
    fog = np.array([150, 150, 146], np.float32)
    def put(img, mask, dx, dy=0):
        nonlocal can
        sh = int(round(dx))
        img = np.roll(img, sh, 1); mask = np.roll(mask, sh, 1)
        if dy: img = np.roll(img, dy, 0); mask = np.roll(mask, dy, 0)
        can = can * (1 - mask[..., None]) + img * mask[..., None]
    def fogged(img, z): a = min(0.75, 2.2 / z ** 0.5 * 0.35 + (0.55 if z > 20 else 0.0)); return img * (1 - a) + fog * a
    # P0 valley: the coffin plate (Westerveld 1925, archival), small and deep
    p0 = h.plate(FILM, 6, 0.5).astype(np.float32)
    can[:] = fogged(p0, Z[0]); can = np.roll(can, int(-cx * par[0] * k), 1)
    # P1 long office hall (plate 4) with a cut-out arch through which the valley shows
    p1 = fogged(h.plate(FILM, 4, 0.5).astype(np.float32), Z[1]); m1 = np.ones((H_, W), np.float32)
    yy, xx = np.mgrid[0:H_, 0:W]; m1[((xx - 240) / 90.0) ** 2 + ((yy - 175) / 120.0) ** 2 < 1] = 0; m1[:40] = 0
    put(p1, m1, -cx * par[1] * k)
    # P2 two wings of a second office (plate 5)
    p2 = fogged(h.plate(FILM, 5, 0.3).astype(np.float32), Z[2]); m2 = np.zeros((H_, W), np.float32); m2[:, :120] = 1; m2[:, 360:] = 1
    put(p2, m2, -cx * par[2] * k)
    # P3 the buck, hiding behind the sign
    p3 = can.copy(); m3 = np.zeros((H_, W), np.float32)
    nb = np.asarray(buck_note(46, 20).convert('RGBA')).astype(np.float32)
    p3[150:170, 255:301] = nb[..., :3]; m3[150:170, 255:301] = nb[..., 3] / 255
    put(p3, m3, -cx * par[3] * k)
    # P4 the sign: the film's own org chart, cut from the developed wall, on a post
    fr = frame(c['t'], True)
    chart = np.asarray(Image.fromarray(u8(fr[30:150, 180:780])).resize((210, 42))).astype(np.float32)
    p4 = np.zeros((H_, W, 3), np.float32); m4 = np.zeros((H_, W), np.float32)
    p4[118:160, 175:385] = chart * 1.15; m4[118:160, 175:385] = 1
    p4[160:270, 274:286] = 52; m4[160:270, 274:286] = 1
    put(p4, m4, -cx * par[4] * k)
    # P5 near foreground: a clerk's shoulder and desk edge from the film's own frame, dark
    f5 = frame(c['t']); p5 = f5 * 0.45; m5 = np.zeros((H_, W), np.float32); m5[205:, :150] = 1; m5[225:, 150:250] = 1
    put(np.roll(p5, 70, 1), m5, -cx * par[5] * k)
    im = Image.fromarray(u8(can))
    small_text(im, (4, 255), f'parallax px/plane {", ".join(f"{cx*p*k:+.0f}" for p in par)}  (glide u={u:.2f})', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 2 IOW:S239 Lyotard
def cell_IOW_S239(c):
    """Fixed-criterion branch (left) vs a rule-invention branch (right) on the same frame; the bar is not lowered."""
    fr = frame(c['t']); ev = [e for e in events_until(LOGC, c['t']) if e['leg'] == 'fwd']
    hold = np.zeros(8)
    for a, b in zip(ev, ev[1:] + [dict(t=HINGE_IN)]):
        hold[a['to']] += b['t'] - a['t']
    kmax = int(np.argmax(hold))
    # right branch: invented rule "the buck stops at the desk that held it longest"
    yy, xx = np.mgrid[0:H_, 0:W]
    p = P2(M.desk_pos(kmax) + np.array([0, 0.75, 0]))
    spot = np.exp(-(((xx - p[0]) / 38.0) ** 2 + ((yy - p[1]) / 30.0) ** 2))
    right = fr * (0.28 + 1.25 * spot[..., None]); right[..., 2] *= 0.85
    out = fr.copy(); out[:, 240:] = right[:, 240:]
    if p[0] < 240:  # the desk sits in the left half: show the right branch as a mirrored inset? no: swap halves
        out = right.copy(); out[:, 240:] = fr[:, 240:]
    # the quality bar: same wall height in both branches (MUTATIONS fix threshold D=0.35 -> line at chart bottom row)
    ybar = int(P2([0, 1.95 - M.BOXH / 2 - 0.05, M.WALLZ])[1])
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    d.line([(0, ybar), (W, ybar)], fill=(220, 60, 50), width=2)
    d.line([(240, 0), (240, H_)], fill=(10, 10, 10), width=3)
    small_text(im, (4, 4), 'fixed rule: nobody stops it' if p[0] >= 240 else 'invented: desk %d held %.0f s' % (kmax, hold[kmax]), 10)
    small_text(im, (244, 4), 'invented: desk %d held %.0f s' % (kmax, hold[kmax]) if p[0] >= 240 else 'fixed rule: nobody stops it', 10)
    return np.asarray(im)

# ------------------------------------------------------------------ 3 IOW:S078 Llull Ars brevis
LL = list('BCDEFGHIK')
def cell_IOW_S078(c):
    """The desk ring IS Llull's circle: 9 letters (8 desks + K = the board box on the wall); all 36 chords drawn
    through the room; the 8 chords to K are syntactically illegal (the board is masked) and are struck."""
    fr = frame(c['t']) * 0.62 + np.array([30, 22, 8])
    pts = [P2(M.desk_pos(k) + np.array([0, 0.78, 0])) for k in range(8)] + [P2([0, 2.95, M.WALLZ])]
    im = Image.fromarray(u8(fr)).convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    pairs = [(i, j) for i in range(9) for j in range(i + 1, 9)]
    cur = pairs[c['beat_index'] % 36]
    for i, j in pairs:
        a, b = tuple(pts[i]), tuple(pts[j])
        if j == 8:  # illegal: struck red dashes
            n = 14
            for s in range(0, n, 2):
                p0 = (a[0] + (b[0] - a[0]) * s / n, a[1] + (b[1] - a[1]) * s / n)
                p1 = (a[0] + (b[0] - a[0]) * (s + 1) / n, a[1] + (b[1] - a[1]) * (s + 1) / n)
                d.line([p0, p1], fill=(200, 40, 30, 200), width=1)
        else:
            d.line([a, b], fill=(225, 190, 110, 120), width=1)
    a, b = tuple(pts[cur[0]]), tuple(pts[cur[1]])
    d.line([a, b], fill=(255, 235, 150, 255), width=3)
    for k, p in enumerate(pts):
        r = 9
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(232, 214, 170, 235), outline=(110, 70, 30, 255))
        d.text((p[0] - 4, p[1] - 7), LL[k], font=font(11, True), fill=(120, 30, 20, 255))
    im = Image.alpha_composite(im, ov).convert('RGB')
    legal = cur[1] != 8
    small_text(im, (4, 254), f'beat {c["beat_index"]} -> {LL[cur[0]]}{LL[cur[1]]}: '
               + ('LEGAL, not shown true' if legal else 'ILLEGAL (K masked)') + '   28 legal / 8 struck of 36', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 4 IOW:S058 HES hypertext
def cell_IOW_S058(c):
    """Lyric spans as anchors; links strung as threads from desks to their boxes to managers to the board.
    The revision at the hinge (flash re-develops the wall) keeps every anchor except the board's: its link dangles."""
    fr = frame(c['t'])
    im = Image.fromarray(u8(fr * 0.85)); d = ImageDraw.Draw(im)
    timed = [l for l in CUES if l.get('timed')]; untimed = [l for l in CUES if not l.get('timed')]
    reps = sum(1 for l in CUES if 'buck stops nowhere' in l['text'].lower())
    mg = [P2([-1.3, 2.45 - 0.16, M.WALLZ]), P2([1.3, 2.45 - 0.16, M.WALLZ])]
    board = P2([0, 2.95, M.WALLZ])
    red = (190, 40, 36)
    for k in range(8):
        a = P2(M.desk_pos(k) + np.array([0, 0.78, 0])); bx = M.chart_box_of_desk(k)
        b = P2(bx - np.array([0, M.BOXH / 2, 0])); top = P2(bx + np.array([0, M.BOXH / 2, 0]))
        d.line([tuple(a), tuple(b)], fill=red, width=1)
        m = mg[0] if bx[0] < 0 else mg[1]; d.line([tuple(top), tuple(m)], fill=red, width=1)
        for p in (a, b): d.ellipse([p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2], fill=(240, 220, 120))
    # managers -> board: anchor missing after revision. Thread falls in a catenary and ends in air
    for m in mg:
        pts = [(m[0] + (board[0] - m[0]) * s, m[1] - 4 + 30 * s * s) for s in np.linspace(0, 0.8, 12)]
        d.line(pts, fill=red, width=2); e = pts[-1]
        d.ellipse([e[0] - 3, e[1] - 3, e[0] + 3, e[1] + 3], outline=(250, 250, 250), width=1)
    d.rectangle([board[0] - 20, board[1] - 7, board[0] + 20, board[1] + 7], fill=tuple(int(v) for v in fr[int(board[1]), 10]))
    # coffin: the untimed line that is being sung right now is a span with no anchor at all
    cf = P2(M.COFFIN + np.array([0, 0.8, 0]))
    for s in range(6):
        d.line([(cf[0] - 12 + 5 * s, cf[1] - 2), (cf[0] - 12 + 5 * s + 3, cf[1] - 2)], fill=(250, 250, 250), width=1)
    small_text(im, (4, 254), f'{len(timed)} anchored lines / {len(untimed)} dangling (this one too) / "buck stops nowhere" x{reps}', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 5 IOW:S177 Geometry Nodes
def cell_IOW_S177(c):
    """Circle -> Distribute(count = forward passes so far) -> Instance(one desk+clerk, cut from the film) ->
    Realize only the instance holding the buck. Every other desk is the same source, by hash."""
    full = frame(c['t'], True)
    src = Image.fromarray(u8(full[300:470, 220:400])).convert('RGBA')  # desk 5 + clerk: the source geometry
    g = np.asarray(src.convert('L')).astype(np.float32); a = (np.abs(g - np.median(g)) > 10).astype(np.uint8) * 255
    src.putalpha(Image.fromarray(a).filter(ImageFilter.GaussianBlur(1)))
    sh = hashlib.sha1(np.asarray(src).tobytes()).hexdigest()[:8]
    ev = [e for e in events_until(LOGC, c['t']) if e['leg'] in ('fwd', 'hinge')]
    N = len(ev)
    bg = np.zeros((H_, W, 3), np.float32) + np.array([58, 58, 56])
    yy, xx = np.mgrid[0:H_, 0:W]; bg *= (0.55 + 0.45 * np.exp(-(((xx - 240) / 260) ** 2 + ((yy - 150) / 160) ** 2)))[..., None]
    im = Image.fromarray(u8(bg)).convert('RGBA')
    pts = []
    for i in range(N):  # golden-angle spiral on a tilted floor plane
        r = 26 + 9.5 * math.sqrt(i + 1) * 3.0; th = i * 2.39996
        x = 240 + r * math.cos(th); y = 150 + 0.42 * r * math.sin(th); sc = 0.16 + 0.22 * (y / H_)
        pts.append((y, x, sc, i))
    holder_i = N - 1  # the last event placed the buck: that instance is realized
    for y, x, sc, i in sorted(pts):
        w = max(4, int(src.width * sc)); hh = max(4, int(src.height * sc))
        s2 = src.resize((w, hh))
        if i == holder_i:
            arr = np.asarray(s2).astype(np.float32); arr[..., :3] = arr[..., :3] * np.array([0.8, 1.15, 0.75]) + 20
            s2 = Image.fromarray(u8(arr), 'RGBA').resize((int(w * 1.6), int(hh * 1.6)))
        im.alpha_composite(s2, (int(x - s2.width / 2), int(y - s2.height)))
    cof = Image.fromarray(u8(full[290:350, 360:600]))
    im.paste(cof.resize((96, 24)), (192, 138))
    im = im.convert('RGB')
    small_text(im, (4, 254), f'Distribute count={N} (passes to t) -> Instance src#{sh} x{N - 1} -> Realize 1 (holder)', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 6 OUL:oupeinpo
def cell_OUL_oupeinpo(c):
    """Same 16 tiles of the frame, blue forbidden. Six tiles marked amber (brightest = most developed at t).
    A: the six form one figure (r1-2 x c1-3). B: dispersed into three pairs (r1c1-2, r3c1-2, r4c3-4)."""
    fr = frame(c['t'])
    fr[..., 2] = np.minimum(fr[..., 2], (fr[..., 0] + fr[..., 1]) / 2 * 0.92)  # excluded hue group: blue
    tw, th = 120, 67
    tiles = [fr[r * th:(r + 1) * th, q * tw:(q + 1) * tw].copy() for r in range(4) for q in range(4)]
    lum = [t.mean() for t in tiles]; marked = list(np.argsort(lum)[::-1][:6])
    for i in marked: tiles[i] = tiles[i] * np.array([1.18, 0.95, 0.45]) + np.array([30, 14, 0])
    others = [i for i in range(16) if i not in marked]
    slotsA = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]
    slotsB = [(0, 0), (0, 1), (2, 0), (2, 1), (3, 2), (3, 3)]
    def assemble(slots):
        can = np.zeros((th * 4, tw * 4, 3), np.float32); used = set(slots); rest = [(r, q) for r in range(4) for q in range(4) if (r, q) not in used]
        for i, (r, q) in zip(marked, slots): can[r * th:(r + 1) * th, q * tw:(q + 1) * tw] = tiles[i]
        for i, (r, q) in zip(others, rest): can[r * th:(r + 1) * th, q * tw:(q + 1) * tw] = tiles[i]
        for r in range(1, 4): can[r * th - 1:r * th + 1] = 20
        for q in range(1, 4): can[:, q * tw - 1:q * tw + 1] = 20
        return np.asarray(Image.fromarray(u8(can)).resize((236, 132)))
    out = np.zeros((H_, W, 3), np.uint8) + 18
    A, B = assemble(slotsA), assemble(slotsB)
    out[69:201, 2:238] = A; out[69:201, 242:478] = B
    im = Image.fromarray(out)
    small_text(im, (6, 50), 'A  forward leg: one figure', 10); small_text(im, (246, 50), 'B  after the hinge: 3 pairs', 10)
    small_text(im, (6, 206), 'same 16 tiles, each once, unrotated; no blue', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 7 IOW:S143 Garry's Mod
def cell_IOW_S143(c):
    """The org chart as a physics contraption: boxes hang on rope joints; only the board is welded to the wall.
    The song's onset curve over the 8 s before t shakes it; joints over their limit break and boxes fall."""
    fr = frame(c['t']); full = frame(c['t'], True)
    wallc = fr[60:100, 20].mean(0)
    nodes = [P2([x, y, M.WALLZ]) for x, y, k in M.CHART]
    labels = [k for _, _, k in M.CHART]
    crops = []
    for x, y, k in M.CHART:
        p = M.proj([x, y, M.WALLZ], 1.0)[0]; bw = int(M.BOXW * 800 / (M.WALLZ - M.CAM[2]) * 1.15); bh = int(bw * 0.45)
        cr = full[int(p[1] - bh / 2):int(p[1] + bh / 2), int(p[0] - bw / 2):int(p[0] + bw / 2)]
        crops.append(Image.fromarray(u8(cr)).resize((bw // 2 + 4, bh // 2 + 4)))
    bgim = fr.copy(); bgim[15:80, 90:390] = wallc  # wall stripped: the chart now hangs physically
    # joints: board(0)->mgr(1,2); mgr->bottom boxes
    joints = [(0, 1), (0, 2)] + [(1 if M.CHART[3 + k][0] < 0 else 2, 3 + k) for k in range(8)]
    pos = np.array(nodes, float); prev = pos.copy(); rest = {j: np.linalg.norm(pos[j[0]] - pos[j[1]]) for j in joints}
    alive = set(joints); hop = c['hop_s']; i1 = int(c['t'] / hop); i0 = int((c['t'] - 8.0) / hop)
    on = c['onset_curve'][i0:i1]; rng = np.random.default_rng(6)  # fixed seed: direction of each kick only
    floor_y = 205.0
    for s, o in enumerate(on):
        acc = np.zeros_like(pos); acc[:, 1] += 0.35
        acc[1:, 0] += (o ** 2) * 14 * rng.uniform(-1, 1, len(pos) - 1)
        nxt = pos + (pos - prev) * 0.97 + acc * 0.25; prev = pos; pos = nxt
        for _ in range(3):
            for j in list(alive):
                a, b = j; dv = pos[b] - pos[a]; L = np.linalg.norm(dv) + 1e-9
                if L > rest[j] * 1.9: alive.discard(j); continue
                corr = dv * (1 - rest[j] / L) * 0.5
                if a == 0: pos[b] -= corr * 2
                else: pos[a] += corr; pos[b] -= corr
            pos[0] = nodes[0]  # welded
        hit = pos[:, 1] > floor_y; pos[hit, 1] = floor_y; prev[hit] = pos[hit]
    im = Image.fromarray(u8(bgim)); d = ImageDraw.Draw(im)
    for a, b in joints:
        if (a, b) in alive: d.line([tuple(pos[a]), tuple(pos[b])], fill=(30, 30, 28), width=1)
        else:
            d.line([tuple(pos[a]), tuple(pos[a] + np.array([2, 10]))], fill=(30, 30, 28), width=1)
    d.rectangle([nodes[0][0] - 6, nodes[0][1] - 10, nodes[0][0] + 6, nodes[0][1] - 4], fill=(150, 150, 160))  # weld plate
    for i, cr in enumerate(crops):
        im.paste(cr, (int(pos[i][0] - cr.width / 2), int(pos[i][1] - cr.height / 2)))
    small_text(im, (4, 254), f'{len(alive)}/{len(joints)} rope joints hold after 8 s of measured onsets; board welded', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 8 IOW:S090 afternoon, a story
def cell_IOW_S090(c):
    """Desks are lexias; a desk's drawer link opens only if the reading history visited it twice (guard).
    Two reading histories of the same room: look C's trace (warm light) and look A's (cold light)."""
    fr = frame(c['t']) * 0.7
    im = Image.fromarray(u8(fr)).convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def visits(log):
        v = np.zeros(9, int)
        for e in events_until(log, c['t']):
            if e['act'] in ('pass', 'lay') or e['leg'] == 'hinge': v[e['to']] += 1
        return v
    vc, va = visits(LOGC), visits(LOGA)
    for k in range(8):
        p = P2(M.desk_pos(k) + np.array([0, 0.55, 0])); w = 20
        if vc[k] >= 2:
            d.polygon([(p[0] - w, p[1]), (p[0] + w, p[1]), (p[0] + w * 2.2, p[1] + 40), (p[0] - w * 2.2, p[1] + 40)], fill=(255, 200, 110, 90))
            d.rectangle([p[0] - w, p[1] - 4, p[0] + w, p[1] + 2], fill=(255, 215, 140, 230))
        if va[k] >= 2:
            d.rectangle([p[0] - w + 3, p[1] + 3, p[0] + w - 3, p[1] + 7], fill=(140, 180, 255, 200))
        if vc[k] < 2 and va[k] < 2:
            d.rectangle([p[0] - 5, p[1] - 3, p[0] + 5, p[1] + 3], outline=(90, 90, 90, 255))
    allc = (vc[:8] > 0).all()
    cf = P2(M.COFFIN + np.array([0, 0.6, 0]))
    if allc: d.polygon([(cf[0] - 50, cf[1]), (cf[0] + 50, cf[1]), (cf[0] + 70, cf[1] - 60), (cf[0] - 70, cf[1] - 60)], fill=(255, 240, 200, 60))
    im = Image.alpha_composite(im, ov).convert('RGB')
    small_text(im, (4, 254), f'guard visited>=2: C opens {int((vc[:8]>=2).sum())} drawers, A opens {int((va[:8]>=2).sum())}; lid link {"open" if allc else "shut"}', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 9 OUL:oumupo
def cell_OUL_oumupo(c):
    """Four 4-beat picture modules of the film itself (beats 221-236, measured grid), played in the order C-A-D-B.
    The beat pulse survives the shuffle: every join sits on a measured beat, and the accent lands on the same phase."""
    b0 = 221; mods = {n: (GRIDB[b0 + 4 * i], GRIDB[b0 + 4 * i + 4]) for i, n in enumerate('ABCD')}
    order = 'CADB'
    k = c['beat_index'] - b0; slot = k // 4; off = (k % 4) + c['beat_phase']
    src_mod = order[slot]; ta, tb = mods[src_mod]; ts = ta + (tb - ta) * off / 4
    img = frame(ts)
    img *= 1.0 + 0.25 * max(0.0, 1 - c['beat_phase'] * 4)  # the accent on the pulse: same in any order
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    # 15% strip: the order as four frames, playhead on the slot
    y0 = 230; tw = 120
    for i, n in enumerate(order):
        th = Image.fromarray(u8(frame(mods[n][0]))).resize((tw - 4, 36)); im.paste(th, (i * tw + 2, y0 + 2))
        d.text((i * tw + 6, y0 + 3), n, font=font(12, True), fill=(255, 220, 120))
    x = slot * tw + 2 + (tw - 4) * off / 4; d.line([(x, y0), (x, H_)], fill=(255, 60, 40), width=2)
    small_text(im, (4, 4), f'order C-A-D-B: slot {slot + 1} plays module {src_mod} at beat +{off:.2f}  (film {ts:.2f}s for {c["t"]:.2f}s)', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 10 IOW:S192 recomp harness
def cell_IOW_S192(c):
    """The rendered frame is the binary; the film's world (mutations.KIND per-pixel surface map, desk/coffin
    geometry, the trace's buck location) is the lifted program. Re-host = re-execute from the symbol map and
    replay the trace; pixels where native and lifted disagree are flagged, not silently repaired."""
    nat = frame(c['t'], True)
    kind = M.KIND; pal = {0: (0, 0, 0), 1: (60, 60, 60), 2: (110, 110, 108), 3: (90, 90, 90), 4: (90, 90, 90), 5: (70, 70, 70)}
    lift = np.zeros_like(nat)
    for kk, col in pal.items(): lift[kind == kk] = col
    im = Image.fromarray(u8(lift)); d = ImageDraw.Draw(im)
    def box(p, sz, col):
        pts = [M.proj(p + np.array([sx * sz[0] / 2, sy * sz[1], sz2 * sz[2] / 2]), 1.0)[0] for sx in (-1, 1) for sy in (0, 1) for sz2 in (-1, 1)]
        pts = np.array(pts); d.rectangle([pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max()], outline=col, width=2)
    for k in range(8): box(M.desk_pos(k), (1.05, 0.78, 0.62), (240, 170, 60))
    box(M.COFFIN, (2.0, 0.65, 0.62), (240, 170, 60))
    ev = events_until(LOGC, c['t'])[-1]
    bp = M.COFFIN + np.array([0, 0.66, 0]) if ev['to'] == 8 else M.desk_pos(ev['to']) + np.array([0, 0.78, 0])
    q = M.proj(bp, 1.0)[0]; d.ellipse([q[0] - 9, q[1] - 6, q[0] + 9, q[1] + 6], outline=(140, 255, 140), width=3)
    lift = np.asarray(im).astype(np.float32)
    diff = np.abs(nat.mean(2) - lift.mean(2)) > 38
    out = np.where((np.mgrid[0:540, 0:960][1] < 480 + 0.5 * (np.mgrid[0:540, 0:960][0] - 270))[..., None], nat, lift)
    out[diff & (np.mgrid[0:540, 0:960][1] >= 480)] = out[diff & (np.mgrid[0:540, 0:960][1] >= 480)] * 0.5 + np.array([110, 0, 0])
    im = Image.fromarray(u8(out)).resize((W, H_), Image.LANCZOS)
    small_text(im, (4, 254), f'native | lifted: {diff.mean() * 100:.0f}% px disagree (flagged red); buck replayed at {"coffin" if ev["to"] == 8 else "desk %d" % ev["to"]}', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 11 IOW:S273 screening room
def cell_IOW_S273(c):
    """Proof scene vs its control, at equal size: the last forward event before the hinge (#47, 5->4) and the
    event that mirrors it (#50, 4->5). The palindrome is formal; the perceivable difference is measured."""
    e47 = next(e for e in LOGC if e['i'] == 47); e50 = next(e for e in LOGC if e['mirrors'] == 47) if any(e.get('mirrors') == 47 for e in LOGC) else None
    e50 = next(e for e in LOGC if e.get('mirrors') == 47)
    A = frame(e47['t'] + 0.2); B = frame(e50['t'] + 0.2)
    dm = np.abs(A - B).mean(2) > 25
    out = A.copy(); out[:, 240:] = B[:, 240:]
    tint = out.copy(); tint[dm] = tint[dm] * 0.45 + np.array([150, 30, 20])
    out = tint
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im); d.line([(240, 0), (240, H_)], fill=(250, 240, 200), width=1)
    wall = dm[10:110].mean() * 100; floor = dm[120:].mean() * 100
    small_text(im, (4, 4), f'proof #47 {e47["t"]:.2f}s  {e47["frm"]}->{e47["to"]}', 9)
    small_text(im, (244, 4), f'mirror #50 {e50["t"]:.2f}s  {e50["frm"]}->{e50["to"]}', 9)
    small_text(im, (4, 254), f'changed px: wall {wall:.0f}%  room {floor:.0f}%  -> the palindrome is seen on the wall, not the buck', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 12 IOW:S130 Database of Virtual Art
PLATE_FOR_BOX = {'board': None, 'mgr0': 12, 'mgr1': 14, 0: 0, 1: 1, 2: 4, 3: 5, 4: 6, 5: 9, 6: 15, 7: 17}
def cell_IOW_S130(c):
    """Each box on the chart becomes a record; its picture is shown only if a manifestation was actually retrieved
    from the archive (harness.plate non-empty). The board has no manifestation and is left empty, not invented."""
    full = frame(c['t'], True); crop = full[0:300, 213:747]  # the wall, 534x300 -> 480x270
    sc = 480 / 534.0
    im = Image.fromarray(u8(crop)).resize((W, H_), Image.LANCZOS); d = ImageDraw.Draw(im)
    got = 0; mi = 0
    for x, y, k in M.CHART:
        key = ('mgr%d' % mi) if k == 'mgr' else k
        if k == 'mgr': mi += 1
        p = M.proj([x, y, M.WALLZ], 1.0)[0]; bw = M.BOXW * 800 / (M.WALLZ - M.CAM[2]) * 1.0; bh = bw * 0.41
        bx0, by0 = (p[0] - bw / 2 - 213) * sc, (p[1] - bh / 2) * sc; bw2, bh2 = int(bw * sc), int(bh * sc)
        pi = PLATE_FOR_BOX[key]
        pl = h.plate(FILM, pi, 0.5, w=bw2 * 2, h=bh2 * 2) if pi is not None else None
        if pl is not None and pl.mean() > 1:
            got += 1; im.paste(Image.fromarray(pl).resize((bw2, bh2)), (int(bx0), int(by0)))
            d.rectangle([bx0, by0, bx0 + bw2, by0 + bh2], outline=(230, 200, 120))
        else:
            d.rectangle([bx0, by0, bx0 + bw2, by0 + bh2], fill=(100, 100, 98), outline=(200, 60, 50))
    small_text(im, (4, 254), f'{got}/11 boxes have a retrieved manifestation; board: none on record, left empty', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 13 IOW:S161 Lenia
def cell_IOW_S161(c):
    """Lenia seeded by the developed exposure of the frame; steps = forward passes to t; growth centre mu nudged
    by measured rms. The organism lives in the marks, not in any clerk."""
    fr = frame(c['t']); g = fr.mean(2) / 255.0
    sm = np.asarray(Image.fromarray(u8(g * 255)).resize((240, 135))).astype(np.float32) / 255
    A = np.clip((sm - np.percentile(sm, 82)) * 4, 0, 1)
    R = 9; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; r = np.sqrt(xx ** 2 + yy ** 2) / R
    K = np.exp(4 - 1 / (r * (1 - r) + 1e-9)) * (r < 1); K /= K.sum()
    Kf = np.fft.fft2(np.pad(K, ((0, 135 - K.shape[0]), (0, 240 - K.shape[1]))))
    Kf = Kf * np.exp(2j * np.pi * (np.fft.fftfreq(135)[:, None] * R + np.fft.fftfreq(240)[None, :] * R))
    mu = 0.15 + 0.02 * (c['rms'] - 0.5); sig = 0.017
    steps = len([e for e in events_until(LOGC, c['t']) if e['leg'] in ('fwd', 'hinge')])
    for _ in range(steps):
        U = np.real(np.fft.ifft2(np.fft.fft2(A) * Kf))
        A = np.clip(A + 0.1 * (2 * np.exp(-((U - mu) ** 2) / (2 * sig ** 2)) - 1), 0, 1)
    Ab = np.asarray(Image.fromarray(u8(A * 255)).resize((W, H_), Image.BICUBIC)).astype(np.float32)[..., None] / 255
    ink = np.array([46, 30, 18], np.float32)
    out = fr * (1 - 0.85 * Ab) + ink * 0.85 * Ab
    out = out * (1 - 0.25 * Ab) + np.array([200, 160, 90]) * 0.25 * Ab * (Ab > 0.85)
    im = Image.fromarray(u8(out))
    small_text(im, (4, 254), f'Lenia R={R} mu={mu:.3f} sigma={sig} steps={steps} (passes to t), mass {A.mean() * 100:.1f}%', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 14 IOW:S252 identity resolution
def cell_IOW_S252(c):
    """Three archive hits share one title (Het crematorium Westerveld, 1925). Before any is used as 'the coffin',
    resolve identity from evidence: pixel correlation + source span. Merge only on evidence; never name the dead."""
    ps = h.plates(FILM); ids = [6, 9, 11]
    ims = [h.plate(FILM, i, 0.5).astype(np.float32) for i in ids]
    def sig(a): s = np.asarray(Image.fromarray(u8(a)).convert('L').resize((64, 36))).astype(np.float32).ravel(); s -= s.mean(); return s / (np.linalg.norm(s) + 1e-9)
    sg = [sig(a) for a in ims]; C = np.array([[float(sg[i] @ sg[j]) for j in range(3)] for i in range(3)])
    spans = [(ps[i]['in'], ps[i]['out']) for i in ids]
    out = np.zeros((H_, W, 3), np.float32) + 14
    # merged pairs share one continuous panel; unmerged are separated by a gap
    merge = [(a, b) for a in range(3) for b in range(a + 1, 3) if C[a, b] > 0.9]
    order = [0, 2, 1] if (0, 2) in merge else [0, 1, 2]
    x = 0
    for n, j in enumerate(order):
        w = 156
        pan = np.asarray(Image.fromarray(u8(ims[j])).resize((int(w * 270 / 152), 152))).astype(np.float32)
        l = (pan.shape[1] - w) // 2; out[50:202, x:x + w] = pan[:, l:l + w]
        gap = 0 if (n + 1 < 3 and tuple(sorted((j, order[n + 1]))) in merge) else 10
        x += w + gap
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    x = 0
    for n, j in enumerate(order):
        small_text(im, (x + 3, 34), f'hit #{ids[j]}  src {spans[j][0]:.0f}-{spans[j][1]:.0f}s', 9)
        gap = 0 if (n + 1 < 3 and tuple(sorted((j, order[n + 1]))) in merge) else 10
        x += 156 + gap
    small_text(im, (4, 8), 'same title x3 (Westerveld 1925)', 11)
    small_text(im, (4, 212), f'r(6,11)={C[0,2]:.2f} adjacent spans -> one object, two clips; r(6,9)={C[0,1]:.2f} -> NOT merged', 9)
    small_text(im, (4, 230), 'occupant: unresolved; reconstruction stops here', 9)
    return np.asarray(im)

# ------------------------------------------------------------------ 15 IOW:S222 Myers
def cell_IOW_S222(c):
    """One sign (the banknote, identical pixels) in three playable relations of the same room: offered (forward
    #47), laid on the coffin, untouchable (t_def), returned (mirror #50). The permitted action is drawn as hands' reach."""
    e47 = next(e for e in LOGC if e['i'] == 47); e50 = next(e for e in LOGC if e.get('mirrors') == 47)
    spec = [(e47['t'] + 0.15, e47['frm'], e47['to'], 'pass'), (c['t'], 8, None, 'none'), (e50['t'] + 0.15, e50['frm'], e50['to'], 'undo')]
    out = np.zeros((H_, W, 3), np.float32); note = buck_note(30, 13)
    for i, (t, a, b, act) in enumerate(spec):
        f = frame(t); x0 = 60 + 0  # common crop: the coffin and desks 4/5
        crop = f[60:270, 40:400]
        sl = np.asarray(Image.fromarray(u8(crop)).resize((160, 93 * 2 + 24))).astype(np.float32)
        out[30:30 + sl.shape[0], i * 160:(i + 1) * 160] = sl
    im = Image.fromarray(u8(out)).convert('RGBA'); d = ImageDraw.Draw(im)
    def to_cell(p, i): return ((p[0] - 40) * 160 / 360 + i * 160, (p[1] - 60) * 210 / 210 + 30)
    for i, (t, a, b, act) in enumerate(spec):
        pa = P2(M.COFFIN + np.array([0, 0.62, 0])) if a == 8 else P2(M.desk_pos(a) + np.array([0, 0.8, 0]))
        q = to_cell(pa, i)
        if act == 'none':
            q = (i * 160 + 80, q[1])
        im.alpha_composite(note, (int(q[0] - 15), int(q[1] - 6)))
        if act in ('pass', 'undo'):
            pb = to_cell(P2(M.desk_pos(b) + np.array([0, 0.8, 0])), i)
            col = (255, 220, 120, 255) if act == 'pass' else (140, 200, 255, 255)
            d.line([q, pb], fill=col, width=2); d.ellipse([pb[0] - 4, pb[1] - 4, pb[0] + 4, pb[1] + 4], outline=col, width=2)
        else:
            d.ellipse([q[0] - 24, q[1] - 14, q[0] + 24, q[1] + 14], outline=(220, 220, 220, 255), width=1)
        d.line([(i * 160, 0), (i * 160, H_)], fill=(0, 0, 0, 255), width=2)
    im = im.convert('RGB')
    for i, s in enumerate(['offered: pass', 'laid: no action', 'returned: undo']): small_text(im, (i * 160 + 4, 8), s, 10)
    small_text(im, (4, 248), 'same sprite, same pixels; three permitted actions', 9)
    return np.asarray(im)

CELLS = [('PAE:044', cell_PAE_044), ('IOW:S239', cell_IOW_S239), ('IOW:S078', cell_IOW_S078), ('IOW:S058', cell_IOW_S058),
         ('IOW:S177', cell_IOW_S177), ('OUL:oupeinpo', cell_OUL_oupeinpo), ('IOW:S143', cell_IOW_S143),
         ('IOW:S090', cell_IOW_S090), ('OUL:oumupo', cell_OUL_oumupo), ('IOW:S192', cell_IOW_S192),
         ('IOW:S273', cell_IOW_S273), ('IOW:S130', cell_IOW_S130), ('IOW:S161', cell_IOW_S161),
         ('IOW:S252', cell_IOW_S252), ('IOW:S222', cell_IOW_S222)]

def _m(title, family, says, mech, inputs, strength, why):
    return dict(title=title, family=family, says=says, mechanism_on_song=mech, measured_inputs=inputs, strength=strength, why=why)

META = {}  # filled below

if __name__ == '__main__':
    import math as _m2
    from meta_b import META
    pool = json.load(open(f'{ROOT}/sweep/pools.json'))['pools'][FILM]
    half = pool[_m2.ceil(len(pool) / 2):]
    assert sorted(half) == sorted(i for i, _ in CELLS), (half, [i for i, _ in CELLS])
    c = h.ctx(FILM, T_DEF)
    out, rows = [], []
    only = sys.argv[1:]
    for sid, fn in CELLS:
        if only and sid not in only: continue
        img = fn(c); assert img.shape == (H_, W, 3), (sid, img.shape)
        m = META[sid]
        out.append(dict(img=img, id=sid, name=m['title'][:40], says=m['says'], note=f's{m["strength"]}'))
        rows.append(dict(id=sid, title=m['title'], family=m['family'], says=m['says'], mechanism_on_song=m['mechanism_on_song'],
                         measured_inputs=m['measured_inputs'], t=T_DEF, strength=m['strength'], why=m['why']))
    sfx = '' if not only else '-test'
    h.grid(out, f'{ROOT}/sweep/06/singles-b{sfx}.jpg', "Film 06 · The Buck Stops Nowhere · singles b (15)",
           f't_def = {T_DEF:.2f} s = hinge +0.61 s ("A moment of silence...", ASR 95.89 s; MUTATIONS.md), beat {c["beat_index"]}, rms {c["rms"]:.2f}')
    if not only:
        json.dump(rows, open(f'{ROOT}/sweep/06/singles-b.json', 'w'), indent=1, ensure_ascii=False)
    print('ok', len(rows))
