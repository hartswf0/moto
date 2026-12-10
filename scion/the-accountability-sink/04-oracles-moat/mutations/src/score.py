"""Shared score + optics for the MUTATION layer of film 04.

Reads only album data (../../../src/asr.json, beatgrids.json, cues.json) and
the window cutting (glass.py, a verbatim copy of ../../src/glass.py; same
label-map md5 f1855b60...). Nothing here is hand-timed except the offsets
written next to the word they follow.
"""
from __future__ import annotations
import functools
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
import glass as G

ROOT = Path(__file__).resolve().parents[3]          # the-accountability-sink/
FILM = Path(__file__).resolve().parents[2]          # 04-oracles-moat/
MUT = Path(__file__).resolve().parents[1]           # mutations/
ASR = json.loads((ROOT / 'src' / 'asr.json').read_text())['04']
BG = json.loads((ROOT / 'src' / 'beatgrids.json').read_text())['04']
BEATS = np.array(BG['beat_times'])
CUES = json.loads((ROOT / 'cues.json').read_text())['04']['lines']
END = 206.286
LAST_AUDIBLE = BG['ending']['last_audible_s']       # 204.428


def word(w, near):
    best = None
    for line in ASR:
        for ww, a, b in line['words']:
            if ww.lower().strip('.,?!') == w.lower() and (best is None or abs(a - near) < abs(best - near)):
                best = a
    assert best is not None and abs(best - near) < 1.5, (w, near, best)
    return float(best)


def lyric_at(t):
    cur = None
    for l in CUES:
        if l['t0'] <= t + 1e-6:
            cur = l
    return cur


EV = dict(
    this0=word('This', 0.86), song=word('song', 2.02), youtube=word('YouTube', 3.82),
    bigger=word('bigger', 23.7), this_night=word('this', 27.56), soul=word('soul', 28.26),
    thee=word('thee', 29.92), relax_barn=word('Everybody', 38.16), oracle=word('oracle', 59.28),
    will=word('Everybody', 82.82), bill=word('Everybody', 89.36),
    kingdom=word('kingdom', 143.0), defensible=word('defensible', 144.16), moat=word('mode', 145.12),
    relax_grave=word('Everybody', 145.84), grave=word('This', 146.96), relax_save=word('Everybody', 147.92),
    relax_end=word('Everybody', 172.68), work=word('Everybody', 178.82),
    little=word('Just', 191.86), house=word('house', 192.52), priced=word('priced', 196.7),
)
SAVED = [word('saved', x) for x in (150.44, 152.06, 153.54, 155.7)]
# every "Everybody relax" onset: the song's own disturbance of the system
RELAX = sorted({word('Everybody', x) for x in (38.16, 40.62, 82.82, 86.86, 89.36, 145.84, 147.92, 172.68, 178.82)})

# the same three measured moments as the first-layer sheet (looks/LOOKS.md)
MOMENTS = [
    dict(key='M1', t=round(EV['soul'] + 0.34, 2), name='the struck light', src="ASR 'soul' 28.26 s +0.34"),
    dict(key='M2', t=round(EV['moat'] + 0.22, 2), name='the moat (defining)', src="ASR 'moat' 145.12 s +0.22"),
    dict(key='M3', t=round(EV['house'] + 0.10, 2), name='the last light', src="ASR 'house' 192.52 s +0.10"),
]
MOTION = (141.30, 12.0)   # defining passage: 141.30-153.30 s, the same window as the first layer


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def clock(t):
    """Album rule 6: every clock reads 03:14:00 + the master's running time."""
    s = int(np.floor(3 * 3600 + 14 * 60 + t))
    return f'{s // 3600:02d}:{(s // 60) % 60:02d}:{s % 60:02d}'


# ------------------------------------------------------------ icon poses --
def pose(t):
    """replacement profile cut in the glass: which arm pose is lit."""
    if t < EV['oracle']:
        return G.POSE_HOARD
    if t < EV['kingdom']:
        return G.POSE_TORCH
    if t < EV['defensible']:
        return G.POSE_GIVE
    return G.POSE_HOARD


def pose_gain(t):
    """per-piece multiplier: figure pieces outside the active pose are dark glass."""
    w = G.cut()
    g = np.ones(w.n + 1)
    fig = (w.lancet == 1) & (w.bits > 0)
    act = (w.bits & pose(t)) > 0
    g[fig & ~act] = 0.10
    g[0] = 0
    return g


# --------------------------------------------------------------- optics --
@functools.lru_cache(maxsize=1)
def stone():
    rng = np.random.default_rng(11)
    n = rng.normal(0, 1, (G.H // 6, G.W // 6)).astype(np.float32)
    n = ndimage.gaussian_filter(n, 1.2)
    n = np.asarray(Image.fromarray(n).resize((G.W, G.H), Image.BICUBIC))
    yy, xx = np.mgrid[0:G.H, 0:G.W]
    course = ((yy % 36) < 2) | (((xx + 40 * ((yy // 36) % 2)) % 80) < 2)
    s = 0.085 + 0.018 * n - 0.03 * course
    s = np.clip(s, 0.02, 0.2)
    img = np.stack([s * 1.0, s * 0.95, s * 0.88], -1).astype(np.float32)
    return img


def compose(E, floor=None, bloom=0.55, amb=0.10):
    """E: (H,W,3) emitted light through glass. Returns float image 0..1."""
    w = G.cut()
    base = stone() * (0.55 + amb * 2)
    img = base.copy()
    img[w.inside] = 0.0
    img += E
    lead = w.lead & w.inside
    img[lead] = np.array([0.055, 0.052, 0.05])
    small = E[::4, ::4]
    gl = ndimage.gaussian_filter(small, (9, 9, 0))
    gl = np.asarray(Image.fromarray((np.clip(gl, 0, 4) * 60).astype(np.uint8)).resize((G.W, G.H), Image.BILINEAR)) / 60.0
    img += bloom * gl
    if floor is not None:
        img = img + floor
    return np.clip(img, 0, 1)


def emission(gain, lit_px=None, tint=None):
    """per-piece gain (N+1,) -> emitted rgb. lit_px optional (H,W) per-pixel factor.
    tint optional (N+1,3) light colour per piece (default white)."""
    w = G.cut()
    g = gain[w.label] * w.texture
    if lit_px is not None:
        g = g * lit_px
    col = w.rgb if tint is None else w.rgb * tint
    E = col[w.label] * g[..., None]
    E[~w.inside | w.lead] = 0
    return E.astype(np.float32)


def to8(img):
    return (np.clip(img, 0, 1) ** (1 / 1.1) * 255 + 0.5).astype(np.uint8)
