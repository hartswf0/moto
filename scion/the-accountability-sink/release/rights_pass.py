#!/usr/bin/env python3
"""Rights clearance pass (evidence gathering) for every archival source used in the 13 films.

    python3 -I rights_pass.py        -> release/rights-pass.json + release/RIGHTS.md

For every clip in each film's final/source-ledger.json it resolves the source page and records
what the archive itself states about the source film:
  * movingimagearchive.com source pages: the "Provenance and rights" block
    (Rights, Collection, Original producer, Original link -> Internet Archive item);
  * archive.org items: the item metadata (licenseurl, rights, collection).
Entries without a source page are matched by title to a resolved page from another ledger.

This is evidence, not a legal opinion. A source counts as CLEARED-ON-RECORD only when the
archive states public domain / a PD dedication (Prelinger Archives etc.). Everything else is
listed under NEEDS DECISION with the reason. Ledgers are not modified.
"""
import collections, concurrent.futures as cf, html, json, os, re, subprocess, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FOLDERS = ["01-oracle-of-omaha", "02-warren-buffett-1", "03-annual-report", "04-oracles-moat",
           "05-unaccountability-machine", "06-buck-stops-nowhere", "07-charitable-trust",
           "08-camel-through-the-needle", "09-golden-calf", "10-unaccountability-machine-1",
           "11-empty-plate", "12-warren-buffett", "13-eulogy"]
CACHE = os.path.join(HERE, "out", "rights-cache")
os.makedirs(CACHE, exist_ok=True)


def fetch(url):
    key = re.sub(r"[^A-Za-z0-9]+", "_", url)[-180:]
    p = os.path.join(CACHE, key)
    if os.path.exists(p) and os.path.getsize(p) > 200:
        return open(p, encoding="utf8", errors="replace").read()
    r = subprocess.run(["curl", "-sL", "-m", "40", "--retry", "2", url], capture_output=True)
    t = r.stdout.decode("utf8", "replace")
    if r.returncode == 0 and len(t) > 200:
        open(p, "w", encoding="utf8").write(t)
    return t


def clips():
    out = []
    def walk(x, folder):
        if isinstance(x, dict):
            if (x.get("title") or x.get("source_title")) and ("url" in x or "id" in x):
                out.append(dict(folder=folder, title=(x.get("title") or x.get("source_title")).strip(),
                                page=x.get("page") or x.get("source_page"),
                                ledger_rights=x.get("rights") or x.get("rights_status")))
            for v in x.values():
                walk(v, folder)
        elif isinstance(x, list):
            for v in x:
                walk(v, folder)
    for f in FOLDERS:
        walk(json.load(open(os.path.join(ROOT, f, "final", "source-ledger.json"))), f)
    return out


def parse_mia(url):
    t = fetch(url)
    a = re.findall(r'href="(https?://archive\.org/details/[^"]+)"', t)
    t2 = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t2)))
    blk = txt.split("Provenance and rights", 1)[1] if "Provenance and rights" in txt else ""
    def field(name, nxt):
        m = re.search(re.escape(name) + r" (.*?) (?:" + "|".join(map(re.escape, nxt)) + r")", blk + " About")
        return m.group(1).strip() if m else None
    names = ["Original producer", "Collection", "Original title", "Date", "Original link", "Rights", "About"]
    rec = {n: field(n, [x for x in names if x != n]) for n in ["Original producer", "Collection", "Original title", "Date", "Rights"]}
    rec["ia"] = a[0] if a else None
    rec["ok"] = bool(blk)
    return rec


def parse_ia(url):
    ident = urllib.parse.urlparse(url).path.split("/details/", 1)[-1].split("/")[0]
    try:
        m = json.loads(fetch("https://archive.org/metadata/" + ident)).get("metadata", {})
    except Exception:
        m = {}
    col = m.get("collection")
    return {"Rights": m.get("rights") or m.get("licenseurl"), "licenseurl": m.get("licenseurl"),
            "Collection": ", ".join(col) if isinstance(col, list) else col, "ia": url, "ok": bool(m)}


def verdict(rec):
    r = " ".join(str(rec.get(k) or "") for k in ("Rights", "licenseurl")).lower()
    c = str(rec.get("Collection") or "").lower()
    if not rec.get("ok"):
        return "NEEDS DECISION", "source page could not be read"
    lic = str(rec.get("ia_licenseurl") or "").lower()
    if "creativecommons.org/licenses/by" in lic:
        return "NEEDS DECISION", "Internet Archive item carries a CC licence (" + lic + "): credit/share-alike terms apply, not PD"
    if "public_domain" in r or "public domain" in r or "publicdomain" in r or "pd" == r.strip():
        return "CLEARED-ON-RECORD", "archive states public domain"
    if "prelinger" in c and not r.strip():
        return "CLEARED-ON-RECORD", "Prelinger Archives collection (PD dedication); no rights field"
    if "creativecommons.org/licenses" in r:
        return "NEEDS DECISION", "Creative Commons licence: check terms (attribution / NC / ND) — " + r.strip()
    return "NEEDS DECISION", "archive states: " + (r.strip() or "no rights statement")


def main():
    cl = clips()
    pages = sorted({c["page"] for c in cl if c["page"]})
    with cf.ThreadPoolExecutor(6) as ex:
        res = dict(zip(pages, ex.map(lambda u: parse_ia(u) if "archive.org/details" in u else parse_mia(u), pages)))
        # cross-check: the Internet Archive item behind each MIA page (licence field wins over the MIA summary)
        mia = [u for u in pages if res[u].get("ia") and "archive.org/details" not in u]
        for u, ia in zip(mia, ex.map(lambda u: parse_ia(res[u]["ia"]), mia)):
            res[u]["ia_licenseurl"] = ia.get("licenseurl")
            res[u]["ia_rights"] = ia.get("Rights") if ia.get("Rights") != ia.get("licenseurl") else None
            res[u]["ia_ok"] = ia.get("ok")
    by_title = {}
    for c in cl:
        if c["page"] and res[c["page"]].get("ok"):
            by_title.setdefault(c["title"].lower(), c["page"])
    sources = collections.OrderedDict()
    for c in cl:
        page = c["page"] or by_title.get(c["title"].lower())
        key = page or ("title:" + c["title"])
        s = sources.setdefault(key, dict(title=c["title"], page=page, films=collections.Counter(),
                                         matched_by_title=not c["page"] and bool(page),
                                         ledger_rights=set()))
        s["films"][c["folder"]] += 1
        if c["ledger_rights"]:
            s["ledger_rights"].add(str(c["ledger_rights"])[:120])
    out = []
    for k, s in sources.items():
        rec = res.get(s["page"], {"ok": False}) if s["page"] else {"ok": False}
        v, why = verdict(rec) if s["page"] else ("NEEDS DECISION", "no source page in the ledger and no title match")
        out.append(dict(title=s["title"], page=s["page"], ia=rec.get("ia"), rights=rec.get("Rights"),
                        collection=rec.get("Collection"), producer=rec.get("Original producer"),
                        date=rec.get("Date"), ia_licenseurl=rec.get("ia_licenseurl"), ia_rights=rec.get("ia_rights"), matched_by_title=s["matched_by_title"],
                        clips=sum(s["films"].values()), films=dict(s["films"]),
                        ledger_rights=sorted(s["ledger_rights"]), status=v, why=why))
    out.sort(key=lambda x: (x["status"] != "NEEDS DECISION", -x["clips"]))
    n = collections.Counter(o["status"] for o in out)
    nc = collections.Counter()
    for o in out:
        nc[o["status"]] += o["clips"]
    per_film = {f: collections.Counter() for f in FOLDERS}
    for o in out:
        for f, k in o["films"].items():
            per_film[f][o["status"]] += k
    summary = dict(sources=len(out), clips=sum(o["clips"] for o in out), by_status_sources=dict(n),
                   by_status_clips=dict(nc), per_film={f: dict(c) for f, c in per_film.items()})
    json.dump(dict(summary=summary, sources=out), open(os.path.join(HERE, "rights-pass.json"), "w"),
              indent=1, ensure_ascii=False)
    md = ["# Rights clearance pass — THE ACCOUNTABILITY SINK", "",
          "Generated by `rights_pass.py` from every film's `final/source-ledger.json` plus what each source's archive page states "
          "(movingimagearchive.com *Provenance and rights* block; archive.org item metadata). Machine-readable: `rights-pass.json`. "
          "This is evidence for a human sign-off, not a legal opinion. The ledgers themselves are unchanged.", "",
          f"**{summary['sources']} source films, {summary['clips']} ledger clip entries.** "
          + ", ".join(f"{k}: {v} sources / {nc[k]} clips" for k, v in n.items()), "",
          "| film | cleared-on-record clips | needs-decision clips |", "|---|---|---|"]
    for f in FOLDERS:
        md.append(f"| {f} | {per_film[f]['CLEARED-ON-RECORD']} | {per_film[f]['NEEDS DECISION']} |")
    md += ["", "## Needs decision (sign off, replace, or cut before publishing)", "",
           "| source | clips (films) | archive says | why |", "|---|---|---|---|"]
    for o in out:
        if o["status"] == "NEEDS DECISION":
            films = ", ".join(f"{f[:2]}×{k}" for f, k in o["films"].items())
            md.append(f"| {o['title']} | {o['clips']} ({films}) | {o['rights'] or '—'} / {o['collection'] or '—'} | {o['why']} |")
    md += ["", "## Cleared on record (archive states public domain)", "",
           "| source | clips (films) | rights / collection | Internet Archive item |", "|---|---|---|---|"]
    for o in out:
        if o["status"] == "CLEARED-ON-RECORD":
            films = ", ".join(f"{f[:2]}×{k}" for f, k in o["films"].items())
            md.append(f"| {o['title']} | {o['clips']} ({films}) | {o['rights'] or '—'} / {o['collection'] or '—'} | {o['ia'] or '—'} |")
    open(os.path.join(HERE, "RIGHTS.md"), "w").write("\n".join(md) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
