"""LOOK A  "THE MUTUAL WINDOW" (lead MESA:M1 + PAE:002, regime made literal).

Mechanism: a frontal leaded triptych that never moves. Per-piece gains come
from the light timeline; Reiniger puppets stand in front of the glass and are
coupled to it by a fixed point (common.couple): the puppet is visible only on
lit glass, and the glass changes only where a visible puppet stands. Broken
pieces lay their light at the foot of the window.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import glass as G
import timeline as T
import common as C

NAME = 'A  The Mutual Window'


def floor_spill(E):
    w = G.cut()
    win = E[30:430]
    small = np.asarray(Image.fromarray(np.clip(win * 120, 0, 255).astype(np.uint8)).resize((G.W, 100), Image.BOX)).astype(np.float32) / 120
    small = small[::-1]
    out = np.zeros_like(E)
    out[440:540] = small
    return C.blur(out, 10)


def render(t, puppets=True, info=None, ghost=False):
    w = G.cut()
    g, broken, flare = T.light(t)
    items = T.stage(t) if puppets else []
    masks = T.draw_items(items)
    g2, L, it, touch = C.couple(g, masks['window'])
    E = C.glass_emission(g2, T.backlight(t))
    bloom = 0.30 * C.blur(E, 10) + 0.45 * C.blur(E, 48)
    img = np.repeat(C.stone()[..., None], 3, 2) + bloom
    fl = 0.20 * floor_spill(E) + C.deposit_layer(t)
    img[440:] += fl[440:]
    glassm = w.inside & ~w.lead
    img[glassm] = E[glassm] + 0.25 * bloom[glassm]
    img[w.lead] = C.LEAD_RGB
    # window-plane puppets: visible only on lit glass
    litpx = (g2[w.label] >= C.LIT) & glassm
    vis = masks['window'] * litpx
    if ghost:   # measurement twin: identical light, occlusion skipped
        vis = vis * 0
    img = img * (1 - vis[..., None]) + vis[..., None] * (0.010 + 0.006 * img)
    # floor-plane puppets: visible only inside fallen light
    flum = fl.mean(2)
    fvis = masks['floor'] * np.clip((flum - 0.015) / 0.03, 0, 1) * (0 if ghost else 1)
    img = img * (1 - 0.97 * fvis[..., None])
    if t >= T.END:
        img[:] = 0
    if info is not None:
        info.update(iterations=it, flood=int(L.sum()), touch=int(touch.sum()),
                    vis_px=float(vis.sum()), hidden_px=float((masks['window'] * ~litpx).sum()),
                    g=g2, litpx=litpx, pmask=masks['window'])
    return C.to8(img)


if __name__ == '__main__':
    import sys
    for t in map(float, sys.argv[1:]):
        inf = {}
        Image.fromarray(render(t, info=inf)).save(f'/tmp/claude-0/s/643520473045/scratchpad/a_{t:.2f}.png')
        print(t, inf['iterations'], inf['flood'], inf['touch'], inf['vis_px'], inf['hidden_px'])
