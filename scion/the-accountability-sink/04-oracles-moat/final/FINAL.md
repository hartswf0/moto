# 04 · The Oracle's Moat: final film

* **File:** `out/final.mp4`. 1280×720, 24 fps, H.264 at CRF 23, 206.29 s (4951 frames), 105.5 MB. The unaltered master `.masters/04.ogg` is muxed as AAC 256k, from 0 to 206.286 s.
* **Code:** `final.py`. It is re-runnable, and each shot is cached as a segment keyed by a hash of its spec, so an edit re-renders only the shots it touches.
  * `python3 final.py`: render and assemble.
  * `python3 final.py stills T…`: single frames.
  * `python3 final.py strip`: the watch strips.
  * `python3 final.py ledger`: the source ledger.
  * `python3 final.py cuts`: the cut list.
* **Watch strips:** `final-strip.jpg` (0–104 s) and `final-strip-2.jpg` (105–206 s), 1 fps.
* **Ledger:** `source-ledger.json` lists 72 library clips plus the Creek water plate. Rights are unverified for all of them.

## Medium and palette (brief table: leaded glass + Reiniger silhouettes, stained-glass colour)

The whole film is glass. It has four registers.

1. **The window (WIN).** This is the film's own cut-once triptych (`src/glass.py` and `src/timeline.py`), rendered through the reel's virtual camera with `reel/reel.py`, which is imported and not copied. Its timeline drives the light:
   * the struck light (28.6 s);
   * the moat flooding around the centre panel (144.2→145.1 s);
   * the glass breaking from 147.95 s;
   * the "financial saint" halo;
   * the twin on "visionary";
   * the light failing piece by piece after 197 s.
2. **Archive as light (ARC).** Every archival shot is seen *through* leaded glass.
   * The cames are cut once per shot as a Voronoi lattice and never move. The footage moves behind them (push or zoom), which keeps Tekle's rule: drama is light through still glass.
   * The luminance is gradient-mapped into jewel palettes (gold, ruby, cobalt, emerald, violet, amber, night), with a per-piece hue drift and glass streaks and bubbles.
   * The palettes change by meaning: gold for money, cobalt and emerald for workers and offices, violet for power.
   * There is no sepia anywhere.
3. **The drawn cast (CAST).** These come from `cast/cast.py`, imported live. They render in the cast's own `glass` style over a lit leaded backdrop, or as black Reiniger cut-outs (`silhouette`) against lit glass. The drawn cast animates on twos (12 fps), like Reiniger, while the light breathes at 24 fps.
4. **Lyric type (TYPE).** Two lyric-of-record lines are set as leaded-glass letters that light up left to right: "THIS IS NOT A SONG" and "SAME EMPTY PLATE".

**Shared light.** All registers share one light. The backlight breathes on the master's onset envelope through a 0.12 s lamp lag. Every cut flares about +22% and decays over about 0.16 s. A halation, a soft shoulder and fine grain finish the frame.

## Acts (each turn changes register, scale or POV)

| act | time | turn | what happens |
|---|---|---|---|
| I THE READING | 0.00–30.83 | **medium:** the window itself | The nave and the lyric glass type. The newspaper reader (the Oracle's trace). The "shareholders" are a Rotary banquet, and the "mourners" are the empty crematorium hall. His long fingers on the Cherry Coke can on "old habits". The barn lancet. The produce lines, then coin sacks on "bigger barns". God's struck light. |
| II THE HOLDING COMPANY | 30.83–59.21 | **medium:** archive floods into the glass | A brand barrage on onsets (0.3–0.8 s each): Dairy Queen, See's, Coca-Cola, burger, Duracell, mills, BNSF freight. Then "this a barn" (the window) cuts to "this Berkshire" (the colossal vault door). Grain becomes ticker and the NYSE. The barn becomes uncut $100 sheets. Counting room, boardroom, top hats on "heirs". |
| III THE ORACLE | 59.21–82.92 | **reveal:** the Oracle in leaded glass | His lenses fill the frame on "Oracle", gold, flaring on the word. The camera pulls back to the man from below, then to blind white lenses on "spiritual truth". Clocks, the time clock and the hourglass on "lost your youth". The sly side-glance. The side lancets for Dalai Lama and Buddha. Ticker lenses on "Warren taught America". The archival hand turns the burner knob, then the drawn burner clicks up, the **Frog** in the glass pot warms (heat .05→.5), and he never notices. His back view rises huge in front of the workers at the factory gate. |
| IV THE WILL | 82.92–119.21 | **POV:** Reiniger shadow theatre, from behind | The desk silhouette with the newspaper against lit glass. Wedding-ring hands fold a bill. Cufflinks. "This is Bill" lands on a dollar bill, and "Bill!" on a giant $100 face. Coins slide into his palm. The bank-run crowd and cash shovelled into carts. The desk silhouette sips the can. Coin cascade, bullion, molten silver on "what money was worth". The empty leather chair, then the drawn empty chair rocking on "what money was for". The palace staircase, the gilded ceiling. "A cathedral": the push into the window. Orchestra, suburban grid, rotunda. |
| V THE MOAT (midpoint, escalating) | 119.21–147.96 | **scale:** loudest section, fastest cutting so far | The accounting department: clerks, typing pool, keys, a hand into gold, punched cards, adding machine. On "community college" the open-plan office gets **his shadow on the wall**, lenses glinting. Then the window at full power: "Jesus said", the icon, silver dollars on "whole world", the ticker lenses on "Warren would have asked", the NYSE, the bullion cart. **The moat:** the poor man walks and offers, then the ring floods; vault-door bolts on "defensible", the vault on "economic"; the sides go dark on "moat"; the grave on "this is a grave". |
| VI HOW YOU SAVE (most intense) | 147.96–175.50 | **reveal:** the glass breaks; the hand on the burner | The window cracks. From here every archive shot is *breaking*: pieces die black a few per onset, each flashing as it goes. Piggy bank, workers under his shadow, coin cascade. Coins close in his palm on "old". Market-crash crowds. **His hand clicks the burner three notches on "household cold"**, and the Frog boils (.70→.92), still smiling. Banquet applause. White lens flare on "financial saint", the halo. The poor man on the floor, the shack, the factory under his shadow. Billionaire dining car, sundae ("refuses dessert"), the candle-lit mansion table. Gold lenses on "visionary". Both twins in one frame, "SAME EMPTY PLATE" in glass. The frog at a full rolling boil. His hand strokes the pot lid. |
| VII THE LITTLE HOUSE | 175.50–206.29 | **scale and quiet:** everything goes down the drain, then the tiny house | The sink swirl (coins and the frog go down), the archive drain, the outflow pipe. The man walking up to the tiny clapboard house; the drawn house tiny in a dark window. "Not the railroads / utilities / factories / concentration of ownership": streamliner, spillway, factory, endless freight, trading floor, yacht. "Just the little house" (the windows light). The Roman colonnade. His silhouette from behind against amber glass on "reasonably priced". The house goes to night and its lights fail. The window's light fails piece by piece to the end (near-silent from about 199 s, so the last two shots hold 3.1 s and 3.4 s on purpose). |

## The Oracle (sinister note)

He is never shown as a real face: he is drawn, a shadow, or seen from behind.

* **Opaque lenses.** They are gold (59.2, 168.2 s), white and flaring (62.0, 159.3 s), or ticker numbers (73.2, 132.5 s). The ticker is the cast's own invented one (FROG 98.6, SINK 0.00…).
* **Camera from below with hard underlight.** Used in every bust shot, with the grin that never reaches the eyes.
* **Scale.**
  * His back rises huge in front of the shift-change crowd (79.9–82.9 s).
  * His shadow is thrown across the office walls and the workers (124.0, 150.4, 164.2 s), and only its lenses glint.
  * He sits as a tiny desk silhouette at a window (82.9, 99.2 s).
* **Hands.**
  * Long fingers on the Cherry Coke can (13.5 s).
  * Coins sliding into his palm, and the fingers closing (92.5, 152.0 s).
  * **The burner turned up a notch** (77.1 s, then three clicks at 155.7 s).
  * His hand stroking the lid of the boiling frog's pot (174.1 s).
* **Traces.** The newspaper (4.8 s), the can, the empty chair (103.9, 105.3 s), and the back silhouette (195.3 s).

## Motifs used
* **Frog:** 75.2, 78.6, 156.5, 172.5 s, plus the stroke-lid shot at 174.1 s and the frog going down the sink at 175.5 s.
* **Burner:** the archival hand turns the knob at 74.5 s; his hand turns it at 77.1 and 155.7 s.
* **Sink and water:** the drawn sink at 175.5 s, the drain at 177.6 s, the outflow pipe at 178.9 s, the Boulder Dam penstock at 43.1 s, the spillway at 185.9 s, and the window's moat water (Creek plate) throughout.
* **Workers:** produce line, paint vats, factory gate, time clock, clerks, typing pool, keys, adding machine, rows at long tables, the factory floor (HD), the bank-run crowds.
* **Corporate and training stock:** Rotary banquet, board meeting, Basic Typing (1944), Overs and Outs, Telephone and Telegraph, Fire and Police Service, NYSE (Open and Operating), What Is Money?
* **Brands:**
  * Dairy Queen (Drive-in Intermission 2)
  * See's category (Great American Chocolate Factory)
  * Coca-Cola (Tornado)
  * McDonald's/burger (Drive-in Intermission 9)
  * Duracell/batteries (Auto-Lite on Parade)
  * Fruit of the Loom/mills (Fashion's Favorite)
  * BNSF/freight (The Big Train)
  * streamliners (This Is My Railroad)
  * Clayton/little houses
  * the Cherry Coke can (drawn)
* **Cast:** the Oracle (bust, back, desk, hand and can, palm, burner, stroke lid), the Frog, the empty chair, the sink, the little house.

## Money shots (library, glass-rendered)
| s | id | shot |
|---|---|---|
| 23.5 | d480d9ba | Fed vault shelves of bulging coin sacks ("bigger barns") |
| 40.8 | db558592 | colossal round vault door, suited man walks in ("this Berkshire") |
| 53.3 | e5836bb8 | uncut sheets of $100 bills ("balance sheet") |
| 55.0 | 43c87583 | counting-room table heaped with cash bricks |
| 90.5 | e5836bb8 | giant $100 face ("Bill!") |
| 97.7 | c20c3729 | $100 bills shovelled into a steel cart |
| 101.0 / 151.3 | 8d13b8fc | coins pour in a glittering cascade |
| 102.1 | 72f206a1 | stamped bullion bars |
| 102.9 | 91eea98b | molten silver poured at the mint |
| 106.8 | 72581186 | palace marble staircase (1920 HD) |
| 122.1 | 5b5fe38d | a hand plunges into a heap of gold coins |
| 129.5 | 6f4290de | steel bin brimming with silver dollars |
| 139.9 | b7c2d9ea | mint men over a hand-cart of bullion |
| 144.8 | db558592 | the vault door again ("economic") |
| 157.9 | 32d6cbbc | white-tie banquet on its feet ("applauded") |
| 165.3 | 684c2166 | packed dining car |
| 167.2 | 8ffeee5d | mansion dining table in red, candles and silver |
| 190.2 | 325aa49a | motor yacht slamming through swell |

## Watchability checks (measured and seen)
* **Cut count and onsets.** There are 142 shots. Every cut after the first is snapped to the strongest librosa onset within ±0.22 s (`out/onsets.json`, hop 256), and the minimum shot length is 8 frames.
* **Shot length.** The median shot is about 1.4 s. Acts II, V and VI cut at 0.3–1.2 s on the barrages.
* **Holds.** Before 199 s, one shot is over 2.5 s: shot 5, the banquet at 2.54 s. The last two shots (199.8–206.3 s, 3.1 s and 3.4 s) are the near-silent piano tail, where stillness is the point.
* **Second half.** It is denser than the first: the breaking glass, the shadow, the burner clicks, the boiling frog, flares on the words, and the fastest cutting.
* **Fixes after the first full render** (from looking at the 1 fps strips and full frames at each turn):
  * Archive legibility: bigger glass pieces (+16 px), less piece-averaging, less per-piece hue noise, and levels fixed per shot.
  * The Oracle's shadow rebuilt as a real multiply with only the enclosed lens holes lit, so the glint no longer blows out the frame.
  * The "same empty plate" two-shot widened so both twins are in frame (the reel critic's fix).
  * Text enlarged to two lines.
  * The illegible rotunda swapped for the gilded ceiling.
* **Reel critic's other notes, as applied here.**
  * The moat shot is now split into "poor man" and "ring floods", followed by the wide cut-off with the sides dark.
  * The 6 s robe close-up is gone.
  * No window shot runs longer than 2.6 s before the coda.

## Hard lines
* **No racist caricature.** Every archival window is from the library's caricature-checked catalogue. Each frame in the strips was viewed, and no cartoon or ad figures were used except the drawn cast.
* **No likeness of Buffett.** There is no real face, no fabricated quote and no fake document. The text in the film is only the two lyric lines and the cast's invented ticker.

## Honest weak points
* **Legibility.** Some 320×240 sources are hard to read through the glass at speed: the Dairy Queen cone (30.8 s), the palace staircase (106.8 s) and the spillway (185.9 s). They read as light and colour more than as objects.
* **The ending.** The window's own light-failing coda (199–206 s) is very dark by design.
* **The floor twin** shows mostly as legs. Under the mutualism rule, only the part standing in fallen light is visible.

## Cut list
| # | in (s) | dur (s) | kind | content |
|---|---|---|---|---|
| 0 | 0.000 | 0.88 | win | the window, camera (480, 262, 960)→(480, 250, 860) (pillars) |
| 1 | 0.875 | 1.67 | type | lyric type: THIS IS NOT A SONG |
| 2 | 2.542 | 2.25 | win | the window, camera (480, 392, 250)→(480, 150, 262) |
| 3 | 4.792 | 2.08 | arc | `95873538` Don't Talk to Strangers (n.d.): Man hidden behind an open newspaper (window starts after the woman's c; glass/amber |
| 4 | 6.875 | 2.25 | win | the window, camera (480, 238, 700)→(480, 250, 940) (pillars) |
| 5 | 9.125 | 2.54 | arc | `2afc78a1` Rochester: A City of Quality (Part II) (1963): Rotary banquet: rows of businessmen in a red-draped ballroom; glass/cobalt |
| 6 | 11.667 | 1.83 | arc | `1f856017` Het crematorium Westerveld (1925): Empty symmetrical hall, rows of empty seats, 1438x1080 (crematorium): ; glass/violet |
| 7 | 13.500 | 1.71 | cast | cast: hand_can, glass/ruby |
| 8 | 15.208 | 2.46 | win | the window, camera (236, 300, 250)→(296, 288, 236) |
| 9 | 17.667 | 2.25 | arc | `2343b254` Onthulling van de Gijselaarsbank (1923): Top-hatted bank dignitaries seen from behind at a 1923 unveiling - HD ; glass/gold |
| 10 | 19.917 | 1.62 | arc | `109cf2d4` Small Steps...Giant Strides (1973): Long tomato sorting line, industrial food scale; glass/ruby |
| 11 | 21.542 | 1.96 | arc | `84f88bd8` American Harvest (Part II) (1955): Worker stirring vats of colour 1955: paint-factory plenty; glass/emerald |
| 12 | 23.500 | 2.00 | arc | `d480d9ba` The Fed Today (2001): Shelves stacked with bulging canvas coin sacks in the Fed vault; glass/gold |
| 13 | 25.500 | 2.12 | win | the window, camera (480, 150, 300)→(480, 112, 224) |
| 14 | 27.625 | 1.75 | win | the window, camera (480, 250, 720)→(480, 240, 600) |
| 15 | 29.375 | 1.46 | win | the window, camera (236, 330, 300)→(250, 300, 250) |
| 16 | 30.833 | 0.79 | arc | `b60d2e57` Drive-in Intermission 2 (n.d.): DAIRY QUEEN branded cone floats through a starfield; real 1950s DQ int; glass/cobalt |
| 17 | 31.625 | 0.33 | arc | `9fe44125` Great American Chocolate Factory, The (n.d.): Chocolate enrober bathing rows of bars; glass/ruby |
| 18 | 31.958 | 0.54 | arc | `8fc42ff9` Tornado (n.d.): DRINK Coca-Cola sign, crisp 640x480; glass/ruby |
| 19 | 32.500 | 0.79 | arc | `96beebf8` Drive-in Intermission 9 (n.d.): Saucy hamburger in a bun, drive-in ad close-up; glass/amber |
| 20 | 33.292 | 0.75 | arc | `edfe5b00` Auto-Lite on Parade (1940): Stop-motion parade of marching batteries, 1940 industrial ad; glass/cobalt |
| 21 | 34.042 | 0.54 | arc | `18d9bf16` Fashion's Favorite (Part II) (n.d.): Textile mill spindles, cotton-goods manufacturing; glass/violet |
| 22 | 34.583 | 1.92 | arc | `c511aae4` Big Train, The (Part II) (1950): Aerial: endless freight train across the plains; glass/gold |
| 23 | 36.500 | 1.62 | win | the window, camera (300, 280, 560)→(480, 260, 640) |
| 24 | 38.125 | 1.21 | win | the window, camera (236, 300, 420)→(250, 296, 330) |
| 25 | 39.333 | 1.46 | win | the window, camera (270, 300, 260)→(276, 282, 220) |
| 26 | 40.792 | 2.29 | arc | `db558592` Using the Bank (1947): Colossal round vault door swings, a suited man walks into the deposit ; glass/gold |
| 27 | 43.083 | 1.67 | arc | `f9d2bac5` Boulder Dam (n.d.): Inside a giant penstock pipe at Boulder Dam, a man small in the bore: ; glass/cobalt |
| 28 | 44.750 | 2.38 | arc | `6f6a75a7` This Is My Railroad (Part II) (1940): Orange streamliner races across the desert floor, 1940 Kodachrome; glass/amber |
| 29 | 47.125 | 1.50 | arc | `88feb7a2` At This Moment (Part I) (1954): Loaded hoppers rolling, top view; glass/gold |
| 30 | 48.625 | 1.54 | arc | `8287cff3` Communications Primer, A (n.d.): Stock ticker tape with symbols and prices spools past - real ticker cl; glass/emerald |
| 31 | 50.167 | 1.25 | arc | `f036a407` Open and Operating (2007): NYSE trading floor from above - booths, screens, crowd; glass/cobalt |
| 32 | 51.417 | 1.83 | win | the window, camera (236, 310, 300)→(236, 290, 240) |
| 33 | 53.250 | 1.75 | arc | `e5836bb8` The Money Story (2000): Uncut sheets of $100 bills, then a giant close-up of Ben Franklin's no; glass/gold |
| 34 | 55.000 | 0.83 | arc | `43c87583` Where the Bankers Bank (1989): Clerks heap a counting-room table with wrapped bricks of cash; glass/amber |
| 35 | 55.833 | 1.83 | arc | `7c8cecb3` Sixth Chair, The (1949): Board meeting beneath a Washington portrait, blinds striping the wall ; glass/violet |
| 36 | 57.667 | 1.54 | arc | `98fd564a` Seeing London (n.d.): City gents in silk top hats stroll in a pack, London; glass/cobalt |
| 37 | 59.208 | 1.29 | cast | cast: lens (gold), glass/violet |
| 38 | 60.500 | 1.50 | win | the window, camera (480, 150, 300)→(480, 112, 224) |
| 39 | 62.000 | 1.38 | cast | cast: lens (watch), glass/ruby |
| 40 | 63.375 | 1.33 | arc | `ac2008e0` Foundation Foods (1951): Kitchen wall clock in time-lapse, the hands racing through the hours (; glass/amber |
| 41 | 64.708 | 1.04 | arc | `5a8ed43b` Two Pay Days (Part I) (1927): Worker in cap punches his card in a wall time clock (Two Pay Days): TH; glass/cobalt |
| 42 | 65.750 | 1.50 | arc | `d799093a` Life Insurance Occupations (1948): Hourglass running out (1948 life-insurance film); glass/gold |
| 43 | 67.250 | 1.04 | cast | cast: lens (sly), glass/violet |
| 44 | 68.292 | 2.33 | win | the window, camera (290, 230, 300)→(290, 300, 330) |
| 45 | 70.625 | 0.62 | win | the window, camera (670, 300, 330)→(670, 240, 300) |
| 46 | 71.250 | 1.92 | win | the window, camera (480, 240, 860)→(480, 250, 720) (pillars) |
| 47 | 73.167 | 1.29 | cast | cast: lens (oracle), glass/emerald |
| 48 | 74.458 | 0.75 | arc | `36819db7` This is Coffee (1961): Glass percolator of water on a gas ring; a hand comes in and turns the; glass/ruby |
| 49 | 75.208 | 1.88 | cast | cast: frog, glass/cobalt |
| 50 | 77.083 | 1.42 | cast | cast: burner, glass/ruby |
| 51 | 78.500 | 1.42 | cast | cast: frog, glass/ruby |
| 52 | 79.917 | 1.46 | arc | `d2ed8576` Look to Lockheed for Leadership (Part I) (1940): Crowd of workers pouring through a factory gate at shift change (Lockh; glass/cobalt, + Oracle back |
| 53 | 81.375 | 1.54 | arc | `d2ed8576` Look to Lockheed for Leadership (Part I) (1940): Crowd of workers pouring through a factory gate at shift change (Lockh; glass/cobalt, + Oracle back |
| 54 | 82.917 | 1.62 | cast | cast: desk, glass/amber |
| 55 | 84.542 | 2.42 | arc | `bfea4f34` Destruction: Fun or Dumb? (n.d.): Hands with a wedding ring fold a dollar bill in close-up; glass/gold |
| 56 | 86.958 | 0.96 | arc | `eb89b8cc` What's It to You? (Part II) (1955): French-cuffed, cufflinked hands toy with a slip of money across a desk; glass/violet |
| 57 | 87.917 | 1.50 | arc | `b8bd8d63` The Money Story (2000): Hands fan a 1-dollar silver certificate close-up; glass/emerald |
| 58 | 89.417 | 1.12 | win | the window, camera (480, 260, 760)→(480, 250, 660) (pillars) |
| 59 | 90.542 | 1.92 | arc | `e5836bb8` The Money Story (2000): Uncut sheets of $100 bills, then a giant close-up of Ben Franklin's no; glass/gold |
| 60 | 92.458 | 2.00 | cast | cast: palm, glass/gold |
| 61 | 94.458 | 2.21 | arc | `000f3579` It Takes Everybody to Build This Land (1951): One hand passes a coin into another: the transaction.; glass/amber |
| 62 | 96.667 | 1.04 | arc | `a43e2358` Money Connection (1997): Depression bank-run queue, hats as far as the eye can see; glass/cobalt |
| 63 | 97.708 | 1.46 | arc | `c20c3729` Inside the Fed (1994): Loose $100 bills shovelled into a steel cart; glass/gold |
| 64 | 99.167 | 1.79 | cast | cast: desk, glass/ruby |
| 65 | 100.958 | 1.12 | arc | `8d13b8fc` The Money Story (2000): Coins pour in a glittering cascade at the mint; glass/gold |
| 66 | 102.083 | 0.83 | arc | `72f206a1` Belo Horizonte (1949): Close-up of stamped bullion bars stacked on each other, 1949; glass/amber |
| 67 | 102.917 | 1.00 | arc | `91eea98b` Golden Gate City (n.d.): Molten silver poured steaming from a crucible at the San Francisco Min; glass/ruby |
| 68 | 103.917 | 1.38 | arc | `408b1444` Something New From Something Old (1958): Empty carved leather armchair, hard light: 'the empty chair still warm; glass/violet |
| 69 | 105.292 | 1.50 | cast | cast: chair, glass/amber |
| 70 | 106.792 | 2.12 | arc | `72581186` Onbekende film legerparade (1920): Palace exterior, then a grand marble staircase and carved arches - 192; glass/gold |
| 71 | 108.917 | 1.79 | arc | `86990282` Years of Grandeur: Alexander Hamilton U.S. Custom House, New York, NY (2007): Gilded coffered ceiling and carved panelling of a grand hall (window a; glass/violet |
| 72 | 110.708 | 1.29 | win | the window, camera (480, 250, 960)→(480, 230, 700) (pillars) |
| 73 | 112.000 | 1.50 | win | the window, camera (480, 200, 420)→(480, 160, 300) |
| 74 | 113.500 | 1.50 | arc | `3e4c7c03` Something to Sing About (1937): Art-deco nightclub: orchestra on a round stage, 1937; glass/ruby |
| 75 | 115.000 | 1.83 | arc | `02f7f9cd` From Dreams to Reality - A Tribute to Minority Inventors (1986): Aerial of a suburban grid (From Dreams to Reality).; glass/emerald |
| 76 | 116.833 | 2.38 | arc | `799360eb` An Evening at Bellmont: Belmont's 150th Anniversary Party 05/09/07 (2007): Domed mansion rotunda: columns, statues, tall clock (640x480); glass/cobalt |
| 77 | 119.208 | 1.33 | arc | `f2894ed0` Fire and Police Service (1947): An endless hall of clerks hunched under identical lamps; glass/emerald |
| 78 | 120.542 | 0.79 | arc | `d1a53bd9` Telephone and Telegraph (1946): Typing pool: rows of women at typewriters in a big bright office, 640x; glass/cobalt |
| 79 | 121.333 | 0.75 | arc | `a9712ff1` Basic Typing, Part I: Methods (Part II) (1944): Typewriter keys struck in close-up, 1944 training film; glass/emerald |
| 80 | 122.083 | 0.42 | arc | `5b5fe38d` The Money Story (2000): A hand plunges into a glowing golden heap of new coins; glass/gold |
| 81 | 122.500 | 0.88 | arc | `42a838da` Overs and Outs (1964): A clerk enthroned on a black mountain of punched cards; glass/violet |
| 82 | 123.375 | 0.67 | arc | `e929bb69` Front Line, The (1965): Hands punching the keys of a cash register / adding machine, colour (T; glass/emerald |
| 83 | 124.042 | 2.21 | arc | `0519fdee` Belmont Historical Society Presents Roger Hagopian (2019): Huge open-plan office packed with clerks, 640x480: the clerical army.; glass/cobalt, + Oracle shadow |
| 84 | 126.250 | 1.83 | win | the window, camera (480, 260, 960)→(480, 238, 760) (pillars) |
| 85 | 128.083 | 1.46 | win | the window, camera (480, 392, 250)→(480, 150, 262) |
| 86 | 129.542 | 1.29 | arc | `6f4290de` Golden Gate City (n.d.): A steel bin brimming with silver dollars at the San Francisco mint; glass/gold |
| 87 | 130.833 | 1.62 | win | the window, camera (480, 150, 300)→(480, 112, 224) |
| 88 | 132.458 | 2.08 | cast | cast: lens (oracle), glass/emerald |
| 89 | 134.542 | 1.58 | arc | `8813bc14` Open and Operating (2007): Packed NYSE floor, traders under the screens (avoid the 9/11 dust shot; glass/cobalt |
| 90 | 136.125 | 1.79 | arc | `8287cff3` Communications Primer, A (n.d.): Stock ticker tape with symbols and prices spools past - real ticker cl; glass/emerald |
| 91 | 137.917 | 2.00 | win | the window, camera (650, 150, 330)→(640, 300, 380) |
| 92 | 139.917 | 1.62 | arc | `b7c2d9ea` Golden Gate City (n.d.): Mint men stand over a hand-cart stacked with bullion bars (San Francis; glass/gold |
| 93 | 141.542 | 1.46 | win | the window, camera (400, 310, 520)→(440, 300, 470) |
| 94 | 143.000 | 1.17 | win | the window, camera (480, 262, 600)→(480, 262, 540) |
| 95 | 144.167 | 0.62 | arc | `988e2d32` Looking Ahead Through Plexiglas A (n.d.): Machined vault-door bolts in raking light - the fortress of capital; glass/cobalt |
| 96 | 144.792 | 0.33 | arc | `db558592` Using the Bank (1947): Colossal round vault door swings, a suited man walks into the deposit ; glass/gold |
| 97 | 145.125 | 1.88 | win | the window, camera (480, 236, 560)→(480, 250, 900) (pillars) |
| 98 | 147.000 | 0.96 | win | the window, camera (660, 300, 300)→(650, 320, 360) |
| 99 | 147.958 | 1.12 | win | the window, camera (362, 382, 360)→(342, 392, 320) |
| 100 | 149.083 | 1.33 | arc | `69209186` What Is Money? (1947): Hand drops a coin into a china piggy bank, 640x480: the little saver.; glass/ruby, breaking |
| 101 | 150.417 | 0.83 | arc | `88b6baf2` From Trees to Tribunes (Part III) (1931): Endless rows of workers bent over long tables, 1931; glass/cobalt, + Oracle shadow, breaking |
| 102 | 151.250 | 0.79 | arc | `8d13b8fc` The Money Story (2000): Coins pour in a glittering cascade at the mint; glass/gold, breaking |
| 103 | 152.042 | 0.83 | cast | cast: palm, glass/gold |
| 104 | 152.875 | 0.67 | arc | `d799093a` Life Insurance Occupations (1948): Hourglass running out (1948 life-insurance film); glass/violet, breaking |
| 105 | 153.542 | 0.58 | arc | `d7f5da90` Money Connection (1997): 1920s Wall Street crowd at the columned exchange; glass/cobalt, breaking |
| 106 | 154.125 | 1.58 | arc | `97cda27d` Henry Ford's Mirror of America (Part II) (1962): Packed crowd in the financial district, 1920s panic; glass/ruby, breaking |
| 107 | 155.708 | 0.75 | cast | cast: burner, glass/ruby |
| 108 | 156.458 | 1.46 | cast | cast: frog, glass/ruby |
| 109 | 157.917 | 1.33 | arc | `32d6cbbc` His Royal Highness - Rare Australian Trailer (1932): Packed banquet hall, revellers on their feet, 1932; glass/gold, breaking |
| 110 | 159.250 | 1.33 | cast | cast: lens (flare), glass/violet |
| 111 | 160.583 | 0.92 | win | the window, camera (480, 150, 300)→(480, 112, 224) |
| 112 | 161.500 | 1.58 | win | the window, camera (236, 452, 330)→(250, 440, 300) |
| 113 | 163.083 | 1.08 | arc | `16746242` THE PHOTOGRAPHER (1948): Tar-paper shack, 640x480: the poor house.; glass/night, breaking |
| 114 | 164.167 | 1.12 | arc | `0fa14077` Master Hands (n.d.): Factory floor, men at heavy machines, 1920x1080 (Master Hands): sharp ; glass/cobalt, + Oracle shadow, breaking |
| 115 | 165.292 | 1.58 | arc | `684c2166` Big Trains Rolling (1955): Packed dining car in colour, stewards with trays, 1955 (640x480); glass/gold, breaking |
| 116 | 166.875 | 0.33 | arc | `05242181` Why Doesn't Cathy Eat Breakfast? (1972): Sundae parfait in a tall glass, saturated 1972 food-ad colour; glass/ruby |
| 117 | 167.208 | 1.00 | arc | `8ffeee5d` Belmont Woman's Club Tour 2009 (2009): Mansion dining table laid in red, candles, crystal and silver; glass/ruby, breaking |
| 118 | 168.208 | 1.42 | cast | cast: lens (gold), glass/gold |
| 119 | 169.625 | 1.58 | win | the window, camera (360, 385, 640)→(360, 380, 560) |
| 120 | 171.208 | 1.25 | type | lyric type: SAME EMPTY PLATE |
| 121 | 172.458 | 1.62 | cast | cast: frog, glass/ruby |
| 122 | 174.083 | 1.42 | cast | cast: stroke, glass/violet |
| 123 | 175.500 | 2.08 | cast | cast: sink, glass/cobalt |
| 124 | 177.583 | 1.29 | arc | `f79b2427` Trees to Tribunes (1937): Looking down a dark round pipe mouth/drain: the drain as abyss.; glass/night |
| 125 | 178.875 | 1.33 | arc | `7346d01a` Bosque del Apache National Wildlife Refuge (2005): Big outflow pipe gushing water into a channel, colour: the drain at fu; glass/cobalt |
| 126 | 180.208 | 1.88 | arc | `2f6a257f` American Frontier (Part I) (1953): Man walks up to a tiny white clapboard house and goes in: 'just the li; glass/amber |
| 127 | 182.083 | 1.12 | arc | `1f05d828` Reasons Why, The (Part I) (1959): Tiny grey house alone on a bare lot, colour: the little house as an ob; glass/emerald |
| 128 | 183.208 | 1.62 | cast | cast: house, glass/night |
| 129 | 184.833 | 1.08 | arc | `6f6a75a7` This Is My Railroad (Part II) (1940): Orange streamliner races across the desert floor, 1940 Kodachrome; glass/amber |
| 130 | 185.917 | 1.12 | arc | `85675fa1` Schedadxw: (pronounced cha-da-duch) (1987): Dam spillway sheeting water down a concrete apron, colour: water relea; glass/cobalt |
| 131 | 187.042 | 1.17 | arc | `0fa14077` Master Hands (n.d.): Factory floor, men at heavy machines, 1920x1080 (Master Hands): sharp ; glass/emerald |
| 132 | 188.208 | 1.04 | arc | `c511aae4` Big Train, The (Part II) (1950): Aerial: endless freight train across the plains; glass/gold |
| 133 | 189.250 | 0.92 | arc | `f036a407` Open and Operating (2007): NYSE trading floor from above - booths, screens, crowd; glass/violet |
| 134 | 190.167 | 1.83 | arc | `325aa49a` Story of Television (n.d.): A motor yacht slams through deep-blue swell; glass/cobalt |
| 135 | 192.000 | 1.71 | cast | cast: house, glass/night |
| 136 | 193.708 | 1.62 | arc | `ec168197` Miss Clark Introduces Panorama (1960): Colonnaded sculpture hall, gold and blue Kodachrome, 1960; glass/gold |
| 137 | 195.333 | 1.83 | cast | cast: back, glass/amber |
| 138 | 197.167 | 1.33 | cast | cast: house, glass/night |
| 139 | 198.500 | 1.29 | win | the window, camera (480, 220, 420)→(480, 240, 560) |
| 140 | 199.792 | 3.12 | win | the window, camera (480, 250, 700)→(480, 250, 900) (pillars) |
| 141 | 202.917 | 3.38 | win | the window, camera (480, 255, 900)→(480, 262, 960) (pillars) |