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

VERSION = "v1"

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
    (S(31.05), S(33.03), [X("title", lines=["EVERYBODY", "RELAX."], obj=None, bg="red")]),
    (S(33.03), S(34.98), [X("title", lines=["THIS A CAMEL."], obj="camel", bg="red")]),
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
    (S(48.09), S(55.36), [A("8287cff3", 0.0, "wide", "ink", duo="ink", slide="r"),
                          A("f2894ed0", 1.0, "rect", "red", slide="l"),
                          A("221ee09a", 0.5, "full"),
                          A("9af58e95", 3.0, "full", push=0.12),
                          A("e3d16032", 2.0, "circle", "red", slide="u"),
                          A("c8e6dab7", 4.0, "rect", "ox", slide="r"),
                          A("4ac66a9f", 0.5, "tall", "red", slide="d")]),
    (S(55.36), S(62.08), [K("needle_camel", eye=0.05),
                          A("camelsil", 25.5, "circle", "ox", zoom=1.7, ay=0.1, slide="u"),
                          A("c8187763", 0.0, "full", push=0.18, ay=0.2),
                          A("86990282", 0.5, "arch", "ox", slide="u")]),
    (S(62.08), S(69.24), [K("oracle", expr="smile", view="bust", bg="cream"),
                          K("oracle", expr="watch", view="low", lens=None, slip=True),
                          A("18d9bf16", 1.0, "full", push=0.1),
                          K("oracle", expr="oracle", view="lenses"),
                          A("f6433334", 0.5, "rect", "red", slide="r"),
                          A("b5bb1c4f", 1.5, "circle", "ox", slide="l")]),
    (S(69.24), S(87.02), [A("db558592", 10.0, "full"),
                          A("b7c2d9ea", 0.5, "full", push=0.12, duo="ink"),
                          A("c7589243", 0.3, "full"),
                          A("ac2008e0", 2.0, "circle", "ox", slide="d"),
                          A("91eea98b", 0.5, "full", duo="ink"),
                          K("frog", view="wide", bg="red"),
                          A("43c87583", 1.0, "full"),
                          A("f221f77a", 1.5, "rect", "red", duo="force", slide="r"),
                          A("c20c3729", 0.5, "full"),
                          A("ed6c2a94", 0.5, "full"),
                          K("palm", n=9, close_at=0.8),
                          A("221ee09a", 3.0, "rect", "red", slide="l"),
                          A("d480d9ba", 1.0, "full")]),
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
    (S(101.42), S(111.24), [K("bag"),
                            A("96beebf8", 1.5, "full", push=0.12),
                            A("b58f0372", 0.5, "full"),
                            K("shadow", g0=0.0, g1=0.5),
                            A("97e9dfbc", 2.0, "full"),
                            K("shadow", g0=0.5, g1=1.0)]),
    (S(111.24), S(117.14), [A("7a4f7c1d", 8.0, "full", duo="ink"),
                            A("325aa49a", 1.0, "wide", "red", duo="teal", slide="l"),
                            A("1e13e74d", 1.0, "full", duo="force"),
                            A("99084d6e", 2.0, "wide", "ink", slide="r")]),
    (S(117.14), S(121.6), [K("burner", view="close", n0=0, n1=1),
                           K("frog", view="close", bg="ox"),
                           K("burner", view="close", n0=1, n1=2),
                           K("frog", view="wide", bg="ox"),
                           K("oracle", expr="gold", view="low")]),
    (S(121.6), S(127.76), [K("sink"),
                           A("f79b2427", 0.5, "full", push=0.2),
                           A("1f05d828", 1.0, "rect", "cream", slide="u"),
                           A("7346d01a", 0.5, "full"),
                           A("rex_crowd", 0.0, "full", retell=True)]),
    # ---------------- ACT V  CAPITAL / THE WIDOW / SOW (127.8 - 158.0) ---------------------------------------
    (S(127.76), S(131.58), [A("rex_palm", 0.0, "full", retell=True),
                            A("rex_cart", 0.0, "circle", "red", slide="l"),
                            A("rex_red", 0.3, "full", retell=True)]),
    (S(131.58), S(134.0), [X("title", lines=["RELAX.", "THIS CAPITAL."], obj="capital", bg="ox")]),
    (S(134.0), S(136.84), [A("8654fdf2", 0.5, "full", push=0.1),
                           A("2afc78a1", 8.0, "full")]),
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
                            K("oracle", expr="lean", view="low", lens="gold"),
                            A("db558592", 18.0, "full")]),
    # ---------------- ACT VI  THE ANNUAL MEETING (158.0 - 193.0): loudest; the tithe camel; brands parade -----
    (S(157.97), S(168.04), [A("c8187763", 4.0, "full", push=0.16),
                            A("72581186", 6.0, "circle", "red", slide="u"),
                            A("47caf0ed", 3.0, "full"),
                            A("rex_arch", 0.2, "full", retell=True),
                            A("c7589243", 1.0, "tall", "ox", slide="d"),
                            A("e9b6df36", 6.0, "full"),
                            A("8ffeee5d", 8.0, "rect", "ink", slide="l"),
                            A("bbccfe44", 6.0, "full"),
                            A("rex_cart", 0.0, "full", retell=True)]),
    (S(168.04), S(172.44), [A("86990282", 2.5, "full", push=0.16, ay=0.3),
                            A("d0efafc1", 2.0, "circle", "ox", slide="r"),
                            A("eaf16419", 2.0, "rect", "red", slide="r"),
                            A("dc821998", 4.0, "full")]),
    (S(172.44), S(178.9), [X("brands", bgsrc="rex_flower", i0=0),
                           X("brands", bgsrc="rex_teal", i0=4),
                           X("brands", bgsrc="rex_crowd", i0=8),
                           X("brands", bgsrc="rex_palm", i0=11)]),
    (S(178.9), S(183.61), [K("needle_camel", eye=0.05, big=True),
                           A("408b1444", 1.0, "full", push=0.1),
                           K("chair", bg="glow")]),
    (S(183.61), S(193.0), [A("coffee", 0.0, "full", gain=1.45),
                           K("oracle", expr="flare", view="bust"),
                           A("6f4290de", 0.5, "circle", "red", slide="l"),
                           A("27650769", 1.0, "full"),
                           A("coffee", 9.0, "full", gain=1.45),
                           A("db558592", 14.0, "wide", "ox", duo="ink", slide="r"),
                           K("palm", n=14, close_at=0.45),
                           A("rex_teal", 0.0, "full")]),
    # ---------------- ACT VII  THE INEVITABLE ENDING (193.0 - 214.738) ---------------------------------------
    (S(193.0), S(204.78), [X("camelfill", ct=20.6, fill=0),
                           K("frog", view="close", bg="ox"),
                           X("camelfill", ct=22.4, fill=2),
                           K("shadow", g0=0.8, g1=1.0),
                           X("camelfill", ct=24.0, fill=4),
                           K("oracle", expr="flare", view="lenses"),
                           K("frog", view="wide", bg="red"),
                           K("burner", view="close", n0=2, n1=3),
                           X("caravan", ct=12.2, fill=5)]),
    (S(204.78), S(209.21), [K("desk", pose="coke", bg="ember"),
                            K("chair", bg="cream"),
                            A("b4153531", 2.0, "full", push=0.1)]),
    (S(209.21), T_END, [X("needle", z=0), X("needle", z=1), X("needle", z=2)]),
]

# fixed internal cuts where a scene must cut on a specific measured onset
PIN = {(S(209.21), T_END): [211.255, 212.973]}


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
SLIDE = {"l": (-1400, 0), "r": (1400, 0), "u": (0, -800), "d": (0, 800)}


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


def cs_oracle(sp, t, k):
    ts, te = sp["ts"], sp["te"]; u = (t - ts) / (te - ts)
    bg = ground("cream") if sp.get("bg") == "cream" else glow("#b8202a", "#1c0306", cy=0.75, r=0.9)
    cv = cast_canvas(bg)
    expr = sp.get("expr", "watch")
    over = {}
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
    v0 = views[sp.get("view", "bust")]
    v = (v0[0] * (1 + 0.08 * u), v0[1] - v0[0] * 0.08 * u * 500, v0[2] - v0[0] * 0.08 * u * 420)
    C.render(cv, parts, "cutout", v, t=t)
    return cast_out(cv)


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
    cv = cast_canvas(ground("red"))
    parts = C.stack(C.burger_bag(500, 520, 420, 520, crumple=0.2 + 0.2 * u), C.cherry_can(780, 640, 0.9, rot=-0.1, t=t))
    v0 = C.fit((150, 200, 900, 860), W, H, 0.04)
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
    C.render(cv, parts, "cutout", (v0[0] * (1 + 0.06 * u), v0[1] - 30 * u, v0[2] - 20 * u), t=t)
    return cast_out(cv)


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
    if obj is None: ys = [H * 0.36, H * 0.6]
    # objects behind/below the type
    if obj == "camel":
        cv = cast_canvas(base)
        C.render(cv, C.camel(t, walk=True, speed=1.6, load=0), "cutout", camel_view(0.12 + 0.55 * u, 0.62, 0.74), t=t)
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
        size = 128 if len(txt) <= 14 else 104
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


def parade_fill(t, k, i, w=W, h=H):
    img, mono = frame(FILLS[i % len(FILLS)], t * 0.9)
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
    return sky * (1 - body) + parade_fill(t, k, sp["fill"] + nret) * body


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
              camelfill=r_camelfill, caravan=lambda sp, t, k: r_camelfill(sp, t, k, caravan=True),
              cast=lambda sp, t, k: CAST[sp["fn"]](sp, t, k))

# =====================================================================================
# THE TITHE (Act VI, 162.7 -> 193.0): on every other beat a token is cut from the moving picture and flies,
# unbroken, to a paper camel bottom-right, which is assembled from what the parade paid in.
# =====================================================================================
TITHE_A, TITHE_B = 162.72, 193.0
TITHE_T = [float(b) for b in BEATS if TITHE_A <= b < TITHE_B][::2]
TW, TH = 52, 72
FLIGHT = 0.45


def _slots(n_want):
    cm = camel_mask(); CMH, CMW = cm.shape
    for c in range(60, 8, -2):
        cells = [(y0, x0, cm[y0:y0 + c, x0:x0 + c].mean()) for y0 in range(0, CMH - c // 2, c)
                 for x0 in range(0, CMW - c // 2, c)]
        cells = [q for q in cells if q[2] > 0.45]
        if len(cells) >= n_want:
            cells.sort(key=lambda q: -q[2]); cells = cells[:n_want]; cells.sort(key=lambda q: (-q[0], q[1]))
            return [(x0 / CMW, y0 / CMH, (x0 + c) / CMW, (y0 + c) / CMH) for y0, x0, _ in cells]
    raise RuntimeError


_TS = {}
def slots():
    if "s" not in _TS: _TS["s"] = _slots(len(TITHE_T))
    return _TS["s"]


def holes():
    if "h" in _TS: return _TS["h"]
    r = np.random.default_rng(5); out = []
    for t in TITHE_T:
        i = shot_at(t)[0]
        for _ in range(400):
            x = r.uniform(120, W - 120 - TW); y = r.uniform(80, H - 100 - TH)
            if x > 820 and y > 330: continue
            if all(abs(x - px) > TW + 40 or abs(y - py) > TH + 40 for tt, ii, px, py in out if ii == i): break
        out.append((t, i, x, y))
    _TS["h"] = out
    return out


def ledger_geom(t):
    n = sum(1 for tc in TITHE_T if tc + FLIGHT <= t)
    landing = [tc for tc in TITHE_T if tc + FLIGHT <= t < tc + FLIGHT + 0.33]
    grow = 1 - (t - landing[-1] - FLIGHT) / 0.33 if landing else 0.0
    cm = camel_mask()
    cw = 170 + 190 * (n - grow) / len(TITHE_T); ch = cw * cm.shape[0] / cm.shape[1]
    sway = 2.0 * math.sin(t * 2 * math.pi / 0.978)
    return 1240 + sway - cw, 700 - ch + abs(sway) * 0.6, cw, ch, n


def slot_rect(j, g):
    x0, y0, cw, ch, _ = g; a, b, c, d = slots()[j]
    return x0 + a * cw, y0 + b * ch, (c - a) * cw, (d - b) * ch


_TOK = {}
def token(j):
    if j not in _TOK:
        tc, i, x, y = holes()[j]
        kk = int(math.ceil(tc * FPS - 1e-6))
        f = base_frame(kk / FPS, kk)
        _TOK[j] = f[int(y):int(y) + TH, int(x):int(x) + TW].copy()
    return _TOK[j]


def paste(out, img, x, y, w, h, a=1.0):
    w, h = max(2, int(round(w))), max(2, int(round(h))); x, y = int(round(x)), int(round(y))
    im = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    x0, x1 = max(0, x), min(W, x + w); y0, y1 = max(0, y), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + im[y0 - y:y1 - y, x0 - x:x1 - x] * a


def apply_tithe(f, t):
    if not (TITHE_A <= t < TITHE_B): return f
    out = f.copy()
    i_now = shot_at(t)[0]
    for j, (tc, i, x, y) in enumerate(holes()):
        if i == i_now and tc <= t:            # the hole stays in the picture until the cut
            m = poly_mask(deckle([(x, y), (x + TW, y), (x + TW, y + TH), (x, y + TH)], 1.6, j, 9), W, H)[..., None]
            sh = cv2.GaussianBlur(np.roll(np.roll(m[..., 0], 4, 0), 3, 1), (0, 0), 3)[..., None]
            out = out * (1 - 0.45 * sh * (1 - m)); out = out * (1 - m) + CREAM * 0.95 * m
    g = ledger_geom(t); x0, y0, cw, ch, n = g
    cm = camel_mask()
    cwi, chi = int(round(cw)), int(round(ch))
    m = cv2.resize(cm, (cwi, chi), interpolation=cv2.INTER_AREA)
    layer = np.empty((chi, cwi, 3), np.float32); layer[:] = CREAM * 0.96
    for j in range(n):
        sx, sy, sw, sh_ = slot_rect(j, (0, 0, cw, ch, n)); e = 0.22 * sw
        tk = token(j).astype(np.float32)
        ww, hh = max(2, int(sw + 2 * e)), max(2, int(sh_ + 2.6 * e)); xx_, yy_ = int(sx - e), int(sy - e * 1.3)
        im = cv2.resize(tk, (ww, hh), interpolation=cv2.INTER_AREA)
        a0, a1 = max(0, xx_), min(cwi, xx_ + ww); b0, b1 = max(0, yy_), min(chi, yy_ + hh)
        if a1 > a0 and b1 > b0: layer[b0:b1, a0:a1] = im[b0 - yy_:b1 - yy_, a0 - xx_:a1 - xx_]
    xi, yi = int(round(x0)), int(round(y0))
    def full(src):
        o = np.zeros((H, W) + src.shape[2:], np.float32)
        a0, a1 = max(0, xi), min(W, xi + cwi); b0, b1 = max(0, yi), min(H, yi + chi)
        o[b0:b1, a0:a1] = src[b0 - yi:b1 - yi, a0 - xi:a1 - xi]; return o
    body = full(m)
    sh = cv2.GaussianBlur(np.roll(np.roll(body, 9, 0), 7, 1), (0, 0), 5)[..., None]
    out = out * (1 - 0.5 * sh)
    rim = np.clip(cv2.dilate(body, np.ones((5, 5), np.uint8)), 0, 1)[..., None]
    out = out * (1 - rim) + CREAM * 0.97 * rim
    out = out * (1 - body[..., None]) + full(layer) * body[..., None]
    for j, (tc, i, x, y) in enumerate(holes()):
        if tc <= t < tc + FLIGHT:
            u = (t - tc) / FLIGHT
            gl = ledger_geom(tc + FLIGHT + 1e-3); sx, sy, sw, sh_ = slot_rect(j, gl)
            px, py = x + (sx - x) * u, y + (sy - y) * u
            pw, ph = TW + (sw - TW) * u, TH + (sh_ - TH) * u
            paste(out, np.full((8, 8, 3), 40, np.float32), px + 5, py + 7, pw, ph, a=0.35)
            paste(out, token(j).astype(np.float32), px, py, pw, ph)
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
    return finish_frame(f, k, t, grain=4.5 if sp["k"] != "cast" else 2.5, paper=paper)

# =====================================================================================
# pipeline: chunks keyed by the specs they depend on, rendered in parallel, concatenated, master muxed
# =====================================================================================
CH = 96
CHUNKS = os.path.join(OUT, "chunks")


def chunk_key(c):
    a, b = c * CH / FPS, min(NF, (c + 1) * CH) / FPS
    deps = [s for s in SHOTS if s["te"] > a - 1e-6 and s["ts"] < b]
    if b > TITHE_A and a < TITHE_B + 1:
        deps += [s for s in SHOTS if s["te"] > TITHE_A and s["ts"] < TITHE_B]
    return hashlib.md5((VERSION + json.dumps(deps, sort_keys=True, default=str)).encode()).hexdigest()[:12]


def render_chunk(c):
    key = chunk_key(c)
    p = os.path.join(CHUNKS, f"c{c:03d}_{key}.mp4")
    if os.path.exists(p): return p
    for old in os.listdir(CHUNKS):
        if old.startswith(f"c{c:03d}_"): os.remove(os.path.join(CHUNKS, old))
    k0, k1 = c * CH, min(NF, (c + 1) * CH)
    tmp = p + ".part.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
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
