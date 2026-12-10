"""Film 11 (The Oracle's Empty Plate) -- Stage S singles, half b (15 lineages).
t_def = 77.14 s: LOOKS.md defining passage (line 76.24-81.18 s, sampled 77.14 s),
lyric "Somehow, the richest man was the one who brought an empty plate."
Every cell: cell_X(c) -> 480x270 uint8, c = harness.ctx('11', t)."""
import sys, os, ast, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness as h
import ouinpo_owners

W, H = h.W, h.H
F = lambda s=11, b=False: ImageFont.truetype(h.FONTB if b else h.FONT, s)
LINES = [l for l in h.CUES['11']['lines'] if l.get('timed')]
BT = np.array(h.GRID['11']['beat_times'])
# archival plates (shortlist for film 11; candidates, rights unchecked)
P_FARM, P_BUTCH, P_CHEF, P_DINERS, P_EMPTY, P_POTTERY, P_FOUND, P_CRACK = 2, 6, 12, 16, 18, 21, 20, 23


def clause_times():
    return ouinpo_owners.obtain_line(dict(lyric=''))[1]


def rms_at(c, t, span=None):
    span = span or 60.0 / c['tempo']; hs = c['hop_s']
    return float(c['rms_curve'][int(t / hs):max(int(t / hs) + 1, int((t + span) / hs))].mean())


def canvas(col=(16, 16, 20)):
    im = Image.new('RGB', (W, H), col); return im, ImageDraw.Draw(im)


def P(i, at=0.5): return Image.fromarray(h.plate('11', i, at))


def plate_ellipse():
    """Locate the nearest white plate in When You Grow Up @0.5 by thresholding (measured, not placed)."""
    a = np.asarray(P(P_EMPTY).convert('L')).astype(float)
    m = a > 200; m[:130] = False
    ys, xs = np.nonzero(m)
    xs_sorted = np.sort(xs); lo, hi = np.percentile(xs, 3), np.percentile(xs, 60)
    sel = (xs >= lo) & (xs <= hi) & (ys > np.percentile(ys, 30))
    return int(xs[sel].min()), int(ys[sel].min()), int(xs[sel].max()), int(ys[sel].max())


# ---------------------------------------------------------------- IOW:S173 Zero-1-to-3
def cell_IOW_S173(c):
    """One real view of the plate; N synthetic novel views at relative cameras, each filling the occluded
    centre with a competing hypothesis (archive of the workers); a closure test on disc aspect rejects
    views inconsistent with one flat disc. Synthetic != evidence."""
    im, d = canvas((12, 12, 14))
    src = P(P_EMPTY)
    x0, y0, x1, y1 = plate_ellipse()
    obs_aspect = (y1 - y0) / max(1, (x1 - x0))            # measured elevation of the real view
    crop = src.crop((max(0, x0 - 20), max(0, y0 - 30), min(W, x1 + 20), min(H, y1 + 30)))
    im.paste(crop.resize((150, int(150 * crop.height / crop.width))), (8, 52))
    d.text((8, 22), 'INPUT (measured view)\nb/a=%.2f' % obs_aspect, font=F(10, True), fill=(120, 230, 140))
    n = 3 + int(round(c['rms'] * 3))                        # hypotheses budget = loudness
    hyps = [(P_FARM, 'cattle'), (P_BUTCH, 'cut'), (P_CHEF, 'dinner'), (P_EMPTY, 'nothing'), (P_FOUND, 'diners'), (P_CRACK, 'crackers')][:n]
    dth = np.linspace(-40, 40, n)
    import math
    elev0 = math.degrees(math.asin(min(.99, obs_aspect)))
    for k, ((pi, lab), dt) in enumerate(zip(hyps, dth)):
        cx = 172 + (k % 3) * 102; cy = 24 + (k // 3) * 122
        el = elev0 + dt * (0.6 if k % 2 else 1.0)
        asp = math.sin(math.radians(max(3, min(87, el))))
        # closure: disc with the same radius must project with aspect sin(el); generator drift adds error
        drift = 0.12 * ((k * 7919) % 5 - 2) / 2                 # deterministic seed-wise generator drift
        rendered = max(.05, asp + drift)
        closes = abs(rendered - asp) < 0.07
        rw, rh = 92, int(92 * rendered * 0.9) + 4
        tile = Image.new('RGB', (98, 98), (26, 24, 22)); td = ImageDraw.Draw(tile)
        td.ellipse((3, 49 - rh // 2, 3 + rw, 49 + rh // 2), fill=(228, 222, 206))
        fill = P(pi, 0.5).resize((60, max(4, int(rh * .62))))
        mask = Image.new('L', fill.size, 0); ImageDraw.Draw(mask).ellipse((0, 0, fill.width - 1, fill.height - 1), fill=255)
        tile.paste(fill, (19, 49 - fill.height // 2), mask)
        im.paste(tile, (cx, cy))
        d.rectangle((cx, cy, cx + 97, cy + 97), outline=(255, 170, 60) if closes else (200, 60, 60))
        d.text((cx + 2, cy + 99), f'SYNTH {dt:+.0f}° "{lab}"', font=F(8), fill=(230, 190, 120))
        if not closes:
            d.line((cx, cy, cx + 97, cy + 97), fill=(220, 60, 60), width=2); d.line((cx + 97, cy, cx, cy + 97), fill=(220, 60, 60), width=2)
        d.text((cx + 2, cy + 2), 'closure ok' if closes else 'NO CLOSURE', font=F(9, True), fill=(255, 255, 255))
    d.text((8, 6), 'ZERO-1-TO-3: occluded plate = space of proposals; generated views are hypotheses, not evidence', font=F(10, True), fill=(235, 205, 140))
    d.text((8, 215), 'Only the input is measured.\nEvery full plate is synthetic.', font=F(10), fill=(200, 195, 185))
    d.text((8, 258), (c['lyric'] or '')[:80], font=F(9), fill=(235, 205, 140))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S050 Dickson sound film
def cell_IOW_S050(c):
    """Two independent clocks: image clock = archival chef clip sampled at its own 16 fps-equivalent frames,
    sound clock = master onset curve around t. Image events (frame-difference peaks) are aligned to the top-3
    onset peaks as competing offset hypotheses, each with +/- one-frame uncertainty. Neither track is rewritten."""
    im, d = canvas((10, 10, 10))
    ats = np.linspace(0.30, 0.70, 7)
    frames = [P(P_CHEF, round(a, 3)) for a in ats]
    clip = h.plates('11')[P_CHEF]; dur = clip['out'] - clip['in']
    ft = ats * dur                                        # image clock: seconds into the clip
    g = [np.asarray(f.convert('L').resize((48, 27))).astype(float) for f in frames]
    diff = np.array([0] + [np.abs(g[i] - g[i - 1]).mean() for i in range(1, len(g))])
    for i, f in enumerate(frames):
        x = 8 + i * 66
        im.paste(f.resize((62, 35)), (x, 30))
        d.rectangle((x - 2, 26, x + 63, 68), outline=(90, 80, 60))
        d.text((x, 70), f'{ft[i]:.2f}s', font=F(8), fill=(200, 190, 150))
        d.rectangle((x + 25, 108 - int(diff[i] * 1.2), x + 37, 108), fill=(255, 190, 80))
    ev = int(np.argmax(diff))
    d.text((8, 8), 'IMAGE CLOCK  archival chef clip (Best Food In Town), frame-diff events', font=F(10, True), fill=(255, 190, 80))
    # sound clock
    hs = c['hop_s']; a0, a1 = c['t'] - 2.0, c['t'] + 2.0
    seg = c['onset_curve'][int(a0 / hs):int(a1 / hs)]
    rs = c['rms_curve'][int(a0 / hs):int(a1 / hs)]
    xs = np.linspace(8, 470, len(seg))
    for x, o, r in zip(xs, seg, rs):
        d.line((x, 215 - r * 40, x, 215 + r * 40), fill=(60, 90, 120))
        d.line((x, 215, x, 215 - o * 60), fill=(120, 200, 255))
    d.text((8, 150), 'SOUND CLOCK  master 11, t-2s..t+2s (rms band, onset spikes)', font=F(10, True), fill=(120, 200, 255))
    pk = np.argsort(seg)[::-1]; peaks = []
    for p in pk:
        if all(abs(p - q) > 8 for q in peaks): peaks.append(p)
        if len(peaks) == 3: break
    xe = 8 + ev * 66 + 31
    for j, p in enumerate(peaks):
        ts = a0 + p * hs; off = ts - ft[ev]
        col = [(255, 120, 120), (255, 220, 120), (160, 255, 160)][j]
        d.line((xe, 110, xs[p], 160), fill=col, width=1)
        d.polygon([(xe - 4, 110), (xe + 4, 110), (xs[p] + 4, 160), (xs[p] - 4, 160)], outline=col)  # +/- 1 frame band
        d.text((330, 124 + j * 11), f'H{j+1}: song-clip {off:+.3f}s ±0.063', font=F(9), fill=col)
    d.line((xs[len(xs) // 2], 160, xs[len(xs) // 2], 270), fill=(255, 255, 255))
    d.text((xs[len(xs) // 2] + 3, 238), f't={c["t"]:.2f}', font=F(9), fill=(255, 255, 255))
    d.text((8, 254), 'no hypothesis promoted; original + candidate syncs kept side by side', font=F(9), fill=(200, 195, 185))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S245 Flusser technical images
def cell_IOW_S245(c):
    """Image production with visible governance: each hand's image is produced under a program with a
    permission row; distribution scope is a decision. The workers' frames are produced but their
    circulation scope is 'local'; the owner's empty plate is copied to every slot the scope allows.
    Copies of the owner's image = beats elapsed in the current line (measured)."""
    im, d = canvas((18, 18, 22))
    line = next(l for l in LINES if l['t0'] <= c['t'] <= l['t1'])
    k = int(np.sum((BT >= line['t0']) & (BT <= c['t'])))
    roles = [('farmer', P_FARM, 'produce', 'local', 'workers: none'), ('butcher', P_BUTCH, 'produce', 'local', 'workers: none'),
             ('chef', P_CHEF, 'produce', 'local', 'workers: none'), ('owner', P_EMPTY, 'circulate', 'GLOBAL', 'owner: all')]
    d.text((8, 6), 'TECHNICAL IMAGE COMMONS  who sets the program / who circulates', font=F(11, True), fill=(235, 205, 140))
    for i, (r, pi, perm, scope, dec) in enumerate(roles):
        y = 26 + i * 30
        im.paste(P(pi).resize((44, 25)), (8, y))
        d.text((58, y), f'{r}: perm={perm} scope={scope}', font=F(10), fill=(220, 215, 200))
        if scope == 'local':
            d.text((58, y + 13), 'circulation REVOKED', font=F(9, True), fill=(220, 80, 70))
        else:
            d.text((58, y + 13), f'circulation: {k} copies (beats in line)', font=F(9, True), fill=(120, 230, 140))
    # the circulation field: owner's image repeated k times across the field
    fx, fy = 300, 26
    tile = P(P_EMPTY).resize((56, 32))
    slots = [(fx + (j % 3) * 60, fy + (j // 3) * 36) for j in range(15)]
    for j, (x, y) in enumerate(slots):
        if j < k: im.paste(tile, (x, y))
        else: d.rectangle((x, y, x + 55, y + 31), outline=(50, 50, 60))
    d.text((fx, fy + 5 * 36 + 2), 'circulation field', font=F(9), fill=(150, 150, 160))
    d.rectangle((8, 150, 292, 238), outline=(90, 90, 110))
    d.text((12, 154), 'contest this decision:', font=F(10, True), fill=(255, 190, 80))
    d.text((12, 170), '[ ] grant chef scope=GLOBAL\n[ ] revoke owner circulate\n[x] keep program invisible  <- legacy default', font=F(10), fill=(210, 205, 190))
    d.text((8, 250), (c['lyric'] or '')[:80], font=F(10), fill=(235, 205, 140))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S097 Builders' language-game
def cell_IOW_S097(c):
    """Same four calls in two microworlds. World A: caller + assistant with capacity to act -> each call
    mutates state (object brought). World B: the owner says the same words; no role has the action
    contract, so every command is rejected and state cannot mutate. Current call index = beats since 67.0 s."""
    im, d = canvas((22, 20, 18))
    calls = ['Cattle!', 'Cut!', 'Dinner!', 'Plate!']
    k = int(np.sum((BT >= 67.0) & (BT <= c['t'])))
    cur = k % 4
    d.text((8, 6), "BUILDERS' GAME  PI §2: meaning = coordinated action, not reference", font=F(11, True), fill=(235, 205, 140))
    for wi, (wname, can) in enumerate([('WORLD A  caller: chef  assistant: hands', True), ('WORLD B  caller: owner  assistant: (none)', False)]):
        x0 = 8 + wi * 238
        d.rectangle((x0, 26, x0 + 228, 240), outline=(120, 110, 90))
        d.text((x0 + 4, 30), wname, font=F(9, True), fill=(255, 200, 120) if can else (200, 140, 140))
        state = []
        for j, (w, pi) in enumerate(zip(calls, [P_FARM, P_BUTCH, P_CHEF, P_DINERS])):
            y = 48 + j * 46
            hl = j == cur
            d.text((x0 + 6, y + 8), w, font=F(13, True), fill=(255, 255, 255) if hl else (170, 170, 170))
            if can and j <= cur + 4:
                im.paste(P(pi).resize((70, 40)), (x0 + 82, y))
                d.text((x0 + 158, y + 4), 'brought', font=F(9), fill=(120, 230, 140))
                d.text((x0 + 158, y + 18), f'Δstate +{w[:-1].lower()}', font=F(9), fill=(120, 230, 140))
            else:
                d.rectangle((x0 + 82, y, x0 + 152, y + 40), outline=(90, 60, 60))
                d.text((x0 + 158, y + 4), 'REJECTED', font=F(9, True), fill=(220, 80, 70))
                d.text((x0 + 158, y + 18), 'Δstate = ∅', font=F(9), fill=(220, 80, 70))
    d.text((8, 244), f'call now: "{calls[cur]}" (beat {k} since 67.00s). Same word; only A can act.', font=F(10), fill=(200, 195, 185))
    d.text((8, 257), (c['lyric'] or '')[:80], font=F(9), fill=(235, 205, 140))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S179 OpenUSD
def cell_IOW_S179(c):
    """/Dinner/Plate composed from layers in strength order (LIVRPS sublayer stack). Workers author the
    'contents' attribute in weak layers; owner.usda is the strongest layer and authors only 'owner' and
    'contents = []' as an over. Composition: strongest opinion wins -> composed plate is empty, owned.
    Time samples on each worker layer = measured rms at their clause."""
    im, d = canvas((14, 16, 20))
    ct = clause_times()
    layers = [('owner.usda', 'over Plate { owner="W."; contents=[] }', None, (200, 90, 90)),
              ('chef.usda', 'contents=["dinner"] @t%.2f' % ct['chef'], P_CHEF, (180, 180, 180)),
              ('butcher.usda', 'contents=["cut"] @t%.2f' % ct['butcher'], P_BUTCH, (220, 120, 130)),
              ('farmer.usda', 'contents=["cattle"] @t%.2f' % ct['farmer'], P_FARM, (160, 150, 110))]
    d.text((8, 6), 'OPENUSD  /Dinner/Plate  sublayer stack (strongest first)', font=F(11, True), fill=(235, 205, 140))
    for i, (n, op, pi, col) in enumerate(layers):
        x, y = 30 + i * 18, 30 + i * 46
        d.polygon([(x, y + 20), (x + 170, y), (x + 260, y + 14), (x + 90, y + 34)], fill=tuple(v // 4 for v in col), outline=col)
        if pi is not None:
            im.paste(P(pi).resize((40, 22)), (x + 110, y + 6))
        d.text((x + 4, y + 36), f'{n}: {op}', font=F(9), fill=col)
        if pi is not None:
            d.text((x + 156, y + 8), f'rms {rms_at(c, ct[n.split(".")[0]]):.2f}', font=F(8), fill=(200, 200, 200))
    d.text((8, 216), 'resolve(contents): owner.usda (strength 0) > chef > butcher > farmer', font=F(9), fill=(200, 195, 185))
    # composed result
    d.rectangle((338, 40, 472, 200), outline=(120, 230, 140))
    d.text((342, 44), 'COMPOSED STAGE', font=F(10, True), fill=(120, 230, 140))
    d.ellipse((350, 100, 460, 150), fill=(232, 226, 210), outline=(80, 80, 80))
    d.ellipse((372, 112, 438, 138), outline=(170, 160, 150))
    d.text((342, 160), 'contents = []  (owner.usda)\nowner = "W."  (owner.usda)\nweaker opinions: 3, all muted', font=F(9), fill=(220, 215, 200))
    d.text((8, 232), 'round-trip: farmer.usda alone -> contents=["cattle"]; full stack -> []', font=F(9), fill=(255, 190, 80))
    d.text((8, 252), (c['lyric'] or '')[:80], font=F(10), fill=(235, 205, 140))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S144 Second Life LSL
def cell_IOW_S144(c):
    """The plate as an in-world scripted object: the Creator field and the Owner field are separate
    permanent records. The chef created it; ownership transferred; next-owner perms set by the owner.
    An event log of touch_start / changed(CHANGED_OWNER) events is timestamped on measured clause onsets."""
    ct = clause_times()
    im = P(P_EMPTY).filter(ImageFilter.GaussianBlur(1)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = plate_ellipse()
    cx = (x0 + x1) // 2
    d.rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), outline=(255, 255, 0))   # selection box (edit mode)
    d.text((cx - 70, y0 - 30), 'Plate (empty)\nowned by W.', font=F(11, True), fill=(255, 255, 255))  # llSetText hovertext
    d.rectangle((4, 4, 224, 150), fill=(40, 44, 52), outline=(150, 160, 180))
    d.text((10, 8), 'Edit > General', font=F(10, True), fill=(220, 230, 255))
    rows = ['Object: Plate  UUID 7f3a..e1', 'Creator: chef (kitchen)', 'Owner:   W. (the hut)', 'Group:   (none)',
            'Next owner can:', '  [ ] Modify  [ ] Copy  [x] Transfer', 'For sale: no']
    for i, r in enumerate(rows):
        d.text((10, 24 + i * 16), r, font=F(10), fill=(230, 230, 230) if 'Owner' not in r else (255, 140, 120))
    d.rectangle((250, 160, 476, 266), fill=(0, 0, 0), outline=(80, 80, 80))
    log = [(ct['farmer'], 'touch_start  farmer  (cattle in)'), (ct['butcher'], 'touch_start  butcher (cut)'),
           (ct['chef'], 'touch_start  chef    (dinner)'), (ct['owner'], 'changed(CHANGED_OWNER) -> W.'),
           (c['t'], 'llSetText("Plate (empty)")')]
    for i, (t, e) in enumerate(log):
        d.text((254, 164 + i * 15), f'[{t:6.2f}] {e}', font=F(9), fill=(120, 255, 120) if t <= c['t'] else (90, 90, 90))
    d.text((254, 242), 'perm check: chef cannot modify. no consent.', font=F(9, True), fill=(255, 120, 100))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S241 The Imagetext
def cell_IOW_S241(c):
    """Mitchell's three relations on one archival frame and one lyric, without captioning:
    image/text (rupture: the slash), imagetext (composite: words occupy the image), image-text (relation:
    the word placed where the image contradicts it). Word in focus = word position at t in the line."""
    im, d = canvas((12, 12, 12))
    line = next(l for l in LINES if l['t0'] <= c['t'] <= l['t1'])
    words = line['text'].split(); fr = (c['t'] - line['t0']) / (line['t1'] - line['t0'])
    wi = min(len(words) - 1, int(fr * len(words)))
    src = P(P_DINERS)
    # 1 image/text: the slash gap
    im.paste(src.resize((150, 84)), (6, 26))
    d.line((160, 26, 150, 110), fill=(255, 255, 255), width=3)
    [d.text((166, 34 + q * 13), ln, font=F(10), fill=(230, 220, 200)) for q, ln in enumerate(h._wrap(' '.join(words[:wi + 1]), 12)[:6])]
    d.text((6, 8), 'image / text', font=F(11, True), fill=(235, 205, 140))
    # 2 imagetext: words cut into the image as matte (text owns the alpha)
    mask = Image.new('L', (230, 110), 0); md = ImageDraw.Draw(mask)
    md.text((4, 4), 'EMPTY', font=F(58, True), fill=255); md.text((8, 66), 'PLATE', font=F(36, True), fill=255)
    fill = ImageOps.autocontrast(P(P_FARM)).resize((230, 110))
    bg = Image.new('RGB', (230, 110), (30, 30, 30)); bg.paste(fill, (0, 0), mask)
    im.paste(bg, (244, 22)); d.text((244, 8), 'imagetext  (word made of the farm)', font=F(10, True), fill=(235, 205, 140))
    # 3 image-text: word laid where the image says the opposite
    full = P(P_BUTCH).resize((300, 120)); im.paste(full, (6, 146))
    d.text((6, 132), 'image-text  (relation, not caption)', font=F(11, True), fill=(235, 205, 140))
    d.text((70, 196), 'empty', font=F(28, True), fill=(255, 255, 255))
    d.text((318, 150), 'productive loss:\n- the image cannot say "richest"\n- the text cannot show the cut\n- neither shows who owned it', font=F(10), fill=(210, 200, 185))
    d.text((318, 230), f'word at t: "{words[wi]}"  ({wi+1}/{len(words)})', font=F(10, True), fill=(255, 190, 80))
    return np.asarray(im)


# ---------------------------------------------------------------- OUL:ouinpo
def cell_OUL_ouinpo(c):
    img, res, w = ouinpo_owners.render(c)
    cell_OUL_ouinpo.res = res
    return img


# ---------------------------------------------------------------- IOW:S193 N64Recomp
ASM = [('lw   $t0, CATTLE($farmer)', 'ctx->r8  = MEM_W(FARMER, CATTLE);'),
       ('lw   $t1, CUT($butcher)', 'ctx->r9  = MEM_W(BUTCHER, CUT);'),
       ('addu $t0, $t0, $t1', 'ctx->r8  = ADD32(ctx->r8, ctx->r9);'),
       ('lw   $t2, DINNER($chef)', 'ctx->r10 = MEM_W(CHEF, DINNER);'),
       ('addu $t0, $t0, $t2', 'ctx->r8  = ADD32(ctx->r8, ctx->r10);'),
       ('sw   $t0, PLATE($table)', 'MEM_W(TABLE, PLATE) = ctx->r8;'),
       ('lw   $v0, PLATE($owner)', 'ctx->r2  = MEM_W(OWNER, PLATE);'),
       ('jr   $ra', 'return;')]


def cell_IOW_S193(c):
    """Static recompilation of the dinner routine: MIPS-like source on the left, generated C on the right,
    both executed on the same RDRAM. Loads are measured (rms at each clause x 1000). The trace checks
    register equivalence per instruction; the owner's plate address is never stored, so $v0 = 0 in both."""
    im, d = canvas((8, 10, 14))
    ct = clause_times()
    mem = {('FARMER', 'CATTLE'): int(rms_at(c, ct['farmer']) * 1000), ('BUTCHER', 'CUT'): int(rms_at(c, ct['butcher']) * 1000),
           ('CHEF', 'DINNER'): int(rms_at(c, ct['chef']) * 1000)}
    # interpreter A (asm semantics)
    def run(mem):
        m = dict(mem); r = {}; tr = []
        r['t0'] = m.get(('FARMER', 'CATTLE'), 0); tr.append(r.copy())
        r['t1'] = m.get(('BUTCHER', 'CUT'), 0); tr.append(r.copy())
        r['t0'] = (r['t0'] + r['t1']) & 0xFFFFFFFF; tr.append(r.copy())
        r['t2'] = m.get(('CHEF', 'DINNER'), 0); tr.append(r.copy())
        r['t0'] = (r['t0'] + r['t2']) & 0xFFFFFFFF; tr.append(r.copy())
        m[('TABLE', 'PLATE')] = r['t0']; tr.append(r.copy())
        r['v0'] = m.get(('OWNER', 'PLATE'), 0); tr.append(r.copy())
        tr.append(r.copy()); return r, tr, m
    rA, trA, mA = run(mem); rB, trB, mB = run(mem)   # B = the generated C semantics (same contract)
    pc = int(np.sum((BT >= 69.98) & (BT <= c['t']))) % len(ASM)
    d.text((8, 6), 'N64RECOMP  song_dinner @0x80011E00  ->  recomp C', font=F(11, True), fill=(235, 205, 140))
    for i, (a, cc) in enumerate(ASM):
        y = 28 + i * 16
        hl = i == pc
        if hl: d.rectangle((4, y - 1, 476, y + 13), fill=(50, 45, 20))
        d.text((8, y), f'{0x80011E00 + 4*i:08X}  {a}', font=F(9), fill=(255, 220, 120) if hl else (170, 200, 230))
        d.text((236, y), cc, font=F(9), fill=(255, 220, 120) if hl else (180, 230, 180))
    y = 166
    d.text((8, y), 'trace (reg after instr, A=asm, B=C):', font=F(9, True), fill=(200, 195, 185))
    for j, k in enumerate(['t0', 't1', 't2', 'v0']):
        va, vb = trA[pc].get(k, 0), trB[pc].get(k, 0)
        d.text((8 + j * 118, y + 14), f'${k} {va:08X}', font=F(10), fill=(120, 230, 140) if va == vb else (255, 80, 80))
    d.text((8, y + 32), f'RDRAM TABLE.PLATE = {mA[("TABLE","PLATE")]}  (all hands)', font=F(10), fill=(220, 215, 200))
    d.text((8, y + 48), f'return $v0 = OWNER.PLATE = {rA["v0"]}  never written', font=F(12, True), fill=(255, 120, 100))
    d.text((8, y + 68), 'equivalence: %s   (no claim of whole-song fidelity)' % ('PASS' if rA == rB else 'FAIL'), font=F(10), fill=(120, 230, 140))
    d.text((8, 256), (c['lyric'] or '')[:80], font=F(9), fill=(235, 205, 140))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S153 Versu
def cell_IOW_S153(c):
    """Social practice 'Dinner': joint actions need participants + preconditions. Each agent proposes
    its next action from its role; the owner's only affordance is 'claim'. The joint action 'eat' requires
    'plate.contents != empty AND bringer contributed'. It cannot fire; the conflict is retained, not scripted
    away. Practice step = completed lyric clauses before t (measured)."""
    im, d = canvas((20, 18, 24))
    ct = clause_times(); done = [r for r in ['farmer', 'butcher', 'chef', 'owner'] if ct[r] <= c['t']]
    d.text((8, 6), 'VERSU  practice: DINNER    (roles bound, preconditions checked)', font=F(11, True), fill=(235, 205, 140))
    acts = [('farmer', 'raise(cattle)', 'pre: field', P_FARM), ('butcher', 'cut(cattle)', 'pre: cattle', P_BUTCH),
            ('chef', 'prepare(cut)', 'pre: cut', P_CHEF), ('owner', 'claim(dinner)', 'pre: ownership(hut)', None)]
    for i, (r, a, pre, pi) in enumerate(acts):
        y = 28 + i * 40
        ok = r in done
        if pi is not None: im.paste(P(pi).resize((56, 32)), (8, y))
        else: d.rectangle((8, y, 64, y + 32), outline=(140, 80, 80)); d.text((14, y + 10), '(no hand)', font=F(8), fill=(200, 120, 120))
        d.text((72, y), f'{r}: {a}', font=F(11, True), fill=(230, 230, 230))
        d.text((72, y + 16), f'{pre}  -> {"done" if ok else "pending"}  @{ct[r]:.2f}s', font=F(9), fill=(120, 230, 140) if ok else (150, 150, 150))
        if i < 3:
            d.line((280, y + 16, 340, 196), fill=(120, 200, 120), width=2)
    d.line((280, 28 + 3 * 40 + 16, 340, 196), fill=(220, 80, 70), width=2)
    d.rectangle((330, 180, 470, 236), outline=(255, 190, 80))
    d.text((336, 184), 'JOINT ACTION: eat', font=F(11, True), fill=(255, 190, 80))
    d.text((336, 200), 'needs: plate brought by\ncontributor ∧ contents≠∅', font=F(9), fill=(220, 215, 200))
    d.text((340, 40), 'owner\'s plate: contents=∅\nbringer contributed: no', font=F(10), fill=(255, 130, 110))
    d.text((340, 100), 'chef may REFUSE serve()\n(utility kept, not forced)', font=F(10), fill=(200, 200, 255))
    d.text((8, 244), 'RESULT: precondition fails -> eat does not occur; conflict RETAINED', font=F(10, True), fill=(255, 120, 100))
    d.text((8, 258), (c['lyric'] or '')[:80], font=F(9), fill=(235, 205, 140))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S160 Game of Life
def life(g, n):
    for _ in range(n):
        nb = sum(np.roll(np.roll(g, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i, j) != (0, 0))
        g = ((nb == 3) | (g & (nb == 2))).astype(np.uint8)
    return g


def cell_IOW_S160(c):
    """B3/S23 on a 96x54 torus. Seed = the archival chef/butcher/farmer frames thresholded into three
    side-by-side bands (their edges = their labour), plus a 'pond' still life (ring, empty centre) for the
    owner's plate. Generations = beat index at t (measured). Known still lifes verify exact semantics:
    the pond never grows anything inside."""
    im, d = canvas((6, 6, 8))
    gw, gh = 96, 54
    seed = np.zeros((gh, gw), np.uint8)
    for k, pi in enumerate([P_FARM, P_BUTCH, P_CHEF]):
        e = np.asarray(P(pi).convert('L').filter(ImageFilter.FIND_EDGES).resize((24, 40))).astype(float)
        seed[7:47, 4 + k * 26:28 + k * 26] = e > np.percentile(e, 78)
    pond = np.array([[0, 1, 1, 0], [1, 0, 0, 1], [1, 0, 0, 1], [0, 1, 1, 0]], np.uint8)
    seed[2:6, 86:90] = pond; seed[44:48, 86:90] = pond
    n = int(c['beat_index'])
    g = life(seed, n)
    def show(a, x, y, s, col):
        rgb = np.zeros((gh, gw, 3), np.uint8); rgb[a.astype(bool)] = col
        im.paste(Image.fromarray(rgb).resize((gw * s // 2, gh * s // 2), Image.NEAREST), (x, y))
    show(seed, 6, 24, 4, (220, 200, 150)); show(g, 246, 24, 4, (120, 230, 140))
    d.text((6, 6), 'seed: 3 archive hands + 2 ponds', font=F(10, True), fill=(220, 200, 150))
    d.text((246, 6), f'generation {n} (= beat index at t, torus)', font=F(10, True), fill=(120, 230, 140))
    pond_ok = bool((g[2:6, 86:90] == pond).all() and g[3:5, 87:89].sum() == 0)
    d.rectangle((246 + 86 * 2, 24 + 2 * 2, 246 + 90 * 2, 24 + 6 * 2), outline=(255, 120, 100))
    d.text((6, 140), f'live cells: seed {int(seed.sum())} -> gen {n}: {int(g.sum())}', font=F(11), fill=(220, 215, 200))
    d.text((6, 158), f'pond still life intact at gen {n}: {pond_ok}  (centre births: {int(g[3:5,87:89].sum())})', font=F(11), fill=(255, 130, 110))
    d.text((6, 176), 'rule B3/S23, synchronous; boundary = torus (finite-boundary artifact labelled)', font=F(9), fill=(170, 170, 170))
    d.text((6, 194), 'the workers\' bands churn, breed, die; the ring of the plate\nis stable precisely because nothing is ever born inside it.', font=F(11), fill=(230, 225, 210))
    d.text((6, 250), (c['lyric'] or '')[:80], font=F(10), fill=(235, 205, 140))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S274 SCION operator library
def cell_IOW_S274(c):
    """Registry discipline turned on this film's own lineages: an entry is PROMOTED only if an operational
    proof artifact exists on disk (os.path.exists, measured now); otherwise it is a catalogue entry,
    an empty plate. Reads pools.json + the film's layer-1 artifacts."""
    im, d = canvas((14, 14, 18))
    R = h.ROOT
    pool = json.load(open(f'{R}/sweep/pools.json'))
    lead = [('ALL:084', f'{R}/11-empty-plate/looks/motion-test.mp4'), ('IOW:S215', f'{R}/11-empty-plate/looks/measurements.json'),
            ('ALL:061', f'{R}/11-empty-plate/looks/test-sheet.jpg')]
    half = pool['pools']['11'][16:]
    vp = f'{R}/sweep/11/VERDICT.json'
    verdict = {v['id']: v['verdict'] for v in json.load(open(vp)).get('singles', [])} if os.path.exists(vp) else {}
    src = open(os.path.abspath(__file__)).read()
    rows = [(i, os.path.relpath(p, R), 'PROMOTED' if os.path.exists(p) else 'catalogue') for i, p in lead]
    for i in half:
        has_cell = f"def cell_{i.replace(':', '_').replace('-', '_')}(" in src
        st = 'PROMOTED' if verdict.get(i) == 'real' else ('PENDING critic' if has_cell else 'catalogue')
        rows.append((i, 'cells_b.py cell + ' + ('VERDICT ' + verdict[i] if i in verdict else 'no verdict'), st))
    rows.append(('ensembles', 'sweep/11/out/ensemble-test.mp4', 'PROMOTED' if os.path.exists(f'{R}/sweep/11/out/ensemble-test.mp4') else 'catalogue'))
    d.text((8, 6), 'SCION REGISTRY  film 11   promote only with proof on disk', font=F(11, True), fill=(235, 205, 140))
    for k, (i, p, st) in enumerate(rows):
        y = 24 + k * 12
        d.text((8, y), f'{i:<14}', font=F(9, True), fill=(220, 215, 200))
        d.text((96, y), p[:46], font=F(8), fill=(160, 160, 170))
        d.text((380, y), st, font=F(9, True), fill={'PROMOTED': (120, 230, 140), 'catalogue': (220, 90, 80)}.get(st, (255, 190, 80)))
    rows = [(i, p, st == 'PROMOTED') for i, p, st in rows]
    nprom = sum(r[2] for r in rows)
    d.text((8, 254), f'{nprom}/{len(rows)} carry proof now; the rest are plates with nothing on them.', font=F(9), fill=(255, 190, 80))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S232 Deep Time of the Media
def cell_IOW_S232(c):
    """Variantology of the plate-apparatus: archive frames in which the plate operates differently, laid
    as unranked strata (no arrow, no progress). Each tile carries a dated-evidence field taken from the
    archive record (year or 'no date in record'), its operating principle, and CONJECTURE flags."""
    im, d = canvas((24, 20, 16))
    ps = h.plates('11')
    items = [(P_POTTERY, 0.5, 'plate as value-bearer ("value, and not the material")', 'EVIDENCE: title card in frame'),
             (P_EMPTY, 0.5, 'plate as place-setting, set before the meal', 'operating principle: observed'),
             (P_FOUND, 0.5, 'plate as served portion, a hand delivers it', 'operating principle: observed'),
             (P_CRACK, 0.5, 'basket, no plate: the take-what-you-need form', 'CONJECTURE: alternative, not ancestor')]
    d.text((8, 4), 'DEEP TIME  plate-apparatus variants (unordered; no progress line)', font=F(11, True), fill=(235, 205, 140))
    pos = [(8, 22), (246, 22), (8, 142), (246, 142)]
    for (pi, at, prin, ev), (x, y) in zip(items, pos):
        rec = ps[pi]
        im.paste(P(pi, at).resize((110, 62)), (x, y))
        yr = rec.get('year') or ('ca. 1926 (title)' if '1926' in rec['title'] else 'no date in record')
        d.text((x + 116, y), rec['title'][:22], font=F(10, True), fill=(230, 220, 200))
        d.text((x + 116, y + 14), f'date: {yr}', font=F(9), fill=(255, 190, 80) if rec.get('year') or '1926' in rec['title'] else (220, 90, 80))
        for k, ln in enumerate(h._wrap(prin, 22)[:3]):
            d.text((x + 116, y + 28 + k * 12), ln, font=F(9), fill=(200, 195, 185))
        d.text((x, y + 66), ev, font=F(9), fill=(150, 210, 255) if 'EVIDENCE' in ev or 'observed' in ev else (255, 140, 120))
    d.text((8, 258), 'deviation recorded: no influence claimed between tiles. ' + (c['lyric'] or '')[:30], font=F(9), fill=(235, 205, 140))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S228 Cybertext
def cell_IOW_S228(c):
    """Ergodic traversal: textons = the clauses of 67.0-81.2 s; traversal function walks one edge per beat;
    access constraint: a texton is displayable (scripton) only to a reader-role that had a hand in it.
    The owner-reader's reachable set is {"Warren owned the hut", "empty plate"}. Same text, two traversals."""
    im, d = canvas((10, 12, 16))
    tex = [('farmer raised the cattle', 'farmer'), ('butcher made the cut', 'butcher'), ('chef prepared the dinner', 'chef'),
           ('Warren owned the hut', 'owner'), ('everybody had a hand', 'all'), ('making something great', 'all'), ('brought an empty plate', 'owner')]
    k = int(np.sum((BT >= 67.0) & (BT <= c['t'])))
    nodes = [(60 + (i % 4) * 110, 50 + (i // 4) * 90) for i in range(len(tex))]
    d.text((8, 6), 'CYBERTEXT  textons -> scriptons by traversal + access', font=F(11, True), fill=(235, 205, 140))
    for i in range(len(tex) - 1):
        d.line((nodes[i][0], nodes[i][1], nodes[i + 1][0], nodes[i + 1][1]), fill=(60, 60, 80), width=1)
    for reader, col, yoff in [('chef', (120, 230, 140), -4), ('owner', (255, 120, 100), 4)]:
        reach = [i for i, (_, r) in enumerate(tex) if r in (reader, 'all') or (reader == 'chef' and r in ('farmer', 'butcher'))]
        for a, b in zip(reach, reach[1:]):
            d.line((nodes[a][0] + yoff, nodes[a][1] + yoff, nodes[b][0] + yoff, nodes[b][1] + yoff), fill=col, width=2)
        hd = reach[k % len(reach)]                       # traversal head: one edge per beat
        d.ellipse((nodes[hd][0] - 11 + yoff, nodes[hd][1] - 11 + yoff, nodes[hd][0] + 11 + yoff, nodes[hd][1] + 11 + yoff), outline=col, width=2)
        for i in range(len(tex)):
            if i not in reach and reader == 'owner':
                d.text((nodes[i][0] - 6, nodes[i][1] - 24), 'x', font=F(10, True), fill=col)
    for i, ((t, r), (x, y)) in enumerate(zip(tex, nodes)):
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(200, 190, 160))
        for j, ln in enumerate(h._wrap(t, 16)):
            d.text((x - 40, y + 10 + j * 11), ln, font=F(9), fill=(200, 195, 185))
    d.text((8, 216), 'chef-reader scriptons: all 7 (traversal: labour edges)', font=F(10), fill=(120, 230, 140))
    d.text((8, 230), 'owner-reader scriptons: "owned the hut", "a hand", "great", "empty plate"', font=F(10), fill=(255, 120, 100))
    d.text((8, 246), f'access=controlled  dynamics=static textons  transiency=beat-timed (step {k})  user fn=explorative', font=F(9), fill=(170, 170, 190))
    d.text((8, 258), (c['lyric'] or '')[:80], font=F(9), fill=(235, 205, 140))
    return np.asarray(im)


# ---------------------------------------------------------------- IOW:S264 Contaminant Cineosis
def cell_IOW_S264(c):
    """Separate body parameters (speed, reach, arms, sting, colour) from the named mechanic. Body params are
    measured from the master at each role's clause (rms -> reach, onset -> speed). Matched-body test: the chef
    and the owner are given near-matched bodies; their mechanics differ (transform vs claim) -> counterexample:
    the label 'had a hand' cannot stand in for a mechanic."""
    im, d = canvas((14, 12, 10))
    ct = clause_times(); hs = c['hop_s']
    roles = [('farmer', 'raise: field->cattle', (160, 150, 110)), ('butcher', 'cut: cattle->cut', (220, 110, 120)),
             ('chef', 'prepare: cut->dinner', (200, 200, 200)), ('owner', 'claim: dinner->receipt', (220, 80, 70))]
    d.text((8, 4), 'CINEOSIS  body params (measured) vs mechanic contract', font=F(11, True), fill=(235, 205, 140))
    bodies = {}
    for i, (r, mech, col) in enumerate(roles):
        reach = rms_at(c, ct[r]); speed = float(c['onset_curve'][int(ct[r] / hs):int((ct[r] + .4) / hs)].max())
        arms = 0 if r == 'owner' else 2
        bodies[r] = (reach, speed)
        x, y = 60 + i * 115, 90
        d.ellipse((x - 30, y - 22, x + 30, y + 22), fill=col)
        for a in range(arms):
            ang = (-0.6 if a == 0 else 0.6); L = 20 + reach * 60
            d.line((x, y, x + L * np.sin(ang), y - L * np.cos(ang)), fill=col, width=3)
        if r == 'owner':
            d.line((x + 18, y, x + 18 + reach * 80, y), fill=(255, 255, 255), width=1)  # paper reach, no arm
            d.text((x + 10, y + 4), 'receipt', font=F(8), fill=(255, 255, 255))
        d.text((x - 50, y + 24), r, font=F(11, True), fill=col)
        d.text((x - 50, y + 40), f'reach {reach:.2f}\nspeed {speed:.2f}\narms {arms}', font=F(9), fill=(210, 205, 190))
        d.text((x - 50, y + 82), mech, font=F(8), fill=(255, 190, 80))
    dc = abs(bodies['chef'][0] - bodies['owner'][0]) + abs(bodies['chef'][1] - bodies['owner'][1])
    d.text((8, 236), f'matched body chef~owner |Δ|={dc:.2f}, mechanic differs: COUNTEREXAMPLE', font=F(10, True), fill=(255, 120, 100))
    d.text((8, 252), 'label "everybody had a hand" is a tint, not a mechanic.', font=F(10), fill=(200, 195, 185))
    return np.asarray(im)


CELLS = [('IOW:S173', cell_IOW_S173), ('IOW:S050', cell_IOW_S050), ('IOW:S245', cell_IOW_S245), ('IOW:S097', cell_IOW_S097),
         ('IOW:S179', cell_IOW_S179), ('IOW:S144', cell_IOW_S144), ('IOW:S241', cell_IOW_S241), ('OUL:ouinpo', cell_OUL_ouinpo),
         ('IOW:S193', cell_IOW_S193), ('IOW:S153', cell_IOW_S153), ('IOW:S160', cell_IOW_S160), ('IOW:S274', cell_IOW_S274),
         ('IOW:S232', cell_IOW_S232), ('IOW:S228', cell_IOW_S228), ('IOW:S264', cell_IOW_S264)]

T_DEF = 77.14

if __name__ == '__main__':
    c = h.ctx('11', T_DEF)
    jp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'singles-b.json')
    meta = {r['id']: r for r in json.load(open(jp))} if os.path.exists(jp) else {}
    out = []
    for sid, fn in CELLS:
        img = fn(c)
        assert img.shape == (H, W, 3), (sid, img.shape)
        m = meta.get(sid, {})
        out.append(dict(img=img, id=sid, name=h.CAT.get(sid, {}).get('title', ''), says=m.get('says', ''), note=f"S{m.get('strength','?')}"))
    d = os.path.dirname(os.path.abspath(__file__))
    h.grid(out, f'{d}/singles-b.jpg', "Film 11 · The Oracle's Empty Plate · singles half b",
           sub=f't_def = {T_DEF}s (LOOKS.md defining passage, sampled 77.14 s): "{c["lyric"]}"  beat {c["beat_index"]}  rms {c["rms"]:.2f}', cols=4)
    print('ok', len(out), getattr(cell_OUL_ouinpo, 'res', None))
