"""Live search on movingimagearchive.com, cached to final/out/search.json; contact sheet of thumbnails."""
import json, os, sys, time, urllib.request, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CP = f"{D}/out/search.json"
def search(q, n=10):
    cache = json.load(open(CP)) if os.path.exists(CP) else {}
    if q not in cache:
        r = {}
        for k in range(3):
            try:
                req = urllib.request.Request("https://www.movingimagearchive.com/api/search", data=json.dumps({"query": q}).encode(),
                                             headers={"Content-Type": "application/json", "User-Agent": "film-client"})
                r = json.load(urllib.request.urlopen(req, timeout=60)); break
            except Exception as e:
                print("retry", q, e); time.sleep(3 * (k + 1))
        cache[q] = (r.get("clips") or [])[:n]
        json.dump(cache, open(CP, "w")); time.sleep(1.5)
    return cache[q]
def sheet(qs, path):
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    rows = []
    for q in qs:
        rows.append((q, search(q)))
    tw, th = 200, 150
    im = Image.new("RGB", (10 * tw + 150, len(rows) * (th + 26)), (10, 10, 10)); d = ImageDraw.Draw(im)
    for r, (q, hs) in enumerate(rows):
        y = r * (th + 26); d.text((4, y + 4), q[:22], font=f, fill=(255, 220, 140))
        for j, h in enumerate(hs[:10]):
            tp = f"{D}/out/thumbs/{h['id'][:8]}.jpg"; os.makedirs(os.path.dirname(tp), exist_ok=True)
            if not os.path.exists(tp):
                subprocess.run(["curl", "-s", "-m", "30", "-o", tp, h["thumbnailUrl"]])
            try: t = Image.open(tp).convert("RGB"); t.thumbnail((tw, th)); im.paste(t, (150 + j * tw, y))
            except Exception: pass
            d.text((150 + j * tw + 2, y + th + 1), f"{h['id'][:8]} {str(h.get('sourceYear'))} {h['sourceTitle'][:18]}", font=f, fill=(230, 230, 230))
            d.text((150 + j * tw + 2, y + th + 12), f"{h['colorMode'][:5]} {h['durationSeconds']:.0f}s", font=f, fill=(160, 200, 160))
    im.save(path, quality=80)
if __name__ == "__main__":
    qs = [l.strip() for l in open(sys.argv[1]) if l.strip()]
    sheet(qs, sys.argv[2])
