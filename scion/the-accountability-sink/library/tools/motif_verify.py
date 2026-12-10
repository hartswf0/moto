"""Download picked clips (out/motif/clips/), probe resolution, pull 3 frames (in/match/out) -> verify grids for eyeballing."""
import json, os, subprocess, time, sys
from PIL import Image, ImageDraw, ImageFont
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = f"{LIB}/out/motif"; os.makedirs(f"{M}/clips", exist_ok=True); os.makedirs(f"{M}/vf", exist_ok=True)
C = json.load(open(f"{M}/cands.json")); P = json.load(open(f"{M}/picks.json"))
def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                        "-of", "json", p], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}"); s = (j.get("streams") or [{}])[0]
    return s.get("width"), s.get("height"), float(j.get("format", {}).get("duration", 0) or 0)
info = json.load(open(f"{M}/info.json")) if os.path.exists(f"{M}/info.json") else {}
for n, k in enumerate(P):
    c = C[k]; mp = f"{M}/clips/{k}.mp4"
    if not os.path.exists(mp) or os.path.getsize(mp) < 5000:
        for a in range(4):
            subprocess.run(["curl", "-s", "-m", "120", "-o", mp, c["videoUrl"]])
            w, h, d = probe(mp)
            if w: break
            time.sleep(8 * (a + 1))
        time.sleep(0.5)
    w, h, d = probe(mp)
    if not w: print("FAIL", k); continue
    m = max(0.0, min(d - 0.1, (c.get("matchTimestampSeconds") or c["startSeconds"]) - c["startSeconds"]))
    ts = [d * 0.15, m, d * 0.85]
    for j, t in enumerate(ts):
        jp = f"{M}/vf/{k}_{j}.jpg"
        if not os.path.exists(jp):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", mp, "-frames:v", "1", "-q:v", "3", jp])
    info[k] = dict(w=w, h=h, dur=round(d, 2), match_off=round(m, 2))
    if n % 20 == 0: print(n, flush=True); json.dump(info, open(f"{M}/info.json", "w"))
json.dump(info, open(f"{M}/info.json", "w"))
# verify grids: each row = 3 frames of one clip, 3 clips per row
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
keys = [k for k in P if k in info]
json.dump(keys, open(f"{M}/vkeys.json", "w"))
tw, th = 160, 120; per_row = 3; rows_per = 14
for g in range(0, len(keys), per_row * rows_per):
    chunk = keys[g:g + per_row * rows_per]; rows = (len(chunk) + per_row - 1) // per_row
    im = Image.new("RGB", (per_row * (3 * tw + 10), rows * (th + 16)), (0, 0, 0)); d = ImageDraw.Draw(im)
    for i, k in enumerate(chunk):
        x0 = (i % per_row) * (3 * tw + 10); y0 = (i // per_row) * (th + 16)
        for j in range(3):
            try: im.paste(Image.open(f"{M}/vf/{k}_{j}.jpg").convert("RGB").resize((tw - 1, th)), (x0 + j * tw, y0))
            except Exception: pass
        d.text((x0 + 2, y0 + th), f"{g+i} {'/'.join(P[k])[:12]} {C[k]['sourceTitle'][:22]} {info[k]['w']}x{info[k]['h']}", font=F, fill=(255, 220, 120))
    im.save(f"{M}/verify-{g//(per_row*rows_per)}.jpg", quality=80)
print("done", len(keys))
