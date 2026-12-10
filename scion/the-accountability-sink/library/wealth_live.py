"""Live movingimagearchive.com search with cache. usage: python wealth_live.py queries.json  ({tag:[q,...]})"""
import json, sys, os, time, urllib.request
CP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/work/live.json")
cache = json.load(open(CP)) if os.path.exists(CP) else {}
Q = json.load(open(sys.argv[1]))
for tag, qs in Q.items():
    for q in qs:
        if q in cache: continue
        r = {}
        for k in range(4):
            try:
                req = urllib.request.Request("https://www.movingimagearchive.com/api/search",
                    data=json.dumps({"query": q}).encode(), headers={"Content-Type": "application/json", "User-Agent": "scion-sweep"})
                r = json.load(urllib.request.urlopen(req, timeout=60)); break
            except Exception as e:
                print("retry", q, e, flush=True); time.sleep(4 * (k + 1))
        cache[q] = dict(tag=tag, hits=r.get("clips", []))
        json.dump(cache, open(CP, "w")); print(tag, q, len(cache[q]["hits"]), flush=True); time.sleep(2)
