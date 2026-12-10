#!/usr/bin/env python3
"""YouTube chapters for the long cut of THE ACCOUNTABILITY SINK.

LONG CUT LAYOUT (deterministic):
  4.0 s album card, then each film in playlist ORDER; after every film a 2.0 s
  interstitial card, except after the last film, which gets a 6.0 s end card.
  chapter start of film k = 4.0 + sum_{j<k} (ffprobe duration_j + 2.0)

Durations are read with ffprobe (format duration) from
  ../<folder>/final/out/final.mp4

YouTube rules respected in the "youtube" list:
  * first chapter at 00:00, at least 3 chapters, each chapter >= 10 s.
  * The 4.0 s album card is shorter than YouTube's 10 s minimum, so the 00:00
    chapter is labelled "Album card + 1. <track 1>" (the album card is its head);
    the 6.0 s end card is likewise the tail of the last chapter.
  * Timestamps are floored to the whole second, so each marker lands inside the
    preceding 2.0 s interstitial card (which names the next track) and never
    after the film's first frame.

Usage:
  python3 -I chapters.py          # print YouTube chapter block
  python3 -I chapters.py --json   # full table as JSON (exact floats too)
"""
import json, math, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALBUM_CARD, GAP, END_CARD = 4.0, 2.0, 6.0

# playlist order: (folder id, song title of record)
ORDER = [
    ("03-annual-report", "The Oracle's Annual Report"),
    ("01-oracle-of-omaha", "The Oracle of Omaha"),
    ("02-warren-buffett-1", "Warren Buffett (1)"),
    ("08-camel-through-the-needle", "Camel Through the Needle"),
    ("07-charitable-trust", "The Charitable Trust"),
    ("04-oracles-moat", "The Oracle's Moat"),
    ("09-golden-calf", "The Gospel of the Golden Calf"),
    ("05-unaccountability-machine", "The Unaccountability Machine"),
    ("10-unaccountability-machine-1", "The Unaccountability Machine (1)"),
    ("06-buck-stops-nowhere", "The Buck Stops Nowhere"),
    ("11-empty-plate", "The Oracle's Empty Plate"),
    ("12-warren-buffett", "Warren Buffett"),
    ("13-eulogy", "Eulogy For Warren Buffett"),
]


def ffprobe_duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", path], text=True)
    return float(out.strip())


def stamp(sec, hours=False):
    s = int(math.floor(sec + 1e-9))
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if hours else f"{m:02d}:{s:02d}"


def table():
    rows, t = [], ALBUM_CARD
    for i, (folder, title) in enumerate(ORDER):
        dur = ffprobe_duration(os.path.join(ROOT, folder, "final", "out", "final.mp4"))
        rows.append({"pos": i + 1, "folder": folder, "track_id": folder[:2],
                     "title": title, "start_s": round(t, 6), "duration_s": dur,
                     "end_s": round(t + dur, 6)})
        t += dur + (GAP if i < len(ORDER) - 1 else 0.0)
    total = t + END_CARD
    return rows, total


def youtube(rows, total):
    hours = total >= 3600
    chs = []
    for r in rows:
        label = f"{r['pos']}. {r['title']}"
        start = r["start_s"]
        if r["pos"] == 1:
            label, start = f"Album card + {label}", 0.0
        chs.append({"t": stamp(start, hours), "t_s": math.floor(start), "label": label})
    # validate YouTube constraints
    assert chs[0]["t_s"] == 0 and len(chs) >= 3
    ends = [c["t_s"] for c in chs[1:]] + [total]
    for c, e in zip(chs, ends):
        assert e - c["t_s"] >= 10, (c, e)
    return chs


def main():
    rows, total = table()
    chs = youtube(rows, total)
    if "--json" in sys.argv:
        print(json.dumps({"layout": {"album_card_s": ALBUM_CARD, "interstitial_s": GAP,
                                     "end_card_s": END_CARD},
                          "films": rows, "total_s": round(total, 6),
                          "total": stamp(total, total >= 3600),
                          "youtube_chapters": chs}, indent=1))
    else:
        for c in chs:
            print(f"{c['t']} {c['label']}")
        print(f"# total running time {stamp(total, total >= 3600)} ({total:.3f} s)")


if __name__ == "__main__":
    main()
