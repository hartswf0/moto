"""Build library/motifs.json, frames/motif-<id8>.jpg and sheet-motif-*.jpg from verdicts."""
import json, os, re, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motif_verdicts as MV
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{LIB}/out/motif"
K = json.load(open(f"{M}/vkeys.json")); C = json.load(open(f"{M}/cands.json")); I = json.load(open(f"{M}/info.json"))
P = json.load(open(f"{M}/picks.json")); IA = json.load(open(f"{M}/ia.json")); TRIED = json.load(open(f"{M}/ia-tried.json"))
CUT = {128: "Out West (1918) - source carries racist content elsewhere; cut whole source as the wealth pass did",
       # repair pass (critic, 2026-12-10), verified on the 1-fps dense sheets (library/dense/):
       193: "Wathen World's Fair 1939-40 amateur film - frames 0-1.3 s of the window are Frank Buck's 'JUNGLELAND' stage (Black performers in 'tribal' costume and face paint, a white man in a pith helmet): colonial human-zoo exhibition imagery. Whole source cut",
       194: "Wathen World's Fair 1939-40 amateur film - same 'Jungleland' attraction ('exotic' turbaned camel handler). Whole source cut",
       6: "De Joodsche invalide (1939) - source dropped entirely: a film of the Amsterdam Jewish invalids' hospital whose residents were deported in 1943; a boiling pot / typing insert from it must never sit in a money-and-slow-boil album",
       16: "The Penwiper (1926) - the clay figures are long-beaked birds, not frogs",
       169: "Getting Acquainted With Engineering - a drawn classroom with seated figures, not an empty chair",
       176: "16mm Projector: Operating Technique - a man setting out chairs, not an empty chair",
       165: "Hearing - Transportation, HUD (FY2010) - people stand or walk in every 1-fps frame (0-58 s); no empty window (cropping to the lower half would leave only the witness table)",
       167: "Subcommittee on Contracting hearing room filling up - people in every frame; not an empty chair",
       181: "Moonwalk One camels - dominated by kneeling blanketed people, camels barely legible in the dusk",
       208: "Just Imagine (1930) - the 'coins' are rings and discs, not coins"}
JOODSCHE_ALL = True  # repair: every De Joodsche invalide clip is cut by source (see CUT[6])
TAGMAP = {"FROG": "frog", "SINK": "sink", "WORKERS": "workers", "LITTLE HOUSE": "littlehouse", "LITTLE_HOUSE": "littlehouse",
          "CLOCKS": "clock", "EMPTY_CHAIRS": "empty-chair", "CAMELS": "camel", "COINS": "coins"}
SUB = [("frog", r"\bfrog|\btoad|tadpole"), ("pot", r"\bpot\b|saucepan|\bpan\b|boil"), ("water", r"water|flood|spillway|weir|hose|pump"),
       ("drain", r"drain|funnel|pipe mouth|culvert"), ("pipes", r"pipe|penstock|plumbing|tunnel"), ("flood", r"flood"),
       ("faucet", r"\btaps?\b|faucet|basin|washstand|\bsinks?\b(?!')"), ("water-tower", r"water tower|water tank|tank on"), ("dam", r"\bdam\b|spillway|penstock"),
       ("hands", r"(?<!sweep )\bhands?\b(?![- ]pump| at \d)"), ("line", r"assembly line|\bline\b|rows of women|factory"), ("timeclock", r"time.?clock|time card|clocking"),
       ("switchboard", r"switchboard|telephone operator|toll|jack field|\bjacks\b"), ("typing", r"typ(ing|ewriter)"), ("miners", r"miner|\bmine\b|swinging a pick"),
       ("railroad", r"\brail(road|way|s)?\b|railroad|section gang|\btrack (crew|worker)|on the track|on the rails"), ("shift", r"shift"), ("mobilehome", r"trailer|mobile home"), ("suburb", r"tract|subdivision|suburb|row-houses|identical"),
       ("shack", r"shack"), ("hearing", r"hearing|dais|committee"), ("cartoon", r"cartoon|animated|claymation|drawn"),
       ("silhouette", r"silhouette"), ("brand", r"cigarette pack|brand camel"), ("widow", r"widow|palm|offering")]
def sim(a, b):
    ta = set(re.findall(r"[a-z]{3,}", (a or "").lower())); tb = set(re.findall(r"[a-z]{3,}", (b or "").lower()))
    return len(ta & tb) / max(1, len(ta))
os.makedirs(f"{LIB}/frames", exist_ok=True)
out, cuts = [], []
for i, (q, fr, use, extra, win) in sorted(MV.V.items()):
    k = K[i]; c = C[k]; inf = I[k]
    if i in CUT: cuts.append(f"{k[:8]} {CUT[i]}"); continue
    if JOODSCHE_ALL and "Joodsche" in C[k]["sourceTitle"]: cuts.append(f"{k[:8]} {CUT[6]}"); continue
    dur = inf["dur"]; t = fr if isinstance(fr, float) else [dur * .15, inf["match_off"], dur * .85][fr]
    a, b = win if win else (0.0, dur)
    if not win:  # usable window: around the checked frame, whole shot if short
        a, b = (0.0, dur) if dur <= 12 else (max(0.0, t - 5), min(dur, t + 5))
    fp = f"frames/motif-{k[:8]}.jpg"
    if not os.path.exists(f"{LIB}/{fp}"):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", f"{M}/clips/{k}.mp4", "-frames:v", "1",
                        "-vf", "scale='min(640,iw)':-2", "-q:v", "4", f"{LIB}/{fp}"])
    tags = []
    for T in P[k] + extra: 
        tt = TAGMAP.get(T, T.lower());  tags += [tt] if tt not in tags else []
    if "littlehouse" in tags and "LITTLE HOUSE" in extra: pass
    for name, rx in SUB:
        if name == "widow" and "coins" not in tags: continue
        if re.search(rx, use.replace("accountability sink", "").replace("Master Hands", ""), re.I) and name not in tags: tags.append(name)
    s0 = c["startSeconds"]
    e = dict(id=k, source_url=c["videoUrl"], source_page=f"https://www.movingimagearchive.com/sources/{c['sourceSlug']}",
             source_slug=c["sourceSlug"], title=c["sourceTitle"], year=c.get("sourceYear"),
             clip_in=round(s0, 2), clip_out=round(s0 + dur, 2), **{"in": round(s0 + a, 2), "out": round(s0 + b, 2)},
             resolution=f"{inf['w']}x{inf['h']}", tags=tags, why=use, quality=q, frame=fp,
             frame_at=round(s0 + t, 2), colour="colour" if c.get("colorMode") == "color" else "black_and_white",
             rights="unverified - public-domain-leaning archive; clear per use", motif=tags[0])
    b_ = IA.get(c["sourceTitle"])
    if inf["w"] < 1000 and b_ and sim(c["sourceTitle"], b_.get("title")) >= 0.5:
        e["sharper_source_pending"] = dict(item=b_["item"], file=b_["file"], res=b_.get("res"), host="archive.org",
            note=f"metadata title match (auto, confirm): {b_.get('title')!r}; download host refused by proxy (try={TRIED.get(b_['item'],'n/a')}); movingimagearchive copy used")
    if "Joodsche" in c["sourceTitle"]:
        e["caution"] = "wealth pass avoided this source in wealth contexts; these neutral kitchen/typing shots are fine, never cut against money imagery"
    out.append(e)
# sheets
F1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
F2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11)
F3 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
def wrap(s, n):
    o, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > n: o.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return o + ([cur] if cur else [])
def sheet(name, title, items, cols=6, tw=232, th=174):
    rows = (len(items) + cols - 1) // cols; cap = 46
    im = Image.new("RGB", (cols * (tw + 6) + 6, 40 + rows * (th + cap)), (14, 13, 12)); d = ImageDraw.Draw(im)
    d.text((8, 8), title, font=F1, fill=(235, 205, 140))
    for n, e in enumerate(sorted(items, key=lambda e: -e["quality"])):
        x = 6 + (n % cols) * (tw + 6); y = 40 + (n // cols) * (th + cap)
        f = Image.open(f"{LIB}/{e['frame']}").convert("RGB"); s = max(tw / f.width, th / f.height)
        f = f.resize((int(f.width * s + 1), int(f.height * s + 1))); l, tp = (f.width - tw) // 2, (f.height - th) // 2
        im.paste(f.crop((l, tp, l + tw, tp + th)), (x, y))
        d.text((x, y + th + 2), f"{e['id'][:8]} q{e['quality']} {e['resolution']} {e['title'][:16]}", font=F2, fill=(235, 190, 100))
        for j, line in enumerate(wrap(e["why"], 42)[:2]): d.text((x, y + th + 16 + 12 * j), line, font=F3, fill=(200, 195, 185))
    p = f"{LIB}/sheet-motif-{name}.jpg"; qv = 82
    im.save(p, quality=qv)
    while os.path.getsize(p) > 600_000 and qv > 50: qv -= 8; im.save(p, quality=qv)
    return os.path.basename(p)
groups = [("frog", "FROG - frogs, toads, the pot on the stove", lambda e: e["motif"] == "frog" or "pot" in e["tags"]),
          ("sink-water", "SINK / WATER / DRAINS - basins, taps, drains, pipes, dams", lambda e: e["motif"] == "sink" and "flood" not in e["tags"]),
          ("flood", "FLOOD - water rising where people live", lambda e: "flood" in e["tags"]),
          ("workers-hands-line", "WORKERS - hands, lines, factories, mines, rail", lambda e: e["motif"] == "workers" and not ({"switchboard", "typing", "timeclock", "shift"} & set(e["tags"]))),
          ("workers-office-clock", "WORKERS - switchboards, typing pools, time clocks, shift change", lambda e: e["motif"] == "workers" and ({"switchboard", "typing", "timeclock", "shift"} & set(e["tags"]))),
          ("littlehouse", "LITTLE HOUSE - small houses, tract homes, shacks, trailers", lambda e: "littlehouse" in e["tags"] and e["motif"] != "sink"),
          ("clocks", "CLOCKS", lambda e: e["motif"] == "clock" or "timeclock" in e["tags"]),
          ("chairs-camels-coins", "EMPTY CHAIRS / CAMELS / COINS", lambda e: e["motif"] in ("empty-chair", "camel", "coins"))]
sheets = {}
for name, title, f in groups:
    its = [e for e in out if f(e)]
    if its:
        sn = sheet(name, f"{title}  ({len(its)})", its)
        for e in its: e.setdefault("sheet", name)
        sheets[sn] = len(its)
for e in out: e.setdefault("sheet", None)
from collections import Counter
tc = Counter(t for e in out for t in e["tags"])
doc = dict(section="motifs", generated="2026-12-10", count=len(out),
           method="movingimagearchive live API + offline CLIP index (ViT-B-32 laion2b) over 60+ motif queries -> ~2,700 candidates -> thumbnail review grids -> 212 picks downloaded, each checked by eye at 15%/match/85% frames -> verdicts with quality, use-line and usable window",
           cuts=cuts + ["dropped after viewing: Gulliver's Travels (not a frog), Coffee House urn, Biological Control beetle, Easy Does It, mop-floor, paper-roll 'pipes', Fire living room, Anthracite colliery, Singing Wheels sky, Men Steel & Earth box, Naturally a Girl (sanitary-pad ad), duplicate Twenty-Four Hours clock, aerial car lot, Space Age Railroad aerial, Sixth Chair dinner, Project Thunderstorm scaffold, Dusk to Dawn patio, Oil Across Arabia prayer shot (no camels), empty Iraq desert, faint Iraq caravan, Alaska's Silver Millions (cans, not coins)",
                        "racist-caricature check: no caricature seen in any checked frame; Out West (1918) cut by source"],
           tag_counts=dict(tc.most_common()), sheets=sheets, clips=out)
json.dump(doc, open(f"{LIB}/motifs.json", "w"), indent=1, ensure_ascii=False)
print(len(out), sheets); print(dict(tc.most_common()))
