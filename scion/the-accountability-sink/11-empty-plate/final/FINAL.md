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

## Repair (after the critic's watch; verdict saved as `WATCH.json`)
All edits are in `final.py` (the pre-repair script is kept at `out/final.pre-repair.py`). I re-rendered the whole film, rebuilt the strips and re-watched each changed passage as full-size stills and the 1 fps strip.

**Must-fix 1: the Oracle is sinister in every bust.** The root cause was a bug: every bust passed `brow_up=1.0`, but cast.py measures the raised brow in units of about 20-40. The override erased the raised eyebrow and left the friendly level face. Every bust now uses `brow_up` 34-38, `low=1.0`, a 3/4 yaw with roll, a crop about 40% tighter so he looms, and a stronger hard underlight (`hl` 1.5-1.8, brightness only, so the skin keeps its paper colour).
- 21.73 "sly": opaque ticker lenses, flare on 22.51.
- 55.73 gold lenses, tighter.
- **72.20 midpoint ("Warren owned the hut"):** "lean", ticker lenses, a fast push from a close crop into an extreme low close-up where the lenses fill the frame, white flares on 72.55 and 72.80. This is now the strongest bust.
- 99.32 "flare": white lenses, flares on 99.35 and 100.14.
- 135.35 coda: opens with the hooded eyes visible, then the lenses go opaque at 136.3 (the death of the eyes).

**Must-fix 2: the Act II drop (36.88).** It now opens on the wall shadow over the drawn workers, with the lenses flaring on 36.95 and 38.42. After that comes the assembly line at 38.53, its mosaic growing from 3 px (readable) to 14 px. Then the typing pool (4 to 14 px) at 39.73 and the time clock at 40.94. There is no illegible full-frame mosaic at the loudest moment.

**Must-fix 3: the second wall shadow (101.74-103.92) is a reveal now, not a repeat.** It uses the new `shadow_absorb()` (cast mode `shadow2`). The workers walk under a night-red wall, then stop at 102.32. Their pixels lift off in 8 px blocks, feet first, and are pulled up into the shadow's two lenses. The lenses start dark and glow whiter the more they swallow, until the wall is empty and the lenses blaze.

**Must-fix 4: the Act III turn (57.73).** The grey press rollers are cut. The act opens on the onset with a Kodachrome sizzling pan pushed in hard (e9ae57f7), then STEAK at 58.53, then the fork lifting meat at 60.13 (cut on the 60.13 onset), then STEAK->STAKE at 61.72. The STAKE fill now starts on the butcher's steak (b0050466) before it turns to paper. No shot is longer than 1.9 s.

**Must-fix 5: Act V audiences (111.28-114.02).** The 1995, 1997 and 2000 camcorder clips (6c48e6a7, 26b229b9, 72a75739) are gone. In their place:
- The Rotary ballroom at full scale with a push-in (2afc78a1 @18.4).
- The 1932 banquet hall on its feet, revellers cheering (32d6cbbc, teal duotone; I checked the full-size frame and it is clean).
- The 1957 audience (kept).
- The 1919 HD gentlemen raising their glasses (8654fdf2, cherry duotone).

This also removes the worst rights exposure in the act.

**Must-fix 6: the colour relays (29.52, 96.93).** The target, the $100 note or the Coca-Cola billboard, is now ghosted from frame one. It sits at 65% under the blocks and blends in over them at 22% rising to 60%, so the outline reads within about 0.3 s and the flight reads as forming. The flights are shorter (fly 0.3-0.5 s; the relays land at 30.90 and 97.85 instead of 31.20 and 98.13), so the real picture comes alive sooner.

**Must-fix 7: static holds.**
- Opening window (3.48): a slow push-in, then a cut on the 4.82 onset to a closer red-backlit silhouette lifting the cherry can.
- Factory exodus: cut on the 9.72 onset to a tighter, mustard-inked part of the crowd.
- Rocking chair: trimmed to 1.67 s. It now rocks hard (`rock=1.6`) and creaks down (`decay` 0.9/s) while the frame pushes in.

The coda rhythm is no longer even: chair 1.7, sink 2.1, plate 1.6, then his breakfast left on the desk as the lamp dims (new, 133.90, 1.45 s), Oracle eyes-to-opaque 1.6, frog, presses, report, silhouette fade.

**Must-fix 8: soft archive.**
- Ticker at 16.10: now the crisp flip-numerals section (s=0.0), not the mushy tape, through a 5-7 px grid.
- Ticker at 122.53: the numerals at s=0.6, 6-8 px grid.
- Fed conveyor and money shots at 32.94 and 35.14, vault hatch at 116.53, paper roll at 141.72: all get the visible pixel-grid treatment, so the softness reads as the film's medium.
- Press rollers at 57.7: cut.

**Content flags:** I checked the new archival frames (32d6cbbc, 8654fdf2, 2afc78a1 ballroom, e9ae57f7, 0d82cf5a, b0050466) at full size and found no caricature. The Oracle's skin is unchanged because the underlight is brightness-only. The source ledger has been regenerated.

**Still weak:**
- The meal relay is still 3.19 s. It is in continuous motion and is the thesis shot, so I kept it.
- The drawn Oracle's bust geometry under strong yaw shows a slight offset between the ear and the jaw in cast.py. It is visible on close crops, and I cannot fix it here without editing cast/.
- The choir lines are still placed by onset, not by word timing.
- Most archive is still 320x240 under the grid.

### Cut list after repair (song time, duration, kind, source)
```
  0    0.000  1.73s clip   8ffeee5d
  1    1.730  0.84s clip   408b1444
  2    2.566  0.91s clip   2afc78a1
  3    3.480  1.34s cast   desk
  4    4.818  1.12s cast   desk
  5    5.940  0.94s clip   d2ed8576
  6    6.885  0.87s clip   43c87583
  7    7.755  0.93s clip   5a8ed43b
  8    8.684  1.03s clip   c2a64396
  9    9.718  1.10s clip   c2a64396
 10   10.820  0.34s clip   8d13b8fc
 11   11.157  1.94s clip   36819db7
 12   13.100  1.85s type   PROFIT
 13   14.954  1.15s clip   f036a407
 14   16.103  1.27s clip   8287cff3
 15   17.369  1.18s clip   9af58e95
 16   18.553  1.01s cast   frog
 17   19.560  2.20s type   PROFIT
 18   21.757  1.44s cast   oracle
 19   23.200  1.08s clip   14aa57e5
 20   24.280  0.96s clip   54555588
 21   25.240  2.09s clip   1700deec
 22   27.330  0.84s clip   3e0c591a
 23   28.166  0.57s clip   10c52146
 24   28.735  0.79s clip   4523e39a
 25   29.524  2.22s relay  0dcb05f1
 26   31.742  1.20s clip   7346d01a
 27   32.938  1.06s clip   f221f77a
 28   34.000  1.14s clip   cb181078
 29   35.143  0.85s clip   c20c3729
 30   35.991  0.89s cast   sink
 31   36.885  1.65s cast   shadow
 32   38.534  1.20s clip   0dcb05f1
 33   39.729  1.21s clip   d1a53bd9
 34   40.937  1.56s clip   5a8ed43b
 35   42.493  1.23s relay  c2a64396
 36   43.723  1.21s clip   edb2bcbc
 37   44.931  1.58s clip   5ad0e0ad
 38   46.510  0.84s clip   8f42e3ed
 39   47.345  0.79s relay  8f42e3ed
 40   48.135  1.20s clip   56a9af80
 41   49.331  0.80s clip   0bf9bcec
 42   50.132  1.60s clip   db558592
 43   51.734  0.80s clip   e5836bb8
 44   52.535  0.79s clip   69209186
 45   53.325  0.41s clip   72f206a1
 46   53.731  0.39s clip   b7c2d9ea
 47   54.126  0.41s clip   91eea98b
 48   54.532  0.79s clip   6f4290de
 49   55.322  0.41s clip   c7589243
 50   55.728  0.80s cast   oracle
 51   56.529  0.82s cast   palm
 52   57.353  0.37s clip   4ac66a9f
 53   57.725  0.80s clip   e9ae57f7
 54   58.526  1.60s type   STEAK
 55   60.128  1.59s clip   0d82cf5a
 56   61.719  2.41s type   STEAK
 57   64.134  1.43s clip   169b76b7
 58   65.562  1.62s clip   7912fddc
 59   67.187  0.94s clip   fbcce2c6
 60   68.127  0.81s clip   18cbd463
 61   68.940  0.63s clip   3cd1694d
 62   69.567  0.41s clip   cdf5aba3
 63   69.980  1.36s clip   3a4a1687
 64   71.343  0.83s clip   0d82cf5a
 65   72.168  0.97s cast   oracle
 66   73.140  0.59s clip   bb8901bc
 67   73.735  0.82s clip   5c79cd36
 68   74.559  0.77s clip   041452d6
 69   75.326  0.84s clip   1700deec
 70   76.161  1.57s clip   1ace8e88
 71   77.729  3.19s relay  fbcce2c6,3cd1694d,3a4a1687
 72   80.922  0.60s clip   2f6a257f
 73   81.525  0.60s cast   house
 74   82.129  0.41s clip   1f05d828
 75   82.535  0.83s clip   b28831bb
 76   83.360  1.17s cast   can
 77   84.532  0.80s clip   8fc42ff9
 78   85.333  0.39s clip   b60d2e57
 79   85.728  0.80s clip   96beebf8
 80   86.529  1.20s cast   oracle
 81   87.725  1.21s clip   dd6054fd
 82   88.932  0.79s clip   90f58860
 83   89.722  0.81s clip   c4d7380f
 84   90.535  1.20s clip   5c79cd36
 85   91.730  0.80s cast   props
 86   92.532  0.39s clip   b58f0372
 87   92.926  0.44s clip   b3794af0
 88   93.367  0.39s clip   933fd809
 89   93.762  0.37s clip   edfe5b00
 90   94.134  0.41s clip   53451974
 91   94.540  0.38s clip   fa83d4fa
 92   94.923  0.41s clip   d850addd
 93   95.330  0.45s clip   e19c52da
 94   95.782  0.34s clip   cabde826
 95   96.119  0.81s clip   933fd809
 96   96.932  1.60s relay  1700deec
 97   98.534  0.82s clip   4cfa0101
 98   99.358  1.17s cast   oracle
 99  100.531  0.80s clip   c2a64396
100  101.332  0.41s clip   2afc78a1
101  101.738  2.21s cast   shadow2
102  103.944  0.66s clip   47af3fa7
103  104.606  1.13s type   WE'RE WINNING
104  105.732  1.79s cast   oracle
105  107.520  0.93s clip   86990282
106  108.449  1.29s clip   72581186
107  109.738  1.62s clip   799360eb
108  111.363  0.77s clip   2afc78a1
109  112.129  0.63s clip   32d6cbbc
110  112.756  0.42s clip   88592cd3
111  113.180  0.84s clip   8654fdf2
112  114.020  1.30s cast   desk
113  115.322  1.21s cast   frog
114  116.529  1.21s clip   4c951b23
115  117.737  0.79s clip   db558592
116  118.526  1.21s cast   lid
117  119.734  0.80s clip   e5836bb8
118  120.535  1.20s clip   1dccd3c3
119  121.731  0.80s clip   95873538
120  122.532  0.80s clip   8287cff3
121  123.333  0.80s cast   burner
122  124.134  1.60s relay  6f4290de
123  125.736  1.20s relay  0dcb05f1
124  126.932  1.60s relay  7eab61be
125  128.530  1.67s cast   chair
126  130.200  2.10s cast   sink
127  132.300  1.60s clip   8cae8044
128  133.900  1.45s cast   props
129  135.349  1.98s cast   oracle
130  137.330  2.09s cast   frog
131  139.420  1.20s clip   7912fddc
132  140.620  1.10s clip   4cfa0101
133  141.720  1.13s clip   f679a020
134  142.849  2.00s cast   desk
```
