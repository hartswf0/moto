"""Beat grid + section map for every master of THE ACCOUNTABILITY SINK.

usage: python3 -I src/analyze.py AUDIO_DIR OUT.json
AUDIO_DIR holds 01.ogg … 13.ogg in sequence.json order (the masters, unaltered).
Everything written is measured from the audio; nothing is hand-set.
"""
import json, sys, hashlib, numpy as np, librosa

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def analyse(path, n_sections):
    y, sr = librosa.load(path, sr=22050, mono=True)
    dur = len(y) / sr
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units='frames')
    tempo = float(np.atleast_1d(tempo)[0])
    bt = librosa.frames_to_time(beats, sr=sr)
    # fit a straight grid t = t0 + P*b (the films are locked to this, as in the BOXBACK films)
    b = np.arange(len(bt))
    P, t0 = np.polyfit(b, bt, 1) if len(bt) > 8 else (60 / tempo, 0.0)
    resid = bt - (t0 + P * b)
    # loudness per beat
    rms = librosa.feature.rms(y=y)[0]
    rt = librosa.frames_to_time(np.arange(len(rms)), sr=sr)
    db = 20 * np.log10(np.maximum(rms, 1e-6))
    # sections: agglomerative on stacked chroma + mfcc, beat-synchronous
    C = librosa.feature.chroma_cqt(y=y, sr=sr)
    M = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    F = np.vstack([librosa.util.normalize(C), librosa.util.normalize(M)])
    Fs = librosa.util.sync(F, beats)
    k = max(2, min(n_sections, Fs.shape[1] // 8))
    bounds = librosa.segment.agglomerative(Fs, k)
    bound_t = sorted(set([0.0] + [float(bt[min(i, len(bt) - 1)]) for i in bounds[1:]] + [dur]))
    sections = []
    for a, c in zip(bound_t[:-1], bound_t[1:]):
        m = (rt >= a) & (rt < c)
        sections.append({'t0': round(a, 3), 't1': round(c, 3),
                         'beat0': round((a - t0) / P, 2), 'beat1': round((c - t0) / P, 2),
                         'mean_db': round(float(db[m].mean()), 1) if m.any() else None})
    # vocal-presence proxy: harmonic energy in 300–3400 Hz relative to the track median
    H = np.abs(librosa.stft(librosa.effects.harmonic(y)))
    f = librosa.fft_frequencies(sr=sr)
    band = H[(f > 300) & (f < 3400)].sum(0)
    band = band / (np.median(band) + 1e-9)
    # ending: last 250 ms (a hard cut = still loud in the final 250 ms, i.e. no fade) vs the 2 s before it, to measure the hard cuts
    tail = db[rt > dur - 0.25].mean(); pre = db[(rt > dur - 2.25) & (rt <= dur - 0.25)].mean()
    return {
        'duration_s': round(dur, 3), 'tempo_bpm': round(60 / P, 3),
        'grid': {'t0': round(float(t0), 4), 'period_s': round(float(P), 5),
                 'beats': int(len(bt)), 'max_abs_resid_ms': round(float(np.abs(resid).max() * 1000), 1),
                 'p95_abs_resid_ms': round(float(np.percentile(np.abs(resid), 95) * 1000), 1)},
        'beat_times': [round(float(x), 3) for x in bt],
        'sections': sections,
        'vocal_proxy_per_2s': [round(float(band[(librosa.frames_to_time(np.arange(len(band)), sr=sr) // 2) == i].mean()), 2)
                               for i in range(int(dur // 2) + 1)],
        'ending': {'tail_db': round(float(tail), 1), 'pre_db': round(float(pre), 1),
                   'hard_cut': bool(pre > -45 and tail - pre > -9),
                   'last_audible_s': round(float(rt[db > -60].max()), 3) if (db > -60).any() else None},
        'loudness_db_mean': round(float(db.mean()), 1),
    }

if __name__ == '__main__':
    d, out = sys.argv[1], sys.argv[2]
    res = {}
    for n in range(1, 14):
        p = f'{d}/{n:02d}.ogg'
        r = analyse(p, n_sections=10 if n not in (3,) else 4)
        r['sha256'] = sha(p)
        res[f'{n:02d}'] = r
        print(n, r['duration_s'], r['tempo_bpm'], r['grid']['p95_abs_resid_ms'], r['ending'], len(r['sections']), flush=True)
    json.dump(res, open(out, 'w'), indent=1)
