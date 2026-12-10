"""Shared genome for film 10: measured cues, the knight's tour (IOW:S093 traversal) and the
Euler 36-officers near-assignment (IOW:S093 constraint list + exception ledger).
Everything here is deterministic; nothing is hand-timed except where marked."""
import json, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # .../the-accountability-sink
FILM = os.path.join(ROOT, '10-unaccountability-machine-1')
N = 6

# ---------------------------------------------------------------- measured time base
BG = json.load(open(os.path.join(ROOT, 'src', 'beatgrids.json')))['10']
CUES = json.load(open(os.path.join(ROOT, 'cues.json')))['10']['lines']
BEATS = BG['beat_times']

# Flush k (the k-th "This a sink!" room) lands every 16 beats from the first measured beat.
# 35 flushes for 35 narrated rooms; flush 34 = beats[544].  (structural: derived from beatgrids.json)
FLUSH = [BEATS[16 * k] for k in range(35)]

# "Here lies ..." x3 and the scratched "Ev-ev-everybody needs a puppet show" are untimed in cues.json.
# Measured here (src/measure_defining.py, faster-whisper small.en word starts on 216-232 s, cross-checked
# against the harmonic 300-3500 Hz band onset).  ASR heard "Here we more in puppet" for "Here lies
# Warren Buffett", word 'Here' prob 0.18 / 0.13 / 0.84.  Status: measured, low confidence; a human
# should confirm before the film is locked.
H = [215.81, 217.29, 220.36]
P = 223.89          # vocal-band onset; producer's note says 3:44 = 224.0 s (agrees within 0.11 s)

MOMENTS = [  # (cue time, lyric of record at that time, cell offset)
    (62.82, 'When the railroad makes money, that\'s brilliant capital allocation;', 0.0),
    (142.30, 'Responsibility travels downward, profit travels up.', 0.0),
    (P, 'Ev-ev-everybody needs a puppet show.  (after "Here lies ..." x3)', 0.50),
]

def lyric_at(t):
    best = ''
    for l in CUES:
        if l.get('timed') and l['t0'] <= t + 0.05:
            best = l['text']
    return best

# ---------------------------------------------------------------- knight's tour (Warnsdorff, deterministic)
MOVES = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]

def _tour(start):
    seen = {start}; path = [start]
    while len(path) < N * N:
        r, c = path[-1]
        nxt = [(r + a, c + b) for a, b in MOVES if 0 <= r + a < N and 0 <= c + b < N and (r + a, c + b) not in seen]
        if not nxt:
            return None
        def deg(p):
            return sum(1 for a, b in MOVES if 0 <= p[0] + a < N and 0 <= p[1] + b < N and (p[0] + a, p[1] + b) not in seen)
        nxt.sort(key=lambda p: (deg(p), p))
        path.append(nxt[0]); seen.add(nxt[0])
    return path

SYMS = [lambda r, c: (r, c), lambda r, c: (c, N - 1 - r), lambda r, c: (N - 1 - r, N - 1 - c), lambda r, c: (N - 1 - c, r),
        lambda r, c: (r, N - 1 - c), lambda r, c: (N - 1 - r, c), lambda r, c: (c, r), lambda r, c: (N - 1 - c, N - 1 - r)]

def knight_tour():
    """Open tour whose LAST square is mapped (by a board symmetry) onto room (0,5): top storey, right
    corner, the chairman's office.  The tour narrates 35 rooms; the 36th is the one it never enters
    (Perec: 100 rooms, 99 chapters)."""
    for s in sorted((r, c) for r in range(N) for c in range(N)):
        p = _tour(s)
        if not p:
            continue
        for f in SYMS:
            q = [f(*x) for x in p]
            if q[-1] == (0, N - 1):
                return q
    raise RuntimeError('no tour')

TOUR = knight_tour()
OFFICE = TOUR[-1]

def tour_legal(t):
    return len(set(t)) == N * N and all((abs(a[0] - b[0]), abs(a[1] - b[1])) in ((1, 2), (2, 1)) for a, b in zip(t, t[1:]))

# ---------------------------------------------------------------- Euler's 36 officers, as a release manifest
SUBS = ['RAIL', 'INSURE', 'POWER', 'CANDY', 'HOMES', 'JETS']          # subsidiary (row of the officer)
DUTY = ['SAFETY', 'WAGES', 'PENSIONS', 'RATES', 'CLAIMS', 'REPAIRS']  # obligation (rank of the officer)

def _rand_ls(rng):
    while True:
        L = [[None] * N for _ in range(N)]; ok = True
        for r in range(N):
            for c in range(N):
                o = [s for s in range(N) if s not in L[r][:c] and all(L[k][c] != s for k in range(r))]
                if not o:
                    ok = False; break
                L[r][c] = rng.choice(o)
            if not ok:
                break
        if ok:
            return L

def _mate(A, D):
    """DFS for a Latin square B such that at most D (A,B) pairs repeat."""
    B = [[None] * N for _ in range(N)]; used = {}
    cells = [(r, c) for r in range(N) for c in range(N)]
    def dfs(k, dup):
        if k == 36:
            return True
        r, c = cells[k]
        for s in range(N):
            if s in B[r][:c] or any(B[i][c] == s for i in range(r)):
                continue
            p = (A[r][c], s); d = dup + (used.get(p, 0) > 0)
            if d > D:
                continue
            used[p] = used.get(p, 0) + 1; B[r][c] = s
            if dfs(k + 1, d):
                return True
            used[p] -= 1; B[r][c] = None
        return False
    return [row[:] for row in B] if dfs(0, 0) else None

def officers():
    rng = random.Random(10)
    _rand_ls(rng)                    # draw 0 (the cyclic-like draw that times out) is skipped
    A = _rand_ls(rng)                # draw 1
    B = _mate(A, 2)
    return A, B

LS_A, LS_B = officers()
PAIRS = {(r, c): (LS_A[r][c], LS_B[r][c]) for r in range(N) for c in range(N)}
_cnt = {}
for v in PAIRS.values():
    _cnt[v] = _cnt.get(v, 0) + 1
DISTINCT = len(_cnt)
DUPS = sorted([rc for rc, v in PAIRS.items() if _cnt[v] > 1])
MISSING = sorted([(a, b) for a in range(N) for b in range(N) if (a, b) not in _cnt])

def state(t):
    """Typed narrative state at time t: number of rooms flushed, room of each chapter."""
    k = sum(1 for f in FLUSH if f <= t)
    return k

if __name__ == '__main__':
    print('tour legal', tour_legal(TOUR), 'office', OFFICE, 'tour', TOUR)
    print('distinct pairs', DISTINCT, 'dups', DUPS, 'missing', [(SUBS[a], DUTY[b]) for a, b in MISSING])
    print('flush first/last', FLUSH[0], FLUSH[-1])
