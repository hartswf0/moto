"""Render the project's Markdown to HTML beside each file, for GitHub Pages (main branch, .nojekyll).
Relative .md links that point at a rendered file become .html; folder links and
branch links go to github.com/.../tree/main; everything else stays a relative file link (served raw by Pages)."""
import glob, html, os, re
import markdown
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
TREE = "https://github.com/hartswf0/moto/tree/main/scion/the-accountability-sink/"
SRC = (["lyrics.md", "BIBLE.md", "FINAL-BRIEF.md", "SWARM-BRIEF.md", "ARCHIVE-LEDGER.md", "cast/CAST.md",
        "library/LIBRARY.md"] + sorted(glob.glob("process/*.md", root_dir=ROOT)) +
       sorted(glob.glob("process/scion-prompts/*.md", root_dir=ROOT)) + sorted(glob.glob("*/final/FINAL.md", root_dir=ROOT)) +
       ["release/RIGHTS.md", "release/RELEASE.md", "release/LONGCUT.md"])
SRC = [s for s in SRC if os.path.exists(os.path.join(ROOT, s))]
RSET = set(SRC)
CSS = """:root{color-scheme:light dark;--bg:light-dark(#f4efe6,#141110);--ink:light-dark(#17130f,#efe8dc);--line:light-dark(#d9d0c2,#3a332d);--or:#d9631e}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Archivo,system-ui,sans-serif}
header{background:#d9631e;color:#120f0d;padding:14px max(5vw,16px);font-weight:800}header a{color:inherit;margin-right:18px}
main{max-width:980px;margin:0 auto;padding:28px max(4vw,16px) 80px}a{color:inherit;text-decoration-color:var(--or);text-underline-offset:3px}
h1,h2,h3{font-family:"Archivo Black",Archivo,sans-serif;font-weight:400;line-height:1.1}h1{font-size:clamp(28px,4vw,44px)}
table{border-collapse:collapse;display:block;overflow-x:auto;font-size:14px}td,th{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}
pre{overflow-x:auto;background:light-dark(#fffaf2,#1d1916);border:1px solid var(--line);padding:14px;border-radius:8px;font-size:13px}
code{overflow-wrap:anywhere;font-size:.9em}img{max-width:100%;height:auto}blockquote{border-left:4px solid var(--or);margin:0;padding-left:14px}"""

def fix(href, src):
    if re.match(r"^(https?:|mailto:|#)", href):
        return href.replace("/blob/ccr-0144d672-iu1vok/", "/blob/main/").replace("/tree/ccr-0144d672-iu1vok/", "/tree/main/")
    path, _, frag = href.partition("#")
    tgt = os.path.normpath(os.path.join(os.path.dirname(src), path))
    if tgt in RSET:
        rel = os.path.relpath(tgt[:-3] + ".html", os.path.dirname(src) or ".")
        return rel + ("#" + frag if frag else "")
    if path.endswith("/") or os.path.isdir(os.path.join(ROOT, tgt)):
        return TREE + tgt.rstrip("/")
    return href

def render(src):
    txt = open(os.path.join(ROOT, src), encoding="utf-8").read()
    body = markdown.markdown(txt, extensions=["tables", "fenced_code", "toc", "sane_lists"])
    body = re.sub(r'href="([^"]+)"', lambda m: 'href="%s"' % html.escape(fix(html.unescape(m.group(1)), src), quote=True), body)
    m = re.search(r"^#\s+(.+)$", txt, re.M)
    title = re.sub(r"[*_`]", "", m.group(1)).strip() if m else os.path.basename(src)
    up = os.path.relpath("site/index.html", os.path.dirname(src) or ".")
    out = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} · The Accountability Sink</title>
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Archivo:wght@400;600;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><header><a href="{up}">The Accountability Sink: how it was made</a><a href="{TREE + src}">source file</a></header>
<main>{body}</main></body></html>"""
    dst = os.path.join(ROOT, src[:-3] + ".html")
    open(dst, "w", encoding="utf-8").write(out)
    return dst

if __name__ == "__main__":
    for s in SRC:
        render(s)
    print("rendered", len(SRC))
