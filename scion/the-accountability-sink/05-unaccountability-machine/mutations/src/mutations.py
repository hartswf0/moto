"""Entry point for the film-05 mutation layer.

    python3 -I src/mutations.py            (from mutations/)  -> sheet + test + measures
    python3 -I src/mutations.py sheet      -> sheet only

Deterministic (seeded, no wall-clock inputs). One process; ffmpeg -threads 1.
"""
import os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import homeo
import look_sink, look_loom, look_strobe
from mcommon import MUT, MASTER, W, H, FPS, LINES, MOMENTS, TEST_T0, TEST_DUR, lyric_at, font, is_question, sha

LOOKS = [
    dict(key="I", name="THE DRIP HOMEOSTAT", graft="IOW:S026 Drip Music", motif="basement sink (10)",
         prim="2-D wave eq. + drip score; drains on relay step", mod=look_sink),
    dict(key="II", name="THE LEDGER LOOM", graft="IOW:S047 Jacquard loom", motif="paper strip ledger (03)",
         prim="damask compiler; uniselector = hook wiring", mod=look_loom),
    dict(key="III", name="THE BLIND PLATE", graft="IOW:S081 Marey chronophotographic gun", motif="press flash, no man (12)",
         prim="12 Hz alias + H&D threshold, blue plate", mod=look_strobe),
]


def make(mod):
    return {"look_sink": look_sink.Sim, "look_loom": look_loom.Loom, "look_strobe": look_strobe.Plate}[mod.__name__]()


def wrap(txt, n):
    out, line = [], ""
    for w in txt.split():
        if len(line) + len(w) + 1 > n:
            out.append(line); line = w
        else:
            line = (line + " " + w).strip()
    out.append(line)
    return out


def sheet(path):
    CW, CH, LW, HD, CAP = 400, 225, 250, 96, 46
    SW = LW + 3 * (CW + 10) + 10
    SH = HD + 3 * (CH + CAP + 10) + 34
    sh = Image.new("RGB", (SW, SH), (16, 16, 18))
    d = ImageDraw.Draw(sh)
    d.text((14, 10), "05 · THE UNACCOUNTABILITY MACHINE · MUTATION SHEET (second swarm layer)", font=font(18, bold=True), fill=(236, 230, 214))
    d.text((14, 36), "lead IOW:S111 Homeostat x one graft per row · regime HOMEOSTASIS = the same simulated 4-unit homeostat drives every cell (homeo.py)",
           font=font(12), fill=(180, 176, 164))
    d.text((14, 54), "same 3 measured moments as looks/: times inside cue spans of cues.json; every cell rendered by src/ at full 960x540, shown at 400x225",
           font=font(12), fill=(140, 138, 130))
    for j, m in enumerate(MOMENTS):
        x = LW + j * (CW + 10)
        d.text((x, HD - 16), "%s  t=%.2f s%s" % (m["key"], m["t"], "  DEFINING" if j == 2 else ""), font=font(12, bold=True),
               fill=(240, 120, 90) if j == 2 else (220, 214, 196))
    for i, L in enumerate(LOOKS):
        y = HD + i * (CH + CAP + 10)
        d.text((14, y + 4), "LOOK %s" % L["key"], font=font(16, bold=True), fill=(236, 230, 214))
        d.text((14, y + 26), L["name"], font=font(13, bold=True), fill=(236, 230, 214))
        yy = y + 50
        for lab, val in (("graft", L["graft"]), ("x lead", "IOW:S111 Homeostat"), ("motif", L["motif"]), ("primitive", L["prim"])):
            for k, ln in enumerate(wrap(val, 22)):
                d.text((14, yy), ("%-9s " % lab if k == 0 else " " * 10) + ln, font=font(11), fill=(190, 186, 172))
                yy += 15
        obj = make(L["mod"])
        for j, m in enumerate(MOMENTS):
            f = int(round(m["t"] * FPS))
            im = obj.render(f).resize((CW, CH), Image.LANCZOS)
            x = LW + j * (CW + 10)
            sh.paste(im, (x, y))
            if j == 2:
                d.rectangle([x - 2, y - 2, x + CW + 1, y + CH + 1], outline=(240, 120, 90), width=2)
            lyr = lyric_at(m["t"])
            ls = wrap('"%s"' % lyr, 62)[:2]
            for k, ln in enumerate(ls):
                d.text((x, y + CH + 4 + k * 14), ln, font=font(11), fill=(214, 206, 180))
            d.text((x, y + CH + 32), "%s %.2f s · %s" % (m["key"], m["t"], L["graft"].split()[0]), font=font(10), fill=(140, 136, 124))
    d.text((14, SH - 24), "Honesty: homeostat, wave field, weave and plate are computed (measured in MEASURES.json); 'reads as a sink / ledger / flash' is perceptual.",
           font=font(11), fill=(130, 128, 120))
    sh.save(path, quality=90)


def motion_test(path):
    L = LOOKS[0]
    obj = make(L["mod"])
    f0 = int(round(TEST_T0 * FPS)); n = int(TEST_DUR * FPS)
    tmp = os.path.join(MUT, "out", "test_noaudio.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-threads", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-threads", "1", "-pix_fmt", "yuv420p", "-crf", "20", tmp],
                         stdin=subprocess.PIPE)
    for k in range(n):
        f = f0 + k
        im = obj.render(f)
        d = ImageDraw.Draw(im)
        lyr = lyric_at(f / FPS)
        if not lyr.startswith("(after)"):                # lyric of record, timed by cues.json
            for k, ln in enumerate(wrap(lyr, 17)[:6]):
                d.text((822, 430 + k * 15), ln, font=font(12), fill=(226, 220, 196))
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-threads", "1", "-i", tmp, "-ss", "%.3f" % (f0 / FPS), "-t", "%.3f" % (n / FPS),
                    "-i", MASTER, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", path], check=True)
    os.remove(tmp)
    return f0 / FPS, n / FPS


def measures():
    r = homeo.run(); c = homeo.run("off")
    fr = slice(None, None, homeo.SUB)
    out = {}
    out["conservation_max_abs"] = float(np.abs(r["cons"]).max())
    out["steps"] = len(r["steps"]); out["drops"] = len(r["drops"])
    out["sink_final"] = float(r["S"][-1]); out["dripped_total"] = float(sum(d["vol"] for d in r["drops"]))
    for name, rr in (("homeostat", r), ("control_no_steps_no_drain", c)):
        xa = np.abs(rr["x"][fr])
        out[name] = dict(frac_frames_all_in_band=float((xa < homeo.B).all(1).mean()),
                         frac_unit_frames_in_band=float((xa < homeo.B).mean()),
                         frac_pinned=float((xa > 0.99).mean()), troughs_final=[round(float(v), 3) for v in rr["L"][-1]])
    rec = []
    for l in LINES:
        if not is_question(l["text"]):
            continue
        s0 = int(l["t0"] / homeo.DT)
        res = {}
        for name, rr in (("homeostat", r), ("control", c)):
            xa = np.abs(rr["x"][s0:])
            inb = (xa < homeo.B).all(1)
            # first time after the kick at which all needles are back in band and stay for 0.5 s
            k = None; run = 0; need = int(0.5 / homeo.DT); out_seen = False
            for i, ok in enumerate(inb):
                if not ok:
                    out_seen = True; run = 0
                else:
                    run += 1
                    if out_seen and run >= need:
                        k = i - need + 1; break
            res[name] = None if k is None else round(k * homeo.DT, 3)
        rec.append(dict(t=l["t0"], line=l["text"], recovery_s=res))
    out["question_recovery"] = rec
    # strobe: chatter on plate vs true
    P = look_strobe.Plate()
    te = np.arange(0, homeo.DT * len(r["x"]) - 0.1, 1 / look_strobe.RATE) + P.delta
    s_e = (te / homeo.DT).round().astype(int)
    ch_plate = homeo.chatter(r, s_e)
    ch_true = homeo.chatter(r, np.arange(len(r["x"])))
    # at 12 exp/s a 12 Hz chatter aliases to a constant for ANY phase; the operator's phase only
    # minimises that constant (the residual tilt). Compare with the worst phase.
    worst = te - P.delta + (np.arange(0, 1 / look_strobe.RATE, 1 / 2400.0)[np.argmax(
        (np.sin(2 * np.pi * homeo.CHAT_HZ * np.arange(0, 1 / look_strobe.RATE, 1 / 2400.0)[:, None] + r["phi"][None, :]) ** 2).sum(1))])
    ch_worst = homeo.chatter(r, np.clip((worst / homeo.DT).round().astype(int), 0, len(r["x"]) - 1))
    out["strobe"] = dict(phase_ms=P.delta * 1000, cost_min=P.cmin, cost_max=P.cmax,
                         chatter_rms_true=float(np.sqrt((ch_true ** 2).mean())),
                         chatter_exposure_to_exposure_rms_on_plate=float(np.sqrt((np.diff(ch_plate, axis=0) ** 2).mean())),
                         chatter_offset_rms_on_plate_operator_phase=float(np.sqrt((ch_plate ** 2).mean())),
                         chatter_offset_rms_on_plate_worst_phase=float(np.sqrt((ch_worst ** 2).mean())))
    hs = []
    for m in MOMENTS:
        P.render(int(round(m["t"] * FPS)))
    out["strobe"]["hands_at_moments"] = P.stats
    # loom: every step leaves a red pick; count tears
    Lm = look_loom.Loom()
    nf = int(round(MOMENTS[-1]["t"] * FPS))
    red = 0
    for p in range(nf + 1):
        Lm.pick(p); red += len(Lm.red[p])
    out["loom"] = dict(picks=nf + 1, red_block_picks=red, steps_up_to=sum(1 for s in r["steps"] if s["t"] < (nf + 1) / FPS),
                       picks_where_cloth_differs_from_card=int(sum(int((Lm.cloth[p] != Lm.card[p]).any()) for p in range(nf + 1))))
    return out


if __name__ == "__main__":
    os.makedirs(os.path.join(MUT, "out"), exist_ok=True)
    sp = os.path.join(MUT, "mutation-sheet.jpg")
    sheet(sp)
    print("sheet", sp)
    if len(sys.argv) > 1 and sys.argv[1] == "sheet":
        sys.exit()
    mp = os.path.join(MUT, "mutation-test.mp4")
    t0, dur = motion_test(mp)
    M = measures()
    M["genome"] = {L["key"]: L["mod"].GENOME for L in LOOKS}
    M["genome"]["homeostat"] = dict(C=homeo.C, K=homeo.K, G=homeo.G, A=homeo.A, B=homeo.B, DWELL=homeo.DWELL, STEP_S=homeo.STEP_S,
                                    NPOS=homeo.NPOS, L0=homeo.L0, LMIN=homeo.LMIN, QDRAIN=homeo.QDRAIN, seed=homeo.SEED)
    M["motion_test"] = dict(look="I", t0=t0, dur=dur, sha=sha(mp))
    M["sheet_sha"] = sha(sp)
    json.dump(M, open(os.path.join(MUT, "MEASURES.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in M.items() if k != "genome"}, indent=1)[:4000])
