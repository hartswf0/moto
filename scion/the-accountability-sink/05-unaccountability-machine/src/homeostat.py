"""A four-unit Ashby homeostat, simulated (S111).

Model (after Ashby, Design for a Brain, 1952/1960, ch. 8; a separately
specified simulation, NOT a claim about the 1948 hardware's behaviour):

    x_i''  = -c x_i' - k x_i + G * sum_j a_ij x_j + d_i(t)
    |x_i| <= 1                (needle hits the end of its trough)

Each unit i owns a uniselector: 25 positions, each a pre-drawn random row
a_i. (fixed table, seeded). Essential variable: |x_i| < BOUND. While unit i
is outside its bound, its relay steps the uniselector once every STEP_S
seconds (policy "auto"). Policy "off" is the fixed control (no stepping).
Policy "operator" only steps at externally supplied frames (the Turk).

Disturbances d_i(t) come from the song: each timed lyric line is an
impulse whose size is the line's measured RMS; question lines hit all
four units. The music's onset envelope adds a small continuous jitter.
"""
import numpy as np
from common import FPS, NFR, LINES, is_question, audio_features, norm01

C_DAMP, K_SPRING, GAIN = 2.2, 1.0, 2.0
BOUND, STEP_S, NPOS = 0.72, 0.30, 25
SUB = 10
NOISE = 0.3
KICK0, KICK1 = 1.0, 3.0
DWELL_S = 0.40


def table(seed=1948):
    r = np.random.default_rng(seed)
    return r.uniform(-1, 1, size=(4, NPOS, 4))


def disturbances():
    """[(frame, unit_mask(4), magnitude, line_text)] measured from cues + master RMS."""
    rms, _ = audio_features()
    rn = norm01(rms)
    out = []
    for n, l in enumerate(LINES):
        f0, f1 = int(l["t0"] * FPS), max(int(l["t0"] * FPS) + 1, int(l["t1"] * FPS))
        mag = KICK0 + KICK1 * float(rn[f0:f1].mean())
        if is_question(l["text"]):
            mask = np.ones(4)
            mag *= 1.3
        else:
            mask = np.zeros(4); mask[n % 4] = 1
        out.append((f0, mask, mag, l["text"]))
    return out


def simulate(policy="auto", seed=1948, start_pos=(0, 0, 0, 0), operator_frames=(), x0=(0.3, -0.2, 0.1, -0.3)):
    """Return a trace dict with per-frame arrays (frame rate = FPS)."""
    U = table(seed)
    pos = np.array(start_pos, int)
    x = np.array(x0, float); v = np.zeros(4)
    _, onset = audio_features()
    on = norm01(onset)
    rng = np.random.default_rng(seed + 1)
    jitter = rng.normal(size=(NFR + 1, 4))
    dist = {f: (m, g, t) for f, m, g, t in disturbances()}
    opset = set(int(f) for f in operator_frames)
    dt = 1.0 / (FPS * SUB)
    next_ok = np.zeros(4)          # time at which unit i's relay may step again
    since = np.zeros(4)            # last time unit i was inside its bound
    X = np.zeros((NFR + 1, 4)); V = np.zeros((NFR + 1, 4)); P = np.zeros((NFR + 1, 4), int)
    A_hist = np.zeros((NFR + 1, 4, 4)); OUT = np.zeros((NFR + 1, 4), bool)
    steps = []; kicks = []
    for f in range(NFR + 1):
        t = f / FPS
        if f in dist:
            m, g, txt = dist[f]
            sgn = np.where(np.arange(4) % 2 == 0, 1, -1) * (1 if (f // 7) % 2 else -1)
            v += m * g * sgn
            kicks.append(dict(frame=f, t=round(t, 3), units=[int(i) for i in np.nonzero(m)[0]],
                              dv=round(float(g), 3), line=txt))
        A = np.array([U[i, pos[i]] for i in range(4)])
        out = np.abs(x) > BOUND
        if policy == "auto":
            for i in range(4):
                if not out[i]:
                    since[i] = t
                if out[i] and t - since[i] >= DWELL_S and t >= next_ok[i]:
                    pos[i] = (pos[i] + 1) % NPOS; next_ok[i] = t + STEP_S
                    steps.append(dict(frame=f, t=round(t, 3), unit=i, pos=int(pos[i]), by="relay"))
        elif policy == "operator" and f in opset and out.any():
            i = int(np.argmax(np.abs(x)))
            pos[i] = (pos[i] + 1) % NPOS
            steps.append(dict(frame=f, t=round(t, 3), unit=i, pos=int(pos[i]), by="operator"))
        A = np.array([U[i, pos[i]] for i in range(4)])
        noise = NOISE * on[f] * jitter[f]
        for _ in range(SUB):
            acc = -C_DAMP * v - K_SPRING * x + GAIN * A @ x + noise
            v = v + acc * dt
            x = x + v * dt
            hit = np.abs(x) > 1.0
            x = np.clip(x, -1, 1); v[hit] = 0.0
        X[f] = x; V[f] = v; P[f] = pos; A_hist[f] = A; OUT[f] = np.abs(x) > BOUND
    return dict(x=X, v=V, pos=P, A=A_hist, out=OUT, steps=steps, kicks=kicks, policy=policy, seed=seed)


def recovery(tr):
    """For each disturbance: seconds until all |x| < BOUND/2 and stay there 0.5 s,
    searched only up to the next disturbance (or the end); None = not absorbed in time."""
    X = tr["x"]; res = []
    ks = tr["kicks"]
    for n, k in enumerate(ks):
        f0 = k["frame"]; f1 = ks[n + 1]["frame"] if n + 1 < len(ks) else len(X); rec = None
        calm = np.all(np.abs(X[f0:f1]) < BOUND / 2, axis=1)
        need = int(0.5 * FPS)
        for j in range(len(calm) - need):
            if j > 2 and calm[j:j + need].all():
                rec = j / FPS; break
        res.append(dict(t=k["t"], line=k["line"][:48], recovery_s=rec))
    return res


if __name__ == "__main__":
    for pol in ("auto", "off"):
        tr = simulate(pol)
        r = recovery(tr)
        print(pol, "steps", len(tr["steps"]), "frac out", tr["out"].mean().round(3),
              "pinned", (np.abs(tr["x"]) > 0.999).mean().round(3))
        for q in r:
            print("  ", q)
