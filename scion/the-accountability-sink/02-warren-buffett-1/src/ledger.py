"""The parade ledger: the canonical state every look renders.

Parasitism, literally: the bounty camel grows only by taking one paper token from a marcher
on each bar downbeat. A parasite does not kill its host, so it never takes a marcher's last token.
The widow is never taxed (two coins are not worth the camel's time). At the defining line she gives
both coins away voluntarily: the only event in the film that takes a stack to zero.

Conservation (structural, asserted below):  sum(stacks) + camel_load + offering == constant.
Recurrence (ALL:087): each beat-grid section is one "pass" of the parade past the same stage;
every completed pass leaves one scuff on the stage (debt that is never repaid).
"""
import numpy as np
from common import BEATS, LINES, SECTIONS, first_beat_at_or_after

N_TAX = 8                 # taxable marchers
WIDOW = N_TAX             # index of the widow
START = 12                # tokens per taxable marcher
CAMEL_T = 31.6            # "Everybody relax. This a camel." (cues.json)
EAT_FROM = 33.56          # the camel starts eating once its title line ends (cues.json t1)
WIDOW_LINE = 136.8        # "But the widow gave two coins..." (cues.json t0)
FLIGHT = 0.33             # seconds a token travels (Bass: linear moves only)

# Bass titles: "Everybody relax. This a ___" -> the noun is a paper object that joins the parade.
TITLES = []
for l in LINES:
    low = l["text"].lower()
    for noun in ("camel", "ruler", "capital", "sow"):
        if ("this a " + noun) in low or ("this " + noun) in low or ("watch me " + noun) in low:
            TITLES.append({"noun": noun, "t0": l["t0"], "t1": l["t1"], "text": l["text"]})


def _build():
    stacks = [START] * N_TAX + [2]
    events = []
    downbeats = BEATS[0::4]
    downbeats = downbeats[downbeats >= EAT_FROM]
    k = 0
    load = 0
    for t in downbeats:
        # next marcher in rotation that can still pay without dying
        for j in range(N_TAX):
            m = (k + j) % N_TAX
            if stacks[m] > 1:
                stacks[m] -= 1
                load += 1
                events.append({"t": float(t), "kind": "tithe", "m": m, "load": load})
                k = m + 1
                break
        else:
            events.append({"t": float(t), "kind": "starved", "m": -1, "load": load})
    c1 = first_beat_at_or_after(WIDOW_LINE)
    c2 = float(BEATS[np.searchsorted(BEATS, c1 + 1e-3)])
    for i, t in enumerate((c1, c2)):
        events.append({"t": t, "kind": "coin", "m": WIDOW, "coin": i})
    events.sort(key=lambda e: e["t"])
    return events


EVENTS = _build()
TITHES = [e for e in EVENTS if e["kind"] == "tithe"]
COINS = [e for e in EVENTS if e["kind"] == "coin"]
TOTAL = START * N_TAX + 2


def state(t):
    """Ledger state at time t. Tokens in flight are counted at their destination only once landed."""
    stacks = [START] * N_TAX + [2]
    load = 0
    offering = 0
    flying = []
    for e in EVENTS:
        if e["kind"] == "starved" or e["t"] > t:
            continue
        stacks[e["m"]] -= 1
        if t < e["t"] + FLIGHT:
            flying.append((e, (t - e["t"]) / FLIGHT))
        elif e["kind"] == "tithe":
            load += 1
        else:
            offering += 1
    passes = sum(1 for s in SECTIONS if s["t1"] <= t)
    s = {"stacks": stacks, "load": load, "offering": offering, "flying": flying, "passes": passes,
         "zeros": [i for i, v in enumerate(stacks) if v == 0]}
    assert sum(stacks) + load + offering + len(flying) == TOTAL
    return s


def summary():
    sat = next((e["t"] for e in EVENTS if e["kind"] == "starved"), None)
    return {"tithes": len(TITHES), "first_tithe": TITHES[0]["t"], "last_tithe": TITHES[-1]["t"],
            "camel_starves_from": sat, "coins": [c["t"] for c in COINS], "titles": TITLES,
            "final_load": TITHES[-1]["load"], "total_tokens": TOTAL}


if __name__ == "__main__":
    import json
    print(json.dumps(summary(), indent=1))
    for t in (31.6, 87.02, 136.8, 139.0, 214.7):
        s = state(t)
        print(t, s["stacks"], s["load"], s["offering"], s["passes"], s["zeros"])
