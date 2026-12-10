# 01 · The Oracle of Omaha: reel

* **File:** `reel/out/reel.mp4`. It is 1280×720, 24 fps, 50.04 s and 22.6 MB.
* **Code:** `reel/reel.py`. It reuses the film's `src/engrave.py` burin. `python3 reel/reel.py` rebuilds it in about 8 min on 4 cores.
* **Strip:** `reel/reel-strip.jpg` (2 fps).
* **Audio:** the unaltered master excerpt 234.900–284.955 s, muxed by `sweep/harness.write_reel`. The final size pass re-encodes the video only and stream-copies the audio.

## Passage: 234.900 → 284.955 s (the song's last 50 s, ending on the hard cut)

The passage runs:
1. "Same empty plate. / Different tax bracket."
2. The instrumental gap.
3. "$31,500, purchased in 1958 … every documentary ever made."
4. "Not the railroads, not the utilities, not the factories, not the concentration…"
5. The 4 s gap.
6. "Just the little house."
7. "Rest in peace."
8. "Your fortune will be distributed…"
9. "…accumulating the means to do—", cut.

This passage contains the BIBLE's defining passage (244.9–270) and the hard cut. The reel ends on the master's last sample, mid-motion, with the gold still pouring in. There is no fade.

## Ideas fused (from `looks/LOOKS.md`; there was no `mutations/` or `sweep/01/`)

1. **Look A, hinged copperplates: the frame of the whole first half.**
   * Every shot is moving archive footage, re-engraved by the film's code burin at every frame, so the lines crawl as the footage plays. It is printed on polished copper under a raking light that travels.
   * There are no labels, scale bars or matrix panels.
   * **Deposits:** on five measured beats in the gap after "made.", five plates fall on their hinge pins and slam flat with a camera jolt. They are barn, grain elevator, factories, pylons and railroad.
   * **Lifts:** on each "not", the top plate swings up past the lens on its hinge, from a different edge each time, and shows the next plate down.
   * I kept this idea because the hinge is a physical, readable motion, not a diagram.
2. **The plate gives up the photograph (from look B's "the house stratum is the section").**
   * On "Just" the barn lifts and the little house lands.
   * Over "imagine evaluating the Roman Empire…" the copper lines let go, and the house becomes the sepia photograph it was engraved from.
   * The footage then plays on: a 1930s car pulls up while the camera pushes in.
   * On "Rest in peace" the light goes down.
3. **Look C, the dollar field: the ending.**
   * The house breaks into 1,000 gold house-glyphs drawn from its own lines and edges. Each glyph then splits into ten and flies out ("fortune… distributed"). The 10,000 houses land on the steel lattice of a transmission tower.
   * On "capital… transferred" there are 100,000 houses forming the aerial rail yard. On "perpetual" they re-flow into a city.
   * On the strongest onset of the passage (281.281 s) they become a moving column of pouring grain. The count climbs towards 10⁶ and is cut at about 6×10⁵, one power of ten short.
   * Each house keeps a fixed identity (a fixed inverse-CDF quantile), so it walks from picture to picture rather than re-scattering.

The Harris-matrix graph and every on-frame label from the looks were dropped. Nothing in frame is UI, a chart or a caption. The only type that appears is diegetic: the "NYC" stencil on a boxcar.

## Measured cut/accent times

**Onset source.** Onsets come from `librosa.onset.onset_detect` on the master, over the window 230–285 s at sr 22050 and hop 256. Strength is normalised to the window's maximum; I list onsets with strength > 0.25. Word times are ASR word-end times from `src/asr.json`. Beats come from `src/beatgrids.json`.

**Opening cuts (onset strength in brackets):**

| time (s) | strength | cut / accent |
|---|---|---|
| 234.900 | – | coins pour into a tray |
| 235.503 | 0.61 | "Same empty plate": plates in a dish rack |
| 237.558 | 0.46 | "Different tax bracket": a vault door (accent at 238.301, 0.62, "tax") |
| 239.555 | 0.32 | coins in a chest |
| 241.250 | 0.42 | grain pouring |
| 243.479 | 0.48 | wheat in wind |
| 244.872 | 0.45 | "$31,500": the house plate |

**Re-bites of the house plate.** The hatch angle changes and the light flashes at 245.662 (0.45), 246.625 (0.40), 248.123 (0.33) and 249.017 (0.40).

**Plate deposits (landings).** These fall on beat-grid beats:

| landing (s) | plate |
|---|---|
| 250.288 | barn |
| 250.868 | elevator |
| 251.426 | factories |
| 251.960 | pylons |
| 252.489 | railroad (also an onset, 0.47) |

**Plate lifts.** Each starts on a measured onset and ends at the ASR end of its noun:

| start (s) | strength | end (s) | plate |
|---|---|---|---|
| 253.835 | 0.63 | 254.58 | railroads |
| 254.602 | 0.46 | 255.36 | utilities / pylons |
| 255.681 | 0.28 | 256.24 | factories |
| 256.436 | 0.34 | 257.08 | concentration / elevator |
| 262.984 | 0.44 | 263.38 | "Just", barn; the house is under it on "house" (onset 263.228, 0.45) |

The light accent at 255.101 (0.60) falls on "utilities", and the one at 259.338 (0.61) falls in the gap.

**Close of the passage:**

| time (s) | strength | event |
|---|---|---|
| 263.9–266.5 | – | engraving dissolves to the photograph |
| 267.965 | 0.34 | the dimming begins; it reaches 42 % by 270.0 |
| 271.70 | – | the houses rise out of the photo (ASR line start) |
| 272.945 | 0.32 | 10³ → 10⁴ houses, lattice |
| 274.977 | 0.44 | → 10⁵, rail yard |
| 276.881 | 0.67 | → city |
| 279.795 | 0.47 | glint accent |
| 281.281 | 0.81 | → grain, count rising |
| 283.743 | 0.36 | glint accent on "accumulating" (ASR word 283.42–283.98) |
| 284.955 | – | the cut |

## Archive sources

All of these are candidates, with rights unchecked. They are movingimagearchive.com clips, and the times are seconds in the source.

| use | title | year | shot id | source in–out (s) |
|---|---|---|---|---|
| plates in a rack | A Film Mystery (Dreft screen ad) | 1937 | `206f4074` | 29.062–42.476; clip 8.7–11.3 (hands only, no face) |
| vault door | Twenty-Four Hours of Progress (Part I) | 1950 | `fae13ae5` | 615.716–634.935; clip 5.8–9.8 (door only, not the "TOTAL" register) |
| coins in tray | The Door to Heaven | 1941 | `7a6ff37f` | 286.987–292.559 |
| coins in chest | Golden Gate City | n.d. | `6f4290de` | 270.671–273.34 |
| wheat | Luther Burbank | ca. 1917 | `9e9fce2e` | 107.875–113.08 |
| grain pouring | American Frontier (Part I) | 1953 | `8070ee80` | 601.435–606.507 |
| the little house | Boulder Dam (Part I) | 1931 | `2829a4c6` | 517.584–529.396 |
| barn | [Gilmore Bros., Aviation Pioneers] | 1931 | `600f0eb3` | 0–28.962; clip 12.3–21.7 |
| elevator + yard | Big Trains Rolling | 1955 | `bdcf0d5c` | 912.078–917.049 |
| factories | Cities How They Grow | 1952 | `599b1a2e` | 365.799–372.005 |
| pylons | Principles of Electricity | 1945 | `c2682a79` | 747.814–751.318 |
| boxcars; aerial yard | The Big Train (Part I) | 1950 | `f0fa9f44` | 555.155–575.843; clips 0–9.5 and 14.2–20.6 |
| city aerial | California Is Climate | 1958 | `0c0f4cbf` | 378.261–393.694; clip 7.0–9.6 |

* **Where the clips came from.** The new clips came from `harness.search()` queries on 2026-12-10: "washing dishes plate", "bank vault door closing", "coins pouring counting money" and "wheat field blowing in wind". They are recorded in `reel/out/src/new_shots.json`, and their full URLs are there. The other clips are the film's existing `src/shots.json` and `extra_shots.json`.
* **People and statements.** No identifiable private individual is shown: the dish-rack hand and the distant car are anonymous. There is no Buffett likeness, voice or document, no fake news, and no quoted public statement on screen, so no source line is needed.

## Honest weak points

* **Holds that are nearly still.** Two holds are close to still pictures with only a push and travelling light, and they are the longest stretches without a cut:
  * the engraved house, 244.9–249.9 s (the house footage barely moves);
  * the barn, 257.1–263.0 s, through the 4 s vocal gap.

  The music is sparse there, but a viewer may feel the drag.
* **Lift onset.** The "not the factories" lift starts on a weak onset (0.28), so it lands less hard than the other three.
* **Blown-out bursts.** At 272.9 s and 274.98 s, mid-scatter, the gold houses pile up into a bright, nearly blown-out burst for about 0.3 s. It reads as an explosion on the beat, but it is coarse.
* **The 281.3 s cut.** The cut to grain at 281.3 s starts dark for about half a second while the count builds, which slightly undersells the strongest onset in the passage.
* **Resolution.** The sources are 320×240 to 720×576. The engraving hides the softness, but the sepia photo section (263.9–271.7 s) shows it.
* **Rights.** Every rights status is unchecked, and two items have no year.
* **Critic.** The reel has had no independent critic; everything here is self-review. I iterated three renders against the strip. The fixes were the wrong barn segment, the static ending house, a muddy 10⁴ "street" field (replaced by the pylon lattice) and white blow-outs during the scatters.
* **Cache.** The decoded-frame cache (`reel/out/cache`, about 200 MB) was deleted after rendering. It rebuilds automatically.
