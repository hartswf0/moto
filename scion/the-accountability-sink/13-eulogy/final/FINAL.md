# 13 · Eulogy For Warren Buffett: FINAL

* **File:** `out/final.mp4`. 1280x720, 24 fps, H.264 crf 23, 107.555 s against the **whole master** (`.masters/13.ogg`, 0 to 107.555 s, unaltered, AAC 192k). About 66 MB. 126 shots.
* **Code:** `final.py` (re-runnable). `python3 final.py` measures onsets, builds the EDL, renders cached segments to `out/seg/`, muxes, and writes the strips. `--probe 12.3,40` writes stills, `--strip` writes strips only, and `--ledger` writes the ledger only.
* **Other outputs:** `out/onsets.json`, `out/edl.json`, `source-ledger.json`, `final-strip.jpg` (0-53 s) and `final-strip-2.jpg` (54-107 s) at 1 fps, and `WATCH.json` (the independent critic's verdict on the previous cut).
* **Medium and palette (brief table, 13):** natural colour, with no grade tricks. Every archival shot keeps its own colour. The only treatments are:
  * a 16:9 reframe and slow push, plus an automatic crop of the baked-in 4:3 bars on the HD scans;
  * on sub-HD sources, a light unsharp, luma grain scaled to the upscale factor, and 0.35 px gate weave.
* **The Oracle** is drawn from `cast/cast.py` (imported via `sys.path`, never copied) and is always seen in silhouette or as shadow against real archive light. His opaque lenses are the only highlight. Archival stand-ins appear from behind, and traces (empty chairs, the can) carry the rest. He is never photoreal, his real face never appears, and he has no words.

## Acts

| act | time | what turns | average shot |
|---|---|---|---|
| **I · IN YOUR SLEEP** | 0.00-36.60 | Night. A lit tower, the 1957 cartoon investor asleep ("in your sleep"), a tilt up into the rotunda ("masterpiece"). **He is seen from behind at the sunset window**: the white fringe catches the light at its edge, glasses arms run over the ears, the head is tilted, and a can is in his hand. The night money keeps cutting against the night shift **for the whole act**: ticker, mint coins, counting machine, digits, silver ingot racks, mint furnace, robot forklift in the cash vault, a heap of silver coins, banknote bricks, Fed coin sacks, molten silver, the silver certificate. Against them: foundry, typist, factory, switchboard, watchmaker, clerks, sparks, time clock, shift gate. The frog appears and the water stirs. From 29.55 s **his shadow grows in one continuous move under nine worker plates cut every two beats** (typing pool, clerical army, table rows, 1928 office, switchboard, sorting room, clerks, 1968 pool, the line). The lenses flare white on the downbeat. No shot is longer than 1.5 s. | 0.94 s |
| **II · MASTERPIECE** | 36.60-59.79 | A white flash into daylight Kodachrome and the empire's inventory: BNSF/SP streamliners, See's, DQ, burger, Coca-Cola, Heinz, Borsheims, Benjamin Moore. Money shots (gold, bullion, uncut hundreds, quotation board) are cut against packers, sorters and the section gang. **Each refrain onset returns to the pot, hotter.** At refrain 2 (44.07 s) **a hand turns the burner up while HIS shadow lies across the stove and the lenses glint on the turn**. Then the rolling boil and the kettle boiling over. The vault door swings on the strongest hit (56.84 s). | 0.89 s |
| **III · WHICH ONE OF YOU** | 59.79-84.87 | The line of record becomes an **inscription**: centred, tracked bold serif capitals word-timed to the voice, over a dark band, beginning on the empty crematorium hall and the empty carved chair. Then the two-beat inquest of rest against no-rest. **Each refrain hit is him, staged differently**: from behind at the frosted window with the broadsheet open (68.64); **tiny and far away** behind the counter of the 1949 board room, only the gold lenses glinting, then a **cut to his lenses alone filling the frame, the room reflected gold in them** (74.54 / 75.28); his vast shadow over the street of little houses (80.43). | 0.84 s |
| **IV · THE BOIL** | 84.87-101.46 | The midpoint escalation: mostly one-beat cutting of boil, floods, drains, bank runs, the water street (HD), the safes wheeled out (HD) and money pouring. **He looms three ways, larger each time**: **in profile leaning in over the flames**, his lens white with the fire (86.33); **from far below, keystoned, towering**, with ticker lenses over the cauldron (92.23); and the largest, **the white lenses alone push in and white the frame out** (98.14). Then the closed mill, the motionless frog and the basin drain. | 0.59 s |
| **CODA · DAWN** | 101.46-107.555 | Inside the master's fade, the night-shift worker carries his crate home (2.46 s), then first light over the fog, then **the empty red seat in low sun with his cherry can left standing on it** (a new trace). "REST IN PEACE." returns once, word-timed to the last refrain. The cut lands on the master's last sample. | 2.0 s |

The longest holds are 2.46 s (the coda worker, inside the fade) and 2.06 s (the coda seat). Nothing exceeds 1.5 s before 36.6 s, and outside the coda the longest shot is the 1.83 s crematorium hall under the inscription.

## Cut timing (measured)
* Onsets: librosa onset strength and detection on the HPSS percussive part, saved in `out/onsets.json`. Each nominal cut snaps to the nearest onset (strength ≥ 0.15) within 90 ms, otherwise to the nearest beat (`beatgrids.json`), and is then frame-quantised.
* The Oracle hits sit on the measured downbeat 0.975 s after each refrain onset (68.64, 74.54, 80.43, 86.33, 92.23, 98.14). The burner turn sits on refrain onset 2 (44.07). The vault door sits on the strongest hit (56.84).
* The inscription is word-timed from the master's ASR ("Tell" at 60.36 s through "peace." at 64.82 s) and fades out by 65.9 s. The reprise uses the last refrain's ASR words (105.36-106.66 s).

## Motifs and cast used
* **Frog / heating pot:** frog portrait, the stirring water, the four refrain pots (bubbling, burner turned up under his shadow, rolling boil, boil-over), the frog in an open palm, the bullfrog in a hand, flames, the motionless frog.
* **Sink / water:** drain swirl, drain abyss, outflow pipe, spillways, flood streets, the Zaandam water street, rowboat, fire hose, basin drain.
* **Workers:** foundry, factory, typists, switchboard, clerks, typing pools, sorting rooms, time clock, shift gate, hangar, chocolate packers, tomato sorters, section gang, the machine worker, the miner, the line, the night-shift worker.
* **Corporate / ads / training:** *Working Dollars* (1957), DQ and burger ads, the Coca-Cola sign, the Chevrolet sales chorus, the 1949 board room, *Using the Bank*, the quotation board.
* **Berkshire brands:** BNSF/railroad, See's, Dairy Queen, McDonald's (burger), Coca-Cola, Heinz, Borsheims, Benjamin Moore.
* **The Oracle (cast.py):**
  * `oracle_desk` figure without its window and desk: a back view with the head tilted and the fringe backlit, in the coke pose at 3.69 s and the paper pose at 68.64 s;
  * `cast_shadow` + `oracle(flare)`: the growing shadow in Act I, his shadow over the burner, his shadow over the little houses;
  * `oracle(lens='gold')`: tiny behind the counter, then the lenses ECU;
  * `oracle_profile`: lean-in, lens white;
  * `oracle(low=1, lens='ticker')`: keystoned low angle;
  * `oracle('flare', lens='white')`: whiteout;
  * `cherry_can` (cut paper): the trace on the seat.
  * Archival stand-ins from behind: the driver, the man into the bank, the man into the vault, the top hats.
  * Traces: the empty carved chair, the chair pushed back, the red velvet chairs, the empty seat with the can.
* **Text:** the lyric of record only (one inscription plus one reprise of "rest in peace."), and diegetic signage.

## Money shots (archival, library)
`db558592` vault door · `8d13b8fc` mint coin cascade · `4ac66a9f` counting machine · `f221f77a` banknote bricks into the Fed vault · `8287cff3` ticker · `47af3fa7` silver ingot racks · `b3f98e03` mint furnace · `220f3bfb` Fed cash-vault forklift · `623e9711` heap of silver coins · `d480d9ba` Fed coin sacks · `91eea98b` molten silver · `b8bd8d63` silver certificate · `c7589243` gold ingots · `72f206a1` stamped bullion · `e5836bb8` uncut $100 sheets · `5b5fe38d` hand in gold · `165014b7` quotation board · `9af58e95` 1949 board room · `6f4290de` silver dollars · `b7c2d9ea` bullion cart · `1dccd3c3` safe wheel (HD) · `ed6c2a94` pennies dumped · `c20c3729` hundreds shovelled · `f22b6dc8` gold coins · `4c951b23` vault hatch (HD) · `64da8189` vault gate and deposit boxes (HD) · `50c3bced` safes wheeled out (HD). The film also shows the mansion, island castle, limousine, banquet, dining car and the 1919 champagne table.

## Hard-line check
Every new clip was checked at four points across its used window (contact sheets), and every shot was checked on the 1 fps strips. There is no racist caricature anywhere, including fills and the plates under the Oracle. The 1955 dining car (70.1 s) shows a real steward at work. Per the critic's recommendation it stays, and the next cut is the tomato line, which keeps the read on him as labour. There are no fake documents and no quotes. The drawn newspaper is grey bars, and the drawn can carries cherries only, with no brand text.

## Honest weak points
* Most sources are still 320x240, blown up under grain. The upgrades target the worst offenders (HD plates at 52.4, 63.5, 90.0, 94.1 and 98.1).
* The drawn silhouettes are a second medium over natural-colour archive. This is deliberate under the sinister note.
* Rights for every clip are unverified (`source-ledger.json`).

## Cut list (master s · clip · title · clip-file in-point · res · fx · note)
| # | master in-out | id | title | src in | res | fx | note |
|---|---|---|---|---|---|---|---|
| 0 | 0.000-1.125 | `07519298` | Small Steps...Giant Strides (1973) | 0.27 | 320x240 |  | lit office tower from below, night |
| 1 | 1.125-2.250 | `ba572c86` | Working Dollars (1957) | 0.60 | 640x480 |  | "...in your sleep": the investor snoozes (1957 cartoon) |
| 2 | 2.250-3.667 | `c8187763` | Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY (2007) | 24.03 | 320x240 |  | "masterpiece": tilt up into the Beaux-Arts rotunda |
| 3 | 3.667-5.167 | `b4153531` | [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 4) (Part I) (1939) | 1.12 | 320x240 | back | HIM from behind at the window, can at his temple |
| 4 | 5.167-6.250 | `8287cff3` | Communications Primer, A (None) | 2.11 | 320x240 |  | ticker tape spools through the night |
| 5 | 6.250-7.000 | `8d13b8fc` | The Money Story (2000) | 0.49 | 320x240 |  | coins pour at the mint |
| 6 | 7.000-8.458 | `4ac66a9f` | Inside the Fed (1994) | 0.67 | 320x240 |  | dollars riffle through the counter |
| 7 | 8.458-9.208 | `221ee09a` | Space Navigation (1967) | 1.02 | 320x240 |  | digits climb |
| 8 | 9.208-10.375 | `3f52e211` | Caribbean Islands in Peril (2005) | 0.53 | 320x240 |  | THE FROG, eye level, never notices |
| 9 | 10.375-11.417 | `7d284657` | Alchemist In Hollywood, The (Part I) (1940) | 6.22 | 320x240 |  | the water starts to stir |
| 10 | 11.417-12.125 | `47af3fa7` | Alaska's Silver Millions (Part II) (1936) | 20.29 | 320x240 |  | night money: racks of silver ingots |
| 11 | 12.125-13.292 | `e2da5e75` | Master Hands (None) | 1.26 | 1920x1080 | autocrop | foundry at night (HD, autocropped to full frame) |
| 12 | 13.292-14.042 | `b3f98e03` | The Money Story (2000) | 20.01 | 320x240 |  | night money: the mint furnace glows |
| 13 | 14.042-14.750 | `e3d16032` | Basic Typing, Part I: Methods (Part I) (1944) | 2.39 | 320x240 |  | typist in silhouette |
| 14 | 14.750-15.875 | `0fa14077` | Master Hands (None) | 4.06 | 1920x1080 | autocrop | factory floor (HD, autocropped) |
| 15 | 15.875-16.667 | `220f3bfb` | Money Connection (1997) | 2.65 | 320x240 |  | night money: the robot forklift in the cash vault |
| 16 | 16.667-17.375 | `2ef1396a` | Long Distance (1941) | 0.48 | 320x240 |  | operator at the towering jack field |
| 17 | 17.375-18.083 | `623e9711` | Golden Gate City (None) | 0.34 | 320x240 |  | night money: a mountain of silver coins |
| 18 | 18.083-19.583 | `f221f77a` | Inside the Fed (1994) | 0.71 | 320x240 |  | bricks of banknotes ride into the vault |
| 19 | 19.583-20.292 | `6ee8ef44` | What Makes a Fine Watch Fine? (1947) | 0.37 | 320x240 |  | watchmaker's hands under the lamp |
| 20 | 20.292-21.042 | `f2894ed0` | Fire and Police Service (1947) | 1.34 | 320x240 |  | endless hall of clerks under lamps |
| 21 | 21.042-21.750 | `d480d9ba` | The Fed Today (2001) | 9.95 | 320x240 |  | night money: coin sacks stacked in the Fed vault |
| 22 | 21.750-22.917 | `9c9deff7` | Steel Mill (1937) | 0.42 | 320x240 |  | steel-mill sparks |
| 23 | 22.917-23.583 | `91eea98b` | Golden Gate City (None) | 1.13 | 320x240 |  | night money: molten silver pours |
| 24 | 23.583-24.333 | `27650769` | This is Coffee (1961) | 1.02 | 640x480 |  | the alarm clock |
| 25 | 24.333-25.667 | `54555588` | We Drivers (1935 edition) (1936) | 1.64 | 320x240 |  | a man at the wheel, from behind (stand-in) |
| 26 | 25.667-27.167 | `5a8ed43b` | Two Pay Days (Part I) (1927) | 0.47 | 320x240 |  | "Your workers..." punch the clock |
| 27 | 27.167-28.083 | `d2ed8576` | Look to Lockheed for Leadership (Part I) (1940) | 0.88 | 320x240 |  | "...made money": the shift pours through the gate |
| 28 | 28.083-28.833 | `b8bd8d63` | The Money Story (2000) | 0.81 | 320x240 |  | ...money: hands fan the silver certificate |
| 29 | 28.833-29.542 | `c2a64396` | Letter From an Airline Pilot (Part I) (None) | 0.86 | 320x240 |  | "...losing sleep": out of the hangar |
| 30 | 29.542-30.292 | `d1a53bd9` | Telephone and Telegraph (1946) | 0.45 | 640x480 | shadowT | the typing pool |
| 31 | 30.292-31.083 | `0519fdee` | Belmont Historical Society Presents Roger Hagopian (2019) | 1.33 | 640x480 | shadowT | the clerical army |
| 32 | 31.083-31.792 | `88b6baf2` | From Trees to Tribunes (Part III) (1931) | 1.61 | 320x240 | shadowT | rows of workers bent over tables |
| 33 | 31.792-32.542 | `054c001e` | Success in Business (1928) | 1.82 | 320x240 | shadowT | 1928 office floor |
| 34 | 32.542-33.208 | `d66861a4` | Speeding Speech (1950) | 2.87 | 320x240 | shadowT | switchboard operators from behind |
| 35 | 33.208-34.000 | `362dafa4` | Belmont Historical Society Presents Roger Hagopian (2019) | 0.75 | 640x480 | shadowT | the sorting room |
| 36 | 34.000-34.750 | `f2894ed0` | Fire and Police Service (1947) | 7.59 | 320x240 | shadowT | the clerks under lamps |
| 37 | 34.750-35.500 | `db6d0716` | TROUBLESHOOTING ELECTRIC CIRCUITS (1968) | 24.80 | 720x480 | shadowT | the 1968 office pool |
| 38 | 35.500-36.583 | `0dcb05f1` | Master Hands (Part IV) (1936) | 10.34 | 320x240 | shadowT | the line; the lenses flare |
| 39 | 36.583-37.667 | `f942c683` | This Is My Railroad (Part II) (1940) | 17.34 | 320x240 |  | streamliner through poppies |
| 40 | 37.667-38.167 | `0b2188da` | Great American Chocolate Factory, The (None) | 3.03 | 320x240 |  | See's: chocolate swirls in the vat |
| 41 | 38.167-39.125 | `0407058f` | This is Coffee (1961) | 34.02 | 640x480 |  | refrain 1: the glass pot bubbles |
| 42 | 39.125-39.875 | `c7589243` | Spanish Empire in the New World (1992) | 25.35 | 320x240 |  | gold ingots in a chest |
| 43 | 39.875-40.625 | `10c52146` | Verkade's fabrieken te Zaandam (1930) | 1.27 | 1440x1080 |  | women pack the chocolates (HD 1930) |
| 44 | 40.625-41.333 | `b60d2e57` | Drive-in Intermission 2 (None) | 10.20 | 320x240 |  | the Dairy Queen cone floats in space |
| 45 | 41.333-42.083 | `96beebf8` | Drive-in Intermission 9 (None) | 2.32 | 320x240 |  | the burger |
| 46 | 42.083-43.167 | `8fc42ff9` | Tornado (None) | 0.34 | 640x480 |  | DRINK Coca-Cola |
| 47 | 43.167-44.083 | `c1e75b14` | Small Steps...Giant Strides (1973) | 0.37 | 320x240 |  | women sort the tomatoes (Heinz) |
| 48 | 44.083-45.417 | `36819db7` | This is Coffee (1961) | 1.05 | 640x480 | burner | refrain 2: a hand turns the burner up under HIS shadow; lenses glint |
| 49 | 45.417-46.083 | `45cc7bca` | [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 5) (Part I) (1939) | 0.79 | 320x240 |  | Borsheims: rings on velvet |
| 50 | 46.083-46.875 | `97e9dfbc` | This Is My Railroad (Part I) (1940) | 1.34 | 320x240 |  | the section gang on the track |
| 51 | 46.875-48.000 | `30f21f82` | This Is My Railroad (Part II) (1940) | 1.66 | 320x240 |  | the streamliner noses into the station (replaces soft desert shot) |
| 52 | 48.000-49.083 | `45b6dc95` | Using the Bank (1947) | 2.19 | 320x240 |  | stand-in: a suited man walks into the bank |
| 53 | 49.083-49.958 | `165014b7` | Telephone and Telegraph (1946) | 0.51 | 640x480 |  | prices chalked on the quotation board (replaces modern NYSE) |
| 54 | 49.958-50.917 | `ffa9938b` | Fundo in Chile (1949) | 1.59 | 320x240 |  | refrain 3: the cauldron at a rolling boil |
| 55 | 50.917-51.500 | `933fd809` | [Chevrolet Sales Convention Musical] (1954) | 9.10 | 320x240 |  | sales-convention chorus line kicks |
| 56 | 51.500-52.417 | `84f88bd8` | American Harvest (Part II) (1955) | 0.81 | 320x240 |  | paint vats (Benjamin Moore) |
| 57 | 52.417-53.125 | `8654fdf2` | Herinnering uit het leven van onzen grootsten toneelspeler (1919) | 0.70 | 1440x1080 |  | old gentlemen raise their glasses (HD 1919; replaces soft yacht) |
| 58 | 53.125-53.875 | `1e13e74d` | Invitation to a Nation (1946) | 0.81 | 320x240 |  | the white mansion |
| 59 | 53.875-54.250 | `72f206a1` | Belo Horizonte (1949) | 0.54 | 320x240 |  | stamped bullion |
| 60 | 54.250-54.958 | `e5836bb8` | The Money Story (2000) | 7.10 | 320x240 |  | uncut sheets of hundreds |
| 61 | 54.958-55.875 | `5b5fe38d` | The Money Story (2000) | 0.49 | 320x240 |  | a hand plunges into the gold |
| 62 | 55.875-56.833 | `2b7dc36c` | Kentucky Pioneers (1941) | 0.77 | 320x240 |  | refrain 4: the kettle boils over |
| 63 | 56.833-58.333 | `db558592` | Using the Bank (1947) | 3.92 | 320x240 |  | THE HIT: the vault door; a suited man walks in |
| 64 | 58.333-59.792 | `99084d6e` | American Look (Part III) (1958) | 4.42 | 320x240 |  | the limousine at night |
| 65 | 59.792-61.625 | `1f856017` | Het crematorium Westerveld (1925) | 0.39 | 1438x1080 |  | the empty crematorium hall (HD) |
| 66 | 61.625-62.750 | `408b1444` | Something New From Something Old (1958) | 0.88 | 320x240 |  | the empty carved chair, still warm |
| 67 | 62.750-63.500 | `8e9000a2` | Big Trains Rolling (1955) | 5.56 | 640x480 |  | rest: a private table by the train window |
| 68 | 63.500-64.208 | `06aa345d` | Master Hands (None) | 0.83 | 1920x1080 | autocrop | no rest: the man at the machine (HD; replaces modern miners) |
| 69 | 64.208-64.958 | `8ffeee5d` | Belmont Woman's Club Tour 2009 (2009) | 19.99 | 640x480 |  | rest: the candlelit table |
| 70 | 64.958-65.708 | `15241122` | Belmont Historical Society Presents Roger Hagopian (2019) | 1.19 | 640x480 |  | no rest: rows of women at long tables |
| 71 | 65.708-66.417 | `22d4cd06` | Belmont Woman's Club Tour 2009 (2009) | 11.21 | 640x480 |  | rest: the red velvet chairs and the lamp |
| 72 | 66.417-67.167 | `0dcb05f1` | Master Hands (Part IV) (1936) | 17.32 | 320x240 |  | no rest: the line |
| 73 | 67.167-67.917 | `d0efafc1` | Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY (2007) | 28.70 | 320x240 |  | rest: the white marble staircase |
| 74 | 67.917-68.625 | `2f6a257f` | American Frontier (Part I) (1953) | 0.30 | 320x240 |  | no rest: a man goes into the little house |
| 75 | 68.625-70.125 | `5d9e852f` | Scrooge (1935) | 0.10 | 320x240 | back | HIT: HIM from behind at the frosted window, the paper open |
| 76 | 70.125-70.875 | `684c2166` | Big Trains Rolling (1955) | 1.44 | 640x480 |  | rest: the dining car (the steward is labour) |
| 77 | 70.875-71.583 | `109cf2d4` | Small Steps...Giant Strides (1973) | 0.69 | 320x240 |  | no rest: the tomato line |
| 78 | 71.583-72.333 | `7a4f7c1d` | Amateur Film - Little Journeys to Niagara (1931) | 8.61 | 320x240 |  | rest: the island castle |
| 79 | 72.333-73.083 | `16746242` | THE PHOTOGRAPHER (1948) | 0.54 | 640x480 |  | no rest: the tar-paper shack |
| 80 | 73.083-73.833 | `2343b254` | Onthulling van de Gijselaarsbank (1923) | 2.01 | 1440x1080 |  | rest: top hats from behind (HD 1923) |
| 81 | 73.833-74.542 | `6f805d1c` | Copper Mining and Smelting (None) | 0.43 | 320x240 |  | no rest: the miner in silhouette |
| 82 | 74.542-75.292 | `9af58e95` | What Is A Corporation? (1949) | 1.96 | 320x240 | tiny | HIT: tiny, far back behind the counter; only his gold lenses glint |
| 83 | 75.292-76.000 | `9af58e95` | What Is A Corporation? (1949) | 11.80 | 320x240 | ecu | ...then the gold lenses alone fill the board room |
| 84 | 76.000-76.792 | `799360eb` | An Evening at Bellmont: Belmont's 150th Anniversary Party 05/09/07 (2007) | 0.54 | 640x480 |  | rest: the rotunda, its tall clock |
| 85 | 76.792-77.500 | `f5f048cf` | Long Distance (1941) | 0.30 | 320x240 |  | no rest: the stamping clock |
| 86 | 77.500-78.208 | `6f4290de` | Golden Gate City (None) | 0.29 | 320x240 |  | rest: silver dollars |
| 87 | 78.208-78.958 | `6ac75835` | The Money Story (2000) | 0.63 | 320x240 |  | no rest: a penny in a palm |
| 88 | 78.958-79.750 | `b7c2d9ea` | Golden Gate City (None) | 0.53 | 320x240 |  | rest: the bullion cart |
| 89 | 79.750-80.417 | `812ea34b` | Pocosin Lakes National Wildlife Refuge (2005) | 0.41 | 320x240 |  | no rest: the frog in an open palm |
| 90 | 80.417-81.917 | `211e6206` | Place to Live, A (1948) | 1.18 | 320x240 | shadow | HIT: his shadow over the little houses |
| 91 | 81.917-82.667 | `1dccd3c3` | Dordrecht (1926) | 0.93 | 1440x1080 |  | rest: the safe wheel spins (HD) |
| 92 | 82.667-83.375 | `1454135c` | Spring Comes to a Pond (1952) | 1.03 | 320x240 |  | no rest: the bullfrog held in a hand |
| 93 | 83.375-84.125 | `b1c278e3` | Something New From Something Old (1958) | 0.58 | 320x240 |  | rest: the chair pushed back |
| 94 | 84.125-84.875 | `65cc3803` | The Money Story (2000) | 0.85 | 320x240 |  | no rest: the widow's coin |
| 95 | 84.875-85.625 | `6e3fa731` | Alchemist In Hollywood, The (Part II) (1940) | 3.65 | 320x240 |  |  |
| 96 | 85.625-86.333 | `a43e2358` | Money Connection (1997) | 0.29 | 320x240 |  |  |
| 97 | 86.333-87.792 | `35524093` | Safety: Harm Hides at Home (None) | 0.17 | 320x240 | profile | HIT: in profile he leans in over the flames, the lens white |
| 98 | 87.792-88.208 | `4bc92290` | [Reno Flood] (1927) | 2.44 | 320x240 |  |  |
| 99 | 88.208-88.583 | `ed6c2a94` | Money Connection (1997) | 0.52 | 320x240 |  |  |
| 100 | 88.583-88.917 | `c3557b98` | Shock Troops of Disaster: The Story of the New England Hurricane (1938) | 0.40 | 320x240 |  |  |
| 101 | 88.917-89.292 | `c20c3729` | Inside the Fed (1994) | 0.67 | 320x240 |  |  |
| 102 | 89.292-90.042 | `7346d01a` | Bosque del Apache National Wildlife Refuge (2005) | 0.48 | 320x240 |  |  |
| 103 | 90.042-90.333 | `53922555` | Zaandam (1921) | 1.16 | 1440x1080 |  | the street that is water (HD; replaces blocky crowd) |
| 104 | 90.333-90.750 | `f22b6dc8` | Where the Bankers Bank (1989) | 1.15 | 320x240 |  |  |
| 105 | 90.750-91.542 | `85675fa1` | Schedadxw: (pronounced cha-da-duch) (1987) | 0.33 | 320x240 |  |  |
| 106 | 91.542-91.875 | `c3be0375` | Money Connection (1997) | 2.14 | 320x240 |  |  |
| 107 | 91.875-92.250 | `4c951b23` | Reineveld Delft Holland derde deel (1930) | 1.88 | 1438x1080 |  |  |
| 108 | 92.250-93.750 | `ffa9938b` | Fundo in Chile (1949) | 4.40 | 320x240 | low | HIT: from far below, keystoned, ticker lenses, over the boil |
| 109 | 93.750-94.083 | `713208f9` | 1936 Pittsburgh Flood (Part II) (1936) | 1.16 | 320x240 |  |  |
| 110 | 94.083-94.417 | `50c3bced` | Brandkastenfabriek De Haas (1926) | 19.66 | 1920x1080 | autocrop | the safes wheeled out (HD; replaces blocky crowd) |
| 111 | 94.417-94.833 | `aebd6237` | Welding Operator, The (1942) | 1.62 | 320x240 |  |  |
| 112 | 94.833-95.208 | `67b8d055` | Small Steps...Giant Strides (1973) | 0.55 | 320x240 |  |  |
| 113 | 95.208-95.542 | `c0011d91` | Shock Troops of Disaster: The Story of the New England Hurricane (1938) | 1.15 | 320x240 |  |  |
| 114 | 95.542-95.917 | `2e1a9dfc` | Twenty-Four Hours of Progress (Part II) (1950) | 0.61 | 320x240 |  |  |
| 115 | 95.917-96.667 | `f79b2427` | Trees to Tribunes (1937) | 3.94 | 320x240 |  |  |
| 116 | 96.667-97.417 | `6058aaf6` | Along the Way (1968) | 0.42 | 320x240 |  | headlight through the bore |
| 117 | 97.417-97.750 | `aac9c303` | [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 3) (Part I) (1939) | 21.70 | 320x240 |  |  |
| 118 | 97.750-98.125 | `7b113361` | Care of the Skin (1949) | 0.71 | 640x480 |  |  |
| 119 | 98.125-99.250 | `64da8189` | Brandkastenfabriek De Haas (1926) | 33.23 | 1920x1080 | lenses autocrop | HIT: largest - the lenses fill the frame and white it out |
| 120 | 99.250-99.958 | `a11ba534` | Valley Town (1940) | 0.44 | 320x240 |  |  |
| 121 | 99.958-100.708 | `e7b5d9bf` | Yukon Flats National Wildlife Refuge (2005) | 0.61 | 320x240 |  | the frog, motionless: never notices |
| 122 | 100.708-101.458 | `d5b6b1dd` | Care of the Hair and Nails (1951) | 1.31 | 640x480 |  |  |
| 123 | 101.458-103.917 | `48e57102` | What Is Business? (1948) | 9.00 | 320x240 |  | the night-shift worker carries his crate in (2.4 s) |
| 124 | 103.917-105.500 | `f96fce81` | Low-Lying Fog (Wide Screen) (2007) | 1.59 | 426x240 |  | first light over the field |
| 125 | 105.500-107.555 | `4fe175d4` | Three to Get Ready: A Progress Report from BART (1967) | 0.03 | 640x480 | can | the empty seat in low sun; his can left on it |

## Repair (after the independent critic's WATCH.json, lost interest at 29.5 s)
Every must_fix, dead spot and content flag in `WATCH.json` was addressed at the root, in `final.py`:

1. **Act I sag 29.54-36.58 (dead spot + must_fix 1).** The three 2.3-2.5 s shadow holds are replaced by **nine worker plates cut every two beats** (0.74 s). The new `fx_shadowT` grows the shadow as one continuous move over absolute time (29.55→36.6 s, starting at 30% so it reads at once), and the lens flare ramps to the downbeat. Between 9 and 29 s there are now **seven night-money inserts** (silver ingot racks 11.4, mint furnace 13.3, Fed cash-vault forklift 15.9, silver coin heap 17.3, Fed coin sacks 21.0, molten silver 22.9, silver certificate 28.1), plus the existing banknote bricks (18.1). The money/worker cross-cut runs to the shadow. The longest Act I shot is now 1.50 s (was 2.46), and the Act I average dropped from ~1.4 s to 0.94 s.
2. **Pillarboxing (dead spot + must_fix 2).** The new `autocrop()` detects the baked-in black bars on HD scans, and `crop_of()` applies the crop per shot and records it in the EDL. It fixes the two Master Hands shots (12.1, 14.8) and the three new HD 4:3-in-16:9 plates (63.5, 94.1, 98.1). Everything is full-bleed.
3. **Oracle sinister, not cute (must_fix 3).** The window back view now uses the `oracle_desk` figure (desk and window removed) with **the can lifted beside his head**. The head is tilted 3/4 about the nape, the antenna crown wisps are dropped, and **the white fringe and puffs glow at their outer edge where the window light catches them**: a real hairline mass, with the glasses arms over the ears. **The hand action:** at refrain 2 (44.07) the archival hand turns the burner knob up while **his shadow lies across the stove** and the lenses glint on the turn.
4. **The repeated preset (must_fix 4).** Each hit now has its own scale and angle:
   * 74.54: tiny, far away behind the counter, gold glint and streak;
   * 75.28: hard cut to **his lenses alone filling the frame, the board room reflected gold in them**;
   * 86.33: **profile lean-in** over the flames (rotates in over the shot), lens white;
   * 92.23: **extreme low angle**, keystone-warped so he towers and narrows, ticker lenses;
   * 98.14: the white lenses alone push in and **white the frame out** (still the largest).
5. **68.64 stand-in (dead spot + must_fix 5).** The capped man at the leaded window is gone. Instead, **the drawn back silhouette with the broadsheet held open** sits at a frosted leaded window at night (Scrooge 1935 plate, empty window), with the same backlit fringe and glasses arms.
6. **Soft sources (dead spot + must_fix 6).**
   * The desert streamliner is replaced by the SP streamliner nosing into the station (a big, sharp subject).
   * The yacht is replaced by old gentlemen raising glasses by a sunlit window (HD 1440x1080, 1919).
   * The 98.1 plate is now the HD vault gate and deposit boxes (1920x1080).
   * The bank-run crowds at 90.0 and 94.1 are replaced by the HD Zaandam water street and HD safes wheeled out.
   * Clearance: the modern NYSE floor (49.0) is replaced by the 1946 quotation board, and the modern US-flag-helmet miners (63.5) by the HD Master Hands machine worker.
7. **Typography (must_fix 7).** The lyric is no longer a lower-third subtitle. It is a **centred inscription in tracked DejaVu Serif Bold capitals**, two lines, over a soft dark band with a heavy glow-shadow. Words appear as sung, "REST IN PEACE." holds about 1 s, and it reads over the red table and the workers. **"REST IN PEACE." is reprised once** over the final seat, word-timed to the last refrain.
8. **Coda (dead spot + must_fix 8).** The parlour-car chair at 65.69 (the near-duplicate of the final seat) is replaced by the red velvet chairs and lamp. The final image is now a fresh reveal: **his cherry can left standing on the empty seat in the low sun** (cut-paper trace, with a contact shadow). The coda worker is trimmed to 2.46 s.
9. **Content flags.** No caricature was found in the new material (four-point checks per clip). The dining-car steward is kept per the critic's recommendation, with the tomato line after him. Rights are still unverified for all clips (ledger regenerated), and the two modern-looking clips the critic flagged for clearance are gone.

Re-watch: the 1 fps strips were rebuilt and full frames were checked at 3.9, 4.8, 12.6, 15.0, 22.0, 29.8-36.2, 44.3, 44.9, 47.3, 52.7, 62.0, 64.6, 69.0, 69.8, 74.9, 75.6, 86.5, 92.4, 92.9, 98.3, 98.9, 101.9, 104.5, 106.0 and 107.3 s.

**Still weak:**
* The drawn back-view head is still a smooth dome, because that is his cue: the menace comes from the glow, tilt and scale rather than the outline. The paper-pose arms are stiff.
* The profile lean-in (86.33) reads as a tall dark head with one white lens, effective but generic.
* The ECU lenses carry the cast's built-in four-point gold stars, which are a touch decorative.
* Acts I and IV remain mostly black-and-white archive.
* No second independent viewing has been done yet.
