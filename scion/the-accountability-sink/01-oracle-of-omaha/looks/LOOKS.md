# 01 · The Oracle of Omaha: look test

Lead **PAE:003** (Max Ernst, surreal collage grammar). Support **ALL:068** (Powers of Ten, calibrated scale passage) and **IOW:S184** (Harris Matrix, stratigraphic state graph). Regime: **Stratigraphic**. Apparatus: **hinged copperplate scale collage**.

* **Rebuild:** run `python3 -I src/fetch.py` first (it downloads 10 shots into `out/`), then `python3 -I src/looks.py`. That writes `test-sheet.jpg`, `motion-test.mp4` (look A), `motion-test-C.mp4` (look C, extra) and `measurements.json`. A full run takes about 49 s with 2 processes. The sheet is byte-identical across two runs (md5 `e67bab54…`, measured).
* **Code:**
  * `src/genome.py` holds the shared state: word-locked events, the six contexts, deposition and excavation windows, the Harris matrix (transitive reduction plus cycle test) and the dollar steps.
  * `src/engrave.py` is the code engraver and the copper and paper materials.
  * `src/look_a.py`, `look_b.py` and `look_c.py` are the three renderers, each with `render(t)`.
  * `src/looks.py` builds the sheet, the motion tests and the measurements.

## The three moments (same for every look)

| moment | cell time | lyric of record | timing source |
|---|---|---|---|
| M1 | 35.54 s | "Everybody relax. This a barn." | cues.json line onset 34.94 s, +0.60 s |
| M2 | 63.28 s | "…we replaced the barn with a balance sheet" | cues.json line 60.84 s; ASR word "balance" 62.78 s, +0.50 s |
| M3 **defining** | 263.93 s | "Just the little house." | cues.json 262.88 s; ASR word "house" 263.38 s, +0.55 s |

**Every event is locked to an ASR word onset in `src/asr.json`.** No time is hand-set. The defining passage is driven by the four negations:

| ASR word onset | lyric | plate lifted |
|---|---|---|
| 253.44 s | **Not** the railroads | PL.VI, 10⁶ m, continental rail lines |
| 254.76 s | **not** the utilities | PL.V, 10⁵ m, utility grid / township ledger |
| 255.72 s | **not** the factories | PL.IV, 10⁴ m, city and factories |
| 256.44 s | **not** the concentration… | PL.III, 10³ m, elevators and yard |

The plates then hold through the 4 s gap after "economy" (258.82 s). PAE:003 says: "choose a held tableau and animate only one intrusion." On **"Just"** (262.88 s) PL.II, the barn, lifts. The house lands at exactly **"house"** (263.38 s).

**The forward deposits** follow the same rule: "build bigger ones" 12.54 s, "This Berkshire" 44.12 s, "considerably larger infrastructure" 53.34 s, "balance" 62.78 s and "Oracle of Omaha" 71.70 s.

## Swarm reading

**PAE:003, Ernst (lead).**
* **Theorem:** "Construct impossible worlds whose visual surfaces feel uncannily continuous… Make one hybrid image capable of causing the next."
* **Hard proof:** the lion-headed magistrate, the flooded drawing room, the winged window, "a three-beat animated collage with one visual motif repeating in changed function."
* **What I took:**
  * Engraving source fragments: every observed plate is code-engraved from a real archive frame.
  * Compositional seams, deliberately emphasised: die-cut windows, bevels and hinge pins.
  * Hybrid nouns: the barn with a house for a door; the elevator yard with a barn in it. Each plate literally carries the next one as its inlay, so one image causes the next.
  * One recurring icon, the little house, repeated in changed function:
    * in A it is the innermost plate;
    * in B it is the bottom stratum and then the whole section;
    * in C it is the unit of value every mark is made of.
* **What I refused:**
  * The lion-headed magistrate, and any animal-headed authority. Any man-shaped authority figure in this album reads as Buffett, and the hard rule forbids a likeness.
  * Found 19th-century engravings. None are rights-checked here. The "engraving" is a code burin over cleared-candidate archive frames, and it says so on every plate ("observed: engraved from an archive frame").
  * "Purposeful sound" of our own. The master is the only sound.

**ALL:068, Powers of Ten (support).**
* **Theorem:** "Carry one located subject across orders of magnitude while preserving the viewer's ability to understand where it is."
* **Hard proof:** the thread through repaired fabric, with "documented tenfold field-width steps… When an observed image is unavailable, pause at a visible seam and move into a plainly identified drawing or model."
* **What it changed, concretely:**
  1. **Every plate is one declared field width, 10^k m.** It carries an engraved scale bar for 10^(k-1) m. The inlay of the plate below is exactly 1/10 of the width, measured at 96/960 px on all five plates.
  2. **Each hinge is accompanied by an exact ×10 lens move**, with exponent c(t) interpolated with smoothstep.
  3. **10⁵ m and 10⁶ m have no observed image**, so they are drawn as schematics and stamped "SCHEMATIC MODEL: no observed image at this scale" (protected condition 3). The 10⁵ m plate is still calibrated: it is the US Public Land Survey grid of 1-mile sections and 6-mile townships at 15.45 px per mile for a 100 km field. That grid is a real ledger laid on the land, and the "balance sheet" deposits on the word "balance".
  4. **In look C the units change from metres to dollars.**
* **What I refused:**
  * Geographic anchoring. The anchor is geometric: the screen centre and house #0. It is not geographic, because the observed plates come from four different places:
    * a desert house from *Boulder Dam*;
    * a Dutch barn;
    * an elevator from *Big Trains Rolling*;
    * a California aerial.

    This is the Ernst "impossible world". ALL:068's "geographically **or geometrically** consistent" allows it, and every plate states its source.
  * The cosmic and atomic extremes. Six steps only.

**IOW:S184, Harris Matrix (support).**
* **Thesis:** "Construct alternative temporal formation histories from material relations without forcing uncertain chronology into a single order."
* **Proof:** "Reject temporal cycles in asserted order; preserve uncertain or contradictory relations rather than erase them."
* **What it changed, concretely:**
  1. **The zoom is a stratigraphy.** Zooming out deposits a plate on top. Zooming in is excavation in reverse order of deposition; you cannot lift PL.III before PL.IV. Lifted plates are never deleted. They hang as edges in the top band and stay in the matrix as "exc. 254.76".
  2. **The matrix is computed, not drawn by hand.** `genome.harris(t)` records an observed "X above Y" when X is laid directly on Y, and keeps only direct relations (transitive reduction: 5 edges). It then tests the order for cycles: acyclic, measured.
  3. **A real contradiction is kept, not erased.** By deposition the barn (C2) lies above the house (C1). By date, the 1958 house is younger than the Luke 12 parable, which puts C1 above C2. Merging the dated assertion into the observed order creates the cycle **C1 > C2 > C1**. The code detects it, and the assertion is kept in its own red layer, labelled "kept apart". This is S184's "temporal relation versus spatial map" tension, and it is also the song's joke: the oldest story sits on top of the newest house.
* **What I refused:** the "100× failure point" throughput metrics and the incumbent-economics section. They have no picture in them.

**The BIBLE hypothesis, kept and changed.** I kept the barn → elevator → rail yard → … → economy zoom and its reversal onto the house. I changed the strata order so the reverse passage obeys the words: each "not the X" lifts the plate that shows X. I also put the house at the **bottom** of the stack, not the barn. The lyric dates it to 1958, and that choice is what creates the C1/C2 dating contradiction above. The FSA Omaha photographs (LoC) named in the BIBLE were not fetched; the plates use Cineosis shots instead. That is a gap to close before lock.

## The looks

### A · HINGED COPPERPLATES (the pick)

* **Mechanism.**
  * Six engraved copper plates sit on a pegbar, one per field width, 10¹ to 10⁶ m.
  * **Deposit:** the lens zooms ×10 out over u ∈ [0, 0.6], showing the current plate shrinking to 1/10 on the dark press bed. The new plate then swings *down* on its hinge pins over u ∈ [0.25, 1], with true perspective (camera distance 4H).
  * **Excavate:** the top plate swings *up* (0→100°; past 90° we see its back). Under it, the next plate lies at exactly 1/10 on the paper. That paper bears the lifted plate's **mirror-reversed impression**, as an intaglio print does. The lens then zooms ×10 in, and both the ghost print and the revealed plate scale together.
  * Observed plates re-engrave their footage at 8 updates/s, like a re-bitten plate.
* **Genome** (`look_a.py`, `genome.py`):
  * events: `EVENTS`; `EVENT_MAX = 0.70 s`;
  * swing peak 100°; excavation swing over u ∈ [0, 0.5], zoom over u ∈ [0.22, 1]; `Dz = 4.0·H`;
  * engraver: `period = 6 px`, `warp = 3.0`, cross-hatch threshold 0.52;
  * angle per plate: `{C1: 14°, C2: −22°, C3: 8°, C4: −35°}`; gamma `{C2: 0.55, C3: 0.8, else 0.75}`;
  * inlay `W/10 × H/10`; `STEP = 1/8 s`.
* **The regime made literal:** superposition is physical. A later plate *covers* an earlier one, excavation can only take the top, and each removal leaves an impression and an edge. The matrix card is computed from the same state each frame.
* **Risks:**
  * Copper on copper is low-contrast at sheet size; the barn plate is dark.
  * The schematic plates read as maps rather than strata.
  * Lens zoom with hinge pins fixed to the screen is a stylised exception: the pins belong to the stand, not to the world. A critic may read that as a contradiction (doctrine 6).
  * At "not the concentration" (256.44 s) the previous lift ends only 20 ms before, so two lifts run together. That reads as acceleration, which I like, but it is not a separable beat.

### B · THE SECTION (time is depth)

* **Mechanism.**
  * An excavation section. The top stratum accrues thickness while it is on top (16 px × √seconds).
  * Its material is a **sweeping-slit scan** of its shot. Band row *j* is frame-row *j/h* of the frame at time *a + (1 − j/h)(b − a)*, so the shot's own time runs upward through the stratum. A static scene re-forms as a picture (the barn, the house). Anything that moves is sheared by time (the elevator yard, the city aerial).
  * Older strata are compacted by load: thickness / (1 + load/320 px). The section is framed to its own depth.
  * On each "not", the top stratum is cut out as a slab and flies into the matrix panel. The strata below **rebound** as the load comes off.
  * By "house", the C1 stratum alone fills the section: the little house, swept up through 2.3 s of its own shot.
* **Genome:** `RATE = 16`, compaction constant `320 px`; interface waves `3.5·sin(x/(37+9k)+k) + 2·sin(x/(11+2k)+2k)`; section width `600 px`; matrix panel `360 px`.
* **The regime made literal:**
  * the law of superposition;
  * deposition rate tied to the song clock;
  * compaction and rebound as physical consequences of excavation;
  * two formation histories side by side, OBSERVED and DATED, never merged.
* **Risks:**
  * The matrix panel is dense text; it needs to become diegetic before release (BIBLE rule 5).
  * Sweep-slit of the 320 px shots is soft.
  * √-time thickness is a design choice, not a measurement.

### C · THE DOLLAR FIELD (the claimed first)

* **Mechanism.**
  * An intaglio stipple in banknote green. **Every mark is one engraved house worth the lyric's $31,500.** The field holds exactly 10ⁿ houses (1 → 10⁶).
  * The houses are sampled from the darkness of an archive frame, or from its contours when n ≤ 3 (edge^3 at n ≤ 2). They therefore form the barn roof (100 houses), the elevators (1,000), the city (10⁴), the township ledger (10⁵) and the grain pile (10⁶). In reverse, they form the rail yard, pylons, factory, silos, a street of ten and finally one house.
  * **A step is ×10 in dollars, not metres.** 90 % of the houses leave radially by ×√10 (the field's linear zoom), and each survivor's glyph *area* grows ×10, so glyph area × N is constant.
  * **House identity is preserved:** house *i* has the base-10 radical inverse *q_i* as its Hilbert-order quantile. The 10^(n−1) survivors of a step therefore sit at the same quantiles of both pictures, and walk locally instead of scrambling.
  * House #0 is the anchor, ringed at every scale.
* **Genome** (`look_c.py`): `COVER = 0.16`; density `(1−g)^1.6`; contours for n ≤ 3; `DOLLAR_MORPH = 0.5 s`; vignette (4:1, engraved from the C1 frame) at width ≥ 100 px, gabled pictogram below that, bilinear splat below 2.5 px; Hilbert order 10.
* **The regime made literal:** the strata are denominations. Each power of ten is a layer of the same unit, and the excavation removes 90 % of the value at each word.
* **What makes it new (claim; perceptual and unknown, not measured):**
  * I know of no powers-of-ten passage whose scale axis is a *price*.
  * Nor one where the picture's halftone dot is the unit of that price, with the dot count exactly equal to the stated quantity.
  * Nor one where identity is conserved across steps by a radical-inverse/Hilbert quantile scheme, so you can follow single houses through the zoom.

  Price-based picture mosaics exist; calibrated-count, identity-preserving decimal zooms in money are, to my knowledge, unmade. Unknown is not proof: this is a claim for the producer to test.
* **Risks:**
  * At 10⁶ the grain picture is faint (ink cover 0.15). At 100 houses only a silhouette survives.
  * The vignette reuses one frame of a real house: anonymous, unpeopled, from a 1931 government-candidate film.
  * The $ figures are arithmetic on the lyric's number only; no Berkshire figure is asserted.

## Pick and why

**A is the pick.** It is the only look where all three swarms are load-bearing at once:
* the Ernst seam: the inlay is a die-cut hybrid;
* the Eames calibration: ×10 per hinge, schematic labels at 10⁵ and 10⁶ m;
* the Harris order: excavation can only take the top, and lifts are kept.

It is also the BIBLE's apparatus, and its "bland if" is answered: the plates visibly swing on pins; this is not a Ken Burns push.

C is the most original idea and has its own motion test (`motion-test-C.mp4`). I would fork it into the film's final 280.74–284.955 s, the hard cut "one power of ten short". There the dollar field would cut off at 10⁵ houses, mid-step.

B's sweep-slit strata should become the texture of A's ghost prints (a merge to test, not done).

**Motion test:** `motion-test.mp4`, 960×540, 24 fps, 12.000 s, master excerpt 252.000–264.000 s (`-ss 252 -t 12` of `.masters/01.ogg`, unaltered; mean −17.8 dB, measured).

## Measured invariant

**The hinge is locked to the words** (`measurements.json → A_hinge_word_lock`).
* **Method:** I made a diagnostic render of look A with the plate footage frozen, using the same geometry code, at 24 fps on the motion-test frame grid. For each event, the onset is the first frame whose mean |frame difference| over the plate area exceeds 0.25/255.
* **Result (measured):** 8 of 9 events are measurable. The onset error relative to the ASR word onset is **+18.3, +31.7, +30.0, +36.7 ms** for the excavations and **+41.7 ms** for the four deposits. **Max |error| = 41.7 ms, one frame at 24 fps.**
* **Not separable:** the C3 lift at 256.44 s cannot be measured, because the previous lift ends 20 ms before it. Its lock is structural only.
* **Caveat:** the ASR word onsets themselves carry alignment error that I did not measure.

**Supporting measurements (measured):**
* inlay/plate width = 96/960 = **0.1000** on all five plates (pixel scan of the seam colour);
* Harris observed order **acyclic = True**, 5 direct edges; merging the dated assertion gives cycle **C1 > C2 > C1**, kept apart;
* look C stamps **exactly 10ⁿ glyphs in all 12 rest states** (1 … 1,000,000; `all_exact: true`), with ink cover 0.08–0.15 across scales. That is roughly conserved, but not constant: the contour sampling at small n, and the splat losses at 10⁶, pull it apart.

**Only perceptual (not tested):**
* whether the hinge reads as a physical plate rather than a page-turn effect;
* whether the viewer recovers the anchor after each step;
* whether "Just … the little house" lands as an anticlimax that indicts the documentaries rather than a sentimental close;
* whether the mirrored ghost print reads as an impression or as an error.

**Independent critic: not run.** No independent critic was available in this session, so everything above is self-review. Acceptance is **pending** (PAE:003 §5, ALL:068 §5).

## Source ledger (rights: candidate, unchecked)

| role | shot id | title | year | in–out (s, source) | used in | url |
|---|---|---|---|---|---|---|
| house (C1) | `2829a4c6-8860-5ed1-8075-cdc45654d31b` | Boulder Dam (Part I) | 1931 | 517.584–529.396 (clip 5.6–7.9) | A, B, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/91b1ef44-a271-5809-971c-629034deb82c/v3-ffmpeg-openclip-1/clips/2829a4c6-8860-5ed1-8075-cdc45654d31b.mp4 |
| barn (C2) | `c87c470f-7113-50f8-a95b-da9c878e8ac8` | Nederlandsche Heide Maatschappij en haar werk | 1934 | 432.12–456.16 (clip 20.6–23.6) | A, B, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/nederlandsche-heide-maatschappij-en-haar-werk/clips/0000432120-0000456160.mp4 |
| elevators (C3) | `bdcf0d5c-a998-527f-8c63-8a5a1d0cb2bb` | Big Trains Rolling | 1955 | 912.078–917.049 (clip 0.3–4.8) | A, B, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/bigtrain1955/clips/0000912078-0000917049.mp4 |
| city (C4) | `0c0f4cbf-b7fa-56fd-9cff-3abdb18c416e` | California Is Climate | 1958 | 378.261–393.694 (clip 7.0–9.6, aerial only) | A, B, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/ab16dfd5-e031-5048-b8c4-0b5f53c18eed/v5-windowed-clip-split-1/clips/0c0f4cbf-b7fa-56fd-9cff-3abdb18c416e.mp4 |
| rail yard | `f0fa9f44-3b22-57b1-a9c8-6a56833b407a` | Big Train, The (Part I) | 1950 | 555.155–575.843 (frame 12.0) | C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/be49d482-b441-5d1e-b9f5-3bda039c7aae/v4-conditional-luna-1/clips/f0fa9f44-3b22-57b1-a9c8-6a56833b407a.mp4 |
| street | `2d643437-a1c0-515b-903d-a09a1cfc4d28` | Family Life | 1949 | 553.253–571.905 (frame 13.0, houses only) | C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/family-life/clips/0000553253-0000571905.mp4 |
| factories | `599b1a2e-2db9-5559-a652-c28e602bb11a` | Cities How They Grow | 1952 | 365.799–372.005 (frame 3.1) | C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/383dc482-ae58-5d3c-a12c-92fb90473b7a/v4-conditional-luna-1/clips/599b1a2e-2db9-5559-a652-c28e602bb11a.mp4 |
| pylons | `c2682a79-b54a-5e92-ac4e-505f18acb538` | Principles of Electricity | 1945 | 747.814–751.318 (frame 1.8) | C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/d6839ab2-ff23-5238-86b9-5ae94d2fc573/v3-ffmpeg-openclip-1/clips/c2682a79-b54a-5e92-ac4e-505f18acb538.mp4 |
| grain | `8070ee80-7f1e-5ad8-8ea6-a3227155a815` | American Frontier (Part I) | 1953 | 601.435–606.507 (frame 2.5) | C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/07eba543-26bc-5246-8c63-6ba8221e6665/v4-conditional-luna-1/clips/8070ee80-7f1e-5ad8-8ea6-a3227155a815.mp4 |
| silos | `67f1daa0-179c-55f6-80b4-7a3c5028882d` | Agriculture USA | n.d. | 554.968–578.078 (frame 16.0) | C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/ef42bdd9-9a29-50d9-a6f6-fca3c19b6d4f/v5-windowed-clip-split-1/clips/67f1daa0-179c-55f6-80b4-7a3c5028882d.mp4 |

**Rights:** every shot is a candidate, unchecked.
* The first six came from `archive/shortlist.json`.
* The last four came from new live searches on 2026-12-10 ("factory smokestacks industrial skyline", "high voltage power transmission towers", "wheat grain pouring into grain elevator"). They are recorded in `src/extra_shots.json`.
* No identifiable private individuals are used: every frame was chosen unpeopled after a contact-sheet check.
* *All My Babies* and the Ivan Besse amateur films were not used.

**Other on-screen facts:**
* "c. AD 30-90" for the parable is an approximate span, from Jesus' ministry to the usual dating of Luke's composition. It is unverified, and it appears only as a *dated assertion*.
* $31,500 and 1958 are the lyric's own figures.
* The PLSS 1-mile section is a standard survey unit.
