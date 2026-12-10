"""Archival clip loader for the film-11 reel (candidates, rights unchecked).
Looks up clip metadata by id prefix in the album's archive caches, decodes the clip once to
640x360 (centre-cropped 16:9) at 24 fps and caches it as out/cache/<id8>.npy."""
import json, os, subprocess, glob
import numpy as np
REEL = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(REEL))
CACHE = f"{REEL}/out/cache"; os.makedirs(CACHE, exist_ok=True)
SW, SH = 640, 360

def _index():
    idx = {}
    def add(h):
        if "id" in h and "videoUrl" in h:
            idx.setdefault(h["id"][:8], h)
    for p in [f"{ROOT}/out/live-extra.json", f"{ROOT}/archive/live.json"]:
        if os.path.exists(p):
            for hs in json.load(open(p)).values():
                for h in hs: add(h)
    for qs in json.load(open(f"{ROOT}/archive/shortlist.json")).values():
        for q in qs:
            for h in q["hits"]: add(h)
    return idx
IDX = _index()

def meta(cid):
    k = [x for x in IDX if x.startswith(cid)]
    assert k, cid
    h = IDX[k[0]]
    return dict(id=h["id"], title=h.get("sourceTitle") or h.get("title"), year=h.get("sourceYear") or h.get("year"),
                t_in=h.get("startSeconds", h.get("in")), t_out=h.get("endSeconds", h.get("out")), url=h["videoUrl"])

def load(cid):
    m = meta(cid); npy = f"{CACHE}/{m['id'][:8]}.npy"
    if not os.path.exists(npy):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", m["url"], "-vf",
              f"fps=24,scale={SW}:{SH}:force_original_aspect_ratio=increase:flags=lanczos,crop={SW}:{SH}",
              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, timeout=600).stdout
        a = np.frombuffer(raw, np.uint8); n = len(a) // (SW * SH * 3)
        np.save(npy, a[: n * SW * SH * 3].reshape(n, SH, SW, 3))
    return np.load(npy, mmap_mode="r")
