"""Repair pass: dense 1-fps contact sheets per motif from out/motif/dense/. Every frame of the archive shot is shown;
frames inside the usable window (in..out) carry a green bar, outside a red bar and are dimmed. -> library/dense/dense-<motif>-<n>.jpg"""
import json, os, sys, glob
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = f"{LIB}/out/motif"
src = sys.argv[1] if len(sys.argv) > 1 else f"{LIB}/motifs.json"; outdir = sys.argv[2] if len(sys.argv) > 2 else f"{LIB}/dense"
D = json.load(open(src)); os.makedirs(outdir, exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13); FS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
TW, TH, COLS, W = 150, 112, 12, 12 * 152 + 4
def frames(c):
    o = f"{M}/dense/{c['id'][:8]}"; fs = sorted(glob.glob(f"{o}/f_*.jpg"))
    return [(int(os.path.basename(f)[2:-4]) / 1000, f) for f in fs]
def block(c):
    fr = frames(c); a = c["in"] - c["clip_in"]; b = c["out"] - c["clip_in"]
    rows = (len(fr) + COLS - 1) // COLS; im = Image.new("RGB", (W, 20 + rows * (TH + 6)), (20, 20, 22)); d = ImageDraw.Draw(im)
    d.text((4, 3), f"{c['id'][:8]}  {c['motif']}  q{c['quality']}  {c.get('tier','')}  {c['title'][:50]}  win {a:.1f}-{b:.1f}s of {c['clip_out']-c['clip_in']:.1f}s  {c['resolution']}", font=F, fill=(240, 210, 140))
    for n, (t, f) in enumerate(fr):
        x = 4 + (n % COLS) * 152; y = 20 + (n // COLS) * (TH + 6)
        g = Image.open(f).convert("RGB"); g.thumbnail((TW, TH)); tile = Image.new("RGB", (TW, TH)); tile.paste(g, ((TW - g.width) // 2, (TH - g.height) // 2))
        inside = a - 0.05 <= t <= b + 0.05
        if not inside: tile = ImageEnhance.Brightness(tile).enhance(0.55)
        im.paste(tile, (x, y + 3)); d.rectangle((x, y, x + TW, y + 2), fill=(60, 200, 90) if inside else (200, 50, 50))
        d.text((x + 2, y + 4), f"{t:.0f}", font=FS, fill=(255, 255, 0))
    return im
groups = {}
for c in D["clips"]: groups.setdefault(c["motif"], []).append(c)
written = []
for m, cs in groups.items():
    blocks = [block(c) for c in cs]; page, h, n = [], 0, 0
    def flush():
        global n
        if not page: return
        im = Image.new("RGB", (W, sum(b.height for b in page) + 4 * len(page)), (0, 0, 0)); y = 0
        for b in page: im.paste(b, (0, y)); y += b.height + 4
        p = f"{outdir}/dense-{m}-{n}.jpg"; q = 70; im.save(p, quality=q)
        while os.path.getsize(p) > 600_000 and q > 35: q -= 7; im.save(p, quality=q)
        written.append(p); n += 1
    for b in blocks:
        if h + b.height > 1700 and page: flush(); page.clear(); h = 0
        page.append(b); h += b.height + 4
    flush()
print(len(written)); print("\n".join(written))
