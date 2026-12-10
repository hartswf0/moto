"""LOOK D  "THE VOICE-LIT WINDOW" (MESA:M1 'bell and choir composer' role
turned around: the master is the light source).

Mechanism: no script and no puppets. Each piece is assigned a mel band by its
height (bass at the sill, air at the apex, like organ pipes). Its light is
that band's energy in the unaltered master, delayed by its height (the sound
climbs the window at 0.5 s per window-height), SAMPLED AND HELD ON THE BEAT
and approached with a thermal lag (a lamp, not an LED). The moat is a gate:
once it closes on 'moat' the side lancets go deaf, only the centre still
hears. Pieces break on the same schedule as A, so the piano at the end has
less and less glass to sound through.
Regime (mutualism): voice and glass need each other: a piece is lit only while
its band sounds; a sound is only seen through glass that is still whole.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import functools
from pathlib import Path
import numpy as np
from PIL import Image
import glass as G
import timeline as T
import common as C
import look_a

NAME = 'D  The Voice-Lit Window'
NB = 16
HOP = 512
SR = 22050
TAU = 0.12
CLIMB = 0.5
OUT = Path(__file__).resolve().parents[1] / 'out'


@functools.lru_cache(maxsize=1)
def bands():
    cache = OUT / 'mel16.npy'
    if cache.exists():
        return np.load(cache)
    import librosa
    y, sr = librosa.load(str(T.ROOT / '.masters' / '04.ogg'), sr=SR, mono=True)
    S = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=2048, hop_length=HOP, n_mels=NB, fmin=40, fmax=9000)
    S = np.log1p(S / (np.percentile(S, 50, axis=1, keepdims=True) + 1e-9))
    S = S / (np.percentile(S, 97, axis=1, keepdims=True) + 1e-9)
    S = np.clip(S, 0, 1.2).astype(np.float32)
    OUT.mkdir(exist_ok=True)
    np.save(cache, S)
    return S


def energy(b, t):
    S = bands()
    f = np.clip((np.asarray(t) * SR / HOP).astype(int), 0, S.shape[1] - 1)
    return S[b, f]


def held(b, t):
    """sample-and-hold on the beat, thermal lag between beats."""
    t = np.asarray(t, float)
    k = np.searchsorted(T.BEATS, t, side='right') - 1
    k = np.clip(k, 1, len(T.BEATS) - 1)
    tb, tp = T.BEATS[k], T.BEATS[k - 1]
    cur, prev = energy(b, tb), energy(b, tp)
    u = 1 - np.exp(-np.clip(t - tb, 0, None) / TAU)
    return prev + (cur - prev) * u


def gains(t):
    w = G.cut()
    S = T.schedule()
    i = np.arange(w.n + 1)
    hfrac = np.clip((G.SILL - w.cy) / 400.0, 0, 1)
    b = np.clip((hfrac * NB).astype(int), 0, NB - 1)
    tt = t - CLIMB * hfrac
    e = held(b, tt)
    # only what rises above the band's floor is light: the window shows the
    # voice's formants as horizontal registers, not a VU meter
    g = 0.05 + 1.25 * np.clip((e - 0.42) / 0.45, 0, 1) ** 1.2
    # the replacement profiles still need a choice: the pose weights of the timeline
    pw = T.pose_weights(t)
    fig = (w.lancet == 1) & (w.bits > 0)
    for j in np.nonzero(fig)[0]:
        g[j] *= 0.25 + 0.75 * max(pw[bb] for bb in (1, 2, 4) if w.bits[j] & bb)
    g[0] = 0
    side = (w.lancet == 0) | (w.lancet == 2)
    deaf = t >= T.EV['moat'] + 0.04 + 0.30 * np.clip((np.abs(w.cx - 480) - 95) / 300, 0, 1)
    g[side & deaf] = 0.05
    mo = w.region == G.R['moat']
    g[mo & (t >= S['moat_t'])] = 0.02
    g[t >= S['break_t']] = 0.012
    lvl = 0.15 + 0.85 * T.smooth((t - T.EV['this0']) / 1.0)
    return g * lvl


def render(t, puppets=False, info=None):
    w = G.cut()
    g = gains(t)
    E = C.glass_emission(g, np.full((54, 96), 1.0, np.float32))
    bloom = 0.30 * C.blur(E, 10) + 0.45 * C.blur(E, 48)
    img = np.repeat(C.stone()[..., None], 3, 2) + bloom
    fl = 0.22 * look_a.floor_spill(E) + C.deposit_layer(t)
    img[440:] += fl[440:]
    gm = w.inside & ~w.lead
    img[gm] = E[gm] + 0.25 * bloom[gm]
    img[w.lead] = C.LEAD_RGB
    if t >= T.END:
        img[:] = 0
    if info is not None:
        info.update(g=g)
    return C.to8(img)


if __name__ == '__main__':
    for t in map(float, sys.argv[1:]):
        Image.fromarray(render(t)).save(f'/tmp/claude-0/s/643520473045/scratchpad/d_{t:.2f}.png')
