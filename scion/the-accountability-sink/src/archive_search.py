"""Search the Cineosis Lab archive (movingimagearchive.com shots) offline, for every film of the slate.

Uses the lab's own index: cineosis-lab/lab/cache/corpus.json (15,149 shots) and cache/emb.npy
(CLIP ViT-B-32 laion2b_s34b_b79k thumbnail vectors, written by lab/analyze.py). Text queries are embedded with the
same model, so scores are comparable to the lab's own search. No network needed except the one-time
model weights.

usage: python3 -I src/archive_search.py CINEOSIS_LAB_DIR archive/queries.json archive/candidates.json
"""
import json, os, sys, numpy as np, torch, open_clip

lab, qpath, out = sys.argv[1:4]
C = json.load(open(os.path.join(lab, 'lab/cache/corpus.json')))
E = np.load(os.path.join(lab, 'lab/cache/emb.npy')).astype(np.float32)
ids = json.load(open(os.path.join(lab, 'lab/cache/emb_ids.json')))
E /= np.linalg.norm(E, axis=1, keepdims=True)
local = {f[:-4] for f in os.listdir(os.path.join(lab, 'lab/clips')) if f.endswith('.mp4')}
m, _, _ = open_clip.create_model_and_transforms('ViT-B-32', pretrained='laion2b_s34b_b79k'); m.eval()   # the model lab/analyze.py built emb.npy with
tok = open_clip.get_tokenizer('ViT-B-32')
Q = json.load(open(qpath))
res = {}
for film, qs in Q.items():
    with torch.no_grad():
        T = m.encode_text(tok([q['q'] for q in qs])).float().numpy()
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    S = T @ E.T
    res[film] = []
    for q, s in zip(qs, S):
        top, seen = [], set()
        for k in np.argsort(-s):
            c = C[ids[k]]
            key = (c['sourceSlug'], round(c['startSeconds']))
            if key in seen:
                continue
            seen.add(key)
            top.append({'id': ids[k], 'score': round(float(s[k]), 4), 'title': c['sourceTitle'], 'year': c.get('sourceYear'),
                        'slug': c['sourceSlug'], 'in': c['startSeconds'], 'out': c['endSeconds'], 'color': c.get('colorMode'),
                        'local_clip': ids[k] in local, 'videoUrl': c['videoUrl'], 'thumbnailUrl': c['thumbnailUrl']})
            if len(top) == q.get('k', 8):
                break
        res[film].append({'q': q['q'], 'use': q['use'], 'hits': top})
        print(film, f"{top[0]['score']:.3f}", q['q'][:60], '|', top[0]['title'][:40], top[0]['year'], 'LOCAL' if top[0]['local_clip'] else '', flush=True)
json.dump(res, open(out, 'w'), indent=1)
