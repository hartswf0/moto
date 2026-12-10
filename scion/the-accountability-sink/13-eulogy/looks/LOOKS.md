# 13 · Eulogy For Warren Buffett: look tests

**Lead** ALL:088 Le Quattro Volte · **Support** ALL:085 Jeanne Dielman, IOW:S124 La Région Centrale · **Regime** Succession · **Apparatus** natural-light 35mm post-satire dawn

* Sheet: `looks/test-sheet.jpg` (4 looks × 3 measured moments; every cell rendered by `src/looks.py`)
* Motion test: `looks/motion-test.mp4` (Look C, 61.765–73.557 s, 960×540, 24 fps, 283 frames, master excerpt muxed unaltered)
* Numbers: `looks/measurements.json`, `looks/sheet-cells.json` (per-cell state: holder, colonised fraction, camera pose, evening, glow)
* Rebuild: `python3 -I src/cues.py && python3 -I src/looks.py` (about 2.5 min on one process; `--sheet` for the sheet only). Shots missing from `out/` are fetched again from the CDN URLs in `src/clips.json`.

Evidence labels used below: **measured** (a number computed from the master or the render), **structural** (true by construction of the code), **perceptual** (needs a viewer), **unknown**.

## What the measurement changed in the bible (measured)

The bible puts the 12× refrain "from 61.8 s". That is only the one repetition the ASR managed to time (match 0.64). `src/cues.py` template-matches that sung line (chroma + MFCC of the harmonic part, one period long) against the whole master:

* **Period:** 5.898 s, which is 15.99 beats (the autocorrelation peak of the harmonic mid band). One refrain is 16 beats.
* **Onsets:** 38.174, 44.071, 49.969, 55.867, **61.765**, 67.663, 73.561, 79.459, 85.357, 91.278, 97.152 and 103.050 s. That is **exactly 12 repetitions**, starting at 38.17 s, which is 1.57 s after the section boundary at 36.60 s.
* **Match scores:** 0.52–1.00. The 12th was tested with the sung-line part of the template only, because the master ends 4.5 s after it. It scores 0.796.

So the refrain is not "the final minute". It is the last 69.4 s, **64.5 % of the song**. Every look uses these 12 onsets as its clock. The bible's "camera finds the 03:14 clock at 03:16" cannot happen under album rule 6: the clock reads 03:14:00 + master time, so it ends at 03:15:47.6. In C the clock is found at 03:15:01–03:15:13 (measured: in view for 180 of the 283 motion-test frames).

The defining passage stays where the bible put it (the timed refrain at 61.765 s). The motion test covers refrains 5 and 6.

## Swarm reading

### ALL:088 Le Quattro Volte (lead)
* **Theorem.** "Transfer narrative attention from a person to an animal, a plant, and a material process without making each merely symbolize the person … through a visible shared world and changed duration."
* **Hard proof.** The garden workbench: a cracked pot, then a recorded insect, then a leaf, then the pot reused, "allowing the original person to remain absent."
* **Taken.**
  * Attention-holder state and the handover event, as explicit records (`RELAY` in `looks.py`: id, t0, t1).
  * Observed nonhuman action intervals at their own duration: every holder plays **at 1.0× source speed, once, contiguously** (structural).
  * Shared spatial anchors: in A, the handover lands where the old holder has gone still. In C, all the holders share one ring-shaped world, and the camera passes from one to the next through it.
* **Refused.** "One soul across successive lives" (the research note marks it as poetry). No holder stands for Buffett or for the worker. The swallows are not "grieving", and no label says so. I also refused the bible's sparrow: no sparrow shot was found. The birds are a bird on a wire and barn swallows, and they are named as what they are.

### ALL:085 Jeanne Dielman (support): what it changes
* **Theorem.** "Train the viewer to notice a small deviation by first giving ordinary work a stable, intelligible duration and order."
* **Hard proof.** A closing routine done three evenings running. On the third, a wet tag will not separate, "hold through the actual rearrangement of the task."
* **Taken.** The measured refrain is the routine: the same line, 12 times, 16 beats each. Look B gives the worker one fixed frame and a task-state ledger, one row per "evening" (per 16 beats). The routine advances only as far as the master's energy pays it, so the deviation is real and measured: the routine completes on some evenings and not on others. Look D takes the deviation principle too: labour stops at refrain 1, and the light keeps growing anyway.
* **Refused.**
  * Staging a fiction with a performer. This film is archival.
  * Any "distressed face".
  * Any overlay that announces the deviation. The ledger is a separate instrument panel, never drawn over the picture.

### IOW:S124 La Région Centrale (support): what it changes
* **Goal.** "Generate unfamiliar spatial experiences through programmable camera motion rather than conventional human viewpoint."
* **Atomic state.** "camera pose, rotation axis, path, lens, time, sound cue"
* **Proof.** "check path continuity and collision"
* **Taken.** Look C is a camera head with explicit yaw, pitch and roll laws, a 62° lens, and sound cues (the measured refrain onsets). Its path checks are measured: continuity, monotonicity, comfort speed, and that the camera never collides with (re-enters) an earlier sector.
* **Refused.** Snow's 180-minute endurance and his unbounded rotation. The roll makes exactly one turn over 12 refrains (5.09°/s), and the optical axis never exceeds 28°/s. A "machine reconstruction" is disclosed as such: this is a virtual head over flat archival frames, not a recorded rig.

### Regime: Succession, made literal
* **A:** the next species colonises only the ground the current one has stopped using (pixels with the longest measured stillness). Its seed lies dormant (a held in-point frame) until its tenure begins.
* **C:** the camera's longitude is monotone, so no earlier holder can be seen again. The world keeps each holder's last played frame: the place persists, altered.
* **D:** succession as sediment. Earlier labour remains as light in the buffer and is overgrown by interest.

## The looks

### A · TENURE SUCCESSION *(claimed new)*
* **Mechanism.**
  * Eight real shots form the relay: loading tank and rail spur at morning → bird on a wire at dawn → barn rafters in hard light → swallows chasing an intruder (a real event: motion 7–12 units for 8 s, then still) → coffee pot and cup (*This is Coffee*, 1961; hands only) → low fog → foggy-field time lapse → morning tree.
  * For the last 60 % of each tenure, the next holder grows into the frame.
  * Which pixels go first is computed from the outgoing shot's own **measured stillness tenure**: the time since each 160×90 cell last moved by more than 3 grey levels, frame-differenced, with global flicker removed. That map is mixed 55/45 with seeded "lichen" value noise, then ranked.
  * Wherever the bird or the swallows are still acting, the old holder keeps the ground longest.
* **Genome.**
  * `colonise_frac=0.6, motion_thr=3.0, noise_mix=0.45, edge=0.035, smooth_px=5, rim=0.05`
  * Tenures: section boundaries (7.407, 32.926), refrain 1 (38.174), and then the real clip durations counted back from the last sample (56.971, 65.847, 78.025, 94.976).
* **Regime.** Tenure by activity. Stillness is vacancy.
* **Why new.** Most transitions are designed in advance (dissolve, wipe, morph, luma matte from the incoming image). Here the transition's shape is computed from the outgoing documentary shot's own measured behaviour over its whole tenure. The animal decides how long it holds which part of the frame. I know of no film or tool that does this. That is a claim, not a survey.
* **Risks.**
  * Static holders (tank, fog) have uniform tenure, so the noise decides. Their colonisation reads as decay, not as a consequence.
  * At 61.76 s the dark fog seed in the warm coffee frame reads as mould (perceptual, visible on the sheet).
  * The incoming seed is a held frame, a disclosed freeze.

### B · TWELVE EVENINGS
* **Mechanism.**
  * A fixed 4:3 frame shows one 1948 industrial-film worker, seen only from behind, carrying a crate into a dark doorway (*What Is Business?*, clip time 7.7–15.0 s).
  * Every 16 beats is an evening: the 12 measured refrain onsets, extended back on the measured period through the verse, 19 evenings in all.
  * Within an evening the walk advances by the cumulative harmonic mid-band energy of the master, normalised by the median evening (EREF = 40.24). The worker reaches rest (the empty doorway) only if the song pays enough that evening.
  * The right-hand ledger has one row per evening. Each column is the doorway slit at that phase, so 19 rows stack like a time-card rack.
* **Measured deviation (final progress per evening).**
  * Verse evenings: 0.17, 0.46, 0.37, 0.61, 0.37, 1.00, 0.55. They stall.
  * Refrain evenings: 0.99, then 1.00 ×8, 0.93, then **0.21** for the last (the master fades out at 107.16 s).
  * The routine is learned by the refrain and broken only at the end. The final evening never completes.
* **Regime.** Succession of evenings: each row replaces nothing, and the rack fills.
* **Risks.**
  * It is one archival take repeated. This is editorial repetition, not twelve observed evenings, and LOOKS discloses it.
  * The time-warp is a speed change of archival footage (disclosed).
  * At 270 px the ledger rows are thin (perceptual).
  * The worker is anonymous, but he is a real person in a 1948 sponsored film, used without satire.

### C · REGION RING *(the pick; also new)*
* **Mechanism.**
  * The same eight relay shots are mapped onto a ring of 42° sectors on a sphere, with an unfilled dark sector from 315° to 339°.
  * Beyond each frame's top and bottom, its own edge row smears out as sky and ground.
  * Each sector is dormant (in-point frame) before its tenure, plays at 1.0× during it, and keeps its last frame after it.
  * A virtual head looks out from the centre:
    * **Yaw** interpolates sector centres at tenure midpoints, plus up to 6° pushed **only by real rightward animal motion**: the cumulative positive part of the motion-energy centroid offset of the visible holder. It is monotone by construction and by measurement.
    * **Pitch** is phase-locked to the measured refrain onsets. Each "Tell me which one…" begins with the camera looking up. The amplitude ramps from 3° to 26° over refrains 1–6, changing only between onsets.
    * **Roll** makes one full turn across 12 refrain periods.
  * The album's clock (a code-drawn emblem, 03:14:00 + master time, no numerals) hangs in the sky where the thermos-pot sector hands to the fog sector.
* **Genome.** `sector=42, fov=62, steer_deg=6, pitch_verse=3, pitch_refrain=26, roll_turn=360, clock_lat=19, clock_r=4.6, frame_line=0.012`
* **Regime.** Monotone longitude means succession without return. Animals push the camera forward; nothing can pull it back.
* **Why new.** A Snow-style programmable head whose program is written partly by the measured movements of the animals it films, inside a world built from the relay itself. Here Frammartino's handover is performed by the apparatus, not by a cut.
* **Risks.**
  * Roll and pitch at 26° can make viewers seasick (p95 axis speed 27.2°/s).
  * The smeared edge rows streak like rain when the camera looks far up or down.
  * The 4:3 frames inside 16:9 sectors show visible frame lines. I keep them as the "strip of film" seam.

### D · INTEREST ON LIGHT
* **Mechanism.**
  * The dawn plate (Morning Tree, in-point, held) is lit only by a 160×90 light buffer.
  * From 0 to 38.17 s the buffer receives the measured motion energy of a 38.17 s labour reel: *What Is Business?* 0–24.49, *Industry on Parade* 0–4.80, *Biological Control* 24.40–33.30 (tractor). The labour pictures themselves are never shown.
  * Every frame the buffer compounds at 2 % per beat.
  * At refrain 1 the deposits stop and the light grows on interest alone. Measured mean glow: 0.003 at 0.18 s, 0.168 at 25.68 s, 0.321 at 38.17 s, 0.718 at 61.76 s, 0.984 at 90 s, 0.999 at the end. "You made money in your sleep", as a photochemical process.
* **Genome.** `rate_per_beat=0.02, glow_at_r1=0.33, plate=2040b895@0`, labour reel as listed.
* **Regime.** Sediment: earlier labour persists and is buried under its own interest.
* **Risks.** This is the satire's own mechanism (compounding), and the film was meant to put the joke down. I keep it as the foil, the look that shows what the eulogy refuses. The whiteout from about 85 s to the end is a held, almost blank image.

## Pick: C, REGION RING

* It is the only look in which all three swarms act at once and none is a caption:
  * the relay (088) is a place you can turn around in;
  * the routine (085) is the 12 measured refrains driving the head's pitch and roll like a daily task;
  * the nonhuman camera (S124) is literal.
* It also delivers the bible's defining image, the camera finding the 03:14 clock, honestly bound to master time.
* A is the best still image and should become C's transition rule in the full film: the sector boundaries could be tenure-matted rather than frame-lined. That is the next experiment, not yet run.

## Measured invariants

**Primary invariant: the camera never returns, and it keeps time with the measured song.**

| check | value | label |
|---|---|---|
| yaw monotone over the whole song (24 fps) | min Δyaw = 0.0°, `C_yaw_monotone: true` | measured |
| furthest yaw seen vs the first earlier sector's re-entry | 333.0° < 339.0° (the camera looks into the empty sector, never back at the tank) | measured |
| pitch peaks vs measured refrain onsets (12) | 0.7–19.3 ms, all under half a frame (20.8 ms) | measured |
| optical-axis speed | max 27.98°/s, p95 27.24°/s; roll max 5.09°/s | measured |
| motion test pixels | 283 frames; mean \|Δframe\| 7.67, max 15.44 (0–255 grey, 160×90); no frame > 25 (no hidden cut) | measured |
| motion test duration | video 11.792 s, audio 11.776 s, 960×540, starts at refrain 5 onset 61.765 s | measured |
| relay holder index monotone; every holder at 1.0× | `relay_monotone: true`; src = t − t0 | measured / structural |
| B: last evening incomplete | final progress 0.209 | measured |

**Only perceptual (no critic yet):**
* whether attention actually feels handed on rather than wiped;
* whether the swallows' chase reads as an event and not a cutaway;
* whether C's roll feels like a nonhuman gaze or like a screensaver;
* whether the clock reads as found, not placed.

**Independent critic:** pending. This is self-review only, and acceptance is pending.

## Source ledger (all rights: candidate, unchecked)

| id | title | year | clip in/out (source s) | used | look | url |
|---|---|---|---|---|---|---|
| 5968b39b-d1d5-590a-9016-997f993b6d2b | Loading Tank And Railroad Spur In Morning | 2007 | 0–10.945 | 0–7.41 | A, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/c07eff1a-b928-58f1-8671-7af7c6c44faf/v4-conditional-luna-1/clips/5968b39b-d1d5-590a-9016-997f993b6d2b.mp4 |
| d9902e1d-14ec-5591-b63a-1ebe30b9c3ab | Bird On A Wire (Wide Screen 16:9) | 2007 | 0–33.701 | 0–25.52 | A, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/851c5d7b-f240-5e0b-a107-857a6d446e6c/v4-conditional-luna-1/clips/d9902e1d-14ec-5591-b63a-1ebe30b9c3ab.mp4 |
| d7afd25e-dbf4-50f6-ae49-0a5ec811f47e | Anatomy Of An Ancient Barn 6 – Rafters | 2007 | 0–16.317 | 0–5.25 | A, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/0874f38b-1398-5120-81d4-b5419107841d/v4-conditional-luna-1/clips/d7afd25e-dbf4-50f6-ae49-0a5ec811f47e.mp4 |
| 34dfbaf9-b3d4-57a4-b214-b4c098853c61 | Swallows – Chasing An Intruder | 2007 | 0–21.422 | 0–18.80 | A, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/2872a1f0-357a-58a5-a34e-5823a2f1d2c8/v4-conditional-luna-1/clips/34dfbaf9-b3d4-57a4-b214-b4c098853c61.mp4 |
| 232e5533-4716-5ca7-903f-6cd48f258c46 | This is Coffee | 1961 | 40.107–48.982 | all (8.876) | A, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/this-is-coffee/clips/0000040107-0000048982.mp4 |
| f96fce81-93a9-5d5c-ba11-0e5629d96a00 | Low-Lying Fog (Wide Screen) | 2007 | 0–12.179 | all | A, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/a2498e0e-67e2-563d-9603-8632473d2a21/v4-conditional-luna-1/clips/f96fce81-93a9-5d5c-ba11-0e5629d96a00.mp4 |
| 7258f9e7-6a45-50ad-ae3d-77ac74301372 | Foggy Field – Time Lapse (Wide Screen 16:9) | 2007 | 0–16.951 | all | A, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/02674e3a-1691-53ba-bfa9-3e2493ec5651/v4-conditional-luna-1/clips/7258f9e7-6a45-50ad-ae3d-77ac74301372.mp4 |
| 2040b895-b524-5a2e-ba43-2b2e2bc5cafb | Morning Tree | 2006 | 0–12.58 | all; D plate = frame 0 | A, C, D | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/51f071df-568d-5e3b-b1cd-d971686d1f09/v4-conditional-luna-1/clips/2040b895-b524-5a2e-ba43-2b2e2bc5cafb.mp4 |
| 48e57102-bf0c-5d29-916f-db62ef68ca8c | What Is Business? | 1948 | 344.044–368.502 | B: clip 7.7–15.0 (source 351.74–359.04), shown; D: 0–24.49, motion only | B, D | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/22d096f5-d673-5471-9163-6d17290c193b/v3-ffmpeg-openclip-1/clips/48e57102-bf0c-5d29-916f-db62ef68ca8c.mp4 |
| 9a0462ff-0852-5cdd-b327-99083030e517 | Industry on Parade: Paperman's Paper, Ink Inc., Use and Discard | n.d. | 543.544–548.348 | 0–4.80, motion only (never shown) | D | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/a5bed98f-bba0-508b-af4d-02cd511d5ae8/v4-conditional-luna-1/clips/9a0462ff-0852-5cdd-b327-99083030e517.mp4 |
| 8bc0b058-a25e-5814-b3ee-0eb41f9da5aa | Biological Control – A Natural Alternative | 1989 | 1499.23–1532.53 | 24.40–33.30, motion only (never shown) | D | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/f3533ee2-005b-5abe-8bba-0ecbadba1178/v4-conditional-luna-1/clips/8bc0b058-a25e-5814-b3ee-0eb41f9da5aa.mp4 |

* **Searches run** (live, at least 3 s apart): "grain elevator at sunrise", "pouring coffee from a thermos", "night shift worker asleep", "sparrow on a grain elevator", "sunlight through a window onto an empty bed", "wheat stubble field at dawn wind". Raw results are in `out/search_*.json`.
* **Not found:** a sleeping worker that is not a private individual (the results were courtroom, inspection and guard footage, all rejected), a sparrow, and a real grain elevator.
* **Unused archive the bible planned:** the Ivan Besse films, *Henry Browne, Farmer* and FSA 1938 Nebraska are not in this sheet. Unknown: whether the lab holds them.
* **Hard rules kept:**
  * No likeness of Buffett and no synthesised person.
  * No real quotation on screen.
  * No text in any cell. The clock has no numerals.
  * *All My Babies* is not used.
  * The master is unaltered (excerpted with `-ss/-t`, encoded once to AAC).
