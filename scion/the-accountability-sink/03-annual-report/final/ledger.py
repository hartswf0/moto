"""Rebuild source-ledger.json from out/edl.json (Repair pass). Source offsets for clips already in the
ledger are taken from the ledger's own (source time - clip time) pairs; new library clips use library.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
old = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'source-ledger.json')))
old_edl = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None
edl = json.load(open(os.path.join(HERE, 'out', 'edl.json')))
LIB = {c['id'][:8]: c for c in json.load(open(os.path.join(ROOT, 'library', 'library.json')))['clips']}
KEYS = {'pour': '98bec736', 'sand': 'db4f1c89', 'slap': '1702537b', 'spring': '92378b16', 'lathe': 'eadc1a8a',
        'press': 'e45bdf96', 'liners': 'd74bbb01', 'rod': 'e2da5e75', 'cast': '98bec736', 'stream': '55312ab2'}
byid = {c['id'][:8]: c for c in old['clips']}
off = {}
if old_edl:   # offset = source time - clip time, from the previous ledger + edl
    names = {e['name']: e for e in old_edl}
    for c in old['clips']:
        for w, io in zip(c['where_used'], c.get('used_in_out', [])):
            e = names.get(w['shot'])
            if e and e.get('clip_in') is not None:
                off.setdefault(c['id'][:8], round(io[0] - e['clip_in'], 3))
clips = {}
plate = byid['0f4dd907']; plate = dict(plate, where_used=[])
for e in edl:
    src = e['src']
    if e['kind'] in ('night', 'tenant'):
        plate['where_used'].append(dict(t_in=e['t_in'], t_out=e['t_out'], shot=e['name']))
    if not src:
        continue
    id8 = KEYS.get(src, src)
    if id8 not in byid and id8 in LIB:
        L = LIB[id8]
        byid[id8] = dict(id=L['id'], title=L['title'], year=L['year'], url=L['source_url'], page=L.get('source_page'),
                         resolution=L['resolution'], library_window=[round(L['in'], 2), round(L['out'], 2)],
                         rights='unverified - public-domain-leaning archive; clear per use',
                         caricature_checked=L.get('caricature_checked'))
        off[id8] = round(L['in'], 3)
    if id8 not in off and id8 in LIB:
        off[id8] = round(LIB[id8]['in'], 3)
    base = byid[id8]
    c = clips.setdefault(id8, dict({k: v for k, v in base.items() if k not in ('where_used', 'used_in_out')}, where_used=[], used_in_out=[]))
    a = round(off[id8] + e['clip_in'], 2)
    c['used_in_out'].append([a, round(a + e['t_out'] - e['t_in'], 2)])
    c['where_used'].append(dict(t_in=e['t_in'], t_out=e['t_out'], shot=e['name']))
out = dict(old, clips=list(clips.values()) + [plate])
out['note'] = old['note'] + ' Repair pass: rebuilt from out/edl.json by ledger.py (72f206a1 and c7589243 added; 5b5fe38d and the T2 press tenant dropped).'
json.dump(out, open(os.path.join(HERE, 'source-ledger.json'), 'w'), indent=1)
print(len(out['clips']), 'items')
