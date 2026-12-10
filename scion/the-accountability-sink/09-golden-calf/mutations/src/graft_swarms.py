"""Copy grafted SCION prompts verbatim into swarms/<NS>_<key>.md (same method as src/gather_swarms.py).
usage (from the-accountability-sink/): python3 -I 09-golden-calf/mutations/src/graft_swarms.py IOW:S083 IOW:S081 OUL:le-chant-du-styrene"""
import json, os, sys
P = '/home/user/bolas/paeleo'; I = '/home/user/in-other-worlds'
html = None
def iow(sid):
    global html
    html = html or open(f'{I}/library/scion.html').read()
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
    if os.path.exists(out): print(sid, 'already present'); continue
    if ns == 'IOW':
        d = iow(key); text = '\n\n'.join(f'## {k}\n{v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1)}' for k, v in d.items())
    elif ns == 'OUL': text = open(f'{P}/scion/oulipo/prompts/{key}.md').read()
    elif ns == 'PAE': text = {f"PAE:{s['id']:03d}": s for s in json.load(open(f'{P}/scion/swarms.json'))}[sid]['prompt']
    elif ns == 'MESA': text = {f"MESA:{s['id']}": s for s in json.load(open(f'{P}/mesa-chip/swarms.json'))}[sid]['prompt']
    else: raise SystemExit('unsupported ' + sid)
    open(out, 'w').write(f'<!-- verbatim SCION prompt {sid}, copied from its home repository by 09-golden-calf/mutations/src/graft_swarms.py -->\n\n' + text)
    print(sid, len(text.split()), 'words ->', out)
