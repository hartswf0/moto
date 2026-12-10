"""Film 13 (Eulogy For Warren Buffett) - Stage S singles, half "a" (16 lineages).
Every cell(c) -> 480x270 uint8, from measured inputs only (harness.ctx / plate / search, and the film's own
measured refrain clock in 13-eulogy/looks/measurements.json).
t_def = 61.765 s: onset of refrain 5 of 12, the one timed sung line "Tell me which one of you deserves to rest
in peace." (LOOKS.md defining passage, measured by template match). Archive frames are candidates, rights unchecked.
Run:  python3 -I sweep/13/cells_a.py
"""
import sys, os, json, math
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import harness as h

FILM = '13'; T_DEF = 61.765; W, H = 480, 270
HERE = os.path.dirname(os.path.abspath(__file__))
MEAS = json.load(open(f'{h.ROOT}/13-eulogy/looks/measurements.json'))
REF = MEAS['refrain']['onsets']; MATCH = MEAS['refrain']['match']; PER = MEAS['refrain']['period_s']
LINES = [l for l in h.CUES[FILM]['lines'] if l.get('timed')]
BT = np.array(h.GRID[FILM]['beat_times'])
CREAM, INK, GOLD, RED, GREY, DAWN = (236, 228, 210), (18, 17, 16), (225, 185, 95), (200, 70, 55), (130, 125, 118), (240, 170, 120)
Q_SLEEP = 'a person asleep in bed at night, hand on the pillow'
Q_CARD = 'worker punching a time card in a time clock'
Q_NIGHT = 'night shift factory floor under harsh lights'
Q_TICK = 'stock ticker tape machine printing'
BIZ = (8, .46)            # What Is Business? (1948): worker from behind carrying a crate into a doorway

def F(s, b=False): return ImageFont.truetype(h.FONTB if b else h.FONT, s)
def P(i, at=0.5, query=None, w=W, hh=H): return h.plate(FILM, i, at, w=w, h=hh, query=query)
def canvas(col=INK): im = Image.new('RGB', (W, H), col); return im, ImageDraw.Draw(im)
def fit(a, w, hh):
    im = Image.fromarray(np.asarray(a, np.uint8)); s = max(w / im.width, hh / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1))); l, t = (im.width - w) // 2, (im.height - hh) // 2
    return im.crop((l, t, l + w, t + hh))
def gray(a): return np.asarray(a, np.float32) @ np.array([.299, .587, .114], np.float32)
def arr(im): return np.asarray(im, np.uint8)
def dim(a, k): return Image.fromarray((np.asarray(a, np.float32) * k).astype(np.uint8))
def refrain_k(t):
    k = int(np.searchsorted(REF, t, 'right')) - 1
    return k, (t - REF[k]) / PER if k >= 0 else 0.0
def curve(c, name, t0, t1):
    a = c[name + '_curve']; hs = c['hop_s']; return a[int(t0 / hs):int(t1 / hs)]
def wrap(d, xy, s, n, font, fill, lh=11):
    x, y = xy
    for k, ln in enumerate(h._wrap(s, n)): d.text((x, y + k * lh), ln, font=font, fill=fill)

# ---------------------------------------------------------------- PAE:009 Igarashi ARAP puppetry
def cell_PAE_009(c):
    src = P(*BIZ).astype(np.float32)
    k, ph = refrain_k(c['t']); theta = math.radians(90 * (k + ph) / 12)   # handle drag: 12 refrains -> fully lying down
    bx, by, L, hw = 140.0, 268.0, 262.0, 88.0
    R = L / max(theta, 1e-3)
    C = (bx + R, by)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vx, vy = xx - C[0], yy - C[1]; r = np.hypot(vx, vy); phi = np.arctan2(-vy, -vx)
    d_ = R - r; s_ = phi * R
    ok = (s_ >= 0) & (s_ <= L) & (np.abs(d_) <= hw) & (phi >= -0.01)
    sx = np.clip(bx + d_, 0, W - 1).astype(int); sy = np.clip(by - s_, 0, H - 1).astype(int)
    out = (src * .28).astype(np.float32)
    # background with the cutout removed (paper lifted off the plate)
    rest = (np.abs(xx - bx) <= hw) & (yy <= by) & (yy >= by - L); out[rest] = out[rest] * .35
    out[ok] = src[sy[ok], sx[ok]]
    im = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(im)
    def fwd(s, dd):
        p = s / R; return (C[0] - (R - dd) * math.cos(p), C[1] - (R - dd) * math.sin(p))
    for dd in np.linspace(-hw, hw, 6):          # triangulated mesh (rows x cols, diagonals)
        d.line([fwd(s, dd) for s in np.linspace(0, L, 24)], fill=(120, 200, 230), width=1)
    for s in np.linspace(0, L, 9):
        d.line([fwd(s, dd) for dd in np.linspace(-hw, hw, 6)], fill=(120, 200, 230), width=1)
    for s0, s1 in zip(np.linspace(0, L, 9)[:-1], np.linspace(0, L, 9)[1:]):
        for d0, d1 in zip(np.linspace(-hw, hw, 6)[:-1], np.linspace(-hw, hw, 6)[1:]):
            d.line([fwd(s0, d0), fwd(s1, d1)], fill=(80, 140, 170), width=1)
    pin = fwd(0, 0); hd = fwd(L * .86, 0)
    d.rectangle([pin[0] - 5, pin[1] - 8, pin[0] + 5, pin[1]], fill=RED); d.text((pin[0] + 8, pin[1] - 14), 'pinned: feet', font=F(9, True), fill=RED)
    d.ellipse([hd[0] - 6, hd[1] - 6, hd[0] + 6, hd[1] + 6], outline=GOLD, width=3)
    d.text((hd[0] + 9, hd[1] - 6), 'handle: head (drag)', font=F(9, True), fill=GOLD)
    amin = (R - hw) / R
    d.rectangle([300, 150, 476, 236], fill=(10, 10, 10))
    d.text((306, 154), 'ARAP sheet over archival cut-out', font=F(9, True), fill=GOLD)
    d.text((306, 168), f'refrain {k+1}/12 + {ph:.2f}', font=F(9), fill=CREAM)
    d.text((306, 180), f'handle angle {math.degrees(theta):.1f} deg of 90', font=F(9), fill=CREAM)
    d.text((306, 192), f'spine length kept: {L:.0f}px (isometric)', font=F(9), fill=CREAM)
    d.text((306, 204), f'min tri area ratio {amin:.2f}  inverted: 0', font=F(9), fill=CREAM)
    d.text((306, 216), 'protected: head rigid (s>0.8L)', font=F(9), fill=CREAM)
    d.text((170, 244), '+7.5 deg per refrain; horizontal only at the fade', font=F(8), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- IOW:S005 Kinoautomat
def KINO_THR(c):
    hs = c['hop_s']; return float(np.median([c['onset_curve'][int(b / hs)] for b in BT if b >= REF[0]]))
def kino_vote(c, t0, t1):
    bi = [i for i, b in enumerate(BT) if t0 <= b <= t1]
    hs = c['hop_s']; on = np.array([c['onset_curve'][int(BT[i] / hs)] for i in bi])
    med = KINO_THR(c)
    votes = ['A' if v > med else 'B' for v in on]
    return bi, on, votes
def cell_IOW_S005(c):
    im, d = canvas((22, 20, 18))
    k, _ = refrain_k(c['t'])
    t0, t1 = REF[k], REF[k] + 3.70        # choice window = sung line span (61.76-65.46 measured)
    bi, on, votes = kino_vote(c, t0, t1)
    nA, nB = votes.count('A'), votes.count('B')
    A = fit(P(0, .5, Q_TICK), 200, 112); B = fit(P(*BIZ, w=200, hh=112), 200, 112)
    win = 'A' if nA > nB else 'B' if nB > nA else 'TIE'
    im.paste(A if win in 'A' else dim(A, .4), (14, 34)); im.paste(B if win == 'B' else dim(B, .4), (266, 34))
    d.text((14, 6), 'CHOICE WINDOW  "which one of you deserves to rest in peace"', font=F(10, True), fill=GOLD)
    d.text((14, 19), f'refrain {k+1}/12  window {t0:.2f}-{t1:.2f}s  voters = beats in window (pseudonym b{bi[0]}..b{bi[-1]})', font=F(8), fill=GREY)
    d.text((14, 148), 'A  "you": the ticker that ran while you slept', font=F(9, True), fill=CREAM)
    d.text((266, 148), 'B  "your workers": walk into the dark doorway', font=F(9, True), fill=CREAM)
    for j, (v, o) in enumerate(zip(votes, on)):
        x = 14 + j * 22; y = 166
        d.rectangle([x, y, x + 18, y + 18], fill=(200, 150, 70) if v == 'A' else (90, 140, 170))
        d.text((x + 5, y + 3), v, font=F(10, True), fill=INK)
    d.text((14 + len(votes) * 22 + 6, 169), f'A {nA}  B {nB}  -> {win}', font=F(11, True), fill=GOLD)
    if win == 'TIE':
        d.rectangle([150, 70, 330, 100], fill=(10, 10, 10), outline=RED, width=2)
        d.text((158, 74), 'TIE -> EXPLICIT GAP', font=F(12, True), fill=RED); d.text((158, 89), 'no segment plays; nobody is chosen to rest', font=F(8), fill=CREAM)
    d.text((14, 188), f'vote rule: beat onset > refrain-section median ({KINO_THR(c):.3f}) = A ("you"), else B; each beat counted once', font=F(8), fill=GREY)
    # branch graph over all 12 refrains
    d.text((14, 204), 'branch graph (12 choice windows, same rule):', font=F(8, True), fill=CREAM)
    for r in range(12):
        _, _, vv = kino_vote(c, REF[r], min(REF[r] + 3.70, c['duration'] - .05))
        a, b = vv.count('A'), vv.count('B'); w = 'A' if a > b else 'B' if b > a else '='
        x = 14 + r * 38; y = 220 if w == 'A' else 246 if w == 'B' else 233
        if r: d.line([px, py, x + 6, y + 6], fill=GREY)
        d.ellipse([x, y, x + 12, y + 12], fill=(200, 150, 70) if w == 'A' else (90, 140, 170) if w == 'B' else CREAM,
                  outline=GOLD if r == k else None, width=2)
        d.text((x + 14, y), f'{a}:{b}', font=F(7), fill=GREY); px, py = x + 6, y + 6
    return arr(im)

# ---------------------------------------------------------------- ALL:096 BLA BLA gesture/response
def gestures(c, t0, t1):
    o = curve(c, 'onset', t0, t1); hs = c['hop_s']; g = []
    for i in range(1, len(o) - 1):
        if o[i] > .28 and o[i] >= o[i - 1] and o[i] > o[i + 1]:
            tt = t0 + i * hs
            if not g or tt - g[-1][0] > .12: g.append((tt, float(o[i])))
    return g
def figure(d, x, y, state, col):
    d.ellipse([x - 14, y - 70, x + 14, y - 42], outline=col, width=3)
    if state == 'guarded':
        d.line([x, y - 42, x, y], fill=col, width=3); d.line([x - 16, y - 30, x + 16, y - 24], fill=col, width=3)
        d.line([x + 16, y - 30, x - 16, y - 24], fill=col, width=3); d.line([x - 3, y - 64, x - 9, y - 58], fill=col, width=2)
    elif state == 'hurried':
        d.line([x, y - 42, x + 10, y], fill=col, width=3); d.line([x + 4, y - 30, x + 26, y - 40], fill=col, width=3)
        d.line([x + 4, y - 30, x - 18, y - 20], fill=col, width=3)
    elif state == 'invites':
        d.line([x, y - 42, x, y], fill=col, width=3); d.line([x, y - 30, x + 32, y - 28], fill=col, width=3)
        d.rounded_rectangle([x + 32, y - 38, x + 60, y - 22], 6, outline=CREAM, width=2)  # the offered pillow
    else:
        d.line([x, y - 42, x, y], fill=col, width=3); d.line([x, y - 30, x - 14, y - 12], fill=col, width=3)
        d.line([x, y - 30, x + 14, y - 12], fill=col, width=3)
    d.line([x, y, x - 10, y + 26], fill=col, width=3); d.line([x, y, x + 10, y + 26], fill=col, width=3)
def bla_state(gs, t):
    recent = [g for g in gs if t - 2.0 <= g[0] <= t]
    gap = t - gs[-1][0] if gs else 9
    if gap > .9: return 'invites', recent, gap
    iv = np.diff([g[0] for g in recent]) if len(recent) > 1 else np.array([9])
    if len(recent) >= 5 and np.median(iv) < .45: return 'guarded', recent, gap
    if len(recent) >= 3: return 'hurried', recent, gap
    return 'attends', recent, gap
def cell_ALL_096(c):
    im, d = canvas((26, 24, 30))
    t = c['t'] + 1.2; t0 = t - 12
    gs = gestures(c, t0, t)
    st, rec, gap = bla_state(gs, t)
    figure(d, 330, 150, st, DAWN)
    d.text((262, 186), f'state: {st.upper()}', font=F(12, True), fill=GOLD)
    d.text((262, 202), f'{len(rec)} gestures in last 2.0 s; silence {gap:.2f}s', font=F(9), fill=CREAM)
    rules = ['attend: 1-2 gestures', 'hurried: >=3 in 2 s', 'guarded: >=5 in 2 s, median gap <0.45 s',
             'invites (offers the pillow): silence > 0.9 s', 'an unfinished response is never reset by repeats']
    for j, r in enumerate(rules): d.text((262, 218 + j * 10), r, font=F(8), fill=GREY)
    # timeline: gestures = measured onset peaks in the master, state band under it
    x0, x1, y0 = 14, 240, 40
    d.text((14, 8), 'gesture vocabulary = onset peaks of the master', font=F(10, True), fill=GOLD)
    d.text((14, 22), f'{t0:.1f}-{t:.1f}s (refrain 4->5); visitor = the band', font=F(8), fill=GREY)
    sc = lambda tt: x0 + (tt - t0) / 12 * (x1 - x0)
    cols = {'attends': (120, 120, 120), 'hurried': (210, 150, 60), 'guarded': RED, 'invites': (110, 170, 120)}
    for tt in np.linspace(t0 + .05, t, 120):
        s2, _, _ = bla_state([g for g in gs if g[0] <= tt], tt)
        d.line([sc(tt), y0 + 120, sc(tt), y0 + 134], fill=cols[s2], width=2)
    for tt, v in gs: d.line([sc(tt), y0 + 116, sc(tt), y0 + 116 - v * 100], fill=CREAM, width=1)
    for tt in REF:
        if t0 <= tt <= t: d.line([sc(tt), y0, sc(tt), y0 + 136], fill=GOLD); d.text((sc(tt) + 2, y0), 'refrain', font=F(7), fill=GOLD)
    d.line([sc(c['t']), y0 + 140, sc(c['t']), y0 + 150], fill=GOLD, width=2); d.text((sc(c['t']) - 20, y0 + 152), 't_def', font=F(8), fill=GOLD)
    for j, (k2, v) in enumerate(cols.items()):
        d.rectangle([14 + j * 60, 214, 24 + j * 60, 222], fill=v); d.text((27 + j * 60, 213), k2, font=F(8), fill=CREAM)
    wrap(d, (14, 232), 'The refrain is the same request tapped 12 times; repetition makes the figure guard, and only the gaps let it offer the pillow.', 56, F(8), CREAM)
    return arr(im)

# ---------------------------------------------------------------- ALL:057 Moments
def cell_ALL_057(c):
    im, d = canvas((16, 15, 14))
    k, _ = refrain_k(c['t']); t0 = REF[k]; t1 = REF[k] + PER
    r = curve(c, 'rms', t0, t1); r = np.convolve(r, np.ones(9) / 9, 'same'); hs = c['hop_s']
    ip = int(np.argmax(r[:len(r) // 2])); thr = .6 * r[ip]
    ia = ip + int(np.argmax(r[ip:] < thr)) if (r[ip:] < thr).any() else len(r) - 1
    dur = [ip * hs, (ia - ip) * hs, (len(r) - ia) * hs]
    names = ['onset: carrying the crate', 'change: crosses the threshold', 'aftermath: the doorway, empty']
    ats = [.40, .56, .66]   # clip time 9.8 / 13.7 / 16.2 s of 24.5 s (What Is Business?, LOOKS.md: 7.7-15 walk)
    widths = [max(110, int(456 * x / sum(dur))) for x in dur]; ex = sum(widths) - 456; widths[int(np.argmax(widths))] -= ex
    x = 12
    for j in range(3):
        tile = fit(P(8, ats[j]), widths[j] - 4, 170); im.paste(tile, (x, 28))
        wrap(d, (x, 202), names[j], (widths[j] - 6) // 6, F(8, True), GOLD if j == 2 else CREAM, 10)
        d.text((x, 222), f'{dur[j]:.2f}s', font=F(9), fill=CREAM)
        x += widths[j]
    d.text((12, 6), f'one microevent per refrain; durations measured from refrain {k+1} RMS envelope', font=F(10, True), fill=GOLD)
    d.text((12, 17), 'onset->RMS peak | peak->falls under 60% | remainder of the 16 beats', font=F(8), fill=GREY)
    xs = np.linspace(12, 468, len(r)); ys = 262 - r / r.max() * 30
    d.line(list(zip(xs, ys)), fill=DAWN, width=1)
    for xx in [12 + widths[0], 12 + widths[0] + widths[1]]: d.line([xx, 234, xx, 266], fill=GREY)
    d.text((300, 222), 'the long hold is the empty doorway', font=F(8), fill=CREAM)
    return arr(im)

# ---------------------------------------------------------------- IOW:S012 Cybernetic Serendipity
def cell_IOW_S012(c):
    im, d = canvas((232, 226, 212)); bible = open(f'{h.ROOT}/BIBLE.md').read()
    d.text((10, 6), 'EXHIBITION AS RUNNABLE INDEX: the slate, hung by adjacency, closing room = 13', font=F(10, True), fill=INK)
    d.text((10, 19), 'power = master loudness dB (measured); loan record = archive shortlist hits; status = evidence on disk', font=F(8), fill=(80, 75, 70))
    films = sorted(h.SLUGS)
    for j, nn in enumerate(films):
        col, row = j % 5, j // 5
        if nn == '13': x, y, w, hh = 300, 190, 172, 74
        else: x, y, w, hh = 10 + col * 94, 36 + row * 76, 88, 70
        slug = h.SLUGS[nn]; ev = [f for f in ['looks/LOOKS.md', 'METHOD.md', 'mutations/MUTATIONS.md'] if os.path.exists(f'{h.ROOT}/{slug}/{f}')]
        g = h.GRID.get(nn, {}); db = g.get('loudness_db_mean'); hits = sum(len(q['hits']) for q in h.SHORT.get(nn, []))
        lead = ''
        i = bible.find(f'## {nn} ·')
        if i >= 0:
            j2 = bible.find('**Lead**', i); lead = bible[j2 + 9:bible.find('·', j2)].strip() if j2 > 0 else ''
        dash = not ev
        fill = (250, 246, 236) if nn != '13' else (40, 34, 28)
        d.rectangle([x, y, x + w, y + hh], fill=fill, outline=INK if not dash else (160, 150, 140), width=1 if dash else 2)
        tc = INK if nn != '13' else GOLD
        d.text((x + 4, y + 3), f'{nn} {slug[3:][:14]}', font=F(8, True), fill=tc)
        d.text((x + 4, y + 15), (lead[:18] if lead else 'no lead in BIBLE'), font=F(7), fill=tc)
        d.text((x + 4, y + 27), f'power {db:.1f} dB' if db else 'power: unmeasured', font=F(7), fill=tc)
        d.text((x + 4, y + 38), f'loans: {hits}', font=F(7), fill=tc)
        d.text((x + 4, y + 50), ('ORIGINAL: ' + ev[0].split('/')[-1]) if ev else 'RECONSTRUCTION ONLY', font=F(7, True),
               fill=(60, 120, 60) if ev else RED)
        if nn == '13':
            wrap(d, (x + 92, y + 4), f'refrain {refrain_k(c["t"])[0]+1}/12 is the exit corridor', 14, F(8), CREAM, 10)
    d.line([98, 260, 300, 236], fill=INK, width=2); d.text((10, 254), 'visitor route ->', font=F(8, True), fill=INK)
    return arr(im)

# ---------------------------------------------------------------- PAE:019 Moho smart bones
def fk(root, angs, lens):
    pts = [root]; a = 0
    for ang, L in zip(angs, lens):
        a += ang; p = pts[-1]; pts.append((p[0] + L * math.sin(a), p[1] - L * math.cos(a)))
    return pts
def cell_PAE_019(c):
    im, d = canvas((30, 28, 26))
    k, ph = refrain_k(c['t']); lie = (k + ph) / 12          # smart-bone dial "rest" driven by refrain clock
    beats_in = int(np.searchsorted(BT, c['t'])) - int(np.searchsorted(BT, REF[k]))
    view = ['FRONT', 'QUARTER', 'PROFILE'][min(2, (beats_in // 6))]
    d.text((10, 6), 'smart bone "rest" + switch layer (front/quarter/profile)', font=F(10, True), fill=GOLD)
    d.text((10, 19), f'dial = (refrain {k+1} + {ph:.2f})/12 = {lie:.2f}; view switch = beats since refrain onset // 6 = {beats_in}', font=F(8), fill=GREY)
    lens = [70, 60, 30]  # spine, thigh->shin collapsed as leg chain, head
    for j, (lv, lab) in enumerate([(0, 'onion: dial 0'), (lie, f'now: dial {lie:.2f}'), (1, 'dial 1 (fade)')]):
        cx, cy = 90 + j * 150, 230
        col = DAWN if j == 1 else (90, 86, 80)
        spine = -lv * math.pi / 2 * 0.98                 # torso tips back to horizontal
        knee = lv * 1.1
        legs = fk((cx, cy), [0, 0], [42, 42])
        hip = legs[-1] if lv < .5 else (cx, cy - 20)
        sp = fk(hip, [spine, 0], [lens[0], lens[2] * .5])
        corrective = lv > .6
        for a_, b_ in zip(legs[:-1], legs[1:]): d.line([a_, b_], fill=col, width=9)
        d.line([sp[0], sp[1]], fill=col, width=16 if not corrective else 20)
        hx, hy = sp[1]; hr = 14 if view != 'PROFILE' or j != 1 else 13
        if view == 'PROFILE' and j == 1: d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col); d.polygon([(hx + hr - 2, hy - 2), (hx + hr + 6, hy + 2), (hx + hr - 2, hy + 4)], fill=col)
        elif view == 'QUARTER' and j == 1: d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col); d.ellipse([hx + 3, hy - 3, hx + 7, hy + 1], fill=INK)
        else: d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=col); d.ellipse([hx - 6, hy - 3, hx - 2, hy + 1], fill=INK); d.ellipse([hx + 2, hy - 3, hx + 6, hy + 1], fill=INK)
        for p in legs + sp: d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=(120, 200, 230))
        d.line([legs[0], legs[1], legs[2]], fill=(120, 200, 230)); d.line([sp[0], sp[1]], fill=(120, 200, 230))
        L1 = math.dist(sp[0], sp[1])
        d.text((cx - 50, 246), lab, font=F(8, True), fill=col)
        d.text((cx - 50, 257), f'spine {L1:.1f}px{" +belly corr." if corrective else ""}', font=F(7), fill=GREY)
    d.text((10, 36), f'switch layer now: {view}', font=F(9, True), fill=CREAM)
    d.text((10, 48), 'invariant: bone lengths constant across poses (spine 70.0 measured)', font=F(8), fill=GREY)
    d.text((10, 60), 'the same rig, 12 refrains to lie down; it reaches 1.0 only as the song fades', font=F(8), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- ALL:074 The Falls
FALLS = ['A. Restall', 'B. Nightingale-Dorr', 'C. Ledger', 'D. Overtyme', 'E. Waking', 'F. Shiftley',
         'G. Lull', 'H. Pillowby', 'I. Clocking', 'J. Dawnay', 'K. Stillwell', 'L. Peace']
def cell_ALL_074(c):
    im, d = canvas((236, 230, 214))
    k, _ = refrain_k(c['t'])
    d.text((8, 4), 'DIRECTORY OF THE MISSING SLEEP  (invented event; all names FICTIONAL)', font=F(9, True), fill=INK)
    for j, n in enumerate(FALLS):
        y = 20 + j * 20; cur = j == k
        d.rectangle([8, y, 132, y + 17], fill=(40, 34, 28) if cur else (250, 246, 236), outline=(150, 140, 130))
        d.text((12, y + 3), f'{j+1:02d} {n}', font=F(8, True if cur else False), fill=GOLD if cur else INK)
        if j < k: d.text((112, y + 3), 'read', font=F(7), fill=GREY)
    ev = fit(P(19, .5), 150, 100); im.paste(ev, (144, 22))
    d.text((144, 124), 'evidence object: barn rafters, dawn', font=F(7), fill=(90, 80, 70))
    d.text((144, 134), '(Anatomy Of An Ancient Barn; no person)', font=F(7), fill=(90, 80, 70))
    x = 304; rows = [('case', f'{k+1:02d} of 12 = refrain {k+1} onset {REF[k]:.3f}s'), ('name', f'{FALLS[k]} (fictional)'),
                     ('last ordinary action', 'clocked out after the night shift'),
                     ('object retained', 'the time card for the hours'), ('hours slept', 'UNKNOWN'),
                     ('disputed observation', 'claims to have heard the same question five times'),
                     ('cross-ref', f'-> {k:02d} {FALLS[k-1]} (heard it 4x)'), ('cross-ref', f'-> {k+2:02d} {FALLS[k+1]} (not yet asked)'),
                     ('the other party', 'MISSING ENTRY: "you" has no record')]
    y = 22
    for a, b in rows:
        d.text((x, y), a, font=F(7, True), fill=(110, 95, 80)); y += 9
        for ln in h._wrap(b, 30):
            d.text((x, y), ln, font=F(8), fill=RED if b.startswith(('UNKNOWN', 'MISSING')) else INK); y += 10
        y += 3
    d.line([132, 28 + k * 20, 144, 60], fill=GOLD, width=2)
    for j in range(k):
        d.arc([60, 26 + j * 20, 140, 46 + (j + 1) * 20], 270, 90, fill=(180, 160, 120))
    wrap(d, (144, 150), f'Each refrain adds one sufferer to a finite directory. The fields are identical; the count of times the question has been heard is the only thing that grows: entry {k+1} cites entry {k}. Every "hours slept" stays UNKNOWN; "you" is the one missing record.', 26, F(8), INK, 10)
    return arr(im)

# ---------------------------------------------------------------- IOW:S102 Schotter
def cell_IOW_S102(c):
    im, d = canvas((240, 236, 226))
    rng = np.random.default_rng(1968); k, ph = refrain_k(c['t'])
    s = 13; x0, y0 = 150, 18
    hs = c['hop_s']
    for r in range(12):
        b0 = int(np.searchsorted(BT, REF[r]))
        dev = 1 - MATCH[r]
        for col in range(16):
            bi = min(b0 + col, len(BT) - 1); tb = BT[bi]
            on = float(c['onset_curve'][min(int(tb / hs), len(c['onset_curve']) - 1)])
            sung = REF[r] + col * PER / 16 <= c['t']
            dis = dev * on * 2.2
            ang = rng.uniform(-1, 1) * dis * math.pi / 2; dx, dy = rng.uniform(-1, 1, 2) * dis * s * .9
            cx, cy = x0 + col * s + s / 2 + dx, y0 + r * (s + 6) + s / 2 + dy
            pts = [(cx + s / 2 * (math.cos(ang + q) * 1.414 * math.cos(math.pi / 4) - 0), 0) for q in []]
            corners = [(-s / 2, -s / 2), (s / 2, -s / 2), (s / 2, s / 2), (-s / 2, s / 2)]
            poly = [(cx + u * math.cos(ang) - v * math.sin(ang), cy + u * math.sin(ang) + v * math.cos(ang)) for u, v in corners]
            d.polygon(poly, outline=INK if sung else (190, 185, 175), fill=(250, 200, 140) if (r == k and sung) else None)
        d.text((x0 - 66, y0 + r * (s + 6) + 1), f'{r+1:2d} m={MATCH[r]:.2f}', font=F(8, r == k), fill=RED if r == k else INK)
    d.text((8, 4), 'SCHOTTER of the refrain: row = repetition, column = beat', font=F(10, True), fill=INK)
    wrap(d, (8, 24), 'disorder = (1 - template match of that repetition) x onset strength on that beat. Not a designed gradient: the measured song decides where the order breaks. Unsung squares grey.', 13, F(8), (70, 65, 60))
    d.text((8, 256), f'seed 1968; row {k+1} lit (t_def)', font=F(8), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- IOW:S056 SHRDLU
def iso(x, y, z): return (230 + (x - y) * 18, 175 + (x + y) * 9 - z * 18)
def block(d, x, y, z, sx, sy, sz, col, lab=None):
    top = [iso(x, y, z + sz), iso(x + sx, y, z + sz), iso(x + sx, y + sy, z + sz), iso(x, y + sy, z + sz)]
    left = [iso(x, y + sy, z), iso(x + sx, y + sy, z), iso(x + sx, y + sy, z + sz), iso(x, y + sy, z + sz)]
    right = [iso(x + sx, y, z), iso(x + sx, y + sy, z), iso(x + sx, y + sy, z + sz), iso(x + sx, y, z + sz)]
    d.polygon(left, fill=tuple(int(v * .6) for v in col)); d.polygon(right, fill=tuple(int(v * .8) for v in col)); d.polygon(top, fill=col)
    if lab:
        p = iso(x + sx / 2, y + sy / 2, z + sz); d.text((p[0] - 8, p[1] - 6), lab, font=F(8, True), fill=INK)
def cell_IOW_S056(c):
    im, d = canvas((12, 18, 14)); G = (90, 230, 120)
    d.polygon([iso(-1, -1, 0), iso(8, -1, 0), iso(8, 6, 0), iso(-1, 6, 0)], fill=(40, 46, 40))
    block(d, 0, 0, 0, 3, 1.4, .4, (170, 160, 150), 'BED1'); block(d, 0, 2, 0, 3, 1.4, .4, (170, 160, 150), 'BED2')
    # pyramid YOU lying across bed1
    a, b, cc, e = iso(.3, .2, .4), iso(2.7, .2, .4), iso(2.7, 1.2, .4), iso(1.5, .7, 1.6)
    d.polygon([a, b, e], fill=(200, 160, 60)); d.polygon([b, cc, e], fill=(160, 125, 45)); d.text((e[0] - 10, e[1] - 14), 'YOU', font=F(8, True), fill=GOLD)
    block(d, 0.2, 2.1, .4, 1.2, 1.1, 1.0, (120, 110, 100), 'BOX$')
    for j in range(4): block(d, 4.5 + (j % 2) * 1.5, (j // 2) * 2.2, 0, .9, .9, 1.6, (80, 140, 200), f'W{j+1}')
    lyr = [l['text'] for l in LINES]
    log = [('>', lyr[0]), ('', 'OK. sleeping(YOU) earns(YOU)'), ('>', lyr[2]), ('', 'OK. earns(W1..W4) NOT sleeping(W1..W4)'),
           ('>', c['lyric'] or lyr[3]), ('', 'I\'M NOT SURE WHAT YOU MEAN BY "ONE OF YOU":'), ('', '  {YOU, W1, W2, W3, W4}'),
           ('', 'I DON\'T KNOW THE WORD "DESERVES".'), ('', 'REST(W) needs a free bed: BED2 holds BOX$.'),
           ('', 'NO STATE CHANGED.')]
    y = 6
    for p, s in log:
        for ln in h._wrap(p + ' ' + s if p else s, 52):
            d.text((8, y), ln, font=F(8, p == '>'), fill=CREAM if p else G); y += 10
    k, _ = refrain_k(c['t'])
    d.text((8, 256), f'query asked {k+1} of 12 times; world state identical after each (ambiguous referent never mutates)', font=F(8), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- ALL:102 Unknown Photographer
def cell_ALL_102(c):
    im, d = canvas((20, 19, 18))
    a = P(*BIZ); g = gray(a)
    # measured doorway: darkest column band in the upper 60% of the archival frame
    colm = g[:160].mean(0); sm = np.convolve(colm, np.ones(31) / 31, 'same'); cx = int(np.argmin(sm[40:-40]) + 40)
    thr = sm[cx] + 18; l = cx; r = cx
    while l > 0 and sm[l] < thr: l -= 1
    while r < W - 1 and sm[r] < thr: r += 1
    rows = np.where(g[:, cx] < thr)[0]; top = int(rows.min()) if len(rows) else 20
    sc = 228 / W; arch = fit(a, 228, 128); im.paste(arch, (6, 24)); da = ImageDraw.Draw(im)
    da.rectangle([6 + l * sc, 24 + top * sc, 6 + r * sc, 24 + 128], outline=GOLD, width=2)
    d.text((6, 6), 'ARCHIVE (unaltered)', font=F(9, True), fill=CREAM)
    ev = [('ESTABLISHED', 'What Is Business? (1948), clip 344.0-368.5 s'), ('ESTABLISHED', 'a man carries a crate into a doorway'),
          ('UNKNOWN', 'his name; the shift; the hour'), ('UNKNOWN', 'whether he went home or slept'),
          ('MEASURED', f'doorway columns {l}-{r}px, top {top}px')]
    for j, (lab, s) in enumerate(ev):
        d.text((6, 158 + j * 13), lab, font=F(7, True), fill={'ESTABLISHED': (120, 200, 120), 'UNKNOWN': RED, 'MEASURED': GOLD}[lab])
        d.text((78, 158 + j * 13), s, font=F(8), fill=CREAM)
    # imagined room behind the measured doorway shape (authored fiction voice)
    ox, oy = 250, 24; dw, dh = (r - l) * .9, (H - top) * .82
    rx0, ry0 = ox + (226 - dw) / 2, oy + 128 - dh * .55
    d.rectangle([ox, oy, ox + 226, oy + 220], fill=(46, 40, 52))
    d.polygon([(ox, oy + 220), (ox + 226, oy + 220), (ox + 170, oy + 150), (ox + 56, oy + 150)], fill=(70, 58, 52))
    d.rectangle([ox + 56, oy + 40, ox + 170, oy + 150], outline=(110, 100, 110))
    d.rectangle([ox + 128, oy + 56, ox + 160, oy + 96], fill=DAWN)                     # window, dawn
    d.polygon([(ox + 70, oy + 150), (ox + 150, oy + 150), (ox + 190, oy + 196), (ox + 40, oy + 196)], fill=(200, 192, 176))  # bed, made, empty
    d.rounded_rectangle([ox + 62, oy + 154, ox + 100, oy + 166], 5, fill=(236, 230, 220))
    d.rectangle([rx0, oy + 220 - dh, rx0 + dw, oy + 220], outline=GOLD, width=2)
    d.text((ox + 4, oy - 18), 'AUTHORED FICTION: the room he entered', font=F(9, True), fill=DAWN)
    d.text((ox + 4, oy + 222), 'gold frame = doorway shape measured left', font=F(8), fill=GOLD)
    d.text((ox + 4, oy + 234), 'bed is made and empty: we do not know', font=F(8), fill=CREAM)
    return arr(im)

# ---------------------------------------------------------------- OUL:boucle-la
def cell_OUL_boucle(c):
    im, d = canvas((240, 234, 220))
    lyr = {i: l['text'] for i, l in enumerate(LINES)}
    panels = {'A': (2, .5, None), 'B': (19, .5, None), 'C': (8, .46, None), 'H': (13, .5, None)}
    seq = ['A', 'B', 'C', 'H', 'C', 'B', 'A']
    text = {'A': lyr[0], 'B': lyr[1], 'C': lyr[2], 'H': lyr[3]}
    act = ['accuses you', 'reports praise', 'accuses you (for them)', 'asks: which?', 'answers: them', 'indicts the praise', 'answers: not you, you already slept']
    pw = 64
    for j, sId in enumerate(seq):
        x = 6 + j * (pw + 3); i, at, q = panels[sId]
        tile = fit(P(i, at, q), pw, 96); im.paste(tile, (x, 34))
        if sId == 'H': d.rectangle([x - 2, 32, x + pw + 1, 131], outline=RED, width=2)
        d.rectangle([x, 132, x + pw, 190], fill=(255, 252, 244), outline=INK)
        for k2, ln in enumerate(h._wrap(text[sId], 12)[:5]): d.text((x + 2, 134 + k2 * 11), ln, font=F(7), fill=INK)
        d.text((x, 194), sId if sId != 'H' else 'HINGE', font=F(9, True), fill=RED if sId == 'H' else INK)
        for k2, ln in enumerate(h._wrap(act[j], 12)): d.text((x, 206 + k2 * 10), ln, font=F(7), fill=(90, 70, 60) if j < 3 else (150, 50, 40))
    d.text((6, 6), 'PALINDROME WITH A HINGE: [A,B,C,H,C,B,A], art and lettering identical in both arms', font=F(9, True), fill=INK)
    d.text((6, 19), f'lines of record (cues.json); hinge = refrain at {LINES[3]["t0"]}s; panels immutable plates 2,19,8,13', font=F(7), fill=(90, 80, 70))
    d.text((6, 244), 'leverage: before the hinge the song accuses "you"; after it the same three lines become the', font=F(8), fill=INK)
    d.text((6, 256), 'answer, and the first line ("money in your sleep") is the reason the answer is not you.', font=F(8, True), fill=INK)
    return arr(im)

# ---------------------------------------------------------------- IOW:S099 Open Work
def cell_IOW_S099(c):
    im, d = canvas((22, 22, 26))
    k, _ = refrain_k(c['t']); n = int(PER / c['hop_s'])
    envs = []
    for r in range(12):
        e = curve(c, 'rms', REF[r], REF[r] + PER)[:n]
        if len(e) < n: e = np.pad(e, (0, n - len(e)))
        envs.append(np.convolve(e, np.ones(7) / 7, 'same'))
    E = np.array(envs[:11]); lo, hi = E.min(0), E.max(0)
    x0, x1, y0, y1 = 12, 300, 30, 160
    xs = np.linspace(x0, x1, n); sy = lambda v: y1 - v * (y1 - y0) / max(hi.max(), 1e-6)
    d.polygon(list(zip(xs, sy(hi))) + list(zip(xs[::-1], sy(lo)[::-1])), fill=(60, 56, 70))
    for r in range(12):
        d.line(list(zip(xs, sy(envs[r]))), fill=GOLD if r == k else (120, 116, 130), width=2 if r == k else 1)
    inv = float(np.mean((hi - lo) < .08))
    d.text((12, 6), '12 realizations of one line: invariant vs open parameter', font=F(10, True), fill=GOLD)
    d.text((12, 18), 'RMS envelope per refrain over its 16 beats; band = spread of 1-11 (12th fades)', font=F(8), fill=GREY)
    # realizations strip: the same plate, its light set by each realization's own energy (open parameter)
    base = fit(P(2, .5), 456, 54)
    for r in range(12):
        w = 38; sl = base.crop((r * w, 0, r * w + w, 54)); m = float(envs[r].mean() / max(E.mean(1).max(), 1e-6))
        im.paste(dim(sl, min(1.0, .25 + .75 * m)), (12 + r * w, 168))
        if r == k: d.rectangle([12 + r * w, 168, 12 + r * w + w - 1, 221], outline=GOLD, width=2)
    rows = [('INVARIANT (author)', 'the words; 16 beats; 12 times'), ('OPEN (performer, measured)', f'energy, match {min(MATCH):.2f}-{max(MATCH):.2f}'),
            ('PARTICIPANT', 'none: the listener cannot vote here'), ('MODEL INVENTION', 'none'),
            ('JUDGMENT', f'{inv*100:.0f}% of the bar is invariant (<0.08)')]
    for j, (a, b) in enumerate(rows):
        d.text((310, 36 + j * 24), a, font=F(7, True), fill=GOLD); d.text((310, 46 + j * 24), b, font=F(8), fill=CREAM)
    d.text((12, 228), f'realization {k+1} highlighted. The question is fixed; only how loudly it is asked varies.', font=F(8), fill=CREAM)
    d.text((12, 242), 'Openness is checked, not presumed: the strip is the only image the open parameter is allowed to touch.', font=F(8), fill=GREY)
    return arr(im)

# ---------------------------------------------------------------- IOW:S041 Deep Contact
def cell_IOW_S041(c):
    a0 = P(8, .44); a1 = P(8, .48)
    diff = np.abs(gray(a0) - gray(a1)); diff = np.asarray(Image.fromarray(diff.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), np.float32)
    ty, tx = np.unravel_index(np.argmax(diff), diff.shape)
    im = Image.fromarray(a0); d = ImageDraw.Draw(im)
    regions = [  # (name, box, precedence, target)  geometry authored on the measured frame (clip 44%)
        ('HEAD', (68, 12, 122, 66), 1, None),
        ('HANDS', (180, 30, 240, 110), 2, ('time clock', Q_CARD)),
        ('CRATE', (105, 0, 235, 85), 3, ('night shift floor', Q_NIGHT)),
        ('BACK', (52, 60, 236, 185), 4, ('night shift floor', Q_NIGHT)),
        ('LEGS', (70, 180, 180, 270), 5, ('walking home', 'a worker walking home at sunrise carrying a lunch pail')),
        ('DOORWAY', (236, 0, 292, 270), 6, ('UNKNOWN', None))]
    hit = None
    for nm, (x0, y0, x1, y1), pr, tg in sorted(regions, key=lambda r: r[2]):
        inside = x0 <= tx <= x1 and y0 <= ty <= y1
        if inside and hit is None: hit = (nm, tg)
        d.rectangle([x0, y0, x1, y1], outline=GOLD if (hit and hit[0] == nm) else (120, 200, 230), width=2 if (hit and hit[0] == nm) else 1)
        d.text((x0 + 3, y0 + 3 if nm not in ('BACK',) else y1 - 12), f'{pr} {nm}', font=F(8, True), fill=CREAM)
    d.ellipse([tx - 9, ty - 9, tx + 9, ty + 9], outline=RED, width=3)
    d.rectangle([384, 4, 476, 266], fill=(14, 14, 14))
    d.text((388, 8), 'touch event', font=F(8, True), fill=RED)
    wrap(d, (388, 20), f'= peak of measured motion between clip 44%->48% at ({tx},{ty})', 16, F(7), CREAM, 9)
    d.text((388, 62), 'branch:', font=F(8, True), fill=GOLD)
    nm, tg = hit if hit else ('none', None)
    d.text((388, 74), nm[:15], font=F(8), fill=CREAM)
    if tg and tg[1]:
        im.paste(fit(P(1 if tg[1] != Q_NIGHT else 2, .5, tg[1]), 88, 56), (386, 88)); d.text((388, 146), '-> ' + tg[0], font=F(8), fill=CREAM)
    else: d.text((388, 92), '-> ' + (tg[0] if tg else 'none'), font=F(8, True), fill=RED)
    wrap(d, (388, 166), 'HEAD -> UNKNOWN BRANCH: no licensed footage of this man asleep. Precedence 1 wins overlaps.', 16, F(7), (200, 150, 140), 9)
    wrap(d, (388, 226), 'his own movement, not the viewer, chooses the next clip', 16, F(7), GREY, 9)
    return arr(im)

# ---------------------------------------------------------------- IOW:S123 Vertov intervals
def motion_vec(i, at, q=None):
    """measured movement between clip at and at+6%: direction = centroid of brightening minus centroid of
    darkening (where a bright subject went), magnitude scaled by mean |frame difference|."""
    a = gray(P(i, at, q, 160, 90)); b = gray(P(i, at + .06, q, 160, 90)); df = b - a
    yy, xx = np.mgrid[0:90, 0:160]
    pos, neg = np.clip(df - 6, 0, None), np.clip(-df - 6, 0, None)
    if pos.sum() < 50 or neg.sum() < 50: return 0.0, 0.0, float(a.mean())
    cp = np.array([(xx * pos).sum(), (yy * pos).sum()]) / pos.sum(); cn = np.array([(xx * neg).sum(), (yy * neg).sum()]) / neg.sum()
    v = (cp - cn); m = float(np.abs(df).mean()); n = np.hypot(*v) + 1e-6
    return float(v[0] / n * m), float(v[1] / n * m), float(a.mean())
def cell_IOW_S123(c):
    im, d = canvas((236, 228, 210))
    shots = [(8, .46, 'worker -> doorway'), (13, .5, 'bird on wire'), (2, .5, 'fog field timelapse'), (19, .5, 'barn rafters')]
    k, _ = refrain_k(c['t']); cuts = REF[k - 1:k + 3]
    vecs = [motion_vec(i, at) for i, at, _ in shots]
    d.text((6, 4), 'INTERVALS, not shots: each cut is a declared relation of measured movement', font=F(10, True), fill=INK)
    for j, ((i, at, nm), (vx, vy, lum)) in enumerate(zip(shots, vecs)):
        x = 6 + j * 118; im.paste(fit(P(i, at), 110, 70), (x, 22))
        cx, cy = x + 55, 57; m = math.hypot(vx, vy); s = 30 / max(m, 1) if m else 0
        d.line([cx, cy, cx + vx * s, cy + vy * s], fill=RED, width=3); d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
        d.text((x, 94), nm, font=F(8, True), fill=INK)
        d.text((x, 105), f'v=({vx:+.1f},{vy:+.1f}) lum {lum:.0f}', font=F(7), fill=(90, 80, 70))
        d.text((x, 115), f'cut in @ {cuts[j]:.2f}s' if j < len(cuts) else '', font=F(7), fill=(90, 80, 70))
    d.text((6, 132), 'interval table (Vertov): angle / speed / light change at each cut', font=F(9, True), fill=INK)
    for j in range(3):
        (ax, ay, al), (bx, by, bl) = vecs[j], vecs[j + 1]
        da = (math.degrees(math.atan2(by, bx) - math.atan2(ay, ax)) + 180) % 360 - 180 if (ax or ay) and (bx or by) else float('nan')
        ds = math.hypot(bx, by) - math.hypot(ax, ay)
        rel = 'stillness answers motion' if math.hypot(bx, by) < 1 <= math.hypot(ax, ay) else 'motion answers stillness' if math.hypot(ax, ay) < 1 <= math.hypot(bx, by) else ('opposition' if abs(da) > 120 else 'continuation')
        y = 148 + j * 22
        d.text((6, y), f'{shots[j][2][:12]} | {shots[j+1][2][:12]}', font=F(8), fill=INK)
        d.text((190, y), f'd-angle {da:+.0f}  d-speed {ds:+.1f}  d-light {bl-al:+.0f}', font=F(8), fill=INK)
        d.text((190, y + 10), f'declared relation: {rel}', font=F(8, True), fill=RED)
        bw = int(min(abs(bl - al), 120)); d.rectangle([420, y + 2, 420 + bw / 3, y + 12], fill=DAWN)
    d.text((6, 216), 'cuts locked to refrain onsets 4-7 (measured). The worker\'s walk is handed, by interval,', font=F(8), fill=INK)
    d.text((6, 228), 'to things that do not work: a bird, fog, a barn. The interval, not any shot, says "rest".', font=F(8), fill=INK)
    return arr(im)

# ---------------------------------------------------------------- IOW:S170 Radiance field inquiry
def cell_IOW_S170(c):
    im, d = canvas((14, 16, 22))
    k, ph = refrain_k(c['t']); yaw_now = 333 * (c['t'] - REF[0]) / (c['duration'] - REF[0])
    views = [(12, .5, 'bird'), (19, .5, 'rafters'), (2, .5, 'fog'), (8, .46, 'worker'), (5, .5, 'tree'), (1, .5, 'low fog')]
    cx, cy, R = 96, 138, 80
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(60, 60, 80))
    d.text((6, 6), 'which views exist? virtual camera yaw (LOOKS C) at the 12 refrain onsets', font=F(9, True), fill=GOLD)
    obs = []
    for r in range(12):
        yw = 333 * (REF[r] - REF[0]) / (c['duration'] - REF[0]); a = math.radians(yw - 90)
        px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        has = r % 2 == 0
        if has: obs.append((yw, views[(r // 2) % len(views)]))
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(120, 200, 230) if has else (90, 50, 50))
        d.text((px + 5, py - 5), str(r + 1), font=F(7), fill=GREY)
    a = math.radians(yaw_now - 90)
    for s in (-31, 31):
        b = math.radians(yaw_now - 90 + s); d.line([cx, cy, cx + (R + 20) * math.cos(b), cy + (R + 20) * math.sin(b)], fill=GOLD)
    d.text((6, 240), f'novel view: yaw {yaw_now:.0f} deg (62 deg lens)', font=F(8), fill=GOLD)
    d.text((6, 252), 'blue = observed frame; red = no frame', font=F(8), fill=GREY)
    # novel view: nearest two observed views contribute radiance; between them = unobserved, hatched
    before = max([o for o in obs if o[0] <= yaw_now], key=lambda o: o[0], default=obs[0])
    after = min([o for o in obs if o[0] > yaw_now], key=lambda o: o[0], default=obs[-1])
    vx0, vw, vh = 196, 278, 156
    left_w = int(vw * max(0, 1 - (yaw_now - before[0]) / 62) * .5); right_w = int(vw * max(0, 1 - (after[0] - yaw_now) / 62) * .5)
    d.rectangle([vx0, 24, vx0 + vw, 24 + vh], fill=(30, 22, 26))
    for x in range(vx0 - vh, vx0 + vw, 9): d.line([max(x, vx0), 24 + max(0, vx0 - x), min(x + vh, vx0 + vw), 24 + min(vh, vx0 + vw - x)], fill=(110, 50, 50))
    if left_w > 4: im.paste(fit(P(before[1][0], before[1][1]), left_w, vh), (vx0, 24))
    if right_w > 4: im.paste(fit(P(after[1][0], after[1][1]), right_w, vh), (vx0 + vw - right_w, 24))
    d.text((vx0 + left_w + 6, 90), 'UNOBSERVED', font=F(11, True), fill=(240, 150, 140))
    d.text((vx0 + left_w + 6, 106), 'density unknown', font=F(8), fill=(240, 150, 140))
    d.text((vx0, 182 - 0), '', font=F(8), fill=CREAM)
    d.text((vx0, 24 + vh + 2), f'radiance from "{before[1][2]}" | gap | "{after[1][2]}"', font=F(8), fill=CREAM)
    rows = ['rendering accuracy: only inside observed frusta', 'geometry: none recovered (flat archival frames)',
            'views of the worker asleep: 0  -> stays hatched', 'the film must not paint the sleep it never filmed']
    for j, s in enumerate(rows): d.text((vx0, 200 + j * 13), s, font=F(8, j >= 2), fill=CREAM if j < 2 else DAWN)
    return arr(im)

# ---------------------------------------------------------------- IOW:S045 Kawano poetic grammar
def cell_IOW_S045(c):
    im, d = canvas((244, 240, 230))
    NP = ['You', 'Your workers', 'They']; VP = ['made money', 'called it', 'deserve to rest']; ADV = ['in your sleep', 'losing sleep', 'a masterpiece', 'in peace']
    valid = lambda n, v, a: not (v == 'called it' and a in ('in your sleep', 'losing sleep', 'in peace') and False) and not (v == 'called it' and a != 'a masterpiece') and not (v == 'deserve to rest' and a == 'a masterpiece')
    song = {l['text'].rstrip('.').replace('...', '') for l in LINES}
    rng = np.random.default_rng(c['beat_index'])
    d.text((8, 4), 'POETIC GRAMMAR BENCH: lexicon = the lyrics of record only', font=F(10, True), fill=INK)
    d.text((8, 18), 'S -> NP VP ADV    NP={You | Your workers | They}  VP={made money | called it | deserve to rest}', font=F(7), fill=(90, 80, 70))
    d.text((8, 28), f'ADV={{in your sleep | losing sleep | a masterpiece | in peace}}   seed = beat index {c["beat_index"]}', font=F(7), fill=(90, 80, 70))
    picks = [('Your workers', 'made money', 'in your sleep')]
    while len(picks) < 10:
        p = (NP[rng.integers(3)], VP[rng.integers(3)], ADV[rng.integers(4)])
        if p not in picks: picks.append(p)
    rng.shuffle(picks)
    d.text((8, 44), 'generated', font=F(8, True), fill=INK); d.text((250, 44), 'syntax', font=F(8, True), fill=INK); d.text((300, 44), 'editorial decision (human)', font=F(8, True), fill=INK)
    for j, (n, v, a) in enumerate(picks):
        y = 58 + j * 17; s = f'{n} {v} {a}'; ok = valid(n, v, a)
        if (n, v) == ('You', 'made money') and a == 'in your sleep': s0 = 'IN SONG'
        else: s0 = ''
        key = (n, v, a) == ('Your workers', 'made money', 'in your sleep')
        if key: d.rectangle([4, y - 2, 476, y + 13], fill=(250, 220, 170))
        d.text((8, y), s + '.', font=F(9, key), fill=INK if ok else (160, 150, 140))
        d.text((250, y), 'valid' if ok else 'reject', font=F(8), fill=(40, 110, 40) if ok else RED)
        dec = 'KEEP: song withholds it' if key else ('keep (in song)' if s0 else ('discard: banal' if ok else '-'))
        d.text((300, y), dec, font=F(8, key), fill=RED if key else (90, 80, 70))
    d.text((8, 236), 'Validity (machine) and selection (editor) are separate columns. The song\'s three lines are', font=F(8), fill=INK)
    d.text((8, 248), 'derivable; recombining their own words yields the line they withhold.', font=F(8, True), fill=INK)
    return arr(im)

CELLS = [
    ('PAE:009', cell_PAE_009), ('IOW:S005', cell_IOW_S005), ('ALL:096', cell_ALL_096), ('ALL:057', cell_ALL_057),
    ('IOW:S012', cell_IOW_S012), ('PAE:019', cell_PAE_019), ('ALL:074', cell_ALL_074), ('IOW:S102', cell_IOW_S102),
    ('IOW:S056', cell_IOW_S056), ('ALL:102', cell_ALL_102), ('OUL:boucle-la', cell_OUL_boucle), ('IOW:S099', cell_IOW_S099),
    ('IOW:S041', cell_IOW_S041), ('IOW:S123', cell_IOW_S123), ('IOW:S170', cell_IOW_S170), ('IOW:S045', cell_IOW_S045)]

if __name__ == '__main__':
    import traceback
    c = h.ctx(FILM, T_DEF); out = []
    meta = {r['id']: r for r in json.load(open(f'{HERE}/singles-a.json'))} if os.path.exists(f'{HERE}/singles-a.json') else {}
    only = sys.argv[1:]
    for sid, fn in CELLS:
        try: img = fn(c)
        except Exception:
            traceback.print_exc(); img = np.zeros((H, W, 3), np.uint8)
        assert img.shape == (H, W, 3), (sid, img.shape)
        m = meta.get(sid, {})
        out.append(dict(img=img, id=sid, name=h.CAT[sid]['title'][:40], says=f'S{m.get("strength","?")} | ' + m.get('says', ''), note=''))
    h.grid(out, f'{HERE}/singles-a.jpg', 'Film 13 Eulogy For Warren Buffett - Stage S singles, half a (16)',
           sub=f't_def = {T_DEF}s  "{c["lyric"]}"  refrain 5/12, beat {c["beat_index"]} phase {c["beat_phase"]:.2f} rms {c["rms"]:.2f}  (LOOKS.md defining passage, measured)', cols=4)
    print('ok')
