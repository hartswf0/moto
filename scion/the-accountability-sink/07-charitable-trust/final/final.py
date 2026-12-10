"""07 The Charitable Trust -- FINAL (whole song, 0 -> 81.549 s, master unaltered).

Medium (FINAL-BRIEF table): burning prints, empty thrones -- fire on monochrome.
Every archival image is a monochrome print that keeps playing while it burns; the only colour in
the film is fire (and what fire touches: gold, the boiled frog, the cherry can).  The hotplate the
prints are laid on is the frog's burner, and the Oracle's hand turns it up a notch at each act.

    python3 -I final.py fetch          # download + cache the archive windows (out/cache -> /dev/shm)
    python3 -I final.py preview [step] # every Nth frame -> out/preview/*.jpg
    python3 -I final.py render [jobs]  # full render, parallel chunks -> out/final.mp4 (master muxed)
    python3 -I final.py strip          # 1 fps strip(s) -> final-strip*.jpg
    python3 -I final.py ledger         # source-ledger.json

Acts (see FINAL.md):  I  THE ASK       0.00-24.80  prints laid on the hotplate, print scale
                      II THE TRUST    24.80-48.92  full frame; money cut against workers; the Oracle surfaces
                      III FIRESTORM   48.92-60.02  snare run, cuts on every onset; the knob to max; his shadow
                      IV FACE IT      60.02-81.55  the face that is never shown burns; the coil; the empty chair
"""
import os, sys, json, math, hashlib, subprocess, shutil
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'sweep'))
sys.path.insert(0, os.path.join(ROOT, 'cast'))
import harness  # noqa: E402
import cast as C  # noqa: E402  (imported live: the cast is being made more sinister concurrently)

W, H, FPS = 1280, 720, 24
SONG = 81.549
NFR = int(round(SONG * FPS))
OUT = os.path.join(HERE, 'out')
CACHE = os.path.join(OUT, 'cache')            # symlink to /dev/shm/ca07 (the root disk is full)
SMALL = (480, 270)                            # cache size for 320x240 sources (their 16:9 crop is 320x180)
BIG = (960, 540)                              # cache size for the HD scans

# ============================================================== archive (candidate, rights unchecked)
LIB = {c['id'][:8]: c for c in json.load(open(os.path.join(ROOT, 'library', 'library.json')))['clips']}
R2 = 'https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/'
EXTRA = {  # from this film's reel (07/reel/source-ledger.json, 07/out/search/*.json)
    'crem': dict(id='5b135863', url=R2 + 'het-crematorium-westerveld/clips/0000181120-0000190640.mp4',
                 title='Het crematorium Westerveld (HAGHE-FILM)', year=1925, res='1438x1080', hd=True),
    'hall': dict(id='82fff4f8', url=R2 + 'het-crematorium-westerveld/clips/0000028800-0000050240.mp4',
                 title='Het crematorium Westerveld (HAGHE-FILM)', year=1925, res='1438x1080', hd=True),
    'wild': dict(id='c9bdbe3b', url=R2 + '03feb5e2-81a6-5e63-a48c-72fb545cae37/v4-conditional-luna-1/clips/c9bdbe3b-c0ed-5a63-afcb-f9fa98425e7d.mp4',
                 title='Watershed Wildfire', year=1958, res='320x240'),
    'lava': dict(id='ff6c70ce', url=R2 + 'bb040e45-7938-5bfa-ac64-3871388ca877/v4-conditional-luna-1/clips/ff6c70ce-1eae-5a75-adc9-f6e96b417463.mp4',
                 title='Lava Fountain 1', year=1955, res='320x240'),
    'lavan': dict(id='d8189150', url=R2 + '81e9fe66-4646-551a-bc11-727fd1bc4d61/v4-conditional-luna-1/clips/d8189150-02ea-5bcc-8945-120787311799.mp4',
                  title='Lava Flow - Night 3', year=1955, res='320x240'),
    'forge': dict(id='3fcbe3f9', url=R2 + 'master-hands/clips/0000319208-0000322292.mp4',
                  title='Master Hands', year=1936, res='320x240'),
}
# key: (library id8 | EXTRA key, offset into the usable window (s), seconds to cache, note)
PICK = {
    # --- money shots
    'vault':    ('db558592', 0.0, 6.0, 'colossal round vault door swings; suited man walks in, back to camera'),
    'sheets':   ('e5836bb8', 0.0, 4.0, 'uncut sheets of $100 bills'),
    'bullion':  ('b7c2d9ea', 0.0, 4.0, 'mint men over a hand-cart of bullion bars'),
    'bars':     ('72f206a1', 0.0, 3.5, 'stamped bullion bars'),
    'goldchest': ('c7589243', 0.0, 2.4, 'gold ingots in an iron-bound chest'),
    'coinhand': ('5b5fe38d', 0.0, 4.0, 'a hand plunges into a heap of new coins'),
    'molten':   ('91eea98b', 0.0, 4.4, 'molten silver poured steaming from a crucible at the mint'),
    'dollars':  ('6f4290de', 0.0, 2.6, 'steel bin brimming with silver dollars'),
    'conveyor': ('f221f77a', 0.0, 4.0, 'bricks of banknotes ride a conveyor into the Fed vault'),
    'counting': ('43c87583', 0.0, 4.0, 'clerks heap a counting-room table with bricks of cash'),
    'ticker':   ('8287cff3', 0.0, 2.6, 'stock ticker tape spools past'),
    'nyse':     ('f036a407', 0.0, 4.0, 'NYSE trading floor from above'),
    'palace':   ('72581186', 2.0, 5.0, 'grand marble staircase, carved arches (1920 HD scan)'),
    'hatch':    ('4c951b23', 2.0, 4.0, 'giant circular vault hatch, a tiny silhouetted figure (HD)'),
    'banquet':  ('2afc78a1', 0.0, 4.0, 'banquet: rows of businessmen in a draped ballroom'),
    'safe':     ('1dccd3c3', 0.0, 3.0, 'a hand spins the wheel of a steel safe door (HD)'),
    'cmachine': ('4ac66a9f', 0.0, 3.0, 'stacks of dollars riffle through a counting machine'),
    'whitehot': ('a725e070', 0.0, 3.0, 'white-hot metal pours into the ladle'),
    'goldcoins': ('f22b6dc8', 0.0, 2.1, 'gold coins tumble and glint in the dark'),
    # --- the Oracle stand-ins (from behind / silhouette only)
    'tophats':  ('2343b254', 4.0, 4.0, 'top-hatted bank dignitaries seen from behind (HD)'),
    'window':   ('b4153531', 0.0, 4.0, 'silhouette at a tall window, spire beyond'),
    'driver':   ('54555588', 0.0, 2.7, 'man in a fedora at the wheel, seen only from behind'),
    # --- brands (category stand-ins unless named)
    'coke':     ('8fc42ff9', 0.0, 3.3, 'DRINK Coca-Cola sign'),
    'dq':       ('b60d2e57', 0.0, 4.0, 'Dairy Queen cone, 1950s drive-in intermission ad'),
    'heinz':    ('53451974', 0.0, 2.8, 'Heinz Ketchup billboard by a 1942 roadside'),
    'battery':  ('edfe5b00', 0.0, 4.0, 'stop-motion parade of marching batteries (Duracell category)'),
    'choc':     ('10c52146', 0.0, 4.0, "women packing chocolates (See's category, HD)"),
    'burger':   ('96beebf8', 0.0, 3.0, "hamburger close-up, drive-in ad (McDonald's category)"),
    'freight':  ('7eab61be', 0.0, 3.0, 'steam freight belching black smoke (BNSF category)'),
    # --- workers
    'gate':     ('d2ed8576', 0.0, 4.0, 'crowd of workers pouring through a factory gate'),
    'hangar':   ('c2a64396', 0.0, 4.0, 'workers streaming out of a hangar at shift end'),
    'tclock':   ('5a8ed43b', 0.0, 4.6, 'worker punches his card in a wall time clock'),
    'railgang': ('97e9dfbc', 0.0, 3.0, 'railroad section gang with picks'),
    'typing':   ('d1a53bd9', 0.0, 3.6, 'typing pool, rows of women at typewriters'),
    'clock':    ('c7d6c14d', 0.0, 2.5, 'factory wall clock at 9:00'),
    # --- sink / water
    'tap':      ('c1f29936', 0.0, 4.0, 'hands washed under a running tap in a white basin'),
    'outflow':  ('7346d01a', 0.0, 3.0, 'big outflow pipe gushing water'),
    # --- frog / pot
    'saucepan': ('704b05e2', 0.0, 4.0, 'saucepan on a lit gas ring, nobody there'),
    'panflame': ('35524093', 0.0, 3.0, 'pan bursts into flame'),
    'frogeye':  ('b6ba55d2', 0.0, 2.6, 'tree frog, eye glinting'),
    # --- little house, empty chairs
    'house':    ('2f6a257f', 0.0, 2.8, 'man walks up to a tiny white clapboard house'),
    'hallhd':   ('1f856017', 0.0, 4.5, 'empty symmetrical hall, rows of empty seats (crematorium, HD)'),
    'chairB':   ('408b1444', 0.0, 4.0, 'empty carved leather armchair'),
    'chairW':   ('b1c278e3', 0.0, 4.0, 'empty chair pushed back from a desk'),
    'hearing':  ('bd338f7c', 0.0, 2.1, 'empty high-backed leather chair at a hearing dais'),
    # --- fire (this film's own matter) + the crematorium card
    'card':     ('crem', 0.0, 3.5, 'intertitle: Kamer waarin de asch aan de familie wordt overgedragen'),
    'room':     ('crem', 3.9, 5.0, 'the empty receiving room the card names'),
    'bier':     ('hall', 14.0, 2.0, 'hall with a bier in the open door'),
    'wild':     ('wild', 5.0, 3.0, 'flame wall'),
    'lava':     ('lava', 0.5, 2.0, 'lava fountain'),
    'lavan':    ('lavan', 0.0, 4.0, 'night lava flow'),
    'forge':    ('forge', 0.3, 2.6, 'forge fire'),
    # --- repair pass: money shots not yet seen, for the climax (HD where possible)
    'manor':    ('751dfdfc', 0.5, 3.0, 'tree avenue leading to a manor house (1925 HD scan)'),
    'limo':     ('e2feb513', 1.0, 3.0, 'chauffeured motorcar on an estate drive (1935 HD scan)'),
    'yacht':    ('325aa49a', 0.5, 2.5, 'a motor yacht slams through the swell'),
    'armour':   ('b2077a9a', 0.0, 2.5, 'a SECURITY armoured truck rolls out of the Fed garage'),
    'chand':    ('e60ea75b', 0.0, 1.5, 'crystal chandelier glitters in the dark'),
    'jewels':   ('45cc7bca', 0.5, 2.5, "rings and brooches glitter on velvet pedestals (Borsheims category)"),
}


def src_meta(key):
    sid, off, dur, note = PICK[key]
    if sid in EXTRA:
        e = EXTRA[sid]
        return dict(key=key, id=e['id'], url=e['url'], title=e['title'], year=e['year'], res=e['res'],
                    hd=e.get('hd', False), ss=off, dur=dur, note=note, abs_in=None, page=None)
    c = LIB[sid]
    res = c['resolution']
    hd = int(res.split('x')[0]) >= 1000
    ss = (c['in'] - c['clip_in']) + off
    return dict(key=key, id=c['id'], url=c['source_url'], title=c['title'], year=c['year'], res=res, hd=hd,
                ss=round(ss, 3), dur=dur, note=note, abs_in=round(c['in'] + off, 2), page=c.get('source_page'))


_CLIPS = {}


def fetch(key):
    """decode a usable window, black borders removed, cover-cropped to 16:9 at cache size, 24 fps."""
    m = src_meta(key)
    w, h = BIG if m['hd'] else SMALL
    os.makedirs(CACHE, exist_ok=True)
    npy = os.path.join(CACHE, f"{key}_{hashlib.md5((m['url'] + str(m['ss']) + str(m['dur']) + str(w)).encode()).hexdigest()[:10]}.npy")
    if not os.path.exists(npy):
        if key == 'card':   # the intertitle: keep the top 78 % (drops the HAGHE-FILM credit), contain on black
            vf = (f'crop=iw:ih*0.78:0:0,fps={FPS},scale={int(w*0.9)}:{int(h*0.8)}:force_original_aspect_ratio=decrease,'
                  f'pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black')
        else:
            cd = subprocess.run(['ffmpeg', '-ss', str(m['ss']), '-t', '1.5', '-i', m['url'], '-vf', 'cropdetect=24:2:0',
                                 '-f', 'null', '-'], capture_output=True, text=True, timeout=300).stderr
            crops = [l.split('crop=')[-1].strip() for l in cd.splitlines() if 'crop=' in l]
            pre = f'crop={crops[-1]},' if crops else ''
            vf = f'{pre}fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}'
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(m['ss']), '-t', str(m['dur']), '-i', m['url'],
                              '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, timeout=900).stdout
        a = np.frombuffer(raw, np.uint8)
        n = len(a) // (w * h * 3)
        if n == 0:
            raise RuntimeError(f'no frames for {key}')
        np.save(npy, a[:n * w * h * 3].reshape(n, h, w, 3))
    return npy


def clip(key):
    if key not in _CLIPS:
        _CLIPS[key] = np.load(fetch(key), mmap_mode='r')
    return _CLIPS[key]


# ============================================================== measured timing
# librosa onset_detect on the master (22050 Hz, hop 512); strength normalised to the track max.
# biggest: 25.45 (.97) 28.05 (.97) 33.27 (1.00) 48.92 (.91) 51.53 (.83) 54.15 (.80) 30.65 (.75) 43.70 (.70)
# 42.40 (.68) 50.22 (.65) 27.42 (.65) 32.65 (.64) 45.67 (.62) 38.48 (.62) 35.87 (.61) 26.75 (.60)
# sections (src/beatgrids.json): quiet intro 0-4.203 (-35 dB, pitched voice), loop 4.2-24.8, loud 24.8-64.6,
# snare run 48.9-54.1, breakdown 55.4-60.0, "I'm finna face it" 60.0, telephone tail; last audible 78.623.
ACCENTS = [2.62, 3.95, 4.95, 8.64, 10.05, 13.51, 13.86, 19.09, 24.29, 25.17, 26.75, 27.42, 29.35, 30.02, 31.95,
           32.65, 34.57, 35.25, 37.18, 37.85, 39.78, 40.82, 41.08, 43.07, 45.00, 46.97, 47.62, 48.30,
           49.60, 50.90, 52.20, 52.83, 53.50, 53.87, 54.80, 55.10, 55.43, 57.70, 60.26, 61.35, 62.93, 63.95,
           65.53, 66.55, 68.13, 69.17, 70.36, 70.70, 71.24, 71.77, 73.07, 73.33, 74.40, 75.95, 76.21, 76.51]
LAST_AUDIBLE = 78.623

# the knob: the Oracle's hand turns the burner up a notch at each act.  HEAT follows with lag.
KNOB_STEPS = [(0.0, 0.0), (3.53, 0.18), (18.55, 0.34), (25.45, 0.50), (48.62, 0.72), (54.15, 1.0)]


def knob(t):
    v = 0.0
    for a, k in KNOB_STEPS:
        if t >= a:
            prev = v; v = k
            u = min(1.0, (t - a) / 0.35)            # the turn takes 0.35 s
            v = prev + (k - prev) * (u * u * (3 - 2 * u))
    return v


def heat(t):
    """the water/plate temperature: rises behind the knob, never falls until the fade"""
    if t > 76.0:
        return max(0.0, 1.0 - (t - 76.0) / (LAST_AUDIBLE - 76.0)) ** 1.2
    acc, k = 0.0, 0.0
    for a, kk in KNOB_STEPS:
        if t >= a: k = kk
    base = knob(max(0.0, t - 1.2))
    return float(np.clip(0.08 + 0.92 * base + 0.03 * math.sin(t * 2.1), 0, 1))


# ============================================================== shot list
def A(key, cin=0.0, sp=1.0, g='mono'):
    return ('arc', key, cin, sp, g)


def CST(name, **kw):
    return ('cast', name, kw)


def TXT(*lines, st='serif', size=None):
    return ('text', lines, st, size)


PL = ('plate', {})
# shot: a, b, src, scale (None = full frame; <1 = a print lying on the hotplate), burn (bmax, mode, centre) or None,
# under (None = the next shot's source), act.  burn modes: spiral edge spots line lens letter (ink first) curl (the
# print rolls up off the coil) flash (white-hot ignition in a few frames; bmax = seconds) bleach (over-exposes into
# the next image; bmax = seconds).  brand= the lyric scorched into the print; LYR = lyric typography in the fire.
S = lambda a, b, src, scale=None, burn=(0.45, 'spiral', (0.5, 0.55)), under=None, **k: dict(a=a, b=b, src=src, scale=scale, burn=burn, under=under, **k)
NB = None
FL = (0.14, 'flash', (0.5, 0.5))
WALL_OPEN = ('wall', dict(zoom0=0.66, zoom1=0.80, prints=[
    (A('hallhd', 0.3, 0.9), 0.27, 0.30, 0.30, -7, None, 0),
    (A('chairB', 0.0), 0.73, 0.27, 0.28, 5, None, 0),
    (A('tophats', 0.0), 0.30, 0.74, 0.30, 4, 4.45, 0.85),
    (A('clock', 0.0), 0.74, 0.73, 0.27, -6, None, 0),
    (TXT('YOU CAN', 'ONLY ASK.'), 0.52, 0.50, 0.19, 12, None, 0)]))
_WG = [(cx, cy) for cy in (0.19, 0.50, 0.81) for cx in (0.13, 0.38, 0.63, 0.88)]
_WS = [A('hallhd', 1.0), TXT('YOU CANNOT', 'MAKE A KING.'), A('tophats', 1.0), A('gate', 1.0), A('house', 0.5),
       A('chairB', 1.0), TXT('YOU CAN', 'ONLY ASK.', st='stencil'), A('tap', 1.0), A('freight', 1.0), A('hearing', 0.5),
       A('tclock', 1.0), A('driver', 1.0)]
WALL_ALL = ('wall', dict(zoom0=0.80, zoom1=1.05, prints=[
    (src, cx, cy, 0.235, float(np.random.default_rng(k).uniform(-9, 9)), 67.85 + 0.035 * ((k * 5) % 12), 0.80)
    for k, (src, (cx, cy)) in enumerate(zip(_WS, _WG))]))
SHOTS = [
    # ---------------- ACT I  THE ASK: the loop is 8 repetitions; every repetition gets its own type ----------------
    S(0.00, 1.45, TXT('YOU CANNOT', 'MAKE A KING.'), 0.50, (0.55, 'letter', (0.5, 0.5)), under=PL, ig=0.55),
    S(1.45, 2.76, TXT('YOU CAN', 'ONLY ASK.'), 0.52, (0.85, 'letter', (0.5, 0.5)), under=PL, ig=1.9),
    S(2.76, 3.95, CST('knob', k0=0.0, k1=0.18, td=0.77, box=(260, 900, 1120, 1290)), None, NB),
    S(3.95, 5.34, WALL_OPEN, None, NB),                                                         # the whole hotplate
    S(5.34, 6.39, TXT('YOU CANNOT', 'MAKE A KING.', st='type'), 0.54, (1.0, 'curl', (0.0, 1.0))),   # rep 1
    S(6.39, 7.48, A('hallhd', 0.3, 0.9), 0.57, (0.5, 'spots', (0.5, 0.6))),
    S(7.48, 8.64, A('chairB', 0.0), 0.60, (0.55, 'line', (1.0, 0.3)),                              # rep 2
      brand=dict(lines=('YOU CAN ONLY ASK.',), t0=7.58, dur=0.55, st='stencil', size=112, pos=(0.5, 0.80))),
    S(8.64, 10.05, ('blister', A('tophats', 0.4), dict(zoom=1.55, c=(0.42, 0.42))), None, NB),       # extreme close-up
    S(10.05, 11.01, TXT('YOU CANNOT', 'MAKE A KING.', st='huge'), None, (0.95, 'letter', (0.5, 0.5)), ig=10.30),  # rep 3
    S(11.01, 12.70, CST('frog', z0=0.0, z1=0.25, fh=0.2), None, (0.4, 'edge', (0.5, 1.0))),
    S(12.70, 13.86, A('gate', 0.4), 0.64, (1.0, 'curl', (1.0, 0.0)),                               # rep 4
      brand=dict(lines=('YOU CAN', 'ONLY ASK.'), t0=12.78, dur=0.5, st='stencil', size=150, pos=(0.5, 0.5))),
    S(13.86, 14.58, A('house', 0.3), 0.67, NB),
    S(14.58, 15.30, A('tap', 0.2), 0.69, (0.45, 'bleach', (0.5, 0.5))),
    S(15.30, 16.51, TXT('You cannot make a king.', 'You can only ask.', st='italic'), 0.72, FL),      # rep 5
    S(16.51, 17.21, A('freight', 0.3), 0.75, (0.5, 'spiral', (0.5, 0.4))),
    S(17.21, 17.90, A('saucepan', 0.5), 0.77, NB),
    S(17.90, 19.71, CST('burner', k0=0.18, k1=0.34, fh=0.35, box0=(40, 120, 1160, 1260), box1=(140, 300, 1060, 1180)), None,
      (0.3, 'edge', (0.5, 0.0))),                                                               # rep 6 (LYR)
    S(19.71, 20.50, A('hearing', 0.0), 0.81, (0.75, 'curl', (1.0, 1.0))),
    S(20.50, 21.34, TXT('YOU CAN', 'ONLY ASK.', st='stencil'), 0.85, (0.6, 'spots', (0.5, 0.5))),      # rep 7
    S(21.34, 22.22, A('tclock', 0.0), 0.88, (0.55, 'line', (0.0, 0.5))),
    S(22.22, 23.10, A('driver', 0.2), 0.93, FL),
    S(23.10, 24.29, A('chairW', 0.3), None, (0.9, 'spots', (0.5, 0.5)), under=PL,                    # rep 8: full frame
      brand=dict(lines=('YOU CANNOT', 'MAKE A KING.'), t0=23.18, dur=0.6, st='stencil', size=150, pos=(0.5, 0.5))),
    S(24.29, 25.45, ('plate', {'dive': True}), None, NB),
    # ---------------- ACT II  THE TRUST: full frame; money against workers; each burn shows the next ----------------
    S(25.45, 26.75, A('vault', 0.0, 1.0, 'gild'), None, (0.45, 'spiral', (0.45, 0.5))),
    S(26.75, 27.42, A('hangar', 0.5), None, NB),
    S(27.42, 28.05, A('sheets', 0.3, 1.0, 'gild'), None, FL),
    S(28.05, 29.35, A('bullion', 0.0, 1.0, 'gild'), None, (0.7, 'curl', (0.0, 0.5))),
    S(29.35, 30.02, A('railgang', 0.5), None, (0.45, 'line', (1.0, 0.5))),
    S(30.02, 30.65, A('outflow', 1.3), None, NB),
    S(30.65, 32.65, CST('portrait'), None, NB),
    S(32.65, 33.27, A('bars', 0.5, 1.0, 'gild'), None, (0.25, 'spots', (0.5, 0.5))),
    S(33.27, 34.57, A('molten', 0.0, 1.0, 'hotbw'), None, (0.40, 'edge', (0.5, 1.0))),
    S(34.57, 35.87, CST('lid'), None, (0.45, 'bleach', (0.5, 0.5))),
    S(35.87, 36.55, A('coinhand', 0.6, 1.0, 'gild'), None, NB),
    S(36.55, 37.18, A('typing', 0.3), None, (0.4, 'edge', (0.0, 0.5))),
    S(37.18, 37.85, A('counting', 0.4, 1.0, 'gild'), None, FL),
    S(37.85, 38.48, A('coke', 0.3), None, (0.4, 'spots', (0.5, 0.5))),
    S(38.48, 39.78, A('palace', 0.0, 1.0, 'gild'), None, (0.5, 'spiral', (0.5, 0.7))),
    S(39.78, 41.08, CST('glare'), None, NB),
    S(41.08, 42.40, CST('shadow', g0=0.0, g1=0.8, glint=(41.77,)), None, (0.30, 'edge', (0.5, 1.0))),
    S(42.40, 43.07, A('wild', 0.0, 1.0, 'hot'), None, NB),
    S(43.07, 43.70, A('banquet', 0.5, 1.0, 'gild'), None, (0.35, 'spots', (0.5, 0.5))),
    S(43.70, 45.00, A('nyse', 0.5), None, (0.5, 'spiral', (0.5, 0.5)), under=A('ticker', 0.2, 1.0, 'gild')),
    S(45.00, 45.67, A('dq', 2.0, 1.0, 'mono'), None, (0.45, 'line', (0.5, 0.0))),
    S(45.67, 46.97, A('hatch', 0.0, 1.0, 'gild'), None, (0.45, 'spiral', (0.5, 0.45))),
    S(46.97, 47.62, A('jewels', 0.2, 1.0, 'gild'), None, FL),
    S(47.62, 48.30, A('conveyor', 0.5, 1.0, 'gild'), None, (0.4, 'edge', (1.0, 0.5))),
    S(48.30, 48.92, CST('knob', k0=0.50, k1=0.72, td=0.32, box=(120, 860, 1180, 1290)), None, NB),
    # ---------------- ACT III  FIRESTORM: the snare run, a cut on every onset and half-beat ----------------
    S(48.92, 49.27, A('lava', 0.0, 1.0, 'hot'), None, NB),
    S(49.27, 49.60, A('goldchest', 0.3, 1.0, 'gild'), None, (0.25, 'spots', (0.5, 0.5))),
    S(49.60, 49.93, CST('frog', z0=0.55, z1=0.7, fh=0.75), None, NB),
    S(49.93, 50.22, A('whitehot', 0.5, 1.0, 'hot'), None, NB),
    S(50.22, 50.56, A('battery', 1.0), None, (0.3, 'edge', (0.0, 0.5))),
    S(50.56, 50.90, A('dollars', 0.3, 1.0, 'gild'), None, NB),
    S(50.90, 51.21, A('heinz', 0.5), None, (0.3, 'spots', (0.5, 0.5))),
    S(51.21, 51.53, A('forge', 0.0, 1.0, 'hotbw'), None, NB),
    S(51.53, 51.87, A('safe', 0.5), None, (0.5, 'line', (1.0, 0.5))),
    S(51.87, 52.20, CST('palm'), None, NB),
    S(52.20, 52.52, A('choc', 0.5), None, (0.3, 'spots', (0.5, 0.5))),
    S(52.52, 52.83, A('goldcoins', 0.2, 1.0, 'gild'), None, NB),
    S(52.83, 53.17, A('panflame', 1.6, 1.0, 'hot'), None, NB),
    S(53.17, 53.50, A('burger', 0.5), None, (0.35, 'spots', (0.5, 0.5))),
    S(53.50, 53.87, CST('can', lift0=0.0, lift1=0.6), None, NB),
    S(53.87, 54.15, A('cmachine', 0.4, 1.0, 'gild'), None, NB),
    S(54.15, 55.43, CST('burner', k0=0.72, k1=1.0, fh=0.9, box0=(140, 300, 1060, 1180), box1=(180, 160, 1020, 1000)), None, (0.3, 'edge', (0.5, 0.0))),
    # the breakdown: he folds the newspaper and the workers vanish; he sets the can down and taps it on the beat
    S(55.43, 57.70, CST('paper', fold=(0.69, 1.40)), None, NB),
    S(57.70, 60.02, CST('cantap', taps=(57.96, 58.72, 59.40)), None, (0.12, 'flash', (0.5, 0.5))),
    # ---------------- ACT IV  I'M FINNA FACE IT: the face from below, the wall of prints, the empty chair ----------------
    S(60.02, 61.35, TXT("I'M FINNA", 'FACE IT.'), None, (0.75, 'letter', (0.5, 0.5)), ig=60.4),
    S(61.35, 62.93, CST('face', expr='watch', lens='white', box0=(170, 230, 830, 1150), box1=(230, 300, 770, 1000), roll=-7, droll=3,
                        glint=(61.35, 62.0, 62.65)), None, (0.25, 'edge', (0.5, 1.0))),
    S(62.93, 63.95, CST('face', expr='sly', lens='white', box0=(240, 290, 760, 820), box1=(280, 330, 720, 740), roll=6, glint=(62.93,), tau=0.45), None, NB),
    S(63.95, 65.53, CST('face', expr='oracle', lens='ticker', box0=(250, 330, 750, 800), box1=(300, 360, 700, 700), roll=-3), None,
      (1.0, 'lens', ((0.40, 0.36), (0.60, 0.36))), ig=64.3),
    S(65.53, 66.55, A('card', 0.0, 0.7, 'card'), None, (0.9, 'spiral', (0.5, 0.5)), ig=65.9),
    S(66.55, 67.85, A('room', 3.2, 1.0, 'mono'), None, (1.05, 'spots', (0.5, 0.5)), under=WALL_ALL),
    S(67.85, 69.17, WALL_ALL, None, NB),                                  # every print of Act I ignites at once
    S(69.17, 70.70, CST('frogshadow', z0=0.6, z1=0.9, glint=(69.17, 70.36)), None, (0.3, 'edge', (0.5, 0.0))),
    S(70.70, 71.77, CST('chair'), None, NB),
    S(71.77, 73.33, CST('sink'), None, (0.35, 'spiral', (0.5, 0.55))),
    S(73.33, 73.89, A('manor', 0.5, 1.0, 'mono'), None, (0.7, 'curl', (1.0, 0.5))),
    S(73.89, 74.40, A('limo', 1.0, 1.0, 'gild'), None, FL),
    S(74.40, 75.17, A('yacht', 0.5, 1.0, 'mono'), None, (0.5, 'line', (0.0, 0.5))),
    S(75.17, 75.95, A('chand', 0.0, 1.0, 'gild'), None, (0.5, 'spots', (0.5, 0.5))),
    S(75.95, 77.30, CST('desk', pose='coke'), None, NB),
    S(77.30, 78.623, ('plate', {'close': True, 'cool': True}), None, NB),
]
# three deliberate memory flashes on tail onsets: the workers, the lyric of record, the time clock
FLASHES = [(70.36, 3, A('gate', 1.0)), (73.07, 5, TXT('(YOU CAN', 'ONLY ASK.)', st='type')), (76.51, 3, A('tclock', 1.0))]
# lyric-of-record typography in the fire (the lines with no card of their own)
LYR = [dict(t0=17.95, t1=18.92, lines=('YOU CANNOT MAKE A KING.',), pos=(0.5, 0.88), size=66),
       dict(t0=18.95, t1=19.71, lines=('YOU CAN ONLY ASK.',), pos=(0.5, 0.88), size=66),
       dict(t0=32.70, t1=35.72, lines=('I FALL IN LOVE', 'IN THIS SIDE OF ME.'), pos=(0.5, 0.78), size=84)]
ACTS = [('I  THE ASK', 0.0, 24.80), ('II  THE TRUST', 24.80, 48.92), ('III  FIRESTORM', 48.92, 60.02),
        ('IV  I\'M FINNA FACE IT', 60.02, SONG)]

# ============================================================== image utilities
SW, SH = 320, 180
yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
GY, GX = np.mgrid[0:H, 0:W].astype(np.float32)
VY = (GY / H)[..., None]


def fbm(seed, octaves=5, base=4, w=SW, h=SH):
    r = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base * 2 ** o
        g = r.random((n * 9 // 16 + 2, n + 2)).astype(np.float32)
        acc += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= 0.55
    acc /= tot
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)


def blackbody(x):
    x = np.clip(x, 0, 1)[..., None]
    return np.concatenate([np.clip(x * 2.2, 0, 1), np.clip(x * 2.0 - 0.55, 0, 1) * 0.85,
                           np.clip(x * 2.4 - 1.6, 0, 1) * 0.7], -1)


def ease(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def scurve(l):
    l = np.clip((l - 0.05) / 0.9, 0, 1)
    return l * l * (3 - 2 * l) * 0.55 + l * 0.45


def grade(f, mode):
    """fire on monochrome.  f float [0,1] RGB."""
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    if mode in ('mono', 'card'):
        l2 = scurve(lum)
        return np.stack([l2 * 0.97, l2 * 0.995, l2 * 1.03], 2)
    if mode == 'neg':
        l2 = 1 - scurve(lum)
        return np.stack([l2 * 0.97, l2, l2 * 1.03], 2)
    if mode == 'gild':      # money: monochrome, but its highlights glow like embers / molten gold (never clipped white)
        l2 = scurve(lum)
        mono = np.stack([l2 * 0.96, l2 * 0.99, l2 * 1.03], 2)
        hi = np.clip((l2 - 0.58) / 0.40, 0, 1) ** 1.5
        gold = blackbody(0.34 + 0.40 * hi) * (0.62 + 0.45 * l2[..., None])
        return mono * (1 - 0.8 * hi[..., None]) + gold * 0.95 * hi[..., None]
    if mode == 'hot':       # colour fire footage: keep it, soft shoulder instead of a hard clip
        g = (1 - np.exp(-2.4 * f)) / (1 - math.exp(-2.4))
        return g * 0.97
    if mode == 'hotbw':     # b/w fire / molten metal: luminance -> incandescence (smooth, unbanded)
        l = cv2.GaussianBlur(lum, (0, 0), 1.2)
        x = np.clip((l - 0.08) / 0.85, 0, 1)
        x = (1 - np.exp(-2.0 * x)) / (1 - math.exp(-2.0))
        return blackbody(x * 0.92) * 0.95 + (l[..., None] * 0.12)
    return f


def castgrade(rgb, under=0.6, keep=False, keepred=False):
    """cast frames -> monochrome; only fire-coloured pixels (flame, gold, boiled skin, cherry can) keep colour;
    the green ticker in the lenses becomes ember numbers.  under = hard underlight from the burner below."""
    f = rgb.astype(np.float32) / 255.0 if rgb.dtype == np.uint8 else rgb
    if keep:
        return f
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx = f.max(2); mn = f.min(2); sat = (mx - mn) / (mx + 1e-4)
    fire = np.clip((r - b - 0.25) * 3, 0, 1) * np.clip((sat - 0.45) * 4, 0, 1) * np.clip((mx - 0.5) * 4, 0, 1)
    grn = np.clip((g - r - 0.12) * 4, 0, 1) * np.clip((g - b) * 4, 0, 1)
    mono = np.stack([lum * 0.97, lum, lum * 1.04], 2)
    lift = (1 - under * 0.75) + under * 0.95 * VY ** 1.6          # dark above, lit from below
    warm = 1 + under * np.array([0.35, 0.10, -0.12], np.float32) * VY ** 2.5
    mono = mono * lift * warm
    out = mono * (1 - fire[..., None]) + f * 1.15 * fire[..., None]
    out = out * (1 - grn[..., None]) + blackbody(np.clip(lum * 1.7, 0, 1)) * 1.3 * grn[..., None]
    if keepred:   # the cherry can: the one colour accent that is not fire -- saturated cherry red
        red = np.clip((r - np.maximum(g, b) - 0.06) * 5, 0, 1) * np.clip((sat - 0.58) * 5, 0, 1)
        cherry = np.stack([0.35 + 0.95 * lum, 0.02 + 0.10 * lum, 0.06 + 0.16 * lum], 2) * (0.75 + 0.5 * VY ** 1.5)
        out = out * (1 - red[..., None]) + cherry * red[..., None]
    return out


def sharpen(f, k=0.55, s=1.4):
    return f + k * (f - cv2.GaussianBlur(f, (0, 0), s))


def camera(img, t_in, dur, seed, punch, push=0.06, border=cv2.BORDER_REFLECT):
    u = t_in / max(dur, 1e-3)
    r = np.random.default_rng(seed)
    dx, dy = r.uniform(-1, 1, 2) * 16
    s = 1.03 + push * u + punch
    M = np.float32([[s, 0, (1 - s) * W / 2 + dx * u], [0, s, (1 - s) * H / 2 + dy * u]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)


# ============================================================== the hotplate (procedural, sharp at any scale)
_PLATE = {}


def plate_img(t, ht, zoom=1.0, cx=0.5, cy=0.5):
    """black iron plate with a spiral coil seen from above; the coil glows by ht (0..1)."""
    key = 'tex'
    if key not in _PLATE:
        n = cv2.resize(fbm(77, 5, 6), (W, H))
        _PLATE[key] = n
    tex = _PLATE[key]
    s = zoom
    # spiral in plate units (radius in px at zoom 1), squashed for the camera angle
    th = np.linspace(0.6, 5.2 * 2 * np.pi, 2400)
    r = (36 + 322 * (th - th[0]) / (th[-1] - th[0])) * s
    px = W * cx + r * np.cos(th + 0.15 * t); py = H * cy + r * np.sin(th + 0.15 * t) * 0.86
    wdt = max(2, int(15 * s))
    m = np.zeros((H, W), np.uint8)
    cv2.polylines(m, [np.stack([px, py], 1).astype(np.int32)], False, 255, wdt, cv2.LINE_AA)
    m = m.astype(np.float32) / 255
    core = cv2.GaussianBlur(m, (0, 0), max(1.0, wdt * 0.18))
    # iron: dark, rough, lit from the coil
    iron = 0.035 + 0.05 * tex
    img = np.stack([iron * 1.02, iron * 0.98, iron * 0.95], 2)
    # cold coil: grey steel with a highlight edge
    steel = 0.22 + 0.12 * tex
    img = img * (1 - m[..., None]) + np.stack([steel, steel, steel * 1.03], 2) * m[..., None] * (1 - ht)
    # heat: incandescence along the coil, uneven, flickering
    var = cv2.resize(fbm(91, 3, 5), (W, H))
    hh = np.clip(ht * (0.75 + 0.35 * var + 0.06 * math.sin(t * 17)), 0, 1.1)
    img = img + blackbody(hh * core) * (core * (0.2 + 1.4 * ht))[..., None]
    halo = cv2.GaussianBlur(core, (0, 0), 18 * s) * ht
    img = img + blackbody(np.full((H, W), 0.5, np.float32)) * (halo * 1.8 * ht)[..., None]
    if ht > 0.05:   # heat shimmer
        ph = t * 5
        mx = GX + 2.0 * ht * np.sin(GY * 0.03 + ph)
        my = GY + 1.4 * ht * np.sin(GX * 0.022 + ph * 0.7)
        img = cv2.remap(img.astype(np.float32), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR,
                        borderMode=cv2.BORDER_REFLECT)
    return img.astype(np.float32)


# ============================================================== text prints (lyric of record only)
FONT = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
FONTS = {
    'serif':  ('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 150, 40),
    'type':   ('/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf', 92, 22),
    'huge':   ('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', 255, -10),
    'italic': ('/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf', 118, 18),
    'stencil': ('/usr/share/fonts/opentype/inter/Inter-Black.otf', 168, 30),
    'plaque': ('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 30, 6),
    'ember':  ('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 96, 16),
}
PAPERS = {'serif': (0.80, 0.985, 0.95), 'type': (0.74, 0.96, 0.86), 'huge': (0.86, 0.99, 0.97),
          'italic': (0.78, 0.97, 0.90), 'stencil': (0.62, 0.99, 1.0)}
_TXT = {}


def text_mask(lines, st='serif', size=None, w=W, h=H, pos=(0.5, 0.5), lead=None):
    """the letters as a float mask (cached)"""
    key = ('m', tuple(lines), st, size, w, h, pos, lead)
    if key not in _TXT:
        fp, sz, ld = FONTS[st]
        sz = size or sz; ld = ld if lead is None else lead
        im = Image.new('L', (w, h), 0)
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(fp, sz)
        hs = [d.textbbox((0, 0), l, font=f) for l in lines]
        tot = sum(bb[3] - bb[1] for bb in hs) + ld * (len(lines) - 1)
        y = int(h * pos[1] - tot / 2)
        for l, bb in zip(lines, hs):
            tw = bb[2] - bb[0]
            d.text((int(w * pos[0] - tw / 2) - bb[0], y - bb[1]), l, font=f, fill=255)
            y += bb[3] - bb[1] + ld
        _TXT[key] = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 0.7)
    return _TXT[key]


def text_img(lines, st='serif', size=None):
    """a printed card: black capitals on paper (the ink burns first).  st varies the type per repetition."""
    key = (tuple(lines), st, size)
    if key not in _TXT:
        a = text_mask(lines, st, size)
        pv, gk, bk = PAPERS.get(st, PAPERS['serif'])
        paper = pv + 0.09 * cv2.resize(fbm(55 + len(st), 5, 8), (W, H))
        if st == 'type':      # typed on a yellowed index card: faint ruled lines, a little ink spread
            paper = paper - 0.05 * (np.abs(((GY + 18) % 64) - 32) < 1.2)
            a = np.clip(cv2.GaussianBlur(a, (0, 0), 1.1) * 1.25, 0, 1)
        if st == 'stencil':   # newsprint grey
            paper = paper + 0.03 * (np.random.default_rng(3).random((H, W)) - 0.5)
        img = paper * (1 - a) + 0.06 * a
        _TXT[key] = np.stack([img, img * gk, img * bk], 2).astype(np.float32)
    return _TXT[key]


def brand_apply(img, br, t):
    """the lyric scorched INTO a print, letter by letter, left to right (a branding iron)"""
    m = text_mask(br['lines'], br.get('st', 'stencil'), br.get('size'), pos=br.get('pos', (0.5, 0.5)))
    u = (t - br['t0']) / br.get('dur', 0.6)
    if u <= 0:
        return img
    if not hasattr(brand_apply, 'cols'):
        brand_apply.cols = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    xs = np.nonzero(m.max(0) > 0.1)[0]
    x0, x1 = (xs[0] / W, xs[-1] / W) if len(xs) else (0, 1)
    xn = (brand_apply.cols - x0) / max(1e-3, x1 - x0)
    front = 1.15 * min(1.0, u)
    rev = np.clip((front - xn) / 0.04, 0, 1)
    fresh = np.exp(-np.clip(front - xn, 0, None) / 0.10) * rev            # just-branded letters glow
    mm = m * rev
    halo = cv2.GaussianBlur(m, (0, 0), 6) * rev
    out = img * (1 - 0.35 * halo[..., None]) + np.array([0.30, 0.15, 0.05], np.float32) * (0.35 * halo * (1 - m))[..., None]
    out = out * (1 - mm[..., None]) + 0.03 * mm[..., None]
    glow = m * fresh + 0.25 * cv2.GaussianBlur(m * fresh, (0, 0), 3)
    edge = np.clip(cv2.GaussianBlur(m, (0, 0), 1.6) - m * 0.7, 0, 1) * rev * (0.45 + 0.55 * math.exp(-max(0.0, u - 1) * 1.5))
    return out + blackbody(np.clip(0.55 + 0.4 * glow, 0, 1)) * (glow * 1.4 + edge * 0.9)[..., None]


def ember_text(img, ly, t):
    """lyric-of-record typography in the fire: letters smoulder in, glow, and burn away at t1"""
    m = text_mask(ly['lines'], ly.get('st', 'ember'), ly.get('size'), pos=ly.get('pos', (0.5, 0.82)))
    a_in = ease((t - ly['t0']) / 0.25)
    a_out = 1 - ease((t - (ly['t1'] - 0.3)) / 0.3)
    k = a_in * a_out
    if k <= 0:
        return img
    n = HF(77, 1)
    flick = 0.85 + 0.15 * math.sin(t * 23) + 0.2 * (n - 0.5)
    dark = cv2.GaussianBlur(m, (0, 0), 9)
    out = img * (1 - 0.55 * k * dark[..., None])
    core = m * k
    out = out * (1 - core[..., None]) + core[..., None] * blackbody(np.clip(0.62 + 0.25 * n, 0, 1))[...] * flick[..., None]
    glow = cv2.GaussianBlur(m, (0, 0), 4) * k
    return out + blackbody(np.full((H, W), 0.5, np.float32)) * (glow * 0.6)[..., None]


# ============================================================== the cast (drawn; imported live from cast/cast.py)
_BG = {}


def dark_bg(seed=1, lift=0.05):
    if (seed, lift) not in _BG:
        n = cv2.resize(fbm(300 + seed, 4, 4), (W, H))
        v = lift * (0.6 + 0.8 * n)
        _BG[seed, lift] = np.stack([v, v, v * 1.05], 2).astype(np.float32)
    return _BG[seed, lift]


def lerp_box(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(4))


def draw(parts, style, box, t, margin=0.0, bg=None, anchor=(0.5, 0.5), opts=None, pal=None):
    cv = C.Canvas(W, H, bg=bg if bg is not None else dark_bg())
    C.render(cv, parts, style, C.fit(box, W, H, margin, anchor), t=t, opts=opts, pal=pal)
    C.finish(cv, style)
    return cv.array()


def cast_rgba(parts, style, box, t, w=W, h=H, margin=0.0, anchor=(0.5, 0.5)):
    """a cast element on its own: (premultiplied rgb, alpha) for compositing over anything"""
    cv = C.Canvas(w, h, bg=np.zeros((h, w, 3), np.float32))
    C.render(cv, parts, style, C.fit(box, w, h, margin, anchor), t=t)
    return np.clip(cv.rgb, 0, None), np.clip(cv.alpha, 0, 1)


def sinister(f, lens=None, roll=0.0, top=0.25, k=1.0, glint=0.0, warm=1.0):
    """the director's note: hard underlight from the coil below, the top of the head in black, the opaque
    lenses the only light up there.  f: float rgb [0,1] of the drawn bust; lens: mask of the lenses."""
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    lum = np.clip((lum - 0.04) / 0.9, 0, 1) ** 1.15
    lift = np.clip((VY[..., 0] - top) / (1 - top), 0, 1) ** 1.9 * 1.45
    key = lum * (0.035 + lift * k)
    out = np.stack([key, key, key], 2) * (1 + warm * np.array([0.55, 0.10, -0.30], np.float32) * VY ** 1.2)
    # the rim: a thin hot edge where the coil light grazes the jaw and the cheek
    edge = np.clip(lum - cv2.GaussianBlur(lum, (0, 0), 3), 0, 1) * np.clip(VY[..., 0] * 1.6 - 0.4, 0, 1)
    out = out + blackbody(np.full((H, W), 0.45, np.float32)) * (edge * 1.6)[..., None]
    if lens is not None:
        em = f * lens[..., None]
        grn = np.clip((em[..., 1] - em[..., 0] - 0.08) * 6, 0, 1)[..., None]     # the green ticker -> ember numbers
        em = em * (1 - grn) + blackbody(np.clip(em.max(2) * 1.05, 0, 1)) * 1.1 * grn
        hot = (em.max(2) > 0.55).astype(np.float32) * lens
        out = out * (1 - lens[..., None]) + em * 1.15 * lens[..., None]
        out = out + cv2.GaussianBlur(em, (0, 0), 9) * 0.6
        if glint > 0:   # a white streak sliding across the glass
            out = out + glint * cv2.GaussianBlur(hot, (0, 0), 14)[..., None] * 1.6 + glint * lens[..., None] * 0.8
    if roll:
        M = cv2.getRotationMatrix2D((W / 2, H / 2), roll, 1.0 + abs(roll) * 0.012)
        out = cv2.warpAffine(out.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out


def oracle_sinister(t, expr, box, lens_kind=None, roll=0.0, glint=0.0, flare=0.0, k=1.0, **over):
    """the bust, from below, underlit; lens_kind forces opaque lenses ('ticker' | 'gold' | 'white')"""
    kw = dict(over)
    if lens_kind: kw['lens'] = lens_kind
    kw.setdefault('low', 1.0)
    if flare: kw['flare'] = flare
    im = draw(C.oracle(t, expr, **kw), 'cutout', box, t, bg=np.zeros((H, W, 3), np.float32))
    kw2 = dict(kw); kw2['lens'] = None; kw2.pop('flare', None); kw2['eyes'] = 'closed'
    im2 = draw(C.oracle(t, expr, **kw2), 'cutout', box, t, bg=np.zeros((H, W, 3), np.float32))
    f = im.astype(np.float32) / 255; f2 = im2.astype(np.float32) / 255
    d = np.abs(f - f2).max(2)
    lens = (d > 0.10).astype(np.float32) * (VY[..., 0] < 0.75)
    lens = cv2.GaussianBlur(cv2.morphologyEx(lens, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), (0, 0), 1.2)
    out = sinister(f, lens, roll=roll, glint=glint, k=k)
    bg = ember_bg(t, 0.55) * np.clip(VY * 1.4 - 0.35, 0, 1)        # the coil's glow, low in the frame
    a = np.clip(cv2.GaussianBlur((f.max(2) > 0.03).astype(np.float32), (0, 0), 1.0), 0, 1)[..., None]
    return out * a + bg * (1 - a)


def ember_bg(t, k=1.0):
    """firelight behind a silhouette: a blackbody glow field, flickering"""
    n = dark_bg(7, 1.0)[..., 0]
    r = np.sqrt(((GX - W * 0.55) / W) ** 2 + ((GY - H * 0.62) / H) ** 2)
    v = np.clip(1.05 - 1.5 * r + 0.15 * (n - 0.5) + 0.04 * math.sin(t * 13), 0, 1) * k
    return (blackbody(v * 0.75) * 0.9).astype(np.float32)


def glint_at(t, times, tau=0.22):
    g = 0.0
    for tg in times:
        if t >= tg: g = max(g, math.exp(-(t - tg) / tau))
    return g


def cast_frame(name, kw, t_in, d, t):
    u = float(np.clip(t_in / max(d, 1e-3), 0, 1))
    if name == 'knob':
        tk = kw['k0'] + (kw['k1'] - kw['k0']) * ease((t_in - kw.get('td', 0.25)) / 0.35)
        im = draw(C.oracle_burner(t, turn=float(tk), heat=heat(t)), 'cutout', kw['box'], t)
        return castgrade(im, under=1.0)
    if name == 'burner':
        tk = kw['k0'] + (kw['k1'] - kw['k0']) * ease((t_in - 0.5) / 0.4)
        box = lerp_box(kw['box0'], kw['box1'], ease(u))
        im = draw(C.oracle_burner(t, turn=float(tk), heat=kw.get('fh', heat(t))), 'cutout', box, t)
        return castgrade(im, under=0.9)
    if name == 'frog':   # the heat ramp reads in the skin: pale gold -> orange -> boiled red (fh pins the step)
        z = kw['z0'] + (kw['z1'] - kw['z0']) * u
        box = lerp_box(C.FROG_BOX, (260, 230, 740, 660), z)
        im = draw(C.frog(t, heat=kw.get('fh', heat(t))), 'cutout', box, t)
        return castgrade(im, under=0.7)
    if name == 'frogshadow':   # his vast shadow slides over the boiling pot; the lenses stay lit, and flare
        z = kw['z0'] + (kw['z1'] - kw['z0']) * u
        box = lerp_box(C.FROG_BOX, (260, 230, 740, 660), z)
        im = castgrade(draw(C.frog(t, heat=1.0), 'cutout', box, t), under=0.7)
        bx = lerp_box((60, 520, 640, 1250), (250, 300, 750, 860), ease(min(1.0, u * 1.6)))
        al, lens = oracle_alpha_lens(t, bx)
        shd = cv2.GaussianBlur(al * (1 - lens), (0, 0), 7)
        gl = glint_at(t, kw.get('glint', ()), 0.25)
        im = im * (1 - 0.9 * shd[..., None])
        lit = cv2.GaussianBlur(lens, (0, 0), 3)
        return im * (1 - lit[..., None] * 0.5) + blackbody(np.full((H, W), 0.62 + 0.35 * gl, np.float32)) * (lit * (0.6 + 1.8 * gl))[..., None] \
            + cv2.GaussianBlur(lit, (0, 0), 24)[..., None] * gl * np.array([1.4, 1.0, 0.7], np.float32)
    if name == 'lid':
        box = lerp_box(C.STROKE_BOX, (140, 140, 1100, 900), u)
        im = draw(C.oracle_stroke_lid(t, heat=heat(t)), 'cutout', box, t)
        return castgrade(im, under=0.8)
    if name == 'glare':   # the midpoint: from below into the lenses; ticker in the glass; white flare on 40.82
        box = lerp_box((170, 260, 830, 1150), (250, 290, 750, 590), ease(u) ** 0.8)
        fl = glint_at(t, (40.82,), 0.18) + 0.6 * glint_at(t, (41.08,), 0.12)
        if t < 40.25:
            return oracle_sinister(t, 'watch', box, 'gold', roll=-5 + 3 * u, glint=0.35 * glint_at(t, (39.78,), 0.3))
        if t < 40.82:
            return oracle_sinister(t, 'oracle', box, 'ticker', roll=-2 + 3 * u)
        return oracle_sinister(t, 'oracle', box, 'white', roll=1 + 2 * u, glint=min(1.2, fl))
    if name == 'face':
        box = lerp_box(kw['box0'], kw['box1'], ease(u))
        gl = glint_at(t, kw.get('glint', ()), kw.get('tau', 0.22))
        return oracle_sinister(t, kw['expr'], box, kw.get('lens'), roll=kw.get('roll', 0.0) + kw.get('droll', 0.0) * u, glint=gl,
                               **kw.get('over', {}))
    if name == 'portrait':   # "I saw my frame get refined": his portrait in a gilt frame; the frame refines, the world burns
        return portrait(t_in, d, t)
    if name == 'shadow':
        g = kw.get('g0', 0) + (kw.get('g1', 1) - kw.get('g0', 0)) * ease(u)
        gl = glint_at(t, kw.get('glint', ()), 0.25)
        cv = C.Canvas(W, H, bg=np.full((H, W, 3), 0.55, np.float32))
        C.render_shadow_wall(cv, t, C.fit(C.SHADOW_BOX, W, H, 0.0), grow=g, workers=kw.get('workers', 6), glint=gl)
        return castgrade(cv.array(), under=0.7)
    if name == 'desk':
        pose = kw.get('pose', 'paper')
        im = draw(C.oracle_desk(t, pose, sip=(ease(u) if pose == 'coke' else None)), 'silhouette', C.DESK_BOX, t,
                  bg=ember_bg(t, 1.0 if t < 76 else heat(t) * 1.2 + 0.15))
        f = im.astype(np.float32) / 255
        lum = f.mean(2, keepdims=True)
        return f * 0.8 + blackbody(lum[..., 0] * 0.9) * 0.3
    if name == 'palm':
        im = draw(C.coins_to_palm(t, k=0.15 + 0.85 * u, close=max(0.0, u - 0.8) * 3), 'cutout', C.PALM_BOX, t)
        return castgrade(im, under=0.8)
    if name == 'can':   # long fingers wrapped round the can, lifting it to an unseen mouth; the can the one cherry red
        lift = kw['lift0'] + (kw['lift1'] - kw['lift0']) * ease(u)
        im = draw(C.oracle_hand_can(t, lift=lift), 'cutout', C.HAND_BOX, t, bg=dark_bg(3, 0.03))
        return castgrade(im, under=1.0, keepred=True)
    if name == 'paper':
        return paper_fold(t_in, d, t, kw)
    if name == 'cantap':
        return can_tap(t_in, d, t, kw)
    if name == 'chair':   # the empty throne, still rocking, against the fire
        im = draw(C.empty_chair(t + 0.6), 'silhouette', lerp_box(C.CHAIR_BOX, (200, 160, 920, 900), u), t, margin=0.04,
                  bg=ember_bg(t, 1.1))
        return im.astype(np.float32) / 255
    if name == 'sink':
        box = lerp_box(C.SINK_BOX, (300, 230, 700, 630), ease(u) * 0.7)
        im = draw(C.sink(t * 1.6, level=1.0 - 0.6 * u, things=('coin', 'frog', 'house', 'coin')), 'cutout', box, t)
        return castgrade(im, under=0.4)
    raise KeyError(name)


def oracle_alpha_lens(t, box, expr='watch'):
    """the bust's coverage and its (opaque, white) lenses -- for shadows in which only the glasses stay lit"""
    _, al = cast_rgba(C.oracle(t, expr, lens='white', low=0.8, breathe=False), 'cutout', box, t)
    im = draw(C.oracle(t, expr, lens='white', low=0.8, breathe=False), 'cutout', box, t, bg=np.zeros((H, W, 3), np.float32))
    im2 = draw(C.oracle(t, expr, lens=None, eyes='closed', low=0.8, breathe=False), 'cutout', box, t, bg=np.zeros((H, W, 3), np.float32))
    lens = (np.abs(im.astype(np.float32) - im2.astype(np.float32)).max(2) > 25).astype(np.float32)
    lens = cv2.morphologyEx(lens, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    return al, lens


def portrait(t_in, d, t):
    """the gilt frame: his portrait from below, underlit, lenses opaque; a brass plaque engraves the line"""
    u = t_in / d
    bk = clip('wild')
    f = bk[min(int((1.0 + t_in) * FPS), len(bk) - 1)].astype(np.float32) / 255
    f = grade(cv2.resize(cv2.GaussianBlur(f, (0, 0), 1.0), (W, H), interpolation=cv2.INTER_CUBIC), 'hot') * (0.45 + 0.3 * u)
    x0, y0, x1, y1 = 470, 72, 810, 500
    pw, ph = x1 - x0, y1 - y0
    lk = 'white' if t < 31.30 else 'gold'
    gl = glint_at(t, (30.65, 31.95), 0.3)
    face = oracle_sinister(t, 'watch' if t < 31.95 else 'gold', (170, 230, 830, 1130), lk, roll=-4, glint=gl)
    cw = int(H * pw / ph)
    crop = face[:, (W - cw) // 2:(W - cw) // 2 + cw]
    img = f.copy()
    img[y0:y1, x0:x1] = cv2.resize(crop, (pw, ph), interpolation=cv2.INTER_AREA)
    ring = np.zeros((H, W), np.float32)
    for k, (pad, v) in enumerate([(58, 0.55), (44, 0.9), (29, 0.45), (15, 1.0), (5, 0.35)]):
        m = np.zeros((H, W), np.uint8)
        cv2.rectangle(m, (x0 - pad, y0 - pad), (x1 + pad, y1 + pad), 255, -1)
        ring = np.where(m > 0, v, ring)
    inner = np.zeros((H, W), np.uint8); cv2.rectangle(inner, (x0, y0), (x1, y1), 255, -1)
    outer = np.zeros((H, W), np.uint8); cv2.rectangle(outer, (x0 - 58, y0 - 58), (x1 + 58, y1 + 58), 255, -1)
    fm = ((outer > 0) & (inner == 0)).astype(np.float32)
    orn = cv2.resize(fbm(404, 4, 12), (W, H))
    gl2 = 0.35 + 0.65 * ease(u * 1.3)
    gv = np.clip(0.26 + 0.30 * ring * (0.7 + 0.5 * orn) * gl2 + 0.06 * np.sin(t * 9 + GX / 90), 0, 1)
    gold = (blackbody(gv) * 0.55 + np.stack([gv, gv * 0.82, gv * 0.45], 2) * 0.9) * (0.45 + 0.5 * ring[..., None]) * (0.75 + 0.45 * gl2)
    sh = cv2.GaussianBlur(fm, (0, 0), 14)
    img = img * (1 - 0.7 * sh[..., None])
    img = img * (1 - fm[..., None]) + gold * fm[..., None]
    # the brass plaque under the frame: the lyric of record engraves itself, then catches the light
    px0, py0, px1, py1 = 380, 588, 900, 668
    pm = np.zeros((H, W), np.float32); cv2.rectangle(pm, (px0, py0), (px1, py1), 1.0, -1)
    pm = cv2.GaussianBlur(pm, (0, 0), 1.0)
    bv = 0.42 + 0.10 * orn + 0.12 * gl2
    brass = np.stack([bv, bv * 0.78, bv * 0.42], 2) * 1.1
    img = img * (1 - 0.8 * cv2.GaussianBlur(pm, (0, 0), 10)[..., None])
    img = img * (1 - pm[..., None]) + brass * pm[..., None]
    tm = text_mask(('I SAW MY FRAME GET REFINED, ME,',), 'plaque', 34, pos=(0.5, (py0 + py1) / 2 / H))
    rev = np.clip((ease((t - 30.48) / 1.2) * 1.15 - (GX - px0) / (px1 - px0)) / 0.05, 0, 1)
    eng = tm * rev
    img = img * (1 - 0.92 * eng[..., None]) + blackbody(np.full((H, W), 0.55, np.float32)) * (eng * 0.35 * gl)[..., None]
    return img


def desk_bg(t, lamp=(0.62, 0.18)):
    """a dark desk under a single lamp, the coil's glow from below"""
    n = dark_bg(11, 1.0)[..., 0]
    r = np.sqrt(((GX - W * lamp[0]) / W) ** 2 + ((GY - H * lamp[1]) / H) ** 2)
    v = np.clip(0.42 - 0.75 * r, 0, 1) * (0.85 + 0.3 * n)
    wood = np.stack([v * 1.0, v * 0.86, v * 0.70], 2) * 0.55
    return wood + ember_bg(t, 0.35) * np.clip(VY - 0.55, 0, 1) * 1.2


def halftone(img, cell=7):
    """newspaper halftone of a monochrome image (the photo in the paper)"""
    h, w = img.shape[:2]
    lum = img.mean(2)
    small = cv2.resize(lum, (w // cell, h // cell), interpolation=cv2.INTER_AREA)
    up = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
    yy_, xx_ = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx_ % cell) - cell / 2, (yy_ % cell) - cell / 2) / (cell * 0.72)
    dot = np.clip((np.sqrt(1 - np.clip(up, 0, 1)) - d) * 6, 0, 1)
    return 0.84 - 0.78 * dot


_PG = {}


def newspaper_page(t_in, pw=880, ph=600, photo=True):
    """a broadsheet: black rules, illegible grey columns, and a halftone photo of the workers (the archive, moving)"""
    if 'base' not in _PG:
        r = np.random.default_rng(12)
        pg = np.full((ph, pw), 0.80, np.float32) + 0.05 * cv2.resize(fbm(31, 4, 6), (pw, ph))
        cv2.rectangle(pg, (24, 18), (pw - 24, 62), 0.10, -1)                  # masthead bar, no words
        cv2.rectangle(pg, (24, 70), (pw - 24, 74), 0.15, -1)
        for col in range(4):
            cx0 = 24 + col * (pw - 48) // 4 + 6; cx1 = 24 + (col + 1) * (pw - 48) // 4 - 6
            for y in range(90, ph - 20, 11):
                if y < 300: continue
                cv2.rectangle(pg, (cx0, y), (int(cx1 - r.uniform(0, 60) * (r.random() < 0.2)), y + 4), 0.45, -1)
        back = np.full((ph, pw), 0.78, np.float32) + 0.04 * cv2.resize(fbm(32, 4, 6), (pw, ph))
        for y in range(40, ph - 20, 11):   # show-through on the back
            cv2.rectangle(back, (30, y), (pw - 30, y + 4), 0.72, -1)
        _PG['base'] = pg; _PG['back'] = back
    pg = _PG['base'].copy()
    if photo:
        a = arc_frame('gate', 0.4, 1.0, 'mono', t_in)
        ph_w, ph_h = pw - 60, 210
        im = cv2.resize(a, (ph_w, ph_h), interpolation=cv2.INTER_AREA)
        pg[84:84 + ph_h, 30:30 + ph_w] = halftone(im, 5)
    return pg, _PG['back']


def paper_fold(t_in, d, t, kw):
    """he folds the newspaper and the workers vanish: the top half (the workers' photo) folds down over the
    bottom; his long fingers carry the edge."""
    pw, ph = 880, 600
    front, back = newspaper_page(t_in, pw, ph)
    t0, t1 = kw.get('fold', (0.65, 1.35))
    th = math.pi * ease((t_in - t0) / (t1 - t0))
    c = math.cos(th)
    hh = ph // 2
    page = np.zeros((ph, pw), np.float32); al = np.zeros((ph, pw), np.float32)
    page[hh:] = front[hh:]; al[hh:] = 1
    if c > 0.02:
        fh = max(1, int(hh * c))
        flap = cv2.resize(front[:hh], (pw, fh), interpolation=cv2.INTER_AREA) * (0.75 + 0.25 * c)
        page[hh - fh:hh] = flap; al[hh - fh:hh] = 1
        edge_y = hh - fh
    elif c < -0.02:
        fh = max(1, int(hh * -c))
        flap = cv2.resize(back[:hh][::-1], (pw, fh), interpolation=cv2.INTER_AREA) * (0.70 + 0.3 * -c)
        sh = np.linspace(0.55, 1.0, hh)[:, None] if fh < hh else 1.0
        page[hh:] = page[hh:] * (np.clip(1 - 0.5 * (1 + c), 0.5, 1))
        page[hh:hh + fh] = flap; edge_y = hh + fh
    else:
        edge_y = hh
    # place the page on the desk, slightly rotated, lit by the lamp
    out = desk_bg(t)
    fk = ease((t_in - t0) / (t1 - t0 + 0.35))
    zz = 1.22 + 0.45 * fk
    M = cv2.getRotationMatrix2D((pw / 2, ph / 2), -3 + 1.5 * ease(t_in / d), zz)
    M[:, 2] += ((W - pw) / 2, (H - ph) / 2 + 70 - 300 * fk)
    pgw = cv2.warpAffine(page, M, (W, H)); alw = cv2.warpAffine(al, M, (W, H))
    shad = cv2.GaussianBlur(alw, (0, 0), 14); shad = cv2.warpAffine(shad, np.float32([[1, 0, 12], [0, 1, 16]]), (W, H))
    out = out * (1 - 0.7 * shad[..., None])
    lamp = np.clip(1.15 - 0.9 * np.sqrt(((GX - W * 0.62) / W) ** 2 + ((GY - H * 0.2) / H) ** 2), 0.3, 1.1)
    paper = np.stack([pgw, pgw * 0.97, pgw * 0.90], 2) * lamp[..., None]
    out = out * (1 - alw[..., None]) + paper * alw[..., None]
    # his hands carry the folding edge (right hand pinching the corner; left hand flat, holding the bottom)
    ey = H / 2 + 70 - 300 * fk + (edge_y - ph / 2) * zz
    hx = min(W - 40, W / 2 + pw / 2 * zz - 30)
    for parts, box in ((C.place(C.oracle_hand('pinch', t, name='rh'), hx * 1.5, ey * 1.5, 0.95, 0.25 * c), (0, 0, 1920, 1080)),
                       (C.place(C.oracle_hand('flat', t, name='lh'), 330 * 1.5, 640 * 1.5, 0.9, math.pi), (0, 0, 1920, 1080))):
        rgb, a = cast_rgba(parts, 'cutout', box, t)
        g = castgrade(np.clip(rgb * 255, 0, 255).astype(np.uint8), under=0.8)
        out = out * (1 - a[..., None]) + g * a[..., None]
    return out


def can_tap(t_in, d, t, kw):
    """the can set down on the folded paper, sweating; one long finger taps the rim on the beat"""
    out = desk_bg(t, lamp=(0.5, 0.1))
    pw, ph = 880, 600
    _, back = newspaper_page(0, pw, ph, photo=False)
    fold = back[:ph // 2]
    pgw = np.zeros((H, W), np.float32); al = np.zeros((H, W), np.float32)
    M = cv2.getRotationMatrix2D((pw / 2, ph / 4), 8, 1.25); M[:, 2] += (60, 430)
    pgw = cv2.warpAffine(fold, M, (W, H)); al = cv2.warpAffine(np.ones_like(fold), M, (W, H))
    out = out * (1 - al[..., None]) + np.stack([pgw, pgw * 0.97, pgw * 0.9], 2)[..., :] * 0.7 * al[..., None]
    push = 1.0 + 0.10 * ease(t_in / d)
    cx, cy = 900, 640
    rgb, a = cast_rgba(C.cherry_can(cx, cy, 1.75 * push, 0.0, t=t), 'cutout', (0, 0, 1920, 1080), t)
    can = castgrade(np.clip(rgb * 255, 0, 255).astype(np.uint8), under=0.8, keepred=True)
    # sweat: beads that slide down the can
    rr = np.random.default_rng(5)
    beads = np.zeros((H, W), np.float32)
    for k in range(40):
        x = rr.uniform(0.39, 0.55) * W; y0 = rr.uniform(0.25, 0.85) * H
        y = y0 + ((t_in * rr.uniform(10, 50)) % 120)
        cv2.circle(beads, (int(x), int(y)), int(rr.uniform(2, 5)), 1.0, -1)
    beads = cv2.GaussianBlur(beads, (0, 0), 1.0) * a
    can = can + beads[..., None] * 0.45
    out = out * (1 - a[..., None]) + can * a[..., None]
    # the tapping finger: the hand comes in from the top right, the index finger dips on each beat
    tap = sum(math.exp(-((t - tb) / 0.07) ** 2) for tb in kw.get('taps', ()))
    hx, hy = kw.get('wrist', (1250, 90))
    hy += 45 * tap
    parts = C.place(C.oracle_hand('flat', t, name='th'), hx, hy, 1.15, kw.get('rot', -0.93))
    rgb, a = cast_rgba(parts, 'cutout', (0, 0, 1920, 1080), t)
    g = castgrade(np.clip(rgb * 255, 0, 255).astype(np.uint8), under=1.0)
    out = out * (1 - a[..., None]) + g * a[..., None]
    return out


def castgrade_local(rgb, under):
    """castgrade with the underlight computed over the image's own height"""
    f = rgb.astype(np.float32) / 255.0
    h, w = f.shape[:2]
    vy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx = f.max(2); mn = f.min(2); sat = (mx - mn) / (mx + 1e-4)
    fire = np.clip((r - b - 0.25) * 3, 0, 1) * np.clip((sat - 0.45) * 4, 0, 1) * np.clip((mx - 0.5) * 4, 0, 1)
    grn = np.clip((g - r - 0.12) * 4, 0, 1) * np.clip((g - b) * 4, 0, 1)
    mono = np.stack([lum * 0.97, lum, lum * 1.04], 2)
    mono = mono * ((1 - under * 0.75) + under * 0.95 * vy ** 1.6) * (1 + under * np.array([0.35, 0.1, -0.12], np.float32) * vy ** 2.5)
    out = mono * (1 - fire[..., None]) + f * 1.15 * fire[..., None]
    out = out * (1 - grn[..., None]) + blackbody(np.clip(lum * 1.7, 0, 1)) * 1.3 * grn[..., None]
    return out


# ============================================================== evaluate any source at a time
_UPS = {}


_LV = {}


def levels(key):
    """per-clip exposure: 1st / 99.5th luminance percentile over sampled frames (lifts the near-black prints)"""
    if key not in _LV:
        cl = clip(key)
        smp = np.asarray(cl[::max(1, len(cl) // 8)], np.float32).mean(3) / 255
        lo, hi = np.percentile(smp, 1.0), np.percentile(smp, 99.5)
        hi = max(hi, lo + 0.45)
        _LV[key] = (float(lo), float(hi))
    return _LV[key]


def arc_frame(key, cin, sp, g, t_in, seed=0):
    cl = clip(key)
    n = len(cl)
    fi = int((cin + t_in * sp) * FPS)
    if fi >= n:   # ping-pong rather than freeze
        p = fi % max(1, 2 * n - 2); fi = p if p < n else 2 * n - 2 - p
    fr = cl[max(0, fi)].astype(np.float32) / 255
    small = fr.shape[1] < 900
    if small:      # soften the 320x240 macroblocks before the upscale; texture comes back as grain, not as blocks
        fr = cv2.GaussianBlur(fr, (0, 0), 0.75)
    f = cv2.resize(fr, (W, H), interpolation=cv2.INTER_CUBIC)
    if g in ('mono', 'gild'):
        lo, hi = levels(key)
        f = (f - lo) / (hi - lo)
    if small:
        f = sharpen(f, 0.35, 2.2)
        gr = cv2.resize(GRAIN[(fi + 3 * seed) % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        f = f + gr * 0.045 * (0.35 + np.clip(f.mean(2, keepdims=True), 0, 1))
    return grade(np.clip(f, 0, 1), g)


def src_frame(src, t_in, d, t, seed=0):
    kind = src[0]
    if kind == 'arc':
        _, key, cin, sp, g = src
        return arc_frame(key, cin, sp, g, t_in, seed)
    if kind == 'cast':
        return cast_frame(src[1], src[2], t_in, d, t)
    if kind == 'text':
        return text_img(src[1], src[2], src[3]).copy()
    if kind == 'plate':
        o = src[1]
        if o.get('dive'):     # dive into the coil: it whitens as we fall in
            u = ease(t_in / d)
            return plate_img(t, min(1.0, heat(t) + 0.5 * u), zoom=1.0 + 3.2 * u ** 1.6, cy=0.5)
        if o.get('close'):
            ht = heat(t) if not o.get('cool') else heat(t)
            return plate_img(t, ht, zoom=2.3 + 0.5 * (t_in / d), cx=0.5, cy=0.52)
        return plate_img(t, heat(t))
    if kind == 'wall':
        return wall_frame(src[1], t_in, d, t)
    if kind == 'blister':
        return blister_frame(src[1], src[2], t_in, d, t)
    raise KeyError(kind)


LAST_RIM = [None]      # rim of the last wall/blister frame, for the ember and smoke systems


def small_burn(img, A, p, si):
    """burn a small print in place: (rgb, alpha, rim) -- the reel engine at print resolution"""
    h, w = A.shape
    x = A - p
    nw = cv2.resize(HF(si, 1), (w, h))
    rw = 0.008 + 0.02 * nw
    toast = np.clip(1 - x / (0.12 + 0.12 * nw), 0, 1)
    charm = np.clip(-x / (0.02 + 0.04 * nw), 0, 1)
    hole = np.clip((-x - 0.045 - 0.03 * nw) / 0.03, 0, 1)
    rim = np.exp(-(x / rw) ** 2) * (p > -0.05)
    tt = (toast ** 2)[..., None] * 0.7
    out = img * (1 - tt) + img * np.array([0.42, 0.24, 0.10], np.float32) * 1.4 * tt
    out = out * (1 - charm[..., None]) + charm[..., None] * 0.05
    out = out + blackbody(np.clip(0.5 + rim * 0.45, 0, 1)) * (rim * 1.4)[..., None]
    return out, 1 - hole, rim


_WA = {}


def wall_frame(o, t_in, d, t):
    """top-down on the whole hotplate: several prints lie on the coil; the ones in o['ig'] ignite"""
    zoom = o.get('zoom0', 0.75) + (o.get('zoom1', 0.85) - o.get('zoom0', 0.75)) * ease(t_in / d)
    img = plate_img(t, heat(t), zoom=zoom)
    rim_all = np.zeros((H, W), np.float32)
    for k, (src, cx, cy, sc, rot, ig, bd) in enumerate(o['prints']):
        pw_, ph_ = int(W * sc), int(H * sc)
        pr = src_frame(src, t_in, d, t, 60 + k)
        pr = cv2.resize(with_border(pr), (pw_, ph_), interpolation=cv2.INTER_AREA)
        al = np.ones((ph_, pw_), np.float32); rim = np.zeros_like(al)
        if ig is not None and t >= ig - 0.3:
            key = (id(o), k)
            if key not in _WA:
                r = np.random.default_rng(800 + k)
                pnt = r.uniform(0.2, 0.8, 2)
                yy_, xx_ = np.mgrid[0:ph_, 0:pw_].astype(np.float32)
                dd = np.hypot(xx_ / pw_ - pnt[0], (yy_ / ph_ - pnt[1]) * 0.7)
                A = 0.6 * dd / dd.max() + 0.4 * cv2.resize(fbm(820 + k, 4, 4), (pw_, ph_))
                rk = np.empty(A.size, np.float32); rk[np.argsort(A.ravel())] = np.linspace(0, 1, A.size, dtype=np.float32)
                _WA[key] = rk.reshape(A.shape)
            p = -0.25 + 0.2 * ease((t - ig + 0.3) / 0.3) if t < ig else -0.05 + 1.15 * ease((t - ig) / bd) ** 0.8
            pr, al, rim = small_burn(pr, _WA[(id(o), k)], p, 40 + k)
        M = cv2.getRotationMatrix2D((pw_ / 2, ph_ / 2), rot + 0.6 * math.sin(t * 0.7 + k), 1.0)
        M[:, 2] += (W * cx - pw_ / 2, H * cy - ph_ / 2)
        wp = cv2.warpAffine(pr, M, (W, H), flags=cv2.INTER_LINEAR)
        wa = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_LINEAR)
        wr = cv2.warpAffine(rim, M, (W, H), flags=cv2.INTER_LINEAR)
        sh = cv2.warpAffine(cv2.GaussianBlur(wa, (0, 0), 10), np.float32([[1, 0, 10], [0, 1, 14]]), (W, H))
        img = img * (1 - 0.7 * sh[..., None])
        img = img * (1 - wa[..., None]) + wp * wa[..., None]
        rim_all = np.maximum(rim_all, wr)
    LAST_RIM[0] = rim_all
    return img


_BL = {}


def blister_frame(src, o, t_in, d, t):
    """extreme close-up: the emulsion of a print blisters and pops off the coil"""
    base = src_frame(src, t_in, d, t, 77)
    z = o.get('zoom', 1.45) + 0.12 * t_in / d
    cx, cy = o.get('c', (0.5, 0.45))
    M = np.float32([[z, 0, (1 - z) * W * cx], [0, z, (1 - z) * H * cy]])
    base = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    fib = cv2.resize(fbm(901, 5, 30), (W, H))
    base = base * (0.9 + 0.18 * fib[..., None])
    if 'b' not in _BL:
        r = np.random.default_rng(4)
        n = 70
        _BL['b'] = (r.uniform(0, 1, n), r.uniform(0, 1, n), r.uniform(0.02, 0.08, n), r.uniform(0.0, 0.75, n))
        _BL['n'] = 0.55 + 0.9 * fbm(905, 3, 6)
    bx, by, br, bs = _BL['b']
    nz = _BL['n']
    u = t_in / d
    hgt = np.zeros((SH, SW), np.float32); hole = np.zeros((SH, SW), np.float32); char = np.zeros((SH, SW), np.float32)
    for x0, y0, r0, s0 in zip(bx, by, br, bs):
        g = ease((u - s0) / 0.22)
        if g <= 0: continue
        rr = r0 * (0.5 + 0.7 * g)
        dd = ((xx / SW - x0) ** 2 + ((yy / SH - y0) * 0.5625) ** 2) / rr ** 2 * nz
        hgt += g * np.exp(-dd * 1.6)
        pop = ease((u - s0 - 0.25) / 0.2)
        if pop > 0:
            hole = np.maximum(hole, (dd < (0.55 * pop) ** 2).astype(np.float32))
            char = np.maximum(char, np.exp(-np.maximum(dd - (0.55 * pop) ** 2, 0) * 3) * pop)
    hgt = cv2.resize(cv2.GaussianBlur(hgt, (0, 0), 1.0), (W, H), interpolation=cv2.INTER_CUBIC)
    hole = cv2.resize(cv2.GaussianBlur(hole, (0, 0), 0.8), (W, H), interpolation=cv2.INTER_LINEAR)
    char = cv2.resize(char, (W, H), interpolation=cv2.INTER_LINEAR)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=5) / 40; gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=5) / 40
    img = cv2.remap(base.astype(np.float32), (GX - gx * 14).astype(np.float32), (GY - gy * 14).astype(np.float32), cv2.INTER_LINEAR,
                    borderMode=cv2.BORDER_REFLECT)
    shade = np.clip(1 + 1.2 * (-gx * 0.5 - gy * 0.8), 0.3, 1.8)[..., None]
    toast = np.clip(hgt * 0.9, 0, 1)[..., None]
    img = img * shade
    img = img * (1 - 0.6 * toast) + img * np.array([0.55, 0.30, 0.12], np.float32) * 1.3 * 0.6 * toast
    spec = np.clip(-gx * 0.5 - gy * 0.8 - 0.25, 0, 1) ** 2
    img = img + spec[..., None] * 0.6
    img = img * (1 - 0.92 * char[..., None])
    rim = np.clip(char - hole, 0, 1) * np.clip(char * 3, 0, 1) * (char < 0.98)
    img = img + blackbody(np.clip(0.55 + 0.4 * rim, 0, 1)) * (rim * 1.2)[..., None]
    under = plate_img(t, max(heat(t), 0.6), zoom=3.2, cx=0.45, cy=0.5)
    img = img * (1 - hole[..., None]) + under * hole[..., None]
    LAST_RIM[0] = rim
    return img


# ============================================================== burning (from the reel's v4 engine)
_HF = {}


def HF(si, k=0):
    if (si, k) not in _HF:
        _HF[si, k] = cv2.resize(fbm(500 + si * 7 + k, 3, 40 if k == 0 else 10), (W, H), interpolation=cv2.INTER_LINEAR)
    return _HF[si, k]


def spiral_dist(cx, cy, turns=4.5):
    th = np.linspace(0, turns * 2 * np.pi, 1500)
    r = 0.46 * SH * th / th[-1]
    px = cx * SW + r * np.cos(th); py = cy * SH + r * np.sin(th) * 0.92
    m = np.full((SH, SW), 255, np.uint8)
    cv2.polylines(m, [np.stack([px, py], 1).astype(np.int32)], False, 0, 2)
    return cv2.distanceTransform(m, cv2.DIST_L2, 5)


def arrival_map(si, mode, c, img_small):
    cx, cy = c if mode != 'lens' else c[0]
    r = np.random.default_rng(300 + si)
    if mode == 'spiral':
        d = spiral_dist(cx, cy)
    elif mode in ('edge', 'letter'):
        d = np.hypot(xx / SW - cx, (yy / SH - cy) * 0.75)
    elif mode == 'line':     # a straight fuse sweeping across from the side c points at
        d = (xx / SW - 0.5) * (cx - 0.5) + (yy / SH - 0.5) * (cy - 0.5)
        d = -d; d = d - d.min()
    elif mode == 'lens':     # ignites at given points (the lenses), c = ((x, y), (x, y))
        d = np.min([np.hypot(xx / SW - p[0], (yy / SH - p[1]) * 0.6) for p in c], 0)
    else:
        pts = r.uniform(0.15, 0.85, (4, 2))
        d = np.min([np.hypot(xx / SW - p[0], (yy / SH - p[1]) * 0.6) * (1 + 0.6 * k) for k, p in enumerate(pts)], 0)
    d = d / (d.max() + 1e-6)
    n = fbm(100 + si)
    dark = 1 - cv2.GaussianBlur(img_small.mean(2), (0, 0), 3).astype(np.float32)
    if mode == 'letter':     # ink first: the letters burn out of the card before the paper goes
        A = 0.15 * d + 0.20 * n + 0.65 * (1 - dark)
    elif mode == 'line':
        A = 0.80 * d + 0.16 * n + 0.04 * (1 - dark)
    else:
        A = 0.50 * d + 0.32 * n + 0.18 * (1 - dark)
    rk = np.empty(A.size, np.float32); rk[np.argsort(A.ravel())] = np.linspace(0, 1, A.size, dtype=np.float32)
    return rk.reshape(A.shape)


class Embers:
    def __init__(s, seed=7):
        s.r = np.random.default_rng(seed)
        s.p = np.zeros((0, 2), np.float32); s.v = np.zeros((0, 2), np.float32)
        s.life = np.zeros(0, np.float32); s.heat = np.zeros(0, np.float32)

    def spawn(s, mask, n):
        ys, xs = np.nonzero(mask)
        if len(xs) == 0 or n <= 0: return
        r = s.r
        k = r.integers(0, len(xs), n)
        p = np.stack([xs[k] * W / mask.shape[1] + r.random(n) * 4, ys[k] * H / mask.shape[0] + r.random(n) * 4], 1)
        v = np.stack([r.normal(0, 0.8, n), r.normal(-2.2, 1.0, n)], 1)
        s.p = np.vstack([s.p, p.astype(np.float32)]); s.v = np.vstack([s.v, v.astype(np.float32)])
        s.life = np.concatenate([s.life, r.uniform(0.8, 2.6, n).astype(np.float32)])
        s.heat = np.concatenate([s.heat, r.uniform(0.6, 1.0, n).astype(np.float32)])
        if len(s.p) > 4000:
            s.p, s.v, s.life, s.heat = s.p[-4000:], s.v[-4000:], s.life[-4000:], s.heat[-4000:]

    def step(s, t, up=1.0):
        if len(s.p) == 0: return
        ph = s.p[:, 1] * 0.012 + t * 1.3
        s.v[:, 0] += np.sin(ph + s.p[:, 0] * 0.004) * 0.25
        s.v[:, 1] -= 0.10 * up * s.heat
        s.v *= 0.97
        s.p += s.v * 2.0
        s.life -= 1 / FPS; s.heat *= 0.985
        k = (s.life > 0) & (s.p[:, 1] > -20) & (s.p[:, 0] > -20) & (s.p[:, 0] < W + 20) & (s.p[:, 1] < H + 20)
        s.p, s.v, s.life, s.heat = s.p[k], s.v[k], s.life[k], s.heat[k]

    def draw(s, img):
        if len(s.p) == 0: return img
        buf = np.zeros((H, W), np.float32)
        xi = np.clip(s.p[:, 0].astype(int), 0, W - 1); yi = np.clip(s.p[:, 1].astype(int), 0, H - 1)
        np.add.at(buf, (yi, xi), s.heat * np.clip(s.life, 0, 1) * 2.4)
        core = cv2.GaussianBlur(buf, (0, 0), 1.0) * 3
        halo = cv2.GaussianBlur(buf, (0, 0), 5.0) * 12
        return img + blackbody(np.clip(core * 0.8 + 0.35, 0, 1)) * (core + halo)[..., None]


class Smoke:
    def __init__(s):
        s.d = np.zeros((SH, SW), np.float32)
        s.n = [fbm(700 + k, 4, 3) for k in range(2)]

    def step(s, src, t):
        s.d = s.d * 0.955 + src * 0.10
        ox = (s.n[0] - 0.5) * 3.0 * np.sin(t * 0.7) + 0.4
        oy = 1.6 + (s.n[1] - 0.5) * 1.0
        s.d = cv2.remap(s.d, (xx - ox).astype(np.float32), (yy + oy).astype(np.float32), cv2.INTER_LINEAR,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        s.d = cv2.GaussianBlur(s.d, (0, 0), 0.8)

    def draw(s, img):
        d = cv2.resize(np.clip(s.d, 0, 1.2), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
        col = np.array([0.30, 0.29, 0.29], np.float32)
        a = np.clip(d * 0.55, 0, 0.5)
        return img * (1 - a) + col * a


def burn(si, sh, base, under, t, acc, st):
    """lay the burn over base; holes show under.  returns (img, rim) -- rim at full res."""
    a, b = sh['a'], sh['b']; t_in = t - a; d = b - a
    bmax, mode, c = sh['burn']
    if st.get('si') != si:
        small = cv2.resize(np.clip(base, 0, 1), (SW, SH), interpolation=cv2.INTER_AREA)
        A = arrival_map(si, mode, c, small)
        Au = cv2.resize(A, (W, H), interpolation=cv2.INTER_CUBIC) + (HF(si) - 0.5) * 0.03
        gx = cv2.Sobel(Au, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(Au, cv2.CV_32F, 0, 1, ksize=5)
        gm = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
        st.update(si=si, Au=Au, g=(gx / gm, gy / gm))
    Au, gyx = st['Au'], st['g']
    ig = sh.get('ig')
    if ig is not None:   # toast until the ignition time, then burn through
        p = (-0.25 + 0.20 * (t - a) / max(ig - a, 1e-3)) if t < ig else (-0.05 + (bmax + 0.05) * ease((t - ig) / (b - ig)) ** 0.8)
    else:
        p = -0.10 + (bmax + 0.10) * ease(t_in / d) ** 1.2
    p = p + 0.03 * acc
    x = Au - p
    nw = HF(si, 1)
    rw = 0.006 + 0.020 * nw
    hh = np.clip(0.25 + 1.1 * (HF(si + 30, 1) - 0.3) + 0.35 * np.sin(t * 6 + nw * 9), 0, 1.2)
    toast = np.clip(1 - x / (0.12 + 0.12 * nw), 0, 1)
    charm = np.clip(-x / (0.02 + 0.04 * nw), 0, 1)
    hole = np.clip((-x - 0.045 - 0.03 * nw) / 0.03, 0, 1)
    ashf = np.exp(-((-x - 0.045 - 0.03 * nw) / 0.010) ** 2) * (HF(si + 60) > 0.45)
    rim = np.exp(-(x / rw) ** 2) * (p > -0.05) * hh
    lift = np.clip(1 - np.abs(x - 0.01) / 0.05, 0, 1) * (p > -0.05)
    lpx = 9.0 * lift
    mx = GX - gyx[0] * lpx + lift * 2.5 * np.sin(GY * 0.05 + t * 9)
    my = GY - gyx[1] * lpx - lift * 4.0
    img = cv2.remap(base.astype(np.float32), mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR,
                    borderMode=cv2.BORDER_REFLECT)
    img = img * (1 + 0.18 * lift[..., None] * (gyx[1] < 0)[..., None])
    brown = np.array([0.42, 0.24, 0.10], np.float32)
    tt = (toast ** 2)[..., None] * 0.7
    img = img * (1 - tt) + (img * brown * 1.4) * tt
    chartex = 0.03 + 0.05 * HF(si + 90)[..., None]
    img = img * (1 - charm[..., None]) + charm[..., None] * chartex * np.array([1.1, 0.95, 0.85], np.float32)
    img = img * (1 - ashf[..., None] * 0.7) + ashf[..., None] * 0.7 * np.array([0.55, 0.53, 0.5], np.float32)
    shadow = cv2.GaussianBlur(1 - hole, (0, 0), 7)
    shadow = cv2.warpAffine(shadow, np.float32([[1, 0, 7], [0, 1, 10]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    under = under * (1 - 0.6 * shadow[..., None])
    img = img * (1 - hole[..., None]) + under * hole[..., None]
    img = img + blackbody(np.clip(0.5 + rim * 0.45, 0, 1)) * (rim * 1.3)[..., None]
    rimb = cv2.GaussianBlur(rim, (0, 0), 6)
    img = img + blackbody(np.full_like(rimb, 0.55)) * (rimb * 0.35)[..., None]
    return img, rim, p


# ============================================================== frame
GRAIN = [np.random.default_rng(900 + k).normal(0, 1, (H // 2, W // 2)).astype(np.float32) for k in range(8)]
_VIG = []


def finish(img, i, grain=0.020, flick=1.0):
    if not _VIG:
        r = np.sqrt(((GX - W / 2) / (W / 2)) ** 2 + ((GY - H / 2) / (H / 2)) ** 2)
        _VIG.append((1 - 0.40 * np.clip(r - 0.35, 0, 1) ** 1.5).astype(np.float32)[..., None])
    g = cv2.resize(GRAIN[i % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    img = img * _VIG[0] * flick + g * grain
    hot = np.clip(img - 0.78, 0, None)
    img = img + cv2.GaussianBlur(hot, (0, 0), 14) * 0.8
    img = img / (1 + np.clip(img - 1, 0, None))
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def accent(t):
    return sum(math.exp(-(t - a) / 0.12) for a in ACCENTS if 0 <= t - a < 1.0)


def shot_at(t):
    for k in range(len(SHOTS) - 1, -1, -1):
        if SHOTS[k]['a'] <= t + 1e-6:
            return k
    return 0


def under_src(si):
    sh = SHOTS[si]
    if sh['under'] is not None:
        return sh['under'], 0.0
    nx = SHOTS[si + 1] if si + 1 < len(SHOTS) else None
    if nx is None:
        return PL, 0.0
    return nx['src'], nx['a']


def on_plate(img, sh, t, si):
    """lay a print (img, full frame) on the hotplate at sh['scale']: drop-in, slight rotation, shadow, glow."""
    s = sh['scale']; t_in = t - sh['a']
    drop = 1 + 0.10 * math.exp(-t_in / 0.12)
    r = np.random.default_rng(40 + si)
    rot = r.uniform(-4, 4)
    off = r.uniform(-0.03, 0.03, 2) * (W, H)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, s * drop)
    M[:, 2] += off + (t_in * r.uniform(-6, 6), t_in * r.uniform(-4, 4))
    pl = plate_img(t, heat(t))
    warped = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    mask = cv2.warpAffine(np.ones((H, W), np.float32), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    sh_m = cv2.GaussianBlur(mask, (0, 0), 16)
    sh_m = cv2.warpAffine(sh_m, np.float32([[1, 0, 14], [0, 1, 20]]), (W, H))
    pl = pl * (1 - 0.75 * sh_m[..., None])
    # the coil's glow spills over the print's edge
    edge = np.clip(cv2.GaussianBlur(mask, (0, 0), 3) * (1 - cv2.erode(mask, np.ones((25, 25), np.uint8))), 0, 1)
    out = pl * (1 - mask[..., None]) + warped * mask[..., None]
    out = out + blackbody(np.full((H, W), 0.5, np.float32)) * (edge * 0.5 * heat(t))[..., None]
    return out, mask


def with_border(img):
    """a print's paper margin (the plate shows it's an object)"""
    out = np.empty_like(img)
    out[:] = np.array([0.80, 0.79, 0.76], np.float32)
    m = 26
    out[m:H - m, m:W - m] = cv2.resize(img, (W - 2 * m, H - 2 * m), interpolation=cv2.INTER_AREA)
    return out


def burn_curl(sh, base, under, t, acc):
    """the print curls up off the coil from one edge: the rolled paper shows its pale back, its lip burning"""
    a, b = sh['a'], sh['b']
    bmax, _, c = sh['burn']
    u = ease((t - a) / (b - a)) ** 1.1
    dx, dy = c[0] - 0.5, c[1] - 0.5
    nrm = math.hypot(dx, dy) + 1e-6; dx /= nrm; dy /= nrm
    s = ((GX / W - 0.5) * dx + (GY / H - 0.5) * dy * 0.5625)                  # + toward the starting edge
    s = (s - s.min()) / (s.max() - s.min())
    s = 1 - s
    s = s + 0.025 * (HF(9, 1) - 0.5)
    f = -0.05 + (bmax + 0.12) * u
    wr = 0.07
    gone = np.clip((f - s) / 0.006, 0, 1)                                     # rolled away: the next shot shows
    roll = np.clip(1 - np.abs(s - f - wr / 2) / (wr / 2), 0, 1) * (s >= f)     # the cylinder of rolled paper
    cyl = np.sqrt(np.clip(1 - ((s - f - wr / 2) / (wr / 2)) ** 2, 0, 1))
    backc = np.array([0.80, 0.74, 0.62], np.float32) * (0.35 + 0.75 * cyl)[..., None]
    toast = np.clip(1 - (s - f) / 0.18, 0, 1) * (s >= f)
    img = base * (1 - 0.55 * toast[..., None] ** 2) + base * np.array([0.42, 0.24, 0.10], np.float32) * (0.55 * toast ** 2)[..., None]
    shadow = cv2.GaussianBlur(roll, (0, 0), 10)
    und = under * (1 - 0.7 * shadow[..., None])
    img = img * (1 - gone[..., None]) + und * gone[..., None]
    img = img * (1 - roll[..., None]) + backc * roll[..., None]
    lip = np.exp(-((s - f) / 0.006) ** 2) * (f > 0)
    img = img + blackbody(np.clip(0.55 + 0.4 * lip, 0, 1)) * (lip * (1.4 + 0.4 * acc))[..., None]
    return img, lip


class Renderer:
    def __init__(s):
        s.em = Embers(); s.sm = Smoke(); s.st = {}

    def frame(s, i):
        t = i / FPS
        if t >= LAST_AUDIBLE:
            return np.zeros((H, W, 3), np.uint8)
        acc = accent(t)
        for (ft, nf, fsrc) in FLASHES:   # full-strength memory flashes
            j = int(round((t - ft) * FPS))
            if 0 <= j < nf:
                img = src_frame(fsrc, 0.1 + j / FPS, 0.5, t)
                img = camera(img, 0, 1, 70 + j, 0.02)
                if t > 76.0: img = img * (0.4 + 0.6 * heat(t))
                return finish(img * 1.05, i, 0.03)
        si = shot_at(t)
        sh = SHOTS[si]
        a, b = sh['a'], sh['b']; t_in = t - a; d = b - a
        LAST_RIM[0] = None
        base = src_frame(sh['src'], t_in, d, t, si)
        if sh.get('brand'):
            base = brand_apply(base, sh['brand'], t)
        wall_rim = LAST_RIM[0]
        if sh['scale']:
            base = with_border(base)
        elif sh['src'][0] not in ('wall',):
            base = camera(base, t_in, d, si, 0.035 * math.exp(-t_in / 0.15), push=sh.get('push', 0.05))
        rim = None
        mode = sh['burn'][1] if sh['burn'] is not None else None
        if mode is not None:
            us, ua = under_src(si)
            ud = (SHOTS[si + 1]['b'] - SHOTS[si + 1]['a']) if (sh['under'] is None and si + 1 < len(SHOTS)) else d
            if mode in ('flash', 'bleach'):
                k = ease((t - (b - sh['burn'][0])) / sh['burn'][0])
                if k <= 0:
                    img = base
                elif mode == 'flash':     # flash-ignite: the print goes white-hot in a few frames
                    img = base * (1 + 3.5 * k) + blackbody(np.full((H, W), 0.97, np.float32)) * (2.2 * k)
                else:                     # bleach: over-exposes to white light, the next image surfaces through it
                    under = src_frame(us, 0.0, ud, max(t, ua), si + 1)
                    under = with_border(under) if sh['scale'] else camera(under, t_in, d, 50 + si, 0.0, push=0.03)
                    wb = 1 - (1 - np.clip(base, 0, 1)) * (1 - min(1.0, k * 1.6))
                    wb = wb * (1 + 0.3 * k) + blackbody(np.full((H, W), 0.7, np.float32)) * 0.4 * math.sin(math.pi * k)
                    img = wb * (1 - ease((k - 0.45) / 0.55)) + under * ease((k - 0.45) / 0.55)
            else:
                under = src_frame(us, 0.0 if sh['under'] is None else t_in, ud, t if sh['under'] is not None else max(t, ua), si + 1)
                if sh['scale']:
                    under = with_border(under)
                elif us[0] != 'wall':
                    under = camera(under, t_in, d, 50 + si, 0.0, push=0.03)
                if us[0] == 'arc' and us[4] in ('hot', 'hotbw'):
                    under = under * (1.1 + 0.25 * acc)
                if mode == 'curl':
                    img, rim = burn_curl(sh, base, under, t, acc)
                else:
                    img, rim, p = burn(si, sh, base, under, t, acc, s.st)
        else:
            img = base * (1.0 + (0.25 * acc if sh['src'][0] == 'arc' and sh['src'][4] in ('hot', 'hotbw') else 0.06 * acc))
        if rim is None and wall_rim is not None:
            rim = wall_rim
        # the cut after a flash-ignite lands on a white-hot afterglow
        if si > 0 and SHOTS[si - 1]['burn'] is not None and SHOTS[si - 1]['burn'][1] == 'flash' and t_in < min(0.17, 0.25 * d):
            ag = min(0.17, 0.25 * d)
            img = img + blackbody(np.full((H, W), 0.85, np.float32)) * (1.6 * (1 - t_in / ag) ** 2)
        if sh['scale']:
            img, _ = on_plate(img, sh, t, si)
        if rim is not None:
            rims = cv2.resize(rim, (SW, SH)) > 0.5
            if sh['scale']:
                rims = rims & (np.random.default_rng(i).random(rims.shape) < sh['scale'])
            s.em.spawn(rims, int(min(120, rims.sum() * 0.10) * (1 + acc)))
            s.sm.step(cv2.resize(rim, (SW, SH)) * 0.8, t)
        else:
            s.sm.step(np.zeros((SH, SW), np.float32), t)
        if sh['src'][0] == 'plate' and heat(t) > 0.3:
            s.em.spawn(np.random.default_rng(i).random((SH, SW)) > 0.9985, int(8 * heat(t)))
        s.em.step(t)
        img = s.sm.draw(img)
        img = s.em.draw(img)
        for ly in LYR:
            if ly['t0'] <= t < ly['t1']:
                img = ember_text(img, ly, t)
        if t < 0.35:   # out of black
            img = img * (t / 0.35)
        return finish(img, i, 0.022, 1 + 0.04 * acc)


# ============================================================== driver
def render_range(i0, i1, path):
    R = Renderer()
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12',
                          '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(np.ascontiguousarray(R.frame(i)).tobytes())
    p.stdin.close(); p.wait()


def chunks(n):
    """split at shot boundaries into n roughly equal frame ranges"""
    cuts = sorted(set(int(round(s['a'] * FPS)) for s in SHOTS) | {NFR})
    out, start = [], 0
    for k in range(1, n):
        target = NFR * k / n
        c = min(cuts, key=lambda c: abs(c - target))
        if c > start: out.append((start, c)); start = c
    out.append((start, NFR))
    return out


def render(jobs=4):
    from multiprocessing import Process
    for k in PICK: fetch(k)
    tmp = os.path.join(CACHE, 'chunks'); os.makedirs(tmp, exist_ok=True)
    ch = chunks(jobs)
    procs = []
    for k, (i0, i1) in enumerate(ch):
        pr = Process(target=render_range, args=(i0, i1, os.path.join(tmp, f'c{k}.mp4'))); pr.start(); procs.append(pr)
    for pr in procs: pr.join()
    lst = os.path.join(tmp, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{os.path.join(tmp, f'c{k}.mp4')}'\n" for k in range(len(ch))))
    cat = os.path.join(tmp, 'all.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', cat], check=True)

    def frames():   # decode the lossless-ish chunks and hand them to the shared muxer (master unaltered)
        dp = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', cat, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                              stdout=subprocess.PIPE)
        while True:
            buf = dp.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    tmpout = os.path.join(tmp, 'final.mp4')
    harness.write_reel(frames(), tmpout, '07', 0.0, SONG, fps=FPS, w=W, h=H)
    dst = os.path.join(OUT, 'final.mp4')
    shutil.copyfile(tmpout, dst)
    print('wrote', dst, os.path.getsize(dst) / 1e6, 'MB')


def preview(step=12, t0=0.0, t1=SONG):
    d = os.path.join(CACHE, 'preview'); os.makedirs(d, exist_ok=True)
    R = Renderer()
    for i in range(int(t0 * FPS), min(NFR, int(t1 * FPS)), step):
        cv2.imwrite(os.path.join(d, f'{i:05d}.jpg'), R.frame(i)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 85])


def strip(src=None):
    """1 fps contact strip(s) of the finished film, each < ~1.5 MB"""
    src = src or os.path.join(OUT, 'final.mp4')
    tw, th, cols = 256, 144, 10
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-vf', f'fps=1,scale={tw}:{th}', '-f', 'rawvideo',
                          '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, th, tw, 3)
    per = 50
    for part in range(0, len(fr), per):
        sub = fr[part:part + per]
        rows = []
        for r0 in range(0, len(sub), cols):
            row = list(sub[r0:r0 + cols])
            row = [cv2.putText(x.copy(), f'{part + r0 + k}s', (4, 14), 0, 0.42, (0, 255, 255), 1) for k, x in enumerate(row)]
            while len(row) < cols: row.append(np.zeros_like(sub[0]))
            rows.append(np.hstack(row))
        name = 'final-strip.jpg' if part == 0 else f'final-strip-{part // per + 1}.jpg'
        cv2.imwrite(os.path.join(HERE, name), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])


def ledger():
    uses = {}

    def note(src, where):
        if src and src[0] == 'arc':
            uses.setdefault(src[1], []).append(where)
    for k, s in enumerate(SHOTS):
        note(s['src'], f"{s['a']:.2f}-{s['b']:.2f} s (shot {k})")
        if s['burn'] is not None and s['under'] is not None:
            note(s['under'], f"under the burn {s['a']:.2f}-{s['b']:.2f} s")
    for ft, nf, fs in FLASHES:
        note(fs, f'{nf}-frame flash at {ft:.2f} s')
    uses.setdefault('wild', []).append('backdrop behind the gilt frame 30.65-32.65 s')
    uses.setdefault('gate', []).append('halftone photo in the newspaper that folds 55.43-57.70 s')
    for sh in SHOTS:   # prints lying on the hotplate in the wide wall shots, and the blister close-up
        for src in ([sh['src'][1]] if sh['src'][0] == 'blister' else []) + \
                   ([p[0] for p in sh['src'][1]['prints']] if sh['src'][0] == 'wall' else []):
            note(src, f"print on the hotplate (wall/blister) {sh['a']:.2f}-{sh['b']:.2f} s")
    rows = []
    for key in PICK:
        if key not in uses: continue
        m = src_meta(key)
        rows.append(dict(key=key, id=m['id'], url=m['url'], source_page=m['page'], title=m['title'], year=m['year'],
                         resolution=m['res'], file_in_s=m['ss'], file_out_s=round(m['ss'] + m['dur'], 3),
                         film_in_s=m['abs_in'], content=m['note'], where_used=uses[key],
                         rights_status='unchecked', caricature_check='library sweep + final 1 fps strip + repair-pass frame checks: none'))
    json.dump(dict(film='07 The Charitable Trust - FINAL',
                   status='CANDIDATE - rights unchecked for every row; clearance pass required before release',
                   source='movingimagearchive.com clip CDN (r2); library/library.json and 07/reel ledger',
                   drawn_cast='cast/cast.py (imported live): oracle, oracle_burner, oracle_stroke_lid, render_shadow_wall, '
                              'oracle_desk, oracle_hand_can, coins_to_palm, frog, empty_chair, sink',
                   clips=rows), open(os.path.join(HERE, 'source-ledger.json'), 'w'), indent=1)
    print(len(rows), 'clips in ledger')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'render'
    if cmd == 'fetch':
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(6) as ex:
            for k, r in zip(PICK, ex.map(lambda k: (k, fetch(k)), PICK)):
                print(r[0], clip(k).shape, flush=True)
    elif cmd == 'preview':
        step = int(sys.argv[2]) if len(sys.argv) > 2 else 12
        t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
        t1 = float(sys.argv[4]) if len(sys.argv) > 4 else SONG
        preview(step, t0, t1)
    elif cmd == 'render':
        render(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    elif cmd == 'strip':
        strip(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == 'ledger':
        ledger()
