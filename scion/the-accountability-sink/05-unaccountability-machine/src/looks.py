"""Film 05 look test: renders looks/test-sheet.jpg, looks/motion-test.mp4,
looks/measurements.json, looks/trace.json. Deterministic; rerun with

    python3 -I src/looks.py            (from the film folder or anywhere)

Downloads shots into out/clips/ if missing; caches decoded frames in out/cache/.
"""
import sys, os, json, subprocess, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from common import (W, H, FPS, NFR, LOOKS, MASTER, MOMENTS, MOTION_T0, MOTION_DUR, LINES, GRID,
                    font, lyric_at, USABLE, SHOT_META, short, clip_at, audio_features, is_question, CACHE)
import homeostat as hs
import look_a, look_b, look_c, look_d, edit

LOOKSET = [
    ("A", "ASHBY PLATE", look_a,
     "Live S111 simulation drawn as ink: troughs, needles, couplings a_ij as wires, uniselectors, pen recorder on the measured beat grid.",
     ["S111 coupling a_ij as wire weight/sign", "S111 disturbance -> relay -> uniselector step", "S111 stability criterion |x|<0.72 (red ticks)"]),
    ("B", "THE REGULATED PICTURE", look_b,
     "Archive footage is the plant: 4 regions measured -> 4 homeostat units -> gain back onto each region. You see the actuated image.",
     ["S235 region -> measurement -> consuming apparatus", "S235 output = gain; cut = luminance disturbance", "S235 'CLASSES: none': it never sees a person"]),
    ("C", "THE TURK'S CABINET", look_c,
     "Homeostat whose uniselectors may step only on measured motion peaks of hidden archive hands; the door opens on the question.",
     ["S080 hidden dependency leaks through the seam", "S080 operator channel; door pried by each line", "S080 public claim vs audit observation (ledger)"]),
    ("D", "THE ULTRASTABLE EDITOR", look_d,
     "NEW: every cut is a uniselector step of a homeostat whose essential variable is picture-motion minus music-onset. No one chose a cut.",
     ["S111 ultrastable cut (essential var. e=m-a)", "S235 image consumed as motion energy only", "S080 disclosure: the 25-config table + who set it"]),
]
PICK = "D"


def wrap(d, text, x, y, fnt, width, fill, lh):
    words = text.split(); line = ""
    for w in words:
        trial = (line + " " + w).strip()
        if d.textlength(trial, font=fnt) > width and line:
            d.text((x, y), line, fill=fill, font=fnt); y += lh; line = w
        else:
            line = trial
    if line:
        d.text((x, y), line, fill=fill, font=fnt); y += lh
    return y


def sheet():
    CW, CH = 480, 270
    LW, PAD, LAB = 250, 12, 66
    HEAD = 78
    SW = LW + 3 * (CW + PAD) + PAD
    SH = HEAD + len(LOOKSET) * (CH + LAB + PAD) + 40
    im = Image.new("RGB", (SW, SH), (17, 17, 18))
    d = ImageDraw.Draw(im)
    d.text((PAD, 10), "THE ACCOUNTABILITY SINK · 05 THE UNACCOUNTABILITY MACHINE · look test", fill=(236, 220, 186), font=font(20, bold=True))
    d.text((PAD, 38), "lead IOW:S111 Homeostat · support IOW:S235 Operational Images, IOW:S080 Mechanical Turk · regime HOMEOSTASIS · apparatus 1954 cybernetic relay & vector HUD",
           fill=(190, 186, 170), font=font(12))
    d.text((PAD, 56), "every cell rendered by src/looks.py at 960x540 from the measured cues; archive cells are real frames (shot ids in labels). PICK = %s" % PICK,
           fill=(150, 146, 134), font=font(12))
    cells = []
    for r, (key, name, mod, mech, prim) in enumerate(LOOKSET):
        y0 = HEAD + r * (CH + LAB + PAD)
        col = (255, 120, 90) if key == PICK else (236, 220, 186)
        d.text((PAD, y0), "%s · %s" % (key, name), fill=col, font=font(15, bold=True))
        wrap(d, mech, PAD, y0 + 26, font(11), LW - 2 * PAD, (200, 196, 182), 15)
        for c, m in enumerate(MOMENTS):
            x0 = LW + c * (CW + PAD)
            fr = mod.frame(m["t"])
            fr.save(os.path.join(CACHE, "cell_%s_%s.png" % (key, m["key"])))
            im.paste(fr.resize((CW, CH), Image.LANCZOS), (x0, y0))
            if m.get("defining"):
                d.rectangle([x0 - 3, y0 - 3, x0 + CW + 2, y0 + CH + 2], outline=(255, 120, 90), width=2)
            lyr = lyric_at(m["t"])
            src = ""
            if key in ("B", "C", "D"):
                f = int(round(m["t"] * FPS))
                if key == "B":
                    sid, ct = look_b.run()["src"][f]
                elif key == "C":
                    sid, ct, _ = look_c.run()["src"][f]
                else:
                    S = look_d.run(); sid, ct = S["configs"][int(S["pos"][f])]["shot"], S["ct"][f]
                src = "  src %s@%.2fs" % (short(sid), ct)
            d.text((x0, y0 + CH + 4), "%s %s · t=%.2f s%s%s" % (key, m["key"], m["t"], " DEFINING" if m.get("defining") else "", src),
                   fill=col, font=font(11, bold=True))
            yy = wrap(d, '"%s"' % lyr, x0, y0 + CH + 20, font(11), CW, (205, 200, 188), 14)
            d.text((x0, max(yy, y0 + CH + 48)), prim[c], fill=(150, 200, 140), font=font(11))
            cells.append(dict(look=key, moment=m["key"], t=m["t"], lyric=lyr, primitive=prim[c], source=src.strip()))
    d.text((PAD, SH - 26), "Regime HOMEOSTASIS made literal: in A/C needles are returned by simulated feedback, in B the picture's light is, in D the edit is. Clock = 03:14:00 + master time (album rule 6).",
           fill=(150, 146, 134), font=font(11))
    p = os.path.join(LOOKS, "test-sheet.jpg")
    im.save(p, quality=90)
    return p, cells


def motion_test(mod, name="motion-test.mp4"):
    out = os.path.join(LOOKS, name)
    n = int(round(MOTION_DUR * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
           "-i", "-", "-ss", "%.3f" % MOTION_T0, "-t", "%.3f" % MOTION_DUR, "-i", MASTER,
           "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "25", "-preset", "medium",
           "-threads", "2", "-c:a", "aac", "-b:a", "192k", "-shortest", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    f0 = int(round(MOTION_T0 * FPS))
    for k in range(n):
        p.stdin.write(mod.frame((f0 + k) / FPS).tobytes())
    p.stdin.close(); p.wait()
    return out


def sync_check(mp4):
    """Cross-correlate onset envelopes of the muxed audio and the master excerpt."""
    import librosa
    wav = os.path.join(CACHE, "motion-audio.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp4, "-vn", "-ac", "1", "-ar", "24000", wav], check=True)
    a, sr = librosa.load(wav, sr=24000, mono=True)
    b, _ = librosa.load(MASTER, sr=24000, mono=True, offset=MOTION_T0, duration=MOTION_DUR)
    n = min(len(a), len(b))
    oa = librosa.onset.onset_strength(y=a[:n], sr=sr, hop_length=240)
    ob = librosa.onset.onset_strength(y=b[:n], sr=sr, hop_length=240)
    m = min(len(oa), len(ob)); oa, ob = oa[:m] - oa[:m].mean(), ob[:m] - ob[:m].mean()
    lags = range(-20, 21)
    cc = [float(np.dot(np.roll(oa, l), ob)) for l in lags]
    best = list(lags)[int(np.argmax(cc))]
    return dict(best_lag_ms=best * 10, peak_corr=round(max(cc) / (np.linalg.norm(oa) * np.linalg.norm(ob) + 1e-9), 3))


def face_audit(frames):
    """Operational check (S235): CLIP zero-shot on every archive source frame we show.
    It is a screen, not proof: a high score sends the frame back to a human."""
    import torch, open_clip
    torch.set_num_threads(2)
    model, _, pre = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
    tok = open_clip.get_tokenizer("ViT-B-32")
    prompts = ["a close-up photo of a person's face", "a photo of hands", "a photo of machinery, switches and wires", "a map"]
    with torch.no_grad():
        te = model.encode_text(tok(prompts)); te /= te.norm(dim=-1, keepdim=True)
        res = []
        for k in range(0, len(frames), 32):
            batch = frames[k:k + 32]
            x = torch.stack([pre(Image.fromarray((clip_at(s, t) * 255).astype(np.uint8)).convert("RGB")) for s, t in batch])
            ie = model.encode_image(x); ie /= ie.norm(dim=-1, keepdim=True)
            pr = (100 * ie @ te.T).softmax(-1)[:, 0].numpy()
            res += [(s, t, float(p)) for (s, t), p in zip(batch, pr)]
    return res


def main():
    os.makedirs(LOOKS, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
    meas = {}
    # ---- A / homeostat core
    tr = look_a.trace(); off = hs.simulate("off")
    rec = hs.recovery(tr)
    last_audible = GRID["ending"]["last_audible_s"]
    fq = int(64.70 * FPS); calm = np.all(np.abs(tr["x"]) < hs.BOUND / 2, axis=1)
    absorbed_at = next((j / FPS for j in range(fq + 3, len(calm) - 12) if calm[j:j + 12].all()), None)
    ens = []
    for seed in range(1940, 1972):
        t2 = hs.simulate("auto", seed=seed); c2 = np.all(np.abs(t2["x"]) < hs.BOUND / 2, axis=1)
        a2 = next((j / FPS for j in range(fq + 3, len(c2) - 12) if c2[j:j + 12].all()), None)
        ens.append(dict(seed=seed, absorbed_at=a2, ok=bool(a2 is not None and a2 <= last_audible),
                        frac_out=round(float(t2["out"].mean()), 3)))
    meas["A_homeostat"] = dict(
        params=dict(C_DAMP=hs.C_DAMP, K=hs.K_SPRING, GAIN=hs.GAIN, BOUND=hs.BOUND, STEP_S=hs.STEP_S, DWELL_S=hs.DWELL_S,
                    NPOS=hs.NPOS, NOISE=hs.NOISE, KICK=[hs.KICK0, hs.KICK1], seed=tr["seed"]),
        auto=dict(steps=len(tr["steps"]), frac_frames_out_of_bound=round(float(tr["out"].mean()), 3),
                  frac_pinned=round(float((np.abs(tr["x"]) > 0.999).mean()), 3)),
        fixed_control_no_uniselector=dict(steps=0, frac_frames_out_of_bound=round(float(off["out"].mean()), 3),
                                          frac_pinned=round(float((np.abs(off["x"]) > 0.999).mean()), 3)),
        final_question_absorbed_at_s=absorbed_at, last_audible_s=last_audible,
        recovery_per_disturbance=rec,
        ensemble_32_seeds=dict(absorbed_before_last_audible=sum(e["ok"] for e in ens), of=len(ens),
                               note="seed 1948 was chosen from this ensemble because it passes; 1948 = the Homeostat's completion year", runs=ens))
    # ---- B
    B = look_b.run(); L = B["L"]
    meas["B_regulated_picture"] = dict(
        median_abs_log_error_controlled=round(float(np.median(np.abs(B["e"]))), 3),
        median_abs_log_error_uncontrolled=round(float(np.median(np.abs(np.log(L / look_b.SET)))), 3),
        frac_region_frames_out_controlled=round(float(B["out"].mean()), 3),
        frac_region_frames_out_uncontrolled=round(float((np.abs(np.log(L / look_b.SET)) > look_b.EB).mean()), 3),
        steps=len(B["steps"]))
    # ---- C
    Cs = look_c.run(); ct = Cs["tr"]
    pk = set(Cs["peaks"])
    meas["C_turk"] = dict(operator_peaks=len(Cs["peaks"]), steps=len(ct["steps"]),
                          steps_on_operator_peaks=sum(1 for s in ct["steps"] if s["frame"] in pk),
                          frac_out_operator=round(float(ct["out"].mean()), 3),
                          frac_out_autonomous_same_seed=round(float(Cs["tr_auto"]["out"].mean()), 3),
                          door_full_open_s=look_c.T_OPEN + 0.8)
    # ---- D
    D = look_d.run(); Doff = look_d.run("off")
    ok_cuts = 0
    for c in D["cuts"]:
        f = c["frame"] - 1
        ok_cuts += int(all(abs(D["e"][g]) > look_d.BOUND for g in range(f - look_d.DWELL + 1, f + 1)))
    secs = []
    for s in GRID["sections"]:
        n = sum(1 for c in D["cuts"] if s["t0"] <= c["t"] < s["t1"])
        secs.append(dict(t0=s["t0"], t1=s["t1"], mean_db=s["mean_db"], cuts=n, cuts_per_min=round(60 * n / (s["t1"] - s["t0"]), 1)))
    qcuts = []
    for l in LINES:
        if is_question(l["text"]):
            qcuts.append(dict(line=l["text"][:40], t0=l["t0"], cuts_within_3s=sum(1 for c in D["cuts"] if l["t0"] <= c["t"] < l["t0"] + 3)))
    meas["D_ultrastable_editor"] = dict(
        params=dict(BOUND=look_d.BOUND, DWELL_frames=look_d.DWELL, REFRACT_frames=look_d.REFRACT, AVG_frames=look_d.AVG, seed=look_d.SEED, NPOS=look_d.NPOS),
        cuts=len(D["cuts"]), cuts_preceded_by_dwell_out_of_bound=ok_cuts,
        frac_frames_out_auto=round(float((np.abs(D["e"]) > look_d.BOUND).mean()), 3),
        frac_frames_out_fixed_control=round(float((np.abs(Doff["e"]) > look_d.BOUND).mean()), 3),
        median_abs_e_auto=round(float(np.median(np.abs(D["e"]))), 3), median_abs_e_fixed=round(float(np.median(np.abs(Doff["e"]))), 3),
        cuts_by_section=secs, question_lines=qcuts)
    # ---- sheet + motion test
    sp, cells = sheet()
    mp = motion_test(look_d)
    meas["motion_test"] = dict(file="looks/motion-test.mp4", look=PICK, t0=MOTION_T0, dur=MOTION_DUR, size=[W, H], fps=FPS,
                               cuts_inside=[c for c in D["cuts"] if MOTION_T0 <= c["t"] < MOTION_T0 + MOTION_DUR],
                               fold_starts_s=look_d.T_OPEN, sync=sync_check(mp))
    # ---- face audit over every archive frame shown in the motion test and the sheet
    shown = []
    f0 = int(MOTION_T0 * FPS)
    for k in range(0, int(MOTION_DUR * FPS), 3):
        f = f0 + k; S = D; c = S["configs"][int(S["pos"][f])]
        shown.append((c["shot"], float(S["ct"][f])))
        if f / FPS >= look_d.T_OPEN:
            for cc in S["configs"]:
                shown.append((cc["shot"], look_d.playhead(cc, f / FPS - look_d.T_OPEN)))
    for m in MOMENTS:
        f = int(round(m["t"] * FPS))
        shown.append(tuple(B["src"][f])); shown.append(tuple(Cs["src"][f][:2]))
    shown = sorted(set((s, round(t, 2)) for s, t in shown))
    fa = face_audit(shown)
    worst = sorted(fa, key=lambda r: -r[2])[:8]
    meas["face_audit_clip"] = dict(frames=len(fa), prompt="a close-up photo of a person's face (vs hands / machinery / map)",
                                   max_p=round(worst[0][2], 3), over_0_5=sum(1 for r in fa if r[2] > 0.5),
                                   worst=[dict(shot=short(s), t=t, p=round(p, 3)) for s, t, p in worst])
    meas["sheet"] = dict(file="looks/test-sheet.jpg", md5=hashlib.md5(open(sp, "rb").read()).hexdigest(), cells=cells)
    used = sorted(set([r[0] for r in shown] + [c["shot"] for c in D["configs"]]))
    meas["shots_used"] = [dict(id=s, title=SHOT_META[s]["title"], year=SHOT_META[s]["year"], archive_in=SHOT_META[s]["in"],
                               archive_out=SHOT_META[s]["out"], windows_used=USABLE[s]["win"], what=USABLE[s]["what"],
                               url=SHOT_META[s]["videoUrl"], rights="candidate, unchecked") for s in used]
    json.dump(meas, open(os.path.join(LOOKS, "measurements.json"), "w"), indent=1, default=float)
    trace = dict(homeostat_A=dict(steps=tr["steps"], kicks=tr["kicks"]), look_B_steps=B["steps"], ledger_B=B["ledger"],
                 look_C=dict(peaks=Cs["peaks"], steps=ct["steps"], ledger=Cs["led"]),
                 look_D=dict(configs=D["configs"], cuts=D["cuts"]))
    json.dump(trace, open(os.path.join(LOOKS, "trace.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in meas.items() if k not in ("sheet", "shots_used")}, default=float)[:3000])


if __name__ == "__main__":
    main()
