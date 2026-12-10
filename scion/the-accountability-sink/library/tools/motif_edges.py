"""Repair pass: edge check of every trimmed window at 4 fps - frames at in, +0.25, +0.5 and out-1.0 ... out-0.05 -> out/motif/edges-<n>.jpg"""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{LIB}/out/motif"; os.makedirs(f"{M}/edge", exist_ok=True)
D = json.load(open(f"{LIB}/motifs.json")); F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
cl = [e for e in D["clips"] if e["in"] - e["clip_in"] > 0.05 or e["clip_out"] - e["out"] > 0.05]
OFF = [("i", 0.02), ("i", 0.25), ("i", 0.5), ("o", -1.0), ("o", -0.75), ("o", -0.5), ("o", -0.25), ("o", -0.06)]
def job(e):
    a = e["in"] - e["clip_in"]; b = e["out"] - e["clip_in"]; out = []
    for j, (w, o) in enumerate(OFF):
        t = (a if w == "i" else b) + o; p = f"{M}/edge/{e['id'][:8]}_{j}.jpg"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{max(0, t):.2f}", "-i", f"{M}/clips/{e['id']}.mp4", "-frames:v", "1", "-vf", "scale=128:96", p]); out.append(p)
    return e, out
with ThreadPoolExecutor(6) as ex: res = list(ex.map(job, cl))
per = 36
for s in range(0, len(res), per):
    ch = res[s:s + per]; im = Image.new("RGB", (2 * (8 * 130 + 20), (len(ch) + 1) // 2 * 114), (0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (e, ps) in enumerate(ch):
        x0 = (i % 2) * (8 * 130 + 20); y0 = (i // 2) * 114
        for j, p in enumerate(ps): im.paste(Image.open(p), (x0 + j * 130 + (8 if j >= 3 else 0), y0))
        d.text((x0 + 2, y0 + 97), f"{e['id'][:8]} {e['motif']} in {e['in']-e['clip_in']:.1f} out {e['out']-e['clip_in']:.1f}", font=F, fill=(255, 220, 100))
    im.save(f"{M}/edges-{s // per}.jpg", quality=78); print(f"{M}/edges-{s // per}.jpg")
