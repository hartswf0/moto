# 07 · The Charitable Trust · MUTATIONS (scion layer 2)

Lead **ALL:067 (nostalgia)**. Supporting swarms OUL:exercices-de-style-animated and PAE:024 belong to the first-layer look sheet (`../looks/`, which did not exist yet when this layer ran; I left it alone). Regime **Decomposition**. Apparatus: eight gilded frames over a hotplate.

Everything here is rendered by `src/mutations.py` (`python3 -I 07-charitable-trust/mutations/src/mutations.py all`, run from the album root). It is deterministic and runs in one process; ffmpeg is used only to decode and encode. Grafted prompts were copied verbatim by `src/graft_swarms.py` into `swarms/IOW_S126.md` and `swarms/IOW_S265.md`. `swarms/IOW_S184.md` was already there and was not rewritten.

Outputs: `mutation-sheet.jpg` (3 looks at 3 measured moments), `mutation-test.mp4` (look C, 52.0–64.0 s, 960×540, 24 fps, master excerpt muxed), `measurements.json`.

## The shared mechanic: Decomposition as a solver (measured)
Each print is a sheet of paper on a hotplate coil. The model is a 2-D heat equation with an Arrhenius char rate, plus an exothermic term so that a burning front spreads on its own. The genome is `GEN = {ns:3, D:12, lam:0.3, Ea:3, k0:0.5·e^3, q:6, tau_coil:0.4, dt:1/24}`, on a 120×90 grid. The coil is an Archimedean spiral, and its heat field comes from distances to the spiral.

- **Ink burns first.** Fuel = (0.65 + 0.7·darkness of the archive frame) × paper-fibre noise. Each image's own content decides where it gives way.
- **The solver.** For each print k, bisection finds the coil power P_k at which the print's legible area (fraction of cells with char < 0.5) falls to **L\* = 0.12 at the moment print k+1 is laid**.
  - Prints are laid on the measured section boundaries of `src/beatgrids.json["07"]`: 0.000, 4.203, 7.477, 10.077, 12.678, 17.903, 20.526.
  - The concealment of print G is the cue 'I'm finna face it' (60.0 s, ASR-matched in `cues.json`).
  - Solved P = 1.49, 2.22, 11.40, 10.69, 0.87, 11.71, 0.22.
  - Legibility at each handover = 0.12 for every print (0.1199 for C; `measurements.json`).
- **What the coil shows.** The glow drawn on screen is the solved power. Short windows burn white-hot. G's window is 39.5 s, so it gets the lowest power, 0.22: the paper toasts and does not ignite until **56.19 s** (measured). Then it burns out by 60.0 s.
- **Why that matters.** The lead prompt's hard proof asks that "one concealment take longer so the audience must carry the remembered description through an unfilled interval". Here that interval was not placed by hand. The solver produced it from the section lengths.

## Graft rationale
1. **IOW:S126, *Film in Which There Appear Edge Lettering, Sprocket Holes, Dirt Particles, Etc.* (Owen Land), FILM SUBSTRATE AS CONTENT.** Its goal: "Make the normally excluded material and projection features of film available as formal variables."
   - (nostalgia) needs the offset "stored as a relation, not merely accidental timeline placement". Land's edge lettering is where a strip already stores data about its frames. So the description of image k+1 is printed on the margin beside image k.
   - It also gives a protected condition I keep: "never confuse introduced defects with historical print damage". Every burn is simulated, and every archive shot is an unburnt copy.
2. **IOW:S184, Harris Matrix (Edward C. Harris, 1973), STRATIGRAPHIC STATE GRAPH.** This is the far graft: an archaeological recording method.
   - Its goal: "Construct alternative temporal formation histories from material relations without forcing uncertain chronology into a single order". It also asks "Which relationships are directly observed versus inferred?"
   - Stacked burning prints are a stratigraphic deposit. Burn-through holes are the only place where the order is directly observed.
3. **IOW:S265, Contaminant Film Matter, MOVING IMAGE MATERIAL ENGINE.** "Make playing video behave as addressable material without losing its temporal identity". Its rule: "Particles retain declared source correspondence; test conservation or explicit loss."
   - Decomposition becomes accounting. Every pixel of every burnt print is a particle that has to end up somewhere.

## The looks (each = lead ALL:067 × one graft; all on the same solver)
**A · GATE LEDGER (× IOW:S126), carrying the album motif "paper strip as ledger" from film 03.**
- **Mechanism.** One cream paper strip runs up through a fixed gilded frame that acts as a gate over the coil. Prints exist only as edge entries until they enter the gate. In the gate they are printed and they burn. A pull-down of 0.3 s happens on each measured placement.
- **What the margin records.** The right margin is a ledger:
  - `No.k IN t_k / OUT t_k+1 L=0.12 / P*=… (solved) / NEXT k+1: <description>`.
  - OUT and L are filled only after the frame has passed, like a receipt.
  - The edge of G reads `NEXT H: a king, seated, looking straight at you · display_status: withheld`.
- **At 60.0 s** the tail of the strip clears the gate. The gate then holds only the bare coil, labelled `No.8 H · withheld`.
- **Decomposition made literal.** The strip keeps the charred cells above the gate as a record. The image is gone; the entry remains.
- **Risk.** It reads as a diagram. Text at 960 px is small.

**B · STRATA (× IOW:S184).**
- **Mechanism.** Prints are laid on top of each other in one gilded aperture. A joint stack simulation runs on them:
  - Intact upper sheets shield the coil by 60% per layer.
  - **A covered sheet is oxygen-starved.** Its char is capped at 0.55, so it tones but cannot burn through. It can burn through only once the sheet above has.
- **Panel.** A Harris matrix built only from relations **observed through holes** (pairs where layer v is seen through layer j's hole, sampled every 0.25 s and kept cumulatively).
  - Solid lines are observed. Dashed lines come from the placement log only.
  - A cycle check runs on each frame.
  - The panel counts the linear orders that the observed evidence still allows.
- **Measured.**
  - At 17.21 s: 6 pairs, 5 orders allowed.
  - At 30.48 s: 15 pairs, **7 orders**. G lies intact on top, so the evidence cannot place it. The unfilled interval of (nostalgia) appears as stratigraphic uncertainty.
  - At 60.70 s: 21 pairs, 1 order. No cycles at any moment.
  - H appears in the matrix as "withheld: no deposit".
- **Risk.** The composite image mostly looks like A's burn until late. Its strength is the panel.

**C · ASH CONSERVED (× IOW:S265). This is the pick, used for the motion test.**
- **Mechanism.** Each print is 160×120 = 19,200 pixel particles that keep their source id and colour, 134,400 in total.
  - A particle detaches when its cell's char passes 0.95. It rises on buoyancy proportional to its own cooling temperature, drifts in a curl field, and either escapes the top of the frame (declared loss, "smoke") or settles in a heap on the floor.
  - When the next print is laid, the 12% remnant is swept off as ash.
- **At 60.0 s ('I'm finna face it')** every particle that was not lost is assigned to the coil by a 1-D sorted transport: heap x-order is mapped to arc length of the spiral. The ash draws the coil from the centre outward and finishes exactly at the cue's t1, 60.92 s. It then glows as the coil heats.
- **The withheld eighth frame** "holds no throne, only the hotplate's own coil" (BIBLE). Here that coil is made of the ash of the seven pieces of evidence.
- **Risk.**
  - The plume is a stylised field, not a validated fluid. S265 itself warns against labelling it physically accurate. Treat the motion as perceptual and the counts as measured.
  - Source colours read weakly once the grains sit on the coil.

## Never seen
To my knowledge (unknown, not verified), no one has made a burning-photograph film (Frampton's own operation) in which:
- the burn rate of each image is **solved** so that its concealment lands exactly on the musical structure;
- **the pixels of what burned are conserved and counted on screen**;
- in the end those pixels redraw the heating element that destroyed them.

The eighth, withheld image is a king that is described and never drawn. What the audience gets in its place is the apparatus, built from the evidence it consumed.

## Measured invariant
1. **Offset and concealment (all looks).** For every k, legibility of print k at the laying of print k+1 is ≤ 0.12, and image k+1 is never rendered before t_{k+1} (structural: `World.state` returns None before placement). H has no asset (`H_asset_exists: false`), and its relation row is `display_status: withheld`.
2. **Conservation (look C).** On all 1,536 steps from 0 to 64 s: print + air + tray + coil + smoke = **134,400**. At 60.92 s: coil 117,171, smoke (declared loss) 17,229, all other states 0 (`measurements.json → ash_conservation`).
   - The sheet render (480×270) gives smoke 17,582 rather than 17,229. Particle-to-floor contact depends on render size. The total is still 134,400.
3. **Harris matrix (look B).** Acyclic at all three moments. Orders allowed: 5 → 7 → 1.

**Perceptual only (self-review, no independent critic):**
- whether the long toast of G (20.5–56 s) holds tension or reads as a stall;
- whether the ash forming the coil reads as "the evidence became the apparatus";
- whether A's ledger text is legible at viewing size.

The (nostalgia) acceptance tests (critic discovers the offset; a remembered detail becomes recognisable) are **pending**. Here the descriptions are printed, not spoken. The song's voice says only "You cannot make a king. / You can only ask." The offset therefore lives in text, which is a refusal of the prompt's narrator, made because the music may not be altered.

## Problems seen and fixed while looking at the sheet
- **v1.** The heat front did not propagate, so the solver saturated. Fixed by adding the exothermic term, 3 substeps and D = 12.
- **v1.** Moments 1.5 s and 30.48 s showed nothing burning. Moment 1 moved to beat 26 (17.206 s, E mid-burn). 30.48 is kept because it falls inside G's unfilled interval.
- **v2.** The Harris matrix was empty because every lower layer burnt out. Fixed with the oxygen-starvation cap and cumulative recording.
- **v2.** Look A's ledger text overflowed the strip, so the margin was widened. Look C's counter overlapped the gilt, so the sheet was moved down.

## Still open
- Look C at 60.70 s is caught mid-transport, so a tail of grains is still in flight.
- The coil spiral is the same in every look, which makes the looks share a visual signature.

## Swarm ledger
- ALL:067 (lead): `swarms/ALL_067.md`.
- IOW:S126: `swarms/IOW_S126.md` (new, verbatim from `/home/user/in-other-worlds/library/scion.html`).
- IOW:S184: `swarms/IOW_S184.md` (existing).
- IOW:S265: `swarms/IOW_S265.md` (new, verbatim).

## Relation table (ALL:067 native state)
Image k is shown from its placement time; its edge or caption describes k+1. The descriptions are newly authored, not testimony.

| k | shown | burns to L=0.12 at | describes next |
|---|---|---|---|
| A | 0.000 | 4.203 | B: an empty stage; a painted landscape for a backdrop; the footlights still on |
| B | 4.203 | 7.477 | C: a stone niche; a small bronze boy on a pedestal; an iron railing in front |
| C | 7.477 | 10.077 | D: two hands pass a pink brochure; on it, a drawn handshake |
| D | 10.077 | 12.678 | E: a fountain pen over a dollar bill, signing a ledger |
| E | 12.678 | 17.903 | F: an open palm held out against a green wall |
| F | 17.903 | 20.526 | G: a sentence in black-letter: the room where the ashes are handed to the family |
| G | 20.526 | 60.000 | H: a king, seated, looking straight at you |
| H | withheld | n/a | (none; display_status: withheld; never drawn, so no likeness) |

## Source ledger (archive; rights: candidate, unchecked)
All shots come from `archive/shortlist.json["07"]`, were downloaded to `out/clips/`, and a still was taken at the given offset.

| key | id | title | year | in–out (s) | still at | url |
|---|---|---|---|---|---|---|
| A | 408b1444-6a81-5603-9e2f-59f33e800afc | Something New From Something Old | 1958 | 690.557–697.564 | +3.0 | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/1d1276c0-4487-5026-817d-7839e10d784a/v4-conditional-luna-1/clips/408b1444-6a81-5603-9e2f-59f33e800afc.mp4 |
| B | 3ddc52a5-8170-56ba-be4d-3b2f4f7c2d43 | The Playhouse | 1921 | 664.898–677.644 | +1.0 | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/bb548fad-4836-503c-93c8-91351aa205e1/v4-conditional-luna-1/clips/3ddc52a5-8170-56ba-be4d-3b2f4f7c2d43.mp4 |
| C | 15500317-dcf8-5f53-8c58-365c2a88bb47 | Amateur Film European Trip 1930s (Part I) | n.d. | 1152.72–1156.99 | +1.0 | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/f4488237-9ff9-51da-a4fb-4cad3d048649/v4-conditional-luna-1/clips/15500317-dcf8-5f53-8c58-365c2a88bb47.mp4 |
| D | 773e6c09-bec5-5289-a970-b0fbd16a8861 | Reasons Why, The (Part II) | 1959 | 1033.47–1058.459 | +1.0 | (videoUrl in shortlist.json) |
| E | 8330f904-8f33-5df1-b391-233b82212017 | What Is Money? | 1947 | 539.639–564.497 | +1.0 | (videoUrl in shortlist.json) |
| F | cfcab5f2-6f99-5eeb-8a6c-fcdd7a588fe2 | Front Line, The | 1965 | 660.227–677.211 | +1.0 | (videoUrl in shortlist.json) |
| G | 5b135863-3d17-54f8-b720-726e16a80d9d | Het crematorium Westerveld | 1925 | 181.12–190.64 | +1.0 | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/het-crematorium-westerveld/clips/0000181120-0000190640.mp4 |

**Notes on the shots**
- **Shot G** is an archival intertitle: "Kamer waarin de asch aan de familie wordt overgedragen". My translation: "Room in which the ashes are handed over to the family". It is quoted as archive picture, with its source above.
- **Shots C and D.** C is amateur footage of a public monument and shows no identifiable people. D shows hands and torsos, no faces.
- **Rule check.** *All My Babies* is not used.
- **Unfound shots.** BIBLE's *Your Social Security* (1940) and *Hope Is in Your Hand* were searched live (`out/search_*.json`) and not found.

**Music**: `.masters/07.ogg`, excerpt 52.0–64.0 s, unaltered (AAC re-encode for the mux).
