# 04 · The Oracle's Moat: final film

* **File:** `out/final.mp4`. 1280×720, 24 fps, H.264 at CRF 23, 206.29 s (4951 frames), 109.8 MB (after the repair pass; see **Repair** at the end). The unaltered master `.masters/04.ogg` is muxed as AAC 256k, from 0 to 206.286 s.
* **Code:** `final.py`. It is re-runnable, and each shot is cached as a segment keyed by a hash of its spec, so an edit re-renders only the shots it touches.
  * `python3 final.py`: render and assemble.
  * `python3 final.py stills T…`: single frames.
  * `python3 final.py strip`: the watch strips.
  * `python3 final.py ledger`: the source ledger.
  * `python3 final.py cuts`: the cut list.
* **Watch strips:** `final-strip.jpg` (0–104 s) and `final-strip-2.jpg` (105–206 s), 1 fps.
* **Ledger:** `source-ledger.json` lists 80 library clips plus the Creek water plate. Rights are unverified for all of them.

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

## Cut list (after repair)
| # | in (s) | dur (s) | kind | content |
|---|---|---|---|---|
| 0 | 0.000 | 0.88 | win | the window, camera (480, 262, 960)→(480, 250, 860) (pillars) |
| 1 | 0.875 | 1.67 | type | lyric type: THIS IS NOT A SONG |
| 2 | 2.542 | 2.25 | win | the window, camera (480, 392, 250)→(480, 150, 262) |
| 3 | 4.792 | 2.08 | arc | `95873538` Don't Talk to Strangers (n.d.): Man hidden behind an open newspaper (window starts after the woman's c; glass/amber, cell 50px, lead x1.0 |
| 4 | 6.875 | 2.25 | win | the window, camera (700, 150, 240)→(664, 196, 340) |
| 5 | 9.125 | 1.17 | arc | `2afc78a1` Rochester: A City of Quality (Part II) (1963): Rotary banquet: rows of businessmen in a red-draped ballroom; glass/cobalt, cell 50px, lead x1.0 |
| 6 | 10.292 | 1.38 | arc | `2afc78a1` Rochester: A City of Quality (Part II) (1963): Rotary banquet: rows of businessmen in a red-draped ballroom; glass/cobalt, cell 50px, lead x1.0 |
| 7 | 11.667 | 1.83 | arc | `1f856017` Het crematorium Westerveld (1925): Empty symmetrical hall, rows of empty seats, 1438x1080 (crematorium): ; glass/violet, cell 50px, lead x1.0 |
| 8 | 13.500 | 1.71 | cast | cast: hand_can, glass/ruby |
| 9 | 15.208 | 0.96 | win | the window, camera (236, 300, 250)→(296, 288, 236) |
| 10 | 16.167 | 1.50 | cast | cast: desk, glass/amber |
| 11 | 17.667 | 2.25 | arc | `2343b254` Onthulling van de Gijselaarsbank (1923): Top-hatted bank dignitaries seen from behind at a 1923 unveiling - HD ; glass/gold, cell 50px, lead x1.0 |
| 12 | 19.917 | 1.62 | arc | `109cf2d4` Small Steps...Giant Strides (1973): Long tomato sorting line, industrial food scale; glass/ruby, cell 50px, lead x1.0 |
| 13 | 21.542 | 1.96 | arc | `84f88bd8` American Harvest (Part II) (1955): Worker stirring vats of colour 1955: paint-factory plenty; glass/emerald, cell 50px, lead x1.0 |
| 14 | 23.500 | 2.00 | arc | `d480d9ba` The Fed Today (2001): Shelves stacked with bulging canvas coin sacks in the Fed vault; glass/gold, cell 50px, lead x1.0 |
| 15 | 25.500 | 2.12 | win | the window, camera (262, 340, 330)→(292, 140, 330) |
| 16 | 27.625 | 1.75 | win | the window, camera (380, 220, 640)→(330, 250, 500) |
| 17 | 29.375 | 1.46 | arc | `ed6c2a94` Money Connection (1997): A sack dumps a flood of pennies into the counting bin; glass/gold, cell 50px, lead x1.0 |
| 18 | 30.833 | 0.79 | arc | `b60d2e57` Drive-in Intermission 2 (n.d.): DAIRY QUEEN branded cone floats through a starfield; real 1950s DQ int; glass/cobalt, cell 64px, lead x0.6 |
| 19 | 31.625 | 0.33 | arc | `9fe44125` Great American Chocolate Factory, The (n.d.): Chocolate enrober bathing rows of bars; glass/ruby, cell 40px, lead x0.6 |
| 20 | 31.958 | 0.54 | arc | `8fc42ff9` Tornado (n.d.): DRINK Coca-Cola sign, crisp 640x480; glass/ruby, cell 40px, lead x0.6 |
| 21 | 32.500 | 0.79 | arc | `96beebf8` Drive-in Intermission 9 (n.d.): Saucy hamburger in a bun, drive-in ad close-up; glass/amber, cell 40px, lead x0.6 |
| 22 | 33.292 | 0.75 | arc | `edfe5b00` Auto-Lite on Parade (1940): Stop-motion parade of marching batteries, 1940 industrial ad; glass/cobalt, cell 40px, lead x0.6 |
| 23 | 34.042 | 0.54 | arc | `18d9bf16` Fashion's Favorite (Part II) (n.d.): Textile mill spindles, cotton-goods manufacturing; glass/violet, cell 40px, lead x0.6 |
| 24 | 34.583 | 1.92 | arc | `c511aae4` Big Train, The (Part II) (1950): Aerial: endless freight train across the plains; glass/gold, cell 40px, lead x0.6 |
| 25 | 36.500 | 1.62 | arc | `683d17db` Verkade's fabrieken te Zaandam (1930): HD 1930 boxed chocolates packed by hand, branded lid; glass/ruby, cell 40px, lead x0.6 |
| 26 | 38.125 | 1.21 | win | the window, camera (250, 400, 300)→(252, 300, 380) |
| 27 | 39.333 | 1.46 | win | the window, camera (270, 300, 260)→(276, 282, 220) |
| 28 | 40.792 | 2.29 | arc | `db558592` Using the Bank (1947): Colossal round vault door swings, a suited man walks into the deposit ; glass/gold, cell 40px, lead x0.6 |
| 29 | 43.083 | 1.67 | arc | `f9d2bac5` Boulder Dam (n.d.): Inside a giant penstock pipe at Boulder Dam, a man small in the bore: ; glass/cobalt, cell 40px, lead x0.6 |
| 30 | 44.750 | 2.38 | arc | `75e0832f` Mainline U.S.A. (1957): Streamliner sweeps by against a dusk sky; glass/amber, cell 40px, lead x0.6 |
| 31 | 47.125 | 1.50 | arc | `88feb7a2` At This Moment (Part I) (1954): Loaded hoppers rolling, top view; glass/gold, cell 40px, lead x0.6 |
| 32 | 48.625 | 1.54 | arc | `8287cff3` Communications Primer, A (n.d.): Stock ticker tape with symbols and prices spools past - real ticker cl; glass/emerald, cell 40px, lead x0.6 |
| 33 | 50.167 | 1.25 | arc | `f036a407` Open and Operating (2007): NYSE trading floor from above - booths, screens, crowd; glass/cobalt, cell 40px, lead x0.6 |
| 34 | 51.417 | 1.83 | win | the window, camera (290, 384, 150)→(282, 330, 240) |
| 35 | 53.250 | 1.75 | arc | `e5836bb8` The Money Story (2000): Uncut sheets of $100 bills, then a giant close-up of Ben Franklin's no; glass/gold, cell 40px, lead x0.6 |
| 36 | 55.000 | 0.83 | arc | `43c87583` Where the Bankers Bank (1989): Clerks heap a counting-room table with wrapped bricks of cash; glass/amber, cell 40px, lead x0.6 |
| 37 | 55.833 | 1.83 | arc | `7c8cecb3` Sixth Chair, The (1949): Board meeting beneath a Washington portrait, blinds striping the wall ; glass/violet, cell 40px, lead x0.6 |
| 38 | 57.667 | 1.54 | arc | `98fd564a` Seeing London (n.d.): City gents in silk top hats stroll in a pack, London; glass/cobalt, cell 40px, lead x0.6 |
| 39 | 59.208 | 1.29 | cast | cast: lens (gold), glass/violet |
| 40 | 60.500 | 1.50 | win | the window, camera (432, 84, 220)→(468, 170, 420) |
| 41 | 62.000 | 1.38 | cast | cast: lens (gold), glass/ruby |
| 42 | 63.375 | 1.33 | arc | `ac2008e0` Foundation Foods (1951): Kitchen wall clock in time-lapse, the hands racing through the hours (; glass/amber, cell 96px, lead x2.2 |
| 43 | 64.708 | 1.04 | arc | `5a8ed43b` Two Pay Days (Part I) (1927): Worker in cap punches his card in a wall time clock (Two Pay Days): TH; glass/cobalt, cell 96px, lead x2.2 |
| 44 | 65.750 | 1.50 | arc | `d799093a` Life Insurance Occupations (1948): Hourglass running out (1948 life-insurance film); glass/gold, cell 96px, lead x2.2 |
| 45 | 67.250 | 1.04 | cast | cast: lens (sly), glass/violet |
| 46 | 68.292 | 2.33 | win | the window, camera (270, 112, 240)→(250, 250, 400) |
| 47 | 70.625 | 0.62 | win | the window, camera (670, 300, 330)→(670, 240, 300) |
| 48 | 71.250 | 1.92 | arc | `2264ffbb` Golden Gate City (n.d.): A man in a fedora, back to camera, scatters crumbs to a flock of gulls; glass/cobalt, cell 96px, lead x2.2 |
| 49 | 73.167 | 1.29 | cast | cast: lens (oracle), glass/emerald |
| 50 | 74.458 | 0.75 | arc | `36819db7` This is Coffee (1961): Glass percolator of water on a gas ring; a hand comes in and turns the; glass/ruby, cell 96px, lead x2.2 |
| 51 | 75.208 | 1.88 | cast | cast: frog, glass/cobalt |
| 52 | 77.083 | 1.42 | cast | cast: burner, glass/ruby |
| 53 | 78.500 | 1.42 | cast | cast: frog, glass/ruby |
| 54 | 79.917 | 1.46 | arc | `d2ed8576` Look to Lockheed for Leadership (Part I) (1940): Crowd of workers pouring through a factory gate at shift change (Lockh; glass/cobalt, cell 96px, lead x2.2, + Oracle back |
| 55 | 81.375 | 1.54 | arc | `d2ed8576` Look to Lockheed for Leadership (Part I) (1940): Crowd of workers pouring through a factory gate at shift change (Lockh; glass/cobalt, cell 96px, lead x2.2, + Oracle back |
| 56 | 82.917 | 1.62 | cast | cast: desk, glass/amber |
| 57 | 84.542 | 2.42 | arc | `bfea4f34` Destruction: Fun or Dumb? (n.d.): Hands with a wedding ring fold a dollar bill in close-up; glass/gold, cell 60px, lead x1.3 |
| 58 | 86.958 | 0.96 | arc | `eb89b8cc` What's It to You? (Part II) (1955): French-cuffed, cufflinked hands toy with a slip of money across a desk; glass/violet, cell 60px, lead x1.3 |
| 59 | 87.917 | 1.50 | arc | `b8bd8d63` The Money Story (2000): Hands fan a 1-dollar silver certificate close-up; glass/emerald, cell 60px, lead x1.3 |
| 60 | 89.417 | 1.12 | arc | `e5836bb8` The Money Story (2000): Uncut sheets of $100 bills, then a giant close-up of Ben Franklin's no; glass/gold, cell 60px, lead x1.3 |
| 61 | 90.542 | 1.92 | arc | `daafc48c` Where the Bankers Bank (1989): Strapped bricks of cash stacked in a cart, a hand pats the bundle; glass/amber, cell 60px, lead x1.3 |
| 62 | 92.458 | 2.00 | cast | cast: palm, glass/gold |
| 63 | 94.458 | 2.21 | arc | `000f3579` It Takes Everybody to Build This Land (1951): One hand passes a coin into another: the transaction.; glass/amber, cell 60px, lead x1.3 |
| 64 | 96.667 | 1.04 | arc | `a43e2358` Money Connection (1997): Depression bank-run queue, hats as far as the eye can see; glass/cobalt, cell 60px, lead x1.3 |
| 65 | 97.708 | 1.46 | arc | `c20c3729` Inside the Fed (1994): Loose $100 bills shovelled into a steel cart; glass/gold, cell 60px, lead x1.3 |
| 66 | 99.167 | 1.79 | cast | cast: desk, glass/ruby |
| 67 | 100.958 | 1.12 | arc | `f22b6dc8` Where the Bankers Bank (1989): Gold coins tumble and glint in the dark - pure treasure-chest greed; glass/gold, cell 80px, lead x1.3 |
| 68 | 102.083 | 0.83 | arc | `72f206a1` Belo Horizonte (1949): Close-up of stamped bullion bars stacked on each other, 1949; glass/amber, cell 60px, lead x1.3 |
| 69 | 102.917 | 1.00 | arc | `91eea98b` Golden Gate City (n.d.): Molten silver poured steaming from a crucible at the San Francisco Min; glass/ruby, cell 60px, lead x1.3 |
| 70 | 103.917 | 1.38 | arc | `408b1444` Something New From Something Old (1958): Empty carved leather armchair, hard light: 'the empty chair still warm; glass/violet, cell 60px, lead x1.3 |
| 71 | 105.292 | 1.50 | cast | cast: chair, glass/amber |
| 72 | 106.792 | 2.12 | arc | `72581186` Onbekende film legerparade (1920): Palace exterior, then a grand marble staircase and carved arches - 192; glass/gold, cell 60px, lead x1.3 |
| 73 | 108.917 | 1.79 | arc | `e60ea75b` Twenty-Four Hours of Progress (Part II) (1950): Crystal chandelier glitters in the dark; glass/gold, cell 80px, lead x1.3 |
| 74 | 110.708 | 1.29 | win | the window, camera (480, 430, 520)→(480, 250, 960) (pillars) |
| 75 | 112.000 | 1.50 | win | the window, camera (550, 190, 300)→(480, 128, 220) |
| 76 | 113.500 | 1.50 | arc | `3e4c7c03` Something to Sing About (1937): Art-deco nightclub: orchestra on a round stage, 1937; glass/ruby, cell 70px, lead x1.3 |
| 77 | 115.000 | 1.83 | arc | `b42b8986` Story of a City: New York (1946): Tilt up the Empire State Building to its spire, 1946; glass/emerald, cell 60px, lead x1.3 |
| 78 | 116.833 | 2.38 | arc | `799360eb` An Evening at Bellmont: Belmont's 150th Anniversary Party 05/09/07 (2007): Domed mansion rotunda: columns, statues, tall clock (640x480); glass/cobalt, cell 60px, lead x1.3 |
| 79 | 119.208 | 1.33 | arc | `f2894ed0` Fire and Police Service (1947): An endless hall of clerks hunched under identical lamps; glass/emerald, cell 38px, lead x0.8 |
| 80 | 120.542 | 0.79 | arc | `d1a53bd9` Telephone and Telegraph (1946): Typing pool: rows of women at typewriters in a big bright office, 640x; glass/cobalt, cell 38px, lead x0.8 |
| 81 | 121.333 | 0.75 | arc | `a9712ff1` Basic Typing, Part I: Methods (Part II) (1944): Typewriter keys struck in close-up, 1944 training film; glass/emerald, cell 38px, lead x0.8 |
| 82 | 122.083 | 0.42 | arc | `7a6ff37f` Door to Heaven, The (1941): Glittering cut-glass gems/coins scatter across a dark table - 640x480; glass/gold, cell 64px, lead x0.8 |
| 83 | 122.500 | 0.88 | arc | `42a838da` Overs and Outs (1964): A clerk enthroned on a black mountain of punched cards; glass/violet, cell 38px, lead x0.8 |
| 84 | 123.375 | 0.67 | arc | `e929bb69` Front Line, The (1965): Hands punching the keys of a cash register / adding machine, colour (T; glass/emerald, cell 38px, lead x0.8 |
| 85 | 124.042 | 2.21 | arc | `0519fdee` Belmont Historical Society Presents Roger Hagopian (2019): Huge open-plan office packed with clerks, 640x480: the clerical army.; glass/cobalt, cell 38px, lead x0.8, + Oracle shadow |
| 86 | 126.250 | 1.83 | win | the window, camera (720, 250, 500)→(480, 236, 720) |
| 87 | 128.083 | 1.46 | win | the window, camera (480, 118, 240)→(480, 380, 320) |
| 88 | 129.542 | 1.29 | arc | `6f4290de` Golden Gate City (n.d.): A steel bin brimming with silver dollars at the San Francisco mint; glass/gold, cell 38px, lead x0.8 |
| 89 | 130.833 | 1.62 | win | the window, camera (480, 117, 110)→(480, 120, 190) |
| 90 | 132.458 | 2.08 | cast | cast: lens (oracle), glass/emerald |
| 91 | 134.542 | 1.58 | arc | `8813bc14` Open and Operating (2007): Packed NYSE floor, traders under the screens (avoid the 9/11 dust shot; glass/cobalt, cell 38px, lead x0.8 |
| 92 | 136.125 | 1.79 | arc | `8287cff3` Communications Primer, A (n.d.): Stock ticker tape with symbols and prices spools past - real ticker cl; glass/emerald, cell 38px, lead x0.8 |
| 93 | 137.917 | 2.00 | win | the window, camera (650, 150, 330)→(640, 300, 380) |
| 94 | 139.917 | 1.62 | arc | `b7c2d9ea` Golden Gate City (n.d.): Mint men stand over a hand-cart stacked with bullion bars (San Francis; glass/gold, cell 38px, lead x0.8 |
| 95 | 141.542 | 1.46 | win | the window, camera (282, 352, 380)→(318, 344, 430) |
| 96 | 143.000 | 0.50 | arc | `1dccd3c3` Dordrecht (1926): A hand spins the wheel of a steel safe door - sharp 1926 HD scan; glass/night, cell 38px, lead x0.8 |
| 97 | 143.500 | 0.67 | arc | `4c951b23` Reineveld Delft Holland derde deel (1930): Through a giant circular vault hatch, a tiny silhouetted figure - HD s; glass/gold, cell 80px, lead x0.8 |
| 98 | 144.167 | 1.62 | win | the window, camera (456, 252, 500)→(470, 250, 470) |
| 99 | 145.792 | 1.21 | arc | `64da8189` Brandkastenfabriek De Haas (1926): Uniformed guard swings a vault gate beside walls of deposit boxes; glass/cobalt, cell 38px, lead x0.8 |
| 100 | 147.000 | 2.08 | win | the window, camera (662, 312, 300)→(540, 330, 620) |
| 101 | 149.083 | 1.33 | arc | `69209186` What Is Money? (1947): Hand drops a coin into a china piggy bank, 640x480: the little saver.; glass/ruby, cell 44px, lead x1.0, breaking |
| 102 | 150.417 | 0.83 | arc | `88b6baf2` From Trees to Tribunes (Part III) (1931): Endless rows of workers bent over long tables, 1931; glass/cobalt, cell 44px, lead x1.0, breaking, + Oracle shadow |
| 103 | 151.250 | 0.79 | arc | `8d13b8fc` The Money Story (2000): Coins pour in a glittering cascade at the mint; glass/gold, cell 44px, lead x1.0, breaking |
| 104 | 152.042 | 0.83 | cast | cast: palm, glass/gold |
| 105 | 152.875 | 0.67 | arc | `d799093a` Life Insurance Occupations (1948): Hourglass running out (1948 life-insurance film); glass/violet, cell 44px, lead x1.0, breaking |
| 106 | 153.542 | 0.58 | arc | `d7f5da90` Money Connection (1997): 1920s Wall Street crowd at the columned exchange; glass/cobalt, cell 44px, lead x1.0, breaking |
| 107 | 154.125 | 1.58 | arc | `97cda27d` Henry Ford's Mirror of America (Part II) (1962): Packed crowd in the financial district, 1920s panic; glass/ruby, cell 44px, lead x1.0, breaking |
| 108 | 155.708 | 0.75 | cast | cast: burner, glass/ruby |
| 109 | 156.458 | 1.46 | cast | cast: frog, glass/ruby |
| 110 | 157.917 | 1.33 | arc | `32d6cbbc` His Royal Highness - Rare Australian Trailer (1932): Packed banquet hall, revellers on their feet, 1932; glass/gold, cell 44px, lead x1.0, breaking |
| 111 | 159.250 | 1.33 | cast | cast: lens (flare), glass/violet |
| 112 | 160.583 | 0.92 | win | the window, camera (480, 150, 300)→(480, 112, 224) |
| 113 | 161.500 | 1.58 | win | the window, camera (236, 452, 330)→(250, 440, 300) |
| 114 | 163.083 | 1.08 | arc | `16746242` THE PHOTOGRAPHER (1948): Tar-paper shack, 640x480: the poor house.; glass/night, cell 44px, lead x1.0, breaking |
| 115 | 164.167 | 1.12 | arc | `0fa14077` Master Hands (n.d.): Factory floor, men at heavy machines, 1920x1080 (Master Hands): sharp ; glass/cobalt, cell 44px, lead x1.0, breaking, + Oracle shadow |
| 116 | 165.292 | 1.58 | arc | `684c2166` Big Trains Rolling (1955): Packed dining car in colour, stewards with trays, 1955 (640x480); glass/gold, cell 44px, lead x1.0, breaking |
| 117 | 166.875 | 0.33 | arc | `05242181` Why Doesn't Cathy Eat Breakfast? (1972): Sundae parfait in a tall glass, saturated 1972 food-ad colour; glass/ruby, cell 44px, lead x1.0 |
| 118 | 167.208 | 1.00 | arc | `8ffeee5d` Belmont Woman's Club Tour 2009 (2009): Mansion dining table laid in red, candles, crystal and silver; glass/ruby, cell 44px, lead x1.0, breaking |
| 119 | 168.208 | 1.42 | cast | cast: lens (gold), glass/gold |
| 120 | 169.625 | 1.08 | type | lyric type: SAME EMPTY PLATE |
| 121 | 170.708 | 1.75 | win | the window, camera (480, 370, 300)→(470, 300, 860) (pillars) |
| 122 | 172.458 | 1.62 | cast | cast: frog, glass/ruby |
| 123 | 174.083 | 1.42 | cast | cast: stroke, glass/violet |
| 124 | 175.500 | 2.08 | cast | cast: sink, glass/cobalt |
| 125 | 177.583 | 1.29 | arc | `f79b2427` Trees to Tribunes (1937): Looking down a dark round pipe mouth/drain: the drain as abyss.; glass/night, cell 74px, lead x1.6 |
| 126 | 178.875 | 1.33 | arc | `7346d01a` Bosque del Apache National Wildlife Refuge (2005): Big outflow pipe gushing water into a channel, colour: the drain at fu; glass/cobalt, cell 74px, lead x1.6 |
| 127 | 180.208 | 1.88 | arc | `2f6a257f` American Frontier (Part I) (1953): Man walks up to a tiny white clapboard house and goes in: 'just the li; glass/amber, cell 74px, lead x1.6 |
| 128 | 182.083 | 1.12 | arc | `1f05d828` Reasons Why, The (Part I) (1959): Tiny grey house alone on a bare lot, colour: the little house as an ob; glass/emerald, cell 74px, lead x1.6 |
| 129 | 183.208 | 1.62 | cast | cast: house, glass/night |
| 130 | 184.833 | 1.08 | arc | `6f6a75a7` This Is My Railroad (Part II) (1940): Orange streamliner races across the desert floor, 1940 Kodachrome; glass/amber, cell 74px, lead x1.6 |
| 131 | 185.917 | 1.12 | arc | `aac9c303` [Amateur film: Medicus collection: New York World's Fair, 1939-40] (Reel 3) (Part I) (1939): Spillway gates pouring white water, amateur colour: release / overflow; glass/cobalt, cell 74px, lead x1.6 |
| 132 | 187.042 | 1.17 | arc | `0fa14077` Master Hands (n.d.): Factory floor, men at heavy machines, 1920x1080 (Master Hands): sharp ; glass/emerald, cell 74px, lead x1.6 |
| 133 | 188.208 | 1.04 | arc | `c511aae4` Big Train, The (Part II) (1950): Aerial: endless freight train across the plains; glass/gold, cell 74px, lead x1.6 |
| 134 | 189.250 | 0.92 | arc | `f036a407` Open and Operating (2007): NYSE trading floor from above - booths, screens, crowd; glass/violet, cell 74px, lead x1.6 |
| 135 | 190.167 | 1.83 | arc | `325aa49a` Story of Television (n.d.): A motor yacht slams through deep-blue swell; glass/cobalt, cell 74px, lead x1.6 |
| 136 | 192.000 | 1.71 | cast | cast: house, glass/night |
| 137 | 193.708 | 1.62 | arc | `ec168197` Miss Clark Introduces Panorama (1960): Colonnaded sculpture hall, gold and blue Kodachrome, 1960; glass/gold, cell 74px, lead x1.6 |
| 138 | 195.333 | 1.83 | cast | cast: back, glass/amber |
| 139 | 197.167 | 1.29 | cast | cast: house, glass/night |
| 140 | 198.458 | 2.50 | win | the window, camera (480, 300, 960)→(480, 268, 820) (pillars) |
| 141 | 200.958 | 1.96 | cast | cast: chair, glass/amber |
| 142 | 202.917 | 3.38 | win | the window, camera (480, 214, 640)→(480, 122, 240) |

## Repair (after the independent critic's watch, saved as `WATCH.json`)

Everything below is in `final.py`; the full film was re-rendered from scratch (all 143 shots), the strips rebuilt, and every changed passage re-watched as frames pulled from the final mp4 (141.8–148.6, 169.8–171.2, 198.7–206.2, the lens shots at 62 and 160).

**Must-fix items**
1. **The moat now happens (141.5–149.1).** The poor man walks along the barn lancet (141.5). "Kingdom of God" gets a legible HD safe wheel (1dccd3c3, 143.0) and the HD round vault hatch with a tiny figure inside (4c951b23, 143.5); both replace the teal-mush vault inserts. Then a held wide (144.17–145.79): the ring glows like water until the dark takes it, and floods piece by piece from the bottom round to the apex over 144.25→145.22, each stone flashing white as it dies. Once it closes the side lancets go nearly black by distance, and with them the poor man (mutualism rule). Then the HD vault gate swings shut (64da8189) on "relax", and one window shot carries "this a grave" into the first cracks. The flood timing is patched in `repair_window()` by wrapping the window's own schedule and light, not by editing `src/`.
2. **"SAME EMPTY PLATE"** now runs 169.625–170.708, on the spoken words (169.76–170.70). The gold-lens Oracle holds "visionary" (168.21–169.63). The twin window comes after the card (pull-out from the twin in the blaze to both twins).
3. **No more repeated window presets.** Each window return now has its own move: the night lancet and moon (6.9), the barn tilt to God's sky (25.5), the struck light with a punch on "soul" (27.6), a low angle up at the barn (38.1), the barn door in extreme close-up (51.4), the raised torch (60.5), down the left lancet (68.3), a tilt up from the floor into the whole nave on "cathedral" (110.7), the lit face from the granary side (112.0), a pan from the grave across the window (126.25), a tilt from the halo down to the water (128.1), the lenses in extreme close-up (130.8), and a push into the face for the coda. HALO is used once (160.6) and CENTRE_UP once (2.5). Window shots never chain three: 25.5–30.8 ends on the spilled penny sack (ed6c2a94), 36.5 is HD chocolates (683d17db), 71.25 is the gulls fed by a man seen from behind (2264ffbb), and 145.8 is the vault gate.
4. **The Oracle front-on is gone.** At 62.0 and 159.25 he is re-rendered low, 3/4, head tilted, one brow up, underlit, lenses opaque white, framed tight so he looms. At 67.25 the 'sly' look now has opaque gold lenses and no eyes.
5. **The saint's face is lit glass.** The face pieces are pale amber/ivory and lit; the lens panes are opaque dull gold; the irises dark. It reads as a figure, the halo pays off on "financial saint", and there is no dark disc anywhere.
6. **Mush replaced or re-cropped.** HD sources are now kept at 1280×720 instead of being thrown away at 640×360. DQ cone: off 7.0 on the cone with "DAIRY QUEEN" legible, larger cells. Coin cascade → gold coins tumbling (f22b6dc8). Palace → the HD scan, now full frame. Gilded ceiling → the chandelier (e60ea75b). Aerial → the Empire State tower tilt (b42b8986). Gold hand → coins scattering on black (7a6ff37f). Spillway → the spillway gates in white water (aac9c303). Streamliner → the lit streamliner against dusk (75e0832f). Nightclub cropped to the stage with more gain.
7. **Pillarboxing.** `fetch()` measures black bars with ffmpeg cropdetect over the used range and crops them before the 16:9 cover crop. The palace, the Master Hands factory (164.2, 187.0) and the crematorium hall are full frame.
8. **The coda is legible.** At 198.45 the window comes back whole and lit; then it fails panel by panel on a countable schedule: barn sky 199.1, barn 200.2, moon and grave (during the empty-chair insert 200.96–202.9), ring 203.25, granaries 203.95, robe 204.6, halo 205.15, face 205.6. The last light is the Oracle's lenses, glowing gold, out at 206.05, black at 206.29. Holds: 2.50, 1.96, 3.38 s (the last over the near-silent piano tail).
9. **Opening tightened.** The banquet is split on "shareholders" (1.17 + 1.38 s). The barn lancet is 0.96 s, then the desk silhouette reading the paper on "from Luke" (1.5 s), then the top hats with more gain and a stronger push.
10. **Glass varies by act** (`ACT_GLASS`): I 50 px cells; II thin-leaded 40 px shards for the barrage; III monumental 96 px pieces with heavy (x2.2) cames; IV 60 px; V a tight 38 px office grid; VI 44 px and breaking; VII big quiet 74 px panes. Some legibility shots set their own larger cells.
11. **Bill sync.** The $100 face now lands on "this is Bill" at 89.42, then cash bricks (daafc48c).

**Content flags.** The 1932 *His Royal Highness* trailer clip (32d6cbbc, used only at 157.9–159.25) was checked unfiltered at source: a packed banquet hall of revellers in evening dress, with no caricature. Every new clip (2264ffbb, 683d17db, daafc48c, ed6c2a94, f22b6dc8, 7a6ff37f, e60ea75b, b42b8986, aac9c303, 75e0832f, 1dccd3c3, 4c951b23, 64da8189) was viewed unfiltered before use: none has a caricature. 683d17db is a Verkade chocolate-packing line (a See's stand-in; the Verkade lid is not in the used range).

**Dead spots addressed.** 25.5–30.8 (two moving window shots and an insert), 15.2–19.9 (split), 68.3–73.2 (insert), 106.8–110.7 (HD palace, chandelier), 113.5–116.8 (stage crop, tower), 141.5–147 (the moat, above), 198.5–206.3 (the coda, above).

**Still weak.**
* The floor twin (161.5) is still mostly legs and dark smears; under the mutualism rule only the part standing in fallen light shows.
* The HD palace (106.8) and the chandelier (108.9) read as architecture and glitter more than as specific objects through the Act IV glass.
* The moat ring is a thin band. It reads clearly on a full-size screen (lit cyan stones on one side, black on the other, white flashes at the front), but it is small in a 1 fps thumbnail.
* The relit window at the start of the coda is a deliberate break in continuity: the glass that broke in Act VI comes back whole for one last light.
* Rights for every clip are still unverified.
