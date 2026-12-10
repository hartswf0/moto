"""Download the archive shots used by the look sheet into out/ (gitignored). Idempotent."""
import json, os, subprocess, shutil
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'out')
LAB = '/home/user/cineosis-lab/lab/clips'
sl = json.load(open(os.path.join(ROOT, 'archive/shortlist.json')))['01']
hits = {h['id']: h for g in sl for h in g['hits']}
extra = os.path.join(HERE, 'src', 'extra_shots.json')
if os.path.exists(extra):
    for h in json.load(open(extra)):
        hits[h['id']] = h
WANT = json.load(open(os.path.join(HERE, 'src', 'shots.json')))
os.makedirs(OUT, exist_ok=True)
for role, sid in WANT.items():
    h = hits[sid]
    dst = os.path.join(OUT, sid + '.mp4')
    if os.path.exists(dst) and os.path.getsize(dst) > 1000:
        continue
    loc = os.path.join(LAB, sid + '.mp4')
    if os.path.exists(loc):
        shutil.copy(loc, dst)
    else:
        subprocess.run(['curl', '-sfL', '-o', dst, h['videoUrl']], check=True)
    print(role, sid, os.path.getsize(dst))
