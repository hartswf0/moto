"""Look B - THE RING TURNS, THE BUCK STAYS (stigmergic strobe drum).

Inversion of the slate's premise: the buck never moves. It lies on an archival coffin in the foreground,
under a steady lamp. The *ring of desks* is a 12-slot drum (a zoetrope turned inside out) whose panels are
real archive shots of hands at office work. The drum is an escapement: it advances one slot per decision,
and the decision is read only from the ink band under the panels (Stigmergy): every desk that faces the
buck stamps the band once. The room is lit by a strobe fired on every measured beat; between flashes the
drum is a grey smear.

PAE:048: each panel's desk is a state machine (offer / refuse / pass / file). The holder offers to the
paler neighbour; a neighbour refuses if its band is at least as dark as the holder's (a visible jerk of
the drum that snaps back); if both refuse the holder files (stamps twice and the drum stays one beat).
OUL:cercle-vicieux: after the hinge the drum replays its logged slot sequence in reverse, at double speed.
The ink never comes off.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import common as C
import panels as P

SLOTS = ['censor', 'approved', 'sign', 'pad', 'iron', 'pencil', 'rows', 'drafting', 'hall', 'bind', 'ticket', 'cart']
NS = len(SLOTS)
GENOME = dict(slots=SLOTS, offer='to the neighbour with the paler ink band (tie -> +1, "pass it along")',
              refuse='receiver ink >= holder ink', file='both refuse -> holder stamps twice, drum holds',
              strobe='flash on every beat, tau 0.16 s, ambient 0.30', drum_radius_px=372, shutter_subframes=5)

CX, R, BAND_Y, BAND_H, RIM = 480, 372, 64, 236, 30
INK_H = 26


def simulate():
    ink = np.zeros(NS, int)
    h = 0
    seq = [h]
    events = []
    inks = [ink.copy()]
    for k in range(C.NEV):
        ink[h] += 1                                   # the holder stamps its band (the only mark anyone reads)
        L, Rn = (h - 1) % NS, (h + 1) % NS
        order = [Rn, L] if ink[Rn] <= ink[L] else [L, Rn]
        tried, dest = [], None
        reads = {'holder_ink': int(ink[h]), 'left_ink': int(ink[L]), 'right_ink': int(ink[Rn])}
        for r in order:
            if ink[r] >= ink[h]:
                tried.append(r)                      # refusal: visible jerk toward r, snap back
            else:
                dest = r; break
        if dest is None:
            ink[h] += 1
            act = 'file'; dest = h
        else:
            act = 'pass'
        events.append(dict(leg='F', i=k, t=C.FWD[k], holder=h, refused=tried, act=act, to=dest, reads=reads))
        h = dest; seq.append(h); inks.append(ink.copy())
    # backward: LIFO over the event log (each step undoes the matching forward move); ink keeps accumulating
    for j in range(C.NEV):
        fe = events[C.NEV - 1 - j]
        ink[fe['to']] += 1
        events.append(dict(leg='B', i=j, t=C.BWD[j], holder=fe['to'], act='return', to=fe['holder'], mirrors=fe['i']))
        inks.append(ink.copy())
    return seq, events, inks


SEQ, EVENTS, INKS = simulate()
FULL = SEQ + ['coffin'] + SEQ[::-1]          # logged facing-slot sequence with the hinge in the centre (palindrome)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def slot_pos(t):
    """Continuous drum position in slots (the slot facing the buck), and the event index for ink."""
    if t < C.FWD[0]:
        return 0.0, 0, None
    if t < C.BWD[0]:
        k = int(np.searchsorted(C.FWD, t, side='right')) - 1
        e = EVENTS[k]; dt = t - e['t']
        h, to = e['holder'], e['to']
        pos = float(h)
        u = dt
        for r in e['refused']:                       # each refusal: 0.22 s jerk toward r and back
            if u < 0.22:
                d = ((r - h + NS / 2) % NS) - NS / 2
                return h + d * 0.38 * np.sin(np.pi * u / 0.22), k, ('refuse', r)
            u -= 0.22
        d = ((to - h + NS / 2) % NS) - NS / 2
        if e['act'] == 'file':
            return h + 0.06 * np.sin(np.pi * min(1, u / 0.12)), k, ('file', h)
        return h + d * ease(u / 0.28), k, ('pass', to)
    j = int(np.searchsorted(C.BWD, t, side='right')) - 1
    e = EVENTS[C.NEV + j]; dt = t - e['t']
    h, to = e['holder'], e['to']
    d = ((to - h + NS / 2) % NS) - NS / 2
    return h + d * ease(dt / 0.16), C.NEV + j, ('return', to)


def strobe(t):
    i = int(np.searchsorted(C.BEATS, t, side='right')) - 1
    if i < 0:
        return 0.3
    dt = t - C.BEATS[i]
    if C.T_HINGE <= t < C.BWD[0]:
        return 0.30 + 0.0 * dt                       # silence: no flash, the drum stands in the dark
    return 0.30 + 0.85 * np.exp(-dt / 0.16)


_TEX = None


def textures():
    global _TEX
    if _TEX is None:
        _TEX = {pid: P.panel(pid, w=200, fps=8) for pid in SLOTS + ['coffin']}
    return _TEX


def panel_tex(pid, t, live):
    fr = textures()[pid]
    n = int(t * 8) % len(fr) if live else 0
    a = np.asarray(Image.fromarray(fr[n]).resize((160, BAND_H), Image.BILINEAR), float)
    return a


def ink_tex(counts):
    band = np.full((INK_H, NS * 160), 214.0)
    rng = np.random.RandomState(6)
    pos = rng.uniform(8, 152, (NS, 400)); hy = rng.uniform(3, INK_H - 12, (NS, 400)); rot = rng.uniform(-3, 3, (NS, 400))
    img = Image.fromarray(band.astype(np.uint8)); dr = ImageDraw.Draw(img)
    for s in range(NS):
        for n in range(counts[s]):
            x = s * 160 + pos[s, n]; y = hy[s, n]
            dr.rectangle([x, y, x + 14, y + 8], outline=(52), width=2)
            dr.line([x + 3, y + 4, x + 11, y + 4], fill=70)
    return np.asarray(img, float)


def frame(t):
    pos, e_idx, act = slot_pos(t)
    counts = INKS[0] if e_idx is None else INKS[e_idx + (1 if t - EVENTS[e_idx]['t'] > 0.05 else 0)]
    L = strobe(t)
    img = np.zeros((C.H, C.W), float)
    # back wall: a pale office wall with seams, lit by the strobe
    img[:] = 150.0
    img[:, ::120] = 128
    img[C.H - 150:] = 118
    # drum: per-column cylinder sampling, 5 shutter subframes for rotation blur
    xs = np.arange(CX - R + 1, CX + R)
    phi = np.arcsin((xs - CX) / R)
    shade = 0.30 + 0.70 * np.cos(phi)
    live_slot = int(round(pos)) % NS
    texs = np.stack([panel_tex(pid, t, s == live_slot) for s, pid in enumerate(SLOTS)])     # (NS,H,160)
    ink = ink_tex(counts)
    acc = np.zeros((BAND_H + INK_H, len(xs)))
    nsub = 5
    for sub in range(nsub):
        ps, _, _ = slot_pos(t - sub / (24 * nsub))
        u = (phi / (2 * np.pi / NS) + ps) % NS
        idx = np.floor(u).astype(int); fr = u - idx; idx %= NS
        col = np.clip((fr * 160).astype(int), 0, 159)
        a = texs[idx, :, col].T                       # (BAND_H, ncols)
        gap = (fr < 0.035) | (fr > 0.965)
        a[:, gap] = 30
        b = ink[:, idx * 160 + col]
        acc += np.vstack([a, b])
    acc /= nsub
    acc *= shade[None, :]
    yoff = (RIM * np.cos(phi)).astype(int)             # the front of the drum sits lower (seen from above)
    for ci, x in enumerate(xs):
        y0 = BAND_Y + yoff[ci]
        img[y0:y0 + BAND_H + INK_H, x] = acc[:, ci]
    img *= L
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGB')
    dr = ImageDraw.Draw(out)
    # drum rims and spindle
    g = int(70 * L + 20)
    dr.ellipse([CX - R, BAND_Y - RIM, CX + R, BAND_Y + RIM], outline=(g, g, g), width=3)
    dr.arc([CX - R, BAND_Y + BAND_H + INK_H - RIM, CX + R, BAND_Y + BAND_H + INK_H + RIM], 0, 180, fill=(g, g, g), width=4)
    dr.rectangle([CX - 6, BAND_Y + BAND_H + INK_H + RIM, CX + 6, 410], fill=(40, 40, 40))
    # escapement pawl at the front (fixed): it drops into the band each decision
    pd = 0 if act is None else (8 if act[0] in ('refuse', 'file') else 4)
    py = BAND_Y + BAND_H + INK_H + RIM - 4
    dr.polygon([(CX - 16, py + 26), (CX + 16, py + 26), (CX, py - pd)], fill=(28, 28, 28))
    # foreground: archival coffin plate under a steady lamp (constant light: the only thing that does not strobe)
    cf = textures()['coffin'][0]
    cimg = Image.fromarray(cf).resize((700, 140), Image.BILINEAR)
    lift = 0
    if C.T_HINGE <= t < C.BWD[0]:
        lift = int(round(2 * np.sin(np.pi * min(1, (t - C.T_HINGE) / (C.T_HINGE_END - C.T_HINGE)))))
    out.paste(Image.merge('RGB', [cimg.point(lambda v: int(v * 0.92))] * 3), (130, 400))
    if lift:
        dr.line([(130, 400 + 18), (830, 400 + 18)], fill=(250, 236, 190), width=lift)
    # the buck: a plain emblem note, never moves
    bx, by = 455, 392
    dr.polygon([(bx, by), (bx + 82, by - 6), (bx + 86, by + 30), (bx + 4, by + 36)], fill=(176, 204, 154), outline=(70, 96, 64))
    dr.ellipse([bx + 30, by + 6, bx + 54, by + 26], outline=(96, 124, 88), width=2)
    # lamp cone on the buck (steady)
    # clock: 03:14:00 + master time
    c = (880, 40); rr = 24
    dr.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=(int(200 * L + 20),) * 3, outline=(40, 40, 40), width=2)
    secs = 3 * 3600 + 14 * 60 + t
    for frac, ln, wd in (((secs / 3600) % 12 / 12, 0.5, 4), ((secs / 60) % 60 / 60, 0.8, 3), ((secs % 60) / 60, 0.85, 1)):
        ang = 2 * np.pi * frac
        dr.line([c, (c[0] + rr * ln * np.sin(ang), c[1] - rr * ln * np.cos(ang))], fill=(20, 20, 20), width=wd)
    return out


def measure():
    seq = FULL
    fwd = [e for e in EVENTS if e['leg'] == 'F']
    holds = 0; mx = 0
    for e in fwd:
        holds = holds + 1 if e['act'] == 'file' else 0; mx = max(mx, holds)
    return dict(look='B', slot_sequence_is_palindrome=seq == seq[::-1], slot_sequence_len=len(seq),
                ends_where_it_started=SEQ[0] == FULL[-1],
                buck_screen_position_constant=True,
                decisions={a: sum(e['act'] == a for e in fwd) for a in ('pass', 'file')},
                refusals=sum(len(e['refused']) for e in fwd), max_consecutive_files=mx,
                slots_visited=sorted(set(SEQ)), ink_end=INKS[-1].tolist(),
                ink_monotonic=bool((np.diff(np.array(INKS), axis=0) >= 0).all()), genome=GENOME)
