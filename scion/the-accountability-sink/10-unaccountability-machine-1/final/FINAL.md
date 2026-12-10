# 10 · The Unaccountability Machine (1): FINAL

* **File:** `final/out/final.mp4`. It runs 278.21 s (the whole song, 0 → end) at 1280×720 and 24 fps. Video is H.264 at crf 23. Audio is the **unaltered master** `.masters/10.ogg`, muxed as AAC 192k with no edit, fade or offset. The file is 77 MB.
* **Code:**
  * `final/final.py` renders the film and is re-runnable: `python3 final.py`, `--still t1,t2`, or `--frames a:b`.
  * `final/house.py` builds the dollhouse.
  * `final/clips.py` fetches and trims the archive.
  * `final/measure.py` measures the onsets of the master.
  * `final/ledger.py` writes the source ledger.
  * `final/strip.py` makes the 1 fps strips.
* **Strips:** `final/final-strip.jpg` (0:00–2:18) and `final/final-strip-2.jpg` (2:19–4:37), at 1 fps.
* **Ledger:** `final/source-ledger.json` lists 70 archival clips. Each entry gives the id, URL, title, year, source in/out and resolution, plus the song seconds where the clip is visible and how long it is shown large.

## Medium and palette (brief: REBUILD, dollhouse pastels)

The film is a **six-storey cutaway dollhouse** drawn in code. It has two rooms per floor around a zig-zag stairwell. A glass **pipe stack** on the right carries blame down to one **basement sink**, next to a septic tank. A glass **cash riser** on the left carries coins up to one **gold cup** on the roof ridge. Above the roof hangs the **control bar**, and every marionette's strings run to it. His hand holds the bar.

The palette is pastel: rose, peach, mint, butter, baby blue and lilac wallpapers, a pink clapboard façade, and a street of little pastel houses on either side. The sky turns from night to day, then cold, dusk, storm, and back to night. Nothing is sepia.

Archive appears **only inside the house's own TVs, gilt portraits, curtained windows and a basement porthole**, at 2× or less. Black-and-white clips are duotoned into each room's pastel, and scanlines are added past 1.5×.

The rooms, one subsidiary floor each:

| floor | left room | right room |
|---|---|---|
| 6 | **OMAHA**: the empty chairman's office. The leather chair is empty, with a Cherry Coke can, glasses and a newspaper on the desk, a thermostat, and a window onto stand-ins seen from behind. | Boardroom: ticker, board meeting. |
| 5 | Counting room | Vault |
| 4 | Railroad: a toy train and a streamliner window | Rail crew |
| 3 | Insurance typing pool | Claims: clocks, hourglass |
| 2 | Candy (See's category) | Soda / burger / Dairy Queen |
| 1 | Factory (batteries, bobbins) | Time clock and factory gate |

The marionettes are wooden dolls built from a 6-part skeleton. Their mode follows the act: slack → rise → work → shiver (cold) → blame (pointing) → thrash (chaos) → hang → collapse → dance.

## Acts (song time)

| # | span | act | turn |
|---|---|---|---|
| I | 0:00–0:15 | **Lights in the dollhouse.** Night. The shut pink façade carries the Oracle's moon-shadow, and its lenses flare. Windows light up floor by floor on "The unaccountability machine". On the three "this a sink!" scratches (2.9 / 6.54 / 9.72) the façade swings open on its hinge in three jolts. The bar is lifted by his hand at 12–14 s, and the strings snap the slack puppets upright. | reveal |
| II | 0:15–0:38 | **Three hundred thousand moving parts.** Tour of the floors on onsets, with workers and corporate film on the room TVs. The empty office and its traces sit under "My brother, let me think". "Septic tank" goes to the basement and the porthole (outflow). On "flushed away" (31.6) the camera **follows the first buck** from the boardroom down the glass stack to the sink, then to the drain swirl in the porthole. | scale (house → pipe) |
| III | 0:38–1:03 | **Delegation: his presence.** "We delegate…": his silhouette from behind at the window, with the Cherry Coke. "abdication!": his hand yanks the bar. "empire's compensation": coins slide into his palm; counting room; coins ride the riser to the cup. His shadow covers the workers on the wall, and the lenses blaze. "A king…": the Oracle bust from below, hard underlight, opaque gold lenses. "throne": the empty chair. "crown": the cup, then the lenses fill the frame and flare. The buck tumbles one floor per beat. | medium (house → cut-paper Oracle) |
| IV | 1:03–1:23 | **Railroad / grievance / reputation.** Toy train and streamliner, with coins up the riser. "Grievance": the camera **follows the buck handed down** rail crew → insurance → soda → factory. The factory gate on the TV. "Stock goes up": the digits climb. "Warren's reputation": **the cosy MASK** (front, smiling). "System breaks down": the mask drops to ticker lenses, the lights flicker, every puppet points at the next, and the buck plunges down the stack. | POV (follow-cam) |
| V | 1:23–1:53 | **The heating pot.** The quiet goes to the basement stove: the Frog, then his hand **stroking the pot lid** under a lamp. In the soul-sample section the cutting is every 4 beats, then every 2 beats from 104 s. Room portraits fill with **money shots**, cut hard against **his hand turning the burner up a notch** (each notch higher) and the frog reddening. | medium + rhythm |
| VI | 1:53–2:18 | **Thermostat → the scale reveal (midpoint).** The house goes ice-blue room by room and the puppets shiver. Only the chairman's thermostat glows gold. TVs show floods and rows of clerks. "Congratulations, Warren": the camera pulls back and **the Oracle is a giant behind the dollhouse**: underlit, ticker lenses, his hand holding the rig. On "mathematics" the lenses go white and flare. Then the ticker lenses fill the frame, the burner goes up two clicks, and the frog boils. | **scale** |
| VII | 2:18–2:31 | **Buck down, bucks up (peak).** Every room passes its buck at once, by stairs and pipe. A whip down with the bucks, then up the riser with the coins. "Only Omaha gets the cup": the cup overflows and coins spill down the roof. The giant's gold lenses flare on onsets, and the burner goes to high. | intensity |
| VIII | 2:31–2:58 | **Forever.** Dusk. The office newspaper, then his back at the window with the paper. Stopped clock and ticker tape. "Six feet of real estate": a coffin-shaped pit opens under the basement, and little houses show on the TVs. "The chairman passed away…" starts **the chaos**: storm sky, the house shaking, a buck relay through every room twice, thrashing puppets. On "subsidiaries passed the cash" **the sink overflows** and the flood starts rising. | weather / flood |
| IX | 2:58–3:11 | **Destination.** Coins torrent up through the flooding house. TVs show money, with static bursts. The cup is overflowing, and the water is at the third floor. | — |
| X | 3:11–3:36 | **The inscription.** "What should we write?": the façade swings shut. GREAT INVESTOR / FINANCIAL INNOVATOR / LEGENDARY CAPITAL ALLOCATOR gild into the gable plaque, each in a new framing. On "No." the gilt is scraped off in gold dust. The quiet trough (−34 dB) is a dark house whose floors go out top to bottom. Then his back at the window, a descent of the stairwell, the empty rocking chair in silhouette, his hand on the lid, and the frog at a boil, still smiling. | reveal (façade as headstone) |
| XI | 3:36–4:14 | **HERE LIES / the puppet show.** Three carved strikes (215.67 / 217.23 / 220.35), each with a flash and shake: the plaque; the whole façade as a headstone; the pull-back to the house as a grave marker. The name line stays **empty**. "Ev-ev-" opens the façade; "puppet show" (223.88) snaps every string **slack**, then he yanks and the house **dances**. The movements: dancing floors → TVs (1939 marionette stage, sales-convention chorus line, Frigidaire dancers, acrobats on wires, money) → **the giant puppeteer** and his shadow over the workers → burner on high. The flood rises to the top floors. | climax |
| XII | 4:14–4:38 | **Down the drain.** The sink from above: a coin, the frog and a little house circle into the drain. The house drains, dark and still. The empty chair rocks. The cup glints alone. His long fingers close round the Cherry Coke. The chairman's office goes dark with the lamp (black at 277.2, last audio 277.6). | coda |

The second half is more intense than the first. It has the giant reveal, the cold, the flood, a shaking house, the storm sky, cuts every 0.6–1.2 s in chaos and the show, saturation lift and exposure kicks on onsets.

## Motifs and cast used

* **The Frog in the heating pot** (cast `frog`): basement stove; quiet at 1:25; heat ladder 1:31–1:52; boiling at 2:16, 3:33 and 3:56–4:11. It goes down the drain at 4:15.
* **The Oracle, sinister:** never a real face.
  * The moon-shadow with flaring lenses on the façade (0:00–0:09).
  * The silhouette from behind at the window, with the coke or the paper (`oracle_desk`).
  * The bust from below with underlight and opaque gold, ticker or white lenses. Its flare lands on onsets.
  * The cosy MASK, used once on "reputation".
  * The **giant behind the dollhouse** holding the rig (2:07–2:10, 2:27–2:28, 4:03–4:05).
  * His shadow huge over the walking workers (0:49, 4:01, 4:06).
  * Hands: on the rig bar, coins into the palm, stroking the lid, the burner notch, the Cherry Coke.
  * Traces: Cherry Coke can, glasses, newspaper and the empty chair in the office; the rocking chair.
* **Sink / water:** the basement sink where all pipes meet, the septic tank, the porthole (outflow, drain swirl, drain abyss, penstock, faucet, basin), the flood, and the top-down sink drain (cast `sink`).
* **Workers:** the marionettes, plus archive in the room TVs: factory gate, time clock, typing pool, clerks, rows, TV line, rail gang, sledge, lathe, bobbins.
* **Business stock:** board meeting, division superintendent, ticker, climbing digits, quote board, Chevrolet sales-convention chorus line, Frigidaire finale.
* **Brands (category stand-ins, plus real DQ and Coca-Cola):** Dairy Queen intermission ad, Coca-Cola billboard, burger ad, See's-category chocolates, marching batteries (Duracell category), streamliner and freight (BNSF category), tract houses and trailer (Clayton category), jewels (Borsheims category).
* **Little houses:** the street either side of the dollhouse, the little-house clips during "six feet of real estate", and the tiny house down the drain.
* **Clocks:** racing clock, stopped clock, hourglass, time clock.

## Money shots (on screen large, from the library)

The seconds below count time on screen at TV width over 300 px. The source ledger has the exact spans.

1. `b7c2d9ea` *Golden Gate City*: mint men over a hand-cart of bullion (5.5 s large).
2. `f221f77a` *Inside the Fed*: bricks of banknotes on a conveyor into the vault (4.8 s).
3. `c7589243` gold ingots heaped in an iron-bound chest (2.6 s).
4. `43c87583` *Where the Bankers Bank*: clerks heap a counting table with cash (2.5 s).
5. `db558592` *Using the Bank*: the colossal round vault door (1.8 s).
6. `5b5fe38d` *The Money Story*: a hand plunges into golden coins (1.8 s).
7. `72581186` 1920 HD palace staircase (1.5 s).
8. `623e9711` a mountain of silver coins (1.5 s).
9. `4c951b23` the HD vault hatch with a tiny figure (1.5 s).

The money montage also shows smaller cuts: `e5836bb8` uncut $100 sheets, `6f4290de` silver-dollar bin, `7a4f7c1d` island castle, `99084d6e` limousine, `eb89b8cc` French-cuffed hands, `47af3fa7` ingot racks, `8d13b8fc` coin cascade, `325aa49a` yacht, `f036a407` NYSE, `8ffeee5d` banquet table, `cde15650` jewels, `9259a269` bank hall, `1dccd3c3` safe wheel and `91eea98b` molten silver.

## Lyric typography (text of record only)

* GREAT INVESTOR, FINANCIAL INNOVATOR and LEGENDARY CAPITAL ALLOCATOR, gilt on the gable plaque, then scraped.
* HERE LIES, carved three times, with the name line left empty.

No other on-screen words are added. The diegetic text inside archive clips (bank signs, ad billboards, DQ) and the cast's ticker-lens numbers are obviously invented, as the cast specifies.

## Cut list

Measured cuts: `measure.py` runs librosa onset detection on the master (hop 256) and finds 1031 onsets. Lyric times come from `cues.json`, snapped to the strongest onset within ±0.18 s.

The untimed lines (H1–H3, P) use the reel and look-test measurements (215.81 / 217.29 / 220.36 / 223.89), snapped to onsets. A human should confirm them.

Shots longer than 3 s while the music is up are split on their strongest middle onset (`_split_long`). The only shots over 2.6 s are in the quiet intro (−28 to −36 dB), the −43 dB trough, the −28 to −38 dB outro, and five 2.6–2.9 s camera moves.

Each row gives the start (s), the length (s) and the shot. `house` is a dollhouse camera move. `follow` rides the buck. `giant` is the Oracle behind the house. `cast:*` is a cut-paper cast scene. `tv=` overrides what plays on a screen.

| t0 | dur | shot |
|---|---|---|
| 0.00 | 2.90 | house |
| 2.90 | 3.64 | house |
| 6.54 | 3.18 | house |
| 9.72 | 2.48 | house |
| 12.20 | 2.89 | house |
| 15.09 | 2.49 | house |
| 17.58 | 2.46 | house |
| 20.04 | 1.96 | house |
| 22.00 | 1.64 | house |
| 23.64 | 1.56 | house |
| 25.19 | 0.79 | house |
| 25.98 | 1.54 | house |
| 27.53 | 1.51 | house tv=0C:outflow |
| 29.04 | 2.36 | house |
| 31.40 | 2.35 | follow |
| 33.75 | 1.65 | follow |
| 35.40 | 1.50 | house |
| 36.90 | 1.32 | house tv=0C:drainswirl |
| 38.22 | 2.18 | cast:desk |
| 40.40 | 1.44 | house |
| 41.84 | 2.16 | cast:palm |
| 44.00 | 1.62 | house |
| 45.62 | 1.78 | house |
| 47.40 | 1.90 | house |
| 49.30 | 1.36 | cast:shadow |
| 50.65 | 2.72 | cast:oracle |
| 53.37 | 1.78 | house |
| 55.15 | 1.15 | house tv=6L:emptychair |
| 56.30 | 1.60 | house |
| 57.90 | 1.40 | cast:oracle |
| 59.30 | 1.66 | follow |
| 60.95 | 1.95 | follow |
| 62.90 | 1.94 | house |
| 64.84 | 2.91 | house tv=4L:streamliner |
| 67.76 | 2.15 | follow |
| 69.90 | 2.25 | follow |
| 72.16 | 1.51 | house tv=1R:gate |
| 73.67 | 1.68 | house |
| 75.35 | 1.65 | house tv=6R:digits |
| 77.00 | 2.28 | cast:oracle |
| 79.28 | 1.43 | cast:oracle |
| 80.71 | 2.05 | follow |
| 82.76 | 2.24 | house |
| 85.00 | 2.30 | cast:frog |
| 87.30 | 2.24 | cast:stroke |
| 89.54 | 1.56 | house tv=5R:vaultdoor |
| 91.09 | 1.54 | cast:burner |
| 92.64 | 1.56 | house tv=5L:cashbelt |
| 94.19 | 1.57 | cast:frog |
| 95.76 | 1.56 | house tv=6R:palace |
| 97.31 | 1.54 | cast:burner |
| 98.86 | 1.56 | house tv=3R:coinheap |
| 100.42 | 1.57 | house tv=2L:bullioncart |
| 101.98 | 1.56 | house tv=4L:vaulthatch |
| 103.54 | 1.54 | cast:burner |
| 105.08 | 0.78 | house tv=1R:castle |
| 105.86 | 0.78 | cast:frog |
| 106.64 | 0.77 | house tv=2R:ingotrack |
| 107.40 | 0.79 | cast:burner |
| 108.19 | 0.78 | house tv=6L:goldchest |
| 108.97 | 0.78 | house tv=5R:silverbin |
| 109.75 | 0.78 | house tv=5L:limo |
| 110.53 | 0.77 | cast:burner |
| 111.29 | 0.78 | house tv=6R:cufflinks |
| 112.07 | 0.96 | cast:frog |
| 113.03 | 1.94 | house |
| 114.97 | 1.78 | house |
| 116.75 | 2.25 | house |
| 119.00 | 2.84 | house |
| 121.85 | 1.70 | house |
| 123.54 | 1.76 | house |
| 125.31 | 1.74 | house |
| 127.05 | 2.53 | giant |
| 129.58 | 1.75 | giant |
| 131.33 | 2.27 | cast:oracle |
| 133.60 | 2.00 | cast:burner |
| 135.60 | 1.95 | cast:frog |
| 137.56 | 2.66 | house |
| 140.21 | 2.00 | house |
| 142.21 | 1.37 | house |
| 143.58 | 1.74 | house |
| 145.32 | 1.56 | house |
| 146.88 | 1.94 | giant |
| 148.82 | 1.79 | cast:burner |
| 150.62 | 2.54 | house |
| 153.16 | 1.88 | house |
| 155.04 | 2.06 | cast:desk |
| 157.10 | 1.63 | house tv=3R:stopclock |
| 158.73 | 1.74 | house tv=6R:tape |
| 160.47 | 2.33 | house |
| 162.81 | 2.67 | house tv=1L:littlehouse |
| 165.48 | 1.99 | house |
| 167.47 | 1.52 | house |
| 169.00 | 1.60 | house tv=6R:gate |
| 170.60 | 1.16 | follow |
| 171.76 | 1.16 | house |
| 172.92 | 1.74 | house |
| 174.66 | 1.77 | house |
| 176.43 | 1.56 | house tv=3L:clerks |
| 177.98 | 1.94 | house |
| 179.92 | 1.56 | house tv=5L:countroom |
| 181.48 | 1.54 | house |
| 183.02 | 1.55 | house |
| 184.57 | 1.56 | house |
| 186.13 | 1.95 | house |
| 188.08 | 2.73 | house tv=4L:bullioncart |
| 190.81 | 2.19 | house |
| 193.00 | 1.36 | house |
| 194.36 | 1.92 | house |
| 196.28 | 1.60 | house |
| 197.88 | 1.30 | house |
| 199.18 | 2.60 | house |
| 201.78 | 2.40 | cast:desk |
| 204.18 | 1.78 | house |
| 205.96 | 1.64 | house |
| 207.60 | 2.60 | cast:chair |
| 210.20 | 2.40 | cast:stroke |
| 212.60 | 3.07 | cast:frog |
| 215.67 | 1.57 | house |
| 217.23 | 1.54 | house |
| 218.78 | 1.57 | house |
| 220.35 | 1.55 | house |
| 221.90 | 1.97 | house |
| 223.88 | 0.90 | house |
| 224.78 | 0.62 | house |
| 225.40 | 0.98 | house |
| 226.37 | 1.36 | house |
| 227.73 | 1.17 | house |
| 228.90 | 0.77 | house |
| 229.67 | 0.97 | house |
| 230.64 | 0.97 | house |
| 231.62 | 1.16 | house |
| 232.78 | 0.97 | house tv=1R:goldchest |
| 233.75 | 0.96 | house tv=4L:cashbelt |
| 234.72 | 0.79 | house tv=2L:frigidaire |
| 235.51 | 1.35 | cast:frog tv=6R:dq |
| 236.85 | 0.98 | house tv=4R:bullioncart |
| 237.83 | 0.66 | house tv=2R:handcoins |
| 238.49 | 1.48 | house tv=5L:pegasus |
| 239.97 | 1.18 | cast:frog tv=3L:acro |
| 241.15 | 0.77 | cast:shadow |
| 241.92 | 0.99 | house |
| 242.90 | 0.75 | giant |
| 243.66 | 0.78 | cast:shadow |
| 244.44 | 0.78 | house |
| 245.21 | 0.99 | giant |
| 246.20 | 0.96 | cast:shadow |
| 247.16 | 0.78 | house |
| 247.94 | 1.36 | house |
| 249.30 | 0.98 | follow |
| 250.28 | 0.78 | house |
| 251.05 | 1.36 | cast:burner |
| 252.41 | 0.97 | house |
| 253.39 | 0.80 | follow |
| 254.19 | 2.69 | cast:sink |
| 256.88 | 2.81 | cast:sink |
| 259.69 | 2.63 | house |
| 262.32 | 1.87 | house |
| 264.19 | 2.00 | cast:chair |
| 266.19 | 2.00 | house |
| 268.19 | 2.20 | house |
| 270.39 | 2.30 | cast:handcan |
| 272.69 | 3.12 | house |
| 275.81 | 3.41 | house |

## Watching it (self-critique, from the 1 fps strips and full frames at the turns)

* **Fixed after the first full render:**
  * The giant was hidden behind the roof. He now looms above the house, and his arm enters from the right holding the rig.
  * HERE LIES overflowed the façade. It is now sized to fit.
  * Two empty-basement holds (0:26–0:28, 0:35–0:37) now show the porthole archive of drains.
  * The 3.3 s cup hold before "king" is now split with the Oracle's shadow over the workers.
  * The cold wide is split with a shivering room.
  * The pale-background silhouettes now sit on a pink-to-plum glow.
  * The murky submerged ending now drains before the coda.
  * Every long shot is split on an onset.
* **Honest weak points:**
  * The marionettes are small in the wide shots. They read as dolls, not characters.
  * The archive is 320×240 inside the rooms. It is never over 2× full size, but it is soft.
  * The silhouette at the window (`oracle_desk`) is used three times: coke, paper, coke.
  * The giant-Oracle composite is flat cut paper over the night sky, with no cast shadow onto the house.
  * The H1–H3 / P timings are measured but low-confidence, and need a human check.
  * Rights for every clip are unverified (see the ledger).
* **Hard line:** every library clip carries the library's caricature sweep. I checked the three non-library clips at 1 fps myself:
  * `3d112400`, the Medicus 1939 Pegasus marionette stage (animals and a winged horse);
  * `a0786004`, the *Berlin* 1927 acrobats on wires.

  The Medicus Reel 3 marionette stage (`016b2487`) was fetched but **not used**, because its small dolls could not be cleared at that resolution. No face of Buffett appears anywhere, no quotation is put in his mouth, and no document or news item is imitated.

---

## Repair (after the critic's verdict, saved as `final/WATCH.json`)

The re-render is `final/out/final.mp4`: 278.21 s, 1280×720, 24 fps, H.264 at crf 22, 107 MB, with the unaltered master muxed as AAC. There are 190 shots. The strips are rebuilt as `final-strip.jpg` and `final-strip-2.jpg`, and the ledger is regenerated as `source-ledger.json` with 62 clips. That count is down from 70 because `goldchest` was dropped and fewer TV fills are visible. Every clip now carries `seconds_full_frame`. The tables above describe the first cut. This section and the cut list below replace them where they disagree.

### Must-fixes, at the root

1. **Money shots are now full frame.** A new shot kind, `full`, has the camera **punch through the TV or portrait glass** (0.15–0.2 s crash zoom with motion blur). The archive then plays full frame: a 16:9 crop with heavy grain and scanlines to hide the 320×240 source, a slow push and gate weave. B&W money is duotoned gilt (plum to gold), and B&W workers are duotoned cold steel-blue.
   * **Soul section (1:29–1:53):** the montage is now full-frame money (bullion cart, cash belt, coin heap, vault door, hand in coins, gold bars, palace, limousine, counting room) slammed against full-frame workers (factory, gate, typing pool) and the burner and frog cut-ins.
   * **More full frames elsewhere:** the counting room (0:44), the streamliner (1:06), the quote board and racing clock (2:35, 2:38), the little house (2:42), money in Destination (3:00, 3:07), and the show (3:54–3:59: Pegasus marionette stage, Chevrolet chorus line, Frigidaire, acrobats, palace).
   * **Total:** 10 genuine money clips play full frame. The `goldchest` clip is removed entirely, since it was flagged for a human look.
2. **The buck is a greenback.** It is a green bill with a cream border, a dark-green oval and a drawn `$`. It is never smaller than about 34 px on screen, flutters but never flips, and moving bucks get a soft highlight and a yellow-green motion trail. It no longer reads as a flag.
3. **Peak (2:17.6–2:30.6): new camera grammar.**
   * A crash zoom into the boardroom on "the buck gets passed".
   * Four close follow-cams, 460–640 units wide, each riding a different room's bill down the pipe or stairs, with motion blur and alternating dutch roll.
   * A whip pan down the stairwell full of bills.
   * On "down", the camera **falls with one bill down the glass stack into the sink**, rolling to 14°.
   * A whip back up the riser with the coins, then the cup tipping as it overflows.
   * The giant jerks the whole house, then the burner on high and the boiling frog.

   **Chaos (2:45–2:58):**
   * A visible storm: rain streaks, lightning bolts and sky flashes on strong onsets.
   * Every shot tilts (±5–8° roll plus roll kicks on hits). Marionettes are yanked off their feet on each hit.
   * One in three **strings snap**: the puppet drops slack and the string's end dangles from the bar.
   * The roof under lightning, the sink overflowing, and cold full-frame worker cuts.
4. **"Puppet show" (3:43.88).**
   * The scratch lands on a **close-up of the typing pool as every head drops**. Then **the yank**: a 0.2 s crash zoom from the wide house up into his hand on the bar, with the bar jerking.
   * The dance never reuses a framing. It moves through:
     * a low-angle whip tilt from the basement up through every floor;
     * dutch-angled room close-ups;
     * the full-frame show and money cut against the boiling frog;
     * the giant with the house jerking on the rig;
     * **his POV down the rig** (huge hand in the foreground, the roof below);
     * the shadow's hand reaching over the workers;
     * the lens filling the soda-fountain window;
     * flood rooms, follows and the burner on high.
   * Flood opacity drops from 0.45 to 0.24, so the TVs stay legible.
5. **Midpoint (1:53–2:07).** The cold now reads in about 6 s:
   * Frost creeps in from each room's corners, crystalline, everywhere except the chairman's warm office.
   * Breath puffs rise over every marionette, and the shiver is three times bigger: hugging, chattering, shaking.
   * At 1:56.4 the thermostat is a **big glowing cut-paper close-up**. His hand turns it up one notch per onset, while frost rims the frame.
   * At 1:59.6 comes a new angle **from inside the rail room, looking out of its window at his gold lens filling it**.

   The giant reveal now starts at 2:01.9 ("colder"), not 2:07. It is a three-step pull-back as he looms behind the house, then the full scale on "Congratulations, Warren".
6. **Repeats removed or made to reveal something new.**
   * **The office chair:**
     * 0:20 is the first look at the office.
     * 0:53 is now *his shadow falling across the empty throne*.
     * 0:55.5 is a trace close-up of the can and glasses.
     * 2:31.9 is the newspaper on the desk.
     * 4:32 is the wide office before the lamp-out.
   * **The silhouette:**
     * 0:38: the coke.
     * 2:33: the paper, and **he turns his head**.
     * 3:22: a tighter framing where his head turns back to the window.
   * **The shadow over the workers:** once (0:49). In the show it is replaced by the **shadow's hand reaching out over them**.
   * **The cup:**
     * 0:47: plain.
     * 0:56: the crown tilting.
     * 2:25: overflowing and tipping.
     * 3:05: in the storm.
     * 4:24: alone in the dark.
   * **The rocking chair:** it rocks at 3:28. At 4:22 it **rocks and stops**.
7. **Long holds.** `_split_long` now splits any shot over 2.5 s with a mean level above −31 dB, and any shot over 3.4 s anywhere, on its strongest middle onset. The second piece is reframed: tighter house, tighter follow, a re-zoomed cast scene, a later clip offset, or a tighter giant. Every hold the critic listed is gone. The bust is split with a push into the gold lens, the railroad becomes the full-frame streamliner, the coffin pit gets a crash zoom, and the long wide at "puppet show" is replaced.

   The only shots over 2.5 s left are in near-silence: the trough wide at 3:19 (2.6 s), the chair at 3:28 (2.7 s), the frog at 4:27.6 (2.5 s), and the final lamp-out (3.2 s).
8. **The giant menaces the house.**
   * His cast shadow slides over the roof and facade.
   * A cold rim light rakes the house walls.
   * On every hit the rig jerks the whole house up on its strings, and the bar lifts.
   * The window angles described above: the rail room at 1:59.6 and the soda fountain in the show.
9. **The marionettes are characters.** Each floor has its own silhouette:
   * the board: top hats, red ties;
   * counting and vault: green eyeshades and sleeve garters;
   * rail: striped engineer caps and bandanas;
   * insurance: bobbed hair and specs;
   * claims: bowlers;
   * candy and soda: paper hats and aprons;
   * factory: flat caps and leather aprons;
   * the clock room: hard hats.

   Gestures differ by job: typists and counters tap fast, rail and factory hands swing hammers or levers, the board points down at the floor below. Faces go from painted smile to blank, then to worried brows and a frown, as the heat rises and in each crisis. The **blame gesture is shown big**: a close-up at 1:20 of the typists jabbing accusing fingers at each other, with roll kicks. Dimmed rooms tint the puppets the same night-blue as the walls, so no face ever reads as a different skin tone. There are no white-ringed eyes and no gaping mouths.
10. **Typography.** Every epitaph is framed so the plaque fills about 55% of the frame width. The plaque ground turns dark plum, the gilt has a dark outline and drop shadow, and text auto-fits (LEGENDARY CAPITAL / ALLOCATOR on two lines). HERE LIES strike 3 holds big for its first beat, then pulls back. The H1/H2/H3/P times (215.67 / 217.23 / 220.35 / 223.88) still need a human to confirm them.
11. **Coda.** From 4:19 the floors **black out one by one**, top to bottom, at 0.33 s steps, and the exterior darkens. Only the chairman's office stays lit. Then the chair stops, the cup glints alone, his fingers close round the Coke, the boiled frog, the dark house with one lit window, and the office. The lamp goes out on the 276.35 onset.

### Content check

* I made a full-size contact sheet of every full-frame clip, two frames each (`countroom streamliner bullioncart factory cashbelt coinheap vaultdoor gate handcoins goldbars palace limo typing quoteboard racingclock littlehouse clerks pegasus chevy frigidaire acro`). It shows no racist caricature.
* `goldchest` is gone.
* The Pegasus stage shows only a winged horse and small stage figures.

### Repair cut list (t0 s | dur s | shot)

| t0 | dur | shot |
|---|---|---|
| 0.00 | 1.45 | house  |
| 1.45 | 1.45 | house  |
| 2.90 | 2.08 | house  |
| 4.98 | 1.56 | house crash |
| 6.54 | 1.93 | house  |
| 8.47 | 1.25 | house  |
| 9.72 | 1.48 | house  |
| 11.20 | 1.56 | house  |
| 12.76 | 1.54 | house  |
| 14.30 | 0.79 | house crash |
| 15.09 | 2.49 | house  |
| 17.58 | 2.46 | house  |
| 20.04 | 1.96 | house  |
| 22.00 | 1.64 | house  |
| 23.64 | 1.56 | house  |
| 25.19 | 0.79 | house  |
| 25.98 | 1.54 | house  |
| 27.53 | 1.51 | house tv |
| 29.04 | 2.36 | house  |
| 31.40 | 2.20 | follow 6R mblur |
| 33.60 | 1.80 | follow 6R mblur |
| 35.40 | 1.50 | house  |
| 36.90 | 1.32 | house tv |
| 38.22 | 2.18 | cast:desk  |
| 40.40 | 1.44 | house  |
| 41.84 | 2.16 | cast:palm  |
| 44.00 | 1.62 | FULL countroom (punch from 5L)  |
| 45.62 | 2.11 | house mblur |
| 47.73 | 1.57 | house  |
| 49.30 | 1.35 | cast:shadow  |
| 50.65 | 1.37 | cast:oracle  |
| 52.02 | 1.35 | cast:oracle  |
| 53.37 | 2.15 | house  |
| 55.52 | 0.78 | house  |
| 56.30 | 1.55 | house roll |
| 57.85 | 1.74 | cast:oracle  |
| 59.59 | 1.76 | follow mblur |
| 61.35 | 1.55 | follow mblur |
| 62.90 | 1.94 | house  |
| 64.84 | 1.56 | house tv |
| 66.40 | 1.36 | FULL streamliner (punch from 4L)  |
| 67.76 | 2.24 | follow mblur |
| 70.00 | 2.16 | follow mblur |
| 72.16 | 1.51 | house tv |
| 73.67 | 1.68 | house  |
| 75.35 | 1.65 | house tv |
| 77.00 | 2.28 | cast:oracle  |
| 79.28 | 0.97 | cast:oracle  |
| 80.25 | 1.30 | house roll_hits |
| 81.55 | 1.21 | follow mblur |
| 82.76 | 2.24 | house  |
| 85.00 | 2.30 | cast:frog  |
| 87.30 | 2.24 | cast:stroke  |
| 89.54 | 1.56 | FULL bullioncart (punch from 5R)  |
| 91.09 | 1.54 | cast:burner  |
| 92.64 | 1.56 | FULL factory  |
| 94.19 | 1.57 | cast:frog  |
| 95.76 | 1.56 | FULL cashbelt  |
| 97.31 | 1.54 | cast:burner  |
| 98.86 | 1.56 | FULL coinheap (punch from 6R)  |
| 100.42 | 1.57 | FULL countroom  |
| 101.98 | 1.56 | FULL vaultdoor (punch from 2L)  |
| 103.54 | 1.54 | cast:burner  |
| 105.08 | 0.78 | FULL gate  |
| 105.86 | 0.78 | cast:frog  |
| 106.64 | 0.77 | FULL handcoins  |
| 107.40 | 0.79 | cast:burner  |
| 108.19 | 0.78 | FULL goldbars  |
| 108.97 | 0.78 | FULL palace  |
| 109.75 | 0.78 | FULL limo  |
| 110.53 | 0.77 | cast:burner  |
| 111.29 | 0.78 | FULL typing  |
| 112.07 | 0.96 | cast:frog  |
| 113.03 | 1.94 | house  |
| 114.97 | 1.41 | house tv |
| 116.38 | 2.24 | thermostat close-up  |
| 118.62 | 0.94 | house  |
| 119.56 | 2.29 | lens at the window 4L  |
| 121.85 | 1.56 | giant  |
| 123.41 | 1.90 | giant  |
| 125.31 | 1.74 | giant  |
| 127.05 | 1.55 | giant  |
| 128.60 | 0.98 | giant  |
| 129.58 | 1.75 | giant  |
| 131.33 | 2.27 | cast:oracle  |
| 133.60 | 2.00 | cast:burner  |
| 135.60 | 1.95 | cast:frog  |
| 137.56 | 0.78 | house crash mblur roll_hits |
| 138.33 | 0.65 | follow 6R mblur roll |
| 138.98 | 0.51 | follow 5L mblur roll |
| 139.49 | 0.90 | follow 4R mblur roll |
| 140.39 | 0.66 | follow 3L mblur roll |
| 141.05 | 1.16 | house whip mblur roll_hits |
| 142.21 | 1.56 | follow 6R mblur roll |
| 143.77 | 1.55 | house whip mblur roll |
| 145.32 | 1.94 | house roll |
| 147.26 | 1.56 | giant  |
| 148.82 | 0.77 | cast:burner  |
| 149.59 | 1.03 | cast:frog  |
| 150.62 | 1.31 | house  |
| 151.93 | 1.23 | house  |
| 153.16 | 1.88 | cast:desk  |
| 155.04 | 2.06 | FULL quoteboard (punch from 6R)  |
| 157.10 | 1.05 | house tv |
| 158.15 | 2.32 | FULL racingclock  |
| 160.47 | 0.78 | house crash |
| 161.25 | 1.56 | house  |
| 162.81 | 1.37 | FULL littlehouse (punch from 1L)  |
| 164.18 | 1.30 | house crash mblur |
| 165.48 | 0.65 | house roll roll_hits |
| 166.13 | 0.95 | follow mblur roll |
| 167.08 | 1.92 | house roll |
| 169.00 | 1.18 | house roll roll_hits |
| 170.18 | 1.58 | FULL clerks  |
| 171.76 | 0.78 | house roll roll_hits |
| 172.54 | 1.16 | house roll roll_hits |
| 173.70 | 0.96 | follow mblur roll |
| 174.66 | 1.17 | house roll |
| 175.83 | 0.97 | house roll roll_hits |
| 176.81 | 1.17 | house roll |
| 177.98 | 1.94 | house mblur roll |
| 179.92 | 1.56 | FULL limo (punch from 5L)  |
| 181.48 | 1.54 | house roll |
| 183.02 | 1.55 | house roll |
| 184.57 | 1.56 | house roll |
| 186.13 | 0.97 | house mblur roll |
| 187.11 | 0.98 | FULL bullioncart (punch from 4L)  |
| 188.08 | 1.16 | house roll |
| 189.24 | 1.57 | house roll |
| 190.81 | 2.19 | house  |
| 193.00 | 1.36 | house  |
| 194.36 | 1.92 | house  |
| 196.28 | 1.60 | house  |
| 197.88 | 1.30 | house  |
| 199.18 | 2.60 | house  |
| 201.78 | 2.40 | cast:desk  |
| 204.18 | 2.16 | house  |
| 206.34 | 1.26 | house  |
| 207.60 | 1.86 | cast:chair  |
| 209.46 | 1.55 | cast:stroke  |
| 211.01 | 1.17 | cast:burner  |
| 212.18 | 1.93 | cast:frog  |
| 214.11 | 1.56 | cast:frog  |
| 215.67 | 1.57 | house  |
| 217.23 | 1.16 | house  |
| 218.40 | 1.95 | house  |
| 220.35 | 1.55 | house  |
| 221.90 | 1.97 | house  |
| 223.88 | 0.54 | house  |
| 224.42 | 0.98 | house crash mblur |
| 225.40 | 0.97 | house roll roll_hits |
| 226.37 | 1.36 | house roll |
| 227.73 | 1.17 | house roll_hits |
| 228.90 | 0.77 | house whip mblur |
| 229.67 | 0.97 | house roll |
| 230.64 | 0.97 | house roll_hits |
| 231.62 | 1.16 | house roll roll_hits |
| 232.78 | 0.97 | cast:frog  |
| 233.75 | 0.96 | FULL pegasus (punch from 1R)  |
| 234.72 | 0.79 | FULL chevy  |
| 235.51 | 1.35 | FULL frigidaire (punch from 2L)  |
| 236.85 | 0.98 | cast:frog  |
| 237.83 | 0.66 | FULL acro (punch from 4R)  |
| 238.49 | 1.48 | FULL palace  |
| 239.97 | 1.18 | giant  |
| 241.15 | 0.77 | giant  |
| 241.92 | 0.99 | house roll |
| 242.90 | 0.75 | cast:shadowhand  |
| 243.66 | 0.78 | lens at the window 2R  |
| 244.44 | 0.78 | giant  |
| 245.21 | 0.99 | giant  |
| 246.20 | 0.96 | house roll |
| 247.16 | 0.78 | house roll_hits |
| 247.94 | 1.36 | cast:burner  |
| 249.30 | 0.98 | house roll |
| 250.28 | 0.78 | follow mblur roll |
| 251.05 | 1.36 | house roll_hits |
| 252.41 | 0.97 | cast:burner  |
| 253.39 | 0.80 | house roll |
| 254.19 | 1.90 | cast:sink  |
| 256.09 | 1.57 | cast:sink  |
| 257.66 | 2.33 | house  |
| 259.99 | 2.33 | house  |
| 262.32 | 1.55 | cast:chair  |
| 263.87 | 1.56 | house  |
| 265.43 | 2.16 | cast:handcan  |
| 267.59 | 2.54 | cast:frog  |
| 270.13 | 2.30 | house  |
| 272.43 | 2.56 | house  |
| 274.99 | 3.23 | house  |