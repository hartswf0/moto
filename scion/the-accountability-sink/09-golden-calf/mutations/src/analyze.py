"""Measure the master once: onsets, RMS at 24 fps, and the glass-bowl resonator bank (look A).
Every shard is a bowl with its own frequency (f ~ 1/area, as a bowl's pitch rises as it shrinks).
Its excitation is the master filtered by a high-Q resonator (scipy iirpeak) at that frequency: the regime
'Resonance' is this filter, not a caption.  Writes out/analysis.npz.  usage (from mutations/): python3 -I src/analyze.py"""
import json, sys, os, numpy as np, librosa
from scipy.signal import iirpeak, lfilter
sys.path.insert(0, os.path.dirname(__file__))
import calf

ROOT = '/home/user/moto/scion/the-accountability-sink'
FPS = 24
Q = 30.0                    # bowl quality factor (genome)
F_LO, F_HI = 98.0, 1568.0   # G2..G6, bowl range (genome)

y, sr = librosa.load(f'{ROOT}/.masters/09.ogg', sr=22050, mono=True)
dur = len(y) / sr
nf = int(dur * FPS) + 1
hop = sr / FPS
idx = (np.arange(nf) * hop).astype(int)


def env(sig):
    sq = sig.astype(np.float64) ** 2
    c = np.concatenate([[0], np.cumsum(sq)])
    a = idx; b = np.minimum(idx + int(hop), len(sig))
    return np.sqrt((c[b] - c[a]) / np.maximum(b - a, 1))


rms = env(y)
o_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=512)
on_fr = librosa.onset.onset_detect(onset_envelope=o_env, sr=sr, hop_length=512, backtrack=False)
on_t = librosa.frames_to_time(on_fr, sr=sr, hop_length=512); on_s = o_env[on_fr] / o_env.max()

S = calf.build_shards()
areas = np.array([s.area for s in S], float)
rank = np.argsort(np.argsort(-areas))          # biggest shard -> lowest bowl
freqs = F_LO * (F_HI / F_LO) ** (rank / (len(S) - 1))
E = np.zeros((len(S), nf), np.float32)
for i, f in enumerate(freqs):
    b, a = iirpeak(f, Q, fs=sr)
    E[i] = env(lfilter(b, a, y))
ref = np.percentile(E, 99)
En = E / ref

# chroma of the master, to check which pitch classes the locked bowls belong to (measured)
chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=512).mean(1)
np.savez_compressed(f'{ROOT}/09-golden-calf/mutations/out/analysis.npz', rms=rms, on_t=on_t, on_s=on_s, freqs=freqs,
                    En=En, ref=ref, chroma=chroma, dur=dur)
print('shards', len(S), 'frames', nf, 'onsets', len(on_t), 'ref', ref)
print('chroma', np.round(chroma / chroma.max(), 2))
