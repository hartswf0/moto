"""LOOK B - THE SECTION (time is depth).

Mechanism: an excavation section drawn in code.  The song deposits sediment: while a
context is the top of the stack it accrues thickness (16 px x sqrt(seconds on top)), and its
material is a SLIT-SCAN of its archive shot (one scan line per film frame, so the band's
depth axis is the shot's own time).  Older layers are compacted by the load above them
(thickness / (1 + load/320 px)).  Excavation (the reverse zoom) lifts the top layer out as a
slab; it flies into the Harris matrix on the right and the layers below rebound.  The
matrix keeps two formation histories side by side, as observed and as dated, and never
merges them.
"""
import functools, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import genome as G
from engrave import shot_path, to_img, blur
from look_a import font, SERIF, SERIF_B, SERIF_I, MONO, plate_ink, ROMAN

W, H = 960, 540
SW = 600                         # section width
TOP = 70                         # y of the air/ground datum at maximal stack
BASE = 520                       # bottom of section
RATE = 16.0


@functools.lru_cache(maxsize=16)
def clipframes(role, a, b, width=SW):
    """All frames of the shot in [a,b] as gray (n, hh, width), earliest first."""
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                            'stream=width,height', '-of', 'csv=p=0', shot_path(role)],
                           capture_output=True, text=True).stdout.strip().split(',')
    sw, sh = int(probe[0]), int(probe[1])
    hh = int(round(sh * width / sw / 2) * 2)
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', shot_path(role),
           '-vf', f'scale={width}:{hh},format=gray', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (width * hh)
    v = np.frombuffer(raw[:n * width * hh], np.uint8).reshape(n, hh, width).astype(np.float32) / 255
    m = int(hh * 0.04)
    return v[:, m:hh - m, :]


def sweep(role, a, b, h):
    """Sweeping-slit scan: band row j (top->bottom) is frame row j/h of the frame at time
    a + (1 - j/h)(b - a).  The shot's time runs upward (earliest at the bottom of the band),
    a static scene re-forms as a picture, anything that moves is sheared by time."""
    v = clipframes(role, a, b)
    n, fh, fw = v.shape
    j = np.arange(h)
    fr = ((1 - (j + 0.5) / h) * (n - 1)).astype(int)
    rr = ((j + 0.5) / h * fh).astype(int).clip(0, fh - 1)
    return v[fr, rr, :]


def model_rows(cid, h):
    """Schematic sediment for the model layers: the same engraved schematic as PL. V / VI,
    swept like the shots.  Explicitly drawn, not observed."""
    from look_a import _schematic
    ink = _schematic(cid)
    im = Image.fromarray(((1 - 0.8 * ink) * 255).astype(np.uint8)).resize((SW, max(2, h)), Image.BILINEAR)
    return np.asarray(im, np.float32) / 255


def layer_rows(cid, h=160):
    c = G.CTX[cid]
    if c['kind'] == 'model':
        return model_rows(cid, h)
    a, b = c['seg']
    return sweep(c['shot'], a, b, max(2, h))


def deposits(t):
    """[(cid, raw_thickness_px, t_dep)] in stack order bottom->top, plus active excavation."""
    out = []
    dep = [w for w in G.WINDOWS if w[3] > 0]
    for i, (a, b, cid, d) in enumerate(dep):
        if t < a:
            break
        nxt = dep[i + 1][0] if i + 1 < len(dep) else 1e9
        on_top = max(0.0, min(t, nxt) - a)
        out.append([cid, RATE * math.sqrt(on_top), a])
    return out


def interface_wave(cid, x):
    k = G.CTX[cid]['k']
    return 3.5 * np.sin(x / (37 + 9 * k) + k) + 2.0 * np.sin(x / (11 + 2 * k) + 2 * k)


def tone(rows, h, seed):
    """Map scan rows to a band of height h (rows = film time), sepia-toned sediment."""
    n = rows.shape[0]
    idx = (np.arange(h) * n / max(h, 1)).astype(int) % n
    band = rows[idx]
    rng = np.random.default_rng(seed)
    band = band * 0.85 + 0.15 * blur(rng.random(band.shape).astype(np.float32), 0.7)
    lo, hi = np.percentile(band, 3), np.percentile(band, 97)
    band = np.clip((band - lo) / max(1e-3, hi - lo), 0, 1)
    rgb = np.stack([0.20 + 0.72 * band, 0.13 + 0.62 * band, 0.08 + 0.48 * band], -1)
    return rgb


def house_find(size):
    """The 'find' in C1: the engraved little house cut out of PL. I."""
    from look_a import plate_ink
    from engrave import paper
    ink = plate_ink('C1', G.CTX['C1']['at'])
    im = to_img(paper(ink, ink_rgb=(0.12, 0.07, 0.05)))
    im = im.crop((0, 120, 960, 400))
    return im.resize((size, int(size * 280 / 960)), Image.LANCZOS)


def render(t):
    img = Image.new('RGB', (W, H), (24, 21, 19))
    arr = np.asarray(img, np.float32) / 255
    arr = arr.copy()
    deps = deposits(t)
    stack, active = G.state(t)
    exc_done = [c for c in G.excavated(t) if not (active and active[0] == c)]
    lifting = active[0] if (active and active[1] < 0) else None
    u = active[2] if lifting else 0.0
    present = [d for d in deps if d[0] not in exc_done]
    # compaction: load above each layer (the lifting slab weighs less as it rises)
    th = []
    for i, (cid, r, ta) in enumerate(present):
        load = 0.0
        for cj, rj, _ in present[i + 1:]:
            load += rj * ((1 - G.smooth(u)) if cj == lifting else 1.0)
        th.append(r / (1 + load / 320.0))
    total = sum(th)
    avail = BASE - TOP
    sc = avail / max(total, 1)          # the section is framed to its own depth
    th = [x * sc for x in th]
    xs = np.arange(SW)
    y_bottom = np.full(SW, float(BASE))
    bands = []
    for (cid, r, ta), h in zip(present, th):
        y_top = y_bottom - h + (interface_wave(cid, xs) if h > 6 else 0)
        bands.append((cid, y_top.copy(), y_bottom.copy(), h, ta))
        y_bottom = np.minimum(y_bottom, y_top)
    # air above the surface: dark, with the press-bed grain
    for cid, yt, yb, h, ta in bands:
        if h < 1:
            continue
        hh = int(math.ceil(yb.max() - yt.min())) + 2
        rows = layer_rows(cid, hh)
        tex = tone(rows, hh, G.CTX[cid]['k'])
        y0 = int(math.floor(yt.min()))
        if cid == lifting:
            # the slab rises and travels toward its matrix node, shrinking
            continue
        for x in range(0, SW):
            a, b = int(yt[x]), int(yb[x])
            a = max(a, 0); b = min(b, H)
            if b > a:
                arr[a:b, x] = tex[a - y0:b - y0, x]
    img = to_img(arr)
    d = ImageDraw.Draw(img)
    # interface lines (engraved), context labels, depth (deposit time) ruler
    for cid, yt, yb, h, ta in bands:
        if cid == lifting or h < 1:
            continue
        d.line(list(zip(xs[::4].tolist(), yt[::4].tolist())), fill=(18, 10, 6), width=2)
        ym = float(np.mean(yt) + h / 2)
        c = G.CTX[cid]
        d.ellipse([SW - 40, ym - 11, SW - 18, ym + 11], fill=(236, 226, 204), outline=(18, 10, 6), width=2)
        d.text((SW - 36, ym - 7), cid[1:], font=font(SERIF_B, 13), fill=(18, 10, 6))
        d.text((10, float(np.mean(yt)) + 2), f"{ta:6.2f} s", font=font(MONO, 10), fill=(250, 235, 205))
        if h > 22:
            tag = f"{c['name']} - {'slit-scan of archive shot' if c['kind']=='obs' else 'SCHEMATIC, not observed'}"
            tw = d.textlength(tag, font=font(SERIF_I, 12))
            d.rectangle([64, ym - 8, 68 + tw, ym + 8], fill=(24, 21, 19))
            d.text((66, ym - 8), tag, font=font(SERIF_I, 12), fill=(236, 220, 190))
    # the find in C1
    if bands and bands[0][0] == 'C1' and bands[0][3] < 90:
        cid, yt, yb, h, ta = bands[0]
        fs = 120
        f = house_find(fs)
        fx = SW // 2 - f.width // 2
        fy = int(np.mean(yb) - min(h, 300) / 2 - f.height / 2)
        fy = max(fy, int(yt.min()) + 2)
        img.paste(f, (fx, fy))
        d.rectangle([fx - 1, fy - 1, fx + f.width, fy + f.height], outline=(240, 220, 180), width=1)
        d.text((fx, fy + f.height + 2), 'find: the little house (C1)', font=font(SERIF_I, 11), fill=(250, 235, 205))
    # matrix panel
    panel = matrix_panel(t)
    img.paste(panel, (SW, 0))
    d = ImageDraw.Draw(img)
    # lifting slab, drawn last: rises out of the section toward its node in the panel
    if lifting:
        cid = lifting
        r = [x for x in deps if x[0] == cid][0][1]
        hh = max(8, int(r * sc))
        tex = to_img(tone(layer_rows(cid, hh), hh, G.CTX[cid]['k']))
        e = G.smooth(u)
        top_y = (bands[-1][1].min() if bands else TOP)
        tgt = node_pos(cid)
        sx = 1 - 0.78 * e
        w2, h2 = max(4, int(SW * sx)), max(3, int(hh * sx))
        slab = tex.resize((w2, h2))
        x = int((1 - e) * 0 + e * (SW + tgt[0] - w2 / 2))
        y = int((1 - e) * (top_y - 4) + e * (tgt[1] - h2 / 2) - 60 * math.sin(math.pi * e))
        sh = Image.new('L', (w2, h2), 0)
        img.paste((0, 0, 0), (x + 8, y + 10, x + 8 + w2, y + 10 + h2))
        img.paste(slab, (x, y))
        d.rectangle([x, y, x + w2, y + h2], outline=(250, 230, 190), width=2)
        d.text((x + 6, y - 16), f"{cid} lifted at {[w for w in G.WINDOWS if w[2]==cid and w[3]<0][0][0]:.2f} s",
               font=font(MONO, 11), fill=(250, 230, 190))
    d.text((10, 8), 'SECTION  - time is depth - read upward', font=font(SERIF_B, 15), fill=(236, 220, 190))
    d.text((10, 28), f'master {t:7.2f} s   compaction 1/(1+load/320px)', font=font(MONO, 10), fill=(190, 175, 150))
    return img


def node_pos(cid):
    k = G.CTX[cid]['k']
    return (96, 470 - (k - 1) * 70)


def matrix_panel(t):
    pw = W - SW
    p = Image.new('RGB', (pw, H), (236, 226, 204))
    d = ImageDraw.Draw(p)
    d.rectangle([0, 0, pw - 1, H - 1], outline=(40, 25, 20), width=3)
    d.text((14, 8), 'HARRIS MATRIX', font=font(SERIF_B, 18), fill=(30, 18, 12))
    d.text((14, 30), 'formation as OBSERVED (left)  vs  as DATED (right)', font=font(SERIF_I, 12), fill=(60, 40, 30))
    M = G.harris(t)
    stack, active = G.state(t)
    exc = G.excavated(t)
    for (a, b) in M['obs']:
        (xa, ya), (xb, yb) = node_pos(a), node_pos(b)
        d.line([(xa, ya + 22), (xb, yb - 22)], fill=(30, 18, 12), width=3)
    for c in G.CONTEXTS:
        cid = c['id']
        if cid not in M['nodes']:
            continue
        x, y = node_pos(cid)
        model = c['kind'] == 'model'
        thumb = to_img(tone(layer_rows(cid, 40), 40, c['k'])).resize((150, 40))
        p.paste(thumb, (x - 75, y - 20))
        removed = cid in exc
        d.rectangle([x - 76, y - 21, x + 76, y + 21], outline=(30, 18, 12), width=1 if model else 3)
        if removed:
            d.rectangle([x - 76, y - 21, x + 76, y + 21], outline=(150, 25, 20), width=2)
        d.rectangle([x - 76, y + 6, x + 76, y + 21], fill=(236, 226, 204))
        lab = f"{cid} {c['name'][:22]}"
        d.text((x - 72, y + 6), lab, font=font(MONO, 10), fill=(30, 18, 12))
        if removed:
            ta = [w for w in G.WINDOWS if w[2] == cid and w[3] < 0][0][0]
            d.rectangle([x - 40, y - 19, x + 74, y - 5], fill=(150, 25, 20))
            d.text((x - 37, y - 19), f"EXCAVATED {ta:.2f}", font=font(MONO, 10), fill=(255, 235, 215))
    # dated history column
    d.text((206, 70), 'DATED', font=font(SERIF_B, 12), fill=(150, 25, 20))
    dated = [('C2', 'parable, c. AD 30-90'), ('C1', 'house, 1958')]
    for i, (cid, lab) in enumerate(dated):
        if cid not in M['nodes']:
            continue
        y = 130 - i * 56 + 40
        d.rectangle([200, y - 14, 352, y + 14], outline=(150, 25, 20), width=2)
        d.text((206, y - 7), f"{cid} {lab}", font=font(SERIF_I, 11), fill=(150, 25, 20))
    if 'C1' in M['nodes'] and 'C2' in M['nodes']:
        d.line([(275, 156), (275, 128)], fill=(150, 25, 20), width=2)
        d.text((200, 196), 'C1 above C2 by date;\nC2 above C1 as deposited.\nmerged -> cycle ' +
               '>'.join(M['merged_cycle'] or []) + '\nkept as two histories', font=font(SERIF_I, 11), fill=(150, 25, 20))
    d.text((14, H - 22), f"observed order acyclic: {M['acyclic']}   transitive-reduced edges: {len(M['obs'])}",
           font=font(MONO, 9), fill=(30, 18, 12))
    return p


def describe(t):
    stack, active = G.state(t)
    if active and active[1] < 0:
        return f"EXCAVATE {active[0]}: slab lifts into the matrix, layers below rebound"
    deps = deposits(t)
    exc = G.excavated(t)
    if exc:
        return f"EXPOSED {stack[-1]} after {len(exc)} excavations; rebound; slabs kept in matrix"
    top = deps[-1]
    return f"DEPOSIT {top[0]} accruing on top for {t - top[2]:.2f} s: sweeping-slit sediment"
