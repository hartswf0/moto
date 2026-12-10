"""Gather MOTIF candidates: movingimagearchive.com /api/search + offline CLIP index. Writes library/out/cands.json"""
import json, os, time, urllib.request, sys
import numpy as np
LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{LIB}/out/motif"; os.makedirs(OUT, exist_ok=True)
CACHE = "/home/user/cineosis-lab/lab/cache"
Q = {
 "FROG": ["frog", "frog jumping", "frog in water", "frog in a pot", "toad", "tadpoles", "frog cartoon",
          "frog dissection biology class", "bullfrog croaking", "frog on lily pad", "pot boiling on stove", "water boiling bubbles"],
 "SINK": ["kitchen sink", "water swirling down drain", "drain", "faucet running water", "plumbing pipes", "plumber",
          "sewer pipe", "septic tank", "flood water rising in house", "flooded street", "water tower", "dam spillway",
          "water pouring from pipe", "bathtub draining", "storm drain", "water main", "sewage treatment"],
 "WORKERS": ["assembly line factory workers", "hands at work", "time clock punching card", "factory whistle shift change",
             "coal miners", "railroad section crew", "typing pool secretaries", "switchboard operators",
             "workers leaving factory gate", "steel mill workers", "textile mill", "conveyor belt", "women factory workers",
             "workers lunch pail", "punch clock"],
 "LITTLE HOUSE": ["small house", "mobile home trailer park", "foreclosure eviction", "suburban houses tract homes",
                  "little house on street", "house for sale sign", "levittown", "shack", "family in front of home", "moving house furniture on sidewalk"],
 "CLOCKS": ["clock face ticking", "clock tower", "wall clock office", "alarm clock", "pendulum clock", "stopwatch", "clock hands spinning"],
 "EMPTY CHAIRS": ["empty chair", "empty office desk chair", "empty auditorium seats", "empty boardroom", "rocking chair", "empty throne"],
 "CAMELS": ["camel", "camel caravan desert", "camels walking", "camel cigarettes"],
 "COINS": ["coins", "pennies", "coin falling", "minting coins", "piggy bank", "counting change", "coin slot vending machine", "pile of coins"],
}
def api(q):
    cp = f"{OUT}/api-cache.json"; c = json.load(open(cp)) if os.path.exists(cp) else {}
    if q in c: return c[q]
    for k in range(4):
        try:
            req = urllib.request.Request("https://www.movingimagearchive.com/api/search",
                data=json.dumps({"query": q}).encode(), headers={"Content-Type": "application/json", "User-Agent": "scion-sweep"})
            r = json.load(urllib.request.urlopen(req, timeout=60)); break
        except Exception as e:
            print("retry", q, e); time.sleep(3 * (k + 1)); r = {}
    c[q] = r.get("clips") or r.get("results") or []
    json.dump(c, open(cp, "w")); time.sleep(1.5); return c[q]

def clip_index(queries, k=16):
    import open_clip, torch
    m, _, _ = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
    tok = open_clip.get_tokenizer("ViT-B-32"); m.eval()
    E = np.load(f"{CACHE}/emb.npy"); E = E / np.linalg.norm(E, axis=1, keepdims=True)
    ids = json.load(open(f"{CACHE}/emb_ids.json")); corp = json.load(open(f"{CACHE}/corpus.json"))
    res = {}
    with torch.no_grad():
        for q in queries:
            t = m.encode_text(tok([f"a film still of {q}"])).numpy()[0]; t /= np.linalg.norm(t)
            s = E @ t; top = np.argsort(-s)[:k]
            res[q] = [dict(corp[ids[i]], score=float(s[i])) for i in top if ids[i] in corp]
    return res

if __name__ == "__main__":
    cands = {}
    allq = [q for qs in Q.values() for q in qs]
    ci = clip_index(allq)
    for tag, qs in Q.items():
        for q in qs:
            for via, hits in (("api", api(q)), ("clip", ci[q])):
                for h in hits:
                    e = cands.setdefault(h["id"], dict(h, tags={}, queries=[]))
                    e["tags"][tag] = max(e["tags"].get(tag, 0), h.get("score", 0)); e["queries"].append(f"{via}:{q}")
        print(tag, sum(1 for c in cands.values() if tag in c["tags"]))
    json.dump(cands, open(f"{OUT}/cands.json", "w"))
    print(len(cands))
