"""05 final - archival source registry + fetch/decode (candidate clips, rights unchecked).

Every clip is addressed by an 8-hex id.  Metadata comes from (in order):
library/library.json, the reel's meta.json, out/extra_search.json (movingimagearchive.com
POST /api/search hits).  Files are copied/downloaded into out/clips/<id8>.mp4 and decoded
segments are cached as out/seg/<key>.npy.  Read-only use of library/ and reel/.
"""
import os, json, shutil, subprocess, hashlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "out")
# heavy caches live in RAM (/dev/shm): the shared disk is nearly full.  Re-runnable: they rebuild.
CACHE = os.environ.get("ACC05_CACHE", "/dev/shm/acc05")
CL = os.path.join(CACHE, "clips")
SEG = os.path.join(CACHE, "seg")
os.makedirs(CL, exist_ok=True); os.makedirs(SEG, exist_ok=True)

_LIB = {c["id"][:8]: c for c in json.load(open(f"{ROOT}/library/library.json"))["clips"]}
_REEL = json.load(open(f"{ROOT}/05-unaccountability-machine/reel/out/clips/meta.json"))
_EXTRA_P = os.path.join(OUT, "extra_search.json")
_EXTRA = json.load(open(_EXTRA_P)) if os.path.exists(_EXTRA_P) else {}


def meta(cid):
    """normalised metadata: id, url, page, title, year, file_offset (s of file start in source film)."""
    if cid in _LIB:
        c = _LIB[cid]
        return dict(id=c["id"], url=c["source_url"], page=c.get("source_page"), title=c["title"],
                    year=c.get("year"), res=c.get("resolution"), src_in=c["clip_in"], why=c.get("why"),
                    origin="library", local=f"{ROOT}/library/out/clips/{c['id']}.mp4")
    if cid in _REEL:
        c = _REEL[cid]
        return dict(id=c["id"], url=c["videoUrl"], page="https://www.movingimagearchive.com/sources/" + c.get("slug", c.get("sourceSlug", "")),
                    title=c.get("title") or c.get("sourceTitle"), year=c.get("year") or c.get("sourceYear"),
                    res=None, src_in=c.get("in", c.get("startSeconds", 0.0)), why=None, origin="reel",
                    local=f"{ROOT}/05-unaccountability-machine/reel/out/clips/{cid}.mp4")
    if cid in _EXTRA:
        c = _EXTRA[cid]
        return dict(id=c["id"], url=c["url"], page=c["page"], title=c["title"], year=c["year"], res=None,
                    src_in=c.get("start") or 0.0, why=None, origin="search", local=None)
    raise KeyError(cid)


def path(cid):
    p = os.path.join(CL, cid + ".mp4")
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        return p
    m = meta(cid)
    if m["local"] and os.path.exists(m["local"]):
        shutil.copy(m["local"], p)
    else:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", m["url"], "-c", "copy", p], timeout=300)
    return p


def probe(cid):
    p = path(cid)
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", p], capture_output=True, text=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"])


def frames(cid, t_in, dur, w=1280, h=720, fps=24, rate=1.0, crop=None):
    """decode [t_in, t_in+dur*rate] (file time) to n=round(dur*fps) frames of w x h (cover-crop).
    crop=(x0,y0,x1,y1) fractions applied before scaling.  rate<1 = slow motion (frame repeat/blend)."""
    n = max(1, int(round(dur * fps)))
    key = hashlib.md5(f"{cid}{t_in:.3f}{dur:.3f}{w}{h}{fps}{rate}{crop}".encode()).hexdigest()[:14]
    npy = os.path.join(SEG, key + ".npy")
    if os.path.exists(npy):
        return np.load(npy, mmap_mode="r")
    p = path(cid)
    src_d = dur * rate + 0.2
    vf = []
    if crop:
        x0, y0, x1, y1 = crop
        vf.append(f"crop=iw*{x1-x0:.4f}:ih*{y1-y0:.4f}:iw*{x0:.4f}:ih*{y0:.4f}")
    vf.append(f"fps={fps / rate:.5f}")
    vf.append(f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}")
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", f"{max(0, t_in):.3f}", "-i", p, "-t", f"{src_d:.3f}",
           "-vf", ",".join(vf), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, timeout=600).stdout
    arr = np.frombuffer(raw, np.uint8)
    k = len(arr) // (w * h * 3)
    a = arr[:k * w * h * 3].reshape(k, h, w, 3) if k else np.zeros((1, h, w, 3), np.uint8)
    idx = np.clip(np.round(np.arange(n) * (k / max(n, 1)) * (1 if rate >= 1 else 1)).astype(int), 0, len(a) - 1)
    if k >= n:
        idx = np.clip(np.arange(n), 0, len(a) - 1)
    a = np.ascontiguousarray(a[idx])
    np.save(npy, a)
    return np.load(npy, mmap_mode="r")


def still(cid, t, w=480, h=270):
    a = frames(cid, t, 1 / 24, w, h)
    return np.asarray(a[0])
