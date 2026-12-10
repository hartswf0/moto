"""Film 11 FINAL: archival sources (candidates, rights unverified; logged in source-ledger.json).

Resolves a clip by its id prefix from the shared library (library/library.json), this film's own
live searches (final/out/search.json) and the album's archive caches (read-only). Downloads the
clip mp4 once into final/out/src/<id8>.mp4 (small) and decodes only the frames a shot needs, so no
full-length frame arrays are ever cached.
"""
import json, os, subprocess
import numpy as np

FINAL = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(FINAL))
SRC = f"{FINAL}/out/src"; os.makedirs(SRC, exist_ok=True)


def _index():
    idx = {}
    # library: in/out are times in the parent film; the clip mp4 starts at clip_in
    for c in json.load(open(f"{ROOT}/library/library.json"))["clips"]:
        idx[c["id"][:8]] = dict(id=c["id"], url=c["source_url"], page=c.get("source_page"), title=c["title"],
                                year=c.get("year"), clip_in=c["clip_in"], w_in=c["in"] - c["clip_in"],
                                w_out=c["out"] - c["clip_in"], res=c.get("resolution"), lib=True,
                                why=c.get("why"), checked=c.get("caricature_checked") or c.get("content_check"))

    def add(h):
        k = h["id"][:8]
        if k in idx or "videoUrl" not in h: return
        t0 = h.get("startSeconds", h.get("in", 0.0)) or 0.0
        t1 = h.get("endSeconds", h.get("out", t0 + 10)) or t0 + 10
        idx[k] = dict(id=h["id"], url=h["videoUrl"], page=(f"https://www.movingimagearchive.com/sources/{h['sourceSlug']}"
                      if h.get("sourceSlug") else None), title=h.get("sourceTitle") or h.get("title"),
                      year=h.get("sourceYear") or h.get("year"), clip_in=t0, w_in=0.0, w_out=t1 - t0, res=None, lib=False)
    p = f"{FINAL}/out/search.json"
    if os.path.exists(p):
        for hs in json.load(open(p)).values():
            for h in hs: add(h)
    for p in [f"{ROOT}/out/live-extra.json", f"{ROOT}/archive/live.json"]:
        if os.path.exists(p):
            for hs in json.load(open(p)).values():
                for h in hs: add(h)
    for qs in json.load(open(f"{ROOT}/archive/shortlist.json")).values():
        for q in qs:
            for h in q["hits"]: add(h)
    return idx


IDX = _index()


def meta(k):
    return IDX[k[:8]]


def path(k):
    m = meta(k); p = f"{SRC}/{k[:8]}.mp4"
    if not os.path.exists(p) or os.path.getsize(p) < 1000:
        subprocess.run(["curl", "-s", "-m", "180", "-o", p, m["url"]], check=False)
    return p


_PROBE = {}


def probe(k):
    if k not in _PROBE:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height:format=duration", "-of", "json", path(k)], capture_output=True, text=True).stdout
        j = json.loads(out)
        _PROBE[k] = (j["streams"][0]["width"], j["streams"][0]["height"], float(j["format"]["duration"]))
    return _PROBE[k]


def decode(k, t0, dur, fps=24, maxw=640):
    """frames of clip k from clip-relative t0 for dur seconds, at fps, native aspect, width <= maxw.
    If the clip runs out, the last frames ping-pong (never a freeze on black)."""
    w, h, d = probe(k)
    sw = min(maxw, w) if w >= 1000 else min(maxw, max(w, 640))
    sw -= sw % 2
    sh = int(round(h * sw / w / 2) * 2)
    t0 = max(0.0, min(t0, d - 0.3))
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t0:.3f}", "-i", path(k), "-t", f"{dur + 0.2:.3f}",
                          "-vf", f"fps={fps},scale={sw}:{sh}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, timeout=300).stdout
    a = np.frombuffer(raw, np.uint8)
    n = len(a) // (sw * sh * 3)
    a = a[: n * sw * sh * 3].reshape(n, sh, sw, 3)
    need = int(np.ceil(dur * fps)) + 1
    if n == 0: return np.zeros((need, sh, sw, 3), np.uint8)
    if n < need:
        idx = [i % (2 * n - 2) if n > 1 else 0 for i in range(need)]
        idx = [i if i < n else 2 * n - 2 - i for i in idx]
        a = a[idx]
    return a
