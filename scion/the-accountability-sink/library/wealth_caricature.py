"""Caricature sweep: frames every STEP s across each clip's in/out window (or whole clip with FULL=1), tiled for eye review.
usage: STEP=1 FULL=0 python wealth_caricature.py NAME id8|tag:x|risk ...  -> out/audit/car-NAME-<k>.jpg, out/audit/car-NAME.json"""
import json, os, sys, subprocess, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
L = os.path.dirname(os.path.abspath(__file__)); A = f"{L}/out/audit"; os.makedirs(f"{A}/c", exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
D = {r["id"][:8]: r for r in json.load(open(f"{L}/wealth.json"))["clips"]}
STEP = float(os.environ.get("STEP", 1)); FULL = os.environ.get("FULL") == "1"; TW = int(os.environ.get("TW", 200)); COLS = int(os.environ.get("COLS", 7))
RISKT = {"cartoon", "ad", "candy", "softserve", "burger", "cola", "sales", "banquet", "gilded", "consumer"}
risk = lambda r: bool(set(r["tags"]) & RISKT) or (r["year"] or 2000) <= 1945 or "Drive-in" in r["title"] or "Hi Diddle" in r["title"]
name = sys.argv[1]; sel = []
for a in sys.argv[2:]:
    if a == "risk": sel += [k for k, r in D.items() if risk(r)]
    elif a.startswith("tag:"): sel += [k for k, r in D.items() if a[4:] in r["tags"]]
    else: sel.append(a)
sel = list(dict.fromkeys(sel))
def grab(k):
    r = D[k]; mp = f"{L}/out/clips/{r['id']}.mp4"
    a, b = (0, r["clip_out"] - r["clip_in"]) if FULL else (r["in"] - r["clip_in"], r["out"] - r["clip_in"])
    od = f"{A}/c/{k}_{STEP}_{int(FULL)}"; os.makedirs(od, exist_ok=True)
    if not os.listdir(od):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{a:.2f}", "-t", f"{b-a:.2f}", "-i", mp, "-vf", f"fps={1/STEP}", "-q:v", "2", f"{od}/%04d.jpg"])
    return [(k, f"{od}/{f}") for f in sorted(os.listdir(od))]
with cf.ThreadPoolExecutor(8) as ex: allf = [x for fs in ex.map(grab, sel) for x in fs]
th = TW * 3 // 4 + 16; per = COLS * 10
for s in range(0, len(allf), per):
    ch = allf[s:s + per]; rows = (len(ch) + COLS - 1) // COLS
    im = Image.new("RGB", (COLS * TW, rows * th), (10, 10, 10)); dr = ImageDraw.Draw(im)
    for n, (k, p) in enumerate(ch):
        x, y = n % COLS * TW, n // COLS * th
        t = Image.open(p).convert("RGB"); t.thumbnail((TW - 2, th - 16)); im.paste(t, (x, y))
        dr.text((x + 2, y + th - 15), f"{k} {p[-8:-4]}", font=F, fill=(255, 210, 110))
    im.save(f"{A}/car-{name}-{s // per}.jpg", quality=82); print(f"{A}/car-{name}-{s // per}.jpg")
json.dump(dict(step=STEP, full=FULL, clips=sel, frames=len(allf)), open(f"{A}/car-{name}.json", "w"))
print(len(sel), "clips", len(allf), "frames")
