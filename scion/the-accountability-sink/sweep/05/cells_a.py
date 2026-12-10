"""Film 05 · The Unaccountability Machine · Stage S singles, half "a" (15 lineages).

t_def = 65.60 s. Source: 05-unaccountability-machine/src/common.py MOMENTS["M3"]
("inside cue 64.70-68.92 s; DEFINING: the question to the machine") and BIBLE.md 05
("At 'Who is responsible...' (64.7 s) the cabinet door opens"). harness.ctx('05', 65.6):
lyric "Who is responsible for the unaccountability machine? (machine... machine...)".

Shared measured material (read-only imports from 05-unaccountability-machine/src):
  * homeostat.simulate('auto')  -- the film's real Ashby simulation, driven by cues + master RMS
  * common.USABLE               -- the film's face-free, hands-only archival windows (candidates,
                                   rights unchecked), decoded grey at 320x240, cached in 05/out/cache
  * LoC P&P 2024668075 (LC-USZ62-53291), engraving exposing the Mechanical Turk, fetched to
    sweep/05/out/loc/turk.jpg (rights advisory not retrieved: item page behind a bot check -> unchecked)
  * harness.plate(query='water draining down a sink') #3 (WJR: One of a Kind) -- candidate, unchecked
Clip-time convention: a pool shot seen at song time t plays at win0 + (t mod window length).
"""
import sys, os, json, math, hashlib
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
SRC = '/home/user/moto/scion/the-accountability-sink/05-unaccountability-machine/src'
sys.path.insert(0, SRC)
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
import harness as h
import common as C
import homeostat as HS

FILM = '05'
W, H = 480, 270
T_DEF = 65.60
FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
LINES = [l for l in h.CUES[FILM]['lines'] if l.get('timed')]
SHOT = {C.short(k): k for k in C.USABLE}
TR = HS.simulate('auto')
FD = int(T_DEF * FPS)
TURK = os.path.join(OUT, 'loc', 'turk.jpg')
WARM = (1.0, 0.95, 0.84)


def F(sz, b=False, mono=False):
    if mono:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf' % ('-Bold' if b else ''), sz)
    return ImageFont.truetype(h.FONTB if b else h.FONT, sz)


def cover(a, w, hh):
    im = Image.fromarray(a) if isinstance(a, np.ndarray) else a
    s = max(w / im.width, hh / im.height)
    im = im.resize((int(im.width * s + 0.999), int(im.height * s + 0.999)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - hh) // 2
    return np.asarray(im.crop((l, t, l + w, t + hh)))


def ct_of(s8, t, k=0):
    w0, w1 = C.USABLE[SHOT[s8]]['win'][k]
    return w0 + (t % (w1 - w0))


def grey(s8, t, k=0):
    """grey float 240x320 frame of pool shot s8 as seen at song time t"""
    return C.clip_at(SHOT[s8], ct_of(s8, t, k))


def arch(s8, t, w=W, hh=H, tint=WARM, k=0, gain=1.0):
    g = np.clip(grey(s8, t, k) * gain, 0, 1)
    rgb = (np.stack([g * tint[0], g * tint[1], g * tint[2]], -1) * 255).astype(np.uint8)
    return cover(rgb, w, hh)


def f32(a):
    return np.asarray(a, np.float32) / 255.0


def u8(a):
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)


def vign(img, k=0.55):
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    r = np.hypot((xx - img.shape[1] / 2) / (img.shape[1] / 2), (yy - img.shape[0] / 2) / (img.shape[0] / 2))
    return img * (1 - k * np.clip(r - 0.35, 0, 1))[..., None]


def grain(a, seed, amt=0.03):
    r = np.random.default_rng(seed)
    return a + r.normal(0, amt, a.shape[:2])[..., None]


def line_at(t):
    best = None
    for n, l in enumerate(LINES):
        if l['t0'] <= t + 1e-6: best = n
    return best


def rms_mean(t0, t1):
    a = h.audio(FILM); hs = a['hop'] / a['sr']
    return float(a['rms'][int(t0 / hs):max(int(t0 / hs) + 1, int(t1 / hs))].mean())


def mel_bands(nb=6):
    a = h.audio(FILM)
    import librosa
    M = librosa.feature.melspectrogram(y=a['y'], sr=a['sr'], hop_length=a['hop'], n_mels=nb, fmax=8000)
    M = np.log1p(M / M.mean())
    return M / (M.max(axis=1, keepdims=True) + 1e-9), a['hop'] / a['sr']


def turk():
    return np.asarray(Image.open(TURK).convert('RGB'))


# =====================================================================================
# 1. OUL:la-machine-a-tuer-le-temps -- fixed shot pool, two edits, one frozen manifest
# =====================================================================================
POOL_ORDER = sorted(SHOT)


def pool_hash():
    s = json.dumps({k: C.USABLE[SHOT[k]]['win'] for k in POOL_ORDER}, sort_keys=True)
    return hashlib.sha256(s.encode()).hexdigest()[:10]


def edit_cuts():
    """Cut points = measured line onsets of the last three lines before t_def + t_def itself."""
    ons = [l['t0'] for l in LINES if 55 < l['t0'] <= T_DEF]
    return ons[-3:]


def cell_OUL_la_machine(c):
    cuts = edit_cuts()                       # [60.08, 62.67, 64.67]
    # identical last shot, identical source frame: hand on jacks (9d994bbe, 2nd window)
    last = ('9d994bbe', 1)
    # source in-points: each shot enters at its own frame of maximum measured motion
    def inpt(s8, k):
        mot = C.clip_motion(SHOT[s8]); w0, w1 = C.USABLE[SHOT[s8]]['win'][k]
        i0, i1 = int(w0 * C.CLIP_FPS), int(w1 * C.CLIP_FPS) - 1
        return (i0 + int(np.argmax(mot[i0:i1]))) / C.CLIP_FPS
    edA = [('302f6306', 0), ('fb98eb71', 0), last]     # network -> wiring -> hand: upkeep
    edB = [('4774c7f6', 0), ('9d994bbe', 0), last]     # ledger keys -> clock -> hand: the fix is in
    out = np.zeros((H, W, 3), np.float32) + 0.02
    tw, th = 152, 114
    for r, ed in enumerate((edA, edB)):
        for j, (s8, k) in enumerate(ed):
            g = C.clip_at(SHOT[s8], inpt(s8, k) + (T_DEF - cuts[j]) * (j == 2))
            im = np.asarray(Image.fromarray(u8(g)).resize((tw, th), Image.LANCZOS), np.float32) / 255
            x = 12 + j * (tw + 6); y = 16 + r * (th + 22)
            out[y:y + th, x:x + tw] = im[..., None]           # grey preserved: no grade, no crop
            # sprocket marks
            for sx in range(x + 4, x + tw, 14):
                out[y - 7:y - 3, sx:sx + 7] = 0.22; out[y + th + 3:y + th + 7, sx:sx + 7] = 0.22
    im = Image.fromarray(u8(out)); d = ImageDraw.Draw(im)
    d.text((12, 258), f'pool {pool_hash()} · cuts {cuts[0]:.2f}/{cuts[1]:.2f}/{cuts[2]:.2f} s · same last frame',
           font=F(9), fill=(150, 145, 135))
    return np.asarray(im)


# =====================================================================================
# 2. IOW:S015 Musicolour -- lights that habituate to repeated bands
# =====================================================================================
def musicolour_state(t, tau=6.0):
    M, hs = mel_bands(6)
    n = int(t / hs); hab = np.zeros(6); outA = None
    a = math.exp(-hs / tau)
    for i in range(n + 1):
        e = M[:, i]
        hab = a * hab + (1 - a) * e
    e = M[:, n]
    adapt = np.clip(e / (hab * 1.6 + 0.05) - 0.55, 0, 0.85)    # capped output
    fixed = np.clip(e, 0, 0.85)
    return adapt, fixed, hab, e


def cell_IOW_S015(c):
    adapt, fixed, hab, e = musicolour_state(c['t'])
    base = f32(arch('0ad9d726', c['t'], gain=1.0)) * 0.22
    cols = np.array([[1, .25, .12], [1, .6, .1], [.9, .9, .3], [.2, .9, .5], [.2, .5, 1], [.7, .3, 1]], np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    light = np.zeros((H, W, 3), np.float32)
    for b in range(6):
        cx = 50 + b * 76; cy = 130 + 50 * math.sin(b * 1.7)
        g = np.exp(-(((xx - cx) / 70) ** 2 + ((yy - cy) / 95) ** 2))
        light += g[..., None] * cols[b] * adapt[b] * 2.2
        # habituated band: a cold rim where its lamp has gone quiet
        if adapt[b] < 0.05:
            ring = np.exp(-((np.hypot((xx - cx) / 70, (yy - cy) / 95) - 0.55) / 0.04) ** 2)
            light += ring[..., None] * cols[b] * 0.18
    lum = f32(arch('0ad9d726', c['t'])).mean(-1, keepdims=True)
    img = base + light * (0.25 + lum) + light * 0.08
    img = vign(img, 0.5)
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    for b in range(6):                       # fixed-mapping ghost, the comparison, as tiny lamps
        x = 12 + b * 11
        d.ellipse([x, 252, x + 7, 259], fill=tuple(int(255 * v * (0.2 + fixed[b])) for v in cols[b]))
    d.text((84, 250), 'fixed map', font=F(8), fill=(140, 135, 125))
    musicolour_state.last = dict(adapt=adapt.round(3).tolist(), fixed=fixed.round(3).tolist())
    return np.asarray(im)


# =====================================================================================
# 3. PAE:050 LoC historical print stage -- sourced engraving, invented motion marked
# =====================================================================================
def cell_PAE_050(c):
    P = turk()                                           # 640x328
    # fig 66: closed cabinet with the Turk (x 12..100, y 5..100); fig 71: operator inside (205..275, 108..190)
    f66 = P[18:102, 8:104]; f71 = P[110:192, 200:280]
    S = 2.8
    cab = np.asarray(Image.fromarray(f66).resize((int(f66.shape[1] * S), int(f66.shape[0] * S)), Image.LANCZOS), np.float32) / 255
    op = np.asarray(Image.fromarray(f71).resize((int(f71.shape[1] * S * 0.9), int(f71.shape[0] * S * 0.9)), Image.LANCZOS), np.float32) / 255
    paper = np.ones((H, W, 3), np.float32) * np.array([0.93, 0.9, 0.82])
    paper = grain(paper, 50, 0.015)
    ox, oy = 18, 22
    paper[oy:oy + cab.shape[0], ox:ox + cab.shape[1]] = np.minimum(paper[oy:oy + cab.shape[0], ox:ox + cab.shape[1]], cab)
    # door = the cabinet's lower-front panel in fig 66 (source px x 12..60, y 58..96) -> swings open
    l0 = next(l for l in LINES if l['t0'] > 64)
    op_frac = float(np.clip((c['t'] - l0['t0']) / (l0['t1'] - l0['t0']), 0, 1))   # 0.22 at t_def
    dx0, dy0, dx1, dy1 = [int(v * S) for v in (8, 40, 52, 80)]
    door = cab[dy0:dy1, dx0:dx1].copy()
    # behind the door: the operator from fig 71 (another figure of the same plate)
    hole = paper[oy + dy0:oy + dy1, ox + dx0:ox + dx1]
    oh = op[int(op.shape[0] * 0.35):int(op.shape[0] * 0.35) + hole.shape[0], 10:10 + hole.shape[1]]
    hole[:oh.shape[0], :oh.shape[1]] = oh * 0.85
    # swing: hinge on the left edge, apparent width cos(angle); angle from measured open fraction
    ang = op_frac * math.radians(150)
    wd = max(2, int(door.shape[1] * abs(math.cos(ang))))
    dsw = np.asarray(Image.fromarray(u8(door)).resize((wd, door.shape[0])), np.float32) / 255
    x0 = ox + dx0 - (wd if math.cos(ang) < 0 else 0)
    paper[oy + dy0:oy + dy1, x0:x0 + wd] = dsw * np.array([1.0, 0.9, 0.86])     # invented motion tinted
    im = Image.fromarray(u8(paper)); d = ImageDraw.Draw(im)
    red = (178, 34, 30)
    d.rectangle([x0, oy + dy0, x0 + wd, oy + dy1], outline=red, width=2)                       # invented: swing
    d.arc([ox + dx0 - 60, oy + dy0 - 8, ox + dx0 + 60, oy + dy1 + 8], 270, 270 + int(op_frac * 150), fill=red, width=1)
    d.rectangle([ox + dx0, oy + dy0, ox + dx1, oy + dy1], outline=red)                          # collaged fig 71
    # right: the plate itself, in place, unanimated, with the two source figures boxed
    Pr = np.asarray(Image.fromarray(P[0:200, 0:400]).resize((190, 95)), np.float32) / 255
    paper2 = np.asarray(im, np.float32) / 255
    paper2[24:119, 282:472] = Pr
    im = Image.fromarray(u8(paper2)); d = ImageDraw.Draw(im)
    k = 190 / 400
    d.rectangle([282 + 8 * k, 24 + 18 * k, 282 + 104 * k, 24 + 102 * k], outline=(40, 40, 40))
    d.rectangle([282 + 200 * k, 24 + 110 * k, 282 + 280 * k, 24 + 192 * k], outline=red)
    d.rectangle([282, 24, 472, 119], outline=(60, 55, 50))
    for i, s in enumerate(['source: LoC P&P 2024668075', 'LC-USZ62-53291 · engraving, n.d.',
                           'rights advisory: not retrieved', 'black = scan pixels in place',
                           'red = invented door swing + collage']):
        d.text((284, 128 + 13 * i), s, font=F(9), fill=red if i == 4 else (50, 45, 40))
    cell_PAE_050.op = op_frac
    return np.asarray(im)


# =====================================================================================
# 4. IOW:S032 AlayaRenderer -- inferred G-buffers from archive, relit; inference marked
# =====================================================================================
def cell_IOW_S032(c):
    g = ndimage.zoom(grey('0ad9d726', c['t']), 1.5, order=1)[:270, :480].astype(np.float32)
    g = cover(u8(g), W, H).astype(np.float32) / 255
    if g.ndim == 3: g = g[..., 0]
    L = ndimage.gaussian_filter(g, 14) + 0.03              # illumination estimate
    A = np.clip(g / L, 0, 2.5) / 2.5                       # albedo estimate
    hgt = ndimage.gaussian_filter(g - ndimage.gaussian_filter(g, 6), 1.2)   # height candidate
    gy, gx = np.gradient(hgt * 18)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    # new light: azimuth = beat phase, elevation from rms (measured)
    az = 2 * math.pi * c['beat_phase']; el = 0.25 + 0.9 * c['rms']
    l = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
    shade = np.clip(n @ l, 0, 1)
    rel = A[..., None] * (0.15 + 1.25 * shade[..., None]) * np.array([1.0, 0.55, 0.32])
    rel += A[..., None] * 0.35 * np.clip(n @ np.array([-l[0], -l[1], 0.4]), 0, 1)[..., None] * np.array([0.25, 0.45, 0.9])
    # held-out check: relight with the estimated original light (flat) -> error vs native
    native_recon = A * L * 2.5
    err = float(np.abs(native_recon - g).mean())
    img = rel.copy()
    # wedge (top-right triangle, ~12% area) shows the inferred normal buffer, never presented as truth
    yy, xx = np.mgrid[0:H, 0:W]
    wedge = (xx - 330) > (yy * 1.0) * 1.0
    wedge &= (xx > 330)
    nb = n * 0.5 + 0.5
    img[wedge] = nb[wedge] * 0.8
    img = vign(img, 0.4)
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    d.line([330, 0, 480, 150], fill=(240, 240, 240), width=1)
    d.text((392, 4), 'inferred normals', font=F(9), fill=(20, 20, 20))
    d.text((8, 256), f'relit: az {math.degrees(az):.0f} deg (beat phase), el {math.degrees(el):.0f} deg (rms) · recon err {err:.3f}',
           font=F(9), fill=(220, 210, 190))
    cell_IOW_S032.err = err
    return np.asarray(im)


# =====================================================================================
# 5. IOW:S098 Language-game inventory -- every speech act routed; the machine only reports
# =====================================================================================
def game(text):
    t = text.lower()
    if C.is_question(text): return 'question'
    if 'sorry' in t: return 'apology'
    if 'need to know' in t or 'have to know' in t: return 'demand'
    if t.startswith("there's a lot") or 'you have' in t or "you're" in t: return 'report'
    return 'remark'


def cell_IOW_S098(c):
    base = f32(arch('4774c7f6', c['t'], gain=1.15))
    img = base * 0.95
    # the machine's paper: a diegetic strip emerging top-right, typed by the accounting machine.
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    # typed tape (rotated slightly), ledger of all speech acts so far; questions get booked as reports
    tape = Image.new('RGB', (300, 74), (232, 226, 208)); td = ImageDraw.Draw(tape)
    hist = [l for l in LINES if l['t0'] <= c['t'] and l['t0'] > 40]
    y = 74 - 13 * len(hist[-5:]) - 2
    fm = F(9, mono=True)
    for l in hist[-5:]:
        gname = game(l['text'])
        txt = l['text'].split('(')[0].strip().upper()
        booked = txt.replace('?', '.') if gname == 'question' else txt
        amt = rms_mean(l['t0'], l['t1'])
        td.text((4, y), f"{booked[:34]:<34}{amt:5.2f}", font=fm, fill=(40, 30, 30) if gname != 'question' else (150, 20, 20))
        y += 13
    tape = tape.rotate(-4, expand=True, fillcolor=(0, 0, 0))
    mask = Image.fromarray(((np.asarray(tape).sum(-1) > 0) * 255).astype(np.uint8))
    im.paste(tape, (170, -6), mask)
    cell_IOW_S098.games = [(l['text'][:30], game(l['text'])) for l in hist]
    return np.asarray(im)


# =====================================================================================
# 6. ALL:073 A Walk Through H -- passage through maps whose purposes differ
# =====================================================================================
OMAHA = (176, 110)   # on the 480x270 cover of 302f6306 (checked by eye on the sheet)


def cell_ALL_073(c):
    mp = f32(arch('302f6306', 3.0, tint=(0.95, 0.93, 0.85)))      # the documentary map, fixed frame
    # route: from Omaha east along the drawn network line; each lyric line moves the narrator
    # by a distance proportional to its measured rms; questions cannot advance (unresolved link)
    head = np.array(OMAHA, float); trail = [head.copy()]
    dirs = [(1, -0.12), (1, 0.05), (1, -0.25), (0.6, 0.6)]
    stall = []
    for n, l in enumerate(LINES):
        if l['t0'] > c['t']: break
        if C.is_question(l['text']):
            stall.append(head.copy()); continue
        dv = np.array(dirs[n % 4]); dv /= np.linalg.norm(dv)
        head = head + dv * 90 * rms_mean(l['t0'], l['t1'])
        trail.append(head.copy())
    # camera: zoom 1.9 centred between Omaha and head
    cen = (np.array(OMAHA) + head) / 2; z = 1.7
    x0 = int(np.clip(cen[0] - W / z / 2, 0, W - W / z)); y0 = int(np.clip(cen[1] - H / z / 2, 0, H - H / z))
    crop = mp[y0:y0 + int(H / z), x0:x0 + int(W / z)]
    img = np.asarray(Image.fromarray(u8(crop)).resize((W, H), Image.LANCZOS), np.float32) / 255
    T = lambda p: ((p[0] - x0) * z, (p[1] - y0) * z)
    # the arriving map: the relay bank as a map of jacks, entered through an iris at the last stall
    sp = T(stall[-1]) if stall else T(head)
    r = 70
    yy, xx = np.mgrid[0:H, 0:W]
    iris = np.hypot(xx - sp[0], yy - sp[1]) < r
    jacks = f32(arch('0ad9d726', c['t'], tint=(0.85, 0.9, 1.0)))
    img[iris] = jacks[iris]
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    pts = [T(p) for p in trail]
    for a, b in zip(pts[:-1], pts[1:]):
        steps = int(np.hypot(b[0] - a[0], b[1] - a[1]) / 6) + 1
        for k in range(steps):
            q = (a[0] + (b[0] - a[0]) * k / steps, a[1] + (b[1] - a[1]) * k / steps)
            d.ellipse([q[0] - 1.6, q[1] - 1.6, q[0] + 1.6, q[1] + 1.6], fill=(170, 25, 20))
    for s in stall:
        q = T(s); d.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], outline=(170, 25, 20), width=2)
    d.ellipse([sp[0] - r, sp[1] - r, sp[0] + r, sp[1] + r], outline=(20, 20, 20), width=3)
    q = T(OMAHA); d.text((q[0] - 18, q[1] + 6), 'Omaha', font=F(10, True), fill=(30, 25, 20))
    cell_ALL_073.n = (len(trail), len(stall))
    return np.asarray(im)


# =====================================================================================
# 7. IOW:S100 Bense -- a computed aesthetic measure ranks; judgment disagrees, kept visible
# =====================================================================================
def bense_M(g):
    q = np.clip((g * 15.99).astype(int), 0, 15)
    p = np.bincount(q.ravel(), minlength=16) / q.size
    Hs = -(p[p > 0] * np.log2(p[p > 0])).sum()
    R = 1 - Hs / 4.0                                       # redundancy = order
    gy, gx = np.gradient(g); Cx = np.abs(gx).mean() + np.abs(gy).mean()   # complexity
    return float(R / (Cx * 10 + 1e-3)), float(Hs)


def cell_IOW_S100(c):
    # candidates: every pool shot at the frame it shows at t_def, cropped at the onset-peak column
    cands = []
    for s8 in POOL_ORDER:
        g = grey(s8, c['t'])
        M, Hs = bense_M(g)
        mot = C.clip_motion(SHOT[s8])[int(ct_of(s8, c['t']) * C.CLIP_FPS)]
        cands.append(dict(s8=s8, g=g, M=M, Hs=Hs, mot=float(mot)))
    cands.sort(key=lambda d: -d['M'])
    critic = max(cands, key=lambda d: d['mot'])             # judgment: the frame where a hand acts
    img = np.zeros((H, W, 3), np.float32) + 0.03
    big = cands[0]
    img[4:266, 4:354] = cover(u8(big['g']), 350, 262)[..., None] / 255 * np.array(WARM)
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    for i, cd in enumerate(cands[1:]):
        x = 360 + (i % 2) * 59; y = 4 + (i // 2) * 66
        th = np.asarray(Image.fromarray(u8(cd['g'])).resize((56, 42)).convert('RGB'))
        sc = 0.35 + 0.65 * cd['M'] / big['M']                # rejected outputs dimmed by their score
        im.paste(Image.fromarray(u8(th / 255 * sc)), (x, y))
        d.text((x, y + 43), f"M {cd['M']:.2f}", font=F(8), fill=(150, 145, 135))
        if cd is critic: d.rectangle([x - 2, y - 2, x + 57, y + 43], outline=(240, 170, 60), width=2)
    if big is critic: d.rectangle([4, 4, 354, 266], outline=(240, 170, 60), width=2)
    d.text((10, 252), f"metric's pick M={big['M']:.2f} (R/C)", font=F(9), fill=(230, 220, 200))
    cell_IOW_S100.r = dict(pick=big['s8'], critic=critic['s8'], Ms={d_['s8']: round(d_['M'], 3) for d_ in cands})
    return np.asarray(im)


# =====================================================================================
# 8. ALL:080 Life in a Day -- one bounded interval, unequal windows, who could not record
# =====================================================================================
def onset_peaks(t0, t1, n):
    a = h.audio(FILM); hs = a['hop'] / a['sr']; o = a['onset']
    i0, i1 = int(t0 / hs), int(t1 / hs)
    pk = [i for i in range(i0 + 1, i1 - 1) if o[i] > o[i - 1] and o[i] >= o[i + 1] and o[i] > 0.25]
    pk = sorted(pk, key=lambda i: -o[i])[:n]
    return sorted(i * hs for i in pk)


def cell_ALL_080(c):
    q = next(l for l in LINES if 'where is responsibility' in l['text'])     # the shared prompt, 42.92 s
    starts = onset_peaks(q['t0'], c['t'], len(POOL_ORDER))
    img = np.zeros((H, W, 3), np.float32) + 0.015
    sw = 50; gap = (W - 9 * sw) / 10
    info = []
    for i in range(9):
        x = int(gap + i * (sw + gap))
        if i == 8:   # the ninth invitee: the operator inside the machine has no camera at all
            img[20:250, x:x + sw] = 0.0
            info.append(('operator', None, None)); continue
        s8 = POOL_ORDER[i]; w0, w1 = C.USABLE[SHOT[s8]]['win'][0]
        st = starts[i] if i < len(starts) else None
        live = st is not None and st <= c['t'] <= st + (w1 - w0)
        if live:
            g = C.clip_at(SHOT[s8], w0 + c['t'] - st)
            col = cover(u8(g), sw * 3, 230)[:, sw:2 * sw]
            img[20:250, x:x + sw] = col[..., None] / 255 * np.array(WARM)
        info.append((s8, st, live))
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    for i, (s8, st, live) in enumerate(info):
        x = int(gap + i * (sw + gap))
        if not live:
            d.rectangle([x, 20, x + sw, 250], outline=(70, 66, 60))
        # coverage bar: this contributor's recorded span inside the shared interval 42.9 -> t_def
        span = (c['t'] - q['t0'])
        if st is not None:
            w0, w1 = C.USABLE[SHOT[s8]]['win'][0]
            a_ = (st - q['t0']) / span; b_ = min(1, (st + w1 - w0 - q['t0']) / span)
            d.rectangle([x, 256 - 1, x + sw, 260], fill=(40, 38, 34))
            d.rectangle([x + sw * a_, 255, x + sw * b_, 260], fill=(230, 180, 90))
        else:
            d.rectangle([x, 255, x + sw, 260], outline=(90, 40, 35))
    d.text((gap, 4), f'shared interval {q["t0"]:.1f} s ("where is responsibility?") -> {c["t"]:.1f} s', font=F(9), fill=(170, 160, 140))
    cell_ALL_080.info = info
    return np.asarray(im)


# =====================================================================================
# 9. IOW:S063 Reframing the House of Dust -- the 1967 score re-instantiated on this site
# =====================================================================================
# Abridged word lists after Knowles/Tenney's program (recalled; uncertain, not a copy of the score)
MATERIALS = ['dust', 'paper', 'glass', 'tin', 'leaves', 'steel', 'broken dishes', 'brick']
PLACES = ['in a deserted factory', 'underwater', 'inside a mountain', 'among other houses', 'by a river']
LIGHTS = ['using electricity', 'using natural light', 'using candles', 'using all available lighting']
PEOPLE = ['inhabited by people who sleep very little', 'inhabited by friends and enemies',
          'inhabited by people from many walks of life', 'inhabited by fishermen and families']


def house_of_dust_quatrain(c):
    m = MATERIALS[int(c['rms'] * 7.99)]
    p = PLACES[c['section'] % len(PLACES)]
    li = LIGHTS[int(c['onset'] * 3.99)]
    pe = PEOPLE[c['beat_index'] % len(PEOPLE)]
    return m, p, li, pe


def cell_IOW_S063(c):
    m, p, li, pe = house_of_dust_quatrain(c)
    site = {'in a deserted factory': ('fb98eb71', None), 'underwater': (None, 'water draining down a sink'),
            'inside a mountain': ('0ad9d726', None), 'among other houses': ('51f9f132', None),
            'by a river': (None, 'water draining down a sink')}[p]
    base = f32(arch(site[0], c['t'])) if site[0] else f32(h.plate(FILM, 3, 0.5, query=site[1]))
    base *= 0.55
    # the house: gable silhouette; built of the chosen material
    hm = Image.new('L', (W, H), 0); hd = ImageDraw.Draw(hm)
    hd.polygon([(150, 130), (240, 60), (330, 130)], fill=255); hd.rectangle([165, 130, 315, 240], fill=255)
    win_ = Image.new('L', (W, H), 0); wd = ImageDraw.Draw(win_)
    wd.rectangle([190, 150, 230, 195], fill=255); wd.rectangle([255, 150, 295, 195], fill=255)
    hmask = np.asarray(hm, np.float32) / 255; wmask = np.asarray(win_, np.float32) / 255
    r = np.random.default_rng(1967)
    if m == 'dust':
        dust = np.zeros((H, W), np.float32)
        pts = r.random((9000, 2)) * [W, H]
        for x, y in pts.astype(int):
            if hmask[y, x] > 0 and wmask[y, x] == 0 or r.random() < 0.02: dust[y, x] += r.uniform(.4, 1)
        dust = ndimage.gaussian_filter(dust, 0.7) * 3
        mat = dust[..., None] * np.array([0.95, 0.85, 0.65])
        house = mat
    elif m in ('glass',):
        edge = np.abs(ndimage.sobel(hmask)) > 0
        house = (hmask * 0.12)[..., None] + edge[..., None] * 0.9
    elif m in ('tin', 'steel'):
        yy, xx = np.mgrid[0:H, 0:W]
        house = (hmask * (0.35 + 0.35 * np.sin(xx / 7.0) ** 2))[..., None] * np.array([0.8, 0.85, 0.9])
    elif m == 'leaves':
        lv = (r.random((H, W)) > 0.6) * hmask
        house = ndimage.gaussian_filter(lv.astype(np.float32), 1.0)[..., None] * np.array([0.3, 0.7, 0.2]) * 1.5
    elif m == 'brick':
        yy, xx = np.mgrid[0:H, 0:W]
        mortar = ((yy % 10) < 1) | (((xx + (yy // 10 % 2) * 10) % 20) < 1)
        house = (hmask * ~mortar)[..., None] * np.array([0.6, 0.25, 0.15])
    else:  # paper / broken dishes
        house = hmask[..., None] * np.array([0.9, 0.88, 0.8]) * 0.8
    img = base * (1 - hmask[..., None] * 0.6) + house
    # light: electricity -> a hard electric bulb glow from above; natural -> soft sky; candles -> low warm
    yy, xx = np.mgrid[0:H, 0:W]
    if 'electricity' in li:
        img += np.exp(-((xx - 240) ** 2 + (yy - 40) ** 2) / 2500)[..., None] * np.array([0.9, 0.95, 1.0]) * 0.6
    elif 'candles' in li:
        img *= 0.7; img += np.exp(-((xx - 240) ** 2 + (yy - 230) ** 2) / 1800)[..., None] * np.array([1, .6, .2]) * 0.7
    else:
        img += (1 - yy / H)[..., None] * np.array([0.2, 0.22, 0.28])
    # inhabitants: the film's site rule admits hands only -> the windows show the archive's hands
    hands = f32(arch('b0d2b96c', c['t'], w=120, hh=90))
    for x0 in (190, 255):
        sub = cover(u8(hands), 40, 45).astype(np.float32) / 255
        img[150:195, x0:x0 + 40] = sub * 0.95
    img = vign(img, 0.4)
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    q = [f'A HOUSE OF {m.upper()}', p.upper(), li.upper(), pe.upper()]
    for i, s in enumerate(q):
        d.text((10, 214 + 12 * i), s, font=F(9, mono=True), fill=(225, 215, 190))
    cell_IOW_S063.q = q
    return np.asarray(im)


# =====================================================================================
# 10. IOW:S027 The Elastic Charles -- micons: linked, revisable, deletions kept
# =====================================================================================
def cell_IOW_S027(c):
    img = f32(arch('6b8a18e6', c['t'], gain=1.05)) * 0.9
    # links authored by lines: each question line authored a link from this shot to another pool shot
    qs = [l for l in LINES if C.is_question(l['text']) and l['t0'] <= c['t']]
    targets = ['51f9f132', '302f6306', 'fb98eb71']
    anchors = [(110, 70), (250, 48), (380, 92)]
    deleted = {1}   # link authored at 54.04 s was superseded by the t_def question (stale anchor: map has no hands)
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    for k, (l, tg, an) in enumerate(zip(qs, targets, anchors)):
        mx, my = an[0] - 36, an[1] + 40 + (k % 2) * 30
        d.line([an, (an[0], my - 2)], fill=(250, 230, 180), width=1)
        d.ellipse([an[0] - 3, an[1] - 3, an[0] + 3, an[1] + 3], outline=(250, 230, 180), width=2)
        if k in deleted:
            for xx in range(mx, mx + 72, 6): d.line([xx, my, xx + 3, my], fill=(200, 80, 60))
            for xx in range(mx, mx + 72, 6): d.line([xx, my + 54, xx + 3, my + 54], fill=(200, 80, 60))
            for yy in range(my, my + 54, 6): d.line([mx, yy, mx, yy + 3], fill=(200, 80, 60)); d.line([mx + 72, yy, mx + 72, yy + 3], fill=(200, 80, 60))
            d.text((mx + 4, my + 56), f'deleted {l["t0"]:.1f}s', font=F(8), fill=(220, 120, 100))
            continue
        # a micon: three successive frames of the target overlapped = a moving icon
        fr = [arch(tg, c['t'] + dt, w=72, hh=54).astype(np.float32) for dt in (0, 0.25, 0.5)]
        mic = (fr[0] * 0.5 + fr[1] * 0.3 + fr[2] * 0.2)
        im.paste(Image.fromarray(mic.astype(np.uint8)), (mx, my))
        d.rectangle([mx - 1, my - 1, mx + 72, my + 54], outline=(250, 230, 180))
        d.text((mx + 2, my + 56), f'link {l["t0"]:.1f}s', font=F(8), fill=(240, 220, 170))
    return np.asarray(im)


# =====================================================================================
# 11. PAE:025 Rive -- the Turk cabinet as a state machine that remembers and refuses
# =====================================================================================
def rive_trace(t):
    states = []; q = 0; st = 'IDLE'
    for l in LINES:
        if l['t0'] > t: break
        r = rms_mean(l['t0'], l['t1'])
        if C.is_question(l['text']):
            q += 1
            st = 'OPEN' if q < 3 else 'REFUSE'      # patience 2: the third question is refused
        elif r > 0.35: st = 'LISTEN'
        else: st = 'DEFLECT'
        states.append((round(l['t0'], 2), st, q))
    return states


def cab_layer(open_frac, shake):
    """paper-cut cabinet + turbaned mannequin silhouette; returns RGBA PIL"""
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x0, y0 = 150 + shake, 120
    d.rectangle([x0, y0, x0 + 180, y0 + 100], fill=(120, 70, 40, 255))
    d.rectangle([x0 - 8, y0 - 6, x0 + 188, y0 + 4], fill=(90, 50, 30, 255))
    for lx in (x0 + 6, x0 + 166):
        d.rectangle([lx, y0 + 100, lx + 8, y0 + 125], fill=(90, 50, 30, 255))
    # mannequin
    d.ellipse([x0 + 120, y0 - 78, x0 + 150, y0 - 50], fill=(30, 22, 18, 255))
    d.ellipse([x0 + 112, y0 - 92, x0 + 158, y0 - 70], fill=(200, 190, 170, 255))
    d.polygon([(x0 + 105, y0 - 50), (x0 + 165, y0 - 50), (x0 + 172, y0 - 2), (x0 + 98, y0 - 2)], fill=(40, 30, 26, 255))
    d.line([(x0 + 100, y0 - 30), (x0 + 60, y0 - 10)], fill=(40, 30, 26, 255), width=9)
    # door: hinged on the left, width shrinks with open_frac
    dw = int(80 * (1 - open_frac))
    d.rectangle([x0 + 10, y0 + 10, x0 + 90, y0 + 90], fill=(15, 10, 8, 255))
    if dw > 0:
        d.rectangle([x0 + 10, y0 + 10, x0 + 10 + dw, y0 + 90], fill=(160, 95, 55, 255), outline=(60, 35, 20, 255), width=2)
        d.ellipse([x0 + 4 + dw, y0 + 46, x0 + 10 + dw, y0 + 52], fill=(220, 180, 90, 255))
    return L, (x0 + 10 + dw, y0 + 10, x0 + 90, y0 + 90)


def cell_PAE_025(c):
    tr = rive_trace(c['t'])
    st = tr[-1][1]
    # REFUSE: door got 35% open, then the state machine clamps it; it shudders on the beat phase
    of = 0.35 * (1 - c['beat_phase']) if st == 'REFUSE' else (1.0 if st == 'OPEN' else 0.0)
    bg = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    bg += np.array([0.10, 0.08, 0.07]) + 0.12 * np.exp(-((xx - 240) ** 2 + (yy - 150) ** 2) / 30000)[..., None]
    im = Image.fromarray(u8(bg)).convert('RGBA')
    # onion skin: the event trace -- earlier states as ghosts, offset left, fading
    for k, (t0, s, q) in enumerate(tr[-5:-1]):
        o = 1.0 if s == 'OPEN' else 0.0
        g, _ = cab_layer(o, -(4 - k) * 26)
        a = np.asarray(g).copy(); a[..., 3] = (a[..., 3] * (0.08 + 0.05 * k)).astype(np.uint8)
        im.alpha_composite(Image.fromarray(a))
    L, gapbox = cab_layer(of, int(3 * math.sin(c['beat_phase'] * 2 * math.pi)))
    # hands inside the gap (the operator), from the archive
    hands = Image.fromarray(arch('b0d2b96c', c['t'], w=80, hh=80, gain=0.8)).convert('RGBA')
    im.alpha_composite(hands, (gapbox[0] - (80 - (gapbox[2] - gapbox[0])), gapbox[1]))
    im.alpha_composite(L)
    d = ImageDraw.Draw(im)
    # hit area of the trigger input (door) -- thin dashed
    bx = (160, 130, 240, 210)
    for x in range(bx[0], bx[2], 8): d.line([x, bx[1] - 4, x + 4, bx[1] - 4], fill=(240, 200, 90, 255))
    trace = ' > '.join(s[:3] for _, s, _ in tr[-6:])
    d.text((10, 254), f'{trace}   q={tr[-1][2]}', font=F(9, mono=True), fill=(220, 200, 150, 255))
    cell_PAE_025.tr = tr
    return np.asarray(im.convert('RGB'))


# =====================================================================================
# 12. IOW:S211 Dewey -- each question an intervention; closed only on evidence
# =====================================================================================
def dewey_tests(t):
    X, P = TR['x'], TR['pos']
    qs = [k for k in TR['kicks'] if len(k['units']) == 4 and k['t'] <= t]
    res = []
    for n, k in enumerate(qs):
        f0 = k['frame']; f1 = qs[n + 1]['frame'] if n + 1 < len(qs) else int(t * FPS)
        changed = bool((P[f1] != P[f0]).any())
        calm = bool(np.all(np.abs(X[max(f0, f1 - 12):f1 + 1]) < HS.BOUND))
        res.append(dict(t=k['t'], changed_situation=changed, absorbed=calm, line=k['line'][:40]))
    return res


def cell_IOW_S211(c):
    X = TR['x'][FD]; tests = dewey_tests(c['t'])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + np.array([0.05, 0.06, 0.06])
    # four troughs seen from above: dark water with caustic shimmer driven by unit velocity
    cx = [70, 180, 300, 410]
    for i in range(4):
        m = (np.abs(xx - cx[i]) < 48) & (yy > 40) & (yy < 230)
        v = TR['v'][FD, i]
        caus = 0.5 + 0.5 * np.sin((yy * 0.25 + np.sin(xx * 0.18 + i) * 3) + v * 6)
        img[m] = (np.array([0.10, 0.18, 0.20]) + 0.08 * caus[m][..., None] * np.array([0.6, 0.9, 1.0]))
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    for i in range(4):
        d.rectangle([cx[i] - 48, 40, cx[i] + 48, 230], outline=(70, 80, 80), width=2)
        d.line([cx[i] - 48 * HS.BOUND, 40, cx[i] - 48 * HS.BOUND, 230], fill=(60, 66, 66))
        d.line([cx[i] + 48 * HS.BOUND, 40, cx[i] + 48 * HS.BOUND, 230], fill=(60, 66, 66))
    # interventions: ripple rings at the needle position where each question hit
    for n, tst in enumerate(tests):
        f = int(tst['t'] * FPS) + 6
        for i in range(4):
            px = cx[i] + 48 * TR['x'][f, i]; py = 70 + n * 48
            age = c['t'] - tst['t']
            rr = 6 + 8 * min(age, 3)
            if tst['changed_situation']:   # the situation changed: sediment, permanent
                d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(190, 150, 90))
            for k in range(3):
                r2 = rr * (1 + 0.45 * k)
                if tst['absorbed'] or not tst['changed_situation']:
                    d.arc([px - r2, py - r2 * 0.5, px + r2, py + r2 * 0.5], 0, 360, fill=(140, 190, 200))
                else:
                    for a in range(0, 360, 30):
                        d.arc([px - r2, py - r2 * 0.5, px + r2, py + r2 * 0.5], a, a + 14, fill=(210, 120, 90))
    # needles now
    for i in range(4):
        px = cx[i] + 48 * X[i]
        d.line([cx[i], 236, px, 44], fill=(235, 230, 215), width=3)
    d.text((8, 248), '  '.join(f"{tt['t']:.1f}s:{'changed' if tt['changed_situation'] else 'account only'}"
                               f"{'' if tt['absorbed'] else '/open'}" for tt in tests), font=F(9), fill=(190, 185, 170))
    cell_IOW_S211.tests = tests
    return np.asarray(im)


# =====================================================================================
# 13. IOW:S214 The Body Multiple -- four practices enact the machine; coordinated, not merged
# =====================================================================================
def cell_IOW_S214(c):
    X = TR['x'][FD]
    seeds = np.array([[120 + 70 * X[0], 80], [360 + 70 * X[1], 70], [130 + 70 * X[2], 200], [360 + 70 * X[3], 205]])
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.stack([np.hypot(xx - s[0], yy - s[1]) for s in seeds], -1)
    lab = np.argmin(dist, -1)
    # practice 0: archive (relay bank footage)
    p0 = f32(arch('0ad9d726', c['t']))
    # practice 1: acoustics (mel spectrogram of the last 9 s, as a surface)
    M, hs = mel_bands(48)
    i1 = int(c['t'] / hs); i0 = i1 - int(9 / hs)
    S = M[::-1, i0:i1]
    S = np.asarray(Image.fromarray(u8(S)).resize((W, H), Image.BICUBIC), np.float32) / 255
    p1 = np.stack([S ** 0.8, S ** 1.6 * 0.8, S ** 3 * 0.5], -1)
    # practice 2: simulation (needle traces of the last 9 s)
    p2 = np.zeros((H, W, 3), np.float32) + np.array([0.02, 0.04, 0.03])
    im2 = Image.fromarray(u8(p2)); d2 = ImageDraw.Draw(im2)
    fx = np.arange(FD - 9 * FPS, FD + 1)
    for i in range(4):
        pts = [(int((f - fx[0]) / len(fx) * W), int(H / 2 + TR['x'][f, i] * 110)) for f in fx]
        d2.line(pts, fill=(150 + 25 * i, 240, 160), width=2)
    p2 = f32(np.asarray(im2.filter(ImageFilter.GaussianBlur(0.8))))
    # practice 3: the engraving (the Turk as exposed in print)
    P = turk()[105:200, 195:390]
    p3 = f32(cover(P, W, H)) * np.array([1.0, 0.95, 0.85])
    prac = [p0, p1, p2, p3]
    img = np.zeros((H, W, 3), np.float32)
    for k in range(4): img[lab == k] = prac[k][lab == k]
    # seams: where neighbours meet; agreement = both practices "active" at t_def
    active = [c['rms'] > 0.2, S[:, -5:].mean() > 0.25, bool(np.any(np.abs(X) > HS.BOUND)), True]
    edge = np.zeros((H, W), bool)
    edge[:, 1:] |= lab[:, 1:] != lab[:, :-1]; edge[1:] |= lab[1:] != lab[:-1]
    im = Image.fromarray(u8(img)); d = ImageDraw.Draw(im)
    ys, xs = np.nonzero(edge)
    for y, x in zip(ys[::9], xs[::9]):
        a, b = lab[y, max(0, x - 2)], lab[y, min(W - 1, x + 2)]
        if a == b: a, b = lab[max(0, y - 2), x], lab[min(H - 1, y + 2), x]
        if active[a] and active[b]:   # coordinated: stitched
            d.line([x - 3, y - 3, x + 3, y + 3], fill=(240, 225, 190), width=1)
        else:                          # irreducible difference: torn, dark
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(0, 0, 0))
    cell_IOW_S214.active = active
    return np.asarray(im)


# =====================================================================================
# 14. OUL:99-ways-subjective -- the same event, from inside the cabinet
# =====================================================================================
def cell_OUL_99_ways(c):
    l0 = next(l for l in LINES if l['t0'] > 64)
    op = float(np.clip((c['t'] - l0['t0']) / (l0['t1'] - l0['t0']), 0, 1))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + 0.01
    # the slit: the door's opening seen from behind it; width from the measured opening fraction
    sw = 4 + 120 * op
    sx = 330
    slit = (xx > sx) & (xx < sx + sw) & (yy > 18) & (yy < 200)
    # what can be seen through it: the outside (a lit room = the engraving's bright paper, blurred)
    outside = f32(cover(turk()[0:110, 0:110], W, H))
    outside = ndimage.gaussian_filter(outside, (5, 5, 0)) * 1.25
    flick = 0.85 + 0.3 * c['rms']                               # offscreen speech felt as light
    img[slit] = outside[slit] * flick
    # spill of slit light onto interior
    spill = np.exp(-((xx - sx - sw / 2) / (40 + sw)) ** 2) * np.exp(-((yy - 230) / 60) ** 2)
    img += spill[..., None] * np.array([0.35, 0.3, 0.22]) * flick
    # the operator's own hands at the keys, lit only by the slit (accessible from this eye pose)
    hands = f32(arch('b0d2b96c', c['t'], w=W, hh=H, gain=1.1))
    lmask = np.clip(np.exp(-((xx - sx) / 170) ** 2) * (yy > 120) * 1.4, 0, 1)
    img += hands * lmask[..., None] * 0.9
    # inner edge of door: dark plank with grain, foreground left of slit
    plank = (xx > sx - 14) & (xx <= sx) & (yy > 10) & (yy < 208)
    img[plank] = np.array([0.08, 0.05, 0.03])
    img = grain(img, 99, 0.02)
    cell_OUL_99_ways.op = op
    return u8(img)


# =====================================================================================
# 15. PAE:043 Collage graph rewriting -- machine -> sink -> drain -> the maker, one causal loop
# =====================================================================================
def cell_PAE_043(c):
    l0 = next(l for l in LINES if l['t0'] > 64)
    op = float(np.clip((c['t'] - l0['t0']) / (l0['t1'] - l0['t0']), 0, 1))
    machine = f32(arch('0ad9d726', c['t'], tint=(0.9, 0.95, 1.0)))
    sink = f32(h.plate(FILM, 3, 0.5, query='water draining down a sink'))
    hands = f32(arch('b0d2b96c', c['t'], gain=1.15))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # REPLACE(relay-bank round, sink basin): anchor = the brightest round blob in the relay frame
    g = machine.mean(-1); bl = ndimage.gaussian_filter(g, 9)
    ay, ax = np.unravel_index(np.argmax(bl[40:230, 60:420]), (190, 360)); ay += 40; ax += 60
    R1 = 70 + 50 * op                                         # grows with the measured opening
    # sink plate is re-registered so its drain (measured at ~(250,190) in plate coords) sits on the anchor
    dx, dy = 250 - ax, 190 - ay
    sk = np.roll(np.roll(sink, -int(dy * 0.6), 0), -int(dx), 1)
    m1 = np.hypot(xx - ax, yy - ay) < R1
    img = machine.copy(); img[m1] = sk[m1]
    # ENTER(drain): the drain is a door; inside it, the maker's hands
    R2 = 22 + 20 * op
    m2 = np.hypot(xx - ax, yy - ay) < R2
    hd = np.roll(np.roll(hands, int(ay - H / 2), 0), int(ax - W / 2), 1)
    img[m2] = hd[m2] * 1.1
    edge1 = np.abs(np.hypot(xx - ax, yy - ay) - R1) < 1.5
    edge2 = np.abs(np.hypot(xx - ax, yy - ay) - R2) < 1.2
    img[edge1] = img[edge1] * 0.3; img[edge2] = np.array([0.85, 0.7, 0.4])
    img = vign(img, 0.45)
    cell_PAE_043.anchor = (int(ax), int(ay), round(op, 3))
    return u8(img)


# =====================================================================================
META = {
 'OUL:la-machine-a-tuer-le-temps': dict(f=cell_OUL_la_machine,
   says='Freeze one shot pool; only order/timing change, so identical raw images yield a different cause or motive.',
   mos="Pool frozen = the film's 8 hands-only archive windows (hash shown). Two edits cut on the measured onsets 60.08/62.67/64.67 s; both END on the identical frame (hand on jacks at t_def). Row 1 network->wiring->hand reads as upkeep; row 2 accounting keys->clock dial->hand reads as a fix being put in. Pixels ungraded, uncropped.",
   inputs='cues line onsets; common.clip_motion (in-points = max motion); USABLE windows', strength=2,
   why='The mechanism is real (same last frame, different meaning, nothing graded) and suits a film whose question is who acted. A still shows the edit only as two filmstrips; it needs playback to land.'),
 'IOW:S015': dict(f=cell_IOW_S015,
   says='A sound-to-light instrument whose mapping habituates: repeated input stops lighting it, novelty does.',
   mos='Six coloured light pools on the archival relay bank, one per mel band of the master. Each band habituates (leaky integral, tau 6 s); output = energy/habituation, capped 0.85. At t_def the voice bands, worn out by 25 s of questioning, have gone cold rims; only novel bands still light. Small lamps bottom-left = fixed mapping.',
   inputs='librosa mel (6 bands) of master over 0-65.6 s; habituation state; relay frame 0ad9d726', strength=3,
   why="Habituation is the accountability sink in light: the machine literally stops responding to the repeated question. Measured, and it would look different under any other rule. The comparison lamps are tiny."),
 'PAE:050': dict(f=cell_PAE_050,
   says='Animate public historical prints from their visible material, marking invented motion apart from sourced pixels, with item provenance.',
   mos='The LoC engraving that exposed the Mechanical Turk (fig. 66, closed cabinet) is staged: its front door swings open by the measured fraction of the line "Who is responsible..." (0.22 at t_def). Behind it sits the hidden operator, collaged from fig. 71 of the same plate. Red = invented motion/collage; black = scan pixels in place; the plate is shown unanimated with item number and rights state.',
   inputs='LoC P&P 2024668075 scan; cue 64.67-68.92 s open fraction', strength=3,
   why="Found the real 19th-c. print of the Turk's deception, so this is the BIBLE's Mechanical Turk reveal performed by the archive itself. The provenance panel takes ~25% of the frame, over the text limit."),
 'IOW:S032': dict(f=cell_IOW_S032,
   says='Recover candidate material/geometry buffers from video and reuse them to re-render; inferred maps never called measured truth.',
   mos='The relay-bank archive frame is inverted into albedo (I / blurred illumination) and a shape-from-shading normal candidate, then relit by a new key light: azimuth = beat phase, elevation = rms. A corner wedge shows the inferred normal buffer, flagged as inferred; reconstruction error vs native is printed.',
   inputs='frame 0ad9d726 at t_def; beat_phase 0.x; rms', strength=2,
   why='A real inverse-then-forward pass: the 1950s relays get relit by the song. Relighting archive is a strong film tool; the normals are crude (high-pass), so the relight reads partly as embossing.'),
 'IOW:S098': dict(f=cell_IOW_S098,
   says='Each speech act (report, request, question...) is a distinct language game with its own operation; a report must not execute.',
   mos='Every line since 40 s is classified by game (question / apology / demand / report). The archival accounting machine only plays one game: it books everything as a report. Its own paper tape types each line with an rms amount, and questions have their "?" replaced by "." (red). The question is entered in the ledger, not answered.',
   inputs='cues lines 40-65.6 s; rule classifier; rms per line; frame 4774c7f6', strength=2,
   why='The category error (a question routed into the report game) is exactly the sink, and the tape is diegetic. The tape is still mostly text.'),
 'ALL:073': dict(f=cell_ALL_073,
   says='A narrated journey through maps of differing purpose and reliability; each transition has a stated relation, route constraints steer the camera.',
   mos='Starting at Omaha on the archive network map, each lyric line moves the route east by its measured rms. Questions are unresolved links that cannot be travelled (red rings). At the last stall the camera irises through into the next map, the relay bank read as a map of jacks: the passage from geography to switching.',
   inputs='line rms; question classifier; map frame 302f6306; relay frame', strength=2,
   why='The rule that questions stall the route is good (the passage never reaches anyone). The Omaha position is estimated by eye on an unlabelled 1950s map.'),
 'IOW:S100': dict(f=cell_IOW_S100,
   says='Compute formal aesthetic measures and compare them with judgment; no proxy becomes truth; rejected outputs kept.',
   mos="All 8 pool frames at t_def are scored by a Bense/Birkhoff measure M = redundancy/complexity (16-level entropy, gradient). The metric's winner fills the frame; the rejects stay on screen, dimmed by score. An amber frame marks the critic's pick (the frame with the most measured hand motion), and it disagrees.",
   inputs='grey frames at t_def; histogram entropy; gradient; clip_motion', strength=1,
   why='The disagreement is real, but the image is a contact sheet. It suits this film only as a joke: the metric always prefers the frame with no person in it.'),
 'ALL:080': dict(f=cell_ALL_080,
   says='One bounded day seen through contributors self-chosen windows, showing who could record, who could not, and what the prompt failed to contain.',
   mos='The shared prompt is "where is responsibility?" (42.92 s). Each of the 8 pool shots answers at a measured onset peak after it and records for its own window length. At t_def only contributors whose window still covers 65.6 s show footage; expired ones are black frames, and coverage bars show the spans. A ninth slot, the operator inside the machine, has no camera at all.',
   inputs='onset peaks 42.9-65.6 s; USABLE window lengths', strength=2,
   why='The coverage gap is measured and points at the absent operator, so the shape of the hole says something. Slits are a sober image.'),
 'IOW:S063': dict(f=cell_IOW_S063,
   says="Re-instantiate a historical event score (Knowles' House of Dust) on a new site, documenting where the site forces new interpretation.",
   mos='A House of Dust quatrain is drawn by measured values at t_def (material = rms, place = section, light = onset, inhabitants = beat index) and realised: the house is built of that material on the archive site that matches the place clause. Site constraint: the film admits hands only, so the inhabitants are the archive hands in its windows.',
   inputs='rms, onset, section, beat_index at t_def; site plate; hands clip b0d2b96c', strength=2,
   why='The score works as a generator; the "inhabited by" clause bending to the hands-only rule is the instructive bit. Word lists are recalled, not copied (marked as uncertain).'),
 'IOW:S027': dict(f=cell_IOW_S027,
   says='A documentary whose links (micons) are revisable contributions; deleted links stay auditable.',
   mos='On the archival cord board, each question line authored a link from a jack (anchor) to another pool shot, shown as a moving-icon micon (3 superimposed successive frames). The 54.0 s link was deleted when the t_def question superseded it, and it stays as a dashed empty box. Cords become hyperlinks.',
   inputs='question line onsets; frames of target shots at t_def +0/0.25/0.5 s', strength=2,
   why="The cord-board/hyperlink rhyme is strong, and the deleted link is the film's missing answer kept on record. Micons are tiny at 480 px."),
 'PAE:025': dict(f=cell_PAE_025,
   says='Animation as a responsive state machine: inputs, memory of world state, meaningful refusal.',
   mos='The Turk cabinet as a paper rig driven by the lyric: trigger = question line, number = line rms, memory = question count. Q1 and Q2 OPEN the door. Q3 at 64.67 s exceeds patience, so the state is REFUSE: the door clamps at 35% open, shudders on the beat phase, and the operator\'s archival hands are glimpsed in the gap. Onion-skin ghosts = deterministic event trace.',
   inputs='cues; is_question; rms per line; beat_phase', strength=2,
   why='Refusal is the film\'s answer, staged as a state. The paper rig is plain; it needs Rive-grade puppetry to sing.'),
 'IOW:S211': dict(f=cell_IOW_S211,
   says='Inquiry must transform an indeterminate situation by interventions; it closes only on evidence or declared inconclusiveness.',
   mos="Each of the 3 questions is an intervention on the film's real homeostat sim. Test = did any uniselector change (situation changed) and did needles end inside bounds (absorbed)? Ripples mark each question at the needle where it hit. A gold sediment dot = the situation changed; a dashed red ring = still open. Needles show the sim state at t_def.",
   inputs='homeostat.simulate("auto") x, v, pos; kicks; BOUND', strength=2,
   why="Measured: the questions change the machine's wiring but the account stays the same (the sink). Reading this needs the caption; the troughs are a good physical image."),
 'IOW:S214': dict(f=cell_IOW_S214,
   says='Different practices enact different versions of one object; coordinate them rather than force a single canonical record.',
   mos='The machine enacted by four practices in one frame: archive footage, acoustics (mel spectrogram of the last 9 s), simulation (needle traces) and the 19th-c. engraving. Regions are a Voronoi seeded at the four needle positions, so the sim decides how much frame each practice gets. Seams are stitched where both practices are active at t_def and torn where not.',
   inputs='needles x at t_def; mel spectrogram; rms; homeostat bound; LoC scan', strength=2,
   why='No single ontology wins, and the territory moves with the needles. Visually busy; the stitched/torn seams are small.'),
 'OUL:99-ways-subjective': dict(f=cell_OUL_99_ways,
   says="Same event sequence, restricted to one character's information: hands, gaze direction and offscreen speech carry it.",
   mos="The reveal (cabinet door opens at 64.67 s) is shown from the hidden operator's eye pose inside. We see only the slit of light (width = measured opening fraction), what lies beyond it blurred, and his own archival hands at the keys lit by the slit. The question is offscreen speech, felt as slit light pulsing with rms.",
   inputs='cue 64.67-68.92 s opening fraction; rms; hands clip b0d2b96c', strength=3,
   why="Inverts the BIBLE's Turk reveal: the accountable person is the one who cannot see who asks. Restricted information carries the film's point."),
 'PAE:043': dict(f=cell_PAE_043,
   says='A typed graph grammar in which images become new actors/places via replace/enter rules, keeping one causal loop.',
   mos='Rewrite chain from the lyric: machine -> (REPLACE on the "round" anchor, measured as the brightest blob in the relay frame) -> sink basin (archival WJR plate, drain registered on the anchor) -> (ENTER the drain-door) -> the maker: the operator\'s hands. Radii grow with the measured opening fraction of the t_def line.',
   inputs='relay frame blob anchor; sink plate #3; hands clip; cue opening fraction', strength=2,
   why='"He calls it a sink" made literal and causal: the machine drains into a person. The archive registration is rough.'),
}


if __name__ == '__main__':
    import traceback
    pools = json.load(open('/home/user/moto/scion/the-accountability-sink/sweep/pools.json'))['pools'][FILM]
    ids = pools[:math.ceil(len(pools) / 2)]
    assert set(ids) == set(META), (set(ids) ^ set(META))
    c = h.ctx(FILM, T_DEF)
    tiles, rows = [], []
    for sid in ids:
        m = META[sid]; e = h.CAT[sid]
        try:
            img = np.asarray(m['f'](c), np.uint8); assert img.shape == (H, W, 3), img.shape
        except Exception:
            traceback.print_exc(); img = np.zeros((H, W, 3), np.uint8)
        Image.fromarray(img).save(os.path.join(OUT, 'cell_' + sid.replace(':', '_') + '.png'))
        tiles.append(dict(img=img, id=sid, name=e['title'][:40], says=f"[{m['strength']}] " + m['mos'][:150]))
        rows.append(dict(id=sid, title=e['title'], family=e['family'], says=m['says'], mechanism_on_song=m['mos'],
                         measured_inputs=m['inputs'], t=T_DEF, strength=m['strength'], why=m['why']))
    h.grid(tiles, os.path.join(HERE, 'singles-a.jpg'), 'Film 05 · The Unaccountability Machine · singles, half a (15)',
           't_def = 65.60 s = MOMENTS M3 "Who is responsible for the unaccountability machine?" (cue 64.67-68.92 s) · [n] = strength')
    json.dump(rows, open(os.path.join(HERE, 'singles-a.json'), 'w'), indent=1, ensure_ascii=False)
    print('ok', len(rows), 'beat_phase', round(c['beat_phase'], 3), 'rms', round(c['rms'], 3), 'section', c['section'],
          'onset', round(c['onset'], 3), 'beat', c['beat_index'])
    for fn in (cell_IOW_S015, cell_PAE_050, cell_IOW_S032, cell_IOW_S098, cell_ALL_073, cell_IOW_S100, cell_ALL_080,
               cell_IOW_S063, cell_PAE_025, cell_IOW_S211, cell_IOW_S214, cell_OUL_99_ways, cell_PAE_043):
        print(fn.__name__, {k: v for k, v in vars(fn).items()})
    print('musicolour', getattr(musicolour_state, 'last', None))
