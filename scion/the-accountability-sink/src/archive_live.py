"""Live shot search on movingimagearchive.com (the API cineosis-lab/search.py uses), merged with the
offline lab results. Rate-limited (2.5 s gap, 429 backoff), resumable via the output file.
usage: python3 -I src/archive_live.py archive/queries.json archive/candidates.json archive/live.json"""
import json, os, sys, time, urllib.request, urllib.error
API = "https://www.movingimagearchive.com/api/search"
UA = {"user-agent": "cineosis-lab (research; contact via github.com/hartswf0/cineosis-lab)", "content-type": "application/json"}
qpath, offp, out = sys.argv[1:4]
Q = json.load(open(qpath)); OFF = json.load(open(offp))
live = json.load(open(out)) if os.path.exists(out) else {}
def search(q):
    tries = 0
    while True:
        try:
            with urllib.request.urlopen(urllib.request.Request(API, data=json.dumps({"query": q}).encode(), headers=UA), timeout=60) as r:
                return json.load(r).get("clips", [])
        except (TimeoutError, urllib.error.URLError) as e:
            if isinstance(e, urllib.error.HTTPError) and e.code != 429: raise
            tries += 1
            if tries > 8: raise
            time.sleep(5 * tries); continue
        except urllib.error.HTTPError as e:
            if e.code == 429 and tries < 8:
                tries += 1; time.sleep(float(e.headers.get("retry-after") or 0) or 5 * tries); continue
            raise
for film, qs in Q.items():
    for q in qs:
        if q['q'] in live: continue
        clips = search(q['q'])[:12]
        live[q['q']] = [{'id': c['id'], 'score': round(c['score'], 4), 'title': c['sourceTitle'], 'year': c.get('sourceYear'),
                         'slug': c['sourceSlug'], 'in': c['startSeconds'], 'out': c['endSeconds'], 'color': c.get('colorMode'),
                         'videoUrl': c['videoUrl'], 'thumbnailUrl': c['thumbnailUrl'], 'via': 'live'} for c in clips]
        json.dump(live, open(out, 'w'), indent=1)
        print(film, f"{live[q['q']][0]['score']:.3f}" if live[q['q']] else '-', q['q'][:55], '|', live[q['q']][0]['title'][:40] if live[q['q']] else '', flush=True)
        time.sleep(2.5)
