"""Film 02 "Warren Buffett (1)" -- FINAL, whole song 0 -> 214.738 s (hard cut on the master's last sample).

A griot's parade passes the same paper-cut civic stage again and again; each pass adds a debt (BIBLE 02).
Medium: full-colour Saul Bass paper cut-outs + the 1941 Rex parade archive; reds / oxblood / cream.
Seven acts, a turn every 30-45 s; the second half is louder and denser than the first.

Run:   python3 -I final.py            render (chunks cached in out/chunks, keyed by their shot specs)
       python3 -I final.py stills 31 62 107   stills to out/stills/
       python3 -I final.py strip       1 fps strip(s) -> final-strip*.jpg
"""
import os, sys, json, math, hashlib, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *                                   # noqa: F401,F403
import engine as E                                     # noqa: E402

VERSION = "v3-repair"

# =====================================================================================
# spec helpers
# =====================================================================================
def A(src, ct=0.0, fr="full", bg="ox", sp=1.0, push=0.08, zoom=1.0, ax=0.5, ay=0.5, duo="red", gain=1.0,
      slide=None, retell=False, rot=0.0, pan=(0, 0), sat=1.32):
    return dict(k="a", src=src, ct=ct, fr=fr, bg=bg, sp=sp, push=push, zoom=zoom, ax=ax, ay=ay, duo=duo, gain=gain,
                slide=slide, retell=retell, rot=rot, pan=list(pan), sat=sat)

def K(fn, **kw):
    return dict(k="cast", fn=fn, **kw)

def X(kind, **kw):
    return dict(k=kind, **kw)

# =====================================================================================
# THE FILM: scenes (a, b, [shots]).  a/b are lyric-of-record times (cues.json) snapped to measured onsets;
# inside a scene the cuts are placed on the strongest measured onsets nearest an even division.
# =====================================================================================
S = snap
SCENES = [
    # ---------------- ACT I  THE PARADE FORMS (0 - 23.6) ------------------------------------------------------
    (0.0, S(1.75), [X("opener")]),
    (S(1.75), S(7.19), [A("rex_crowd", 0.2, "rect", "red", slide="r"),
                        A("rex_flower", 0.5, "circle", "cream", slide="u"),
                        K("oracle_back", src="rex_palm", ct=0.3)]),
    (S(7.19), 11.02, [A("rex_teal", 0.0, "full", push=0.12),
                      K("desk", pose="paper", bg="red")]),
    (11.02, S(14.34), [X("num", src="db558592", ct=4.0, text="$157", sub=None),
                       X("num", src="72f206a1", ct=0.5, text="BILLION", sub=None)]),
    (S(14.34), S(19.14), [X("dip", a=("e9b6df36", 0.5), b=("e929bb69", 0.3)),
                          X("dip", a=("72581186", 3.5), b=("bbccfe44", 2.0)),
                          X("dip", a=("8ffeee5d", 4.0), b=("96beebf8", 0.5))]),
    (S(19.14), 23.58, [K("hand_can", bg="ox"),
                       A("rex_red", 0.0, "tall", "ox", slide="d", rot=-2.0),
                       K("traces")]),
    # ---------------- ACT II  THE CORPORATE CELEBRATION (23.6 - 48.1) -----------------------------------------
    (23.58, S(31.05), [A("933fd809", 2.0, "full"),
                       A("2afc78a1", 3.0, "rect", "ink", slide="l"),
                       A("dc821998", 1.0, "full"),
                       A("b3794af0", 6.0, "circle", "red", slide="u"),
                       A("933fd809", 9.0, "wide", "red", slide="l"),
                       K("camel_sil")]),
    # repair: the title sequence is four hard cuts now (type jumps scale and ground on the measured onsets)
    (S(31.05), S(33.03), [X("title", lines=["EVERYBODY"], obj=None, bg="red", size=170),
                          X("title", lines=["RELAX."], obj=None, bg="ox", size=260)]),
    (S(33.03), S(34.98), [X("title", lines=["THIS A CAMEL."], obj="camel", bg="red"),
                          X("title", lines=["THIS A CAMEL."], obj="camel_big", bg="cream")]),
    (S(34.98), S(43.12), [K("camel_parade", src="rex_arch", load=1),
                          A("camelsil", 21.0, "full", zoom=1.18, ay=0.0, push=0.06),
                          A("camelsil", 14.5, "rect", "cream", zoom=1.6, ay=0.25, slide="l"),
                          K("camel_parade", src="rex_flower", load=2),
                          A("662b7668", 2.0, "wide", "red", slide="r")]),
    (S(43.12), S(48.09), [K("frog", view="wide", bg="cream"),
                          A("36819db7", 2.2, "full", push=0.1),
                          K("frog", view="close", bg="cream"),
                          K("lid", bg="ox")]),
    # ---------------- ACT III  WE RAN THE NUMBERS (48.1 - 87.0): the office archive; the Oracle revealed ------
    (S(48.09), S(52.02), [A("8287cff3", 0.0, "wide", "ink", duo="ink", slide="r"),
                          A("f2894ed0", 1.0, "rect", "red", slide="l"),
                          A("221ee09a", 0.5, "full"),
                          A("9af58e95", 3.0, "full", push=0.12)]),
    # repair: the 52-62 s lull is now an accelerating onset-cut run of counting rooms, boards, pours and vaults
    (S(52.02), S(56.0), [A("054c001e", 1.0, "full", push=0.16, duo="force"),
                         A("165014b7", 0.5, "full", push=0.12),
                         A("88b6baf2", 2.0, "full", push=0.2),
                         A("a27c3714", 0.3, "rect", "red", slide="r")]),
    (S(56.0), S(59.5), [A("3b9d2889", 2.0, "full", push=0.18),
                        A("a725e070", 3.0, "full", push=0.22),
                        A("c33d39ad", 0.5, "full", push=0.15),
                        A("1dccd3c3", 1.0, "full", push=0.2),
                        A("97cda27d", 2.0, "full", push=0.18)]),
    (S(59.5), S(62.08), [A("47af3fa7", 0.5, "full", push=0.25, duo="ink"),
                         A("64da8189", 1.5, "full", push=0.22),
                         A("4c951b23", 2.0, "full", push=0.3, duo="force")]),
    # repair: the reveal is sinister from frame one (below, 3/4, brow up, underlit, gold lenses); the kind mask
    # flickers in for 6 frames only, then the ticker-lens slip comes at once
    (S(62.08), S(69.24), [K("oracle", expr="gold", view="low", bg="under", flicker=True, yaw=0.42, low=1.0),
                          K("oracle", expr="oracle", view="lenses", bg="under"),
                          A("18d9bf16", 1.0, "full", push=0.1),
                          K("oracle", expr="sly", view="low", bg="under"),
                          A("f6433334", 0.5, "rect", "red", slide="r"),
                          A("b5bb1c4f", 1.5, "circle", "ox", slide="l")]),
    (S(69.24), S(87.02), [A("db558592", 10.0, "full"),
                          A("b7c2d9ea", 0.5, "full", push=0.12, duo="ink"),
                          A("c7589243", 0.0, "full"),
                          A("7a6ff37f", 0.5, "full", push=0.2),
                          A("91eea98b", 0.5, "full", duo="ink"),
                          K("frog", view="wide", bg="red"),
                          A("e8288b13", 3.0, "full", push=0.14),
                          A("f221f77a", 1.5, "rect", "red", duo="force", slide="r"),
                          A("c20c3729", 0.5, "full"),
                          A("623e9711", 0.5, "full", push=0.2),
                          K("palm", n=9, close_at=0.8),
                          A("221ee09a", 3.0, "rect", "red", slide="l"),
                          A("50c3bced", 2.0, "full", push=0.15)]),
    # ---------------- ACT IV  THE RULER (87.0 - 127.8): mansions vs blue-collars; the shadow; the burner ------
    (S(87.02), S(89.29), [X("title", lines=["EVERYBODY RELAX.", "THIS A RULER."], obj="ruler", bg="ox")]),
    (S(89.29), S(91.24), [X("title", lines=["THIS A RULER."], obj="ruler2", bg="red")]),
    (S(91.24), S(101.42), [A("72581186", 0.5, "full", push=0.1),
                           A("799360eb", 1.0, "rect", "ox", slide="r"),
                           A("d0efafc1", 0.5, "full", push=0.14),
                           A("a43e2358", 0.3, "full", duo="ink"),
                           A("d2ed8576", 1.0, "circle", "cream", duo="ink", slide="u"),
                           K("oracle_back", src="d2ed8576", ct=3.0),
                           A("7c8cecb3", 1.0, "rect", "red", slide="l")]),
    (S(101.42), S(111.24), [K("bag", worse=True),
                            A("96beebf8", 1.5, "full", push=0.12),
                            A("b58f0372", 0.5, "full"),
                            K("shadow", g0=0.0, g1=0.5),
                            A("97e9dfbc", 2.0, "full"),
                            K("shadow", g0=0.5, g1=1.0)]),
    # repair: the money shots run full-bleed with a push, cut against the bank-run crowd and the clerks' pool
    (S(111.24), S(117.14), [A("7a4f7c1d", 8.0, "full", push=0.2),
                            A("d7f40e3b", 0.3, "full", duo="force", push=0.1),
                            A("325aa49a", 1.0, "full", push=0.24),
                            A("bbccfe44", 5.0, "full", push=0.1),
                            A("1e13e74d", 1.0, "full", push=0.22),
                            A("99084d6e", 2.0, "full", push=0.24)]),
    (S(117.14), S(121.6), [K("burner", view="close", n0=0, n1=1),
                           K("frog", view="close", bg="ox"),
                           K("burner", view="close", n0=1, n1=2),
                           K("frog", view="wide", bg="ox"),
                           K("oracle", expr="gold", view="low", bg="under")]),
    (S(121.6), S(127.76), [K("sink"),
                           A("f79b2427", 0.5, "full", push=0.2),
                           A("1f05d828", 1.0, "rect", "cream", slide="u"),
                           A("7346d01a", 0.5, "full"),
                           A("c3be0375", 0.3, "full", push=0.16)]),
    # ---------------- ACT V  CAPITAL / THE WIDOW / SOW (127.8 - 158.0) ---------------------------------------
    # repair: no rewind of the opener; the parade has become the crowd outside the exchange and the bank
    (S(127.76), S(131.58), [A("d7f5da90", 0.2, "full", push=0.16),
                            A("4e8420ad", 0.3, "circle", "red", slide="l"),
                            A("9259a269", 0.5, "full", push=0.18)]),
    (S(131.58), S(134.0), [X("title", lines=["RELAX."], obj=None, bg="ox", size=260),
                           X("title", lines=["THIS CAPITAL."], obj="capital", bg="red")]),
    (S(134.0), S(136.84), [A("8654fdf2", 0.5, "full", push=0.1),
                           A("32d6cbbc", 3.0, "full", push=0.16)]),
    (S(136.84), S(140.6), [K("widow", mode="offer"),
                           K("widow", mode="drop")]),
    (S(140.6), S(144.88), [K("palm", n=12, close_at=0.6),
                           A("39d6b8c4", 1.0, "full"),
                           A("e19c52da", 2.0, "rect", "red", slide="d")]),
    (S(144.88), S(147.16), [X("title", lines=["EVERYBODY RELAX.", "WATCH ME SOW."], obj="sow", bg="red")]),
    (S(147.16), S(148.34), [A("3e0c591a", 1.0, "full", push=0.15)]),
    (S(148.34), S(150.59), [X("title", lines=["WATCH ME SOW."], obj="sprout", bg="ox")]),
    (S(150.59), S(157.97), [A("c511aae4", 2.0, "full"),
                            A("b63bf343", 1.0, "full"),
                            K("frog", view="wide", bg="red"),
                            A("221ee09a", 4.5, "full"),
                            K("oracle", expr="lean", view="low", lens="gold", bg="under"),
                            A("988e2d32", 1.0, "full", push=0.2)]),
    # ---------------- ACT VI  THE ANNUAL MEETING (158.0 - 193.0): loudest; the tithe camel; brands parade -----
    (S(157.97), S(168.04), [A("c8187763", 4.0, "full", push=0.16),
                            A("72581186", 6.0, "circle", "red", slide="u"),
                            A("47caf0ed", 3.0, "full"),
                            A("8fa2b113", 1.0, "full", push=0.16),
                            A("c7589243", 0.0, "tall", "ox", slide="d"),
                            A("e9b6df36", 6.0, "full", push=0.22),
                            A("925ae363", 1.0, "rect", "ink", slide="l"),
                            A("e0e5ab5a", 2.0, "full", push=0.12),
                            A("33e35faa", 1.0, "full", push=0.18)]),
    (S(168.04), S(172.44), [A("86990282", 2.5, "full", push=0.16, ay=0.3),
                            A("d0efafc1", 2.0, "full", push=0.24),
                            A("eaf16419", 2.0, "rect", "red", slide="r"),
                            A("dc821998", 4.0, "full")]),
    # repair: the brand parade is broken by full-bleed factory/brand inserts so no composition holds
    (S(172.44), S(178.9), [X("brands", bgsrc="rex_flower", i0=0),
                           A("683d17db", 2.0, "full", push=0.2, duo="force"),
                           X("brands", bgsrc="rex_teal", i0=4),
                           A("30f21f82", 0.5, "full", push=0.18),
                           X("brands", bgsrc="rex_palm", i0=8),
                           A("10c52146", 2.0, "full", push=0.2, duo="force")]),
    (S(178.9), S(183.61), [K("needle_camel", eye=0.05, big=True),
                           A("408b1444", 1.0, "full", push=0.1),
                           K("chair", bg="glow")]),
    (S(183.61), S(193.0), [A("coffee", 0.0, "full", gain=1.45),
                           K("oracle", expr="flare", view="low", bg="under", yaw=0.4, roll=0.08, brow_up=30),
                           A("6f4290de", 0.5, "circle", "red", slide="l"),
                           A("27650769", 1.0, "full"),
                           A("coffee", 9.0, "full", gain=1.45),
                           A("fae13ae5", 1.0, "full", push=0.2),
                           K("palm", n=14, close_at=0.45),
                           A("98fd564a", 2.0, "full", push=0.16)]),
    # ---------------- ACT VII  THE INEVITABLE ENDING (193.0 - 214.738) ---------------------------------------
    (S(193.0), S(204.78), [X("camelfill", ct=20.6, fill=0),
                           K("frog", view="close", bg="ox"),
                           X("camelfill", ct=22.4, fill=2),
                           K("shadow", g0=0.8, g1=1.0),
                           X("camelfill", ct=24.0, fill=4),
                           K("oracle", expr="flare", view="lenses"),
                           K("frog", view="wide", bg="red"),
                           K("burner", view="close", n0=2, n1=3),
                           X("camelfill", ct=25.0, fill=5)]),
    (S(204.78), S(209.21), [K("desk", pose="coke", bg="ember"),
                            K("chair", bg="cream"),
                            A("b4153531", 2.0, "full", push=0.1)]),
    # repair: the needle ending -- a steel needle seen from below, the parade camel's head and forelegs through a
    # bevelled eye that stretches on the onsets; cut every 0.85-1.1 s; hard cut on the last sample
    (S(209.21), T_END, [X("needle2", cam="wide"),
                        K("oracle", expr="gold", view="lenses", bg="under"),
                        X("needle2", cam="head"),
                        X("point"),
                        X("needle2", cam="eye"),
                        X("needle2", cam="wide2")]),
]

# fixed internal cuts where a scene must cut on a specific measured onset
PIN = {(S(209.21), T_END): [210.303, 211.255, 212.126, 212.973, 213.844]}


def cut_scene(a, b, n):
    if n == 1: return [a, b]
    key = (a, b)
    if key in PIN and len(PIN[key]) == n - 1:
        return [a] + PIN[key] + [b]
    cuts = [a]
    for i in range(1, n):
        ideal = a + (b - a) * i / n
        seg = (b - a) / n
        cands = [(t, s) for t, s in onsets_in(cuts[-1] + 0.45, b - 0.45 * (n - i)) if abs(t - ideal) < 0.45 * seg]
        if cands:
            t = max(cands, key=lambda q: q[1] - 0.25 * abs(q[0] - ideal) / seg)[0]
        else:
            t = ideal
        cuts.append(float(t))
    return cuts + [b]


def build_shots():
    shots = []
    for a, b, specs in SCENES:
        c = cut_scene(a, b, len(specs))
        for i, sp in enumerate(specs):
            d = dict(sp); d["ts"], d["te"] = round(c[i], 4), round(c[i + 1], 4)
            shots.append(d)
    return shots


SHOTS = build_shots()
STARTS = np.array([s["ts"] for s in SHOTS])


def shot_at(t):
    i = int(np.searchsorted(STARTS, t + 1e-9) - 1)
    return i, SHOTS[max(0, i)]

# =====================================================================================
# archival shots
# =====================================================================================
SLIDE = {"l": (-700, 0), "r": (700, 0), "u": (0, -420), "d": (0, 420)}


def arch_layer(sp, t, w, h, k):
    ts = sp["ts"]; u = (t - ts) / max(1e-3, sp["te"] - ts)
    ct = sp["ct"] + (t - ts) * sp["sp"]
    if sp.get("retell"):   # griot: on every strong onset inside the shot, jump back 0.48 s and tell it again
        ct -= 0.48 * sum(1 for o in STRONG if ts < o <= t)
    img, mono = frame(sp["src"], ct)
    img = cover(img, w, h, u, sp["push"], sp["zoom"], sp["ax"], sp["ay"], sp["pan"], seed=k)
    return grade(img, mono, sp["duo"], sat=sp.get("sat", 1.32), gain=sp["gain"])


def slide_off(sp, t):
    if not sp.get("slide"): return (0, 0)
    d = t - sp["ts"]; f = max(0.0, 1 - d / 0.125)                  # 3 frames, linear (Bass: no easing)
    dx, dy = SLIDE[sp["slide"]]
    drift = 14 * (d / max(0.5, sp["te"] - sp["ts"]))
    return (dx * f - (drift if sp["slide"] in "lr" else 0), dy * f - (drift if sp["slide"] in "ud" else 0))


def r_arch(sp, t, k):
    if sp["fr"] == "full":
        return arch_layer(sp, t, W, H, k)
    x, y, w, h = SHAPES[sp["fr"]]
    base = ground(sp["bg"])
    lay = arch_layer(sp, t, w, h, k)
    shape = sp["fr"] if sp["fr"] in ("circle", "arch") else "rect"
    return card(base, lay, (x, y, w, h), shape, seed=int(sp["ts"] * 10), slide=slide_off(sp, t), rot=sp["rot"])


def r_dip(sp, t, k):
    """diptych: the empire (left) against the insurance estimator (right), split by a cream paper strip."""
    base = ground("ox")
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    for side, (src, ct) in (("left", sp["a"]), ("right", sp["b"])):
        img, mono = frame(src, ct + t - sp["ts"])
        x, y, w, h = (40, 60, 590, 600) if side == "left" else (650, 60, 590, 600)
        lay = grade(cover(img, w, h, u, 0.1, 1.0, seed=k + (side == "left")), mono)
        f = max(0.0, 1 - (t - sp["ts"]) / 0.125)
        off = (0, -760 * f) if side == "left" else (0, 760 * f)
        base = card(base, lay, (x, y, w, h), "rect", seed=7 + (side == "left"), slide=off)
    return base


def r_num(sp, t, k):
    """the sung number, cut out of paper and slapped over the vault: lyric-of-record typography."""
    f = arch_layer(dict(A(sp["src"], sp["ct"], push=0.1), ts=sp["ts"], te=sp["te"]), t, W, H, k)
    f = f * 0.72
    d = t - sp["ts"]
    txt = sp["text"]
    appear = min(1.0, d / 0.3)
    put_type(f, txt, 250 if len(txt) < 6 else 190, W / 2, H / 2, CREAM, seed=len(txt), appear=appear)
    return f

# =====================================================================================
# cast shots (cast.py imported; the Oracle staged per the sinister note)
# =====================================================================================
def flare_at(t, ts):
    d = since_strong(t)
    return max(0.0, 1 - d / 0.28) if t - d >= ts - 1e-6 else 0.0


UNDER = ("#f06a2c", "#070102")   # hard underlight: a single warm source below the frame, black above


def cs_oracle(sp, t, k):
    ts, te = sp["ts"], sp["te"]; u = (t - ts) / (te - ts)
    if sp.get("flicker"):   # the kind mask flickers in for 6 frames on the first strong onset, then is gone
        on = [o for o, s_ in onsets_in(ts + 0.35, te - 0.2) if s_ >= 0.3]
        if on and 0 <= t - on[0] < 6 / FPS:
            cv = cast_canvas(ground("cream"))
            C.render(cv, C.oracle(t, "smile"), "cutout", C.fit(C.ORACLE_BOX, W, H, 0.02), t=t)
            return cast_out(cv)
    bgk = sp.get("bg")
    if bgk == "cream":
        bg = ground("cream")
    elif bgk == "under":
        bg = glow(UNDER[0], UNDER[1], cx=0.5, cy=1.08, r=0.95)
    else:
        bg = glow("#b8202a", "#1c0306", cy=0.75, r=0.9)
    cv = cast_canvas(bg)
    expr = sp.get("expr", "watch")
    over = {kk: sp[kk] for kk in ("yaw", "low", "roll", "brow_up", "menace") if kk in sp}
    if sp.get("lens") is not None: over["lens"] = sp["lens"]
    if expr not in ("smile",):
        fl = flare_at(t, ts)
        if fl > 0: over["flare"] = fl
    if sp.get("slip"):     # the mask slips: front and level -> 3/4, below, underlit, hooded (in 0.5 s)
        q = min(1.0, (t - ts) / 0.5)
        over.update(yaw=0.34 * q, low=0.45 + 0.5 * q, menace=q, roll=0.07 * q)
    parts = C.oracle(t, expr, **over)
    views = {"bust": C.fit(C.ORACLE_BOX, W, H, 0.02), "low": C.fit((200, 250, 800, 1150), W, H, 0.0),
             "lenses": C.fit((230, 250, 770, 560), W, H, 0.0)}
    views["low"] = C.fit((170, 120, 830, 1000), W, H, 0.0, anchor=(0.5, 0.56)) if bgk == "under" else views["low"]
    v0 = views[sp.get("view", "bust")]
    v = (v0[0] * (1 + 0.08 * u), v0[1] - v0[0] * 0.08 * u * 500, v0[2] - v0[0] * 0.08 * u * 420)
    C.render(cv, parts, "cutout", v, t=t)
    out = cast_out(cv)
    if bgk == "under":
        out = menace(out, roll=sp.get("droll", 5.5 if sp.get("view") == "low" else 2.5), key=0.2 if sp.get("view") == "low" else 0.08)
    return out


def menace(img, roll=5.0, key=0.2):
    """camera below him: keystone (the crown recedes, the chest looms), a dutch tilt, and a hard underlight
    (black above, a hot single source below)."""
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    d = key * W
    dst = np.float32([[d, -0.04 * H], [W - d, -0.04 * H], [W + 0.06 * W, H], [-0.06 * W, H]])
    M = cv2.getPerspectiveTransform(src, dst)
    R = np.vstack([cv2.getRotationMatrix2D((W / 2, H / 2), roll, 1.12), [0, 0, 1]])
    out = cv2.warpPerspective(img, (R @ M).astype(np.float32), (W, H), borderMode=cv2.BORDER_CONSTANT,
                              borderValue=(10, 2, 3))
    g = np.clip((yy - H * 0.05) / (H * 0.95), 0, 1)[..., None]
    light = 0.32 + 0.95 * g ** 1.4
    warm = np.array([1.0, 0.86, 0.72], np.float32)[None, None, :] * g + (1 - g)
    return out * light * warm


def cs_oracle_back(sp, t, k):
    """his back, huge in the foreground, watching the parade go by (glasses arms over the ears)."""
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    img, mono = frame(sp["src"], sp["ct"] + t - sp["ts"])
    bg = grade(cover(img, W, H, u, 0.06, seed=k), mono) * 0.85
    cv = cast_canvas(bg)
    s0 = H / 640.0
    v = (s0 * (1.0 + 0.05 * u), W * 0.70 - 500 * s0, H * 0.62 - 380 * s0)
    C.render(cv, C.oracle_back(t, turn=0.15 * math.sin(t)), "silhouette", v, t=t, opts={"rim_light": 0.9})
    return cast_out(cv)


def cs_desk(sp, t, k):
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    bg = {"red": glow("#e0484a", "#3a0609", cy=0.4), "ox": glow("#9a2a2c", "#140204", cy=0.4),
          "ember": glow("#ffb25a", "#5a0d10", cy=0.35)}[sp.get("bg", "red")]
    cv = cast_canvas(bg)
    v0 = C.fit(C.DESK_BOX, W, H, 0.0)
    v = (v0[0] * (1 + 0.06 * u), v0[1] - v0[0] * 0.06 * u * 960, v0[2] - v0[0] * 0.06 * u * 420)
    sip = min(1.0, u * 1.4) if sp.get("pose") == "coke" else None
    C.render(cv, C.oracle_desk(t, pose=sp.get("pose", "paper"), turn=sp.get("turn", 0.0), sip=sip), "silhouette", v, t=t)
    return cast_out(cv)


def cs_hand_can(sp, t, k):
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    cv = cast_canvas(glow("#a8242c", "#1a0306", cx=0.55, cy=0.8, r=0.85))
    C.render(cv, C.oracle_hand_can(t, lift=min(1, u * 1.6), squeeze=0.4 + 0.4 * math.sin(t * 5)), "cutout",
             C.fit(C.HAND_BOX, W, H, 0.02), t=t)
    return cast_out(cv)


def cs_traces(sp, t, k):
    """the traces: Cherry Coke, the breakfast bag, the folded paper -- the empty passenger seat of the parade."""
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    cv = cast_canvas(ground("cream"))
    parts = C.stack(C.newspaper(420, 560, 640, 420, rot=-0.12), C.burger_bag(650, 470, 300, 380, crumple=0.3),
                    C.cherry_can(880, 560, 1.0, rot=0.08, t=t))
    v0 = C.fit((80, 200, 1100, 820), W, H, 0.04)
    C.render(cv, parts, "cutout", (v0[0] * (1 + 0.1 * u), v0[1] - 50 * u, v0[2] - 30 * u), t=t)
    return cast_out(cv)


def cs_bag(sp, t, k):
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    worse = sp.get("worse", False)
    cv = cast_canvas(glow(UNDER[0], UNDER[1], cy=1.05, r=0.9) if worse else ground("red"))
    if worse:   # the recurrence is worse: the bag crushed flat, the empties piling up around it
        parts = C.stack(C.burger_bag(500, 540, 420, 520, crumple=0.65 + 0.3 * u),
                        C.cherry_can(760, 650, 0.9, rot=-0.1, t=t, name="c1"), C.cherry_can(300, 690, 0.8, rot=1.45, t=t, name="c2"),
                        C.cherry_can(860, 700, 0.75, rot=1.3, t=t, name="c3"), C.cherry_can(180, 640, 0.7, rot=0.3, t=t, name="c4"))
    else:
        parts = C.stack(C.burger_bag(500, 520, 420, 520, crumple=0.2 + 0.2 * u), C.cherry_can(780, 640, 0.9, rot=-0.1, t=t))
    v0 = C.fit((80 if worse else 150, 200, 980 if worse else 900, 860), W, H, 0.04)
    C.render(cv, parts, "cutout", (v0[0] * (1 + 0.12 * u), v0[1] - 60 * u, v0[2] - 40 * u), t=t)
    return cast_out(cv)


def camel_view(u, s=0.72, y=0.5):
    v0 = C.fit(C.CAMEL_BOX, W, H, 0.05)
    sc = v0[0] * s
    return (sc, -sc * 1010 + (W + sc * 860) * u, H * y - sc * 520)


def cs_camel_parade(sp, t, k):
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    img, mono = frame(sp["src"], 0.2 + t - sp["ts"])
    bg = grade(cover(img, W, H, u, 0.08, seed=k), mono, duo="force") if sp.get("duo") else grade(cover(img, W, H, u, 0.08, seed=k), mono)
    cv = cast_canvas(bg * 0.8)
    C.render(cv, C.camel(t, walk=True, speed=1.6, load=sp.get("load", 1)), "cutout",
             camel_view(0.25 + 0.5 * u, 0.62, 0.62), t=t)
    return cast_out(cv)


def cs_camel_sil(sp, t, k):
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    cv = cast_canvas(glow("#f0a050", "#7a1012", cy=0.6))
    C.render(cv, C.camel(t, walk=True, speed=1.6, load=0), "silhouette", camel_view(0.1 + 0.6 * u, 0.9, 0.55), t=t)
    return cast_out(cv)


def cs_frog(sp, t, k):
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    h = heat_at(t)
    bg = ground(sp.get("bg", "cream"))
    cv = cast_canvas(bg)
    if sp.get("view") == "close":
        v0 = C.fit((230, 170, 770, 600), W, H, 0.0)
    else:
        v0 = C.fit(C.FROG_BOX, W, H, 0.03)
    v = (v0[0] * (1 + 0.07 * u), v0[1] - v0[0] * 0.07 * u * 500, v0[2] - v0[0] * 0.07 * u * 450)
    C.render(cv, C.frog(t, heat=h), "cutout", v, t=t)
    return cast_out(cv)


def cs_lid(sp, t, k):
    cv = cast_canvas(glow("#a8242c", "#1a0306", cy=0.7))
    C.render(cv, C.oracle_stroke_lid(t, heat=heat_at(t)), "cutout", C.fit(C.STROKE_BOX, W, H, 0.02), t=t)
    return cast_out(cv)


def cs_burner(sp, t, k):
    """his hand turns the burner up a notch, on the measured onsets."""
    ts, te = sp["ts"], sp["te"]
    n0, n1 = sp["n0"], sp["n1"]
    hits = [o for o, s in onsets_in(ts + 0.1, te) if s >= 0.3][: max(1, n1 - n0)]
    turn = n0 / 3
    for i, o in enumerate(hits):
        if t >= o: turn = (n0 + min(1.0, (t - o) / 0.08) * 1 + i) / 3   # click: 2 frames
    turn = min(1.0, turn)
    cv = cast_canvas(ground("ink"))
    v = C.fit((280, 860, 1120, 1260), W, H, 0.0) if sp.get("view") == "close" else C.fit(C.BURNER_BOX, W, H, 0.02)
    C.render(cv, C.oracle_burner(t, turn=turn, heat=heat_at(t)), "cutout", v, t=t)
    return cast_out(cv)


def cs_palm(sp, t, k):
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    ca = sp.get("close_at", 0.8)
    cv = cast_canvas(glow("#c22a32", "#200407", cx=0.6, cy=0.7))
    C.render(cv, C.coins_to_palm(t, k=min(1, u / ca), n=sp.get("n", 7), close=max(0, (u - ca) / (1 - ca))), "cutout",
             C.fit(C.PALM_BOX, W, H, 0.02), t=t)
    return cast_out(cv)


def cs_shadow(sp, t, k):
    ts, te = sp["ts"], sp["te"]; u = (t - ts) / (te - ts)
    cv = cast_canvas(ground("cream"))
    g = sp["g0"] + (sp["g1"] - sp["g0"]) * u
    C.render_shadow_wall(cv, t, grow=g, workers=6, glint=flare_at(t, ts),
                         pal={"wall_side": "#d9c3a0", "step": "#8a2a24", "wall_dark": "#5a1a18"})
    return cast_out(cv)


def cs_sink(sp, t, k):
    u = (t - sp["ts"]) / (sp["te"] - sp["ts"])
    cv = cast_canvas(ground("red"))
    v0 = C.fit(C.SINK_BOX, W, H, 0.02)
    C.render(cv, C.sink(t, swirl=1.0, level=1 - 0.3 * u, things=("coin", "house", "coin", "frog"), speed=1.6), "cutout",
             (v0[0] * (1 + 0.1 * u), v0[1] - 50 * u, v0[2] - 40 * u), t=t)
    return cast_out(cv)


def cs_widow(sp, t, k):
    ts, te = sp["ts"], sp["te"]; u = (t - ts) / (te - ts)
    cv = cast_canvas(ground("ox"))
    if sp["mode"] == "offer":
        parts = C.widows_coins(t, offer=min(1, u * 1.3), drop=0.0)
    else:
        parts = C.widows_coins(t, offer=1.0, drop=min(1, u * 1.15))
    v0 = C.fit(C.COINS_BOX, W, H, 0.03)
    # a slow push-in toward the two coins across both shots (the proof scene keeps its stillness)
    g = 0.5 * u + (0.5 if sp["mode"] == "drop" else 0.0)
    z = 1 + 0.16 * g
    fx, fy = 420.0, 700.0                       # between the coins and the palm, in cast units
    sx = v0[0] * z
    v = (sx, v0[1] + (v0[0] - sx) * fx, v0[2] + (v0[0] - sx) * fy)
    C.render(cv, parts, "cutout", v, t=t)
    out = cast_out(cv)
    gl = flare_at(t, ts)
    if gl > 0:                                  # coin glint: a four-point star flashes off each coin face
        for p in parts:
            if p.name.endswith("_face") and p.name.startswith("coin") and isinstance(p.geom, np.ndarray):
                c = p.geom.mean(0); X0, Y0 = c[0] * v[0] + v[1] - 10, c[1] * v[0] + v[2] - 12
                star(out, X0, Y0, 70 * gl, gl)
    return out


def star(img, x, y, r, a):
    """a four-point glint: two thin cream spikes and a soft core."""
    if r < 2: return
    m = np.zeros((H, W), np.float32)
    x, y = int(x), int(y)
    for (dx, dy) in ((1, 0), (0, 1)):
        cv2.line(m, (int(x - dx * r), int(y - dy * r)), (int(x + dx * r), int(y + dy * r)), 1.0, 3, cv2.LINE_AA)
    cv2.circle(m, (x, y), max(2, int(r * 0.12)), 1.0, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 1.6) * 1.6 + cv2.GaussianBlur(m, (0, 0), 7) * 0.8
    img[:] = img + (np.array([255, 246, 220], np.float32) - img) * np.clip(m * a, 0, 1)[..., None]


def cs_chair(sp, t, k):
    if sp.get("bg") == "glow":
        cv = cast_canvas(glow("#e2683e", "#3a0508", cy=0.5)); style = "silhouette"
    else:
        cv = cast_canvas(ground("cream")); style = "cutout"
    C.render(cv, C.empty_chair(t, rock=1.0, decay=0.0), style, C.fit(C.CHAIR_BOX, W, H, 0.04), t=t)
    return cast_out(cv)


def cs_needle_camel(sp, t, k):
    """the camel walks up to the paper needle's eye and stops: it does not fit."""
    ts, te = sp["ts"], sp["te"]; u = (t - ts) / (te - ts)
    cv = cast_canvas(ground("red"))
    big = sp.get("big", False)
    stop = min(1.0, u * 1.6)
    cs = 0.9 if big else 0.62
    cam = C.place(C.camel(t, walk=stop < 1, speed=1.6, load=4 if big else 1), -900 + 980 * stop, 120 if big else 260, cs)
    ndl = C.needle(960, 450, 880, eye=sp.get("eye", 0.05))
    v = C.fit((0, 0, 1600, 900), W, H, 0.0)
    C.render(cv, C.stack(cam, ndl), "cutout", v, t=t)
    return cast_out(cv)


CAST = dict(oracle=cs_oracle, oracle_back=cs_oracle_back, desk=cs_desk, hand_can=cs_hand_can, traces=cs_traces,
            bag=cs_bag, camel_parade=cs_camel_parade, camel_sil=cs_camel_sil, frog=cs_frog, lid=cs_lid,
            burner=cs_burner, palm=cs_palm, shadow=cs_shadow, sink=cs_sink, widow=cs_widow, chair=cs_chair,
            needle_camel=cs_needle_camel)

# =====================================================================================
# Bass titles (the four "Everybody relax. This a ___" lines; the noun is a paper object joining the parade)
# =====================================================================================
def draw_ruler(base, cx, cy, L, rot, seed=3):
    hgt = L * 0.11
    pts = [(-L / 2, -hgt / 2), (L / 2, -hgt / 2), (L / 2, hgt / 2), (-L / 2, hgt / 2)]
    c, s = math.cos(rot), math.sin(rot)
    tr = lambda p: (cx + p[0] * c - p[1] * s, cy + p[0] * s + p[1] * c)
    m = poly_mask([tr(p) for p in deckle(pts, 1.5, seed, 14)], W, H)
    sh = cv2.GaussianBlur(np.roll(np.roll(m, 12, 0), 9, 1), (0, 0), 6)
    base *= (1 - 0.5 * sh)[..., None]
    base[:] = base * (1 - m[..., None]) + MUST * m[..., None]
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for i in range(1, 36):
        x = -L / 2 + L * i / 36
        tl = hgt * (0.45 if i % 6 == 0 else 0.22)
        d.line([tr((x, -hgt / 2)), tr((x, -hgt / 2 + tl))], fill=255, width=4)
    tk = np.asarray(im, np.float32)[..., None] / 255
    base[:] = base * (1 - tk) + INK * tk
    return base


def draw_capital(base, cx, cy, s, t):
    """an Ionic capital cut from cream paper: abacus slab, two volutes (ink spirals), the shaft below."""
    pts = [(-1.0, -0.2), (1.0, -0.2), (1.0, 0.05), (0.7, 0.05), (0.62, 0.3), (0.5, 1.6), (-0.5, 1.6),
           (-0.62, 0.3), (-0.7, 0.05), (-1.0, 0.05)]
    m = poly_mask(deckle([(cx + x * s, cy + y * s) for x, y in pts], 2.0, 5, 16), W, H)
    vol = np.zeros((H, W), np.float32)
    for sx in (-1, 1):
        c = (int(cx + sx * 0.78 * s), int(cy + 0.22 * s))
        cv2.circle(vol, c, int(0.3 * s), 1.0, -1, cv2.LINE_AA)
    m = np.maximum(m, vol)
    sh = cv2.GaussianBlur(np.roll(np.roll(m, 14, 0), 10, 1), (0, 0), 7)
    base *= (1 - 0.5 * sh)[..., None]
    base[:] = base * (1 - m[..., None]) + CREAM * m[..., None]
    ink = Image.new("L", (W, H), 0); d = ImageDraw.Draw(ink)
    for sx in (-1, 1):
        c = (cx + sx * 0.78 * s, cy + 0.22 * s)
        rot = t * 2.5 * sx
        pts = [(c[0] + 0.28 * s * (1 - a / 14) * math.cos(a * sx + rot), c[1] + 0.28 * s * (1 - a / 14) * math.sin(a * sx + rot))
               for a in np.linspace(0, 12.5, 120)]
        d.line(pts, fill=255, width=6)
    for j in range(5):   # flutes
        x = cx + (-0.36 + 0.18 * j) * s
        d.line([(x, cy + 0.45 * s), (x, cy + 1.6 * s)], fill=255, width=4)
    ik = np.asarray(ink, np.float32)[..., None] / 255
    base[:] = base * (1 - ik) + OX * ik
    return base


def r_title(sp, t, k):
    ts, te = sp["ts"], sp["te"]; d = t - ts; u = d / (te - ts)
    base = ground(sp["bg"])
    obj = sp.get("obj")
    lines = sp["lines"]
    ys = [H * 0.3, H * 0.52] if len(lines) == 2 else [H * 0.3]
    if obj is None: ys = [H * 0.36, H * 0.6] if len(lines) == 2 else [H * 0.5]
    # objects behind/below the type
    if obj == "camel":
        cv = cast_canvas(base)
        C.render(cv, C.camel(t, walk=True, speed=1.6, load=0), "cutout", camel_view(0.12 + 0.55 * u, 0.62, 0.74), t=t)
        base = cast_out(cv)
    elif obj == "camel_big":   # jump-cut closer: the camel fills the frame under the type
        cv = cast_canvas(base)
        C.render(cv, C.camel(t, walk=True, speed=1.6, load=0), "cutout", camel_view(0.42 + 0.22 * u, 1.25, 0.86), t=t)
        base = cast_out(cv)
    elif obj == "ruler":
        x = -400 + (W / 2 + 400) * min(1, d / 0.16)
        base = draw_ruler(base, x, H * 0.78, 980, -0.04)
    elif obj == "ruler2":
        # the ruler raps down on each measured onset (a teacher's ruler; a ruler of men)
        hits = [o for o, s in onsets_in(ts, te) if s >= 0.25]
        ang = -0.9
        for o in hits:
            if t >= o: ang = -0.9 + 0.9 * min(1, (t - o) / 0.06) if t - o < 0.25 else -0.9 + 0.9 * max(0, 1 - (t - o - 0.25) / 0.2)
        base = draw_ruler(base, W * 0.5 + 350 * math.cos(ang), H * 0.74 + 350 * math.sin(ang), 760, ang)
    elif obj == "capital":
        y = -300 + (H * 0.6 + 300) * min(1, d / 0.16)
        base = draw_capital(base, W * 0.5, y + 60, 200, t)
    elif obj in ("sow", "sprout"):
        for j in range(4):   # furrows
            y0 = H * 0.66 + j * 48
            fm = poly_mask(deckle([(-20, y0), (W + 20, y0 - 10), (W + 20, y0 + 22), (-20, y0 + 30)], 2.5, 40 + j, 18), W, H)
            base = base * (1 - fm[..., None]) + (OX * 0.8 if sp["bg"] == "red" else RED * 0.85) * fm[..., None]
        cv = cast_canvas(base)
        parts = []
        for j in range(9):
            if obj == "sow":
                t0 = 0.12 * j; q = (d - t0) / 0.7
                if q < 0: continue
                q = min(q, 1.0)
                x = 1700 - 1500 * (j / 9) - 300 * q
                y = 120 + 620 * q * q + 40 * (j % 2)
                parts += C.coin(x, y, 62, spin=t * 4 + j, tilt=0.6, seed=j, name=f"sw{j}")
            else:
                gx = 180 + 175 * j; g = min(1, max(0, (d - 0.08 * j) / 0.6))
                parts += [C.S(f"st{j}", np.array([(gx, 830), (gx + 8 * math.sin(t * 3 + j), 830 - 330 * g)]), "frog", 10)]
                if g > 0.3:
                    parts += C.coin(gx + 8 * math.sin(t * 3 + j), 830 - 330 * g, 50 * g, spin=t * 2 + j, tilt=1.0, seed=j, name=f"sp{j}")
        C.render(cv, parts, "cutout", C.fit((0, 0, 1920, 1080), W, H, 0.0), t=t)
        base = cast_out(cv)
    # the type: lyric of record, slapped down word by word
    for li, (txt, y) in enumerate(zip(lines, ys)):
        t0 = 0.0 if li == 0 else min(0.55, (te - ts) * 0.35)
        if d < t0: continue
        q = min(1.0, (d - t0) / 0.25)
        size = sp.get("size") or (128 if len(txt) <= 14 else 104)
        col = CREAM if sp["bg"] in ("red", "ox", "ink") else INK
        if li == len(lines) - 1 and len(lines) > 1: col = MUST if sp["bg"] == "ox" else INK
        put_type(base, txt, size, W / 2, y, col, seed=li + len(txt), appear=q)
    return base

# =====================================================================================
# the parade's bounty: brands ride past as paper floats (Act VI); the camel made of the parade (Act VII)
# =====================================================================================
BRANDS = [("edfe5b00", 2.0), ("b60d2e57", 3.0), ("683d17db", 4.0), ("dd6054fd", 0.5), ("53451974", 0.3), ("c511aae4", 4.0),
          ("84f88bd8", 1.0), ("39d6b8c4", 2.0), ("95189fec", 1.0), ("a71b33dd", 0.2), ("18d9bf16", 2.0), ("b63bf343", 2.0),
          ("8fc42ff9", 0.5), ("cde15650", 3.0)]


def r_brands(sp, t, k):
    ts, te = sp["ts"], sp["te"]; u = (t - ts) / (te - ts)
    img, mono = frame(sp["bgsrc"], 0.3 + t - ts)
    base = grade(cover(img, W, H, u, 0.05, seed=k), mono, duo="force") * 0.92
    bt = [b for b in BEATS if ts - 1.6 <= b < te]
    fw, fh = 470, 330
    v = (W + fw + 60) / 2.2                                   # one float crosses in 2.2 s
    for j, b in enumerate(bt):
        x = W + 20 - v * (t - b)
        if x < -fw - 40 or x > W + 30: continue
        src, ct = BRANDS[(sp["i0"] + j) % len(BRANDS)]
        im2, mo2 = frame(src, ct + (t - b))
        lay = grade(cover(im2, fw, fh, 0.0, 0.0, seed=k + j), mo2, duo="ink" if (j % 2) else "red", sat=1.45)
        y = 150 + (j % 2) * 120 - 30 * (j % 3 == 2)
        base = card(base, lay, (int(x), int(y), fw, fh), "rect", seed=j + 31, rot=(-2.5 if j % 2 else 2.0))
        # paper wheels under the float, turning
        for wx in (x + 70, x + fw - 70):
            cx_, cy_ = int(wx), int(y + fh + 34)
            if not (-60 < cx_ < W + 60): continue
            cv2.circle(base, (cx_, cy_), 40, tuple(float(c) for c in INK), -1, cv2.LINE_AA)
            for a in range(4):
                ang = -t * 6 + a * math.pi / 4
                cv2.line(base, (int(cx_ - 34 * math.cos(ang)), int(cy_ - 34 * math.sin(ang))),
                         (int(cx_ + 34 * math.cos(ang)), int(cy_ + 34 * math.sin(ang))), tuple(float(c) for c in MUST), 4, cv2.LINE_AA)
    return base


def _camel_shape():
    a, _ = frame("camelsil", 25.0, "clamp")
    a = cv2.resize(a, (640, 480), interpolation=cv2.INTER_CUBIC)
    d = (a.astype(np.float32).mean(2) < 70).astype(np.uint8)
    gy = int(np.argmax(d.mean(1) > 0.93)); d[gy - 2:] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(d)
    best = max(range(1, n), key=lambda j: st[j, 4] if (st[j, 0] > 5 and st[j, 0] + st[j, 2] < 635) else -1)
    x, y, w, h = st[best, :4]
    m = (lab[y:y + h, x:x + w] == best).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(m)
    m = (lab2 == 1 + int(np.argmax(st2[1:, 4]))).astype(np.float32)
    m = cv2.GaussianBlur(cv2.resize(m, (w * 4, h * 4), interpolation=cv2.INTER_CUBIC), (0, 0), 2.0)
    return np.clip((m - 0.5) * 3 + 0.5, 0, 1)


_CM = {}
def camel_mask():
    if "m" not in _CM: _CM["m"] = _camel_shape()
    return _CM["m"]

FILLS = ["rex_arch", "rex_cart", "rex_crowd", "rex_palm", "rex_red", "rex_flower", "rex_teal"]


# repair: inside the Act VII camels the parade alternates with the money it paid in (each recurrence is worse)
CAMEL_FILLS = ["rex_flower", "623e9711", "rex_cart", "6f4290de", "rex_palm", "c20c3729", "rex_arch", "47af3fa7"]


def parade_fill(t, k, i, w=W, h=H, pool=None):
    pool = pool or FILLS
    img, mono = frame(pool[i % len(pool)], t * 0.9)
    f = grade(cover(img, w, h, 0.5, 0.1, seed=k + 7), mono, sat=1.6)
    return f


def r_camelfill(sp, t, k, caravan=False):
    """Wonderful World (Part II) camel silhouettes; every dark body above the horizon is filled with the
    moving parade -- the camel IS the parade's bounty. The fill changes on each strong onset."""
    ts, te = sp["ts"], sp["te"]; u = (t - ts) / (te - ts)
    nret = sum(1 for o in STRONG if ts < o <= t)
    if caravan:
        ct = sp["ct"] + (t - ts); zoom, ay = 2.4, 0.18
    else:
        ct = sp["ct"] + (t - ts) * 0.62 - 0.9 * nret; ct = 20.6 + (ct - 20.6) % 6.0; zoom, ay = 1.75, 0.72
    a, _ = frame("camelsil", ct, "clamp")
    base = cover(a, W, H, u, 0.08, zoom, 0.5, ay, seed=k)
    sky = grade(base, False, sat=1.4) * np.array([1.05, 0.95, 0.9], np.float32)
    L = base.astype(np.float32).mean(2)
    body = cv2.GaussianBlur((L < 70).astype(np.float32), (0, 0), 1.2)[..., None]
    return sky * (1 - body) + parade_fill(t, k, sp["fill"] + nret, pool=CAMEL_FILLS) * body


NEEDLE_ON = [209.212, 209.676, 211.255, 212.126, 212.973]


def r_needle(sp, t, k):
    """the ending: a cream paper needle fills the frame's height; the parade-filled camel is half through its
    eye. On each measured onset the eye widens and the camel grows ("increasing the size of the camel,
    making the needle and wider--"). Bass jump-cuts closer at 211.255 and 212.973. Hard cut at the end."""
    cm = camel_mask(); CMH, CMW = cm.shape
    d = t - NEEDLE_ON[0]
    steps = sum(1 for o in NEEDLE_ON if t >= o); last = max([o for o in NEEDLE_ON if t >= o] or [NEEDLE_ON[0]])
    lv = (steps - 1) + min(1.0, (t - last) / 0.33)
    ew = 64 + 62 * lv + 4 * d; eh = min(470, 200 + 46 * lv); sw = ew + 150 + 20 * lv
    cw = 700 * (1 + 0.06 * lv + 0.005 * d); ch = cw * CMH / CMW
    cx = W * 0.56 + 4 * math.sin(t * 1.3); ey = 305 + 3 * math.cos(t * 1.1)
    camx = cx - 0.58 * cw - 6 * d - 4 * lv; camy = ey - 0.30 * ch
    a, _ = frame("camelsil", 12.0, "clamp")
    col = a[8:200].astype(np.float32).mean(1)
    col = cv2.resize(col[None], (H, 1), interpolation=cv2.INTER_LINEAR)[0]
    bg = grade(np.repeat(col[:, None, :], W, 1).astype(np.uint8), False, sat=1.5, gain=1.08)
    img, mono = frame("rex_arch", 0.2 + (d % 3.0))
    crowd = grade(cover(img, W, H, d / 5.6, 0.05, seed=k), mono, duo="force")
    band = np.clip((yy[..., None] - 520) / 120, 0, 1)
    bg = bg * (1 - 0.85 * band) + crowd * 0.75 * 0.85 * band
    cwi, chi = int(cw), int(ch)
    m = cv2.resize(cm, (cwi, chi), interpolation=cv2.INTER_LINEAR)
    cmk = np.zeros((H, W), np.float32)
    xi, yi = int(camx), int(camy)
    a0, a1 = max(0, xi), min(W, xi + cwi); b0, b1 = max(0, yi), min(H, yi + chi)
    cmk[b0:b1, a0:a1] = m[b0 - yi:b1 - yi, a0 - xi:a1 - xi]
    rim = np.clip(cv2.dilate(cmk, np.ones((7, 7), np.uint8)), 0, 1)[..., None]; cmk = cmk[..., None]
    csh = cv2.GaussianBlur(np.roll(np.roll(rim[..., 0], 10, 0), 8, 1), (0, 0), 6)[..., None]
    fill = parade_fill(t, k, steps + 1)
    scene = bg * (1 - 0.45 * csh); scene = scene * (1 - rim) + CREAM * 0.95 * rim; scene = scene * (1 - cmk) + fill * cmk
    top = ey - eh / 2 - 34 - sw * 0.5
    full = [(cx - sw / 2, top + sw / 2)] + [(cx - sw / 2 * math.cos(q), top + sw / 2 - sw / 2 * math.sin(q))
                                            for q in np.linspace(0, math.pi, 36)] + [(cx + sw * 0.40, H + 60), (cx - sw * 0.40, H + 60)]
    nm = poly_mask(deckle(full, 1.8, 77, step=12), W, H)[..., None]
    em = Image.new("L", (W, H), 0)
    ImageDraw.Draw(em).rounded_rectangle([cx - ew / 2, ey - eh / 2, cx + ew / 2, ey + eh / 2], radius=int(ew / 2), fill=255)
    e = np.asarray(em, np.float32)[..., None] / 255
    needle = np.clip(nm - e, 0, 1)
    nsh = cv2.GaussianBlur(np.roll(np.roll(needle[..., 0], 12, 0), 10, 1), (0, 0), 7)[..., None]
    out = scene * (1 - 0.55 * nsh * (1 - needle))
    shade = (0.86 + 0.14 * np.clip(1 - np.abs(xx[..., None] - cx) / (sw / 2 + 1), 0, 1)).astype(np.float32)
    out = out * (1 - needle) + CREAM * shade * needle
    ring = np.clip(cv2.dilate(e, np.ones((9, 9), np.uint8))[..., None] - e, 0, 1)
    out = out * (1 - 0.45 * ring)
    z = [1.0, 1.12, 1.25][sp["z"]]
    s = z * (1.0 + 0.05 * d / 5.6)
    M = np.float32([[s, 0, (1 - s) * cx], [0, s, (1 - s) * ey]])
    return cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ------------------------------------------------------------------ repair: the needle ending
# Steel needle seen from below, towering; the parade camel (cast.py camel, its body filled with the parade and the
# money) has its head and forelegs through the bevelled eye; the eye stretches on the measured onsets.
N_ON = [209.212, 209.676, 210.303, 211.255, 212.126, 212.973, 213.589, 214.1]
STEEL_D, STEEL_L, EMBER = np.array([34, 38, 48], np.float32), np.array([236, 238, 244], np.float32), np.array([255, 150, 84], np.float32)
THREAD = np.array([200, 26, 40], np.float32)


def needle_level(t):
    st = sum(1 for o in N_ON if t >= o); last = max([o for o in N_ON if t >= o] or [N_ON[0]])
    return max(0.0, (st - 1) + min(1.0, (t - last) / (3 / FPS)))      # each stretch lands in 3 frames


def camel_sil_mask(t, view):
    cv = C.Canvas(W, H, bg=np.ones((H, W, 3), np.float32))
    C.render(cv, C.camel(t, walk=True, speed=1.1, load=0, chew=False), "silhouette", view, t=t)
    m = 1 - cv.rgb.mean(2)
    return np.clip((m - 0.25) / 0.5, 0, 1).astype(np.float32)


def sky_ground(t, k, cam, horizon=560):
    """ember dusk sky from below; the bank-run crowd as a dark band at the bottom of the world."""
    s, fx, fy = cam
    wy = (yy - H / 2) / s + fy
    q = np.clip(wy / horizon, 0, 1)[..., None]
    top, hor = np.array([40, 4, 8], np.float32), np.array([255, 150, 70], np.float32)
    bg = top + (hor - top) * q ** 1.6
    img, mono = frame("d7f40e3b", 0.3 + (t - N_ON[0]) * 0.33, "clamp")
    crowd = grade(cover(img, W, H, 0.0, 0.0, 1.0 + 0.6 * (s - 1), seed=k), mono, duo="force") * 0.7
    band = np.clip((wy - horizon + 30) / 90, 0, 1)[..., None]
    return bg * (1 - band) + crowd * band


def steel(hw_fn, cx, y_min, s, fx, fy, eye=None):
    """returns (rgb, alpha) of a needle shaft in screen space. hw_fn(world_y) -> half width (world px).
    eye = (ey, ew, eh) world: a stadium hole with a bevelled chamfer."""
    wx = (xx - W / 2) / s + fx; wy = (yy - H / 2) / s + fy
    hw = np.maximum(1e-3, hw_fn(wy))
    u = (wx - cx) / hw
    a = np.clip((1 - np.abs(u)) * hw * s / 1.3, 0, 1) * (wy >= y_min)
    f = 0.30 + 0.62 * np.exp(-((u + 0.38) / 0.16) ** 2) + 0.18 * np.exp(-((u + 0.05) / 0.5) ** 2) - 0.22 * u ** 4
    col = STEEL_D + (STEEL_L - STEEL_D) * np.clip(f, 0, 1)[..., None]
    col = col + (EMBER - col) * (0.35 * np.exp(-((u - 0.62) / 0.16) ** 2))[..., None]     # the sky in the steel
    col = col * (1 + 0.035 * PAPERTEX[..., None])
    if eye is not None:
        ey, ew, eh = eye; r = ew / 2
        c0, c1 = ey - eh / 2 + r, ey + eh / 2 - r
        dy = wy - np.clip(wy, c0, c1); d = np.sqrt((wx - cx) ** 2 + dy ** 2)        # distance to the slot spine
        hole = np.clip((r - d) * s / 1.2 + 0.5, 0, 1)
        bev = np.clip(1 - (d - r) / (16 + 0.08 * r), 0, 1) * (1 - hole)
        nx, ny = (wx - cx) / np.maximum(d, 1e-3), dy / np.maximum(d, 1e-3)
        lit = np.clip(0.5 - 0.5 * (nx * -0.55 + ny * -0.83), 0, 1)        # the chamfer faces into the hole
        bcol = STEEL_D * 0.6 + (STEEL_L - STEEL_D * 0.6) * lit[..., None]
        col = col * (1 - bev[..., None] * 0.85) + bcol * bev[..., None] * 0.85
        # the long groove running down from the eye
        g = np.exp(-((wx - cx + 0.12 * hw) / (0.07 * hw + 1)) ** 2) * (wy > c1 + r) * np.clip(1 - (wy - c1 - r) / 380, 0, 1)
        col = col * (1 - 0.35 * g[..., None])
        a = a * (1 - hole)
    return col, a


def bez_pts(p0, p1, p2, p3, n=40):
    u = np.linspace(0, 1, n)[:, None]
    return (1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u ** 2 * p2 + u ** 3 * p3


def draw_thread(img, pts, s, fx, fy, width=5.0):
    sp = np.array([((x - fx) * s + W / 2, (y - fy) * s + H / 2) for x, y in pts], np.int32)
    m = np.zeros((H, W), np.float32)
    cv2.polylines(m, [sp], False, 1.0, max(2, int(width * s)), cv2.LINE_AA)
    sh = cv2.GaussianBlur(np.roll(np.roll(m, int(6 * s), 0), int(5 * s), 1), (0, 0), 3)
    img[:] = img * (1 - 0.35 * sh[..., None])
    hi = cv2.GaussianBlur(m, (0, 0), 0.8)
    img[:] = img * (1 - m[..., None]) + THREAD * (0.85 + 0.25 * hi[..., None]) * m[..., None]


CAM = {"wide": (1.0, 640, 360), "head": (1.85, 780, 300), "eye": (1.55, 600, 330), "wide2": (0.86, 640, 380)}


def r_needle2(sp, t, k):
    ts, te = sp["ts"], sp["te"]; u = (t - ts) / (te - ts)
    lv = needle_level(t)
    cx = 600.0
    ey = 300 + 14 * lv; ew = 74 + 30 * lv; eh = 190 + 66 * lv            # the eye stretches on every onset
    s0, fx, fy = CAM[sp["cam"]]
    if sp["cam"] == "head":                                                 # follow the head out of the eye
        fx = cx + 150 + 20 * lv; fy = ey - 40
    if sp["cam"] == "eye":
        fx = cx; fy = ey + 40
    s = s0 * (1 + 0.05 * u)                                               # creeping push inside every shot
    out = sky_ground(t, k, (s, fx, fy))
    # thread back half (behind the needle): out of the eye and down the far side
    sw = 14 * math.sin(t * 2.3)
    back = bez_pts(np.array([cx, ey]), np.array([cx + 90, ey + 30]), np.array([cx + 150 + sw, ey + 260]), np.array([cx + 120 + sw, 900.0]))
    draw_thread(out, back, s, fx, fy)
    # the camel: head and neck through the eye, forelegs following; body behind the needle plane
    sc = (0.5 + 0.05 * lv) * s
    p = min(1.0, lv / 7)
    nwx, nwy = 730 - 190 * p, 330 + 50 * p                                   # camel-world point that sits in the eye
    view = (sc, (cx - fx) * s + W / 2 - sc * nwx, (ey - fy) * s + H / 2 - sc * nwy)
    cm = camel_sil_mask(t, view)
    fill = parade_fill(t, k, 2 + int(lv), pool=CAMEL_FILLS)
    rim = np.clip(cv2.dilate(cm, np.ones((7, 7), np.uint8)), 0, 1)
    sh = cv2.GaussianBlur(np.roll(np.roll(rim, 12, 0), 10, 1), (0, 0), 7)[..., None]
    out = out * (1 - 0.4 * sh)
    out = out * (1 - rim[..., None]) + CREAM * 0.95 * rim[..., None]
    out = out * (1 - cm[..., None]) + fill * cm[..., None]
    # the needle
    top = ey - eh / 2 - 60 - ew * 0.25
    def hw_fn(wy):
        base = 26 + 0.13 * np.maximum(0, wy - top)
        bul = (ew / 2 + 38) * np.sqrt(np.clip(1 - ((wy - ey) / (eh / 2 + 70 + ew * 0.25)) ** 2, 0, 1))
        return np.maximum(np.where(wy < ey, 0, base), bul) + np.where(wy >= ey, 0, 0)
    col, a = steel(hw_fn, cx, top, s, fx, fy, eye=(ey, ew, eh))
    nsh = cv2.GaussianBlur(np.roll(np.roll(a, 14, 0), 12, 1), (0, 0), 8)
    out = out * (1 - 0.45 * (nsh * (1 - a))[..., None])
    out = out * (1 - a[..., None]) + col * a[..., None]
    # thread front half: comes down from above the frame, over the needle, into the eye
    front = bez_pts(np.array([cx - 420 - sw, -200.0]), np.array([cx - 300, ey - 260]), np.array([cx - 80, ey - 40]), np.array([cx, ey]))
    draw_thread(out, front, s, fx, fy)
    gl = flare_at(t, ts)                                                   # the steel glints on the strong onsets
    if gl > 0:
        star(out, (cx - 0.38 * (ew / 2 + 38) - fx) * s + W / 2, (ey - eh / 2 - 30 - fy) * s + H / 2, 120 * gl * s, gl)
    return out


def r_point(sp, t, k):
    """the needle's point, from below: it drops toward the crowd on the onsets; a glint runs to the tip."""
    ts, te = sp["ts"], sp["te"]; u = (t - ts) / (te - ts)
    hits = [o for o, s_ in onsets_in(ts, te) if s_ >= 0.2]
    drop = sum(min(1.0, max(0.0, (t - o) / (2 / FPS))) for o in hits)
    s, fx, fy = 1.0 + 0.06 * u, 640.0, 360.0
    out = sky_ground(t, k, (s, fx, fy), horizon=600)
    cx = 640.0; tip = 300 + 90 * drop
    def hw_fn(wy):
        return np.clip((tip - wy) * 0.3, 0, 500) + 0.2
    col, a = steel(hw_fn, cx, -2000, s, fx, fy)
    a = a * ((yy - H / 2) / s + fy <= tip)
    nsh = cv2.GaussianBlur(np.roll(np.roll(a, 16, 0), 14, 1), (0, 0), 9)
    out = out * (1 - 0.5 * (nsh * (1 - a))[..., None])
    out = out * (1 - a[..., None]) + col * a[..., None]
    gl = max(flare_at(t, ts), max([max(0.0, 1 - (t - o) / 0.3) for o in hits if t >= o] or [0.0]))
    star(out, (cx - fx) * s + W / 2, (tip - 6 - fy) * s + H / 2, 150 * max(0.35, gl), max(0.5, gl))
    return out


def r_opener(sp, t, k):
    """Bass opener: cream paper bars slap onto oxblood on the measured onsets and build a proscenium;
    the 1941 parade is already passing inside it."""
    d = t - sp["ts"]
    base = ground("ox")
    hits = [0.0] + [o for o, s in onsets_in(0.05, sp["te"]) if s >= 0.3]
    img, mono = frame("rex_arch", 0.2 + d)
    inner = grade(cover(img, 900, 470, d / 2, 0.08, seed=k), mono)
    stage = (190, 125, 900, 470)
    n = sum(1 for h in hits if t >= h)
    if n >= 2:
        base = card(base, inner, stage, "rect", seed=3, rim_w=0)
    bars = [((0, 40, W, 70), "u"), ((0, H - 110, W, 70), "d"), ((60, 40, 110, H - 80), "l"), ((W - 170, 40, 110, H - 80), "r"),
            ((300, 60, 680, 40), "u")]
    for j, (r, sd) in enumerate(bars[: max(0, n)]):
        f = max(0.0, 1 - (t - hits[min(j, len(hits) - 1)]) / 0.1)
        dx, dy = SLIDE[sd]
        col = [CREAM, RED, CREAM, CREAM, MUST][j]
        base = card(base, np.ones((r[3], r[2], 3), np.float32) * col, r, "rect", seed=50 + j,
                    slide=(dx * f, dy * f), rim_w=0)
    return base


RENDER = dict(a=r_arch, dip=r_dip, num=r_num, title=r_title, brands=r_brands, opener=r_opener, needle=r_needle,
              needle2=r_needle2, point=r_point,
              camelfill=r_camelfill, caravan=lambda sp, t, k: r_camelfill(sp, t, k, caravan=True),
              cast=lambda sp, t, k: CAST[sp["fn"]](sp, t, k))

# =====================================================================================
# THE TITHE (Act VI, 162.7 -> 193.0): on every other beat a token is cut from the moving picture and flies,
# unbroken, to a paper camel bottom-right, which is assembled from what the parade paid in.
# =====================================================================================
TITHE_A, TITHE_B = 162.72, 193.0
TITHE_T = [float(b) for b in BEATS if TITHE_A <= b < TITHE_B][::2]
TR = 44                      # coin radius (px) of a token punched out of the picture
FLIGHT = 0.5
LC_W = 520                   # the ledger camel is built at this width and scaled down for display

# repair: the tithe is a coin punched out of the moving picture (a dark hole that closes in 6 frames), flying on a
# visible arc with a gold trail into the ledger camel; the camel is assembled bottom-up from torn ledger strips and
# brand-label scraps, so it reads as paper. No token or hole lingers in the frame.
BRAND_SCRAPS = [("SEE'S", (236, 228, 214), (24, 20, 18)), ("COCA-COLA", (196, 24, 36), (245, 238, 225)),
                ("DQ", (198, 30, 40), (240, 240, 240)), ("DURACELL", (34, 30, 28), (214, 140, 60)),
                ("HEINZ 57", (232, 226, 210), (178, 24, 30)), ("BNSF", (224, 110, 30), (250, 245, 235)),
                ("GEICO", (30, 70, 140), (250, 245, 235)), ("NETJETS", (24, 24, 30), (220, 220, 220)),
                ("BORSHEIMS", (40, 36, 60), (220, 190, 120)), ("BENJAMIN MOORE", (180, 30, 40), (240, 235, 225))]


def holes():
    if "h" in _TS: return _TS["h"]
    r = np.random.default_rng(5); out = []
    for t in TITHE_T:
        i = shot_at(t)[0]
        x = r.uniform(140, 760); y = r.uniform(110, 520)
        out.append((t, i, x, y))
    _TS["h"] = out
    return out


_TS = {}
def ledger_tex():
    """(rgb, alpha, owner) of the finished ledger camel at LC_W wide: torn ledger-paper scraps and brand-label
    scraps glued bottom-up in overlapping courses; owner[y, x] = the tithe (token index) that glued that pixel."""
    if "tex" in _TS: return _TS["tex"]
    cv = C.Canvas(1280, 900, bg=np.ones((900, 1280, 3), np.float32))
    C.render(cv, C.camel(0.0, walk=False, load=0, chew=False), "silhouette", C.fit(C.CAMEL_BOX, 1280, 900, 0.02), t=0.0)
    m = np.clip((1 - cv.rgb.mean(2) - 0.25) / 0.5, 0, 1)
    ys, xs = np.where(m > 0.5); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h = int(round(m.shape[0] * LC_W / m.shape[1])); m = cv2.resize(m, (LC_W, h), interpolation=cv2.INTER_AREA)
    n = len(TITHE_T); rng = np.random.default_rng(11)
    # courses of scraps, bottom-up; keep only scraps that land on the camel
    cells = []
    rows = 9; rh = h / rows
    for r in range(rows):
        y1 = h - r * rh; y0 = y1 - rh
        x = -rng.uniform(0, 40)
        while x < LC_W:
            w = rng.uniform(0.8, 1.5) * rh * 1.5
            cov = m[int(max(0, y0)):int(y1), int(max(0, x)):int(min(LC_W, x + w))]
            if cov.size and cov.mean() > 0.12:
                cells.append((x, y0, w, rh))
            x += w * 0.9
    owner_of = [min(n - 1, int(c * n / len(cells))) for c in range(len(cells))]
    rgb = np.empty((h, LC_W, 3), np.float32); rgb[:] = (236, 229, 204)
    own = np.full((h, LC_W), 10 ** 6, np.int32)
    for c, (x, y0, w, hh) in enumerate(cells):
        j = owner_of[c]
        pad = 5
        cx, cy = x + w / 2, y0 + hh / 2
        ang = rng.uniform(-0.09, 0.09); ca, sa = math.cos(ang), math.sin(ang)
        corners = [(-w / 2 - pad, -hh / 2 - pad), (w / 2 + pad, -hh / 2 - pad), (w / 2 + pad, hh / 2 + pad), (-w / 2 - pad, hh / 2 + pad)]
        pts = deckle([(cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in corners], 2.2, 100 + c, step=7)
        pm = np.zeros((h, LC_W), np.uint8); cv2.fillPoly(pm, [np.array(pts, np.int32)], 1)
        sel = pm.astype(bool)
        tile = np.zeros((h, LC_W, 3), np.uint8)
        if c % 3 != 1:            # ledger paper: ruled lines, red margin, an ink sum
            base = np.clip(np.array([236, 229, 204]) * (1 + 0.05 * rng.normal()), 0, 255)
            tile[:] = base.astype(np.uint8)
            for yl in range(int(y0) - 6, int(y0 + hh) + 6, 7): tile[max(0, yl):max(0, yl) + 1] = (120, 150, 196)
            mx = int(x + w * 0.2); tile[:, max(0, mx):max(0, mx) + 2] = (200, 50, 50)
            txt = f"{rng.integers(1, 99):d},{rng.integers(0, 999):03d}"
            cv2.putText(tile, txt, (mx + 6, int(y0 + hh * 0.7)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (36, 30, 60), 1, cv2.LINE_AA)
        else:                     # a brand-label scrap
            name, bgc, fgc = BRAND_SCRAPS[(c // 3) % len(BRAND_SCRAPS)]
            tile[:] = bgc
            sc = 0.55 if len(name) < 8 else 0.42
            cv2.putText(tile, name, (int(x + 4), int(y0 + hh * 0.66)), cv2.FONT_HERSHEY_DUPLEX, sc, fgc, 1, cv2.LINE_AA)
        # shadow cast by this scrap onto whatever is below it, then the scrap with a torn white fibre edge
        shm = cv2.GaussianBlur(np.roll(np.roll(pm.astype(np.float32), 3, 0), 2, 1), (0, 0), 2.0)
        rgb *= (1 - 0.35 * shm * (1 - pm))[..., None]
        edge = (cv2.dilate(pm, np.ones((3, 3), np.uint8)) - pm).astype(bool)
        rgb[sel] = tile[sel]; rgb[edge] = (250, 247, 238)
        own[sel | edge] = j
    rgb *= (1 + 0.04 * cv2.resize(PAPERTEX, (LC_W, h))[..., None])
    _TS["tex"] = (rgb, m.astype(np.float32), own)
    return _TS["tex"]


def ledger_geom(t):
    n = sum(1 for tc in TITHE_T if tc + FLIGHT <= t)
    rgb, m, lab = ledger_tex()
    cw = 230 + 170 * n / len(TITHE_T); ch = cw * m.shape[0] / m.shape[1]
    sway = 2.0 * math.sin(t * 2 * math.pi / 0.978)
    return 1250 + sway - cw, 708 - ch, cw, ch, n


def strip_target(j, g):
    """screen point where strip j is glued (its centre, on the camel's body)."""
    x0, y0, cw, ch, _ = g; rgb, m, lab = ledger_tex()
    ys, xs = np.where(lab == j)
    if len(xs) == 0: return x0 + cw / 2, y0 + ch / 2
    sx = cw / m.shape[1]
    return x0 + xs.mean() * sx, y0 + ys.mean() * sx


_TOK = {}
def token(j):
    if j not in _TOK:
        tc, i, x, y = holes()[j]
        kk = int(math.ceil(tc * FPS - 1e-6))
        f = base_frame(kk / FPS, kk)
        _TOK[j] = f[int(y) - TR:int(y) + TR, int(x) - TR:int(x) + TR].copy()
    return _TOK[j]


def paste_coin(out, img, cx, cy, r, squash=1.0, a=1.0):
    """paste a round token (with a gold milled rim) centred at cx, cy, radius r; squash < 1 = spinning edge-on."""
    rw, rh = max(2, int(r * abs(squash))), max(2, int(r))
    im = cv2.resize(img, (2 * rw, 2 * rh), interpolation=cv2.INTER_AREA)
    mk = np.zeros((2 * rh, 2 * rw), np.float32)
    cv2.ellipse(mk, (rw, rh), (max(1, rw - 1), max(1, rh - 1)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    rim = np.zeros_like(mk); cv2.ellipse(rim, (rw, rh), (max(1, rw - 1), max(1, rh - 1)), 0, 0, 360, 1.0, max(2, int(r * 0.16)), cv2.LINE_AA)
    lay = im * (1 - rim[..., None]) + MUST * 1.1 * rim[..., None]
    x, y = int(cx - rw), int(cy - rh)
    x0, x1 = max(0, x), min(W, x + 2 * rw); y0, y1 = max(0, y), min(H, y + 2 * rh)
    if x1 <= x0 or y1 <= y0: return
    mm = (mk * a)[y0 - y:y1 - y, x0 - x:x1 - x, None]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - mm) + lay[y0 - y:y1 - y, x0 - x:x1 - x] * mm


def apply_tithe(f, t):
    if not (TITHE_A <= t < TITHE_B): return f
    out = f.copy()
    i_now = shot_at(t)[0]
    for j, (tc, i, x, y) in enumerate(holes()):       # the punched hole closes in 6 frames
        if i == i_now and 0 <= t - tc < 0.25:
            a = 1 - (t - tc) / 0.25
            m = np.zeros((H, W), np.float32); cv2.circle(m, (int(x), int(y)), TR, 1.0, -1, cv2.LINE_AA)
            ring = np.zeros((H, W), np.float32); cv2.circle(ring, (int(x), int(y)), TR + 2, 1.0, 4, cv2.LINE_AA)
            out = out * (1 - (m * a)[..., None]) + INK * 0.6 * (m * a)[..., None]
            out = out * (1 - (ring * a)[..., None]) + CREAM * (ring * a)[..., None]
    g = ledger_geom(t); x0, y0, cw, ch, n = g
    rgb, m, lab = ledger_tex()
    cwi, chi = int(round(cw)), int(round(ch))
    mk = cv2.resize(m, (cwi, chi), interpolation=cv2.INTER_AREA)
    col = cv2.resize(rgb, (cwi, chi), interpolation=cv2.INTER_AREA)
    lb = cv2.resize(lab, (cwi, chi), interpolation=cv2.INTER_NEAREST)
    filled = (lb < n).astype(np.float32)
    landing = [tc for tc in TITHE_T if tc + FLIGHT <= t < tc + FLIGHT + 0.125]
    if landing:                                     # the newest strip flashes as it is glued down
        jn = n - 1; col = col + (CREAM - col) * ((lb == jn) * 0.7)[..., None]
    xi, yi = int(round(x0)), int(round(y0))
    def full(src):
        o = np.zeros((H, W) + src.shape[2:], np.float32)
        a0, a1 = max(0, xi), min(W, xi + cwi); b0, b1 = max(0, yi), min(H, yi + chi)
        o[b0:b1, a0:a1] = src[b0 - yi:b1 - yi, a0 - xi:a1 - xi]; return o
    body = full(mk); fb = full(mk * filled)
    edge = np.clip(cv2.dilate(body, np.ones((3, 3), np.uint8)) - cv2.erode(body, np.ones((3, 3), np.uint8)), 0, 1)
    sh = cv2.GaussianBlur(np.roll(np.roll(fb, 9, 0), 7, 1), (0, 0), 5)[..., None]
    out = out * (1 - 0.5 * sh)
    out = out * (1 - 0.22 * body[..., None]) + CREAM * 0.22 * body[..., None]       # the unglued outline: tracing paper
    out = out * (1 - 0.8 * edge[..., None]) + INK * 0.8 * edge[..., None]           # pencil outline
    rim = np.clip(cv2.dilate(fb, np.ones((5, 5), np.uint8)), 0, 1)[..., None]
    out = out * (1 - rim) + CREAM * 0.97 * rim
    out = out * (1 - fb[..., None]) + full(col) * fb[..., None]
    for j, (tc, i, x, y) in enumerate(holes()):
        if tc <= t < tc + FLIGHT:
            gl = ledger_geom(tc + FLIGHT + 1e-3); tx, ty = strip_target(j, gl)
            cx_, cy_ = (x + tx) / 2, min(y, ty) - 200
            for gk in range(5, -1, -1):              # gold trail of ghosts, then the coin itself
                u = (t - tc) / FLIGHT - 0.05 * gk
                if u < 0: continue
                px = (1 - u) ** 2 * x + 2 * (1 - u) * u * cx_ + u * u * tx
                py = (1 - u) ** 2 * y + 2 * (1 - u) * u * cy_ + u * u * ty
                r = TR * (1 - 0.55 * u)
                if gk:
                    cv2.circle(out, (int(px), int(py)), max(2, int(r * 0.35)), tuple(float(c) for c in MUST), -1, cv2.LINE_AA)
                else:
                    paste_coin(out, token(j).astype(np.float32), px, py, r, squash=math.cos(u * 2 * math.pi * 1.5))
    return out


# =====================================================================================
# frames
# =====================================================================================
def base_frame(t, k):
    i, sp = shot_at(t)
    return RENDER[sp["k"]](sp, t, k).astype(np.float32)


def render(t, k):
    f = apply_tithe(base_frame(t, k), t)
    i, sp = shot_at(t)
    paper = 0.07 if sp["k"] in ("a", "dip", "num", "brands", "camelfill", "caravan") else 0.03
    return finish_frame(f, k, t, grain=3.5 if sp["k"] != "cast" else 2.0, paper=paper)

# =====================================================================================
# pipeline: chunks keyed by the specs they depend on, rendered in parallel, concatenated, master muxed
# =====================================================================================
CH = 96
CRF = 23
CHUNKS = os.path.join(OUT, "chunks")


def chunk_key(c):
    a, b = c * CH / FPS, min(NF, (c + 1) * CH) / FPS
    deps = [s for s in SHOTS if s["te"] > a - 1e-6 and s["ts"] < b]
    if b > TITHE_A and a < TITHE_B + 1:
        deps += [s for s in SHOTS if s["te"] > TITHE_A and s["ts"] < TITHE_B]
    return hashlib.md5((VERSION + f"crf{CRF}" + json.dumps(deps, sort_keys=True, default=str)).encode()).hexdigest()[:12]


def render_chunk(c):
    key = chunk_key(c)
    p = os.path.join(CHUNKS, f"c{c:03d}_{key}.mp4")
    if os.path.exists(p): return p
    for old in os.listdir(CHUNKS):
        if old.startswith(f"c{c:03d}_"): os.remove(os.path.join(CHUNKS, old))
    k0, k1 = c * CH, min(NF, (c + 1) * CH)
    tmp = p + ".part.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", str(CRF),
                           "-pix_fmt", "yuv420p", "-g", "48", tmp], stdin=subprocess.PIPE)
    for kk in range(k0, k1):
        pr.stdin.write(render(kk / FPS, kk).tobytes())
    pr.stdin.close(); pr.wait()
    os.rename(tmp, p)
    print(f"chunk {c} done ({k0 / FPS:.1f}-{k1 / FPS:.1f} s)", flush=True)
    return p


def main_render(jobs=4):
    from multiprocessing import Pool
    os.makedirs(CHUNKS, exist_ok=True)
    n = int(math.ceil(NF / CH))
    with Pool(jobs) as pool:
        paths = pool.map(render_chunk, range(n), chunksize=1)
    lst = os.path.join(OUT, "concat.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in paths))
    vid = os.path.join(OUT, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    out = os.path.join(OUT, "final.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", MASTER, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "copy", "-movflags", "+faststart", out])
    if r.returncode != 0:   # fall back to AAC if the container refuses the Opus stream
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", MASTER, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
    json.dump({"shots": SHOTS, "onsets": "out/onsets.json", "tithes": len(TITHE_T)}, open(os.path.join(OUT, "shots.json"), "w"),
              indent=0, default=str)
    print("wrote", out)


def stills(ts):
    d = os.path.join(OUT, "stills"); os.makedirs(d, exist_ok=True)
    for s in ts:
        tt = float(s); k = int(round(tt * FPS))
        Image.fromarray(render(k / FPS, k)).save(os.path.join(d, f"s{tt:07.2f}.jpg"), quality=88)


def strip():
    """1 fps strip from the final render: 10 columns of 256x144 tiles, split every 120 s."""
    vid = os.path.join(OUT, "final.mp4")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vid, "-vf", "fps=1,scale=256:144", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 144, 256, 3)
    per = 110
    for part in range(int(math.ceil(len(a) / per))):
        seg = a[part * per:(part + 1) * per]
        cols = 10; rows = int(math.ceil(len(seg) / cols))
        im = Image.new("RGB", (cols * 256, rows * 160), (12, 10, 10)); dr = ImageDraw.Draw(im)
        for i, f in enumerate(seg):
            x, y = (i % cols) * 256, (i // cols) * 160
            im.paste(Image.fromarray(f), (x, y)); dr.text((x + 3, y + 145), f"{part * per + i}s", fill=(240, 210, 140))
        name = "final-strip.jpg" if part == 0 else f"final-strip-{part + 1}.jpg"
        im.save(os.path.join(HERE, name), quality=78)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        stills(sys.argv[2:])
    elif len(sys.argv) > 1 and sys.argv[1] == "strip":
        strip()
    elif len(sys.argv) > 1 and sys.argv[1] == "shots":
        for s in SHOTS:
            print(f'{s["ts"]:8.3f} {s["te"]-s["ts"]:5.2f} {s["k"]:8s} {s.get("src") or s.get("fn") or s.get("lines") or ""}')
    else:
        main_render(int(os.environ.get("JOBS", "4")))
