"""Film 12 (Warren Buffett) - Stage S singles, half "a" (16 lineages, ceil split of pools["12"]).
Every cell(c) -> 480x270 uint8 from measured inputs only (harness.ctx / plate / search, ../src/asr.json
word onsets, local shots already downloaded by the layer-2 maker in 12-warren-buffett/out/, read-only).
t_def = 107.90 s: LOOKS.md defining passage, "the beat after 'machine?' @107.58" (cue 104.44-108.08
"Who's responsible for the unaccountability machine?"). Archive frames are candidates, rights unchecked.
Rule 2: the addressee is never shown, drawn or inferred; no likeness of any real person.
Run:  python3 -I sweep/12/cells_a.py
"""
import sys, os, json, hashlib, subprocess, struct
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
import harness as h

FILM = '12'; T_DEF = 107.90; W, H = 480, 270
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = f'{h.ROOT}/12-warren-buffett/out'
FR = f'{HERE}/out/fr'; os.makedirs(FR, exist_ok=True)
LINES = [l for l in h.CUES[FILM]['lines'] if l.get('timed')]
ASR = json.load(open(f'{h.ROOT}/src/asr.json'))[FILM]
_w = [(w[0], w[1]) for l in ASR for w in l['words']]
WORDS = [(w, t0, (_w[i + 1][1] if i + 1 < len(_w) else t0 + .5)) for i, (w, t0) in enumerate(_w)]  # (word, onset, next onset)
BT = np.array(h.GRID[FILM]['beat_times'])
PAPER, INK, GOLD, RED, BLUE, GREY = (232, 224, 206), (22, 20, 18), (225, 185, 95), (200, 55, 45), (70, 110, 190), (128, 122, 115)
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'

def F(s, b=False, mono=False): return ImageFont.truetype(MONO if mono else (h.FONTB if b else h.FONT), s)
def canvas(col=INK): im = Image.new('RGB', (W, H), col); return im, ImageDraw.Draw(im)
def arr(im): return np.asarray(im, np.uint8)
def gray(a): return np.asarray(a, np.float32) @ np.array([.299, .587, .114], np.float32)
def fit(a, w, hh):
    im = a if isinstance(a, Image.Image) else Image.fromarray(np.asarray(a, np.uint8))
    s = max(w / im.width, hh / im.height); im = im.resize((int(im.width * s + 1), int(im.height * s + 1)))
    l, t = (im.width - w) // 2, (im.height - hh) // 2; return im.crop((l, t, l + w, t + hh))
def LF(shot, sec, w=W, hh=H):
    """Local frame of a downloaded layer-2 shot (candidate, rights unchecked)."""
    p = f'{FR}/{shot}_{sec:.3f}.png'
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{sec:.3f}', '-i', f'{SHOTS}/{shot}.mp4',
                        '-frames:v', '1', p], timeout=60)
    return fit(Image.open(p).convert('RGB'), w, hh)
def P(i, at=.5, query=None, w=W, hh=H): return fit(h.plate(FILM, i, at, w=w, h=hh, query=query), w, hh)
def door_src(t):  # LOOKS.md loop: empty-door span 1.75-3.00 s of 182ffbfe, x0.81, from 31.30 s
    return 1.75 + ((max(t, 31.3) - 31.3) * .81) % 1.25
def word_at(t):
    for w, a, b in WORDS:
        if a <= t < b: return w, a, b
    return WORDS[-1]
def edge_band(d, txt, y=258):
    d.rectangle([0, y, W, H], fill=(8, 8, 8)); d.text((4, y + 1), txt[:96], font=F(8, mono=True), fill=GOLD)

# ============================================================ ALL:075 Babies - milestones without a ladder
def motion_series(shot, fps=4, w=64, hh=36):
    p = f'{FR}/{shot}_motion.npy'
    if os.path.exists(p): return np.load(p)
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f'{SHOTS}/{shot}.mp4', '-vf', f'fps={fps},scale={w}:{hh}',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, hh, w).astype(np.float32)
    m = np.abs(np.diff(fr, axis=0)).mean((1, 2)); np.save(p, m); return m
def attempts_from_asr(t_from, gap=1.5):
    ws = [(w, a, b) for w, a, b in WORDS if a >= t_from]; units, cur = [], [ws[0]]
    for prev, nxt in zip(ws, ws[1:]):
        if nxt[1] - prev[1] > gap: units.append(cur); cur = [nxt]  # pause = onset-to-onset gap > 1.5 s
        else: cur.append(nxt)
    units.append(cur)
    return [(u[0][1], min(u[-1][2], u[-1][1] + 1.4), ' '.join(x[0] for x in u)) for u in units]
def cell_ALL_075(c):
    im, d = canvas((24, 22, 19)); t = c['t']
    sa = door_src(t); sb = (t - 31.3) % 12.0
    im.paste(LF('182ffbfe', sa, 236, 132), (4, 16)); im.paste(LF('fd98e48d', 0.2 + sb * .98, 236, 132), (240, 16))
    d.text((4, 3), f'A  voice/door  src {sa:.2f}s', font=F(8, True), fill=GOLD)
    d.text((240, 3), f'B  1932 press pack  src {sb:.2f}s', font=F(8, True), fill=(150, 190, 220))
    # A: attempt units from ASR word onsets (gap > 0.9 s = pause); internal order kept
    t0s, t1s = 31.3, 112.85; X = lambda s: 4 + (s - t0s) / (t1s - t0s) * 472
    units = attempts_from_asr(31.3); y = 156
    d.text((4, y - 9), 'A: attempts (sung phrases; pause = onset gap > 1.5 s), durations kept, no score', font=F(8), fill=(200, 195, 185))
    prev = t0s
    for a, b, txt in units:
        if a - prev > .9:
            d.rectangle([X(prev), y + 2, X(a), y + 16], fill=(52, 50, 46))
            if a - prev > 5: d.text((X(prev) + 3, y + 4), f'pause {a-prev:.1f}s (held)', font=F(8), fill=(170, 165, 150))
        cur = a <= t <= b + .5
        d.rectangle([X(a), y, max(X(a) + 2, X(b)), y + 18], fill=GOLD if cur else (150, 120, 70))
        prev = b
    d.line([X(t), y - 4, X(t), y + 22], fill=RED, width=1)
    cu = [u for u in units if u[0] <= t <= u[1] + .5] or [units[-1]]
    d.text((4, y + 22), f'current attempt: "{cu[0][2][:60]}" ({cu[0][1]-cu[0][0]:.2f}s); no reply follows', font=F(8), fill=(230, 220, 200))
    # B: attempt/pause from the pack's own measured motion energy (frame difference, 4 fps)
    m = motion_series('fd98e48d'); thr = np.median(m); y = 206
    d.text((4, y - 9), 'B: press pack attempts = motion above its own median (4 fps frame diff), own time base 0-12 s', font=F(8), fill=(200, 195, 185))
    for k, v in enumerate(m):
        x = 4 + k / len(m) * 472; hgt = int(4 + 16 * v / (m.max() + 1e-6))
        d.rectangle([x, y + 20 - hgt, x + 472 / len(m) - 1, y + 20], fill=(150, 190, 220) if v > thr else (60, 66, 72))
    xb = 4 + sb / 12 * 472; d.line([xb, y - 2, xb, y + 22], fill=RED)
    d.text((4, 232), 'same practical problem (reaching what is behind a door), two environments; no ranking,', font=F(8), fill=GREY)
    d.text((4, 243), 'no simultaneity invented between A and B. No child footage used (refused: private minors).', font=F(8), fill=GREY)
    return arr(im)

# ============================================================ OUL:system-instruction-compiler
def cell_OUL_compiler(c):
    im, d = canvas((238, 234, 222)); t = c['t']
    d.text((6, 4), 'COMPILE: trace one input to its consequence', font=F(11, True), fill=INK)
    d.text((6, 19), f'input = "{c["lyric"]}"  (cue 104.44)', font=F(8), fill=(60, 55, 50))
    rows = [('actor', 'in state', 'out state', 'success?', 'class'),
            ('singer', 'question', 'question sung', 'yes 104.44', 'required op'),
            ('door', 'question', 'question, unchanged', 'no reader', 'legacy ritual'),
            ('press', 'question', 'photographs', 'image made', 'presentation'),
            ('institution', 'photographs', 'nothing filed', 'undefined', 'human judgement'),
            ('addressee', '-', '-', 'NONE', 'unavailable')]
    cw = [70, 70, 104, 70, 90]; y = 34
    for r, row in enumerate(rows):
        x = 6
        for k, cell in enumerate(row):
            col = INK if r else (120, 110, 95)
            if r == 5: col = RED
            d.rectangle([x, y, x + cw[k] - 2, y + 15], outline=(170, 160, 140), fill=(250, 246, 236) if r else (220, 212, 196))
            d.text((x + 3, y + 2), cell, font=F(8, r == 0), fill=col); x += cw[k]
        y += 16
    # bottleneck: proposal throughput vs service rate, measured from cues
    asked = [l for l in LINES if l['t0'] <= t and ('?' in l['text'] or 'responsib' in l['text'].lower() or 'accountab' in l['text'].lower())]
    nq = sum(l['text'].count('?') + ('responsibility?' not in l['text'] and 'responsibility' in l['text'].lower()) for l in asked)
    y = 136; d.text((6, y), 'BOTTLENECK under load (measured from cues.json)', font=F(9, True), fill=INK)
    d.text((6, y + 13), f'questions proposed by t={t:.1f}s: {nq}   answer lines in cues: 0   service rate: 0/min', font=F(8), fill=(60, 55, 50))
    for k in range(nq):
        d.rectangle([10 + k * 34, 168, 40 + k * 34, 188], fill=GOLD, outline=INK); d.text((20 + k * 34, 171), '?', font=F(12, True), fill=INK)
    d.rectangle([10 + nq * 34 + 6, 160, 10 + nq * 34 + 14, 196], fill=INK); d.text((10 + nq * 34 + 20, 172), 'reader: none', font=F(8, True), fill=RED)
    d.text((6, 200), f'queue depth = {nq} and never decreases;  x100 proposals -> queue {nq*100}, served 0', font=F(8), fill=(60, 55, 50))
    d.text((6, 212), 'smallest primitive that changes it: a named reader with a deadline (hypothesis, unmeasured)', font=F(8), fill=(60, 55, 50))
    g = ['genome:', ' seed: a question that', '  cannot reach a reader', ' active_axis: concept', ' ttl: 2', ' tags: [accountability-sink,', '  queue, null-reader]']
    for k, s in enumerate(g): d.text((372, 136 + k * 11), s, font=F(8, mono=True), fill=BLUE)
    edge_band(d, 'OUL system-instruction-compiler | mode COMPILE (no RUN authorised) | text in source treated as content')
    return arr(im)

# ============================================================ PAE:030 SAM 2 - prompted mask proposals
def cell_PAE_030(c):
    src = door_src(c['t']); base = LF('182ffbfe', src); g = ndimage.gaussian_filter(gray(base), 1.5)
    out = np.asarray(base, np.float32) * .55
    prompts = [('obj1 door wing L', (120, 150), (230, 120, 60)), ('obj2 glass pane', (180, 60), (90, 170, 230)),
               ('obj3 door wing R', (370, 150), (120, 200, 90)), ("obj4 \"WHO'S\"", (248, 165), RED)]
    im = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(im); info = []
    for name, (x, y), col in prompts:
        tol = 14; m = np.abs(g - g[y, x]) < tol; lab, _ = ndimage.label(m); comp = lab == lab[y, x]
        area = comp.mean()
        # confidence proxy = compactness of proposal (area / bbox area); a void that floods the frame scores low
        ys, xs = np.nonzero(comp); bb = (xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1); conf = comp.sum() / bb * (1 - area)
        info.append((name, area, conf, col, comp, (x, y)))
    a = np.asarray(im, np.float32)
    for name, area, conf, col, comp, (x, y) in info[:3]:
        a[comp] = a[comp] * .45 + np.array(col) * .55
        edge = comp ^ ndimage.binary_erosion(comp, iterations=1); a[edge] = col
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    for k, (name, area, conf, col, comp, (x, y)) in enumerate(info):
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=col, outline=(255, 255, 255))
        yy = 4 + k * 12; d.rectangle([2, yy - 1, 236, yy + 10], fill=(10, 10, 10))
        if k < 3: d.text((4, yy), f'{name}: area {area:.2f} conf~{conf:.2f}', font=F(8), fill=col)
    x, y = info[3][5]
    d.line([x - 30, y - 30, x + 30, y + 30], fill=RED, width=2); d.line([x - 30, y + 30, x + 30, y - 30], fill=RED, width=2)
    d.rectangle([2, 40, 300, 63], fill=(10, 10, 10))
    d.text((4, 40), f'obj4 prompt "WHO\'S" (the sung word @104.44) -> proposal = background void', font=F(8, True), fill=RED)
    d.text((4, 52), f'area {info[3][1]:.2f}, conf~{info[3][2]:.2f}: REJECTED. No figure inferred, no mask drawn.', font=F(8), fill=(240, 230, 220))
    edge_band(d, f'region-grow proposer (SAM2 stand-in, declared) | src 182ffbfe @{src:.2f}s | correction strokes: 1 (reject obj4)')
    return arr(im)

# ============================================================ PAE:018 Cartoon Saloon - painterly puppet
def cell_PAE_018(c):
    rng = np.random.default_rng(1953); t = c['t']
    # hand-painted texture: blurred noise wash (seeded), then pattern drawn in fixed line weight
    wash = ndimage.gaussian_filter(rng.random((H, W)), 6); wash = (wash - wash.min()) / (np.ptp(wash) + 1e-6)
    base = np.stack([150 + 60 * wash, 110 + 50 * wash, 70 + 40 * wash], -1)
    im = Image.fromarray(base.astype(np.uint8)); d = ImageDraw.Draw(im); LW = 3
    # patterned interior: spiral roundels, the revolving door as a 4-armed triskele-like knot rotating on the beat
    for cx in range(30, W, 70):
        for cy in (30, 240):
            for r in (6, 12, 18): d.arc([cx - r, cy - r, cx + r, cy + r], 0 + r * 20, 300 + r * 20, fill=(60, 40, 25), width=2)
    ang = (c['beat_index'] + c['beat_phase']) * np.pi / 4; cx, cy = 330, 140
    d.ellipse([cx - 80, cy - 80, cx + 80, cy + 80], outline=(40, 30, 20), width=LW)
    for k in range(4):
        a = ang + k * np.pi / 2; x2, y2 = cx + 78 * np.cos(a), cy + 78 * np.sin(a) * .35
        d.line([cx, cy, x2, y2], fill=(40, 30, 20), width=LW)
        d.arc([x2 - 14, y2 - 14, x2 + 14, y2 + 14], 0, 270, fill=(40, 30, 20), width=LW)
    d.text((cx - 60, cy - 96), 'DOOR (empty: no occupant drawn)', font=F(8, True), fill=(40, 30, 20))
    # the questioner as a flat drawn puppet (no likeness; a hat, a notebook, a mouth driven by measured rms)
    def figure(x0, y0, s, turn, mouth):
        d.ellipse([x0 - 14 * s, y0 - 14 * s, x0 + 14 * s, y0 + 14 * s], outline=(30, 20, 15), width=LW, fill=(225, 205, 170))
        d.polygon([(x0 - 20 * s, y0 - 10 * s), (x0 + 20 * s, y0 - 10 * s), (x0 + 12 * s, y0 - 24 * s), (x0 - 12 * s, y0 - 24 * s)], outline=(30, 20, 15), fill=(70, 60, 50))
        ex = x0 + turn * 6 * s; d.ellipse([ex - 2, y0 - 2, ex + 2, y0 + 2], fill=(30, 20, 15))
        d.ellipse([ex - 5 * s, y0 + 5 * s, ex + 5 * s, y0 + 5 * s + mouth * 10 * s], outline=(30, 20, 15), width=LW)
        d.polygon([(x0 - 16 * s, y0 + 16 * s), (x0 + 16 * s, y0 + 16 * s), (x0 + 22 * s, y0 + 70 * s), (x0 - 22 * s, y0 + 70 * s)], outline=(30, 20, 15), fill=(110, 80, 50))
        d.rectangle([x0 + 18 * s, y0 + 30 * s, x0 + 32 * s, y0 + 46 * s], outline=(30, 20, 15), width=LW, fill=(240, 235, 220))
    figure(150, 110, 1.6, 1.0, c['rms'])
    d.rectangle([4, 182, 168, 256], fill=(236, 226, 200), outline=(40, 30, 20))
    d.text((8, 184), 'turn sheet (same line weight)', font=F(8, True), fill=(40, 30, 20))
    for k, tr in enumerate((-1, 0, 1)): figure(32 + k * 52, 212, .45, tr, .3)
    d.rectangle([172, 228, 476, 256], fill=(236, 226, 200), outline=(40, 30, 20))
    d.text((176, 230), f'invariant: stroke = {LW}px in every pose and scale (not rig-scaled)', font=F(8), fill=(20, 15, 10))
    d.text((176, 242), f'expression: mouth open = rms {c["rms"]:.2f} at t; rig pose = beat {c["beat_index"]}', font=F(8), fill=(20, 15, 10))
    return arr(im)

# ============================================================ IOW:S028 Legible City
def cell_IOW_S028(c):
    im, d = canvas((10, 12, 22)); t = c['t']
    ws = [(w, a, b) for w, a, b in WORDS if 92.4 <= a <= t + .01]
    rate = len([1 for w, a, b in WORDS if t - 6 <= a <= t]) / 6.0  # measured words/s, last 6 s
    speed = 3.0  # m per song-second (declared)
    lead = 5.0   # camera trails the voice by the declared reading distance (s)
    zc = (t - lead) * speed; f = 120; hor = 92
    d.polygon([(0, H), (W, H), (W // 2 + 6, hor), (W // 2 - 6, hor)], fill=(28, 30, 40))
    for k in range(0, 40):
        z = (k + 1) * 3 - (zc % 3)
        y = hor + f * 1.6 / max(z, .3)
        if y < H: d.line([W // 2 - 1, y, W // 2 + 1, y], fill=(90, 90, 70))
    items = []
    for i, (w, a, b) in enumerate(ws):
        z = a * speed - zc
        if z <= .6 or z > 60: continue
        side = -1 if i % 2 else 1; X0 = side * 1.9; Hh = 0.5 + 1.1 * min(b - a, 1.4)  # building height = sung duration
        items.append((z, w, X0, Hh, a))
    for z, w, X0, Hh, a in sorted(items, reverse=True):
        sx = W / 2 + f * X0 / z; sy0 = hor + f * 1.6 / z; sy1 = hor + f * (1.6 - Hh) / z
        cap = (sy0 - sy1); fs = int(max(4, min(44, cap * .8)))
        cur = a <= t < a + 1.5
        txt = w.upper().strip('.,?'); font = F(fs, True); tw = d.textlength(txt, font=font)
        x0 = min(max(sx - tw / 2, 2), W - tw - 14)
        d.rectangle([x0 - 2, sy1, x0 + tw + 2, sy0], fill=(40, 40, 52) if not cur else (90, 40, 30))
        d.text((x0, sy1 + (cap - fs) / 2), txt, font=font, fill=GOLD if cur else (220, 215, 200))
        ok = fs >= 9; d.text((x0 + tw + 3, sy1), 'ok' if ok else 'x', font=F(7), fill=(120, 220, 120) if ok else RED)
    # forbidden geometry: the door at the route end
    zd = 112.85 * speed - zc; sxd = f * 2.0 / zd; syd = hor + f * 1.6 / zd
    d.rectangle([W / 2 - sxd, syd - f * 3.4 / zd, W / 2 + sxd, syd], outline=RED, width=1)
    d.text((W / 2 - 40, syd - f * 3.4 / zd - 11), 'DOOR: no route', font=F(8, True), fill=RED)
    d.rectangle([0, 0, W, 26], fill=(0, 0, 0))
    d.text((4, 2), 'street of the questions 92.4 s -> t; each building = one sung word at its ASR onset x 3 m/s', font=F(8), fill=(200, 195, 185))
    d.text((4, 13), f'height = sung duration; camera trails voice by {lead}s; read test: glyph >= 9px (ok/x); rate {rate:.1f} w/s', font=F(8), fill=(200, 195, 185))
    return arr(im)

# ============================================================ IOW:S029 Very Nervous System
def band_energy(t, nb=6):
    a = h.audio(FILM); y, sr = a['y'], a['sr']; i = int(t * sr); seg = y[max(0, i - 1024): i + 1024] * np.hanning(2048)[:len(y[max(0, i - 1024): i + 1024])]
    S = np.abs(np.fft.rfft(seg, 2048)); fr = np.fft.rfftfreq(2048, 1 / sr); edges = np.geomspace(60, 8000, nb + 1)
    e = np.array([S[(fr >= edges[k]) & (fr < edges[k + 1])].mean() for k in range(nb)]); return e / (e.max() + 1e-9), edges
def cell_IOW_S029(c):
    t = c['t']; s = 0.2 + ((t - 31.3) % 12.0) * .98
    a0 = gray(LF('fd98e48d', s, 360, 202)); a1 = gray(LF('fd98e48d', s + 1 / 12, 360, 202))
    diff = np.abs(a1 - a0); gx, gy = 6, 4; zone = diff.reshape(gy, 202 // gy, gx, 360 // gx)[:, :, :, :].mean((1, 3)) if 202 % gy == 0 else None
    zh, zw = 202 // gy, 360 // gx; zone = np.array([[diff[r * zh:(r + 1) * zh, k * zw:(k + 1) * zw].mean() for k in range(gx)] for r in range(gy)])
    zn = zone / (zone.max() + 1e-6); be, edges = band_energy(t)
    im, d = canvas((8, 8, 10)); base = Image.fromarray((np.asarray(LF('fd98e48d', s, 360, 202), np.float32) * .5).astype(np.uint8))
    im.paste(base, (4, 20)); d = ImageDraw.Draw(im, 'RGBA')
    for r in range(gy):
        for k in range(gx):
            v = zn[r, k]; m = v * be[k]  # mapping v1: zone column k -> band k
            x, y = 4 + k * zw, 20 + r * zh
            d.rectangle([x, y, x + zw - 1, y + zh - 1], outline=(255, 200, 90, 120), fill=(255, 180, 60, int(160 * m)))
            d.text((x + 3, y + 3), f'{v:.2f}', font=F(8), fill=(255, 255, 255, 220))
    d.text((4, 3), f'motion zones of the press pack (frame diff 1/12 s at src {s:.2f}s) x song bands at {t:.2f}s', font=F(8), fill=(230, 220, 200))
    for k in range(gx):
        y = 24 + k * 32; d.rectangle([372, y, 372 + int(100 * be[k]), y + 14], fill=(90, 170, 230))
        d.text((372, y + 15), f'band {k}: {edges[k]:.0f}-{edges[k+1]:.0f}Hz', font=F(7), fill=(200, 200, 200))
    d.rectangle([4, 226, 476, 266], fill=(30, 10, 10))
    d.text((8, 229), 'AUDIO OUT: MUTED. The song is unaltered, so the instrument may sense but not sound.', font=F(8, True), fill=RED)
    d.text((8, 241), 'mapping v1 col->band, window 93 ms, latency n/a (offline); no intention inferred from', font=F(8), fill=(220, 210, 200))
    d.text((8, 252), 'the photographers\' movement: brightness = motion x band energy only.', font=F(8), fill=(220, 210, 200))
    return arr(im.convert('RGB'))

# ============================================================ PAE:053 Atlanta Moving Image - civic footage performer
def cell_PAE_053(c):
    t = c['t']; s = (t - 31.3) % 21.7
    im, d = canvas((214, 204, 182)); rng = np.random.default_rng(53)
    tex = (rng.random((H, W)) * 14).astype(np.uint8); a = np.asarray(im).copy(); a = (a.astype(np.int16) - tex[..., None]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(a); d = ImageDraw.Draw(im)
    arch = LF('35e162d4', s, 300, 169); ax, ay = 20, 30
    im.paste(arch, (ax, ay)); before = hashlib.md5(np.asarray(arch).tobytes()).hexdigest()[:8]
    d.rectangle([ax - 3, ay - 3, ax + 302, ay + 171], outline=(20, 20, 20), width=2)
    # paper figure lives on the paper, at the archive's right edge; it never enters the recorded event
    fx = ax + 306
    d.polygon([(fx + 10, 220), (fx + 50, 220), (fx + 44, 150), (fx + 16, 150)], fill=(40, 36, 32))
    d.ellipse([fx + 18, 122, fx + 42, 148], fill=(40, 36, 32)); d.rectangle([fx + 12, 112, fx + 48, 122], fill=(40, 36, 32))
    d.line([fx + 16, 160, fx - 2, 120], fill=(40, 36, 32), width=5)
    d.polygon([(fx - 4, 76), (fx + 120, 76), (fx + 120, 118), (fx - 4, 118)], fill=(245, 240, 225), outline=(40, 36, 32))
    d.text((fx + 2, 80), "WHO'S", font=F(14, True), fill=INK); d.text((fx + 2, 98), 'RESPONSIBLE?', font=F(11, True), fill=INK)
    d.polygon([(fx + 54, 220), (fx + 90, 224), (fx + 60, 226)], fill=(170, 160, 140))
    after = hashlib.md5(np.asarray(im.crop((ax, ay, ax + 300, ay + 169))).tobytes()).hexdigest()[:8]
    d.text((20, 4), 'Stemmen verkiezingen (1922) | collection id 35e162d4 | src tc', font=F(8, True), fill=INK)
    d.text((20, 15), f'{85.68 + s:.2f}s (clip {s:.2f}) | event tag: election-day street (from title) | place: NL? hypothesis', font=F(8), fill=INK)
    d.text((20, 205), f'archive pixels md5 before {before} / after composite {after}: ' + ('UNTOUCHED' if before == after else 'CHANGED'), font=F(8, True), fill=(20, 90, 30) if before == after else RED)
    d.text((20, 217), 'paper figure (new animation) stays on the paper; it addresses the edge,', font=F(8), fill=INK)
    d.text((20, 228), 'no one inside the 1922 frame is made to answer or to stand for anyone.', font=F(8), fill=INK)
    edge_band(d, 'rights: candidate, unchecked | archive fragment unmodified | new animation = paper texture, outside frame')
    return arr(im)

# ============================================================ IOW:S062 Physical House of Dust
HOD = dict(material=[('MONEY', 55.28), ('PROFIT', 67.66), ('INVESTMENTS', 98.36), ('PAPER BRIEFS', 31.3)],
           location=[('IN A SEPTIC TANK', 15.72), ('BEHIND A REVOLVING DOOR', None), ('INSIDE A MACHINE', 104.44), ('AMONG A LOT OF PEOPLE', 65.48)],
           light=[('USING PRESS FLASHES', None), ('USING THE LIGHT OF A QUESTION', 92.42), ('USING NO LIGHT', None)],
           inhabitants=[('INHABITED BY NOBODY ACCOUNTABLE', 92.42), ('INHABITED BY A LOT OF PEOPLE INVOLVED', 65.48), ('INHABITED BY A BUSY SCHEDULE', 98.36)])
def cell_IOW_S062(c):
    im, d = canvas((240, 238, 230)); bi = c['beat_index']
    pick = {k: v[(bi * (j + 3) + j) % len(v)] for j, (k, v) in enumerate(HOD.items())}  # seeded by measured beat index
    d.text((8, 6), 'A HOUSE OF ' + pick['material'][0], font=F(12, True), fill=INK)
    d.text((8, 22), '      ' + pick['location'][0], font=F(12, True), fill=INK)
    d.text((8, 38), '            ' + pick['light'][0], font=F(12, True), fill=INK)
    d.text((8, 54), '                  ' + pick['inhabitants'][0], font=F(12, True), fill=INK)
    for j, k in enumerate(HOD):
        src = pick[k][1]; tag = f'C{j+1} <- cue @{src:.2f}s' if src is not None else f'C{j+1} <- explicit invention'
        d.text((360, 8 + 16 * j), tag, font=F(8), fill=BLUE if src is not None else RED)
    # plan: each element traceable to a clause
    x0, y0, x1, y1 = 40, 92, 300, 232
    for k in range(0, x1 - x0, 12): d.text((x0 + k, y0 - 2), '$' if 'MONEY' in pick['material'][0] else '%' if 'PROFIT' in pick['material'][0] else '#', font=F(8), fill=(120, 100, 60))
    d.rectangle([x0, y0 + 8, x1, y1], outline=INK, width=4)
    d.text((x0 + 6, y0 + 32), 'walls: C1', font=F(8), fill=BLUE)
    dx = (x0 + x1) // 2; d.arc([dx - 22, y1 - 22, dx + 22, y1 + 22], 180, 360, fill=INK, width=2)
    for k in range(4):
        a = c['beat_phase'] * np.pi / 2 + k * np.pi / 2; d.line([dx, y1, dx + 22 * np.cos(a), y1 - 22 * abs(np.sin(a))], fill=INK, width=2)
    d.text((dx + 26, y1 - 14), 'entry: C2', font=F(8), fill=BLUE)
    if 'FLASH' in pick['light'][0] or 'QUESTION' in pick['light'][0]:
        for k in range(5): d.polygon([(x0 + 30 + k * 50, y0 + 14), (x0 + 22 + k * 50, y0 + 26), (x0 + 38 + k * 50, y0 + 26)], fill=GOLD)
        d.text((x0 + 6, y0 + 44), 'light: C3', font=F(8), fill=BLUE)
    d.rectangle([x0 + 70, y0 + 46, x1 - 70, y1 - 40], outline=RED, width=1)
    d.text((x0 + 76, y0 + 52), 'occupied area (C4):', font=F(8, True), fill=RED)
    d.text((x0 + 76, y0 + 64), 'UNFILLED - no occupant', font=F(8), fill=RED); d.text((x0 + 76, y0 + 75), 'evidence; none drawn', font=F(8), fill=RED)
    d.text((316, 110), 'realised subset: C1 C2 C3', font=F(8), fill=INK); d.text((316, 122), 'unrealised: C4 (and the', font=F(8), fill=INK)
    d.text((316, 134), 'score\'s other 3x4x3x3 = 108', font=F(8), fill=INK); d.text((316, 146), 'quatrains, kept as score)', font=F(8), fill=INK)
    d.rectangle([316, 176, 474, 214], outline=RED, width=2)
    d.text((322, 180), 'POETIC PROPOSAL', font=F(10, True), fill=RED); d.text((322, 196), 'no construction without', font=F(8), fill=RED); d.text((322, 205), 'professional check', font=F(8), fill=RED)
    edge_band(d, f'score after Knowles (1967) form; lexicon = this song\'s cues; selection seed = beat index {bi}')
    return arr(im)

# ============================================================ PAE:015 Neural Puppet - learned layered puppet
def cell_PAE_015(c):
    im, d = canvas((18, 18, 22)); ex = [0.3, 1.2, 1.9, 2.6, 3.4, 4.2]; thetas = []
    for k, s in enumerate(ex):
        fr = LF('182ffbfe', s, 76, 56); g = gray(fr); gx = np.abs(np.diff(g, axis=1)).sum(0)
        col = int(np.argmax(gx[10:66])) + 10; th = (col - 38) / 38 * 45  # crude wing-edge -> angle hypothesis
        thetas.append(th); im.paste(fr, (4 + k * 79, 4)); d.line([4 + k * 79 + col, 4, 4 + k * 79 + col, 60], fill=GOLD)
        d.text((6 + k * 79, 61), f'ex{k} {s:.1f}s th~{th:+.0f}', font=F(7), fill=(200, 200, 200))
    # layered 2.5D door actor; pose angle from the loop's position on the measured beat
    phi = (c['beat_index'] + c['beat_phase']) * np.pi / 4 + np.pi / 8; cx, cy, R = 150, 172, 80  # rest pose 22.5 deg
    wings = []
    for k in range(4):
        a = phi + k * np.pi / 2; depth = np.sin(a); x2 = cx + R * np.cos(a)
        wings.append((depth, k, x2))
    for depth, k, x2 in sorted(wings):
        conf = .5 + .5 * depth; col = tuple(int(v) for v in (np.array([200, 170, 120]) * (.4 + .6 * conf)))
        sc = 1 + .18 * depth; poly = [(cx, cy - 62), (x2, cy - 62 * sc), (x2, cy + 62 * sc), (cx, cy + 62)]
        if conf < .45:
            for j in range(4): d.line([poly[j], poly[(j + 1) % 4]], fill=(120, 120, 140), width=1)
            d.text((x2 - 10, cy + 64), f'L{k} c{conf:.2f} FLAG', font=F(7), fill=RED)
        else:
            d.polygon(poly, fill=col, outline=(30, 25, 20)); d.text((min(x2, cx) + 4, cy - 56), f'L{k} c{conf:.2f}', font=F(7), fill=INK)
    d.line([cx, cy - 66, cx, cy + 66], fill=GOLD, width=2)
    d.text((280, 84), 'layers (back->front)', font=F(9, True), fill=GOLD)
    for j, (depth, k, x2) in enumerate(sorted(wings)): d.text((280, 98 + j * 12), f'wing L{k}  depth {depth:+.2f}', font=F(8), fill=(210, 205, 195))
    d.text((280, 150), 'visibility layer "occupant":', font=F(8, True), fill=RED)
    d.text((280, 162), 'present in 0 of 6 examples', font=F(8), fill=RED)
    d.text((280, 174), '-> not learned, not generated', font=F(8), fill=RED)
    d.text((280, 196), f'pose phi = (beat {c["beat_index"]}+{c["beat_phase"]:.2f}) x 45deg + 22.5', font=F(8), fill=(210, 205, 195))
    d.text((280, 208), f'example th spread {np.ptp(thetas):.0f}deg: hypothesis', font=F(8), fill=(210, 205, 195))
    d.text((280, 220), 'low-confidence wings flagged for', font=F(8), fill=(210, 205, 195)); d.text((280, 232), 'human correction, not hidden', font=F(8), fill=(210, 205, 195))
    edge_band(d, 'actor = the 1927 revolving door (182ffbfe), not a person | 6 sparse examples -> 4-layer turning puppet')
    return arr(im)

# ============================================================ PAE:036 Bounded Biharmonic Weights
def cell_PAE_036(c):
    gw, gh = 160, 90
    words = [w for w, a, b in WORDS if a >= 104.44]
    durs = [min(b - a, 1.4) for w, a, b in WORDS if a >= 104.44]
    # slab wall silhouette: abutting slabs, width ∝ sung duration (connected irregular shape)
    tot = sum(durs); x = 4; mask = np.zeros((gh, gw), bool); slabs = []
    for k, (w, du) in enumerate(zip(words, durs)):
        ww = max(6, int((gw - 8) * du / tot)); top = 20 + int(30 * (1 - du / max(durs)))
        mask[top:80, x:x + ww] = True; slabs.append((w, x, ww, top)); x += ww
    hs = [(top + 80) // 2 for w, x0, ww, top in slabs]; hx = [x0 + ww // 2 for w, x0, ww, top in slabs]
    n = len(slabs); Wt = np.zeros((n, gh, gw)); fixed = np.zeros((gh, gw), bool)
    for k in range(n): fixed[hs[k] - 1:hs[k] + 2, hx[k] - 1:hx[k] + 2] = True
    for k in range(n):
        w_ = np.zeros((gh, gw)); w_[hs[k] - 1:hs[k] + 2, hx[k] - 1:hx[k] + 2] = 1
        bc = w_.copy()
        for it in range(1500):  # Jacobi harmonic solve, Neumann at the silhouette boundary
            p = np.pad(w_, 1, mode='edge'); pm = np.pad(mask, 1)
            nb = [(p[:-2, 1:-1], pm[:-2, 1:-1]), (p[2:, 1:-1], pm[2:, 1:-1]), (p[1:-1, :-2], pm[1:-1, :-2]), (p[1:-1, 2:], pm[1:-1, 2:])]
            s = sum(np.where(m, v, w_) for v, m in nb) / 4
            w_ = np.where(fixed, bc, np.where(mask, s, 0))
        Wt[k] = w_
    Wt = np.clip(Wt, 0, 1); Wt = Wt / (Wt.sum(0) + 1e-9) * mask
    focus = int(np.argmax(durs))
    own = np.zeros((gh, gw), bool); w, x0, ww, top = slabs[focus]; own[:, x0:x0 + ww] = True
    nbr = np.zeros((gh, gw), bool)
    for j in (focus - 1, focus + 1):
        if 0 <= j < n: _, xj, wj, _ = slabs[j]; nbr[:, xj:xj + wj] = True
    leak_adj = float((Wt[focus] * (mask & nbr)).max()); leak_far = float((Wt[focus] * (mask & ~own & ~nbr)).max())
    heat = Wt[focus]; rgb = np.stack([heat * 255, heat * 120, (1 - heat) * 90 * mask], -1)
    top_im = Image.fromarray(rgb.astype(np.uint8)).resize((W, 135), Image.NEAREST)
    # deform: each handle moves up by its measured sung duration x rms; per-column linear blend skinning
    disp = np.array(durs) * 22 * (0.5 + c['rms']); dyc = np.zeros(gw)
    for x_ in range(gw):
        col = mask[:, x_]
        if col.any(): dyc[x_] = (Wt[:, col, x_].mean(1) * disp).sum()
    out = np.zeros((gh, gw), bool)
    for x_ in range(gw): out[:, x_] = np.roll(mask[:, x_], -int(round(dyc[x_])))
    bot = Image.fromarray((np.stack([out * 225, out * 200, out * 150], -1)).astype(np.uint8)).resize((W, 135), Image.NEAREST)
    im = Image.new('RGB', (W, H)); im.paste(top_im, (0, 0)); im.paste(bot, (0, 135)); d = ImageDraw.Draw(im)
    for k, (w, x0, ww, top) in enumerate(slabs):
        d.text((x0 * 3 + 3, 80 * 1.5 + 2 - 12), w.upper()[:max(2, int(ww * 3 / 7))], font=F(8, True), fill=(255, 255, 255))
        d.ellipse([hx[k] * 3 - 3, hs[k] * 1.5 - 3, hx[k] * 3 + 3, hs[k] * 1.5 + 3], fill=(90, 200, 255))
        yb = 135 + (80 - int(round(dyc[x0 + ww // 2]))) * 1.5 - 14
        d.text((x0 * 3 + 3, yb), w.upper()[:max(2, int(ww * 3 / 7))], font=F(8, True), fill=INK)
    d.text((4, 2), f'weight map of handle "{slabs[focus][0]}" (longest sung word, {durs[focus]:.2f}s) on the slab wall', font=F(8, True), fill=(255, 255, 255))
    d.text((4, 13), f'bounded [0,1], sum=1; leak: adjacent slab {leak_adj:.2f}, remote slabs {leak_far:.2f} (harmonic proxy, declared)', font=F(8), fill=(230, 230, 230))
    d.text((4, 252), 'deformed: each handle lifted by its sung duration x rms (LBS); who\'s and machine pull hardest', font=F(8, True), fill=GOLD)
    return arr(im)

# ============================================================ IOW:S095 Castle of Crossed Destinies
def cell_IOW_S095(c):
    im, d = canvas((30, 22, 18)); cw, ch = 104, 70
    cards = [(('pl', 2, .5), 'THE BACK ROOM'), (('lf', '35fecf1b', 3.0), 'THE LENSES'), (('lf', '52e4af85', 3.0), 'THE BULBS'),
             (('lf', '35e162d4', 6.0), 'THE STREET'), (('lf', '182ffbfe', 2.3), 'THE DOOR'), (('lf', 'fd98e48d', 6.0), 'THE PACK'),
             (('pl', 8, .5), 'THE FEET'), (('lf', '40bc6ea3', 6.0), 'THE FLASH'), (('pl', 4, .5), 'THE HOUSE')]
    ox, oy = 6, 18
    for k, (src, name) in enumerate(cards):
        r, q = divmod(k, 3); x, y = ox + q * (cw + 6), oy + r * (ch + 14)
        fr = P(src[1], src[2], w=cw, hh=ch) if src[0] == 'pl' else LF(src[1], src[2], cw, ch)
        im.paste(fr, (x, y)); d.rectangle([x - 1, y - 1, x + cw, y + ch], outline=GOLD if k == 4 else (120, 100, 70))
        d.text((x + 2, y + ch + 1), f'{k+1:02d} {name}', font=F(8, True), fill=GOLD if k == 4 else (210, 195, 160))
    readings = [('row', [3, 4, 5], 'the street sends a question; the door turns it round; the pack photographs the turning'),
                ('col', [1, 4, 7], 'lenses wait; the door is the waiting; feet pass that were never his'),
                ('diag', [0, 4, 8], 'a back-room deal; the same door, now an exit; the house where it settles')]
    sel = c['beat_index'] % 3; nm, path, txt = readings[sel]
    pts = [(ox + (k % 3) * (cw + 6) + cw // 2, oy + (k // 3) * (ch + 14) + ch // 2) for k in path]
    d.line(pts, fill=RED, width=3)
    for p in pts: d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=RED)
    d.text((6, 3), 'cards fixed in layout; THE DOOR (05) is shared by every traversal', font=F(8), fill=(210, 195, 160))
    x = 342
    for j, (n2, pth, tx) in enumerate(readings):
        on = j == sel; y = 20 + j * 74
        d.text((x, y), f'{n2.upper()} {"-".join(str(p + 1) for p in pth)}' + ('  <- beat %d mod 3' % c['beat_index'] if on else ''), font=F(8, True), fill=RED if on else GREY)
        from harness import _wrap
        for i2, ln in enumerate(_wrap(tx, 24)): d.text((x, y + 12 + i2 * 10), ln, font=F(8), fill=(230, 220, 200) if on else GREY)
    d.text((342, 244), 'readings generated, not', font=F(8), fill=GREY); d.text((342, 254), 'authorial; archive candidates', font=F(8), fill=GREY)
    return arr(im)

# ============================================================ IOW:S057 Mother of All Demos
def cell_IOW_S057(c):
    im, d = canvas((6, 10, 8)); t = c['t']; G = (120, 230, 140); fm = F(9, mono=True)
    d.text((4, 3), 'NLS  file /ACCOUNTABILITY  view: outline, level 2      site A: voice   site B: pack', font=F(8, mono=True), fill=(90, 160, 100))
    qs = [l for l in LINES if l['t0'] >= 31 and ('?' in l['text'] or 'responsibility' in l['text'])]
    stmt = [('1', 'WHO\'S RESPONSIBLE FOR THE UNACCOUNTABILITY MACHINE?', 104.44)] + \
           [(f'1{chr(97+k)}', l['text'].upper()[:40], l['t0']) for k, l in enumerate([q for q in qs if q['t0'] < 104])]
    y = 20
    for num, txt, t0 in stmt:
        live = t0 <= t
        d.text((6, y), f'{num:<3}{txt}', font=fm, fill=G if live else (40, 70, 45)); y += 13
    d.text((6, y), '1z ', font=fm, fill=RED); d.text((30, y), '[addressee session: never connected, 0 edits]', font=fm, fill=RED)
    # bug (cursor) on the word being sung, from ASR
    w, a, b = word_at(t); line1 = stmt[0][1]; i0 = line1.upper().find(w.upper().strip('.?,'))
    if i0 >= 0:
        cx = 6 + (3 + i0) * 5.42; d.line([cx, 31, cx + 5 * len(w), 31], fill=(255, 255, 255), width=2)
    vid = LF('fd98e48d', 0.2 + (t - 31.3) % 12 * .98, 150, 90); im.paste(vid, (324, 140))
    d.rectangle([323, 139, 474, 230], outline=(90, 160, 100))
    d.text((324, 232), 'site B video (1932 pack)', font=F(7, mono=True), fill=(90, 160, 100)); d.text((324, 241), 'link: simulated, disclosed', font=F(7, mono=True), fill=RED)
    d.text((6, 140), 'JOURNAL (attributable, recoverable)', font=F(8, True), fill=G)
    jr = [(a2, w2) for w2, a2, b2 in WORDS if 104.4 <= a2 <= t][-8:]
    for k, (a2, w2) in enumerate(jr): d.text((6, 152 + k * 11), f'#{int(a2*100):05d}  {a2:7.2f}s  voice  ins "{w2}"', font=F(8, mono=True), fill=(150, 210, 160))
    d.text((6, 244), f'bug @ "{w}" ({a:.2f}s, ASR)   edits by addressee: 0   reversible: yes', font=F(8, mono=True), fill=GOLD)
    return arr(im)

# ============================================================ IOW:S065 Cent mille milliards - reasoned recombination
def cell_IOW_S065(c):
    im, d = canvas((244, 240, 230)); pool = [l['text'] for l in LINES if l['t0'] >= 31]
    pred = lambda s: s.rstrip().endswith('?') or 'responsib' in s.lower()
    reasoned = [s for s in pool if pred(s)][:4]; rng = np.random.default_rng(c['beat_index'])
    rnd = list(rng.choice(len(pool), 4, replace=False)); rnd = [pool[i] for i in sorted(rnd)]
    d.text((8, 4), 'strip book: one line per strip; two selectors over the same 10 cue lines', font=F(9, True), fill=INK)
    for col, (title, poem, colr) in enumerate([('REASONED  predicate: question or "responsib-"', reasoned, BLUE), (f'MATCHED RANDOM  seed = beat {c["beat_index"]}', rnd, (120, 90, 40))]):
        x = 8 + col * 236; d.text((x, 22), title, font=F(8, True), fill=colr)
        for k, s in enumerate(poem):
            y = 36 + k * 34; d.rectangle([x, y, x + 228, y + 30], fill=(252, 250, 244), outline=(150, 140, 120))
            d.line([x + 228 - 8, y, x + 228, y + 6], fill=(150, 140, 120))
            from harness import _wrap
            for i2, ln in enumerate(_wrap(s, 40)[:2]): d.text((x + 4, y + 3 + i2 * 12), ln, font=F(8), fill=INK if pred(s) else GREY)
        sat = sum(pred(s) for s in poem); d.text((x, 174), f'predicate holds {sat}/4', font=F(8, True), fill=colr)
    rej = [s for s in pool if s not in reasoned]
    d.text((8, 190), f'rejected by the predicate (kept, not deleted): {len(rej)}', font=F(8, True), fill=RED)
    for k, s in enumerate(rej[:5]): d.text((8 + (k % 2) * 236, 202 + (k // 2) * 11), '- ' + s[:42], font=F(7), fill=GREY)
    d.text((8, 240), 'no superiority asserted from selection alone: the reasoned poem asks four times', font=F(8), fill=INK)
    d.text((8, 251), 'because the predicate made it ask, not because the song does.', font=F(8), fill=INK)
    return arr(im)

# ============================================================ IOW:S136 Quake demo format
def ogg_page_at(t):
    p = f'{h.ROOT}/.masters/{FILM}.ogg'; b = open(p, 'rb').read(); target = int(t * 48000) + 312; off = 0; best = None
    while True:
        i = b.find(b'OggS', off)
        if i < 0: break
        gp = struct.unpack('<q', b[i + 6:i + 14])[0]
        if gp >= target: best = (i, gp); break
        off = i + 4
    return b, best
def cell_IOW_S136(c):
    im, d = canvas((12, 10, 8)); t = c['t']; b, (off, gp) = ogg_page_at(t)
    d.text((4, 2), f'master 12.ogg  page @ byte 0x{off:06X}  granule {gp} (= {(gp-312)/48000:.3f}s)', font=F(8, True, mono=True), fill=GOLD)
    for r in range(6):
        row = b[off + r * 12: off + r * 12 + 12]
        d.text((4, 15 + r * 11), f'{off + r*12:06X}  ' + ' '.join(f'{x:02X}' for x in row), font=F(8, mono=True), fill=(170, 160, 130))
    d.text((4, 86), 'decoded messages (tick = beat index, from beatgrids.json + asr.json)', font=F(8, True), fill=(220, 210, 190))
    w, a, bb = word_at(t)
    msgs = [f'tick {c["beat_index"]}  svc_time {t:.2f}', f'svc_print "{c["lyric"][:38]}"', f'ent 1 voice  rms {c["rms"]:.2f}  word "{w}"',
            'ent 2 addressee  -- no update in stream --', 'svc_setview: recorded POV only (1 camera)']
    for k, m in enumerate(msgs): d.text((4, 98 + k * 11), m, font=F(8, mono=True), fill=RED if 'addressee' in m else (150, 210, 160))
    # alternate viewpoint: top-down; only entities present in the stream are drawn
    ox, oy = 290, 90; d.rectangle([ox, oy, ox + 180, oy + 150], outline=(80, 80, 80))
    d.text((ox + 2, oy + 2), 'alt view: top-down', font=F(8), fill=(200, 200, 200))
    dx, dy = ox + 90, oy + 30; d.ellipse([dx - 22, dy - 22, dx + 22, dy + 22], outline=(160, 160, 160))
    for k in range(4):
        aa = (c['beat_index'] + c['beat_phase']) * np.pi / 4 + k * np.pi / 2; d.line([dx, dy, dx + 22 * np.cos(aa), dy + 22 * np.sin(aa)], fill=(160, 160, 160))
    vx, vy = ox + 90, oy + 135; d.polygon([(vx, vy), (vx - 50, oy + 40), (vx + 50, oy + 40)], outline=(90, 170, 230))
    d.ellipse([vx - 4, vy - 4, vx + 4, vy + 4], fill=(90, 170, 230)); d.text((vx + 6, vy - 10), 'ent1', font=F(7), fill=(90, 170, 230))
    d.text((dx + 26, dy - 4), 'door (world)', font=F(7), fill=(160, 160, 160))
    d.text((ox + 4, oy + 60), 'ent2: not drawn', font=F(8, True), fill=RED); d.text((ox + 4, oy + 71), '(no server state invented)', font=F(7), fill=RED)
    d.text((4, 160), 'stream = perspective-specific record: what', font=F(8), fill=(200, 195, 185))
    d.text((4, 171), 'the voice sent, never the world it asked', font=F(8), fill=(200, 195, 185))
    d.text((4, 192), 'validation: OggS capture ok, version 0,', font=F(8), fill=(200, 195, 185)); d.text((4, 203), f'header type 0x{b[off+5]:02X}, serial {struct.unpack("<I", b[off+14:off+18])[0]:08X}', font=F(8, mono=True), fill=(200, 195, 185))
    edge_band(d, 'byte offsets are real (parsed from .masters/12.ogg, opus pre-skip 312 assumed) | no audio altered')
    return arr(im)

# ============================================================ IOW:S044 Kawano Design 3-2
PAL = {1: (230, 220, 190), 2: (210, 170, 60), 3: (60, 100, 160), 4: (40, 40, 40), 5: (180, 50, 40)}
def cell_IOW_S044(c):
    im, d = canvas((236, 232, 220)); t = c['t']
    dur = np.array([min(b - a, 1.4) for w, a, b in WORDS]); cls = np.clip(np.digitize(dur, [.15, .25, .4, .7]) + 1, 1, 5)
    T = np.ones((6, 6)) * .01
    for a_, b_ in zip(cls, cls[1:]): T[a_, b_] += 1
    T = T[1:, 1:]; T = T / T.sum(1, keepdims=True)
    now = [i for i, (w, a, b) in enumerate(WORDS) if a <= t]; seq = list(cls[now[-1] - 11: now[-1] + 1])
    rng = np.random.default_rng(c['beat_index']); grid = [seq]
    for r in range(7):
        row = [int(rng.choice(5, p=T[grid[-1][0] - 1]) + 1)]
        for k in range(11): row.append(int(rng.choice(5, p=T[row[-1] - 1]) + 1))
        grid.append(row)
    d.text((6, 4), 'PRINTOUT (code-derived)', font=F(8, True), fill=INK)
    for r, row in enumerate(grid):
        d.text((6, 18 + r * 13), ' '.join(str(v) for v in row), font=F(9, mono=True), fill=INK if r else RED)
    d.text((6, 126), 'row 0 = classes of the last 12 sung words', font=F(7), fill=RED); d.text((6, 136), '(duration -> 1..5); rows 1-7 = Markov', font=F(7), fill=INK)
    d.text((6, 146), f'chain from the whole song, seed beat {c["beat_index"]}', font=F(7), fill=INK)
    d.text((6, 162), 'transition matrix (measured)', font=F(7, True), fill=INK)
    for i in range(5):
        for j in range(5):
            v = T[i, j]; d.rectangle([6 + j * 14, 174 + i * 14, 18 + j * 14, 186 + i * 14], fill=tuple(int(255 - 200 * v) for _ in range(3)))
    gx0, gy0, s = 220, 18, 21
    fives = [(r, k) for r in range(len(grid)) for k in range(12) if grid[r][k] == 5 and r > 0]
    manual = fives[-1] if fives else (7, 5)  # the painter's one decision: last code-5 cell left unpainted
    d.text((gx0, 4), 'GOUACHE (realisation)', font=F(8, True), fill=INK)
    rr = np.random.default_rng(44)
    for r, row in enumerate(grid):
        for k, v in enumerate(row):
            col = PAL[v]
            if (r, k) == manual: col = (255, 255, 255)
            jit = rr.integers(-1, 2, 4)
            d.rectangle([gx0 + k * s + jit[0], gy0 + r * s + jit[1], gx0 + k * s + s - 2 + jit[2], gy0 + r * s + s - 2 + jit[3]], fill=col)
    mx, my = gx0 + manual[1] * s, gy0 + manual[0] * s; d.rectangle([mx - 2, my - 2, mx + s, my + s], outline=RED, width=2)
    d.text((gx0, 194), 'MANUAL mark (red box): code said ' + str(grid[manual[0]][manual[1]]) + ', painter left', font=F(8), fill=RED)
    d.text((gx0, 205), 'it blank = the unanswered slot. Traced, not hidden.', font=F(8), fill=RED)
    d.text((gx0, 220), 'palette 1 short .. 5 drawn-out (>0.7s, e.g. "who\'s")', font=F(8), fill=INK)
    edge_band(d, 'after Kawano Design 3-2 (1964) | data = ASR word durations of this song | speculative reconstruction')
    return arr(im)

# ============================================================ IOW:S073 Video2Game
def cell_IOW_S073(c):
    t = c['t']; s = door_src(t); f0 = np.asarray(LF('182ffbfe', s), np.float32); f1 = np.asarray(LF('182ffbfe', min(s + .25, 2.99)), np.float32)
    resid = float(np.abs(f0 - f1).mean())
    im = Image.fromarray((f0 * .7).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    colliders = [(70, 40, 210, 250, 'wing L'), (270, 40, 410, 250, 'wing R')]
    for x0, y0, x1, y1, n in colliders:
        d.rectangle([x0, y0, x1, y1], outline=(90, 220, 255, 255), width=1)
        for k in range(1, 4): d.line([x0, y0 + k * (y1 - y0) / 4, x1, y0 + k * (y1 - y0) / 4], fill=(90, 220, 255, 90))
        d.text((x0 + 3, y0 + 3), f'collider {n} (hand-placed)', font=F(8), fill=(90, 220, 255, 255))
    # action trace: one thrown question per beat since the line onset 104.44; all stop at the door plane
    b0 = int(np.searchsorted(BT, 104.44)); n = c['beat_index'] - b0 + 1; rng = np.random.default_rng(7)
    for k in range(max(n, 1)):
        sx, sy = 240 + rng.integers(-30, 30), 268; ex_, ey = rng.integers(90, 390), rng.integers(80, 200)
        pts = [(sx + (ex_ - sx) * u, sy + (ey - sy) * u - 60 * u * (1 - u)) for u in np.linspace(0, 1, 12)]
        d.line(pts, fill=(255, 200, 90, 200), width=1); d.text((ex_ - 3, ey - 6), '?', font=F(11, True), fill=(255, 210, 90, 255))
        d.line([ex_ - 6, ey + 8, ex_ + 6, ey + 8], fill=(255, 80, 60, 255), width=2)
    d.rectangle([0, 0, W, 24], fill=(0, 0, 0, 200))
    d.text((4, 2), f'view fidelity (held-out frame +0.25s, mean abs resid): {resid:.1f}/255  MEASURED', font=F(8, True), fill=(120, 230, 140, 255))
    d.text((4, 13), f'physics validity: door rotation mechanics UNVERIFIED (appearance only) -> colliders static', font=F(8, True), fill=(255, 90, 70, 255))
    d.rectangle([0, 246, W, H], fill=(0, 0, 0, 210))
    d.text((4, 248), f'action trace: {n} questions thrown (1/beat since 104.44); every one stops at the door plane', font=F(8), fill=(255, 210, 90, 255))
    d.text((4, 258), f'src 182ffbfe @{s:.2f}s (Berlin 1927, candidate) | camera pose: fixed, assumed', font=F(8), fill=(200, 200, 200, 255))
    return arr(im.convert('RGB'))

CELLS = [('ALL:075', cell_ALL_075), ('OUL:system-instruction-compiler', cell_OUL_compiler), ('PAE:030', cell_PAE_030),
         ('PAE:018', cell_PAE_018), ('IOW:S028', cell_IOW_S028), ('IOW:S029', cell_IOW_S029), ('PAE:053', cell_PAE_053),
         ('IOW:S062', cell_IOW_S062), ('PAE:015', cell_PAE_015), ('PAE:036', cell_PAE_036), ('IOW:S095', cell_IOW_S095),
         ('IOW:S057', cell_IOW_S057), ('IOW:S065', cell_IOW_S065), ('IOW:S136', cell_IOW_S136), ('IOW:S044', cell_IOW_S044),
         ('IOW:S073', cell_IOW_S073)]

if __name__ == '__main__':
    import traceback
    only = sys.argv[1:]
    c = h.ctx(FILM, T_DEF); out = []
    meta = {r['id']: r for r in json.load(open(f'{HERE}/singles-a.json'))} if os.path.exists(f'{HERE}/singles-a.json') else {}
    for sid, fn in CELLS:
        if only and sid not in only: continue
        try: img = fn(c)
        except Exception:
            traceback.print_exc(); img = np.zeros((H, W, 3), np.uint8)
        assert img.shape == (H, W, 3), (sid, img.shape)
        m = meta.get(sid, {})
        out.append(dict(img=img, id=sid, name=h.CAT.get(sid, {}).get('title', '')[:40], says=f'S{m.get("strength","?")} | ' + m.get('says', ''), note=''))
    h.grid(out, f'{HERE}/singles-a.jpg', 'Film 12 Warren Buffett - Stage S singles, half a (16)',
           sub=f't_def = {T_DEF}s  "{c["lyric"]}"  beat {c["beat_index"]} phase {c["beat_phase"]:.2f} rms {c["rms"]:.2f}  (LOOKS.md defining passage: beat after "machine?" @107.58 ASR)', cols=4)
    print('ok')
