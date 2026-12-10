# 07 · The Charitable Trust · FINAL

`out/final.mp4`: 1280×720, 24 fps, H.264 (crf 23 via `harness.write_reel`), 81.54 s, 61 MB. The **whole song** (0 → 81.549 s) is muxed unaltered from `.masters/07.ogg`. Code: `final.py` (`fetch`, `preview`, `render`, `strip`, `ledger`). The heavy cache `out/cache` is a symlink to `/dev/shm/ca07`; the root disk was full when this was built. Strips: `final-strip.jpg` (0–49 s) and `final-strip-2.jpg` (50–81 s), at 1 fps.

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

## Acts
| act | time | turn | what |
|---|---|---|---|
| I · THE ASK | 0.00–24.80 | medium and scale: **prints lying on the hotplate** | Lyric of record as printed cards that burn letter-first: "YOU CANNOT MAKE A KING." / "YOU CAN ONLY ASK." The Oracle's hand turns the knob (first notch, 3.53). Then empty seats, top-hats from behind, the factory gate, the 9:00 clock, the drawn frog in the pot, the little house, the tap, freight smoke, the saucepan on the gas ring, the frog's eye. The hand turns the knob again (18.55). Then the hearing chair, the time-clock punch, the driver from behind, and the vault. Prints arrive about every 2 beats and **grow from 0.64× to 0.85×** across the act. |
| II · THE TRUST | 24.80–48.92 | **dive into the coil → full frame**; money hits on the measured onsets | Vault door (25.45) against hangar workers, $100 sheets, bullion cart, rail gang, outflow pipe. **"I saw my frame get refined" (30.65): his portrait in a gilt frame. The frame brightens ("refines") while the flame wall burns behind it, and the lenses turn to gold.** Then gold bars, and molten silver on the biggest hit (33.27). He strokes the frog pot's lid ("I fall in love in this side of me"). Coins, typing pool, counting room, Coca-Cola, the palace staircase. **Midpoint escalation (39.78–42.40): a push from the bust into the lenses, which go opaque with ticker numbers and flare white on 40.82. Then his vast shadow on the factory wall over walking workers.** Then flame wall, banquet, NYSE floor burning onto the ticker, Dairy Queen, the vault hatch, the time clock, the banknote conveyor, and the knob to 0.72 (48.30). |
| III · FIRESTORM | 48.92–60.02 | **cut rate doubles**: a cut on every snare onset or half-beat (0.28–0.35 s) | Lava, gold chest, the frog, white-hot pour, batteries, silver dollars, Heinz, forge, the safe wheel, **coins sliding into his palm**, chocolates, gold coins, the pan bursting into flame, the burger, **his hand round the cherry can**, the counting machine. The knob goes to max (54.15) while the frog keeps smiling. In the breakdown: the giant shadow with glinting lenses, then the desk silhouette with the newspaper. **Then the shadow-wall print burns away and the workers vanish with it (57.70–60.02); only his shadow is left.** |
| IV · I'M FINNA FACE IT | 60.02–81.55 | **reveal: the face that is never shown** | The lyric card "I'M FINNA FACE IT." burns into his drawn face from below (watch: hooded and underlit). The lenses flare white (62.93), then go opaque with numbers and **burn out from the lenses** into the 1925 crematorium card ("room in which the ashes are handed to the family"). The card burns into the empty room, and that burns into the **full coil** (67.85). Then: the frog boiled red and still smiling; the empty rocking chair against fire; the sink drain (a coin, the frog and the little house go down); his hand sets the can down; night lava; his silhouette sipping at the window as the heat fails; the coil cooling to grey. Black from 78.62, the last audible sound. Six full-strength memory flashes land on tail onsets (vault, gate, sheets, the hall, the palace, the time clock). |

The second half is more intense than the first: Act III has the fastest cutting in the film, Act IV has the largest Oracle scale (lens close-ups, a wall-sized shadow) and the most fire colour, and the flashes break up the tail. The longest hold while music plays is 2.32 s (57.70–60.02, the burning shadow wall in the breakdown). The only longer stillness is black after the last sound (78.62–81.55).

## Motifs and cast
* **Frog in the heating pot.**
  * Drawn: `C.frog`, `C.oracle_burner`, `C.oracle_stroke_lid`.
  * Archival: the saucepan on the gas ring, the pan bursting into flame, the tree frog's eye.
* **Sink and water.**
  * Archival: the tap and basin, the outflow pipe.
  * Drawn: `C.sink` drain swirl.
* **Workers.** Factory gate, hangar exodus, time-clock punch (twice), rail gang, typing pool, chocolate packers, and the drawn workers under his shadow (`C.render_shadow_wall`).
* **Business stock.** NYSE floor, ticker, counting room, Fed conveyor, counting machine, banquet, top-hatted bank dignitaries.
* **Brands.**
  * Shown by name: Coca-Cola, Dairy Queen, Heinz.
  * Category stand-ins: batteries (Duracell), chocolates (See's), burger (McDonald's), steam freight (BNSF).
  * Drawn: the cherry can.
* **Oracle presence (never his real face).**
  * The drawn sinister caricature (`watch`, `oracle` and `flare` expressions; `gold` lenses in the portrait), always underlit.
  * The hand on the knob, on the lid, with the coins and with the can.
  * The giant wall shadow.
  * The desk silhouette with paper and can.
  * Archival stand-ins from behind: the driver, the man walking into the vault, the top-hats.
* **Empty thrones.** Crematorium hall (HD), carved armchair, chair pushed back, hearing chair, the receiving room, and the drawn rocking chair.

## Money shots used (16)
1. vault door db558592
2. $100 sheets e5836bb8
3. bullion cart b7c2d9ea
4. stamped bars 72f206a1
5. molten silver at the mint 91eea98b
6. hand in coins 5b5fe38d
7. counting room 43c87583
8. palace staircase 72581186 (HD)
9. banquet 2afc78a1
10. NYSE f036a407 with ticker 8287cff3
11. vault hatch 4c951b23 (HD)
12. Fed conveyor f221f77a
13. gold chest c7589243
14. silver dollars 6f4290de
15. safe wheel 1dccd3c3 (HD)
16. gold coins f22b6dc8 and counting machine 4ac66a9f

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
| 0.00-1.45 | lyric type: YOU CANNOT / MAKE A KING. | on plate x0.70 | burn 0.50 spots |
| 1.45-2.76 | lyric type: YOU CAN / ONLY ASK. | on plate x0.73 | burn 0.80 spots |
| 2.76-4.20 | cast: knob | full | cut |
| 4.20-5.53 | hallhd (1f856017, mono) | on plate x0.64 | burn 0.42 spiral |
| 5.53-6.80 | chairB (408b1444, mono) | on plate x0.66 | burn 0.45 edge |
| 6.80-8.03 | tophats (2343b254, mono) | on plate x0.67 | burn 0.45 spots |
| 8.03-9.36 | gate (d2ed8576, mono) | on plate x0.68 | burn 0.48 edge |
| 9.36-10.70 | clock (c7d6c14d, mono) | on plate x0.69 | burn 0.50 spiral |
| 10.70-12.03 | cast: frog | full | burn 0.35 edge |
| 12.03-13.24 | house (2f6a257f, mono) | on plate x0.71 | burn 0.50 spots |
| 13.24-14.58 | tap (c1f29936, mono) | on plate x0.72 | burn 0.50 edge |
| 14.58-15.91 | freight (7eab61be, mono) | on plate x0.73 | burn 0.50 spiral |
| 15.91-17.21 | saucepan (704b05e2, mono) | on plate x0.75 | burn 0.50 spiral |
| 17.21-17.90 | frogeye (b6ba55d2, mono) | on plate x0.76 | cut |
| 17.90-19.81 | cast: burner | full | burn 0.30 edge |
| 19.81-21.13 | hearing (bd338f7c, mono) | on plate x0.77 | burn 0.50 spots |
| 21.13-22.43 | tclock (5a8ed43b, mono) | on plate x0.78 | burn 0.50 edge |
| 22.43-23.66 | driver (54555588, mono) | on plate x0.80 | burn 0.55 spiral |
| 23.66-24.29 | vault (db558592, gild) | on plate x0.82 | burn 0.30 spots |
| 24.29-24.80 | chairW (b1c278e3, mono) | on plate x0.85 | burn 0.30 spots |
| 24.80-25.45 | hotplate coil dive | full | cut |
| 25.45-26.75 | vault (db558592, gild) | full | burn 0.45 spiral |
| 26.75-27.42 | hangar (c2a64396, mono) | full | burn 0.30 spots |
| 27.42-28.05 | sheets (e5836bb8, gild) | full | burn 0.30 edge |
| 28.05-29.35 | bullion (b7c2d9ea, gild) | full | burn 0.45 spiral |
| 29.35-30.02 | railgang (97e9dfbc, mono) | full | burn 0.35 edge |
| 30.02-30.65 | outflow (7346d01a, mono) | full | cut |
| 30.65-32.65 | cast: portrait | full | cut |
| 32.65-33.27 | bars (72f206a1, gild) | full | burn 0.25 spots |
| 33.27-34.57 | molten (91eea98b, hotbw) | full | burn 0.40 edge |
| 34.57-35.87 | cast: lid | full | burn 0.35 spiral |
| 35.87-36.55 | coinhand (5b5fe38d, gild) | full | burn 0.30 spots |
| 36.55-37.18 | typing (d1a53bd9, mono) | full | burn 0.40 edge |
| 37.18-37.85 | counting (43c87583, gild) | full | burn 0.35 spiral |
| 37.85-38.48 | coke (8fc42ff9, mono) | full | burn 0.40 spots |
| 38.48-39.78 | palace (72581186, gild) | full | burn 0.50 spiral |
| 39.78-41.08 | cast: glare | full | cut |
| 41.08-42.40 | cast: shadow | full | burn 0.30 edge |
| 42.40-43.07 | wild (c9bdbe3b, hot) | full | cut |
| 43.07-43.70 | banquet (2afc78a1, gild) | full | burn 0.35 spots |
| 43.70-45.00 | nyse (f036a407, mono) | full | burn 0.50 spiral |
| 45.00-45.67 | dq (b60d2e57, mono) | full | burn 0.35 edge |
| 45.67-46.97 | hatch (4c951b23, gild) | full | burn 0.45 spiral |
| 46.97-47.62 | tclock (5a8ed43b, mono) | full | burn 0.40 spots |
| 47.62-48.30 | conveyor (f221f77a, gild) | full | burn 0.40 edge |
| 48.30-48.92 | cast: knob | full | cut |
| 48.92-49.27 | lava (ff6c70ce, hot) | full | cut |
| 49.27-49.60 | goldchest (c7589243, gild) | full | burn 0.25 spots |
| 49.60-49.93 | cast: frog | full | cut |
| 49.93-50.22 | whitehot (a725e070, hot) | full | cut |
| 50.22-50.56 | battery (edfe5b00, mono) | full | burn 0.30 edge |
| 50.56-50.90 | dollars (6f4290de, gild) | full | cut |
| 50.90-51.21 | heinz (53451974, mono) | full | burn 0.30 spots |
| 51.21-51.53 | forge (3fcbe3f9, hotbw) | full | cut |
| 51.53-51.87 | safe (1dccd3c3, mono) | full | burn 0.30 edge |
| 51.87-52.20 | cast: palm | full | cut |
| 52.20-52.52 | choc (10c52146, mono) | full | burn 0.30 spots |
| 52.52-52.83 | goldcoins (f22b6dc8, gild) | full | cut |
| 52.83-53.17 | panflame (35524093, hot) | full | cut |
| 53.17-53.50 | burger (96beebf8, mono) | full | burn 0.30 spots |
| 53.50-53.87 | cast: can | full | cut |
| 53.87-54.15 | cmachine (4ac66a9f, gild) | full | cut |
| 54.15-55.43 | cast: burner | full | burn 0.30 edge |
| 55.43-56.60 | cast: shadow | full | cut |
| 56.60-57.70 | cast: desk | full | burn 0.30 edge |
| 57.70-60.02 | cast: shadow | full | burn 1.05 edge |
| 60.02-61.35 | lyric type: I'M FINNA / FACE IT. | full | burn 0.75 spots |
| 61.35-62.93 | cast: face | full | burn 0.25 edge |
| 62.93-63.95 | cast: face | full | cut |
| 63.95-65.53 | cast: face | full | burn 1.00 spiral |
| 65.53-66.55 | card (5b135863, card) | full | burn 0.90 spiral |
| 66.55-67.85 | room (5b135863, mono) | full | burn 1.05 spots |
| 67.85-69.17 | hotplate coil close | full | cut |
| 69.17-70.70 | cast: frog | full | burn 0.30 edge |
| 70.70-71.77 | cast: chair | full | cut |
| 71.77-73.33 | cast: sink | full | burn 0.35 spiral |
| 73.33-74.40 | cast: can | full | cut |
| 74.40-75.95 | lavan (d8189150, hot) | full | cut |
| 75.95-77.30 | cast: desk | full | cut |
| 77.30-78.62 | hotplate coil close cool | full | cut |

Flashes (full-strength, 3–4 frames): 68.13 vault, 70.36 gate, 71.24 sheets, 73.07 hall, 76.21 palace, 76.51 time clock.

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
