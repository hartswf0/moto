"""Review grids of candidate thumbnails per tag -> library/out/motif/rev-<TAG>-<n>.jpg (numbered)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(f"{LIB}/out/motif/cands.json"))
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
def grid(tag, items, n0, path, cols=8, tw=180, th=135):
    rows = (len(items) + cols - 1) // cols
    im = Image.new("RGB", (cols * tw, rows * (th + 16)), (0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (k, c) in enumerate(items):
        x, y = (i % cols) * tw, (i // cols) * (th + 16)
        p = f"{LIB}/out/thumbs/{k}.jpg"
        try: im.paste(Image.open(p).convert("RGB").resize((tw - 2, th)), (x, y))
        except Exception: pass
        d.text((x + 2, y + th), f"{n0+i} {c['sourceTitle'][:20]}", font=F, fill=(255, 220, 120))
    im.save(path, quality=80)
if __name__ == "__main__":
    tag = sys.argv[1]; per = 96
    items = sorted([(k, c) for k, c in C.items() if tag in c["tags"]], key=lambda kc: -kc[1]["tags"][tag])
    json.dump([k for k, _ in items], open(f"{LIB}/out/motif/order-{tag.replace(' ','_')}.json", "w"))
    for j in range(0, min(len(items), int(sys.argv[2]) if len(sys.argv) > 2 else 192), per):
        grid(tag, items[j:j + per], j, f"{LIB}/out/motif/rev-{tag.replace(' ','_')}-{j//per}.jpg")
