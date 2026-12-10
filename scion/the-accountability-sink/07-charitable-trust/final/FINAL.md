# 07 · The Charitable Trust · FINAL

`out/final.mp4`: 1280×720, 24 fps, H.264 (crf 23 via `harness.write_reel`), 81.54 s, 63 MB. The **whole song** (0 → 81.549 s) is muxed unaltered from `.masters/07.ogg`. Code: `final.py` (`fetch`, `preview`, `render`, `strip`, `ledger`). The heavy cache `out/cache` was deleted after the render, per the disk budget; `python3 -I final.py fetch` rebuilds it (about 1 GB, uint8). Strips: `final-strip.jpg` (0–49 s) and `final-strip-2.jpg` (50–81 s), at 1 fps. (Repair pass: see the last section.)

**Medium and palette (brief table: "burning prints, empty thrones / fire on monochrome").**
* Every archival image is a monochrome print that keeps playing while it burns.
* **The only colour is fire**, plus what fire touches:
  * gold highlights on money (the `gild` grade: the highlights become incandescent);
  * molten metal;
  * the frog as it heats from gold to boiled red;
  * the cherry can;
  * the ember numbers in the Oracle's lenses.
* There is no sepia wash.
* The burn engine is the reel's v4 engine: an irregular front, a lifted and shadowed edge, an ash fringe, embers and smoke. **Each burn reveals the next shot**, which is the BIBLE's conceit that the voice describes the next image while the current one burns.

**The unifying device.** The hotplate the prints lie on is the frog's burner. The Oracle's hand turns the knob up a notch at each act (`KNOB_STEPS`: 3.53, 18.55, 25.45, 48.62, 54.15 s). A single `heat(t)` curve drives three things:
* the procedural coil's glow;
* the frog's skin, steam and flame;
* the final cooling (76.0 → 78.62 s, when the last sound ends).

## Acts (after the repair pass)
| act | time | turn | what |
|---|---|---|---|
| I · THE ASK | 0.00–24.29 | medium and scale: **prints on the hotplate, closing in from 0.50× to full frame** | The loop is 8 repetitions of "You cannot make a king. / You can only ask." (measured by self-similarity of the master at 5.36, 7.69, 10.31, 12.86, 15.58, 18.09, 20.71, 23.10 s). Each repetition gets its own type: a typed index card that **curls** off the coil (5.34), the line **branded** into the chairB print (7.48), a **full-frame huge** cropped card burning ink-first (10.05), branded into the factory-gate print (12.70), an italic card that **flash-ignites** (15.30), ember type under the hand on the knob (17.95/18.95), a stencil newsprint card (20.50), and branded full frame into the empty chair (23.10). The grammar breaks: a **wide top-down shot of the whole hotplate** with five prints, one igniting (3.95), and an **extreme close-up of the emulsion blistering** and popping onto the coil (8.64). The hand turns the knob at 3.53 and 18.55. |
| II · THE TRUST | 24.29–48.92 | **dive into the coil → full frame** | Money hits on measured onsets cut against workers, with burns that vary (spiral, flash, curl, line, bleach). **"I saw my frame get refined, me," is engraved on the brass plaque under the gilt portrait (30.48)**. He is shot from below, the top of his head in black, his lenses opaque white and then gold. **"I fall in love in this side of me." smoulders as ember type (32.70–35.72)** over the bars, the molten pour (33.27) and the hand on the lid. Midpoint (39.78–42.40): from below into the lenses (gold → ticker → white flare on 40.82), then his vast shadow over the workers. Jewels (Borsheims category) flash-ignite at 46.97. |
| III · FIRESTORM | 48.92–60.02 | **cut rate doubles**, then the breakdown changes staging | The snare run cuts every 0.3 s. The frog is now the orange step of the heat ramp (49.60). Coins slide into his palm. **His long grey fingers wrap in front of a saturated cherry can (53.50)**. The knob goes to max. Breakdown: **he folds the newspaper and the workers vanish**: the halftone photo of the factory gate folds away under his fingers (55.43). Then **he sets the sweating can down on the folded paper and taps its rim with one long finger on the beats** (57.70; 57.96, 58.72, 59.40). |
| IV · I'M FINNA FACE IT | 60.02–81.55 | **reveal: the face from below, then the whole wall burns** | The card burns ink-first into his face: from below, underlit, a 7° dutch tilt, the lenses opaque white with glints on onsets (61.35). A sly 3/4 view follows (62.93). Then the ticker lenses (ember numbers) **burn out from the glass** into the 1925 crematorium card and then the empty room (deliberate callback). **The room burns onto the whole hotplate: twelve Act I prints and cards ignite at once (67.85).** The boiled red frog follows **under his vast shadow, with only the lenses lit, flaring on 69.17 and 70.36**. Then the rocking chair against fire, the sink drain, and **four money shots not seen before**: the manor avenue (HD), the chauffeured limousine (HD), the motor yacht and the chandelier. Then the silhouette sipping at the window, and the coil cooling to black on the last sound (78.62). Three memory flashes: the workers (70.36), the typed "(YOU CAN ONLY ASK.)" (73.07, the untimed lyric line) and the time clock (76.51). |

## Motifs and cast
* **Frog in the heating pot.**
  * Drawn: `C.frog`, `C.oracle_burner`, `C.oracle_stroke_lid`.
  * Archival: the saucepan on the gas ring, the pan bursting into flame.
* **Sink and water.**
  * Archival: the tap and basin, the outflow pipe.
  * Drawn: `C.sink` drain swirl.
* **Workers.** Factory gate, hangar exodus, time-clock punch (plus a memory flash), rail gang, typing pool, chocolate packers, and the drawn workers under his shadow (`C.render_shadow_wall`).
* **Business stock.** NYSE floor, ticker, counting room, Fed conveyor, counting machine, banquet, top-hatted bank dignitaries.
* **Brands.**
  * Shown by name: Coca-Cola, Dairy Queen, Heinz.
  * Category stand-ins: batteries (Duracell), chocolates (See's), burger (McDonald's), steam freight (BNSF).
  * Drawn: the cherry can.
* **Oracle presence (never his real face).**
  * The drawn sinister caricature (`watch`, `oracle` and `flare` expressions; `gold` lenses in the portrait), always underlit.
  * The hand on the knob, on the lid, with the coins and with the can.
  * The giant wall shadow.
  * The desk silhouette sipping the can; the hands folding the newspaper and tapping the can.
  * Archival stand-ins from behind: the driver, the man walking into the vault, the top-hats.
* **Empty thrones.** Crematorium hall (HD), carved armchair, chair pushed back, hearing chair, the receiving room, and the drawn rocking chair.

## Money shots used (21)
vault door db558592 · $100 sheets e5836bb8 · bullion cart b7c2d9ea · stamped bars 72f206a1 · molten silver 91eea98b · hand in coins 5b5fe38d · counting room 43c87583 · palace staircase 72581186 (HD) · banquet 2afc78a1 · NYSE f036a407 with ticker 8287cff3 · vault hatch 4c951b23 (HD) · jewels on velvet 45cc7bca (Borsheims category, new) · Fed conveyor f221f77a · gold chest c7589243 · silver dollars 6f4290de · safe wheel 1dccd3c3 (HD) · gold coins f22b6dc8 · counting machine 4ac66a9f · **new in Act IV:** manor avenue 751dfdfc (HD), chauffeured limousine e2feb513 (HD), motor yacht 325aa49a, crystal chandelier e60ea75b.

## Hard-line check
* I looked at every archival shot in the strips and in previews at 2 fps, and all of them are catalogued as caricature-checked in the library.
* No racist caricature appears.
* *De Joodsche invalide* is not used, because of the library's caution.
* The drawn workers are generic shapes.
* There are no fabricated quotes or documents. The only text is:
  * lyric-of-record typography (0.0–2.7 s and 60.0 s);
  * the genuine 1925 crematorium intertitle (its credit line is cropped off);
  * diegetic signs (Coca-Cola, Dairy Queen, Heinz);
  * the cast's invented lens ticker.

## Cut list (measured onsets; `final.py` SHOTS)
| time (s) | source | scale | transition |
|---|---|---|---|
| 0.00-1.45 | lyric type (serif): YOU CANNOT / MAKE A KING. | x0.50 | letter 0.55 |
| 1.45-2.76 | lyric type (serif): YOU CAN / ONLY ASK. | x0.52 | letter 0.85 |
| 2.76-3.95 | cast: knob | full | cut |
| 3.95-5.34 | top-down hotplate, 5 prints | full | cut |
| 5.34-6.39 | lyric type (type): YOU CANNOT / MAKE A KING. | x0.54 | curl 1.00 |
| 6.39-7.48 | hallhd (1f856017, mono) | x0.57 | spots 0.50 |
| 7.48-8.64 | chairB (408b1444, mono) + brand: YOU CAN ONLY ASK. | x0.60 | line 0.55 |
| 8.64-10.05 | emulsion ECU of tophats | full | cut |
| 10.05-11.01 | lyric type (huge): YOU CANNOT / MAKE A KING. | full | letter 0.95 |
| 11.01-12.70 | cast: frog | full | edge 0.40 |
| 12.70-13.86 | gate (d2ed8576, mono) + brand: YOU CAN / ONLY ASK. | x0.64 | curl 1.00 |
| 13.86-14.58 | house (2f6a257f, mono) | x0.67 | cut |
| 14.58-15.30 | tap (c1f29936, mono) | x0.69 | bleach (0.45 s) |
| 15.30-16.51 | lyric type (italic): You cannot make a king. / You can only ask. | x0.72 | flash (0.14 s) |
| 16.51-17.21 | freight (7eab61be, mono) | x0.75 | spiral 0.50 |
| 17.21-17.90 | saucepan (704b05e2, mono) | x0.77 | cut |
| 17.90-19.71 | cast: burner | full | edge 0.30 |
| 19.71-20.50 | hearing (bd338f7c, mono) | x0.81 | curl 0.75 |
| 20.50-21.34 | lyric type (stencil): YOU CAN / ONLY ASK. | x0.85 | spots 0.60 |
| 21.34-22.22 | tclock (5a8ed43b, mono) | x0.88 | line 0.55 |
| 22.22-23.10 | driver (54555588, mono) | x0.93 | flash (0.14 s) |
| 23.10-24.29 | chairW (b1c278e3, mono) + brand: YOU CANNOT / MAKE A KING. | full | spots 0.90 |
| 24.29-25.45 | hotplate coil dive | full | cut |
| 25.45-26.75 | vault (db558592, gild) | full | spiral 0.45 |
| 26.75-27.42 | hangar (c2a64396, mono) | full | cut |
| 27.42-28.05 | sheets (e5836bb8, gild) | full | flash (0.14 s) |
| 28.05-29.35 | bullion (b7c2d9ea, gild) | full | curl 0.70 |
| 29.35-30.02 | railgang (97e9dfbc, mono) | full | line 0.45 |
| 30.02-30.65 | outflow (7346d01a, mono) | full | cut |
| 30.65-32.65 | cast: portrait | full | cut |
| 32.65-33.27 | bars (72f206a1, gild) | full | spots 0.25 |
| 33.27-34.57 | molten (91eea98b, hotbw) | full | edge 0.40 |
| 34.57-35.87 | cast: lid | full | bleach (0.45 s) |
| 35.87-36.55 | coinhand (5b5fe38d, gild) | full | cut |
| 36.55-37.18 | typing (d1a53bd9, mono) | full | edge 0.40 |
| 37.18-37.85 | counting (43c87583, gild) | full | flash (0.14 s) |
| 37.85-38.48 | coke (8fc42ff9, mono) | full | spots 0.40 |
| 38.48-39.78 | palace (72581186, gild) | full | spiral 0.50 |
| 39.78-41.08 | cast: glare | full | cut |
| 41.08-42.40 | cast: shadow | full | edge 0.30 |
| 42.40-43.07 | wild (c9bdbe3b, hot) | full | cut |
| 43.07-43.70 | banquet (2afc78a1, gild) | full | spots 0.35 |
| 43.70-45.00 | nyse (f036a407, mono) | full | spiral 0.50 |
| 45.00-45.67 | dq (b60d2e57, mono) | full | line 0.45 |
| 45.67-46.97 | hatch (4c951b23, gild) | full | spiral 0.45 |
| 46.97-47.62 | jewels (45cc7bca, gild) | full | flash (0.14 s) |
| 47.62-48.30 | conveyor (f221f77a, gild) | full | edge 0.40 |
| 48.30-48.92 | cast: knob | full | cut |
| 48.92-49.27 | lava (ff6c70ce, hot) | full | cut |
| 49.27-49.60 | goldchest (c7589243, gild) | full | spots 0.25 |
| 49.60-49.93 | cast: frog | full | cut |
| 49.93-50.22 | whitehot (a725e070, hot) | full | cut |
| 50.22-50.56 | battery (edfe5b00, mono) | full | edge 0.30 |
| 50.56-50.90 | dollars (6f4290de, gild) | full | cut |
| 50.90-51.21 | heinz (53451974, mono) | full | spots 0.30 |
| 51.21-51.53 | forge (3fcbe3f9, hotbw) | full | cut |
| 51.53-51.87 | safe (1dccd3c3, mono) | full | line 0.50 |
| 51.87-52.20 | cast: palm | full | cut |
| 52.20-52.52 | choc (10c52146, mono) | full | spots 0.30 |
| 52.52-52.83 | goldcoins (f22b6dc8, gild) | full | cut |
| 52.83-53.17 | panflame (35524093, hot) | full | cut |
| 53.17-53.50 | burger (96beebf8, mono) | full | spots 0.35 |
| 53.50-53.87 | cast: can | full | cut |
| 53.87-54.15 | cmachine (4ac66a9f, gild) | full | cut |
| 54.15-55.43 | cast: burner | full | edge 0.30 |
| 55.43-57.70 | cast: paper | full | cut |
| 57.70-60.02 | cast: cantap | full | flash (0.12 s) |
| 60.02-61.35 | lyric type (serif): I'M FINNA / FACE IT. | full | letter 0.75 |
| 61.35-62.93 | cast: face | full | edge 0.25 |
| 62.93-63.95 | cast: face | full | cut |
| 63.95-65.53 | cast: face | full | lens 1.00 |
| 65.53-66.55 | card (5b135863, card) | full | spiral 0.90 |
| 66.55-67.85 | room (5b135863, mono) | full | spots 1.05 |
| 67.85-69.17 | top-down hotplate, 12 prints | full | cut |
| 69.17-70.70 | cast: frogshadow | full | edge 0.30 |
| 70.70-71.77 | cast: chair | full | cut |
| 71.77-73.33 | cast: sink | full | spiral 0.35 |
| 73.33-73.89 | manor (751dfdfc, mono) | full | curl 0.70 |
| 73.89-74.40 | limo (e2feb513, gild) | full | flash (0.14 s) |
| 74.40-75.17 | yacht (325aa49a, mono) | full | line 0.50 |
| 75.17-75.95 | chand (e60ea75b, gild) | full | spots 0.50 |
| 75.95-77.30 | cast: desk | full | cut |
| 77.30-78.62 | hotplate coil close cool | full | cut |

Flashes (full-strength, 3–5 frames): 70.36 gate, 73.07 typed "(YOU CAN / ONLY ASK.)", 76.51 time clock. Lyric ember type: 17.95–18.92, 18.95–19.71, 32.70–35.72.

## Iterations (watched)
1. **Preview v1 (2 fps tiles).** Four problems:
   * The burn under the first lyric card revealed the second card, which garbled the words. The card now burns to the plate.
   * The `gild` grade washed whole money shots yellow, which read as sepia. The threshold was raised so that only the highlights burn gold.
   * The "window" stand-in had no figure in the cached range, so it was replaced by steam freight (BNSF).
   * The outflow pipe and the pan-in-flame had dead in-points, which were moved to the gush and to the flames.
2. **Final render.** I looked at the 1 fps strips and at full frames around each turn (25.1, 31.5, 40.9, 49.1, 59.6, 64.6 s).

## Weak points
* Most archive is 320×240. It is cached at 480×270, upscaled with lanczos/cubic and sharpening, and hidden by grain and burn texture. The HD Dutch scans are the sharpest shots.
* The coil close-up (67.85–69.17) is a clean procedural spiral, so it is graphic rather than photographic.
* Rights are unchecked for every clip (`source-ledger.json`). Release is blocked until they are cleared.

## Repair (after the critic's WATCH.json)
The critic's verdict is saved as `WATCH.json`. Every must-fix was handled at the root in `final.py`.
* **Act I preset fatigue.**
  * Act I was rebuilt on the song's structure: one typeset lyric per loop repetition (eight repetitions plus the two intro cards).
  * Five new grammars break the "print on black" loop: the wide top-down hotplate (`wall_frame`), the emulsion-blister ECU (`blister_frame`), the edge-curl burn (`burn_curl`), the full-frame cropped type card, and branded type (`brand_apply`).
  * Print scale now runs from 0.50× to full frame (23.10).
  * The near-black prints are fixed by a per-clip exposure stretch (`levels`); top-hats now play as a bright ECU.
* **Lyric of record.**
  * Eight repetitions are typed, in five type styles (serif, typewriter, huge display, italic, stencil) and three placements (card, branded into a print, ember type).
  * "I saw my frame get refined, me," is engraved on the plaque. "I fall in love in this side of me." is ember type.
  * The untimed "(You can only ask.)" returns as a typed flash in the tail.
* **Oracle face.**
  * There is a new `sinister()` / `oracle_sinister()` pass for every face shot (portrait, midpoint, Act IV), built on cast.py's own "man" expressions with `low=1`:
    * hard underlight with the top of the head in black;
    * rim light on the jaw;
    * a dutch roll;
    * lenses that are always opaque (white, gold or ember-ticker) and isolated by a two-render difference mask, so they stay the brightest thing in the frame and glint on onsets.
  * No face shot shows his eyes.
* **Cherry can.**
  * The can is a saturated cherry red (`castgrade(keepred=True)`) with the grey fingers in front of it.
  * The second use is new: he sets the sweating can down on the folded paper and taps its rim on the beat (`can_tap`). The Act IV repeat is gone.
* **Act IV recycling.**
  * The procedural-coil close-up, the vault, hall, palace and sheets flashes, the cherry-hand repeat and the night lava are gone.
  * Their replacements:
    * the whole wall of Act I prints igniting at once;
    * his shadow over the boiling frog with only the lenses lit;
    * four new money shots.
  * Three memory flashes are left.
  * The breakdown is no longer the shadow wall: he folds the newspaper and the workers vanish.
* **Mush.**
  * Sources at 320×240 get a pre-upscale soften, a gentler sharpen and luminance-weighted film grain.
  * `hot` has a soft shoulder instead of ×1.2 clipping. `hotbw` is smoothed and unbanded. `gild` highlights stop short of white.
  * The molten pour now reads as a smooth incandescent pour.
* **Frog continuity.** The heat is pinned per shot (`fh`): pale gold (11.0, 17.9), orange (49.6), orange-red (54.2), then boiled red (69.2).
* **Window pose.** The two-cups pose is gone. The only window silhouette is the one-arm sip (75.95).
* **Transition sameness.** Ten transition types are now used: 29 cuts, 12 spots, 10 edge, 7 spiral, 7 flash, 6 line, 5 curl, 4 letter, 2 bleach and 1 lens.
* **Minor.**
  * The banquet is lifted by the exposure stretch.
  * The lens → card → room chain moves throughout: each card sits for ≤1.0 s and burns while it plays.
* **Content.**
  * The new clips are all library-swept clear (manor, limo, chandelier, jewels); the yacht is low-risk. I checked their cached windows frame by frame (4 frames each) and saw no caricature.
  * The new text is all lyric of record. The newspaper is illegible bars plus a halftone archive photo, with no words.
* **Re-watched.**
  * 1 fps strips.
  * Full frames at 0.5–11.5, 12–26, 28–48.6 and 49.7–77.8 at ≈0.6 s spacing (preview).
  * The final mp4 at 52.9–53.55 and 73.5–74.0. That check found a flash afterglow washing out the can shot and the manor blowing out to yellow; both were fixed before the last render.
* **Still weak.**
  * The drawn bust is cute at heart: the menace comes from the light, the angle and the lenses, not from the drawing.
  * The coil seen during the dive (24.3–25.4) and at the cool-down is still procedural.
  * The blister ECU reads a little graphic (round pops).
  * The fully folded newspaper (56.9–57.7) is a near-blank back page for ~0.8 s: intentional (the workers are gone) but quiet.
  * Rights are still unchecked.

