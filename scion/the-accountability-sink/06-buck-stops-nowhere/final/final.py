"""06 THE BUCK STOPS NOWHERE -- FINAL.  Whole song 0 -> 148.004 s, 1280x720, 24 fps, master muxed unaltered.

Medium (FINAL-BRIEF table): office archive palindrome + NOWHERE stamps.  Palette: grey office + stamp red.
  * every archival plate is graded to office grey (photocopy toner, grain); only genuine reds survive
    (selective red), so the Coca-Cola sign, the flame, the tie, the cherry can stay red;
  * money shots flash in STAMP-RED duotone -- the wealth reads as an alarm against the grey work;
  * the buck is a red hot-spot of light that hops desk to desk on measured onsets;
  * the lyric of record is struck as rubber-stamp ink (RELAX. / NOWHERE / WHO? / MAKE IT QUICK / HOURLY WAGE);
  * the Oracle (cast/cast.py, imported, line medium in grey with red underlight) is felt: shadow on the wall,
    the hand on the burner, the desk from behind, the lenses gone opaque -- never a face we can read;
  * the last act runs the film BACKWARDS (cercle vicieux): what fell flies back up, the ink does not.

  python3 final.py            render everything (segments in parallel) -> out/final.mp4
  python3 final.py cuts       print the cut list + hold check
  python3 final.py still T..  write out/still_T.jpg
  python3 final.py seg N      re-render one segment, then concat
"""
import os, sys, json, math, subprocess, functools, hashlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
OUT = os.path.join(HERE, 'out')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'cast'))
import srcs  # noqa: E402
import cast as C  # noqa: E402

W, H, FPS = 1280, 720, 24
DUR = 148.004
NF = int(round(DUR * FPS))
MASTER = os.path.join(ROOT, '.masters', '06.ogg')
END_AUDIBLE = 144.103

# =============================================================== measured audio
def measure():
    p = os.path.join(OUT, 'audio.json')
    if os.path.exists(p): return json.load(open(p))
    import librosa
    y, sr = librosa.load(MASTER, sr=22050, mono=True)
    hop = 512
    oe = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    on = librosa.onset.onset_detect(onset_envelope=oe, sr=sr, hop_length=hop, units='time')
    st = oe[librosa.time_to_frames(on, sr=sr, hop_length=hop)] / oe.max()
    rms = librosa.feature.rms(y=y, hop_length=hop)[0]
    j = dict(onsets=[round(float(a), 3) for a in on], strength=[round(float(s), 3) for s in st],
             rms=[round(float(r), 4) for r in rms / rms.max()], hop_s=hop / sr)
    os.makedirs(OUT, exist_ok=True); json.dump(j, open(p, 'w'))
    return j

AU = measure()
ON = np.array(AU['onsets']); ONS = np.array(AU['strength'])
BEATS = np.array(json.load(open(os.path.join(ROOT, 'src', 'beatgrids.json')))['06']['beat_times'])

def rms_at(t):
    r = AU['rms']; return float(r[min(len(r) - 1, max(0, int(t / AU['hop_s'])))])

def cut_kind(t):
    k = int(np.argmin(np.abs(ON - t)))
    if abs(ON[k] - t) <= 0.03: return f'onset {ON[k]:.2f} ({ONS[k]:.2f})'
    b = int(np.argmin(np.abs(BEATS - t)))
    if abs(BEATS[b] - t) <= 0.03: return f'beat {BEATS[b]:.3f}'
    return 'lyric/section'

ASR = json.load(open(os.path.join(ROOT, 'src', 'asr.json')))['06']
WORDS = [(w[0].lower().strip(',.?!'), w[1]) for s in ASR for w in s['words']]

# =============================================================== palette
INK = np.array([0.70, 0.06, 0.07], np.float32)          # stamp red
G = dict(paper="#c8c8c2", skin="#d6d2cc", skin_shade="#a9a49e", hair="#f2f2ee", suit="#4a4d52", suit_shade="#33363a",
         shirt="#eeeeea", tie="#b3121b", frog="#9aa096", frog_dark="#6c7069", frog_belly="#d0d2c8", frog_warm="#b78a80",
         frog_warm_dark="#8a5a52", frog_hot="#c8141c", frog_hot_dark="#7a0c10", pot="#7d8286", pot_shade="#5a5e62",
         pot_in="#3a3d40", water="#b9bec0", water_deep="#8d9295", flame="#c8141c", flame_core="#ff6040", can="#a8141c",
         can_dark="#5a0a10", lens="#dfe3e3", wall_side="#8f918d", step="#6f716d", wall_dark="#3a3b3d", counter="#b8b8b2",
         counter_dark="#8a8a84", steel="#c4c8ca", steel_dark="#80878a", bag="#a8a49c", bag_dark="#7d7a73", bag_red="#b3121b",
         newsprint="#e2e2dc", wood="#6c6a66", wood_dark="#4a4846", wood_hi="#8e8c88", cushion="#8f1a1a", coin="#9a9890",
         coin_dark="#5e5c58", coin_hi="#d8d6d0", hand="#d0ccc6", hand_shade="#a29e98", sleeve="#3e4045", cherry="#c8141c",
         leaf="#6a6e68", brow="#5a5652", iris="#d0d0c8")

def grade_grey(rgb, lv=(0.0, 1.0), gamma=1.0, keep_red=True):
    """office grey: luminance with toner contrast; genuine reds survive as stamp red."""
    R, Gc, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    L = 0.30 * R + 0.59 * Gc + 0.11 * B
    L = np.clip((L - lv[0]) / max(0.12, lv[1] - lv[0]), 0, 1) ** gamma
    L = L * L * (3 - 2 * L) * 0.35 + L * 0.65                    # toner S-curve
    out = np.stack([L * 0.975, L * 0.985, L * 1.0], -1)
    if keep_red:
        mx = rgb.max(-1); mn = rgb.min(-1)
        sat = (mx - mn) / (mx + 1e-4)
        redness = (R - np.maximum(Gc, B)) / (mx - mn + 1e-4)        # 1 = pure red hue
        w = np.clip((sat - 0.42) / 0.2, 0, 1) * np.clip((redness - 0.55) / 0.3, 0, 1) * np.clip((mx - 0.18) / 0.15, 0, 1)
        if w.max() > 0.01:
            red = INK[None, None, :] * np.clip(0.55 + 0.9 * L, 0, 1.25)[..., None]
            out = out * (1 - w[..., None]) + red * w[..., None]
    return out

_RLUT_X = np.array([0.0, 0.30, 0.62, 1.0], np.float32)
_RLUT = np.array([[0.04, 0.00, 0.01], [0.42, 0.03, 0.04], [0.80, 0.10, 0.10], [1.0, 0.93, 0.86]], np.float32)
def grade_red(rgb, lv=(0.0, 1.0), gamma=1.0):
    """money: stamp-red duotone."""
    L = 0.30 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2]
    L = np.clip((L - lv[0]) / max(0.12, lv[1] - lv[0]), 0, 1) ** gamma
    out = np.empty(L.shape + (3,), np.float32)
    for c in range(3): out[..., c] = np.interp(L, _RLUT_X, _RLUT[:, c])
    return out

# =============================================================== archival decode
@functools.lru_cache(maxsize=10)
def frames_of(k, a, b):
    """decoded frames of clip k between relative times a..b at 24 fps, RGB uint8, black borders cropped."""
    r = srcs.resolve(k); w0, h0, dur = srcs.probe(r['path'])
    sc = min(1.0, 720.0 / h0)
    w, h = int(w0 * sc) // 2 * 2, int(h0 * sc) // 2 * 2
    a = max(0.0, a); b = min(dur, b)
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{a:.3f}', '-i', r['path'], '-t', f'{b - a + 0.1:.3f}',
                          '-vf', f'fps={FPS},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    arr = np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)
    # crop pillar/letterbox (measured on the middle frame)
    m = arr[n // 2].mean(-1)
    cols = np.where(m.mean(0) > 14)[0]; rows = np.where(m.mean(1) > 14)[0]
    if len(cols) > w * 0.5 and len(rows) > h * 0.5:
        x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
        if x0 > w * 0.04 or w - x1 > w * 0.04 or y0 > h * 0.04 or h - y1 > h * 0.04:
            px, py = int((x1 - x0) * 0.02), int((y1 - y0) * 0.02)
            arr = arr[:, y0 + py:y1 - py, x0 + px:x1 - px]
    return np.ascontiguousarray(arr)

def ease(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)

def weave(fi, k=1.0):
    r = np.random.default_rng(1000 + fi); return r.normal(0, 0.7 * k), r.normal(0, 0.9 * k)

# =============================================================== shot list
S = []
def A(src, i, t, sp=1.0, z=(1.0, 1.08), c=(0.5, 0.5), dx=0.0, g='g', **kw):
    """archival shot: clip src from relative time i, speed sp (negative = backwards), starts at master time t."""
    S.append(dict(kind='arch', src=src, i=i, sp=sp, t=t, z=z, c=c, dx=dx, g=g, **kw))
def K(kind, t, **kw):
    S.append(dict(kind=kind, t=t, **kw))

# ---------------- ACT I  INTAKE  (0 - 34.74)  "Relax. This a sink."  the office, the drain, the chart
A('d5b6b1dd', 0.6, 0.000, 0.6, (1.18, 1.32), (.5, .55), g='g', fadein=0.16)            # the basin -- "Relax." (near-silent)
A('aebd6237', 1.0, 2.276, 1.0, (1.00, 1.12), g='g')                                     # the drain swirl
A('f2894ed0', 0.3, 4.389, 1.0, (1.02, 1.12), (.5, .55), dx=.02, lit=[(4.389, .52, .70), (5.224, .30, .80), (6.084, .70, .66)], dim=0.55)
A('14e40f67', 2.0, 6.525, 1.0, (1.04, 1.12), lit=[(6.525, .45, .62), (7.361, .62, .55)], dim=0.6)
K('sink', 8.040)                                                                         # "Relax. This a sink." (drawn, from above)
K('sinkfront', 9.474)                                                                    # "...and that's some ink": red ink down the pipe
K('traces', 10.728)                                                                      # can, bag, newspaper on the desk; a shadow passes
A('a9712ff1', 1.0, 12.560, 1.0, (1.12, 1.02))                                            # keys
A('f5f048cf', 0.2, 13.750, 1.0, (1.14, 1.02))                                            # time stamp
A('e915961c', 0.4, 15.300, 0.8, (1.00, 1.12), g='g')                                     # "Bring the coffin in" -> the crate
A('b6055857', 4.0, 17.410, 0.8, (1.04, 1.14))                                            # "set it by the pew" -> empty rows
A('e3d16032', 2.0, 18.580, 1.0, (1.00, 1.08))                                            # "Nobody say a word" -- silhouette typist
A('01a9ffc5', 9.0, 19.530, 1.0, (1.06, 1.0))                                             # paperwork piles
A('0c08c64c', 0.0, 20.570, 1.0, (1.16, 1.02), (.45, .5))                                 # the stamp comes down
A('01a9ffc5', 12.0, 21.200, 1.2, (1.0, 1.08))                                            # "comes through" (into the bin)
K('chart', 22.060)                                                                       # "There's a chart on the wall..." up to the top box
A('d1a53bd9', 0.4, 24.170, 1.0, (1.12, 1.02))                                            # every box has a name (the typing pool)
K('chart', 24.590)
A('75b266b6', 4.0, 26.280, 1.0, (1.10, 1.02))                                            # every name has a boss (SUPERINTENDENT door)
K('chart', 26.910)
A('139eb689', 0.0, 29.257, 1.0, (1.00, 1.10), g='g')                                     # a man at the window, from behind
A('ce82027e', 12.0, 30.200, -2.6, (1.10, 1.22), (.55, .55))                              # "Nobody signed a thing" -- the signature UN-writes
A('408b1444', 1.0, 32.206, 1.0, (1.04, 1.14))                                            # the empty chair
A('eb89b8cc', 2.0, 33.424, 1.0, (1.10, 1.02))                                            # cuffed hands toy with a slip of money

# ---------------- ACT II  THE PASS  (34.74 - 70.29)  chorus 1 -- grey work vs red money, NOWHERE stamps
A('db558592', 1.5, 34.740, 1.0, (1.00, 1.10), g='r', flash=1)                           # vault door swings (money)
A('8a28a139', 16.0, 36.430, 1.0, (1.02, 1.12), (.5, .55), dx=-.03, lit=[(36.43, .64, .72), (36.87, .40, .80), (37.30, .58, .66)], dim=0.6)
A('e5836bb8', 6.2, 37.710, 1.0, (1.00, 1.12), g='r')                                     # uncut $100 sheets
A('a64ab8d2', 0.3, 38.960, 1.0, (1.06, 1.14))                                            # the buck: bills out of a wallet
A('8d13b8fc', 1.0, 40.870, 1.0, (1.08, 1.0), g='r')                                      # coins pour -- "watch it fall"
A('c33d39ad', 0.0, 41.490, 1.0, (1.04, 1.12))                                            # hands pass a coin and a bill
A('b7c2d9ea', 0.2, 42.770, 1.0, (1.00, 1.12), g='r')                                     # bullion cart -- "pass it along"
A('6bce1199', 5.0, 44.880, 1.0, (1.02, 1.10), (.5, .55), lit=[(44.88, .44, .74), (45.33, .70, .66), (46.14, .30, .70)], dim=0.6)
A('72f206a1', 0.3, 46.560, 1.0, (1.12, 1.0), g='r')                                      # stamped bullion
A('81612e81', 5.0, 47.620, 1.0, (1.24, 1.30), (.60, .5))                                 # "nobody's wrong" -- the empty dais
A('7c8cecb3', 8.7, 49.110, 1.0, (1.02, 1.10))                                            # "Ask the manager, ask the board"
A('45b6dc95', 1.7, 50.810, 1.0, (1.00, 1.10))                                            # suited man into the bank, from behind
A('9af58e95', 2.0, 52.480, 1.0, (1.04, 1.12), g='r')                                     # quotation board
A('165014b7', 0.4, 53.310, 1.0, (1.02, 1.12), g='r')                                     # a clerk chalks prices on the quotation board (640x480)
A('4937833a', 2.4, 54.637, 1.0, (1.00, 1.08))                                            # the back of a head against the window
# "Who approved the form? ..." -- WHO? stamps on every Who
A('33b03161', 0.3, 56.290, 1.0, (1.12, 1.02))                                            # APPROVED stamp
A('14e40f67', 6.0, 57.980, 1.0, (1.02, 1.10))                                            # wrote the policy out
A('bbccfe44', 1.0, 59.650, 1.0, (1.02, 1.10), lit=[(59.65, .40, .70), (60.53, .64, .60)], dim=0.6)   # the norm
A('42a838da', 2.0, 61.140, 1.0, (1.02, 1.12))                                            # "it's fine" -- enthroned on punched cards
A('522fed47', 0.5, 62.620, 1.0, (1.06, 1.16))                                            # signed on the dotted line
A('fd5e545e', 0.2, 64.740, 1.0, (1.12, 1.0))                                             # collected the fee: the cash drawer
A('72581186', 4.6, 66.430, 1.2, (1.00, 1.10), g='r')                                     # whose wealth: palace staircase (HD)
A('e9b6df36', 9.5, 67.480, 1.0, (1.06, 1.0), g='r')                                      # banquet
A('6f4290de', 0.2, 67.900, 1.0, (1.12, 1.0), g='r')                                      # silver dollars
A('5b5fe38d', 0.3, 68.520, 1.0, (1.10, 1.0), g='r')                                      # hand into gold coins
A('7a4f7c1d', 11.5, 69.170, 1.0, (1.00, 1.06), g='r')                                    # a millionaire's island castle

# ---------------- ACT III  THE BOX / THE SHADOW  (70.29 - 95.89)  the reveal: he is everywhere
A('88b6baf2', 1.0, 70.287, 0.8, (1.00, 1.08))                                            # "Ask the person..." rows of bent heads
K('form', 71.490)                                                                        # "...who checked the box" -- the red tick
K('shadow', 73.050, grow=(0.0, 0.45))                                                    # his shadow on the factory wall over the workers
K('shadow', 74.513, grow=(0.45, 0.6), view=(760, 260, 1920, 1080))                         # second angle: low, among the workers, under him
K('shadow', 75.950, grow=(0.6, 0.85), glint_at=(75.95,))                                 # the lenses glint as the chorus lands
K('frog', 76.580, heat=(0.18, 0.30), push=(1.0, 1.10))                                   # the frog in the pot (cool)
A('d2ed8576', 0.5, 77.620, 1.0, (1.02, 1.10))                                            # shift crowd at the gate
A('36819db7', 0.9, 78.670, 1.0, (1.10, 1.18), (.45, .6))                                 # a hand turns the burner up (archive)
A('5a8ed43b', 0.0, 79.950, 1.0, (1.02, 1.10))                                            # time clock punch
A('c511aae4', 5.6, 80.830, 1.0, (1.00, 1.08))                                            # freight across the plains (BNSF)
A('edfe5b00', 1.0, 81.430, 1.0, (1.02, 1.10))                                            # marching batteries (Duracell's category)
K('burner', 82.900, turn=(0.25, 0.45), notch=(83.75,))                                   # HIS hand turns the burner a notch
A('10c52146', 1.0, 84.380, 1.0, (1.00, 1.08))                                            # chocolates packed by hand (See's category)
A('8fc42ff9', 0.3, 85.430, 1.0, (1.10, 1.0))                                             # DRINK Coca-Cola (red survives)
A('b58f0372', 13.9, 86.290, 1.0, (1.04, 1.12), (.45, .5))                               # BURGERS 23c (his breakfast; no meat on screen)
A('b60d2e57', 15.0, 87.590, 1.0, (1.00, 1.08))                                           # Dairy Queen cone in the stars
K('frog', 88.190, heat=(0.45, 0.52), push=(1.12, 1.2))
A('f6433334', 0.5, 88.820, 1.0, (1.02, 1.10))                                            # hands on the line
K('desk', 89.280)                                                                        # "Ask the manager..." him, from behind, the paper
A('0dcb05f1', 12.0, 90.488, 1.0, (1.04, 1.12))                                            # the line keeps moving
A('4c951b23', 1.0, 91.371, 1.0, (1.00, 1.10), g='r')                                     # the vault hatch, a tiny figure (HD)
K('handcan', 93.042)                                                                     # long fingers round the can
A('54555588', 1.5, 94.200, 1.0, (1.00, 1.08))                                            # at the wheel, from behind

# ---------------- ACT IV  A MOMENT OF SILENCE  (95.89 - 109.75)  the midpoint: he looms; then the hourly wage
K('oracle', 95.890, mode='loom', flare_at=(96.90,))                                     # from below, lenses blind white
A('1f856017', 0.2, 97.500, 0.7, (1.00, 1.08))                                            # the empty hall: silence
K('oracle', 98.917, mode='ticker')                                                       # "...greatest investor of our age" -- lenses fill with numbers
A('db558592', 6.0, 100.870, -1.4, (1.10, 1.0), g='r')                                    # the vault door swings shut
# "Make it quick, make it quick"
A('ac2008e0', 27.0, 101.982, 6.0, (1.10, 1.0))                                           # the clock races
A('0c08c64c', 0.0, 102.310, 1.0, (1.18, 1.02), (.45, .5))
A('ac2008e0', 33.0, 102.632, 6.0, (1.14, 1.0))
A('8d1a8969', 0.4, 103.150, 1.0, (1.16, 1.02), (.45, .45))
A('f5f048cf', 0.6, 103.677, 1.0, (1.14, 1.0))
# "The people who made his fortune are still getting paid an hourly wage"
A('c2a64396', 0.0, 104.722, 1.0, (1.00, 1.08))                                           # workers stream out
A('5b5fe38d', 1.6, 105.530, 1.0, (1.12, 1.0), g='r')                                     # "fortune"
A('97e9dfbc', 2.0, 106.160, 1.0, (1.00, 1.08))                                           # rail gang
A('43c87583', 1.0, 106.670, 1.0, (1.10, 1.0), g='r')                                     # counting room
A('0fa14077', 4.0, 107.000, 1.0, (1.00, 1.08))                                           # machines
A('e5836bb8', 12.0, 107.790, 0.8, (1.06, 1.18), g='r')                                   # Franklin
A('5a8ed43b', 1.2, 108.484, 1.0, (1.10, 1.20))                                           # "hourly wage" -- the time clock

# ---------------- ACT V  THE BOIL  (109.92 - 125.60)  final chorus, every onset, everything collides
K('frog', 109.920, heat=(0.66, 0.78), push=(1.0, 1.14))
A('db558592', 9.0, 111.250, 1.0, (1.06, 1.14), g='r')
A('d2ed8576', 3.0, 112.060, 1.0, (1.08, 1.14))
K('shadow', 112.477, grow=(0.7, 1.0), glint_at=(112.92,))
A('91eea98b', 0.5, 113.340, 1.0, (1.06, 1.14), g='r')                                    # molten silver -- "watch it flow"
A('ffa9938b', 1.2, 114.173, 1.0, (1.00, 1.10))                                           # rolling boil
K('burner', 115.240, turn=(0.75, 0.95), notch=(115.43,))
A('c7589243', 25.1, 115.868, 1.0, (1.00, 1.12), g='r')                                   # chest of gold
A('0dcb05f1', 10.0, 116.700, 1.0, (1.00, 1.08))                                          # assembly line
A('b7c2d9ea', 1.5, 117.563, 1.0, (1.06, 1.14), g='r')                                    # "pass it along"
A('c33d39ad', 1.5, 118.190, 1.0, (1.08, 1.16))
K('reach', 119.234, heat=(0.92, 1.0), glint=119.70)                                    # NEW: his shadow reaches over the boiling pot
A('f036a407', 24.0, 120.093, 1.0, (1.00, 1.10), g='r')                                   # the trading floor
K('oracle', 120.930, mode='lenses')                                                      # lenses fill the frame
A('35524093', 1.0, 121.998, 1.0, (1.06, 1.14))                                           # the pan bursts into flame
K('oracle', 122.625, mode='flood', flare_at=(122.625,))                                  # "nobody's wrong" -- white lenses, red flood
K('chair', 124.300)                                                                      # the chair still rocking, nobody in it

# ---------------- ACT VI  THE PALINDROME  (125.60 - 148)  the film runs back to the sink; the ink stays
A('35524093', 2.5, 125.597, -0.9, (1.10, 1.0))                                           # the flame sucks back into the pan
A('8d13b8fc', 7.0, 127.292, -1.0, (1.10, 1.0), g='r')                                    # coins fly back up
A('d2ed8576', 6.6, 128.987, -1.0, (1.12, 1.0))                                           # the workers walk backwards in
A('b7c2d9ea', 4.2, 130.728, -1.0, (1.10, 1.0), g='r')                                    # the cart rolls back
K('frog', 132.400, heat=(1.0, 0.35), push=(1.25, 1.0))                                   # the pot cools: rewind
A('c33d39ad', 4.0, 133.677, -1.0, (1.12, 1.04))                                          # the coin is handed back
A('db558592', 1.6, 134.490, -0.9, (1.10, 1.0), g='r')                                    # the vault swings shut again
A('a64ab8d2', 5.3, 136.139, -1.0, (1.12, 1.02))
K('palm', 137.150)                                                                       # his palm opens; the coins slide back out                                          # the bills go back in the wallet
K('shadow', 138.240, grow=(1.0, 0.0), glint_at=(139.99,), vanish=True)                   # he folds back into the wall; the workers vanish
A('f2894ed0', 9.4, 140.481, -0.8, (1.14, 1.0), (.5, .55), lit=[(140.48, .30, .80), (141.07, .52, .70)], dim=0.6, out_at=143.33)
A('aebd6237', 6.4, 141.490, -1.0, (1.12, 1.0))                                           # the swirl unwinds
A('d5b6b1dd', 4.0, 142.600, -0.8, (1.32, 1.18), (.5, .55), fadeout=(143.33, END_AUDIBLE))   # back to the basin -> black
K('black', END_AUDIBLE)

for k, s in enumerate(S):
    s['t1'] = S[k + 1]['t'] if k + 1 < len(S) else DUR
    s['idx'] = k

def shot_at(T):
    k = 0
    for j, s in enumerate(S):
        if s['t'] <= T + 1e-9: k = j
        else: break
    return S[k]

# =============================================================== stamps (lyric of record as ink)
FONT_P = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
@functools.lru_cache(None)
def stamp_patch(word, seed):
    r = np.random.default_rng(seed)
    font = ImageFont.truetype(FONT_P, 120)
    tw = int(font.getlength(word))
    pw, ph = tw + 90, 210
    im = Image.new('L', (pw, ph), 0); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, pw - 8, ph - 8), 18, outline=255, width=12)
    d.rounded_rectangle((28, 28, pw - 28, ph - 28), 10, outline=255, width=4)
    d.text((45, 32), word, font=font, fill=255)
    a = np.asarray(im, np.float32) / 255
    lf = cv2.resize(r.random((6, 14)).astype(np.float32), (pw, ph), interpolation=cv2.INTER_CUBIC)
    sp = cv2.GaussianBlur(r.random((ph, pw)).astype(np.float32), (0, 0), 1.2)
    a = a * np.clip(0.55 + 0.6 * lf, 0, 1) * (sp > 0.36)
    return cv2.GaussianBlur(a, (0, 0), 0.9)

STRIKES = []   # (t, word, x, y, ang, scale, strength)
def _strikes():
    rr = np.random.default_rng(66)
    POS = [(.26, .24), (.74, .77), (.72, .25), (.27, .76), (.50, .83), (.22, .20), (.78, .80), (.78, .20), (.22, .82), (.50, .15)]
    j = 0
    def add(t, word, x=None, y=None, scl=None, stren=0.95):
        nonlocal j
        if x is None: x, y = POS[j % len(POS)]; x += rr.uniform(-.03, .03); y += rr.uniform(-.03, .03)
        STRIKES.append((t, word, x, y, rr.uniform(-12, 12), scl or rr.uniform(0.58, 0.74), stren)); j += 1
    add(0.16, 'RELAX.', .5, .5, 1.0)
    add(8.04, 'RELAX.', .30, .26, 0.7)
    for w, t in WORDS:
        if w == 'nowhere':
            late = t > 125
            n_late = sum(1 for q in WORDS if q[0] == 'nowhere' and 125 < q[1] < t)
            add(t, 'NOWHERE', stren=0.95 if not late else max(0.14, 0.45 - 0.06 * n_late))
        if w == 'who' and 55 < t < 70:
            add(t, 'WHO?')
    add(101.63, 'MAKE IT QUICK', .5, .30, 0.62)
    add(103.15, 'MAKE IT QUICK', .5, .72, 0.62)
    add(108.57, 'HOURLY WAGE', .5, .80, 0.66)
    STRIKES.sort()
    ded = []
    for q in STRIKES:      # one stamp per sung word: ASR doubles ('nowhere, nowhere' 0.12 s apart) strike once
        if ded and q[1] == ded[-1][1] and q[0] - ded[-1][0] < 0.35: continue
        ded.append(q)
    STRIKES[:] = ded
_strikes()
PILE = 3

def ink_layer(T):
    """one stamp per sung word: it slams, holds ~0.45 s, and is gone within ~1 s; a newer stamp wipes the
    older one at once, so ink never piles up or ghosts (RELAX. on the near-silent cold open holds longer)."""
    a = np.zeros((H, W), np.float32); shake = 0.0
    for idx, (ts, word, x, y, ang, scl, stren) in enumerate(STRIKES):
        if T < ts: continue
        age = T - ts
        hold = 1.85 if (word == 'RELAX.' and ts < 1) else (0.9 if word in ('HOURLY WAGE',) else 0.45)
        if age > hold + 1.0: continue
        k = stren * math.exp(-max(0.0, age - hold) / 0.2)
        nxt = [q[0] for q in STRIKES if ts < q[0] <= T]
        if nxt: k *= math.exp(-(T - nxt[0]) / 0.06)
        if k < 0.02: continue
        p = stamp_patch(word, 100 + idx)
        sc = scl * (1 + 0.22 * math.exp(-age / 0.035))
        M = cv2.getRotationMatrix2D((p.shape[1] / 2, p.shape[0] / 2), ang, sc)
        M[0, 2] += x * W - p.shape[1] / 2; M[1, 2] += y * H - p.shape[0] / 2
        a = np.maximum(a, cv2.warpAffine(p, M, (W, H)) * k)
        shake = max(shake, 12 * stren * math.exp(-age / 0.09))
    return a, shake

# =============================================================== render helpers
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1 - 0.38 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3, 0.4, 1).astype(np.float32)
_rng = np.random.default_rng(6)
GRAIN = [cv2.GaussianBlur(_rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.75) for _ in range(12)]
FIBRE = (1 + 0.035 * cv2.GaussianBlur(_rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 3.0)
         + 0.02 * cv2.resize(_rng.normal(0, 1, (36, 64)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)).astype(np.float32)

def spot_mask(p, rad):
    d2 = ((xx - p[0] * W) ** 2 + ((yy - p[1] * H) * 1.25) ** 2) / (rad * rad)
    return np.exp(-d2).astype(np.float32)

def place_img(img, s, T, fi):
    """cover 16:9 from img (h0,w0,3 float), zoom & drift & weave."""
    h0, w0 = img.shape[:2]
    u = (T - s['t']) / max(1e-3, s['t1'] - s['t'])
    z0, z1 = s['z']
    if z0 > z1: zz = z1 + (z0 - z1) * (0.35 * math.exp(-(T - s['t']) / 0.18) + 0.65 * (1 - ease(u)))  # punch-in that relaxes
    else: zz = z0 + (z1 - z0) * ease(u)
    sc = max(W / w0, H / h0) * zz
    cx = s['c'][0] * w0 + s.get('dx', 0) * w0 * (u - 0.5); cy = s['c'][1] * h0
    cx = float(np.clip(cx, W / sc / 2, w0 - W / sc / 2)); cy = float(np.clip(cy, H / sc / 2, h0 - H / sc / 2))
    wx, wy = weave(fi)
    M = np.float32([[sc, 0, W / 2 - sc * cx + wx], [0, sc, H / 2 - sc * cy + wy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def src_window(s):
    a = s['i']; b = s['i'] + s['sp'] * (s['t1'] - s['t'])
    lo, hi = min(a, b) - 0.1, max(a, b) + 0.2
    return lo, hi

def arch_frame(s, T):
    lo, hi = src_window(s)
    fr = frames_of(s['src'], round(lo, 2), round(hi, 2))
    st = s['i'] + s['sp'] * (T - s['t'])
    r = srcs.resolve(s['src'])
    st = min(max(st, r['rel_in']), r['rel_out'] - 1.0 / FPS)          # never leave the vetted window
    k = int(np.clip(round((st - max(0.0, round(lo, 2))) * FPS), 0, len(fr) - 1))
    return fr[k]

@functools.lru_cache(None)
def levels(idx):
    s = S[idx]
    lo, hi = src_window(s)
    fr = frames_of(s['src'], round(lo, 2), round(hi, 2))
    sample = np.concatenate([fr[j][::4, ::4].reshape(-1, 3) for j in np.linspace(0, len(fr) - 1, 5).astype(int)])
    L = (0.30 * sample[:, 0] + 0.59 * sample[:, 1] + 0.11 * sample[:, 2]) / 255.0
    lo_, hi_ = np.percentile(L, (1.0, 99.4))
    return float(lo_), float(hi_)

def render_arch(s, T, fi):
    img = arch_frame(s, T).astype(np.float32) / 255.0
    img = place_img(img, s, T, fi)
    lv = levels(s['idx'])
    if s['g'] == 'r': out = grade_red(img, lv, s.get('gamma', 0.95))
    else: out = grade_grey(img, lv, s.get('gamma', 0.9))
    if s.get('lit'):
        p = spot_at(s['lit'], T)
        rad = 150 * (1 + 0.04 * math.sin(T * 7.0))
        m = spot_mask(p, rad)
        on = 1.0
        if s.get('out_at') and T >= s['out_at']: on = math.exp(-(T - s['out_at']) / 0.25)
        dim = s.get('dim', 0.6)
        light = dim + (1 - dim) * m * on + (1 - dim) * (1 - on)
        out = out * light[..., None]
        glow = (0.55 * m + 0.6 * spot_mask(p, rad * 0.3)) * on
        out = out + glow[..., None] * np.array([0.95, 0.16, 0.12], np.float32)[None, None, :] * (0.6 + 0.6 * out.mean(-1, keepdims=True))
    return out

def spot_at(sp, T):
    p = sp[0][1:]
    for k in range(1, len(sp)):
        if T >= sp[k][0]:
            u = ease((T - sp[k][0]) / 0.14)
            a, b = sp[k - 1][1:], sp[k][1:]
            p = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    return p

# ---------------- cast scenes (cast.py imported; staged sinister)
def lerp_box(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(4))
def push_view(box, k, W=W, H=H, margin=0.06, anchor=(0.5, 0.5)):
    """zoom into box by factor k about its centre."""
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hh = (x1 - x0) / 2 / k, (y1 - y0) / 2 / k
    return C.fit((cx - hw, cy - hh, cx + hw, cy + hh), W, H, margin, anchor)

def canvas(col="#c8c8c2", style='line'):
    return C.Canvas(W, H, bg=C.bg_paper(W, H, style, color=col))

def to_float(cv): return cv.array().astype(np.float32) / 255.0

def underlight(img, k=0.5, col=(0.75, 0.05, 0.05)):
    """hard red underlight from below + crushed top (the Oracle's light)."""
    g = np.clip((yy / H - 0.35) / 0.65, 0, 1)[..., None]
    top = np.clip(1 - yy / H * 1.4, 0, 1)[..., None]
    return img * (1 - 0.55 * k * top) + k * 0.35 * g * np.array(col, np.float32)[None, None, :] * img.mean(-1, keepdims=True) * 2

def cast_scene(s, T, fi):
    t = T; u = (T - s['t']) / max(1e-3, s['t1'] - s['t']); kind = s['kind']
    if kind == 'sink':
        cv = canvas("#bdbdb7")
        ink = ease((T - 10.0) / 0.7)
        pal = dict(G, water=tuple_mix("#b9bec0", "#b3121b", 0.15 + 0.7 * ink), swirl=tuple_mix("#e8eef0", "#e05050", ink))
        C.render(cv, C.sink(t, swirl=0.6 + 0.4 * u, level=1.0 - 0.3 * u, things=("coin", "coin", "frog")), 'line',
                 push_view(C.SINK_BOX, 1.0 + 0.25 * u), t=t, pal=pal)
        return grade_grey(to_float(cv))
    if kind == 'sinkfront':
        cv = canvas("#b4b4ae")
        ink = ease((T - 9.9) / 0.6)
        pal = dict(G, water=tuple_mix("#b9bec0", "#b3121b", 0.2 + 0.75 * ink), water_deep=tuple_mix("#8d9295", "#7a0c10", ink))
        C.render(cv, C.sink_front(t, level=0.55 + 0.2 * u, drip=True, pipe_glass=True, gurgle=1.0), 'line',
                 push_view(C.SINKF_BOX, 1.05 + 0.2 * u), t=t, pal=pal)
        return grade_grey(to_float(cv))
    if kind == 'traces':
        cv = canvas("#b4b4ae")
        parts = C.stack(C.newspaper(560, 640, 640, 420, rot=-0.08, folded=True, seed=3),
                        C.burger_bag(980, 560, 260, 330, crumple=0.3, mark=False),
                        C.cherry_can(330, 560, 0.85, rot=0.05, t=t))
        v = push_view((80, 300, 1240, 900), 1.0 + 0.18 * u)
        C.render(cv, parts, 'line', v, t=t, pal=G)
        sh = C.place(C.oracle(t, 'watch', blink=0.0, low=0.6), -700 + 1100 * ease(u), -200, 1.5)   # his shadow slides over
        C.cast_shadow(cv, sh, v, k=0.55, blur=14, t=t)
        return grade_grey(to_float(cv))
    if kind == 'chart':
        return chart_frame(T, s, fi)
    if kind == 'form':
        return form_frame(T, s)
    if kind == 'shadow':
        cv = canvas("#8f918d", 'cutout')
        g0, g1 = s['grow']
        grow = g0 + (g1 - g0) * ease(u)
        glint = max([math.exp(-max(0, T - ga) / 0.35) if T >= ga else 0.0 for ga in s.get('glint_at', ())] + [0.0])
        nw = 6
        if s.get('vanish'): nw = max(0, 6 - int((T - s['t']) / 0.42))           # folds the paper: workers go, one per beat
        view = C.fit(s['view'], W, H, 0.0) if s.get('view') else None
        C.render_shadow_wall(cv, t, view=view, grow=grow, glint=glint, workers=nw, pal=G)
        return grade_grey(to_float(cv))
    if kind == 'frog':
        h0, h1 = s['heat']; heat = h0 + (h1 - h0) * ease(u)
        p0, p1 = s['push']; k = p0 + (p1 - p0) * ease(u)
        cv = canvas("#b4b4ae")
        C.render(cv, C.frog(t, heat=heat, pot="enamel"), 'line', push_view(C.FROG_BOX, k), t=t, pal=G)
        return grade_grey(to_float(cv))
    if kind == 'reach':     # the frog at the boil; HIS shadow reaches over the pot: the hand, then the head with its glint
        cv = canvas("#b4b4ae")
        h0, h1 = s['heat']; heat = h0 + (h1 - h0) * ease(u)
        v = push_view(C.FROG_BOX, 1.0 + 0.12 * ease(u))
        C.render(cv, C.frog(t, heat=heat, pot="enamel"), 'line', v, t=t, pal=G)
        e = ease((T - s['t']) / max(0.2, (s['t1'] - s['t']) * 0.85))
        hd = C.place(C.oracle(t, 'watch', blink=0.0, low=0.8, glare=0.0, flare=0.0), 150 - 260 * e, -950 + 260 * e, 1.7)
        C.cast_shadow(cv, hd, v, k=0.62, blur=10, t=t)
        hand = C.place(C.oracle_hand('flat', t, name='rh'), 1380 - 260 * e, -160 + 330 * e, 1.9, -0.7 + 0.15 * e)
        C.cast_shadow(cv, hand, v, k=0.78, blur=6, t=t)
        gl = max(0.0, math.sin(math.pi * min(1.0, max(0.0, (T - s.get('glint', s['t'] + 0.45)) / 0.4))))
        if gl > 0.02:
            g = [p for p in C.place(C.oracle(t, 'watch', blink=0.0, low=0.8, flare=gl), 150 - 260 * e, -950 + 260 * e, 1.7) if p.name.startswith('flare')]
            C.render(cv, g, 'silhouette', v, t=t)
        return underlight(grade_grey(to_float(cv)), 0.7)
    if kind == 'palm':      # rewind: his fingers open and the coins slide back OUT of his palm, up onto the ledge
        cv = C.Canvas(W, H, bg=np.full((H, W, 3), 0.12, np.float32))
        k = 1.0 - 0.75 * ease(u); cl = max(0.0, 1.0 - 2.5 * u)
        C.render(cv, C.coins_to_palm(t, k=k, n=7, close=cl), 'line', push_view(C.PALM_BOX, 1.3 - 0.08 * u), t=t, pal=G)
        return underlight(grade_grey(to_float(cv)), 0.8) * 1.3
    if kind == 'burner':
        t0_, t1_ = s['turn']
        turn = t0_
        for n in s.get('notch', ()):
            if T >= n: turn = t0_ + (t1_ - t0_) * ease((T - n) / 0.12)
        box = lerp_box((280, 860, 1120, 1260), C.BURNER_BOX, ease((T - s['t'] - 0.7) / 0.6))   # knob close-up, tilt up to the pot
        cv = canvas("#a9a9a3")
        C.render(cv, C.oracle_burner(t, turn=turn), 'line', C.fit(box, W, H, 0.04), t=t, pal=G)
        return underlight(grade_grey(to_float(cv)), 0.6)
    if kind == 'desk':
        return desk_frame(T, s, u)
    if kind == 'handcan':
        cv = C.Canvas(W, H, bg=np.full((H, W, 3), 0.10, np.float32))
        v = push_view(HANDCAN_BOX, 1.0 + 0.12 * ease(u), margin=0.0)
        C.render(cv, hand_can_parts(t, tap=1.0, squeeze=0.5 + 0.5 * math.sin(t * 3.0)), 'line', v, t=t, pal=G)
        img = grade_grey(to_float(cv))
        lamp = spot_mask((0.32, 0.30), 520)[..., None]
        return img * (0.30 + 0.85 * lamp) + 0.35 * np.clip((yy / H - 0.45) / 0.55, 0, 1)[..., None] * INK[None, None, :] * img.mean(-1, keepdims=True)
    if kind == 'oracle':
        return oracle_frame(T, s, u)
    if kind == 'chair':
        cv = canvas("#9c9c96")
        C.render(cv, C.empty_chair(t, rock=1.0, decay=0.0, props=True), 'line', push_view(C.CHAIR_BOX, 1.1 + 0.1 * u), t=t, pal=G)
        return grade_grey(to_float(cv)) * (0.55 + 0.45 * ease((T - s['t']) / 0.5))
    if kind == 'black':
        return np.zeros((H, W, 3), np.float32)
    raise ValueError(kind)

def tuple_mix(a, b, k):
    ca, cb = C._c(a), C._c(b); c = ca + (cb - ca) * float(np.clip(k, 0, 1))
    return '#' + ''.join(f'{int(round(v * 255)):02x}' for v in c)

EYE_PARTS = ('eyew', 'pupil', 'glintp', 'lidup', 'hood', 'bag', 'eye', 'crow')
def sinister(t, lens='white', flare=0.0, ticker=None, **kw):
    """the Oracle staged sinister: opaque lenses (no eyes, no pupil dots anywhere), ticker text reading
    the right way round, one brow up, 3/4, tilted, from below.  cast.py is imported, not copied."""
    E = dict(blink=0.0, low=1.0, menace=1.0, lens=lens, flare=0.0, brow_up=34, yaw=0.3, roll=0.09, grin=1.35, tilt=-0.85, raise_=-14)
    E.update(kw)
    parts = C.oracle(t, 'flare', ticker=ticker, **E)
    out = []
    for p in parts:
        if p.name.startswith(EYE_PARTS) or p.name.startswith(('flare', 'glare')): continue
        if p.name.startswith('temple') and not p.name.startswith('templearm'): continue
        if p.name.startswith('tick'): p.tags.discard('mirror')
        if p.name.startswith('lens'): p.tags.discard('glow')
        out.append(p)
    return out

def lens_mask(parts, view, grow=1.0):
    m = np.zeros((H, W), np.float32)
    for p in parts:
        if p.name in ('lens-1', 'lens1') and p.geom is not None:
            for g in C._px(p.geom, view):
                c = g.mean(0); g = c + (g - c) * grow
                cv2.fillPoly(m, [np.round(g).astype(np.int32)], 1.0, cv2.LINE_AA)
    return m

def under_map(face_y, chin_y):
    """light from below the chin: bright at the chin, dying out by the brow."""
    d = np.clip((yy - face_y) / max(1.0, chin_y - face_y), 0, 1.4)
    return (d ** 1.6).astype(np.float32)

def bust(T, view, lens='white', flare=0.0, ticker=None, ul=1.0, bg=0.05, lamp=None, **kw):
    """sinister bust: face lit only from below (hot stamp-red), the top of the head lost in the dark;
    the opaque lenses are the only highlight; flare 0..1 blows them out white with a bloom and star."""
    parts = sinister(T, lens, 0.0, ticker, **kw)
    cv = C.Canvas(W, H, bg=np.full((H, W, 3), bg, np.float32))
    C.render(cv, parts, 'line', view, t=T, pal=G)
    img = grade_grey(to_float(cv))
    s_, tx, ty = view
    eye_y = 430 * s_ + ty; chin_y = 700 * s_ + ty; fx = 520 * s_ + tx
    m = under_map(eye_y - 60 * s_, chin_y) * np.exp(-(((xx - fx) / (520 * s_)) ** 2))
    m = np.where(yy > chin_y + 40 * s_, m * np.exp(-(yy - chin_y - 40 * s_) / (160 * s_)), m)
    img = img ** 1.25
    lit = img * (0.06 + 0.72 * m[..., None]) + ul * 0.95 * m[..., None] * INK[None, None, :] * (0.3 + img.mean(-1, keepdims=True))
    if lamp is not None: lit = lit + 0.35 * img * spot_mask(lamp[:2], lamp[2])[..., None]
    lm = cv2.GaussianBlur(lens_mask(parts, view, 0.96), (0, 0), 1.2)[..., None]
    if lens == 'white':
        glass = np.full_like(img, 0.80) * (0.85 + 0.15 * FIBRE[..., None])
    else:
        glass = img * 1.15
    out = lit * (1 - lm) + glass * lm
    if flare > 0.01:
        bl = cv2.GaussianBlur(lens_mask(parts, view, 1.0), (0, 0), 40 * s_ + 8)[..., None]
        out = out * (1 - lm * flare) + lm * flare * 1.25 + bl * flare * 1.4 * np.array([1.0, 0.92, 0.85], np.float32)
        for q in (-1, 1):    # four-point star on each lens rim
            g = [p for p in parts if p.name == f'lens{q}'][0].geom
            c = C._px(g, view)[0]; cx_, cy_ = c[:, 0].max() - 0.25 * (c[:, 0].max() - c[:, 0].min()), c[:, 1].min() + 0.2 * (c[:, 1].max() - c[:, 1].min())
            L = (60 + 420 * flare) * s_
            st = np.zeros((H, W), np.float32)
            cv2.line(st, (int(cx_ - L), int(cy_)), (int(cx_ + L), int(cy_)), 1.0, max(2, int(5 * s_)), cv2.LINE_AA)
            cv2.line(st, (int(cx_), int(cy_ - L * 0.22)), (int(cx_), int(cy_ + L * 0.22)), 1.0, max(2, int(3 * s_)), cv2.LINE_AA)
            st = cv2.GaussianBlur(st, (0, 0), 2.0) + cv2.GaussianBlur(st, (0, 0), 9.0)
            out = out + (st * flare * 1.3)[..., None]
    return out

HANDCAN_BOX = (150, 80, 1250, 700)
def hand_can_parts(t, tap=1.0, squeeze=0.0):
    """his hand round the cherry can, seen from the thumb side: four long thin fingers pass BEHIND the can
    and their tips curl round its far (left) edge onto the face, long nails; the thumb lies across the
    front; the back of the hand and the cuff come in from the right edge of frame.  The tips drum, one by one."""
    ycan, xcan, cs = 390.0, 560.0, 1.32
    back, front = [], []
    # sleeve + cuff from the right edge
    back.append(C.F("hc_sleeve", C.path("M 905 300 C 1000 280 1150 270 1300 262 L 1300 610 C 1150 590 1000 580 905 560 Z"), "suit"))
    back.append(C.F("hc_cuff", C.path("M 860 312 L 925 300 L 930 566 L 866 552 Z"), "shirt"))
    back.append(C.F("hc_link", C.ellipse(896, 440, 9, 12), "tie_dot", tags={"detail"}))
    fy = [292, 346, 400, 452]
    fl = [318, 328, 324, 312]
    for k in range(4):   # the long fingers, behind the can: only the stretch past its far edge shows
        y = fy[k] + 4 * squeeze * (k - 1.5)
        back += C._bony_finger(735, y, fl[k], 17 - 1.0 * k, curl=0.0, seed=k, name=f"hcf{k}", bend=0.15)
    can = C.cherry_can(xcan, ycan, cs, name="hcan", t=t)
    # the tips curl round the far edge onto the face of the can, nails toward us; they drum in turn
    for k in range(4):
        ph = (t * 1.7 - k * 0.16) % 1.0
        lift = tap * max(0.0, math.sin(ph * 2 * math.pi)) ** 3
        y = fy[k] + 4 * squeeze * (k - 1.5)
        x0 = 735 - fl[k] + 4
        front += C._bony_finger(x0 - 10 * lift, y, 92 + 10 * (k % 2), 15.5 - 1.0 * k, curl=0.5 + 0.6 * lift, seed=10 + k, name=f"hct{k}", bend=0.9, dir=-0.5 - 0.25 * lift)
    # back of the hand: knuckles at the can's near edge, tendons running back to the wrist
    hb = C.path("M 680 300 C 720 282 790 280 860 300 L 870 556 C 820 580 740 586 690 560 C 676 470 672 380 680 300 Z")
    front.append(C.F("hc_back", hb, "hand"))
    for k in range(4):
        front.append(C.S(f"hc_kn{k}", C.bez((692, fy[k] - 2), (684, fy[k] + 8), (684, fy[k] + 20), (692, fy[k] + 30), 8), "hand_shade", (1, 3, 1), tags={"detail", "flat"}))
        front.append(C.S(f"hc_ten{k}", C.bez((850, 318 + 66 * k), (800, 316 + 62 * k), (750, 312 + 58 * k), (708, fy[k] + 10), 12), "hand_shade", (1, 3.5, 1.2), tags={"detail", "flat"}))
    front.append(C.S("hc_vein", C.bez((852, 470), (810, 440), (770, 500), (726, 476), 14), "#9fb0c8", (2, 4, 2), alpha=0.6, tags={"detail", "flat", "nosil"}))
    # the thumb across the front of the can, pointing up-left, its nail catching the light
    front += C._bony_finger(735, 520, 300, 25, curl=-0.15, seed=9, name="hcth", bend=-0.3, dir=math.pi + 0.28)
    r0 = np.random.default_rng(7)
    for k in range(12):
        front.append(C.F(f"hc_sp{k}", C.ellipse(r0.uniform(690, 860), r0.uniform(300, 560), r0.uniform(3, 8), r0.uniform(3, 6)), "#a8693f", alpha=0.45, tags={"detail", "flat", "noline", "nosil"}))
    return C.stack(back, can, front)

def desk_frame(T, s, u):
    """HIM from behind at the desk by the window: the broadsheet held up in front of him against the light,
    the glasses arms hooked over his ears, the lens ends poking out each side and glinting, white wisps lit
    by one desk lamp.  He folds the paper in half (the world goes on outside)."""
    t = T
    img = np.full((H, W, 3), 0.05, np.float32)
    # window behind: grey daylight through a half-lowered venetian blind
    wx0, wy0, wx1, wy1 = 250, 40, 1030, 560
    win = np.zeros((H, W), np.float32); win[wy0:wy1, wx0:wx1] = 1.0
    for k in range(9): win[wy0 + 18 + k * 26: wy0 + 18 + k * 26 + 9, wx0:wx1] = 0.25
    win[:, 630:642] *= 0.1; win[300:312, wx0:wx1] *= 0.1
    win = cv2.GaussianBlur(win, (0, 0), 2.0)
    img = img + win[..., None] * np.array([0.62, 0.63, 0.64], np.float32) * FIBRE[..., None]
    fold = ease((T - s['t'] - 0.55) / 0.6)
    cv = C.Canvas(W, H, bg=np.zeros((H, W, 3), np.float32))
    pw = 860 * (1 - 0.5 * fold)
    paper = C.newspaper(500 + 0 * fold, 640 - 40 * fold, pw, 470, rot=0.0, name="dp", print_alpha=0.5)
    head = C.oracle_back(t, turn=0.25 * math.sin(t * 0.9))
    parts = C.stack(paper, head)
    view = push_view((0, 120, 1000, 1100), 1.0 + 0.06 * u, margin=0.0, anchor=(0.5, 0.52))
    # draw on transparent: render on black and on white, recover alpha
    cvb = C.Canvas(W, H, bg=np.zeros((H, W, 3), np.float32)); C.render(cvb, parts, 'line', view, t=t, pal=G)
    cvw = C.Canvas(W, H, bg=np.ones((H, W, 3), np.float32)); C.render(cvw, parts, 'line', view, t=t, pal=G)
    b, w_ = to_float(cvb), to_float(cvw)
    al = np.clip(1 - (w_ - b).mean(-1, keepdims=True), 0, 1)
    fg = grade_grey(np.where(al > 0.02, b / np.maximum(al, 0.02), 0))
    # lighting: the head and shoulders are a dark mass against the window; the paper glows with backlight;
    # the lamp (lower left) catches the wisps, the ear rims and the glasses arms
    lampm = spot_mask((0.30, 0.42), 360)[..., None]
    pmask = np.zeros((H, W), np.float32)
    for p in parts:
        if p.name == 'dp_sheet':
            for g in C._px(p.geom, view): cv2.fillPoly(pmask, [np.round(g).astype(np.int32)], 1.0, cv2.LINE_AA)
    hm = np.zeros((H, W), np.float32)
    for p in head:
        if p.kind == 'fill' and p.geom is not None and p.name in ('suit', 'skull', 'fringe', 'ear-1', 'ear1', 'puff-1', 'puff1', 'collar'):
            for g in C._px(p.geom, view): cv2.fillPoly(hm, [np.round(g).astype(np.int32)], 1.0, cv2.LINE_AA)
    hm = cv2.GaussianBlur(hm, (0, 0), 1.0)[..., None]
    pm = (cv2.GaussianBlur(pmask, (0, 0), 1.0)[..., None]) * (1 - hm)
    lit = fg * (pm * 0.95 + (1 - pm) * (0.26 + 0.9 * lampm))
    out = img * (1 - al) + lit * al
    # the only highlight: a hard glint on each lens end, flaring on the beat
    gl = 0.6 + 0.4 * math.exp(-max(0.0, T - s['t']) / 0.3)
    lm = np.zeros((H, W), np.float32)
    for p in head:
        if p.name in ('lens-1', 'lens1'):
            for g in C._px(p.geom, view): cv2.fillPoly(lm, [np.round(g).astype(np.int32)], 1.0, cv2.LINE_AA)
    sk = np.zeros((H, W), np.float32)
    for p in head:
        if p.name in ('skull', 'fringe', 'ear-1', 'ear1', 'puff-1', 'puff1'):
            for g in C._px(p.geom, view): cv2.fillPoly(sk, [np.round(g).astype(np.int32)], 1.0, cv2.LINE_AA)
    lm = lm * (1 - cv2.dilate(sk, np.ones((5, 5), np.uint8)))
    out = out * (1 - lm[..., None] * 0.5) + lm[..., None] * 0.55 * gl + cv2.GaussianBlur(lm, (0, 0), 6)[..., None] * gl * 0.5
    # desk edge + the can on it, low in frame, in red underlight
    out[int(H * 0.93):] *= 0.35
    return out

def oracle_frame(T, s, u):
    t = T; mode = s['mode']
    flare = max([math.exp(-max(0, T - fa) / 0.4) if T >= fa else 0.0 for fa in s.get('flare_at', ())] + [0.0])
    if mode == 'loom':     # from below, huge, lenses blind white; the grin holds; he leans in
        box = lerp_box((160, 260, 860, 980), (250, 320, 790, 800), ease(u))
        return bust(t, C.fit(box, W, H, 0.0), 'white', flare, roll=0.06 + 0.06 * u, lean=0.4 * u)
    if mode == 'ticker':   # the lenses go opaque with numbers; push to fill the frame
        tk = ["SINK 0.00", "WAGE 7.25", "FROG 98.6", "BUCK ---", "NOWHERE", "+inf"]
        box = lerp_box((150, 220, 850, 900), (240, 320, 770, 570), ease(u))
        return bust(t, C.fit(box, W, H, 0.0), 'ticker', 0.0, tk, yaw=0.22)
    if mode == 'lenses':
        tk = ["NOBODY", "SIGNED", "0.00", "FROG 212", "WAGE 7.25", "+inf"]
        box = lerp_box((250, 300, 760, 560), (290, 330, 720, 530), ease(u))
        return bust(t, C.fit(box, W, H, 0.0), 'ticker', 0.0, tk, yaw=-0.18, roll=-0.06)
    if mode == 'flood':    # the white flare on the biggest onset; tilt and lean in; the stamp-red flood rises
        box = lerp_box((240, 300, 800, 860), (330, 340, 740, 720), ease(u * 1.4))
        img = bust(t, C.fit(box, W, H, 0.0), 'white', max(flare, 0.25), roll=0.10 + 0.08 * ease(u), lean=0.6, brow_up=40)
        fl = ease((T - s['t'] - 0.35) / 0.9)
        red = grade_red(np.clip(img, 0, 1)) * 0.95
        lm = np.clip(img.mean(-1, keepdims=True) - 0.85, 0, 1) * 4     # the white lenses burn through the flood
        return img * (1 - fl) + (red * (1 - lm) + img * lm) * fl
    raise ValueError(mode)

# ---------------- the org chart (drawn; every box a live archival clerk; the top box is him)
CH_SRCS = ['f2894ed0', '8a28a139', 'bbccfe44', '6bce1199', 'e0e5ab5a', '88b6baf2', 'd1a53bd9', '14e40f67']
CH_IN = {'f2894ed0': 1.0, '8a28a139': 18.0, 'bbccfe44': 2.0, '6bce1199': 5.0, 'e0e5ab5a': 1.0, '88b6baf2': 1.0, 'd1a53bd9': 0.2, '14e40f67': 3.0}
def chart_layout():
    boxes = []   # (level, i, cx, cy, w, h)
    span = 230 * 16
    for lv in range(5):
        n = 2 ** lv
        for i in range(n):
            cx = (i + 0.5) * span / n - span / 2
            cy = -800 + lv * 200
            w, h = (200, 125) if lv > 0 else (240, 150)
            boxes.append((lv, i, cx, cy, w, h))
    return boxes
BOXES = chart_layout()
# camera keys (time, centre x, centre y, px per unit): climbs one chain of command, bottom box -> top box,
# moving on measured onsets / sung words
CAM = [(22.06, -575, 0, 2.6), (22.48, -575, 0, 2.6), (23.55, -620, -100, 1.7), (24.59, -690, -200, 2.4), (25.36, -600, -300, 1.7),
       (26.91, -460, -400, 2.3), (27.80, -760, -560, 1.6), (28.24, -330, -740, 1.3), (28.79, 0, -800, 4.2), (29.26, 0, -800, 4.6)]
REVEAL = [(4, 22.06), (3, 23.55), (2, 25.36), (1, 26.58), (0, 27.80)]   # level appears on sung words box/name/boss/claim

def chart_cam(T):
    for k in range(len(CAM) - 1):
        a, b = CAM[k], CAM[k + 1]
        if a[0] <= T < b[0]:
            uu = ease((T - a[0]) / min(0.55, b[0] - a[0]))
            return tuple(a[j] + (b[j] - a[j]) * uu for j in (1, 2, 3))
    return CAM[-1][1:]

def chart_frame(T, s, fi):
    cx, cy, sc = chart_cam(T)
    img = np.full((H, W, 3), 0.80, np.float32) * FIBRE[..., None]
    X = lambda x: W / 2 + (x - cx) * sc; Y = lambda y: H / 2 + (y - cy) * sc
    shown = {lv: ease((T - t0) / 0.25) for lv, t0 in REVEAL}
    # connector lines (red), drawn growing
    for (lv, i, bx, by, w, h) in BOXES:
        if lv == 0 or shown.get(lv, 0) <= 0: continue
        pbx = BOXES[(2 ** (lv - 1) - 1) + i // 2][2]; pby = -800 + (lv - 1) * 200
        g = shown.get(lv - 1, 0) if lv - 1 >= 0 else 1
        y_mid = by - 100
        pts = [(X(bx), Y(by - h / 2)), (X(bx), Y(y_mid)), (X(pbx), Y(y_mid)), (X(pbx), Y(pby + (75 if lv == 1 else 62)))]
        th = max(1, int(round(4 * sc)))
        for a, b in zip(pts[:-1], pts[1:]):
            if g <= 0.01 and b == pts[-1]: continue
            cv2.line(img, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), (0.70, 0.06, 0.07), th, cv2.LINE_AA)
    for (lv, i, bx, by, w, h) in BOXES:
        a = shown.get(lv, 0)
        if a <= 0: continue
        x0, y0, x1, y1 = X(bx - w / 2), Y(by - h / 2), X(bx + w / 2), Y(by + h / 2)
        if x1 < -10 or x0 > W + 10 or y1 < -10 or y0 > H + 10: continue
        pop = 1 + 0.25 * (1 - a)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        x0, x1 = mx + (x0 - mx) * pop, mx + (x1 - mx) * pop; y0, y1 = my + (y0 - my) * pop, my + (y1 - my) * pop
        bw, bh = int(x1 - x0), int(y1 - y0)
        if bw < 3 or bh < 3: continue
        ix0, iy0, ix1, iy1 = int(x0), int(y0), int(x0) + bw, int(y0) + bh
        if lv == 0:
            inner = top_box(T, bw, bh)
        else:
            k = CH_SRCS[(i * 3 + lv) % len(CH_SRCS)]
            fr = frames_of(k, CH_IN[k], CH_IN[k] + 8.0)
            f = fr[int(((T - 22.06) * FPS + i * 7) % len(fr))].astype(np.float32) / 255.0
            fh, fw = f.shape[:2]; ar = bw / bh
            if fw / fh > ar: cw = int(fh * ar); f = f[:, (fw - cw) // 2:(fw - cw) // 2 + cw]
            else: ch = int(fw / ar); f = f[(fh - ch) // 2:(fh - ch) // 2 + ch]
            inner = grade_grey(cv2.resize(f, (bw, bh), interpolation=cv2.INTER_AREA), (0.05, 0.95))
        sx0, sy0, sx1, sy1 = max(0, ix0), max(0, iy0), min(W, ix1), min(H, iy1)
        if sx1 <= sx0 or sy1 <= sy0: continue
        img[sy0:sy1, sx0:sx1] = inner[sy0 - iy0:sy1 - iy0, sx0 - ix0:sx1 - ix0] * a + img[sy0:sy1, sx0:sx1] * (1 - a)
        th = max(1, int(round(3 * sc)))
        cv2.rectangle(img, (ix0, iy0), (ix1, iy1), (0.08, 0.08, 0.08), th, cv2.LINE_AA)
    return img

def top_box(T, bw, bh):
    """the top of the chart: no name, him from below, blank white lenses that flare on 'claim'."""
    fl = math.exp(-max(0, T - 28.79) / 0.5) if T >= 28.79 else 0.0
    img = bust(T, C.fit((210, 300, 830, 860), W, H, 0.0), 'white', fl)
    return cv2.resize(np.clip(img, 0, 1.6), (max(8, bw), max(8, bh)), interpolation=cv2.INTER_AREA)

def underlight_small(img):
    h = img.shape[0]; g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    return img * (1 - 0.4 * (1 - g)) + 0.25 * g * INK[None, None, :]

# ---------------- the form (drawn): who checked the box?
def form_frame(T, s):
    u = (T - s['t']) / max(1e-3, s['t1'] - s['t'])
    e = ease(u * 1.3)
    k = 1.0 + 2.0 * e                                # push into the box that gets ticked
    fx, fy = 640 + (317 - 640) * e, 360 + (373 - 360) * e
    img = np.full((H, W, 3), 0.86, np.float32) * FIBRE[..., None]
    Xf = lambda x: W / 2 + (x - fx) * k
    Yf = lambda y: H / 2 + (y - fy) * k
    r = np.random.default_rng(4)
    for row in range(7):
        y = 140 + row * 72; bx = 300
        cv2.rectangle(img, (int(Xf(bx)), int(Yf(y))), (int(Xf(bx + 34)), int(Yf(y + 34))), (0.1, 0.1, 0.1), max(2, int(3 * k)), cv2.LINE_AA)
        x = bx + 60
        for wds in range(r.integers(3, 6)):                      # typed lines as grey bars (no legible words)
            ln = r.integers(40, 120)
            cv2.rectangle(img, (int(Xf(x)), int(Yf(y + 12))), (int(Xf(x + ln)), int(Yf(y + 22))), (0.45, 0.45, 0.45), -1, cv2.LINE_AA)
            x += ln + 16
    # the red tick, drawn on "checked" (72.44) .. "box" (72.94), in box row 3
    y = 140 + 3 * 72; bx = 300
    tick = [(bx + 4, y + 16), (bx + 14, y + 30), (bx + 42, y - 14)]
    pr = ease((T - 72.44) / 0.5)
    if pr > 0:
        segs = [(tick[0], tick[1]), (tick[1], tick[2])]
        L0 = math.dist(*segs[0]); L1 = math.dist(*segs[1]); tot = (L0 + L1) * pr
        for (a, b), Ls in zip(segs, (L0, L1)):
            f = min(1.0, max(0.0, tot / Ls)); tot -= Ls
            if f <= 0: break
            e2 = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            cv2.line(img, (int(Xf(a[0])), int(Yf(a[1]))), (int(Xf(e2[0])), int(Yf(e2[1]))), (0.72, 0.05, 0.06), max(3, int(6 * k)), cv2.LINE_AA)
    return img

# =============================================================== frame
def render_shot(s, T, fi):
    if s['kind'] == 'arch': return render_arch(s, T, fi)
    return cast_scene(s, T, fi)

def frame(fi):
    T = fi / FPS
    s = shot_at(T)
    img = render_shot(s, T, fi)
    if s.get('flash'):
        img = img + math.exp(-(T - s['t']) / 0.30) * 1.1
    if s.get('fadein'):
        img = img * ease(T / s['fadein'])
    ink, shake = ink_layer(T)
    if ink.max() > 0.005:
        a = ink[..., None]
        img = img * (1 - a) + (INK * (0.35 + 0.8 * img.mean(-1, keepdims=True))) * a
    # office paper: fibre, toner grain, vignette, flicker
    img = img * FIBRE[..., None]
    img = img + (GRAIN[fi % 12] * 0.035)[..., None]
    img = img * VIG[..., None] * (1 + 0.02 * math.sin(fi * 2.1))
    if s.get('fadeout'):
        a, b = s['fadeout']
        if T > a: img = img * max(0.0, 1 - (T - a) / (b - a))
    out = np.clip(img * 255, 0, 255).astype(np.uint8)
    if shake > 0.5:
        r = np.random.default_rng(fi)
        out = np.roll(out, (int(r.normal(0, shake * 0.6)), int(r.normal(0, shake))), (0, 1))
    return out

# =============================================================== output
NSEG = 12
def seg_range(n):
    a = n * NF // NSEG; b = (n + 1) * NF // NSEG; return a, b

def render_seg(n):
    a, b = seg_range(n)
    p = os.path.join(OUT, 'seg', f'seg{n:02d}.mp4')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', p], stdin=subprocess.PIPE)
    for fi in range(a, b):
        ff.stdin.write(frame(fi).tobytes())
    ff.stdin.close(); ff.wait()
    return p

def concat_mux():
    lst = os.path.join(OUT, 'seg', 'list.txt')
    with open(lst, 'w') as f:
        for n in range(NSEG): f.write(f"file 'seg{n:02d}.mp4'\n")
    final = os.path.join(OUT, 'final.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', MASTER,
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '256k', '-t', f'{DUR:.3f}', '-movflags', '+faststart', final], check=True)
    return final

def cutlist():
    rows = []
    for s in S:
        d = s['t1'] - s['t']
        name = s.get('src') or s['kind']
        rows.append(dict(t=round(s['t'], 3), t1=round(s['t1'], 3), dur=round(d, 3), shot=name, grade=s.get('g', 'cast'),
                         speed=s.get('sp'), cut=cut_kind(s['t']), rms=round(rms_at(s['t'] + d / 2), 3)))
    return rows

if __name__ == '__main__':
    arg = sys.argv[1:]
    if arg and arg[0] == 'cuts':
        for r in cutlist():
            flag = '  <-- HOLD' if r['dur'] > 2.5 else ''
            print(f"{r['t']:8.3f} {r['dur']:5.2f}  {r['shot']:9s} {r['grade']:4s} sp={r['speed']}  {r['cut']}  rms={r['rms']}{flag}")
        sys.exit()
    if arg and arg[0] == 'still':
        for t in arg[1:]:
            Image.fromarray(frame(int(round(float(t) * FPS)))).save(os.path.join(OUT, f'still_{t}.jpg'), quality=88)
        sys.exit()
    if arg and arg[0] == 'seg':
        for n in arg[1:]: render_seg(int(n))
        print(concat_mux()); sys.exit()
    from multiprocessing import Pool
    with Pool(int(os.environ.get('PROCS', '4'))) as pool:
        for p in pool.imap_unordered(render_seg, list(range(NSEG))): print('done', p, flush=True)
    print(concat_mux())
