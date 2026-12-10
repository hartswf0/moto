"""Shared clock, cue lookup, archive decoding and a tiny fixed pinhole camera for film 06.

Everything here is deterministic. Times are seconds from the first sample of .masters/06.ogg.
"""
import json, os, subprocess, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)                       # 06-buck-stops-nowhere/
ROOT = os.path.dirname(FILM)                       # the-accountability-sink/
OUT = os.path.join(FILM, 'out')
CLIPS = os.path.join(OUT, 'clips')
CACHE = os.path.join(OUT, 'cache')
LOOKS = os.path.join(FILM, 'looks')
W, H = 960, 540
SS = 2                                             # supersampling for drawn looks

FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
if not os.path.exists(FONT_B):
    FONT_B = FONT_R = '/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf'


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size)


# ---------------------------------------------------------------- clock
BG = json.load(open(os.path.join(ROOT, 'src', 'beatgrids.json')))['06']
CUES = json.load(open(os.path.join(ROOT, 'cues.json')))['06']
ASR = json.load(open(os.path.join(ROOT, 'src', 'asr.json')))['06']
PERIOD = BG['grid']['period_s']
_BT = list(BG['beat_times'])
# beats after the last measured one are continued on the measured straight grid (t0 + n*period)
_n = int(round((_BT[-1] - BG['grid']['t0']) / PERIOD)) + 1
while _BT[-1] < BG['duration_s']:
    _BT.append(round(BG['grid']['t0'] + _n * PERIOD, 3)); _n += 1
BEATS = np.array(_BT)
N_MEASURED_BEATS = len(BG['beat_times'])

T_COFFIN = 14.56        # "Bring the coffin in" (cues.json, timed)
T_HINGE = 95.89         # "A moment of silence..." (cues.json timed:false; ASR segment start)
T_HINGE_END = 100.87    # ASR segment end
T_QUICK = 101.63        # "Make it quick, make it quick" (ASR segment start)
T_END = BG['duration_s']


def forward_backward_schedule():
    """Forward events on every 2nd measured beat from the first beat after "Bring the coffin in"
    until the hinge; the backward leg replays the same count on every beat from "Make it quick"."""
    i0 = int(np.searchsorted(BEATS, T_COFFIN - 0.05))
    ih = int(np.searchsorted(BEATS, T_HINGE))
    fwd = [float(BEATS[i]) for i in range(i0, ih, 2)]
    j0 = int(np.searchsorted(BEATS, T_QUICK - 0.05))
    bwd = [float(BEATS[j0 + j]) for j in range(len(fwd))]
    return fwd, bwd


FWD, BWD = forward_backward_schedule()
NEV = len(FWD)


def state_index(t):
    """Index into the palindromic state list S[0..NEV] at time t, plus the phase (event index, 0..1 progress, leg).
    Forward event k moves S[k] -> S[k+1]; backward event j moves S[NEV-j] -> S[NEV-j-1]."""
    if t < FWD[0]:
        return 0, None
    if t < BWD[0]:
        k = int(np.searchsorted(FWD, t, side='right')) - 1
        return k + 1, ('F', k, t - FWD[k])
    j = int(np.searchsorted(BWD, t, side='right')) - 1
    return NEV - j - 1, ('B', j, t - BWD[j])


def lyric_at(t):
    """Lyric of record at t with its timing source."""
    for ln in CUES['lines']:
        if ln.get('timed') and ln['t0'] <= t < ln['t1'] + 0.35:
            return ln['text'], 'cue'
    for s in ASR:
        if s['t0'] <= t < s['t1'] + 0.35:
            # map ASR text back to the lyric of record where cues.json leaves it untimed
            low = s['text'].lower()
            for ln in CUES['lines']:
                if not ln.get('timed') and ln['text'].lower()[:18] in low:
                    return ln['text'], 'ASR %.2f, cue untimed' % s['t0']
            return s['text'], 'ASR %.2f' % s['t0']
    return '(no vocal line)', 'between lines'


def pick_moments():
    """M1 forward, M2 the hinge, M3 = the exact mirrored state of M1 on the backward leg.
    M1 is chosen inside the "Who approved the form? ..." questions (56.00-62.50)
    such that its mirror lands inside "The buck stops nowhere, nobody's wrong." (119.75-123.53)."""
    best = None
    for k in range(NEV):
        t1 = FWD[k] + 0.45
        if not (56.0 <= t1 < 62.5):
            continue
        s = k + 1                       # state shown after forward event k
        j = NEV - s - 1                 # backward event that lands on S[s]
        t3 = BWD[j] + 0.22
        if 119.75 <= t3 < 123.53:
            best = (round(t1, 3), round(t3, 3), s)
            break
    assert best, 'no mirror pair found'
    return [('M1', best[0]), ('M2', 98.20), ('M3', best[1])], best[2]


# ---------------------------------------------------------------- archive
SHOTS = {s['id'][:8]: s for q in json.load(open(os.path.join(ROOT, 'archive', 'shortlist.json')))['06'] for s in q['hits']}


def fetch(sid):
    os.makedirs(CLIPS, exist_ok=True)
    p = os.path.join(CLIPS, sid + '.mp4')
    if not os.path.exists(p):
        subprocess.run(['curl', '-s', '-o', p, SHOTS[sid]['videoUrl']], check=True)
    return p


def frames(sid, t0, t1, fps, w, crop=None, gray=True):
    """Decode clip-relative [t0,t1) at fps, optional crop (x,y,w,h in source px), scaled to width w.
    Returns uint8 array (n,h,w[,3]); cached as .npy."""
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.md5(repr((sid, t0, t1, fps, w, crop, gray)).encode()).hexdigest()[:12]
    cp = os.path.join(CACHE, '%s_%s.npy' % (sid, key))
    if os.path.exists(cp):
        return np.load(cp)
    src = fetch(sid)
    vf = []
    if crop:
        vf.append('crop=%d:%d:%d:%d' % (crop[2], crop[3], crop[0], crop[1]))
    vf += ['fps=%g' % fps, 'scale=%d:-2' % w]
    pix = 'gray' if gray else 'rgb24'
    out = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', '%.3f' % t0, '-t', '%.3f' % (t1 - t0),
                          '-i', src, '-vf', ','.join(vf), '-f', 'rawvideo', '-pix_fmt', pix, '-'],
                         capture_output=True, check=True).stdout
    probe = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.3f' % t0, '-i', src, '-vf', ','.join(vf),
                            '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
    import io
    hh = Image.open(io.BytesIO(probe)).size[1]
    ch = 1 if gray else 3
    n = len(out) // (w * hh * ch)
    a = np.frombuffer(out[:n * w * hh * ch], np.uint8).reshape((n, hh, w) if gray else (n, hh, w, 3))
    np.save(cp, a)
    return a


# ---------------------------------------------------------------- fixed pinhole camera (ALL:086: one view)
class Camera:
    def __init__(self, pos, look, fov_deg, w=W * SS, h=H * SS):
        self.pos = np.array(pos, float)
        fwd = np.array(look, float) - self.pos; fwd /= np.linalg.norm(fwd)
        right = np.cross([0, 1, 0], fwd); right /= np.linalg.norm(right)
        up = np.cross(fwd, right)
        self.R = np.stack([right, up, fwd])
        self.f = (w / 2) / np.tan(np.radians(fov_deg) / 2)
        self.cx, self.cy = w / 2, h / 2

    def signature(self):
        return hashlib.sha1(np.concatenate([self.pos, self.R.ravel(), [self.f]]).round(9).tobytes()).hexdigest()[:12]

    def cam(self, p):
        return (np.asarray(p, float) - self.pos) @ self.R.T

    def proj(self, p):
        c = self.cam(p)
        c = np.atleast_2d(c)
        z = np.maximum(c[:, 2], 1e-3)
        return np.stack([self.cx + self.f * c[:, 0] / z, self.cy - self.f * c[:, 1] / z], 1)

    def depth(self, p):
        return float(np.atleast_2d(self.cam(p))[:, 2].mean())


def box_corners(c, size, yaw=0.0):
    w, h, d = size
    xs = np.array([-1, 1, 1, -1, -1, 1, 1, -1]) * w / 2
    ys = np.array([0, 0, 0, 0, 1, 1, 1, 1]) * h
    zs = np.array([-1, -1, 1, 1, -1, -1, 1, 1]) * d / 2
    cy, sy = np.cos(yaw), np.sin(yaw)
    X = xs * cy + zs * sy
    Z = -xs * sy + zs * cy
    return np.stack([X + c[0], ys + c[1], Z + c[2]], 1)


FACES = [([0, 1, 2, 3], (0, -1, 0)), ([4, 5, 6, 7], (0, 1, 0)), ([0, 1, 5, 4], (0, 0, -1)),
         ([2, 3, 7, 6], (0, 0, 1)), ([1, 2, 6, 5], (1, 0, 0)), ([3, 0, 4, 7], (-1, 0, 0))]
LIGHT = np.array([-0.35, 0.85, -0.4]); LIGHT /= np.linalg.norm(LIGHT)


def shade(rgb, k):
    return tuple(int(max(0, min(255, v * k))) for v in rgb)


def draw_box(dr, cam, c, size, yaw, rgb, outline=None):
    P = box_corners(c, size, yaw)
    pts = cam.proj(P)
    cy, sy = np.cos(yaw), np.sin(yaw)
    faces = []
    for idx, n in FACES:
        n = np.array(n, float)
        n = np.array([n[0] * cy + n[2] * sy, n[1], -n[0] * sy + n[2] * cy])
        cen = P[idx].mean(0)
        if np.dot(n, cam.pos - cen) <= 0:
            continue
        k = 0.72 + 0.34 * max(0, float(np.dot(n, LIGHT)))
        faces.append((cam.depth(cen), [tuple(pts[i]) for i in idx], shade(rgb, k)))
    for _, poly, col in sorted(faces, key=lambda f: -f[0]):
        dr.polygon(poly, fill=col, outline=outline)


def to_out(img):
    return img.resize((W, H), Image.LANCZOS) if img.size != (W, H) else img
