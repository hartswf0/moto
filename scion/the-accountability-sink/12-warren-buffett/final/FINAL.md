# 12 — Warren Buffett — FINAL

`out/final.mp4` — 1280x720, 24 fps, H.264 crf 24 (yuv420p), 112.875 s video / 112.849 s audio. The master Opus stream is copied into the file bit for bit (`-c:a copy`). Size 93.9 MB.
Code: `final.py` (`python3 final.py --j 4` renders it, `--strip` makes the strips, `--frames t1,t2 --save x.jpg` makes check stills).
Medium/palette: black and white with flashes. It uses the film's own vocabulary: an empty revolving door, press flashes and a Scher-style slab type wall. No sepia.

## Acts (a turn every 12-37 s; the second half is denser and faster)
- **I. The structure (0.00-19.32).** A drawn empty revolving door turns in a lit lobby (near-silent intro). Then STRUCTURE / RESPONSIBILITY / UNACCOUNTABILITY / MACHINE type cuts against corporate, training-film and industry stock (typing pools, Fed counting, assembly lines). It ends on a sink ladder: skin-care basin, welding, SINK letters, the cast sink, then Boulder Dam spillway water.
- **II. The brand (19.32-31.30).** Berkshire-adjacent Americana: a Coca-Cola sign, burgers/malts, a newspaper reader, a driver from behind. On "Warren" and "Buffett", wheat-pasted Oracle poster walls appear under press flashes. Stand-ins (a banker from behind, a vault, desk silhouettes) alternate with the posters. At 29.7 the Oracle looms with blank white lenses.
- **III. The press vs the door (31.30-42.44), then the burner (42.44-55.28).** The midpoint turn. Press crowds and newsreel cameras cut against door passes, each holding different contents (cans, money bag, frog, papers, the Oracle's shadow and reflection). On "Buffett!" comes a flash-bulb burst and the door spins. Then WE HAVE TO KNOW WHERE'S / THE RESPONSIBILITY? slabs and a whiteout. The burner sequence follows: a real hand on a burner (This is Coffee), the cast knob turning up, the frog's heat ramping, fire, a lid stroke, workers' shadows walking past the Oracle's shadow, the sly gold Oracle, and the hand on the can.
- **IV. Extraction (55.28-92.42).** The intensity peak. Vault, MONEY letters, money montage (bullion, coins, molten silver, $100 sheets, cash conveyors, counting room, NYSE), 2-up splits and 2x2 grids, crowd, PEOPLE letters. Three escalating waves follow: (1) splits plus the ticker-lens Oracle on the track's strongest onset (70.97); (2) 3x3 grids, the shadow wall, sink/house/knob; (3) the fastest cuts, frog heat at 1.0, the boil, lens flares, triple splits. It closes with PROFIT letters and the sink draining.
- **V. The wall (92.42-112.85).** Lyric-of-record slab type builds a Scher wall over the door, line by line (WHERE DOES IT GO? ... WHO IS ACCOUNTABLE FOR IT? ... WHO'S RESPONSIBLE FOR THE UNACCOUNTABILITY MACHINE). It runs with beat flashes and archival inserts. The defining passage (104.4 s) gets a WHO'S punch-in. The wall closes to a whiteout at about 107.9 with a tremor/push. On the final pop (110.97) the Oracle becomes a glowing edge afterimage that fades to black.

## Motifs and cast (cast/cast.py imported, not copied)
Frog in the heating pot (heat ramps 0 to 1 across III and IV, boils in wave 3); the knob and hand turning up the burner; the lid; the sink and water (basin, cast sink, spillway, drain); workers (typing pools, assembly lines, cast worker silhouettes walking past the shadow wall); money shots; corporate/training/ad stock; Berkshire-adjacent brands (Coca-Cola sign, burgers/malts and drive-in, newspapers, banking); the revolving door (empty, then carrying contents). The Oracle appears only as PRESENCE: opaque glinting or ticker lenses, hard underlight, looming scale, shadow, reflection, poster walls and the edge afterimage. His real face never appears, nothing is photoreal, there are no fabricated quotes and no fake documents. All on-screen text is lyric-of-record typography.

## Money shots (archival, genuine)
db558592 bank vault door (Using the Bank 1947); b7c2d9ea bullion cart, 6f4290de silver dollars, 91eea98b molten silver (Golden Gate City); 72f206a1 bars (Belo Horizonte 1949); 8d13b8fc coin cascade, 5b5fe38d hand in gold coins, e5836bb8 $100 sheets (The Money Story 2000); f221f77a cash conveyor, 4ac66a9f and c20c3729 counting (Inside the Fed 1994); 43c87583 counting room, b2077a9a armoured truck (Where the Bankers Bank 1989); f036a407 NYSE floor (Open and Operating 2007); 9af58e95 brokerage (What Is A Corporation? 1949); 47af3fa7 silver ingots (Alaska's Silver Millions 1936); 86990282 gilded ceiling (Years of Grandeur 2007); 4c951b23 vault hatch HD (Reineveld Delft 1930); 72581186 palace staircase HD (1920); 799360eb rotunda; 8a16625d dining car (This Is My Railroad 1940); e9b6df36 restaurant (Berlin: Symphony of a Great City); a725e070, ed6c2a94 (Money Connection 1997), 1dccd3c3 (Dordrecht 1926). That is more than 20 in total; at least 12 show cash, coin or bullion directly.

## Content check
I sampled every used window at 0.5 s and looked at each sheet, including fills and grid cells. I found no racist caricature. The real Buffett never appears, and the human stand-ins are seen from behind or in silhouette. I did not use any blackface or minstrel material from the library.

## Holds
Shots longer than 2.5 s: the near-silent door prologue (0-3.2) and the wall (92.42-end). The wall is one continuous build that changes on every beat (new slab, flash or insert). It is never a static frame.

## Rebuild
`out/` was cleaned for the disk budget, so it holds only final.mp4 and small json: sel.json/extra.json (selected clips), onsets.json, edl.json. To re-run, download the clips back into `out/src/<id>.mp4`; the URLs are in `source-ledger.json` and `out/sel.json`. The reel press clips were copied from `../out/`. The source ledger lists every archival clip with its clip and parent in/out, resolution and where it is used. Rights are unverified.

## Cut list (top-level shots from out/edl.json; montage/grid sub-cuts are on measured onsets)
| # | in | out | act | kind | source |
|---|---|---|---|---|---|
| 1 | 0.00 | 3.20 | I | door | drawn (door/cast/type) |
| 2 | 3.20 | 4.84 | I | door | drawn (door/cast/type) |
| 3 | 4.84 | 5.46 | I | letters | 88b6baf2 From Trees to Tribunes (Part III) |
| 4 | 5.46 | 6.56 | I | arc | d1a53bd9 Telephone and Telegraph |
| 5 | 6.56 | 7.89 | I | arc | e3d16032 Basic Typing, Part I: Methods (Part I) |
| 6 | 7.89 | 8.44 | I | arc | 7c8cecb3 Sixth Chair, The |
| 7 | 8.44 | 9.34 | I | grid | drawn (door/cast/type) |
| 8 | 9.34 | 10.61 | I | arc | 4ac66a9f Inside the Fed |
| 9 | 10.61 | 11.33 | I | arc | 8287cff3 Communications Primer, A |
| 10 | 11.33 | 12.52 | I | arc | 98d1535d American Harvest (Part I) |
| 11 | 12.52 | 13.06 | I | arc | 061ce367 Automotive Service |
| 12 | 13.06 | 13.98 | I | arc | c20c3729 Inside the Fed |
| 13 | 13.98 | 14.98 | I | letters | edfe5b00 Auto-Lite on Parade |
| 14 | 14.98 | 15.72 | I | arc | 988e2d32 Looking Ahead Through Plexiglas A |
| 15 | 15.72 | 16.57 | I | arc | 7b113361 Care of the Skin |
| 16 | 16.57 | 17.30 | I | arc | aebd6237 Welding Operator, The |
| 17 | 17.30 | 18.10 | I | letters | aebd6237 Welding Operator, The |
| 18 | 18.10 | 18.68 | I | cast | sink drawn/cast |
| 19 | 18.68 | 19.02 | I | arc | f9d2bac5 Boulder Dam |
| 20 | 19.02 | 19.32 | I | arc | 7346d01a Bosque del Apache National Wildlife Refuge |
| 21 | 19.32 | 20.21 | II | arc | 8fc42ff9 Tornado |
| 22 | 20.21 | 20.64 | II | arc | b58f0372 Girls Beware |
| 23 | 20.64 | 21.36 | II | arc | b60d2e57 Drive-in Intermission 2 |
| 24 | 21.36 | 21.75 | II | arc | 95873538 Don't Talk to Strangers |
| 25 | 21.75 | 22.46 | II | arc | 54555588 We Drivers (1935 edition) |
| 26 | 22.46 | 22.80 | II | poster | watch drawn/cast |
| 27 | 22.80 | 23.87 | II | poster | watch drawn/cast |
| 28 | 23.87 | 24.82 | II | arc | 45b6dc95 Using the Bank |
| 29 | 24.82 | 25.61 | II | poster | ticker drawn/cast |
| 30 | 25.61 | 26.76 | II | arc | db558592 Using the Bank |
| 31 | 26.76 | 27.90 | II | poster | gold drawn/cast |
| 32 | 27.90 | 28.27 | II | arc | 139eb689 Back-Room Boy |
| 33 | 28.27 | 29.70 | II | cast | desk drawn/cast |
| 34 | 29.70 | 31.30 | II | oracle | drawn (door/cast/type) |
| 35 | 31.30 | 31.74 | III | arc | 35e162d4 Stemmen verkiezingen |
| 36 | 31.74 | 32.32 | III | door | drawn (door/cast/type) |
| 37 | 32.32 | 32.95 | III | arc | fd98e48d [Besler Corporation Promo Film: Steam-Driven Veh |
| 38 | 32.95 | 34.05 | III | door | drawn (door/cast/type) |
| 39 | 34.05 | 35.31 | III | arc | 7dde1f58 [Kay Stinson, Aviator] |
| 40 | 35.31 | 35.66 | III | door | drawn (door/cast/type) |
| 41 | 35.66 | 37.94 | III | door | drawn (door/cast/type) |
| 42 | 37.94 | 38.66 | III | door | drawn (door/cast/type) |
| 43 | 38.66 | 39.07 | III | door | drawn (door/cast/type) |
| 44 | 39.07 | 40.20 | III | arc | 35fecf1b Moonwalk One, ca. 1970 |
| 45 | 40.20 | 40.59 | III | door | drawn (door/cast/type) |
| 46 | 40.59 | 41.74 | III | door | drawn (door/cast/type) |
| 47 | 41.74 | 42.44 | III | arc | 35e162d4 Stemmen verkiezingen |
| 48 | 42.44 | 43.27 | III | arc | 36819db7 This is Coffee |
| 49 | 43.27 | 44.63 | III | cast | knob drawn/cast |
| 50 | 44.63 | 46.36 | III | cast | frog drawn/cast |
| 51 | 46.36 | 47.89 | III | arc | 704b05e2 Fire |
| 52 | 47.89 | 49.42 | III | cast | lid drawn/cast |
| 53 | 49.42 | 50.21 | III | cast | shadow drawn/cast |
| 54 | 50.21 | 50.98 | III | arc | 7d284657 Alchemist In Hollywood, The (Part I) |
| 55 | 50.98 | 52.51 | III | oracle | drawn (door/cast/type) |
| 56 | 52.51 | 54.04 | III | cast | burner drawn/cast |
| 57 | 54.04 | 55.28 | III | cast | can drawn/cast |
| 58 | 55.28 | 56.20 | IV | arc | db558592 Using the Bank |
| 59 | 56.20 | 57.34 | IV | letters | 8d13b8fc The Money Story |
| 60 | 57.34 | 57.90 | IV | arc | b7c2d9ea Golden Gate City |
| 61 | 57.90 | 58.66 | IV | arc | 72f206a1 Belo Horizonte |
| 62 | 58.66 | 59.23 | IV | arc | 6f4290de Golden Gate City |
| 63 | 59.23 | 60.20 | IV | arc | e5836bb8 The Money Story |
| 64 | 60.20 | 60.60 | IV | arc | 91eea98b Golden Gate City |
| 65 | 60.60 | 61.56 | IV | split | ['e9b6df36' drawn/cast;  'c20c3729'] drawn/cast |
| 66 | 61.56 | 62.52 | IV | split | ['6f4290de' drawn/cast;  '47af3fa7'] drawn/cast |
| 67 | 62.52 | 63.29 | IV | split | ['72581186' drawn/cast;  '9af58e95'] drawn/cast |
| 68 | 63.29 | 65.48 | IV | grid | drawn (door/cast/type) |
| 69 | 65.48 | 66.46 | IV | arc | 97cda27d Henry Ford's Mirror of America (Part II) |
| 70 | 66.46 | 67.66 | IV | letters | c2a64396 Letter From an Airline Pilot (Part I) |
| 71 | 67.66 | 68.49 | IV | split | ['ed6c2a94' drawn/cast;  '211e6206'] drawn/cast |
| 72 | 68.49 | 69.43 | IV | split | ['f036a407' drawn/cast;  'c2a64396'] drawn/cast |
| 73 | 69.43 | 70.42 | IV | split | ['db558592' drawn/cast;  '97cda27d'] drawn/cast |
| 74 | 70.42 | 70.97 | IV | split | ['8a16625d' drawn/cast;  'd2ed8576'] drawn/cast |
| 75 | 70.97 | 72.50 | IV | oracle | drawn (door/cast/type) |
| 76 | 72.50 | 73.27 | IV | split | ['97e9dfbc' drawn/cast;  'f221f77a'] drawn/cast |
| 77 | 73.27 | 74.04 | IV | cast | frog drawn/cast |
| 78 | 74.04 | 74.64 | IV | split | ['43c87583' drawn/cast;  '061ce367'] drawn/cast |
| 79 | 74.64 | 75.22 | IV | arc | 86990282 Years of Grandeur: Alexander Hamilton U.S. Custo |
| 80 | 75.22 | 75.59 | IV | split | ['e3d16032' drawn/cast;  '91eea98b'] drawn/cast |
| 81 | 75.59 | 77.12 | IV | grid | drawn (door/cast/type) |
| 82 | 77.12 | 78.66 | IV | cast | shadow drawn/cast |
| 83 | 78.66 | 80.58 | IV | grid | drawn (door/cast/type) |
| 84 | 80.58 | 81.75 | IV | cast | sink drawn/cast |
| 85 | 81.75 | 83.28 | IV | cast | knob drawn/cast |
| 86 | 83.28 | 83.66 | IV | cast | frog drawn/cast |
| 87 | 83.66 | 84.25 | IV | arc | 6e3fa731 Alchemist In Hollywood, The (Part II) |
| 88 | 84.25 | 84.81 | IV | oracle | drawn (door/cast/type) |
| 89 | 84.81 | 85.19 | IV | split | ['b7c2d9ea' drawn/cast;  '98d1535d' drawn/cast;  '8287cff3'] drawn/cast |
| 90 | 85.19 | 85.58 | IV | arc | 2f6a257f American Frontier (Part I) |
| 91 | 85.58 | 85.80 | IV | cast | frog drawn/cast |
| 92 | 85.80 | 86.36 | IV | arc | ffa9938b Fundo in Chile |
| 93 | 86.36 | 86.74 | IV | oracle | drawn (door/cast/type) |
| 94 | 86.74 | 87.13 | IV | split | ['72f206a1' drawn/cast;  'd1a53bd9' drawn/cast;  '4ac66a9f'] drawn/cast |
| 95 | 87.13 | 87.70 | IV | arc | 88b6baf2 From Trees to Tribunes (Part III) |
| 96 | 87.70 | 88.29 | IV | cast | frog drawn/cast |
| 97 | 88.29 | 88.64 | IV | arc | 5b5fe38d The Money Story |
| 98 | 88.64 | 89.05 | IV | oracle | drawn (door/cast/type) |
| 99 | 89.05 | 89.43 | IV | split | ['b2077a9a' drawn/cast;  '5a8ed43b' drawn/cast;  '799360eb'] drawn/cast |
| 100 | 89.43 | 89.81 | IV | arc | 10c52146 Verkade's fabrieken te Zaandam |
| 101 | 89.81 | 90.20 | IV | cast | frog drawn/cast |
| 102 | 90.20 | 90.82 | IV | arc | 7d284657 Alchemist In Hollywood, The (Part I) |
| 103 | 90.82 | 91.22 | IV | arc | f221f77a Inside the Fed |
| 104 | 91.22 | 91.78 | IV | letters | f221f77a Inside the Fed |
| 105 | 91.78 | 92.42 | IV | cast | sink drawn/cast |
| 106 | 92.42 | 112.85 | V | wall | drawn (door/cast/type) |

Slabs (lyric-of-record type): [5.46, 6.559637188208617, 'RESPONSIBILITY']; [13.06, 13.98, 'UNACCOUNTABILITY']; [37.94, 42.44, 'WE']; [39.28, 42.44, 'HAVE']; [39.48, 42.44, 'TO']; [39.64, 42.44, 'KNOW']; [39.98, 42.44, "WHERE'S"]; [41.44, 42.44, 'THE']; [41.54, 42.44, 'RESPONSIBILITY?']

## Repair (after the critic's watch, WATCH.json)
The file was re-rendered: `out/final.mp4` is 1280x720, 24 fps, H.264 crf 23, 114.3 MB. Video runs 112.875 s and the master Opus stream (112.849 s) is copied unaltered. The source clips were downloaded again from the ledger URLs for the render, then deleted under the disk budget. `final.py` stays re-runnable once `out/src/<id>.mp4` is restored. The tables above (acts, cut list) describe the first cut. The changes below supersede them, and the new cut list is at the end of this section.

**Must-fixes**
1. **Defining passage (104.44-108.08).** Each word now punches in full frame on its spoken onset: WHO'S 104.44, RESPONSIBLE 105.84, FOR THE 106.20, UNACCOUNTABILITY 106.76, MACHINE? 107.58. The punches alternate black-on-white and white-on-black, so every onset is a hard inversion, with one flash frame on the hit. Each word then docks into the wall. The passage is now the largest type on the wall: two tall rows across the top 44 % (WHO'S RESPONSIBLE / FOR THE UNACCOUNTABILITY MACHINE?), sized by letter count so nothing is condensed. A true whiteout fires at 107.89 (3 frames of full white, then a 0.22 s decay back to the closed wall). After it, hard inversions of the closed type hit the measured onsets 108.29, 108.67, 109.23, 110.19 and 110.78, at most one every 0.34 s (< 3 Hz). Two 4-5-frame inserts (a white-lens Oracle at 109.42, the HD palace staircase at 110.41) break the old 3 s hold. The final pop at 110.97 leads into the edge afterimage, as before.
2. **Midpoint (31.3-42.44) re-cut to escalate.** Press-pack and newsreel cuts now alternate 1:1 with door passes. The cuts are fd98e48d and 7dde1f58 newsreel cameras, 40bc6ea3 press camera, 35fecf1b crowd with binoculars, 182ffbfe a man from behind at a bank's doors (Berlin 1927), 10d69650, 52e4af85 flash guns and 35e162d4. No door shot runs longer than 0.85 s. Each pass carries one large object that fills the glass: the Cherry Coke can, the burger bag, the frog in its pot, the newspaper with his reflection, or his huge glasses shadow. "Mr. Buffett!" (35.66-37.94) is now a flash barrage of 0.34-0.5 s cuts: door spin, flash bulb (231a2461), flash guns, door with reflection, a flash burst (3786adfe), cameras, door with shadow, press camera. Each cut gets a flash.
3. **Act V images under the type.** The ground behind the wall changes on every strong measured onset (92.42-104.4). It cycles through door, HD palace staircase, the glasses-shadow wall with workers, the HD vault gate, the ticker-lens Oracle, the HD vault hatch, $100 sheets, door, the HD safe wheel and the shadow wall. It shows through the gaps until the wall closes. Press flashes fire on the measured onsets from 92.4 to 104.3. The six single-frame picks are now 5-6-frame inserts of money and Oracle images (ticker lenses, vault hatch, shadow wall, $100 sheets, gold lenses, coins) at 93.27, 95.75, 98.66, 100.21, 101.74 and 105.58.
4. **PROFIT on the lyric.** A PROFIT knockout lands at 67.66, the onset of record of "There's a lot of profit being extracted" in cues.json, over $100 sheets and alongside MONEY (55.3) and PEOPLE (65.5). The ASR places the sung words "profit being extracted" at 91.22, so the callback stays there. Both are now set inside the frame (no zoom-through) as bright footage in the letters on black, so P and T are whole.
5. **Sinister Oracle.** The shot at 29.7-30.4 is now from below: dutch angle (-9 to -12 degrees), off-centre right, ticker lenses, one brow raised, pushing in to the glasses. At 30.4-31.3 he is a gold-glint 3/4, tilted the other way, off-centre left, with his lenses flaring white on the beat. All poster walls now use the man, not the mask: sly / oracle / gold expressions with opaque ticker or gold lenses and a raised brow, and the posters are underlit from the street. The same dutch, off-centre staging is applied to the burner Oracle (51-52.5, hooded eyes, a smile that does not reach them) and to the ticker Oracle on the strongest onset (70.97).
6. **Muddy upscales replaced.** The comics page (95873538) is gone. In its place is the HD 1923 group of bankers seen from behind (2343b254). In 57.3-60.6 the soft bullion cart and coin hoppers are replaced at full frame by the 640 coin scatter (7a6ff37f), the HD vault gate and deposit boxes (64da8189) and the HD safe wheel (1dccd3c3); the soft clips appear only as small grid or split cells. The crowd/cars at 65.5 is replaced by the 640 clerical army (0519fdee). Single full-frame money and worker shots in waves 1 and 3 now draw only from the sharper plates (HD or 640).
7. **Smear at 91.5-92.0.** PROFIT no longer zooms through into a blown-out conveyor. The letters hold, then there is a hard cut to the draining sink at 91.78.
8. **Content checks.** I checked the full source frames. The drive-in sign (b58f0372 Girls Beware) carries a generic white smiling cartoon head beside "23c AH-HA!". It is not a racial caricature, but the crop is now tightened (z 1.45, bottom-anchored) so only BURGERS/MALTS/FRIES/CHICKEN/FISH-SHRIMP show and the head never enters frame. The comics page was removed (see 6). Every new clip was viewed at its used window: the empty crematorium hall, the bankers from behind, the vault gate, the safes, coins, clerks, flash bulb and burst, press cameras, and the man at the bank doors. None contains caricature.
9. **Prologue.** The door is cut to 2.35 s in the dark, with slow flash pops at 0.21 and 1.81. Then the HD empty hall of seats (1f856017) runs 2.35-3.17, and the door returns at 3.17-4.84 with flashes on 3.17/3.58/4.03 and his glasses-shadow thrown across it.

**Holds after repair:** the only shot over 2.5 s is the wall's 18.5 s mechanism, which now changes ground, flashes, inserts and type on every onset. Apart from it, the only shot over 2.0 s is the near-silent prologue door (0-2.35). The 2x2 grid at 63.3-65.5 switches cells on every onset. Flash pops are thinned globally to at most one per 0.33 s.

**Watched:** I made new 1 fps strips (final-strip.jpg, final-strip-2.jpg), plus 4-6 fps sheets of 31-42.5, 89.5-94.5 and 102-112.85 from the rendered mp4, and full-size stills at every changed shot.

**Still weak:** most archival plates are still 320x240 under grain. The burger-bag pass in the door reads less well than the can, frog and paper. The 2.35 s opening door is still the plainest graphic in the film. Rights are unverified.

### Cut list after repair (top-level shots, out/edl.json; montage/grid sub-cuts on measured onsets)
| # | in | out | act | kind | source |
|---|---|---|---|---|---|
| 1 | 0.00 | 2.35 | I | door |  |
| 2 | 2.35 | 3.17 | I | arc | 1f856017 |
| 3 | 3.17 | 4.84 | I | door |  |
| 4 | 4.84 | 5.46 | I | letters | 88b6baf2 |
| 5 | 5.46 | 6.56 | I | arc | d1a53bd9 |
| 6 | 6.56 | 7.89 | I | arc | e3d16032 |
| 7 | 7.89 | 8.44 | I | arc | 7c8cecb3 |
| 8 | 8.44 | 9.34 | I | grid |  |
| 9 | 9.34 | 10.61 | I | arc | 4ac66a9f |
| 10 | 10.61 | 11.33 | I | arc | 8287cff3 |
| 11 | 11.33 | 12.52 | I | arc | 98d1535d |
| 12 | 12.52 | 13.06 | I | arc | 061ce367 |
| 13 | 13.06 | 13.98 | I | arc | c20c3729 |
| 14 | 13.98 | 14.98 | I | letters | edfe5b00 |
| 15 | 14.98 | 15.72 | I | arc | 988e2d32 |
| 16 | 15.72 | 16.57 | I | arc | 7b113361 |
| 17 | 16.57 | 17.30 | I | arc | aebd6237 |
| 18 | 17.30 | 18.10 | I | letters | aebd6237 |
| 19 | 18.10 | 18.68 | I | cast | sink |
| 20 | 18.68 | 19.02 | I | arc | f9d2bac5 |
| 21 | 19.02 | 19.32 | I | arc | 7346d01a |
| 22 | 19.32 | 20.21 | II | arc | 8fc42ff9 |
| 23 | 20.21 | 20.64 | II | arc | b58f0372 |
| 24 | 20.64 | 21.36 | II | arc | b60d2e57 |
| 25 | 21.36 | 21.75 | II | arc | 2343b254 |
| 26 | 21.75 | 22.46 | II | arc | 54555588 |
| 27 | 22.46 | 22.80 | II | poster | watch |
| 28 | 22.80 | 23.87 | II | poster | watch |
| 29 | 23.87 | 24.82 | II | arc | 45b6dc95 |
| 30 | 24.82 | 25.61 | II | poster | ticker |
| 31 | 25.61 | 26.76 | II | arc | db558592 |
| 32 | 26.76 | 27.90 | II | poster | gold |
| 33 | 27.90 | 28.27 | II | arc | 139eb689 |
| 34 | 28.27 | 29.70 | II | cast | desk |
| 35 | 29.70 | 30.41 | II | oracle |  |
| 36 | 30.41 | 31.30 | II | oracle |  |
| 37 | 31.30 | 31.74 | III | arc | fd98e48d |
| 38 | 31.74 | 32.32 | III | door |  |
| 39 | 32.32 | 32.95 | III | arc | 7dde1f58 |
| 40 | 32.95 | 33.48 | III | door |  |
| 41 | 33.48 | 34.05 | III | arc | 40bc6ea3 |
| 42 | 34.05 | 34.82 | III | door |  |
| 43 | 34.82 | 35.31 | III | arc | 35fecf1b |
| 44 | 35.31 | 35.66 | III | door |  |
| 45 | 35.66 | 35.99 | III | door |  |
| 46 | 35.99 | 36.35 | III | arc | 231a2461 |
| 47 | 36.35 | 36.77 | III | arc | 52e4af85 |
| 48 | 36.77 | 37.13 | III | door |  |
| 49 | 37.13 | 37.49 | III | arc | 3786adfe |
| 50 | 37.49 | 37.94 | III | arc | fd98e48d |
| 51 | 37.94 | 38.66 | III | door |  |
| 52 | 38.66 | 39.07 | III | arc | 35fecf1b |
| 53 | 39.07 | 39.73 | III | door |  |
| 54 | 39.73 | 40.20 | III | arc | 182ffbfe |
| 55 | 40.20 | 40.59 | III | door |  |
| 56 | 40.59 | 41.18 | III | arc | 10d69650 |
| 57 | 41.18 | 41.74 | III | door |  |
| 58 | 41.74 | 42.44 | III | arc | 52e4af85 |
| 59 | 42.44 | 43.27 | III | arc | 36819db7 |
| 60 | 43.27 | 44.63 | III | cast | knob |
| 61 | 44.63 | 46.36 | III | cast | frog |
| 62 | 46.36 | 47.89 | III | arc | 704b05e2 |
| 63 | 47.89 | 49.42 | III | cast | lid |
| 64 | 49.42 | 50.21 | III | cast | shadow |
| 65 | 50.21 | 50.98 | III | arc | 7d284657 |
| 66 | 50.98 | 52.51 | III | oracle |  |
| 67 | 52.51 | 54.04 | III | cast | burner |
| 68 | 54.04 | 55.28 | III | cast | can |
| 69 | 55.28 | 56.20 | IV | arc | db558592 |
| 70 | 56.20 | 57.34 | IV | letters | 8d13b8fc |
| 71 | 57.34 | 57.90 | IV | arc | 7a6ff37f |
| 72 | 57.90 | 58.66 | IV | arc | 72f206a1 |
| 73 | 58.66 | 59.23 | IV | arc | 64da8189 |
| 74 | 59.23 | 60.20 | IV | arc | e5836bb8 |
| 75 | 60.20 | 60.60 | IV | arc | 1dccd3c3 |
| 76 | 60.60 | 61.56 | IV | split | e9b6df36+c20c3729 |
| 77 | 61.56 | 62.52 | IV | split | 6f4290de+47af3fa7 |
| 78 | 62.52 | 63.29 | IV | split | 72581186+9af58e95 |
| 79 | 63.29 | 65.48 | IV | grid |  |
| 80 | 65.48 | 66.46 | IV | arc | 0519fdee |
| 81 | 66.46 | 67.66 | IV | letters | c2a64396 |
| 82 | 67.66 | 68.87 | IV | letters | e5836bb8 |
| 83 | 68.87 | 69.43 | IV | split | ed6c2a94+211e6206 |
| 84 | 69.43 | 70.42 | IV | split | f036a407+c2a64396 |
| 85 | 70.42 | 70.97 | IV | split | db558592+97cda27d |
| 86 | 70.97 | 72.50 | IV | oracle |  |
| 87 | 72.50 | 73.27 | IV | split | d2ed8576+8a16625d |
| 88 | 73.27 | 74.04 | IV | cast | frog |
| 89 | 74.04 | 74.64 | IV | split | f221f77a+97e9dfbc |
| 90 | 74.64 | 75.22 | IV | arc | 4c951b23 |
| 91 | 75.22 | 75.59 | IV | split | 061ce367+43c87583 |
| 92 | 75.59 | 77.12 | IV | grid |  |
| 93 | 77.12 | 78.66 | IV | cast | shadow |
| 94 | 78.66 | 80.58 | IV | grid |  |
| 95 | 80.58 | 81.75 | IV | cast | sink |
| 96 | 81.75 | 83.28 | IV | cast | knob |
| 97 | 83.28 | 83.66 | IV | cast | frog |
| 98 | 83.66 | 84.25 | IV | arc | 6e3fa731 |
| 99 | 84.25 | 84.81 | IV | oracle |  |
| 100 | 84.81 | 85.19 | IV | split | 86990282+e3d16032+91eea98b |
| 101 | 85.19 | 85.58 | IV | arc | 061ce367 |
| 102 | 85.58 | 85.80 | IV | cast | frog |
| 103 | 85.80 | 86.36 | IV | arc | ffa9938b |
| 104 | 86.36 | 86.74 | IV | oracle |  |
| 105 | 86.74 | 87.13 | IV | split | b7c2d9ea+98d1535d+8287cff3 |
| 106 | 87.13 | 87.70 | IV | arc | 0519fdee |
| 107 | 87.70 | 88.29 | IV | cast | frog |
| 108 | 88.29 | 88.64 | IV | arc | 5b5fe38d |
| 109 | 88.64 | 89.05 | IV | oracle |  |
| 110 | 89.05 | 89.43 | IV | split | 72f206a1+2f6a257f+4ac66a9f |
| 111 | 89.43 | 89.81 | IV | arc | 10c52146 |
| 112 | 89.81 | 90.20 | IV | cast | frog |
| 113 | 90.20 | 90.82 | IV | arc | 7d284657 |
| 114 | 90.82 | 91.22 | IV | arc | f221f77a |
| 115 | 91.22 | 91.78 | IV | letters | f221f77a |
| 116 | 91.78 | 92.42 | IV | cast | sink |
| 117 | 92.42 | 112.85 | V | wall |  |
