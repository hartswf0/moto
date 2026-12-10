"""Archive clips for film 10 final: fetch (trim, 24 fps, native size) into out/clips/, load as uint8 arrays.
Every clip is a candidate with rights unchecked; ledger written by final.py."""
import json, os, subprocess, sys, functools
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../.."))
OUT = os.path.join(HERE, "out", "clips"); os.makedirs(OUT, exist_ok=True)
LIB = {c["id"][:8]: c for c in json.load(open(f"{ROOT}/library/library.json"))["clips"]}

# key: (id8, role) -- library clips use the library in/out window
CLIPS = {
 # --- money shots
 "vaultdoor": "db558592", "bills100": "e5836bb8", "bullioncart": "b7c2d9ea", "goldbars": "72f206a1",
 "goldchest": "c7589243", "handcoins": "5b5fe38d", "coinpour": "8d13b8fc", "cashbelt": "f221f77a",
 "countroom": "43c87583", "vaulthatch": "4c951b23", "safewheel": "1dccd3c3", "silverbin": "6f4290de",
 "nyse": "f036a407", "bankhall": "9259a269", "palace": "72581186", "banquet": "8ffeee5d",
 "castle": "7a4f7c1d", "yacht": "325aa49a", "limo": "99084d6e", "molten": "91eea98b",
 "cashcart": "c20c3729", "coinheap": "623e9711", "cufflinks": "eb89b8cc", "liner": "919c8ebd",
 "jewels": "cde15650", "ingotrack": "47af3fa7",
 # --- corporate / training / ads / brands
 "frigidaire": "b3794af0", "chevy": "933fd809", "batteries": "edfe5b00", "dq": "b60d2e57",
 "seesbox": "ef293afc", "enrober": "9fe44125", "coke": "dd6054fd", "burger": "96beebf8",
 "streamliner": "f942c683", "freight": "c511aae4", "boardmeet": "7c8cecb3", "superint": "75b266b6",
 "rotary": "2afc78a1", "ticker": "8287cff3", "digits": "221ee09a", "tape": "0755ead4",
 "quoteboard": "9af58e95", "chocpack": "10c52146", "paint": "84f88bd8", "heinz": "c1e75b14",
 "trailer": "95189fec",
 # --- workers
 "gate": "d2ed8576", "timeclock": "5a8ed43b", "typing": "d1a53bd9", "railgang": "97e9dfbc",
 "factory": "0fa14077", "tvline": "2293f718", "rows": "88b6baf2", "clerks": "f2894ed0",
 "bobbins": "98d1535d", "lathe": "061ce367", "sledge": "da47f103", "register": "e929bb69",
 # --- sink / water / frog
 "outflow": "7346d01a", "drainswirl": "aebd6237", "basin": "7b113361", "floodrow": "c3557b98",
 "floodstreet": "4bc92290", "drainabyss": "f79b2427", "faucet": "e6c1a8f9", "penstock": "f9d2bac5",
 "burnerhand": "36819db7", "saucepan": "704b05e2", "cauldron": "ffa9938b", "boiltop": "6e3fa731",
 "frogleaf": "3f52e211", "simmer": "7d284657", "panfire": "35524093",
 # --- oracle traces / stand-ins / chairs / clocks / houses
 "atwindow": "139eb689", "carsil": "e9eae2e7", "driver": "54555588", "emptychair": "408b1444",
 "chairback": "b1c278e3", "racingclock": "ac2008e0", "stopclock": "adfad259", "hourglass": "d799093a",
 "littlehouse": "2f6a257f", "rowhouses": "211e6206", "tracthouses": "b28831bb",
}
# non-library clips (from the reel's archive search, harness live cache)
EXTRA = {
 "pegasus": dict(id="3d112400-72c3-58b8-a215-870905dcc49a", url="https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/6474d159-7591-5f15-b3a3-0e8ad78114b6/v3-ffmpeg-openclip-1/clips/3d112400-72c3-58b8-a215-870905dcc49a.mp4",
                 title="[Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 5) (Part I)", year=1939, src_in=45.946, src_out=61.228, off=0.0, dur=15.0,
                 page="https://www.movingimagearchive.com/sources/amateur-film-medicus-collection-new-york-world-s-fair-1939-40-reel-5-part-i-6474d159"),
 "stage2": dict(id="016b2487-83eb-5e2d-a422-1a28656d2770", url="https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/f6a48063-50f1-5fe2-aea3-2ca55fca5895/v3-ffmpeg-openclip-1/clips/016b2487-83eb-5e2d-a422-1a28656d2770.mp4",
                title="[Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 3) (Part II)", year=1939, src_in=1034.8, src_out=1060.3, off=0.0, dur=12.0, page=""),
 "acro": dict(id="a0786004-52e7-58e8-ba30-5ead1ac5595f", url="https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/9eb528d5-f4a5-53fe-b9f0-a72959d839d1/v4-conditional-luna-1/clips/a0786004-52e7-58e8-ba30-5ead1ac5595f.mp4",
              title="Berlin: Symphony of a Great City", year=1927, src_in=3297.2, src_out=3307.6, off=0.0, dur=6.0, page=""),
}
MAXDUR = 8.0

def info(key):
    if key in EXTRA:
        e = EXTRA[key]
        return dict(key=key, id=e["id"], url=e["url"], page=e["page"], title=e["title"], year=e["year"],
                    off=e["off"], dur=e["dur"], src_in=e["src_in"] + e["off"], src_out=e["src_in"] + e["off"] + e["dur"], resolution="320x240")
    c = LIB[CLIPS[key]]
    off = c["in"] - c.get("clip_in", c["in"])
    dur = min(MAXDUR, c["out"] - c["in"])
    return dict(key=key, id=c["id"], url=c["source_url"], page=c.get("source_page", ""), title=c["title"], year=c.get("year"),
                off=off, dur=dur, src_in=c["in"], src_out=c["in"] + dur, resolution=c["resolution"])

def size_for(res):
    w, h = map(int, res.split("x"))
    if w > 700:  # HD scans: keep 640 wide 4:3 centre (pillarboxed pictures)
        return 640, 480
    return w, h

def fetch(key):
    i = info(key); p = f"{OUT}/{key}.mp4"
    if os.path.exists(p) and os.path.getsize(p) > 1000: return p
    w, h = size_for(i["resolution"])
    vf = f"fps=24,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{i['off']:.3f}", "-i", i["url"], "-t", f"{i['dur']:.3f}",
           "-an", "-vf", vf, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", p]
    r = subprocess.run(cmd, capture_output=True, timeout=300)
    if r.returncode: print("FAIL", key, r.stderr[-300:])
    return p

@functools.lru_cache(maxsize=14)
def frames(key):
    p = fetch(key); i = info(key); w, h = size_for(i["resolution"])
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    a = np.frombuffer(raw, np.uint8)[: n * w * h * 3].reshape(n, h, w, 3)
    if n == 0: a = np.zeros((1, h, w, 3), np.uint8)
    return a

def frame(key, t, speed=1.0, pingpong=True):
    a = frames(key); n = len(a)
    k = int(t * 24 * speed)
    if pingpong and n > 1:
        m = 2 * n - 2; k %= m; k = k if k < n else m - k
    else: k %= n
    return a[k]

ALL = list(CLIPS) + list(EXTRA)
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex: list(ex.map(fetch, ALL))
    bad = [k for k in ALL if not os.path.exists(f"{OUT}/{k}.mp4")]
    print("missing", bad)
