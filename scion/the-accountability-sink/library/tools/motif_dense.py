"""Repair pass: extract every archive shot in motifs.json at 1 fps (t=0,1,2,... plus the last frame) for the content/caricature
check and for in/out verification. Frames -> out/motif/dense/<id8>/f_<ms>.jpg (240 px wide)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{LIB}/out/motif"
D = json.load(open(f"{LIB}/motifs.json"))
extra = sys.argv[1:]  # optional extra ids (full) for candidates not yet in motifs.json
def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip() or 0)
def job(k):
    p = f"{M}/clips/{k}.mp4"; o = f"{M}/dense/{k[:8]}"; os.makedirs(o, exist_ok=True)
    if os.path.exists(f"{o}/done.json"): return k
    d = dur(p); ts = [float(t) for t in range(int(d) + 1) if t < d - 0.05] + [max(0.0, d - 0.08)]
    for t in ts:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1", "-vf", "scale=240:-2", "-q:v", "5", f"{o}/f_{int(t*1000):06d}.jpg"])
    json.dump(dict(dur=d, ts=ts), open(f"{o}/done.json", "w")); return k
ids = [c["id"] for c in D["clips"]] + extra
with ThreadPoolExecutor(6) as ex:
    for n, k in enumerate(ex.map(job, ids)):
        if n % 40 == 0: print(n, k[:8], flush=True)
print("done", len(ids))
