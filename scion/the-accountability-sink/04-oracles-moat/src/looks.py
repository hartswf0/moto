"""Build everything for film 04: test sheet, motion tests, measurements.

    python3 -I src/looks.py            (from 04-oracles-moat/)

Deterministic: every random draw is seeded; no wall-clock input.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hashlib
import json
import subprocess
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import glass as G
import timeline as T
import common as C
import look_a, look_b, look_c, look_d

HERE = Path(__file__).resolve().parents[1]
LOOKS_DIR = HERE / 'looks'
OUT = HERE / 'out'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
FPS = 24

LOOKS = [
    (look_a, 'A  The Mutual Window',
     'frontal triptych; Reiniger puppets coupled to the glass by a fixed point',
     ['MESA:M1 struck light (backlight field) + PAE:002 hinged hand, thumb; hand seen only on lit glass',
      'Mutualism fixed point: moat cuts the side light, the poor man is erased piece by piece',
      'MESA:M1 hard proof: light lies at the foot in its colours; puppet seen only in fallen light']),
    (look_b, 'B  The Nave in Fog',
     'multiplane z=10/6/1.6 m, shafts in non-uniform fog, window projected on the floor',
     ['PAE:005 multiplane parallax + shafts; puppet alpha = light behind it',
      'PAE:005 focus schedule: racked to the glass on "defensible...moat"',
      'PAE:005 floor pool (one homography) + fallen light; fog holds the last glow']),
    (look_c, 'C  The Pinhole Window',
     'NEW: every leaded piece is a pinhole lens onto a shadow stage BEHIND the glass',
     ['each lit piece shows the whole play, inverted: 400 Hands of God',
      'closed pinholes: the moat stones and the cut-off lancets show no play',
      'the last open pinholes still project the play: the kneeler, inverted']),
    (look_d, 'D  The Voice-Lit Window',
     'each piece = a mel band by height; master energy held on the beat, thermal lag',
     ['MESA:M1 light as actor: the shouted line lights the upper registers',
      'moat as a gate: side lancets go deaf, only the centre still hears',
      'piano-only registers through the glass that is left']),
]


def _font(path, size):
    return ImageFont.truetype(path, size)


def _fit(d, text, font, width):
    if d.textlength(text, font=font) <= width - 4:
        return text
    while d.textlength(text + '…', font=font) > width - 4:
        text = text[:-1]
    return text + '…'


def sheet():
    cw, ch = 440, 353          # cells crop the frame to x150-810, y10-540 (window + floor); full frames in the mp4
    left, gap, lab = 230, 10, 64
    head = 124
    Wd = left + 3 * (cw + gap) + gap
    Hd = head + 4 * (ch + lab + gap) + 40
    S = Image.new('RGB', (Wd, Hd), (14, 13, 12))
    d = ImageDraw.Draw(S)
    d.text((gap, 10), "THE ACCOUNTABILITY SINK  /  04  The Oracle's Moat  /  look test sheet", font=_font(FONTB, 24), fill=(235, 228, 210))
    d.text((gap, 44), 'Lead MESA:M1 (leaded-light monumental glass)  ·  support PAE:002 (articulated shadow theatre), PAE:005 (atmospheric multiplane)  ·  regime MUTUALISM  ·  apparatus backlit leaded glass & shadow play',
           font=_font(FONT, 13), fill=(190, 184, 170))
    d.text((gap, 64), f'Rule of every cell: the glass is cut once ({G.cut().n} pieces, src/glass.py) and never moves; only light changes. Puppets are visible only where glass is lit; glass changes only where a puppet stands.',
           font=_font(FONT, 13), fill=(190, 184, 170))
    for j, m in enumerate(T.MOMENTS):
        x = left + gap + j * (cw + gap)
        d.text((x, 88), f"{m['key']}  {m['t']:.2f} s  {m['name']}", font=_font(FONTB, 14), fill=(240, 200, 120))
        d.text((x, 104), f"{m['src']}", font=_font(FONT, 11), fill=(170, 160, 140))
    infos = {}
    for r, (mod, name, mech, prims) in enumerate(LOOKS):
        y = head + r * (ch + lab + gap)
        d.text((gap, y + 4), name, font=_font(FONTB, 16), fill=(240, 232, 214))
        words, line, yy = mech.split(), '', y + 30
        for wd in words:
            if d.textlength(line + ' ' + wd, font=_font(FONT, 12)) > left - 2 * gap:
                d.text((gap, yy), line.strip(), font=_font(FONT, 12), fill=(170, 165, 150)); yy += 16; line = ''
            line += ' ' + wd
        d.text((gap, yy), line.strip(), font=_font(FONT, 12), fill=(170, 165, 150))
        for j, m in enumerate(T.MOMENTS):
            x = left + gap + j * (cw + gap)
            info = {}
            fr = mod.render(m['t'], info=info)
            infos[(name, m['key'])] = {k: v for k, v in info.items() if isinstance(v, (int, float))}
            S.paste(Image.fromarray(fr).crop((150, 10, 810, 540)).resize((cw, ch), Image.LANCZOS), (x, y))
            ly = T.lyric_at(m['t'])
            d.text((x, y + ch + 4), _fit(d, f"{name.split()[0]} · {m['key']} · {m['t']:.2f} s · {m['lyric']}", _font(FONT, 11), cw), font=_font(FONT, 11), fill=(225, 218, 200))
            d.text((x, y + ch + 20), _fit(d, f"cues.json line @{ly['t0']:.2f}-{ly['t1']:.2f} s: {ly['text']}", _font(FONT, 10), cw), font=_font(FONT, 10), fill=(150, 146, 135))
            f10 = _font(FONT, 10)
            line, yy = '', y + ch + 34
            for wd in prims[j].split():
                if d.textlength(line + ' ' + wd, font=f10) > cw - 4:
                    d.text((x, yy), line.strip(), font=f10, fill=(240, 200, 120)); yy += 13; line = ''
                line += ' ' + wd
            d.text((x, yy), line.strip(), font=f10, fill=(240, 200, 120))
    d.text((gap, Hd - 28), 'Every pixel rendered by code in 04-oracles-moat/src (no archive footage, by design). Times: ASR word onsets (../src/asr.json) and beats (../src/beatgrids.json).',
           font=_font(FONT, 12), fill=(150, 146, 135))
    LOOKS_DIR.mkdir(exist_ok=True)
    S.save(LOOKS_DIR / 'test-sheet.jpg', quality=90)
    return infos


def _frame(args):
    which, t = args
    if which == 'A':
        info = {}
        fr = look_a.render(t, info=info)
        gh = look_a.render(t, ghost=True)
        w = G.cut()
        pm = info['pmask'] > 0.02
        glassm = w.inside & ~w.lead
        hidden = pm & ~info['litpx'] & glassm
        visible = (info['pmask'] > 0.5) & info['litpx']
        d = np.abs(fr.astype(int) - gh.astype(int)).max(2)
        lead_px = w.lead & ~pm
        return fr, dict(t=t, hidden_px=int(hidden.sum()), hidden_maxdiff=int(d[hidden].max()) if hidden.any() else 0,
                        visible_px=int(visible.sum()), visible_meandiff=float(d[visible].mean()) if visible.any() else 0.0,
                        lead_sample=fr[lead_px][:: 97].tolist() if False else None, iterations=info['iterations'],
                        flood=info['flood'])
    if which == 'C':
        v = (55 * np.sin(2 * np.pi * (t - T.MOTION[0]) / 12.0), 0.0)
        return look_c.render(t, v=v), {}
    raise ValueError(which)


def motion(which, path):
    t0, dur = T.MOTION
    n = int(round(dur * FPS))
    ts = [t0 + k / FPS for k in range(n)]
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{G.W}x{G.H}', '-r', str(FPS), '-i', '-',
           '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', str(T.ROOT / '.masters' / '04.ogg'),
           '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', str(path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    meas = []
    w = G.cut()
    lead_ref, lead_max = None, 0
    with Pool(2) as pool:
        for k, (fr, m) in enumerate(pool.imap(_frame, [(which, t) for t in ts], chunksize=4)):
            p.stdin.write(fr.tobytes())
            if m:
                meas.append(m)
            if which == 'A':
                lm = w.lead.copy()
                if lead_ref is None:
                    lead_ref = fr.copy()
                stillmask = w.lead
                # lead pixels not under any puppet in either frame
                diff = np.abs(fr.astype(int) - lead_ref.astype(int)).max(2)
                pm = None
                lead_max = max(lead_max, int(diff[stillmask & (diff < 200)].max()))
            if k in (0, n // 2, n - 1):
                Image.fromarray(fr).save(OUT / f'motion_{which}_{k:03d}.png')
    p.stdin.close(); p.wait()
    return meas, lead_max


def measurements(meas, lead_max):
    S = T.schedule()
    bt = S['break_t'][1:]
    bt = bt[np.isfinite(bt)]
    beats = T.BEATS
    per_beat = np.histogram(bt, bins=np.r_[beats, beats[-1] + 1])[0]
    mo = S['moat_t'][np.isfinite(S['moat_t'])]
    w = G.cut()
    res = dict(
        pieces=int(w.n),
        lead_px=int(w.lead.sum()),
        glass_hash=hashlib.md5(w.label.tobytes()).hexdigest(),
        moat_stones=int(len(mo)), moat_first=float(mo.min()), moat_closed=float(mo.max()), asr_moat_word=T.EV['moat'],
        breaks_max_per_beat=int(per_beat.max()), breaks_total=int(len(bt)),
        icon_breaks_from=S['icon_from'], last_piece_dark=float(bt.max() + 0.09), last_audible=T.LAST_AUDIBLE,
        motion=dict(window=list(T.MOTION), frames=len(meas) or None),
    )
    if meas:
        res['motion'].update(
            hidden_px_total=int(sum(m['hidden_px'] for m in meas)),
            hidden_maxdiff=int(max(m['hidden_maxdiff'] for m in meas)),
            visible_px_total=int(sum(m['visible_px'] for m in meas)),
            visible_meandiff=float(np.mean([m['visible_meandiff'] for m in meas if m['visible_px']] or [0])),
            lead_maxdiff_vs_frame0=int(lead_max),
            fixed_point_iterations_max=int(max(m['iterations'] for m in meas)),
        )
    return res


def main():
    OUT.mkdir(exist_ok=True)
    infos = sheet()
    measA, lead_max = motion('A', LOOKS_DIR / 'motion-test.mp4')
    motion('C', LOOKS_DIR / 'motion-test-C.mp4')
    res = measurements(measA, lead_max)
    res['sheet_md5'] = hashlib.md5((LOOKS_DIR / 'test-sheet.jpg').read_bytes()).hexdigest()
    res['cells'] = {f'{k[0]}|{k[1]}': v for k, v in infos.items()}
    (LOOKS_DIR / 'measurements.json').write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: v for k, v in res.items() if k != 'cells'}, indent=1, default=float))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'sheet':
        sheet()
    else:
        main()
