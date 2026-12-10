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
