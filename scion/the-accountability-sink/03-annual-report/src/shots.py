"""Archive shots for film 03 looks: ledger, fetch, decode cache, motion.
Every shot is a real Moving Image Archive clip (rights: candidate, unchecked). Crops are hands-only:
faces are excluded by the crop box and valid range (ALL:092: only hands are evidence; brief: no private
individuals used for satire)."""
import os, json, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
OUT = os.path.join(FILM, 'out'); CLIPS = os.path.join(OUT, 'clips'); CACHE = os.path.join(OUT, 'cache')
FPS = 24
R2 = 'https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/'
# id: title, year, archive in/out (s), url tail, valid range within the clip (s), crop box (normalised x0,y0,x1,y1)
SHOTS = {
 'e45bdf96-35aa-5ce1-9673-28df7d6e5e53': dict(title='Master Hands', year=None, a_in=1106.5, a_out=1118.42,
    url=R2 + 'master-hands/clips/0001106500-0001118420.mp4', valid=(4.80, 11.85), crop=(0.18, 0.20, 0.78, 1.00), role='punch press, hands feeding strip'),
 '1702537b-cb85-53f4-b4bc-213cb1207920': dict(title='Master Hands', year=None, a_in=424.792, a_out=435.208,
    url=R2 + 'master-hands/clips/0000424792-0000435208.mp4', valid=(0.0, 10.40), crop=(0.20, 0.00, 0.80, 1.00), role='hands packing a sand mould'),
 '92378b16-5aa1-57c3-8678-fed5d106aec5': dict(title='Master Hands', year=None, a_in=987.083, a_out=1006.75,
    url=R2 + 'master-hands/clips/0000987083-0001006750.mp4', valid=(11.40, 19.65), crop=(0.13, 0.10, 0.73, 1.00), role='gloved hand, grinding sparks'),
 'd74bbb01-9435-54e3-af6c-076e2ac2e115': dict(title='Master Hands', year=None, a_in=824.792, a_out=832.5,
    url=R2 + 'master-hands/clips/0000824792-0000832500.mp4', valid=(0.0, 7.70), crop=(0.20, 0.25, 0.80, 1.00), role='hands seating cylinder liners'),
 'eadc1a8a-6989-5d12-915d-920f2c1493a2': dict(title='Master Hands', year=None, a_in=1006.75, a_out=1053.33,
    url=R2 + 'master-hands/clips/0001006750-0001053330.mp4', valid=(26.50, 46.50), crop=(0.30, 0.10, 0.875, 1.00), role='turret lathe, hand on chuck'),
 'e2da5e75-aac3-567c-84c8-0b7e570ed647': dict(title='Master Hands', year=None, a_in=356.25, a_out=386.75,
    url=R2 + 'master-hands/clips/0000356250-0000386750.mp4', valid=(15.30, 30.40), crop=(0.20, 0.00, 0.80, 1.00), role='night foundry floor (establishing)'),
 'd9d31df6-318a-513c-a6f1-fe2891ed3355': dict(title='Telegram for America', year=1956, a_in=905.173, a_out=939.439,
    url=R2 + '190fa1d7-4225-532d-a62f-7a121952917c/v5-windowed-clip-split-1/clips/d9d31df6-318a-513c-a6f1-fe2891ed3355.mp4', valid=(0.0, 8.0), crop=(0.0, 0.0, 1.0, 1.0), role='teleprinter printing with nobody present'),
}

# 16:9 crops inside the 4:3 picture area (Master Hands is pillarboxed in 1920x1080): x 0.125-0.875, height 0.75
C16_Y = {'e45bdf96': 0.25, '1702537b': 0.15, '92378b16': 0.2, 'd74bbb01': 0.25, 'eadc1a8a': 0.1, 'e2da5e75': 0.15, 'd9d31df6': None}
for _sid, _s in SHOTS.items():
    y = C16_Y[_sid[:8]]
    _s['crop16'] = (0.125, y, 0.875, y + 0.75) if y is not None else (0, 0, 1, 1)

def path(sid):
    return os.path.join(CLIPS, sid + '.mp4')

def fetch():
    """Download any missing shot (urls also in ../../archive/shortlist.json)."""
    sl = json.load(open(os.path.join(FILM, '..', 'archive', 'shortlist.json')))['03']
    urls = {h['id']: h['videoUrl'] for q in sl for h in q['hits']}
    os.makedirs(CLIPS, exist_ok=True)
    for sid in SHOTS:
        if not os.path.exists(path(sid)) or os.path.getsize(path(sid)) == 0:
            subprocess.run(['curl', '-s', '-o', path(sid), urls[sid]], check=True)

def decode(sid, w, h, crop=True, gray=True, rng=None):
    """All frames of the valid range at 24 fps, cropped (hands only), resized to w x h. Cached."""
    s = SHOTS[sid]; v0, v1 = rng if rng else s['valid']
    key = os.path.join(CACHE, f'{sid[:8]}_{w}x{h}_{crop if isinstance(crop, str) else int(crop)}{int(gray)}_{v0:.3f}_{v1:.3f}.npy')
    if os.path.exists(key):
        return np.load(key, mmap_mode='r')
    x0, y0, x1, y1 = s[crop] if isinstance(crop, str) else (s['crop'] if crop else (0, 0, 1, 1))
    vf = f"fps={FPS},crop=iw*{x1 - x0:.4f}:ih*{y1 - y0:.4f}:iw*{x0:.4f}:ih*{y0:.4f},scale={w}:{h}:flags=area"
    pf = 'gray' if gray else 'rgb24'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{v0:.3f}', '-i', path(sid), '-t', f'{v1 - v0:.3f}', '-vf', vf,
                          '-f', 'rawvideo', '-pix_fmt', pf, '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape((-1, h, w) if gray else (-1, h, w, 3))
    os.makedirs(CACHE, exist_ok=True); np.save(key, a)
    return np.load(key, mmap_mode='r')

def motion(sid):
    """Per-frame mean absolute luminance change in the hands crop (64x72 px, grain-insensitive)."""
    a = decode(sid, 64, 72).astype(np.float32)
    return np.r_[0.0, np.abs(np.diff(a, axis=0)).mean((1, 2))]
