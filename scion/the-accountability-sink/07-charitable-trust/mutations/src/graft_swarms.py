"""Copy the grafted IOW prompts verbatim into swarms/<NS>_<key>.md (same encoding as src/gather_swarms.py), only if absent.
usage (from album root): python3 -I 07-charitable-trust/mutations/src/graft_swarms.py /home/user/in-other-worlds"""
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
for key in ['S184', 'S126', 'S265']:
    sid = f'IOW:{key}'; out = f'swarms/IOW_{key}.md'
    if os.path.exists(out): print(sid, 'already present'); continue
    d = iow(key); text = '\n\n'.join(f'## {k}\n{v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1)}' for k, v in d.items())
    open(out, 'w').write(f'<!-- verbatim SCION prompt {sid}, copied from its home repository by src/gather_swarms.py -->\n\n' + text)
    print(sid, len(text.split()), 'words')
