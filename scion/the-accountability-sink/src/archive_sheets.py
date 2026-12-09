"""Merge offline (lab index) and live hits into archive/shortlist.json and draw one contact sheet per film.
usage: python3 -I src/archive_sheets.py CINEOSIS_LAB_DIR"""
import json, os, sys, io, urllib.request
from PIL import Image, ImageDraw, ImageFont
lab = sys.argv[1]; T = os.path.join(lab, 'lab/thumbs')
Q = json.load(open('archive/queries.json')); OFF = json.load(open('archive/candidates.json')); LIVE = json.load(open('archive/live.json'))
os.makedirs('archive/sheets', exist_ok=True); cache = '/tmp/claude-0/s/643520473045/scratchpad/thumbs'; os.makedirs(cache, exist_ok=True)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
def thumb(h):
    p = os.path.join(T, h['id'] + '.jpg')
    if os.path.exists(p): return Image.open(p).convert('RGB')
    c = os.path.join(cache, h['id'] + '.jpg')
    if not os.path.exists(c):
        try: open(c, 'wb').write(urllib.request.urlopen(urllib.request.Request(h['thumbnailUrl'], headers={'user-agent': 'cineosis-lab'}), timeout=30).read())
        except Exception: return None
    return Image.open(c).convert('RGB')
short = {}
for film, qs in Q.items():
    short[film] = []
    for q, off in zip(qs, OFF[film]):
        seen, hits = set(), []
        for h in LIVE.get(q['q'], [])[:5] + [dict(x, via='lab-index') for x in off['hits'][:5]]:
            key = (h['slug'], round(h['in']))
            if key in seen: continue
            seen.add(key); hits.append(h)
        short[film].append({'q': q['q'], 'use': q['use'], 'hits': hits[:6]})
    rows = short[film]
    S = Image.new('RGB', (6 * 210 + 250, len(rows) * 140 + 30), (14, 13, 12)); d = ImageDraw.Draw(S)
    d.text((8, 8), f'THE ACCOUNTABILITY SINK · film {film} · archive shortlist (candidates; rights unchecked)', font=F, fill=(208, 173, 98))
    for r, row in enumerate(rows):
        y = 30 + r * 140
        for k, line in enumerate([row['q'][i:i + 30] for i in range(0, len(row['q']), 30)][:4] + ['→ ' + row['use'][:28]]):
            d.text((8, y + 4 + k * 16), line, font=F, fill=(230, 222, 200) if k < 4 else (90, 173, 169))
        for c, h in enumerate(row['hits']):
            im = thumb(h); x = 250 + c * 210
            if im: S.paste(im.resize((200, 112)), (x, y))
            d.text((x, y + 114), f"{h['score']:.2f} {h['title'][:24]}", font=F, fill=(220, 220, 220))
            d.text((x, y + 126), f"{h.get('year') or 'n.d.'} · {h['in']:.0f}s · {h['via']}", font=F, fill=(150, 150, 150))
    S.save(f'archive/sheets/{film}.jpg', quality=82)
    print(film, len(rows))
json.dump(short, open('archive/shortlist.json', 'w'), indent=1)
