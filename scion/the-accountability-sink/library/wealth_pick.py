"""usage: python wealth_pick.py SHEETTAG 'idx:tag1,tag2:note' ...  -> appends to out/work/picks.json (by clip id)"""
import json, sys, os
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/work")
cand = json.load(open(f"{W}/cand.json")); pp = f"{W}/picks.json"
picks = json.load(open(pp)) if os.path.exists(pp) else {}
sheet = sys.argv[1]
for a in sys.argv[2:]:
    i, tags, note = (a.split(":", 2) + ["", ""])[:3]
    h = cand[f"{sheet}:{i}"]
    picks[h["id"]] = dict(h, ptags=tags.split(","), pnote=note, psheet=f"{sheet}:{i}")
    print(h["id"][:8], h.get("sourceTitle"), tags, note)
json.dump(picks, open(pp, "w"), indent=0)
