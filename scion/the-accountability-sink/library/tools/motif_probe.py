"""Focused probe: python motif_probe.py NAME 'q1' 'q2' ... -> out/motif/probe-NAME.jpg (API + CLIP hits, numbered); merges into cands.json"""
import json, os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motif_gather as G, motif_review as R
LIB = G.LIB
name, qs = sys.argv[1], sys.argv[2:]
cands = json.load(open(f"{LIB}/out/motif/cands.json"))
ci = G.clip_index(qs, k=24)
seen, items = set(), []
for q in qs:
    for via, hits in (("api", G.api(q)), ("clip", ci[q])):
        for h in hits:
            e = cands.setdefault(h["id"], dict(h, tags={}, queries=[])); e["queries"].append(f"{via}:{q}")
            if h["id"] not in seen: seen.add(h["id"]); items.append((h["id"], e))
json.dump(cands, open(f"{LIB}/out/motif/cands.json", "w"))
for k, e in items:
    p = f"{LIB}/out/thumbs/{k}.jpg"
    if not os.path.exists(p) and e.get("thumbnailUrl"): subprocess.run(["curl", "-s", "-m", "30", "-o", p, e["thumbnailUrl"]])
json.dump([k for k, _ in items], open(f"{LIB}/out/motif/probe-{name}.json", "w"))
for j in range(0, len(items), 96):
    R.grid(name, items[j:j+96], j, f"{LIB}/out/motif/probe-{name}-{j//96}.jpg")
print(len(items))
