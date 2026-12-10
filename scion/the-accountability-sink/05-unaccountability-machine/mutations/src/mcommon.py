"""Shared inputs for the film-05 MUTATION layer (second swarm layer).

Self-contained: reads cues.json, src/beatgrids.json, archive/shortlist.json
and .masters/05.ogg; writes only inside mutations/out/.
"""
import json, os, subprocess, hashlib
import numpy as np
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
MUT = os.path.dirname(HERE)                    # .../05-unaccountability-machine/mutations
FILM = os.path.dirname(MUT)
ROOT = os.path.dirname(FILM)
OUT = os.path.join(MUT, "out")
CLIPS = os.path.join(OUT, "clips")
CACHE = os.path.join(OUT, "cache")
MASTER = os.path.join(ROOT, ".masters", "05.ogg")

FPS = 24
W, H = 960, 540
CUES = json.load(open(os.path.join(ROOT, "cues.json")))["05"]
GRID = json.load(open(os.path.join(ROOT, "src", "beatgrids.json")))["05"]
DUR = GRID["duration_s"]
NFR = int(DUR * FPS)
LINES = [l for l in CUES["lines"] if l.get("timed")]
BEATS = np.array(GRID["beat_times"])


def is_question(text):
    t = text.lower()
    return any(q in t for q in ("where is", "where does", "who is"))


def lyric_at(t):
    best = None
    for l in LINES:
        if l["t0"] <= t + 1e-6:
            best = l
    if best is None:
        return "(instrumental)"
    if t > best["t1"] + 0.6:
        return "(after) " + best["text"]
    return best["text"]


# Same three measured moments as the first layer, so the two sheets compare.
MOMENTS = [
    dict(key="M1", t=15.50, why="inside cue 14.60-17.42 s ('a sink ... septic tank')"),
    dict(key="M2", t=43.60, why="inside cue 42.94-45.12 s ('where is responsibility?')"),
    dict(key="M3", t=65.60, why="inside cue 64.70-68.92 s, DEFINING ('Who is responsible ...')"),
]
TEST_T0, TEST_DUR = 56.94, 12.0               # 'I know you're a busy man' -> 'machine... machine'


def font(size, bold=False, serif=False):
    if serif:
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf" % ("-Bold" if bold else "")
    else:
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf" % ("-Bold" if bold else "")
    return ImageFont.truetype(p, size)


def audio_features():
    """RMS and onset strength of the master at 24 fps (hop 1000 @ 24 kHz)."""
    p = os.path.join(CACHE, "audio24.npz")
    if os.path.exists(p):
        z = np.load(p)
        return z["rms"], z["onset"]
    import librosa
    y, sr = librosa.load(MASTER, sr=24000, mono=True)
    rms = librosa.feature.rms(y=y, frame_length=2000, hop_length=1000, center=True)[0]
    on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=1000)
    n = NFR + 1
    rms = np.pad(rms, (0, max(0, n - len(rms))))[:n]
    on = np.pad(on, (0, max(0, n - len(on))))[:n]
    os.makedirs(CACHE, exist_ok=True)
    np.savez(p, rms=rms, onset=on)
    return rms, on


def norm01(a, lo=5, hi=95):
    a0, a1 = np.percentile(a, lo), np.percentile(a, hi)
    return np.clip((a - a0) / (a1 - a0 + 1e-9), 0, 1)


# ---------------------------------------------------------------- archive
SHOT_META = {h["id"]: h for q in json.load(open(os.path.join(ROOT, "archive", "shortlist.json")))["05"]
             for h in q["hits"]}
# Hands-only windows (clip seconds), checked by eye on the first layer's
# out/peek.jpg and re-checked on our own contact frames. No faces.
HANDS = {
    "fb98eb71-ef18-5a08-be92-1458c20d46f2": (0.0, 14.5),   # The Electrician (1942): hands lacing relay wiring
    "51f9f132-8978-570f-8d63-38b04dd63e49": (0.0, 5.8),    # Friendship Seven (1962): hand at a lamp/jack panel
    "0ad9d726-c377-589e-b5ce-8262d75b2133": (0.0, 3.6),    # Speeding Speech (1950): hand probing a relay bank
}
CLIP_FPS = 2997 / 100.0
_MEM = {}


def clip_frames(sid):
    if sid in _MEM:
        return _MEM[sid]
    p = os.path.join(CACHE, sid[:8] + ".npy")
    if os.path.exists(p):
        a = np.load(p)
    else:
        src = os.path.join(CLIPS, sid + ".mp4")
        if not os.path.exists(src):
            os.makedirs(CLIPS, exist_ok=True)
            subprocess.run(["curl", "-s", "-o", src, SHOT_META[sid]["videoUrl"]], check=True)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", src, "-vf", "scale=320:240",
                              "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(-1, 240, 320).astype(np.float32) / 255.0
        np.save(p, a)
    _MEM[sid] = a
    return a


def clip_at(sid, ct):
    a = clip_frames(sid)
    lo, hi = HANDS[sid]
    ct = lo + (ct % (hi - lo))
    return a[max(0, min(len(a) - 1, int(round(ct * CLIP_FPS))))]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
