"""OUL:ouinpo proof for film 11 -- six top-level functions, in source order, whose initials spell OWNERS.
Every one runs on the entry path (render) and performs a declared part of the cell's behaviour.
Reader 1 (the interpreter) gets a frame; reader 2 (a human) reads the declarations down the left margin."""
import ast, inspect, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/user/moto/scion/the-accountability-sink/sweep')
import harness as h

ROLES = [("farmer", "The farmer raised the cattle"), ("butcher", "the butcher made the cut"),
         ("chef", "The chef prepared the dinner"), ("owner", "Warren owned the hut")]


def obtain_line(c):
    """O: the measured lyric line at t and the line start times of each role's clause."""
    lines = [l for l in h.CUES['11']['lines'] if l.get('timed')]
    t0 = {}
    for r, k in ROLES:  # clause onset = line t0 + character fraction of the clause x line duration
        l = next(l for l in lines if k.lower() in l['text'].lower())
        t0[r] = l['t0'] + l['text'].lower().index(k.lower()) / len(l['text']) * (l['t1'] - l['t0'])
    return c['lyric'] or '', t0


def weigh_hands(c, t0):
    """W: each role's weight = mean master RMS over the first beat of its clause (measured)."""
    beat = 60.0 / c['tempo']; hs = c['hop_s']; r = c['rms_curve']
    return {k: float(r[int(v / hs):int((v + beat) / hs)].mean()) for k, v in t0.items()}


def note_receipts(w):
    """N: receipt chain -- each receipt names its predecessor; the owner's receipt carries no material."""
    chain, prev = [], 'GENESIS'
    for k, _ in ROLES:
        mat = 0.0 if k == 'owner' else w[k]
        rid = f"{k[:2].upper()}{int(w[k]*1000):03d}"
        chain.append(dict(role=k, id=rid, prev=prev, material=mat)); prev = rid
    return chain


def empty_plate(chain, img):
    """E: draw the plate; material arrives as rim wedges sized by measured weight; the centre stays empty."""
    d = ImageDraw.Draw(img); cx, cy, R = 380, 150, 78
    d.ellipse((cx - R, cy - R * .55, cx + R, cy + R * .55), fill=(232, 226, 210), outline=(60, 55, 50), width=2)
    d.ellipse((cx - R * .6, cy - R * .33, cx + R * .6, cy + R * .33), fill=(244, 240, 228), outline=(170, 160, 150))
    a = 200; tot = sum(x['material'] for x in chain) + 1e-9
    cols = dict(farmer=(120, 110, 90), butcher=(200, 90, 100), chef=(90, 90, 90))
    for x in chain:
        if x['material'] <= 0: continue
        sw = 160 * x['material'] / tot
        d.pieslice((cx - R, cy - R * .55, cx + R, cy + R * .55), a, a + sw, fill=cols[x['role']])
        a += sw
    d.ellipse((cx - R * .6, cy - R * .33, cx + R * .6, cy + R * .33), fill=(244, 240, 228), outline=(170, 160, 150))
    return img


def render_source(img):
    """R: print this module's six declarations with their initials lit -- the second reader's text."""
    d = ImageDraw.Draw(img); f = ImageFont.truetype(h.FONT, 11); fb = ImageFont.truetype(h.FONTB, 13)
    names = [n.name for n in ast.parse(inspect.getsource(sys.modules[__name__])).body if isinstance(n, ast.FunctionDef)]
    for i, n in enumerate(names):
        y = 36 + i * 26
        d.text((12, y), 'def ', font=f, fill=(150, 150, 160))
        d.text((38, y - 2), n[0], font=fb, fill=(255, 200, 60))
        d.text((48, y), n[1:] + '(...):', font=f, fill=(200, 200, 205))
    return names


def seal_frame(c, img, names, chain):
    """S: form check (AST initials) and behaviour check (owner's receipt has zero material), stamped on frame."""
    d = ImageDraw.Draw(img); f = ImageFont.truetype(h.FONT, 10); fb = ImageFont.truetype(h.FONTB, 12)
    word = ''.join(n[0] for n in names).upper()
    form = word == 'OWNERS'; beh = chain[-1]['material'] == 0 and all(x['material'] > 0 for x in chain[:-1])
    d.text((12, 8), f'ast initials: {word}   form {"PASS" if form else "FAIL"}   behaviour {"PASS" if beh else "FAIL"}',
           font=fb, fill=(120, 230, 140) if form and beh else (255, 90, 80))
    for i, x in enumerate(chain):
        d.text((200, 36 + i * 14), f"{x['id']} <- {x['prev']}  mat={x['material']:.3f}", font=f, fill=(210, 200, 180))
    lyr = c['lyric'] or ''
    d.text((12, 250), lyr[:80], font=f, fill=(235, 205, 140))
    return dict(word=word, form=form, behaviour=beh)


class Entry:  # entry path is a class, so the module's only top-level defs are the six acrostic ones
  @staticmethod
  def run(c):
    lyric, t0 = obtain_line(c)
    w = weigh_hands(c, t0)
    chain = note_receipts(w)
    img = Image.new('RGB', (h.W, h.H), (20, 20, 26))
    empty_plate(chain, img)
    names = render_source(img)
    res = seal_frame(c, img, names, chain)
    return np.asarray(img), res, w


render = Entry.run
