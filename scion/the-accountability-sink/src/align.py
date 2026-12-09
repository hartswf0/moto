"""Time the lyrics of record (lyrics.md) against the word-timed ASR (asr.json).
Monotone DP over (lyric line, ASR word) with fuzzy token matching; a line is 'timed' when
≥ 40% of its tokens match, otherwise 'untimed' (left for a human, never guessed).
usage: python3 -I src/align.py lyrics.md asr.json beatgrids.json OUT.json"""
import json, re, sys
from difflib import SequenceMatcher

def toks(s):
    return re.findall(r"[a-z0-9$']+", s.lower().replace('’', "'"))

def parse(md):
    tracks, cur = {}, None
    for ln in open(md, encoding='utf8'):
        m = re.match(r'## (\d\d)\. (.*?) \((\d+:\d\d)\)', ln)
        if m:
            cur = m.group(1); tracks[cur] = {'title': m.group(2), 'lines': []}; continue
        ln = ln.strip()
        if cur and ln and not ln.startswith('['):
            sung = re.sub(r'\[.*?\]', '', ln).strip()
            if sung:
                tracks[cur]['lines'].append(sung)
    return tracks

def sim(a, b):
    return a == b or (len(a) > 3 and SequenceMatcher(None, a, b).ratio() >= 0.75)

def align(lines, words):
    W = [(toks(w[0]) or [''])[0] for w in words]
    out, j = [], 0
    for line in lines:
        lt = toks(re.sub(r'\(.*?\)', '', line)) or toks(line)
        best = None
        for s in range(j, min(len(W), j + 400)):           # search window forward only (monotone)
            k, hit, first, last = s, 0, None, None
            for tkn in lt:
                for kk in range(k, min(len(W), k + 3)):
                    if sim(tkn, W[kk]):
                        hit += 1; first = kk if first is None else first; last = kk; k = kk + 1; break
            score = hit / max(1, len(lt))
            if first is not None and (best is None or score > best[0] + 1e-9):
                best = (score, first, last)
            if best and best[0] == 1.0:
                break
        if best and best[0] >= 0.4:
            _, a, b = best
            out.append({'text': line, 't0': words[a][1], 't1': words[b][2], 'match': round(best[0], 2), 'timed': True})
            j = b + 1
        else:
            out.append({'text': line, 'timed': False})
    return out

if __name__ == '__main__':
    md, asr, bg, outp = sys.argv[1:5]
    L, A, B = parse(md), json.load(open(asr)), json.load(open(bg))
    res = {}
    for n, tr in L.items():
        words = [w for s in A.get(n, []) for w in s['words']]
        lines = align(tr['lines'], words) if words else [{'text': x, 'timed': False} for x in tr['lines']]
        res[n] = {'title': tr['title'], 'duration_s': B[n]['duration_s'], 'tempo_bpm': B[n]['tempo_bpm'],
                  'asr_available': bool(words), 'lines': lines,
                  'timed': sum(l['timed'] for l in lines), 'total': len(lines)}
        print(n, tr['title'], f"{res[n]['timed']}/{len(lines)}")
    json.dump(res, open(outp, 'w'), indent=1, ensure_ascii=False)
