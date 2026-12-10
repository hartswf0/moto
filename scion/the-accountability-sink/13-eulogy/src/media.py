"""Archive media access for film 13: decode, cache, motion fields. Deterministic."""
import json, os, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
OUT = os.path.join(FILM, 'out')
CLIPS = {r['id'][:8]: r for r in json.load(open(os.path.join(HERE, 'clips.json')))}  # source ledger (committed)
os.makedirs(OUT, exist_ok=True)
FPS = 24.0
MW, MH = 160, 90   # motion-field resolution

def path(cid):
    p = os.path.join(OUT, cid + '.mp4')
    if not os.path.exists(p):   # out/ is gitignored: fetch the shot again from the archive CDN
        subprocess.run(['curl', '-s', '-L', '-o', p, CLIPS[cid]['url']], check=True)
    return p

def size(cid):
    w, h = CLIPS[cid]['probe'].split(',')[:2]; return int(w), int(h)

def duration(cid): return float(CLIPS[cid]['probe'].split(',')[-1])

_cache = {}
def decode(cid, t0, t1, w=None, h=None, fps=FPS, gray=False):
    """Frames of clip cid from source time t0..t1 at fps -> uint8 array (n,h,w,c)."""
    W0, H0 = size(cid); w = w or W0; h = h or H0
    key = (cid, round(t0, 4), round(t1, 4), w, h, fps, gray)
    if key in _cache: return _cache[key]
    t0 = max(0.0, min(t0, duration(cid) - 1.0 / fps))
    pf = 'gray' if gray else 'rgb24'
    cmd = ['ffmpeg', '-v', 'error', '-ss', '%.4f' % t0, '-i', path(cid), '-t', '%.4f' % max(1.0 / fps, t1 - t0),
           '-vf', 'fps=%g,scale=%d:%d:flags=area' % (fps, w, h), '-f', 'rawvideo', '-pix_fmt', pf, '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    c = 1 if gray else 3
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, c)
    if len(a) == 0:  # past end: use last frame
        a = decode(cid, duration(cid) - 0.2, duration(cid), w, h, fps, gray)[-1:]
    if len(_cache) > 40: _cache.clear()
    _cache[key] = a
    return a

def frame(cid, ts, w=None, h=None):
    """Single RGB frame (float 0..1) at source time ts (clamped to the clip)."""
    ts = min(max(ts, 0.0), duration(cid) - 0.05)
    return decode(cid, ts, ts + 1.0 / FPS, w, h)[0].astype(np.float32) / 255.0

def motion(cid):
    """Per-frame motion energy field (n, MH, MW) float16 at FPS, cached in out/."""
    p = os.path.join(OUT, 'motion_%s.npy' % cid)
    if os.path.exists(p): return np.load(p)
    g = decode(cid, 0, duration(cid), MW, MH, gray=True)[..., 0].astype(np.float32)
    # 3x3 box blur in time-independent space to suppress grain
    k = np.ones(3) / 3
    for ax in (1, 2): g = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), ax, g)
    d = np.abs(np.diff(g, axis=0, prepend=g[:1]))
    # remove global flicker (exposure breathing) by subtracting the frame median
    d = np.maximum(0, d - np.median(d, axis=(1, 2), keepdims=True))
    np.save(p, d.astype(np.float16)); return d.astype(np.float16)
