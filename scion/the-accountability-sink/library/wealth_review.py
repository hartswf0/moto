"""Build numbered thumbnail review sheets from candidate pools (CLIP + live), deduped.
usage: python wealth_review.py TAG [TAG...] -> out/work/rev-<TAG>.jpg + out/work/cand.json"""
import json, sys, os, hashlib, urllib.request, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
L = os.path.dirname(os.path.abspath(__file__)); W = f"{L}/out/work"; T = f"{L}/out/thumbs"
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
def pools():
    P = {}
    for fn in os.listdir(W):
        if fn.startswith("clip") and fn.endswith(".json"):
            for tag, hs in json.load(open(f"{W}/{fn}")).items(): P.setdefault(tag, []).extend(hs)
    if os.path.exists(f"{W}/live.json"):
        for q, v in json.load(open(f"{W}/live.json")).items(): P.setdefault(v["tag"], []).extend(dict(h, q=q) for h in v["hits"])
    return P
def thumb(h):
    p = f"{T}/{h['id']}.jpg"
    if not os.path.exists(p):
        try: open(p, "wb").write(urllib.request.urlopen(urllib.request.Request(h["thumbnailUrl"], headers={"User-Agent": "scion-sweep"}), timeout=60).read())
        except Exception: return None
    return p
cand = json.load(open(f"{W}/cand.json")) if os.path.exists(f"{W}/cand.json") else {}
P = pools(); maxn = int(os.environ.get("MAXN", 60))
for tag in sys.argv[1:]:
    seen, hs = set(), []
    for h in P.get(tag, []):
        k = (h.get("sourceSlug"), round(h.get("startSeconds", 0)))
        if h["id"] in seen or k in seen: continue
        seen |= {h["id"], k}; hs.append(h)
    hs = hs[:maxn]
    with cf.ThreadPoolExecutor(12) as ex: paths = list(ex.map(thumb, hs))
    cols, tw, th = 6, 256, 160; rows = (len(hs) + cols - 1) // cols
    im = Image.new("RGB", (cols * tw, rows * th), (10, 10, 10)); d = ImageDraw.Draw(im)
    for i, (h, p) in enumerate(zip(hs, paths)):
        x, y = (i % cols) * tw, (i // cols) * th
        if p:
            try:
                t = Image.open(p).convert("RGB"); t.thumbnail((tw - 4, th - 22)); im.paste(t, (x + 2, y + 2))
            except Exception: pass
        d.text((x + 3, y + th - 19), f"{i} {h.get('sourceTitle','')[:24]} {h.get('sourceYear','')}", font=F, fill=(255, 220, 120))
        cand[f"{tag}:{i}"] = h
    im.save(f"{W}/rev-{tag}.jpg", quality=80); print(tag, len(hs))
json.dump(cand, open(f"{W}/cand.json", "w"))
