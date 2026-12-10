"""Offline CLIP search over the cineosis corpus for the wealth/business library.
usage: python wealth_clip.py queries.json out.json  (queries: {tag: [text,...]})"""
import json, sys, numpy as np, torch, open_clip
C = "/home/user/cineosis-lab/lab/cache"
corpus = json.load(open(f"{C}/corpus.json")); ids = json.load(open(f"{C}/emb_ids.json"))
E = np.load(f"{C}/emb.npy"); E /= np.linalg.norm(E, axis=1, keepdims=True) + 1e-9
m, _, _ = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k"); m.eval()
tok = open_clip.get_tokenizer("ViT-B-32")
Q = json.load(open(sys.argv[1])); out = {}
with torch.no_grad():
    for tag, texts in Q.items():
        t = m.encode_text(tok(texts)).float().numpy(); t /= np.linalg.norm(t, axis=1, keepdims=True)
        s = (E @ t.T).max(1); order = np.argsort(-s)[:int(sys.argv[3]) if len(sys.argv) > 3 else 40]
        out[tag] = [dict(corpus[ids[i]], clip=float(s[i])) for i in order]
json.dump(out, open(sys.argv[2], "w"))
print({k: len(v) for k, v in out.items()})
