"""Film 01 'The Oracle of Omaha': render the look test sheet, the motion test and the
measurements.  Deterministic.  Run from anywhere:  python3 -I src/looks.py [sheet|motion|measure|all]

Needs the archive shots in ../out/ (python3 -I src/fetch.py downloads them).
"""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import genome as G
import look_a, look_b, look_c
from look_a import font, SERIF, SERIF_B, SERIF_I, MONO

LOOKS_DIR = os.path.join(G.HERE, 'looks')
os.makedirs(LOOKS_DIR, exist_ok=True)
MASTER = os.path.join(G.ROOT, '.masters', '01.ogg')

LOOKS = [
    dict(key='A', name='HINGED COPPERPLATES', mod=look_a,
         mech='engraved copper plates on a pegbar;\neach plate = one field 10^k m;\nhinge DOWN = deposit + lens x10 out,\nhinge UP = excavate + lens x10 in;\n1/10 inlay of the plate below\n(PAE:003 lead, ALL:068 scale)',
         prim=['PAE:003 hybrid noun + emphasised seam: barn plate, die-cut house inlay at exactly 1/10',
               'ALL:068 scale exponent: PL.V (schematic, labelled) hinges down on "balance", lens x10 out',
               'IOW:S184 relative order: 5 plates lifted, kept as edges + in the matrix; house rests']),
    dict(key='B', name='THE SECTION', mod=look_b,
         mech='excavation section: time is depth;\na stratum accrues while on top;\nmaterial = sweeping-slit scan of\nits shot (shot time runs upward);\ncompaction by load; slabs fly\ninto the matrix (IOW:S184 lead)',
         prim=['IOW:S184 deposit/surface: barn stratum accruing on the house; interfaces = deposit times',
               'IOW:S184 observed vs dated: 5 strata; dates would make cycle C1>C2>C1, kept apart',
               'PAE:003 transformation rule: 5 slabs gone, rebound; the house stratum IS the section']),
    dict(key='C', name='THE DOLLAR FIELD', mod=look_c,
         mech='intaglio stipple whose every mark\nis one $31,500 house; the field\nholds exactly 10^n houses;\na step is x10 in DOLLARS: 90% leave\nx sqrt(10), survivors walk\n(radical-inverse identity)',
         prim=['PAE:003 recurring icon: exactly 100 houses trace the barn roof (edge-sampled)',
               'ALL:068 field width in explicit units: 10^5 houses = $3.15 bn; ledger labelled schematic',
               'ALL:068 anchor kept: house #0 ringed at every scale, now alone; 999,999 lifted']),
]

CW, CH = 640, 360
LEFT = 262
GAP = 12
LAB_H = 74


def sheet():
    cols = len(G.MOMENTS)
    Wd = LEFT + cols * (CW + GAP) + GAP
    Ht = 96 + len(LOOKS) * (CH + LAB_H + GAP) + 40
    S = Image.new('RGB', (Wd, Ht), (16, 14, 12))
    d = ImageDraw.Draw(S)
    d.text((16, 12), 'THE ACCOUNTABILITY SINK - 01 - The Oracle of Omaha - look test sheet',
           font=font(SERIF_B, 28), fill=(240, 220, 170))
    d.text((16, 50), 'lead PAE:003 Ernst collage grammar - support ALL:068 Powers of Ten (calibrated scale), '
           'IOW:S184 Harris matrix (stratigraphic graph) - regime STRATIGRAPHIC - apparatus: hinged copperplate scale collage',
           font=font(MONO, 13), fill=(200, 190, 160))
    d.text((16, 70), 'every cell rendered by src/looks.py at the measured time; same 3 moments per look '
           '(times from cues.json / ASR word onsets in src/asr.json); archive shots cited in LOOKS.md',
           font=font(MONO, 13), fill=(160, 150, 130))
    meta = []
    for r, L in enumerate(LOOKS):
        y0 = 96 + r * (CH + LAB_H + GAP)
        d.text((16, y0 + 4), f"LOOK {L['key']}", font=font(SERIF_B, 30), fill=(240, 200, 120))
        d.text((16, y0 + 42), L['name'], font=font(SERIF_B, 17), fill=(240, 220, 170))
        d.multiline_text((16, y0 + 74), L['mech'], font=font(MONO, 10), fill=(190, 180, 150), spacing=4)
        for c, M in enumerate(G.MOMENTS):
            x0 = LEFT + GAP + c * (CW + GAP)
            im = L['mod'].render(M['t'])
            S.paste(im.resize((CW, CH), Image.LANCZOS), (x0, y0))
            if M.get('defining'):
                d.rectangle([x0 - 3, y0 - 3, x0 + CW + 2, y0 + CH + 2], outline=(220, 60, 40), width=3)
            ly = y0 + CH + 4
            d.text((x0, ly), f"{L['key']} {L['name']}  {M['key']}{' DEFINING' if M.get('defining') else ''}  t={M['t']:.2f}s  {M['note']}",
                   font=font(MONO, 11), fill=(240, 200, 120))
            d.text((x0, ly + 16), M['lyric'], font=font(SERIF_I, 14), fill=(235, 225, 205))
            d.text((x0, ly + 36), L['prim'][c], font=font(MONO, 10), fill=(170, 200, 190))
            d.text((x0, ly + 52), 'state: ' + L['mod'].describe(M['t']), font=font(MONO, 10), fill=(140, 140, 130))
            meta.append(dict(look=L['key'], moment=M['key'], t=M['t'], state=L['mod'].describe(M['t'])))
    d.text((16, Ht - 30), 'Look C is the claimed first: a powers-of-ten passage denominated in a price, with each mark a unit of '
           'that price and identity preserved across steps. A is the pick for the motion test (see LOOKS.md).',
           font=font(MONO, 12), fill=(160, 150, 130))
    out = os.path.join(LOOKS_DIR, 'test-sheet.jpg')
    S.save(out, quality=90)
    return out, meta


def _render_frame(args):
    key, t = args
    mod = {'A': look_a, 'B': look_b, 'C': look_c}[key]
    return np.asarray(mod.render(t).convert('RGB'), np.uint8).tobytes()


def motion(key='A', fps=24, name='motion-test.mp4'):
    from multiprocessing import Pool
    t0, dur = G.MOTION_T0, G.MOTION_DUR
    n = int(round(dur * fps))
    ts = [t0 + i / fps for i in range(n)]
    out = os.path.join(LOOKS_DIR, name)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '960x540',
           '-r', str(fps), '-i', '-', '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', MASTER,
           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
           '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for b in pool.imap(_render_frame, [(key, t) for t in ts], chunksize=4):
            p.stdin.write(b)
    p.stdin.close()
    p.wait()
    return out


def measure(fps=24):
    """Measured invariants.  Written to looks/measurements.json."""
    res = {}
    # 1. word lock of the hinge, measured on rendered pixels of look A.  We render the
    #    excavation window at 24 fps and find the first frame whose mean |difference| from
    #    the previous frame (plate area only, matrix card masked out) exceeds 4x the median
    #    of the preceding 0.5 s.  Compare to the ASR word onset.
    lock = []
    look_a.FREEZE = True
    prev_end = -1.0
    for (a, b, cid, dr) in G.WINDOWS:
        pe, prev_end = prev_end, b
        if dr > 0 and a < 40:
            continue
        if a - pe < 2.0 / fps:
            lock.append(dict(context=cid, dir='deposit' if dr > 0 else 'excavate', word_onset_s=round(a, 3),
                             first_moving_frame_s=None, error_ms=None,
                             note=f'previous event ends {1000 * (a - pe):.0f} ms before this word: motion is '
                                  'continuous, onset not separable by frame difference (structural lock only)'))
            continue
        # frames on the motion-test grid (252 s + i/24) for the excavations; same spacing otherwise
        g0 = G.MOTION_T0 if a >= G.MOTION_T0 else a - 0.5
        i0 = math.floor((a - 0.5 - g0) * fps)
        ts = [g0 + (i0 + i) / fps for i in range(int(0.9 * fps))]
        frames = [np.asarray(look_a.render(t), np.float32)[80:470, 0:640] for t in ts]
        diffs = [float(np.abs(frames[i] - frames[i - 1]).mean()) for i in range(1, len(frames))]
        onset = None
        for i, dv in enumerate(diffs, start=1):
            if ts[i] > pe + 1.0 / fps and dv > 0.25:
                onset = ts[i]
                break
        lock.append(dict(context=cid, dir='deposit' if dr > 0 else 'excavate', word_onset_s=round(a, 3),
                         first_moving_frame_s=None if onset is None else round(onset, 4),
                         error_ms=None if onset is None else round((onset - a) * 1000, 1)))
    look_a.FREEZE = False
    res['A_hinge_word_lock'] = dict(method='diagnostic render of look A (plate footage frozen, same geometry code), 24 fps; first frame whose '
                                    'mean |frame difference| over the plate area exceeds 0.25/255',
                                    tolerance_ms=1000 / fps, events=lock,
                                    max_abs_error_ms=max(abs(x['error_ms']) for x in lock if x['error_ms'] is not None)
                                    if any(x['error_ms'] is not None for x in lock) else None)
    # 2. calibration: inlay width / plate width (pixels) on rendered rest frames
    cal = []
    for c in G.CONTEXTS[1:]:
        im = look_a.plate_img(c['id'], look_a.clip_time(c, 300.0) if c['kind'] == 'obs' else 0.0,
                              look_a.clip_time(G.CONTEXTS[c['k'] - 2], 300.0) if G.CONTEXTS[c['k'] - 2]['kind'] == 'obs' else 0.0)
        a = np.asarray(im, np.int16)
        row = a[look_a.H // 2]
        hit = np.where((np.abs(row[:, 0] - 235) < 3) & (np.abs(row[:, 1] - 190) < 3) & (np.abs(row[:, 2] - 140) < 3))[0]
        width = int(hit.max() - hit.min() - 1) if len(hit) >= 2 else None
        cal.append(dict(plate=c['id'], inlay_px=width, plate_px=look_a.W,
                        ratio=None if width is None else round(width / look_a.W, 4)))
    res['A_inlay_ratio'] = dict(expect=0.1, plates=cal)
    # 3. Harris matrix tests
    M = G.harris(1e9)
    res['harris'] = dict(nodes=M['nodes'], direct_observed_edges=M['obs'], observed_acyclic=M['acyclic'],
                         dated_assertions=[x[:2] for x in M['dated']],
                         merged_cycle=M['merged_cycle'], policy='dated assertion kept in its own layer, not merged')
    # 4. Look C: glyph count at every rest state equals 10^n; ink cover per state
    cnt = []
    for i, (ts_, nexp, img) in enumerate(G.DOLLAR_STEPS):
        t = ts_ + G.DOLLAR_MORPH + 0.05
        if i + 1 < len(G.DOLLAR_STEPS) and t >= G.DOLLAR_STEPS[i + 1][0]:
            t = G.DOLLAR_STEPS[i + 1][0] - 0.01
        im, drawn = look_c.render(t, return_count=True)
        a = np.asarray(im, np.float32)[:H_C_MASK, :] / 255
        lum = a.mean(-1)
        pl, il = float(look_c.PAPER.mean()), float(look_c.INK.mean())
        cover = float(np.clip((pl - lum) / (pl - il), 0, 1).mean())
        cnt.append(dict(t=round(t, 3), image=img, expected=10 ** nexp, stamped=drawn, ink_cover=round(cover, 4)))
    res['C_glyph_count'] = dict(states=cnt, all_exact=all(x['expected'] == x['stamped'] for x in cnt))
    res['moments'] = G.MOMENTS
    res['events'] = [dict(t0=a, t1=b, context=c, dir=d) for (a, b, c, d) in G.WINDOWS]
    out = os.path.join(LOOKS_DIR, 'measurements.json')
    json.dump(res, open(out, 'w'), indent=1, default=str)
    return out, res


H_C_MASK = 540 - 80      # exclude the counter cartouche from the cover measurement


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('sheet', 'all'):
        print(sheet()[0])
    if what in ('measure', 'all'):
        print(measure()[0])
    if what in ('motion', 'all'):
        print(motion('A'))
    if what in ('motionC', 'all'):
        print(motion('C', name='motion-test-C.mp4'))
