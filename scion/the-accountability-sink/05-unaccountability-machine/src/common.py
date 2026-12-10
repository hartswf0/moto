"""Shared inputs for film 05: cues, audio features, archive shots, fonts.

Everything is measured from files; nothing is hand-timed except the choice
of which lyric lines are the three sheet moments (and those times are
taken inside the measured cue spans).
"""
import json, os, subprocess, hashlib
import numpy as np
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
OUT = os.path.join(FILM, "out")
CLIPS = os.path.join(OUT, "clips")
CACHE = os.path.join(OUT, "cache")
LOOKS = os.path.join(FILM, "looks")
MASTER = os.path.join(ROOT, ".masters", "05.ogg")

FPS = 24
W, H = 960, 540

CUES = json.load(open(os.path.join(ROOT, "cues.json")))["05"]
GRID = json.load(open(os.path.join(ROOT, "src", "beatgrids.json")))["05"]
DUR = GRID["duration_s"]                      # 71.471 s
NFR = int(DUR * FPS)                          # 1715 frames
LINES = [l for l in CUES["lines"] if l.get("timed")]
QUESTION_WORDS = ("where is", "where does", "who is")


def is_question(text):
    t = text.lower()
    return any(q in t for q in QUESTION_WORDS)


def lyric_at(t):
    """Lyric of record sounding at t (or the last one before it)."""
    best = None
    for l in LINES:
        if l["t0"] <= t + 1e-6:
            best = l
    if best is None:
        return "(before first line)"
    if t > best["t1"] + 0.6:
        return "(after) " + best["text"]
    return best["text"]


# The three sheet moments. Times are chosen inside measured cue spans.
MOMENTS = [
    dict(key="M1", t=15.50, why="inside cue 14.60-17.42 s (cues.json)"),
    dict(key="M2", t=43.60, why="inside cue 42.94-45.12 s; first question of the proof scene"),
    dict(key="M3", t=65.60, why="inside cue 64.70-68.92 s; DEFINING: the question to the machine",
         defining=True),
]
MOTION_T0, MOTION_DUR = 58.0, 12.0          # inside the 40.4-71.5 s proof scene


def font(size, mono=True, bold=False):
    if mono:
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf" % ("-Bold" if bold else "")
    else:
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf" % ("-Bold" if bold else "")
    return ImageFont.truetype(p, size)


# ---------------------------------------------------------------- audio
def audio_features():
    """RMS and onset strength of the master at exactly 24 fps (hop 1000 @ 24 kHz)."""
    p = os.path.join(CACHE, "audio24.npz")
    if os.path.exists(p):
        z = np.load(p)
        return z["rms"], z["onset"]
    import librosa
    y, sr = librosa.load(MASTER, sr=24000, mono=True)
    hop = 1000
    rms = librosa.feature.rms(y=y, frame_length=2000, hop_length=hop, center=True)[0]
    on = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    n = NFR + 1
    rms = np.pad(rms, (0, max(0, n - len(rms))))[:n]
    on = np.pad(on, (0, max(0, n - len(on))))[:n]
    os.makedirs(CACHE, exist_ok=True)
    np.savez(p, rms=rms, onset=on)
    return rms, on


def norm01(a, lo=5, hi=95):
    a0, a1 = np.percentile(a, lo), np.percentile(a, hi)
    return np.clip((a - a0) / (a1 - a0 + 1e-9), 0, 1)


def smooth(a, n):
    k = np.ones(n) / n
    return np.convolve(np.pad(a, (n // 2, n - 1 - n // 2), mode="edge"), k, mode="valid")


# ---------------------------------------------------------------- archive
SHOTS = json.load(open(os.path.join(ROOT, "archive", "shortlist.json")))["05"]
SHOT_META = {h["id"]: h for q in SHOTS for h in q["hits"]}

# Hands-only, face-free usable windows (clip seconds) and crop boxes
# (fractions of the 320x240 frame). Checked by eye on out/peek.jpg and
# out/crops.jpg. Shots with readable faces (056939f6, 2b4d78be, 94b18a63,
# e9c14b20) are never used. 9d994bbe has a face from 1.3 to 3.5 s and
# 302f6306 cuts to men at desks from 14.3 s: both excluded (out/peek/full_*.png).
USABLE = {
    "fb98eb71-ef18-5a08-be92-1458c20d46f2": dict(win=[(0.0, 14.5)], crop=(0, 0, 1, 1), what="hands lacing relay wiring"),
    "0ad9d726-c377-589e-b5ce-8262d75b2133": dict(win=[(0.0, 3.6)], crop=(0, 0, 1, 1), what="hand probing a relay bank"),
    "51f9f132-8978-570f-8d63-38b04dd63e49": dict(win=[(0.0, 5.8)], crop=(0, 0, 1, 1), what="hand at a lamp/jack panel"),
    "b0d2b96c-e38e-5b3a-8068-3e9764ffae65": dict(win=[(0.0, 5.5)], crop=(0, 0, 1, 1), what="hands at a switchboard keyset"),
    "9d994bbe-990f-597b-b7d5-ae1586d1c348": dict(win=[(0.0, 1.2), (3.6, 6.7)], crop=(0, 0, 1, 1), what="clock-dial hand; hand on jacks"),
    "4774c7f6-35e8-5071-8bb2-db151cc86de0": dict(win=[(0.0, 5.3)], crop=(0.25, 0, 1, 1), what="hands on an accounting machine keyboard"),
    "6b8a18e6-ce7c-5a9e-ab8c-f0a35fadd72c": dict(win=[(0.0, 3.3)], crop=(0, 0, 1, 1), what="arm reaching across a cord board"),
    "302f6306-83b7-5821-b524-6de9d88c7430": dict(win=[(0.0, 14.2)], crop=(0, 0, 1, 1), what="network map of the USA (no people)"),
}


def short(i):
    return i[:8]


_MEM = {}


def clip_frames(shot_id):
    """Grey float32 frames [n,240,320] in 0..1 at the clip's native rate (29.97)."""
    if shot_id not in _MEM:
        _MEM[shot_id] = _clip_frames(shot_id)
    return _MEM[shot_id]


def _clip_frames(shot_id):
    p = os.path.join(CACHE, short(shot_id) + ".npy")
    if os.path.exists(p):
        return np.load(p)
    src = os.path.join(CLIPS, shot_id + ".mp4")
    if not os.path.exists(src):
        url = SHOT_META[shot_id]["videoUrl"]
        os.makedirs(CLIPS, exist_ok=True)
        subprocess.run(["curl", "-s", "-o", src, url], check=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "scale=320:240",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 240, 320).astype(np.float32) / 255.0
    np.save(p, a)
    return a


CLIP_FPS = 2997 / 100.0


def clip_at(shot_id, ct):
    a = clip_frames(shot_id)
    i = int(round(ct * CLIP_FPS))
    return a[max(0, min(len(a) - 1, i))]


_MOT = {}


def clip_motion(shot_id):
    if shot_id not in _MOT:
        _MOT[shot_id] = _clip_motion(shot_id)
    return _MOT[shot_id]


def _clip_motion(shot_id):
    """Mean absolute frame difference per clip frame (grey levels 0..255), 4x downsampled."""
    a = clip_frames(shot_id)[:, ::4, ::4]
    d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2)) * 255
    return np.concatenate([[d[0] if len(d) else 0], d])


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]
