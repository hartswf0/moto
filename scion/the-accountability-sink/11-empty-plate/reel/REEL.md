# 11 · The Oracle's Empty Plate: reel

* **File:** `out/reel.mp4`. 1280×720, 24 fps, 1063 frames, 44.29 s, 20.2 MB.
* **Audio:** the unaltered master excerpt, muxed by `sweep/harness.write_reel`.
* **Code:**
  * `reel.py` (`python3 reel.py`; `--onsets` reprints the measured onsets; `--stills T…` renders single frames);
  * `footage.py` (archive loader, cache in `out/cache/`).
* **Strip:** `reel-strip.jpg` (2 fps).

## Passage: song time 54.532 → 98.840 s

* **Start (54.532 s).** A measured onset (strength 0.83) on "salary, / Warren gets appreciation", next to the section boundary at 54.544 s.
* **End (98.840 s).** The ASR onset of "There's". It stops just before the "class warfare" quotation, so no on-screen source line is needed: the reel shows no quotations.
* **Arc:**
  1. the "steak / stake" hook;
  2. the labour relay (farmer, butcher, chef, "everybody had a hand");
  3. **the defining line**, "the richest man was the one who brought an empty plate" (76.24 s);
  4. the loud section that follows (80.13 s on), "same little house… cheapest advertising campaign of the modern corporate age".

  This runs from the BIBLE proof scene (58.3–80 s) into its payoff.
* **Cut at the end.** The master does not hard-cut here, so the reel's last frame is simply the end of the excerpt. Nothing is faded.

## Ideas and lineages fused (chosen for picture, not diagram)

1. **LOOKS.md Look D, "Conservation Receipt"** (ALL:084 Pickpocket × IOW:S215 Circulating Reference × ALL:061 Matter), from 77.729 to 81.18 s. It is rebuilt full frame and without receipts or labels:
   * Three full-height bands of moving workers' footage (farmer | butcher | chef) are eaten away in 6×6 blocks, nearest-to-plate first.
   * Each block flies in an arc onto a plate. Its landing place is chosen by luminance rank against a real cut of meat, so the dinner is built from the workers' own moving pixels in their own colours. Each block samples its footage live until it launches.
   * At 80.12 s (onset 0.79, "brought") the finished meal is snatched up and out of frame, leaving the plate empty under "an empty plate".
   * The shot before it, at 76.24 s, is real footage of a hand setting down an empty plate.
2. **IOW:S241 The Imagetext** (the lyric of record as image), from 58.526 to 64.134 s.
   * The word STEAK is a full-width matte filled with moving meat: a pan of chops, then the butcher's steak on the board.
   * At 63.20 s (ASR onset of the second "steak/stake") the E leaps over and the A and K slide left, so the word becomes STAKE. At that moment the fill becomes running paper.
   * This is the only text in the reel that is not diegetic.
3. **IOW:S097 Builders' language-game** (strength-3 single). Each labour noun brings its own archival action on its measured onset: cattle, the cut, the chef, dinner, hands. The owner's line brings no action of his own: only the dining room ("the hut") and the plate.

The **print/paper matter** frames the passage and is the reel's own glue. The press runs under "Warren gets appreciation" and again under "thinking the paper made the dinner". Then the "same little house / drink / lifestyle" pictures loop back to frame 1 on every second beat ("same"), turn into newsprint halftone under "that's what they want you to think", and end on a real 1942 food billboard that itself turns to halftone on "campaign". The last image is paper.

Rejected: Looks A and B and almost every sweep single. They are panels, ledgers or code, which amendment 2 forbids.

## Measured cuts (librosa onset_strength, hop 256 @ 22.05 kHz; strength normalised to the 99.5th percentile)

| Cut (s) | Strength / basis | Picture |
|---|---|---|
| 54.532 | 0.83 | hand lays sheet on press |
| 55.322 | 1.04 | paper rollers |
| 56.111 | 0.90 | paper web |
| 57.725 | 0.80 | rollers |
| 58.526 | 1.69 | STEAK (meat in pan) |
| 60.44 | cue line onset | fill becomes butcher's steak |
| 63.20 | ASR word | E/A swap, STAKE, paper fill |
| 64.134 | 0.58 | flying sheets |
| 65.562 | 0.59 | printed sheets |
| 67.187 | 0.54 | cattle |
| 68.127 | 0.49 | herd and rider |
| 68.940 | 0.59 | butcher |
| 69.567 | 0.55 | knife on steak |
| 69.98 | ASR "The" | chef |
| 71.343 | 0.55 | fork in pan |
| 72.20 | ASR "goin'…hut" | dining car |
| 73.14 | ASR "Everybody" | hands |
| 73.735 | 0.56 | egg hands |
| 74.48 | ASR "hand" | coffee pour |
| 75.326 | 0.52 | paper hand |
| 76.24 | cue | hand sets empty plate |
| 77.729 | 1.45 | relay onto plate |
| 80.12 | 0.79 | meal taken |
| 81.18 | ASR "Same" | house |
| 83.44 | ASR "same" | coffee |
| 84.78 | ASR "same" | toaster |
| 86.529 | 0.99 | house halftone |
| 87.33 | 0.69 | cups halftone |
| 88.932 | 0.78 | toaster halftone |
| 89.722 | 1.05 | breakfast hand |
| 90.535 | 1.05 | eggs |
| 91.73 | 0.80 | pour |
| 92.926 | 0.62 | press |
| 94.923 | 0.61 | billboard |
| 96.932 | 1.14 | billboard to halftone |
| 98.128 | 0.71 | paper |

* **Exposure accents** (decaying flash, τ = 90 ms) on the onsets ≥ 0.9 listed in `ACCENTS`.
* **"Same" loop resets** on every second beat of `beatgrids.json` `beat_times`.
* **Motion check:** the mean absolute frame difference (160×90 gray) is never below 0.82 per frame, and no 2-s window is below 3.08 (the lowest is around 60.7 s, inside the STEAK word). Every frame moves, through footage, push, weave and grain.

## Archive (all candidates, rights unchecked; clip windows from movingimagearchive.com)

| id8 | title | year | source in–out (s) |
|---|---|---|---|
| 7912fddc | Dateline Long Island (Pt 2) | n.d. | 4.6–18.6 |
| f679a020 | Dateline Long Island (Pt 2) | n.d. | 106.4–118.6 |
| 0d0d4367 | Quality Control in Modern Merchandising (Part I) | 1952 | 233.9–251.6 |
| b54ab607 | Fashion's Favorite (Part II) | n.d. | 650.2–653.8 |
| b3faac42 | Printing | 1947 | 19.4–28.6 |
| 0d82cf5a | For Health and Happiness | 1941 | 459.4–466.8 |
| cdf5aba3 | Best Food In Town | n.d. | 499.3–514.6 |
| 3cd1694d | Best Food In Town | n.d. | 245.7–256.3 |
| 3a4a1687 | Best Food In Town | n.d. | 626.2–639.7 |
| fbcce2c6 | American Harvest (Part I) | 1955 | 292.3–304.6 |
| 602ca4fe | Big Trains Rolling | 1955 | 1305.4–1310.4 |
| 5c79cd36 | Incredible Edible Egg in Foodservice | n.d. | 605.4–618.0 |
| 041452d6 | It Happens Every Noon | 1966 | 673.2–676.8 |
| 1ace8e88 | When You Grow Up | 1973 | 12.98–17.28 (only 0–1.5 s used: hands and plate; the girl seen later is not used) |
| 7209ec0c | The Sixth Chair | 1949 | 49.2–59.7 (street only, 0–4 s) |
| 48f33c49 | This is Coffee | 1961 | 89.1–126.0 |
| 0ac92e3c | What Is Business? | 1948 | 397.7–401.5 |
| c4d7380f | Preventing the Spread of Disease | 1940 | 198.2–203.3 |
| 90f58860 | To Market, To Market (Part II) | 1942 | 20.7–47.5 (genuine 1942 billboards; brand names are diegetic) |

* Full clip URLs are resolved by `footage.meta()` from `out/live-extra.json`, `archive/live.json` and `archive/shortlist.json`.
* New searches this pass (`harness.search`) were: diner breakfast, printing press, modest house, steak frying, waiter plate, cattle, butcher cleaver, billboard, empty plate, coffee, soda, money, dishes, cowboy, eggs, toaster, rotary press.
* 1966/1973 titles are least likely to be public domain.

**Rule checks:**
* no likeness of Buffett or anyone real is synthesised;
* the people visible are on-the-job workers in industrial or educational films, and none is set up as the target of satire (the "billionaire at breakfast" is hands, toast, eggs and coffee only);
* no fake documents;
* no UI, charts or labels.

## Honest weak points

* **Resolution.** Most sources are 320×240, upscaled about 4×. They are soft, held together by grain, sharpening and push, and look like worn 16 mm rather than crisp.
* **The plate is drawn.** The plate and table under the relay are code-drawn (shaded ellipse on a noise-wood table). For about 1 s after the snatch (80.3–81.18) the empty plate reads as clean CG against the archive around it. The relay itself is the reel's strongest passage.
* **The type.** STEAK/STAKE holds for about 5.6 s. The first fill (chops in a blue pan) is busy and the swap lasts only 0.42 s, so a viewer may miss the E leaping. The word becomes legible as STAKE only for about 0.5 s before the cut.
* **"Same" loops.** The house and coffee clips have little motion of their own. The stutter comes from the zoom snapping back each 2 beats, which reads as a device.
* **Grade.** The grade varies shot to shot (per-shot percentile levels only). The press opening (54.5–58.5 s) is dark and grey: a slow start before the hook.
* **No critic.** The 2-fps strip was reviewed by me only (two render passes: brightened and recentred the type, made the "same" loops visible, cut grain to bring the file from 31.6 MB to 20.2 MB).
