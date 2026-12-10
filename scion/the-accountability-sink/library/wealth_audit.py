"""Frame audit across each clip's in/out window. usage: python wealth_audit.py NAME N id8 [id8...]  (or 'tag:oracle')
-> out/audit/NAME-<k>.jpg  (rows = clips, N frames evenly across in..out, full-res source frames saved in out/audit/f/)"""
import json, os, sys, subprocess, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
L = os.path.dirname(os.path.abspath(__file__)); A = f"{L}/out/audit"; os.makedirs(f"{A}/f", exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
D = {r["id"][:8]: r for r in json.load(open(os.environ.get("WJ", f"{L}/wealth.json")))["clips"]}
name, N = sys.argv[1], int(sys.argv[2]); sel = []
for a in sys.argv[3:]:
    if a.startswith("tag:"): sel += [k for k, r in D.items() if a[4:] in r["tags"]]
    elif a.startswith("sheet:"): sel += [k for k, r in D.items() if r["sheet"] == a[6:]]
    else: sel.append(a)
def grab(k):
    r = D[k]; mp = f"{L}/out/clips/{r['id']}.mp4"; a, b = r["in"] - r["clip_in"], r["out"] - r["clip_in"]
    out = []
    for j in range(N):
        t = a + (b - a) * (j + 0.5) / N; jp = f"{A}/f/{k}_{N}_{j}.jpg"
        if not os.path.exists(jp): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{max(0,t):.2f}", "-i", mp, "-frames:v", "1", "-q:v", "2", jp])
        out.append(jp)
    return out
with cf.ThreadPoolExecutor(8) as ex: fr = list(ex.map(grab, sel))
tw, th, per = 240, 180, 12
for s in range(0, len(sel), per):
    ch = sel[s:s + per]; im = Image.new("RGB", (200 + N * tw, len(ch) * th), (12, 12, 12)); dr = ImageDraw.Draw(im)
    for r, k in enumerate(ch):
        c = D[k]; dr.text((4, r * th + 4), f"{k} q{c['quality']}", font=F, fill=(255, 210, 110))
        dr.text((4, r * th + 22), c["title"][:24], font=F, fill=(220, 220, 220))
        dr.text((4, r * th + 40), f"{c['in']:.1f}-{c['out']:.1f} {c['resolution']}", font=F, fill=(200, 200, 200))
        dr.text((4, r * th + 58), ",".join(c["tags"])[:26], font=F, fill=(150, 220, 150))
        for z in range(0, len(c["why"]), 26): dr.text((4, r * th + 78 + z // 26 * 16), c["why"][z:z + 26], font=F, fill=(150, 180, 230)) if z < 130 else None
        for j, jp in enumerate(fr[s + r]):
            if os.path.exists(jp):
                t = Image.open(jp).convert("RGB"); t.thumbnail((tw - 4, th - 4)); im.paste(t, (200 + j * tw, r * th + 2))
    im.save(f"{A}/{name}-{s // per}.jpg", quality=80); print(f"{A}/{name}-{s // per}.jpg")
