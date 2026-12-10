"""usage: python wealth_verdict.py 'id8|q(0=cut)|k|w0-w1|+tag,tag|why' ...  -> out/work/verdicts.json"""
import json, sys, os
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/work"); vp = f"{W}/verdicts.json"
picks = json.load(open(f"{W}/picks.json")); V = json.load(open(vp)) if os.path.exists(vp) else {}
for a in sys.argv[1:]:
    i8, q, k, win, tags, why = (a.split("|") + [""] * 6)[:6]
    ids = [i for i in picks if i.startswith(i8)]; assert len(ids) == 1, i8
    w0, w1 = (float(x) for x in (win or "0-1").split("-"))
    V[ids[0]] = dict(q=int(q), k=int(k or 1), w=[w0, w1], add=[t for t in tags.lstrip("+").split(",") if t], why=why)
json.dump(V, open(vp, "w"), indent=0); print(len(V), "verdicts")
