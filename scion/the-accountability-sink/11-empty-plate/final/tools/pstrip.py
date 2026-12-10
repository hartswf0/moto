import sys, subprocess, os, glob
from PIL import Image, ImageDraw, ImageFont
src, out, fps, t0 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
d = "/tmp/claude-0/s/643520473045/scratchpad/ps"; os.makedirs(d, exist_ok=True)
for f in glob.glob(d + "/*.png"): os.remove(f)
subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vf", f"fps={fps},scale=256:144", d + "/f%04d.png"])
fs = sorted(glob.glob(d + "/*.png")); cols = 8
im = Image.new("RGB", (cols * 258, ((len(fs) + cols - 1) // cols) * 146)); dr = ImageDraw.Draw(im)
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
for k, fn in enumerate(fs):
    x, y = (k % cols) * 258, (k // cols) * 146
    im.paste(Image.open(fn), (x, y)); dr.text((x + 2, y + 2), f"{t0 + (k + 0.5) / fps:.2f}", font=f, fill=(255, 255, 0))
im.save(out, quality=80)
