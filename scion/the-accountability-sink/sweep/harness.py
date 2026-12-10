"""Shared harness for the Atlas sweep (layer 3).

One scion = one function  cell(ctx) -> HxWx3 uint8  rendered at a measured moment.
Everything a cell may know is measured: lyric of record at t, beat phase, section,
RMS / onset at t, and archival plates from archive/shortlist.json (cached in out/).
Cells are stills at 480x270 so dozens of lineages can be tested per film.
"""
import json, os, subprocess, functools, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 480, 270
CUES = json.load(open(f"{ROOT}/cues.json"))
GRID = json.load(open(f"{ROOT}/src/beatgrids.json"))
SHORT = json.load(open(f"{ROOT}/archive/shortlist.json"))
CAT = {e["id"]: e for e in json.load(open(f"{ROOT}/swarms/atlas-catalog.json"))}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SLUGS = {d[:2]: d for d in os.listdir(ROOT) if d[:2].isdigit() and os.path.isdir(f"{ROOT}/{d}")}

@functools.lru_cache(None)
def audio(film):
    import librosa
    y, sr = librosa.load(f"{ROOT}/.masters/{film}.ogg", sr=22050, mono=True)
    hop = 512
    rms = librosa.feature.rms(y=y, hop_length=hop)[0]
    onset = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    return dict(y=y, sr=sr, hop=hop, rms=rms / (rms.max() + 1e-9), onset=onset / (onset.max() + 1e-9))

def lyric_at(film, t):
    for l in CUES[film]["lines"]:
        if l.get("timed") and l["t0"] <= t <= l["t1"] + 0.4:
            return l["text"]
    return None

def ctx(film, t):
    a = audio(film); g = GRID[film]; i = int(t * a["sr"] / a["hop"])
    i = min(i, len(a["rms"]) - 1)
    bt = np.array(g["beat_times"]); k = int(np.searchsorted(bt, t)) - 1
    phase = 0.0 if k < 0 or k + 1 >= len(bt) else (t - bt[k]) / (bt[k + 1] - bt[k])
    sec = sum(1 for s in g["sections"] if (s["t0"] if isinstance(s, dict) else s) <= t)
    return dict(film=film, t=t, W=W, H=H, lyric=lyric_at(film, t), beat_index=k, beat_phase=phase,
                section=sec, rms=float(a["rms"][i]), onset=float(a["onset"][i]),
                rms_curve=a["rms"], onset_curve=a["onset"], hop_s=a["hop"] / a["sr"],
                duration=g["duration_s"], tempo=g["tempo_bpm"])

def moments(film):
    """Three measured moments: strongest onset in first third, loudest in middle, quietest-after-loud in last third
    (or a caller can pass its own; always state how they were measured)."""
    a = audio(film); hs = a["hop"] / a["sr"]; n = len(a["rms"])
    def win(lo, hi, arr, f): s, e = int(n * lo), int(n * hi); return (s + int(f(arr[s:e]))) * hs
    sm = np.convolve(a["rms"], np.ones(40) / 40, "same")
    return [round(win(.05, .33, a["onset"], np.argmax), 3), round(win(.33, .66, sm, np.argmax), 3),
            round(win(.70, .97, sm, np.argmin), 3)]

LIVE = json.load(open(f"{ROOT}/archive/live.json"))

def plates(film, query=None):
    """Shortlisted hits for the film; or hits for any query already in archive/live.json;
    or (query not cached) a live search on movingimagearchive.com, cached into out/live-extra.json."""
    if query:
        if query in LIVE: return [dict(h, query=query) for h in LIVE[query]]
        return search(query)
    out = []
    for q in SHORT.get(film, []):
        for h in q["hits"]:
            out.append(dict(h, query=q["q"], use=q.get("use")))
    if not out:  # films with no shortlist: fall back to every live query
        for q, hs in LIVE.items():
            out += [dict(h, query=q) for h in hs[:2]]
    return out

def search(query, n=8):
    import urllib.request, time
    cp = f"{ROOT}/out/live-extra.json"
    cache = json.load(open(cp)) if os.path.exists(cp) else {}
    if query not in cache:
        for k in range(4):
            try:
                req = urllib.request.Request("https://www.movingimagearchive.com/api/search",
                      data=json.dumps({"query": query}).encode(), headers={"Content-Type": "application/json",
                      "User-Agent": "scion-sweep"})
                r = json.load(urllib.request.urlopen(req, timeout=60)); break
            except Exception:
                time.sleep(3 * (k + 1)); r = {}
        hits = r.get("results") or r.get("clips") or r.get("hits") or (r if isinstance(r, list) else [])
        cache[query] = hits[:n]; os.makedirs(os.path.dirname(cp), exist_ok=True)
        json.dump(cache, open(cp, "w")); time.sleep(2.5)
    return [dict(h, query=query) for h in cache[query]]

def plate(film, i=0, at=0.5, w=W, h=H, query=None):
    """Archival frame (candidate, rights unchecked), cached in out/plates/. query= any text search."""
    ps = plates(film, query)
    if not ps: return np.zeros((h, w, 3), np.uint8)
    p = ps[i % len(ps)]
    d = f"{ROOT}/out/plates"; os.makedirs(d, exist_ok=True)
    key = hashlib.md5(f"{p['videoUrl']}{at}".encode()).hexdigest()[:12]
    jp = f"{d}/{key}.jpg"
    if not os.path.exists(jp):
        dur = max(0.1, p.get("out", 1) - p.get("in", 0))
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{dur*at:.2f}", "-i", p["videoUrl"],
                        "-frames:v", "1", "-q:v", "3", jp], timeout=120)
    if not os.path.exists(jp): return np.zeros((h, w, 3), np.uint8)
    im = Image.open(jp).convert("RGB")
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s + 1), int(im.height * s + 1)))
    l, tp = (im.width - w) // 2, (im.height - h) // 2
    return np.asarray(im.crop((l, tp, l + w, tp + h)))

def sheet(rows, path, title, sub=""):
    """rows: list of dict(label, ids, note, cells=[(img, caption)])  -> contact sheet jpg."""
    cw, ch, lw, cap = W, H, 260, 44
    ncol = max(len(r["cells"]) for r in rows)
    Wt = lw + ncol * (cw + 8) + 12; Ht = 70 + len(rows) * (ch + cap + 14)
    im = Image.new("RGB", (Wt, Ht), (14, 13, 12)); d = ImageDraw.Draw(im)
    f1, f2, f3 = ImageFont.truetype(FONTB, 20), ImageFont.truetype(FONTB, 14), ImageFont.truetype(FONT, 11)
    d.text((12, 10), title, font=f1, fill=(235, 205, 140)); d.text((12, 40), sub, font=f3, fill=(170, 160, 140))
    y = 70
    for r in rows:
        d.text((12, y), r["label"], font=f2, fill=(235, 205, 140))
        d.text((12, y + 22), r.get("ids", ""), font=f3, fill=(225, 180, 90))
        yy = y + 40
        for line in _wrap(r.get("note", ""), 40):
            d.text((12, yy), line, font=f3, fill=(190, 185, 175)); yy += 14
        for j, (c, capt) in enumerate(r["cells"]):
            x = lw + j * (cw + 8)
            im.paste(Image.fromarray(np.asarray(c, np.uint8)[:ch, :cw]), (x, y))
            for k, line in enumerate(_wrap(capt, 78)[:3]):
                d.text((x, y + ch + 3 + 13 * k), line, font=f3, fill=(200, 195, 185))
        y += ch + cap + 14
    im.save(path, quality=88)

def _wrap(s, n):
    out, cur = [], ""
    for w in (s or "").split():
        if len(cur) + len(w) + 1 > n: out.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return out + ([cur] if cur else [])

def grid(cells, path, title, sub="", cols=4):
    """cells: list of dict(img, id, name, says, note) -> grid contact sheet (one scion per tile)."""
    cw, ch, cap = W, H, 58
    rows = (len(cells) + cols - 1) // cols
    Wt = cols * (cw + 8) + 16; Ht = 66 + rows * (ch + cap + 10)
    im = Image.new("RGB", (Wt, Ht), (14, 13, 12)); d = ImageDraw.Draw(im)
    f1, f2, f3 = ImageFont.truetype(FONTB, 20), ImageFont.truetype(FONTB, 12), ImageFont.truetype(FONT, 11)
    d.text((10, 8), title, font=f1, fill=(235, 205, 140)); d.text((10, 38), sub, font=f3, fill=(170, 160, 140))
    for i, c in enumerate(cells):
        x = 8 + (i % cols) * (cw + 8); y = 66 + (i // cols) * (ch + cap + 10)
        im.paste(Image.fromarray(np.asarray(c["img"], np.uint8)[:ch, :cw]), (x, y))
        d.text((x, y + ch + 3), f'{c["id"]}  {c.get("name","")}'[:64], font=f2, fill=(235, 190, 100))
        for k, line in enumerate(_wrap(c.get("says", "") + (" | " + c["note"] if c.get("note") else ""), 80)[:3]):
            d.text((x, y + ch + 19 + 12 * k), line, font=f3, fill=(200, 195, 185))
    im.save(path, quality=86)

def clip(film, i=0, query=None, fps=24, w=W, h=H, max_s=None):
    """Decode an archival clip (candidate, rights unchecked) as MOVING frames: list of HxWx3 uint8.
    Cached as out/clips/<key>.npy. Use this, not plate(), for anything meant to be watched."""
    ps = plates(film, query)
    if not ps: return []
    p = ps[i % len(ps)]
    d = f"{ROOT}/out/clips"; os.makedirs(d, exist_ok=True)
    key = hashlib.md5(f"{p['videoUrl']}{fps}{w}{h}{max_s}".encode()).hexdigest()[:12]
    npy = f"{d}/{key}.npy"
    if not os.path.exists(npy):
        cmd = ["ffmpeg", "-loglevel", "error", "-i", p["videoUrl"]]
        if max_s: cmd += ["-t", str(max_s)]
        cmd += ["-vf", f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        raw = subprocess.run(cmd, capture_output=True, timeout=300).stdout
        arr = np.frombuffer(raw, np.uint8)
        n = len(arr) // (w * h * 3)
        np.save(npy, arr[: n * w * h * 3].reshape(n, h, w, 3))
    return list(np.load(npy))

def write_reel(frames_iter, path, film, t0, dur, fps=24, w=1280, h=720):
    """Pipe frames (HxWx3 uint8 at w x h) to ffmpeg and mux the UNALTERED master excerpt [t0, t0+dur]."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", "-ss", str(t0), "-t", str(dur), "-i",
        f"{ROOT}/.masters/{film}.ogg", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "23",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", path], stdin=subprocess.PIPE)
    for f in frames_iter: p.stdin.write(np.ascontiguousarray(f, np.uint8).tobytes())
    p.stdin.close(); p.wait()
