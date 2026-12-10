"""Copy grafted SCION prompts verbatim into swarms/<NS>_<key>.md (same method as src/gather_swarms.py).
usage: python3 -I 08-camel-through-the-needle/mutations/src/graft_swarms.py IOW:S081 IOW:S047 ...   (run from album root)"""
import json, os, sys, glob
B, I = '/home/user/bolas', '/home/user/in-other-worlds'
P = os.path.join(B, 'paeleo')
html = open(f'{I}/library/scion.html').read()
def iow(sid):
    i = html.find(f'"site_id": "{sid}"'); a = html.rfind('{"id"', 0, i)
    depth, j = 0, a
    while True:
        c = html[j]
        if c == '{': depth += 1
        elif c == '}':
            depth -= 1
            if depth == 0: break
        elif c == '"':
            j += 1
            while html[j] != '"':
                j += 2 if html[j] == '\\' else 1
        j += 1
    return json.loads(html[a:j + 1])
for sid in sys.argv[1:]:
    ns, key = sid.split(':', 1)
    out = f'swarms/{sid.replace(":", "_")}.md'
    if ns == 'PAE':
        text = {f"PAE:{s['id']:03d}": s for s in json.load(open(f'{P}/scion/swarms.json'))}[sid]['prompt']
    elif ns == 'MESA':
        text = {f"MESA:{s['id']}": s for s in json.load(open(f'{P}/mesa-chip/swarms.json'))}[sid]['prompt']
    elif ns == 'ALL':
        text = open(glob.glob(f'{P}/allways/scion/prompts/scion-{int(key):03d}-*.md')[0]).read()
    elif ns == 'OUL': text = open(f'{P}/scion/oulipo/prompts/{key}.md').read()
    elif ns == 'IOW':
        d = iow(key); text = '\n\n'.join(f'## {k}\n{v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1)}' for k, v in d.items())
    body = f'<!-- verbatim SCION prompt {sid}, copied from its home repository by src/gather_swarms.py -->\n\n' + text
    if os.path.exists(out): print(sid, 'already present'); continue
    if '--dry' in os.environ.get('GRAFT', ''): print(body); continue
    open(out, 'w').write(body); print(sid, len(text.split()), 'words ->', out)
