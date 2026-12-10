"""Film 04 · The Oracle's Moat · Stage S singles, half b (pools['04'][15:], 15 lineages).

t_def = 145.34 s = ASR 'moat' onset 145.12 s + 0.22 (M2 "the moat (defining)" in
04-oracles-moat/looks/test-sheet.jpg and 04-oracles-moat/src/timeline.py MOMENTS[1]; BIBLE: defining
passage "defensible economic moat" 142.6 s).  The film's own world is read, never edited: the window is
04-oracles-moat/src/glass.py cut() (412 pieces, cut once) and its per-piece light T.light(t) (every event an
ASR word onset or beat).  Every cell reads only harness.ctx / plate / search, cues.json, beatgrids.json,
src/asr.json and that window.  Archival plates are candidates, rights unchecked.
"""
import sys, os, hashlib, json, re
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/04-oracles-moat/src')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
import harness as h
import glass as G
import timeline as T
import common as C

FILM = '04'
W, H_ = 480, 270
T_DEF = T.MOMENTS[1]['t']                    # 145.34
WIN = G.cut()
LINES = h.CUES[FILM]['lines']
BEATS = np.array(h.GRID[FILM]['beat_times'])
MOAT = WIN.region == G.R['moat']
LAN = WIN.lancet
IDX = np.arange(WIN.n + 1)

def F(sz, b=False): return ImageFont.truetype(h.FONTB if b else h.FONT, sz)
def arr(im): return np.asarray(im.convert('RGB'), np.uint8)
def pl(q, i, at=0.5): return h.plate(FILM, i, at, query=q)
def line_at(t):
    for l in LINES:
        if l['t0'] <= t <= l['t1'] + 0.4: return l
    return None
def asr_words(t0, t1):
    out = []
    for l in T.ASR:
        for w, a, b in l['words']:
            if t0 <= a <= t1: out.append((w, a, b))
    return out

# ------------------------------------------------------------------ the window, from per-piece gains
def emission(g, t, rgb=None):
    rgb = WIN.rgb if rgb is None else rgb
    B = np.asarray(Image.fromarray(T.backlight(t)).resize((G.W, G.H), Image.BILINEAR))
    E = rgb[WIN.label] * (g[WIN.label] * B * WIN.texture)[..., None]
    E[~WIN.inside | WIN.lead] = 0
    return E.astype(np.float32)

def compose(E, lead=C.LEAD_RGB, stone=1.0):
    bloom = 0.30 * C.blur(E, 10) + 0.45 * C.blur(E, 48)
    img = stone * np.repeat(C.stone()[..., None], 3, 2) + bloom
    gm = WIN.inside & ~WIN.lead
    img[gm] = E[gm] + 0.25 * bloom[gm]
    img[WIN.lead] = lead
    return img

def crop(img, zoom=1.0, cx=480, cy=232):
    """960x540 float/uint8 -> 480x270 uint8, zoomed about (cx, cy)."""
    a = img if img.dtype == np.uint8 else C.to8(img)
    ww, hh = int(960 / zoom), int(540 / zoom)
    x0 = int(np.clip(cx - ww / 2, 0, 960 - ww)); y0 = int(np.clip(cy - hh / 2, 0, 540 - hh))
    return np.asarray(Image.fromarray(a[y0:y0 + hh, x0:x0 + ww]).resize((W, H_), Image.LANCZOS))

def window(t, g=None, zoom=1.0, **kw):
    g = T.light(t)[0] if g is None else g
    return crop(compose(emission(g, t)), zoom, **kw)

def tag(im, s, xy=(6, 4), sz=10, col=(235, 205, 140)):
    d = ImageDraw.Draw(im); d.text(xy, s, font=F(sz, True), fill=col, stroke_width=2, stroke_fill=(0, 0, 0))

def piece_mask(sel):
    return sel[WIN.label] & WIN.inside & ~WIN.lead

def silhouette(d, x, y, s=1.0, col=(4, 3, 3), step=0.0):
    """a cut-paper figure (Reiniger idiom: profile, no features)."""
    d.ellipse([x - 5 * s, y - 40 * s, x + 5 * s, y - 30 * s], fill=col)
    d.polygon([(x - 6 * s, y - 29 * s), (x + 6 * s, y - 29 * s), (x + 8 * s, y - 8 * s), (x - 8 * s, y - 8 * s)], fill=col)
    a = 6 * s * np.sin(step)
    d.line([(x, y - 9 * s), (x - 4 * s + a, y)], fill=col, width=max(1, int(3 * s)))
    d.line([(x, y - 9 * s), (x + 4 * s - a, y)], fill=col, width=max(1, int(3 * s)))
    d.line([(x, y - 27 * s), (x + 9 * s, y - 16 * s - a)], fill=col, width=max(1, int(2 * s)))


# ================================================================= IOW:S113 Pask & McKinnon-Wood, SAKI
REFRAINS = [l for l in LINES if l['text'].startswith('Everybody relax')]
ITEM_LANCET = {'barn': 0, 'Berkshire': 1, 'will': 2, 'Bill': 1, 'grave': 2, 'save': 0, 'work': 1}

def _item(l):
    m = re.search(r'this (?:a |is )?(\w+)', l['text'])
    return m.group(1) if m else 'relax'

def saki_model(t):
    """Adaptive cue policy.  Every refrain is one drill presentation of its item (the lancet it names).
    Response latency = time from line t0 to the strongest measured onset inside the line.  A fast
    response (latency < median of all refrains) halves that lancet's cue; a slow one restores it.
    Items never presented get no cue: the next unseen item is a TRANSFER probe, not a drill."""
    a = h.audio(FILM); hs = a['hop'] / a['sr']
    lat = []
    for l in REFRAINS:
        s, e = int(l['t0'] / hs), int((l['t1'] + 0.01) / hs) + 1
        lat.append(l['t0'] * 0 + np.argmax(a['onset'][s:e]) * hs)
    med = float(np.median(lat))
    cue = {0: 1.0, 1: 1.0, 2: 1.0}; seen = {0: 0, 1: 0, 2: 0}; hist = []
    for l, la in zip(REFRAINS, lat):
        if l['t0'] > t: break
        k = ITEM_LANCET.get(_item(l), 1); seen[k] += 1
        cue[k] = cue[k] * 0.5 if la < med else min(1.0, cue[k] * 1.6)
        hist.append((_item(l), k, la, cue[k]))
    nxt = next((l for l in REFRAINS if l['t0'] > t), None)
    return cue, seen, hist, nxt, med

def cell_IOW_S113(c):
    t = c['t']; cue, seen, hist, nxt, med = saki_model(t)
    g = T.light(t)[0] * 0.30                      # the window's own light, turned down: the machine's room
    E = emission(g, t)
    nk = ITEM_LANCET.get(_item(nxt), 1) if nxt else None
    probe = nxt is not None and seen.get(nk, 0) >= 0 and _item(nxt) not in [x[0] for x in hist]
    lamps = np.zeros((G.H, G.W, 3), np.float32)
    for k in range(3):
        sel = (LAN == k) & ~MOAT
        strength = cue[k] if seen[k] else 0.0
        if probe and k == nk: strength = 0.0      # transfer probe: no cue for the unseen item
        if strength <= 0: continue
        # SAKI lit the key to press: here the cue lamps sit on the pieces of the lancet the item names
        for i in np.nonzero(sel)[0][::3]:
            x, y = int(WIN.cx[i]), int(WIN.cy[i])
            yy, xx = np.ogrid[max(y - 22, 0):y + 22, max(x - 22, 0):x + 22]
            f = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * 6.0 ** 2)) * strength
            lamps[max(y - 22, 0):y + 22, max(x - 22, 0):x + 22] += f[..., None] * np.array([1.0, 0.62, 0.22])
    img = compose(E) + 1.3 * lamps + 0.5 * C.blur(lamps, 14)
    if probe:  # the probe lancet is shown at the learner's own level: measured rms only, no lamp
        m = piece_mask((LAN == nk))
        img[m] += (WIN.rgb[WIN.label][m] * c['rms'] * 0.6)
    im = Image.fromarray(crop(img, 1.18))
    tag(im, f'drill {len(hist)} items  next "{_item(nxt) if nxt else "-"}" = {"TRANSFER probe, uncued" if probe else "drill"}', (6, 252), 9)
    return arr(im)


# ================================================================= OUL:exercices-de-style  Queneau
def cell_OUL_exercices_de_style(c):
    """One incident (the moat ring closes round the centre panel at t_def), four retellings; protected
    facts = the leadwork and the set of moat pieces (identical in every panel); each panel one operator."""
    t = c['t']; l = line_at(t); t0 = l['t0']
    g = T.light(t)[0]
    crops = []
    # 1 Notation: the event as it happens
    A = compose(emission(g, t))
    # 2 Retrograde: the event told backwards: mirror time about the line start (light un-floods)
    tr = t0 - (t - t0)
    B = compose(emission(T.light(tr)[0], tr))
    # 3 Negativities: told only by what it is not: gains complemented within the lit range
    gn = np.where(IDX > 0, np.clip(1.15 - g, 0.02, 1.3), 0)
    Cn = compose(emission(gn, t))
    # 4 Onomatopoeia: told by the sound: each piece lit by the measured RMS of the moat word's frames,
    #   band by height (top = latest frame of the word)
    ws = [w for w in asr_words(t0, t + 0.2)]
    a = h.audio(FILM); hs = a['hop'] / a['sr']
    seg = a['rms'][int(ws[-1][1] / hs):int(t / hs) + 1] if ws else a['rms'][int(t / hs):int(t / hs) + 4]
    seg = seg if len(seg) else np.array([c['rms']])
    ypos = np.clip((WIN.cy - 30) / 400, 0, 1)
    go = np.where(IDX > 0, 0.05 + 1.6 * seg[np.minimum(((1 - ypos) * (len(seg) - 1)).astype(int), len(seg) - 1)], 0)
    go[MOAT] = g[MOAT]                                       # protected fact: the moat's state
    D = compose(emission(go, t))
    out = Image.new('RGB', (W, H_))
    names = ['notation', 'retrograde', 'negativities', 'onomatopoeia']
    for j, img in enumerate([A, B, Cn, D]):
        p = Image.fromarray(crop(img, 2.0, 480, 220)).resize((240, 135))
        out.paste(p, ((j % 2) * 240, (j // 2) * 135)); tag(out, names[j], ((j % 2) * 240 + 4, (j // 2) * 135 + 3), 9)
    d = ImageDraw.Draw(out); d.line([(240, 0), (240, 270)], fill=(0, 0, 0), width=2); d.line([(0, 135), (480, 135)], fill=(0, 0, 0), width=2)
    return arr(out)


# ================================================================= PAE:047 Sound-to-action visemes
VIS = {'closed': (0.0, 0.05), 'O': (0.28, 0.62), 'A': (0.55, 0.45), 'E': (0.65, 0.22), 'rest': (0.25, 0.12)}
def phones(word):
    w = word.lower().strip('.,?!')
    if w in ('mode', 'moat'): return ['closed', 'O', 'O', 'E']        # m-oa-t (ASR heard "mode")
    if w == 'economic': return ['E', 'A', 'O', 'E', 'O', 'closed', 'E', 'E']
    if w == 'defensible': return ['E', 'E', 'E', 'E', 'A', 'E', 'closed', 'E']
    return ['A', 'E']
def viseme_track(t0, t1):
    tr = []
    for w, a, b in asr_words(t0, t1):
        ph = phones(w); b = max(b, a + 0.08 * len(ph))
        for k, p in enumerate(ph): tr.append((a + (b - a) * k / len(ph), p))
    return tr

def cell_PAE_047(c):
    """The moat ring is the mouth.  Phoneme timing from ASR word spans; viseme sets the aperture
    through which the centre panel's light passes; amplitude = measured RMS; in silence the
    last viseme HOLDS (no flapping)."""
    t = c['t']; tr = viseme_track(t - 3, t + 0.01)
    cur = tr[-1][1] if tr else 'rest'
    hold = c['rms'] < 0.08
    wv, hv = VIS[cur]; amp = 0.55 + 0.9 * min(c['rms'] / 0.5, 1.0)
    g = T.light(t)[0]
    g2 = g.copy(); g2[MOAT] = 0.02
    img = compose(emission(g2, t))
    cen = piece_mask(LAN == 1)
    ys, xs = np.nonzero(piece_mask(MOAT)); cx0, cy0 = 480, (ys.min() + ys.max()) / 2
    ry, rx = (ys.max() - ys.min()) / 2, 95
    yy, xx = np.mgrid[0:G.H, 0:G.W]
    ap = ((xx - cx0) / max(rx * wv * amp, 1.5)) ** 2 + ((yy - cy0 - 40) / max(ry * hv * amp, 1.5)) ** 2 <= 1
    dark = cen & ~ap
    img[dark] *= 0.07
    lipm = piece_mask(MOAT)
    img[lipm] = img[lipm] * 0.3 + np.array([0.08, 0.30, 0.32]) * 0.6
    im = Image.fromarray(crop(img, 1.55, 480, 225))
    # viseme strip (the track, last 8 events) - small, under 12% of frame
    d = ImageDraw.Draw(im)
    for k, (tt, p) in enumerate(tr[-8:]):
        x = 300 + k * 22; ww, hh = VIS[p]
        d.rectangle([x, 244, x + 18, 266], fill=(10, 10, 10))
        d.ellipse([x + 9 - 8 * ww, 255 - 9 * hh - 1, x + 9 + 8 * ww, 255 + 9 * hh + 1], fill=(240, 190, 90))
    tag(im, f'viseme "{cur}" {"HOLD" if hold else ""}  rms {c["rms"]:.2f}', (6, 252), 9)
    return arr(im)


# ================================================================= IOW:S244 Flusser, play against the apparatus
def cell_IOW_S244(c):
    """The film's own program (glass.cut + timeline.backlight + common.couple + look_a.render) run at
    settings outside its program: puppet coupling constants, the lead colour, the backlight field.  The
    exception kept is the trial whose output departs most from the default while remaining an image
    (mean > 18/255): a measured choice.  Default shown as a small inset (the program's expected output)."""
    import look_a as A
    t = c['t']
    keep = (C.LIT, C.DEAD, C.HALO, C.LEAD_RGB.copy(), T.backlight)
    default = A.render(t)
    bl0 = T.backlight
    trials = {'HALO=-0.6 puppets drink light': dict(HALO=-0.6), 'HALO=+3 puppets are lamps': dict(HALO=3.0),
              'DEAD=0.9 glass refuses puppets': dict(DEAD=0.9),
              'lead lit from the nave (came = light)': dict(LEAD=np.array([0.95, 0.80, 0.52], np.float32)),
              'backlight inverted (sun where it is not)': dict(BL=lambda tt, shape=(54, 96): (bl0(tt, shape).max() * 1.05 - bl0(tt, shape)) * 1.4)}
    best, bd, bimg, log = None, -1, None, []
    for name, kw in trials.items():
        C.HALO = kw.get('HALO', C.HALO); C.DEAD = kw.get('DEAD', C.DEAD)
        if 'LEAD' in kw: C.LEAD_RGB[:] = kw['LEAD']
        if 'BL' in kw: T.backlight = kw['BL']
        try: r = A.render(t)
        finally:
            C.LIT, C.DEAD, C.HALO = keep[:3]; C.LEAD_RGB[:] = keep[3]; T.backlight = keep[4]
        dif = np.abs(r.astype(float) - default).mean(); log.append((name, round(dif, 1)))
        if r.mean() > 18 and dif > bd: best, bd, bimg = name, dif, r
    cell_IOW_S244.log = log
    im = Image.fromarray(crop(bimg, 1.15))
    inset = Image.fromarray(crop(default, 1.15)).resize((112, 63))
    im.paste(inset, (W - 118, 6)); ImageDraw.Draw(im).rectangle([W - 119, 5, W - 6, 69], outline=(200, 190, 170))
    tag(im, f'against program: {best}  |diff| {bd:.1f}/255', (6, 252), 9)
    return arr(im)


# ================================================================= IOW:S140 Dreams, remix with licences
def cell_IOW_S140(c):
    """The moat is rebuilt from components.  Each moat piece imports the nearest-colour component
    from a library = this window's own pieces (licensed: cut for this film) + archival water from
    'castle with moat and drawbridge' #1 (rights unchecked -> import REFUSED, left as clear grey glass)."""
    t = c['t']; g = T.light(t)[0]
    water = pl('castle with moat and drawbridge', 1)
    wcol = water[150:270, :].reshape(-1, 3).mean(0) / 255.0
    target = WIN.rgb[MOAT].mean(0)
    rgb = WIN.rgb.copy(); src = {}
    lib = np.nonzero(np.isin(WIN.region, [G.R[k] for k in ('barn', 'roof', 'sheaf', 'groundL', 'sun', 'door')]))[0]   # the barn: 'we replaced the barn with a balance sheet'
    refused = []
    for i in np.nonzero(MOAT)[0]:
        # each moat piece wants its OWN colour back; nearest component by colour, ties broken by area
        want = WIN.rgb[i]                           # the component most like the moat glass it replaces
        dl = np.linalg.norm(WIN.rgb[lib] * (WIN.texture.mean() + 0 * lib[:, None]) - want, axis=1) \
             + 0.25 * np.abs(np.log(WIN.area[lib] / WIN.area[i]))          # and closest in size (fits the hole)
        j = lib[np.argmin(dl)]
        if np.linalg.norm(wcol - want) + 0.25 * abs(np.log(WIN.area[i] / WIN.area[MOAT].mean())) < dl.min():
            refused.append(i); continue
        src[i] = j; rgb[i] = WIN.rgb[j]
    g2 = g.copy(); g2[MOAT] = np.maximum(g[MOAT], 0.9)
    gm = np.isin(IDX, refused); g2[gm] = 0.25
    rgb[gm] = 0.55
    E = emission(g2, t, rgb)
    # imported texture: carry the source piece's own seedy texture offset into the moat piece
    img = compose(E)
    rm = piece_mask(gm)
    chk = ((np.indices((G.H, G.W)).sum(0) // 4) % 2)[rm]
    img[rm] = (0.18 + 0.06 * chk)[:, None] * np.ones(3)
    im = Image.fromarray(crop(img, 2.3, 480, 300))
    tag(im, f'moat = {len(src)} barn components remixed in, {len(refused)} archival imports refused (rights unknown)', (6, 252), 9)
    return arr(im)


# ================================================================= IOW:S180 glTF 2.0
def cell_IOW_S180(c):
    """Same asset, two conformant viewers.  Left: core glTF (pbrMetallicRoughness only, no
    KHR_materials_transmission; animation sampler STEP at measured beats) -> glass is opaque painted
    tile under a front key light.  Right: viewer with the transmission extension, LINEAR sampler -> light
    passes.  The seam runs through the centre lancet."""
    t = c['t']; k = int(np.searchsorted(BEATS, t)) - 1; tstep = BEATS[k]
    gs = T.light(tstep)[0]; gl = T.light(t)[0]
    # core: Lambert front-lit baseColor, metallic lead, no transmission
    yy, xx = np.mgrid[0:G.H, 0:G.W]
    nrm = 0.55 + 0.45 * WIN.texture                       # tile relief from the fixed seedy texture
    key = 0.55 * np.exp(-((xx - 300) ** 2 + (yy - 120) ** 2) / (2 * 380.0 ** 2)) + 0.15
    core = WIN.rgb[WIN.label] * (0.35 * np.clip(gs[WIN.label], 0, 1.2) + 0.25)[..., None] * (key * nrm)[..., None]
    core[~WIN.inside] = 0; core = core.astype(np.float32)
    left = compose(core, lead=np.array([0.42, 0.42, 0.45]))   # metallic lead reads as the brightest thing
    right = compose(emission(gl, t))
    img = right.copy(); img[:, :480] = left[:, :480]
    out = crop(img, 1.2).copy(); out[:, 238:241] = (230, 200, 140)
    im = Image.fromarray(out)
    tag(im, f'core viewer, STEP @ beat {tstep:.2f}s', (6, 252), 9); tag(im, f'+KHR_transmission, LINEAR @ {t:.2f}s', (250, 252), 9)
    return arr(im)


# ================================================================= OUL:alamo  mold + donor lexicon
DONOR = 'Luke 12 lines (cues 15.2-26.4 s)'
def cell_OUL_alamo(c):
    """MOLD = the leadwork (shape) + the sentence at t; LEXICON = archival plates (material) + the words of the
    Luke reading.  Each glass piece takes its pixels from the plate assigned to its region; the sentence keeps
    its syntax and receives donor nouns/adjectives in order of appearance."""
    t = c['t']; g = T.light(t)[0]
    plates = {0: pl('a wooden barn full of harvested grain', 1), 1: pl('stock exchange trading floor crowded with traders and ticker tape', 0),
              2: pl('a coffin carried into a church', 1), 'moat': pl('castle with moat and drawbridge', 1)}
    big = {k: np.asarray(Image.fromarray(v).resize((G.W, G.H))).astype(np.float32) / 255 for k, v in plates.items()}
    fill = np.zeros((G.H, G.W, 3), np.float32)
    for k in (0, 1, 2):
        m = piece_mask((LAN == k) & ~MOAT); fill[m] = big[k][m]
    m = piece_mask(MOAT); fill[m] = big['moat'][m]
    gain = (g[WIN.label] * WIN.texture)[..., None]
    E = fill * (0.55 + 1.1 * gain); E[~WIN.inside | WIN.lead] = 0
    img = compose(E.astype(np.float32))
    # text: mold sentence with donor lexicon
    l = line_at(t)['text']
    donor = ' '.join(x['text'] for x in LINES if 19 <= x['t0'] <= 26.4)   # the parable itself
    nouns = [w for w in re.findall(r"[a-z]+", donor.lower()) if w in ('man', 'produce', 'barns', 'god', 'night', 'soul')]
    adjs = [w for w in re.findall(r"[a-z]+", donor.lower()) if w in ('wealthy', 'bigger')]
    slots = {'kingdom': nouns[0], 'God': nouns[1], 'defensible': adjs[0], 'economic': adjs[1], 'moat.': nouns[-1] + '.'}
    out = ' '.join(slots.get(w, w) for w in l.split())
    im = Image.fromarray(crop(img, 1.15, 480, 220))
    d = ImageDraw.Draw(im); d.rectangle([0, 248, W, H_], fill=(8, 7, 6))
    d.text((6, 252), out[:88], font=F(10), fill=(235, 205, 140))
    return arr(im)


# ================================================================= OUL:ouhispo  change one event in the record
def cell_OUL_ouhispo(c):
    """Changed event: 'You could have commissioned a cathedral' (110.92 s) happens.  Baseline record =
    archival little house (the house 'in every documentary', 178.8 s).  Chain: commission -> window ->
    light; the one thing the counterfactual cannot reach is the moat, which depends on the RECORD
    (the money was kept): so the moat ring is a hole through which the record shows."""
    t = c['t']; g = T.light(t)[0]
    rec = pl('a small modest suburban house in the 1950s', 1)
    recb = np.asarray(Image.fromarray(rec).resize((G.W, G.H))).astype(np.float32) / 255
    recg = recb.mean(2, keepdims=True) * np.array([1.0, 0.92, 0.78])    # the record, sepia
    cf = compose(emission(g, t))
    gm = WIN.inside & ~WIN.lead
    m = piece_mask(MOAT | (IDX == 0)) | ~WIN.inside
    img = cf.copy()
    img[~WIN.inside] = recg[~WIN.inside] * 0.55             # outside the commission: the record
    mm = piece_mask(MOAT); rr = recg[mm]; img[mm] = np.clip((rr - rr.mean()) * 2.2 + 0.55, 0, 1)            # the moat cannot be counterfactualised
    # fraction of the 'could have' passage elapsed sets how much of the chain has grown (measured line times)
    im = Image.fromarray(crop(img, 1.55, 480, 228))
    tag(im, 'record shows through the moat: the one event the counterfactual cannot change', (6, 252), 9)
    return arr(im)


# ================================================================= IOW:S190 AutoGPT, delegation under budget
def cell_IOW_S190(c):
    """'You handed the problem to Bill' (92.44 s) = the delegation call.  Budget = integral of measured
    RMS from 92.44 s to t.  Root task = the halo.  Each piece delegates its remaining budget equally to its
    un-visited neighbours after paying a cost proportional to its area (moat pieces cost x6: tool calls
    the agent has no permission for).  A piece is lit by the budget that reached it; exhausted = dark."""
    t = c['t']; a = h.audio(FILM); hs = a['hop'] / a['sr']
    t_del = next(l['t0'] for l in LINES if 'handed the problem to Bill' in l['text'])
    budget = float(a['rms'][int(t_del / hs):int(t / hs)].sum() * hs)
    root = int(np.nonzero(WIN.region == G.R['halo'])[0][0])
    cost = WIN.area / WIN.area[1:].mean() * (budget / 420) * np.where(MOAT, 60.0, 1.0)
    got = np.zeros(WIN.n + 1); got[root] = budget; seen = {root}; front = [root]; depth = np.full(WIN.n + 1, -1); depth[root] = 0
    while front:
        nxt = []
        for i in front:
            rem = got[i] - cost[i]
            kids = [j for j in WIN.adj[i] if j not in seen and j > 0]
            if rem <= 0 or not kids: continue
            for j in kids:
                seen.add(j); got[j] = rem / len(kids); depth[j] = depth[i] + 1; nxt.append(j)
        front = nxt
    gg = np.clip((got / (budget / 60)) ** 0.4, 0, 1.4); gg[0] = 0
    g = np.where(got > 0, 0.05 + gg, 0.012)
    img = compose(emission(g, t))
    im = Image.fromarray(crop(img, 1.2))
    tag(im, f'budget {budget:.1f} rms*s since "handed to Bill"; {int((got > cost).sum())} pieces served, depth {depth.max()}', (6, 252), 9)
    return arr(im)


# ================================================================= IOW:S150 Generative Agents
def cell_IOW_S150(c):
    """Nine paper agents in front of the glass.  One world tick per measured beat from the line start.
    Perceive: the lit pieces within 120 px.  Memory: stream of (tick, piece, brightness).  Plan: walk
    toward the brightest REMEMBERED piece.  At t the moat has gone dark: agents whose memory still says
    'bright' walk on toward dark glass - the ghost marks the place memory narrates, the figure what it does."""
    t = c['t']; t0 = line_at(t)['t0'] - 6.0
    ticks = BEATS[(BEATS >= t0) & (BEATS <= t)]
    rng = np.random.default_rng(4)
    pos = np.column_stack([rng.uniform(260, 700, 9), rng.uniform(150, 420, 9)])
    mem = [[] for _ in range(9)]; trail = [[tuple(p)] for p in pos]
    lit = np.nonzero((IDX > 0) & WIN.inside[WIN.cy.astype(int).clip(0, 539), WIN.cx.astype(int).clip(0, 959)])[0]
    for tk in ticks:
        g = T.light(tk)[0]
        for a in range(9):
            dd = np.hypot(WIN.cx[lit] - pos[a, 0], WIN.cy[lit] - pos[a, 1])
            for j in lit[dd < 70]:
                if g[j] > 0.4: mem[a].append((tk, j, g[j]))
            if mem[a]:
                best = max(mem[a], key=lambda m: m[2] - 0.02 * (tk - m[0]))
                v = np.array([WIN.cx[best[1]], WIN.cy[best[1]]]) - pos[a]
                n = np.linalg.norm(v)
                if n > 1: pos[a] += v / n * min(5, n)
            trail[a].append(tuple(pos[a]))
    g = T.light(t)[0]
    img = compose(emission(g, t))
    big = Image.fromarray(C.to8(img)); d = ImageDraw.Draw(big)
    for a in range(9):
        for (x0, y0), (x1, y1) in zip(trail[a][:-1], trail[a][1:]):
            d.line([(x0, y0 + 2), (x1, y1 + 2)], fill=(40, 30, 20), width=2)
        if mem[a]:
            best = max(mem[a], key=lambda m: m[2] - 0.02 * (t - m[0]))
            if g[best[1]] < 0.2:   # memory narrates a light the world no longer has
                silhouette(d, WIN.cx[best[1]], WIN.cy[best[1]] + 20, 1.6, col=(120, 110, 90))
        silhouette(d, pos[a, 0], pos[a, 1] + 20, 1.8, step=len(trail[a]) * 0.9)
    im = Image.fromarray(crop(np.asarray(big), 1.15))
    tag(im, f'{len(ticks)} beat-ticks; grey = where memory says the light is', (6, 252), 9)
    return arr(im)


# ================================================================= IOW:S120 Mnemosyne Atlas
ATLAS = [('a wooden barn full of harvested grain', 1, 19.96), ('grain elevators beside railroad tracks on the prairie', 3, 51.44),
         ('stock exchange trading floor crowded with traders and ticker tape', 0, 46.98), ('castle with moat and drawbridge', 1, 142.56),
         ('a coffin carried into a church', 1, 145.84), ('an empty throne in a palace', 2, 106.64),
         ('a small modest suburban house in the 1950s', 1, 178.82), ('church offering collection plate', 2, 126.22)]
def cell_IOW_S120(c):
    """Black panel, plates pinned.  Arrangement is a measured claim by proximity: plates whose lyric line
    is already sung by t are pinned; the plate of the line at t goes to the centre; every other plate's
    distance from centre = 1 - colour-histogram similarity to it.  The previous arrangement (at the
    previous line) stays as pale pin-holes: versions are kept, not overwritten."""
    t = c['t']
    def arrange(tt):
        cur = max([a for a in ATLAS if a[2] <= tt], key=lambda a: a[2])
        ims = {a[0]: pl(a[0], a[1]) for a in ATLAS if a[2] <= tt}
        def hist(x): hh = np.histogramdd(x.reshape(-1, 3) // 64, bins=(4, 4, 4), range=((0, 4),) * 3)[0].ravel(); return hh / hh.sum()
        hc = hist(ims[cur[0]]); pos = {cur[0]: (240, 128)}
        others = sorted([k for k in ims if k != cur[0]])
        for j, k in enumerate(others):
            sim = np.minimum(hist(ims[k]), hc).sum()
            r = 95 + 120 * (1 - sim); ang = 2 * np.pi * j / max(len(others), 1) + 0.4
            pos[k] = (float(np.clip(240 + r * np.cos(ang) * 1.25, 66, 414)), float(np.clip(135 + r * np.sin(ang) * 0.6, 40, 228)))
        return cur, ims, pos
    prev_t = max(l['t0'] for l in LINES if l['t0'] < line_at(t)['t0'])
    _, _, ppos = arrange(prev_t)
    cur, ims, pos = arrange(t)
    rng = np.random.default_rng(int(t))
    cloth = (8 + 4 * rng.random((H_, W))).astype(np.uint8)
    im = Image.fromarray(np.dstack([cloth, cloth, cloth + 1])); d = ImageDraw.Draw(im)
    for k, (x, y) in ppos.items(): d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(70, 66, 60))
    # the film's own glass is pinned too, as one image among the plates (centre-adjacent: same time)
    gl = Image.fromarray(window(t, zoom=2.2, cy=220)).resize((96, 54))
    order = sorted(pos, key=lambda k: k == cur[0])
    for k in order:
        x, y = pos[k]; big = k == cur[0]
        p = Image.fromarray(ims[k]).convert('L').convert('RGB').resize((176, 99) if big else (124, 70))
        p = p.rotate(rng.uniform(-3, 3), expand=True, fillcolor=(10, 10, 11))
        im.paste(p, (int(x - p.width / 2), int(y - p.height / 2)))
        d.ellipse([x - 2, y - p.height / 2 - 1, x + 2, y - p.height / 2 + 3], fill=(200, 190, 160))
    im.paste(gl, (int(pos[cur[0]][0] + 40), int(pos[cur[0]][1] + 30)))
    return arr(im)


# ================================================================= IOW:S198 Popper
def cell_IOW_S198(c):
    """H (the lyric): the moat cuts the centre's light off from everyone else.  Preregistered at the line
    onset 142.56 s: prediction = by t (end of the word 'moat') every side-lancet piece is >= 20% dimmer than at the
    control time (line onset); falsifier = any side piece that is not.  Test is run on the film's own light; falsifier
    pieces burn white on the glass, corroborating pieces stay as they are."""
    t = c['t']; t0 = line_at(t)['t0']
    g, gc = T.light(t)[0], T.light(t0)[0]
    side = (LAN != 1) & (IDX > 0)
    fals = side & (g > 0.8 * gc)              # bold: every side piece >= 20% dimmer by the end of 'moat'
    img = compose(emission(g, t))
    fm = piece_mask(fals)
    img[fm] = 0.6 * img[fm] + np.array([1.2, 1.15, 1.05])
    img += 0.4 * C.blur(np.where(fm[..., None], 1.0, 0.0).astype(np.float32) * np.ones(3, np.float32), 18)
    im = Image.fromarray(crop(img, 1.1))
    verdict = 'REFUTED' if fals.sum() else 'corroborated (not proven)'
    tag(im, f'H: moat cuts sides off. control {t0:.2f}s  falsifiers {int(fals.sum())}/{int(side.sum())} -> {verdict}', (6, 252), 9)
    return arr(im)


# ================================================================= IOW:S183 W3C PROV
def _hx(a): return hashlib.sha1(np.ascontiguousarray(a).tobytes()).hexdigest()[:7]
def cell_IOW_S183(c):
    """Derivation chain performed on the picture.  e0 = archival frame ('stained glass window light' #0,
    used) -> a1 crop -> e1 -> a2 relight by the film's moat state at t (moat pieces' mask from glass.cut,
    gains from T.light) -> e2 = this frame.  Each entity is nested inside the one it generated, with its
    content hash; a missing source hash would blank its panel."""
    t = c['t']; g = T.light(t)[0]
    e0 = pl('stained glass window light', 0)
    e1 = np.asarray(Image.fromarray(e0[20:250, 120:420]).resize((W, H_))).astype(np.float32) / 255
    mo = np.asarray(Image.fromarray(piece_mask(MOAT).astype(np.uint8) * 255).crop((300, 20, 660, 440)).resize((W, H_))) > 0
    cen = np.asarray(Image.fromarray(piece_mask(LAN == 1).astype(np.uint8) * 255).crop((300, 20, 660, 440)).resize((W, H_))) > 0
    lv = float(g[MOAT].mean())
    e2 = e1.copy()
    e2[mo] *= lv * 2                                    # the ring takes the moat's measured gain
    e2[~cen & ~mo] *= 0.25 + 0.75 * float(g[(LAN != 1) & (IDX > 0)].mean())
    e2u = (np.clip(e2 * 1.2, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(e2u); d = ImageDraw.Draw(im)
    for k, (ent, wd, name) in enumerate([((e1 * 255).astype(np.uint8), 150, 'e1'), (e0, 74, 'e0')]):
        p = Image.fromarray(ent).resize((wd, int(wd * 9 / 16)))
        x = W - 10 - (150 if k == 0 else 150 - 6) + (0 if k == 0 else 4); y = 10 + (0 if k == 0 else 4)
        if k == 1: x, y = W - 10 - 150 + 4, 10 + 4
        im.paste(p, (x, y)); d.rectangle([x - 1, y - 1, x + p.width, y + p.height], outline=(230, 200, 140))
    d.text((W - 156, 98), f'e0 {_hx(e0)} > e1 {_hx(e1)} > e2 {_hx(e2u)}', font=F(8), fill=(230, 200, 140))
    tag(im, f'wasDerivedFrom: archival plate (rights unchecked) relit by moat gain {lv:.2f} @ {t:.2f}s', (6, 252), 9)
    return arr(im)


# ================================================================= IOW:S250 1 the Road
def cell_IOW_S250(c):
    """The journey = the song.  Sensors = measured RMS / onset / beat at each beat since the line start;
    the printer writes one line per beat conditioned ONLY on those readings (a small grammar), and writes
    [no reading] where the sensor has a gap (onset below noise floor).  The tape runs out of the archival
    ticker (plate 'stock ticker tape machine printing' #0); text is the diegetic tape."""
    t = c['t']; t0 = line_at(t)['t0']
    bt = BEATS[(BEATS >= t0 - 1.5) & (BEATS <= t)][-6:]
    a = h.audio(FILM); hs = a['hop'] / a['sr']
    nouns = ['water', 'gold', 'glass', 'grain', 'lead', 'ring']; verbs = ['closes', 'holds', 'keeps', 'turns', 'cuts', 'waits']
    adj = ['dark', 'cold', 'slow', 'bright', 'full', 'thin']
    lines = []
    for b in bt:
        i = int(b / hs); r, o = float(a['rms'][i]), float(a['onset'][i])
        if o < 0.03: lines.append(f'{b:7.2f}  [no reading]'); continue
        lines.append(f'{b:7.2f}  the {adj[int(r * 11) % 6]} {nouns[int(o * 17) % 6]} {verbs[int((r + o) * 13) % 6]}')
    bg = pl('stock ticker tape machine printing', 0).astype(np.float32)
    bg = (bg.mean(2, keepdims=True) * np.array([1.0, 0.95, 0.85])).astype(np.uint8)
    im = Image.fromarray(bg)
    tape = Image.new('RGB', (210, 118), (232, 224, 200)); d = ImageDraw.Draw(tape)
    for k, s in enumerate(lines): d.text((6, 4 + 18 * k), s, font=F(10), fill=(30, 24, 20))
    tape = tape.rotate(-14, expand=True, fillcolor=(0, 0, 0))
    m = tape.convert('L').point(lambda v: 255 if v > 8 else 0)
    im.paste(tape, (250, 120), m)
    return arr(im)


# ================================================================= IOW:S217 Bergson
def cell_IOW_S217(c):
    """Precommitted option space = the window's own three states before the moat line: the light at
    the three refrains 'this a barn' (38.16), 'this Berkshire' (40.62), 'this a will' (82.82).  The real
    state at t is projected onto their span (least squares).  What the options explain is shown as a dim
    ghost; the RESIDUAL - the part no preset could make - is what burns."""
    t = c['t']; g = T.light(t)[0]
    opts = [T.light(l['t0'] + 0.5)[0] for l in REFRAINS[:3]]
    A = np.stack(opts, 1)[1:]; y = g[1:]
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    fit = A @ coef; res = np.abs(y - fit)
    gg = np.zeros_like(g); gg[1:] = 0.12 * np.clip(fit, 0, 1.3) + 2.2 * res
    img = compose(emission(gg, t))
    big = piece_mask(np.r_[False, res > np.percentile(res, 85)])
    img[big] = img[big] + 0.25 * np.array([1.0, 0.85, 0.5])
    im = Image.fromarray(crop(img, 1.15))
    top = np.argsort(res)[::-1][:20] + 1
    regs = {k for k, v in G.R.items() for i in top if WIN.region[i] == v}
    tag(im, f'residual beyond preset span: {", ".join(sorted(regs))[:60]}  (R2 {1 - res.var() / y.var():.2f})', (6, 252), 9)
    return arr(im)


CELLS = [('IOW:S113', cell_IOW_S113), ('OUL:exercices-de-style', cell_OUL_exercices_de_style), ('PAE:047', cell_PAE_047),
         ('IOW:S244', cell_IOW_S244), ('IOW:S140', cell_IOW_S140), ('IOW:S180', cell_IOW_S180), ('OUL:alamo', cell_OUL_alamo),
         ('OUL:ouhispo', cell_OUL_ouhispo), ('IOW:S190', cell_IOW_S190), ('IOW:S150', cell_IOW_S150), ('IOW:S120', cell_IOW_S120),
         ('IOW:S198', cell_IOW_S198), ('IOW:S183', cell_IOW_S183), ('IOW:S250', cell_IOW_S250), ('IOW:S217', cell_IOW_S217)]

def _m(title, family, says, mech, inp, st, why): return dict(title=title, family=family, says=says, mechanism_on_song=mech, measured_inputs=inp, strength=st, why=why)
META = {
 'IOW:S113': _m('Learning Machines and Teaching Machines (SAKI) - ADAPTIVE TEACHING INSTRUMENT', 'physical',
   'Apparatus adapts task selection and cue strength to the learner\'s responses; speed is not learning, test retention and transfer. Bland if: none stated.',
   'Every "Everybody relax, this a ..." refrain is a drill item naming a lancet. Latency = line onset to strongest measured onset; fast answers halve that lancet\'s amber cue lamps. The coming item "grave" (never drilled) is a TRANSFER probe: its lancet gets no lamp, only the learner\'s own measured rms.',
   ['cues.json refrain lines', 'onset curve per refrain', 'rms at t', 'T.light(t)'], 2,
   'The cue-fading policy is genuinely Pask (adaptive, response-driven, transfer probe), and the lamps act on the glass; but the "learner" is a conceit and the picture is lamps on glass more than a teaching scene.'),
 'OUL:exercices-de-style': _m('Exercices de style - A grammar of retellings', 'oulipo',
   'One ordinary incident retold under many formal operators; protected facts stay, each variant has one inferable rule.',
   'Incident = the moat ring closing round the centre panel at t_def. Four panels, same leadwork and same moat pieces (protected): notation (as it happens), retrograde (time mirrored about the line onset, the flood un-happens), negativities (gains complemented), onomatopoeia (pieces lit by the measured RMS frames of the word, moat state protected).',
   ['T.light at t and at 2*t0-t', 'ASR word spans', 'rms frames of "moat"'], 2,
   'Rules are inferable and the protected facts hold, but four quarter-frames of the same window read as a contact sheet, not one shot; the operators are visual not narrative.'),
 'PAE:047': _m('Sound-to-Action - Viseme and Gesture Swarm', 'Algorithms & Techniques',
   'Dialogue/sound drive selective mouth and body action from phoneme timing; silence holds rather than flaps.',
   'The moat ring IS the mouth. ASR word spans of "economic mode(moat)" give phoneme times; the viseme at t sets an elliptical aperture through which the centre panel\'s light passes, scaled by measured RMS; below rms 0.08 the last viseme holds. A tiny viseme track sits bottom-right.',
   ['src/asr.json word spans', 'rms at t'], 2,
   'The moat literally mouths its own name and the dark lips cut the panel off - the thesis made into a lip; phoneme-to-viseme table is hand-written, and the icon face was deliberately NOT animated (real-person likeness rule).'),
 'IOW:S244': _m('Towards a Philosophy of Photography - PLAY AGAINST APPARATUS', 'creative',
   'Discover a programmed image instrument\'s permitted and unexpected behaviour by controlled out-of-program interventions; novelty is not freedom.',
   'The film\'s own renderer (glass.cut, timeline.backlight, common.couple, look_a.render) is run with five out-of-program settings; the one kept is the measured max departure from the default (inset) that is still an image: lead lit from the nave - the cut-once came network becomes the picture.',
   ['look_a.render(t) default vs 5 trials, mean |diff|', 'T.light/backlight'], 2,
   'A real intervention on a real program with a measured selection; finding: puppet-coupling constants barely matter at t_def (|diff| < 1), only the lead and light do - a usable fact for the film.'),
 'IOW:S140': _m('Dreams - SHARED CREATION MEDIUM', 'world',
   'Playable components circulate with dependency and remix lineage; no unauthorized asset reuse.',
   'The moat ring is rebuilt by importing components: each moat piece takes the barn-lancet piece closest in colour and size ("replaced the barn with a balance sheet"); where archival water from the castle plate would fit better, the import is refused (rights unchecked) and the hole stays clear grey.',
   ['glass piece rgb/area', 'plate castle with moat #1 mean colour', 'T.light(t)'], 1,
   'Licence-refusal as visible holes is the lineage, but at frame scale the green/grey ring reads as a palette change, not as remix.'),
 'IOW:S180': _m('glTF 2.0 - PORTABLE REALTIME ASSET CONTRACT', 'engineering',
   'Scene assets cross renderers by explicit contract; materials are a restricted grammar, extensions and animation fidelity are where it breaks.',
   'One window asset, two conformant viewers split through the icon: left = core pbrMetallicRoughness (no transmission, front key light, metallic lead) with animation sampled STEP at the last measured beat; right = KHR_materials_transmission + LINEAR at t.',
   ['beat_times', 'T.light at beat and at t'], 2,
   'The restricted grammar is visible (glass as painted tile); STEP vs LINEAR difference at t_def is small because the moat already closed before the last beat.'),
 'OUL:alamo': _m('ALAMO - Grammatical mold, donor lexicon', 'oulipo',
   'Sentence shape from one text, words from another; mold and dictionary independently inspectable.',
   'Mold = the leadwork + the sung sentence; lexicon = archival plates poured into the pieces (barn/stock-floor/church per lancet, castle water in the moat) + the parable\'s words slotted into the syntax: "And whether the man of produce had a wealthy bigger soul."',
   ['cues.json line at t and Luke lines 19.96-26.4', 'plates x4', 'T.light gains'], 2,
   'Both sources are separately legible (lead shape, plate material; syntax, donor words); the plate-in-glass picture is murky grey.'),
 'OUL:ouhispo': _m('Ouhispo - Change one event in the record', 'oulipo',
   'Change one historical event, keep the record as visible baseline, show what each conjecture depends on.',
   'Changed event: "You could have commissioned a cathedral" (110.92 s) happens - the window exists. The baseline record (archival little house) stays around it; the moat, which depends on the money being kept, cannot be counterfactualised, so the ring is a hole showing the record.',
   ['cues.json 110.92 line', 'plate small modest suburban house #1', 'T.light(t)'], 2,
   'A clean dependency claim performed on picture; the record inside the thin ring is small at this scale.'),
 'IOW:S190': _m('AutoGPT - AUTONOMOUS TASK VERSION LAB', 'engineering',
   'Autonomous delegation under budget and permission; a stable name hides transformation and resource exhaustion.',
   'Delegation call = "you handed the problem to Bill" (92.44 s). Budget = integral of measured RMS since then; root task = the halo; each piece pays its area and splits the rest among neighbours; moat pieces cost x60 (no permission). Light is budget: it runs out down the robe and never crosses the moat.',
   ['rms integral 92.44 s -> t', 'glass adjacency/area'], 2,
   'Exhaustion is legible as light draining from the halo; but the moat barrier is also enforced by geometry (lancets are not adjacent), so the x60 cost is partly decorative.'),
 'IOW:S150': _m('Generative Agents - SOCIETY SIMULATION WORKBENCH', 'world',
   'Simulated agents with perception, memory stream and plans; compare narrated memory with actual action.',
   'Nine cut-paper agents tick on measured beats from 6 s before the line; perceive lit pieces within 70 px, store memories, walk toward the brightest remembered light. Grey ghosts stand where memory still narrates light the world has lost.',
   ['beat_times 136.6-145.34', 'T.light per tick'], 1,
   'A real simulation, but at t_def few remembered pieces have gone dark yet, the agents cluster and the memory/action gap is barely visible.'),
 'IOW:S120': _m('Mnemosyne Atlas - RECONFIGURABLE IMAGE ATLAS', 'archive',
   'Images arranged on panels make claims by proximity; arrangements are versioned, never frozen.',
   'Black panel; plates pinned when their line has been sung; the plate of the line at t (castle moat) goes centre; every other plate\'s distance = 1 - colour-histogram similarity to it; the film\'s own glass is pinned beside it; previous arrangement kept as pin-holes.',
   ['line times for 8 plate queries', 'colour histograms of plates', 'window(t)'], 2,
   'Archival and structurally Warburg (proximity as claim, versions kept); proximity by colour is a weak claim and the panel is sparse.'),
 'IOW:S198': _m('The Logic of Scientific Discovery - DISCRIMINATING EXPERIMENT ENGINE', 'engineering',
   'Turn claims into preregistered tests that could count against them; inconclusive is not confirmation.',
   'H = the lyric: the moat cuts the centre\'s light off from everyone else. Preregistered at the line onset: by the end of "moat" every side piece is >= 20% dimmer than at onset. Run on the film\'s own light; falsifiers burn white. Result: 48/205 far pieces not yet cut -> REFUTED at t_def.',
   ['T.light at 142.56 and 145.34'], 3,
   'The test can fail and does: the film\'s light deliberately lags its lyric by distance, so the outer edges of both side lancets burn white as refutations - the cell shows the film arguing with its own claim.'),
 'IOW:S183': _m('W3C PROV - DERIVATION LEDGER', 'archive',
   'Every artifact traceable via entity/activity/agent edges, acyclic; reject missing sources and fabricated executions.',
   'Derivation performed on picture: e0 archival "stained glass window light" frame -> crop e1 -> relit by the film\'s moat state (mask from glass.cut, gain from T.light) -> e2 = this frame; used entities nested top-right with their content hashes.',
   ['plate stained glass #0', 'moat mask + T.light(t)', 'sha1 of each entity'], 1,
   'The lineage is honoured, but the nested-thumbnail chain is a near-diagram and the relit plate is blurry.'),
 'IOW:S250': _m('1 the Road - SENSOR TO NARRATIVE', 'archive',
   'Literary output conditioned on a documented situated journey; text is never a measurement; record sensor gaps.',
   'The journey is the song: one printed line per measured beat since the line onset, grammar picks driven only by rms/onset at that beat, "[no reading]" where onset is below the floor; the tape runs over the archival ticker-tape plate.',
   ['beat_times', 'rms/onset per beat', 'plate stock ticker tape #0'], 2,
   'Diegetic tape over a real plate; the generated phrases ("the dark gold keeps") are oddly on-thesis. Text ~18% of frame, borderline.'),
 'IOW:S217': _m('The Possible and the Real - EMERGENT POSSIBILITY LAB', 'world',
   'An enacted discovery changes the design space itself; precommit the option space, show what lies outside it.',
   'Option space precommitted = the window\'s light at the three refrains before the moat ("barn", "Berkshire", "will"). The real state at t is least-squares projected onto that span; the explained part is a dim ghost, the residual burns: it is exactly the moat ring.',
   ['T.light at refrain onsets + 0.5', 'T.light(t)', 'lstsq residual'], 3,
   'The measurement isolates the moat by itself (R2 0.74, top residual region = moat): the thing no preset made is literally what lights up.'),
}

if __name__ == '__main__':
    only = sys.argv[1:]
    c = h.ctx(FILM, T_DEF)
    D = '/home/user/moto/scion/the-accountability-sink/sweep/04'
    os.makedirs(f'{D}/out', exist_ok=True)
    cells, rows = [], []
    for sid, fn in CELLS:
        if only and sid not in only: continue
        im = fn(c)
        assert im.shape == (H_, W, 3), (sid, im.shape)
        Image.fromarray(im).save(f'{D}/out/b_{sid.replace(":", "_")}.png')
        m = META[sid]
        cells.append(dict(img=im, id=sid, name=m['title'].split(' - ')[-1][:40], says=f'[{m["strength"]}] ' + m['says'][:110]))
        rows.append(dict(id=sid, **m, t=T_DEF))
        print(sid, im.mean().round(1))
    if not only:
        if hasattr(cell_IOW_S244, 'log'): rows[[r['id'] for r in rows].index('IOW:S244')]['trial_log'] = cell_IOW_S244.log
        json.dump(rows, open(f'{D}/singles-b.json', 'w'), indent=1, ensure_ascii=False)
        h.grid(cells, f'{D}/singles-b.jpg', "04 The Oracle's Moat - singles b (15 lineages, pools['04'][15:])",
               f't_def = {T_DEF} s = ASR "moat" 145.12 s + 0.22 (M2, 04-oracles-moat/looks/test-sheet.jpg). World = the film\'s own cut-once window (glass.cut) and light timeline (T.light). Plates: candidates, rights unchecked.', cols=4)
