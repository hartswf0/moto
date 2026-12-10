"""Shared state for film 01 'The Oracle of Omaha': moments, contexts (strata), schedules,
and the Harris matrix with its ordering tests.  Pure data + small functions, deterministic.

Time base: seconds from the first sample of .masters/01.ogg.  Every event time below is
copied from ../../cues.json["01"] (line onsets) or ../../src/asr.json["01"] (word onsets),
which were measured by ASR alignment of the master.  Nothing is hand-timed.
"""
import json, os, itertools

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(HERE)
CUES = json.load(open(os.path.join(ROOT, 'cues.json')))['01']
ASR = json.load(open(os.path.join(ROOT, 'src', 'asr.json')))['01']
BEATS = json.load(open(os.path.join(ROOT, 'src', 'beatgrids.json')))['01']
SHOTS = json.load(open(os.path.join(HERE, 'src', 'shots.json')))
DURATION = BEATS['duration_s']          # 284.955, hard cut (measured in beatgrids.json)


def word_onset(token, lo, hi):
    """First ASR word onset whose text starts with `token` inside [lo, hi)."""
    for seg in ASR:
        for w, a, b in seg['words']:
            if lo <= a < hi and w.lower().strip(',.$').startswith(token.lower()):
                return a
    raise KeyError((token, lo, hi))


def cue_line(t0):
    for c in CUES['lines']:
        if c.get('timed') and abs(c['t0'] - t0) < 1e-6:
            return c
    raise KeyError(t0)


# --- word-locked events (ASR word onsets, seconds) -------------------------------------
W = {
    'bigger':      word_onset('So', 12.0, 13.0),        # 12.54 "So he decided to tear down ... build bigger ones"
    'barn':        cue_line(34.94)['t0'],               # 34.94 "Everybody relax. This a barn."
    'berkshire':   cue_line(44.12)['t0'],               # 44.12 "Everybody relax. This Berkshire."
    'infra':       cue_line(53.34)['t0'],               # 53.34 "Same biblical problem, considerably larger infrastructure."
    'balance':     word_onset('balance', 62.0, 64.0),   # 62.78 "...replaced the barn with a balance sheet"
    'oracle':      cue_line(71.7)['t0'],                # 71.70 "They called him the Oracle of Omaha."
    'price':       word_onset('31', 244.0, 246.0),     # 244.94 "$31,500, purchased in 1958"
    'not1':        word_onset('Not', 253.0, 254.0),     # 253.44 "Not the railroads,"
    'not2':        word_onset('not', 254.6, 255.0),     # 254.76 "not the utilities,"
    'not3':        word_onset('not', 255.6, 256.0),     # 255.72 "not the factories,"
    'not4':        word_onset('not', 256.3, 256.6),     # 256.44 "not the concentration of ownership ... economy."
    'just':        word_onset('Just', 262.0, 263.5),    # 262.88 "Just the little house."
    'house':       word_onset('house', 263.0, 264.0),   # 263.38 (ASR word 'house,')
    'rip':         word_onset('rest', 267.0, 268.5),    # 267.80
    'means':       cue_line(280.74)['t0'],              # 280.74 last line, hard cut at 284.955
}

# --- the three measured moments shown on the sheet (same for every look) -----------------
MOMENTS = [
    dict(key='M1', t=W['barn'] + 0.60, cue=W['barn'],
         lyric='"Everybody relax. This a barn."', note='cue 34.94 s (cell +0.60 s)'),
    dict(key='M2', t=W['balance'] + 0.50, cue=60.84,
         lyric='"...we replaced the barn with a balance sheet"', note='line 60.84 s; word "balance" 62.78 s (cell +0.50 s)'),
    dict(key='M3', t=W['house'] + 0.55, cue=W['just'], defining=True,
         lyric='"Just the little house."', note='cue 262.88 s; word "house" 263.38 s (cell +0.55 s)'),
]

# Motion test: the defining passage, 12 s, ends 0.62 s after "house" lands.
MOTION_T0, MOTION_DUR = 252.0, 12.0

# --- contexts (strata).  Stable IDs; field width nominal 10^k m; estimate + source. -------
# 'obs' = observed image (archive frame, engraved);  'model' = schematic drawing, labelled.
CONTEXTS = [
    dict(id='C1', k=1, name='the little house', kind='obs', shot='house', at=6.3, est_m=25,
         date='1958 (lyric)', seg=(5.6, 7.9)),
    dict(id='C2', k=2, name='the barn (Luke 12)', kind='obs', shot='barn_alt', at=22.0, est_m=70,
         date='c. AD 30-90 (parable; Luke 12:16-21)', seg=(20.6, 23.6)),
    dict(id='C3', k=3, name='grain elevators + yard', kind='obs', shot='elevator', at=2.5, est_m=400,
         date='1955 (film)', seg=(0.3, 4.8)),
    dict(id='C4', k=4, name='city + factories', kind='obs', shot='city', at=7.9, est_m=3000,
         date='1958 (film)', seg=(7.0, 9.6)),
    dict(id='C5', k=5, name='utility grid / township ledger', kind='model', shot=None, est_m=1e5,
         date='schematic'),
    dict(id='C6', k=6, name='continental rail lines', kind='model', shot=None, est_m=1e6,
         date='schematic'),
]
CTX = {c['id']: c for c in CONTEXTS}

# Deposition (forward zoom, a plate laid over the stack) and excavation (reverse zoom,
# the top plate hinged off).  Each event is (time, context id, +1 deposit / -1 excavate).
EVENTS = [
    (0.906, 'C1', +1),              # first measured beat
    (W['bigger'], 'C2', +1),
    (W['berkshire'], 'C3', +1),
    (W['infra'], 'C4', +1),
    (W['balance'], 'C5', +1),
    (W['oracle'], 'C6', +1),
    (W['not1'], 'C6', -1),          # "Not the railroads"      lifts the continental rail plate
    (W['not2'], 'C5', -1),          # "not the utilities"      lifts the utility-grid plate
    (W['not3'], 'C4', -1),          # "not the factories"      lifts the city/factories plate
    (W['not4'], 'C3', -1),          # "not the concentration"  lifts the elevator plate
    (W['just'], 'C2', -1),          # "Just ..."               lifts the barn; lands on "house"
]
EVENT_MAX = 0.70   # s; an event never overlaps the next one (clipped to gap - 0.02)


def event_windows():
    out = []
    for i, (t, cid, d) in enumerate(EVENTS):
        nxt = EVENTS[i + 1][0] if i + 1 < len(EVENTS) else t + 10
        dur = min(EVENT_MAX, nxt - t - 0.02)
        if cid == 'C2' and d < 0:
            dur = W['house'] - t            # lands exactly on the word "house": 0.50 s
        out.append((t, t + dur, cid, d))
    return out


WINDOWS = event_windows()


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def state(t):
    """Return (stack, active) where stack is the list of context ids resting (bottom->top)
    before any in-progress event, and active is (cid, dir, u in [0,1]) or None."""
    stack, active = [], None
    for (a, b, cid, d) in WINDOWS:
        if t >= b:
            if d > 0:
                stack.append(cid)
            else:
                stack.remove(cid)
        elif t >= a:
            active = (cid, d, (t - a) / (b - a))
            break
        else:
            break
    return stack, active


def excavated(t):
    return [cid for (a, b, cid, d) in WINDOWS if d < 0 and t >= a]


# --- Harris matrix ---------------------------------------------------------------------
def harris(t):
    """Relations known at time t.
    observed: 'X above Y' recorded when X is deposited directly on Y (the camera saw it).
    dated:    an assertion from outside the image (a historical date), kept in its own layer.
    Returns dict with nodes, direct (transitive-reduced) observed edges, dated assertions,
    acyclic test of observed order, and the cycle that merging dates would create."""
    nodes, obs = [], []
    stack = []
    for (a, b, cid, d) in WINDOWS:
        if a > t:
            break
        if d > 0:
            if stack:
                obs.append((cid, stack[-1]))       # cid lies above the current top
            stack.append(cid)
            nodes.append(cid)
        else:
            stack.remove(cid)
    # dated assertion: the parable's barn predates the 1958 house by ~1900 years, so
    # 'the house is younger than the barn' => in deposition terms, house ABOVE barn.
    dated = []
    if 'C1' in nodes and 'C2' in nodes:
        dated.append(('C1', 'C2', 'date: 1958 house is younger than the parable barn'))
    return dict(nodes=nodes, obs=transitive_reduction(nodes, obs), dated=dated,
                acyclic=find_cycle(nodes, obs) is None,
                merged_cycle=find_cycle(nodes, obs + [(a, b) for a, b, _ in dated]))


def find_cycle(nodes, edges):
    g = {n: [] for n in nodes}
    for a, b in edges:
        g.setdefault(a, []).append(b)
    color, path = {}, []

    def dfs(u):
        color[u] = 1
        path.append(u)
        for v in g.get(u, []):
            if color.get(v) == 1:
                return path[path.index(v):] + [v]
            if not color.get(v):
                r = dfs(v)
                if r:
                    return r
        color[u] = 2
        path.pop()
        return None
    for n in g:
        if not color.get(n):
            r = dfs(n)
            if r:
                return r
    return None


def transitive_reduction(nodes, edges):
    es = set(edges)
    reach = {n: set() for n in nodes}
    for a, b in edges:
        reach[a].add(b)
    changed = True
    while changed:
        changed = False
        for a in nodes:
            new = set(itertools.chain.from_iterable(reach[b] for b in reach[a])) - reach[a]
            if new:
                reach[a] |= new
                changed = True
    return [(a, b) for (a, b) in es
            if not any(b in reach[m] for m in reach[a] if m != b)]


# --- Look C: the dollar field ----------------------------------------------------------
HOUSE_USD = 31500   # the lyric's own figure ("$31,500, purchased in 1958"); no outside data
# houses in field (exponent n): image context per step.  Forward images follow the
# deposition; reverse images follow the words of the negation.
DOLLAR_STEPS = [
    (0.906, 0, 'house'), (W['bigger'], 2, 'barn_alt'), (W['berkshire'], 3, 'elevator'),
    (W['infra'], 4, 'city'), (W['balance'], 5, 'LEDGER'), (W['oracle'], 6, 'grain'),
    (W['not1'], 5, 'railyard'), (W['not2'], 4, 'power'), (W['not3'], 3, 'factory'),
    (W['not4'], 2, 'silos'), (W['just'], 1, 'street'), (W['house'], 0, 'house'),
]
DOLLAR_MORPH = 0.50   # s


def dollar_state(t):
    prev, cur, u = None, DOLLAR_STEPS[0], 1.0
    for i, s in enumerate(DOLLAR_STEPS):
        if t >= s[0]:
            prev, cur = (DOLLAR_STEPS[i - 1] if i else None), s
            nxt = DOLLAR_STEPS[i + 1][0] if i + 1 < len(DOLLAR_STEPS) else 1e9
            dur = min(DOLLAR_MORPH, nxt - s[0] - 0.02)
            u = min(1.0, (t - s[0]) / dur)
    return prev, cur, u


if __name__ == '__main__':
    print(json.dumps(W, indent=1))
    for w in WINDOWS:
        print(w)
    print(harris(300))
