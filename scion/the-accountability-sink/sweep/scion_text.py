"""Print the verbatim prompt/spec for ANY Atlas lineage id (443), from its home repo.
usage: python3 sweep/scion_text.py PAE:024 IOW:S047 OUL:le-chant-du-styrene ...
       python3 sweep/scion_text.py --list [family-substring]"""
import json, os, sys, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = '/home/user/bolas/paeleo'; I = '/home/user/in-other-worlds'
CAT = json.load(open(f'{ROOT}/swarms/atlas-catalog.json'))
def text(sid):
    ns, key = sid.split(':', 1)
    if ns == 'PAE':
        d = {f"PAE:{s['id']:03d}": s for s in json.load(open(f'{P}/scion/swarms.json'))}[sid]
        return json.dumps(d, ensure_ascii=False, indent=1)
    if ns == 'MESA':
        d = {f"MESA:{s['id']}": s for s in json.load(open(f'{P}/mesa-chip/swarms.json'))}[sid]
        return json.dumps(d, ensure_ascii=False, indent=1)
    if ns == 'ALL':
        return open(glob.glob(f'{P}/allways/scion/prompts/scion-{int(key):03d}-*.md')[0]).read()
    if ns == 'OUL': return open(f'{P}/scion/oulipo/prompts/{key}.md').read()
    if ns == 'VID': return open(f'{P}/scion/videotext/SCION_{key}.md').read()
    if ns == 'IOW':
        html = open(f'{I}/library/scion.html').read()
        i = html.find(f'"site_id": "{key}"'); a = html.rfind('{"id"', 0, i); depth, j = 0, a
        while True:
            c = html[j]
            if c == '{': depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0: break
            elif c == '"':
                j += 1
                while html[j] != '"': j += 2 if html[j] == '\\' else 1
            j += 1
        return json.dumps(json.loads(html[a:j + 1]), ensure_ascii=False, indent=1)
    return json.dumps([e for e in CAT if e['id'] == sid], indent=1)
if __name__ == '__main__':
    if sys.argv[1] == '--list':
        f = (sys.argv[2:] or [''])[0].lower()
        for e in CAT:
            if f in (e['family'] + e['id']).lower(): print(f"{e['id']:<40} {e['family'][:28]:<28} {e['title'][:80]}")
    else:
        for s in sys.argv[1:]:
            print(f'===== {s}\n{text(s)[:6000]}\n')
