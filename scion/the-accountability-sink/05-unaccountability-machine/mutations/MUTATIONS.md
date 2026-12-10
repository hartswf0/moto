# 05 · The Unaccountability Machine: MUTATIONS (second swarm layer)

Lead **IOW:S111 Homeostat**, with IOW:S235 Operational Images and IOW:S080 Mechanical Turk in support. The regime is **Homeostasis**. This layer does not touch `looks/` or `src/`. The first layer's looks are an Ashby plate drawing, a regulated picture and the Turk's cabinet. Each of the three looks here crosses S111 with one swarm grafted from outside the film's assignment. All three are driven by **one** simulated homeostat (`src/homeo.py`).

- **Run:** `cd mutations && python3 -I src/mutations.py`. It is deterministic (seed 1948), runs in one process and calls ffmpeg with `-threads 1`. It takes about 50 s.
- **Outputs:** `mutation-sheet.jpg`, `mutation-test.mp4` (look I, 56.96–68.96 s, 960×540, muxed with the unaltered master excerpt) and `MEASURES.json` (every number quoted below).

## The shared machine (S111 made literal, with water)

`homeo.py` is a four-unit Ashby homeostat. Its equation is `x'' = -C x' - K x + G·U[i,pos_i]·x + A (L_i - L0) + kicks`, with |x| ≤ 1. Each unit has a 25-position uniselector, a seeded random table, an essential band |x| < 0.70, a 0.35 s dwell before stepping and a 0.30 s step period.

S111 asks to "Verify bounded dynamics and recovery or explicit failure" and to compare against "a fixed control". Ashby's units really did use troughs of water. This layer makes the water itself the stake:

- **Each unit owns a trough of water L_i.** A drip score adds water (see graft 1), and water above L0 pushes that unit's needle off centre.
- **When a relay steps, its drain valve opens.** The trough's water runs to the **basement sink S**.

So homeostasis is a literal mechanic: the machine gets back to centre only by passing water downward. Conservation, `ΣL + S = 4·L0 + dripped`, is checked at every substep.

## Grafts (not assigned to film 05)

| graft | family | why it pushes hardest | quote |
|---|---|---|---|
| **IOW:S026 Drip Music** (Brecht, 1959–62) | physical / Fluxus event score | It turns the song's "sink ... septic tank" into a material event. Each lyric line becomes a drop, and responsibility becomes volume that has to go somewhere. It is also far from the "1954 relay HUD" register. | "Minimal instructions transfer creative decisions to material circumstances"; "log actual vs predicted drops" |
| **IOW:S047 Jacquard punched-card loom** (Lyon, 1801) | physical machine | Uniselector positions *are* wirings, and a Jacquard is a machine where wiring meets a program. The punched card is the album's paper-strip ledger. The cloth is what the machine actually did, which gives S080's claim/execution split as a textile. | "Convert patterns into reversible loom-compatible selection schedules"; "Who produced and repaired the cards?" |
| **IOW:S081 Chronophotographic gun** (Marey, 1882) | scientific instrument | Its open question is the film's thesis: the record's sampling decides what disappears. "Which movement components alias at twelve exposures per second?" A plate that cannot see red is a press flash that never shows the man. | "Sampling speed defines which movements become inspectable and which vanish" |

All three prompts were already present verbatim in `swarms/` (IOW_S026.md, IOW_S047.md, IOW_S081.md), copied from `/home/user/in-other-worlds/library/scion.html` by earlier layers. I read them in full and did not rewrite them.

## The looks (lead × graft)

### I · THE DRIP HOMEOSTAT: S111 × S026. Motif: the basement sink (film 10). **Pick.**

**Mechanism (a physical process plus an optical model).**
- **Plan view.** We look down on four copper-lined troughs and a basement sink.
- **Wave field.** The water is a damped 2-D wave equation on a 240×135 grid: c² 0.22, damping 0.006, 3 steps per frame.
- **Drips.** Every event in the drip score is both an impulse in the field and a volume added to a trough. The tap drips on every second beat (beatgrids.json, 0.035 each). Each timed lyric line adds a drop of 0.18 + 0.32·RMS. Question lines drop into all four troughs.
- **Needles.** The needles are x_i, dragged through the water, and they leave a wake.
- **Drains.** Drain outflow is injected into the sink's field, so the sink rings whenever the machine "recovers".
- **Rendering.** The floor is refracted through the surface normal (offset = 7·depth·∇h). Red is absorbed with depth, and one overhead specular light lights the scene.

**Homeostasis made literal.** Drain-on-step is the only way a needle returns to centre against a filling trough.

**Measured** (`MEASURES.json`):
- **Conservation.** Max |ΣL + S − 4 − dripped| = **2.0e-14** over 171,600 substeps.
- **Time in band.** Unit-frames inside the band are **0.884 for the homeostat against 0.563 for the fixed control** (no steps, no drain). Needles pinned at the trough end: **0.7% against 24.6%**.
- **Water.** Final trough levels are 1.26/0.61/0.58/0.57 for the homeostat and 3.92/3.89/2.78/3.70 for the control. The sink ends at 11.27, so all the water went downstairs.
- **Recovery after the question lines.** All four needles back in band for 0.5 s:

| question line | homeostat | control |
|---|---|---|
| 42.94 s | 8.79 s | 12.89 s |
| 54.06 s | 1.97 s | 1.77 s (the control is slightly faster here; reported as is) |
| 64.70 s | not within the song | not within the song |

The last question is the only one the machine fails to absorb before the master ends. That is measured, not staged.

**Never seen (claim: unknown, believed new).** A homeostat whose stability is paid in water to a sink, rendered as a refracting wave field, with the lyric as a drip score. "Recovery" is visibly displaced water.

**Risks.**
- The plan view reads as a diagram.
- The 12 s test has no cut: it is one continuous field.
- Ripples on the 400 px sheet cells are less legible than in motion.

### II · THE LEDGER LOOM: S111 × S047. Motif: the paper strip as ledger (film 03)

**Mechanism (a constraint system plus a data-driven edit of archive footage).**
- **Pick source.** Each video frame is one pick. The pick's row is one row of a real archive still: one still per 140 picks, alternating *The Electrician* (1942) and *Friendship Seven* (1962), hands only.
- **Compiling the card.** The row is Bayer-dithered into figure/ground and compiled into a loom-legal **damask**: warp-faced 5-end satin for figure, weft-faced for ground, so no float is longer than 4. The card (the paper strip, left) is punched with that program.
- **Wiring.** The 200 hooks are four blocks of 50, one per unit. Unit i's uniselector position is a cyclic re-wiring of its block: shift 7·(pos − pos at tile start) mod 50, so each tile starts re-threaded "by hand".
- **Steps.** A relay step tears that block sideways in the cloth and lays a red weft. Red-pencil entries ("U2>14") are written on the card at that pick.

**Homeostasis made literal.** The ledger records every regulation. A stable machine weaves a legible picture of the hand; regulation tears it.

**Measured.**
- 59 steps up to 65.6 s, and **59 red block-picks**: every step has a ledger entry and none is missing.
- 470 of 1,575 picks have cloth ≠ card, i.e. the execution departs from the claim.
- Floats ≤ 4 holds by construction of the satin (structural).

**Risks.**
- At 200 warps the woven photograph is only just legible (perceptual).
- The card reads as texture rather than as entries.

### III · THE BLIND PLATE: S111 × S081. Motif: the press flash that never shows the man (film 12)

**Mechanism (a sampling plus photochemistry model).**
- **Needles and chatter.** The four needles carry a 12 Hz relay chatter. Its amplitude rises while relays step. The 12 Hz figure is a design choice, stated as such.
- **Plate.** A white flash fires 12 times a second onto one fixed plate with memory (×0.85 per exposure), as in Marey's fixed-plate chronophotography.
- **Operator phase.** The operator's shutter phase comes from a 1-D solver (minimise Σ sin²(2π·12·δ + φ_i)): δ = 30.8 ms.
- **Hands.** The operator's hands are real archive footage, cut on each timed lyric onset, lit only by a red safelight.
- **Plate response.** The plate has the spectral sensitivity of a blue-sensitive dry plate (0.02, 0.25, 1.0). It is developed through a Hurter–Driffield curve with an inertia point (E_i = 0.12, γ = 1.6).
- **Viewer's view.** The viewer sees the red room and motion-blurred needles. The inset shows THE RECORD alone.

**Measured.**
- **Aliasing.** True chatter RMS is 0.044. Exposure-to-exposure chatter change on the plate is 0.005: at 12 exp/s the 12 Hz chatter aliases to a constant **for any phase**. The operator's phase only lowers that constant offset, from 0.054 at the worst phase to 0.030. This answers S081's open question for this model.
- **The hands on the plate.** At all three moments the hands supply **92–93% of the light** reaching the plate. Their peak exposure is 0.063–0.071, which is under the inertia point. So they leave **0 px of image where no needle shone**. They show up only as a **+8% to +22% thickening of the machine's own traces**: the man survives in the record only as a modulation of the machine.

**Risks.**
- The 12 Hz chatter and the plate sensitivity are modelled values, not measured from the 1882 apparatus (S081's "preserve timing uncertainty").
- The red full-frame hands may dominate the image.
- The 12 Hz flash is limited to a 4% brightness lift to avoid strobing.

## Genome

The full values are in `MEASURES.json → genome`.

- **Homeostat:** C 2.0, K 1.0, G 1.6, A 0.9, B 0.70, DWELL 0.35, STEP_S 0.30, NPOS 25, L0 1.0, LMIN 0.55, QDRAIN 1.1, seed 1948.
- **I:** wave and drip parameters as above.
- **II:** 200 warps, 4×50 hooks, 140 rows per still, 5-end satin, shift 7, Bayer 4×4.
- **III:** 12 exp/s, decay 0.85, sensitivity (0.02, 0.25, 1.0), safelight (0.95, 0.10, 0.02), H&D inertia 0.12, γ 1.6.

## Measured invariant (headline)

**Water conservation: ΣL + S = 4 + dripped to within 2e-14 at every substep, while the homeostat keeps 88% of unit-frames in band against 56% for the no-regulation control.** Every return to centre is accounted for as volume in the sink.

What is only **perceptual**:
- that the troughs read as water and the sink as *the* sink;
- that the cloth reads as a ledger and the hand as a hand;
- that the red room reads as a darkroom.

The 12 s test is picture-locked to the master through frame index (24 fps from t0 = 56.958 s; lyric text from cues.json). Sync is structural, not measured by an audio-visual detector.

## Source ledger

Rights for all three shots: **candidate, unchecked**. All are hands only; there are no faces.

| id | title | year | in–out (source s) | used in | url |
|---|---|---|---|---|---|
| fb98eb71-ef18-5a08-be92-1458c20d46f2 | The Electrician | 1942 | 278.745–293.293 | II (even tiles), III | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/d3276fba-0e9e-540a-b34e-d8e28bf8950e/v3-ffmpeg-openclip-1/clips/fb98eb71-ef18-5a08-be92-1458c20d46f2.mp4 |
| 51f9f132-8978-570f-8d63-38b04dd63e49 | Friendship Seven | 1962 | 836.837–842.676 | II (odd tiles), III | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/d99bb7a7-97d2-5eed-bac5-068edf71eb70/v3-ffmpeg-openclip-1/clips/51f9f132-8978-570f-8d63-38b04dd63e49.mp4 |
| 0ad9d726-c377-589e-b5ce-8262d75b2133 | Speeding Speech | 1950 | 311.712–315.382 | III | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/8ce0c21f-93aa-5c89-b2d3-76a2c56de9f3/v3-ffmpeg-openclip-1/clips/0ad9d726-c377-589e-b5ce-8262d75b2133.mp4 |

The clips are copied into `mutations/out/clips/` from the first layer's download; they are byte-identical to the CDN files. Look I uses no footage.

**Swarm prompts.** `swarms/IOW_S111.md`, `IOW_S235.md`, `IOW_S080.md` (assigned), plus `IOW_S026.md`, `IOW_S047.md`, `IOW_S081.md` (grafted). No real public statement is quoted on screen. The only on-screen words are the lyric of record and machine labels.
