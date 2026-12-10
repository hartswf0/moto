"""A four-unit Ashby homeostat with WATER (S111 x S026), simulated.

Separately specified simulation after Ashby, Design for a Brain (1952/60),
ch. 8. Not a claim about the 1948 hardware.

    x_i'' = -C x_i' - K x_i + G sum_j U[i, pos_i, j] x_j + A (L_i - L0) + kicks
    |x_i| <= 1   (needle at the end of its trough)

Homeostasis made literal: each trough holds water L_i. A drip score
(Brecht, S026) adds water: a tap drip every second beat (beatgrids.json)
and one large drop per timed lyric line (cues.json; question lines drop
into all four troughs). Water above L0 pushes the needle off-centre. When
a needle leaves the essential band |x| < B for DWELL s, its relay steps
the uniselector AND opens its drain valve: water runs to the basement sink
S. So every return to centre is paid for by water passing downward.
Conservation  sum(L) + S == L(0)*4 + dripped  is checked every substep.

Also records a 12 Hz relay chatter (amplitude rises while relays step),
used by the strobe look (S081) as the fast component that aliases.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mcommon import FPS, NFR, LINES, BEATS, is_question, audio_features, norm01

C, K, G, A = 2.0, 1.0, 1.6, 0.9
B, DWELL, STEP_S, NPOS = 0.70, 0.35, 0.30, 25
L0, LMIN, QDRAIN = 1.0, 0.55, 1.1
SUB = 10
DT = 1.0 / (FPS * SUB)
CHAT_HZ = 12.0
SEED = 1948


def drip_score():
    """[(t, unit, volume, kind, text)] -- the realised drip score."""
    rms, _ = audio_features()
    rn = norm01(rms)
    ev = []
    for k, bt in enumerate(BEATS[::2]):
        ev.append((float(bt), k % 4, 0.035, "tap", ""))
    for n, l in enumerate(LINES):
        f0, f1 = int(l["t0"] * FPS), max(int(l["t0"] * FPS) + 1, int(l["t1"] * FPS))
        vol = 0.18 + 0.32 * float(rn[f0:f1].mean())
        if is_question(l["text"]):
            for u in range(4):
                ev.append((l["t0"] + 0.06 * u, u, vol, "question", l["text"]))
        else:
            ev.append((l["t0"], n % 4, vol, "line", l["text"]))
    return sorted(ev)


def simulate(seed=SEED, policy="auto"):
    """policy 'auto' = homeostat; 'off' = fixed control (no steps, no drain)."""
    rng = np.random.default_rng(seed)
    U = rng.uniform(-1, 1, size=(4, NPOS, 4))
    phi = rng.uniform(0, 2 * np.pi, 4)
    signs = rng.choice([-1.0, 1.0], size=400)
    ev = drip_score()
    n = (NFR + 1) * SUB
    x = np.array([0.3, -0.2, 0.1, -0.3]); v = np.zeros(4)
    L = np.full(4, L0); S = 0.0; dripped = 0.0
    pos = np.zeros(4, int); out_t = np.zeros(4); since = np.zeros(4); env = np.zeros(4)
    rec = dict(x=np.zeros((n, 4)), L=np.zeros((n, 4)), S=np.zeros(n), pos=np.zeros((n, 4), int),
               drain=np.zeros((n, 4), bool), env=np.zeros((n, 4)), cons=np.zeros(n))
    steps, drops = [], []
    ei = 0
    for s in range(n):
        t = s * DT
        while ei < len(ev) and ev[ei][0] <= t:
            te, u, vol, kind, txt = ev[ei]
            L[u] += vol; dripped += vol
            v[u] += signs[ei % 400] * 6.0 * vol
            drops.append(dict(t=te, unit=u, vol=vol, kind=kind, text=txt))
            ei += 1
        Arow = U[np.arange(4), pos]                        # (4,4) current wiring
        acc = -C * v - K * x + G * (Arow @ x) + A * (L - L0)
        v += acc * DT; x += v * DT
        hit = np.abs(x) > 1
        x = np.clip(x, -1, 1); v[hit] *= -0.2
        outside = np.abs(x) > B
        out_t = np.where(outside, out_t + DT, 0.0)
        since += DT
        drain = np.zeros(4, bool)
        if policy == "auto":
            drain = out_t > DWELL
            for i in np.where(drain & (since >= STEP_S))[0]:
                pos[i] = (pos[i] + 1) % NPOS; since[i] = 0.0
                steps.append(dict(t=t, unit=int(i), pos=int(pos[i])))
                env[i] = 1.0
            q = np.where(drain, QDRAIN * np.maximum(L - LMIN, 0.0), 0.0) * DT
            L -= q; S += q.sum()
        env *= np.exp(-DT / 0.6)
        rec["x"][s] = x; rec["L"][s] = L; rec["S"][s] = S; rec["pos"][s] = pos
        rec["drain"][s] = drain; rec["env"][s] = env
        rec["cons"][s] = (L.sum() + S) - (4 * L0 + dripped)
    rec.update(steps=steps, drops=drops, U=U, phi=phi, t=np.arange(n) * DT)
    return rec


def chatter(rec, s_idx):
    """True 12 Hz relay chatter at substep indices (array) -> (len, 4)."""
    t = np.asarray(s_idx) * DT
    e = 0.12 * (0.35 + rec["env"][s_idx])
    return e * np.sin(2 * np.pi * CHAT_HZ * t[:, None] + rec["phi"][None, :])


_R = {}


def run(policy="auto"):
    if policy not in _R:
        _R[policy] = simulate(policy=policy)
    return _R[policy]


if __name__ == "__main__":
    r = run(); c = run("off")
    fr = slice(None, None, SUB)
    print("steps", len(r["steps"]), "drops", len(r["drops"]), "sink", r["S"][-1],
          "max |cons|", np.abs(r["cons"]).max())
    for name, rr in (("auto", r), ("off", c)):
        xa = np.abs(rr["x"][fr])
        print(name, "frac |x|<B", (xa < B).mean(), "pinned frac", (xa > 0.99).mean(), "L end", rr["L"][-1])
