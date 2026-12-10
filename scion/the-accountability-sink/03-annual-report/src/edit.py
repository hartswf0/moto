"""The workers' edit: real archive hands, cut ONLY on the four measured hits (plus the measured lamp-strike
section boundary where the right panel first comes in). Every shot plays at its native 24 fps (no speed change,
ALL:092 / ALL:090 protected condition). Each hit segment's in-point is chosen by search so that a measured
motion peak in the source (a contact: the hand or the ram arriving) lands on the hit frame.
The rest segment (hit 3 -> hit 4) is chosen jointly for a strong contact at the cut and the stillest
hands in the voice-free hold after "rest in peace" (Bresson's 'hold' phase, measured, not staged)."""
import os, json, itertools, numpy as np
import shots
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE); ROOT = os.path.dirname(FILM)
CUES = json.load(open(os.path.join(FILM, 'src', 'cues.json')))
FPS = 24
DUR = CUES['duration_s']; NFR = int(DUR * FPS)
HITS = CUES['slams']; LAMP = CUES['right_in']
REST_LINE_END = CUES['lines'][-1]['t1']
HAND_SHOTS = ['e45bdf96-35aa-5ce1-9673-28df7d6e5e53', '1702537b-cb85-53f4-b4bc-213cb1207920',
              '92378b16-5aa1-57c3-8678-fed5d106aec5', 'd74bbb01-9435-54e3-af6c-076e2ac2e115',
              'eadc1a8a-6989-5d12-915d-920f2c1493a2']
EST_SHOT = 'e2da5e75-aac3-567c-84c8-0b7e570ed647'

def peaks(m, k=4):
    """Contact candidates: local maxima of motion (±k frames) above the shot's 75th percentile; prominence = peak - median."""
    med = np.median(m); thr = np.percentile(m, 75); out = []
    for i in range(k, len(m) - k):
        if m[i] >= thr and m[i] == m[i - k:i + k + 1].max():
            out.append((i, float(m[i] - med)))
    return out

def build():
    hf = [int(round(h * FPS)) for h in HITS]
    seg_end = hf[1:] + [NFR]
    need = [e - s for s, e in zip(hf, seg_end)]                       # frames each hit segment must cover
    rest0 = int(round((REST_LINE_END + 0.2) * FPS)) - hf[2]           # rest window inside segment 3 (frames after the cut)
    M = {sid: shots.motion(sid) for sid in HAND_SHOTS}
    cand = {}                                                          # (seg, sid) -> best (score, peak frame)
    for j, n in enumerate(need):
        for sid in HAND_SHOTS:
            m = M[sid]; best = None
            for i, prom in peaks(m):
                if i + n > len(m):
                    continue
                score = prom / (np.median(m) + 1e-6)
                if j == 2:                                             # the rest: stillest hold after the voice ends
                    hold = m[i + rest0:i + n].mean()
                    score = score / (hold / np.median(m) + 0.25)
                if best is None or score > best[0]:
                    best = (score, i)
            if best:
                cand[(j, sid)] = best
    best = None
    for perm in itertools.permutations(HAND_SHOTS, 4):
        if all((j, s) in cand for j, s in enumerate(perm)):
            sc = sum(np.log(cand[(j, s)][0]) for j, s in enumerate(perm))
            if best is None or sc > best[0]:
                best = (sc, perm)
    edl = []
    lf = int(round(LAMP * FPS))
    edl.append(dict(kind='establish', film_f0=lf, film_f1=hf[0], sid=EST_SHOT, src_f0=0, contact_src_f=None))
    for j, sid in enumerate(best[1]):
        sc, i = cand[(j, sid)]
        edl.append(dict(kind=f'hit{j + 1}', film_f0=hf[j], film_f1=seg_end[j], sid=sid, src_f0=i, contact_src_f=i,
                        contact_prominence=round(float(M[sid][i] - np.median(M[sid])), 2), score=round(float(sc), 3)))
    return edl

EDL_PATH = os.path.join(FILM, 'looks', 'edl.json')
_EDL = None
def edl():
    global _EDL
    if _EDL is None:
        if os.path.exists(EDL_PATH):
            _EDL = json.load(open(EDL_PATH))['segments']
        else:
            _EDL = build(); os.makedirs(os.path.dirname(EDL_PATH), exist_ok=True)
            json.dump(dict(note='film frames at 24 fps; src frames counted from the shot valid-range start at 24 fps; native speed',
                           segments=_EDL), open(EDL_PATH, 'w'), indent=1)
    return _EDL

def at(f):
    """(segment, sid, source frame) shown on the workers' side at film frame f, or None before the lamp."""
    for s in edl():
        if s['film_f0'] <= f < s['film_f1']:
            return s, s['sid'], s['src_f0'] + (f - s['film_f0'])
    return None

def frame(f, w, h, crop=True):
    """Grey uint8 image of the workers' side at film frame f (None before the lamp strike)."""
    r = at(f)
    if r is None:
        return None
    s, sid, sf = r
    v0 = shots.SHOTS[sid]['valid'][0]
    n = s['film_f1'] - s['film_f0']
    a = shots.decode(sid, w, h, crop=crop, rng=(v0 + s['src_f0'] / FPS, v0 + (s['src_f0'] + n + 1) / FPS))
    return np.asarray(a[min(len(a) - 1, sf - s['src_f0'])])
