"""Measure the reel passage of track 10 from the master: ASR word starts (faster-whisper small.en) on 186-202 s,
librosa onset peaks and section loudness on 186-250 s. Writes reel/measure.json. usage: python3 -I reel/measure.py"""
import os, json, numpy as np, librosa
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
MASTER = os.path.join(ROOT, '.masters', '10.ogg')
out = {}
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=4)
words = []
for off, d in [(186.0, 16)]:
    y, _ = librosa.load(MASTER, sr=16000, offset=off, duration=d)
    segs, _ = m.transcribe(y, word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    for s in segs:
        for w in s.words:
            words.append([round(w.start + off, 2), round(w.end + off, 2), round(w.probability, 2), w.word.strip()])
out['words'] = words
T0, D = 186.0, 64.0
y, sr = librosa.load(MASTER, sr=22050, offset=T0, duration=D)
hop = 512
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
pk = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units='frames', backtrack=False)
tt = librosa.frames_to_time(pk, sr=sr, hop_length=hop) + T0
st = env[pk] / env.max()
out['onsets'] = [[round(float(a), 3), round(float(b), 3)] for a, b in zip(tt, st)]
rms = librosa.feature.rms(y=y, hop_length=hop)[0]
db = 20 * np.log10(rms + 1e-9)
out['db_per_s'] = [[round(T0 + i, 1), round(float(db[int(i * sr / hop):int((i + 1) * sr / hop)].mean()), 1)] for i in range(int(D))]
json.dump(out, open(os.path.join(HERE, 'measure.json'), 'w'), indent=0)
for w in words: print(w)
print('strong onsets', [o for o in out['onsets'] if o[1] > 0.35])
print(out['db_per_s'])
