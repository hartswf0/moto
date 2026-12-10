"""Write source-ledger.json: every archival clip that appears on screen, with the song times where it is visible
(computed from the same shot list / cameras final.py renders with)."""
import json, os, math
import numpy as np
import final as F, house as HS, clips as CL
use = {}
for i in range(F.NF):
    t = i / F.FPS; sh = F.shot_at(t); u = min(1, (t - sh["t0"]) / max(0.05, sh["t1"] - sh["t0"]))
    if sh["kind"] == "house": cam = F.as_cam(F.ease_cam(sh["a"], sh["b"], u)); ov = sh.get("tv")
    elif sh["kind"] == "giant": cam = F.as_cam(F.ease_cam(sh["a"], sh["b"], u)); ov = None
    elif sh["kind"] == "follow": cam = F.follow_cam(t, sh); ov = None
    else: continue
    for room in HS.ORDER + [(0, "C")]:
        x0, y0, x1, y1 = HS.screen_rect(*room)
        a = HS.w2s(cam, [(x0, y0), (x1, y1)])
        vis_w = min(F.W, a[1][0]) - max(0, a[0][0]); vis_h = min(F.H, a[1][1]) - max(0, a[0][1])
        if vis_w < 8 or vis_h < 6: continue
        if room == (0, "C"):
            key = (ov or {}).get(room) or ["drainswirl", "outflow", "drainabyss", "penstock", "faucet", "basin"][int(t / 6.5) % 6]
        else: key = F.tv_key(room, t, ov)
        big = (a[1][0] - a[0][0]) > 300
        use.setdefault(key, []).append((round(t, 2), f"{room[0]}{room[1]}", big))
led = []
for key, uses in sorted(use.items(), key=lambda kv: kv[1][0][0]):
    inf = CL.info(key)
    # merge consecutive seconds into spans
    spans = []; ts = sorted(set(round(x[0]) for x in uses))
    for s in ts:
        if spans and s - spans[-1][1] <= 1: spans[-1][1] = s
        else: spans.append([s, s])
    lib = CL.LIB.get(CL.CLIPS.get(key, "")[:8], {})
    led.append(dict(key=key, id=inf["id"], title=inf["title"], year=inf["year"], url=inf["url"], source_page=inf["page"],
                    source_in=round(inf["src_in"], 2), source_out=round(inf["src_out"], 2), resolution=inf["resolution"],
                    tags=lib.get("tags", ["puppets"]), rights=lib.get("rights", "unverified - clear per use"),
                    caricature_checked=lib.get("caricature_checked", "checked here at 1 fps over the whole window (2026-12-10)"),
                    shown_as="inside a dollhouse TV / portrait / window / basement porthole, <=2x (scanlined beyond 1.5x)",
                    where_used_song_s=[f"{a}-{b + 1}" for a, b in spans],
                    seconds_on_screen=round(len(uses) / F.FPS, 1),
                    seconds_full_size=round(sum(1 for x in uses if x[2]) / F.FPS, 1)))
json.dump(dict(film="10 The Unaccountability Machine (1) - FINAL", note="rights unverified for every clip; candidates from movingimagearchive.com clip CDN (library/ + reel search)",
               clips=led), open(os.path.join(F.HERE, "source-ledger.json"), "w"), indent=1)
print(len(led), "clips")
for c in led: print(c["key"], c["seconds_on_screen"], c["seconds_full_size"])
