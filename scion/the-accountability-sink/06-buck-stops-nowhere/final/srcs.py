"""Source resolver for 06 FINAL: id8 -> local clip file + ledger metadata (read-only use of shared folders)."""
import os, json, glob, subprocess, functools

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
ROOT = os.path.dirname(FILM)
LIB = os.path.join(ROOT, 'library')

@functools.lru_cache(1)
def _lib():
    return {x['id'][:8]: x for x in json.load(open(os.path.join(LIB, 'library.json')))['clips']}

@functools.lru_cache(1)
def _reel_ledger():
    p = os.path.join(FILM, 'reel', 'source-ledger.json')
    if not os.path.exists(p): return {}
    j = json.load(open(p)); rows = j['clips'] + j.get('removed_in_repair', []) if isinstance(j, dict) else j
    return {r['id'][:8]: r for r in rows if isinstance(r, dict) and 'id' in r}

def _meta_json(p):
    return json.load(open(p)) if os.path.exists(p) else {}

@functools.lru_cache(None)
def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=width,height:format=duration', '-of', 'json', p], capture_output=True, text=True)
    j = json.loads(r.stdout)
    return int(j['streams'][0]['width']), int(j['streams'][0]['height']), float(j['format']['duration'])

@functools.lru_cache(None)
def resolve(k):
    """returns dict(path, id, title, year, url, page, rel_in, rel_out, res, lib)"""
    L = _lib()
    if k in L:
        x = L[k]
        cands = [os.path.join(LIB, 'out', 'clips', x['id'] + '.mp4')] + glob.glob(os.path.join(LIB, 'out', 'motif', 'clips', k + '*.mp4'))
        p = next(c for c in cands if os.path.exists(c))
        return dict(path=p, id=x['id'], title=x['title'], year=x.get('year'), url=x['source_url'], page=x.get('source_page'),
                    rel_in=x['in'] - x['clip_in'], rel_out=x['out'] - x['clip_in'], res=x['resolution'], lib=True,
                    archive_in=x['clip_in'], tags=x.get('tags', []), caricature_checked=x.get('caricature_checked') or x.get('content_check'))
    for d, mp in [(os.path.join(HERE, 'out', 'clips'), 'meta.json'), (os.path.join(FILM, 'reel', 'out', 'clips'), 'meta.json')]:
        p = os.path.join(d, k + '.mp4')
        if os.path.exists(p):
            m = _meta_json(os.path.join(d, mp)).get(k, {})
            w, h, dur = probe(p)
            return dict(path=p, id=m.get('id', k), title=m.get('title') or m.get('sourceTitle'), year=m.get('year') or m.get('sourceYear'),
                        url=m.get('url') or m.get('videoUrl'), page=m.get('page') or ('https://www.movingimagearchive.com/sources/' + str(m.get('sourceSlug'))),
                        rel_in=0.0, rel_out=dur, res=f'{w}x{h}', lib=False, archive_in=m.get('start') or m.get('startSeconds'))
    p = os.path.join(FILM, 'out', 'clips', k + '.mp4')
    if os.path.exists(p):
        urls = dict(l.split() for l in open(os.path.join(FILM, 'out', 'urls.txt')) if l.strip())
        url = next((u for i, u in urls.items() if i.startswith(k)), None)
        r = _reel_ledger().get(k, {})
        w, h, dur = probe(p)
        return dict(path=p, id=k, title=r.get('title'), year=r.get('year'), url=url, page=r.get('archive_page'),
                    rel_in=0.0, rel_out=dur, res=f'{w}x{h}', lib=False, archive_in=None)
    raise KeyError(k)
