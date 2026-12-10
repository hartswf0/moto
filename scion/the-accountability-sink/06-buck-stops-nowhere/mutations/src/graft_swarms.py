"""Copy the grafted IOW prompts verbatim into swarms/<ID>.md (same method as src/gather_swarms.py).
usage (from the slate root): python3 -I 06-buck-stops-nowhere/mutations/src/graft_swarms.py /home/user/in-other-worlds"""
import json, os, sys
I = sys.argv[1]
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
for sid in ['IOW:S026', 'IOW:S048', 'IOW:S013']:
    out = f'swarms/{sid.replace(":", "_")}.md'
    if os.path.exists(out): print('exists', out); continue
    d = iow(sid.split(':')[1])
    text = '\n\n'.join(f'## {k}\n{v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1)}' for k, v in d.items())
    open(out, 'w').write(f'<!-- verbatim SCION prompt {sid}, copied from its home repository by 06-buck-stops-nowhere/mutations/src/graft_swarms.py -->\n\n' + text)
    print(sid, len(text.split()), 'words')
