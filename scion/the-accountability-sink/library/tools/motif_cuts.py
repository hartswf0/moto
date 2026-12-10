"""Repair pass: scene-cut detection per archive shot (ffmpeg scene score > 0.3) -> out/motif/scenecuts.json {id: [t,...]}"""
import json, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{LIB}/out/motif"
D = json.load(open(f"{LIB}/motifs.json")); P = f"{M}/scenecuts.json"; R = json.load(open(P)) if os.path.exists(P) else {}
def job(k):
    r = subprocess.run(["ffmpeg", "-i", f"{M}/clips/{k}.mp4", "-vf", "select='gt(scene,0.3)',showinfo", "-f", "null", "-"], capture_output=True, text=True)
    return k, [round(float(x), 2) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
with ThreadPoolExecutor(6) as ex:
    for k, ts in ex.map(job, [e["id"] for e in D["clips"] if e["id"] not in R]): R[k] = ts
json.dump(R, open(P, "w")); print(len(R))
