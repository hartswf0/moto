"""Film 10 · The Unaccountability Machine (1) · Stage S singles, half b (pools['10'][16:], 15 lineages).

t_def = 224.39 s = P + 0.50, where P = 223.89 s is the measured (low-confidence) onset of the scratched
"Ev-ev-everybody needs a puppet show" and H = [215.81, 217.29, 220.36] are the three "Here lies" onsets
(both from 10-unaccountability-machine-1/looks/LOOKS.md, faster-whisper + 300-3500 Hz onset cross-check;
ASR word probs 0.18 / 0.13 / 0.84).  Every cell reads only harness.ctx / plate / search, cues.json,
beatgrids.json and those measured constants.  Archival plates are candidates, rights unchecked.
"""
import sys, os, hashlib, json
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import harness as h

FILM = '10'
W, H_ = 480, 270
HL = [215.81, 217.29, 220.36]      # "Here lies" x3 (measured, low confidence)
HL_P = [0.18, 0.13, 0.84]          # ASR word probabilities for "Here"
P = 223.89                         # scratched "puppet show" onset (measured)
T_DEF = P + 0.50
LINES = h.CUES[FILM]['lines']
BEATS = np.array(h.GRID[FILM]['beat_times'])
SECS = h.GRID[FILM]['sections']

def F(sz, b=False): return ImageFont.truetype(h.FONTB if b else h.FONT, sz)
def canvas(col=(18, 17, 16)): im = Image.new('RGB', (W, H_), col); return im, ImageDraw.Draw(im)
def arr(im): return np.asarray(im.convert('RGB'), np.uint8)
def pl(q, i, at=0.5, w=W, hh=H_):
    a = h.plate(FILM, i, at, query=q)
    return Image.fromarray(a).resize((w, hh)) if (w, hh) != (W, H_) else Image.fromarray(a)
def curve(c, name, t0, t1):
    a = c[name + '_curve']; hs = c['hop_s']
    return a[int(t0 / hs):int(t1 / hs)]
def gray(im): return Image.fromarray(arr(im)).convert('L')

PUP, SINK, COMP, COFF = 'marionette puppet show', 'water draining down a sink', \
    '1950s electronic computer with blinking lights and an operator', 'a coffin carried into a church'


# ---------------------------------------------------------------- IOW:S049 Lumiere Cinematographe no. 8
def cell_IOW_S049(c):
    """One strip, three modes (camera / printer / projector) on the SAME perforation pitch.
    Frames on the strip = the marionette plate sampled at the four measured onsets H1,H2,H3,P
    (position in clip = onset/duration).  Active mode = section index mod 3 (measured section)."""
    im, d = canvas((10, 9, 8))
    times = HL + [P]
    fr = [pl(PUP, 2, round(0.1 + 0.8 * (tt - HL[0]) / (P - HL[0]), 3), 72, 54) for tt in times]
    mode = c['section'] % 3
    names = ['CAMERA (negative)', 'PRINTER (contact)', 'PROJECTOR (positive)']
    pitch = 62                                  # one transport pitch for all three modes (invariant)
    for m in range(3):
        x0 = 14 + m * 156
        on = (m == mode)
        d.rectangle([x0, 40, x0 + 140, 200], outline=(235, 190, 100) if on else (80, 75, 65), width=3 if on else 1)
        d.text((x0 + 4, 22), names[m], font=F(11, on), fill=(235, 190, 100) if on else (130, 125, 115))
        # the same strip runs vertically through each gate
        d.rectangle([x0 + 34, 44, x0 + 106, 196], fill=(30, 26, 20))
        for k in range(4):
            y = 48 + k * 37 - int(c['beat_phase'] * 37) % 37
            f = fr[k].resize((64, 32))
            if m == 0: f = Image.fromarray(255 - arr(f))           # camera: latent negative
            if m == 1:                                               # printer: negative over raw stock
                n = 255 - arr(f).astype(int); f = Image.fromarray(np.clip(255 - n * 0.9, 0, 255).astype(np.uint8))
            im.paste(f, (x0 + 38, y))
        for k in range(9):   # perforations, same pitch every mode
            yy = 46 + k * (pitch // 4)
            d.rectangle([x0 + 36, yy, x0 + 40, yy + 4], fill=(200, 190, 170))
            d.rectangle([x0 + 100, yy, x0 + 104, yy + 4], fill=(200, 190, 170))
        if m == 2 and on:    # projector beam onto a wall
            d.polygon([(x0 + 106, 110), (W - 4, 214), (W - 4, 266), (x0 + 106, 130)], fill=(60, 52, 36))
    big = fr[3].resize((150, 52))
    im.paste(big, (W - 156, 212)) if mode == 2 else im.paste(Image.fromarray(255 - arr(big)), (W - 156, 212))
    d.text((10, 4), 'serial 8: one gate, three operations, one perforation pitch', font=F(11, True), fill=(235, 205, 140))
    d.text((10, 206), f'section {c["section"]} mod 3 -> mode {mode}', font=F(10), fill=(190, 185, 175))
    d.text((10, 220), 'frames = plate @ H1 H2 H3 P', font=F(10), fill=(190, 185, 175))
    d.text((10, 234), f'crank = beat {c["beat_index"]} phase {c["beat_phase"]:.2f}', font=F(10), fill=(190, 185, 175))
    d.text((10, 250), 'visual model; no claim of historical operation', font=F(9), fill=(140, 135, 125))
    return arr(im)


# ---------------------------------------------------------------- IOW:S076 AlayaRenderer live neural bridge
def cell_IOW_S076(c):
    """Authoritative buffer = 6x6 room segmentation (tick = beat).  Generated appearance = archival texture
    per segment.  Latency budget: a tick whose onset exceeds budget drops to the native buffer
    (flat segment colour).  Dropped-tick log = the last 32 beats' onsets, measured."""
    im, d = canvas()
    tex = [arr(pl(q, i, .5, 60, 32)) for q, i in [(PUP, 2), (SINK, 3), (COMP, 1), (COFF, 0), (PUP, 3), (COMP, 5)]]
    k = c['beat_index']; bt = BEATS[max(0, k - 31):k + 1]
    hs = c['hop_s']; on = c['onset_curve']
    ons = np.array([on[min(len(on) - 1, int(b / hs)):min(len(on), int(b / hs) + 6)].max() for b in bt])
    budget = float(np.percentile(on, 95))
    drop = ons > budget
    cols = [(200, 60, 50), (60, 120, 200), (220, 190, 60), (80, 170, 90), (170, 90, 190), (230, 130, 50)]
    for r in range(6):
        for cc in range(6):
            x, y = 12 + cc * 62, 18 + r * 34; idx = r * 6 + cc
            native = drop[idx % len(drop)] if idx < len(drop) else False
            col = cols[(r + cc) % 6]
            if native:
                d.rectangle([x, y, x + 58, y + 30], fill=col)
                d.text((x + 3, y + 2), 'NATIVE', font=F(8), fill=(0, 0, 0))
            else:
                t = tex[(r + cc) % 6][:30, :58].astype(float)
                im.paste(Image.fromarray((t * .75 + np.array(col) * .25).astype(np.uint8)), (x, y))
            d.text((x + 3, y + 20), f'{idx:02d}', font=F(8), fill=(255, 255, 255))
    d.text((12, 2), f'tick {k}: buffer -> appearance; budget = onset p95 {budget:.2f}', font=F(10, True), fill=(235, 205, 140))
    x0 = 392
    d.text((x0, 18), 'DROP LOG', font=F(10, True), fill=(235, 190, 100))
    for j, (b, o, dr) in enumerate(zip(bt[-14:], ons[-14:], drop[-14:])):
        d.text((x0, 32 + j * 15), f'{b:6.2f} {"DROP" if dr else "ok"}', font=F(9), fill=(230, 90, 70) if dr else (150, 150, 140))
    d.text((12, 226), f'{int(drop.sum())}/{len(drop)} of last 32 ticks degraded to native buffer;', font=F(10), fill=(200, 195, 185))
    d.text((12, 240), 'tick order kept, identity drift logged, never hidden', font=F(10), fill=(200, 195, 185))
    d.text((12, 254), f'scratch at P={P}: generation lost, the bare segmentation remains', font=F(10), fill=(150, 145, 135))
    return arr(im)


# ---------------------------------------------------------------- IOW:S202 Oregon Experiment
def cell_IOW_S202(c):
    """Decision graph: proposals = the candidate inscriptions (lyrics 190.86 s) + the three "Here lies".
    Stakeholders = 6 subsidiaries + workers + patients.  A stakeholder authorises only if a timed lyric
    line voices them before t; silence is NOT consent.  'No.' (untimed) is recorded as dissent."""
    im, d = canvas((22, 24, 20))
    tl = [l for l in LINES if l.get('timed') and l['t0'] <= c['t']]
    text = ' '.join(l['text'].lower() for l in tl)
    stake = [('RAILROAD', 'railroad'), ('WORKERS', 'workers'), ('PATIENTS', 'patients'), ('MANAGERS', 'managers'),
             ('SUBSIDIARIES', 'subsidiaries'), ('DEPARTMENTS', 'department'), ('SHAREHOLDERS', 'shareholder'),
             ('UNDERTAKER', 'undertaker')]
    props = ['"Great Investor"', '"Financial Innovator"', '"Legendary Capital Allocator"', '"Here lies ..." x3']
    d.text((10, 4), 'pattern: incremental decision graph (no silence counts as yes)', font=F(11, True), fill=(235, 205, 140))
    for j, p in enumerate(props):
        y = 30 + j * 52
        d.rounded_rectangle([300, y, 472, y + 40], 6, outline=(220, 200, 150), fill=(40, 38, 30))
        d.text((306, y + 4), p, font=F(10, True), fill=(240, 230, 210))
        st = 'DISSENT: "No."' if j < 3 else 'UNRESOLVED'
        d.text((306, y + 22), st, font=F(10), fill=(230, 90, 70) if j < 3 else (230, 190, 90))
    nvoiced = 0
    for i, (lab, key) in enumerate(stake):
        y = 26 + i * 28
        hits = [l for l in tl if key in l['text'].lower()]; voiced = bool(hits); nvoiced += voiced
        d.rectangle([10, y, 22, y + 12], outline=(170, 170, 160))
        d.text((28, y - 1), lab, font=F(10, True), fill=(220, 215, 200) if voiced else (110, 108, 100))
        d.text((128, y - 1), (f'spoken ABOUT @{hits[0]["t0"]:.0f}s' if voiced else 'not mentioned') + ' | speaks: 0', font=F(9),
               fill=(200, 170, 120) if voiced else (150, 110, 100))
        for j in range(4):
            yy = 50 + j * 52
            for s in range(0, 70, 6): d.point((236 + s, y + 6 + (yy - y - 6) * s / 70), fill=(150, 150, 140))
    d.text((10, 238), f'{nvoiced}/8 spoken about in {len(tl)} timed lines, 0/8 ever speak:', font=F(10, True), fill=(230, 190, 90))
    d.text((10, 252), 'dotted = silence, recorded as NOT consent', font=F(10), fill=(170, 165, 150))
    d.text((300, 252), 'inscription: NOT AUTHORISED', font=F(10, True), fill=(230, 90, 70))
    return arr(im)


# ---------------------------------------------------------------- IOW:S254 BigGAN latent atlas (PCA stand-in)
def cell_IOW_S254(c):
    """A learned representation (PCA fitted on 12 archival frames: 6 sink, 6 puppet) and a trajectory
    sink -> puppet show through it.  Truncation psi = 1 - rms(t): loud -> faithful/narrow, quiet -> diverse.
    Every step kept; semantic jumps (largest step L2) flagged as retained failures."""
    im, d = canvas((12, 12, 14))
    X = []
    for q in (SINK, PUP):
        for i in range(6): X.append(np.asarray(gray(pl(q, i, .5, 64, 36)), float).ravel())
    X = np.array(X); mu = X.mean(0); U, S, Vt = np.linalg.svd(X - mu, full_matrices=False)
    Z = (X - mu) @ Vt.T
    za, zb = Z[3], Z[6 + 2]                     # sink drain -> puppet stage
    psi = float(np.clip(1 - c['rms'], .1, 1))
    steps = 8; imgs = []; prev = None; jumps = []
    for k in range(steps):
        a = k / (steps - 1); z = ((1 - a) * za + a * zb) * psi
        x = np.clip(mu + z @ Vt, 0, 255).reshape(36, 64)
        imgs.append(x)
        if prev is not None: jumps.append(float(np.abs(x - prev).mean()))
        prev = x
    J = int(np.argmax(jumps))
    for k, x in enumerate(imgs):
        t = Image.fromarray(x.astype(np.uint8)).resize((112, 63))
        xx, yy = 8 + (k % 4) * 118, 26 + (k // 4) * 92
        im.paste(t.convert('RGB'), (xx, yy))
        d.text((xx, yy + 65), f'a={k/(steps-1):.2f}', font=F(9), fill=(190, 185, 175))
        if k in (J, J + 1): d.rectangle([xx - 2, yy - 2, xx + 113, yy + 64], outline=(230, 90, 70), width=2)
    d.text((8, 4), 'latent walk: SINK -> PUPPET SHOW (PCA on 12 plates, pinned)', font=F(11, True), fill=(235, 205, 140))
    xs = np.linspace(8, 300, len(jumps)); m = max(jumps)
    for k in range(len(jumps) - 1):
        d.line([(xs[k], 262 - 40 * jumps[k] / m), (xs[k + 1], 262 - 40 * jumps[k + 1] / m)], fill=(230, 190, 90), width=2)
    d.text((310, 214), f'psi = 1 - rms = {psi:.2f}', font=F(10, True), fill=(230, 190, 90))
    d.text((310, 230), f'biggest jump a{J}->a{J+1}: kept', font=F(10), fill=(230, 90, 70))
    d.text((310, 246), 'linear distance != meaning', font=F(10), fill=(180, 175, 165))
    return arr(im)


# ---------------------------------------------------------------- IOW:S068 Muybridge motion survey
def cell_IOW_S068(c):
    """Twelve-frame card of the marionette plate; frame k is the plate sampled at a clip position
    derived from a MEASURED song time (H1..P spread across 12 slots); each slot carries the song time and
    its error bar (ASR prob -> +/- width).  A landmark (brightest-region centroid) is measured per frame
    and its trajectory traced on a numbered backdrop grid.  No invented shutter timing: uncertain
    intervals are hatched."""
    im, d = canvas((240, 236, 226))
    ts = np.linspace(HL[0], T_DEF, 12)
    def conf(t):
        j = int(np.argmin([abs(t - x) for x in HL + [P]])); return (HL_P + [0.84])[j]
    cent = []
    for k, t in enumerate(ts):
        f = pl(PUP, 3, round(0.1 + 0.8 * (t - ts[0]) / (ts[-1] - ts[0]), 3), 108, 60)
        g = np.asarray(f.convert('L'), float); thr = np.percentile(g, 92); yy, xx = np.nonzero(g >= thr)
        cx, cy = (xx.mean(), yy.mean()) if len(xx) else (54, 30)
        x0, y0 = 10 + (k % 4) * 116, 22 + (k // 4) * 80
        im.paste(f, (x0, y0)); cent.append((x0 + cx, y0 + cy))
        dd = ImageDraw.Draw(im)
        for gx in range(0, 108, 12): dd.line([(x0 + gx, y0), (x0 + gx, y0 + 60)], fill=(255, 255, 255), width=1)
        dd.ellipse([x0 + cx - 3, y0 + cy - 3, x0 + cx + 3, y0 + cy + 3], outline=(230, 40, 30), width=2)
        cf = conf(t); err = (1 - cf) * 1.5
        dd.text((x0, y0 + 61), f'{k+1:02d}  t={t:.2f}+/-{err:.2f}s', font=F(9), fill=(40, 35, 30))
        if cf < 0.5:
            for s in range(-60, 108, 9): dd.line([(x0 + s, y0 + 60), (x0 + s + 60, y0)], fill=(200, 60, 40), width=1)
    d.line(cent, fill=(230, 40, 30), width=1)
    d.text((10, 4), 'twelve-frame card: Here lies x3 -> puppet show (landmark measured per plate)', font=F(10, True), fill=(30, 25, 20))
    d.text((10, 256), 'hatched = interval timed from ASR p<0.5 (H1 0.18, H2 0.13): uncertain', font=F(9), fill=(150, 40, 30))
    return arr(im)


# ---------------------------------------------------------------- OUL:oucuipo palindromic tasting menu
def cell_OUL_oucuipo(c):
    """Five courses roast / steam / poach / steam / roast.  Course i and 6-i are lyric lines mirrored about
    the song's centre (duration/2); course 5 is the line at t_def, course 1 its mirror time.
    Hinge (poach) = the line at the centre.  Excluded family = RESPONSIBILITY: every sub-recipe word walked;
    a seeded stock containing it is rejected."""
    im, d = canvas((246, 240, 228))
    dur = c['duration']; mid = dur / 2
    def line_at(t):
        best = None
        for l in LINES:
            if l.get('timed'):
                dist = 0 if l['t0'] <= t <= l['t1'] else min(abs(t - l['t0']), abs(t - l['t1']))
                if best is None or dist < best[0]: best = (dist, l)
        return best[1]
    tq = [dur - c['t'], (dur - c['t'] + mid) / 2, mid, (c['t'] + mid) / 2, c['t']]
    tech = ['ROAST', 'STEAM', 'POACH', 'STEAM', 'ROAST']
    d.text((14, 6), 'MENU  -  palindromic, five courses, one exclusion', font=F(12, True), fill=(60, 30, 20))
    d.line([(14, 24), (466, 24)], fill=(120, 80, 60))
    banned = ('respons', 'blame', 'grievance', 'accountab')
    for i in range(5):
        l = line_at(tq[i]); y = 32 + i * 40
        txt = l['text'] if i < 4 else 'Ev-ev-everybody needs a puppet show.'
        tt = l['t0'] if i < 4 else P
        hit = any(b in txt.lower() for b in banned)
        d.text((14, y), f'{i+1}. {tech[i]}', font=F(11, True), fill=(150, 50, 30) if i == 2 else (60, 40, 30))
        d.text((96, y), txt[:62], font=F(10), fill=(40, 30, 25))
        d.text((96, y + 14), f'{tt:.2f}s  pair {i+1}<->{5-i}', font=F(9), fill=(120, 100, 90))
        if hit:
            d.text((330, y + 13), 'REJECTED: contains', font=F(9, True), fill=(180, 30, 20))
            d.text((420, y + 13), 'RESPONS.', font=F(9, True), fill=(180, 30, 20))
            d.line([(96, y + 7), (400, y + 7)], fill=(180, 30, 20), width=2)
    d.text((14, 236), f'hinge = song centre {mid:.1f}s: the buck turns ("passed"/"stuck")', font=F(10, True), fill=(150, 50, 30))
    d.text((14, 252), 'excluded family: responsibility, blame, grievance - walked through every stock', font=F(9), fill=(80, 60, 50))
    return arr(im)


# ---------------------------------------------------------------- IOW:S187 Playwright MCP
def cell_IOW_S187(c):
    """Two observation channels: pixels (archival puppet stage) vs accessibility snapshot built from
    cues.json (timed lines = exposed nodes, untimed = aria-hidden).  Action: getByRole('button',
    {name:'responsible'}) -> not found.  Locator for the lyric at t: harness returns the ASR line whose
    span (207.8-227.58) is stale vs the measured P - reported as STALE LOCATOR.  Visible success != state."""
    im, d = canvas((250, 250, 248))
    im.paste(pl(PUP, 2, .5, 220, 150), (8, 26))
    d.rectangle([8, 26, 228, 176], outline=(40, 40, 40))
    d.text((8, 6), 'screenshot', font=F(10, True), fill=(30, 30, 30))
    d.text((240, 6), 'accessibility snapshot (cues.json)', font=F(10, True), fill=(30, 30, 30))
    win = [l for l in LINES if (l.get('timed') and 160 <= l['t0'] <= c['t']) or (not l.get('timed'))][-11:]
    y = 24
    for l in win:
        hid = not l.get('timed')
        s = f'- text "{l["text"][:30]}"' if not hid else f'- [aria-hidden] {l["text"][:26]}'
        d.text((240, y), s, font=F(9), fill=(160, 160, 160) if hid else (20, 20, 120)); y += 14
    cur = c['lyric']
    d.rectangle([8, 184, 472, 264], fill=(28, 28, 32))
    rows = [("> getByRole('button', {name:'responsible'}).click()", (230, 200, 120)),
            ("  Error: locator resolved to 0 elements (35 rooms, 0 owners)", (240, 90, 80)),
            (f"> snapshot @ {c['t']:.2f}s -> \"{(cur or '')[:34]}\"", (230, 200, 120)),
            (f"  STALE: node span 207.80-227.58 but audio is at P={P} (puppet show)", (240, 90, 80)),
            ("  expect(page).toHaveText('healthy') PASS  |  owner == null FAIL", (150, 220, 150))]
    for j, (s, col) in enumerate(rows): d.text((14, 188 + j * 15), s, font=F(9), fill=col)
    return arr(im)


# ---------------------------------------------------------------- IOW:S256 Veo joint AV event lab
def cell_IOW_S256(c):
    """Three separate checks on one apparent event (the voice 'everybody needs a puppet show' + a puppet):
    SYNC = lag maximising xcorr of measured onset curve vs plate frame-difference curve (8 samples);
    SOURCE = who emits the sound (puppet has no mouth trace; turntable scratch is the source);
    SEMANTIC = 'puppet show' word vs image class.  Convincing sync does not establish source."""
    im, d = canvas((16, 16, 18))
    n = 8; ats = np.linspace(.2, .8, n)
    fr = [np.asarray(gray(pl(PUP, 3, round(a, 3), 96, 54)), float) for a in ats]
    vis = np.array([0] + [np.abs(fr[k] - fr[k - 1]).mean() for k in range(1, n)])
    oc = curve(c, 'onset', P - 1.0, P + 1.0); au = np.array([seg.max() for seg in np.array_split(oc, n)])
    vz, az = (vis - vis.mean()) / (vis.std() + 1e-9), (au - au.mean()) / (au.std() + 1e-9)
    lags = range(-3, 4); xc = [float(np.mean(vz * np.roll(az, L))) for L in lags]
    lag = list(lags)[int(np.argmax(xc))]
    for k in range(4):
        im.paste(Image.fromarray(fr[k * 2].astype(np.uint8)).convert('RGB').resize((112, 63)), (8 + k * 118, 22))
    d.text((8, 4), 'one apparent event, three independent checks', font=F(11, True), fill=(235, 205, 140))
    def lane(y, vals, col, lab):
        m = max(vals.max(), 1e-9)
        for k in range(len(vals)):
            x = 60 + k * 50; d.rectangle([x, y + 30 - 28 * vals[k] / m, x + 30, y + 30], fill=col)
        d.text((8, y + 10), lab, font=F(9, True), fill=col)
    lane(92, au, (230, 190, 90), 'AUDIO')
    lane(128, vis, (120, 180, 230), 'IMAGE')
    rows = [(f'SYNC      lag {lag:+d} slot (xcorr {max(xc):.2f})  -> plausible', (150, 220, 150)),
            ('SOURCE    puppet: no mouth/string trace; sound = turntable scratch  -> MISMATCH', (240, 90, 80)),
            ('SEMANTIC  word "puppet show" ~ image "marionette stage"  -> consistent', (150, 220, 150)),
            ('verdict: synchrony + meaning fake a cause. The puppet is dubbed.', (235, 205, 140))]
    for j, (s, col) in enumerate(rows): d.text((8, 174 + j * 22), s, font=F(10, j == 3), fill=col)
    return arr(im)


# ---------------------------------------------------------------- IOW:S116 Software (Burnham 1970)
def cell_IOW_S116(c):
    """Operational exhibition catalogue: each exhibit = device dependency + public claim + operating log.
    The log is real: measured onsets > p95 in the last 8 s.  The staged photo (archival plate) is labelled
    as NOT evidence of uptime.  The exhibit 'RESPONSIBLE PARTY' is an empty plinth: installation
    unavailable, kept explicit."""
    im, d = canvas((236, 234, 228))
    d.text((10, 4), 'SOFTWARE  -  operational catalogue, hall 10', font=F(12, True), fill=(20, 20, 20))
    # exhibit 1 : machine (staged photo)
    im.paste(pl(COMP, 1, .5, 150, 90), (10, 26)); d.rectangle([10, 26, 160, 116], outline=(0, 0, 0))
    d.text((10, 118), 'No.1 THE MACHINE', font=F(10, True), fill=(0, 0, 0))
    d.text((10, 132), 'staged photo, not uptime', font=F(9), fill=(170, 40, 30))
    # exhibit 2 : operating log
    oc = c['onset_curve']; hs = c['hop_s']; seg = oc[int((c['t'] - 8) / hs):int(c['t'] / hs)]
    thr = np.percentile(oc, 95); ev = [(c['t'] - 8 + i * hs) for i in range(1, len(seg) - 1)
                                       if seg[i] > thr and seg[i] >= seg[i - 1] and seg[i] >= seg[i + 1]]
    d.rectangle([170, 26, 320, 116], fill=(250, 250, 246), outline=(0, 0, 0))
    for j, e in enumerate(ev[:7]): d.text((176, 30 + j * 12), f'{e:7.2f}s  event', font=F(9), fill=(20, 20, 20))
    d.text((170, 118), 'No.2 OPERATING LOG', font=F(10, True), fill=(0, 0, 0))
    d.text((170, 132), f'{len(ev)} onsets > p95, last 8 s', font=F(9), fill=(60, 60, 60))
    # exhibit 3 : empty plinth
    d.rectangle([360, 70, 440, 116], fill=(250, 250, 250), outline=(0, 0, 0))
    for s in range(0, 80, 6): d.line([(360 + s, 26), (360 + s, 66)], fill=(220, 218, 210))
    d.text((330, 118), 'No.3 RESPONSIBLE PARTY', font=F(10, True), fill=(0, 0, 0))
    d.text((330, 132), 'INSTALLATION UNAVAILABLE', font=F(9, True), fill=(170, 40, 30))
    rows = ['dependency: turntable, sampler, master 10.ogg (present)  |  dependency: owner (absent)',
            'public claim: "the machine remained the same" (170.22 s)  -  logged, not verified',
            'visitor event: "Here lies" x3 at 215.81 / 217.29 / 220.36 s (ASR, low confidence)',
            'missing exhibits remain listed; no photo of No.3 will be substituted']
    for j, s in enumerate(rows): d.text((10, 160 + j * 18), s, font=F(9), fill=(30, 30, 30))
    d.line([(10, 236), (470, 236)], fill=(0, 0, 0))
    d.text((10, 242), 'after Software, Jewish Museum 1970: the catalogue records behaviour, not objects', font=F(9), fill=(90, 90, 90))
    return arr(im)


# ---------------------------------------------------------------- OUL:ougrapo five primitives, two posters
def cell_OUL_ougrapo(c):
    """Identical locked copy (three lyric blocks), identical 12x18 grid, palette, font; vocabulary =
    circle, rectangle, triangle, line, arc - all five in each poster.  Poster A puts HERE LIES first,
    Poster B puts PUPPET SHOW first.  Live poster chosen by measured time: t < P -> A, t >= P -> B."""
    im, d = canvas((30, 28, 26))
    live = 1 if c['t'] >= P else 0
    copy = ['HERE LIES', 'EVERYBODY NEEDS A PUPPET SHOW', 'THIS A SINK']
    for k in range(2):
        x0 = 20 + k * 240; pw, ph = 200, 246; cell = pw / 12
        bg = (236, 228, 210)
        d.rectangle([x0, 10, x0 + pw, 10 + ph], fill=bg)
        def gx(i): return x0 + i * cell
        def gy(j): return 10 + j * ph / 18
        red, blk = (200, 50, 40), (25, 25, 25)
        if k == 0:
            d.rectangle([gx(1), gy(1), gx(11), gy(7)], fill=blk)                  # rectangle: slab
            d.text((gx(1.5), gy(2.3)), copy[0], font=F(26, True), fill=bg)
            d.polygon([(gx(9), gy(15)), (gx(11), gy(15)), (gx(10), gy(13))], fill=red)  # triangle small
            d.ellipse([gx(1), gy(13), gx(3), gy(15)], outline=blk, width=2)         # circle: drain
            for s in range(3): d.line([(gx(5 + s), gy(9)), (gx(5 + s), gy(12))], fill=blk, width=1)  # line
            d.arc([gx(4), gy(15), gx(8), gy(17.5)], 0, 180, fill=red, width=3)       # arc: trap
            d.text((gx(1), gy(9)), copy[1], font=F(7), fill=blk)
            d.text((gx(1), gy(16)), copy[2], font=F(8, True), fill=blk)
        else:
            d.polygon([(gx(1), gy(9)), (gx(11), gy(9)), (gx(6), gy(1))], fill=red)  # triangle: stage
            for s in range(5): d.line([(gx(6), gy(0.4)), (gx(2 + 2 * s), gy(7))], fill=blk, width=1)  # lines: strings
            d.text((gx(0.8), gy(9.6)), 'EVERYBODY NEEDS', font=F(17, True), fill=blk)
            d.text((gx(0.8), gy(11)), 'A PUPPET SHOW', font=F(20, True), fill=red)
            d.text((gx(8.5), gy(14)), copy[0], font=F(7), fill=blk)
            d.rectangle([gx(8.3), gy(13.7), gx(11.3), gy(15)], outline=blk)          # rectangle small
            d.ellipse([gx(1), gy(15), gx(2.5), gy(16.5)], fill=blk)                  # circle
            d.arc([gx(3), gy(15), gx(6), gy(17.5)], 0, 180, fill=blk, width=2)       # arc
            d.text((gx(1), gy(16.8)), copy[2], font=F(7), fill=blk)
        if k != live:
            ov = Image.new('RGB', (pw + 1, ph + 1), (30, 28, 26))
            im.paste(Image.blend(im.crop((x0, 10, x0 + pw + 1, 10 + ph + 1)), ov, .55), (x0, 10)); d = ImageDraw.Draw(im)
        d.text((x0 + pw + 4, 14), 'A' if k == 0 else 'B', font=F(14, True), fill=(235, 190, 100) if k == live else (90, 85, 80))
    d.text((8, 261), f't={c["t"]:.2f} >= P={P} -> poster B live (first read: PUPPET SHOW); A (first read: HERE LIES) retired', font=F(7), fill=(200, 195, 185))
    return arr(im)


# ---------------------------------------------------------------- IOW:S257 ImageBind cross-modal testbed
def cell_IOW_S257(c):
    """Shared-embedding retrieval with an evidence-loss audit.  Query (text modality) = the measured line at
    P; retrieval = the archive's own text->video search (harness.search) - the only shared embedding we
    have.  Hard negative query = 'Here lies' (grave/coffin semantics).  Audit lists what the text
    embedding cannot carry from the audio: the stutter 'Ev-ev-ev', the scratch, the 154 BPM."""
    im, d = canvas((14, 14, 16))
    qa, qb = 'everybody needs a puppet show', 'here lies'
    d.text((8, 4), 'cross-modal retrieval: lyric -> archive (shared embedding)', font=F(11, True), fill=(235, 205, 140))
    for r, q in enumerate([qa, qb]):
        y = 24 + r * 98
        d.text((8, y), f'q{r+1} "{q}"', font=F(10, True), fill=(230, 190, 90))
        hits = h.plates(FILM, q)[:4]
        for k in range(min(4, len(hits))):
            x = 8 + k * 116
            if r == 0 and k == 2:   # amateur footage with identifiable private individuals: withheld
                d.rectangle([x, y + 16, x + 108, y + 76], outline=(120, 120, 110))
                d.text((x + 6, y + 38), 'withheld: private', font=F(8), fill=(160, 155, 145))
                d.text((x + 6, y + 50), 'individuals', font=F(8), fill=(160, 155, 145))
            else: im.paste(pl(q, k, .5, 108, 60), (x, y + 16))
            d.text((x, y + 78), f'#{k+1} {hits[k].get("title","")[:18]}', font=F(8), fill=(200, 195, 185))
    d.text((8, 222), 'similarity != identity: q2 finds intertitles that say "here", not a grave', font=F(10), fill=(240, 90, 80))
    d.text((8, 238), f'LOST in text: stutter "Ev-ev-ev", scratch at {P}s, {c["tempo"]:.0f} BPM, the irony', font=F(10), fill=(200, 195, 185))
    d.text((8, 254), 'source audio kept native (master untouched); retrieval is candidate only', font=F(9), fill=(140, 135, 125))
    return arr(im)


# ---------------------------------------------------------------- IOW:S134 Emulation-as-a-Service
def cell_IOW_S134(c):
    """Emulated environment registry entry for 'the machine': image = archival computer plate inside a
    CRT, media hash = real md5 of the master (measured), boot log = measured section boundaries,
    dependency check: OWNER missing.  Boot success is printed and explicitly NOT preservation."""
    im, d = canvas((40, 40, 44))
    md5 = hashlib.md5(open(f'{h.ROOT}/.masters/10.ogg', 'rb').read()).hexdigest()
    d.rounded_rectangle([6, 6, 474, 264], 10, fill=(200, 196, 186))
    d.rectangle([6, 6, 474, 22], fill=(60, 70, 110))
    d.text((12, 8), 'EaaS session  env:unaccountability-machine-1954  [network isolated]', font=F(10, True), fill=(255, 255, 255))
    crt = pl(COMP, 5, .5, 200, 130)
    crt = Image.fromarray((arr(crt).astype(float) * np.array([.6, 1.0, .6])).astype(np.uint8))
    im.paste(crt, (14, 30)); d.rectangle([14, 30, 214, 160], outline=(0, 0, 0), width=2)
    log = [f'{s["t0"]:7.2f} section {i} up ({s["mean_db"]} dB)' for i, s in enumerate(SECS) if s['t0'] <= c['t']]
    d.rectangle([222, 30, 466, 160], fill=(10, 14, 10))
    for j, s in enumerate(log[-9:]): d.text((228, 34 + j * 14), s, font=F(9), fill=(120, 230, 120))
    rows = [(f'media hash  md5 {md5[:16]}...  unmodified', (20, 20, 20)),
            ('dependency  turntable OK  sampler OK  railroad OK  cash-riser OK', (20, 20, 20)),
            ('dependency  responsibility.lib   NOT FOUND (no image provides it)', (170, 30, 20)),
            ('rights      archival plate: candidate, unchecked', (120, 80, 20)),
            (f'BOOT OK @ {c["t"]:.2f}s   !=   preservation complete', (170, 30, 20))]
    for j, (s, col) in enumerate(rows): d.text((14, 168 + j * 18), s, font=F(10, j == 4), fill=col)
    return arr(im)


# ---------------------------------------------------------------- IOW:S209 Gibson perceptual constancy
def cell_IOW_S209(c):
    """The 6-storey stack (cup on roof, sink in basement) on a Gibson texture-gradient ground, seen from 3
    viewpoints; yaw of view k = (k-1)*40deg + 20deg*beat_phase, elevation 8/22/40 deg (beat_phase measured).
    For each view two relations are computed from the projection: ORDER (cup above sink in image y) and
    APPARENT AREA of the office window.  Physical invariance logged separately from perceived constancy
    (no participant data, so no perception claim)."""
    im, d = canvas((222, 220, 212))
    sizes, orders = [], []
    for k in range(3):
        sub = Image.new('RGB', (156, 210), (222, 220, 212)); sd = ImageDraw.Draw(sub)
        yaw = np.radians((k - 1) * 40 + 20 * c['beat_phase']); pit = np.radians([8, 22, 40][k]); D, f = 8.0, 300
        def proj(x, y, z):
            xr = x * np.cos(yaw) + z * np.sin(yaw); zr = -x * np.sin(yaw) + z * np.cos(yaw)
            y0 = y - 1.5
            yp = y0 * np.cos(pit) - zr * np.sin(pit); zp = y0 * np.sin(pit) + zr * np.cos(pit) + D
            return 78 + f * xr / zp, 110 - f * yp / zp
        for g in np.arange(-2, 2.01, .4):   # texture gradient: equal ground spacing, shrinking in the image
            sd.line([proj(-2, 0, g), proj(2, 0, g)], fill=(150, 145, 130)); sd.line([proj(g, 0, -2), proj(g, 0, 2)], fill=(150, 145, 130))
        w2, d2 = .6, .4
        for s in range(6):
            y0, y1 = s * .5, s * .5 + .5
            side = [proj(w2, y0, -d2), proj(w2, y0, d2), proj(w2, y1, d2), proj(w2, y1, -d2)]
            front = [proj(-w2, y0, -d2), proj(w2, y0, -d2), proj(w2, y1, -d2), proj(-w2, y1, -d2)]
            sd.polygon(side, outline=(40, 40, 40), fill=(170, 160, 140))
            sd.polygon(front, outline=(40, 40, 40), fill=(205, 195, 175))
        top = [proj(-w2, 3, -d2), proj(w2, 3, -d2), proj(w2, 3, d2), proj(-w2, 3, d2)]
        sd.polygon(top, outline=(40, 40, 40), fill=(230, 225, 210))
        o = [proj(.15, 2.6, -d2), proj(.5, 2.6, -d2), proj(.5, 2.9, -d2), proj(.15, 2.9, -d2)]
        sd.polygon(o, fill=(160, 40, 30))
        xs, ys = [p[0] for p in o], [p[1] for p in o]
        sizes.append(0.5 * abs(sum(xs[i] * ys[(i + 1) % 4] - xs[(i + 1) % 4] * ys[i] for i in range(4))))
        cup = proj(0, 3.25, 0); snk = proj(0, 0.12, -d2 - .2)
        sd.polygon([(cup[0] - 7, cup[1] - 8), (cup[0] + 7, cup[1] - 8), (cup[0] + 4, cup[1] + 4), (cup[0] - 4, cup[1] + 4)], fill=(230, 180, 40))
        sd.ellipse([snk[0] - 8, snk[1] - 4, snk[0] + 8, snk[1] + 4], fill=(40, 60, 120))
        orders.append(cup[1] < snk[1])
        im.paste(sub, (4 + k * 158, 14))
        d.text((8 + k * 158, 2), f'view {k+1}: yaw {np.degrees(yaw):+.0f} elev {np.degrees(pit):.0f}', font=F(9, True), fill=(40, 40, 40))
    d.text((8, 226), f'ORDER cup-above-sink holds {sum(orders)}/3 views  (physical invariant)', font=F(10, True), fill=(30, 90, 40))
    d.text((8, 242), f'office window apparent area {min(sizes):.0f}..{max(sizes):.0f} px^2  (varies x{max(sizes)/max(min(sizes),1):.1f})', font=F(10), fill=(150, 40, 30))
    d.text((8, 256), 'perceived constancy: untested - no participants, no claim', font=F(9), fill=(90, 90, 90))
    return arr(im)


# ---------------------------------------------------------------- IOW:S227 Frasca simulation vs narrative
def cell_IOW_S227(c):
    """Same narrative surface (identical caption: the measured line at 165.48 s), two rule sets simulated
    over the same hierarchy (Omaha / 6 subsidiaries / 18 departments) for n = beat_index steps, with
    per-step load = rms at that beat.  Rule A (song): blame moves down, cash moves up.  Rule B: whoever
    receives blame keeps it and passes it up.  Event traces diverge; the caption does not."""
    im, d = canvas((20, 22, 24))
    cap = [l['text'] for l in LINES if l.get('t0') == 165.48][0]
    hs = c['hop_s']; rms = c['rms_curve']
    load = np.array([rms[min(len(rms) - 1, int(b / hs))] for b in BEATS[:c['beat_index'] + 1]])
    def sim(rule):
        L = np.zeros(3); C = np.zeros(3)   # level 0 Omaha, 1 subs, 2 depts: blame L, cash C
        for x in load:
            if rule == 'A': L[2] += x; C[0] += x * .9; C[2] += x * .1
            else:           L[0] += x * .7; L[1] += x * .3; C[0] += x * .5; C[1] += x * .3; C[2] += x * .2
        return L / L.sum(), C / C.sum()
    for k, rule in enumerate('AB'):
        x0 = 8 + k * 236; Lb, Cs = sim(rule)
        d.rectangle([x0, 22, x0 + 228, 200], outline=(120, 120, 110))
        d.text((x0 + 6, 26), 'RULE A: blame down, cash up' if rule == 'A' else 'RULE B: the buck stops here',
               font=F(10, True), fill=(235, 205, 140))
        labs = ['OMAHA', '6 SUBS', '18 DEPTS']
        for lv in range(3):
            y = 54 + lv * 46
            d.text((x0 + 6, y + 6), labs[lv], font=F(9, True), fill=(200, 195, 185))
            d.rectangle([x0 + 70, y, x0 + 70 + int(150 * Lb[lv]), y + 14], fill=(200, 70, 60))
            d.rectangle([x0 + 70, y + 18, x0 + 70 + int(150 * Cs[lv]), y + 32], fill=(220, 190, 70))
        d.text((x0 + 6, 186), f'blame@Omaha {Lb[0]*100:.0f}%  cash@Omaha {Cs[0]*100:.0f}%', font=F(9), fill=(200, 195, 185))
    d.text((8, 4), f'n = {len(load)} beats, load = rms per beat (measured)', font=F(10), fill=(170, 165, 155))
    d.rectangle([8, 208, 472, 248], fill=(235, 230, 215))
    d.text((14, 214), 'same caption on both:', font=F(9), fill=(80, 70, 60))
    d.text((14, 228), cap, font=F(10, True), fill=(20, 20, 20))
    d.text((8, 254), 'red = blame, gold = cash. Same story, different rules, different machines', font=F(9), fill=(170, 165, 155))
    return arr(im)


# ---------------------------------------------------------------- IOW:S263 Contaminant Drifts
def cell_IOW_S263(c):
    """Three cinematic relations of this film compiled to three mechanics, each with an action/state graph;
    distinctness = 1 - Jaccard of edge sets (must be > 0.5 or the level is a reskin).  Live level at t_def
    = SLACK STRINGS: the player's inputs are wired to the puppet until P; after P, input edges go nowhere."""
    im, d = canvas((16, 18, 22))
    G = {'CUTAWAY (knight tour)': {('idle', 'enter room'), ('enter room', 'read card'), ('read card', 'L-jump'), ('L-jump', 'enter room')},
         'FLUSH (foot on scratch)': {('idle', 'hold blame'), ('hold blame', 'stomp on beat'), ('stomp on beat', 'blame falls'), ('blame falls', 'idle')},
         'SLACK STRINGS': {('idle', 'pull string'), ('pull string', 'puppet moves'), ('puppet moves', 'idle'), ('pull string', 'nothing')}}
    names = list(G)
    d.text((8, 4), 'cinema -> play: three relations, three mechanics, distinctness test', font=F(11, True), fill=(235, 205, 140))
    for i, n in enumerate(names):
        y = 26 + i * 40
        d.text((8, y), n, font=F(10, True), fill=(230, 190, 90) if i == 2 else (180, 175, 165))
        d.text((8, y + 14), '  '.join(f'{a}>{b}' for a, b in sorted(G[n]))[:70], font=F(8), fill=(150, 150, 145))
    d.text((300, 26), 'distinct (1-J)', font=F(9, True), fill=(200, 195, 185))
    for i in range(3):
        for j in range(3):
            a, b = G[names[i]], G[names[j]]; v = 1 - len(a & b) / len(a | b)
            d.rectangle([300 + j * 34, 40 + i * 24, 330 + j * 34, 60 + i * 24], fill=(int(40 + 180 * v), 60, 60))
            d.text((304 + j * 34, 44 + i * 24), f'{v:.2f}', font=F(8), fill=(255, 255, 255))
    # live level: slack strings
    lv = pl(PUP, 2, .5, 300, 100); im.paste(lv, (8, 148))
    slack = max(0.0, (c['t'] - P) / 0.375)
    for k in range(6):
        x = 40 + k * 45; d.line([(x, 148), (x + 10 * slack, 200 + 20 * min(slack, 1))], fill=(240, 240, 230), width=1)
    d.rectangle([318, 148, 472, 248], outline=(120, 120, 110))
    keys = ['<-', '->', 'UP', 'DN']
    for k, kk in enumerate(keys):
        d.rectangle([326 + k * 36, 160, 356 + k * 36, 186], outline=(200, 195, 185))
        d.text((330 + k * 36, 166), kk, font=F(10, True), fill=(200, 195, 185))
        d.line([(341 + k * 36, 186), (341 + k * 36, 206)], fill=(240, 90, 80))
        d.text((334 + k * 36, 206), 'x', font=F(10, True), fill=(240, 90, 80))
    d.text((326, 226), f'slack {slack:.2f} beats past P', font=F(9), fill=(240, 90, 80))
    d.text((8, 252), 'live level: input edge pull->moves cut at P; only pull->nothing remains', font=F(9), fill=(200, 195, 185))
    return arr(im)


CELLS = [
    ('IOW:S049', cell_IOW_S049), ('IOW:S076', cell_IOW_S076), ('IOW:S202', cell_IOW_S202),
    ('IOW:S254', cell_IOW_S254), ('IOW:S068', cell_IOW_S068), ('OUL:oucuipo', cell_OUL_oucuipo),
    ('IOW:S187', cell_IOW_S187), ('IOW:S256', cell_IOW_S256), ('IOW:S116', cell_IOW_S116),
    ('OUL:ougrapo', cell_OUL_ougrapo), ('IOW:S257', cell_IOW_S257), ('IOW:S134', cell_IOW_S134),
    ('IOW:S209', cell_IOW_S209), ('IOW:S227', cell_IOW_S227), ('IOW:S263', cell_IOW_S263),
]


def _m(title, family, says, mech, inp, st, why): return dict(title=title, family=family, says=says, mechanism_on_song=mech, measured_inputs=inp, strength=st, why=why)

META = {
 'IOW:S049': _m('Lumiere Cinematographe serial no. 8 (REVERSIBLE CINEMA APPARATUS)', 'archive',
   'Camera, printer, projector are three modes of one apparatus on one film substrate; mode changes must keep transport compatible.',
   'One strip runs through three gates at one perforation pitch: the puppet plate at H1,H2,H3,P is captured as negative, contact-printed, projected. Active gate = measured section mod 3; crank = beat phase.',
   ['section index', 'beat_index/beat_phase', 'H1-H3,P (LOOKS.md)', 'plate: marionette puppet show #2'], 2,
   'Structurally the lineage (shared substrate, mode switch, invariant pitch) and archival; but the song-side meaning (record/print/project the puppet show) is thin, and only one mode is live per section.'),
 'IOW:S076': _m('AlayaRenderer-Flash (LIVE NEURAL RENDER BRIDGE)', 'world',
   'Authoritative state buffers drive generated appearance; keep tick order, log drops, degrade to native buffer past latency budget.',
   'The 36-room segmentation buffer is authoritative; archival texture is the "generated" appearance. Any beat whose onset exceeds the budget (song onset p95) drops that room to its flat native segment colour, logged by time.',
   ['onset curve at last 32 beats', 'beat_times', 'onset p95 budget', '6 archival plates'], 2,
   'Drop/fallback logic is the lineage and is measured, and the scratch storm literally strips the render to the bare buffer; no real neural model, so "generation" is a texture stand-in (stated).'),
 'IOW:S202': _m('The Oregon Experiment (INCREMENTAL PARTICIPATORY DESIGN)', 'physical',
   'Design as a revisable decision graph tracking participation and dissent; silence is never consent.',
   'The candidate inscriptions (190.86 s) and "Here lies" x3 are proposals; 8 stakeholders are checked against every timed line up to t: all are spoken ABOUT, none ever speaks, so their silence cannot authorise anything. The singer\'s "No." is the only recorded dissent. Inscription NOT AUTHORISED.',
   ['cues.json timed lines <= t (first-mention times)', 'untimed "No." line'], 3,
   'The lineage\'s core rule (silence != consent) is exactly the song\'s accusation; the graph is computed from the lyric record, and it could not belong to another lineage.'),
 'IOW:S254': _m('BigGAN latent interpolation (LATENT TRANSITION ATLAS)', 'creative',
   'Walk a learned latent space; truncation trades fidelity for diversity; linear distance != meaning; keep failures.',
   'A pinned PCA latent learned from 12 archival frames (6 sink, 6 puppet) walked SINK -> PUPPET SHOW in 8 steps; truncation psi = 1 - rms(t); the largest step-to-step jump is flagged and kept.',
   ['rms at t', '12 plates (sink, marionette)'], 1,
   'Mechanism is honest (learned basis, truncation, retained discontinuity) but PCA on 12 frames is a weak stand-in for a GAN, and the image reads as a crossfade.'),
 'IOW:S068': _m('Sallie Gardner at a Gallop (CHRONOPHOTOGRAPHIC MOTION SURVEY)', 'archive',
   'Make sequential photographs measurable: frame intervals, landmarks, trajectory; no invented shutter timing, report error bounds.',
   'A twelve-frame card of the marionette plate spanning H1..t_def; each slot carries its song time with an error bar from the ASR confidence; a brightest-region landmark is measured per frame and its trajectory traced over a numbered backdrop; intervals timed from p<0.5 words are hatched.',
   ['H1-H3,P + ASR probs 0.18/0.13/0.84', 'plate marionette #3 at 12 positions', 'pixel landmark centroid'], 3,
   'The card makes the film\'s weakest measurement (the untimed "Here lies") visible as uncertainty instead of hiding it; it is the Muybridge operation, not a filter.'),
 'OUL:oucuipo': _m('Oucuipo: a palindromic tasting menu', 'oulipo/cuisine',
   'Five courses roast/steam/poach/steam/roast; course i mirrors 6-i; one ingredient family excluded through every sub-recipe; centre is the hinge.',
   'Courses are timed lyric lines mirrored about the song centre (139.1 s): course 5 = puppet show at P, course 1 = the line at duration - t (A throne without a throne\'s complications). The hinge falls on "the buck gets passed, but the bucks get stuck" - the line where direction reverses. Excluded family = responsibility/blame/grievance; courses that contain it are rejected.',
   ['duration', 't', 'cues.json t0/t1', 'P'], 2,
   'The measured palindrome hinge landing on the reversal line is a real find; but the exclusion ledger rejects nothing at t_def (the mirrored lines happen to be clean), so the test is shown passing, not biting.'),
 'IOW:S187': _m('Playwright MCP (BROWSER STATE OPERATOR)', 'engineering',
   'Pixels and the accessibility tree are two worlds; typed actions; assert state beyond visible success; recover from stale locators.',
   'Screenshot = archival puppet stage; snapshot = cues.json, untimed lines aria-hidden. getByRole("button",{name:"responsible"}) resolves to 0 elements; the harness locator at t returns the ASR line spanning 207.80-227.58 although audio is at P: STALE. Visible "healthy" passes, owner==null fails.',
   ['cues.json timed flags', 'ctx lyric at t (stale span)', 'P', 'plate marionette #2'], 3,
   'The stale locator is real and measured (the harness really reports the wrong line at t_def); the machine-readable tree literally cannot see "Here lies" x3.'),
 'IOW:S256': _m('Veo audiovisual generation experiments (JOINT AUDIOVISUAL EVENT LAB)', 'cinema',
   'Check synchrony, source identity, semantic consistency separately; convincing sync is not causation.',
   'The puppet plus "everybody needs a puppet show": SYNC by xcorr of the measured onset curve (P +/- 1 s) against the plate frame-difference curve; SOURCE fails (turntable scratch, puppet has no mouth); SEMANTIC passes. The puppet is dubbed - the song\'s own thesis.',
   ['onset curve P-1..P+1', '8 frame differences of marionette plate #3'], 2,
   'Three-lane audit is the lineage; but the plate is not the actual picture-track, so the sync number is a demo of the test, not a finding.'),
 'IOW:S116': _m('Software, Jewish Museum 1970 (INFORMATION EXHIBIT OPERATIONS)', 'archive',
   'Catalogue each information artwork by behaviour, dependencies and operating log; missing installations stay explicit; staged photos are not uptime.',
   'Hall 10 catalogue: No.1 THE MACHINE (archival computer plate labelled "staged photo, not uptime"), No.2 OPERATING LOG (onsets > p95 in last 8 s, real), No.3 RESPONSIBLE PARTY: empty plinth, INSTALLATION UNAVAILABLE, no substitute photo.',
   ['onset curve last 8 s, p95', 'H1-H3', 'plate computer #1'], 2,
   'The empty plinth is precise to Burnham\'s brief and to the song; the cell is mostly typographic, so it rests on captions.'),
 'OUL:ougrapo': _m('Ougrapo: five primitives, two poster hierarchies', 'oulipo/graphic',
   'Same locked copy, grid, palette; only circle, rectangle, triangle, line, arc; two layouts give different first reads.',
   'Copy = HERE LIES / EVERYBODY NEEDS A PUPPET SHOW / THIS A SINK, all five primitives in both (slab, drain circle, stage triangle, string lines, trap arc). Poster A gives HERE LIES first read; B gives PUPPET SHOW. Live poster switches at measured P.',
   ['t vs P'], 2,
   'Constraint fully honoured and the P switch is the defining-passage turn; input is a single threshold, and no timed first-read test was run.'),
 'IOW:S257': _m('ImageBind (CROSS MODAL RETRIEVAL TESTBED)', 'engineering',
   'A shared embedding retrieves across modalities but drops modality-specific information; similarity != identity; audit the loss.',
   'The lyric at P queried through the archive\'s own text->video embedding (harness.search); a "Here lies" hard negative retrieves intertitles that say "here", not a grave; the audit lists what text cannot carry: the stutter, the scratch at P, 154 BPM, the irony.',
   ['harness.plates(query)', 'P', 'tempo'], 2,
   'A real retrieval run with a real hard-negative failure; one hit withheld (private individuals). Weakness: no audio embedding, so the cross-modal loss is asserted, not measured.'),
 'IOW:S134': _m('Emulation-as-a-Service (EMULATED ENVIRONMENT REGISTRY)', 'archive',
   'Run software in recoverable historical environments; boot success is not preservation; hash media, label missing parts and rights.',
   'The machine as an EaaS session: CRT = archival computer plate, boot log = measured section boundaries and dB, media hash = real md5 of the master, dependency responsibility.lib NOT FOUND; BOOT OK != preservation complete.',
   ['md5 of .masters/10.ogg', 'beatgrids sections t0/mean_db', 'plate computer #5'], 2,
   'Every number is measured and the "boots fine, missing responsibility" joke is the lineage\'s own distinction; visually a UI mock.'),
 'IOW:S209': _m('The Perception of the Visual World, Gibson 1950 (PERCEPTUAL CONSTANCY LAB)', 'world',
   'Which relations survive viewpoint change; separate physical invariance from perceived constancy; no perception claim without participants.',
   'The 6-storey stack on a texture-gradient ground from three viewpoints (yaw from beat phase): computed ORDER cup-above-sink holds 3/3 (invariant: profit up, blame down survives any view), apparent area of the office window varies; constancy untested.',
   ['beat_phase'], 1,
   'Gibson\'s texture gradient and invariant-vs-view split are there and the order invariant is the song\'s claim; but the only measured song input is beat phase.'),
 'IOW:S227': _m('Simulation versus Narrative, Frasca 2003 (SIMULATION RHETORIC LAB)', 'world',
   'Different rules under the same narrative surface produce different rhetoric; separate simulated assumptions from reality.',
   'Identical caption (165.48 s "the managers passed the blame") over two simulations of Omaha/6 subs/18 depts for 572 beats, load = rms per beat: Rule A (song) ends blame@Omaha 0% cash 90%; Rule B (buck stops) ends 70%/50%.',
   ['rms at every beat to t', 'beat_index', 'cues line 165.48'], 3,
   'The image is the lineage\'s argument made literal and fed by the song\'s own energy; it states the song\'s accusation as a rule, not a story.'),
 'IOW:S263': _m('Contaminant Drifts (CINEMA TO PLAY VARIANT STUDIO)', 'world',
   'Compile cinematic relations into distinct mechanics; test that action/state graphs differ, not one loop reskinned.',
   'Three relations of this film (knight-tour cutaway, flush-on-scratch, slack strings) as action/state graphs with a 1-Jaccard distinctness matrix (all 1.00); live level = SLACK STRINGS, inputs cut at P, slack in beats past P.',
   ['t - P', 'plate marionette #2'], 1,
   'Right mechanism, but the graphs are hand-authored and the distinctness test is trivially passed; needs real playtraces to bite.'),
}

if __name__ == '__main__':
    import math
    pool = json.load(open('/home/user/moto/scion/the-accountability-sink/sweep/pools.json'))['pools'][FILM]
    half = pool[math.ceil(len(pool) / 2):]
    assert sorted(half) == sorted(i for i, _ in CELLS), (half, [i for i, _ in CELLS])
    c = h.ctx(FILM, T_DEF)
    meta = META
    out, rows = [], []
    for sid, fn in CELLS:
        img = fn(c); assert img.shape == (H_, W, 3), sid
        m = meta[sid]
        out.append(dict(img=img, id=sid, name=h.CAT.get(sid, {}).get('title', m['title'])[:40], says=m['says'],
                        note=f's{m["strength"]}'))
        rows.append(dict(id=sid, title=m['title'], family=m['family'], says=m['says'],
                         mechanism_on_song=m['mechanism_on_song'], measured_inputs=m['measured_inputs'],
                         t=round(T_DEF, 3), strength=m['strength'], why=m['why']))
    h.grid(out, '/home/user/moto/scion/the-accountability-sink/sweep/10/singles-b.jpg',
           'Film 10 · The Unaccountability Machine (1) · singles b (15)',
           f't_def = {T_DEF:.2f} s = P+0.5 (P = measured "puppet show" onset 223.89 s, low confidence; LOOKS.md)')
    json.dump(rows, open('/home/user/moto/scion/the-accountability-sink/sweep/10/singles-b.json', 'w'), indent=1, ensure_ascii=False)
    print('ok', len(rows))
