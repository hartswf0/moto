"""search movingimagearchive + thumbnail sheet. usage: srch.py out.jpg 'q1' 'q2' ..."""
import sys, os, json, urllib.request, io
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep'); import harness
from PIL import Image, ImageDraw
out = sys.argv[1]; qs = sys.argv[2:]
cells = []
for q in qs:
    for h in harness.search(q, 8):
        try:
            im = Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(h['thumbnailUrl'], headers={'User-Agent': 'curl/8'}), timeout=30).read())).convert('RGB').resize((240, 180))
        except Exception as e:
            continue
        d = ImageDraw.Draw(im); d.rectangle((0, 0, 240, 14), fill=(0, 0, 0))
        d.text((2, 1), f"{h['id'][:8]} {h.get('sourceYear')} {h['sourceTitle'][:22]}", fill=(255, 255, 0))
        cells.append(im)
cols = 8; rows = (len(cells) + cols - 1) // cols
S = Image.new('RGB', (cols * 240, rows * 180))
for i, c in enumerate(cells): S.paste(c, ((i % cols) * 240, (i // cols) * 180))
S.save(out, quality=80); print(len(cells))
