"""Measure onsets / RMS of the unaltered master 10.ogg -> out/measure.json"""
import json, numpy as np, librosa, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
y, sr = librosa.load(f"{ROOT}/.masters/10.ogg", sr=22050, mono=True)
hop = 256
env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
on = librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=hop, units="time", backtrack=False)
envn = env / np.percentile(env, 99.5)
st = [float(min(1.0, envn[int(t * sr / hop)])) for t in on]
rms = librosa.feature.rms(y=y, hop_length=hop)[0]
db = 20 * np.log10(rms + 1e-6)
fr = 24
n = int(len(y) / sr * fr) + 1
tt = np.arange(n) / fr
dbf = np.interp(tt, np.arange(len(db)) * hop / sr, db)
envf = np.interp(tt, np.arange(len(envn)) * hop / sr, envn)
json.dump(dict(dur=len(y) / sr, onsets=[round(float(t), 3) for t in on], strength=[round(s, 3) for s in st],
               db24=[round(float(x), 1) for x in dbf], env24=[round(float(x), 3) for x in envf]),
          open(os.path.join(os.path.dirname(__file__), "out/measure.json"), "w"))
print(len(on), len(y) / sr)
