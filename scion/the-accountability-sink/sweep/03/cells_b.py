"""Film 03 . The Oracle's Annual Report . Stage S singles, half b (pools['03'][15:], 15 lineages).

t_def = 33.150 s: M3 of 03-annual-report/looks/LOOKS.md ("(Ow!)", the last hit; hit 4 measured at 33.088 s
as a percussive-RMS peak in 03-annual-report/src/cues.json, plus 1.5 frames).  The hard cut is 34.412 s.
Measured inputs only: harness.ctx (beat, section, rms/onset curves), 03-annual-report/src/cues.json
(line times, the four hits 11.633 / 19.261 / 26.436 / 33.088, lamp strike 4.226), looks/edl.json (the
workers' hit-registered archive edit) and its decoded hand-only crops in 03-annual-report/out/cache,
looks/measurements.json (worker 8.6 vs sleeper 0.041 grey levels/frame), the pilot's own functions
(src/film.py: left_panel, right_panel, tape_left, tape_right, draw_hand) and harness.plate() hits.
Refused plates: #18 #21 All My Babies (never ironically), sleeper plates #19-23 (private individuals as "you").
Archival frames are candidates, rights unchecked.  No likeness of any real person is synthesised.
"""
import sys, os, json, math, hashlib
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import harness as h

ROOT = h.ROOT
A03 = f'{ROOT}/03-annual-report'
sys.path.insert(0, f'{A03}/src')
import film as F  # the pilot, imported unchanged

FILM, W, H_ = '03', 480, 270
T_DEF = 33.150
CUES = json.load(open(f'{A03}/src/cues.json'))
HITS = CUES['slams']
BEATS = np.array(CUES['beats'])
EDL = json.load(open(f'{A03}/looks/edl.json'))['segments']
MEAS = json.load(open(f'{A03}/looks/measurements.json'))
CACHE = {s['sid'][:8]: None for s in EDL}
FPS = 24
SEPIA = np.array([1.10, 0.96, 0.78])
NIGHT = np.array([0.80, 0.90, 1.12])

def font(sz, b=False): return ImageFont.truetype(h.FONTB if b else h.FONT, sz)
def arr(im): return np.asarray(im.convert('RGB'), np.uint8)
def u8(a): return np.clip(a, 0, 255).astype(np.uint8)
def fit(im, w=W, hh=H_):
    im = im if isinstance(im, Image.Image) else Image.fromarray(u8(im))
    s = max(w / im.width, hh / im.height); im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - hh) // 2
    return im.crop((l, t, l + w, t + hh))

def _cache(sid8):
    import glob
    if CACHE.get(sid8) is None:
        fs = sorted(glob.glob(f'{A03}/out/cache/{sid8}_960x540_*.npy')) or sorted(glob.glob(f'{A03}/out/cache/{sid8}_240x135_*.npy'))
        CACHE[sid8] = np.load(fs[0], mmap_mode='r')
    return CACHE[sid8]

def seg_at(t):
    f = int(round(t * FPS))
    for s in EDL:
        if s['film_f0'] <= f < s['film_f1']: return s, f
    return None, f

def workers_grey(t):
    """The workers' edit at film time t (grey, hand-only crop), or None before the lamp strike."""
    s, f = seg_at(t)
    if s is None: return None
    a = _cache(s['sid'][:8]); k = min(len(a) - 1, f - s['film_f0'])
    return np.asarray(a[k], np.float32)

def workers(t, w=W, hh=H_, tint=SEPIA):
    g = workers_grey(t)
    if g is None: return np.zeros((hh, w, 3), np.uint8)
    im = fit(Image.fromarray(u8(g)), w, hh)
    return u8(np.asarray(im, np.float32)[..., None] * tint)

def motion(t):
    a, b = workers_grey(t), workers_grey(t - 1 / FPS)
    if a is None or b is None or a.shape != b.shape: return None
    return np.abs(a - b)

def pilot(t, w=W, hh=H_):
    i = int(round(t * FPS)); return fit(F.frame(min(i, F.NFR - 1)).convert('RGB'), w, hh)

def sleeper(t, w=W, hh=H_):
    return fit(F.film_surface(F.left_panel(t), (0.92, 0.97, 1.08)), w, hh)

def caption(d, xy, s, sz=10, fill=(235, 220, 190)):
    x, y = xy; f = font(sz)
    tw = d.textlength(s, font=f)
    d.rectangle([x - 2, y - 1, x + tw + 2, y + sz + 2], fill=(0, 0, 0))
    d.text((x, y), s, font=f, fill=fill)

def grain(a, k=6, seed=0):
    r = np.random.default_rng(seed); return u8(a.astype(np.float32) + r.normal(0, k, a.shape[:2])[..., None])

# ======================================================================================================
# 1. OUL:a-morning-stroll : ONE ENCOUNTER ACROSS THREE ERAS
def cell_OUL_a_morning_stroll(c):
    """Protected beat = hand meets surface on hit 4 (33.088 s). Three eras, three render systems, the
    impact registered to one horizontal line. Era 3 exploits a new affordance: the surface is a screen,
    and the same slap is the sleeper's 'buy' tap."""
    t = c['t']; out = Image.new('RGB', (W, H_), (0, 0, 0)); bw = W // 3
    # era 1, 1940s: the real archive shot (Master Hands, slapping sand into a mould), photographic grain
    e1 = grain(workers(t, bw, H_, np.array([1.35, 1.32, 1.2])), 9, 1)
    out.paste(Image.fromarray(e1), (0, 0))
    # era 2, the pilot's drawn press: right_panel at the same t (the drawn glove on the bench)
    rp = F.film_surface(F.right_panel(t), (1.10, 0.96, 0.78))
    out.paste(fit(rp.crop((60, 260, 560, 680)), bw, H_), (bw, 0))
    # era 3, flat vector: a phone glass, the drawn glove tapping it at the same frame; the press becomes a tap
    e3 = Image.new('RGB', (bw, H_), (236, 232, 222)); d3 = ImageDraw.Draw(e3)
    d3.rounded_rectangle([22, 40, bw - 22, H_ + 30], 22, fill=(18, 18, 22))
    d3.rounded_rectangle([30, 52, bw - 30, H_ + 30], 14, fill=(30, 46, 40))
    # the chart on the glass is the pilot's own ledger: tape_left(t') sampled over 0..t, a line, no numbers
    xs = np.linspace(0, t, 40); ys = [F.tape_left(v) for v in xs]
    pts = [(36 + i * (bw - 72) / 39, 200 - (y - ys[0]) / (ys[-1] - ys[0] + 1e-6) * 110) for i, y in enumerate(ys)]
    d3.line(pts, fill=(120, 230, 140), width=3)
    sl = F.slam_env(t)
    ring = 10 + 40 * (1 - sl)
    d3.ellipse([bw / 2 - ring, 175 - ring, bw / 2 + ring, 175 + ring], outline=(255, 255, 255), width=2)
    F.draw_hand(e3, bw / 2 + 10, 205, 70, 0.30, 0.08, -0.25, (204, 170, 120), lift=min(1, abs(F.recoil(t)) / 72))
    out.paste(e3, (2 * bw, 0))
    d = ImageDraw.Draw(out)
    d.line([(0, 175), (W, 175)], fill=(200, 40, 24), width=1)        # the shared impact line
    for k in (1, 2): d.line([(k * bw, 0), (k * bw, H_)], fill=(0, 0, 0), width=3)
    for k, s in enumerate(('1940s photograph', 'pilot, drawn', 'glass, flat')): caption(d, (k * bw + 4, 4), s, 9)
    return arr(out)

# 2. IOW:S128 The Clock : clip clock must equal the present; unresolved minutes visible
def cell_IOW_S128(c):
    t = c['t']; now = 3 * 3600 + 14 * 60 + t                         # the pilot's declared clock: 03:14:00 + t
    pl = Image.fromarray(h.plate(FILM, 7, 0.5, 960, 540))              # Two Pay Days: a real wall clock behind a time-clock
    face = fit(pl.crop((570, 0, 870, 169)), W, H_)                     # crop to the clock + time-clock (no faces)
    a = np.asarray(face, np.float32)
    # the present sweeps the archive: only the sector already elapsed in the current minute is admitted,
    # the rest is the archive's own unverified minute (by eye ~8:45), shown as an unresolved negative
    yy, xx = np.mgrid[0:H_, 0:W]; cx, cy = (667 - 570) * 1.6, 92 * 1.6   # the archive clock's centre
    ang = (np.degrees(np.arctan2(xx - cx, -(yy - cy))) + 360) % 360
    sec = now % 60
    inside = ang <= sec * 6
    neg = (255 - a.mean(2, keepdims=True)) * np.array([0.62, 0.42, 0.42])
    out = np.where(inside[..., None], a * np.array([1.05, 1.0, 0.9]), neg)
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    r = 105; v = sec / 60 * 2 * math.pi
    d.line([(cx, cy), (cx + r * 1.2 * math.sin(v), cy - r * 1.2 * math.cos(v))], fill=(220, 40, 30), width=3)
    F.draw_clock_face(d, W - 52, 48, 34, t, (90, 84, 70), (190, 196, 206), (24, 26, 34))
    hh_, mm, ss = int(now // 3600), int(now % 3600 // 60), int(now % 60)
    caption(d, (W - 104, 92), f'film {hh_:02d}:{mm:02d}:{ss:02d}', 10)
    caption(d, (W - 186, H_ - 18), 'archive clock ~8:45 (by eye): unresolved', 9, (200, 150, 150))
    return arr(im)

# 3. IOW:S243 From Work to Text : the text is a tissue of fragments with lineage
def cell_IOW_S243(c):
    """Barthes: the Work is held in the hand, the Text is woven. The pilot's finished frame (the Work) is
    un-woven: warp threads from the sleeper (03:14 left panel), weft from the archive hands at the same t;
    over/under follows a twill. Every thread keeps its lineage as its edge colour (blue = pilot/sleeper,
    amber = Master Hands). The ledger plate (#24, a hand writing in a book) is the 'reader action' thread."""
    t = c['t']
    warp = np.asarray(sleeper(t), np.float32)
    weft = np.asarray(workers(t), np.float32)
    reader = np.asarray(Image.fromarray(h.plate(FILM, 24, 0.5)), np.float32)
    out = np.zeros((H_, W, 3), np.float32)
    tw = 12
    yy, xx = np.mgrid[0:H_, 0:W]
    ci, ri = xx // tw, yy // tw
    over = ((ci + ri) // 2) % 2 == 0            # 2/2 twill
    rd = (ci % 7 == 3)                           # every 7th warp thread is the reader's
    src_warp = np.where(rd[..., None], reader * 0.9, warp)
    out = np.where(over[..., None], src_warp, weft)
    # thread shading: each thread is rounded
    fx = (xx % tw) / tw; fy = (yy % tw) / tw
    sh = np.where(over, np.sin(np.pi * fx), np.sin(np.pi * fy)) * 0.45 + 0.6
    out = out * sh[..., None]
    edge = np.where(over, (xx % tw) == 0, (yy % tw) == 0)
    col = np.where(over[..., None], np.where(rd[..., None], np.array([120, 220, 140]), np.array([80, 120, 230])), np.array([230, 160, 60]))
    out = np.where(edge[..., None], col, out)
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    caption(d, (4, H_ - 16), 'warp: pilot sleeper | weft: Master Hands | green: plate #24 (reader)', 9)
    return arr(im)

# 4. IOW:S201 A Pattern Language : patterns compiled into a habitat; the inhabitant requirement tests it
def cell_IOW_S201(c):
    t = c['t']
    im = Image.new('RGB', (W, H_), (24, 22, 26)); d = ImageDraw.Draw(im)
    # one house in section. Upstairs = BED ALCOVE (188) + SLEEPING TO THE EAST (138) + LIGHT ON TWO SIDES (159)
    d.polygon([(40, 92), (240, 18), (440, 92)], fill=(70, 56, 50))
    d.rectangle([40, 92, 440, 160], fill=(58, 60, 76))
    for x in (44, 412):  # two windows: light on two sides
        d.rectangle([x, 104, x + 24, 146], fill=(214, 198, 140))
    d.polygon([(68, 104), (150, 160), (68, 160)], fill=(120, 110, 90))      # east light falls on the bed
    up = sleeper(t, 260, 120).crop((40, 50, 230, 120))
    im.paste(up.resize((260, 66)), (110, 94))
    # downstairs = the shop floor: no window (159 violated), one POOL OF LIGHT (252) over the bench only
    d.rectangle([40, 164, 440, 262], fill=(8, 7, 6))
    wk = Image.fromarray(workers(t, 400, 98))
    yy, xx = np.mgrid[0:98, 0:400]
    pool = np.clip(1 - np.hypot((xx - 200) / 170, (yy - 30) / 90), 0, 1) ** 1.2
    wk = Image.fromarray(u8(np.asarray(wk, np.float32) * pool[..., None] * 1.3))
    im.paste(wk, (40, 164))
    d.line([(40, 162), (440, 162)], fill=(140, 120, 90), width=4)
    # the inhabitant requirement, measured: hand motion in the rest window, sleeper vs workers
    r = MEAS['rest']
    caption(d, (44, 22), '188 bed alcove | 138 sleeping east | 159 light on two sides: MET', 9, (200, 220, 180))
    caption(d, (44, 246), f'159 FAILED, 252 one pool of light | rest test: hands move {r["workers_mean"]} vs {r["sleeper_mean"]} /frame', 9, (240, 170, 150))
    return arr(im)

# 5. IOW:S204 Generator : cubes propose reconfiguration from measured use; proposal != authority
def cell_IOW_S204(c):
    """Price/Frazer: the building gets 'bored' with unused cubes and proposes moving them. Use is measured:
    per-cube frame difference of the workers' footage at t, and the sleeper's 0.041/frame. Cubes over the
    workers are crowded and stay (in use); the sleeper's cubes are unused -> ghost proposals drift toward
    the workers. Proposals are outlines only: consent is the hit, and no hit has consented."""
    t = c['t']
    base = np.asarray(workers(t), np.float32)
    mo = motion(t)
    im = Image.new('RGB', (W, H_), (30, 30, 28)); d = ImageDraw.Draw(im)
    n = 8; cs = 30; gx0, gy0 = 6, 15
    sl = sleeper(t, W, H_)
    use = np.zeros((n, 15))
    if mo is not None:
        m = np.asarray(fit(Image.fromarray(u8(mo * 4)), W, H_), np.float32)
        for i in range(n):
            for j in range(15):
                use[i, j] = m[gy0 + i * cs: gy0 + (i + 1) * cs, gx0 + j * cs + 15: gx0 + (j + 1) * cs + 15].mean()
    thr = np.percentile(use, 55)
    for i in range(n):
        for j in range(15):
            x, y = gx0 + j * cs + 15, gy0 + i * cs
            box = (x + 2, y + 2, x + cs - 2, y + cs - 2)
            if j < 5:   # the sleeper's wing: occupancy 0.041 -> bored
                tile = sl.crop(box)
                tile = Image.fromarray(u8(np.asarray(tile, np.float32) * 0.5))
                im.paste(tile, box[:2])
                dx = 18 + 10 * ((i * 7 + j * 3) % 5)
                d.rectangle([box[0] + dx, box[1] - 4, box[2] + dx, box[3] - 4], outline=(120, 170, 255))
            else:
                tile = Image.fromarray(u8(base[box[1]:box[3], box[0]:box[2]] * (0.55 + 0.6 * (use[i, j] > thr))))
                im.paste(tile, box[:2])
                if use[i, j] > thr: d.rectangle(box, outline=(240, 180, 80))
    caption(d, (6, H_ - 16), 'blue outline = proposed move (bored cube) | amber = in use (measured motion) | none accepted', 9)
    return arr(im)

# 6. IOW:S069 Muybridge foot-movement diagram : diagram vs photograph, absent phases marked
def cell_IOW_S069(c):
    t = c['t']
    im = Image.new('RGB', (W, H_), (12, 12, 12)); d = ImageDraw.Draw(im)
    # Muybridge layout: 2 rows x 6 panes; top = photographs of the hand, bottom = the two-frame diagram
    # phases sampled every 2 frames around hit 4 (33.088); frames after the hard cut 34.412 do not exist
    pw, ph = 76, 96
    ts = [HITS[3] - 0.25 + k * 2 / FPS for k in range(6)]
    prev = None
    for k, tk in enumerate(ts):
        x = 6 + k * (pw + 3)
        g = workers_grey(tk)
        if g is None or tk > CUES['duration_s']:
            d.rectangle([x, 20, x + pw, 20 + ph], fill=(40, 40, 40))
            for q in range(0, pw + ph, 8): d.line([(x + q, 20), (x + q - ph, 20 + ph)], fill=(70, 70, 70))
            continue
        crop = Image.fromarray(u8(g)).resize((240, 135)).crop((70, 0, 70 + 92, 120)).resize((pw, ph))
        a = np.asarray(crop, np.float32)
        # Muybridge backdrop: a white grid of lines behind the subject (drawn on the dark parts only)
        yy, xx = np.mgrid[0:ph, 0:pw]; gridm = ((xx % 12 == 0) | (yy % 12 == 0)) & (a < 60)
        a = np.where(gridm, 200, a)
        im.paste(Image.fromarray(u8(a)).convert('RGB'), (x, 20))
        caption(d, (x + 2, 22), f'{k + 1}', 8)
        # diagram row: the edge trace of the hand only, as the 1878 two-frame diagram would abstract it
        e = np.asarray(Image.fromarray(u8(g)).resize((240, 135)).crop((70, 0, 162, 120)).resize((pw, ph)).filter(ImageFilter.FIND_EDGES), np.float32)
        tr = np.where(e > 40, 235, 18)
        if prev is not None:   # the moving part only: where this phase differs from the last
            tr = np.where(np.abs(a - prev) > 25, np.minimum(tr + 0, 235), tr * 0.25)
        im.paste(Image.fromarray(u8(np.stack([tr, tr * 0.9, tr * 0.7], -1))), (x, 24 + ph + 10))
        prev = a
        if abs(tk - HITS[3]) < 1.5 / FPS: d.rectangle([x - 1, 19, x + pw + 1, 21 + ph], outline=(220, 40, 30), width=2)
    # the sleeper's cycle closes trivially: drawn hand, zero phase change
    caption(d, (6, 4), 'top: photograph, 2-frame phases round hit 4 (red = contact) | bottom: diagram = moving part only', 9)
    s = sleeper(t, 120, 118).crop((0, 0, 0, 0)) if False else None
    caption(d, (6, H_ - 16), f'cycle does not close: worker never returns to rest (stillest decile {min(MEAS["rest"]["stillest_decile_of_each_hand_shot"])}/frame)', 9, (240, 170, 150))
    return arr(im)

# 7. IOW:S229 Intermedia : media must produce one another, not merely coexist
def cell_IOW_S229(c):
    """Sound makes the paper; paper wounds the image; image sets the paper's width. The ticker tape is
    cut from the song's own RMS curve 0..t (sound -> object). Wherever an onset peak was printed on it,
    the tape is punched, and the punch removes the archive pixels under it (object -> image). The tape's
    width at each point is the workers' measured frame-difference at that film time (image -> object)."""
    t = c['t']
    base = np.asarray(workers(t), np.float32) * 0.85
    im = Image.fromarray(u8(base)); d = ImageDraw.Draw(im)
    rms, on, hs = c['rms_curve'], c['onset_curve'], c['hop_s']
    n = int(t / hs)
    N = 220
    idx = np.linspace(0, n - 1, N).astype(int)
    # snake path across the frame
    path = [(10 + i * (W - 20) / (N - 1), H_ / 2 + 70 * math.sin(i / N * 2 * math.pi * 1.5)) for i in range(N)]
    widths = []
    for i, k in enumerate(idx):
        tk = k * hs
        mo = motion(tk) if i % 4 == 0 else None
        widths.append(None if mo is None else float(mo.mean()))
    wl = [w for w in widths if w is not None]; last = wl[0] if wl else 2
    for i in range(N):
        if widths[i] is None: widths[i] = last
        last = widths[i]
    mw = max(widths) + 1e-6
    hole = Image.new('L', (W, H_), 0); dh = ImageDraw.Draw(hole)
    for i in range(N - 1):
        k = idx[i]; wv = 6 + 16 * widths[i] / mw
        x, y = path[i]; amp = 22 * rms[k]
        d.line([(x, y - amp - wv / 2), (x, y + amp + wv / 2)], fill=(232, 222, 198), width=3)
        if on[k] > 0.30:
            dh.ellipse([x - 4, y - 4, x + 4, y + 4], fill=255)
            # the punch goes through the tape AND the image: a hole down to black, and a chad on the floor
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(0, 0, 0))
    hi = np.asarray(hole.filter(ImageFilter.MaxFilter(3)), np.float32)[..., None] / 255
    out = np.asarray(im, np.float32) * (1 - hi)
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    caption(d, (4, H_ - 16), 'tape edge = song RMS 0..t | holes = onsets > .30, punched through the archive | width = hands motion', 9)
    return arr(im)

# 8. IOW:S242 Image-Music-Text : anchorage, and three timelines that are not forced together
def cell_IOW_S242(c):
    """Barthes, 'Rhetoric of the Image': a caption anchors a polysemous image. One archive frame (hit 4)
    is split on its diagonal; each half is anchored by a different line of record, set as type lying on
    the bench. Neither line is sounding at t (the last line ended 27.62 s): text runs on its own clock and
    its type fades with time since sung; music owns the cut (hit 4); image owns its native 24 fps."""
    t = c['t']
    a = np.asarray(workers(t), np.float32)
    yy, xx = np.mgrid[0:H_, 0:W]
    upper = yy < (H_ - xx * H_ / W)
    cool = a.mean(2, keepdims=True) * np.array([0.8, 0.9, 1.15])
    out = np.where(upper[..., None], cool, a)
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    L = CUES['lines']
    for (ln, xy, col) in ((L[0], (14, 30), (200, 215, 255)), (L[2], (60, 232), (255, 220, 170))):
        age = t - ln['t1']; alpha = max(0.25, math.exp(-age / 40))
        f = font(17, True)
        d.text(xy, ln['text'], font=f, fill=tuple(int(v * alpha) for v in col))
    d.line([(0, H_), (W, 0)], fill=(0, 0, 0), width=2)
    caption(d, (W - 168, 4), f'image f{int(t*24)} | beat {c["beat_index"]} | text +{t - L[4]["t1"]:.2f}s', 9)
    return arr(im)

# 9. IOW:S094 Cahier des charges : Perec's building, a knight's tour, obligated items, one manque
def knight_tour(n=6):
    for start in range(n * n):
        seen = [[False] * n for _ in range(n)]; r, c0 = divmod(start, n); tour = [(r, c0)]; seen[r][c0] = True
        mv = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
        ok = True
        for _ in range(n * n - 1):
            cand = [(r + a, c0 + b) for a, b in mv if 0 <= r + a < n and 0 <= c0 + b < n and not seen[r + a][c0 + b]]
            if not cand: ok = False; break
            r, c0 = min(cand, key=lambda p: sum(1 for a, b in mv if 0 <= p[0] + a < n and 0 <= p[1] + b < n and not seen[p[0] + a][p[1] + b]))
            seen[r][c0] = True; tour.append((r, c0))
        if ok: return tour
def cell_IOW_S094(c):
    """La Vie mode d'emploi: the facade is removed and the chapters walk the rooms by a knight's tour; the
    cahier obliges items per room and keeps a deliberate 'manque'. Here: 36 rooms, one per measured beat
    (69 beats -> the tour wraps once); each visited room holds the frame of the film at the beat it was
    entered (sleeper before the lamp strike 4.226 s, workers after). Obligated item per room from a 6x6
    latin square over {clock, ticker, glove, card, lamp, bed}; the manque: the room entered on hit 4 is
    owed a bed and stays empty."""
    t = c['t']; tour = knight_tour(6)
    im = Image.new('RGB', (W, H_), (20, 18, 16)); d = ImageDraw.Draw(im)
    bx, by, rw, rh = 60, 14, 60, 40
    d.polygon([(bx - 10, by + 4), (bx + 3 * rw, by - 10), (bx + 6 * rw + 10, by + 4)], fill=(60, 50, 44))
    items = ['clock', 'ticker', 'glove', 'card', 'lamp', 'bed']
    bi = [i for i, b in enumerate(BEATS) if b <= t]
    visits = {}
    for i in bi: visits[tour[i % 36]] = BEATS[i]
    hit_room = tour[int(np.searchsorted(BEATS, HITS[3])) % 36]
    for (r, cc), tb in visits.items():
        x, y = bx + cc * rw, by + 10 + r * rh
        fr = workers(tb, rw - 4, rh - 4) if tb >= CUES['right_in'] else np.asarray(sleeper(tb, rw - 4, rh - 4))
        age = (t - tb) / t
        im.paste(Image.fromarray(u8(np.asarray(fr, np.float32) * (1.1 - 0.7 * age))), (x + 2, y + 2))
    for r in range(6):
        for cc in range(6):
            x, y = bx + cc * rw, by + 10 + r * rh
            d.rectangle([x, y, x + rw, y + rh], outline=(110, 96, 80), width=2)
            it = items[(r + 2 * cc) % 6]
            if (r, cc) == hit_room:
                d.rectangle([x + 2, y + 2, x + rw - 2, y + rh - 2], outline=(220, 40, 30), width=2)
                caption(d, (x + 4, y + rh - 13), 'manque: bed', 8, (255, 160, 150))
            elif (r, cc) in visits:
                caption(d, (x + 3, y + 3), it, 7, (220, 210, 180))
    cur = tour[(len(bi) - 1) % 36]
    x, y = bx + cur[1] * rw + rw / 2, by + 10 + cur[0] * rh + rh / 2
    d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(240, 200, 90))
    return arr(im)

# 10. IOW:S194 DOOM source release : the engine is free, the assets are not; substitute and declare
def cell_IOW_S194(c):
    """A GPL-style raycaster (code: ours, written here) walks the factory corridor. Every wall texture slot
    the 1997 release left unlicensed is filled only by a PD-candidate archive frame (the workers' edit at
    t, the night floor plate #16); slots with no permitted substitute render the engine's missing-texture
    checker. View bob = beat phase; the weapon slot fires only on a measured hit. No face in the HUD."""
    t = c['t']
    tex = [np.asarray(workers(t, 128, 128), np.float32),
           np.asarray(fit(Image.fromarray(h.plate(FILM, 16, 0.5)), 128, 128), np.float32), None]
    chk = np.indices((128, 128)).sum(0) // 16 % 2
    tex[2] = np.where(chk[..., None], np.array([200, 0, 200]), np.array([10, 10, 10])).astype(np.float32)
    M = np.array([[1, 1, 1, 1, 1, 1, 1, 1],
                  [1, 0, 0, 0, 0, 0, 0, 3],
                  [2, 0, 1, 0, 0, 1, 0, 1],
                  [1, 0, 0, 0, 0, 0, 0, 2],
                  [1, 0, 1, 0, 0, 1, 0, 1],
                  [3, 0, 0, 0, 0, 0, 0, 1],
                  [1, 1, 2, 1, 1, 3, 1, 1]])
    px, py = 1.3 + 2.5 * (t / CUES['duration_s']), 3.5        # the input trace is song time
    ang = 0.35 + 0.25 * math.sin(t * 0.3)
    bob = 4 * math.sin(c['beat_phase'] * 2 * math.pi)
    out = np.zeros((H_, W, 3), np.float32)
    out[:H_ // 2] = np.array([40, 32, 26]); out[H_ // 2:] = np.array([58, 50, 42])
    for x in range(W):
        ra = ang + math.atan((x - W / 2) / (W / 2) * 0.66)
        dx, dy = math.cos(ra), math.sin(ra)
        dist, hitv, side, u = 0.0, 0, 0, 0.0
        for k in range(1, 400):
            dist = k * 0.02; qx, qy = px + dx * dist, py + dy * dist
            if M[int(qy), int(qx)]:
                hitv = M[int(qy), int(qx)]
                fx, fy = qx - int(qx), qy - int(qy)
                u = fy if min(fx, 1 - fx) < min(fy, 1 - fy) else fx; break
        pd = dist * math.cos(ra - ang)
        lh = int(H_ / max(pd, 0.1) * 0.9)
        y0 = int(H_ / 2 - lh / 2 + bob)
        tx = tex[(hitv - 1) % 3]
        col = tx[:, int(u * 127)]
        ys = np.arange(max(0, y0), min(H_, y0 + lh))
        if len(ys):
            ty = ((ys - y0) / lh * 127).astype(int).clip(0, 127)
            out[ys, x] = col[ty] * max(0.25, 1 - pd / 7)
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    if F.slam_env(t) > 0.2:   # hit 4 fires the weapon slot: a muzzle flash only, no weapon sprite (asset)
        d.ellipse([W / 2 - 30, H_ - 60, W / 2 + 30, H_ - 10], fill=(255, 220, 140))
    d.rectangle([0, H_ - 22, W, H_], fill=(60, 56, 52))
    d.rectangle([W / 2 - 16, H_ - 21, W / 2 + 16, H_], fill=(20, 20, 20))   # the face slot, left empty
    caption(d, (6, H_ - 18), 'walls: archive (PD candidate) | magenta: no licensed asset | face slot empty', 9)
    return arr(im)

# 11. IOW:S154 Dwarf Fortress : deterministic ticks, conservation, a bug that reveals the ontology
def cell_IOW_S154(c):
    """A seeded fortress ticked once per measured beat. Dwarves in the workshop gain fatigue each beat and
    produce one coin per hit; coins are conserved and walk (haulers) to the noble's chest in the bedroom.
    The noble's only job is 'sleep'; its wealth is the chest. The ontology bug: the noble is tagged
    [EARNS_WHILE_ASLEEP]. Tiles are drawn as a CP437-style tile world; glyphs are the creatures."""
    t = c['t']; rng = np.random.default_rng(1997)
    ts = 12; cols, rows = W // ts, (H_ - 18) // ts
    im = Image.new('RGB', (W, H_), (0, 0, 0)); d = ImageDraw.Draw(im)
    fnt = font(11, True)
    def tile(x, y, ch, fg, bg):
        d.rectangle([x * ts, y * ts, x * ts + ts - 1, y * ts + ts - 1], fill=bg)
        if ch: d.text((x * ts + 2, y * ts - 1), ch, font=fnt, fill=fg)
    for y in range(rows):
        for x in range(cols):
            r = rng.random()
            tile(x, y, '#' if r < .5 else '"', (90, 80, 70) if r < .5 else (60, 110, 50), (24, 20, 18))
    # bedroom (left) and workshop (right), dug out
    for y in range(3, 9):
        for x in range(3, 13): tile(x, y, '.', (80, 80, 90), (16, 16, 26))
    for y in range(6, 19):
        for x in range(18, 38): tile(x, y, '.', (110, 90, 60), (34, 26, 18))
    for y in range(9, 10 + 1):
        for x in range(8, 24): tile(x, y, '.', (80, 70, 60), (20, 18, 16))
    tile(4, 4, 'Θ', (200, 180, 255), (16, 16, 26))           # bed
    tile(5, 4, '☺', (255, 255, 120), (16, 16, 26))           # the noble, asleep (z)
    tile(6, 3, 'z', (160, 160, 220), (16, 16, 26))
    nb = sum(1 for b in BEATS if b <= t); nh = sum(1 for s in HITS if s <= t)
    chest = nh * 7                                             # 7 dwarves x 1 coin per hit, conserved
    tile(10, 4, '■', (240, 200, 60), (16, 16, 26))
    for k in range(min(chest, 20)): tile(3 + k % 10, 7 + k // 10, '$', (240, 200, 60), (16, 16, 26))
    tile(26, 8, '╬', (200, 120, 60), (34, 26, 18)); tile(31, 13, '╬', (200, 120, 60), (34, 26, 18))   # workshops
    for k in range(7):
        x, y = 20 + (k * 5 + nb) % 16, 8 + (k * 3 + nb // 2) % 9
        fat = min(1, nb / 69 + k * 0.02)
        tile(x, y, '☺', (int(120 + 135 * fat), int(200 * (1 - fat) + 40), 60), (34, 26, 18))
    if F.slam_env(t) > 0.1:
        for k in range(7): tile(19 - (k % 3), 9 + (k % 2), '$', (255, 230, 90), (60, 40, 10))
    d.rectangle([0, H_ - 18, W, H_], fill=(0, 0, 0))
    d.text((4, H_ - 16), f'tick {nb} (beats) | hits {nh} | coins made {nh*7}, in chest {chest}, conserved | noble: [EARNS_WHILE_ASLEEP]', font=font(9), fill=(200, 200, 200))
    return arr(im)

# 12. IOW:S126 Owen Land : the margins of film become the content; only REAL defects are shown
def cell_IOW_S126(c):
    """The strip is pulled down by half a frame so the frame line between the hit-3 shot and the hit-4 shot
    sits mid-screen: the cut itself. Sprocket holes and edge numbers are the subject; the edge key-number
    counts real footage (35 mm, 16 frames/ft) from the film's own frame index. Dirt: none is added.
    Real specks are detected in the archival scan (local outliers vs a 5-px median) and ringed."""
    t = c['t']; f = int(round(t * FPS))
    im = Image.new('RGB', (W, H_), (14, 12, 10)); d = ImageDraw.Draw(im)
    fw, fh, x0 = 300, 168, 90
    off = -fh // 2 + 40
    for k, ft in enumerate((t - 1 / FPS, t)):
        g = workers_grey(ft if k else HITS[3] - 2 / FPS)
        a = Image.fromarray(u8(g)).resize((fw, fh))
        y = off + k * (fh + 8)
        im.paste(a.convert('RGB'), (x0, y))
        # real specks: pixels far from their local median, in the scan itself
        A = np.asarray(a, np.float32); med = np.asarray(a.filter(ImageFilter.MedianFilter(5)), np.float32)
        ys, xs = np.where(np.abs(A - med) > 55)
        for yy_, xx_ in list(zip(ys, xs))[:: max(1, len(ys) // 14)][:14]:
            d.ellipse([x0 + xx_ - 5, y + yy_ - 5, x0 + xx_ + 5, y + yy_ + 5], outline=(255, 210, 60), width=1)
    # perforations both edges, 4 per frame
    for y in range(off - 60, H_ + 40, (fh + 8) // 4):
        for xx in (x0 - 50, x0 + fw + 26):
            d.rounded_rectangle([xx, y, xx + 24, y + 18], 4, fill=(236, 232, 220))
    d.rectangle([x0, off + fh, x0 + fw, off + fh + 8], fill=(4, 4, 4))   # frame line = the cut on hit 4
    feet = f / 16
    tf = font(10, True)
    for k, yy in enumerate((off + 20, off + fh + 60)):
        txt = f'{int(feet) - 1 + k:04d}  SAFETY FILM  {f - 1 + k}'
        tmp = Image.new('RGB', (220, 14), (14, 12, 10)); ImageDraw.Draw(tmp).text((0, 0), txt, font=tf, fill=(230, 190, 90))
        im.paste(tmp.rotate(90, expand=True), (x0 + fw + 58, yy))
    caption(d, (4, H_ - 16), f'frame line = cut, hit 4 (f{f}); rings = real specks in the scan, none added', 9)
    return arr(im)

# 13. IOW:S165 DreamerV3 : imagined rollout vs executed trace
def cell_IOW_S165(c):
    """A latent world model (here: 12x7 latent, linear dynamics fitted on the last 6 frames before the hit)
    imagines the workers' next frames; the executed trace is the archive edit. Red = executed only, cyan =
    imagined only, grey = agreement. Hit 4 is a cut to a new shot: the model's error is the accusation.
    The sleeper inset: the same model on the sleeper panel predicts perfectly (0.041/frame)."""
    t = c['t']
    def lat(x): return np.asarray(Image.fromarray(u8(x)).resize((24, 14), Image.BILINEAR), np.float32)
    hist = [workers_grey(HITS[3] - k / FPS) for k in range(6, 0, -1)]
    Z = [lat(x) for x in hist]
    v = np.mean([Z[i + 1] - Z[i] for i in range(5)], axis=0)
    steps = int(round((t - (HITS[3] - 1 / FPS)) * FPS))
    imag = Z[-1] + v * steps
    imag_up = np.asarray(Image.fromarray(u8(imag)).resize((W, H_), Image.BICUBIC), np.float32)
    real = np.asarray(fit(Image.fromarray(u8(workers_grey(t)))), np.float32)
    out = np.stack([real, imag_up, imag_up], -1)
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    err = float(np.abs(lat(real) - imag).mean())
    s0 = np.asarray(sleeper(t - 1 / FPS, 120, 68), np.float32); s1 = np.asarray(sleeper(t, 120, 68), np.float32)
    im.paste(Image.fromarray(u8(np.stack([s1.mean(2), s0.mean(2), s0.mean(2)], -1))), (W - 126, 6))
    d.rectangle([W - 127, 5, W - 5, 75], outline=(200, 200, 200))
    caption(d, (4, H_ - 16), f'imagined (cyan) vs executed (red), {steps} step(s) past hit 4 | latent error {err:.1f} | sleeper inset: {float(np.abs(s1-s0).mean()):.2f}', 9)
    return arr(im)

# 14. IOW:S169 Marble : the generated world exported to splats; what survives the substrate change
def cell_IOW_S169(c):
    """The hit-4 archive frame is lifted into a splat cloud (depth = luminance, a declared proxy, not a
    measurement) and seen from a camera rotated by the beat phase. What does not survive export is shown,
    not hidden: disocclusion holes (black) behind every bright splat, and the colliders: the drawn
    sleeper's collision box is exported, the workers' hands have none, so the hand passes through the mould."""
    t = c['t']
    g = np.asarray(fit(Image.fromarray(u8(workers_grey(t))), 240, 135), np.float32)
    col = np.asarray(fit(Image.fromarray(workers(t)), 240, 135), np.float32)
    yy, xx = np.mgrid[0:135, 0:240]
    z = 2.2 - g / 255 * 1.2
    X = (xx - 120) / 120 * z; Y = (yy - 67) / 120 * z
    th = 0.32 + 0.1 * math.sin(2 * math.pi * c['beat_phase'])
    Xr = X * math.cos(th) - (z - 1.6) * math.sin(th); Zr = X * math.sin(th) + (z - 1.6) * math.cos(th) + 1.6
    u = (Xr / Zr * 240 + W / 2).astype(int); v = (Y / Zr * 240 + H_ / 2).astype(int)
    out = np.zeros((H_, W, 3), np.float32); zb = np.full((H_, W), 1e9)
    order = np.argsort(-Zr.ravel())
    for k in order[::1]:
        i, j = divmod(k, 240); uu, vv = u[i, j], v[i, j]
        if 0 <= uu < W - 1 and 0 <= vv < H_ - 1:
            out[vv:vv + 2, uu:uu + 2] = col[i, j]
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 110, 70], outline=(80, 200, 255), width=2)
    caption(d, (22, 72), 'sleeper: collider exported', 8, (140, 210, 255))
    caption(d, (4, H_ - 16), 'splats from hit-4 frame, depth = luminance (proxy) | black = disocclusion | hands: no collider', 9)
    return arr(im)

# 15. IOW:S212 Representing and Intervening : rival models agree on observation, differ under intervention
def cell_IOW_S212(c):
    """Observation: the left ticker grows. Model A: the sleeper earns it. Model B (the song): the workers
    earn it. Intervene: remove the workers (their archive frames erased from the right panel). The pilot's
    own code is the apparatus: tape_left(t) = 60 + 26 t does not read SLAMS, so under the intervention the
    sleeper's tape keeps growing. The film's representation encodes Model A, against its own lyric."""
    t = c['t']
    L = np.asarray(sleeper(t, W // 2, H_), np.float32)
    R = np.asarray(workers(t, W // 2, H_), np.float32)
    # intervention: the hands erased (thresholded bright moving region -> filled with the bench's median)
    g = R.mean(2); mask = g > np.percentile(g, 82)
    mask = np.asarray(Image.fromarray(u8(mask * 255)).filter(ImageFilter.MaxFilter(9)), np.float32)[..., None] / 255
    R2 = R * (1 - mask) + np.asarray(Image.fromarray(u8(R)).filter(ImageFilter.GaussianBlur(14)), np.float32) * 0.55 * mask
    im = Image.new('RGB', (W, H_)); im.paste(Image.fromarray(u8(L)), (0, 0)); im.paste(Image.fromarray(u8(R2)), (W // 2, 0))
    d = ImageDraw.Draw(im)
    # the two predicted tapes, drawn as paper strips falling in the left panel
    obs = F.tape_left(t); predB = F.tape_left(HITS[0] - 0.01)   # Model B: earnings frozen when workers removed
    for x, Lp, col in ((30, obs, (236, 228, 200)), (60, predB, (240, 120, 100))):
        d.line([(x, 10), (x, 10 + min(240, Lp * 0.27))], fill=col, width=7)
    d.line([(W // 2, 0), (W // 2, H_)], fill=(0, 0, 0), width=3)
    caption(d, (W // 2 + 6, 6), 'intervention: workers erased', 9, (255, 180, 160))
    caption(d, (4, H_ - 16), f'pilot code: tape_left({t:.2f}) = {obs:.0f}px, unchanged | song model predicts {predB:.0f}px', 9)
    return arr(im)

CELLS = [('OUL:a-morning-stroll', cell_OUL_a_morning_stroll), ('IOW:S128', cell_IOW_S128), ('IOW:S243', cell_IOW_S243),
         ('IOW:S201', cell_IOW_S201), ('IOW:S204', cell_IOW_S204), ('IOW:S069', cell_IOW_S069), ('IOW:S229', cell_IOW_S229),
         ('IOW:S242', cell_IOW_S242), ('IOW:S094', cell_IOW_S094), ('IOW:S194', cell_IOW_S194), ('IOW:S154', cell_IOW_S154),
         ('IOW:S126', cell_IOW_S126), ('IOW:S165', cell_IOW_S165), ('IOW:S169', cell_IOW_S169), ('IOW:S212', cell_IOW_S212)]

if __name__ == '__main__':
    c = h.ctx(FILM, T_DEF)
    jp = f'{ROOT}/sweep/03/singles-b.json'
    meta = {r['id']: r for r in json.load(open(jp))} if os.path.exists(jp) else {}
    only = sys.argv[1:]
    out = []
    for sid, fn in CELLS:
        if only and sid not in only: continue
        img = fn(c); assert img.shape == (H_, W, 3), sid
        m = meta.get(sid, {})
        out.append(dict(img=img, id=sid, name=m.get('title', h.CAT[sid]['title']), says=m.get('says', ''),
                        note=f's{m["strength"]}' if 'strength' in m else ''))
        print(sid, 'ok', flush=True)
    h.grid(out, f'{ROOT}/sweep/03/singles-b.jpg', "Film 03 . The Oracle's Annual Report . singles half b (15 lineages)",
           f't_def = {T_DEF} s: M3 of looks/LOOKS.md, hit 4 (33.088 s, percussive-RMS peak) + 1.5 frames; voice-free; hard cut 34.412 s', cols=4)
