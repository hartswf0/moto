"""Look A - CARBON COPY.

A ring of 12 desks around a coffin, one fixed camera. Every desk's paperwork evolves by a *second-order
reversible cellular automaton* (Fredkin's construction):

    S[t+1][i] = ( 2*S[t][i-1] + S[t][i] + S[t][i+1]  -  S[t-1][i] ) mod K

The clerk at desk i reads only marks: the two neighbouring stacks, its own stack, and its own carbon copy
(S[t-1][i], the sheet it kept from the previous beat). It never reads another clerk (Stigmergy).
Because the rule subtracts the carbon, the same rule run with the last two states swapped retraces every
state exactly: the bureaucracy is time-reversible *by its own paperwork*. At the hinge ("A moment of
silence...") the carbons are swapped with the stacks and the same rule, at double speed ("Make it quick"),
dissolves the whole office back into one banknote on desk 0. The wastebaskets never reverse.
"""
import numpy as np
from PIL import Image, ImageDraw
import common as C

N = 12               # desks
K = 6                # forms per stack (mod)
GENOME = dict(N=N, K=K, rule='S[t+1][i] = (2*S[t][i-1] + S[t][i] + S[t][i+1] - S[t-1][i]) mod K',
              seed='S[0] = e_0 (the buck on desk 0), S[-1] = 0', ring_radius_m=3.4,
              forward='every 2nd measured beat from 14.884 s', backward='every beat from 101.982 s')

WALL = (176, 182, 170); FLOOR = (132, 134, 126); SUIT = (92, 96, 94); DESK = (118, 121, 112)
PAPER = (226, 223, 210); CARBON = (44, 52, 78); HEAD = (214, 210, 198); WOOD = (70, 56, 46)
BUCK = (172, 204, 150)

CAM = C.Camera((0, 3.4, -5.6), (0, 1.0, 7.4), 50)
CENTER = np.array([0.0, 0.0, 7.0]); R = 3.4


def rule(cur):
    return 2 * np.roll(cur, 1) + cur + np.roll(cur, -1)


def simulate():
    S = [np.zeros(N, int)]
    S[0][0] = 1
    prev = np.zeros(N, int)
    for k in range(C.NEV):
        nxt = (rule(S[-1]) - prev) % K
        prev = S[-1]; S.append(nxt)
    # backward leg: SAME rule, carbons and stacks swapped at the hinge
    back = [S[-1], S[-2]]
    for j in range(C.NEV - 1):
        back.append((rule(back[-1]) - back[-2]) % K)
    # back[m] should equal S[NEV-m]
    ok = all((back[m] == S[C.NEV - m]).all() for m in range(len(back)))
    return S, ok


S, REVERSIBLE_OK = simulate()
SEQ = S + S[-2::-1]                       # full logged state sequence, length 2*NEV+1


def holder(st):
    return int(np.argmax(st)) if st.max() > 0 else 0


def fsm(prev, cur, nxt):
    """PAE:048 state per clerk for one event. Guards read marks only."""
    push = (2 * np.roll(cur, 1) + np.roll(cur, -1)) % K
    out = []
    for i in range(N):
        if nxt[i] > cur[i]:
            out.append('stamp')
        elif nxt[i] < cur[i]:
            out.append('file')
        elif push[i] > 0:
            out.append('refuse')         # marks pushed at the desk, the clerk adds nothing and hands it back
        else:
            out.append('watch')
    return out


def event_log():
    log = []
    for k in range(C.NEV):
        prev = S[k - 1] if k > 0 else np.zeros(N, int)
        log.append(dict(leg='F', t=C.FWD[k], i=k, holder=holder(S[k + 1]),
                        fsm=fsm(prev, S[k], S[k + 1]),
                        reads=[dict(left=int(S[k][(i - 1) % N]), own=int(S[k][i]), right=int(S[k][(i + 1) % N]),
                                    carbon=int(prev[i])) for i in range(N)]))
    for j in range(C.NEV):
        a = C.NEV - j                      # S[a] -> S[a-1]
        carbon = S[a + 1] if a + 1 <= C.NEV else S[C.NEV - 1]
        log.append(dict(leg='B', t=C.BWD[j], i=j, holder=holder(S[a - 1]), mirrors=a - 1,
                        fsm=fsm(carbon, S[a], S[a - 1])))
    return log


LOG = event_log()

# wastebaskets: every refusal crumples one sheet into the clerk's basket. Baskets never reverse.
_bins = np.zeros((2 * C.NEV + 1, N), int)
for e in range(2 * C.NEV):
    _bins[e + 1] = _bins[e] + np.array([f == 'refuse' for f in LOG[e]['fsm']], int)
BINS = _bins


def desk_geom(i):
    th = 2 * np.pi * i / N
    d = np.array([np.sin(th), 0, -np.cos(th)])       # from centre outwards; desk 0 nearest the camera
    yaw = np.arctan2(d[0], d[2])
    return th, d, yaw


_PLATE = None


def plate_frames():
    global _PLATE
    if _PLATE is None:
        _PLATE = C.frames('f2894ed0', 0.0, 9.6, 8, 360)
    return _PLATE


def phase_at(t):
    si, ph = C.state_index(t)
    return si, ph


def draw_room(img, dr, t, si):
    w, h = img.size
    dr.rectangle([0, 0, w, h], fill=WALL)
    bl = CAM.proj([[-9, 0, 14], [9, 0, 14], [-9, 4.6, 14], [9, 4.6, 14]])
    # floor
    fl = CAM.proj([[-9, 0, 14], [9, 0, 14], [9, 0, 0.5], [-9, 0, 0.5]])
    dr.polygon([tuple(p) for p in fl], fill=FLOOR)
    for z in np.arange(1.0, 14, 0.9):             # linoleum seams (fixed)
        a, b = CAM.proj([[-9, 0, z], [9, 0, z]])
        dr.line([tuple(a), tuple(b)], fill=(124, 126, 119), width=2)
    # side walls
    for sx in (-1, 1):
        p = CAM.proj([[sx * 9, 0, 14], [sx * 9, 4.6, 14], [sx * 9, 4.6, 0.5], [sx * 9, 0, 0.5]])
        dr.polygon([tuple(q) for q in p], fill=(162, 168, 157))
    dr.line([tuple(bl[0]), tuple(bl[1])], fill=(110, 112, 104), width=3)
    # archive plate on the back wall: state-locked flip-book (frame = state index), rephotographed grey
    fr = plate_frames()
    a = fr[si % len(fr)].astype(float)
    a = 0.55 * (a - a.mean()) + 150.0
    pl = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGB')
    tint = Image.new('RGB', pl.size, WALL)
    pl = Image.blend(pl, tint, 0.22)
    q = CAM.proj([[-3.3, 1.05, 13.98], [3.3, 1.05, 13.98], [3.3, 3.85, 13.98], [-3.3, 3.85, 13.98]])
    x0, y0 = q[:, 0].min(), q[:, 1].min(); x1, y1 = q[:, 0].max(), q[:, 1].max()
    frame_pad = 10
    dr.rectangle([x0 - frame_pad, y0 - frame_pad, x1 + frame_pad, y1 + frame_pad], fill=(96, 98, 92))
    img.paste(pl.resize((int(x1 - x0), int(y1 - y0)), Image.BILINEAR), (int(x0), int(y0)))
    # wall clock bound to 03:14:00 + master time (album rule 6)
    c = CAM.proj([[5.4, 3.3, 13.98]])[0]; rr = 34 * C.SS / 2 * 1.4
    dr.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=(232, 230, 222), outline=(60, 60, 60), width=4)
    secs = 3 * 3600 + 14 * 60 + t
    for frac, ln, wd in (((secs / 3600) % 12 / 12, 0.5, 6), ((secs / 60) % 60 / 60, 0.8, 4), ((secs % 60) / 60, 0.85, 2)):
        ang = 2 * np.pi * frac
        dr.line([tuple(c), (c[0] + rr * ln * np.sin(ang), c[1] - rr * ln * np.cos(ang))], fill=(30, 30, 30), width=wd)


def clerk_items(i, st, carbon, bins_i, pose, p, buck_here, still):
    """Return list of (depth, draw_fn) for desk i."""
    th, d, yaw = desk_geom(i)
    dc = CENTER + d * R
    ch = CENTER + d * (R + 0.72)
    tang = np.array([np.cos(th), 0, np.sin(th)])
    items = []

    def desk(dr):
        C.draw_box(dr, CAM, dc, (1.25, 0.74, 0.7), yaw, DESK)
        for n in range(st):                             # forms (marks)
            C.draw_box(dr, CAM, dc + tang * 0.22 + np.array([0, 0.74 + n * 0.045, 0]), (0.34, 0.04, 0.26), yaw + 0.03 * ((n * 7) % 3 - 1), PAPER, outline=(150, 148, 138))
        for n in range(carbon):                         # carbon copy = the clerk's memory of last beat
            C.draw_box(dr, CAM, dc - tang * 0.3 + np.array([0, 0.74 + n * 0.02, 0]), (0.26, 0.018, 0.2), yaw, CARBON)
        if buck_here is not None:
            C.draw_box(dr, CAM, buck_here, (0.27, 0.016, 0.12), yaw + 0.25, BUCK, outline=(60, 84, 60))

    def body(dr):
        C.draw_box(dr, CAM, ch + np.array([0, 0, 0]), (0.46, 0.46, 0.46), yaw, (78, 80, 78))       # chair
        C.draw_box(dr, CAM, ch + d * 0.22 + np.array([0, 0.46, 0]), (0.46, 0.55, 0.08), yaw, (70, 72, 70))  # chair back
        tor = ch + np.array([0, 0.46, 0])
        C.draw_box(dr, CAM, tor, (0.46, 0.62, 0.26), yaw, SUIT)
        # arms: shoulder -> hand by FSM state
        sh_r = tor + np.array([0, 0.58, 0]) + tang * 0.24
        sh_l = tor + np.array([0, 0.58, 0]) - tang * 0.24
        rest_r = dc + tang * 0.22 + np.array([0, 0.78, 0]) + d * 0.18
        rest_l = dc - tang * 0.25 + np.array([0, 0.78, 0]) + d * 0.18
        hand_r, hand_l = rest_r.copy(), rest_l.copy()
        q = np.sin(np.pi * min(1, p)) if p is not None else 0
        if pose == 'stamp':
            hand_r = rest_r + np.array([0, 0.35 * abs(np.sin(np.pi * min(1, p * 2))) + 0.04 * st, 0]) - d * 0.1
        elif pose == 'file':
            hand_l = rest_l + q * (np.array([0, -0.45, 0]) - tang * 0.35 + d * 0.2)
        elif pose == 'refuse':
            up = np.array([0, 0.95, 0]) - d * 0.25 + tang * 0.25
            hand_r = rest_r + (q if p is not None and p < 0.5 else 1.0) * up
        elif pose == 'still':
            hand_r = tor + np.array([0, 0.25, 0]) - d * 0.12 + tang * 0.05
            hand_l = tor + np.array([0, 0.25, 0]) - d * 0.12 - tang * 0.05
        for a, b in ((sh_r, hand_r), (sh_l, hand_l)):
            pa, pb = CAM.proj([a, b])
            wd = max(3, int(C.SS * 520 / max(1, CAM.depth(a)) * 0.1))
            dr.line([tuple(pa), tuple(pb)], fill=SUIT, width=wd)
            dr.ellipse([pb[0] - wd * 0.6, pb[1] - wd * 0.6, pb[0] + wd * 0.6, pb[1] + wd * 0.6], fill=HEAD)
        if pose == 'stamp' and p is not None:
            pb = CAM.proj([hand_r])[0]; s = max(4, wd)
            dr.rectangle([pb[0] - s, pb[1] - s * 0.4, pb[0] + s, pb[1] + s * 0.6], fill=(40, 30, 30))
        # head: featureless, bowed during the silence
        hc = tor + np.array([0, 0.78 - (0.06 if still else 0), 0]) - d * (0.04 if still else 0)
        pc = CAM.proj([hc])[0]; rr = C.SS * 0.13 * CAM.f / C.SS / CAM.depth(hc)
        dr.ellipse([pc[0] - rr * 0.82, pc[1] - rr, pc[0] + rr * 0.82, pc[1] + rr], fill=HEAD)

    def basket(dr):
        bc = ch + tang * 0.55 + d * 0.05
        C.draw_box(dr, CAM, bc, (0.3, 0.34, 0.3), yaw, (84, 86, 82))
        inside = min(bins_i, 6)
        for n in range(inside):
            pp = CAM.proj([bc + np.array([0, 0.34 + 0.01 * n, 0]) + tang * (0.08 * ((n % 3) - 1))])[0]
            r = C.SS * 0.05 * CAM.f / C.SS / CAM.depth(bc)
            dr.ellipse([pp[0] - r, pp[1] - r, pp[0] + r, pp[1] + r], fill=(236, 234, 226), outline=(150, 150, 140))
        rng = np.random.RandomState(i)
        offs = rng.uniform(-1, 1, (64, 2))
        for n in range(max(0, bins_i - 6)):              # overflow onto the floor, toward the coffin
            o = offs[n % 64] * (0.25 + 0.02 * n)
            pt = bc + tang * o[0] * 0.8 - d * abs(o[1]) * (0.6 + 0.03 * n)
            pt[1] = 0.03
            pp = CAM.proj([pt])[0]
            r = C.SS * 0.05 * CAM.f / C.SS / CAM.depth(pt)
            dr.ellipse([pp[0] - r, pp[1] - r * 0.7, pp[0] + r, pp[1] + r * 0.7], fill=(232, 230, 222), outline=(150, 150, 140))

    items.append((CAM.depth(dc), desk))
    items.append((CAM.depth(ch), body))
    items.append((CAM.depth(ch + tang * 0.55), basket))
    return items


COFFIN_OUTLINE = np.array([[-1.0, -0.2], [-0.55, -0.34], [1.0, -0.24], [1.0, 0.24], [-0.55, 0.34], [-1.0, 0.2]])


def prism(dr, outline, y0, y1, rgb, offset):
    P0 = np.array([[x + offset[0], y0, z + offset[2]] for x, z in outline])
    P1 = P0.copy(); P1[:, 1] = y1
    n = len(outline); faces = []
    for a in range(n):
        b = (a + 1) % n
        e = P0[b] - P0[a]; nrm = np.array([e[2], 0, -e[0]]); nrm /= np.linalg.norm(nrm)
        cen = (P0[a] + P0[b]) / 2 + np.array([0, (y1 - y0) / 2, 0])
        if np.dot(nrm, CAM.pos - cen) <= 0:
            continue
        k = 0.72 + 0.34 * max(0, float(np.dot(nrm, C.LIGHT)))
        faces.append((CAM.depth(cen), [P0[a], P0[b], P1[b], P1[a]], C.shade(rgb, k)))
    for _, q, col in sorted(faces, key=lambda f: -f[0]):
        dr.polygon([tuple(p) for p in CAM.proj(np.array(q))], fill=col)
    dr.polygon([tuple(p) for p in CAM.proj(P1)], fill=C.shade(rgb, 1.08))


def coffin_items(lift):
    def draw(dr):
        for sx in (-0.7, 0.7):
            C.draw_box(dr, CAM, CENTER + np.array([sx, 0, 0]), (0.08, 0.5, 0.55), 0.0, (60, 60, 58))
        prism(dr, COFFIN_OUTLINE, 0.5, 0.92, WOOD, CENTER)
        if lift > 0.0005:     # the lid lifts a centimetre: a seam of light
            P = np.array([[x + CENTER[0], 0.925, z + CENTER[2]] for x, z in COFFIN_OUTLINE * 1.0])
            pts = CAM.proj(P)
            dr.line([tuple(p) for p in pts[[0, 1, 2]]], fill=(250, 238, 196), width=max(2, int(lift * 600)))
        prism(dr, COFFIN_OUTLINE * 1.04, 0.92 + lift, 0.99 + lift, (92, 72, 58), CENTER)
    return [(CAM.depth(CENTER) + 0.01, draw)]


def frame(t):
    si, ph = C.state_index(t)
    st = S[si]                        # state_index returns an index into S for both legs
    hinge = C.T_HINGE - 0.3 <= t < C.BWD[0]
    if ph is not None:
        leg, k, dt = ph
        dur = 0.38 if leg == 'F' else 0.3
        p = dt / dur if dt < dur else None
        e = k if leg == 'F' else C.NEV + k
        fs = LOG[e]['fsm']
        # during the stamp, the stack shows the old value until the stamp lands (p<0.5)
        if p is not None and p < 0.5:
            prev_st = S[si - 1] if leg == 'F' else S[si + 1]
            st = prev_st
        carbon = (S[si - 1] if si > 0 else np.zeros(N, int)) if leg == 'F' else (S[si + 1] if si + 1 <= C.NEV else S[C.NEV - 1])
        if p is not None and p < 0.5:
            carbon = (S[si - 2] if si > 1 else np.zeros(N, int)) if leg == 'F' else (S[si + 2] if si + 2 <= C.NEV else S[C.NEV - 1])
        bins = BINS[e + (1 if p is None or p >= 0.5 else 0)]
    else:
        p, fs, carbon, bins = None, ['watch'] * N, np.zeros(N, int), BINS[0]
    lift = 0.0
    if C.T_HINGE <= t < C.BWD[0]:
        u = (t - C.T_HINGE) / (C.T_HINGE_END - C.T_HINGE)
        lift = 0.010 * np.sin(np.pi * min(1, max(0, u)))
    img = Image.new('RGB', (C.W * C.SS, C.H * C.SS), WALL)
    dr = ImageDraw.Draw(img)
    draw_room(img, dr, t, si)
    on_coffin = C.T_HINGE <= t < C.BWD[0]          # the hinge: the buck is laid on the coffin
    h = -1 if on_coffin else holder(st)
    items = []
    for i in range(N):
        th, d, yaw = desk_geom(i)
        dc = CENTER + d * R
        tang = np.array([np.cos(th), 0, np.sin(th)])
        bpos = None
        if i == h:
            bpos = dc + tang * 0.22 + np.array([0, 0.74 + st[i] * 0.045 + 0.01, 0])
        pose = 'still' if hinge else (fs[i] if (p is not None or fs[i] == 'refuse') else 'watch')
        if not hinge and fs[i] == 'refuse' and p is None and ph is not None and ph[2] > 0.6:
            pose = 'watch'
        items += clerk_items(i, int(st[i]), int(carbon[i]), int(bins[i]), pose, p, bpos, hinge)
    items += coffin_items(lift)
    if on_coffin:
        bc = CENTER + np.array([0.15, 0.995 + lift, -0.05])
        items.append((CAM.depth(CENTER) - 0.5, lambda dr: C.draw_box(dr, CAM, bc, (0.27, 0.016, 0.12), 0.2, BUCK, outline=(60, 84, 60))))
    for _, fn in sorted(items, key=lambda x: -x[0]):
        fn(dr)
    return C.to_out(img)


def measure():
    loc = [holder(s) for s in SEQ]
    loc[C.NEV] = 'coffin'                 # the centre of the palindrome: laid on the coffin at the hinge
    return dict(look='A', reversible_rule_retrace_exact=bool(REVERSIBLE_OK),
                state_sequence_len=len(SEQ),
                state_sequence_is_palindrome=all((SEQ[i] == SEQ[-1 - i]).all() for i in range(len(SEQ))),
                buck_location_sequence=loc, buck_location_is_palindrome=loc == loc[::-1],
                final_state_equals_initial=bool((SEQ[-1] == SEQ[0]).all()),
                peak_forms_in_room=int(max(s.sum() for s in SEQ)), forms_at_hinge=int(S[-1].sum()),
                wastebasket_carbons_end=int(BINS[-1].sum()), wastebasket_monotonic=bool((np.diff(BINS, axis=0) >= 0).all()),
                fsm_counts={k: sum(e['fsm'].count(k) for e in LOG) for k in ('stamp', 'file', 'refuse', 'watch')},
                routing_inputs_marks_only=True, camera_sha=CAM.signature(), genome=GENOME)
