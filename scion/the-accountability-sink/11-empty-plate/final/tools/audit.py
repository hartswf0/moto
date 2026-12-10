import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sources as S, numpy as np
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ThreadPoolExecutor
ids = sys.argv[2].split(",")
out = sys.argv[1]
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
missing = [k for k in ids if k not in S.IDX]
print("missing", missing)
ids = [k for k in ids if k in S.IDX]
with ThreadPoolExecutor(8) as ex: list(ex.map(S.path, ids))
N = 5; tw, th = 192, 144
im = Image.new("RGB", (N * tw + 230, len(ids) * th), (0, 0, 0)); d = ImageDraw.Draw(im)
for r, k in enumerate(ids):
    m = S.meta(k)
    try:
        w, h, dur = S.probe(k)
    except Exception as e:
        print("fail", k, e); continue
    a, b = m["w_in"], min(m["w_out"], dur)
    d.text((4, r * th + 4), f"{k} {m['title'][:26]}", font=f, fill=(255, 220, 150))
    d.text((4, r * th + 20), f"{m.get('year')} {w}x{h} win {a:.1f}-{b:.1f} / {dur:.1f}", font=f, fill=(200, 200, 200))
    d.text((4, r * th + 36), (m.get("why") or "")[:34], font=f, fill=(160, 200, 160))
    d.text((4, r * th + 50), (m.get("why") or "")[34:68], font=f, fill=(160, 200, 160))
    for j in range(N):
        t = a + (b - a) * (j + 0.5) / N
        fr = S.decode(k, t, 0.05, maxw=320)[0]
        p = Image.fromarray(fr); p.thumbnail((tw - 2, th - 2)); im.paste(p, (230 + j * tw, r * th))
        d.text((232 + j * tw, r * th + 2), f"{t:.1f}", font=f, fill=(255, 255, 0))
im.save(out, quality=78)
