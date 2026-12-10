"""peek.py out.jpg id8[:a:b] ... -> 1 fps frames (relative clip time) tiled, labelled."""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import srcs
from PIL import Image, ImageDraw
out = sys.argv[1]; cells = []
step = float(os.environ.get('STEP', '1'))
for spec in sys.argv[2:]:
    k, *ab = spec.split(':')
    r = srcs.resolve(k); w, h, dur = srcs.probe(r['path'])
    a = float(ab[0]) if ab else 0.0; b = float(ab[1]) if len(ab) > 1 else dur
    t = a
    while t <= b + 1e-6:
        raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', r['path'], '-frames:v', '1', '-vf', 'scale=200:150', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) == 200 * 150 * 3:
            im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(150, 200, 3))
            d = ImageDraw.Draw(im); d.rectangle((0, 0, 200, 12), fill=0); d.text((2, 0), f'{k} {t:.1f}', fill=(255, 255, 0))
            cells.append(im)
        t += step
cols = 12; rows = (len(cells) + cols - 1) // cols
S = Image.new('RGB', (cols * 200, rows * 150))
for i, c in enumerate(cells): S.paste(c, ((i % cols) * 200, (i // cols) * 150))
S.save(out, quality=75); print(len(cells))
