# 05 · The Unaccountability Machine: look test

Lead **IOW:S111 Homeostat** (Ashby, 1948). Support **IOW:S235 Operational Images** (Parikka, 2023) and **IOW:S080 Mechanical Turk** (von Kempelen, 1770). Regime: **Homeostasis**. Apparatus: **1954 cybernetic relay & vector HUD**. These are lineages, not endorsements.

* **Rebuild:** `python3 -I src/looks.py` (about 1 min on 2 processes with a warm cache). It downloads any missing shots to `out/clips/`, then writes:
  * `test-sheet.jpg`: 4 looks × 3 moments;
  * `motion-test.mp4`: look D, 58.0–70.0 s, 960×540, 24 fps, muxed with the same excerpt of `.masters/05.ogg`;
  * `measurements.json`: every number below;
  * `trace.json`: the complete trace (every disturbance, uniselector step, operator peak, cut, cut ledger and configuration table).
* **Determinism (measured):** two full reruns produced the same sheet md5, `22bfd615…`.
* **Code:**
  * `src/homeostat.py`: the S111 simulation.
  * `src/look_a.py` … `src/look_d.py`: the looks.
  * `src/edit.py`: the cut ledger for B and C.
  * `src/common.py`: cues, audio, shots and hands-only windows.
  * `src/draw.py`: the shared drawing code.

## The three moments (the same for every look)

| moment | t | lyric of record | timing source |
|---|---|---|---|
| M1 | 15.50 s | "He calls it a sink, 'cause it's like a septic tank." | inside cue 14.60–17.42 s (`cues.json`) |
| M2 | 43.60 s | "But we have to know: where is responsibility?" | inside cue 42.94–45.12 s; the first question of the proof scene |
| M3 **defining** | 65.60 s | "Who is responsible for the unaccountability machine? (machine… machine…)" | inside cue 64.70–68.92 s |

The defining passage is the BIBLE's proof scene, 40.38–71.47 s. The motion test covers 58.0–70.0 s, which includes the last question and the "machine… machine…" tail up to the last audible sound (69.846 s, `beatgrids.json`).
* **Sync (measured):** the onset envelopes of the muxed audio and the master excerpt cross-correlate best at a lag of 0 ms (r = 0.994).

## Swarm reading

**IOW:S111 Homeostat (lead): STABILITY SEEKING MACHINE.**
* **Theorem/goal:** "Investigate how an adaptive system searches configurations to maintain bounded internal variables."
* **Hard proof:** "Verify bounded dynamics and recovery or explicit failure… with a fixed control, an independent test and an explicit failure criterion."
* **Primitives taken:**
  * **The atomic state,** "unit state, coupling, disturbance, configuration, stability criterion". These are the typed records in `trace.json`.
  * **The uniselector.** A 25-position, pre-drawn random table steps only while an essential variable is outside its bound. This is ultrastability. It drives the needles in A and C, the image gains in B, and the cuts in D.
  * **The fixed control.** Every look has one: uniselector off, no regulation, or a fixed shot.
  * **"Disturbance ensembles".** 32 seeds are run against the same song.
* **Refused:**
  * Any claim about the 1948 hardware: "no claim of original component behavior without measurements". This is a separately specified simulation after *Design for a Brain*, not a reconstruction.
  * Physical interlocks, which have no subject here.
  * The open question "Which dynamics would disappear in an ACE simulation?" is kept open. Our simulation is itself a discrete (ACE-like) one, so it cannot answer it.

**IOW:S235 Operational Images (support): IMAGE OPERATIONS AUDIT.**
* **Thesis:** "Track how images function as components in measurement, inference, control and construction instead of assume they are only representations." The tension to investigate is "visual appearance versus invisual function".
* **Hard proof:** "Track a single image through perception, measurement and a verified intervention."
* **What it changed, concretely:**
  1. **B.** The archive frame is measured as region → mean luminance → homeostat unit → gain → back into the same region. What you see is the output of that chain. The HUD names the operation, the consumer and the output, and its class list reads **"CLASSES: none"**. It never labels content, so it never "sees" a person. This makes the BIBLE's "it never sees a person" structural rather than a promise.
  2. **D.** The image enters the editor only as one scalar, its motion energy. "When does the image cease to function as an image within the operation?" In D, the answer is at the moment it is cut: a shot is removed for its number, not for what it shows.
  3. **The face audit is itself an operational image.** CLIP zero-shot is run on every archive frame shown (860 frames). The audit gates release and claims nothing else.
* **Refused:** "unauthorized sensing". No detector or classifier is applied to people for any purpose except the exclusion audit.

**IOW:S080 Mechanical Turk (support): AUTOMATION CLAIM AUDITOR.**
* **Thesis:** "Construct a test environment that separates perceived agency from the mechanism actually supplying it." Its site hypothesis is "The interface can produce machine agency as an attribution independent of mechanism."
* **Hard proof:** "Separate public interface evidence from hidden operational evidence"; "every public autonomy claim maps to observed authorized execution and concealed dependencies are disclosed."
* **What it changed, concretely:**
  1. **C.** The homeostat runs with policy `operator`: its uniselectors may step only on frames where the hidden archive hands show a measured motion peak. A two-lane ledger, CLAIM (steps) over OPERATOR (peaks), links each step to its cause. Measured: **36 of 36 steps fall on operator peaks** (93 peaks in total).
  2. **D.** At 64.70 s the frame folds back into the full 25-configuration table, and the footer discloses the hidden dependency: "SEED 1948 BOUND 0.30 DWELL 6 FR · SET BY A PERSON". The Turk in D is the person who chose the bound, not an operator in the box.
* **Refused:**
  * A drawn operator body. There are hands only, and they are real archive hands.
  * Any implication that a real named person is the operator.
  * The open question "What did contemporary spectators actually infer?" is kept open. No audience test has been run.

**BIBLE hypothesis: kept, sharpened and partly overturned.**
* **Kept:** a working Ashby simulation, the vector HUD, and the cabinet opening on "Who is responsible…" at 64.70 s.
* **Overturned:** the BIBLE had the homeostat absorb *every* question. The measured run does not (see the invariant): in the dense question block, 40–64 s, the disturbances arrive about every 2.9 s, faster than the machine recovers. The needles return only in the gap after "I know you're a busy man" and after the final question. I kept that result: the machine is not calm, it is *busy*, and it gets its quiet back only when the asking stops.
* **Sharpened:** in D the sink moves from the depicted machine into the film's own edit.

## The looks

### A · Ashby Plate (pure code)
* **Mechanism.** `homeostat.simulate('auto')` is drawn every frame as ink on drafting paper:
  * four troughs with magnet needles (angle = x × 70°), with a 0.5 s ghost trail;
  * the couplings a_ij as quadratic wires, whose width is |G·a_ij| and whose colour gives the sign (red for negative);
  * four 25-contact uniselectors, plus relay coils that fill red when a unit is out of bound;
  * a pen recorder that writes the four traces over the measured `beat_times`, with red ticks for steps and triangles for disturbances (red with "?" for question lines).
* **Genome.** `C_DAMP 2.2, K 1.0, GAIN 2.0, BOUND 0.72, DWELL_S 0.40, STEP_S 0.30, NPOS 25, NOISE 0.3·onset, kick = 1.0 + 3.0·RMS(line)` (×1.3 on all four units for questions); seed 1948.
* **Regime made literal.** Homeostasis is the integration itself: ẍ = −cẋ − kx + G·A x + d(t), with |x| ≤ 1.
* **Risks.**
  * It reads as a diagram, and the diagram may become the film's ceiling.
  * The text is small at sheet size.

### B · The Regulated Picture (archive as plant)
* **Mechanism.** The four quadrants of the archive frame are measured (mean luminance L). Unit i holds the log-gain x_i, and the error is e_i = log(g_i·L_i / 0.42).
  * acc = −2.6ẋ − 14·w_i0·e_i + 0.4·Σ w_ij x_j.
  * The uniselector draws w (5 per position) and steps when |e| > 0.35 for 0.8 s.
  * The displayed frame is y = g·frame per quadrant.
* **Cuts.** Cuts fall only on measured events (lyric onsets and section starts). Question lines cut to the 1934 network map ("Where does it go?").
* **Genome.** `SET 0.42, EB 0.35, DWELL 0.8 s, STEP 0.25 s, KE 14, KC 0.4, GX 1.2`; seed 1948.
* **Regime made literal.** The machine holds the footage's light at a set grey.
  * Measured: the median |log error| is 0.074 controlled against 0.199 uncontrolled.
  * The fraction of region-frames out of bound is 0.20 against 0.40.
* **Risks.**
  * The effect is subtle at a glance (exposure seams).
  * M2 and M3 both land on the map, so they read alike on the sheet.

### C · The Turk's Cabinet (attribution split)
* **Mechanism.** The cabinet face shows four needles from `simulate('operator')`. Behind the door is a hands-only archive feed, cut on measured events. Its per-frame motion is measured, and its local peaks (more than 1.6× the local median, never across a cut) are the only frames on which a uniselector may step.
* **The door.**
  * The operator's motion leaks as light along the door seam even when the door is shut (M1).
  * Every line after 40.38 s pries the door 5.6% wider, with the swing angle acos(1 − o) so that it reveals o of the bay.
  * At 64.70 s it swings fully open over 0.8 s.
* **Genome.** Peak threshold 1.6× over ±4 frames; door increment 0.056 per line; T_OPEN 64.70.
* **Regime made literal.** The needles return to centre, but every corrective step is measured to coincide with a human hand peak.
  * 36 of 36 steps fall on peaks (measured).
  * The operator-run machine is out of bound 14.8% of frames, against 12.2% for the autonomous machine on the same seed (measured). The hand is slightly *worse* at the job than the relay.
* **Risks.**
  * Green-phosphor HUD next to a cabinet risks the "sci-fi UI" bland-if.
  * The ledger reads only to an attentive viewer.

### D · The Ultrastable Editor (the one I believe is new) ← **PICK**
* **Mechanism.** No one chooses a cut. One Ashby unit has one essential variable:
  * **e(t) = m(t) − a(t).** m is the motion energy of the picture on screen as an empirical-CDF rank over the corpus, with a causal 0.5 s mean. a is the master's onset envelope (0.5 s mean) as a rank over the song.
  * **Stepping.** While |e| > 0.30 for 6 frames (4-frame refractory), the uniselector steps to its next position.
  * **The table.** Each of the 25 positions is a fixed, seeded configuration (shot, in-point, zoom, pan) drawn from the hands-only windows.
  * **Cuts.** A cut happens exactly and only on a step. Shots play at their native rate and ping-pong inside their window.
* **The fold.** At "Who is responsible…" (64.70 s) the frame folds over 0.9 s into the 5×5 table of the whole repertoire. All 25 positions play at once, the current one is boxed in red, and the wiper's last 12 steps are drawn as a path. The footer discloses the parameters and who set them.
* **Genome.** `BOUND 0.30, DWELL 6 fr, REFRACT 4 fr, AVG 12 fr, NPOS 25, seed 1948 (+4 for the table)`.
* **Regime made literal.** The *edit* is the homeostat, and the cut list is its trace (`trace.json → look_D.cuts`).
  * **The edit hunts when the song changes.** 65 cuts/min in the quiet intro, where the machine searches for stillness. 108/min in the "sink" section, 14.8–18.1 s. 12.9/min when the beat enters, 18.1–22.7 s, where it found a match. 3 cuts in the 3 s after "where is responsibility?" (all measured).
* **What makes it new.** I know of no film whose cut decisions are made by an ultrastable (Ashby) uniselector against an audio-visual essential variable. Generative or beat-synced edits choose cuts *toward* a target. This one cuts only when it fails to stay in bounds, and it keeps any configuration that happens to stay in. The editor is accountable to nothing but its bound, and at the question it opens and shows that a person set that bound. Novelty is claimed as my belief, not verified.
* **Risks.**
  * **The regulation is weak (measured).** |e| is out of bound in 34.7% of frames against 40.7% for the fixed control (one shot held), and the median |e| is 0.222 against 0.245. The editor cuts honestly, but it does not regulate much better than doing nothing.
  * The fold grid can read as a "contact sheet" cliché.
  * The wiper path lines are busy.

## Pick: D, the Ultrastable Editor

D is the only look in which the song's question has nowhere to land. In A and C the machine is a depicted object we can blame. In B the machine acts on the picture, but a person still made the edit. In D every cut is the machine's step, and when the voice asks "Who is responsible for the unaccountability machine?" the film opens its own cabinet:
* the whole configuration space is on screen;
* the wiper is still hunting;
* the only human mark is "SET BY A PERSON".

That is the accountability sink as a working editor: responsibility dissolved into a bound and a seed. It uses all three swarms at once:
* the S111 uniselector does the cutting;
* the image is consumed as a number (S235);
* the hidden dependency is disclosed (S080).

**For the film,** the strongest build is D's edit, with A's plate as the "inside" (the fold could reveal the plate's troughs instead of the thumbnails), and C's door timing. That is a recommendation, not yet tested.

## Measured invariant

**Every cut in D is a uniselector step, and only that.**
* **Measured from the trace:** 70 of 70 cuts are preceded by 6 consecutive frames with |e| > 0.30, and the code admits no other cut path. In the motion test there are 4 cuts, at 60.167, 63.625, 63.792 and 64.750 s.

**Supporting measurements:**
* **The core homeostat absorbs the final question before the song's last sound (A; measured).** After 64.67 s, all four |x| are below 0.36 for 0.5 s from **69.17 s**. The last audible sound is at 69.846 s.
* **The fixed control fails (measured).** Without the uniselector, the needles are out of bound **48.7%** of frames and pinned 16.5%. With it, the figures are **12.2%** and 0.6%.
* **The ensemble result is not robust (measured).** Over 32 seeds, only **9 of 32** absorb the final question before the last audible sound. Seed 1948 was *selected* from that ensemble because it passes. I am declaring that; the dynamics themselves are not keyframed.
* **The dense block is not absorbed (measured).** Recovery before the next disturbance is null for every line from 40.38 to 62.67 s (`measurements.json → recovery_per_disturbance`).
* **Hands-only audit (measured, screening only).** Over 860 archive frames shown, the CLIP "close-up photo of a person's face" probability peaks at 0.103 (51f9f132 at 5.63 s, a hand). No frame is over 0.5. Faces were also excluded by eye on `out/peek/full_*.png` (structural).

**Only perceptual (unmeasured):**
* whether a viewer reads D's cuts as "nobody chose these";
* whether the fold reads as a cabinet opening rather than a contact sheet;
* whether B's exposure seams read as an operation;
* whether C avoids the sci-fi-UI bland-if.

These need the independent critic.

## Source ledger (rights: candidate, unchecked, for every row)

| id | title | year | archive in–out (s) | windows used (clip s) | what | url |
|---|---|---|---|---|---|---|
| 0ad9d726-c377-589e-b5ce-8262d75b2133 | Speeding Speech | 1950 | 311.712–315.382 | 0.0–3.6 | hand probing a relay bank | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/8ce0c21f-93aa-5c89-b2d3-76a2c56de9f3/v3-ffmpeg-openclip-1/clips/0ad9d726-c377-589e-b5ce-8262d75b2133.mp4 |
| 302f6306-83b7-5821-b524-6de9d88c7430 | Network Broadcasting | 1934 | 540.674–566.233 | 0.0–14.2 (the map only; the men at desks from 14.3 s are excluded) | network map of the USA | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/f8fd2623-7f4f-5dc8-848d-316dfa1b9577/v4-conditional-luna-1/clips/302f6306-83b7-5821-b524-6de9d88c7430.mp4 |
| 4774c7f6-35e8-5071-8bb2-db151cc86de0 | Bookkeeping and You | 1947 | 488.922–494.194 | 0.0–5.3 (crop x ≥ 25%, excluding the shoulder) | hands on an accounting-machine keyboard | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/83e1ce03-0842-5b0b-a5fe-027224f119f3/v4-conditional-luna-1/clips/4774c7f6-35e8-5071-8bb2-db151cc86de0.mp4 |
| 51f9f132-8978-570f-8d63-38b04dd63e49 | Friendship Seven | 1962 | 836.837–842.676 | 0.0–5.8 | hand at a lamp/jack panel | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/d99bb7a7-97d2-5eed-bac5-068edf71eb70/v3-ffmpeg-openclip-1/clips/51f9f132-8978-570f-8d63-38b04dd63e49.mp4 |
| 6b8a18e6-ce7c-5a9e-ab8c-f0a35fadd72c | Operator Toll Dialing: Cord Signals | 1949 | 97.598–110.11 | 0.0–3.3 | arm reaching across a cord board | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/24531994-f8e6-5b47-a8c4-03689e4e6a83/v3-ffmpeg-openclip-1/clips/6b8a18e6-ce7c-5a9e-ab8c-f0a35fadd72c.mp4 |
| 9d994bbe-990f-597b-b7d5-ae1586d1c348 | Speeding Speech | 1950 | 529.83–536.57 | 0.0–1.2 and 3.6–6.7 (the operator's face at 1.3–3.5 s is excluded) | clock-dial hand; hand on jacks | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/8ce0c21f-93aa-5c89-b2d3-76a2c56de9f3/v3-ffmpeg-openclip-1/clips/9d994bbe-990f-597b-b7d5-ae1586d1c348.mp4 |
| b0d2b96c-e38e-5b3a-8068-3e9764ffae65 | Story Without End | 1950 | 939.072–944.578 | 0.0–5.5 | hands at a switchboard keyset | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/299cae28-0d50-5adc-8bb5-68ff2b00742a/v4-conditional-luna-1/clips/b0d2b96c-e38e-5b3a-8068-3e9764ffae65.mp4 |
| fb98eb71-ef18-5a08-be92-1458c20d46f2 | Electrician, The | 1942 | 278.745–293.293 | 0.0–14.5 | hands lacing relay wiring | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/d3276fba-0e9e-540a-b34e-d8e28bf8950e/v3-ffmpeg-openclip-1/clips/fb98eb71-ef18-5a08-be92-1458c20d46f2.mp4 |

**Downloaded but never used (readable faces):** 056939f6 (*Alphabet Conspiracy*), 2b4d78be (*Friendship Seven*), 94b18a63 (*Speeding Speech*) and e9c14b20 (*Long Distance*).
* The BIBLE's suggested *A Communications Primer* and *The Nation at Your Fingertips* were not in the shortlist and were not searched for. This is an open item.

## Rules check

* **No likeness:** everything is drawn or is real archive hands, a map or machinery (structural, plus the CLIP screen).
* **On-screen text:** it is diegetic apparatus only (HUD labels, the title block, the disclosure footer). There are no lyrics and no quotations on screen.
* **The master is unaltered:** it is excerpted and encoded once to AAC.
* **One clock:** 03:14:00 + t on every look.
