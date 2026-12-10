"""Canonical panel registry (OUL:cercle-vicieux: a panel has an immutable artwork ID).
Each panel is one archive shot window: (shot id, clip-relative in/out seconds, crop in source px or None).
Crops keep hands and objects; no face is the subject of any crop (checked by eye on the contact sheets)."""
import numpy as np
import common as C

REG = {
    # id          shot        in    out   crop(x,y,w,h) or None             what is in it
    'censor':   ('0c08c64c', 0.00, 1.20, None, 'a hand lifts a rubber stamp off a page: PASSED BY CENSOR'),
    'approved': ('33b03161', 0.00, 1.80, None, 'a hand stamps APPROVED on a rights form'),
    'sign':     ('33b03161', 4.00, 6.60, None, 'two hands, a pen, a form being signed'),
    'pad':      ('be0dce77', 0.00, 2.50, None, 'a hand presses a black box against a ruler'),
    'iron':     ('8d1a8969', 0.00, 2.80, None, 'a hand stamps a paper beside bricks of ore'),
    'pencil':   ('a9586264', 4.50, 10.5, None, 'a pencil checks boxes on a printed form'),
    'rows':     ('6bce1199', 3.20, 8.80, None, 'an office of rows of desks, far, no one singled out'),
    'drafting': ('c26fb53f', 0.00, 8.40, None, 'a vast drafting hall, far, no one singled out'),
    'hall':     ('f2894ed0', 0.00, 9.50, None, 'a long municipal hall of desks, backs to camera'),
    'bind':     ('98d06e73', 0.20, 2.60, (0, 200, 640, 280), 'stacked boards and a hand at a press (lower crop, no face)'),
    'ticket':   ('72c8a91d', 0.00, 1.20, None, 'a printer pushes out a strip of paper'),
    'cart':     ('b7c2d9ea', 0.00, 4.30, (0, 60, 320, 180), 'a cart stacked with bars, legs of bystanders cropped'),
    'coffin':   ('75ea50b8', 0.00, 2.60, (0, 0, 1438, 640), 'a coffin on a rail, no person in frame'),
    'shroud':   ('1919f7f7', 9.50, 13.0, (0, 380, 1438, 700), 'a wrapped coffin slid onto a bier (lower crop, no face)'),
}

_cache = {}


def panel(pid, w=200, fps=8):
    key = (pid, w, fps)
    if key not in _cache:
        sid, a, b, crop, _ = REG[pid]
        fr = C.frames(sid, a, b, fps, w, crop=crop, gray=True)
        _cache[key] = fr
    return _cache[key]


def ledger_rows(ids):
    rows = []
    for pid in ids:
        sid, a, b, crop, what = REG[pid]
        s = C.SHOTS[sid]
        rows.append(dict(panel=pid, id=s['id'], title=s['title'], year=s['year'], clip_in=a, clip_out=b,
                         source_in=round(s['in'] + a, 3), source_out=round(s['in'] + b, 3), crop=crop, what=what,
                         url=s['videoUrl'], rights='candidate, unchecked'))
    return rows
