"""Download the archive shots this film uses into out/ (gitignored). python3 -I src/fetch.py"""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import OUT, CLIPS

URLS = {
    "78b2adda-d785-5630-a1c0-e22e1b4a5f6b": "https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/de-graal-pinksterzegen/clips/0000218120-0000240520.mp4",
    "cf9d58f8-3fbb-539e-8693-03b3c5b1eb00": "https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/vrijheidsbond-feest-in-dierentuin/clips/0000001040-0000007080.mp4",
    "8d9a9fc4-d05a-5f28-a7bb-45410cbc535a": "https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/88b26602-1cee-5b9e-8766-8acd565b5c55/v4-conditional-luna-1/clips/8d9a9fc4-d05a-5f28-a7bb-45410cbc535a.mp4",
    "0755ead4-6f3c-5782-b3c6-ccfd932cbafc": "https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/190fa1d7-4225-532d-a62f-7a121952917c/v3-ffmpeg-openclip-1/clips/0755ead4-6f3c-5782-b3c6-ccfd932cbafc.mp4",
    "75adee72-5d41-596d-b33c-13775f6db4c4": "https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/de-graal-pinksterzegen/clips/0000246720-0000252400.mp4",
}
os.makedirs(OUT, exist_ok=True)
for cid in CLIPS.values():
    p = os.path.join(OUT, cid + ".mp4")
    if not os.path.exists(p):
        subprocess.run(["curl", "-sfL", "-o", p, URLS[cid]], check=True)
    print(cid, os.path.getsize(p))
