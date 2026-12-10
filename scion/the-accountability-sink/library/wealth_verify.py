"""Download each picked clip (out/clips/<id>.mp4), probe resolution, grab 3 frames, build verify sheets.
usage: python wealth_verify.py [start] [n]"""
import json, os, sys, subprocess, urllib.request, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
L = os.path.dirname(os.path.abspath(__file__)); W = f"{L}/out/work"; C = f"{L}/out/clips"; FR = f"{L}/out/vframes"
os.makedirs(C, exist_ok=True); os.makedirs(FR, exist_ok=True)
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
picks = json.load(open(f"{W}/picks.json")); meta = json.load(open(f"{W}/meta.json")) if os.path.exists(f"{W}/meta.json") else {}
def work(h):
    i = h["id"]; mp = f"{C}/{i}.mp4"
    if not os.path.exists(mp):
        try: open(mp, "wb").write(urllib.request.urlopen(urllib.request.Request(h["videoUrl"], headers={"User-Agent": "scion-sweep"}), timeout=120).read())
        except Exception as e: return i, None
    if i not in meta:
        o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", mp], capture_output=True, text=True).stdout
        j = json.loads(o); s = j["streams"][0]; meta[i] = dict(w=s["width"], h=s["height"], dur=float(j["format"]["duration"]))
    d = meta[i]["dur"]
    for k, f in enumerate((0.15, 0.5, 0.85)):
        jp = f"{FR}/{i}_{k}.jpg"
        if not os.path.exists(jp):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{d*f:.2f}", "-i", mp, "-frames:v", "1", "-q:v", "3", jp])
    return i, meta[i]
ids = list(picks)
a = int(sys.argv[1]) if len(sys.argv) > 1 else 0; n = int(sys.argv[2]) if len(sys.argv) > 2 else len(ids)
sel = ids[a:a + n]
with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(lambda i: work(picks[i]), sel))
json.dump(meta, open(f"{W}/meta.json", "w"))
tw, th = 300, 200; rows = len(sel)
for s0 in range(0, rows, 16):
    chunk = sel[s0:s0 + 16]
    im = Image.new("RGB", (tw * 3 + 360, th * len(chunk)), (12, 12, 12)); dr = ImageDraw.Draw(im)
    for r, i in enumerate(chunk):
        h = picks[i]; m = meta.get(i, {})
        dr.text((6, r * th + 6), f"{a+s0+r} {i[:8]}", font=F, fill=(255, 210, 110))
        dr.text((6, r * th + 26), (h.get("sourceTitle") or "")[:40], font=F, fill=(220, 220, 220))
        dr.text((6, r * th + 46), f"{h.get('sourceYear')} {m.get('w')}x{m.get('h')} {m.get('dur',0):.1f}s", font=F, fill=(200, 200, 200))
        dr.text((6, r * th + 66), h.get("pnote", "")[:40], font=F, fill=(150, 220, 150))
        dr.text((6, r * th + 86), ",".join(h.get("ptags", []))[:40], font=F, fill=(150, 180, 230))
        for k in range(3):
            jp = f"{FR}/{i}_{k}.jpg"
            if os.path.exists(jp):
                t = Image.open(jp).convert("RGB"); t.thumbnail((tw - 4, th - 4)); im.paste(t, (360 + k * tw, r * th + 2))
    im.save(f"{W}/verify-{a+s0:03d}.jpg", quality=78)
print("done", len(sel), sum(1 for _, m in res if m is None), "failed")
