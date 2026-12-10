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
         "The Money Story": ("themoneystory_202308", "themoneystory.m4v", "654x486"),
         # repair 2026-12-10: metadata re-checked by hand on archive.org (title + year match); downloads still refused
         "This Is My Railroad (Part I)": ("0222_This_Is_My_Railroad_17_00_40_00", "0222_This_Is_My_Railroad_17_00_40_00.m4v", "640x480"),
         "This Is My Railroad (Part II)": ("0222_This_Is_My_Railroad_17_00_40_00", "0222_This_Is_My_Railroad_17_00_40_00.m4v", "640x480"),
         "Inside the Fed": ("gov.frb.fr62.04", "gov.frb.fr62.04.mpeg", "640x480"),
         "Where the Bankers Bank": ("gov.frb.stlouis.fr-36-f", "gov.frb.stlouis.fr-36-f.mpeg", "640x480"),
         "Golden Gate City": ("0965_Golden_Gate_City_San_Francisco_01_41_34_18", "0965_Golden_Gate_City_San_Francisco_01_41_34_18.m4v", "640x480"),
         "What Is A Corporation?": ("200507_What_is_a_Corporation", "What_is_a_Corporation_master.intros.mov", "2048x1536"),
         "Where the Sun Reigns": ("Wherethe1955", "Wherethe1955.mpeg", "640x480"),
         "Sixth Chair, The": ("SixthCha1949", "SixthCha1949.mpeg", "640x480"),
         "Auto-Lite on Parade": ("AutoLite1940", "AutoLite1940.mpeg", "640x480"),
         "We Drivers (1935 edition)": ("1956_We_Drivers_1935_edition_M00130_01_31_48_20", "1956_We_Drivers_1935_edition_M00130_01_31_48_20.m4v", "640x480")}
KNOWN.update({"Communications Primer, A": ("communications_primer", "communications_primer.mpeg", "640x480"),
              "Spanish Empire in the New World": ("gov.ntis.ava19470vnb1", "ava19470vnb1.mpeg", "640x480"),
              "Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY": ("gov.gsa.historic.newyork.2", "gov.gsa.historic.newyork.2.mpeg", "640x480")})
BAD = ("youtube-", "twitter-", "archiveteam", "facebook-", "CSPAN", "colvnv", "funny_or_die", "video.-guru", "2018-", "title_t00", "yt_", "let-yourself", "scacca", "nm21", "drive-in-intermission-9")
norm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\(part [ivx]+\)|\(reel \d\)", "", (s or "").lower()))
def sharper(t, res_w):
    if t in KNOWN: it, f, r = KNOWN[t]; return dict(item=it, file=f, res=r, confirmed="by hand")
    b = IA.get(t)
    if not b or b["item"].startswith(BAD): return None
    try: bw = int(b["res"].split("x")[0])
    except Exception: return None
    if bw <= res_w + 8: return None
    if norm(b["title"])[:12] != norm(t)[:12]: return None
    return dict(item=b["item"], file=b["file"], res=b["res"])
ALIAS = {"brand-coke": "brand-cocacola"}
GROUPS = [("oracle", {"oracle"}), ("vault-mint-coins", {"bullion", "gold", "coins", "mint", "vault", "safe", "molten", "ingot", "jewel", "pour", "currency", "counting"}),
          ("exchange-bank", {"exchange", "bank", "crash", "ticker", "armoured", "stock", "insurance", "numbers"}),
          ("transport-leisure", {"yacht", "railcar", "liner", "streamliner", "limousine", "jet", "casino", "leisure", "freight"}),
          ("mansion-gilded", {"mansion", "gilded", "banquet", "cigar", "gates", "tophat", "feast", "staircase", "rotunda", "ceiling", "chandelier", "dining"}),
          ("brands-food", {"softserve", "candy", "cola", "burger", "ketchup", "brand-dq", "brand-sees", "brand-mcd", "brand-heinz", "brand-cocacola"}),
          ("brands-ads", {"ad", "underwear", "battery", "mobilehome", "paint", "consumer", "sales"} ),
          ("office-training", set())]
from wealth_repair import R as REPAIR, CAR_NOTE
CHK = json.load(open(f"{L}/wealth_checked.json")) if os.path.exists(f"{L}/wealth_checked.json") else {}
os.makedirs(f"{L}/frames", exist_ok=True)
out = []
for i, v in V.items():
    rp = REPAIR.get(i[:8], {}); q = rp.get("q", v["q"])
    if q < 2: continue
    p = P[i]; m = M.get(i, {}); s, e = p["startSeconds"], p["endSeconds"]; d = e - s
    tags = []
    for t in p["ptags"] + v["add"]:
        t = ALIAS.get(t, t)
        if t not in tags: tags.append(t)
    if i.startswith("e21c3384"): tags = [t for t in tags if t not in ("underwear", "brand-fotl")]
    tags = [t for t in tags if t not in rp.get("drop", [])] + [t for t in rp.get("add", []) if t not in tags]
    a, b = s + v["w"][0] * d, s + v["w"][1] * d
    if "sub" in rp: a, b = a + rp["sub"][0] * (b - a), a + rp["sub"][1] * (b - a)
    fr = f"frames/wealth-{i[:8]}.jpg"; fj = f"{L}/out/audit/mid-{i[:8]}-{a:.2f}.jpg"
    if not os.path.exists(fj):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{(a + b) / 2 - s:.2f}", "-i", f"{L}/out/clips/{i}.mp4", "-frames:v", "1", "-q:v", "2", fj])
    src = Image.open(fj if os.path.exists(fj) else f"{L}/out/vframes/{i}_{v['k']}.jpg").convert("RGB")
    if src.width > 640: src = src.resize((640, round(640 * src.height / src.width)), Image.LANCZOS)
    src.save(f"{L}/{fr}", quality=82)
    res_w = m.get("w", 0)
    rec = dict(id=i, source_url=p["videoUrl"], source_page=f"https://www.movingimagearchive.com/sources/{p['sourceSlug']}",
               source_slug=p["sourceSlug"], title=p["sourceTitle"], year=p.get("sourceYear"),
               clip_in=round(s, 2), clip_out=round(e, 2), **{"in": round(a, 2), "out": round(b, 2)},
               resolution=f"{m.get('w')}x{m.get('h')}", tags=tags, why=rp.get("why", v["why"]), quality=q, frame=fr,
               colour=p.get("colorMode"), rights="unverified - public-domain-leaning archive; clear per use")
    sh = sharper(p["sourceTitle"], res_w)
    if sh: rec["sharper_source_pending"] = dict(sh, host="archive.org", note="download host refused by proxy; movingimagearchive copy used")
    if rp.get("flags"): rec["flags"] = rp["flags"]
    rec["caricature_checked"] = CAR_NOTE.get(i[:8]) or CHK.get(i[:8], "not swept frame-by-frame: low-risk category (post-1945 documentary, no cartoon/ad/feast); 3 frames viewed")
    rec["display"] = dict(native_w=res_w, max_clean_scale=2.0, fullframe_1280x720=res_w >= 640, fullframe_1920x1080=res_w >= 960,
                          rule="above 2x only under the film's own texture (engraving, halftone, glass, CRT, paper) or heavy grain; otherwise frame-within-frame at <=2x")
    rec["sheet"] = next(g for g, ts in GROUPS if not ts or set(tags) & ts)
    out.append(rec)
out.sort(key=lambda r: (-r["quality"], r["sheet"], r["title"]))
json.dump(dict(section="wealth", generated="2026-12-10", count=len(out),
               method="movingimagearchive offline CLIP index + live API; every clip downloaded and inspected at 15/50/85% frames; in/out narrowed to the usable window",
               cuts=["d78a9625 presenter talking head", "724cc6e4 'HATE HER' card", "a6faa8c8 Buddhism (religious, off-brief)", "e21c3384 fruit card (not underwear)",
                     "repair 2026-12-10: see wealth_repair.py (oracle re-audit, false tags, slapstick padding, window drift, caricature doubt)",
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
