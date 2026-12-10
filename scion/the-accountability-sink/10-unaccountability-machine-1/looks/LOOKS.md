# 10 · The Unaccountability Machine (1): look test

Lead **PAE:114** (Niu Lai, architectural naïvism). Support **IOW:S093** (Perec, *Life A User's Manual*, constrained building narrator) and **PAE:001** (Gilliam, comic cut-out metamorphosis). Regime: **Confluence**. Apparatus: a 6-storey cutaway maquette with marionettes.

* **Rebuild:** first run `python3 -I src/fetch.py` (it downloads the shots into `out/`), then `python3 -I src/looks.py`. That writes `test-sheet.jpg`, `motion-test.mp4` and `measurements.json`. A full run takes about 28 s on 2 processes.
* **Code:** `src/genome.py` holds the shared state: cues, the tour and the officers assignment. `src/looks.py` has the three renderers, the sheet, the motion test and the measurements. `src/measure_defining.py` holds the ASR and onset evidence for the untimed passage.

## The three moments (same for every look)

| moment | time | lyric of record | source |
|---|---|---|---|
| M1 | 62.82 s | "When the railroad makes money, that's brilliant capital allocation;" | cues.json, timed |
| M2 | 142.30 s | "Responsibility travels downward, profit travels up." | cues.json, timed |
| M3 **defining** | 223.89 s (cell drawn at +0.50 s so the slack is visible) | "Ev-ev-everybody needs a puppet show." after "Here lies …" ×3 | **measured here, low confidence** (see below) |

**The defining passage is untimed in cues.json, so I measured it.** I ran faster-whisper small.en (the same model as `src/transcribe.py`) on 206–232 s. It heard "Here we more in puppet" three times, with the word "Here" at 216.0, 217.02 and 220.2 s (probabilities 0.18, 0.13 and 0.84). I cross-checked against the onset of the harmonic 300–3500 Hz band and set `H = [215.81, 217.29, 220.36]` and `P = 223.89`. The producer's note puts P at 3:44 = 224.0 s, which agrees within 0.11 s. **Status: measured, low confidence. A human must confirm H1 and H2 before the film is locked.**

**The flush clock is structural, not measured scratches.** The "(This-this-this-this a sink!)" scratches are mostly untimed, so flush *k* is set to `beat_times[16k]` (k = 0…34). That gives 35 flushes from 1.90 s to 213.76 s. The tour finishes 2 s before the first "Here lies". This lands well dramaturgically, but it is a beat-grid decision, not a scratch lock. Locking the flushes to the scratches needs the scratches timed by a human, or a percussive-scratch detector. That is not built.

## Swarm reading

**PAE:114 Niu Lai (lead).**
* **Theorem:** "Make an architectural model believe it is an animated epic… Make the emotional scale larger than the mechanical means of expression."
* **Hard proof:** *The gate that stayed closed*. "The gate's invariant is zero rotation; the fence changes the world."
* **What I took:**
  * the typed operators EXTRUDE, TILE, HINGE, SNAP, STARE, HOLD, MULTIPLY and ESCALATE as code functions;
  * stepped pose timing at 8 updates/s on 24 fps;
  * fixed wide camera, flat daylight with hard offset shadows, and plainly repeated trees;
  * the planted-contact rule.
* **The gate became the chairman's office.** It is the one room whose door has zero rotation for the whole film. The Gilliam boot stomps it three times, on each "Here lies", and it does not move. The world around it changes instead: the strings go slack.
* **What I refused:**
  * The calf and the bird. They would be a second allegory on top of a song that already has one.
  * Original Foley. The brief says the master is unaltered and the only sound.
  * "Long frontal close-ups." The maquette is one locked wide station for the test. Close-ups are the next fork.

**IOW:S093 Perec (support).**
* **Thesis:** "A traversal algorithm organizes revelation, not necessarily the chronology of the represented world." It names a tension to investigate: "100 rooms versus 99 chapters."
* **Proof required:** "Validate tour legality and content constraints; document excluded cells and deliberate deviations."
* **What it changed, concretely:**
  1. **Room order is a knight's tour** of the 6×6 façade. It is a Warnsdorff tour, legality checked in code (`tour_legal: true`), and mapped by a board symmetry so that its *last* square is the top-right office. Like Perec's 99 chapters for 100 rooms, the film narrates 35 rooms and never enters the 36th.
  2. **The constraint list is Euler's 36 officers problem.** Perec built *La Vie* on an orthogonal Latin square of order 10. At order 6 that object provably does not exist (Tarry, 1901). I assign 6 subsidiaries × 6 duties to the 36 rooms with two Latin squares, found by DFS in `genome.py`. They cover **34 of 36 (subsidiary, duty) pairs**:
     * 4 rooms are doubled, at (1,2), (1,5), (4,2) and (4,5);
     * 2 obligations are held by nobody: **POWER × WAGES** and **HOMES × RATES**.

     The exception ledger is not a metaphor here. The theorem says some pairs *must* go unassigned.
* **What I refused:** "100× failure point" throughput metrics. They are a production-pipeline concern with no picture in them.

**PAE:001 Gilliam (support).**
* **Theorem:** "Convert found illustrations into surprising physical comedy… moving the smallest necessary fragment."
* **Hard proof:** the dignitary, the fish, the door and the crowd.
* **What I took:**
  * the cut-out with deliberate paper edges and hard drop shadows;
  * pivot/card joints, used on the marionette, which is cut from **one** real 1939 frame and split at the hip;
  * substitution: a freight yard turned on end becomes a cash riser;
  * the foot that comes down on every flush.
* **What I refused:**
  * The engraved dignitary. A man-shaped dignitary in this album reads as a likeness of Buffett, so I refused it under the hard rule.
  * "Found illustrations" for the foot. We have no authorised engraving, so the foot is **code-engraved** hatch art, and I say so rather than pass it off as found.

## The looks

### A · MAQUETTE (pick)

* **Mechanism.** A cabinet-oblique primitive scene graph, drawn polygon by polygon with PIL:
  * a cutaway building with a removed front wall, extruded slabs and side face, and TILE wallpaper;
  * 35 marionettes built from 6 rigid parts each, with stepped hinges toggling on half-beats;
  * 105 strings to one roof control bar;
  * a cash riser to a rooftop cup, and a blame stack to one basement sink;
  * a Gilliam cut-out boot.
* **Genome:**
  * `X0, RW, YT, SH, DX, DY` (geometry); the pose rate is `stepped(t, 8)`;
  * the room wallpaper is `_pattern(duty, SUB_COL[subsidiary])`. The **texture id is the 36-officers assignment**, so the doubled rooms show as identical wallpaper;
  * the tour order comes from `G.TOUR`, the flushes from `G.FLUSH`, the slack is `(t − P)/0.375`, and the cards come from `G.H`.
* **The regime made literal.** There are two confluence points in the geometry. Every blame drop goes down one stack into one sink. Every coin goes up one riser into one cup. All 105 strings meet at one bar. At P the bar holds, but nothing is held by it: the strings sag and the marionettes tip about their planted feet.
* **Defining passage (motion test).**
  * For each of the three "Here lies", a Perec index card (No. 36) slides in. Its name line is an empty dashed slot, and it is struck with a red X.
  * The boot stomps the office, and the door stays at 0°.
  * At H3 all 35 marionettes turn to camera: STARE, a frontal witness.
  * At P the strings SNAP slack.
* **Risks:**
  * At phone size the 35 rooms become wallpaper noise.
  * The string harp clutters the mid-frame.
  * The flushes are on a beat grid, not on the scratches.

### B · THE 36 OFFICERS (the one I believe is new)

* **Mechanism.** A live Perec card index: 36 filing cards in façade order, face down until the knight's thread reaches them.
  * Each card's window plays real archive footage. The source film is chosen by the subsidiary (Latin square A); the matte shape is chosen by the duty (Latin square B): window, door, arch, drain, keyhole or slot.
  * Doubled rooms carry a red ×2 stamp.
  * The right column is the exception ledger, with the two NOBODY HOLDS cards draining into the real 1966 sink.
* **The regime made literal.** At P every window switches to the same 1939 marionette stage: 35 streams merge into one.
* **What is new.** I do not know of any film whose shot assignment is a near-solution of Euler's 36 officers problem, so that the gap in accountability on screen is a theorem (Tarry 1901, 34/36 pairs measured here), traversed in knight's-tour order. Perec used order 10, where the square exists. At order 6 the sink is forced. Status: novelty claim, perceptual/unknown; I have not run a literature search.
* **Risks:**
  * The text on the cards (allowed by the album's rule 5 as the card-index exception) can turn into reading.
  * 92×44 windows of 320×240 sources are soft.

### C · GILLIAM ARCHIVE CUT-OUT

* **Mechanism.** Photographic fragments composited with mattes, pivots and paper edges, on 12 fps "twos":
  * the building is a real 1960 shake-table storey model, with its floors numbered in the frame (*Men, Steel and Earthquakes*), still playing its own footage;
  * the cash riser is a 1940 freight yard turned on end and scrolling upward;
  * the basement is the real 1966 drain under an elliptical matte;
  * the marionette is a real 1939 World's Fair puppet cut into two cards on a hip pivot;
  * the foot is code-engraved, hovers, and squashes the tower 10% on each flush.
* **The regime made literal.** At P the 1939 puppet stage drops in behind the whole building, so every element now stands in one theatre. The marionette's strings go slack and it folds about its feet.
* **Risks:**
  * The luminance matte on the puppet is ragged. This is deliberate-looking at best, noise at worst.
  * The style is closest to existing Gilliam pastiche, so it is the least new of the three.

## Pick

**A, carrying B's genome.** The apparatus is a maquette with marionettes, and only A shows the full mechanism of confluence: both conserved flows, one bar, and the gate that stays shut. B's assignment is already inside A as the texture ids, and B's card index is A's inscription cards. B should be the film's insert grammar, for M2-type verses where the ledger is the joke. C is the fallback if the producer wants archival texture.

## Measured invariant

**Token conservation.** 35 coins and 35 blame drops exist in every frame. Each token is a 6×6 square of an exact RGB value used by nothing else, and they are counted as 4-connected components in the rendered frame.

| scope | frames | result |
|---|---|---|
| motion test (214.4–226.4 s, every frame) | 288 | 35/35 in all 288 |
| whole film sweep at 2 Hz (look A) | 556 | 0 violations |
| sheet cells A (62.82, 142.30, 224.39 s) | 3 | 35/35 each |

**Repair log.** The first run counted 34 coins in some frames. Coins in transit crossed the cup pile and merged into one component. I rerouted the paths, so that coins drop onto the pile from above and travel in lanes clear of the coin homes, and the count went to 35/35. That was a real failure caught by the measurement.

**Other checks:**
* **Structural:**
  * the office door rotation is 0.0° in every frame (it is logged);
  * marionette feet deviate 0.0 px from their contacts over the motion test, which is trivially true because the collapse pivots about the feet;
  * the tour is legal;
  * the officers squares give 34 distinct pairs.
* **Perceptual (not measured):**
  * whether the empty name slot reads as "no one is accountable" rather than "unfinished";
  * whether the slack lands as a reveal rather than a glitch;
  * whether the 35-room maquette reads at phone size.

  No independent critic has viewed this test. The verdict is **pending**.

## Source ledger

All rights are **candidate, unchecked**. Shots are in `out/`; the exact frames are listed in `measurements.json → archive_used`.

| id | title | year | in–out (s) | used in | url |
|---|---|---|---|---|---|
| `87ac8277-47bf-5a18-9c72-7148a21245b7` | This Is My Railroad (Part I) | 1940 | 709.243–715.782 | B (RAIL windows), C (riser) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/71fe9022-1750-5cb9-b997-846d5e404dde/v3-ffmpeg-openclip-1/clips/87ac8277-47bf-5a18-9c72-7148a21245b7.mp4 |
| `9b797003-74ac-5c25-8082-15031da58c04` | This Is My Railroad (Part I) | 1940 | 715.782–720.754 | B (JETS windows) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/71fe9022-1750-5cb9-b997-846d5e404dde/v3-ffmpeg-openclip-1/clips/9b797003-74ac-5c25-8082-15031da58c04.mp4 |
| `2544cf7c-124a-5e97-ad03-8a62d15da386` | Men, Steel and Earthquakes | 1960 | 652.553–667 | B (POWER), C (tower) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/2e6103c5-89fb-5cc0-9b3d-96893e6a9720/v4-conditional-luna-1/clips/2544cf7c-124a-5e97-ad03-8a62d15da386.mp4 |
| `3d112400-72c3-58b8-a215-870905dcc49a` | [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 5) (Part I) | 1939 | 45.946–61.228 | B, C (puppet stage at P; the audience rows are cropped out) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/6474d159-7591-5f15-b3a3-0e8ad78114b6/v3-ffmpeg-openclip-1/clips/3d112400-72c3-58b8-a215-870905dcc49a.mp4 |
| `134dc0c8-bbae-5dae-8a96-2b20232f3aaa` | same reel | 1939 | 265.352–282.516 | C (one frame at clip 5.0 s, the marionette) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/6474d159-7591-5f15-b3a3-0e8ad78114b6/v5-windowed-clip-split-1/clips/134dc0c8-bbae-5dae-8a96-2b20232f3aaa.mp4 |
| `6ba0c937-c59d-5527-bc4b-28aba4fcbaca` | Zuivel Friesche Coop. fabriek | 1923 | 638.12–648.24 | B (INSURE windows) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/zuivel-friesche-coop-fabriek/clips/0000638120-0000648240.mp4 |
| `4104a81c-f689-5a3b-a55f-e42ded8c0289` | WJR: One of a Kind | 1966 | 331.993–358.792 (clip 6.3–10.6 s only, which excludes the hands) | B (HOMES windows, drain), C (basement) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/f19a7df2-2617-552c-9415-d513f80b1386/v5-windowed-clip-split-1/clips/4104a81c-f689-5a3b-a55f-e42ded8c0289.mp4 |
| `b3ef2f32-ea89-5744-8940-c804848c95e0` | Command Performance | 1942 | 103.003–120.954 (clip 0.2–6.6 s, the record-press "ink" only; no person) | B (CANDY windows: "this some ink") | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/66691535-306b-5426-962b-d112ecbc6d6a/v3-ffmpeg-openclip-1/clips/b3ef2f32-ea89-5744-8940-c804848c95e0.mp4 |

**Notes on sources:**
* No identifiable private individuals are shown. The Medicus reel is a home movie of a public puppet show: I use only the puppets and the stage, and crop out the audience silhouettes. That is a judgement for the producer to confirm.
* No real person's likeness is synthesised. The marionettes are box primitives with two-dot faces.
* The name slot on the inscription card is left empty, so no card can be clipped and passed off as a real inscription.
* No quotation is set on screen.

## Open / next

* A human must confirm H1–H3, and the scratches need timing so the flushes can lock to them.
* An independent critic should view `motion-test.mp4` at normal speed.
* Next forks:
  * a close-up station on the office door, from the lead's "long frontal close-ups";
  * B as an insert grammar in the A film;
  * three alternate endings, which are not made yet.
