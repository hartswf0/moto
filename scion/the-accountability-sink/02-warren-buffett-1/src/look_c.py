"""LOOK C — "Griot Triple-Tell": one gesture told three ways at once, and the commentary eats the story.

Mechanism: three torn horizontal paper strips stacked in one frame, each telling the same moment
of the same archive march (Vrijheidsbond 1922, shot cf9d58f8) differently:
  1. WIDE   — the plate at its own speed (the camera's telling);
  2. JUMP   — a tighter crop whose playhead restarts at the bar's downbeat on every beat, so the same
              gesture is told four times per bar (MESA:M3: jump cuts inside a gesture, repetition);
  3. INSERT — a returning image from a book of inserts (camel, ticker tape, needle, coins, banner),
              chosen by the lyric. It arrives one beat early and stays until another insert replaces it.
Parasitism made literal: the insert strip grows by 2 px for every token the camel has eaten, and
those pixels are taken from the two telling strips. Strip heights always sum to 540 (measured).
The kora string: each seam is a plucked string whose vibration is driven by the master's measured
onset envelope (librosa), so a string keeps time like a teller. Debt (ALL:087): the seams tear
rougher with every completed pass, and a tally of the camel's load accumulates in the insert margin.
"""
import os
import numpy as np
from PIL import Image, ImageDraw
import ledger
from common import W, H, BEATS, LINES, CACHE, MASTER, load_clip, clip_frame, deckle, rng, beat_index, \
    first_beat_at_or_after, section_index

GENOME = {"insert_h0": 100, "insert_px_per_token": 2, "jump_zoom": 1.5, "string_modes": (2, 3),
          "string_amp_px": 9.0, "string_decay_s": 0.35, "string_hz": 7.0, "tear_amp0": 1.5,
          "tear_amp_per_pass": 0.9, "tritone": ((10, 4, 2), (150, 34, 18), (240, 196, 120)),
          "arrive_early_beats": 1}

BOOK = [  # returning inserts: keyword -> image. Every use is logged by insert_book_log().
    ("camel", ("camel",)),
    ("needle", ("needle",)),
    ("ruler", ("ruler",)),
    ("coins", ("widow", "coins", "breakfast", "donated", "$3")),
    ("tape", ("numbers", "billion", "valuation", "excel", "calculation", "review", "analyst")),
    ("banner", ("celebration", "meeting", "beloved", "libraries", "ceiling")),
]

_cache = {}


def _clip(key, fps, w, h, crop=None):
    k = (key, fps, w, h, crop)
    if k not in _cache:
        _cache[k] = load_clip(key, fps, w, h, crop)
    return _cache[k]


def onset_env():
    p = os.path.join(CACHE, "onset_02.npy")
    if os.path.exists(p):
        return np.load(p)
    import librosa
    y, sr = librosa.load(MASTER, sr=22050, mono=True)
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=512)
    env = env / (np.percentile(env, 99) + 1e-9)
    times = librosa.times_like(env, sr=sr, hop_length=512)
    a = np.stack([times, env])
    np.save(p, a)
    return a


def pluck(t):
    """Sum of decaying plucks from measured onsets in the last ~1 s."""
    a = onset_env()
    tt, ee = a[0], a[1]
    i1 = np.searchsorted(tt, t)
    i0 = np.searchsorted(tt, t - 1.0)
    v = 0.0
    for k in range(i0, i1):
        if ee[k] > 0.5:
            dt = t - tt[k]
            v += min(ee[k], 1.5) * np.exp(-dt / GENOME["string_decay_s"]) * np.cos(2 * np.pi * GENOME["string_hz"] * dt)
    return float(np.clip(v, -2.5, 2.5))


def insert_for(t):
    beat = BEATS[1] - BEATS[0]
    cur = None
    for l in LINES:
        if l["t0"] - GENOME["arrive_early_beats"] * beat <= t:
            low = l["text"].lower()
            for name, keys in BOOK:
                if any(k in low for k in keys):
                    cur = (name, l)
                    break
    return cur


def insert_book_log():
    log = {}
    for l in LINES:
        low = l["text"].lower()
        for name, keys in BOOK:
            if any(k in low for k in keys):
                log.setdefault(name, []).append({"t0": l["t0"], "line": l["text"]})
                break
    return log


def tritone(rgb):
    L = rgb.astype(np.float32).mean(2)
    lo, hi = np.percentile(L[::4, ::4], (2, 98))
    L = np.clip((L - lo) / max(1.0, hi - lo), 0, 1) ** 0.8
    a, b, c = (np.array(x, np.float32) for x in GENOME["tritone"])
    L = L[..., None]
    out = np.where(L < 0.5, a + (b - a) * (L / 0.5), b + (c - b) * ((L - 0.5) / 0.5))
    return np.clip(out, 0, 255).astype(np.uint8)


def fit(fr, w, h, zoom=1.0, cy=0.5):
    """Center-crop a frame to aspect w:h (with zoom), resize to (w,h)."""
    fh, fw = fr.shape[:2]
    ar = w / h
    cw = fw / zoom
    ch = cw / ar
    if ch > fh / zoom:
        ch = fh / zoom
        cw = ch * ar
    x0 = (fw - cw) / 2
    y0 = np.clip(fh * cy - ch / 2, 0, fh - ch)
    im = Image.fromarray(fr).crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, max(1, h)), Image.BILINEAR)
    return np.asarray(im)


def draw_insert(name, line, t, w, h):
    img = np.zeros((h, w, 3), np.uint8)
    if name in ("camel", "tape", "banner"):
        # a frieze of the same shot, each copy half a beat later: the griot's echo
        beat = BEATS[1] - BEATS[0]
        tw = int(h * 4 / 3)
        x = 64
        k = 0
        while x < w:
            tk = t - k * beat * 0.5
            if name == "camel":
                fr = clip_frame(_clip("camel", 25, 320, 240), 25, 21.0 + (tk % 6.0))[20:180]
            elif name == "tape":
                fr = clip_frame(_clip("tape", 25, 320, 240), 25, tk % 7.0)
            else:
                fr = clip_frame(_clip("banner", 12.5, 960, 720), 12.5, 1.5 + (tk % 4.0))
            tile = tritone(fit(fr, tw, h, 1.0, 0.5))
            img[:, x:min(w, x + tw)] = tile[:, :min(w, x + tw) - x]
            img[:, x:x + 3] = GENOME["tritone"][0]
            x += tw
            k += 1
    else:
        pim = Image.new("RGB", (w, h), GENOME["tritone"][0])
        d = ImageDraw.Draw(pim)
        cream = GENOME["tritone"][2]
        red = GENOME["tritone"][1]
        if name == "ruler":
            st = ledger.state(t)
            L = 80 + 6 * st["load"]                                   # the ruler is as long as the camel's loot
            d.rectangle([90, h // 2 - 14, min(w - 20, 90 + L), h // 2 + 14], fill=cream)
            for q in range(0, int(L), 12):
                d.rectangle([92 + q, h // 2 - 14, 93 + q, h // 2 - (2 if q % 60 else -6)], fill=GENOME["tritone"][0])
        elif name == "needle":
            st = ledger.state(t)
            cx = w // 2
            d.polygon(deckle([(80, h // 2 - 9), (w - 120, h // 2 - 9), (w - 60, h // 2), (w - 120, h // 2 + 9),
                              (80, h // 2 + 9)], 1.2, "needle"), fill=cream)
            ew = 20 + 9 * st["passes"]                              # the eye widens every pass
            d.rectangle([140, h // 2 - 4, 140 + ew, h // 2 + 4], fill=GENOME["tritone"][0])
        else:  # coins: the widow's two, until she gives them
            st = ledger.state(t)
            n = st["stacks"][ledger.WIDOW]
            r = min(h // 3, 46)
            for k in range(2):
                x = w // 2 - 70 + k * 100
                if k < n:
                    d.ellipse([x, h // 2 - r, x + 2 * r, h // 2 + r], fill=cream)
                    d.ellipse([x + r * 0.55, h // 2 - r * 0.45, x + r * 1.45, h // 2 + r * 0.45], fill=red)
                else:
                    for e, f in st["flying"]:
                        if e["kind"] == "coin" and e["coin"] == 1 - k:   # coins leave right-to-left order
                            pass
                    d.ellipse([x, h // 2 - r, x + 2 * r, h // 2 + r], outline=red, width=3)
            for e, f in st["flying"]:
                if e["kind"] == "coin":
                    x = w // 2 - 70 + (1 - e["coin"]) * 100
                    yy = h // 2 - r + f * h
                    d.ellipse([x, yy, x + 2 * r, yy + 2 * r], fill=cream)
        img = np.asarray(pim).copy()
    # margin tally: the camel's load, five-bar gates, in gold-cream
    st = ledger.state(t)
    img[:, :64] = GENOME["tritone"][0]
    for n in range(st["load"]):
        g, k = divmod(n, 5)
        col, row = g % 2, g // 2
        x0 = 8 + col * 28
        y0 = 8 + row * 16
        if y0 + 12 > h:
            break
        if k < 4:
            img[y0:y0 + 12, x0 + k * 5:x0 + k * 5 + 2] = (240, 196, 120)
        else:
            for q in range(20):
                yy = y0 + 11 - int(q * 0.55)
                img[yy:yy + 2, x0 + q] = (150, 34, 18)
    return img


def heights(t):
    st = ledger.state(t)
    h3 = GENOME["insert_h0"] + GENOME["insert_px_per_token"] * st["load"]
    h1 = (H - h3) // 2
    h2 = H - h3 - h1
    return h1, h2, h3


def render(t, return_counts=False):
    st = ledger.state(t)
    h1, h2, h3 = heights(t)
    band = _clip("band", 12.5, 960, 540, (960, 720, 0, 90))
    dur = band.shape[0] / 12.5
    # 1. WIDE: the camera's telling
    s1 = tritone(fit(clip_frame(band, 12.5, t % dur), W, h1, 1.0, 0.5))
    # 2. JUMP: every beat restarts the gesture from the bar's downbeat
    i = beat_index(t)
    bar0 = BEATS[max(0, i - (i % 4))]
    p = bar0 + (t - BEATS[max(i, 0)])
    s2 = tritone(fit(clip_frame(band, 12.5, p % dur), W, h2, GENOME["jump_zoom"], 0.92))
    # 3. INSERT
    ins = insert_for(t)
    name = ins[0] if ins else "banner"
    s3 = draw_insert(name, ins[1] if ins else None, t, W, h3)
    img = np.concatenate([s1, s2, s3], axis=0).copy()
    # torn seams that are also plucked strings
    pim = Image.fromarray(img)
    d = ImageDraw.Draw(pim)
    amp = GENOME["tear_amp0"] + GENOME["tear_amp_per_pass"] * st["passes"]
    v = pluck(t)
    for si, y in enumerate((h1, h1 + h2)):
        r = rng("seam", si, st["passes"])
        xs = np.linspace(0, W, 97)
        mode = GENOME["string_modes"][si]
        disp = GENOME["string_amp_px"] * v * np.sin(np.pi * mode * xs / W) * (1 if si == 0 else -1)
        tear = r.uniform(-amp, amp, len(xs))
        top = [(x, y + dd + tt - 3) for x, dd, tt in zip(xs, disp, tear)]
        bot = [(x, y + dd + tt2 + 3) for x, dd, tt2 in zip(xs[::-1], disp[::-1], r.uniform(-amp, amp, len(xs)))]
        d.polygon(top + bot, fill=GENOME["tritone"][0])
        d.line([(x, y + dd) for x, dd in zip(xs, disp)], fill=GENOME["tritone"][2], width=1)
    out = np.asarray(pim).copy()
    if return_counts:
        return out, {"h1": h1, "h2": h2, "h3": h3, "sum": h1 + h2 + h3, "insert": name, "pluck": v}
    return out
