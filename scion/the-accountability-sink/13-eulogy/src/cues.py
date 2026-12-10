"""Measure film-13 cues from the unaltered master -> src/cues.json. Deterministic.
  - the 12 refrain onsets (template match of the ASR-timed line at 61.76 s against the whole master)
  - harmonic mid-band energy per 1/24 s (drives Look B's routine)
Run: python3 -I src/cues.py
"""
import json, os, numpy as np, librosa
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
cues = json.load(open(os.path.join(ROOT, 'cues.json')))['13']
bg = json.load(open(os.path.join(ROOT, 'src', 'beatgrids.json')))['13']
y, sr = librosa.load(os.path.join(ROOT, '.masters', '13.ogg'), sr=22050, mono=True)
H = librosa.effects.harmonic(y, margin=2.0)
hop = 512
C = librosa.feature.chroma_cqt(y=H, sr=sr, hop_length=hop)
M = librosa.feature.mfcc(y=H, sr=sr, hop_length=hop, n_mfcc=13)[1:]
F = np.vstack([C, M / (np.abs(M).max(1, keepdims=True) + 1e-9)])
t = librosa.frames_to_time(np.arange(F.shape[1]), sr=sr, hop_length=hop)
ref = [l for l in cues['lines'] if l['text'].startswith('Tell me')][0]['t0']
# period: autocorrelation of the mid-band harmonic energy after the timed line
S = np.abs(librosa.stft(H, n_fft=2048, hop_length=256)); f = librosa.fft_frequencies(sr=sr, n_fft=2048)
band = S[(f > 250) & (f < 3500)].sum(0); tb = librosa.frames_to_time(np.arange(len(band)), sr=sr, hop_length=256)
seg = band[(tb > 61) & (tb < 100)]; seg = (seg - seg.mean()) / seg.std()
ac = np.correlate(seg, seg, 'full')[len(seg) - 1:]; lag = np.arange(len(ac)) * 256 / sr
sel = (lag > 2) & (lag < 9); period = float(lag[sel][np.argmax(ac[sel])])
i0 = np.searchsorted(t, ref); L = int(period * sr / hop)
T = F[:, i0:i0 + L]; T = (T - T.mean()) / T.std()
sc = np.zeros(F.shape[1] - L)
for i in range(len(sc)):
    X = F[:, i:i + L]; sc[i] = (T * ((X - X.mean()) / (X.std() + 1e-9))).mean()
# walk the grid from the timed line in both directions, snapping to the best local match (+-0.25 s)
def snap(tg):
    a, b = np.searchsorted(t, tg - .25), np.searchsorted(t, tg + .25); b = min(b, len(sc))
    if a >= b: return None, None
    j = a + int(np.argmax(sc[a:b])); return float(t[j]), float(sc[j])
reps = []
k = 0
while True:
    tt, s = snap(ref + k * period)
    if tt is None or s < 0.40: break
    reps.append((tt, s)); k -= 1
k = 1
while True:
    tt, s = snap(ref + k * period)
    if tt is None or s < 0.30 or tt + 1 > bg['duration_s']: break
    reps.append((tt, s)); k += 1
reps.sort()
# the master ends before a full period after the last rep: test the next one with the sung-line part of the template only
Ls = int((ref and 3.7) * sr / hop); Ts = F[:, i0:i0 + Ls]; Ts = (Ts - Ts.mean()) / Ts.std()
tg = reps[-1][0] + period; a, b = np.searchsorted(t, tg - .25), np.searchsorted(t, tg + .25)
best = max(((Ts * ((F[:, j:j + Ls] - F[:, j:j + Ls].mean()) / (F[:, j:j + Ls].std() + 1e-9))).mean(), j) for j in range(a, min(b, F.shape[1] - Ls)))
tail = dict(t=round(float(t[best[1]]), 3), match_line_only=round(float(best[0]), 3))
if best[0] >= 0.30: reps.append((float(t[best[1]]), float(best[0])))
# energy per film frame (24 fps), harmonic mid band, normalised to the master's 99th pct
fps = 24; n = int(np.ceil(bg['duration_s'] * fps))
e = np.interp(np.arange(n) / fps, tb, band); e = e / np.percentile(e, 99)
out = dict(source='src/cues.py (measured from .masters/13.ogg)', sha256=bg['sha256'], duration_s=bg['duration_s'],
           timed_line_t0=ref, refrain_period_s=round(period, 4), refrain_period_beats=round(period / bg['grid']['period_s'], 2),
           final_rep_test=tail, refrain_onsets=[round(a, 3) for a, _ in reps], refrain_match=[round(b, 3) for _, b in reps],
           sections=[[s['t0'], s['t1']] for s in bg['sections']], last_audible_s=bg['ending']['last_audible_s'],
           energy_fps=fps, energy=[round(float(v), 4) for v in e],
           lyric_lines=[[l['t0'], l['t1'], l['text']] for l in cues['lines']])
json.dump(out, open(os.path.join(HERE, 'cues.json'), 'w'))
print('period', period, 'reps', len(reps), out['refrain_onsets'], out['refrain_match'])
