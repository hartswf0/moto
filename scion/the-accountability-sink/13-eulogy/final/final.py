"""Film 13 "Eulogy For Warren Buffett" - FINAL (whole song 0 -> 107.555 s, 1280x720, 24 fps, master unaltered).

  python3 final.py                # onsets -> out/onsets.json, edl -> out/edl.json, segments -> out/seg/, out/final.mp4, strips
  python3 final.py --probe 12.3,40 # probe stills at master times -> out/probe_<t>.jpg
  python3 final.py --strip        # strips only (from out/final.mp4)

Medium (FINAL-BRIEF table, 13): natural colour / natural light archive, no grade tricks. Archival shots keep
their own colour (Kodachrome stays Kodachrome, B&W stays B&W); the only treatments are a reframe to 16:9, a
slow push, light unsharp + 35mm-like luma grain and sub-pixel gate weave on sub-HD sources (to hide upscale).
The Oracle is felt only as drawn SILHOUETTE / SHADOW (cast/cast.py, imported, not copied) laid over the real
archive, plus archival stand-ins seen from behind and traces.  Text = lyric of record only.

ACTS
  I    0.00-36.60  IN YOUR SLEEP   night: money works while he sleeps / the night shift; his shadow
                                   grows over the workers through the quiet break and the lenses flare.
  II  36.60-59.79  MASTERPIECE     daylight Kodachrome inventory of the empire (brands, money shots) cut
                                   against hands; every refrain onset returns to the pot, hotter.
  III 59.79-84.87  WHICH ONE OF YOU the line of record over an empty crematorium hall, then the inquest:
                                   rich rest / workers' no-rest in alternation; each refrain hit = the Oracle
                                   (stand-in at the window -> looming silhouette -> his shadow over the houses).
  IV  84.87-101.46 THE BOIL        one-beat cutting: boil, flood, drains, bank runs, money pouring; he looms
                                   three times, larger each time, lenses white; the last flare whites out.
  CODA 101.46-end  DAWN            the fade: the night-shift worker goes home, first light, the empty seat in sun.
"""
import json, os, sys, math, hashlib, subprocess, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); ROOT = os.path.dirname(FILM)
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
SEG = os.path.join(OUT, 'seg'); os.makedirs(SEG, exist_ok=True)
SRC = os.path.join(OUT, 'src'); os.makedirs(SRC, exist_ok=True)
MASTER = os.path.join(ROOT, '.masters', '13.ogg')
W, H, FPS = 1280, 720, 24
DUR = 107.555
NF = int(round(DUR * FPS))
GRID = json.load(open(os.path.join(ROOT, 'src', 'beatgrids.json')))['13']
BEATS = np.array(GRID['beat_times'])
FONT_SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'

# ------------------------------------------------------------------ library (shared assets, read-only)
LIB = {}
for f in ('wealth', 'motifs'):
    for e in json.load(open(os.path.join(ROOT, 'library', f + '.json')))['clips']:
        LIB[e['id'][:8]] = dict(fid=e['id'], url=e['source_url'], page=e.get('source_page'), title=e['title'],
                                year=e.get('year'), clip_in=e['clip_in'], win_in=e['in'], win_out=e['out'],
                                res=e['resolution'], why=e.get('why'), lib=f)
for r in json.load(open(os.path.join(FILM, 'src', 'clips.json'))):   # the reel's dawn shots
    w, h = r['probe'].split(',')[:2]
    LIB.setdefault(r['id'][:8], dict(fid=r['id'], url=r['url'], page=None, title=r['title'], year=r['year'],
                                     clip_in=float(r['tin']), win_in=float(r['tin']), win_out=float(r['tout']),
                                     res=f'{w}x{h}', why=r.get('via'), lib='13-eulogy/src/clips.json'))

def path(cid):
    e = LIB[cid]
    for p in (f"{ROOT}/library/out/clips/{e['fid']}.mp4", f"{ROOT}/library/out/motif/clips/{e['fid']}.mp4",
              f"{FILM}/out/{cid}.mp4", f"{SRC}/{cid}.mp4"):
        if os.path.exists(p) and os.path.getsize(p) > 1000: return p
    p = f"{SRC}/{cid}.mp4"
    subprocess.run(['curl', '-s', '-L', '-o', p, e['url']], check=True)
    return p

def probe(cid):
    s = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height:format=duration', '-of', 'json', path(cid)],
                       capture_output=True, text=True).stdout
    j = json.loads(s); st = j['streams'][0]
    return st['width'], st['height'], float(j['format']['duration'])

def decode(cid, s0, dur):
    w, h, d = probe(cid)
    s0 = max(0.0, min(s0, d - 0.1))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.3f' % s0, '-i', path(cid), '-t', '%.3f' % (dur + 0.25),
                          '-vf', 'fps=24', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8)
    n = len(a) // (w * h * 3)
    if n == 0: return decode(cid, d - 0.5, 0.3)
    return a[:n * w * h * 3].reshape(n, h, w, 3)

# ------------------------------------------------------------------ measured onsets (librosa, the master)
def onsets():
    p = os.path.join(OUT, 'onsets.json')
    if os.path.exists(p): return json.load(open(p))
    import librosa
    y, sr = librosa.load(MASTER, sr=22050)
    hop = 256; _, yp = librosa.effects.hpss(y)
    env = librosa.onset.onset_strength(y=yp, sr=sr, hop_length=hop); env = env / env.max()
    on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units='time')
    st = env[librosa.time_to_frames(on, sr=sr, hop_length=hop)]
    res = dict(perc=[[round(float(t), 3), round(float(v), 3)] for t, v in zip(on, st)],
               params='librosa onset_strength/onset_detect on the HPSS percussive part, sr 22050, hop 256')
    json.dump(res, open(p, 'w'), indent=0); return res
PERC = np.array(onsets()['perc'], np.float32)

def snap(t):
    """nominal cut time -> nearest measured percussive onset (strength >= .15) within 90 ms, else nearest
    measured beat within 90 ms, else unchanged.  Returned on the frame grid."""
    if t <= 0 or t >= DUR: return t
    c = PERC[PERC[:, 1] >= 0.15]
    i = int(np.argmin(np.abs(c[:, 0] - t)))
    if abs(c[i, 0] - t) <= 0.09: t = float(c[i, 0])
    else:
        j = int(np.argmin(np.abs(BEATS - t)))
        if abs(BEATS[j] - t) <= 0.09: t = float(BEATS[j])
    return round(t * FPS) / FPS

# ------------------------------------------------------------------ the edit (nominal times; snapped to onsets)
# (start_s, clip, opts).  Each shot ends where the next begins.  opts: src (file-relative in-point), at (0..1 of
# the usable window slack), sp (speed), z (zoom start,end), c (centre x,y in source 0..1), fx (composite)
B = 0.369   # measured beat period (beatgrids, p95 residual 41 ms)
EDL_NOM = [
    # ---- ACT I  IN YOUR SLEEP (night; the band is quiet, -28 dB). Repair: nothing over ~1.5 s; the night money
    #      keeps cutting against the night shift all the way to 29.5 s; the shadow plate re-cuts every 2 beats.
    (0.00, '07519298', dict(z=(1.00, 1.10))),                 # lit office tower from below, night
    (1.14, 'ba572c86', dict(z=(1.02, 1.08))),                 # "...in your sleep": the investor snoozes (1957 cartoon)
    (2.26, 'c8187763', dict()),                               # "masterpiece": tilt up into the Beaux-Arts rotunda
    (3.69, 'b4153531', dict(fx=('back', 'coke', 0.30, -0.10), z=(1.0, 1.05))),  # HIM from behind at the window, can at his temple
    (5.17, '8287cff3', dict()),                               # ticker tape spools through the night
    (6.27, '8d13b8fc', dict()),                               # coins pour at the mint
    (7.01, '4ac66a9f', dict()),                               # dollars riffle through the counter
    (8.48, '221ee09a', dict()),                               # digits climb
    (9.21, '3f52e211', dict(z=(1.0, 1.12), c=(0.55, 0.5))),    # THE FROG, eye level, never notices
    (10.32, '7d284657', dict()),                              # the water starts to stir
    (11.43, '47af3fa7', dict(z=(1.0, 1.08))),                 # night money: racks of silver ingots
    (12.14, 'e2da5e75', dict(z=(1.0, 1.06))),                 # foundry at night (HD, autocropped to full frame)
    (13.27, 'b3f98e03', dict(at=0.62)),                       # night money: the mint furnace glows
    (14.02, 'e3d16032', dict()),                              # typist in silhouette
    (14.76, '0fa14077', dict(z=(1.0, 1.05))),                 # factory floor (HD, autocropped)
    (15.87, '220f3bfb', dict(at=0.4)),                        # night money: the robot forklift in the cash vault
    (16.60, '2ef1396a', dict()),                              # operator at the towering jack field
    (17.34, '623e9711', dict()),                              # night money: a mountain of silver coins
    (18.08, 'f221f77a', dict()),                              # bricks of banknotes ride into the vault
    (19.56, '6ee8ef44', dict()),                              # watchmaker's hands under the lamp
    (20.29, 'f2894ed0', dict()),                              # endless hall of clerks under lamps
    (21.03, 'd480d9ba', dict(at=0.55)),                       # night money: coin sacks stacked in the Fed vault
    (21.77, '9c9deff7', dict()),                              # steel-mill sparks
    (22.88, '91eea98b', dict(at=0.3)),                        # night money: molten silver pours
    (23.60, '27650769', dict()),                              # the alarm clock
    (24.35, '54555588', dict()),                              # a man at the wheel, from behind (stand-in)
    (25.68, '5a8ed43b', dict()),                              # "Your workers..." punch the clock
    (27.17, 'd2ed8576', dict()),                              # "...made money": the shift pours through the gate
    (28.12, 'b8bd8d63', dict()),                              # ...money: hands fan the silver certificate
    (28.86, 'c2a64396', dict()),                              # "...losing sleep": out of the hangar
    # his shadow grows continuously across nine worker plates, cut every two beats; lenses flare on the downbeat
    (29.55, 'd1a53bd9', dict(fx=('shadowT',))),               # the typing pool
    (30.29, '0519fdee', dict(fx=('shadowT',))),               # the clerical army
    (31.03, '88b6baf2', dict(fx=('shadowT',))),               # rows of workers bent over tables
    (31.77, '054c001e', dict(fx=('shadowT',))),               # 1928 office floor
    (32.51, 'd66861a4', dict(fx=('shadowT',))),               # switchboard operators from behind
    (33.24, '362dafa4', dict(fx=('shadowT',))),               # the sorting room
    (33.98, 'f2894ed0', dict(at=0.85, fx=('shadowT',))),      # the clerks under lamps
    (34.72, 'db6d0716', dict(at=0.85, fx=('shadowT',))),      # the 1968 office pool
    (35.46, '0dcb05f1', dict(fx=('shadowT',))),               # the line; the lenses flare
    # ---- ACT II  MASTERPIECE (daylight Kodachrome; full band) ----------------------------------
    (36.60, 'f942c683', dict(flash=1)),                       # streamliner through poppies
    (37.66, '0b2188da', dict()),                              # See's: chocolate swirls in the vat
    (38.17, '0407058f', dict()),                              # refrain 1: the glass pot bubbles
    (39.14, 'c7589243', dict()),                              # gold ingots in a chest
    (39.88, '10c52146', dict()),                              # women pack the chocolates (HD 1930)
    (40.61, 'b60d2e57', dict()),                              # the Dairy Queen cone floats in space
    (41.33, '96beebf8', dict()),                              # the burger
    (42.09, '8fc42ff9', dict()),                              # DRINK Coca-Cola
    (43.15, 'c1e75b14', dict()),                              # women sort the tomatoes (Heinz)
    (44.07, '36819db7', dict(src=1.05, fx=('burner',))),      # refrain 2: a hand turns the burner up under HIS shadow; lenses glint
    (45.42, '45cc7bca', dict()),                              # Borsheims: rings on velvet
    (46.07, '97e9dfbc', dict()),                              # the section gang on the track
    (46.89, '30f21f82', dict(at=0.7)),                        # the streamliner noses into the station (replaces soft desert shot)
    (47.98, '45b6dc95', dict()),                              # stand-in: a suited man walks into the bank
    (49.06, '165014b7', dict()),                              # prices chalked on the quotation board (replaces modern NYSE)
    (49.97, 'ffa9938b', dict()),                              # refrain 3: the cauldron at a rolling boil
    (50.93, '933fd809', dict()),                              # sales-convention chorus line kicks
    (51.49, '84f88bd8', dict()),                              # paint vats (Benjamin Moore)
    (52.42, '8654fdf2', dict(z=(1.0, 1.06))),                 # old gentlemen raise their glasses (HD 1919; replaces soft yacht)
    (53.12, '1e13e74d', dict()),                              # the white mansion
    (53.89, '72f206a1', dict()),                              # stamped bullion
    (54.27, 'e5836bb8', dict()),                              # uncut sheets of hundreds
    (54.96, '5b5fe38d', dict()),                              # a hand plunges into the gold
    (55.87, '2b7dc36c', dict()),                              # refrain 4: the kettle boils over
    (56.84, 'db558592', dict()),                              # THE HIT: the vault door; a suited man walks in
    (58.32, '99084d6e', dict(z=(1.30, 1.36))),                # the limousine at night
    # ---- ACT III  WHICH ONE OF YOU (the line of record as an inscription; the inquest) ------------
    (59.79, '1f856017', dict(z=(1.0, 1.10), text=1)),          # the empty crematorium hall (HD)
    (61.64, '408b1444', dict(z=(1.0, 1.06))),                  # the empty carved chair, still warm
    (62.74, '8e9000a2', dict()),                               # rest: a private table by the train window
    (63.48, '06aa345d', dict(z=(1.0, 1.05))),                  # no rest: the man at the machine (HD; replaces modern miners)
    (64.21, '8ffeee5d', dict()),                               # rest: the candlelit table
    (64.95, '15241122', dict()),                               # no rest: rows of women at long tables
    (65.69, '22d4cd06', dict(at=0.6)),                         # rest: the red velvet chairs and the lamp
    (66.43, '0dcb05f1', dict(at=0.9)),                         # no rest: the line
    (67.16, 'd0efafc1', dict()),                               # rest: the white marble staircase
    (67.90, '2f6a257f', dict()),                               # no rest: a man goes into the little house
    (68.64, '5d9e852f', dict(fx=('back', 'paper', -0.25, 0.12), z=(1.0, 1.06))),  # HIT: HIM from behind at the frosted window, the paper open
    (70.11, '684c2166', dict()),                               # rest: the dining car (the steward is labour)
    (70.85, '109cf2d4', dict()),                               # no rest: the tomato line
    (71.59, '7a4f7c1d', dict()),                               # rest: the island castle
    (72.33, '16746242', dict()),                               # no rest: the tar-paper shack
    (73.06, '2343b254', dict()),                               # rest: top hats from behind (HD 1923)
    (73.80, '6f805d1c', dict()),                               # no rest: the miner in silhouette
    (74.54, '9af58e95', dict(fx=('tiny',))),                   # HIT: tiny, far back behind the counter; only his gold lenses glint
    (75.28, '9af58e95', dict(at=0.9, fx=('ecu',))),            # ...then the gold lenses alone fill the board room
    (76.01, '799360eb', dict()),                               # rest: the rotunda, its tall clock
    (76.75, 'f5f048cf', dict()),                               # no rest: the stamping clock
    (77.49, '6f4290de', dict()),                               # rest: silver dollars
    (78.23, '6ac75835', dict()),                               # no rest: a penny in a palm
    (78.96, 'b7c2d9ea', dict()),                               # rest: the bullion cart
    (79.70, '812ea34b', dict()),                               # no rest: the frog in an open palm
    (80.43, '211e6206', dict(fx=('shadow', 0.55, 1.00, 0.6))),  # HIT: his shadow over the little houses
    (81.91, '1dccd3c3', dict()),                               # rest: the safe wheel spins (HD)
    (82.65, '1454135c', dict()),                               # no rest: the bullfrog held in a hand
    (83.38, 'b1c278e3', dict()),                               # rest: the chair pushed back
    (84.13, '65cc3803', dict()),                               # no rest: the widow's coin
    # ---- ACT IV  THE BOIL (one-beat cutting) ----------------------------------------------------
    (84.87, '6e3fa731', dict()),
    (85.61, 'a43e2358', dict()),
    (86.33, '35524093', dict(fx=('profile',), z=(1.07, 1.11))),                 # HIT: in profile he leans in over the flames, the lens white
    (87.80, '4bc92290', dict()),
    (88.17, 'ed6c2a94', dict()),
    (88.54, 'c3557b98', dict()),
    (88.91, 'c20c3729', dict()),
    (89.28, '7346d01a', dict()),
    (90.01, '53922555', dict()),                                # the street that is water (HD; replaces blocky crowd)
    (90.38, 'f22b6dc8', dict()),
    (90.77, '85675fa1', dict()),
    (91.50, 'c3be0375', dict()),
    (91.87, '4c951b23', dict()),
    (92.23, 'ffa9938b', dict(at=1.0, fx=('low',))),             # HIT: from far below, keystoned, ticker lenses, over the boil
    (93.70, '713208f9', dict()),
    (94.08, '50c3bced', dict(at=0.7)),                          # the safes wheeled out (HD; replaces blocky crowd)
    (94.45, 'aebd6237', dict()),
    (94.82, '67b8d055', dict()),
    (95.19, 'c0011d91', dict()),
    (95.56, '2e1a9dfc', dict()),
    (95.93, 'f79b2427', dict()),
    (96.66, '6058aaf6', dict()),                                # headlight through the bore
    (97.40, 'aac9c303', dict()),
    (97.77, '7b113361', dict()),
    (98.14, '64da8189', dict(at=0.5, fx=('lenses',))),          # HIT: largest - the lenses fill the frame and white it out
    (99.25, 'a11ba534', dict()),
    (99.98, 'e7b5d9bf', dict()),                                # the frog, motionless: never notices
    (100.72, 'd5b6b1dd', dict()),
    # ---- CODA  DAWN (the fade; stillness is the point) --------------------------------------------
    (101.46, '48e57102', dict(src=9.0, z=(1.0, 1.04))),        # the night-shift worker carries his crate in (2.4 s)
    (103.90, 'f96fce81', dict(z=(1.0, 1.04))),                 # first light over the field
    (105.60, '4fe175d4', dict(z=(1.0, 1.05), fx=('can',))),    # the empty seat in low sun; his can left on it
]

TEXT_WORDS = [  # lyric of record, word-timed by the ASR of the master (src/asr.json, refrain 1 at 59.72 s)
    ('Tell', 60.36), ('me', 61.00), ('which', 61.16), ('one', 61.34), ('of', 61.76), ('you', 61.92),
    ('deserves', 62.50), ('to', 63.76), ('rest', 64.04), ('in', 64.40), ('peace.', 64.82)]
TEXT_END = 65.90
LOOK_V = 'L1'   # bump to re-render every segment (grain/reframe/fx changes)
TEXT_V = 'T3'   # bump to re-render the lyric shots
FX_V = 'F2'     # bump to re-render the Oracle/fx shots

_CROP = {}
def crop_of(cid, s0, dur):
    key = (cid, round(s0, 2))
    if key not in _CROP:
        fr = decode(cid, s0, dur)
        idx = np.linspace(0, len(fr) - 1, min(5, len(fr))).astype(int)
        w, h = fr.shape[2], fr.shape[1]
        c = autocrop(fr[idx]) if w >= 1280 else (0, w, 0, h)   # only the HD scans carry baked-in 4:3 bars
        _CROP[key] = None if c == (0, w, 0, h) else list(c)
    return _CROP[key]

def build_edl():
    starts = [snap(t) for t, _, _ in EDL_NOM]
    edl = []
    for k, (t, cid, o) in enumerate(EDL_NOM):
        t0 = starts[k]; t1 = starts[k + 1] if k + 1 < len(starts) else DUR
        assert t1 > t0, (k, t0, t1)
        e = LIB[cid]
        _, _, d = probe(cid)
        w0 = max(0.0, e['win_in'] - e['clip_in']); w1 = min(d, e['win_out'] - e['clip_in'])
        if 'src' in o: s0 = o['src']
        else:
            slack = max(0.0, (w1 - w0) - (t1 - t0))
            s0 = w0 + slack * o.get('at', 0.15)
        avail = max(0.2, min(d, max(w1, s0 + 0.2)) - s0)
        sp = o.get('sp', min(1.0, max(0.55, avail / (t1 - t0))))
        edl.append(dict(k=k, t0=round(t0, 4), t1=round(t1, 4), cid=cid, src_in=round(s0, 3), speed=round(sp, 3),
                        opts=o, title=e['title'], year=e['year'], res=e['res'], crop=crop_of(cid, s0, t1 - t0)))
    return edl

# ------------------------------------------------------------------ image treatment
_GR = {}
def grain_bank():
    if 'g' not in _GR:
        import cv2
        r = np.random.default_rng(1913)
        g = r.standard_normal((8, H + 16, W + 16)).astype(np.float32)
        g = np.stack([cv2.GaussianBlur(x, (0, 0), 0.8) for x in g]); g /= g.std()
        _GR['g'] = g
    return _GR['g']

def reframe(src, z, c, i, upf):
    """16:9 crop of a source frame with zoom z about centre c, sub-pixel gate weave, lanczos to W x H."""
    import cv2
    h, w = src.shape[:2]
    if w / h > W / H: bw, bh = h * W / H, h
    else: bw, bh = w, w * H / W
    bw /= z; bh /= z
    cx = min(max(c[0] * w, bw / 2), w - bw / 2); cy = min(max(c[1] * h, bh / 2), h - bh / 2)
    s = W / bw
    r = np.random.default_rng(i * 7 + 3)
    wv = 0.35 if s > 2 else 0.0
    cx += r.uniform(-wv, wv); cy += r.uniform(-wv, wv)
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    return out, s

def texture(img, s, i):
    """unsharp + luma grain scaled to the upscale factor s (no colour grade)."""
    import cv2
    f = img.astype(np.float32)
    if s > 2.0:
        bl = cv2.GaussianBlur(f, (0, 0), 1.3)
        f = f + 0.45 * (f - bl)
    sig = 1.2 + 3.8 * min(1.0, max(0.0, (s - 1.4) / 2.2))
    g = grain_bank(); r = np.random.default_rng(i * 13 + 5)
    ox, oy = r.integers(0, 16, 2)
    n = g[i % len(g), oy:oy + H, ox:ox + W]
    lum = f.mean(axis=2, keepdims=True) / 255.0
    f = f + (sig * (0.55 + 0.9 * lum * (1 - lum) * 2))[...] * n[..., None]
    return np.clip(f, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ the Oracle (cast.py, imported; drawn, never photoreal)
# Repair: every Oracle beat is staged differently (scale / angle / device), always in silhouette against the archive
# light, the opaque lenses the only highlight.  The figure geometry comes from cast.py (imported, never copied); this
# file only places, tilts, warps and lights it.
def _cast():
    sys.path.insert(0, os.path.join(ROOT, 'cast'))
    import cast as C
    return C

def _layer(parts, view, t, opts=None, style='silhouette'):
    """render cast parts to a straight-alpha layer (black-bg and white-bg passes)."""
    C = _cast()
    a = C.Canvas(W, H, bg=np.zeros((H, W, 3), np.float32)); C.render(a, parts, style, view, t=t, opts=opts)
    b = C.Canvas(W, H, bg=np.ones((H, W, 3), np.float32)); C.render(b, parts, style, view, t=t, opts=opts)
    A = a.array().astype(np.float32); Bb = b.array().astype(np.float32)
    al = np.clip(1 - (Bb - A).mean(2) / 255.0, 0, 1)
    col = np.where(al[..., None] > 1e-3, A / np.maximum(al[..., None], 1e-3), 0)
    return np.clip(col, 0, 255).astype(np.float32), al.astype(np.float32)

def _comp(img, col, al):
    return np.clip(img.astype(np.float32) * (1 - al[..., None]) + col * al[..., None], 0, 255)

def _bloom(f, mask, k, col=(255, 250, 235)):
    """white light bleeding out of a mask (the lens flare)."""
    import cv2
    g = cv2.GaussianBlur(mask, (0, 0), 6) * 0.9 + cv2.GaussianBlur(mask, (0, 0), 26) * 0.7
    g += cv2.GaussianBlur(mask, (0, 0), 3) * 0.6
    return np.clip(f + k * g[..., None] * np.array(col, np.float32), 0, 255)

def _star(f, cx, cy, k, length):
    """a thin horizontal streak + short vertical one through a glint (anamorphic, the lenses catching light)."""
    import cv2
    m = np.zeros((H, W), np.float32)
    cv2.line(m, (int(cx - length), int(cy)), (int(cx + length), int(cy)), 1.0, 2)
    cv2.line(m, (int(cx), int(cy - length * 0.35)), (int(cx), int(cy + length * 0.35)), 1.0, 2)
    m = cv2.GaussianBlur(m, (0, 0), 1.6)
    d = np.hypot(np.arange(W)[None, :] - cx, np.arange(H)[:, None] - cy) / max(1, length)
    m *= np.clip(1 - d, 0, 1) ** 1.5
    return np.clip(f + k * 300 * m[..., None], 0, 255)

def back_parts(t, pose, turn, roll):
    """cast.oracle_desk's figure only (window, desk, lamp, props on the desk removed) with the head tilted about
    the nape; crown antenna-wisps dropped (they read as cartoon)."""
    C = _cast()
    out = [p for p in C.oracle_desk(t, pose=pose, turn=turn)
           if not p.name.startswith(('sky', 'wall', 'slat', 'cord', 'mull', 'transom', 'sill', 'desk', 'lamp',
                                     'stack', 'dbag', 'dcan', 'm_crownw'))]
    nape = [p for p in out if p.name == 'm_nape'][0].geom
    pv = tuple(np.asarray(nape if not isinstance(nape, list) else nape[0]).mean(0))
    for p in out:
        if p.name.startswith('m_') and p.name not in ('m_suit', 'm_seam', 'm_collar') and p.geom is not None:
            g = p.geom
            p.geom = [C.T(q, 0, 0, 1, roll, pv) for q in g] if isinstance(g, list) else C.T(g, 0, 0, 1, roll, pv)
    return out

def fx_back(img, t, u, pose, turn, roll, place):
    """HIM from behind at a window: silhouette with the white fringe catching the window light at its edge,
    glasses arms over the ears, lenses poking out; the can lifted to his temple or the broadsheet held open."""
    import cv2
    C = _cast()
    parts = back_parts(t, pose, turn + 0.10 * math.sin(t * 0.9), roll)
    s, x, y = place
    view = (s * (1 + 0.03 * u), W * x - s * 960, H - s * 1080 + s * y)
    cv = C.Canvas(W, H, bg=img.astype(np.float32) / 255.0)
    C.render(cv, parts, 'silhouette', view, t=t, opts={'rim_light': 2.6})
    out = cv.array().astype(np.float32)
    _, M = _layer(parts, view, t, {'rim_light': 0})
    hair = [p for p in parts if p.name.startswith(('m_fringe', 'm_puff', 'm_fly', 'm_strand'))]
    _, Hm = _layer(hair, view, t, {'rim_light': 0})
    e = max(2, int(7 * s))
    edge = M - cv2.erode(M, np.ones((e, e), np.uint8))
    rim = edge * cv2.dilate(Hm, np.ones((3, 3), np.uint8))
    rim = cv2.GaussianBlur(rim, (0, 0), 1.2 * s + 0.6) + cv2.GaussianBlur(rim, (0, 0), 6 * s + 2) * 0.8
    out = out + np.clip(rim, 0, 1.5)[..., None] * 0.9 * np.array([255, 236, 200], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

def fx_shadow(img, t, grow, glint, pos=(0.0, 0.0), k=0.80):
    """his shadow thrown huge across the archive: a multiply, the lenses the only light."""
    C = _cast()
    cv = C.Canvas(W, H, bg=img.astype(np.float32) / 255.0)
    s0 = W / 1920.0
    kk = 1.55 + 0.5 * C.smoothstep(0, 1, grow)
    o = C.oracle(t, 'watch', blink=0.0, low=0.8, glare=0.0, flare=0.0)
    sv = (s0 * kk, s0 * (1260 - 500 * kk) - s0 * 120 * grow + pos[0] * W, s0 * (60 - 300 * kk + 90 * grow) + pos[1] * H)
    C.cast_shadow(cv, o, sv, k=k, blur=4.0 * s0 * kk + 2, t=t)
    if glint > 0.01:
        g = [p for p in C.oracle(t, 'watch', blink=0.0, low=0.8, flare=glint) if p.name.startswith('flare')]
        C.render(cv, g, 'silhouette', sv, t=t)
    return cv.array()

SH_T0, SH_T1 = 29.55, 36.60   # the growing shadow over the night shift (one continuous move under the cuts)
def fx_shadowT(img, t):
    C = _cast()
    g = 0.30 + 0.70 * C.smoothstep(0, 1, (t - SH_T0) / (SH_T1 - SH_T0))
    gl = max(0.0, (t - 35.55) / (36.40 - 35.55)) ** 2 if t < 36.40 else 1.0
    return fx_shadow(img, t, g, min(1.0, gl))

def fx_burner(img, t, tt):
    """refrain 2: the (archival) hand turns the knob up; HIS shadow lies over the stove, the lenses glint on it."""
    C = _cast()
    gl = 0.85 * math.exp(-((tt - 0.55) / 0.16) ** 2)
    return fx_shadow(img, t, 0.05 + 0.15 * min(1.0, tt / 1.3), gl, pos=(0.10, -0.05), k=0.70)

def fx_tiny(img, t, tt, dur):
    """far away and small, behind the counter at the back of the board room; only the gold lenses glint and the
    glint grows into a long streak across the room on the beat."""
    C = _cast()
    s = 0.20
    view = (s, W * 0.700 - s * 500, H * 0.655 - s * 1100 + s * 330)
    fl = 0.35 + 0.65 * math.exp(-((tt - 0.50) / 0.18) ** 2)
    parts = C.oracle(t, 'gold', low=0.2, lens='gold', flare=0.0, yaw=0.30, roll=0.10)
    col, al = _layer(parts, view, t, {'rim_light': 2.0})
    yc = int(H * 0.640)                       # the counter top: he stands behind it
    al[yc:] = 0
    f = _comp(img, col, al)
    lens = [p for p in parts if 'lens' in p.name]
    _, lm = _layer(lens, view, t, {'rim_light': 0}); lm[yc:] = 0
    f = _bloom(f, lm, 3.0 * fl, col=(255, 214, 120))
    ys, xs = np.nonzero(lm > 0.5)
    if len(xs):
        f = _star(f, xs.mean(), ys.mean(), 2.4 * fl, 160 + 760 * fl)
    return f.astype(np.uint8)

def fx_profile(img, t, tt):
    """in profile he leans in over the flames from the left; the lens catches the fire and blooms white."""
    import cv2
    C = _cast()
    parts = [p for p in C.oracle_profile(t, 'watch', tilt=0.18) if not p.name.startswith(('fly', 'strand', 'comb'))]
    for p in parts:   # the white fringe stays round the back of the skull, never a knob on top of it
        if p.name == 'hair_back':
            g = [np.asarray(q, np.float64).copy() for q in (p.geom if isinstance(p.geom, list) else [p.geom])]
            for q in g: q[:, 1] = np.maximum(q[:, 1], 236.0)
            p.geom = g if isinstance(p.geom, list) else g[0]
    s = H / 820.0
    view = (s, W * 0.47 - 725 * s, 34 - 122 * s)
    col, al = _layer(parts, view, t, {'rim_light': 3.2})
    ang = -4 - 9 * C.smoothstep(0, 1, tt / 1.2)          # he leans in
    M = cv2.getRotationMatrix2D((W * 0.12, H * 1.0), ang, 1.0)
    col = cv2.warpAffine(col, M, (W, H)); al = cv2.warpAffine(al, M, (W, H))
    f = _comp(img, col, al)
    lm = np.zeros((H, W), np.float32)
    for p in parts:
        if p.name == 'lens':
            for q in (p.geom if isinstance(p.geom, list) else [p.geom]):
                pts = np.asarray(q, np.float64) * s + np.array([view[1], view[2]])
                cv2.fillPoly(lm, [np.round(pts).astype(np.int32)], 1.0, lineType=cv2.LINE_AA)
    lm = cv2.warpAffine(lm, M, (W, H))
    fl = 0.55 + 0.9 * math.exp(-tt / 0.22) + 0.35 * math.exp(-((tt - 0.74) / 0.12) ** 2)
    f = f * (1 - lm[..., None]) + 255 * lm[..., None]
    f = _bloom(f, lm, fl)
    ys, xs = np.nonzero(lm > 0.5)
    if len(xs): f = _star(f, xs.mean(), ys.mean(), min(1.0, fl), 260 + 320 * min(1.0, fl))
    return np.clip(f, 0, 255).astype(np.uint8)

def fx_low(img, t, tt):
    """from far below: the bust keystoned so it towers and narrows to the lenses; ticker lenses, a white flare."""
    import cv2
    C = _cast()
    fl = 0.9 * math.exp(-tt / 0.18) + 0.25 * math.exp(-((tt - 0.74) / 0.12) ** 2)
    s = H / 600.0 * (1 + 0.05 * tt)
    view = (s, W * 0.52 - s * 500, H * 1.32 - s * 1150)
    parts = C.oracle(t, 'oracle', low=1.0, lens='ticker', flare=min(1.0, fl), roll=-0.16, yaw=-0.2)
    col, al = _layer(parts, view, t, {'rim_light': 2.6})
    d = 0.20 * W
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    dst = np.float32([[d + 0.04 * W, 0], [W - d + 0.04 * W, 0], [W * 1.08, H], [-W * 0.08, H]])
    M = cv2.getPerspectiveTransform(src, dst)
    col = cv2.warpPerspective(col, M, (W, H)); al = cv2.warpPerspective(al, M, (W, H))
    return _comp(img, col, al).astype(np.uint8)

def fx_lenses(img, t, tt, dur):
    """the largest: the lenses alone fill the frame, white; they push in and white the frame out."""
    C = _cast()
    u = min(1.0, tt / max(0.1, dur - 0.05))
    x0, y0, x1, y1 = 230, 250, 770, 560
    s = W / (x1 - x0) * (1.05 + 0.45 * u * u)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    view = (s, W / 2 - s * cx, H / 2 - s * cy)
    parts = C.oracle(t, 'flare', low=0.6, lens='white', flare=min(1.0, 0.5 + 0.5 * u), yaw=0.0)
    cv = C.Canvas(W, H, bg=img.astype(np.float32) / 255.0)
    C.render(cv, parts, 'silhouette', view, t=t, opts={'rim_light': 2.4})
    a = cv.array().astype(np.float32)
    k = C.smoothstep(0.35, 1.0, u)
    return (a * (1 - k) + 255 * k).astype(np.uint8)

def fx_ecu(img, t, tt, dur):
    """the opaque gold lenses alone, filling the frame over the room (the scale jump after the tiny figure)."""
    C = _cast()
    x0, y0, x1, y1 = 230, 250, 770, 560
    s = W / (x1 - x0) * (1.25 + 0.10 * tt)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 10
    view = (s, W / 2 - s * cx, H / 2 - s * cy)
    fl = 0.12 * math.exp(-((tt - 0.37) / 0.12) ** 2)   # mostly no flare: the room reflected gold in the lenses
    parts = C.oracle(t, 'gold', low=0.5, lens='gold', flare=fl, yaw=0.12, roll=0.06)
    cv = C.Canvas(W, H, bg=img.astype(np.float32) / 255.0)
    C.render(cv, parts, 'silhouette', view, t=t, opts={'rim_light': 2.4})
    return cv.array()

def fx_can(img, t, tt):
    """the coda's trace: his can left standing on the empty seat, backlit by the low sun (silhouette, rim-lit)."""
    C = _cast()
    s = 0.42
    view = (s, W * 0.60 - s * 500, H * 0.745 - s * 692)
    import cv2
    parts = C.cherry_can(500, 520, 1.0, rot=0.0, t=t, drops=False)
    col, al = _layer(parts, view, t, None, style='cutout')   # cut paper: the one coloured trace he leaves
    sh = np.zeros((H, W), np.float32)
    cv2.ellipse(sh, (int(W * 0.60 + 10), int(H * 0.745 - 2)), (int(70 * s * 1.6), int(14 * s * 1.6)), 0, 0, 360, 1.0, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 6)
    base = img.astype(np.float32) * (1 - 0.55 * sh[..., None])
    return _comp(base, col, al).astype(np.uint8)

# ------------------------------------------------------------------ the lyric of record, as an inscription
FONT_INS = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def _ins_lines(rows, t, fade, size, track, y0, gap):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    f = ImageFont.truetype(FONT_INS, size)
    lay = Image.new('L', (W, H), 0); d = ImageDraw.Draw(lay)
    def wlen(w): return sum(d.textlength(ch, font=f) + track for ch in w) - track
    sp = d.textlength(' ', font=f) + track * 2
    for r, words in enumerate(rows):
        full = sum(wlen(w) for w, _ in words) + sp * (len(words) - 1)
        x = (W - full) / 2; y = y0 + r * gap
        for w, t0 in words:
            a = min(1.0, max(0.0, (t - t0) / 0.22)) * fade
            if a > 0:
                xx = x
                for ch in w:
                    d.text((xx, y), ch, font=f, fill=int(255 * a)); xx += d.textlength(ch, font=f) + track
            x += wlen(w) + sp
    return lay

def _ins_apply(img, lay, dim):
    from PIL import ImageFilter
    sh = lay.filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, v * 2.2))
    arr = img.astype(np.float32)
    yy = (np.arange(H)[:, None] / H - 0.5)
    band = np.exp(-(yy / 0.30) ** 2)                     # a soft dark band behind the inscription
    arr *= 1 - dim * band[..., None]
    arr *= 1 - 0.80 * (np.asarray(sh, np.float32)[..., None] / 255)
    m = np.asarray(lay, np.float32)[..., None] / 255
    arr = arr * (1 - m) + np.array([244, 238, 224], np.float32) * m
    return np.clip(arr, 0, 255).astype(np.uint8)

def text_layer(img, t):
    vis = [(w, t0) for w, t0 in TEXT_WORDS if t >= t0]
    if not vis or t > TEXT_END: return img
    fade = min(1.0, (TEXT_END - t) / 0.45)
    words = [(w.upper(), t0) for w, t0 in TEXT_WORDS]
    rows = [words[:6], words[6:]]
    lay = _ins_lines(rows, t, fade, 46, 6, H * 0.5 - 62, 76)
    dim = 0.55 * min(1.0, (t - TEXT_WORDS[0][1]) / 0.4) * fade
    return _ins_apply(img, lay, dim)

REPRISE = [('REST', 105.62), ('IN', 105.74), ('PEACE.', 106.12)]   # the last refrain in the fade (ASR words 105.36-106.66)
def reprise_layer(img, t):
    if t < REPRISE[0][1]: return img
    lay = _ins_lines([REPRISE], t, 1.0, 48, 9, H * 0.5 - 150, 0)
    return _ins_apply(img, lay, 0.25 * min(1.0, (t - REPRISE[0][1]) / 0.4))

# ------------------------------------------------------------------ render one shot -> segment
def autocrop(fr):
    """find baked-in black pillar/letter bars (e.g. 4:3 inside a 1920x1080 scan) on a few frames -> (x0,x1,y0,y1)."""
    g = fr.astype(np.float32).mean(axis=3).max(axis=0)          # brightest over the sampled frames
    h, w = g.shape
    col = np.percentile(g, 98, axis=0); row = np.percentile(g, 98, axis=1)
    def run(v, n):
        k = 0
        while k < n // 3 and v[k] < 22: k += 1
        return k
    x0 = run(col, w); x1 = w - run(col[::-1], w); y0 = run(row, h); y1 = h - run(row[::-1], h)
    if (x0 + (w - x1)) < w * 0.03: x0, x1 = 0, w
    else: x0, x1 = x0 + 3, x1 - 3
    if (y0 + (h - y1)) < h * 0.03: y0, y1 = 0, h
    else: y0, y1 = y0 + 3, y1 - 3
    return int(x0), int(x1), int(y0), int(y1)

def shot_frames(sh, only=None):
    o = sh['opts']
    f0, f1 = int(round(sh['t0'] * FPS)), int(round(sh['t1'] * FPS))
    n = f1 - f0
    src = decode(sh['cid'], sh['src_in'], (n / FPS) * sh['speed'] + 0.1)
    x0, x1, y0, y1 = sh.get('crop') or (0, src.shape[2], 0, src.shape[1])
    src = src[:, y0:y1, x0:x1]
    z0, z1 = o.get('z', (1.0, 1.04)); c = o.get('c', (0.5, 0.5))
    for j in range(n):
        if only is not None and j != only: continue
        i = f0 + j; t = i / FPS; u = j / max(1, n - 1); tt = t - sh['t0']; dur = sh['t1'] - sh['t0']
        e = u * u * (3 - 2 * u)
        k = min(len(src) - 1, int(j * sh['speed']))
        img, s = reframe(src[k], z0 + (z1 - z0) * e, c, i, None)
        img = texture(img, s, i)
        fx = o.get('fx')
        if fx:
            if fx[0] == 'back':
                pl = (H / 1080 * 1.60, 0.68, 260) if fx[1] == 'coke' else (H / 1080 * 1.30, 0.40, 230)
                img = fx_back(img, t, u, fx[1], fx[2], fx[3], pl)
            elif fx[0] == 'shadowT': img = fx_shadowT(img, t)
            elif fx[0] == 'shadow':
                g = fx[1] + (fx[2] - fx[1]) * e
                gl = fx[3] * max(0.0, (u - 0.55) / 0.45) ** 2
                img = fx_shadow(img, t, g, gl)
            elif fx[0] == 'burner': img = fx_burner(img, t, tt)
            elif fx[0] == 'tiny': img = fx_tiny(img, t, tt, dur)
            elif fx[0] == 'profile': img = fx_profile(img, t, tt)
            elif fx[0] == 'low': img = fx_low(img, t, tt)
            elif fx[0] == 'lenses': img = fx_lenses(img, t, tt, dur)
            elif fx[0] == 'can': img = fx_can(img, t, tt)
            elif fx[0] == 'ecu': img = fx_ecu(img, t, tt, dur)
        if o.get('flash') and j < 4:
            k2 = (1 - j / 4) * 0.8
            img = (img.astype(np.float32) * (1 - k2) + 255 * k2).astype(np.uint8)
        if o.get('text') or (TEXT_WORDS[0][1] <= t <= TEXT_END): img = text_layer(img, t)
        if t >= REPRISE[0][1]: img = reprise_layer(img, t)
        yield img

def seg_key(sh):
    code = LOOK_V + (TEXT_V if (sh['t0'] <= TEXT_END and sh['t1'] >= TEXT_WORDS[0][1]) or sh['t1'] > REPRISE[0][1] else '')
    code += FX_V if sh['opts'].get('fx') else ''
    return hashlib.md5(json.dumps([sh['cid'], sh['t0'], sh['t1'], sh['src_in'], sh['speed'], sh['opts'], sh.get('crop')],
                                  sort_keys=True, default=str).encode()).hexdigest()[:10] + '_' + code

def render_seg(sh):
    p = os.path.join(SEG, f"{sh['k']:03d}_{seg_key(sh)}.mp4")
    if os.path.exists(p): return p
    for old in glob.glob(os.path.join(SEG, f"{sh['k']:03d}_*.mp4")): os.remove(old)
    tmp = p + '.part.mp4'
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15',
                           '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for img in shot_frames(sh): pr.stdin.write(np.ascontiguousarray(img).tobytes())
    pr.stdin.close(); pr.wait(); os.replace(tmp, p)
    return p

def mux(segs):
    lst = os.path.join(OUT, 'segs.txt')
    open(lst, 'w').write(''.join(f"file '{s}'\n" for s in segs))
    out = os.path.join(OUT, 'final.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', MASTER,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23',
                    '-pix_fmt', 'yuv420p', '-r', '24', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                    out], check=True)
    return out

def strips():
    from PIL import Image, ImageDraw
    src = os.path.join(OUT, 'final.mp4')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'fps=1,scale=320:180', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320, 3)
    half = (len(fr) + 1) // 2
    for name, part, off in (('final-strip.jpg', fr[:half], 0), ('final-strip-2.jpg', fr[half:], half)):
        cols = 9; rows = (len(part) + cols - 1) // cols
        im = Image.new('RGB', (cols * 320, rows * 180)); d = ImageDraw.Draw(im)
        for k, f in enumerate(part):
            x, y = (k % cols) * 320, (k // cols) * 180
            im.paste(Image.fromarray(f), (x, y)); d.text((x + 4, y + 3), f'{off + k}s', fill=(255, 255, 0))
        im.save(os.path.join(HERE, name), quality=78)

ACTS = [('I  IN YOUR SLEEP', 0.0, 36.60), ('II  MASTERPIECE', 36.60, 59.79), ('III  WHICH ONE OF YOU', 59.79, 84.87),
        ('IV  THE BOIL', 84.87, 101.46), ('CODA  DAWN', 101.46, DUR)]

def act_of(t): return next(a for a, t0, t1 in ACTS if t0 - 0.1 <= t < t1 - 0.05)

def ledger(edl):
    rows = {}
    for sh in edl:
        e = LIB[sh['cid']]
        r = rows.setdefault(sh['cid'], dict(id=e['fid'], url=e['url'], source_page=e['page'], title=e['title'],
                            year=e['year'], resolution=e['res'], library=e['lib'], description=e['why'],
                            rights='unverified - clear before release', uses=[]))
        so = sh['src_in'] + e['clip_in']
        r['uses'].append(dict(master_in=sh['t0'], master_out=sh['t1'], act=act_of(sh['t0']),
                              clip_file_in=sh['src_in'], clip_file_out=round(sh['src_in'] + (sh['t1'] - sh['t0']) * sh['speed'], 3),
                              source_film_in=round(so, 3), source_film_out=round(so + (sh['t1'] - sh['t0']) * sh['speed'], 3),
                              speed=sh['speed'], composite=(sh['opts'].get('fx') or [None])[0]))
    json.dump(dict(film='13-eulogy final', note='every archival clip in out/final.mp4; in/out = seconds in the archive '
                   'clip file (clip_file_*) and in the parent film (source_film_*); caricature check: every used window '
                   'viewed on the 1 fps strips', clips=list(rows.values())),
              open(os.path.join(HERE, 'source-ledger.json'), 'w'), indent=1, default=str)

def main():
    edl = build_edl()
    json.dump(edl, open(os.path.join(OUT, 'edl.json'), 'w'), indent=1, default=str)
    ledger(edl)
    if '--ledger' in sys.argv: return
    if '--probe' in sys.argv:
        from PIL import Image
        for ts in sys.argv[sys.argv.index('--probe') + 1].split(','):
            t = float(ts); sh = next(s for s in edl if s['t0'] <= t < s['t1'])
            f0 = int(round(sh['t0'] * FPS)); j = int(round(t * FPS)) - f0
            sh2 = dict(sh, t0=sh['t0'], t1=sh['t1'])
            for img in shot_frames(sh2, only=j):
                Image.fromarray(img).save(os.path.join(OUT, f'probe_{t:.2f}.jpg'), quality=88)
        return
    if '--strip' in sys.argv: strips(); return
    from multiprocessing import Pool
    order = sorted(edl, key=lambda s: -(1 if s['opts'].get('fx') else 0) * (s['t1'] - s['t0']))
    with Pool(int(os.environ.get('NPROC', 3))) as pool:
        done = dict(zip([s['k'] for s in order], pool.map(render_seg, order, chunksize=1)))
    mux([done[s['k']] for s in edl])
    strips()
    print('ok', len(edl), 'shots')

if __name__ == '__main__':
    main()
