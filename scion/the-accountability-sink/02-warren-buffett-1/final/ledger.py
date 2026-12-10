"""Writes final/source-ledger.json: every archival clip the final uses (id, url, title, year, in/out, resolution,
where used). in/out are seconds in the archive film (library windows) or in the clip file (reel clips)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import final as F
from engine import src_info, LIB

uses = {}
def add(name, ts, te, how, ct=0.0, span=None):
    uses.setdefault(name, []).append(dict(film_t=[round(ts, 3), round(te, 3)], how=how,
                                          clip_t=[round(ct, 2), round(ct + (span if span is not None else te - ts), 2)]))

for s in F.SHOTS:
    k = s["k"]
    if k == "a":
        add(s["src"], s["ts"], s["te"], f"shot ({s['fr']})", s["ct"], (s["te"] - s["ts"]) * s["sp"])
    elif k == "dip":
        add(s["a"][0], s["ts"], s["te"], "diptych left", s["a"][1]); add(s["b"][0], s["ts"], s["te"], "diptych right", s["b"][1])
    elif k == "num":
        add(s["src"], s["ts"], s["te"], "under the sung number", s["ct"])
    elif k == "brands":
        add(s["bgsrc"], s["ts"], s["te"], "brand-parade ground (duotone)", 0.3)
        for j in range(4):
            src, ct = F.BRANDS[(s["i0"] + j) % len(F.BRANDS)]
            add(src, s["ts"], s["te"], "paper float in the brand parade", ct, 2.2)
    elif k == "opener":
        add("rex_arch", s["ts"], s["te"], "inside the opening proscenium", 0.2)
    elif k == "cast" and s["fn"] in ("oracle_back", "camel_parade"):
        add(s["src"], s["ts"], s["te"], f"ground behind the drawn {s['fn']}", s.get("ct", 0.2))
    elif k in ("camelfill", "caravan"):
        add("camelsil", s["ts"], s["te"], "camel silhouettes, bodies filled with the parade", s["ct"])
        for f in F.FILLS: add(f, s["ts"], s["te"], "parade fill inside the camels (ping-pong in the checked window)")
    elif k == "needle":
        add("camelsil", s["ts"], s["te"], "dusk sky sampled for the needle ground; camel shape matte", 12.0, 0)
        add("rex_arch", s["ts"], s["te"], "crowd band under the needle", 0.2)
        for f in F.FILLS: add(f, s["ts"], s["te"], "parade fill inside the camel")
add("camelsil", F.TITHE_A, F.TITHE_B, "camel shape matte (frame at 25.0 s) for the ledger camel", 25.0, 0)

out = []
for name, us in uses.items():
    i = src_info(name)
    e = LIB.get(name)
    rec = dict(key=name, id=i["id"], url=i["url"], source_page=i["page"], title=i["title"], year=i["year"],
               resolution=i["res"])
    if e:
        rec.update(archive_in=e["in"], archive_out=e["out"], tags=e.get("tags"), rights=e.get("rights"),
                   content_check=e.get("caricature_checked") or e.get("content_check") or "library motif sweep (1 fps)",
                   film_check="final strip + full frames viewed by the film-02 agent; no caricature found")
    else:
        rec.update(window_in_clip=[i["off"], round(i["off"] + i["dur"], 2)],
                   rights="Prelinger PD dedication (see ../source-ledger.json, reel repair)",
                   content_check="reel content fix 2026-12-10: windows checked frame by frame; float riders, masks, sculpted figures excluded")
    rec["used"] = us
    out.append(rec)
json.dump(dict(film="02 Warren Buffett (1) - FINAL", count=len(out), note="in/out of library clips are seconds in the archive "
               "film; 'clip_t' is seconds from the start of the usable window. Rights are unverified unless stated; "
               "producer clearance pass still required.", sources=out),
          open(os.path.join(F.HERE, "source-ledger.json"), "w"), indent=1)
print(len(out), "sources")
