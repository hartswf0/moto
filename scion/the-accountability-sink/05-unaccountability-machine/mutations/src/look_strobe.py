"""LOOK III · THE BLIND PLATE (S111 x IOW:S081 Marey chronophotographic gun).
Album motif: the press flash that never shows the man (film 12).

Mechanism: an optical + sampling model.
  * The homeostat's four needles (homeo.simulate) carry a 12 Hz relay
    chatter (homeo.chatter). They are lit by a white flash 12 times a
    second (Marey's rate) and recorded on one fixed plate that keeps a
    decaying memory (x0.85 per exposure): chronophotography.
  * The operator (S080) chose the shutter phase: a 1-D solver picks the
    phase delta that minimises sum_i sin^2(2 pi 12 delta + phi_i). At
    12 exposures/s the 12 Hz chatter aliases to a constant: on the plate the
    machine is calm. The viewer, outside the plate, sees the needles
    motion-blurred over each 1/24 s with the chatter in them.
  * The operator's hands are real archive footage (hands only), lit only by
    a red safelight. The plate has the spectral sensitivity of a blue-
    sensitive 1880s dry plate (r,g,b = 0.02, 0.25, 1.0), and is developed
    through a Hurter-Driffield curve with an inertia point: exposure below
    it leaves no density. The hands' light DOES reach the plate (measured
    share of exposure), but never crosses the threshold (measured share of
    developed density = 0). The flash fires, the man is in the room, and the
    record cannot see him.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import homeo
from mcommon import W, H, FPS, LINES, font, clip_at, HANDS

RATE = 12.0
DECAY = 0.85
SENS = np.array([0.02, 0.25, 1.0])          # blue-sensitive dry plate (perceptual model, stated)
SAFELIGHT = np.array([0.95, 0.10, 0.02])
MEMORY_S = 3.0
E_INERTIA, GAMMA = 0.12, 1.6        # Hurter-Driffield toe: exposure below inertia develops no density
DIALS = [(150 + i * 220, 300) for i in range(4)]
RAD = 92
HSHOTS = list(HANDS.keys())
GENOME = dict(rate_hz=RATE, plate_decay=DECAY, plate_sensitivity_rgb=SENS.tolist(), safelight_rgb=SAFELIGHT.tolist(),
              chatter_hz=homeo.CHAT_HZ, viewer_blur_subsamples=10, cut="hands shot changes on each timed lyric onset")


def solve_phase(phi):
    d = np.arange(0, 1 / RATE, 1 / 2400.0)
    cost = (np.sin(2 * np.pi * homeo.CHAT_HZ * d[:, None] + phi[None, :]) ** 2).sum(1)
    return float(d[np.argmin(cost)]), float(cost.min()), float(cost.max())


def hands_at(t):
    """Data-driven edit: the hidden feed cuts on every timed lyric onset."""
    k = sum(1 for l in LINES if l["t0"] <= t)
    sid = HSHOTS[k % len(HSHOTS)]
    t0 = max([l["t0"] for l in LINES if l["t0"] <= t], default=0.0)
    return sid, clip_at(sid, t - t0)


def needle_ends(i, th):
    cx, cy = DIALS[i]
    a = math.radians(th * 70)
    return (cx, cy), (cx + RAD * math.sin(a), cy - RAD * math.cos(a))


def needle_layer(thetas, width=3):
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for i, th in enumerate(thetas):
        (cx, cy), (tx, ty) = needle_ends(i, th)
        d.line([cx, cy, tx, ty], fill=255, width=width)
    return np.array(im, np.float32) / 255.0


def hands_layer(t):
    sid, fr = hands_at(t)
    im = Image.fromarray((fr * 255).astype(np.uint8)).resize((W, int(W * 0.75)), Image.BILINEAR)
    a = np.array(im, np.float32)[90:90 + H] / 255.0
    return sid, a


def develop(E):
    """H&D characteristic curve: density = GAMMA * log10(E / E_INERTIA), clipped to [0, 1]."""
    return np.clip(GAMMA * np.log10(np.maximum(E, 1e-6) / E_INERTIA), 0, 1)


class Plate:
    def __init__(self):
        self.r = homeo.run()
        self.delta, self.cmin, self.cmax = solve_phase(self.r["phi"])
        self.stats = []

    def theta_sub(self, s_idx):
        s_idx = np.clip(np.asarray(s_idx), 0, len(self.r["x"]) - 1)
        return self.r["x"][s_idx] + homeo.chatter(self.r, s_idx)

    def plate_at(self, t):
        """Plate exposure (H,W) after all exposures up to t, and the hands' share."""
        k1 = int(math.floor((t - self.delta) * RATE))
        k0 = max(0, k1 - int(MEMORY_S * RATE))
        P = np.zeros((H, W), np.float32); Ph = 0.0; Pn = 0.0
        Pn_img = np.zeros((H, W), np.float32)
        for k in range(k0, k1 + 1):
            te = k / RATE + self.delta
            s = int(round(te / homeo.DT))
            th = self.theta_sub([s])[0]
            nl = needle_layer(th, width=2)
            _, hl = hands_layer(te)
            flash = 1.0
            e_needle = nl * flash * SENS.sum() / 3 * 0.55             # white flash on bright needles
            e_hands = hl * float(SAFELIGHT @ SENS) / 3 * 0.55         # safelight on the hands
            P = P * DECAY + e_needle + e_hands
            Pn_img = Pn_img * DECAY + e_needle
            Pn = Pn * DECAY + float(e_needle.sum()); Ph = Ph * DECAY + float(e_hands.sum())
        self.Pn_only = Pn_img
        return P, Ph / (Ph + Pn + 1e-9)

    def render(self, f, hud=True, inset=True):
        t = f / FPS
        r = self.r
        s0 = int(f * homeo.SUB)
        subs = np.arange(s0, s0 + homeo.SUB)
        ths = self.theta_sub(subs)                            # (10,4) true motion in this frame
        blur = np.mean([needle_layer(th, width=3) for th in ths], axis=0)
        sid, hl = hands_layer(t)
        P, share = self.plate_at(t)
        D = develop(P); Dn = develop(self.Pn_only)
        dshare = float(np.abs(D - Dn).sum() / (D.sum() + 1e-9))
        hmax = float((P - self.Pn_only).max())
        off = int(((self.Pn_only <= 0) & (D > 0)).sum())      # density where no needle light ever fell
        on = float((D - Dn)[Dn > 0].sum() / (Dn[Dn > 0].sum() + 1e-9))
        # viewer's picture: red safelit room + motion-blurred needles + the plate's silver
        room = hl[..., None] * SAFELIGHT[None, None, :] * 0.30
        dial = np.zeros((H, W), np.float32)
        dim = Image.new("L", (W, H), 0); dd = ImageDraw.Draw(dim)
        for i, (cx, cy) in enumerate(DIALS):
            dd.arc([cx - RAD - 8, cy - RAD - 8, cx + RAD + 8, cy + RAD + 8], 200, 340, fill=90, width=2)
            for sg in (-1, 1):
                (_, _), (bx, by) = needle_ends(i, sg * homeo.B)
                dd.line([bx, by, cx + (bx - cx) * 1.12, cy + (by - cy) * 1.12], fill=150, width=2)
            dd.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=120)
        dial = np.array(dim, np.float32) / 255.0
        plate = D
        silver = np.array([0.80, 0.88, 1.0])
        img = room + dial[..., None] * np.array([0.55, 0.22, 0.18]) + blur[..., None] * np.array([0.75, 0.35, 0.30]) \
            + plate[..., None] * silver
        flash_now = math.floor((t + 1 / FPS - self.delta) * RATE) > math.floor((t - self.delta) * RATE)
        if flash_now:
            img = img * 1.04 + 0.015
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        fs = font(11); fb = font(12, bold=True)
        if inset:
            th = Image.fromarray((np.clip(D, 0, 1) * 255).astype(np.uint8)).resize((192, 108), Image.BILINEAR)
            th = Image.merge("RGB", [th.point(lambda v: v * 0.85), th.point(lambda v: v * 0.92), th])
            im.paste(th, (W - 204, H - 132))
            d.rectangle([W - 205, H - 133, W - 11, H - 23], outline=(150, 160, 180))
            d.text((W - 204, H - 20), "THE RECORD: plate only", font=fs, fill=(170, 180, 200))
        if hud:
            for i, (cx, cy) in enumerate(DIALS):
                d.text((cx - 40, cy + 16), "U%d pos%02d" % (i + 1, r["pos"][min(s0, len(r['pos']) - 1), i]), font=fs, fill=(200, 120, 110))
            d.text((12, 10), "PLATE  12 exp/s  phase %.1f ms (operator's choice)  decay %.2f" % (self.delta * 1000, DECAY),
                   font=fb, fill=(200, 210, 230))
            d.text((12, 28), "hands: %.0f%% of the light; peak %.3f < inertia %.2f; %d px of image where no needle shone; +%.0f%% on traces" %
                   (100 * share, hmax, E_INERTIA, off, 100 * on), font=fs, fill=(200, 120, 110))
            d.text((12, H - 20), "t %.2f s   hidden feed %s (hands only)" % (t, sid[:8]), font=fs, fill=(150, 90, 84))
        self.stats.append(dict(f=f, t=t, exposure_share=share, density_share=dshare, hands_peak=hmax,
                               hand_px_off_trace=off, hand_gain_on_trace=on))
        return im
