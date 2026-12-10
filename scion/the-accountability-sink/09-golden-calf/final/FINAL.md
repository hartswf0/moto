# 09 · The Gospel of the Golden Calf: FINAL

* **File:** `out/final.mp4`. 1280×720, 24 fps, H.264 (crf 24), about 113 MB. It covers the whole song, 0 → 256.302 s, with the unaltered master `.masters/09.ogg` muxed in as AAC 192k (audio duration 256.302 s).
* **Code:** `final.py` renders the film in chunks of 240 frames on a pool of 4, cached in `out/chunks` and keyed by shot spec + `calf3d.py` + `VERSION`.
  * `python3 final.py`: render.
  * `final.py stills t …`
  * `final.py strip`
  * `final.py ledger`
* **3-D calf:** `calf3d.py` is the 3-D faceted-glass calf and its software renderer.
* **Strips:** `final-strip.jpg` (0–131 s) and `final-strip-2.jpg` (132–256 s), 1 fps.
* **Text:** none. The track is instrumental and has no lyric of record, so the film is wordless: no labels, no UI.

## Medium and palette (brief table, row 09)
**The glass-shard calf now moves, turns and has mass.** The calf is no longer a flat pictogram. It is a real 3-D low-poly bovine mesh:
* ellipsoid torso, chest and haunch, a dewlap, a tube neck, the head and muzzle, lyre horns, ears, four two-segment legs with knees, and a tail with a tuft;
* cut into 207 glass shards by k-means of the triangle centroids per body part. Each shard has its own tilt and a convex per-pixel normal. Every shard is therefore a small lens holding an inverted image of the archive it reflects. This is the reel's MESA:M2 idea, now in 3-D.

**Renderer:**
* painter-sorted shard-id buffer (OpenCV);
* per-pixel shading in numpy: hard key underlight, rim, a Blinn glint that sparks as facets turn, an environment/lens image, blackbody heat, and onset flash ripples;
* shard seams with a gold bevel, 2× anti-aliased coverage;
* a mirrored **floor reflection** on glossy black and a horizon glow, which give it weight and a ground.

**What the calf can do:**
* walk, with a real gait: legs swing and knees fold;
* charge, with the head down and a faster gait;
* rear up;
* breathe and flick its tail;
* turn on an orbiting camera;
* multiply into a herd;
* tower over a town of little glass houses;
* assemble shard by shard and leave shard by shard.

**Archive only through glass.** All archive appears in one of two ways:
* as **shattered-pane mosaics** (Voronoi panes, each refracted, darker or lighter, swept by a specular band on onsets, some "compound-eye" panes holding a whole small frame, gold-bevel seams, black-glass panes);
* as the lens images inside the calf's shards and the Oracle's lenses.

320×240 sources are deblocked and denoised and seen only under that glass texture (the library's display rule for 09).

**Palette:** gold / black / foundry orange.
* One luminance ramp (black → umber → foundry orange → gold → white-gold) with a per-frame 2–98 % auto-level, so flat 1940s prints read as metal.
* A little of each source's own colour is kept.

It is not a sepia wash: blacks are crushed and the highlights are molten.

## Acts (a turn every 13–45 s; second half louder, denser, more violent)
| act | timecode | turn | what happens |
|---|---|---|---|
| I THE OFFERING | 0:00–0:37.9 | opening | Wages, a widow's two coins, the time clock, the shift gate, molten gold and silver go into the fire. The idol **assembles from the hooves up**: one batch of shards per measured onset (4.1–36.7 s), each landing white-hot and cooling. First frog (heat 0.1, cool water). The man from behind at the wheel. A hand turns the gas knob. |
| II THE IDOL TURNS | 0:37.9–0:55.4 | reveal + medium | Complete. A real 3-D orbit around it on a fire ground, its shards holding bullion bars, the vault door, the bar cart, uncut $100 sheets, the silver-dollar bin and the ingot chest. **51.0–55.4:** the Oracle from below, under-lit, opaque gold lenses each holding the turning idol, flare on the beat. |
| III THE MARKET DANCES | 0:55.4–1:19 | motion | The idol **walks** for the first time: tracking shots through panes of the NYSE floor, the ticker, the Chevrolet sales-convention chorus line, Dairy Queen, Coca-Cola billboard and sign, Auto-Lite marching batteries, the Southern Pacific streamliner and freight, chocolate on the line, a burger, jewels, the brokerage board, climbing digits. |
| III-b THE WATCHER | 1:19–1:43.4 | POV | Into his world: **his shadow huge on the factory wall over the small workers, lenses glinting**. The from-behind banker walking into the bank. **His back at the window with the blazing idol outside over the town.** The long fingers round the Cherry Coke can. **The burner turned up one click per strong onset** while the frog above heats. Coins slide into his palm. Banquets, Rotary dinner and the palace staircase are cut against desks of clerks and the shift gate. The lenses now hold the **workers**. |
| IV THE GIANT (midpoint) | 1:43.4–2:11.8 | **scale** | The camera drops to ground level: the idol **towers and walks through a town of little glass houses** (156 houses), the ground kicking on onsets. Floods, the cash conveyor, the counting room, bills shovelled, the rail gang, silver ingot racks, factory machines, the safe wheel. His hand strokes the frog's pot lid. His lenses hold the giant among the houses. |
| V-a THE HERD | 2:11.8–2:24.8 | multiplication | The idol becomes a **stampede** (7–9 calves: the subsidiaries), intercut with yacht, limousine, private plane and liner. 2:20.5: his lenses hold the herd. |
| V THE BOIL | 2:24.8–3:21.7 | maximum | The fastest cutting (mean 1.26 s). Head-on charges at the camera, the burner to the top, sink and drain (coins and the frog circling down), penstock, outflow, floods, the frog at a rolling boil and then on fire, **still smiling**. His lenses hold the **boiling frog**. His shadow fills the wall. The idol **rears** twice and the lenses flare blinding white on the strongest onsets, into the drop. |
| VI LIT BY NOTHING | 3:21.7–3:38.4 | stillness (near-silent, −26.9 dB) | The fix for the reel's sag: six moving framings instead of one locked shot. They are a wide orbit, a hoof-level push past the legs, his **back-of-head silhouette huge in the foreground with the idol tiny and far away**, a macro on the horns and head, and a high orbit. The idol cools white → orange → red over a glossy floor (the floor never drops to pure black), and **every measured onset strikes one shard and the flash runs outward across the body as a visible ripple**. |
| VII THE RECKONING | 3:38.4–4:16.3 | ignition → dissolution | Ignition on the strongest onset of the return (218.43 s, 0.87). The blaze intercut with bars, $100s, the gate and the clock. A head-on charge. His lenses hold the workers once more. **From 234 s the idol leaves shard by shard: a batch at each of 27 onsets ≥ 0.40 up to 247.5 s.** Then the cartoon sink drain, the frog boiled and smiling, **the empty rocking chair** (silhouette against fire), pour and gate panes, the frog, and the last pour. Fade 253.3 → 255.211 s (the last audible sound), then black to the last sample. |

## Motifs and cast used
* **The calf (this film's idol):** in about 45 % of the running time.
* **The Oracle, felt and never shown straight** (`cast/cast.py`, imported, staged per the SINISTER note):
  * **Busts:** 8 `oracle(...)` busts in cut paper under the gold grade: `watch` 3/4, camera below him (`low=1`), one brow up, hard underlight (the face darkens toward the brow), and opaque gold lenses that hold a different revelation each time. The sequence is: the idol → the idol close → the workers → the giant over the houses → the herd → the boiling frog → the idol with a blinding flare → the workers again.
  * **Other cast pieces:**
    * `render_shadow_wall`: his shadow over the workers, looming, with lens glints on onsets;
    * `oracle_desk`: his back at the window with the idol outside (coke pose, then paper pose);
    * `oracle_back`: in the quiet;
    * `oracle_hand_can`: the Cherry Coke can;
    * `oracle_burner`: he turns the burner, notches on onsets;
    * `oracle_stroke_lid`;
    * `coins_to_palm`.
  * **Archival from-behind stand-ins:** `54555588` (driver), `45b6dc95` (banker walking in), `db558592` (vault walk). They are never shown face-on.
* **The Frog** (`frog`): heat rises along the film, 0.06 → 0.12 → 0.3 → 0.48 → 0.62 → 0.74 → 1.0. Glass pot, plus archive saucepan, simmer, rolling boil, boil from above and the pan bursting into flame.
* **Sink / water:** cast `sink` (coins and the frog circling the drain), plus the drain throat, outflow pipe, Boulder Dam penstock and two floods.
* **Workers:** shift gate, time clock, rows of desks, the clerks' hall, the assembly line, factory machines, foundry, rail gang, counting-room clerks. They are cut hard against banquets and money.
* **Corporate, training and ads:**
  * Chevrolet sales convention, Rotary banquet, *What Is A Corporation?* board room;
  * ticker, digits;
  * Dairy Queen, Coca-Cola ×2, Auto-Lite batteries (Duracell category), Southern Pacific streamliner and freight (BNSF category), chocolate (See's category), burger (McDonald's category), jewels and watches (Borsheims category).
* **Little houses:** the 3-D glass town in act IV.
* **Widow's coins:** `widows_coins` (act I).
* **Empty chair:** `empty_chair` with paper and can (act VII).

## Money shots (24 used)
* **Metal:**
  * gold pour into the ladle `a725e070`;
  * molten silver poured at the SF Mint `91eea98b`;
  * stamped bullion bars `72f206a1`;
  * mint cart of bullion `b7c2d9ea`;
  * gold ingots in a chest `c7589243`;
  * racks of silver ingots `47af3fa7`.
* **Coins:**
  * coins cascade `8d13b8fc`;
  * hand plunges into gold coins `5b5fe38d`;
  * bin of silver dollars `6f4290de`;
  * gold coins tumbling `f22b6dc8`.
* **Cash:**
  * uncut $100 sheets `e5836bb8`;
  * cash conveyor into the Fed vault `f221f77a`;
  * $100s shovelled `c20c3729`;
  * counting-room table `43c87583`.
* **Vaults:**
  * colossal vault door and the walk-in `db558592`;
  * safe wheel (HD) `1dccd3c3`;
  * vault hatch (HD) `4c951b23`.
* **Markets:**
  * NYSE floor `f036a407`;
  * 1949 brokerage board room `9af58e95`;
  * ticker `8287cff3`.
* **Opulence and transport:**
  * palace staircase (HD) `72581186`;
  * mansion banquet table `8ffeee5d`;
  * 1932 banquet hall `32d6cbbc`;
  * Berlin restaurant `e9b6df36`;
  * motor yacht `325aa49a`;
  * limousine `99084d6e`;
  * private plane `577575d3`;
  * liner `919c8ebd` (HD).

## Measured timing
* **Onsets:** librosa `onset_detect` on the master (hop 512 at 22.05 kHz), with strength normalised to the track maximum (`out/onsets.json`).
* **Cuts:**
  * Scenes are anchored at section boundaries: 37.895, 50.968, 55.356, 103.352, 131.773, 140.504, 144.846, 201.665, the return ignition at 218.43, and 234.0.
  * Inside a scene, each cut snaps to the strongest onset within ±0.3 s of an equal division (strength minus a distance penalty).
* **Within shots:**
  * camera kicks, specular gain, pane sweeps and cut flashes follow the onset accent, normalised to the loudest onset within ±4 s;
  * speed lines follow RMS + accent;
  * the burner clicks one notch per onset ≥ 0.3;
  * build, departure and flash-ripple schedules are all onset-driven (see `final.py`: `ARRIVE`, `LEAVE`, `flash_ripple`).
* **Shot statistics:**
  * 167 shots, mean length per act: I 1.72 · II 1.34 · III 1.31 · III-b 1.52 · IV 1.78 · V-a 1.63 · V 1.26 · VI 2.79 (quiet) · VII 1.65 s.
  * Outside the near-silent act VI, no shot is longer than 2.5 s.
  * In act VI the shots are up to 4.3 s, all with a moving camera, cooling and ripples.

## Self-review (strips and full frames at every act turn were viewed; three render passes)
**Pass 1 → 2:**
* The grade was too sepia, so it was rebuilt to crush the blacks with a molten ramp.
* The panes got black-glass cells and thicker seams.
* The calf was in too little of the film, so every third mosaic after act I became the idol walking in front of those panes, its shards reflecting them.
* The Oracle's lenses repeated one preset, so each appearance now reveals something different.
* His window shot was black, so it was reframed onto the window and the idol was moved clear of his head.
* The muddy boil and drain panes were swapped out.
* The calf had re-appeared whole after its own shattering, so the end scene was fixed.
* The last 9 s was one long hold, so it was split into four shots.

**Pass 2 → 3:**
* The midtones were lifted (gamma 0.85) because act I read too dark.
* The fire was brighter behind the departing shards.
* The bitrate was cut to fit under 120 MB.

## Honest weak points
* **The Oracle's face.** The cut-paper bust under the gold grade is still a pale, smiling face. The menace comes from staging (from below, underlight, opaque lenses holding the idol, frog and herd, flares), not from the drawing. The cast module is being revised concurrently, and later cast changes will flow in on re-render.
* **Painter's-sort artefacts.** The calf renderer sorts triangles globally (no z-buffer), so occasional slivers show where parts intersect (leg tops, horn roots). In motion they read as glass seams.
* **Desk shot.** His back at the window is a dark silhouette that is partly hidden: it reads, but it is not iconic.
* **Archive sharpness.** Most archive is 320×240 under the glass texture. It is sharp enough as panes, but soft when a single big pane fills a third of the frame.
* **Act VI holds.** These are up to 4.3 s. They are allowed by the near-silence rule and always moving, but they are still the slowest passage.
* **Rights.** All archive rights are unverified (see `source-ledger.json`). Most items are PD-leaning (Prelinger and government films). *Inside the Fed* (1994), *The Money Story* (2000), *Where the Bankers Bank* (1989) and *Open and Operating* (2007) need positive clearance before release.

## Content checks
* Every archive clip comes from the shared library. Its windows were swept at 1 fps for caricature, and the record is kept in `caricature_checked` / `content_check` per clip in the ledger.
* All 61 windows were also seen here on the strips and on the pick sheet.
* I dropped the 1940 dining-car clip (`8a16625d`, a Black steward serving white diners) so it could not be read as a racial joke against wealth.
* There is no racist caricature in any frame, including the panes and the lens images.
* There is no real face of Buffett, no fabricated quote, and no fake document or news.

## Cut list
| # | in (s) | out (s) | len | kind | content |
|---|---|---|---|---|---|
| 1 | 0.000 | 2.183 | 2.18 | calf | 3-D calf: assembling, reflects gold_pour |
| 2 | 2.183 | 4.350 | 2.17 | mos | pane mosaic: gold_pour |
| 3 | 4.350 | 5.712 | 1.36 | cast | cast: widow |
| 4 | 5.712 | 7.361 | 1.65 | mos | pane mosaic: coin_hand |
| 5 | 7.361 | 8.986 | 1.63 | calf | 3-D calf: assembling, reflects coin_fall |
| 6 | 8.986 | 10.519 | 1.53 | mos | pane mosaic: timeclock |
| 7 | 10.519 | 12.005 | 1.49 | mos | pane mosaic: silver_pour |
| 8 | 12.005 | 13.400 | 1.39 | calf | 3-D calf: assembling, reflects silver_pour |
| 9 | 13.400 | 15.534 | 2.13 | mos | pane mosaic: gate |
| 10 | 15.534 | 17.033 | 1.50 | mos | pane mosaic: coin_fall |
| 11 | 17.033 | 18.808 | 1.77 | calf | 3-D calf: assembling, reflects gold_pour |
| 12 | 18.808 | 20.712 | 1.90 | mos | pane mosaic: foundry |
| 13 | 20.712 | 22.500 | 1.79 | mos | pane mosaic: desks + coin_hand |
| 14 | 22.500 | 24.300 | 1.80 | calf | 3-D calf: assembling, reflects coin_fall |
| 15 | 24.300 | 25.890 | 1.59 | cast | cast: frog |
| 16 | 25.890 | 27.539 | 1.65 | mos | pane mosaic: saucepan |
| 17 | 27.539 | 29.466 | 1.93 | calf | 3-D calf: assembling, reflects silver_pour |
| 18 | 29.466 | 31.300 | 1.83 | mos | pane mosaic: driver |
| 19 | 31.300 | 32.996 | 1.70 | mos | pane mosaic: burner_knob |
| 20 | 32.996 | 34.644 | 1.65 | calf | 3-D calf: assembling, reflects gold_pour |
| 21 | 34.644 | 36.246 | 1.60 | mos | pane mosaic: gold_pour + line |
| 22 | 36.246 | 37.895 | 1.65 | calf | 3-D calf: assembling, reflects gold_pour |
| 23 | 37.895 | 39.265 | 1.37 | calf | 3-D calf: reflects bars |
| 24 | 39.265 | 40.078 | 0.81 | mos | pane mosaic: bars |
| 25 | 40.078 | 41.448 | 1.37 | calf | 3-D calf: reflects vault |
| 26 | 41.448 | 42.794 | 1.35 | mos | pane mosaic: vault |
| 27 | 42.794 | 43.886 | 1.09 | calf | 3-D calf: reflects bar_cart |
| 28 | 43.886 | 44.954 | 1.07 | calf | 3-D calf: over panes of bar_cart, reflects bar_cart |
| 29 | 44.954 | 45.952 | 1.00 | mos | pane mosaic: hundreds |
| 30 | 45.952 | 47.160 | 1.21 | calf | 3-D calf: reflects hundreds |
| 31 | 47.160 | 48.785 | 1.62 | mos | pane mosaic: silver_bin |
| 32 | 48.785 | 49.876 | 1.09 | calf | 3-D calf: over panes of ingot_chest, reflects ingot_chest |
| 33 | 49.876 | 50.968 | 1.09 | calf | 3-D calf: reflects ingot_chest |
| 34 | 50.968 | 53.150 | 2.18 | cast | cast: oracle (lenses hold: calf) |
| 35 | 53.150 | 55.356 | 2.21 | cast | cast: oracle (lenses hold: calf) |
| 36 | 55.356 | 56.982 | 1.63 | calf | 3-D calf: walking, over panes of nyse, reflects nyse |
| 37 | 56.982 | 58.073 | 1.09 | mos | pane mosaic: ticker |
| 38 | 58.073 | 59.699 | 1.63 | mos | pane mosaic: chorus |
| 39 | 59.699 | 60.651 | 0.95 | calf | 3-D calf: walking, over panes of chorus+batteries, reflects chorus |
| 40 | 60.651 | 62.438 | 1.79 | calf | 3-D calf: walking, over panes of dq, reflects dq |
| 41 | 62.438 | 63.251 | 0.81 | mos | pane mosaic: batteries |
| 42 | 63.251 | 64.621 | 1.37 | calf | 3-D calf: walking, reflects coke_bill |
| 43 | 64.621 | 66.200 | 1.58 | mos | pane mosaic: coke_bill |
| 44 | 66.200 | 67.617 | 1.42 | calf | 3-D calf: walking, over panes of brokerage, reflects brokerage |
| 45 | 67.617 | 68.429 | 0.81 | mos | pane mosaic: streamliner |
| 46 | 68.429 | 70.055 | 1.63 | calf | 3-D calf: walking, over panes of freight, reflects streamliner |
| 47 | 70.055 | 71.169 | 1.11 | mos | pane mosaic: chocolate + desks |
| 48 | 71.169 | 72.678 | 1.51 | calf | 3-D calf: walking, over panes of digits, reflects digits |
| 49 | 72.678 | 73.909 | 1.23 | mos | pane mosaic: coke_sign |
| 50 | 73.909 | 74.977 | 1.07 | calf | 3-D calf: walking, reflects digits |
| 51 | 74.977 | 76.626 | 1.65 | mos | pane mosaic: burger + line |
| 52 | 76.626 | 77.717 | 1.09 | calf | 3-D calf: walking, over panes of jewels, reflects jewels |
| 53 | 77.717 | 79.000 | 1.28 | calf | 3-D calf: walking, reflects jewels |
| 54 | 79.000 | 80.434 | 1.43 | cast | cast: wall |
| 55 | 80.434 | 82.083 | 1.65 | mos | pane mosaic: bank_walk |
| 56 | 82.083 | 83.708 | 1.62 | cast | cast: desk |
| 57 | 83.708 | 85.078 | 1.37 | mos | pane mosaic: clerks + banquet_hall |
| 58 | 85.078 | 86.982 | 1.90 | cast | cast: can |
| 59 | 86.982 | 88.073 | 1.09 | calf | 3-D calf: walking, over panes of staircase, reflects staircase |
| 60 | 88.073 | 89.861 | 1.79 | cast | cast: burner |
| 61 | 89.861 | 91.400 | 1.54 | cast | cast: frog |
| 62 | 91.400 | 92.996 | 1.60 | mos | pane mosaic: desks |
| 63 | 92.996 | 94.621 | 1.62 | mos | pane mosaic: banquet_table |
| 64 | 94.621 | 95.713 | 1.09 | calf | 3-D calf: walking, reflects banquet_table |
| 65 | 95.713 | 97.361 | 1.65 | cast | cast: palm |
| 66 | 97.361 | 98.987 | 1.63 | calf | 3-D calf: walking, over panes of rotary, reflects rotary |
| 67 | 98.987 | 100.357 | 1.37 | mos | pane mosaic: gate + restaurant |
| 68 | 100.357 | 101.866 | 1.51 | cast | cast: oracle (lenses hold: mos) |
| 69 | 101.866 | 103.352 | 1.49 | calf | 3-D calf: walking, reflects rotary |
| 70 | 103.352 | 105.001 | 1.65 | calf | 3-D calf: giant among little houses, walking, reflects flood_boat |
| 71 | 105.001 | 106.951 | 1.95 | mos | pane mosaic: flood_boat |
| 72 | 106.951 | 108.716 | 1.77 | calf | 3-D calf: walking, over panes of conveyor, reflects conveyor |
| 73 | 108.716 | 110.759 | 2.04 | calf | 3-D calf: giant among little houses, walking, reflects gate |
| 74 | 110.759 | 111.990 | 1.23 | cast | cast: stroke |
| 75 | 111.990 | 113.987 | 2.00 | mos | pane mosaic: counting |
| 76 | 113.987 | 115.821 | 1.83 | calf | 3-D calf: giant among little houses, walking, reflects counting |
| 77 | 115.821 | 117.600 | 1.78 | mos | pane mosaic: shovel + rail_gang |
| 78 | 117.600 | 119.443 | 1.84 | calf | 3-D calf: giant among little houses, walking, reflects ingot_racks |
| 79 | 119.443 | 121.092 | 1.65 | calf | 3-D calf: walking, over panes of ingot_racks, reflects ingot_racks |
| 80 | 121.092 | 123.019 | 1.93 | cast | cast: oracle (lenses hold: houses) |
| 81 | 123.019 | 124.900 | 1.88 | mos | pane mosaic: machines |
| 82 | 124.900 | 126.293 | 1.39 | calf | 3-D calf: giant among little houses, walking, reflects machines |
| 83 | 126.293 | 128.174 | 1.88 | cast | cast: frog |
| 84 | 128.174 | 129.800 | 1.63 | mos | pane mosaic: safe |
| 85 | 129.800 | 131.773 | 1.97 | calf | 3-D calf: giant among little houses, walking, reflects safe |
| 86 | 131.773 | 133.097 | 1.32 | calf | 3-D calf: herd x7, charging, reflects yacht |
| 87 | 133.097 | 134.722 | 1.62 | calf | 3-D calf: charging, over panes of yacht, reflects yacht |
| 88 | 134.722 | 136.092 | 1.37 | mos | pane mosaic: limo |
| 89 | 136.092 | 137.625 | 1.53 | calf | 3-D calf: herd x8, charging, reflects limo |
| 90 | 137.625 | 139.088 | 1.46 | mos | pane mosaic: jet |
| 91 | 139.088 | 140.504 | 1.42 | calf | 3-D calf: charging, over panes of liner, reflects liner |
| 92 | 140.504 | 142.896 | 2.39 | cast | cast: oracle (lenses hold: herd) |
| 93 | 142.896 | 144.846 | 1.95 | calf | 3-D calf: herd x9, charging, reflects gold_coins |
| 94 | 144.846 | 145.914 | 1.07 | calf | 3-D calf: charging, reflects gold_coins |
| 95 | 145.914 | 147.029 | 1.12 | mos | pane mosaic: gold_coins |
| 96 | 147.029 | 148.376 | 1.35 | cast | cast: burner |
| 97 | 148.376 | 149.444 | 1.07 | mos | pane mosaic: coin_fall + gate |
| 98 | 149.444 | 150.535 | 1.09 | calf | 3-D calf: charging, over panes of boil_top, reflects boil_top |
| 99 | 150.535 | 151.626 | 1.09 | calf | 3-D calf: herd x4, charging, reflects hundreds |
| 100 | 151.626 | 152.718 | 1.09 | mos | pane mosaic: hundreds + desks |
| 101 | 152.718 | 153.809 | 1.09 | cast | cast: frog |
| 102 | 153.809 | 154.900 | 1.09 | mos | pane mosaic: vault_walk |
| 103 | 154.900 | 155.992 | 1.09 | calf | 3-D calf: charging, over panes of outflow, reflects outflow |
| 104 | 155.992 | 157.640 | 1.65 | calf | 3-D calf: charging, reflects bars |
| 105 | 157.640 | 158.500 | 0.86 | mos | pane mosaic: bars + clerks |
| 106 | 158.500 | 159.823 | 1.32 | cast | cast: wall |
| 107 | 159.823 | 161.193 | 1.37 | mos | pane mosaic: drain |
| 108 | 161.193 | 162.284 | 1.09 | cast | cast: sink |
| 109 | 162.284 | 163.631 | 1.35 | calf | 3-D calf: charging, over panes of boil_top, reflects boil_top |
| 110 | 163.631 | 164.722 | 1.09 | calf | 3-D calf: rears, reflects gold_pour |
| 111 | 164.722 | 166.069 | 1.35 | mos | pane mosaic: flood |
| 112 | 166.069 | 167.439 | 1.37 | mos | pane mosaic: silver_pour + machines |
| 113 | 167.439 | 168.530 | 1.09 | cast | cast: oracle (lenses hold: frog) |
| 114 | 168.530 | 169.900 | 1.37 | calf | 3-D calf: charging, over panes of penstock, reflects penstock |
| 115 | 169.900 | 171.247 | 1.35 | calf | 3-D calf: herd x9, charging, reflects coin_hand |
| 116 | 171.247 | 172.500 | 1.25 | mos | pane mosaic: coin_hand + timeclock |
| 117 | 172.500 | 173.848 | 1.35 | cast | cast: frog |
| 118 | 173.848 | 175.078 | 1.23 | mos | pane mosaic: pan_fire |
| 119 | 175.078 | 176.170 | 1.09 | calf | 3-D calf: charging, over panes of ingot_chest+rail_gang, reflects ingot_chest |
| 120 | 176.170 | 177.261 | 1.09 | calf | 3-D calf: charging, reflects ingot_chest |
| 121 | 177.261 | 178.631 | 1.37 | mos | pane mosaic: nyse + flood_boat |
| 122 | 178.631 | 179.722 | 1.09 | cast | cast: can |
| 123 | 179.722 | 180.814 | 1.09 | mos | pane mosaic: gold_pour |
| 124 | 180.814 | 182.161 | 1.35 | cast | cast: burner |
| 125 | 182.161 | 183.275 | 1.11 | calf | 3-D calf: charging, over panes of shovel+gate, reflects shovel |
| 126 | 183.275 | 184.900 | 1.62 | calf | 3-D calf: herd x12, charging, reflects shovel |
| 127 | 184.900 | 185.992 | 1.09 | mos | pane mosaic: pan_fire + boil_top |
| 128 | 185.992 | 187.000 | 1.01 | cast | cast: palm |
| 129 | 187.000 | 188.453 | 1.45 | mos | pane mosaic: coin_fall + desks |
| 130 | 188.453 | 189.800 | 1.35 | calf | 3-D calf: rears, reflects gold_pour |
| 131 | 189.800 | 191.449 | 1.65 | calf | 3-D calf: charging, over panes of hatch, reflects hatch |
| 132 | 191.449 | 192.819 | 1.37 | cast | cast: oracle (lenses hold: calf) |
| 133 | 192.819 | 194.165 | 1.35 | mos | pane mosaic: boil_top + line |
| 134 | 194.165 | 195.814 | 1.65 | calf | 3-D calf: charging, reflects hundreds |
| 135 | 195.814 | 197.184 | 1.37 | mos | pane mosaic: vault + gate |
| 136 | 197.184 | 198.531 | 1.35 | cast | cast: desk |
| 137 | 198.531 | 200.179 | 1.65 | calf | 3-D calf: charging, over panes of silver_bin+boil, reflects silver_bin |
| 138 | 200.179 | 201.665 | 1.49 | calf | 3-D calf: rears, reflects gold_pour |
| 139 | 201.665 | 205.900 | 4.24 | calf | 3-D calf: cooling, onset ripples |
| 140 | 205.900 | 207.958 | 2.06 | calf | 3-D calf: cooling, onset ripples |
| 141 | 207.958 | 209.900 | 1.94 | calf | 3-D calf: cooling, onset ripples |
| 142 | 209.900 | 214.200 | 4.30 | cast | cast: back |
| 143 | 214.200 | 216.247 | 2.05 | calf | 3-D calf: cooling, onset ripples |
| 144 | 216.247 | 218.430 | 2.18 | calf | 3-D calf: cooling, onset ripples |
| 145 | 218.430 | 219.800 | 1.37 | calf | 3-D calf: ignition, reflects gold_pour |
| 146 | 219.800 | 221.170 | 1.37 | mos | pane mosaic: bars |
| 147 | 221.170 | 222.540 | 1.37 | mos | pane mosaic: gate + hundreds |
| 148 | 222.540 | 224.165 | 1.62 | calf | 3-D calf: walking, reflects coin_fall |
| 149 | 224.165 | 225.535 | 1.37 | calf | 3-D calf: charging, over panes of silver_pour, reflects silver_pour |
| 150 | 225.535 | 226.905 | 1.37 | cast | cast: oracle (lenses hold: mos) |
| 151 | 226.905 | 228.531 | 1.63 | mos | pane mosaic: conveyor + timeclock |
| 152 | 228.531 | 229.622 | 1.09 | calf | 3-D calf: charging, reflects vault |
| 153 | 229.622 | 230.992 | 1.37 | mos | pane mosaic: boil_top |
| 154 | 230.992 | 232.362 | 1.37 | calf | 3-D calf: charging, over panes of coin_hand+clerks, reflects coin_hand |
| 155 | 232.362 | 234.000 | 1.64 | calf | 3-D calf: reflects hundreds |
| 156 | 234.000 | 235.357 | 1.36 | calf | 3-D calf: leaving shard by shard, reflects gold_pour |
| 157 | 235.357 | 237.261 | 1.90 | cast | cast: sink |
| 158 | 237.261 | 239.049 | 1.79 | calf | 3-D calf: leaving shard by shard, reflects coin_fall |
| 159 | 239.049 | 240.814 | 1.76 | mos | pane mosaic: penstock |
| 160 | 240.814 | 242.718 | 1.90 | cast | cast: frog |
| 161 | 242.718 | 244.088 | 1.37 | calf | 3-D calf: leaving shard by shard, reflects silver_pour |
| 162 | 244.088 | 245.992 | 1.90 | mos | pane mosaic: outflow + gate |
| 163 | 245.992 | 247.500 | 1.51 | calf | 3-D calf: leaving shard by shard, reflects gold_pour |
| 164 | 247.500 | 249.545 | 2.04 | cast | cast: chair |
| 165 | 249.545 | 251.983 | 2.44 | mos | pane mosaic: silver_pour + gate |
| 166 | 251.983 | 254.102 | 2.12 | cast | cast: frog |
| 167 | 254.102 | 256.302 | 2.20 | mos | pane mosaic: gold_pour |
