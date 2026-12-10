"""CLIP-rank the Cineosis offline index for each step of the reverse gold-casting tour (look C).
Writes mutations/out/archive_rank.json. usage: python3 -I src/search_archive.py (from mutations/)"""
import json, numpy as np, torch, open_clip, os
C = '/home/user/cineosis-lab/lab/cache'
emb = np.load(f'{C}/emb.npy').astype(np.float32); ids = json.load(open(f'{C}/emb_ids.json'))
corpus = json.load(open(f'{C}/corpus.json'))
emb /= np.linalg.norm(emb, axis=1, keepdims=True) + 1e-9
torch.set_num_threads(1)
m, _, _ = open_clip.create_model_and_transforms('ViT-B-32', pretrained='laion2b_s34b_b79k'); tok = open_clip.get_tokenizer('ViT-B-32')
Q = {'finish': 'a gleaming metal statue of a bull being polished by hand',
     'mold': 'a foundry worker opening a sand casting mold',
     'pour': 'molten metal being poured from a glowing crucible in a foundry',
     'stock': 'close-up of gold rings, earrings and jewelry in a hand'}
out = {}
with torch.no_grad():
    for k, q in Q.items():
        t = m.encode_text(tok([q])).float().numpy()[0]; t /= np.linalg.norm(t)
        s = emb @ t; top = np.argsort(-s)[:12]
        out[k] = {'query': q, 'hits': [{'id': ids[i], 'score': float(s[i]), 'title': corpus.get(ids[i], {}).get('sourceTitle'),
                   'year': corpus.get(ids[i], {}).get('sourceYear'), 'local': os.path.exists(f'/home/user/cineosis-lab/lab/clips/{ids[i]}.mp4')} for i in top]}
        print(k); [print('  %.3f %s %s %s %s' % (h['score'], h['id'][:8], h['local'], h['year'], h['title'])) for h in out[k]['hits']]
json.dump(out, open('out/archive_rank.json', 'w'), indent=1)
