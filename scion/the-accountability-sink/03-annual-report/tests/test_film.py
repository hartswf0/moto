"""Measured invariants on the rendered film. usage: python3 -I tests/test_film.py FILM.mp4 -> tests/film-tests.json"""
import json, sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
import film
mp4 = sys.argv[1]
W, H = film.W, film.H
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
fps = film.FPS
def panel(f, x):            # inner region of a panel, away from edges, tape and the slam bloom border
    return f[film.PY + 20: film.PY + film.PH - 20, x + 20: x + film.PW - 160]
def blocks(p, k=8):          # 8×8 block means remove the per-frame film grain (σ 9) before comparing
    h, w = (p.shape[0] // k) * k, (p.shape[1] // k) * k
    return p[:h, :w].reshape(h // k, k, w // k, k).mean((1, 3))
def motion(a, b, x):
    return float(np.abs(blocks(panel(a, x)) - blocks(panel(b, x))).mean())
res = {}
# 1. at every slam the right panel moves and the left does not (the sleeper is insulated)
rows = []
for s in film.SLAMS:
    i = int(round(s * fps))
    rows.append({'t': s, 'right': motion(F[i - 2], F[i + 1], film.RX), 'left': motion(F[i - 2], F[i + 1], film.LX)})
res['slam_insulation'] = {'rows': rows, 'pass': all(r['right'] > 4 * r['left'] for r in rows)}
# 2. the rest is real and is taken away: right-panel motion during rest < 1/3 of working motion, then a spike at the last slam
def mean_motion(t0, t1, x):
    a, b = int(t0 * fps), int(t1 * fps)
    return float(np.mean([motion(F[k], F[k + 1], x) for k in range(a, b)]))
r0 = film.CUES['lines'][-1]['t1'] + 1.4; r1 = film.SLAMS[-1] - 0.2
work = mean_motion(14.0, 18.0, film.RX); rest = mean_motion(r0, r1, film.RX)
floor = float(np.median([motion(F[k], F[k + 1], film.LX) for k in range(0, len(F) - 1, 6)]))   # the sleeper's own floor
res['rest_then_denied'] = {'work_motion': work, 'rest_motion': rest, 'sleeper_floor': floor, 'last_slam_motion': rows[-1]['right'],
                           'criterion': 'rest is as still as the sleeper (<= 1.15x its grain/weave floor) and the last hit is > 3x the rest',
                           'round1_criterion_rest_lt_work_over_3': rest < work / 3,
                           'pass': rest <= 1.15 * floor and rows[-1]['right'] > 3 * rest}
# 3. the left hand's only motion is breath: left panel frame-to-frame motion stays near grain level all film
lm = [motion(F[k], F[k + 1], film.LX) for k in range(0, len(F) - 1, 6)]
res['sleeper_still'] = {'max_left_motion': max(lm), 'grain_floor_p50': float(np.median(lm)), 'pass': max(lm) < 2.5 * np.median(lm) + 1.0}
# 4. hard cut: the final frame is a full image, not a fade
last = F[-1]
settle = [motion(F[k], F[k + 1], film.RX) for k in range(len(F) - 6, len(F) - 1)]
res['unsettled_at_cut'] = {'right_motion_last_5_frames': settle, 'recoil_px_at_cut': abs(film.recoil(film.DUR)), 'pass': abs(film.recoil(film.DUR)) > 8}
res['hard_cut'] = {'final_frame_mean': float(last.mean()), 'frames': len(F), 'pass': float(last.mean()) > 0.6 * float(F[len(F) // 2].mean())}
# 5. ledger: tape length is linear in t; the right card's punches equal the slams heard so far (structural)
res['ledgers'] = {'left_paper_px_at_end': film.tape_left(film.DUR), 'right_paper_px_at_end': film.tape_right(film.DUR),
                  'right_paper_changes_only_on_hits': all(film.tape_right(a) == film.tape_right(a + 0.4) for a in [x / 10 for x in range(0, int(film.DUR * 10))] if not any(s - 0.4 <= a <= s + 0.25 for s in film.SLAMS)), 'status': 'structural'}
res['frame_fill'] = {'panel_height_fraction': film.PH / film.H, 'text_on_screen': False, 'pass': film.PH / film.H >= 0.85}
# 6. one clock: both panels draw clock_text(t) from the same t (structural)
res['one_clock'] = {'status': 'structural (same call, same t)'}
json.dump(res, default=lambda o: o.item() if hasattr(o, 'item') else str(o), fp=open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film-tests.json'), 'w'), indent=1)
print(json.dumps(res, indent=1, default=lambda o: o.item()))
