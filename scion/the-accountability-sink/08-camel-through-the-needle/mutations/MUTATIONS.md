# 08 · Camel Through the Needle: mutation layer

Second-layer swarm. Lead **PAE:008** (Sutherland, Constraint Sketchpad), crossed with three grafted swarms that are not assigned to this film. Regime **Coevolution**. `looks/` and the film's `src/` were not touched. Everything here was rendered by `src/mutations.py` in one process:

```
cd /home/user/moto/scion/the-accountability-sink
python3 -I 08-camel-through-the-needle/mutations/src/graft_swarms.py IOW:S047 IOW:S205 IOW:S108   # verbatim prompt copies (skips existing)
python3 -I 08-camel-through-the-needle/mutations/src/mutations.py inv     # invariant.json
python3 -I 08-camel-through-the-needle/mutations/src/mutations.py sheet   # mutation-sheet.jpg + sheet-measures.json
python3 -I 08-camel-through-the-needle/mutations/src/mutations.py video C # mutation-test.mp4 (212.0–224.0 s)
```

Outputs: `mutation-sheet.jpg` (3 looks × 3 measured moments), `mutation-test.mp4` (12.0 s, 960×540, h264 + aac excerpt of `.masters/08.ogg` 212.0–224.0 s, unaltered), `invariant.json`, `sheet-measures.json`.

## 1 · What the first layer has, and what it lacks

The slate (BIBLE §08) has the right joke: an unsatisfiable constraint, "camel passes through eye", which the solver relaxes by growing the eye. In the slate, though, the camel and the needle only *scale together*. That is co-variation, not coevolution. Nothing selects anything, nothing answers anything, and Duchamp's rotor and Whitney's rosettes are decoration on top. The grafts below make each side of the relation an agent with its own fitness, material or physics, and the other side has to answer it.

## 2 · Grafts (prompts copied verbatim to `swarms/`)

| id | family | why it pushes this film hardest |
|---|---|---|
| **IOW:S205** An Evolutionary Architecture (Frazer, 1995) | physical / design machine | Its goal is to "explore population-based spatial designs under changing fitness criteria". The camel and the needle become two **populations**, and each one's fitness is defined by the other. That is coevolution in the literal, biological-computational sense, and Sketchpad becomes the phenotype engine. The swarm insists on "No proxy score treated as architectural adequacy; preserve rejected lineages", so every generation is kept (`out/coevo_*.pkl`) and the losing population is shown on screen. |
| **IOW:S047** Jacquard punched-card loom (Lyon, 1801) | physical machine, far from the CRT register | In a Jacquard head, horizontal **needles** pass through the **holes of a card**. The camel is the holes, so "camel through the needle" turns into machinery. The swarm's demands are "Convert patterns into reversible loom-compatible selection schedules" and "Verify every pick against machine configuration". The card chain is a paper strip, so this look carries the album's **paper-strip ledger** motif from film 03. It also keeps open the question the prompt asks: "Who produced and repaired the cards?" |
| **IOW:S108** Magnet TV (Paik, 1965) | physical field / apparatus, far | "The magnet makes a normally hidden signal path experimentally accessible." The needle is **magnetised** and its field bends the vector beam that draws the camel. The beam is Sutherland's own medium. Paik's distortion is fought by Sutherland's solver. The prompt's atomic state ("field parameter, simulated beam, pixel coordinate, distortion, observation") is exactly the record the look keeps. |

Rejected candidates: IOW:S081 (Marey's chronophotographic gun, slit-scan camel). Film 09's mutation layer had already grafted it, so I took it out to keep the album diverse. IOW:S068 (Muybridge): there is no usable camel footage. The CLIP search of the lab index for "a camel walking in the desert" returned *Iraq* (1951) at best, which shows identifiable private individuals (children), so it is excluded. *De Joodsche invalide* (1939) topped the loom query but shows care-home residents, so it is excluded too.

## 3 · The shared mechanic: Coevolution (measured, not captioned)

`coevolve()` runs once with seed 8 and runs **one generation per measured beat** (`beatgrids.json["08"].beat_times`, 360 beats).
- **Camel population (24):** genome = 7 genes. Gene 0 is overall size (valuation). Genes 1–6 are leg, body, hump, neck, head and tail proportions, which mutate 4× slower. Phenotype = the **Sketchpad constraint graph** (16 points, 26 distance constraints read off a rest-pose template, plus 4 hoof contact pins), solved by Gauss-Seidel projection. Linkages with residual > 3 % are culled. Fitness = 1.5·log(height·length) + 0.15·(fraction of needles it passes).
- **Needle population (24):** genome = log eye height. Fitness = mean over camels of min(eye/camel, 1) + 0.1·(fraction admitted) − 6·max(0, eye/mean camel − 0.9). The last term is the cost that keeps a needle a needle.
- Truncation selection (top third) with elitism. **At 221.46 s** ("…making the needle any wider", cues.json) camel selection stops ("your financial biography has reached its inevitable ending"). A single Sketchpad equality constraint then sets eye = camel + 1 px in display space, and the beam goes off at 222.64 s (the line's t1).
- All three looks read this one trace. A shows the populations. B maps eye/camel onto the **number of needles in the Jacquard head**. C maps the camel's **growth rate** onto the needle's **magnetic moment**: the faster the camel grows, the harder the needle pushes back, and a frozen camel means a demagnetised needle.

## 4 · The looks

### A · Specimen Tray: PAE:008 × IOW:S205
- **Mechanism.** P31-phosphor vector CRT. The elite camel walks (hoof pins follow a 4-beat gait) at the elite needle. All 24 camels sit along the floor and all 24 needle eyes along the top. A log oscilloscope trace plots camel against eye over generations. The **gen-0 camel and needle are ghosted at today's scale**, so the 96 years are visible: at 221.9 s the original camel is a 3-pixel speck.
- **Genome.** `NP=24`, σ_size=0.010, σ_shape=0.0025, σ_eye=0.02, cull residual 0.03, needle cost 6·(eye/mean−0.9)+, seed 8.
- **Primitive shown.** Constraint graph and residual (lead). Population, lineage and changing fitness (graft).
- **Risk.** Reads as an instrument panel. The joke lands only if the ghost and the multipliers are legible at film size. Perceptual, not tested on a viewer.

### B · Needle Bank: PAE:008 × IOW:S047 (carries the **paper-strip ledger**, film 03)
- **Mechanism.** The solved linkage is rasterised onto design paper whose resolution grows with the valuation (picks = 34 + 16·ln(camel×)). It is then compiled as **damask**: camel = warp-faced 5-end satin, ground = weft-faced satin. The head has `needles = round(camel_ends · eye/camel)` needles. A column with no needle can never lift and is left unwoven (red). Inside the bank, a constraint pass inserts binding points wherever a thread floats over more than 5 crossings. The cloth is woven pick by pick (8 picks per beat), and its threads are **real frames of the 1948 archive shot** (warp texture for lifted cells, the same footage rotated for weft). The card chain on the left is the **ledger**: each card is one pick, holes that have no needle are printed red, and the edge reads `P### ok` or `P### -n`.
- **Measured at the three moments** (`sheet-measures.json`): 40 needles for 46 camel ends (7 unwoven) → 79 for 90 (12 unwoven) → 140 for 139 (surplus 1). Float violations after repair: 0, 0, **1**. At the final moment the repair pass oscillates and leaves one float > 5. This is flagged on screen and not hidden.
- **Risk.** It is the densest look and the card is unreadable at sheet size. It can claim to be "new" only as a pairing: no Jacquard–Sketchpad–coevolution piece is known to me (unknown, not searched exhaustively).

### C · Magnet Needle: PAE:008 × IOW:S108 (picked for the motion test)
- **Mechanism.** A point dipole (moment m along the needle axis, softened r₀=0.25) sits in the eye. Each beam sample is displaced by v×B, and the displacement saturates at 0.45 camel heights to model finite beam energy. Before drawing, the **Sketchpad solver pre-compensates the drive**: for each joint it solves q + D(q) = p by fixed-point iteration (40 steps). Joints where it does not converge are **unsolvable** and marked with a red ✕ at the target they could not reach. Strokes are interpolated in *drive* space and then bent by the field, so the joints land exactly and the lines between them bend. The camel presses its nose to the eye and walks in place. Faint streamlines show the deflection field. m = 9·(smoothed d log camel / d generation).
- **Measured:** m = 0.103 / 0.111 / 0 and unsolvable joints 16 / 22 / 0 at 23.76 / 129.68 / 221.9 s. At 221.46 s the field collapses, the camel snaps back to its true outline for the first time in the film, and the eye stands 1 px taller than it.
- **Motion test** (212.0–224.0 s). From the beatgrid boundary at 220.311 s (−22.4 dB section, tape slow) the CRT **refresh fraction follows the measured RMS of the master** (`clip(1 − drop_dB/18, .12, 1)`), so the beam re-traces only part of the frame and the rest decays. At 222.64 s the beam goes off and only the phosphor decays (×0.86 per frame).
- **Why it is the strongest, and what I believe is new (perceptual claim).** The punchline is staged as physics. Before the last line you never see the camel's real shape, only the shape the needle's resistance lets through. The red ✕s are the solver admitting where it cannot comply. I know of no work that puts Paik's magnet distortion in a closed loop with a constraint solver that pre-distorts against it (unknown, not exhaustively searched).
- **Risk.** At 1080p the bent neck can read as a drawing error rather than a force. The streamlines need to be brighter in a full cut. There is little whole-body motion; the 8-beat phrase needs a Whitney oscillator (PAE:006) on m to breathe.

## 5 · Measured invariant (`invariant.json`)

**Eye/camel ratio of the elite pair < 1 for every generation before 221.46 s.** Measured over 353 generations: max **0.8946** (at 81.85 s), min 0.5747, **0 violations**. At the final frame the eye − camel gap is **1.000 px** (Look A display scale). Max linkage residual in the rest pose = 9.4e-12. The camel grew **×80.2** and the needle eye **×121.5**: *the needle did widen, faster than the camel in proportion, and never caught up*. This is a measured property of this seeded run. It is structurally encouraged by the needle cost term, not guaranteed by it. The final +1 px is imposed by a solver constraint and is not evolved: in the last generation the GA population still passes 0 of 576 pairs.

Only perceptual (not tested on any viewer): whether the gen-0 ghost reads as "96 years"; whether C's bent neck reads as resistance; whether the refresh slowdown reads as tape slow.

## 6 · Honesty labels
- *Measured:* all numbers in §4–5 and the cue/beat times (cues.json, beatgrids.json). The RMS-driven refresh was measured from the master at render time.
- *Structural:* the GA, the solver, the satin compile, the float check and the dipole model run in code. The dipole is a 2-D proxy, not a CRT electron-optics simulation, as IOW:S108 asks: "Declare simulation limits".
- *Unknown:* novelty claims. No independent critic has watched the motion test. The swarms' tribunal step was **not run**.
- *Not done:* Duchamp's rotor and Whitney's rosettes (the film's supporting swarms) do not appear in these mutations, by design. A full cut should bring them back for the Giving Pledge verse.

## 7 · Source ledger
| id | title | year | in/out (source s) | used | url | rights |
|---|---|---|---|---|---|---|
| 0b465162-18e6-5d1c-ba19-63f3ca660731 | How Textile Mills Are Modernizing | 1948 | clip 730.53–760.26; frames used 743.13–746.33 (clip 12.6–15.8 s, 10 fps, greyscale) | Look B warp and weft texture | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/7db721e2-a7a5-5c26-aed1-f704556e0728/v3-ffmpeg-openclip-1/clips/0b465162-18e6-5d1c-ba19-63f3ca660731.mp4 | candidate, unchecked |

Frames used show only warp threads and heddles, no people. Downloaded copy: `out/clips/0b465162.mp4` (sha1 1f25fd38…). Music: `.masters/08.ogg` 212.0–224.0 s, unaltered excerpt. No likeness, no fabricated documents, no on-screen quotation of real statements.
