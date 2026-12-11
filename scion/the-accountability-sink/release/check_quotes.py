#!/usr/bin/env python3
"""Audit the release copy (RELEASE.md and release.json) against lyrics.md and RIGHTS.md.

    python3 release/check_quotes.py      # from the project root; exit 0 = pass

Checks
 1. Every string in double quotation marks ("..." or curly) is verbatim in lyrics.md, or is one
    of the allowlisted, attributed published quotes. Matching ignores case, quote style,
    en/em dash style, line breaks (written " / " in the copy), and performance notes in
    lyrics.md ([...] and ad-lib (...)); "..." inside a quote marks an elision, and each piece
    must be verbatim, in order, within one track. Leading/trailing punctuation is ignored.
 2. "Treblo" only in the made-with disclosure (artist is Cool Radio); the thumbnail tagline "You're the dividend" appears nowhere in the copy.
 3. Numbers: album-wide archive counts = RIGHTS.md (1,071 clips / 236 source films); per-film
    counts = rights-pass.json; long-cut runtime 36:44 = LONGCUT.md; chapter timestamps in the
    long-cut description = out/chapters.txt (written by longcut.py); chapters carry no numbers;
    each video's "Track N of" = its album track number.
 4. No line saying he is alive / the funeral is the bit / not a death notice (he died
    1 December 2026); every video, the long cut and the playlist carry the disclaimer.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

ALLOW = [
    # Warren Buffett, published (Berkshire shareholder letters; 2010 Giving Pledge letter; NYT 2006)
    "We delegate almost to the point of abdication",
    "Our favorite holding period is forever",
    "My family and I will give up nothing we need or want",
    "There's class warfare, all right, but it's my class, the rich class, that's making war, and we're winning",
]
# Scripture lines are accepted as they appear in lyrics.md (they are part of the corpus).


def norm(s):
    s = (s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", "'").replace("\u201d", "'")
          .replace('"', "'").replace("\u2013", "\u2014").replace("\u2026", "..."))
    return re.sub(r"\s+", " ", s).strip().lower()


STRIP = " .,;:!?'\u2014-"


def corpus():
    tracks, cur = [], None
    for line in open(os.path.join(ROOT, "lyrics.md"), encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("## "):
            cur = []
            tracks.append(cur)
        elif cur is not None and line.strip():
            cur.append(line)
    out = []
    for t in tracks:
        txt = " ".join(t)
        out += [norm(txt), norm(re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", txt))]
    return out


CORPUS = corpus()
ALLOW_N = [norm(a).strip(STRIP) for a in ALLOW]
# Names, not quotes: song titles (from lyrics.md headings) and the book's term.
NAMES_N = [norm(re.sub(r"^\d+\.\s*|\s*\(\d+:\d+\)$", "", l[3:])).strip(STRIP)
           for l in open(os.path.join(ROOT, "lyrics.md"), encoding="utf-8") if l.startswith("## ")] + ["accountability sink"]


def verbatim(q):
    qn = norm(q.replace(" / ", " "))
    whole = qn.strip(STRIP)
    if whole in ALLOW_N:
        return "allowlist"
    if whole in NAMES_N:
        return "allowlist"
    frags = [f.strip(STRIP) for f in qn.split("...")]
    frags = [f for f in frags if f]
    if not frags:
        return "empty"
    for t in CORPUS:
        i, ok = 0, True
        for f in frags:
            j = t.find(f, i)
            if j < 0:
                ok = False
                break
            i = j + len(f)
        if ok:
            return "lyrics"
    return None


QRE = re.compile(r'"([^"\n]+)"|\u201c([^\u201d\n]+)\u201d')


def quotes_in(text, where, out, errs):
    for ln in text.split("\n"):
        if ln.count('"') % 2:
            errs.append(f"{where}: unbalanced double quotes: {ln[:120]}")
        for m in QRE.finditer(ln):
            out.append((where, m.group(1) or m.group(2)))


def strings(o, path="release.json"):
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from strings(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from strings(v, f"{path}[{i}]")


def main():
    errs, qs = [], []
    md = open(os.path.join(HERE, "RELEASE.md"), encoding="utf-8").read()
    data = json.load(open(os.path.join(HERE, "release.json"), encoding="utf-8"))
    quotes_in(md, "RELEASE.md", qs, errs)
    for where, s in strings(data):
        quotes_in(s, where, qs, errs)

    # 1. quotes
    kinds = {"lyrics": 0, "allowlist": 0}
    uniq = set()
    for where, q in qs:
        k = verbatim(q)
        if k in kinds:
            kinds[k] += 1
            uniq.add(q)
        else:
            errs.append(f"NOT VERBATIM ({where}): \"{q}\"")

    # 2. names / taglines
    alltext = md + "\n" + json.dumps(data, ensure_ascii=False)
    if re.search(r"treblo", alltext.replace("the songs were made with Treblo", ""), re.I):  # only the made-with disclosure may name Treblo
        errs.append("found 'Treblo'")
    if re.search(r"you.re the dividend", alltext, re.I):
        errs.append("found the thumbnail tagline 'You're the dividend' in the copy")

    # 3. numbers
    rights = open(os.path.join(HERE, "RIGHTS.md"), encoding="utf-8").read()
    m = re.search(r"\*\*(\d+) source films, (\d+) ledger clip entries", rights)
    src_n, clip_n = int(m.group(1)), int(m.group(2))
    rp = json.load(open(os.path.join(HERE, "rights-pass.json")))
    lc = data["longcut"]
    if (lc["archive_clips"], lc["archive_source_films"]) != (clip_n, src_n):
        errs.append(f"long-cut archive counts {lc['archive_clips']}/{lc['archive_source_films']} != RIGHTS.md {clip_n}/{src_n}")
    if f"{clip_n:,} shots from {src_n:,} archival films" not in lc["description"]:
        errs.append("long-cut description does not state the RIGHTS.md counts")
    for n in re.findall(r"([\d,]+) (?:archival )?clips from ([\d,]+) source films", alltext):
        c, s = int(n[0].replace(",", "")), int(n[1].replace(",", ""))
        ok = (c, s) == (clip_n, src_n) or any(
            v["archive_clips"] == c and v["archive_source_films"] == s for v in data["videos"])
        if not ok:
            errs.append(f"unsourced count: {n[0]} clips from {n[1]} source films")
    for v in data["videos"]:
        c = sum(rp["summary"]["per_film"][v["folder"]].values())
        s = sum(1 for x in rp["sources"] if v["folder"] in (x.get("films") or {}))
        if (v["archive_clips"], v["archive_source_films"]) != (c, s):
            errs.append(f"{v['folder']}: per-film counts differ from rights-pass.json")
        if f"Pictures: {c} shots from {s} archival films" not in v["description"]:
            errs.append(f"{v['folder']}: credit line does not carry the rights-pass counts")
        tn = int(v["folder"][:2])
        for t in re.findall(r"Track (\d+) of THE ACCOUNTABILITY SINK", v["description"]):
            if int(t) != tn:
                errs.append(f"{v['folder']}: says Track {t}, album track is {tn}")
    for s in data["shorts"]:
        for t in re.findall(r"Track (\d+) of", s["description"]):
            if int(t) != int(s["folder"][:2]):
                errs.append(f"short {s['folder']}: says Track {t}")
    longcut_md = open(os.path.join(HERE, "LONGCUT.md"), encoding="utf-8").read()
    if lc["total"] != "36:44" or "36:44" not in longcut_md:
        errs.append(f"runtime {lc['total']} does not match LONGCUT.md 36:44")
    ref = [l.split(" ", 1)[0] for l in open(os.path.join(HERE, "out", "chapters.txt")).read().splitlines() if l.strip()]
    block = [l for l in lc["description"].splitlines() if re.match(r"^\d\d:\d\d ", l)]
    if [l.split(" ", 1)[0] for l in block] != ref:
        errs.append("long-cut chapter timestamps differ from out/chapters.txt")
    for l in block:
        if re.match(r"\d\d:\d\d \d+\.", l) or "Album card" in l:
            errs.append(f"numbered chapter label: {l}")
    for fig in ["$157 billion", "96 years", "$31,500", "1958"]:
        if fig in alltext and fig.lower() not in " ".join(CORPUS):
            errs.append(f"figure {fig} not in lyrics.md")

    # 4. after his death: no he-is-alive lines; disclaimer everywhere
    for pat in [r"\bis (still )?alive\b", r"funeral is the bit", r"death notice", r"still living"]:
        for where, s in list(strings(data)) + [("RELEASE.md", md)]:
            if re.search(pat, s, re.I):
                errs.append(f"{where}: stale line matching /{pat}/")
    disc = "Warren Buffett died on December 1, 2026, at 96."
    for where, d in [(v["folder"], v["description"]) for v in data["videos"]] + [
            ("longcut", lc["description"]), ("playlist", data["playlist"]["description"])] + [
            ("short " + s["folder"], s["description"]) for s in data["shorts"]]:
        if disc not in d:
            errs.append(f"{where}: missing the disclaimer")

    print(f"quoted strings checked: {len(qs)} ({len(uniq)} distinct): "
          f"{kinds['lyrics']} verbatim in lyrics.md, {kinds['allowlist']} allowlisted (published Buffett quotes, song titles, the book term)")
    print(f"archive counts: {clip_n:,} clips / {src_n:,} source films (RIGHTS.md); runtime {lc['total']}; "
          f"{len(block)} chapters match out/chapters.txt")
    if errs:
        print("FAIL")
        print("\n".join(errs))
        sys.exit(1)
    print("PASS")


if __name__ == "__main__":
    main()
