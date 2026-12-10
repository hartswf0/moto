"""Look up sharper archive.org masters by title (metadata only; downloads are refused by proxy). -> out/work/ia.json"""
import json, os, re, time, urllib.parse, urllib.request
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/work")
p = json.load(open(f"{W}/picks.json")); v = json.load(open(f"{W}/verdicts.json")); m = json.load(open(f"{W}/meta.json"))
ia = json.load(open(f"{W}/ia.json")) if os.path.exists(f"{W}/ia.json") else {}
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "scion-sweep"}), timeout=30))
titles = sorted({p[i]["sourceTitle"] for i in v if v[i]["q"] >= 3 and m.get(i, {}).get("w", 0) < 1000})
for t in titles:
    if t in ia: continue
    base = re.sub(r"\s*\(Part [IVX]+\)|\[|\]|\"", "", t).strip()
    q = f'title:("{base}") AND mediatype:movies'
    try:
        r = get("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode({"q": q, "fl[]": "identifier", "fl[]": "identifier", "rows": 3, "output": "json"}))
        docs = [d["identifier"] for d in r["response"]["docs"]]
        best = None
        for ident in docs[:1]:
            md = get(f"https://archive.org/metadata/{ident}")
            fs = [f for f in md.get("files", []) if str(f.get("name", "")).lower().endswith((".mpeg", ".mp4", ".mpg", ".m4v", ".mov", ".avi"))]
            fs.sort(key=lambda f: -int(f.get("size") or 0))
            if fs: best = dict(item=ident, file=fs[0]["name"], res=f'{fs[0].get("width")}x{fs[0].get("height")}', title=md.get("metadata", {}).get("title"))
        ia[t] = best
    except Exception as e:
        ia[t] = None; print("err", t, e)
    print(t, "->", ia[t]); time.sleep(1)
    json.dump(ia, open(f"{W}/ia.json", "w"), indent=1)
