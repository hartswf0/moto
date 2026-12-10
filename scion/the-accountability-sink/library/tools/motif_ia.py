"""archive.org metadata lookup for sharper masters of motif sources (reuses wealth's out/work/ia.json); one download attempt per item."""
import json, os, re, sys, time, subprocess, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motif_verdicts as MV
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{LIB}/out/motif"
K = json.load(open(f"{M}/vkeys.json")); C = json.load(open(f"{M}/cands.json")); I = json.load(open(f"{M}/info.json"))
wia = json.load(open(f"{LIB}/out/work/ia.json")) if os.path.exists(f"{LIB}/out/work/ia.json") else {}
ia = json.load(open(f"{M}/ia.json")) if os.path.exists(f"{M}/ia.json") else {}
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "scion-sweep"}), timeout=30))
titles = sorted({C[K[i]]["sourceTitle"] for i in MV.V if I[K[i]]["w"] < 1000})
for t in titles:
    if t in ia: continue
    if t in wia: ia[t] = wia[t]; continue
    base = re.sub(r"\s*\((Part|Pt|Reel)[^)]*\)|\[|\]|\"|:", " ", t).strip(); base = re.sub(r"\s+", " ", base)[:80]
    try:
        r = get("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode({"q": f'title:("{base}") AND mediatype:movies', "fl[]": "identifier", "rows": 3, "output": "json"}))
        docs = [d["identifier"] for d in r["response"]["docs"]]; best = None
        for ident in docs[:1]:
            md = get(f"https://archive.org/metadata/{ident}")
            fs = [f for f in md.get("files", []) if str(f.get("name", "")).lower().endswith((".mpeg", ".mp4", ".mpg", ".m4v", ".mov", ".avi"))]
            fs.sort(key=lambda f: -int(f.get("size") or 0))
            if fs: best = dict(item=ident, file=fs[0]["name"], res=f'{fs[0].get("width")}x{fs[0].get("height")}', title=md.get("metadata", {}).get("title"))
        ia[t] = best
    except Exception as e:
        ia[t] = None; print("err", t, e)
    print(t, "->", ia[t]); time.sleep(1)
    json.dump(ia, open(f"{M}/ia.json", "w"), indent=1)
# one download try per item
tried = json.load(open(f"{M}/ia-tried.json")) if os.path.exists(f"{M}/ia-tried.json") else {}
for t, b in ia.items():
    if not b or b["item"] in tried: continue
    u = f"https://archive.org/download/{b['item']}/{urllib.parse.quote(b['file'])}"
    r = subprocess.run(["curl", "-sL", "-r", "0-2047", "-m", "30", "-o", "/dev/null", "-w", "%{http_code}", u], capture_output=True, text=True)
    tried[b["item"]] = r.stdout.strip() or "fail"; print("try", b["item"], tried[b["item"]])
    json.dump(tried, open(f"{M}/ia-tried.json", "w"), indent=1)
json.dump(ia, open(f"{M}/ia.json", "w"), indent=1)
