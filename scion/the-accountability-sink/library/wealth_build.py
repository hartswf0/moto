"""Build library/wealth.json, frames/wealth-*.jpg and sheet-wealth-*.jpg from verified verdicts (q>=2)."""
import json, os, re, subprocess
from PIL import Image, ImageDraw, ImageFont
L = os.path.dirname(os.path.abspath(__file__)); W = f"{L}/out/work"
P = json.load(open(f"{W}/picks.json")); V = json.load(open(f"{W}/verdicts.json")); M = json.load(open(f"{W}/meta.json"))
IA = json.load(open(f"{W}/ia.json")) if os.path.exists(f"{W}/ia.json") else {}
# hand-confirmed Prelinger masters (metadata checked; download host refused by proxy)
KNOWN = {"Using the Bank": ("Usingthe1947", "Usingthe1947.mpeg", "640x480"),
         "Working Dollars": ("WorkingD1957", "WorkingD1957.mpeg", "640x480"),
         "What Makes Us Tick": ("WhatMake1952", "WhatMake1952.mpeg", "640x480"),
         "The Money Story": ("themoneystory_202308", "themoneystory.m4v", "654x486")}
BAD = ("youtube-", "twitter-", "archiveteam", "facebook-", "CSPAN", "colvnv", "funny_or_die", "video.-guru", "2018-", "title_t00", "yt_", "let-yourself", "scacca", "nm21", "drive-in-intermission-9")
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\(part [ivx]+\)|\(reel \d\)", "", (s or "").lower()))
def sharper(t, res_w):
    if t in KNOWN: it, f, r = KNOWN[t]; return dict(item=it, file=f, res=r)
    b = IA.get(t)
    if not b or b["item"].startswith(BAD): return None
    try: bw = int(b["res"].split("x")[0])
    except Exception: return None
    if bw <= res_w + 8: return None
    if norm(b["title"])[:12] != norm(t)[:12]: return None
    return dict(item=b["item"], file=b["file"], res=b["res"])
ALIAS = {"brand-coke": "brand-cocacola"}
GROUPS = [("oracle", {"oracle"}), ("vault-mint-coins", {"gold", "coins", "mint", "vault", "safe", "molten", "ingot", "jewel", "pour", "currency", "counting"}),
          ("exchange-bank", {"exchange", "bank", "crash", "ticker", "armoured", "stock", "insurance"}),
          ("transport-leisure", {"yacht", "railcar", "streamliner", "limousine", "jet", "casino", "leisure", "freight"}),
          ("mansion-gilded", {"mansion", "gilded", "banquet", "cigar", "gates", "skyscraper", "tophat", "feast"}),
          ("brands-food", {"softserve", "candy", "cola", "burger", "ketchup", "brand-dq", "brand-sees", "brand-mcd", "brand-heinz", "brand-cocacola"}),
          ("brands-ads", {"ad", "underwear", "battery", "mobilehome", "paint", "consumer", "sales"} ),
          ("office-training", set())]
os.makedirs(f"{L}/frames", exist_ok=True)
out = []
for i, v in V.items():
    if v["q"] < 2: continue
    p = P[i]; m = M.get(i, {}); s, e = p["startSeconds"], p["endSeconds"]; d = e - s
    tags = []
    for t in p["ptags"] + v["add"]:
        t = ALIAS.get(t, t)
        if t not in tags: tags.append(t)
    if i.startswith("e21c3384"): tags = [t for t in tags if t not in ("underwear", "brand-fotl")]
    src = Image.open(f"{L}/out/vframes/{i}_{v['k']}.jpg").convert("RGB")
    if src.width > 640: src = src.resize((640, round(640 * src.height / src.width)), Image.LANCZOS)
    fr = f"frames/wealth-{i[:8]}.jpg"; src.save(f"{L}/{fr}", quality=82)
    res_w = m.get("w", 0)
    rec = dict(id=i, source_url=p["videoUrl"], source_page=f"https://www.movingimagearchive.com/sources/{p['sourceSlug']}",
               source_slug=p["sourceSlug"], title=p["sourceTitle"], year=p.get("sourceYear"),
               clip_in=round(s, 2), clip_out=round(e, 2), **{"in": round(s + v["w"][0] * d, 2), "out": round(s + v["w"][1] * d, 2)},
               resolution=f"{m.get('w')}x{m.get('h')}", tags=tags, why=v["why"], quality=v["q"], frame=fr,
               colour=p.get("colorMode"), rights="unverified - public-domain-leaning archive; clear per use")
    sh = sharper(p["sourceTitle"], res_w)
    if sh: rec["sharper_source_pending"] = dict(sh, host="archive.org", note="download host refused by proxy; movingimagearchive copy used")
    rec["sheet"] = next(g for g, ts in GROUPS if not ts or set(tags) & ts)
    out.append(rec)
out.sort(key=lambda r: (-r["quality"], r["sheet"], r["title"]))
json.dump(dict(section="wealth", generated="2026-12-10", count=len(out),
               method="movingimagearchive offline CLIP index + live API; every clip downloaded and inspected at 15/50/85% frames; in/out narrowed to the usable window",
               cuts=["d78a9625 presenter talking head", "724cc6e4 'HATE HER' card", "a6faa8c8 Buddhism (religious, off-brief)", "e21c3384 fruit card (not underwear)",
                     "avoided by source: De Joodsche invalide 1939 (antisemitic wealth trope risk), Out West 1918 (racist content), Brotherhood of Man, 'Eskimo' popsicle mascot, WTC / 9-11 frames in Open and Operating"],
               clips=out), open(f"{L}/wealth.json", "w"), indent=1)
# contact sheets
try: F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 12); FB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 13)
except Exception: F = FB = ImageFont.load_default()
TW, TH, C = 256, 192, 6
for g, _ in GROUPS:
    rs = [r for r in out if r["sheet"] == g]
    rows = (len(rs) + C - 1) // C; cw, ch = TW + 8, TH + 48
    im = Image.new("RGB", (C * cw + 8, rows * ch + 40), (14, 14, 14)); dr = ImageDraw.Draw(im)
    dr.text((10, 10), f"WEALTH / {g.upper()}  {len(rs)} clips  (q=quality 1-5, in-out seconds)", fill=(240, 200, 90), font=FB)
    for n, r in enumerate(rs):
        x, y = 8 + (n % C) * cw, 40 + (n // C) * ch
        t = Image.open(f"{L}/{r['frame']}"); t.thumbnail((TW, TH)); im.paste(t, (x + (TW - t.width) // 2, y + (TH - t.height) // 2))
        col = (255, 215, 0) if r["quality"] >= 5 else (230, 230, 230) if r["quality"] == 4 else (150, 150, 150)
        dr.text((x, y + TH + 2), f"{r['id'][:8]} q{r['quality']} {r['resolution']} {r['in']:.0f}-{r['out']:.0f}s", fill=col, font=F)
        dr.text((x, y + TH + 16), f"{r['title'][:26]} {r['year'] or ''}"[:34], fill=(170, 200, 255), font=F)
        dr.text((x, y + TH + 30), ",".join(r["tags"])[:34], fill=(140, 220, 140), font=F)
    fn = f"{L}/sheet-wealth-{g}.jpg"
    for q in (80, 70, 60, 50, 40):
        im.save(fn, quality=q, optimize=True)
        if os.path.getsize(fn) <= 600_000: break
    print(fn, len(rs), os.path.getsize(fn) // 1024, "KB q", q)
print(len(out), "clips")
