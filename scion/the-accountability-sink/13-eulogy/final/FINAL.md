# 13 · Eulogy For Warren Buffett: FINAL

* **File:** `out/final.mp4`. 1280x720, 24 fps, H.264 crf 23, 107.54 s video against the **whole master** (`.masters/13.ogg`, 0 to 107.555 s, unaltered, AAC 192k). Size about 67.5 MB.
* **Code:** `final.py`. Run `python3 final.py` (about 6 min on 3 processes; segments are cached in `out/seg/`, so an edit re-renders only the shots it changes). `--probe 12.3,40` writes stills, `--strip` writes the strips, `--ledger` writes the ledger only.
* **Other outputs:** `out/onsets.json` (measured onsets), `out/edl.json` (edit list), `out/cutlist.md`, `source-ledger.json`, `final-strip.jpg` (0-53 s) and `final-strip-2.jpg` (54-107 s), both at 1 fps.
* **Medium and palette (brief table, 13):** natural colour, with no grade tricks. Every archival shot keeps its own colour: Kodachrome stays Kodachrome and B&W stays B&W. The only treatments are:
  * a 16:9 reframe and a slow push;
  * on sub-HD sources, a light unsharp, luma grain scaled to the upscale factor, and 0.35 px gate weave, to hide the 4x blow-up.
* **The Oracle** appears only as drawn silhouette or shadow from `cast/cast.py` (imported, never copied) laid over real archive, plus archival stand-ins seen from behind and traces. He is never photoreal, never shows his real face, and has no words in his mouth.

## Acts (a turn every 23-25 s; the second half is denser and darker)

| act | time | what turns | average shot |
|---|---|---|---|
| **I · IN YOUR SLEEP** | 0.00-36.60 | Night. "You made money in your sleep": a lit tower, then the 1957 cartoon investor asleep on his sofa. "Masterpiece": a tilt up into a Beaux-Arts rotunda. **The Oracle from behind at a sunset window** (drawn back silhouette over the archival window: glasses arms, wisps). The money works all night (ticker, mint coin cascade, counting machine, climbing digits, banknote bricks riding into the vault) against the night shift (foundry, typist silhouette, factory floor, switchboard, clerks, steel sparks). **The frog** at eye level, then the water starts to stir. "Your workers made money... losing sleep" runs over the time clock, the shift gate and the hangar exit. Through the quiet break (32.9-36.6 s) **his shadow grows over the typing pool, the rows of workers and the line**, and the lenses flare white on the downbeat. | ~1.4 s |
| **II · MASTERPIECE** | 36.60-59.79 | The turn is scale and palette: a white flash into daylight Kodachrome, the empire's inventory. The brands are BNSF streamliners, See's chocolate, DQ, a burger, Coca-Cola, Heinz tomatoes, Borsheims, and Benjamin Moore paint. The money shots are gold ingots, bullion, uncut hundreds and a hand in gold coins. Women pack chocolates and sort tomatoes, and a section gang works the track. **Each refrain onset returns to the pot, hotter**: bubbling pot (38.17), the burner knob turned up (44.07), rolling boil (49.97), kettle boiling over (55.87). A stand-in walks into the bank. On the song's strongest hit (56.84) the vault door swings and a suited man walks in, back to camera. | ~0.9 s |
| **III · WHICH ONE OF YOU** | 59.79-84.87 | The turn is POV and the reveal. The line of record is set word by word, as sung, over an empty crematorium hall and an empty carved chair. Then the inquest: the rich at rest alternate with the workers' no-rest, every 2 beats (private table / miners, candlelit table / women at long tables, parlour chair / the line, staircase / the little house...). **Every refrain hit is the Oracle, escalating**: the man at the leaded window from behind (68.64), then his **looming silhouette from below, lenses gold**, over the 1949 board room (74.54), then **his shadow over the street of little houses** (80.43). | ~0.8 s |
| **IV · THE BOIL** | 84.87-101.46 | The midpoint escalation peaks here. Mostly one-beat cutting: boiling surface, bank-run queue, flood streets, pennies dumped, bills shovelled, outflow pipe, sea of hats, gold tumbling, spillway, CLOSED, vault hatch, wrecked town, drain swirl, smokestacks, fire hose. **He looms three times, larger each time**: lenses flaring white over the pan of flames (86.33), ticker lenses over the boiling cauldron (92.23), and the largest at 98.14, where the lenses white the frame out over molten silver. Then the closed mill, the motionless frog that never noticed, and the clean sink drain. | ~0.5 s |
| **CODA · DAWN** | 101.46-107.555 | The master fades here (-32 dB), so stillness is allowed. The 1948 night-shift worker carries his crate home into the doorway (the reel's best image), then first light over a foggy field, then the empty red seat in low sun. The cut lands on the master's last sample. | ~2 s |

Holds: no shot exceeds 2.5 s except the coda's 2.58 s worker, which falls inside the fade.

## Cut timing (measured)
* Onsets come from librosa `onset_strength` / `onset_detect` on the HPSS percussive part (sr 22050, hop 256), saved in `out/onsets.json`. Every nominal cut is snapped to the nearest onset (strength ≥ 0.15) within 90 ms, otherwise to the nearest measured beat (`beatgrids.json`), and is then frame-quantised.
* The Oracle beats sit on the measured downbeat hit 0.975 s after each refrain onset: 62.74, 68.64, 74.54, 80.43, 86.33, 92.23, 98.14 s. The vault door sits on the strongest hit of the song (56.84 s, strength 0.97).
* Lyric typography (lyric of record only) is word-timed from the master's ASR: "Tell" 60.36 → "peace." 64.82, and it fades out by 65.9 s.

## Motifs and cast used
* **Frog / heating pot:** frog portrait (9.2 s), water stirring (11.1 s), the four refrain pots (38-56 s), the frog in an open palm (79.7 s), the bullfrog held in a hand (82.7 s), the boil and the flames (85-93 s), and the motionless frog (100 s).
* **Sink / water:** the drain swirl, drain abyss, outflow pipe, spillways, flood streets, rowboat, fire hose and clean basin drain (Act IV).
* **Workers:** foundry, factory, typists, switchboard, clerks, time clock, shift gate, hangar, chocolate packers, tomato sorters, section gang, miners, the line, the night-shift worker (coda).
* **Corporate / ads:** the 1957 *Working Dollars* cartoon, the drive-in DQ and burger ads, the Coca-Cola sign, the Chevrolet sales-convention chorus, the 1949 brokerage board room, and *Using the Bank*.
* **Brands:** BNSF/railroad, See's, Dairy Queen, McDonald's (burger), Coca-Cola, Heinz, Borsheims, Benjamin Moore.
* **The Oracle** (from `cast.py`: `oracle_back`, `oracle(..., low=1, lens='gold'|'white'|'ticker', flare)`, `cast_shadow`):
  * the back silhouette at the window;
  * the growing shadow with glinting lenses (Act I end, and over the little houses);
  * three looming underlit silhouettes with opaque lenses (gold, white, ticker) that flare on the hits;
  * archival stand-ins from behind: the man at the wheel, the man into the bank, the man into the vault, the man at the leaded window, top hats;
  * traces: the empty carved chair, the chair pushed back, the parlour-car chair, the empty seat in the sun.

## Money shots (archival, library)
`db558592` vault door · `8d13b8fc` mint coin cascade · `4ac66a9f` counting machine · `f221f77a` banknote bricks into the Fed vault · `8287cff3` ticker · `c7589243` gold ingots in a chest · `72f206a1` stamped bullion · `e5836bb8` uncut $100 sheets · `5b5fe38d` hand in gold coins · `f036a407` NYSE floor · `9af58e95` 1949 board room · `6f4290de` silver dollars · `b7c2d9ea` bullion cart · `1dccd3c3` safe wheel (HD) · `ed6c2a94` pennies dumped · `c20c3729` hundreds shovelled · `f22b6dc8` gold coins in the dark · `4c951b23` vault hatch (HD) · `91eea98b` molten silver · plus the mansion, yacht, island castle, limousine, candlelit banquet, dining car and private table.

## Hard-line check
Every used window was viewed on the 1 fps strips and on full frames around each turn. There is no racist caricature. The 1955 dining car (70.1 s) shows a real steward at work, not a caricature. The rejected alternative frog shot (`9bea6dfc`, whose frame read as an alligator) was replaced. There are no fake documents and no quotes; the only text is the lyric of record plus diegetic signage (DRINK Coca-Cola, CLOSED, FIRST NATIONAL BANK).

## Honest weak points
* Most sources are 320x240. The grain and unsharp hide the 4x upscale, but the streamliner in the desert (47 s) and the yacht (52 s) still read soft.
* The first shadow shot (29.6-31.8 s) is subtle: only the shadow's edge creeps in at the right. That is intended, but a viewer might miss it.
* The drawn silhouettes are flat black over real footage. That is deliberate (felt, not shown), but it is a second medium inside the natural-colour film.
* Rights for every clip are unverified; see `source-ledger.json`.

## Cut list (master s · clip · title · clip-file in-point · res · composite · note)
| # | master in-out | id | title | src in | res | fx | note |
|---|---|---|---|---|---|---|---|
| 0 | 0.000-1.125 | `07519298` | Small Steps...Giant Strides (1973) | 0.27 | 320x240 |  | lit office tower from below, night |
| 1 | 1.125-2.250 | `ba572c86` | Working Dollars (1957) | 0.60 | 640x480 |  | "...in your sleep": the investor snoozes (1957 cartoon) |
| 2 | 2.250-3.667 | `c8187763` | Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY (2007) | 24.03 | 320x240 |  | "masterpiece": tilt up into the Beaux-Arts rotunda |
| 3 | 3.667-5.542 | `b4153531` | [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 4) (Part I) (1939) | 1.07 | 320x240 | back | the Oracle from behind at the sunset window (drawn silhouette) |
| 4 | 5.542-6.250 | `8287cff3` | Communications Primer, A (None) | 2.17 | 320x240 |  | ticker tape spools through the night |
| 5 | 6.250-7.000 | `8d13b8fc` | The Money Story (2000) | 0.49 | 320x240 |  | coins pour at the mint |
| 6 | 7.000-8.458 | `4ac66a9f` | Inside the Fed (1994) | 0.67 | 320x240 |  | dollars riffle through the counter |
| 7 | 8.458-9.208 | `221ee09a` | Space Navigation (1967) | 1.02 | 320x240 |  | digits climb |
| 8 | 9.208-11.083 | `3f52e211` | Caribbean Islands in Peril (2005) | 0.42 | 320x240 |  | THE FROG, eye level, never notices |
| 9 | 11.083-12.125 | `7d284657` | Alchemist In Hollywood, The (Part I) (1940) | 6.22 | 320x240 |  | the water starts to stir |
| 10 | 12.125-14.042 | `e2da5e75` | Master Hands (None) | 1.15 | 1920x1080 |  | foundry at night (HD) |
| 11 | 14.042-14.750 | `e3d16032` | Basic Typing, Part I: Methods (Part I) (1944) | 2.39 | 320x240 |  | typist in silhouette |
| 12 | 14.750-16.667 | `0fa14077` | Master Hands (None) | 3.94 | 1920x1080 |  | factory floor (HD) |
| 13 | 16.667-18.083 | `2ef1396a` | Long Distance (1941) | 0.37 | 320x240 |  | operator at the towering jack field |
| 14 | 18.083-19.583 | `f221f77a` | Inside the Fed (1994) | 0.71 | 320x240 |  | bricks of banknotes ride into the vault |
| 15 | 19.583-20.292 | `6ee8ef44` | What Makes a Fine Watch Fine? (1947) | 0.37 | 320x240 |  | watchmaker's hands under the lamp |
| 16 | 20.292-21.750 | `f2894ed0` | Fire and Police Service (1947) | 1.23 | 320x240 |  | endless hall of clerks under lamps |
| 17 | 21.750-23.583 | `9c9deff7` | Steel Mill (1937) | 0.33 | 320x240 |  | steel-mill sparks |
| 18 | 23.583-24.333 | `27650769` | This is Coffee (1961) | 1.02 | 640x480 |  | the alarm clock |
| 19 | 24.333-25.667 | `54555588` | We Drivers (1935 edition) (1936) | 1.64 | 320x240 |  | a man at the wheel, from behind (stand-in) |
| 20 | 25.667-27.167 | `5a8ed43b` | Two Pay Days (Part I) (1927) | 0.47 | 320x240 |  | "Your workers..." punch the clock |
| 21 | 27.167-28.833 | `d2ed8576` | Look to Lockheed for Leadership (Part I) (1940) | 0.77 | 320x240 |  | "...made money": the shift pours through the gate |
| 22 | 28.833-29.542 | `c2a64396` | Letter From an Airline Pilot (Part I) (None) | 0.86 | 320x240 |  | "...losing sleep": out of the hangar |
| 23 | 29.542-31.792 | `d1a53bd9` | Telephone and Telegraph (1946) | 0.22 | 640x480 | shadow | his shadow falls over the typing pool |
| 24 | 31.792-34.250 | `88b6baf2` | From Trees to Tribunes (Part III) (1931) | 1.35 | 320x240 | shadow | ...over the rows of workers |
| 25 | 34.250-36.583 | `0dcb05f1` | Master Hands (Part IV) (1936) | 10.15 | 320x240 | shadow | ...over the line; the lenses flare on the downbeat |
| 26 | 36.583-37.667 | `f942c683` | This Is My Railroad (Part II) (1940) | 17.34 | 320x240 |  | streamliner through poppies |
| 27 | 37.667-38.167 | `0b2188da` | Great American Chocolate Factory, The (None) | 3.03 | 320x240 |  | See's: chocolate swirls in the vat |
| 28 | 38.167-39.125 | `0407058f` | This is Coffee (1961) | 34.02 | 640x480 |  | refrain 1: the glass pot bubbles |
| 29 | 39.125-39.875 | `c7589243` | Spanish Empire in the New World (1992) | 25.35 | 320x240 |  | gold ingots in a chest |
| 30 | 39.875-40.625 | `10c52146` | Verkade's fabrieken te Zaandam (1930) | 1.27 | 1440x1080 |  | women pack the chocolates (HD 1930) |
| 31 | 40.625-41.333 | `b60d2e57` | Drive-in Intermission 2 (None) | 10.20 | 320x240 |  | the Dairy Queen cone floats in space |
| 32 | 41.333-42.083 | `96beebf8` | Drive-in Intermission 9 (None) | 2.32 | 320x240 |  | the burger |
| 33 | 42.083-43.167 | `8fc42ff9` | Tornado (None) | 0.34 | 640x480 |  | DRINK Coca-Cola |
| 34 | 43.167-44.083 | `c1e75b14` | Small Steps...Giant Strides (1973) | 0.37 | 320x240 |  | women sort the tomatoes (Heinz) |
| 35 | 44.083-45.417 | `36819db7` | This is Coffee (1961) | 0.74 | 640x480 |  | refrain 2: the burner knob goes up |
| 36 | 45.417-46.083 | `45cc7bca` | [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 5) (Part I) (1939) | 0.79 | 320x240 |  | Borsheims: rings on velvet |
| 37 | 46.083-46.875 | `97e9dfbc` | This Is My Railroad (Part I) (1940) | 1.34 | 320x240 |  | the section gang on the track |
| 38 | 46.875-48.000 | `6f6a75a7` | This Is My Railroad (Part II) (1940) | 13.84 | 320x240 |  | streamliner across the desert (BNSF) |
| 39 | 48.000-49.083 | `45b6dc95` | Using the Bank (1947) | 2.19 | 320x240 |  | stand-in: a suited man walks into the bank |
| 40 | 49.083-49.958 | `f036a407` | Open and Operating (2007) | 19.62 | 320x240 |  | the trading floor |
| 41 | 49.958-50.917 | `ffa9938b` | Fundo in Chile (1949) | 1.59 | 320x240 |  | refrain 3: the cauldron at a rolling boil |
| 42 | 50.917-51.500 | `933fd809` | [Chevrolet Sales Convention Musical] (1954) | 9.10 | 320x240 |  | sales-convention chorus line kicks |
| 43 | 51.500-52.417 | `84f88bd8` | American Harvest (Part II) (1955) | 0.81 | 320x240 |  | paint vats (Benjamin Moore) |
| 44 | 52.417-53.125 | `325aa49a` | Story of Television (None) | 1.84 | 320x240 |  | motor yacht through the swell |
| 45 | 53.125-53.875 | `1e13e74d` | Invitation to a Nation (1946) | 0.81 | 320x240 |  | the white mansion |
| 46 | 53.875-54.250 | `72f206a1` | Belo Horizonte (1949) | 0.54 | 320x240 |  | stamped bullion |
| 47 | 54.250-54.958 | `e5836bb8` | The Money Story (2000) | 7.10 | 320x240 |  | uncut sheets of hundreds |
| 48 | 54.958-55.875 | `5b5fe38d` | The Money Story (2000) | 0.49 | 320x240 |  | a hand plunges into the gold |
| 49 | 55.875-56.833 | `2b7dc36c` | Kentucky Pioneers (1941) | 0.77 | 320x240 |  | refrain 4: the kettle boils over |
| 50 | 56.833-58.333 | `db558592` | Using the Bank (1947) | 3.92 | 320x240 |  | THE HIT: the vault door; a suited man walks in |
| 51 | 58.333-59.792 | `99084d6e` | American Look (Part III) (1958) | 4.42 | 320x240 |  | the limousine at night |
| 52 | 59.792-61.625 | `1f856017` | Het crematorium Westerveld (1925) | 0.39 | 1438x1080 |  | the empty crematorium hall (HD) |
| 53 | 61.625-62.750 | `408b1444` | Something New From Something Old (1958) | 0.88 | 320x240 |  | the empty carved chair, still warm |
| 54 | 62.750-63.500 | `8e9000a2` | Big Trains Rolling (1955) | 5.56 | 640x480 |  | rest: a private table by the train window |
| 55 | 63.500-64.208 | `0bbbb4cc` | Walk-Thru Roof Bolting Machine Trainer’s Guide (Part 5) (2004) | 1.24 | 320x240 |  | no rest: miners |
| 56 | 64.208-64.958 | `8ffeee5d` | Belmont Woman's Club Tour 2009 (2009) | 19.99 | 640x480 |  | rest: the candlelit table |
| 57 | 64.958-65.708 | `15241122` | Belmont Historical Society Presents Roger Hagopian (2019) | 1.19 | 640x480 |  | no rest: rows of women at long tables |
| 58 | 65.708-66.417 | `70ca4d78` | Along the Way (1968) | 0.31 | 320x240 |  | rest: the empty lounge chair in the parlour car |
| 59 | 66.417-67.167 | `0dcb05f1` | Master Hands (Part IV) (1936) | 17.32 | 320x240 |  | no rest: the line |
| 60 | 67.167-67.917 | `d0efafc1` | Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY (2007) | 28.70 | 320x240 |  | rest: the white marble staircase |
| 61 | 67.917-68.625 | `2f6a257f` | American Frontier (Part I) (1953) | 0.30 | 320x240 |  | no rest: a man goes into the little house |
| 62 | 68.625-70.125 | `139eb689` | Back-Room Boy (1942) | 0.12 | 320x240 |  | HIT: the man at the leaded window, from behind |
| 63 | 70.125-70.875 | `684c2166` | Big Trains Rolling (1955) | 1.44 | 640x480 |  | rest: the dining car |
| 64 | 70.875-71.583 | `109cf2d4` | Small Steps...Giant Strides (1973) | 0.69 | 320x240 |  | no rest: the tomato line |
| 65 | 71.583-72.333 | `7a4f7c1d` | Amateur Film - Little Journeys to Niagara (1931) | 8.61 | 320x240 |  | rest: the island castle |
| 66 | 72.333-73.083 | `16746242` | THE PHOTOGRAPHER (1948) | 0.54 | 640x480 |  | no rest: the tar-paper shack |
| 67 | 73.083-73.833 | `2343b254` | Onthulling van de Gijselaarsbank (1923) | 2.01 | 1440x1080 |  | rest: top hats from behind (HD 1923) |
| 68 | 73.833-74.542 | `6f805d1c` | Copper Mining and Smelting (None) | 0.43 | 320x240 |  | no rest: the miner in silhouette |
| 69 | 74.542-76.000 | `9af58e95` | What Is A Corporation? (1949) | 1.85 | 320x240 | loom | HIT: he looms over the board room, lenses gold |
| 70 | 76.000-76.792 | `799360eb` | An Evening at Bellmont: Belmont's 150th Anniversary Party 05/09/07 (2007) | 0.54 | 640x480 |  | rest: the rotunda, its tall clock |
| 71 | 76.792-77.500 | `f5f048cf` | Long Distance (1941) | 0.30 | 320x240 |  | no rest: the stamping clock |
| 72 | 77.500-78.208 | `6f4290de` | Golden Gate City (None) | 0.29 | 320x240 |  | rest: silver dollars |
| 73 | 78.208-78.958 | `6ac75835` | The Money Story (2000) | 0.63 | 320x240 |  | no rest: a penny in a palm |
| 74 | 78.958-79.750 | `b7c2d9ea` | Golden Gate City (None) | 0.53 | 320x240 |  | rest: the bullion cart |
| 75 | 79.750-80.417 | `812ea34b` | Pocosin Lakes National Wildlife Refuge (2005) | 0.41 | 320x240 |  | no rest: the frog in an open palm |
| 76 | 80.417-81.917 | `211e6206` | Place to Live, A (1948) | 1.18 | 320x240 | shadow | HIT: his shadow over the little houses |
| 77 | 81.917-82.667 | `1dccd3c3` | Dordrecht (1926) | 0.93 | 1440x1080 |  | rest: the safe wheel spins (HD) |
| 78 | 82.667-83.375 | `1454135c` | Spring Comes to a Pond (1952) | 1.03 | 320x240 |  | no rest: the bullfrog held in a hand |
| 79 | 83.375-84.125 | `b1c278e3` | Something New From Something Old (1958) | 0.58 | 320x240 |  | rest: the chair pushed back |
| 80 | 84.125-84.875 | `65cc3803` | The Money Story (2000) | 0.85 | 320x240 |  | no rest: the widow's coin |
| 81 | 84.875-85.625 | `6e3fa731` | Alchemist In Hollywood, The (Part II) (1940) | 3.65 | 320x240 |  |  |
| 82 | 85.625-86.333 | `a43e2358` | Money Connection (1997) | 0.29 | 320x240 |  |  |
| 83 | 86.333-87.792 | `35524093` | Safety: Harm Hides at Home (None) | 0.17 | 320x240 | loom | HIT: he looms over the flames |
| 84 | 87.792-88.208 | `4bc92290` | [Reno Flood] (1927) | 2.44 | 320x240 |  |  |
| 85 | 88.208-88.583 | `ed6c2a94` | Money Connection (1997) | 0.52 | 320x240 |  |  |
| 86 | 88.583-88.917 | `c3557b98` | Shock Troops of Disaster: The Story of the New England Hurricane (1938) | 0.40 | 320x240 |  |  |
| 87 | 88.917-89.292 | `c20c3729` | Inside the Fed (1994) | 0.67 | 320x240 |  |  |
| 88 | 89.292-90.042 | `7346d01a` | Bosque del Apache National Wildlife Refuge (2005) | 0.48 | 320x240 |  |  |
| 89 | 90.042-90.333 | `d7f40e3b` | Money Connection (1997) | 0.39 | 320x240 |  |  |
| 90 | 90.333-90.750 | `f22b6dc8` | Where the Bankers Bank (1989) | 1.15 | 320x240 |  |  |
| 91 | 90.750-91.542 | `85675fa1` | Schedadxw: (pronounced cha-da-duch) (1987) | 0.33 | 320x240 |  |  |
| 92 | 91.542-91.875 | `c3be0375` | Money Connection (1997) | 2.14 | 320x240 |  |  |
| 93 | 91.875-92.250 | `4c951b23` | Reineveld Delft Holland derde deel (1930) | 1.88 | 1438x1080 |  |  |
| 94 | 92.250-93.750 | `ffa9938b` | Fundo in Chile (1949) | 4.40 | 320x240 | loom | HIT: larger, ticker lenses, over the boil |
| 95 | 93.750-94.083 | `713208f9` | 1936 Pittsburgh Flood (Part II) (1936) | 1.16 | 320x240 |  |  |
| 96 | 94.083-94.417 | `97cda27d` | Henry Ford's Mirror of America (Part II) (1962) | 3.20 | 320x240 |  |  |
| 97 | 94.417-94.833 | `aebd6237` | Welding Operator, The (1942) | 1.62 | 320x240 |  |  |
| 98 | 94.833-95.208 | `67b8d055` | Small Steps...Giant Strides (1973) | 0.55 | 320x240 |  |  |
| 99 | 95.208-95.542 | `c0011d91` | Shock Troops of Disaster: The Story of the New England Hurricane (1938) | 1.15 | 320x240 |  |  |
| 100 | 95.542-95.917 | `2e1a9dfc` | Twenty-Four Hours of Progress (Part II) (1950) | 0.61 | 320x240 |  |  |
| 101 | 95.917-96.667 | `f79b2427` | Trees to Tribunes (1937) | 3.94 | 320x240 |  |  |
| 102 | 96.667-97.417 | `6058aaf6` | Along the Way (1968) | 0.42 | 320x240 |  | headlight through the bore |
| 103 | 97.417-97.750 | `aac9c303` | [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 3) (Part I) (1939) | 21.70 | 320x240 |  |  |
| 104 | 97.750-98.125 | `7b113361` | Care of the Skin (1949) | 0.71 | 640x480 |  |  |
| 105 | 98.125-99.250 | `91eea98b` | Golden Gate City (None) | 0.50 | 320x240 | loom | HIT: largest; the lenses white the frame out |
| 106 | 99.250-99.958 | `a11ba534` | Valley Town (1940) | 0.44 | 320x240 |  |  |
| 107 | 99.958-100.708 | `e7b5d9bf` | Yukon Flats National Wildlife Refuge (2005) | 0.61 | 320x240 |  | the frog, motionless: never notices |
| 108 | 100.708-101.458 | `d5b6b1dd` | Care of the Hair and Nails (1951) | 1.31 | 640x480 |  | ---- CODA  DAWN (the fade; stillness is the point) -------------------------------------------- |
| 109 | 101.458-104.042 | `48e57102` | What Is Business? (1948) | 9.00 | 320x240 |  | the night-shift worker carries his crate in |
| 110 | 104.042-105.875 | `f96fce81` | Low-Lying Fog (Wide Screen) (2007) | 1.55 | 426x240 |  | first light over the field |
| 111 | 105.875-107.555 | `4fe175d4` | Three to Get Ready: A Progress Report from BART (1967) | 0.08 | 640x480 |  | the empty seat in low sun |