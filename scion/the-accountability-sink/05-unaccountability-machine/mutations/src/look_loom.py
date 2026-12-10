"""LOOK II · THE LEDGER LOOM (S111 x IOW:S047 Jacquard loom). Album motif:
the paper strip as ledger (film 03).

Mechanism: a Jacquard compiler and a damask weave simulator, driven by
archive footage and wired through the homeostat.
  1. PATTERN (the card). Every video frame is one pick. The pick's pattern
     row is one row of an archive frame (The Electrician, 1942, hands lacing
     relay wiring; real frames), raster-scanned: row = pick mod 140, frame =
     the frame at the pick's time. The row is ordered-dithered into figure /
     ground and compiled into a loom-legal damask: figure = warp-faced
     5-end satin, ground = weft-faced 5-end satin, so no float exceeds 4.
     The card (left, the paper strip) is punched with that program.
  2. WIRING (the homeostat). The 200 hooks are four blocks of 50, one per
     unit. Unit i's uniselector position is a cyclic re-wiring of its block
     (shift = 7 * (pos - pos at the tile's start) mod 50; the wiring is re-threaded by hand at each tile, as a loom-wright would). When a relay steps, the block's figure tears
     sideways in the cloth, and a red weft marks the pick.
  3. CLOTH (right). What the machine actually wove. The card is the claim;
     the cloth is the execution (S080). Steps are counted on both.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import homeo
from mcommon import W, H, FPS, NFR, font, clip_at

SHOT = "fb98eb71-ef18-5a08-be92-1458c20d46f2"
SHOT2 = "51f9f132-8978-570f-8d63-38b04dd63e49"      # odd tiles: hand at a lamp/jack panel


def tile_shot(p):
    return SHOT if (p // ROWS) % 2 == 0 else SHOT2
NW, BLK, ROWS = 200, 50, 140
TW, PH = 3, 3                      # warp thread width px, pick height px
CX0 = 330                          # cloth left
FELL = 450                         # y of the fell line
CARD_X0, CARD_H, CARD_GAP = 24, 9, 2
SHIFT = 7
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0
GENOME = dict(warps=NW, blocks="4 x 50 hooks", rows_per_image=ROWS, weave="damask: 5-end satin, warp-faced figure / weft-faced ground",
              max_float=4, wiring="cyclic shift 7*(pos - pos at tile start) mod 50 per block", dither="4x4 Bayer", source=[SHOT[:8], SHOT2[:8]])


def satin(p, j, warp_face):
    """5-end satin, move 2. warp_face: warp up except 1 in 5; else warp down except 1 in 5."""
    tie = ((j * 2 - p) % 5) == 0
    return ~tie if warp_face else tie


class Loom:
    def __init__(self):
        self.r = homeo.run()
        self.card = {}; self.cloth = {}; self.red = {}

    def pick(self, p):
        if p in self.cloth:
            return
        t = p / FPS
        t_tile = (p - p % ROWS) / FPS                                   # one still per ROWS picks
        fr = clip_at(tile_shot(p), t_tile)                                      # 240x320 grey
        row = int((p % ROWS) / ROWS * 240)
        g = fr[max(0, row - 1):row + 2].mean(0)                         # 320 px
        g = np.interp(np.linspace(20, 300, NW), np.arange(320), g)      # crop sides
        lo, hi = np.percentile(fr[:, 20:300], [8, 92])
        g = np.clip((g - lo) / (hi - lo + 1e-6), 0, 1)
        fig = g > BAYER[p % 4, np.arange(NW) % 4]
        j = np.arange(NW)
        card = np.where(fig, satin(p, j, True), satin(p, j, False))   # the punched program
        s = min(p * homeo.SUB, len(self.r["pos"]) - 1)
        pos = self.r["pos"][s]
        s0 = min((p - p % ROWS) * homeo.SUB, len(self.r["pos"]) - 1)
        pos0 = self.r["pos"][s0]                    # wiring re-threaded at each tile start
        wired = card.copy()
        for b in range(4):
            sh = (SHIFT * (pos[b] - pos0[b])) % BLK
            wired[b * BLK:(b + 1) * BLK] = np.roll(card[b * BLK:(b + 1) * BLK], sh)
        stepped = [st["unit"] for st in self.r["steps"] if p / FPS <= st["t"] < (p + 1) / FPS]
        self.card[p] = card; self.cloth[p] = wired; self.red[p] = stepped

    def render(self, f, hud=True):
        r = self.r
        for p in range(max(0, f - ROWS - 2), f + 1):
            self.pick(p)
        im = Image.new("RGB", (W, H), (22, 20, 18))
        a = np.array(im, np.float32)
        # ---- cloth: rows above the fell, newest at the fell
        npk = (FELL - 30) // PH
        warp_c = np.array([222, 210, 182], np.float32)
        weft_c = np.array([46, 58, 84], np.float32)
        red_c = np.array([176, 40, 30], np.float32)
        wsh = 0.62 + 0.38 * np.sin(np.linspace(0.15, np.pi - 0.15, TW)) ** 0.7    # across a warp
        psh = 0.55 + 0.45 * np.sin(np.linspace(0.2, np.pi - 0.2, PH)) ** 0.7      # across a weft
        for k in range(npk):
            p = f - k
            if p < 0:
                break
            y0 = FELL - (k + 1) * PH
            up = self.cloth[p]
            rowimg = np.zeros((PH, NW * TW, 3), np.float32)
            wc = np.tile(weft_c, (NW, 1))
            for b in self.red[p]:
                wc[b * BLK:(b + 1) * BLK] = red_c
            for x in range(TW):
                cols = slice(x, NW * TW, TW)
                for y in range(PH):
                    rowimg[y, cols] = np.where(up[:, None], warp_c * wsh[x], wc * psh[y])
            a[y0:y0 + PH, CX0:CX0 + NW * TW] = rowimg
        # ---- unwoven warp below the fell: shed open on current pick
        up = self.cloth[f]
        for x in range(TW):
            cols = np.arange(NW) * TW + CX0 + x
            for y in range(FELL + 2, H - 40):
                a[y, cols] = np.where(up[:, None], warp_c * wsh[x] * 0.95, warp_c * wsh[x] * 0.55)
        a[FELL:FELL + 2, CX0 - 6:CX0 + NW * TW + 6] = (140, 120, 80)           # reed / fell
        # ---- the card chain (paper strip ledger)
        nc = (FELL - 30) // (CARD_H + CARD_GAP)
        for k in range(nc):
            p = f - k
            if p < 0:
                break
            y1 = FELL - k * (CARD_H + CARD_GAP); y0 = y1 - CARD_H
            a[y0:y1, CARD_X0:CARD_X0 + 252] = (208, 192, 150) if not self.red[p] else (214, 186, 140)
            c = self.card[p]
            for hrow in range(2):
                for j in range(100):
                    if c[hrow * 100 + j]:
                        xx = CARD_X0 + 4 + int(j * 2.44); yy = y0 + 1 + hrow * 4
                        a[yy:yy + 3, xx:xx + 2] = (30, 26, 22)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        fs = font(10); fb = font(12, bold=True)
        for k in range(nc):                                   # red-pencil ledger entries
            p = f - k
            if p < 0:
                break
            if self.red[p]:
                y1 = FELL - k * (CARD_H + CARD_GAP)
                s = min(p * homeo.SUB, len(r["pos"]) - 1)
                txt = " ".join("U%d>%02d" % (b + 1, r["pos"][s][b]) for b in self.red[p])
                d.text((CARD_X0 + 254, y1 - 12), txt, font=fs, fill=(214, 60, 44))
        if hud:
            s = min(f * homeo.SUB, len(r["pos"]) - 1)
            d.text((CARD_X0, 8), "CARD  (the claim: what was punched)", font=fb, fill=(220, 206, 170))
            d.text((CX0, 8), "CLOTH  (the execution: what the wiring wove)", font=fb, fill=(220, 206, 170))
            for b in range(4):
                x0 = CX0 + b * BLK * TW
                d.line([x0, 26, x0, FELL + 30], fill=(80, 70, 56) if b else (22, 20, 18), width=1)
                xv = r["x"][s, b]; ok = abs(xv) < homeo.B
                cx = x0 + BLK * TW // 2
                d.line([x0 + 6, H - 22, x0 + BLK * TW - 6, H - 22], fill=(90, 84, 70), width=1)
                bx = cx + homeo.B * (BLK * TW / 2 - 8)
                d.line([cx - (bx - cx), H - 27, cx - (bx - cx), H - 17], fill=(150, 140, 110))
                d.line([bx, H - 27, bx, H - 17], fill=(150, 140, 110))
                nx = cx + xv * (BLK * TW / 2 - 8)
                d.polygon([(nx, H - 24), (nx - 5, H - 34), (nx + 5, H - 34)], fill=(236, 230, 210) if ok else (214, 60, 44))
                d.text((x0 + 4, H - 14), "U%d pos%02d" % (b + 1, r["pos"][s, b]), font=fs, fill=(170, 160, 130))
            nst = sum(1 for st in r["steps"] if st["t"] <= f / FPS)
            d.text((CARD_X0, H - 34), "pick %04d  steps %d" % (f, nst), font=fs, fill=(170, 160, 130))
            d.text((CARD_X0, H - 20), "row %03d of still %s @%.2fs" % (f % ROWS, tile_shot(f)[:8], (f - f % ROWS) / FPS), font=fs, fill=(130, 122, 100))
        return im
