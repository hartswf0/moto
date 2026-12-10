"""Repair pass: random tag re-verification. Picks N clips (seeded), shows 3 frames inside the window (in+0.2, middle, out-0.2)
with motif / tags / why -> out/motif/tagcheck-<seed>.jpg"""
import json, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{LIB}/out/motif"
seed, n = int(sys.argv[1]), int(sys.argv[2]); D = json.load(open(f"{LIB}/motifs.json"))
pick = random.Random(seed).sample(D["clips"], n)
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12); FS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
TW, TH = 200, 150; W = 2 * (3 * TW + 10)
im = Image.new("RGB", (W, (n + 1) // 2 * (TH + 34)), (15, 15, 15)); d = ImageDraw.Draw(im)
os.makedirs(f"{M}/tc", exist_ok=True)
for i, e in enumerate(pick):
    x0 = (i % 2) * (3 * TW + 10); y0 = (i // 2) * (TH + 34); a = e["in"] - e["clip_in"]; b = e["out"] - e["clip_in"]
    for j, t in enumerate([a + 0.2, (a + b) / 2, b - 0.2]):
        p = f"{M}/tc/{e['id'][:8]}_{j}.jpg"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{max(0, t):.2f}", "-i", f"{M}/clips/{e['id']}.mp4", "-frames:v", "1", "-vf", f"scale={TW}:{TH}", p])
        im.paste(Image.open(p), (x0 + j * TW, y0))
    d.text((x0 + 2, y0 + TH + 2), f"{i+1}. {e['id'][:8]} [{e['motif']}] {','.join(e['tags'])}", font=F, fill=(255, 220, 120))
    d.text((x0 + 2, y0 + TH + 17), e["why"][:95], font=FS, fill=(210, 210, 210))
p = f"{M}/tagcheck-{seed}.jpg"; im.save(p, quality=80); print(p); print([e["id"][:8] for e in pick])
