"""Repair pass: fetch replacement candidates by probe index -> out/motif/clips + info.json; prints ids. usage: motif_repfetch.py PROBE i j k ..."""
import json, os, subprocess, sys, time
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{LIB}/out/motif"
C = json.load(open(f"{M}/cands.json")); P = json.load(open(f"{M}/probe-{sys.argv[1]}.json")); I = json.load(open(f"{M}/info.json"))
for i in map(int, sys.argv[2:]):
    k = P[i]; c = C[k]; mp = f"{M}/clips/{k}.mp4"
    if not os.path.exists(mp) or os.path.getsize(mp) < 5000:
        subprocess.run(["curl", "-s", "-m", "120", "-o", mp, c["videoUrl"]]); time.sleep(0.5)
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", mp], capture_output=True, text=True).stdout or "{}")
    s = (r.get("streams") or [{}])[0]; d = float(r.get("format", {}).get("duration", 0) or 0)
    m = max(0.0, min(d - 0.1, (c.get("matchTimestampSeconds") or c["startSeconds"]) - c["startSeconds"]))
    I[k] = dict(w=s.get("width"), h=s.get("height"), dur=round(d, 2), match_off=round(m, 2))
    print(i, k, c["sourceTitle"][:40], I[k])
json.dump(I, open(f"{M}/info.json", "w"))
