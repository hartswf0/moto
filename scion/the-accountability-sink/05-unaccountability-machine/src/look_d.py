"""LOOK D · THE ULTRASTABLE EDITOR (new). The edit itself is a homeostat.

Mechanism: nobody chooses the cuts. A single Ashby unit has one essential
variable, the audio-visual mismatch

    e(t) = m(t) - a(t)

m = the measured motion energy of the picture now on screen (archive shot,
causal 0.5 s mean, normalised to the corpus p90), a = the master's onset
envelope (0.5 s mean, normalised). While |e| > BOUND for DWELL frames the
uniselector steps to its next position, and every position is a fixed,
seeded configuration (shot, in-point, zoom, pan). A cut happens exactly and
only when the uniselector steps. The edit therefore hunts when the song
changes (each question is a disturbance) and settles when picture motion
matches the music. At "Who is responsible..." (64.70 s) the cabinet opens:
the frame folds back into the 5x5 table of all 25 configurations, i.e. the
machine's whole repertoire and the parameters a person set (S080 disclosure).
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from common import (W, H, FPS, NFR, font, clip_at, clip_motion, clip_frames, CLIP_FPS, USABLE,
                    short, audio_features, norm01, smooth)
from draw import glow, AMBER, PHOS, RED, uniselector, frame_to_rgb, grain, clock

SEED, NPOS = 1948, 25
BOUND, DWELL, REFRACT, AVG = 0.30, 6, 4, 12
T_OPEN, T_FOLD = 64.70, 0.9
STRIP = 64
_S = None


def configs():
    r = np.random.default_rng(SEED + 4)
    ids = list(USABLE)
    out = []
    for p in range(NPOS):
        sid = ids[int(r.integers(len(ids)))]
        wins = USABLE[sid]["win"]
        a, b = wins[int(r.integers(len(wins)))]
        n = len(clip_frames(sid)) / CLIP_FPS
        b = min(b, n - 0.05)
        cin = float(r.uniform(a, max(a, b - 1.0)))
        z = float(r.uniform(1.0, 1.7))
        px, py = float(r.uniform(0, 1)), float(r.uniform(0, 1))
        out.append(dict(pos=p, shot=sid, win=[round(a, 3), round(b, 3)], cin=round(cin, 3), zoom=round(z, 3),
                        pan=[round(px, 3), round(py, 3)]))
    return out


def playhead(c, dt):
    a, b = c["cin"], c["win"][1]
    L = max(0.2, b - a)
    u = dt % (2 * L)
    return a + (u if u < L else 2 * L - u)


def run(policy="auto"):
    """policy 'auto' = ultrastable editor; 'off' = fixed control (never steps)."""
    global _S
    if policy == "auto" and _S is not None:
        return _S
    C = configs()
    # both signals as ranks (empirical CDFs), so 'as busy as the music' is commensurable
    allm = np.sort(np.concatenate([clip_motion(k) for k in USABLE]))
    p90 = float(np.percentile(allm, 90))
    _, onset = audio_features()
    so = smooth(onset, AVG)
    a = np.searchsorted(np.sort(so), so) / len(so)
    pos, t_enter, out_n, last_step = 0, 0.0, 0, -99
    mh = []; rec = dict(pos=[], e=[], m=[], a=[], ct=[], cuts=[])
    for f in range(NFR + 1):
        t = f / FPS
        c = C[pos]
        ct = playhead(c, t - t_enter)
        mm = clip_motion(c["shot"]); m_now = np.searchsorted(allm, mm[min(len(mm) - 1, int(round(ct * CLIP_FPS)))]) / len(allm)
        mh.append(m_now)
        m = float(np.mean(mh[-AVG:]))
        e = m - a[f]
        rec["pos"].append(pos); rec["e"].append(e); rec["m"].append(m); rec["a"].append(a[f]); rec["ct"].append(ct)
        out_n = out_n + 1 if abs(e) > BOUND else 0
        if policy == "auto" and out_n >= DWELL and f - last_step >= REFRACT:
            pos = (pos + 1) % NPOS; t_enter = (f + 1) / FPS; last_step = f; mh = mh[-2:]
            rec["cuts"].append(dict(frame=f + 1, t=round((f + 1) / FPS, 3), pos=pos, shot=C[pos]["shot"],
                                    e=round(e, 3)))
    for k in ("pos", "e", "m", "a", "ct"):
        rec[k] = np.array(rec[k])
    rec["configs"] = C; rec["p90"] = float(p90)
    if policy == "auto":
        _S = rec
    return rec


def crop(img, c, ow, oh):
    x0, y0, x1, y1 = USABLE[c["shot"]]["crop"]
    sub = img[int(y0 * 240):int(y1 * 240), int(x0 * 320):int(x1 * 320)]
    hh, ww = sub.shape
    tw = ww / c["zoom"]; th = tw * oh / ow
    if th > hh:
        th = hh; tw = th * ow / oh
    ox = c["pan"][0] * (ww - tw); oy = c["pan"][1] * (hh - th)
    sub = sub[int(oy):int(oy + th), int(ox):int(ox + tw)]
    return frame_to_rgb(sub, tint=(1.0, 0.95, 0.84), lift=0.03).resize((ow, oh), Image.BILINEAR)


def frame(t):
    S = run(); C = S["configs"]
    f = min(int(round(t * FPS)), NFR)
    pos = int(S["pos"][f]); c = C[pos]
    fh = H - STRIP
    base = Image.new("RGB", (W, H), (8, 8, 9))
    fold = 0.0 if t < T_OPEN else min(1.0, (t - T_OPEN) / T_FOLD)
    fold = fold * fold * (3 - 2 * fold)
    full = crop(clip_at(c["shot"], S["ct"][f]), c, W, fh)
    gw, gh, pad = 5, 5, 6
    cw, chh = (W - pad * 6) // 5, (fh - pad * 6) // 5
    def cell(p):
        return pad + (p % 5) * (cw + pad), pad + (p // 5) * (chh + pad)
    if fold > 0:
        for p, cc in enumerate(C):
            ct = playhead(cc, t - T_OPEN) if p != pos else S["ct"][f]
            im = crop(clip_at(cc["shot"], ct), cc, cw, chh)
            if p != pos:
                im = Image.fromarray((np.asarray(im, np.float32) * 0.55).astype(np.uint8))
            base.paste(im, cell(p))
        # the current configuration flies back into its slot
        gx, gy = cell(pos)
        sw = int(W + (cw - W) * fold); sh = int(fh + (chh - fh) * fold)
        ox = int(gx * fold); oy = int(gy * fold)
        if fold < 1.0:
            base.paste(full.resize((sw, sh), Image.BILINEAR), (ox, oy))
        else:
            base.paste(full.resize((cw, chh), Image.BILINEAR), (gx, gy))
    else:
        base.paste(full, (0, 0))
    base = grain(base, f + 7, 6)
    lay = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(lay)
    am = tuple(int(v * 0.8) for v in AMBER)
    if fold > 0:
        # wiper path through the table: the last 12 steps
        cuts = [k for k in S["cuts"] if k["frame"] <= f][-12:]
        pts = [(cell(k["pos"])[0] + cw // 2, cell(k["pos"])[1] + chh // 2) for k in cuts]
        if len(pts) > 1 and fold > 0.6:
            d.line(pts, fill=(170, 60, 40), width=1)
            for q in pts:
                d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], outline=(170, 60, 40))
        gx, gy = cell(pos)
        if fold > 0.6:
            d.rectangle([gx - 2, gy - 2, gx + cw + 1, gy + chh + 1], outline=RED, width=3)
            for p in range(NPOS):
                x0, y0 = cell(p)
                d.text((x0 + 4, y0 + 3), "%02d %s" % (p + 1, short(C[p]["shot"])[:4]), fill=am, font=font(10))
    # strip: uniselector, essential-variable trough, two traces, counters
    sy = H - STRIP
    d.line([0, sy, W, sy], fill=am)
    stepping = abs(S["e"][f]) > BOUND
    uniselector(d, 40, sy + 32, 24, pos, col=AMBER, hot=RED, lit=stepping)
    tx0, tx1, ty = 90, 330, sy + 32
    cx, cy, R = (tx0 + tx1) / 2, ty + 70, 90
    d.arc([cx - R, cy - R, cx + R, cy + R], start=-90 - 40, end=-90 + 40, fill=am, width=2)
    d.arc([cx - R + 24, cy - R + 24, cx + R - 24, cy + R - 24], start=-90 - 40, end=-90 + 40, fill=am)
    for sg in (-1, 1):
        a = math.radians(sg * BOUND / 1.0 * 38)
        d.line([cx + (R - 26) * math.sin(a), cy - (R - 26) * math.cos(a), cx + (R + 4) * math.sin(a), cy - (R + 4) * math.cos(a)], fill=RED)
    a = math.radians(float(np.clip(S["e"][f], -1, 1)) * 38)
    d.line([cx + 40 * math.sin(a), cy - 40 * math.cos(a), cx + (R + 2) * math.sin(a), cy - (R + 2) * math.cos(a)], fill=RED if stepping else AMBER, width=3)
    # traces: picture motion m (amber) vs music a (phosphor), last 6 s
    gx0, gx1, gy0, gy1 = 350, 690, sy + 8, sy + STRIP - 8
    d.rectangle([gx0, gy0, gx1, gy1], outline=(70, 60, 40))
    f0 = max(0, f - 6 * FPS)
    for arr, col in ((S["a"], PHOS), (S["m"], AMBER)):
        pts = [(gx1 - (f - k) / (6 * FPS) * (gx1 - gx0), gy1 - float(arr[k]) * (gy1 - gy0)) for k in range(f0, f + 1)]
        if len(pts) > 1:
            d.line(pts, fill=col, width=2)
    for k in S["cuts"]:
        if f0 <= k["frame"] <= f:
            xx = gx1 - (f - k["frame"]) / (6 * FPS) * (gx1 - gx0)
            d.line([xx, gy0, xx, gy1], fill=RED)
    ncut = sum(1 for k in S["cuts"] if k["frame"] <= f)
    fz = font(11)
    d.text((702, sy + 8), "CUT %03d  POS %02d  %s" % (ncut, pos + 1, clock(t)), fill=AMBER, font=fz)
    if fold > 0.3:
        d.text((702, sy + 26), "SEED %d BOUND %.2f DWELL %d FR" % (SEED, BOUND, DWELL), fill=RED, font=fz)
        d.text((702, sy + 42), "SET BY A PERSON (SWARM 05)", fill=RED, font=fz)
    else:
        d.text((702, sy + 26), "SRC %s %.2fs  Z%.2f" % (short(c["shot"]), S["ct"][f], c["zoom"]), fill=am, font=fz)
        d.text((702, sy + 42), "e %+.2f  m %.2f  a %.2f" % (S["e"][f], S["m"][f], S["a"][f]), fill=am, font=fz)
    return glow(base, lay, 2, 0.7)


if __name__ == "__main__":
    S = run(); O = run("off")
    print("cuts", len(S["cuts"]), "frac |e|>B auto %.3f off %.3f" % ((np.abs(S["e"]) > BOUND).mean(), (np.abs(O["e"]) > BOUND).mean()))
    for t0 in range(0, 72, 6):
        print(t0, sum(1 for k in S["cuts"] if t0 <= k["t"] < t0 + 6))
