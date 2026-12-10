# 11 · The Oracle's Empty Plate · FINAL

`out/final.mp4`: 1280×720, 24 fps, H.264 crf 22, 144.83 s, about 83 MB. It covers **the whole song** (0 → 144.846 s), with `.masters/11.ogg` muxed unaltered (AAC 192k).

* **Code:** `final.py` (`render`, `render T0 T1`, `still T…`, `strip`, `ledger`, `cuts`) and `sources.py`, which resolves clips from `library/library.json`, this film's live searches (`out/search.json`) and the album's archive caches, all read-only. Each clip mp4 is downloaded once and only the frames a shot needs are decoded, so no frame arrays are cached.
* **Cast:** `cast/cast.py` is imported, not copied.
* **Tools:** `tools/` (`search.py`, `audit.py` 5-frame audit sheets, `pstrip.py`, `mont.py`).
* **Strips:** `final-strip.jpg` (0–83 s) and `final-strip-2.jpg` (84–144 s), at 1 fps.
* **Render time:** about 5 min on 4 cores.

## Medium and palette (brief table: "workers' pixels become the meal; brands/ads; Kodachrome food colour")
* **Colour archive** gets a Kodachrome food grade: a dense S-curve, saturation pushed (and held back on sources that are already saturated), warm reds, and a red-orange halation on highlights.
* **Black-and-white archive** is printed as a **two-ink 1950s food-ad duotone**: black, one coloured ink chosen per shot (ketchup, mustard, mint, teal, cherry, tangerine, cobalt, plum) and cream stock. There is no generic sepia wash.
* **The pixel grid is the medium.** Workers' footage is shown as block tiles with grout and a lit bevel. The grid grows from invisible (Act I) to 10–16 px (Act II).
* **The relay engine** (`Relay`) turns every 8×8 block into a particle. It works in three modes:
  * `image`: blocks are re-sorted by brightness so that, once landed, they form a target picture in the workers' own colours;
  * `drain`: blocks swirl down a drain;
  * `away`: blocks leave the frame and the bare grid is left behind.
* **The cast** is staged on dark Kodachrome colour fields with a brightness-only hard light from below. There is no hue shift, so the drawn face keeps its pale paper colour.

## Acts
| act | time | turn | what |
|---|---|---|---|
| I · GRACE | 0.00–36.88 | archive at full resolution; a funeral banquet | The table laid in red, the **empty carved chair at the head**, the Rotary banquet. **His silhouette from behind at the window with the newspaper** ("to celebrate a man"). Who gets paid: the factory gate, the counting room, the time clock, the hangar exodus, the coin cascade. **The hand turns the burner up** under the glass pot (11.16). Lyric type: **PROFIT**, filled with gold, then NYSE, ticker and board room; the drawn frog warm and smiling; **PROFIT → PROPHET**, where "FIT" falls out, "PHET" drops in, and the letters are filled with his ticker lenses. Then the Oracle bust from below (lenses flare 22.51), and stand-ins from behind (the bowler on the pavement, the man at the wheel). "The workers made the product": the line, the chocolate, the bottling, and the pixel grid appears. **First relay (29.52–31.74): the assembly line's pixels fly and re-sort into a $100 note, which comes alive** ("the shareholders got the profit"). The stream of money: outflow pipe, cash conveyor, "his little bucket underneath the faucet" (water into a basin), bills shovelled, the drawn drain swirl. |
| II · APPRECIATION | 36.88–57.73 | **medium and scale**: the loud drop. Every worker is now visible pixels (10–16 px), cut rate up | Graeber over the assembly line and the typing pool. **His shadow huge on the factory wall over the walking workers; the lenses glint on 40.94.** The time clock. **The workers' pixels drain away** ("the less you get paid for it", 42.49), and again after the classroom (47.34). Nurse, teacher, the bridge builders. "Warren changes his financial designation": the vault door, the $100 sheets, the piggy bank (salary). **"Warren gets appreciation": a money barrage on the measured onsets (53.33–57.73)**: stamped bars, the bullion cart, molten silver, silver dollars, the gold chest, the Oracle in gold lenses from below (flare 56.11), coins sliding into his palm, the counting machine. |
| III · THE MEAL (midpoint) | 57.73–80.92 | **reveal**: lyric type, then the relay of hands, then the empty plate | **STEAK** filled with the butcher's knife on the steak, then the skillet. **STEAK → STAKE**: the E leaps (0.8 s), the A and K slide, and the fill turns from meat to running paper; STAKE stays legible for more than 1 s. "Thinking the paper made the dinner": newsprint, the press. The relay: cattle, harvest, butcher, knife, chef, the dinner. **Midpoint escalation (72.20): "Warren owned the hut", the Oracle looming from below, leaning in.** Hands: salad, eggs, coffee, the line. A hand sets down an empty plate (76.24). **The big relay (77.73–80.12): farmer, butcher and chef bands are eaten away, and their pixels fly onto a REAL archival empty plate (Foundation Foods, 1951) as a cut of meat. At 80.12 ("brought") the meal is snatched up and out, and the real plate, with its knife and fork, plays on.** This fixes the reel's CG plate. |
| IV · THE CAMPAIGN | 80.92–101.33 | **POV**: everything becomes an advertisement; the fastest cutting in the film | **SAME / SAME / SAME** is stamped in pixel type on each "same", each time on a different subject: the little clapboard house, the drawn $31,500 house, the grey house, the tract; **his long fingers round the cherry can**; the Coca-Cola sign. Then Dairy Queen and the burger. **"That's what they want you to think": the lenses go opaque with ticker and flare twice.** The Coca-Cola and 1942 billboards dissolve into halftone. Breakfast like minimum wage: hands, eggs, **his breakfast bag, the can and the paper under the lamp**, BURGERS 23¢. **"The cheapest advertising campaign": a cut every beat (0.4 s)**, through Frigidaire, the Chevrolet chorus line, marching batteries (Duracell stand-in), Heinz, drive-in food, Technicolor food, the refreshments card and the banquet spread. **Relay 3 (96.93): the workers' pixels become the Coca-Cola billboard.** The class-warfare quote: the press, then the Oracle from below in **white lenses** flaring on 100.14; "my class": workers; "the rich class": the banquet. |
| V · STANDING OVATION | 101.74–128.53 | **scale**: the Oracle at his largest; the choir; the money taken apart | **The shadow on the wall at full size, the lenses flaring twice ("making war").** Silver ingots. **WE'RE WINNING** in gold type (the lyric of record). "Straight from the Oracle": **the gold lenses fill the frame** (flares 106.44 and 107.26). The gilded ceiling, the HD palace staircase, the rotunda. **The standing ovation**: four audiences. He sips at the window, watching, from behind. The choir (untimed lines; the picture follows the loud section 116–128): the frog roaring hot, the vault hatch as a halo ("genius"), the vault, **his hand stroking the pot lid** ("saint"), Franklin, the safe wheel, the man behind the newspaper ("every financial page"), the ticker. **He turns the burner up again (123.33).** "Take away the workers, the factories, the freight": **the silver dollars, the assembly line and the steam freight are taken apart pixel by pixel, flying out and leaving the bare grid (124.13–128.53).** |
| CODA · WHAT DOES THE ORACLE MANUFACTURE? | 128.53–144.85 | the quiet outro; the answer is nothing | The empty rocking chair in silhouette. The drain swallows coins, the frog and the little house. The real empty plate. The Oracle: watching, then the lenses go opaque on 136.3 and the eyes are gone. **The frog boiled red, still smiling.** "Another annual report about why the annual report was great": the press, the rollers, the paper web. Then his silhouette at the window with the paper, fading to black on the last sound. |

**The second half is more intense than the first.**
* Act IV has the fastest cutting (0.4 s per cut on the beat in the campaign barrage).
* Act V has the largest Oracle scale (the lenses fill the frame; the shadow fills the wall) and the destructive reverse relay.
* Holds:
  * The only shot longer than 2.5 s is the meal relay (77.73–80.92, 3.19 s). It is in continuous motion: particles in flight, then the snatch, then the archival plate playing.
  * Every other cut is 2.46 s or shorter; the coda's 2.1–2.3 s shots sit on the quiet outro.
* **Cutting:** every cut is snapped to a measured librosa onset (hop 256, strength ≥ 0.3) or a measured beat within 90 ms. Cue times are used where the cut is a lyric. Exposure accents fall on onsets of strength ≥ 0.95.

## Motifs and cast
* **Frog in the heating pot:**
  * archival: the hand turning the burner up (`36819db7`);
  * drawn: `C.frog` at heat 0.12 (18.5 s), 0.55–0.72 roaring (115.3 s) and 0.95–1.0 boiled, still smiling (137.3 s);
  * drawn: `C.oracle_stroke_lid` (118.5 s) and `C.oracle_burner` (123.3 s).
* **Sink and water:**
  * archival: outflow pipe `7346d01a`, water into a basin `cb181078`;
  * drawn: `C.sink` drain swirl (36.0 s, and 130.7 s swallowing coins, frog and house);
  * the pixel **drain** relays (42.5 s, 47.3 s).
* **Workers:** factory gate, time clock, hangar exodus, typing pool, assembly line, chocolate packers, food line, rail gang, nurse, teachers, bridge builders, farmer, cattle, butcher, chef, hands. The drawn workers walk under his shadow.
* **Business stock:** NYSE, ticker, 1949 board room, counting room, Fed conveyor, counting machine, Rotary banquet, printing presses, the Frigidaire and Chevrolet sales-convention films.
* **Brands:**
  * real on screen: Coca-Cola (sign and 1942 billboard), Dairy Queen (intermission ad), Heinz (billboard);
  * category stand-ins: burgers and the BURGERS 23¢ sign (McDonald's), chocolates (See's), batteries (Duracell), steam freight (BNSF), the little house and tract houses (Clayton);
  * drawn traces: cherry can, breakfast bag, newspaper.
* **The Oracle's presence (never his real face):**
  * the drawn caricature, always from below, on a dark field, with a hard light from below and opaque lenses (ticker, gold, white), flaring on beats;
  * scale: the lenses fill the frame at 19.6 (inside the type), 86.5, 105.7 and 136 s; the shadow is wall-sized at 39.7 and 101.7 s;
  * hands: the burner, the pot lid, the coins into the palm, the fingers round the can;
  * the desk silhouette from behind (paper, can), three times;
  * archival stand-ins from behind: the bowler on the pavement `14aa57e5`, the driver `54555588`, the man walking into the vault `db558592`, the man behind the newspaper `95873538`;
  * traces: the empty carved chair, the empty rocking chair.
* **Lyric-of-record typography only:** PROFIT → PROPHET, STEAK → STAKE, SAME ×3, WE'RE WINNING. Diegetic text: archival signs and billboards, the cast's invented lens ticker.

## Money shots (library, plus better ones found)
1. vault door `db558592` (50.1, 117.7)
2. $100 uncut sheets and the Franklin note `e5836bb8` (31.2 relay target, 51.7, 119.7)
3. stamped bullion bars `72f206a1`
4. bullion cart `b7c2d9ea`
5. molten silver `91eea98b`
6. silver dollars `6f4290de` (54.5; taken apart at 124.1)
7. gold ingot chest `c7589243`
8. coin cascade `8d13b8fc`
9. hand in gold coins `5b5fe38d` (type fills)
10. counting room `43c87583`
11. Fed cash conveyor `f221f77a`
12. bills shovelled `c20c3729`
13. counting machine `4ac66a9f`
14. NYSE floor `f036a407`
15. ticker `8287cff3`
16. silver ingot racks `47af3fa7`
17. gilded ceiling `86990282`
18. HD palace staircase `72581186`
19. rotunda `799360eb`
20. HD vault hatch `4c951b23`
21. HD safe wheel `1dccd3c3`
22. mansion table `8ffeee5d`
23. Rotary banquet `2afc78a1`
24. banquet spread `cabde826` (new)

## Hard-line check
* Every archival clip was viewed on 5-frame audit sheets across its window (`tools/audit.py`), then in 2–4 fps strips of the render.
* Library clips also carry the library's caricature sweep.
* No racist caricature appears.
* Avoided:
  * *De Joodsche invalide* (it appeared in a search; not used);
  * the `745ec509` billboard with its overlay text;
  * the costumed figures in `c7589243` after 26.3 s;
  * the girl in `1ace8e88` after 1.5 s;
  * the woman in `bb8901bc` after 15 s.
* The drawn face is lit by brightness only, so it is never darkened or recoloured. An early test with a hue-shifting underlight darkened the face, and it was rejected.
* No fabricated quotes or documents: the class-warfare line is heard only in the song and is not set on screen.

## Cut list (song time, duration, kind, source id or cast)
| t (s) | dur | kind | source |
|---|---|---|---|
| 0.000 | 1.73s | clip | 8ffeee5d |
| 1.730 | 0.84s | clip | 408b1444 |
| 2.566 | 0.91s | clip | 2afc78a1 |
| 3.480 | 2.46s | cast | desk |
| 5.940 | 0.94s | clip | d2ed8576 |
| 6.885 | 0.87s | clip | 43c87583 |
| 7.755 | 0.93s | clip | 5a8ed43b |
| 8.684 | 2.14s | clip | c2a64396 |
| 10.820 | 0.34s | clip | 8d13b8fc |
| 11.157 | 1.94s | clip | 36819db7 |
| 13.100 | 1.85s | type | PROFIT |
| 14.954 | 1.15s | clip | f036a407 |
| 16.103 | 1.27s | clip | 8287cff3 |
| 17.369 | 1.18s | clip | 9af58e95 |
| 18.553 | 1.01s | cast | frog |
| 19.560 | 2.20s | type | PROFIT |
| 21.757 | 1.44s | cast | oracle |
| 23.200 | 1.08s | clip | 14aa57e5 |
| 24.280 | 0.96s | clip | 54555588 |
| 25.240 | 2.09s | clip | 1700deec |
| 27.330 | 0.84s | clip | 3e0c591a |
| 28.166 | 0.57s | clip | 10c52146 |
| 28.735 | 0.79s | clip | 4523e39a |
| 29.524 | 2.22s | relay | 0dcb05f1 |
| 31.742 | 1.20s | clip | 7346d01a |
| 32.938 | 1.06s | clip | f221f77a |
| 34.000 | 1.14s | clip | cb181078 |
| 35.143 | 0.85s | clip | c20c3729 |
| 35.991 | 0.89s | cast | sink |
| 36.885 | 1.65s | clip | 0dcb05f1 |
| 38.534 | 1.20s | clip | d1a53bd9 |
| 39.729 | 2.00s | cast | shadow |
| 41.726 | 0.77s | clip | 5a8ed43b |
| 42.493 | 1.23s | relay | c2a64396 |
| 43.723 | 1.21s | clip | edb2bcbc |
| 44.931 | 1.58s | clip | 5ad0e0ad |
| 46.510 | 0.84s | clip | 8f42e3ed |
| 47.345 | 0.79s | relay | 8f42e3ed |
| 48.135 | 1.20s | clip | 56a9af80 |
| 49.331 | 0.80s | clip | 0bf9bcec |
| 50.132 | 1.60s | clip | db558592 |
| 51.734 | 0.80s | clip | e5836bb8 |
| 52.535 | 0.79s | clip | 69209186 |
| 53.325 | 0.41s | clip | 72f206a1 |
| 53.731 | 0.39s | clip | b7c2d9ea |
| 54.126 | 0.41s | clip | 91eea98b |
| 54.532 | 0.79s | clip | 6f4290de |
| 55.322 | 0.41s | clip | c7589243 |
| 55.728 | 0.80s | cast | oracle |
| 56.529 | 0.82s | cast | palm |
| 57.353 | 0.37s | clip | 4ac66a9f |
| 57.725 | 0.80s | clip | f679a020 |
| 58.526 | 2.00s | type | STEAK |
| 60.523 | 1.20s | clip | e9ae57f7 |
| 61.719 | 2.41s | type | STEAK |
| 64.134 | 1.43s | clip | 169b76b7 |
| 65.562 | 1.62s | clip | 7912fddc |
| 67.187 | 0.94s | clip | fbcce2c6 |
| 68.127 | 0.81s | clip | 18cbd463 |
| 68.940 | 0.63s | clip | 3cd1694d |
| 69.567 | 0.41s | clip | cdf5aba3 |
| 69.980 | 1.36s | clip | 3a4a1687 |
| 71.343 | 0.83s | clip | 0d82cf5a |
| 72.168 | 0.97s | cast | oracle |
| 73.140 | 0.59s | clip | bb8901bc |
| 73.735 | 0.82s | clip | 5c79cd36 |
| 74.559 | 0.77s | clip | 041452d6 |
| 75.326 | 0.84s | clip | 1700deec |
| 76.161 | 1.57s | clip | 1ace8e88 |
| 77.729 | 3.19s | relay | fbcce2c6,3cd1694d,3a4a1687 |
| 80.922 | 0.60s | clip | 2f6a257f |
| 81.525 | 0.60s | cast | house |
| 82.129 | 0.41s | clip | 1f05d828 |
| 82.535 | 0.83s | clip | b28831bb |
| 83.360 | 1.17s | cast | can |
| 84.532 | 0.80s | clip | 8fc42ff9 |
| 85.333 | 0.39s | clip | b60d2e57 |
| 85.728 | 0.80s | clip | 96beebf8 |
| 86.529 | 1.20s | cast | oracle |
| 87.725 | 1.21s | clip | dd6054fd |
| 88.932 | 0.79s | clip | 90f58860 |
| 89.722 | 0.81s | clip | c4d7380f |
| 90.535 | 1.20s | clip | 5c79cd36 |
| 91.730 | 0.80s | cast | props |
| 92.532 | 0.39s | clip | b58f0372 |
| 92.926 | 0.44s | clip | b3794af0 |
| 93.367 | 0.39s | clip | 933fd809 |
| 93.762 | 0.37s | clip | edfe5b00 |
| 94.134 | 0.41s | clip | 53451974 |
| 94.540 | 0.38s | clip | fa83d4fa |
| 94.923 | 0.41s | clip | d850addd |
| 95.330 | 0.45s | clip | e19c52da |
| 95.782 | 0.34s | clip | cabde826 |
| 96.119 | 0.81s | clip | 933fd809 |
| 96.932 | 1.60s | relay | 1700deec |
| 98.534 | 0.82s | clip | 4cfa0101 |
| 99.358 | 1.17s | cast | oracle |
| 100.531 | 0.80s | clip | c2a64396 |
| 101.332 | 0.41s | clip | 2afc78a1 |
| 101.738 | 2.21s | cast | shadow |
| 103.944 | 0.66s | clip | 47af3fa7 |
| 104.606 | 1.13s | type | WE'RE |
| 105.732 | 1.79s | cast | oracle |
| 107.520 | 0.93s | clip | 86990282 |
| 108.449 | 1.29s | clip | 72581186 |
| 109.738 | 1.62s | clip | 799360eb |
| 111.363 | 0.77s | clip | 6c48e6a7 |
| 112.129 | 0.63s | clip | 26b229b9 |
| 112.756 | 0.42s | clip | 88592cd3 |
| 113.180 | 0.84s | clip | 72a75739 |
| 114.020 | 1.30s | cast | desk |
| 115.322 | 1.21s | cast | frog |
| 116.529 | 1.21s | clip | 4c951b23 |
| 117.737 | 0.79s | clip | db558592 |
| 118.526 | 1.21s | cast | lid |
| 119.734 | 0.80s | clip | e5836bb8 |
| 120.535 | 1.20s | clip | 1dccd3c3 |
| 121.731 | 0.80s | clip | 95873538 |
| 122.532 | 0.80s | clip | 8287cff3 |
| 123.333 | 0.80s | cast | burner |
| 124.134 | 1.60s | relay | 6f4290de |
| 125.736 | 1.20s | relay | 0dcb05f1 |
| 126.932 | 1.60s | relay | 7eab61be |
| 128.530 | 2.20s | cast | chair |
| 130.730 | 2.27s | cast | sink |
| 133.000 | 2.13s | clip | 8cae8044 |
| 135.130 | 2.20s | cast | oracle |
| 137.330 | 2.09s | cast | frog |
| 139.420 | 1.20s | clip | 7912fddc |
| 140.620 | 1.10s | clip | 4cfa0101 |
| 141.720 | 1.13s | clip | f679a020 |
| 142.849 | 2.00s | cast | desk |

## Sources
`source-ledger.json` lists 86 clips. Each entry has id, url, source page, title, year, resolution, in/out inside the clip mp4 per use (plus the parent offset), the song times where it is used, and the library check. Rights are unverified and must be cleared per use. 1966, 1973 and later titles (It Happens Every Noon, When You Grow Up, the 1990s–2000s audiences) are the least likely to be public domain.
