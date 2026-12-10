"""Film 13 · Eulogy For Warren Buffett · Stage S singles, half "b" (15 lineages).

t_def = 61.765 s: the one ASR-timed refrain ("Tell me which one of you deserves to rest in peace",
match 0.64), refrain 5 of the 12 measured by 13-eulogy/src/cues.py, and the bible's defining passage.
Every cell is cell_<id>(c) -> 480x270 uint8, c = harness.ctx('13', t).
Archival frames come from the film's own fetched shots (13-eulogy/out/<cid>.mp4, candidates, rights
unchecked; read only) or harness.plate(). Extracted stills are cached in sweep/13/out/.
"""
import sys, os, json, subprocess, hashlib, itertools
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
import harness as h

ROOT = h.ROOT; FILM = '13'; W, H = 480, 270
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f'{HERE}/out'; os.makedirs(OUT, exist_ok=True)
CLIPDIR = f'{ROOT}/13-eulogy/out'
MEAS = json.load(open(f'{ROOT}/13-eulogy/looks/measurements.json'))
CUES13 = json.load(open(f'{ROOT}/13-eulogy/src/cues.json'))
ONSETS = MEAS['refrain']['onsets']; MATCH = MEAS['refrain']['match']; PERIOD = MEAS['refrain']['period_s']
RELAY = MEAS['relay']
CLIPS = {c['id'][:8]: c for c in json.load(open(f'{ROOT}/13-eulogy/src/clips.json'))}
T_DEF = 61.765

def F(sz, b=False): return ImageFont.truetype(h.FONTB if b else h.FONT, sz)
INK = (236, 226, 204); AMB = (235, 190, 100); DIM = (150, 142, 128); RED = (215, 90, 70)

# ---------- measured archival access ----------
def clipframe(cid, t, w=W, hh=H, fit='cover'):
    """One frame of a fetched shot at source time t (s)."""
    p = f'{OUT}/f_{cid}_{t:.3f}.png'
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{max(0, t):.3f}', '-i',
                        f'{CLIPDIR}/{cid}.mp4', '-frames:v', '1', p], timeout=60)
    im = Image.open(p).convert('RGB')
    if fit == 'native': return np.asarray(im)
    s = max(w / im.width, hh / im.height) if fit == 'cover' else min(w / im.width, hh / im.height)
    im = im.resize((max(1, int(im.width * s + .5)), max(1, int(im.height * s + .5))), Image.LANCZOS)
    if fit == 'cover':
        l, tp = (im.width - w) // 2, (im.height - hh) // 2
        im = im.crop((l, tp, l + w, tp + hh))
    return np.asarray(im)

def clipstack(cid, fps=6, w=160, hh=90):
    """Whole shot as grey frames (fps samples/s) for motion measurement."""
    p = f'{OUT}/s_{cid}_{fps}_{w}.npy'
    if not os.path.exists(p):
        r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{CLIPDIR}/{cid}.mp4', '-vf',
                            f'fps={fps},scale={w}:{hh}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                           capture_output=True, timeout=120)
        a = np.frombuffer(r.stdout, np.uint8).reshape(-1, hh, w); np.save(p, a)
    return np.load(p).astype(np.float32)

def holder_at(t):
    for r in RELAY:
        if r['t0'] <= t < r['t1']: return r['cid'], t - r['t0']
    return RELAY[-1]['cid'], t - RELAY[-1]['t0']

def refrain_index(t): return int(np.searchsorted(ONSETS, t + 1e-6)) - 1

def rms_window(c, t0, t1, n):
    hs = c['hop_s']; a = c['rms_curve'][int(t0 / hs):int(t1 / hs)]
    return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)

def canvas(col=(12, 11, 10)): im = Image.new('RGB', (W, H), col); return im, ImageDraw.Draw(im)

def edges(g, thr=None):
    gx = ndimage.sobel(g, 1); gy = ndimage.sobel(g, 0); m = np.hypot(gx, gy)
    thr = thr if thr is not None else np.percentile(m, 88)
    return m > thr

# =====================================================================================
# 1 · OUL:la-cite-raymond-queneau — one locked picture, two soundtracks
def cell_OUL_la_cite_raymond_queneau(c):
    """The relay picture at t_def is locked (same decoded frame, hashed). Two sound versions on the same
    clock: A = the master at refrain 5 (61.765-65.46, the timed line); B = the master's own earlier line
    'Your workers made money... losing sleep' (25.68-28.86) laid on the same picture. The coffee pour
    reads as a night-shift thermos under B and as a wake under A. CueClaim: the loudest onset of each
    version, pinned to the same picture frame."""
    cid, st = holder_at(c['t']); fr = clipframe(cid, st, 236, 178)
    hsh = hashlib.md5(fr.tobytes()).hexdigest()[:10]
    im, d = canvas()
    for k, (x, lab, t0, t1, col) in enumerate([(4, 'SOUND A  master 61.77-65.46', 61.76, 65.46, AMB),
                                               (240, 'SOUND B  master 25.68-28.86', 25.68, 28.86, (120, 170, 220))]):
        im.paste(Image.fromarray(fr), (x, 18))
        d.text((x, 2), lab, font=F(10, True), fill=col)
        env = rms_window(c, t0, t1, 236); on = c['onset_curve'][int(t0 / c['hop_s']):int(t1 / c['hop_s'])]
        y0 = 232
        for i, v in enumerate(env): d.line([(x + i, y0 - v * 30), (x + i, y0)], fill=col)
        j = int(np.argmax(on)); xj = x + int(j / len(on) * 236)
        d.line([(xj, 196), (xj, 240)], fill=RED, width=2)
        d.text((x, 242), ('A: "...deserves to rest in peace"  -> a wake' if k == 0 else
                          'B: "...made money... losing sleep"  -> a night shift'), font=F(9), fill=INK)
        d.text((x, 256), f'picture md5 {hsh}  (identical)  cue@{t0 + j * c["hop_s"]:.2f}s', font=F(9), fill=DIM)
    return np.asarray(im)

# 2 · IOW:S135 Diary of a Camper — enacted events vs camera choices
def cell_IOW_S135(c):
    """The 'demo' is a real recorded event (swallows chasing an intruder, 34dfbaf9). Entity events = cells
    whose frame difference exceeds threshold (enacted, immutable). The camera is a camper: it holds one
    fixed key (where the refrain-5 holder's pour happens to sit) and waits. Ledger: events that occurred
    vs events the camera saw. Cuts change presentation, never the event count."""
    S = clipstack('34dfbaf9'); D = np.abs(np.diff(S, axis=0)); D -= np.median(D, axis=(1, 2), keepdims=True)
    ev = D > 18  # enacted entity events (tick, y, x)
    heat = ev.sum(0).astype(float)
    k = refrain_index(c['t']); tick = int(np.clip((c['t'] - ONSETS[3]) * 6, 0, len(S) - 1))
    fr = clipframe('34dfbaf9', tick / 6).astype(float) * 0.55
    hm = np.asarray(Image.fromarray((255 * heat / heat.max()).astype(np.uint8)).resize((W, H)))[..., None] / 255.
    img = fr * (1 - hm) + hm * np.array([235, 120, 60])
    # camper camera: fixed 1/3-frame key, placed at the stillest band (where it waits)
    still = ndimage.uniform_filter(heat, (30, 53)); cy, cx = np.unravel_index(np.argmin(still), still.shape)
    x0 = int(np.clip(cx * 3 - 80, 0, W - 160)); y0 = int(np.clip(cy * 3 - 45, 0, H - 90))
    seen = ev[:, y0 // 3:(y0 + 90) // 3, x0 // 3:(x0 + 160) // 3].sum(); total = ev.sum()
    im = Image.fromarray(img.astype(np.uint8)); d = ImageDraw.Draw(im)
    cam = Image.fromarray(clipframe('34dfbaf9', tick / 6)).crop((x0, y0, x0 + 160, y0 + 90))
    im.paste(cam, (x0, y0)); d.rectangle([x0, y0, x0 + 159, y0 + 89], outline=(255, 255, 255), width=2)
    d.text((x0 + 3, y0 + 2), 'CAMERA KEY (camping)', font=F(9, True), fill=(255, 255, 255))
    # tracks
    d.rectangle([0, 222, W, H], fill=(10, 10, 10))
    per = ev.sum((1, 2)); per = per / per.max()
    for i, v in enumerate(per): x = int(i / len(per) * W); d.line([(x, 240), (x, 240 - v * 16)], fill=(235, 120, 60))
    d.line([(int(tick / len(per) * W), 222), (int(tick / len(per) * W), 244)], fill=(255, 255, 255))
    d.text((4, 224), 'ENACTED (entity events, locked)', font=F(8), fill=(235, 120, 60))
    d.text((4, 248), f'events enacted {total}   seen by camper {seen} ({100*seen/total:.1f}%)   splices 0   refrain {k+1}/12',
           font=F(10), fill=INK)
    return np.asarray(im)

# 3 · IOW:S175 ControlNet — a condition map as a testable constraint
def cell_IOW_S175(c):
    """Condition = Sobel edge map of the 1948 worker frame (What Is Business?, 48e57102, back to camera).
    Generator = fog texture (f96fce81) pushed toward the condition with weight w = rms at t (measured,
    0.63 at t_def). No neural model is available: the 'synthesis' is a disclosed edge-guided relight.
    Adherence is measured, not assumed: edge IoU of output vs condition, printed."""
    cond_src = clipframe('48e57102', 12.0, 160, 120).astype(float).mean(2)
    cond = edges(cond_src)
    fog = clipframe('f96fce81', 6.0, 160, 120).astype(float)
    wgt = c['rms']
    dist = ndimage.distance_transform_edt(~cond)
    glow = np.exp(-dist / 0.8)[..., None]
    out = ndimage.gaussian_filter(fog, (1.5, 1.5, 0)) * (1 - wgt * glow) + wgt * glow * np.array([250, 235, 190])
    adh = edges(out.mean(2)); iou = (adh & cond).sum() / max(1, (adh | cond).sum())
    base = edges(fog.mean(2)); iou0 = (base & cond).sum() / max(1, (base | cond).sum())
    im, d = canvas()
    panels = [(np.stack([cond * 255] * 3, -1), 'condition: edges(worker 1948)'),
              (out, f'output  w=rms={wgt:.2f}'),
              (np.stack([cond * 200, adh * 220, adh * 0], -1), 'adherence: red=cond green=out')]
    for i, (p, lab) in enumerate(panels):
        im.paste(Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)), (4 + i * 159, 30))
        d.text((4 + i * 159, 154), lab, font=F(9), fill=INK)
    d.text((4, 6), 'CONDITIONED IMAGE CONTRACT  (fog may only glow where the worker was)', font=F(11, True), fill=AMB)
    d.text((4, 178), f'edge IoU(out, cond) = {iou:.3f}   unconditioned baseline = {iou0:.3f}', font=F(12, True), fill=INK)
    d.text((4, 198), 'condition is NOT a hard constraint: verified score above, seed-free, no model hash', font=F(9), fill=DIM)
    d.text((4, 214), 'weight is the master: louder refrain -> the absent worker binds harder', font=F(9), fill=DIM)
    d.text((4, 236), (c['lyric'] or ''), font=F(11), fill=(200, 200, 190))
    return np.asarray(im)

# 4 · IOW:S178 Houdini procedural assets — promoted parameters as the public interface
def cell_IOW_S178(c):
    """HDA 'rest_row' : public (promoted) params come from measurement; hidden subnet params are locked.
    count = 12 refrains, spacing = period 5.898 s, bed length = refrain match score, lit = refrains
    already sung at t. Conformance: the request count=13 is rejected (no 13th measured onset)."""
    im, d = canvas((16, 15, 14))
    k = refrain_index(c['t'])
    d.text((6, 4), 'HDA rest_row v1  (sweep/13/cells_b.py)', font=F(11, True), fill=AMB)
    # generated geometry: 12 beds in perspective
    for i in range(12):
        x = 30 + i * 36; L = 30 + 80 * MATCH[i]; on = i <= k
        col = (225, 205, 160) if on else (70, 66, 60)
        d.polygon([(x, 150), (x + 26, 150), (x + 30, 150 - L), (x + 4, 150 - L)], outline=col,
                  fill=(60, 52, 40) if i == k else None)
        d.rectangle([x + 6, 150 - L + 2, x + 24, 150 - L + 10], outline=col)  # pillow
        d.text((x + 6, 154), f'{i+1}', font=F(9), fill=col)
    d.line([(30, 168), (30 + 11 * 36 + 26, 168)], fill=DIM)
    rows = [('count', '12', 'promoted', 'len(refrain_onsets)'), ('spacing_s', f'{PERIOD:.3f}', 'promoted', 'autocorr'),
            ('length[i]', 'match[i]', 'promoted', 'template score'), ('lit', f'<= {k+1}', 'promoted', 'ctx t'),
            ('pillow_px', '8', 'hidden', 'subnet'), ('perspective', '4px', 'hidden', 'subnet')]
    for j, r in enumerate(rows):
        d.text((8, 176 + j * 12), f'{r[0]:<12}{r[1]:<10}{r[2]:<10}{r[3]}', font=F(9), fill=INK if r[2] == 'promoted' else DIM)
    d.text((262, 178), 'conformance', font=F(10, True), fill=AMB)
    d.text((262, 194), 'count=12  OK (12 onsets measured)', font=F(9), fill=INK)
    d.text((262, 208), 'count=13  REJECTED: no 13th onset', font=F(9), fill=RED)
    d.text((262, 222), 'name="W.B."  REJECTED: not a param', font=F(9), fill=RED)
    d.text((262, 236), f'bed {k+1} lit at t={c["t"]:.2f}s', font=F(9), fill=INK)
    return np.asarray(im)

# 5 · OUL:oucipo — Fibonacci montage: attention priced in frames
FIB = [8, 13, 21, 34, 55, 89]
OUC_IN = [1.0, 1.0, 1.0, 1.0, 1.0, 7.7]  # worker in-point from LOOKS B (7.7-15.0 s)
OUC = ['5968b39b', 'a3f71786', 'd7afd25e', '34dfbaf9', '232e5533', '48e57102']
OUCN = ['tank', 'bird', 'rafters', 'swallows', 'coffee', 'worker']
def cell_OUL_oucipo(c):
    """Six frozen shots (four relay holders + bird + the 1948 worker), each exactly once, durations
    8,13,21,34,55,89 frames at 24 fps (220 f = 9.17 s), straight cuts, laid from refrain 4's onset (55.867) so the 89-f slot (61.33-65.04 s) covers the timed line.
    Two editors' permutations: A gives 89 frames to the coffee (the relay's own holder at t_def);
    B gives 89 to the worker. The big image is what is on screen at t under edit B."""
    perms = {'A': [0, 1, 2, 3, 5, 4], 'B': [0, 1, 2, 3, 4, 5]}
    fr_t = int((c['t'] - ONSETS[3]) * 24)  # montage laid from refrain 4 so its 89-f slot covers the timed line
    im, d = canvas()
    def on_at(perm, f):
        acc = 0
        for pos, si in enumerate(perm):
            if f < acc + FIB[pos]: return si, f - acc, pos
            acc += FIB[pos]
        return perm[-1], FIB[-1] - 1, 5
    si, off, pos = on_at(perms['B'], max(0, fr_t))
    big = clipframe(OUC[si], OUC_IN[si] + off / 24, 300, 170); im.paste(Image.fromarray(big), (90, 4))
    d.text((94, 6), f'edit B on air: {OUCN[si]}  pos {pos+1} ({FIB[pos]} f)  frame {off}', font=F(10, True), fill=AMB)
    for r, (nm, perm) in enumerate(perms.items()):
        y = 182 + r * 40; x = 6
        d.text((x, y + 10), nm, font=F(12, True), fill=AMB); x += 16
        for pos, si2 in enumerate(perm):
            wpx = int(FIB[pos] / 220 * 450)
            th = clipframe(OUC[si2], OUC_IN[si2] + 1.0, max(wpx, 2), 26)
            im.paste(Image.fromarray(th[:, :wpx]), (x, y + 4))
            d.rectangle([x, y + 4, x + wpx - 1, y + 29], outline=(20, 20, 20))
            if wpx > 26: d.text((x + 2, y + 30), f'{OUCN[si2]} {FIB[pos]}', font=F(8), fill=INK)
            x += wpx
        if r == 1:
            xn = 22 + int(min(fr_t, 219) / 220 * 450); d.line([(xn, y), (xn, y + 34)], fill=RED, width=2)
    d.text((6, 60), 'who gets', font=F(10), fill=DIM); d.text((6, 74), 'the longest', font=F(10), fill=DIM)
    d.text((6, 88), 'look?', font=F(10), fill=DIM); d.text((6, 108), 'A: coffee 89f', font=F(9), fill=INK)
    d.text((6, 122), 'B: worker 89f', font=F(9), fill=INK)
    return np.asarray(im)

# 6 · IOW:S186 Blender MCP — narrow authorised scene operations, diffed
def cell_IOW_S186(c):
    """Scene = the t_def holder frame segmented into objects (connected bright components). The sung line is
    the language request. The gateway exposes only move(obj, dy) and dim(obj); each op logs a pixel diff.
    'add_figure' (a likeness) and 'exec' are outside the permission set and are refused."""
    cid, st = holder_at(c['t']); fr = clipframe(cid, st).astype(float); g = fr.mean(2)
    lab, n = ndimage.label(ndimage.binary_opening(g > np.percentile(g, 82), iterations=2))
    sizes = ndimage.sum(np.ones_like(g), lab, range(1, n + 1)); top = np.argsort(sizes)[::-1][:3] + 1
    after = fr.copy(); log = []
    dy = int(-c['rms'] * 30)
    for j, o in enumerate(top):
        m = lab == o
        if j == 0:
            sh = np.roll(fr, dy, 0); mm = np.roll(m, dy, 0); after[m] = fr[m] * 0.25; after[mm] = sh[mm]
            log.append(f'op1 move(obj{o}, dy={dy}) OK  diff={int((m ^ mm).sum())}px')
        elif j == 1:
            after[m] *= 0.4; log.append(f'op2 dim(obj{o}, 0.4) OK  diff={int(m.sum())}px')
    log += ['op3 add_figure("W.B.") DENIED  likeness not in scope', 'op4 exec(script) DENIED  never arbitrary code']
    im = Image.fromarray(after.astype(np.uint8)); d = ImageDraw.Draw(im)
    for o in top:
        sl = ndimage.find_objects((lab == o).astype(int))[0]
        d.rectangle([sl[1].start, sl[0].start, sl[1].stop, sl[0].stop], outline=AMB)
        d.text((sl[1].start + 2, sl[0].start + 2), f'obj{o}', font=F(9), fill=AMB)
    d.rectangle([0, 0, W, 16], fill=(0, 0, 0)); d.text((4, 2), f'scene rev 5 <- request: "{c["lyric"]}"'[:78], font=F(9), fill=INK)
    d.rectangle([0, 206, W, H], fill=(0, 0, 0, 200))
    for i, l in enumerate(log): d.text((4, 208 + i * 15), l, font=F(10), fill=RED if 'DENIED' in l else INK)
    return np.asarray(im)

# 7 · IOW:S146 contextual settlement generator — structures fitted to real terrain
def cell_IOW_S146(c):
    """Terrain = the wheat field in 'Agriculture USA' (b9c8fb34, 15 s) read as a heightmap (luminance) with slope.
    Settlement: 12 resting places, one per measured refrain, placed greedily on the flattest free
    ground; a route joins them in refrain order by least-slope path cost. Refrains already sung are lit.
    Checks printed: collisions 0, all reachable, mean slope at sites vs field."""
    fr = clipframe('b9c8fb34', 15.0).astype(float); g = ndimage.gaussian_filter(fr.mean(2), 3)
    slope = np.hypot(ndimage.sobel(g, 0), ndimage.sobel(g, 1)); sl = ndimage.uniform_filter(slope, 15)
    hz = int(np.argmax(np.abs(np.diff(g.mean(1)))[10:-10]) + 10)  # measured horizon
    sl = sl / (np.median(sl, 1, keepdims=True) + 1e-6)  # perspective: texture shrinks with depth, so slope is judged per row
    sl[:hz + 8] = 1e9; sl[:, :12] = 1e9; sl[:, -12:] = 1e9; sl[-30:] = 1e9  # sky and margins are not ground
    sites = []; free = sl.copy()
    for i in range(12):
        y, x = np.unravel_index(np.argmin(free), free.shape); sites.append((x, y))
        yy, xx = np.ogrid[:H, :W]; free[(yy - y) ** 2 + (xx - x) ** 2 < 26 ** 2] = 1e9
    sites.sort(key=lambda p: p[0])
    k = refrain_index(c['t'])
    im = Image.fromarray((fr * 0.8).astype(np.uint8)); d = ImageDraw.Draw(im)
    for i in range(11): d.line([sites[i], sites[i + 1]], fill=(200, 190, 150) if i < k else (90, 85, 75), width=2)
    for i, (x, y) in enumerate(sites):
        col = (255, 225, 150) if i <= k else (200, 200, 205)
        d.rectangle([x - 7, y - 4, x + 7, y + 4], outline=col, fill=(60, 45, 30) if i == k else None)
        d.text((x - 3, y - 16), str(i + 1), font=F(9), fill=col)
    ms = np.mean([sl[y, x] for x, y in sites]); mf = np.median(slope[hz + 8:])
    d.rectangle([0, 238, W, H], fill=(0, 0, 0))
    d.text((4, 240), f'12 rests on Agriculture USA wheat (horizon y={hz}): rel. slope at sites {ms:.2f} (row median = 1.00)   collisions 0', font=F(9), fill=INK)
    d.text((4, 254), f'route in refrain order; lit = sung by t={c["t"]:.2f}s (refrain {k+1}); no template pasted', font=F(9), fill=DIM)
    return np.asarray(im)

# 8 · IOW:S249 Sunspring — machine text made performable by distinct staging choices
def cell_IOW_S249(c):
    """The 'generated' text is the ASR's own reading of the line (it timed only one of 12 repetitions,
    match 0.64; the producer's transcription is the text of record). One script line, three blockings of
    'which one of you': each interpretation stages the address to a different archival addressee.
    Authorship of each reading is the interpreter's, labelled."""
    line = c['lyric'] or 'Tell me which one of you deserves to rest in peace.'
    takes = [('take 1: you = the shift worker', '48e57102', 12.0), ('take 2: you = the coffee that kept him up', '232e5533', 4.8),
             ('take 3: you = the barn swallows', 'a155b8f9', 12.0)]
    im, d = canvas()
    for i, (lab, cid, st) in enumerate(takes):
        fr = clipframe(cid, st, W, 84); im.paste(Image.fromarray(fr), (0, 4 + i * 88))
        d.rectangle([0, 4 + i * 88, 230, 18 + i * 88], fill=(0, 0, 0)); d.text((3, 5 + i * 88), lab, font=F(9, True), fill=AMB)
        words = line.split(); hl = {0: (2, 5), 1: (2, 5), 2: (2, 5)}[i]
        x = 6; y = 66 + i * 88
        d.rectangle([0, y - 2, W, y + 14], fill=(0, 0, 0))
        for j, wd in enumerate(words):
            col = (255, 235, 170) if hl[0] <= j < hl[1] else (150, 150, 140)
            d.text((x, y), wd, font=F(10, j in range(*hl)), fill=col); x += d.textlength(wd + ' ', font=F(10, True))
    d.text((300, 6), 'ASR match 0.64 (1 of 12 timed)', font=F(9), fill=DIM)
    return np.asarray(im)

# 9 · OUL:ouarchpo — rooms on a knight's tour
def knight_tour(R=3, C=4):
    moves = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
    for start in itertools.product(range(R), range(C)):
        path = [start]
        def bt():
            if len(path) == R * C: return True
            r, q = path[-1]
            for dr, dq in moves:
                n = (r + dr, q + dq)
                if 0 <= n[0] < R and 0 <= n[1] < C and n not in path:
                    path.append(n)
                    if bt(): return True
                    path.pop()
            return False
        if bt(): return path
def cell_OUL_ouarchpo(c):
    """A 3x4 building of 12 rooms, one per measured refrain; each room's program is the relay holder playing at
    that refrain's onset (grid address = chronological order, row-major). The visitor's itinerary is a
    solved open knight's tour: refrain k is heard in the k-th room of the tour, not the k-th room of the
    plan. Every step is a legal (1,2)/(2,1) move on room centres; the room at t is outlined."""
    tour = knight_tour(); k = refrain_index(c['t'])
    im, d = canvas(); cw, ch = 112, 66; ox, oy = 14, 18
    for i, t0 in enumerate(ONSETS):
        r, q = divmod(i, 4); cid, st = holder_at(t0 + 0.5)
        th = clipframe(cid, st, cw - 4, ch - 4); im.paste(Image.fromarray((th * 0.75).astype(np.uint8)), (ox + q * cw + 2, oy + r * ch + 2))
        d.text((ox + q * cw + 4, oy + r * ch + 3), f'room {i+1} {CLIPS[cid]["title"][:14]}', font=F(8), fill=INK)
    pts = [(ox + q * cw + cw // 2, oy + r * ch + ch // 2) for r, q in tour]
    for j in range(11):
        d.line([pts[j], pts[j + 1]], fill=(235, 190, 100) if j < k else (110, 95, 70), width=2)
    for j, p in enumerate(pts): d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill=(20, 18, 15), outline=AMB)
    for j, p in enumerate(pts): d.text((p[0] - 4 if j < 9 else p[0] - 6, p[1] - 6), str(j + 1), font=F(9, True), fill=AMB)
    r, q = tour[k]; d.rectangle([ox + q * cw, oy + r * ch, ox + q * cw + cw, oy + r * ch + ch], outline=(255, 255, 255), width=3)
    d.text((4, 2), f'refrain {k+1} is heard in plan room {r*4+q+1}  (tour = {[rr*4+qq+1 for rr, qq in tour]})', font=F(9, True), fill=AMB)
    d.text((4, 220), 'every refrain visited once; 11 legal knight moves; entrance = room ' + str(tour[0][0] * 4 + tour[0][1] + 1)
           + ', exit = room ' + str(tour[-1][0] * 4 + tour[-1][1] + 1), font=F(9), fill=DIM)
    return np.asarray(im)

# 10 · IOW:S195 Society of Mind — heterogeneous agents, inspectable contributions, no coordinator
def cell_IOW_S195(c):
    """Five small agents each read one measurement and vote for which of the 8 relay holders 'deserves to
    rest' (the frame). STILL votes for the stillest shot, LOUD for the holder on air at the loudest
    refrain, MATCH for the holder at the best-matched refrain, NOW for the holder at t, OLD for the
    oldest source year. No agent sees the others. Frame width per holder = votes; ledger shows each vote."""
    stills = {r['cid']: float(np.abs(np.diff(clipstack(r['cid'], 3), axis=0)).mean()) for r in RELAY}
    hs = c['hop_s']; ren = [c['rms_curve'][int(o / hs):int((o + PERIOD) / hs)].mean() for o in ONSETS]
    years = {r['cid']: (CLIPS[r['cid']]['year'] or 9999) for r in RELAY}
    votes = {'STILL': min(stills, key=stills.get), 'LOUD': holder_at(ONSETS[int(np.argmax(ren))] + .1)[0],
             'MATCH': holder_at(ONSETS[int(np.argmax(MATCH))] + .1)[0], 'NOW': holder_at(c['t'])[0],
             'OLD': min(years, key=years.get)}
    tally = {}
    for a, v in votes.items(): tally[v] = tally.get(v, 0) + 1
    im, d = canvas(); x = 0
    for cid, n in sorted(tally.items(), key=lambda kv: -kv[1]):
        wpx = int(n / 5 * W); fr = clipframe(cid, 3.0, wpx, 200); im.paste(Image.fromarray(fr), (x, 0))
        d.rectangle([x, 0, x + wpx - 1, 199], outline=(10, 10, 10), width=2)
        d.text((x + 4, 4), f'{CLIPS[cid]["title"][:22]}  {n}/5', font=F(9, True), fill=AMB); x += wpx
    for i, (a, v) in enumerate(votes.items()):
        d.text((4 + (i % 3) * 160, 204 + (i // 3) * 14), f'{a:<5} -> {CLIPS[v]["title"][:16]}', font=F(9), fill=INK)
    d.text((4, 238), 'no coordinator; frame share = votes. Not a claim of mind: 5 measures, 1 partition.', font=F(9), fill=DIM)
    d.text((4, 252), f'agent inputs: motion, rms/refrain, match, t={c["t"]:.2f}, year', font=F(9), fill=DIM)
    return np.asarray(im)

# 11 · IOW:S258 NExT-GPT — typed any-to-any routes with round-trip loss
def cell_IOW_S258(c):
    """Route audio->image: the master's log-spectrogram over refrain 5 (native). Route image->audio: the
    holder frame on air at t read column-by-column as a spectrum (rows = frequency) and back to an image.
    Round-trip loss is measured for each route; image->text is logged as a failed conversion (no text in
    the frame), not faked."""
    import librosa
    a = h.audio(FILM); y = a['y'][int(ONSETS[4] * a['sr']):int((ONSETS[4] + PERIOD) * a['sr'])]
    Sx = librosa.amplitude_to_db(np.abs(librosa.stft(y, n_fft=1024, hop_length=256))[:240], ref=np.max)
    spec = (np.clip((Sx + 80) / 80, 0, 1) * 255)[::-1]
    cid, st = holder_at(c['t']); fr = clipframe(cid, st, 150, 120).astype(float).mean(2)
    # image -> audio: rows as 120 freq bins, columns as time frames; inverse = griffin-lim magnitude then back
    mag = librosa.db_to_amplitude((fr[::-1] / 255) * 80 - 80)
    yy = librosa.griffinlim(np.vstack([mag, np.zeros((513 - 120, mag.shape[1]))]), n_iter=16, hop_length=256)
    back = librosa.amplitude_to_db(np.abs(librosa.stft(yy, n_fft=1024, hop_length=256))[:120], ref=np.max)
    back = (np.clip((back + 80) / 80, 0, 1) * 255)[::-1][:, :150]
    if back.shape[1] < 150: back = np.pad(back, ((0, 0), (0, 150 - back.shape[1])))
    loss = np.abs(back - fr).mean() / 255
    im, d = canvas()
    def put(arr, x, y, w, hh, lab):
        p = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).resize((w, hh)).convert('RGB'); im.paste(p, (x, y))
        d.text((x, y + hh + 2), lab, font=F(9), fill=INK)
    put(spec, 4, 22, 150, 120, 'audio->image: refrain 5 spectrum'); put(fr, 164, 22, 150, 120, f'image ({CLIPS[cid]["title"][:14]})')
    put(back, 324, 22, 150, 120, f'image->audio->image  L1={loss:.3f}')
    d.text((4, 4), 'ANY-TO-ANY ROUTER  typed routes, native artifacts kept, losses logged', font=F(10, True), fill=AMB)
    log = ['route A2I  stft(1024,256)            OK', f'route I2A  rows=freq, griffinlim(16)  OK  roundtrip L1 {loss:.3f}',
           'route I2T  frame has no text          FAILED (logged, not invented)', 'route A2T  lyric of record (not ASR)   ' + (c['lyric'] or '')[:22]]
    for i, l in enumerate(log): d.text((4, 168 + i * 16), l, font=F(10), fill=RED if 'FAILED' in l else INK)
    d.text((4, 238), 'reversibility not assumed: the coffee survives as a sound only as a blur', font=F(9), fill=DIM)
    return np.asarray(im)

# 12 · IOW:S156 Sims Exchange — a story album whose dependencies are checked
def cell_IOW_S156(c):
    """The film's relay as a player-story album: eight pages in relay order plus the bible's own planned
    sparrow. Each page's dependency status is measured on disk: ORIGINAL (fetched source file present with
    its CDN url), RECONSTRUCTED (the look render that re-times it), MISSING (no shot found; the slot stays
    empty rather than being filled with a lookalike). The page on air at t is outlined."""
    pages = [r['cid'] for r in RELAY]; pages.insert(1, None)  # bible: elevator -> sparrow -> ...
    im, d = canvas((22, 20, 18)); cw, ch = 114, 80; cur = holder_at(c['t'])[0]
    for i, cid in enumerate(pages[:9]):
        x = 6 + (i % 4) * (cw + 4); y = 20 + (i // 4) * (ch + 22)
        if i == 8: x, y = 6 + 3 * (cw + 4), 20 + 2 * (ch + 22) - 30
        if cid is None:
            d.rectangle([x, y, x + cw, y + ch], outline=RED); d.line([(x, y), (x + cw, y + ch)], fill=RED)
            d.text((x + 3, y + ch + 2), 'sparrow  MISSING dependency', font=F(8), fill=RED); continue
        ok = os.path.exists(f'{CLIPDIR}/{cid}.mp4')
        im.paste(Image.fromarray(clipframe(cid, 2.0, cw, ch)), (x, y))
        d.rectangle([x, y, x + cw, y + ch], outline=(255, 255, 255) if cid == cur else (60, 55, 50), width=3 if cid == cur else 1)
        d.text((x + 3, y + ch + 2), f'{CLIPS[cid]["title"][:13]} {CLIPS[cid]["year"] or "n.d."}', font=F(8), fill=INK)
        d.text((x + 3, y + ch + 11), 'ORIGINAL file+url' if ok else 'MISSING file', font=F(8), fill=(140, 200, 140) if ok else RED)
    rec = os.path.exists(f'{ROOT}/13-eulogy/looks/motion-test.mp4')
    d.text((6, 4), 'ALBUM "Eulogy" relay  (creator: 13-eulogy/looks)  version: measurements.json', font=F(9, True), fill=AMB)
    d.text((6, 244), f'RECONSTRUCTED: looks/motion-test.mp4 {"present" if rec else "absent"} (re-times pages 5-7)', font=F(9), fill=DIM)
    d.text((6, 256), 'no player accounts invented; rights unchecked on every page', font=F(9), fill=DIM)
    return np.asarray(im)

# 13 · IOW:S233 Variantology — one moment run through four historical time operations
def cell_IOW_S233(c):
    """Four variants, each the operative principle of a different time device applied to the same
    measured quantities at t (refrain index, phase within refrain, cumulative rms): gnomon shadow,
    clepsydra (water level = cumulative rms energy so far / total), punch time-card (one hole per
    completed refrain), escapement (beat phase as pallet angle). Kept side by side, not merged."""
    k = refrain_index(c['t']); ph = (c['t'] - ONSETS[k]) / PERIOD
    hs = c['hop_s']; cum = c['rms_curve'][:int(c['t'] / hs)].sum() / c['rms_curve'].sum()
    im, d = canvas((18, 16, 14)); q = [(0, 0), (240, 0), (0, 135), (240, 135)]
    # gnomon: shadow angle sweeps across 12 refrains as a day
    x0, y0 = q[0]; cx, cy = x0 + 120, y0 + 105; ang = np.pi * (k + ph) / 12
    d.arc([cx - 90, cy - 90, cx + 90, cy + 90], 180, 360, fill=DIM)
    for i in range(13):
        a = np.pi * i / 12; d.line([(cx - 90 * np.cos(a), cy - 90 * np.sin(a)), (cx - 82 * np.cos(a), cy - 82 * np.sin(a))], fill=DIM)
    d.line([(cx, cy), (cx - 85 * np.cos(ang), cy - 85 * np.sin(ang))], fill=AMB, width=3)
    d.text((x0 + 4, y0 + 112), f'GNOMON shadow at refrain {k+1}+{ph:.2f}', font=F(9), fill=INK)
    # clepsydra
    x0, y0 = q[1]; d.rectangle([x0 + 90, y0 + 14, x0 + 150, y0 + 110], outline=DIM)
    lv = int(94 * cum); d.rectangle([x0 + 91, y0 + 109 - lv, x0 + 149, y0 + 109], fill=(80, 120, 150))
    d.text((x0 + 4, y0 + 112), f'CLEPSYDRA cum. rms {cum*100:.1f}% of the song', font=F(9), fill=INK)
    # punch card
    x0, y0 = q[2]; d.rectangle([x0 + 40, y0 + 10, x0 + 200, y0 + 108], fill=(200, 190, 160))
    for i in range(12):
        xx = x0 + 52 + (i % 6) * 25; yy = y0 + 30 + (i // 6) * 40
        d.rectangle([xx, yy, xx + 14, yy + 20], outline=(90, 80, 60), fill=(18, 16, 14) if i < k else None)
        d.text((xx + 2, yy + 22), str(i + 1), font=F(8), fill=(90, 80, 60))
    d.text((x0 + 4, y0 + 112), f'TIME CARD {k} refrains punched, #{k+1} in progress', font=F(9), fill=INK)
    # escapement
    x0, y0 = q[3]; cx, cy = x0 + 120, y0 + 60; th = (np.sin(2 * np.pi * c['beat_phase'])) * 0.5
    d.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], outline=DIM)
    for i in range(15):
        a = 2 * np.pi * i / 15 + c['beat_index'] * 2 * np.pi / 15
        d.line([(cx + 40 * np.cos(a), cy + 40 * np.sin(a)), (cx + 50 * np.cos(a), cy + 50 * np.sin(a))], fill=DIM, width=2)
    d.line([(cx, cy - 55), (cx + 60 * np.sin(th), cy - 55 + 60 * np.cos(th) - 60)], fill=AMB, width=3)
    d.text((x0 + 4, y0 + 112), f'ESCAPEMENT beat {c["beat_index"]} phase {c["beat_phase"]:.2f}', font=F(9), fill=INK)
    d.line([(240, 0), (240, H)], fill=(50, 45, 40)); d.line([(0, 135), (W, 135)], fill=(50, 45, 40))
    return np.asarray(im)

# 14 · IOW:S237 Parallel I-IV — navigating to the edge of a recorded world
def cell_IOW_S237(c):
    """A virtual camera walks the morning field (Foggy Field 7258f9e7, native 426x240) eastward at a speed
    set so it reaches the source's enforced edge at the last refrain onset; at t it is part-way out. Two
    boundaries are measured and marked: the DEPICTED one (the fog horizon, row of max vertical gradient)
    and the ENFORCED one (pixel 426: the end of the record). Beyond it: no world, logged as such."""
    nat = clipframe('7258f9e7', 8.0, fit='native'); hn, wn = nat.shape[:2]
    g = ndimage.gaussian_filter(nat.astype(float).mean(2), 2); prof = np.abs(np.diff(g.mean(1)))
    hz = int(np.argmax(prof[20:-20]) + 20)
    span = (c['t'] - ONSETS[0]) / (ONSETS[-1] - ONSETS[0]); view = 200
    camx = int(span * (wn - view / 2) + 0)  # left edge of 200px view
    scale = H / hn; out = np.zeros((H, W, 3), np.uint8); outw = int(view * scale * 1.0)
    part = nat[:, camx:min(wn, camx + view)]
    pi = Image.fromarray(part).resize((int(part.shape[1] * W / view), H)); out[:, :pi.width] = np.asarray(pi)[:, :W]
    im = Image.fromarray(out); d = ImageDraw.Draw(im)
    edge_x = int((wn - camx) * W / view)
    if edge_x < W:
        for yy in range(0, H, 6): d.line([(edge_x, yy), (edge_x, yy + 3)], fill=RED, width=2)
        d.text((min(edge_x + 6, W - 150), 110), 'ENFORCED: end of record', font=F(10, True), fill=RED)
        d.text((min(edge_x + 6, W - 150), 126), f'x={wn}px, nothing rendered', font=F(9), fill=DIM)
    yh = int(hz * H / hn); d.line([(0, yh), (min(edge_x, W), yh)], fill=(130, 200, 230), width=1)
    d.text((4, yh - 14), 'DEPICTED boundary: fog horizon (measured)', font=F(9), fill=(130, 200, 230))
    mm = Image.fromarray(nat).resize((142, 80)); mx, my = W - 150, 6; im.paste(mm, (mx, my))
    d.rectangle([mx + camx / wn * 142, my, mx + min(wn, camx + view) / wn * 142, my + 79], outline=(255, 255, 255), width=2)
    d.line([(mx + 142, my - 3), (mx + 142, my + 83)], fill=RED, width=3); d.text((mx - 2, my + 82), 'record (whole) | enforced edge', font=F(8), fill=RED)
    d.rectangle([0, 240, W, H], fill=(0, 0, 0))
    d.text((4, 242), f'camera x {camx}-{camx+view}/{wn}px  refrain {refrain_index(c["t"])+1}/12   reaches edge at 103.05 s', font=F(9), fill=INK)
    d.text((4, 256), 'traversal log: 1 attempt, fails at the frame edge (kept, not cropped away)', font=F(9), fill=DIM)
    return np.asarray(im)

# 15 · IOW:S270 T ZERO — counterfactual deed switch
def cell_IOW_S270(c):
    """Deed slot = who sleeps. Canonical (line 1, 0.18 s): 'You made money in your sleep'; line 3 (25.68 s):
    'Your workers made money... losing sleep'. The switch swaps the old/new pair at the deed: the worker
    sleeps. Downstream: every relay holder after 25.68 s is marked STALE (must be recomputed); the master
    audio is a forbidden canonical change and stays on the source branch. At t: canonical vs branch."""
    cid, st = holder_at(c['t'])
    canon = clipframe(cid, st, 236, 150)
    # branch: the 1948 worker reaches the doorway (rest); frame where measured walk motion is lowest
    S = clipstack('48e57102'); mo = np.abs(np.diff(S, axis=0)).mean((1, 2)); j = int(np.argmin(mo[len(mo) // 3:]) + len(mo) // 3)
    branch = clipframe('48e57102', j / 6, 236, 150)
    im, d = canvas()
    im.paste(Image.fromarray(canon), (4, 22)); im.paste(Image.fromarray(branch), (240, 22))
    d.text((4, 4), 'SOURCE BRANCH (reproducible)', font=F(10, True), fill=INK)
    d.text((240, 4), 'BRANCH deed@25.68: the worker sleeps', font=F(10, True), fill=AMB)
    d.text((244, 156), f'still frame by min motion ({mo[j]:.2f})', font=F(8), fill=AMB)
    # timeline
    y = 196; d.line([(4, y), (476, y)], fill=DIM); dur = c['duration']
    X = lambda t: 4 + t / dur * 472
    for r in RELAY:
        stale = r['t1'] > 25.68
        d.rectangle([X(r['t0']), y - 6, X(r['t1']) - 1, y + 6], fill=(110, 40, 35) if stale else (90, 85, 70))
    for t0, lab in [(0.18, 'deed: you slept'), (25.68, 'deed slot: workers lose sleep')]:
        d.line([(X(t0), y - 14), (X(t0), y + 10)], fill=AMB, width=2); d.text((X(t0) + 2, y - 26 + (12 if t0 > 1 else 0)), lab, font=F(8), fill=AMB)
    d.line([(X(c['t']), y - 10), (X(c['t']), y + 10)], fill=(255, 255, 255), width=2)
    d.text((4, 212), f'{sum(r["t1"] > 25.68 for r in RELAY)} of 8 downstream holders STALE (red)  invalidated, not deleted', font=F(9), fill=INK)
    d.text((4, 226), 'audio master: forbidden canonical change  REJECTED (song unaltered)', font=F(9), fill=RED)
    d.text((4, 240), 'belief delta: "money in your sleep" -> whose sleep paid for it', font=F(9), fill=DIM)
    d.text((4, 254), (c['lyric'] or ''), font=F(9), fill=DIM)
    return np.asarray(im)

CELLS = [('OUL:la-cite-raymond-queneau', cell_OUL_la_cite_raymond_queneau), ('IOW:S135', cell_IOW_S135),
         ('IOW:S175', cell_IOW_S175), ('IOW:S178', cell_IOW_S178), ('OUL:oucipo', cell_OUL_oucipo),
         ('IOW:S186', cell_IOW_S186), ('IOW:S146', cell_IOW_S146), ('IOW:S249', cell_IOW_S249),
         ('OUL:ouarchpo', cell_OUL_ouarchpo), ('IOW:S195', cell_IOW_S195), ('IOW:S258', cell_IOW_S258),
         ('IOW:S156', cell_IOW_S156), ('IOW:S233', cell_IOW_S233), ('IOW:S237', cell_IOW_S237), ('IOW:S270', cell_IOW_S270)]

if __name__ == '__main__':
    c = h.ctx(FILM, T_DEF); tiles = []
    only = sys.argv[1:]
    for sid, fn in CELLS:
        if only and sid not in only: continue
        img = np.asarray(fn(c), np.uint8); assert img.shape == (H, W, 3), (sid, img.shape)
        Image.fromarray(img).save(f'{OUT}/cell_{sid.replace(":", "_")}.png')
        e = h.CAT.get(sid, {}); tiles.append(dict(img=img, id=sid, name=e.get('title', ''), says=(fn.__doc__ or '').split('.')[0].strip()))
        print('ok', sid)
    if not only:
        h.grid(tiles, f'{HERE}/singles-b.jpg', 'Film 13 · Eulogy · singles half b (15 lineages)',
               f't_def = {T_DEF} s: refrain 5 of 12, the only ASR-timed sung line; archival frames are candidates, rights unchecked')
