"""Film 12 . Warren Buffett (the ambush) . Stage S singles, half b (pools['12'][16:], 15 lineages).

t_def = 107.90 s: the beat after the ASR onset of "machine?" (107.58 s) on the line
"Who's responsible for the unaccountability machine?" (cue 104.44-108.08).  It is the defining passage of
12-warren-buffett/looks/LOOKS.md ("the wall is complete and the strobe fires on solid type";
measurements.json close_beat = 107.903).
Measured inputs only: harness.ctx (lyric, beat, section, rms/onset curves), cues.json, beatgrids.json,
12-warren-buffett/looks/measurements.json (66 ASR / inferred word onsets, the loop transform), and
archival plates: the two shots LOOKS.md uses (182ffbfe Berlin 1927 empty revolving door, fd98e48d Besler
1932 press pack; local copies in 12-warren-buffett/out) and harness.plate() shortlist hits.
Refused plates (as LOOKS.md): #0 De Joodsche invalide, #7 9/11, #10 Town Day 2014 (private individuals).
Archival frames are candidates, rights unchecked.  The addressee is never shown, drawn or synthesised.
"""
import sys, os, json, subprocess, itertools, hashlib
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import harness as h

FILM = '12'
W, H_ = 480, 270
ROOT = h.ROOT
T_DEF = 107.90
OUT = f'{ROOT}/sweep/12/out/b'; os.makedirs(OUT, exist_ok=True)
MEAS = json.load(open(f'{ROOT}/12-warren-buffett/looks/measurements.json'))
WORDS = MEAS['words']                         # word, t0, src asr|inferred
BEATS = np.array(h.GRID[FILM]['beat_times'])
SECS = h.GRID[FILM]['sections']
LINES = [l for l in h.CUES[FILM]['lines'] if l.get('timed')]
DOOR = f'{ROOT}/12-warren-buffett/out/182ffbfe.mp4'    # 5.35 s, empty revolving door
PACK = f'{ROOT}/12-warren-buffett/out/fd98e48d.mp4'    # 12.21 s, 1932 press pack aiming at camera
SAFE_PLATES = {1: 'radio studio (The House I Live In)', 2: 'dark doorway (Back-Room Boy)',
               3: 'crowd at cars (Stemmen verkiezingen 1922)', 11: 'press with binoculars (Moonwalk One)'}

INK, PAPER, GOLD, RED, BLUE = (20, 18, 16), (236, 228, 210), (235, 190, 100), (205, 50, 40), (70, 110, 200)

def F(sz, b=False): return ImageFont.truetype(h.FONTB if b else h.FONT, sz)
def canvas(col=(18, 17, 16)): im = Image.new('RGB', (W, H_), col); return im, ImageDraw.Draw(im)
def arr(im): return np.asarray(im.convert('RGB'), np.uint8)

def clip(path, sec, w=W, hh=H_):
    """One frame of a local archival shot at source second `sec` (cached), cover-cropped to w x hh."""
    key = hashlib.md5(f'{path}{sec:.3f}'.encode()).hexdigest()[:10]
    jp = f'{OUT}/f_{key}.jpg'
    if not os.path.exists(jp):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{sec:.3f}', '-i', path,
                        '-frames:v', '1', '-q:v', '3', jp], timeout=60)
    im = Image.open(jp).convert('RGB')
    s = max(w / im.width, hh / im.height); im = im.resize((int(im.width * s + 1), int(im.height * s + 1)))
    l, tp = (im.width - w) // 2, (im.height - hh) // 2
    return im.crop((l, tp, l + w, tp + hh))

def door_t(t):   # LOOKS.md Look A loop: src 1.75-3.00 s retimed x0.81, starting at 31.30 s
    return 1.75 + ((t - 31.30) * 0.81) % 1.25
def pack_t(t):   # LOOKS.md Look D live index of the press pack (0.2-12.0 s used)
    return 0.2 + ((t - 31.30) % 11.8)
def pl(i, at=0.5, w=W, hh=H_):
    a = Image.fromarray(h.plate(FILM, i, at))
    return a.resize((w, hh)) if (w, hh) != (W, H_) else a
def sung(t): return [w for w in WORDS if w['t0'] <= t]
def beat_at(t): return int(np.searchsorted(BEATS, t)) - 1
def rms_at(c, t): return float(c['rms_curve'][min(int(t / c['hop_s']), len(c['rms_curve']) - 1)])
def onset_at(c, t):
    i = int(t / c['hop_s']); return float(c['onset_curve'][max(0, i - 2):i + 3].max())
def txt(d, xy, s, sz=10, col=(220, 214, 200), b=False): d.text(xy, s, font=F(sz, b), fill=col)
def foot(d, s): d.rectangle([0, H_ - 14, W, H_], fill=(8, 8, 8)); txt(d, (4, H_ - 13), s, 9, (150, 145, 135))


# ------------------------------------------------------------- IOW:S129 Soft Cinema
def cell_IOW_S129(c):
    """Database cinema: four screen regions, each filled at view time by an explicit rule over a tagged,
    versioned corpus (asset ID, tag, rule, seed, region) with the full selection trace printed."""
    corpus = [('182ffbfe', 'absence', lambda t: clip(DOOR, door_t(t), 1, 1)),
              ('fd98e48d', 'press', lambda t: clip(PACK, pack_t(t), 1, 1)),
              ('plate#1', 'machine', None), ('plate#2', 'absence', None),
              ('plate#3', 'money', None), ('plate#11', 'press', None)]
    TAG = {'WHO': 'absence', "WHO'S": 'absence', 'RESPONSIBLE': 'absence', 'ACCOUNTABLE': 'absence',
           'UNACCOUNTABILITY': 'machine', 'MACHINE?': 'machine', 'MONEY': 'money', 'PROFIT': 'money',
           'INVESTMENTS': 'money', 'PEOPLE': 'press', 'INVOLVED': 'press', 'KNOW': 'press', 'BUSY': 'machine'}
    regions = [(6, 20, 236, 128), (246, 20, 474, 88), (246, 94, 474, 162), (6, 134, 236, 196)]
    im, d = canvas((10, 10, 12))
    txt(d, (6, 4), 'SOFT CINEMA runtime . corpus v12b . selection at viewing time', 10, GOLD, True)
    ws = sung(c['t']); trace = []; used = set()
    for r, (x0, y0, x1, y1) in enumerate(regions):
        w = ws[-1 - r * 2]                                     # region r reads the word sung 2r words ago
        tag = TAG.get(w['word'], None)
        seed = c['beat_index'] * 31 + r
        cands = [k for k, a in enumerate(corpus) if a[1] == tag] or list(range(len(corpus)))
        free = [k for k in cands if k not in used] or [k for k in range(len(corpus)) if k not in used]
        k = free[seed % len(free)]; used.add(k)
        aid, atag, fn = corpus[k]
        ww, hh = x1 - x0, y1 - y0
        if fn is not None:
            src = clip(DOOR if aid == '182ffbfe' else PACK, door_t(w['t0']) if aid == '182ffbfe' else pack_t(w['t0']), ww, hh)
        else:
            src = pl(int(aid.split('#')[1]), 0.5, ww, hh)
        im.paste(src, (x0, y0)); d.rectangle([x0, y0, x1, y1], outline=GOLD if r == 0 else (90, 85, 75))
        d.rectangle([x0, y1 - 12, x0 + 150, y1], fill=(0, 0, 0))
        txt(d, (x0 + 2, y1 - 12), f'R{r} {aid} [{atag}]', 9, GOLD)
        trace.append(f'R{r}: word "{w["word"]}"@{w["t0"]:.2f} -> tag {tag or "none->any"} '
                     f'-> seed {seed} % {len(free)} (unused) -> {aid}')
    y = 200
    for line in trace: txt(d, (6, y), line, 9, (200, 196, 186)); y += 13
    foot(d, f'trace replayable: rule=tag(word[n-2r]), seed=beat_index*31+r, beat {c["beat_index"]}  t={c["t"]:.2f}s')
    return arr(im)


# ------------------------------------------------------------- IOW:S174 Paint3D
def cell_IOW_S174(c):
    """Albedo vs illumination: split the door plate into a lighting-free UV texture (albedo) and baked
    light, then relight the albedo with the press flashes fired on this beat (LOOKS.md C rig: 7 flashes,
    seeded by beat index). The albedo is invariant; only illumination moves."""
    src = clip(DOOR, door_t(c['t']), 160, 120).convert('L')
    a = np.asarray(src, float) / 255 + 1e-3
    illum = np.asarray(src.filter(ImageFilter.GaussianBlur(6)), float) / 255 + 1e-3
    alb = np.clip(a / illum * 0.5, 0, 1)
    rng = np.random.default_rng(c['beat_index'])
    nf = 7 if c['t'] >= MEAS['close_beat'] - 0.05 else int(rng.integers(2, 5))
    fired = sorted(rng.choice(7, nf, replace=False)) if nf < 7 else list(range(7))
    yy, xx = np.mgrid[0:120, 0:160]
    L = np.zeros((120, 160))
    for f in fired:
        fx = 10 + f * 23
        L += 1.0 / (1 + ((xx - fx) ** 2 + (yy - 60) ** 2) / 900.0)
    L = L / max(L.max(), 1e-6)
    relit = np.clip(alb * (0.15 + 1.2 * L), 0, 1)
    seam = np.abs(np.diff(alb, axis=1)).mean()
    im, d = canvas((12, 12, 12))
    txt(d, (6, 4), 'RELIGHTABLE SURFACE . empty door 182ffbfe as a UV texture', 10, GOLD, True)
    tiles = [(Image.fromarray((a * 255).clip(0, 255).astype(np.uint8)), 'BAKED (source light)'),
             (Image.fromarray((255 * (illum - illum.min()) / (np.ptp(illum) + 1e-6)).astype(np.uint8)), 'ILLUMINATION (inferred, stretched)'),
             (Image.fromarray((alb * 255).astype(np.uint8)), 'ALBEDO (inferred, invariant)')]
    for i, (t_, lab) in enumerate(tiles):
        im.paste(t_.convert('RGB'), (6 + i * 158, 24)); txt(d, (6 + i * 158, 146), lab, 9, (210, 205, 190))
    rl = Image.fromarray((relit * 255).astype(np.uint8)).convert('RGB').resize((200, 96))
    im.paste(rl, (6, 162))
    for f in range(7):
        x = 6 + int((10 + f * 23) / 160 * 200)
        d.ellipse([x - 3, 156, x + 3, 162], fill=(255, 255, 230) if f in fired else (60, 60, 60))
    txt(d, (214, 166), f'RELIT by flashes fired on beat {c["beat_index"]}:', 10, GOLD)
    txt(d, (214, 180), f'{fired}  ({nf}/7)', 10)
    txt(d, (214, 198), 'albedo unchanged under any press light:', 9)
    txt(d, (214, 210), 'the door carries no mark of who stood there', 9)
    txt(d, (214, 226), f'seam/gradient energy {seam:.3f} (measured)', 9, (160, 155, 145))
    txt(d, (214, 238), 'albedo/illum split = estimate, not measured', 9, BLUE)
    foot(d, f't={c["t"]:.2f}  door src {door_t(c["t"]):.2f}s (Look A loop)  rms {c["rms"]:.2f}')
    return arr(im)


# ------------------------------------------------------------- IOW:S092 Calvino
def cell_IOW_S092(c):
    """Combinatorial deed theatre: finite cast x finite deeds from the lyric; enumerate every raw
    assignment of actor/recipient to the asked deed, filter by constraints, count admissible stories."""
    cast = ['the singer', 'the busy man', 'the people involved', 'the machine', 'nobody']
    deeds = [('moves money', 56.20), ('extracts profit', 91.22), ('has investments', 100.86),
             ('is accountable for it', 95.60), ('is responsible for the machine', 105.84)]
    # constraints (from BIBLE / LOOKS): C1 the addressee is never shown -> cannot be enacted as actor on screen;
    # C2 no deed is self-inflicted; C3 'nobody signed a thing' (track 06) -> responsibility deed needs a signature,
    # only the singer signs (he asks on record); C4 the machine cannot be responsible for itself.
    raw, adm = 0, []
    for d_, _ in deeds:
        for a, r in itertools.permutations(cast, 2):
            raw += 1
            ok = a != 'the busy man' and not (a == 'the machine' and 'machine' in d_)
            if 'responsible' in d_ or 'accountable' in d_:
                ok = ok and a in ('nobody',)
            if a == 'nobody' and not ('responsible' in d_ or 'accountable' in d_): ok = False
            if ok: adm.append((a, d_, r))
    im, d = canvas((22, 16, 12))
    txt(d, (6, 4), 'DEED THEATRE . 5 characters x 5 deeds (lyric verbs, ASR-timed)', 10, GOLD, True)
    cur = [dd for dd in deeds if dd[1] <= c['t']][-1][0] if c['t'] >= 56.2 else None
    cell = 14
    for i, (dd, t0) in enumerate(deeds):
        y = 26 + i * 38
        on = dd == 'is responsible for the machine'
        txt(d, (6, y), f'{dd}', 10, GOLD if on else (200, 190, 170), on)
        txt(d, (6, y + 13), f'@{t0:.2f}s', 9, (140, 135, 125))
        for ai, a in enumerate(cast):
            for ri, r in enumerate(cast):
                x = 190 + ai * 30 + ri * 5; yy = y + ri * 6
                if a == r: continue
                k = (a, dd, r) in adm
                d.rectangle([x, yy, x + 4, yy + 4], fill=(240, 210, 120) if k else (70, 60, 50))
    for ai, a in enumerate(cast): txt(d, (190 + ai * 30, 216), a.split()[-1][:6], 8, (180, 170, 150))
    txt(d, (346, 26), f'raw assignments  {raw}', 10)
    txt(d, (346, 40), f'admissible       {len(adm)}', 10, GOLD, True)
    act = sorted({a for a, dd, r in adm if 'responsible' in dd})
    txt(d, (346, 58), 'actor of "responsible":', 9)
    txt(d, (346, 70), ', '.join(act) or '-', 11, RED, True)
    txt(d, (346, 92), 'C1 addressee never shown', 8, (170, 160, 140))
    txt(d, (346, 103), 'C2 no self-deed', 8, (170, 160, 140))
    txt(d, (346, 114), 'C3 unsigned -> only nobody', 8, (170, 160, 140))
    txt(d, (346, 125), 'C4 machine not for itself', 8, (170, 160, 140))
    txt(d, (346, 146), 'enumerated, not sampled;', 8, (170, 160, 140))
    txt(d, (346, 157), 'recount = permutations(5,2)x5', 8, (170, 160, 140))
    txt(d, (6, 232), f'NOW ({c["t"]:.2f}s): "{c["lyric"]}"', 9, (220, 214, 200))
    foot(d, f'every story the constraints admit ends with an actor that is not a person. deed now: {cur}')
    return arr(im)


# ------------------------------------------------------------- IOW:S067 Cage Busoni chart
def cell_IOW_S067(c):
    """Composition chart -> candidate score operations, with confidence. The song's own sections are the
    chart regions; each region gets a symbol from its measured mean dB; mappings that are measured are
    inked and compiled, hypothesised ones stay pencil with '?' and are NOT compiled."""
    im, d = canvas(PAPER)
    txt(d, (6, 4), 'CHART FOR "MR. BUFFETT" (after Busoni Chart for HPSCHD; mapping workbench)', 10, INK, True)
    dur = c['duration']; x0, x1 = 10, 470
    X = lambda t: x0 + (x1 - x0) * t / dur
    for i, s in enumerate(SECS):
        a, b = X(s['t0']), X(s['t1'])
        lvl = (s['mean_db'] + 60) / 45
        d.rectangle([a, 30, b, 110], outline=INK)
        hh = int(70 * max(0, min(1, lvl)))
        d.rectangle([a + 2, 108 - hh, b - 2, 108], fill=(120, 110, 95))
        txt(d, (a + 2, 32), f'{i}', 8, INK)
        if s['t0'] <= c['t'] < s['t1']:
            d.rectangle([a, 30, b, 110], outline=RED, width=3)
    for l in LINES:
        d.line([X(l['t0']), 114, X(l['t1']), 114], fill=INK, width=3)
    d.line([X(c['t']), 26, X(c['t']), 120], fill=RED, width=1)
    sec = [s for s in SECS if s['t0'] <= c['t'] < s['t1']][0]
    rows = [('region', f'section {c["section"]}  {sec["t0"]:.2f}-{sec["t1"]:.2f}s', 'measured', INK),
            ('symbol', f'bar height = mean {sec["mean_db"]} dB', 'measured', INK),
            ('op 1', f'density := rms {c["rms"]:.2f} -> {int(c["rms"]*12)} events/beat', 'compiled', INK),
            ('op 2', f'next region {SECS[c["section"]]["mean_db"] if c["section"] < len(SECS) else "-"} dB: collapse to silence', 'compiled', INK),
            ('op 3', 'I Ching (64) pick of the voice ?', 'hypothesis, NOT compiled', (150, 150, 150)),
            ('op 4', 'line-bar under region = "who is asked" ?', 'hypothesis, NOT compiled', (150, 150, 150))]
    y = 128
    for a, b, cf, col in rows:
        txt(d, (10, y), a, 10, col, True); txt(d, (70, y), b, 10, col); txt(d, (330, y), cf, 9, RED if 'NOT' in cf else INK)
        y += 16
    nxt = SECS[c['section']] if c['section'] < len(SECS) else None
    txt(d, (10, 228), f'chart says: after "machine?" the last region falls to {nxt["mean_db"] if nxt else "?"} dB (measured);', 9, INK)
    txt(d, (10, 240), 'what the silence MEANS is left as an unresolved mapping.', 9, RED)
    foot(d, f't={c["t"]:.2f}s  beat {c["beat_index"]}  sections/dB from beatgrids.json; lines from cues.json')
    return arr(im)


# ------------------------------------------------------------- IOW:S221 Deleuzian cineosis
def cell_IOW_S221(c):
    """Sign classification made testable: run discriminating measurements on the shot at t_def and
    keep competing labels with their evidence; the verdict may be 'unclassifiable'."""
    t0 = door_t(c['t'])
    f1 = np.asarray(clip(DOOR, t0, 240, 135).convert('L'), float)
    f2 = np.asarray(clip(DOOR, min(5.2, t0 + 0.2), 240, 135).convert('L'), float)
    motion = float(np.abs(f1 - f2).mean())
    im, d = canvas((14, 14, 16))
    fr = clip(DOOR, t0, 240, 135); im.paste(fr, (6, 22))
    txt(d, (6, 4), 'CINEOSIS TEST BENCH . shot 182ffbfe @ src %.2fs' % t0, 10, GOLD, True)
    tests = [('movement in frame (mean |dF| 0.2s)', f'{motion:.1f}/255', motion > 6),
             ('agent / reaction pair visible', 'no person in shot', False),
             ('face as close-up', 'none (structural: no addressee)', False),
             ('sound refers off-screen', f'voice rms {c["rms"]:.2f} names "you"', True),
             ('space disconnected from agent', 'door w/o occupant', True)]
    y = 158
    for q, v, ok in tests:
        txt(d, (6, y), ('YES ' if ok else 'no  ') + q, 9, GOLD if ok else (150, 145, 135)); txt(d, (6 + 222, y), '', 9)
        txt(d, (6, y + 9), '      ' + v, 8, (170, 165, 150)); y += 18
    cands = [('action-image (S-A-S\')', 0.05 if motion > 6 else 0.0, 'needs agent: FAILS'),
             ('affection-image (face)', 0.0, 'no face: FAILS'),
             ('any-space-whatever', 0.7, 'empty, disconnected: PASSES'),
             ('sonsign (pure sound situation)', 0.55, 'voice addresses absence: PASSES'),
             ('time-image / crystal', 0.2, 'loop is artist-made: UNDECIDED')]
    txt(d, (256, 24), 'competing labels (evidence-weighted)', 10, GOLD, True)
    for i, (n, s, why) in enumerate(cands):
        y = 42 + i * 22
        d.rectangle([256, y + 12, 256 + int(100 * s), y + 17], fill=GOLD if s > 0.5 else (90, 85, 75))
        txt(d, (256, y), n, 9, (230, 225, 210)); txt(d, (362, y + 9), why[:26], 8, (170, 165, 150))
    txt(d, (256, 162), 'verdict: DISAGREEMENT KEPT', 10, RED, True)
    txt(d, (256, 178), 'any-space-whatever vs sonsign both pass;', 9)
    txt(d, (256, 190), 'the label is not the evidence: the', 9)
    txt(d, (256, 202), 'discriminating test is the missing face,', 9)
    txt(d, (256, 214), 'and no source may supply one.', 9)
    foot(d, f't={c["t"]:.2f}s  lyric "{c["lyric"][:40]}..."  motion measured on 2 frames')
    return arr(im)


# ------------------------------------------------------------- IOW:S082 Marey
def cell_IOW_S082(c):
    """Chronophotography on one plate: the press pack sampled once per measured beat over the final
    question, superimposed on black (Marey's fixed-plate method), with a tracked landmark and labelled
    uncertain scale/cadence."""
    l = [x for x in LINES if x['t0'] <= c['t'] <= x['t1'] + 0.4][-1]
    bts = [b for b in BEATS if l['t0'] <= b <= c['t'] + 0.01]
    acc = np.zeros((200, 330), float); pts = []
    prev = None
    for b in bts:
        g = np.asarray(clip(PACK, pack_t(b), 330, 200).convert('L'), float)
        e = np.abs(np.diff(g, axis=0, prepend=g[:1])) + np.abs(np.diff(g, axis=1, prepend=g[:, :1]))
        acc = np.maximum(acc, e * 0.8)
        if prev is not None:
            m = np.abs(g - prev); m = (m > np.percentile(m, 97))
            ys, xs = np.nonzero(m)
            if len(xs): pts.append((xs.mean(), ys.mean()))
        prev = g
    acc = np.clip(acc * 2.0, 0, 255).astype(np.uint8)
    im, d = canvas((0, 0, 0))
    im.paste(Image.fromarray(acc).convert('RGB'), (6, 22))
    for i in range(len(pts) - 1):
        d.line([(6 + pts[i][0], 22 + pts[i][1]), (6 + pts[i + 1][0], 22 + pts[i + 1][1])], fill=RED, width=2)
    for i, p in enumerate(pts):
        d.ellipse([6 + p[0] - 3, 22 + p[1] - 3, 6 + p[0] + 3, 22 + p[1] + 3], fill=GOLD); txt(d, (10 + p[0], 22 + p[1]), str(i + 1), 8, GOLD)
    txt(d, (6, 4), 'STATION PHYSIOLOGIQUE . press pack fd98e48d, one exposure per beat', 10, GOLD, True)
    x = 342
    rows = [('film ID', 'fd98e48d (1932)'), ('subject', 'press pack'), ('', 'their subject: off-frame'),
            ('camera', 'unknown, fixed?'), ('interval', f'{l["t0"]:.2f}-{c["t"]:.2f}s'),
            ('exposures', f'{len(bts)} (beats)'), ('cadence', f'{60/c["tempo"]:.3f}s song beat'),
            ('', 'src fps 29.97 (assumed)'), ('scale', 'UNKNOWN'), ('', 'no reference rod'),
            ('landmark', 'max-motion centroid'), ('track pts', f'{len(pts)}')]
    for i, (a, b) in enumerate(rows):
        txt(d, (x, 24 + i * 15), a, 9, GOLD); txt(d, (x + (52 if a else 6), 24 + i * 15), b, 8)
    txt(d, (6, 228), 'The motion recorded is of the askers; the asked never enters the plate.', 10, (220, 214, 200))
    foot(d, f'no generalisation beyond sample; source time = (t-31.30) mod 11.8 + 0.2 (LOOKS.md D)')
    return arr(im)


# ------------------------------------------------------------- OUL:oubapo
OUB = {11: 'Mr. Buffett!', 12: "He calls it a sink.", 13: "I know you're a busy man.",
       21: "There's a lot of money moving around.", 22: 'Who is accountable for it?',
       23: 'You have a lot of investments.', 31: "There's a lot of people involved.",
       32: "There's a lot of profit being extracted.", 33: "Who's responsible for the unaccountability machine?"}
def cell_OUL_oubapo(c):
    """One frozen plate (the empty door, same crop x9), one frozen lyric caption per cell, two routes:
    rows (22 follows 21: 'it' = the money) and columns (22 follows 12: 'it' = the sink).
    Route labels outside the panels; the active cell is the one whose words are being sung at t."""
    plate = clip(DOOR, 1.75, 140, 74)            # frozen: one source frame, identical in every cell
    im, d = canvas((240, 234, 222))
    cur = 33 if c['lyric'] and 'machine' in c['lyric'] else None
    for r in range(3):
        for k in range(3):
            cid = (r + 1) * 10 + (k + 1)
            x, y = 34 + k * 148, 18 + r * 80
            im.paste(plate, (x, y))
            d.rectangle([x, y, x + 140, y + 74], outline=RED if cid == cur else INK, width=3 if cid == cur else 1)
            box = h._wrap(OUB[cid], 26)
            d.rectangle([x + 2, y + 2, x + 138, y + 4 + 11 * len(box)], fill=(250, 246, 232))
            for j, ln in enumerate(box): txt(d, (x + 4, y + 3 + 11 * j), ln, 9, INK, cid == 22)
            txt(d, (x + 124, y + 62), str(cid), 9, (250, 240, 200), True)
    txt(d, (2, 4), 'ROWS ->', 9, BLUE, True); txt(d, (4, 30), 'C', 10, RED, True); txt(d, (4, 42), 'O', 10, RED, True)
    txt(d, (4, 54), 'L', 10, RED, True); txt(d, (4, 66), 'S', 10, RED, True)
    txt(d, (110, 4), "row: 21 -> 22, 'it' = the money", 9, BLUE)
    txt(d, (290, 4), "col: 12 -> 22, 'it' = the sink", 9, RED)
    foot(d, f't={c["t"]:.2f}s sung: 33 (shared end).  same plate 182ffbfe@1.75s x9; captions = lyric verbatim')
    return arr(im)


# ------------------------------------------------------------- IOW:S189 ReAct
def cell_IOW_S189(c):
    """Interleaved Thought/Action/Observation over the film's REAL tools (harness plates, archive ledger),
    with no invented evidence, a budget in beats, and a block on repeated equivalent actions (the
    master's own echo 'machine... machine...')."""
    ps = h.plates(FILM)
    n_press = sum(1 for p in ps if 'press' in p['query'])
    led = open(f'{ROOT}/ARCHIVE-LEDGER.md').read()
    cleared = 'None of it is cleared' in led
    left = int((BEATS > c['t']).sum())
    steps = [('T', 'Need the actor of "responsible for the machine".'),
             ('A', 'ledger.lookup("Warren Buffett footage")'),
             ('O', 'ARCHIVE-LEDGER: "None of it is cleared."' if cleared else 'ledger: no entry'),
             ('A', f'plates(12, "press photographers...")'),
             ('O', f'{n_press} hits; press faces camera, subject off-frame'),
             ('A', 'plate(door 182ffbfe)'),
             ('O', 'revolving door, nobody inside (src 1.75-3.00 s)'),
             ('T', 'Evidence shows askers and an empty door; no actor.'),
             ('A', 'ask("who is responsible?")  @104.44'),
             ('O', 'no answer; master continues "machine..."'),
             ('A', 'ask("who is responsible?")  @"machine..."'),
             ('X', 'BLOCKED: equivalent to step 9 (repeat loop)'),
             ('C', 'claim: actor = UNSUPPORTED. not inferred.')]
    im, d = canvas((12, 14, 18))
    txt(d, (6, 4), 'EVIDENCE/ACTION INTERLEAVER . task: lyric @104.44s', 10, GOLD, True)
    col = {'T': (170, 190, 230), 'A': GOLD, 'O': (180, 220, 180), 'X': RED, 'C': (255, 255, 255)}
    nm = {'T': 'Thought', 'A': 'Action', 'O': 'Obs', 'X': 'Guard', 'C': 'Claim'}
    for i, (k, s) in enumerate(steps):
        txt(d, (6, 22 + i * 16), f'{i+1:>2} {nm[k]:<7}', 9, col[k], True); txt(d, (82, 22 + i * 16), s, 9, col[k])
    im.paste(clip(PACK, pack_t(c['t']), 110, 62), (364, 86)); im.paste(clip(DOOR, door_t(c['t']), 110, 62), (364, 118))
    d.rectangle([364, 86, 474, 180], outline=(90, 90, 90))
    txt(d, (364, 182), 'obs 5 / obs 7 (real tool returns)', 8, (150, 150, 150))
    txt(d, (300, 236), f'budget: {left} beats left', 9, GOLD)
    foot(d, f't={c["t"]:.2f}s beat {c["beat_index"]}; hits counted live from harness.plates; ledger read from file')
    return arr(im)


# ------------------------------------------------------------- IOW:S266 Contaminant Jelly Orchestra
def cell_IOW_S266(c):
    """Creature score: one jelly per sung word of the final question; bell contraction = measured onset
    strength at that word; matched control vs exception (one creature, the addressee slot, rule disabled)."""
    l = [x for x in LINES if x['t0'] <= c['t'] <= x['t1'] + 0.4][-1]
    ws = [w for w in WORDS if l['t0'] - 0.05 <= w['t0'] <= c['t']]
    im, d = canvas((6, 14, 26))
    txt(d, (6, 4), 'CREATURE SCORE . bell pulse = onset at each word (measured)', 10, GOLD, True)
    for half, (y0, lab) in enumerate([(30, 'CONTROL: every word drives its creature'),
                                       (150, 'EXCEPTION: rule disabled for WHO\'S only (the asked-for subject never answers)')]):
        txt(d, (6, y0 - 8 + 0), lab, 9, RED if half else (160, 200, 230))
        for i, w in enumerate(ws):
            x = 30 + i * (440 // max(1, len(ws)))
            o = onset_at(c, w['t0']); r = rms_at(c, w['t0'])
            exc = half == 1 and w['word'] in ("WHO'S",)
            pulse = 0 if exc else o
            bw = 22 + 18 * r; bh = 26 - 14 * pulse
            yy = y0 + 20
            col = (90, 90, 110) if exc else (int(120 + 130 * pulse), 200, 240)
            d.pieslice([x - bw / 2, yy, x + bw / 2, yy + 2 * bh], 180, 360, fill=col)
            for k in range(4):
                tx = x - bw / 3 + k * bw / 4.5
                d.line([tx, yy + bh, tx + (3 if exc else 6 * pulse * (-1) ** k), yy + bh + 30 + 20 * r], fill=col, width=1)
            txt(d, (x - 16, y0 + 74), w['word'][:9], 8, (200, 200, 210)); txt(d, (x - 12, y0 + 84), f'{o:.2f}', 8, (140, 150, 170))
    foot(d, f'line {l["t0"]:.2f}-{l["t1"]:.2f}s; {len(ws)} words; exception toggle off -> rows identical (paired test)')
    return arr(im)


# ------------------------------------------------------------- IOW:S118 Memex
def cell_IOW_S118(c):
    """Associative trail: two microfilm screens (current item / next item), a keyboard of trail codes,
    every edge marked ASSOCIATIVE (not a factual claim), stale/unresolved links retained."""
    trail = [('BUSY', 98.98, 'plate#2 dark doorway', lambda w, hh: pl(2, 0.5, w, hh)),
             ('INVESTMENTS', 101.18, 'plate#3 crowd at cars 1922', lambda w, hh: pl(3, 0.5, w, hh)),
             ('KNOW', 103.96, 'fd98e48d press pack', lambda w, hh: clip(PACK, pack_t(103.96), w, hh)),
             ("WHO'S", 104.44, '182ffbfe empty door', lambda w, hh: clip(DOOR, door_t(104.44), w, hh)),
             ('UNACCOUNTABILITY', 106.76, 'plate#1 radio studio', lambda w, hh: pl(1, 0.5, w, hh)),
             ('MACHINE?', 107.58, '[Buffett footage]', None)]
    im, d = canvas((40, 34, 28))
    txt(d, (6, 4), 'MEMEX desk . trail "unaccountability" (Bush 1945 two-screen reading)', 10, GOLD, True)
    done = [s for s in trail if s[1] <= c['t']]
    a, b = done[-2], done[-1]
    for k, s in enumerate([a, b]):
        x = 8 + k * 236
        d.rectangle([x, 22, x + 228, 150], fill=(16, 16, 14), outline=(120, 100, 70), width=3)
        if s[3]: im.paste(s[3](220, 120), (x + 4, 26))
        else:
            d.rectangle([x + 4, 26, x + 224, 146], fill=(30, 10, 10))
            txt(d, (x + 30, 70), 'UNRESOLVED LINK', 12, RED, True); txt(d, (x + 30, 88), 'not cleared (ARCHIVE-LEDGER)', 9, RED)
            txt(d, (x + 30, 100), 'link retained, item absent', 9, RED)
        txt(d, (x + 4, 152), f'{s[0]} @{s[1]:.2f} -> {s[2]}', 9, GOLD)
    y = 170
    for i, s in enumerate(trail):
        on = s[1] <= c['t']
        txt(d, (8, y + i * 13), f'{i:02d} {s[0]:<16} {s[2]}', 9, (220, 210, 190) if on else (100, 95, 85))
        if i: txt(d, (300, y + i * 13), 'edge: ASSOCIATIVE, not claim', 8, (150, 140, 120))
    foot(d, f't={c["t"]:.2f}s  keys = ASR word onsets; trail rev 1; item {len(done)}/{len(trail)}')
    return arr(im)


# ------------------------------------------------------------- IOW:S132 Rhizome ArtBase
def cell_IOW_S132(c):
    """The work = this film's born-digital look (Look C motion test). Four manifestations side by side:
    original, captured, emulated, reconstructed, each with its access status and dependency check run
    for real (file existence); a screenshot is never presented as the work."""
    mt = f'{ROOT}/12-warren-buffett/looks/motion-test.mp4'
    ts = f'{ROOT}/12-warren-buffett/looks/test-sheet.jpg'
    deps = [('.masters/12.ogg', os.path.exists(f'{ROOT}/.masters/12.ogg')),
            ('out/182ffbfe.mp4', os.path.exists(DOOR)), ('out/fd98e48d.mp4', os.path.exists(PACK)),
            ('src/looks.py', os.path.exists(f'{ROOT}/12-warren-buffett/src/looks.py')),
            ('ffmpeg', subprocess.run(['which', 'ffmpeg'], capture_output=True).returncode == 0),
            ('addressee footage', False)]
    im, d = canvas((22, 22, 24))
    txt(d, (6, 4), 'ARTBASE record . work 12/LookC "Flash Umbra" (born-digital)', 10, GOLD, True)
    mts = c['t'] - 98.0                                    # motion test = master 98.00-110.00 s
    tiles = [('ORIGINAL (playable)', clip(mt, mts, 110, 62) if os.path.exists(mt) else None, 'motion-test.mp4 @%.2fs' % mts, 'access: OPERATIONAL'),
             ('CAPTURE (screenshot)', Image.open(ts).convert('RGB').resize((110, 62)) if os.path.exists(ts) else None, 'test-sheet.jpg', 'NOT the work'),
             ('EMULATED', None, 'needs re-run of looks.py', 'not attempted'),
             ('RECONSTRUCTED', None, 'measurements.json only', 'partial')]
    for i, (n, t_, s, st) in enumerate(tiles):
        x = 6 + i * 118
        d.rectangle([x, 22, x + 112, 86], outline=(110, 110, 110))
        if t_ is not None: im.paste(t_, (x + 1, 23))
        txt(d, (x, 90), n, 8, GOLD, True); txt(d, (x, 102), s, 8); txt(d, (x, 114), st, 8, RED if 'NOT' in st else (180, 220, 180))
    # reconstructed tile: rebuild the word wall from measurements.json alone (box coordinates)
    x = 6 + 3 * 118; d.rectangle([x + 1, 23, x + 111, 85], fill=PAPER)
    for w in WORDS:
        if w['t0'] <= c['t']:
            x0, y0, x1, y1 = w['box']; d.rectangle([x + 1 + x0 * 110, 23 + (1 - y1) * 62, x + 1 + x1 * 110, 23 + (1 - y0) * 62],
                                                    fill=INK if w['src'] == 'asr' else BLUE, outline=PAPER)
    x = 6 + 2 * 118; d.line([x, 22, x + 112, 86], fill=(90, 90, 90)); d.line([x, 86, x + 112, 22], fill=(90, 90, 90))
    txt(d, (6, 134), 'dependencies (checked now):', 10, GOLD, True)
    for i, (n, ok) in enumerate(deps):
        txt(d, (6 + (i % 2) * 236, 150 + (i // 2) * 16), ('OK     ' if ok else 'BROKEN ') + n, 10, (180, 220, 180) if ok else RED)
    txt(d, (6, 204), 'The one dependency that never resolved is the addressee: the work was', 9)
    txt(d, (6, 216), 'built around a missing file, and its record has to say so.', 9)
    foot(d, f't={c["t"]:.2f}s -> motion-test time {mts:.2f}s; rights: candidate, unchecked')
    return arr(im)


# ------------------------------------------------------------- IOW:S163 Neural GPU
def cell_IOW_S163(c):
    """Learned algorithm testbench: the task 'pass the carry' (binary addition) on bit strings read
    from the master (onset > median on each beat of the money line and of the profit line). A memoriser
    trained on length <= 6 vs the true carry algorithm, exhaustively tested at short lengths and on the
    held-out length of the song's strings; the carry trace is drawn as the activation grid."""
    def bits(l0, n):
        bs = [b for b in BEATS if b >= l0][:n]
        o = [onset_at(c, b) for b in bs]; m = np.median(o)
        return [int(x > m) for x in o]
    n = 12
    A = bits(55.28, n); B = bits(90.82, n)            # "money moving around" / "profit being extracted"
    def add(a, b):
        out, cr, tr = [], 0, []
        for x, y in zip(a, b):
            s = x + y + cr; out.append(s % 2); cr = s // 2; tr.append(cr)
        return out, cr, tr
    train = {}
    for L in range(1, 7):
        for x in itertools.product([0, 1], repeat=2 * L):
            a, b = list(x[:L]), list(x[L:]); train[(tuple(a), tuple(b))] = add(a, b)[0]
    def memo(a, b):          # pattern matcher: answer for the longest seen prefix, pad with xor (no carry)
        k = min(6, len(a)); out = train[(tuple(a[:k]), tuple(b[:k]))]
        return out + [x ^ y for x, y in zip(a[k:], b[k:])]
    small_ok = all(memo(list(a), list(b)) == add(list(a), list(b))[0] for (a, b) in train)
    true, carry_out, tr = add(A, B); pred = memo(A, B)
    errs = sum(p != q for p, q in zip(pred, true))
    im, d = canvas((14, 14, 14))
    txt(d, (6, 4), 'LEARNED-ALGORITHM TESTBENCH . task: add with carry (pass the buck)', 10, GOLD, True)
    cw = 30
    for r, (lab, row) in enumerate([('money', A), ('profit', B), ('carry', tr), ('true sum', true), ('memoriser', pred)]):
        y = 28 + r * 30; txt(d, (6, y + 8), lab, 9, GOLD)
        for i, v in enumerate(row):
            x = 80 + i * cw
            bad = lab == 'memoriser' and v != true[i]
            d.rectangle([x, y, x + cw - 4, y + 24], fill=(RED if bad else ((230, 220, 190) if v else (40, 40, 40))))
    d.rectangle([80 + n * cw, 28 + 2 * 30, 80 + n * cw + 26, 28 + 2 * 30 + 24], fill=RED if carry_out else (40, 40, 40))
    txt(d, (80 + n * cw - 10, 28 + 2 * 30 + 26), 'overflow', 8, RED)
    txt(d, (6, 184), f'exhaustive small cases (len<=6, {len(train)}): memoriser {"PASSES" if small_ok else "fails"}', 9)
    txt(d, (6, 198), f'held-out length {n} (bits from the master): {errs} wrong bits', 9, RED if errs else (180, 220, 180))
    txt(d, (6, 212), f'final carry {"leaves the register" if carry_out else "stays in register"}: the responsibility bit', 9, GOLD)
    txt(d, (6, 226), 'examples alone do not show the algorithm; only the held-out length does.', 9)
    foot(d, f'bits: onset>median on {n} beats from 55.28s and from 90.82s (ASR line onsets); t={c["t"]:.2f}')
    return arr(im)


# ------------------------------------------------------------- IOW:S167 Genie 2
def cell_IOW_S167(c):
    """Image -> responsive environment: the door plate is the initial image; the actions are the beats of
    the final question (onset above line median = step FORWARD into the door, else TURN); then the
    inverse path is replayed and the revisit is compared with the start. Pixels that no observation
    supports are marked, never filled with an inferred room."""
    l = [x for x in LINES if x['t0'] <= c['t'] <= x['t1'] + 0.4][-1]
    bs = [b for b in BEATS if l['t0'] <= b <= c['t'] + 0.01]
    o = [onset_at(c, b) for b in bs]; m = np.median(o)
    acts = ['F' if v > m else 'T' for v in o]
    base = clip(DOOR, door_t(l['t0']), 200, 112)
    def step(img, mask, a, inv=False):
        if a == 'F':
            s = 1 / 1.18 if inv else 1.18
            w2, h2 = int(200 * s), int(112 * s)
            def zz(x, fill):
                z = x.resize((w2, h2)); out = Image.new(x.mode, (200, 112), fill)
                out.paste(z, ((200 - w2) // 2, (112 - h2) // 2)); return out
            return zz(img, (255, 0, 255)), zz(mask, 0)
        dx = -26 if inv else 26
        return ImageChops.offset(img, dx, 0), ImageChops.offset(mask, dx, 0)  # 'turn' as pan (wraps: no new view)
    img, mask = base, Image.new('L', (200, 112), 255)
    for a in acts: img, mask = step(img, mask, a)
    mid = img
    for a in reversed(acts): img, mask = step(img, mask, a, True)
    mk = np.asarray(mask) > 128
    err = float(np.abs(np.asarray(img, float) - np.asarray(base, float))[mk].mean()) if mk.any() else 255.0
    lost = 1 - mk.mean()
    im, d = canvas((16, 12, 18))
    txt(d, (6, 4), 'IMAGE -> RESPONSIVE ENVIRONMENT . actions = beats of the last question', 10, GOLD, True)
    for i, (t_, lab) in enumerate([(base, 'frame 0: door (182ffbfe)'), (mid, f'after {len(acts)} actions'),
                                   (img, 'revisit (inverse path)')]):
        x = 6 + (i % 2) * 236; y = 22 + (i // 2) * 128
        im.paste(t_.convert('RGB'), (x, y)); txt(d, (x, y + 113), lab, 9, GOLD)
    x, y = 242, 150
    txt(d, (x, y), 'actions: ' + ' '.join(acts), 10, (220, 214, 200))
    txt(d, (x, y + 16), f'revisit error {err:.1f}/255 (observed px)', 10)
    txt(d, (x, y + 32), f'unsupported px {lost*100:.0f}%  (magenta)', 10, (255, 90, 255))
    txt(d, (x, y + 52), 'behind the door: never observed.', 10, RED, True)
    txt(d, (x, y + 66), 'no mesh, no room, no occupant inferred', 9)
    txt(d, (x, y + 80), 'from rendered output.', 9)
    foot(d, f'line {l["t0"]:.2f}s..{c["t"]:.2f}s, {len(bs)} beats; F if onset > median {m:.2f}')
    return arr(im)


# ------------------------------------------------------------- IOW:S231 Goodman
def cell_IOW_S231(c):
    """Four world versions of the same sung material (ASR words up to t), each made by one documented
    operation from Goodman ch.1 (composition, weighting, ordering, deletion), with retained relation
    and omitted feature stated. No version is claimed to be 'the' world."""
    ws = sung(c['t'])[-26:]
    def flow(x, y, items, f, xmax, lh, col=(230, 225, 210)):
        cx = x
        for s_, cl in items:
            tw = d.textlength(s_ + ' ', font=f)
            if cx + tw > xmax: cx = x; y += lh
            d.text((cx, y), s_, font=f, fill=cl); cx += tw

    im, d = canvas((24, 22, 20))
    txt(d, (6, 2), 'WORLD VERSIONS of the last 26 sung words (ASR) . Goodman ch.1 operations', 10, GOLD, True)
    pan = [(6, 18), (244, 18), (6, 142), (244, 142)]
    def box(i, title, ret, om):
        x, y = pan[i]; d.rectangle([x, y, x + 230, y + 120], outline=(120, 110, 90))
        txt(d, (x + 3, y + 2), title, 9, GOLD, True)
        txt(d, (x + 3, y + 96), 'keeps: ' + ret, 8, (170, 220, 170)); txt(d, (x + 3, y + 107), 'drops: ' + om, 8, (230, 140, 130))
        return x + 3, y + 16
    # 1 composition: group by the lyric's own repeated frame "THERE'S A LOT OF"
    x, y = box(0, 'COMPOSITION (chunk by line)', 'line membership', 'word timing')
    lines = [l for l in LINES if l['t0'] <= c['t'] and l['t0'] >= 92]
    for k, l in enumerate(lines): flow(x, y + k * 0, [], F(8), x + 224, 11)
    yy = y
    for l in lines:
        for ln in h._wrap('[' + l['text'] + ']', 44): txt(d, (x, yy), ln, 8); yy += 10
    # 2 weighting: size by sung duration (onset to next onset)
    x, y = box(1, 'WEIGHTING (size = sung duration)', 'durations', 'syntax')
    cx = x
    for i, w in enumerate(ws[-10:]):
        j = WORDS.index(w); dur = min(1.4, (WORDS[j + 1]['t0'] if j + 1 < len(WORDS) else c['t']) - w['t0'])
        sz = int(6 + dur * 11); f = F(sz, True)
        tw = d.textlength(w['word'], font=f)
        if cx + tw > x + 224: cx = x; y += 18
        d.text((cx, y), w['word'], font=f, fill=(230, 225, 210)); cx += tw + 4
    # 3 ordering: by loudness at onset, not by time
    x, y = box(2, 'ORDERING (by rms at onset)', 'loudness rank', 'sequence')
    ranked = sorted(ws[-14:], key=lambda w: -rms_at(c, w['t0']))
    flow(x, y, [(f'{k+1}.{w["word"]}', (230, 225, 210)) for k, w in enumerate(ranked)], F(8), x + 224, 11)
    txt(d, (x, y + 58), f'loudest: {ranked[0]["word"]} ({rms_at(c, ranked[0]["t0"]):.2f})', 9, GOLD)
    # 4 deletion: remove every word that refers to the addressee
    x, y = box(3, 'DELETION (all addressee terms)', 'questions', 'the addressee')
    gone = {'YOU', "YOU'RE", 'MAN', 'BUSY'}
    flow(x, y, [(w['word'] if w['word'] not in gone else '_' * len(w['word']), (230, 225, 210) if w['word'] not in gone else RED)
                for w in ws[-24:]], F(8), x + 224, 11)
    foot(d, f't={c["t"]:.2f}s; four versions, none privileged; adequacy depends on purpose')
    return arr(im)


# ------------------------------------------------------------- IOW:S267 Donkey Water
def cell_IOW_S267(c):
    """Water-allocation world: terrain = the master's smoothed rms over the song (one tile per section
    span); 100 units of water released at the 'money moving around' onset flow downhill each beat;
    the declared budget is conserved and audited each step; the strobe shader is applied after the
    audit and the audit is re-run on state (unchanged)."""
    n = 32
    rc = c['rms_curve']; hs = c['hop_s']
    seg = np.array_split(rc[:int(c['duration'] / hs)], n)
    hgt = np.array([s.mean() for s in seg])
    hgt = hgt / hgt.max()
    sink = int(np.argmin(hgt))
    water = np.zeros(n); src = int(55.28 / c['duration'] * n); water[src] = 100.0
    steps = int(((BEATS >= 55.28) & (BEATS <= c['t'])).sum())
    for _ in range(steps):
        new = water.copy()
        for i in range(n):
            if water[i] <= 0: continue
            nb = [j for j in (i - 1, i + 1) if 0 <= j < n]
            lv = lambda j: hgt[j] + water[j] * 0.002
            j = min(nb, key=lv)
            if lv(j) < lv(i):
                q = water[i] * 0.5; new[i] -= q; new[j] += q
        water = new
    total = water.sum()
    im, d = canvas((10, 14, 20))
    txt(d, (6, 4), 'WATER WORLD . terrain = song loudness, 100 units released at "money" (55.28s)', 10, GOLD, True)
    tw = 470 / n
    for i in range(n):
        x = 5 + i * tw; top = 200 - hgt[i] * 140
        d.rectangle([x, top, x + tw - 1, 200], fill=(96, 80, 60))
        if water[i] > 0.05:
            wh = min(150, water[i] * 1.5)
            d.rectangle([x, top - wh, x + tw - 1, top], fill=(70, 140, 220))
    xs = 5 + sink * tw
    txt(d, (xs - 6, 204), 'SINK', 9, RED, True)
    xs2 = 5 + src * tw; txt(d, (xs2 - 10, 204), 'money', 9, GOLD)
    xt = 5 + c['t'] / c['duration'] * 470; d.line([xt, 30, xt, 200], fill=(255, 255, 255))
    txt(d, (xt - 40, 30), f'now {c["t"]:.1f}s', 8)
    st_before = hashlib.md5(water.tobytes()).hexdigest()[:8]
    a = arr(im).astype(float)
    if c['beat_phase'] > 0.9 or c['beat_phase'] < 0.1:          # artist strobe shader on the beat (LOOKS C)
        a = np.clip(a * 1.25 + 20, 0, 255)
    st_after = hashlib.md5(water.tobytes()).hexdigest()[:8]
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    big = int(np.argmax(water))
    txt(d, (6, 218), f'beats elapsed {steps}; budget 100.00 -> {total:.2f} (conserved)', 9, (180, 220, 180))
    txt(d, (6, 230), f'largest pool: tile {big} ({water[big]:.1f} u) = {"the sink" if abs(big - sink) <= 1 else "tile " + str(big)}; owner field: none', 9)
    txt(d, (6, 242), f'state hash before shader {st_before} / after {st_after}', 9, (150, 150, 150))
    foot(d, f'route = steepest descent on rms terrain; one step per beat; t={c["t"]:.2f}s')
    return arr(im)


CELLS = [('IOW:S129', cell_IOW_S129), ('IOW:S174', cell_IOW_S174), ('IOW:S092', cell_IOW_S092),
         ('IOW:S067', cell_IOW_S067), ('IOW:S221', cell_IOW_S221), ('IOW:S082', cell_IOW_S082),
         ('OUL:oubapo', cell_OUL_oubapo), ('IOW:S189', cell_IOW_S189), ('IOW:S266', cell_IOW_S266),
         ('IOW:S118', cell_IOW_S118), ('IOW:S132', cell_IOW_S132), ('IOW:S163', cell_IOW_S163),
         ('IOW:S167', cell_IOW_S167), ('IOW:S231', cell_IOW_S231), ('IOW:S267', cell_IOW_S267)]

if __name__ == '__main__':
    c = h.ctx(FILM, T_DEF)
    meta = {r['id']: r for r in json.load(open(f'{ROOT}/sweep/12/singles-b.json'))} if os.path.exists(f'{ROOT}/sweep/12/singles-b.json') else {}
    out = []
    for sid, fn in CELLS:
        img = fn(c); assert img.shape == (H_, W, 3), sid
        m = meta.get(sid, {})
        out.append(dict(img=img, id=sid, name=m.get('title', ''), says=m.get('says', ''),
                        note=f's{m["strength"]}' if 'strength' in m else ''))
    h.grid(out, f'{ROOT}/sweep/12/singles-b.jpg', 'Film 12 . Warren Buffett . singles half b (15 lineages)',
           f't_def = {T_DEF} s: beat after "machine?" (ASR 107.58), defining passage of LOOKS.md; lyric: {c["lyric"]}', cols=4)
    print('ok', len(out))
