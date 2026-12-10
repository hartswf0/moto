"""Shared cut ledger for looks B and C: cuts only on measured events.

Events = timed lyric line onsets (cues.json) + section starts (beatgrids.json).
Question lines go to the network map (302f6306): "where does it go?".
Everything else cycles through the hands-only shots.
"""
from common import LINES, GRID, USABLE, is_question, clip_at, CLIP_FPS, clip_frames

MAP = "302f6306-83b7-5821-b524-6de9d88c7430"
HANDS = [k for k in USABLE if k != MAP]


def events():
    ev = [(l["t0"], l["text"], is_question(l["text"])) for l in LINES]
    for s in GRID["sections"]:
        if s["t0"] > 0.5 and all(abs(s["t0"] - e[0]) > 0.6 for e in ev):
            ev.append((s["t0"], "(section %.2f s)" % s["t0"], False))
    return sorted(ev)


def ledger(hands_only=False):
    out = []; k = 0; mapin = 0.0
    for t0, txt, q in events():
        if q and not hands_only:
            sid = MAP; cin = mapin % 12.0; mapin += 4.0
            win = (cin, USABLE[MAP]["win"][0][1])
        else:
            sid = HANDS[k % len(HANDS)]; k += 1
            wins = USABLE[sid]["win"]
            win = wins[(k // len(HANDS)) % len(wins)]
            cin = win[0]
        out.append(dict(t0=round(t0, 3), shot=sid, win=[round(win[0], 3), round(win[1], 3)], line=txt))
    return out


def source_at(t, led):
    """(shot_id, clip_time) for film time t; ping-pong inside the shot's window."""
    cur = led[0]
    for e in led:
        if e["t0"] <= t:
            cur = e
    a, b = cur["win"]
    n = len(clip_frames(cur["shot"])) / CLIP_FPS
    b = min(b, n - 0.05)
    L = max(0.2, b - a)
    u = (max(0.0, t - cur["t0"])) % (2 * L)
    ct = a + (u if u < L else 2 * L - u)
    return cur["shot"], ct, cur
