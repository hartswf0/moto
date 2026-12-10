# 08 · Camel Through the Needle: FINAL

`out/final.mp4`: 1280x720, 24 fps, H.264 crf 23, 228.92 s (the whole song, 0 to the last sample), about 81 MB. The **unaltered** master `.masters/08.ogg` is muxed as AAC 192k. Code: `final.py` (`python3 final.py fetch | preview t.. | render | strip | ledger | cuts`). It is re-runnable. Downloaded clips are cached in `out/src/` (deleted after the render, re-fetched on demand). Render time is about 7–9 min on 4 cores. Watch strips: `final-strip.jpg` (0–114 s) and `final-strip-2.jpg` (115–229 s), 1 fps. Sources: `source-ledger.json` (116 clips).

## Medium and palette (FINAL-BRIEF table, row 08)
**Needle's eye + green vector CRT; phosphor green + desert gold.** Everything passes through one simulated tube: archive, drawn cast and vector strokes alike.
* Luminance maps to P31 green.
* Warm, sunlit or gilded areas map to desert gold (modes `green` / `gold` / `split`).
* The tube adds scanlines, two-scale bloom, a rolling refresh band, grain, barrel glass and an exposure kick on measured onsets.

The CRT texture is the library's sanctioned way to show 320x240 archive full frame. There is no sepia. Wealth is mostly gold and labour mostly green, so the palette itself carries the argument.

## Acts (a turn every 30–45 s; cuts snapped to librosa onsets from the master)
| act | time | turn / device | what happens |
|---|---|---|---|
| I SIGNAL | 0.00–31.54 | medium: the tube warms up | A dot becomes a line, then a raster. The beam draws the needle, then the Sketchpad camel (mutations.py constraint graph) walks up to it. Real camels show through the eye. "This is a song about Warren Buffett": the Oracle's ticker lenses fill the frame, then he looms from below with gold lenses. "$157 billion" is the first money shots (vault door, bullion, banquet, palace stair). "insurance estimator" is an hourglass. "corporate celebration" is a Rotary banquet, a Chevrolet sales chorus and Frigidaire dancers. "A SMALL BIBLICAL COMPLICATION" is drawn as vector type. Two needle-eye shots, then the Oracle from behind at his window, with newspaper and Cherry Coke. |
| II THE SOLVER | 31.54–75.28 | scale: full-frame operational archive | Ticker, climbing digits, the NYSE floor, an adding machine, clerk halls ("we ran the numbers…"). An armoured truck and a cash conveyor ("leveraged buyout"). "EASIER FOR A CAMEL", then two eye shots with the eye narrowing. "manufacturers of needles": sewing-machine needle, HD factory floor, assembly line. "final valuation": ticker-lens Oracle. "96 years": quotation board, racing clock, time-clock punch, shift crowd. "artistic contribution": gilded rotunda. "Excel": a vector spreadsheet whose cell ticks 157,000,000,000 → +1 ("A SLIGHTLY LARGER NUMBER"). His hand closes on the Cherry Coke can; his head turns at the window. |
| III THE RULER | 75.28–115.29 | POV: gold/green diptychs, wealth against workers | "THIS SOME CAPITAL". A vector ruler measures the camel, then the eye. "Rich young ruler" is top-hatted City gents. "Sell what you have" is four diptychs: cash vs bank-run queue, silver dollars vs little house, island castle vs shack, Oracle-in-car silhouette vs railroad gang. "second-quarter review" is a board meeting and a stock certificate. "breakfast cost $3" is a burger ad, the drawn McDonald's-style bag plus Cherry Coke, and a BURGERS 23¢ sign. "cosplaying blue-collars" is **his shadow huge on the factory wall over walking workers**. "palace, yacht, mansion, parking spot" is a 0.6–1 s gold barrage: HD palace stair, liner, yacht deck, mansion, carriage at the steps, car park, limousine, HD liner hull. "absolutely nothing" is empty chairs. |
| IV THE POT (midpoint) | 115.29–160.06 | reveal and escalation on the album's strongest onset (115.29, strength 1.0) | The Oracle from below, lenses flaring white, then gold. The shadow wall looms in and glints. Monitor walls 2x2 (workers), then 3x3 (gold: vaults, bullion, jewels, mansions). The real hand turns the burner up, then **his drawn hand turns the burner up notch by notch** under the smiling frog. A wall of heating pots, the frog in the glass pot, a real frog, a simmer. **His hand strokes the frog's lid** ("charitable arrangement"). Banquets ("deserves acknowledgment"); top-hat dignitaries from behind. The frog at heat 0.78. **"the widow gave two coins"**: the drawn widow's palm tips and two coins fall, then a Whitney rosette with two coins riding the trace, then a real coin. Coins slide into his palm and the fingers fold. A 4x4 coin wall. "WATCH ME SOW" scatters the rosettes like seed (9, then 24). A hand plunges into gold. |
| V THE EYE | 160.06–214.81 | scale up: growth, then the fastest cutting of the film | Endless freight train (BNSF stand-in). "What was it growing for?": the vector camel grows generation by generation. "nobody was supposed to know": the silhouette at the window, the vault door, the HD vault hatch. "Renaissance prince": coffered ceiling, sculpture hall. "parking meter": a vector meter running down to zero. "appetite of an empire": a 3x3 banquet wall. "insurance estimator": actuarial card, FDIC plaque. "ceiling": painted rotunda. "libraries": National Archives stacks and a reading room. **"annual meeting about his subsidiaries": a brand barrage at ~0.6 s per brand** (Dairy Queen ad, chocolates, Coca-Cola, Heinz, Auto-Lite batteries, streamliner, mobile homes). "Still doesn't fit": the eye twice, the camel pushed in harder each time. "successor": the empty pushed-back chair. "investor/possessor": ticker lenses, coins folding into his palm. "$100 billion": silver racks, gold chest. "ordinary little dresser": alarm clock, the little house at night. "money without spending": a bullion cart, then the frog at full boil, a boiling surface, and the drawn sink draining the coins and the frog. "inevitable ending": crematorium seats (HD), stopped clock, funnel drain, and a 4x4 wall of every motif. |
| VI ONE PIXEL | 214.81–228.90 | medium: pure vector | "96 years increasing the size of the camel": the 353-generation coevolution trace replays in 5.5 s. The camel is capped at 0.6 H so it stays a camel (the reel critic's fix). There is a push to the eye on 216.53 and a pull back on 218.56. During the tape slow (220.31) the refresh follows the master's RMS. At 221.46 the eye = camel + 1 px; at 222.64 the beam goes off, collapsing to a line and then a dot at the eye. The dot stays alive (pulses on 224.94 / 225.28, with a faint eye afterimage), slips through the eye, and cuts to black at 228.60 over the silent tail (reel critic's fix for "video over" dead air). |

Mean shot length is 1.56 s for 0–114 s and 1.49 s for 115–215 s. The second half also carries the walls, the brand barrage, the burner and frog arc and the drain. Holds over 2.5 s: the ruler (2.52 s, a moving vector animation), the widow's coins (2.51 s, the defining passage) and the Act VI CRT replay. The CRT replay is re-framed on onsets until the beam goes off, then is a near-silent tail at −50 dB.

## Motifs and cast used
* **The Oracle (presence, never his face).** Drawn caricature from `cast/cast.py` (imported, not copied). Opaque ticker/gold/white lenses, low angle, hard underlight (the tube further darkens the brow), a flare on the hit. Back-view desk silhouette with newspaper and Cherry Coke. His long fingers around the can. The burner hand. Stroking the pot lid. Coins into his palm. The huge shadow on the workers' wall. Archival from-behind stand-ins: `db558592` suited man into the vault, `e9eae2e7` silhouette in a car, `2343b254` top hats from behind. Traces: the Cherry Coke can, the burger bag, the newspaper, the empty chair.
* **Frog**: cast frog at heat .30→.48, .62→.78 and .88→1.0. Real frog `3f52e211`. Heat ladder `36819db7` (hand on burner), `0407058f`, `7d284657`, `704b05e2`, `6e3fa731`.
* **Sink/water**: cast `sink` draining (coins, frog), funnel drain `aebd6237`, outflow pipe `7346d01a` (wall).
* **Workers**: clerk halls, typing/adding, assembly lines, the time clock, shift crowds, the railroad gang, cast walking workers under his shadow.
* **Corporate/training/ad stock**: Communications Primer ticker, What Is A Corporation?, Using the Bank, Chevrolet sales convention, Frigidaire Finale, Life-insurance and FDIC cards, Sixth Chair board meeting.
* **Berkshire brands** (real or category stand-ins): Dairy Queen (real DQ intermission ad `b60d2e57`), See's (chocolate packing `683d17db`), Coca-Cola (billboard `dd6054fd`), Heinz (billboard `53451974`), Duracell (Auto-Lite batteries `edfe5b00`), BNSF (streamliner `f942c683`, freight `c511aae4`), Clayton (trailer park `95189fec`), Borsheims (watches and jewels in the money wall), McDonald's (burger ad `96beebf8`, BURGERS sign `b58f0372`, drawn bag), NetJets is not used.
* **Camel / needle / coins / little house / empty chair**: Sketchpad vector camel and needle, needle's-eye composites (`8d9a9fc4`, `7fc0a4be`, `662b7668`, `23d38b11`), cast widow's coins, cast little house, chairs `408b1444` `4fe175d4` `b1c278e3`.

## Money shots (library top list and others; 20+)
`db558592` colossal vault door (#1) · `72f206a1` stamped bullion bars (#4) · `b7c2d9ea` bullion hand-cart (#3) · `c7589243` gold ingots in a chest (#5) · `5b5fe38d` hand plunges into gold coins (#6) · `6f4290de` bin of silver dollars (#8) · `8d13b8fc` coin cascade (#9) · `f221f77a` cash bricks conveyor into the Fed vault (#10) · `43c87583` counting-room cash (#11) · `8287cff3` ticker tape (#12) · `f036a407` NYSE floor (#13) · `9af58e95` brokerage board room (#14) · `72581186` HD palace staircase (#15) · `799360eb` rotunda · `86990282` and `c8187763` gilded ceilings · `8ffeee5d` mansion dining table · `7a4f7c1d` island castle · `47af3fa7` racks of silver ingots · `c20c3729` $100 bills shovelled · `c40401a6` armoured truck · `99084d6e` limousine · `7507294e` / `919c8ebd` liners · `e6f21a58` yacht deck · `4c951b23` HD vault hatch.

## Cut list (shot start, duration, kind, content; archive ids are library/ledger ids; regenerated after the repair)
| t (s) | dur | kind | content |
|---|---|---|---|
| 0.00 | 1.23 | vec | vector: boot |
| 1.23 | 1.21 | vec | vector: needle |
| 2.44 | 1.62 | vec | vector: needle |
| 4.06 | 0.89 | vec | vector: camel |
| 4.96 | 1.27 | vec | vector: camel |
| 6.22 | 0.92 | vec | vector: camel |
| 7.14 | 0.64 | arc | `23d38b11` Afghanistan (1973) [green] |
| 7.78 | 1.42 | eye | needle's-eye composite: `8d9a9fc4` Wonderful World (Part II) (n.d.) |
| 9.20 | 2.00 | cast | cast: lenses |
| 11.19 | 0.93 | cast | cast: oracle_low |
| 12.12 | 0.68 | arc | `1dccd3c3` Dordrecht (1926) [split] |
| 12.81 | 0.48 | arc | `72f206a1` Belo Horizonte (1949) [gold] |
| 13.28 | 1.68 | arc | `f22b6dc8` Where the Bankers Bank (1989) [gold] |
| 14.96 | 0.82 | arc | `8ffeee5d` Belmont Woman's Club Tour 2009 (2009) [split] |
| 15.79 | 0.78 | arc | `925ae363` Fundo in Chile (1949) [gold] |
| 16.57 | 1.23 | arc | `72581186` Onbekende film legerparade (1920) [gold] |
| 17.80 | 1.72 | arc | `d799093a` Life Insurance Occupations (1948) [green] |
| 19.52 | 1.70 | arc | `2afc78a1` Rochester: A City of Quality (Part II) (1963) [split] |
| 21.21 | 0.96 | arc | `933fd809` [Chevrolet Sales Convention Musical] (1954) [split] |
| 22.18 | 0.92 | arc | `933fd809` [Chevrolet Sales Convention Musical] (1954) [split] |
| 23.09 | 0.62 | arc | `b3794af0` Frigidaire Finale 1957 (1957) [split] |
| 23.71 | 1.87 | vec | vector: text "A SMALL BIBLICAL COMPLICATION" |
| 25.58 | 0.96 | arc | `8d9a9fc4` Wonderful World (Part II) (n.d.) [gold] |
| 26.54 | 0.92 | vec | vector: needle |
| 27.46 | 1.11 | arc | `7fc0a4be` Oil Across Arabia (1950) [gold] |
| 28.57 | 0.79 | arc | `81b94314` Oil Across Arabia (1950) [split] |
| 29.36 | 1.22 | cast | cast: desk_paper |
| 30.58 | 0.96 | cast | cast: desk_coke |
| 31.54 | 0.92 | arc | `8287cff3` Communications Primer, A (n.d.) [green] |
| 32.46 | 1.87 | arc | `221ee09a` Space Navigation (1967) [green] |
| 34.33 | 1.26 | arc | `f036a407` Open and Operating (2007) [green] |
| 35.60 | 1.23 | arc | `165014b7` Telephone and Telegraph (1946) [green] |
| 36.83 | 0.63 | arc | `e929bb69` Front Line, The (1965) [green] |
| 37.45 | 1.13 | arc | `0519fdee` Belmont Historical Society Presents Roger Hagopian (2019) [green] |
| 38.58 | 0.96 | arc | `d1a53bd9` Telephone and Telegraph (1946) [green] |
| 39.54 | 1.03 | arc | `88b6baf2` From Trees to Tribunes (Part III) (1931) [green] |
| 40.58 | 1.43 | arc | `5470d346` Telephone and Telegraph (1946) [green] |
| 42.01 | 1.74 | arc | `c40401a6` Money Connection (1997) [gold] |
| 43.75 | 1.56 | arc | `f221f77a` Inside the Fed (1994) [gold] |
| 45.30 | 1.52 | vec | vector: text "EASIER FOR A CAMEL" |
| 46.82 | 0.98 | arc | `662b7668` Oil Across Arabia (1950) [gold] |
| 47.80 | 1.25 | vec | vector: needle |
| 49.05 | 0.91 | arc | `bedd3205` Oil Across Arabia (1950) [split] |
| 49.96 | 1.87 | arc | `8f1c5620` Easy Does It (1940) [green] |
| 51.83 | 0.96 | arc | `0fa14077` Master Hands (n.d.) [green] |
| 52.79 | 1.11 | arc | `2293f718` Story of Television, The (1956) [green] |
| 53.91 | 1.67 | arc | `0dcb05f1` Master Hands (Part IV) (1936) [green] |
| 55.58 | 1.88 | arc | `f6433334` Story of Television (n.d.) [green] |
| 57.46 | 2.18 | cast | cast: lenses_ticker |
| 59.64 | 1.86 | arc | `9af58e95` What Is A Corporation? (1949) [green] |
| 61.50 | 1.29 | arc | `ac2008e0` Foundation Foods (1951) [green] |
| 62.79 | 0.93 | arc | `5a8ed43b` Two Pay Days (Part I) (1927) [green] |
| 63.72 | 1.24 | arc | `f5f048cf` Long Distance (1941) [green] |
| 64.96 | 1.13 | arc | `c2a64396` Letter From an Airline Pilot (Part I) (n.d.) [green] |
| 66.08 | 0.75 | arc | `15241122` Belmont Historical Society Presents Roger Hagopian (2019) [green] |
| 66.84 | 1.58 | arc | `c8187763` Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY (2007) [gold] |
| 68.42 | 2.17 | vec | vector: sheet |
| 70.59 | 2.21 | vec | vector: sheet |
| 72.80 | 1.24 | cast | cast: hand_can |
| 74.04 | 1.24 | cast | cast: desk_turn |
| 75.28 | 1.27 | vec | vector: text "EVERYBODY RELAX THIS SOME CAPITAL" |
| 76.55 | 1.31 | dip | diptych gold|green: `b7c2d9ea` Golden Gate City (n.d.) \| `211e6206` Place to Live, A (1948) |
| 77.86 | 2.44 | vec | vector: ruler |
| 80.30 | 2.02 | vec | vector: ruler |
| 82.31 | 0.95 | arc | `98fd564a` Seeing London (n.d.) [gold] |
| 83.27 | 1.07 | arc | `3be7470b` Onthulling van de Gijselaarsbank (1923) [gold] |
| 84.33 | 0.63 | dip | diptych gold|green: `c20c3729` Inside the Fed (1994) \| `a43e2358` Money Connection (1997) |
| 84.96 | 1.25 | dip | diptych gold|green: `9259a269` Money Connection (1997) \| `ac88f584` Story of Television, The (1956) |
| 86.22 | 1.24 | dip | diptych gold|green: `6f4290de` Golden Gate City (n.d.) \| `2f6a257f` American Frontier (Part I) (1953) |
| 87.46 | 0.96 | dip | diptych gold|green: `7a4f7c1d` Amateur Film - Little Journeys to Niagara (1931) \| `16746242` THE PHOTOGRAPHER (1948) |
| 88.42 | 0.95 | dip | diptych gold|green: `be4773ce` Where the Sun Reigns (1955) \| `c3be0375` Money Connection (1997) |
| 89.37 | 0.93 | arc | `7c8cecb3` Sixth Chair, The (1949) [green] |
| 90.30 | 1.24 | arc | `ea60da45` Broadway Limited (1941) [green] |
| 91.55 | 1.54 | arc | `f2894ed0` Fire and Police Service (1947) [green] |
| 93.09 | 0.95 | arc | `aab1cec3` What Is A Corporation? (1949) [green] |
| 94.04 | 0.92 | arc | `3b9d2889` Two Pay Days (Part I) (1927) [green] |
| 94.96 | 1.25 | arc | `96beebf8` Drive-in Intermission 9 (n.d.) [split] |
| 96.21 | 2.36 | cast | cast: breakfast |
| 98.57 | 1.38 | arc | `b58f0372` Girls Beware (1961) [split] |
| 99.95 | 0.98 | dip | diptych gold|green: `e9eae2e7` THE PHOTOGRAPHER (1948) \| `97e9dfbc` This Is My Railroad (Part I) (1940) |
| 100.93 | 1.21 | dip | diptych gold|green: `577575d3` Dusk to Dawn (1971) \| `0451f1e7` Copper Mining and Smelting (n.d.) |
| 102.13 | 1.58 | cast | cast: shadow_wall |
| 103.71 | 1.58 | arc | `da47f103` This Is My Railroad (Part I) (1940) [green] |
| 105.29 | 0.92 | arc | `72581186` Onbekende film legerparade (1920) [gold] |
| 106.21 | 0.94 | arc | `7507294e` More Power to You (n.d.) [gold] |
| 107.15 | 0.65 | arc | `e6f21a58` St. John Virgin Islands National park (1990) [gold] |
| 107.80 | 0.77 | arc | `1e13e74d` Invitation to a Nation (1946) [gold] |
| 108.56 | 0.64 | arc | `1907812f` Horse And Carriage - Rich Lady Gets Out (1927) [gold] |
| 109.20 | 1.09 | arc | `28d28196` Dynamic American City, The (Part II) (1956) [gold] |
| 110.30 | 0.92 | arc | `99084d6e` American Look (Part III) (1958) [gold] |
| 111.21 | 1.11 | arc | `919c8ebd` Stoomschip 'Rotterdam' in dok (1921) [gold] |
| 112.33 | 1.44 | arc | `408b1444` Something New From Something Old (1958) [green] |
| 113.77 | 1.52 | arc | `4fe175d4` Three to Get Ready: A Progress Report from BART (1967) [split] |
| 115.29 | 2.17 | cast | cast: oracle_flare |
| 117.46 | 2.37 | cast | cast: shadow_wall |
| 119.83 | 1.09 | wall | 2x2 monitor wall: `d2ed8576`, `693dc5be`, `88b6baf2`, `0dcb05f1`, `f6433334`, `5a8ed43b` |
| 120.92 | 1.40 | wall | 2x2 monitor wall: `c2a64396`, `d1a53bd9`, `2293f718`, `f5f048cf`, `97e9dfbc`, `0fa14077` |
| 122.32 | 1.39 | wall | 3x3 monitor wall: `f221f77a`, `6f4290de`, `72f206a1`, `b7c2d9ea`, `43c87583`, `db558592`, `4ac66a9f`, `220f3bfb`, `47af3fa7`, `c7589243`, `39d6b8c4`, `cde15650` |
| 123.72 | 1.27 | wall | 3x3 monitor wall: `72581186`, `7a4f7c1d`, `325aa49a`, `99084d6e`, `8ffeee5d`, `e9b6df36`, `8b94b9e1`, `799360eb`, `d0efafc1` |
| 124.98 | 1.23 | arc | `36819db7` This is Coffee (1961) [split] |
| 126.21 | 1.11 | arc | `0407058f` This is Coffee (1961) [green] |
| 127.33 | 1.38 | cast | cast: burner |
| 128.71 | 0.96 | wall | 2x2 monitor wall: `36819db7`, `704b05e2`, `7d284657`, `0407058f`, `6e3fa731` |
| 129.67 | 1.09 | cast | cast: frog |
| 130.76 | 1.25 | arc | `3f52e211` Caribbean Islands in Peril (2005) [green] |
| 132.02 | 0.44 | arc | `7d284657` Alchemist In Hollywood, The (Part I) (1940) [green] |
| 132.46 | 1.12 | arc | `2b7dc36c` Kentucky Pioneers (1941) [split] |
| 133.57 | 2.02 | cast | cast: stroke_lid |
| 135.59 | 0.94 | arc | `704b05e2` Fire (1946) [split] |
| 136.53 | 0.79 | arc | `704b05e2` Fire (1946) [split] |
| 137.32 | 1.25 | arc | `32d6cbbc` His Royal Highness - Rare Australian Trailer (1932) [split] |
| 138.58 | 1.08 | arc | `2afc78a1` Rochester: A City of Quality (Part II) (1963) [split] |
| 139.66 | 1.42 | arc | `8fa2b113` Berlin: Symphony of a Great City (n.d.) [split] |
| 141.07 | 0.77 | arc | `2343b254` Onthulling van de Gijselaarsbank (1923) [gold] |
| 141.84 | 0.95 | arc | `eb89b8cc` What's It to You? (Part II) (1955) [gold] |
| 142.79 | 1.25 | cast | cast: frog |
| 144.04 | 0.78 | arc | `1454135c` Spring Comes to a Pond (1952) [split] |
| 144.82 | 1.25 | cast | cast: widow |
| 146.08 | 1.25 | cast | cast: widow_close |
| 147.33 | 1.24 | vec | vector: rosette |
| 148.57 | 0.63 | arc | `65cc3803` The Money Story (2000) [gold] |
| 149.20 | 1.09 | arc | `715d2a98` The Money Story (2000) [gold] |
| 150.29 | 0.79 | cast | cast: palm |
| 151.08 | 1.24 | arc | `7a6ff37f` Door to Heaven, The (1941) [gold] |
| 152.32 | 2.01 | wall | 4x4 monitor wall: `ed6c2a94`, `8d13b8fc`, `4ac66a9f`, `daafc48c`, `623e9711`, `c20c3729`, `f22b6dc8`, `6a6f1d6a`, `78d2eed8`, `eafdeced`, `d480d9ba`, `e5836bb8` |
| 154.33 | 2.21 | vec | vector: rosette |
| 156.54 | 1.24 | arc | `5d3164d0` The Money Story (2000) [gold] |
| 157.78 | 1.43 | vec | vector: rosette |
| 159.21 | 0.75 | arc | `a725e070` Adelante Cubanos (Part I) (1959) [gold] |
| 159.96 | 1.28 | arc | `c511aae4` Big Train, The (Part II) (1950) [green] |
| 161.24 | 0.89 | arc | `7eab61be` Wheels of Progress (1950) [green] |
| 162.13 | 1.29 | vec | vector: grow |
| 163.42 | 1.20 | arc | `7daac9f1` Pennsylvania Fish Commission (1953) [green] |
| 164.62 | 1.94 | cast | cast: tiny_far |
| 166.56 | 1.22 | arc | `64da8189` Brandkastenfabriek De Haas (1926) [split] |
| 167.78 | 1.41 | arc | `4c951b23` Reineveld Delft Holland derde deel (1930) [split] |
| 169.18 | 0.93 | arc | `988e2d32` Looking Ahead Through Plexiglas A (n.d.) [green] |
| 170.11 | 1.09 | arc | `86990282` Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY (2007) [gold] |
| 171.20 | 1.24 | arc | `ec168197` Miss Clark Introduces Panorama (1960) [gold] |
| 172.44 | 0.82 | vec | vector: meter |
| 173.27 | 0.77 | arc | `e60ea75b` Twenty-Four Hours of Progress (Part II) (1950) [gold] |
| 174.03 | 0.91 | arc | `33e35faa` Berlin: Symphony of a Great City (n.d.) [gold] |
| 174.94 | 1.27 | wall | 3x3 monitor wall: `e9b6df36`, `8ffeee5d`, `925ae363`, `32d6cbbc`, `8654fdf2`, `8b94b9e1`, `2afc78a1`, `8fa2b113`, `e60ea75b` |
| 176.21 | 0.94 | arc | `84eeef5e` Money Connection (1997) [green] |
| 177.15 | 0.64 | arc | `7f6bb622` Banks And Credits (1948) [green] |
| 177.78 | 1.40 | arc | `b291dfb5` Inside the Fed (1994) [green] |
| 179.19 | 0.76 | arc | `e8288b13` Banks And Credits (1948) [green] |
| 179.94 | 0.97 | arc | `b3f98e03` The Money Story (2000) [gold] |
| 180.92 | 1.39 | arc | `e2feb513` Kinderen naar buiten (1935) [split] |
| 182.31 | 1.38 | arc | `1f497bb4` National Archives Building (1937) [green] |
| 183.69 | 1.25 | arc | `838a8429` The National Library of Medicine (1963) [green] |
| 184.95 | 0.63 | arc | `b60d2e57` Drive-in Intermission 2 (n.d.) [split] |
| 185.57 | 0.63 | arc | `683d17db` Verkade's fabrieken te Zaandam (1930) [split] |
| 186.20 | 0.62 | arc | `dd6054fd` To Market, To Market (Part II) (1942) [split] |
| 186.82 | 0.64 | arc | `53451974` To Market, To Market (Part II) (1942) [split] |
| 187.46 | 1.11 | arc | `edfe5b00` Auto-Lite on Parade (1940) [split] |
| 188.57 | 0.78 | arc | `f942c683` This Is My Railroad (Part II) (1940) [split] |
| 189.35 | 0.59 | arc | `95189fec` Town and the Telephone, The (1950) [split] |
| 189.94 | 1.59 | eye | needle's-eye composite: `8d9a9fc4` Wonderful World (Part II) (n.d.) |
| 191.53 | 1.54 | eye | needle's-eye composite: `662b7668` Oil Across Arabia (1950) |
| 193.07 | 1.56 | arc | `b1c278e3` Something New From Something Old (1958) [green] |
| 194.63 | 1.57 | cast | cast: lenses_ticker |
| 196.20 | 1.12 | arc | `c33d39ad` What Is Money? (1947) [split] |
| 197.31 | 1.24 | arc | `812ea34b` Pocosin Lakes National Wildlife Refuge (2005) [split] |
| 198.55 | 1.39 | arc | `47af3fa7` Alaska's Silver Millions (Part II) (1936) [gold] |
| 199.95 | 1.25 | arc | `c7589243` Spanish Empire in the New World (1992) [gold] |
| 201.20 | 0.62 | arc | `4d9c1fbd` Why Doesn't Cathy Eat Breakfast? (1972) [split] |
| 201.82 | 0.64 | arc | `a71b33dd` Flying Businessman (1953) [split] |
| 202.46 | 1.24 | cast | cast: house_night |
| 203.70 | 1.12 | arc | `b7c2d9ea` Golden Gate City (n.d.) [gold] |
| 204.81 | 0.77 | cast | cast: frog |
| 205.58 | 0.96 | super | double exposure: `b6ba55d2` National Wildlife Refuge System (2005) + `6e3fa731` Alchemist In Hollywood, The (Part II) (1940) |
| 206.54 | 1.24 | arc | `35524093` Safety: Harm Hides at Home (n.d.) [split] |
| 207.78 | 1.41 | cast | cast: sink |
| 209.19 | 0.75 | arc | `1f856017` Het crematorium Westerveld (1925) [green] |
| 209.94 | 0.81 | arc | `70ca4d78` Along the Way (1968) [split] |
| 210.76 | 1.06 | arc | `adfad259` ALASKAN EARTHQUAKE (1966) [green] |
| 211.81 | 1.44 | arc | `aebd6237` Welding Operator, The (1942) [green] |
| 213.25 | 1.56 | wall | 4x4 monitor wall: `d2ed8576`, `72f206a1`, `7346d01a`, `8d9a9fc4`, `5a8ed43b`, `db558592`, `aebd6237`, `1f05d828`, `ffa9938b`, `f221f77a`, `c2a64396`, `3f52e211` |
| 214.81 | 14.09 | crt | CRT finale: coevolution replay with archive flashes inside the camel (onsets), tape slow, eye = camel + 1 px shown with a ruler and flash, the camel slides through the eye, beam off 224.62, dot, black 228.6 |
## Checks and honest notes
* **Hard line (racist caricature).** Every library clip carries the library's 1 fps `caricature_checked` / `content_check` sweep. The four live-search clips (`8f1c5620` sewing needle, `1f497bb4` archive stacks, `838a8429` reading room, `28d28196` car park) were checked by eye in previews and in the strips. Both strips and the act-turn frames were looked at, and nothing racist was found. The dining-car cells (`684c2166`, `8a16625d`) were REMOVED in the repair (see below); no dining-car steward footage remains anywhere in the film.
* **On-screen text.** On-screen text is either lyric-of-record vector typography (A SMALL BIBLICAL COMPLICATION · EASIER FOR A CAMEL · A SLIGHTLY LARGER NUMBER · EVERYBODY RELAX / THIS SOME CAPITAL · THIS A RULER · WATCH ME SOW) or diegetic (archival signs and cards). The two other text elements are obviously invented: the spreadsheet numbers (157,000,000,000 +1) and the cast's ticker lenses. Nothing is put in the Oracle's mouth.
* **Rights and resolution.** Rights are unverified for every clip. Several clips are post-1990 (The Money Story 2000, Inside the Fed 1994, Open and Operating 2007, Years of Grandeur 2007, Where the Bankers Bank 1989, Spanish Empire 1992). Most sources are 320x240; the phosphor tube is the sanctioned cover for full-frame use.
* **Weak spots.**
  * The opening 0–9 s is sparse vector on black. It is deliberate over the quiet intro (−30 dB), but it is slow.
  * The vector camel in Act VI shows P31 persistence doubles.
  * The cast Oracle's face still reads more cartoon than menace in wide shots. The lens close-ups and the shadow wall carry the menace.
  * The lines between 31.7 s and 75.3 s are untimed in cues.json, so Act II lyric alignment is approximate.
  * The 222.8–228.6 s tail is a single pulsing dot over near-silence.

## Repair (after the independent critic, verdict saved as `WATCH.json`)
The critic lost interest at 177 s. Every must-fix item and content flag was handled at the root in `final.py`, and the film was re-rendered: `out/final.mp4`, 1280x720/24 fps, crf 23, 228.92 s, 86 MB, master muxed unaltered. Afterwards both strips were rebuilt and looked at, and the changed passages (12–16, 23–50, 115–119, 129–147, 160–184, 205–229 s) were re-watched at 2 fps from the rendered file.

**Content flag (dining-car steward).** `684c2166` and `8a16625d` are gone from every wall (123.7 s and 174.9 s). In their place: `8b94b9e1` (gentlemen at a 1922 lunch, HD), `8654fdf2` (old gentlemen raising glasses, HD) and `e60ea75b` (chandelier). `8e9000a2` (Big Trains Rolling private table) was considered and rejected for the same risk: the steward's face crushes under the grade. Every new source was swept at six frames across its window. The actuarial "PERSONS DIE" card is cut; only the FDIC plaque remains, at 0.64 s.

**Act VI escalates.** During the loudest bars (214.8–220.3 s), the archive flashes INSIDE the camel's filled silhouette, a new source on every measured onset ≥ 0.2. The pool is 24 motifs: bullion, ingots, molten silver, the safe wheel, the palace, the limo, the yacht, coin cascades, cash conveyors, the time clock, shift crowds, clerks, the railroad gang, assembly lines, camels, the burner and the boil. A dim full-frame echo runs behind it. The flashes fade through the tape slow (220.3–221.2 s).

**The payoff is legible.** At 221.46 s the camel freezes and is lifted into the eye's span, and the eye becomes camel + 1 px. One flash marks it, and gold rules from the camel's top and foot to the eye, plus a ticked ruler, show the equality (221.5–223 s). From 222.46 s the camel slides through the eye, and the part that has passed turns gold. The beam goes off at 224.62 s (a measured onset, moved from 222.64 s). Then the dot pulses on the tail onsets, slips through the eye and cuts to black at 228.6 s. The tail dot now lasts about 3.6 s, down from 5.5 s.

**Act V dead run (172.5–182.5 s) is gone.** The meter is cut to 0.82 s, then the chandelier, the roulette wheel and the banquet wall. After that comes counting-room work: the currency counter `84eeef5e`, ONE FDIC card at 0.64 s, the teller sweeping cash `b291dfb5` and the banker counting bills `e8288b13`. The repeated ceiling is replaced by the mint press in furnace light `b3f98e03` and the chauffeured car on the estate drive `e2feb513` (HD). No shot in 160–214 s is longer than 1.6 s, except the 1.94 s new Oracle device, which moves throughout.

**Repeated presets are replaced.**
* The third window back-view (164.5 s) is now a NEW device, `tiny_far`. He is tiny and far off, seen from behind in a pool of light. His shadow fills the factory wall, the lenses burn in it, and the six workers walking under it vanish one by one.
* The second vault walk-in (166.6 s) is now the HD vault gate `64da8189`, then the tiny figure in the giant vault hatch `4c951b23`, then the vault bolts `988e2d32`.
* The vault walk-in at 12 s is replaced by the HD safe wheel `1dccd3c3`, bullion and coin cascades cut at 0.5–0.7 s.
* The repeated coins-into-palm (196 s) is replaced by a coin passing hand to hand (`c33d39ad`), then the real frog sitting in an open palm (`812ea34b`).

**Mush is cut or replaced.**
* The 47–49.5 s needle-eye insert becomes the real camel herd full frame, then a vector needle whose eye NARROWS as the camel tries it, then camels at a trough.
* The 132 s fog is cut to 0.44 s, followed by the sharp kettle boiling over.
* The 141 s top-hat backs are cut to 0.77 s, followed by his cuffed hands toying with money (`eb89b8cc`).
* The 151 s amber hand is replaced by gems and coins scattering (`7a6ff37f`, 640x480).
* The 156.5 s coin bokeh is replaced by the coin die held to the light (`5d3164d0`).
* The 159 s gold-heap blur is replaced by the white-hot pour (`a725e070`).

**Needle's-eye composites are down to two.** One is at 7.8 s. The other is at 190–193 s, where the eye now visibly NARROWS (`widen` < 0) while the camels grow.

**A more sinister Oracle in the wides.** At 11.2 s and 115.3 s a new `oracle_wide` renders in two passes. The bust is drawn hooded (raise −20), with a flat menace brow, head tilt (roll .14) and a 3/4 yaw. It is then sunk into a hard top-down shadow (γ 2.4 × a bottom-lit ramp), so the face goes dark, and the opaque gold/white lenses are composited back on top as the only light. He is smaller in frame. The shadow wall (102 s, 117.5 s) now pushes in.

**A less cute frog.** The smile is driven by heat (`smile = .85 − 2.2·heat`). It is flat by heat .4 and turns down at the boil, with no blush. At 205.6 s the REAL frog's eye (`b6ba55d2`) is double-exposed with the boiling surface as it pushes in.

**Holds are trimmed.** Each of these is now split on a measured onset:
* clerks: 88b6baf2, then typist's fingers
* crowd: replaced by c2a64396, then 15241122
* top hats: 98fd564a, then 3be7470b (HD)
* widow: wide offer, then close on the two coins slipping (1.25 s each)
* coin: 0.63 s, then the gold eagle proof
* crematorium: 0.75 s, then the empty parlour-car chair

Also split: NYSE, office, timeclock, factory, board room, stock certificate, the chorus line, the freight and every diptych over 1.3 s. The only shot over 2.5 s is the Act VI CRT, which cuts inside itself on every onset.

**Type artifact fixed.** The partial-string beam head is now a tall bar cursor, not a dot. "A S|" can no longer read as "A." or a bulleted list.

**The opening hold (5–8 s) moves.** The vector camel walks at the needle as the needle closes, and a real caravan flashes at 7.14 s.

**Still weak.**
* Mean shot length is 1.25 s in the first half and 1.30 s for 115–215 s. The second half escalates through density (monitor walls, the burner and frog arc, the brand barrage, the drain, the Act VI flashes on every onset), not through a shorter average cut.
* The cast Oracle in the wides is darker and hooded, but the drawn grin is still visible in the shadow. cast.py is being revised concurrently.
* The 0–4 s boot is still sparse by design (−30 dB intro).
* Act II lyric alignment is still approximate, because cues.json leaves 31.7–75.3 s untimed.
* Rights are unverified, and several sources are post-1990.
* This was judged from strips and 2 fps frame sheets, not a real-time viewing.
