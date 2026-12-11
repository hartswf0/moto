"""Builds site/index.html (the making-of page) from release.json, build_release and process/."""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "release"))
import build_release as B  # noqa
GH = "../"  # GitHub Pages, relative to site/
TREE = "https://github.com/hartswf0/moto/tree/main/scion/the-accountability-sink/"
E = html.escape
rel = json.load(open(os.path.join(ROOT, "release", "release.json")))
LEAD = {
 "01-oracle-of-omaha": ("PAE:003", ["ALL:068", "IOW:S184"]),
 "02-warren-buffett-1": ("MESA:M3", ["VID:TITLE_AFTER_BASS", "ALL:087"]),
 "03-annual-report": ("OUL:un-homme-qui-dort", ["ALL:092", "ALL:090"]),
 "04-oracles-moat": ("MESA:M1", ["PAE:002", "PAE:005"]),
 "05-unaccountability-machine": ("IOW:S111", ["IOW:S235", "IOW:S080"]),
 "06-buck-stops-nowhere": ("ALL:086", ["OUL:cercle-vicieux", "PAE:048"]),
 "07-charitable-trust": ("ALL:067", ["OUL:exercices-de-style", "PAE:024"]),
 "08-camel-through-the-needle": ("PAE:008", ["OUL:anemic-cinema", "PAE:006"]),
 "09-golden-calf": ("MESA:M2", ["IOW:S020", "MESA:M4"]),
 "10-unaccountability-machine-1": ("PAE:114", ["IOW:S093", "PAE:001"]),
 "11-empty-plate": ("ALL:084", ["IOW:S215", "ALL:061"]),
 "12-warren-buffett": ("ALL:070", ["VID:IDENTITY_AFTER_SCHER", "ALL:071"]),
 "13-eulogy": ("ALL:088", ["ALL:085", "IOW:S124"]),
}
CRIT = {"01": "271 s of 285", "02": "48 s", "03": "31 s of 34", "04": "never", "05": "never", "06": "never",
        "07": "14 s", "08": "177 s", "09": "66 s", "10": "120 s", "11": "never", "12": "36 s", "13": "29.5 s"}
FIX = {"01": "the house-glyph field must read as little houses", "02": "the needle must be a real needle, and escalate",
       "03": "the Oracle must be actually sinister: real low angle", "04": "the moat flood has to happen on “defensible economic moat”",
       "05": "Oracle sinister, not cuddly: from below, hard cyan underlight", "06": "mirrored ticker text in the lenses reads backwards",
       "07": "preset fatigue: break the tilted-print and burn loop", "08": "Act VI deflates at the song’s loudest moment",
       "09": "all seven Oracle shots use the same grinning preset", "10": "money shots play too small to be money shots",
       "11": "Oracle busts are frontal, eye-level, friendly", "12": "the defining passage must land: largest slabs on the wall",
       "13": "Act I sags at 29.5 s: split the shadow holds"}

def lin(i):
    f = i.replace(":", "_") + ".md"
    fh = f[:-3] + ".html"
    p = os.path.join(ROOT, "process", "scion-prompts", f)
    name = open(p, encoding="utf-8").readline().split("·", 1)[1].strip() if os.path.exists(p) else i
    return f'<a href="{GH}process/scion-prompts/{fh}"><b>{E(i)}</b> {E(name)}</a>'

V = {v["folder"]: v for v in B.V}
cards = []
for r in rel["videos"]:
    f = r["folder"]; n = f[:2]; v = V[f]
    hook = B.HOOK[f] or []
    lead, sup = LEAD[f]
    hk = "<br>".join(E(h) for h in hook) if hook else "<i>Instrumental. No words.</i>"
    cards.append(f'''<article class="film" id="t{n}">
<img src="img/{f}.jpg" alt="Thumbnail for {E(r['song_title'])}" loading="lazy" width="640" height="360">
<div class="fb"><p class="meta">Track {int(n)} · {E(r['song_title'])} · at {r['longcut_start']} in the long cut</p>
<blockquote>{hk}</blockquote>
<p>{E(v['screen'])}</p>
<dl><dt>Lead lineage</dt><dd>{lin(lead)}</dd><dt>Support</dt><dd>{' · '.join(lin(s) for s in sup)}</dd>
<dt>Critic lost interest at</dt><dd>{CRIT[n]}. First fix: {E(FIX[n])}</dd>
<dt>Archive</dt><dd>{r['archive_clips']} shots from {r['archive_source_films']} films</dd></dl>
<p class="lk"><a href="{GH}{f}/final/FINAL.html">Build notes</a> · <a href="{GH}{f}/final/WATCH.json">Critic verdict</a> · <a href="{TREE}{f}/final/final.py">Code</a></p></div></article>''')

desc = rel["longcut"]["description"]
tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
out = tpl.replace("{{FILMS}}", "\n".join(cards)).replace("{{DESC}}", E(desc)).replace("{{GH}}", GH).replace("{{TREE}}", TREE)
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(out)
print("ok", len(out))
