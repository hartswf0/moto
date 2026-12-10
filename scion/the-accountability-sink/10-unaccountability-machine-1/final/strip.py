"""1 fps contact strip of out/final.mp4 -> final-strip.jpg, final-strip-2.jpg (each < ~1.5 MB)."""
import subprocess, numpy as np, os
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
w, h, cols = 192, 108, 10
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f"{HERE}/out/final.mp4", "-vf", f"fps=1,scale={w}:{h}",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
half = (len(fr) + 1) // 2
for part, (a, b) in enumerate(((0, half), (half, len(fr)))):
    tiles = []
    for i in range(a, b):
        im = Image.fromarray(fr[i]); d = ImageDraw.Draw(im); d.text((3, 2), f"{i//60}:{i%60:02d}", fill=(255, 255, 0)); tiles.append(np.asarray(im))
    while len(tiles) % cols: tiles.append(np.zeros((h, w, 3), np.uint8))
    g = np.concatenate([np.concatenate(tiles[r:r + cols], 1) for r in range(0, len(tiles), cols)], 0)
    Image.fromarray(g).save(f"{HERE}/final-strip{'' if part == 0 else '-2'}.jpg", quality=80)
print(len(fr))
