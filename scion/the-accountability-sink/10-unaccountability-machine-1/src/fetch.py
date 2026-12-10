"""Download the archive shots used by looks.py into ../out/ (gitignored).  usage: python3 -I src/fetch.py"""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); ROOT = os.path.dirname(FILM)
WANT = ['87ac8277', '9b797003', '4104a81c', '6ba0c937', '3d112400', '134dc0c8', '2544cf7c', 'b3ef2f32']
os.makedirs(os.path.join(FILM, 'out'), exist_ok=True)
for q in json.load(open(os.path.join(ROOT, 'archive', 'shortlist.json')))['10']:
    for h in q['hits']:
        p = os.path.join(FILM, 'out', h['id'] + '.mp4')
        if h['id'][:8] in WANT and not os.path.exists(p):
            subprocess.run(['curl', '-s', '-o', p, h['videoUrl']], check=True)
