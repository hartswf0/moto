"""Measure every cue the film uses from the master and the aligned lyrics. Nothing hand-timed.
usage: python3 -I src/cues.py MASTER.ogg SLATE_CUES.json  ->  src/cues.json"""
import json, os, sys, re, numpy as np, librosa
HERE = os.path.dirname(os.path.abspath(__file__))
master, slate = sys.argv[1], sys.argv[2]
y, sr = librosa.load(master, sr=22050)
dur = len(y) / sr
_, beats = librosa.beat.beat_track(y=y, sr=sr, units='time')
lines = [l for l in json.load(open(slate))['03']['lines'] if l['timed']]
for l in lines:
    l['text'] = re.sub(r'\s*\(Ow!\)', '', l['text'])           # the "Ow!" is played by the press, not printed
# slams: the four strongest percussive peaks after the first verse, ≥ 3 s apart
_, p = librosa.effects.hpss(y)
r = librosa.feature.rms(y=p, hop_length=256)[0]
t = librosa.frames_to_time(np.arange(len(r)), sr=sr, hop_length=256)
order = np.argsort(-r)
slams = []
for k in order:
    if t[k] < lines[1]['t1'] + 2:
        continue
    if all(abs(t[k] - s) >= 3.0 for s in slams):
        slams.append(float(t[k]))
    if len(slams) == 4:
        break
slams.sort()
# the night shift is seen from the first section boundary after the opening couplet (beatgrids.json)
bg = json.load(open(os.path.join(HERE, '..', '..', 'src', 'beatgrids.json')))['03']
right_in = min(s['t0'] for s in bg['sections'] if s['t0'] > lines[1]['t1'])
words = json.load(open(os.environ.get('ASR', '/dev/null'))) if os.environ.get('ASR') else None
cues = {'duration_s': round(dur, 4), 'beats': [round(float(b), 3) for b in beats], 'lines': lines,
        'slams': [round(s, 3) for s in slams], 'right_in': right_in,
        'masterpiece': lines[1]['t1'] - 0.6}
json.dump(cues, open(os.path.join(HERE, 'cues.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in cues.items() if k != 'beats'}, indent=1))
