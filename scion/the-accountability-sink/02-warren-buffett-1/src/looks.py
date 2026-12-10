"""Render the look test sheet, the motion test and the measured invariants for film 02.

    python3 -I src/looks.py            # sheet + motion test + invariants
    python3 -I src/looks.py --sheet    # sheet only
Deterministic: every frame is a pure function of t, the ledger and the archive frames.
"""
import os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from multiprocessing import Pool
import ledger, look_a, look_b, look_c, look_d
from common import W, H, LOOKS, MASTER, line_at, font, FONT_LABEL, FONT_HEAVY, CLIPS

MOMENTS = [  # (frame time, measured line onset it sits inside)
    (33.00, 31.60),
    (88.00, 87.02),
    (137.60, 136.80),   # defining passage: "But the widow gave two coins..." (coin 1 lands 137.40, coin 2 in flight)
]
LOOKSET = [
    ("A", "Civic Paper Ledger", "code-drawn Bass paper on a fixed Andersson stage; ledger-driven linear slides", look_a,
     ["Bass title: one element per beat; the noun joins the parade (TITLE_AFTER_BASS)",
      "fixed tableau; one bite per pass; joined ruler (ALL:087 recurrence)",
      "the widow's stack goes to 0; coins slide to the offering (regime)"]),
    ("B", "Pixel Tithe  [new]", "archive plate pays the camel with its own pixels; holes never heal", look_b,
     ["camel enters empty: archive silhouette, black = unpaid room",
      "tithe: hole px == camel px (exact); jump-back retell (MESA:M3)",
      "the only zero: two coin discs cut, ringed, sent to the dish"]),
    ("C", "Griot Triple-Tell", "one march told 3 ways; insert strip eats the telling strips; kora seams", look_c,
     ["returning insert arrives a beat early: camel frieze (MESA:M3)",
      "jump strip restarts each beat; insert grown by 2 px/token",
      "coins insert; seams plucked by the master's onsets"]),
    ("D", "Debt Palimpsest", "every pass overprinted on one sheet; camel and coins cut clean through", look_d,
     ["1 print: the camel is the only clean paper",
      "3 passes of ink: debt accumulates (ALL:087)",
      "5 layers; the widow's two coins are clean paper"]),
]
CW, CH = 400, 225


def wrap(txt, n):
    out, cur = [], ""
    for w in txt.split():
        if len(cur) + len(w) + 1 > n:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    out.append(cur)
    return out


def sheet():
    os.makedirs(LOOKS, exist_ok=True)
    LW = 250
    CAP = 66
    top = 70
    Wd = LW + len(MOMENTS) * (CW + 10) + 10
    Hd = top + len(LOOKSET) * (CH + CAP + 14) + 40
    sh = Image.new("RGB", (Wd, Hd), (14, 12, 10))
    d = ImageDraw.Draw(sh)
    fT, fL, fS, fB = font(FONT_HEAVY, 20), font(FONT_LABEL, 12), font(FONT_LABEL, 11), font(FONT_HEAVY, 15)
    d.text((14, 10), "THE ACCOUNTABILITY SINK · 02 Warren Buffett (1) · look test sheet", font=fT, fill=(236, 226, 200))
    d.text((14, 38), "lead MESA:M3 (griot collage) · support VID:TITLE_AFTER_BASS, ALL:087 (recurrence/debt) · regime Parasitism"
           " · every cell rendered by src/looks.py; archive shots cited in LOOKS.md", font=fS, fill=(200, 170, 110))
    counts = {}
    for li, (L, name, mech, mod, prims) in enumerate(LOOKSET):
        y = top + li * (CH + CAP + 14)
        d.text((14, y + 4), f"{L} · {name}", font=fB, fill=(236, 176, 60))
        for k, ln in enumerate(wrap(mech, 32)):
            d.text((14, y + 28 + 15 * k), ln, font=fL, fill=(220, 210, 190))
        for mi, (t, t0) in enumerate(MOMENTS):
            x = LW + mi * (CW + 10)
            fr, c = mod.render(t, True) if mod in (look_b, look_c, look_d) else (mod.render(t), None)
            if mod is look_a:
                c = {"palette": look_a.palette_count(fr)[0]}
            if c and "cm" in c:
                c.pop("cm")
            counts[f"{L}@{t}"] = c
            sh.paste(Image.fromarray(fr).resize((CW, CH), Image.LANCZOS), (x, y))
            ln, _ = line_at(t)
            lyric = ln["text"] if ln else ""
            d.text((x, y + CH + 3), f"{L}{mi + 1} · t={t:.2f}s (line @ {t0:.2f}s)", font=fL, fill=(236, 226, 200))
            d.text((x, y + CH + 18), "“" + (lyric[:66] + ("…" if len(lyric) > 66 else "")) + "”", font=fS, fill=(200, 170, 110))
            extra = ""
            if mod is look_b:
                extra = f" [holes {c['hole_px']} = camel {c['camel_px']} + dish {c['offering_px']}" + \
                        (f" + flight]" if c["in_flight"] else "]")
            if mod is look_c:
                extra = f" [{c['h1']}+{c['h2']}+{c['h3']}={c['sum']}]"
            if mod is look_a:
                extra = f" [{c['palette']} colours]"
            for k, ln2 in enumerate(wrap(prims[mi] + extra, 70)[:2]):
                d.text((x, y + CH + 33 + 14 * k), ln2, font=fS, fill=(170, 200, 170))
    d.text((14, Hd - 26), "Moments: 33.00 / 88.00 / 137.60 s sit inside measured lines (cues.json). "
           "Ledger: 88 tithes 34.16–205.03 s; coins 137.07 / 137.51 s (beat-quantised from line onset).",
           font=fS, fill=(150, 140, 120))
    p = os.path.join(LOOKS, "test-sheet.jpg")
    sh.save(p, quality=90)
    return p, counts


T0, DURATION, FPS = 136.0, 12.0, 24


def _motion_frame(i):
    t = T0 + i / FPS
    img, c = look_b.render(t, True)
    c.pop("cm")
    return i, img.tobytes(), c


def motion():
    n = int(DURATION * FPS)
    tmp = os.path.join(LOOKS, "_motion_video.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", tmp],
                          stdin=subprocess.PIPE)
    look_b.cuts()
    stats = []
    with Pool(2) as pool:
        for i, buf, c in pool.imap(_motion_frame, range(n), chunksize=4):
            ff.stdin.write(buf)
            c["t"] = round(T0 + i / FPS, 4)
            stats.append(c)
    ff.stdin.close()
    ff.wait()
    out = os.path.join(LOOKS, "motion-test.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ss", str(T0), "-t", str(DURATION), "-i", MASTER,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out],
                   check=True)
    os.remove(tmp)
    return out, stats


def invariants(stats, counts):
    still = [s for s in stats if s["in_flight"] == 0]
    diffs = [s["hole_px"] - s["camel_px"] - s["offering_px"] for s in still]
    # C: strip heights sum on a dense scan of the whole song
    csum = sorted({sum(look_c.heights(t)) for t in np.arange(0, 214.7, 0.5)})
    apal = sorted({look_a.palette_count(look_a.render(t))[0] for t in np.arange(30, 214, 6.1)})
    led = ledger.summary()
    res = {
        "B_pixel_conservation": {
            "claim": "hole pixels (exact paper RGB 241,233,214) == camel-filled pixels + offering-dish pixels",
            "frames_measured": len(still), "frames_with_token_in_flight_excluded": len(stats) - len(still),
            "max_abs_diff_px": int(max(abs(x) for x in diffs)) if diffs else None,
            "hole_px_first_last": [still[0]["hole_px"], still[-1]["hole_px"]] if still else None,
            "status": "measured, pass" if diffs and max(abs(x) for x in diffs) == 0 else "measured, FAIL"},
        "B_widow_zero": {"coins": led["coins"], "offering_px_end": stats[-1]["offering_px"],
                         "status": "structural (ledger assert) + measured dish px"},
        "C_strip_heights_sum": {"values_seen": csum, "status": "measured, pass" if csum == [540] else "measured, FAIL"},
        "A_palette_count": {"values_seen": apal, "status": "measured, pass" if apal == [4] else "measured, FAIL"},
        "ledger": led,
        "sheet_cells": counts,
        "insert_book": look_c.insert_book_log(),
    }
    json.dump(res, open(os.path.join(LOOKS, "invariants.json"), "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    import fetch  # downloads any missing archive shot into out/ (no-op when present)
    p, counts = sheet()
    print("sheet", p)
    if "--sheet" in sys.argv:
        sys.exit(0)
    out, stats = motion()
    print("motion", out)
    r = invariants(stats, counts)
    print(json.dumps({k: v.get("status") for k, v in r.items() if isinstance(v, dict) and "status" in v}, indent=1))
