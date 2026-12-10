"""Copy the 40 SCION prompts this slate uses, verbatim, into swarms/<ID>.md, from their home repos.
usage: python3 -I src/gather_swarms.py BOLAS_DIR IOW_DIR"""
import json, os, re, sys, glob
B, I = sys.argv[1], sys.argv[2]
P = os.path.join(B, 'paeleo')
pae = {f"PAE:{s['id']:03d}": s for s in json.load(open(f'{P}/scion/swarms.json'))}
mesa = {f"MESA:{s['id']}": s for s in json.load(open(f'{P}/mesa-chip/swarms.json'))}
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
FILMS = json.load(open('swarms/films.json'))
ids = sorted({x for f in FILMS.values() for x in [f['lead']] + f['support']})
for sid in ids:
    ns, key = sid.split(':', 1)
    if ns == 'PAE': d = pae[sid]; text = d['prompt']
    elif ns == 'MESA': d = mesa[sid]; text = d['prompt']
    elif ns == 'ALL':
        f = glob.glob(f'{P}/allways/scion/prompts/scion-{int(key):03d}-*.md')[0]; text = open(f).read()
    elif ns == 'OUL': text = open(f'{P}/scion/oulipo/prompts/{key}.md').read()
    elif ns == 'VID':
        name = {'TITLE_AFTER_BASS': 'SCION_TITLE_AFTER_BASS.md', 'IDENTITY_AFTER_SCHER': 'SCION_IDENTITY_AFTER_SCHER.md'}[key]
        text = open(f'{P}/scion/videotext/{name}').read()
    elif ns == 'IOW':
        d = iow(key); text = '\n\n'.join(f'## {k}\n{v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, indent=1)}' for k, v in d.items())
    open(f'swarms/{sid.replace(":", "_")}.md', 'w').write(f'<!-- verbatim SCION prompt {sid}, copied from its home repository by src/gather_swarms.py -->\n\n' + text)
    print(sid, len(text.split()), 'words')
