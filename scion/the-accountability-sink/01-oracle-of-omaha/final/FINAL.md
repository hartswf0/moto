# 01 · THE ORACLE OF OMAHA — final film

`out/final.mp4` · 1280x720 · 24 fps · H.264 (two-pass, 2.9 Mb/s; the crawling burin texture makes CRF 21 ~420 MB, so a fixed-bitrate two-pass keeps it at 111 MB) · master `.masters/01.ogg` muxed unaltered (AAC 192k) · 0 → 284.955 s, hard cut on the master's last sample, no fade.
Rendered by `final.py` (re-runnable; `--list` cut list, `--strip` 1 fps strips, `--ledger` source ledger, `--still T` frames). 229 shots, mean 1.24 s. All cut points are snapped to librosa onsets measured on the master (`out/onsets.json`).

**Medium/palette (brief row 01):** copper engraving + gold grain → full colour at the end. Every archival shot is re-engraved every frame by the film's code burin (`../src/engrave.py`) and printed on a metal plate whose patina names the stratum: **copper** = parable/land/grain/workers, **gold** = money (with leaf glints), **steel** = offices/training films/accounting, **verdigris** = water/sink/flood/moat, **bronze** = brands/cartoons. Colour arrives in stages: first only in the Oracle's lenses and the burner flame (III–IV), then hand-tinting under the lines (V), colour ad and money stock with burin lines (VI), and at "imagine evaluating" (263.84 s) the plate lets go into full colour. The drawn cast is imported from `../../cast/cast.py` (never copied) and engraved by the same burin.

## Acts
| act | in → out | turn | what happens |
|---|---|---|---|
| I. THE BARN | 0:00.00 → 0:34.94 | opening | Luke 12 in copper: the watcher at the window, crops, barns torn down, bigger silos; "tonight your life" goes dark; the frog is put in the pot; "holding company" turns the plate to gold |
| II. THIS BERKSHIRE | 0:34.94 → 1:10.84 | SCALE (barn → empire), hinged plates | scale turn: the barn becomes the empire. Plates of every stratum slam down on their hinges; the brands of the holding company deposited one per beat; grain becomes shares; the barn lifts to show the balance sheet; greed taught to heirs in training films and sales cartoons |
| III. THE ORACLE | 1:10.84 → 1:57.42 | POV + MEDIUM (archive → drawn Oracle), first colour | POV/medium turn: the engraved caricature arrives, from behind, then from below, lenses opaque with numbers; the long fingers round the can; "wait until you lost your youth" = clocks and shifts; the instrumental is the burner sequence: the frog in the pot, a hand clicks the knob up, his shadow over the workers, and the first COLOUR in the film: the money reflected in his lenses |
| IV. THE WILL (midpoint) | 1:57.42 → 2:52.19 | ESCALATING MIDPOINT: lyric-of-record type, gold, shadow fills the wall | escalation: lyric of record cut into the plates; the fortune handed down as money freight; the empty chair; the burner up two notches; the king with no kingdom in gold; his shadow now fills the wall and the lenses reflect gold in colour; the cathedrals and orchestras he never commissioned vs the accounting department; colour begins to tint the gold |
| V. THE SOUL AND THE MOAT | 2:52.19 → 3:37.29 | hand-tint rises; water/sink; lenses flare white | the Oracle huge, lenses flaring white on "soul"; the burner again, the water boils; the soul as a depreciating asset in green numbers; heaven in gold; eternity in an hourglass; the moat floods the little houses and everything goes down the drain; "this a grave"; "this how you save"; hand-tinting rises under the lines |
| VI. YOU SAVED | 3:37.29 → 4:04.88 | fastest act (0.89 s/shot), colour stock, the boil and burst | the most intense act: a cut on nearly every onset; saving, crash, cold house, the banquet applauding, the empty plate vs the billionaire's dessert in full-colour ad stock; the Oracle as "financial saint" haloed in white flare; the frog reaches the boil and the pan bursts into flame |
| VII. THE LITTLE HOUSE | 4:04.88 → 4:44.95 | REVERSE ZOOM + FULL COLOUR + house-glyph field | the reel's proof scene, rebuilt to never hold: the house re-bitten as hard cuts; five strata slam down on beats; each "not" lifts a plate on its hinge; in the gap he turns the burner a last time; "Just" lifts the barn; at "imagine evaluating" the plate lets go into FULL COLOUR; the empty chair still rocking; the fortune breaks into coloured houses that re-flow from train to jewels to trading floor to skyline to gold, counted toward a million and cut one power short |

Second half is more intense than the first: VI is the fastest act, the frog goes from heat 0.04 → 0.4 (first half) to 0.5 → 1.0 and the pan bursts into flame (240.7 s); the burner knob is clicked up at 100.4, 112.3, 113.5, 143.6, 177.6, 241.9, 261.0 s; the Oracle's shadow grows from 0.45 of the wall (108 s) to all of it (149 s, 205 s); colour floods in only after 180 s. The only shot over 2.5 s is the closing dollar field (271.7–284.955), which re-flows to a new target picture every 1–2 s (train → jewels → ticker → DQ → gold coin → molten silver → grain), so nothing holds.

## Motifs and cast
- **The Oracle (sinister, drawn, never his face):** from behind at the window (0.0, 160.7, 172.2), the back of the head (70.8, 258.6), from below with **opaque ticker lenses** (72.1, 93.5, 116.3), lenses **reflecting money in colour** (116.3 coin pour, 151.6 gold chest, 180.9 climbing digits, 206.1 coin heap, 243.6 coin pour), lenses **flaring white on beats** (72.6, 176.1, 225.8, 232.0), the long fingers on the **Cherry Coke can** (78.8, 186.7), coins sliding into his palm (82.1, 125.4, 214.0), the hand **stroking the frog's pot lid** (91.9), the hand **turning the burner up** (99.5, 111.8, 142.3, 177.0, 241.6, 260.5), his **vast shadow with glinting glasses over the walking workers** (108.4, 149.3, 204.9). The smiling bust (162.8) is the mask, cut straight into the steel accounting department. Archival stand-in: the man at the wheel seen from behind (79.9), the white-haired man through the iron gate (218.5).
- **The Frog** in the heating pot: 23.1 (cold) → 98.3 → 104.4 → 140.8 → 171.0 → 203.3 → 215.6 → 240.1 (boil) → 261.6 (white heat); archival pots on the ring 101.0, 105.5, 114.1, 178.8, 180.0, 207.2, 229.1; the pan bursts into flame 240.7.
- **Sink/water:** the drawn sink draining coins, frog and house (196.4), funnel drain (198.0), flood among the little houses (194.6, 195.2), dam spillway (193.5), penstock (55.6), hand-pump (222.6).
- **Workers:** time clocks and shifts (83.3–89.0), typing pool, switchboard, assembly line, clerks' halls (95.6, 102.2, 106.6, 107.3, 165–169).
- **Corporate/training/ads:** *What Is A Corporation?*, *Working Dollars* cartoon broker in giant round glasses, *Two Pay Days*, *Basic Typing*, *Life Insurance Occupations*, *Banks and Credits*, *Using the Bank*, *Inside the Fed*, Dreft screen ad, 1972 breakfast ad, Plexiglas industrial.
- **Berkshire brands** (one per beat, 47.5–52.5 s, on hinged plates): BNSF/freight, Dairy Queen drive-in ad, Coca-Cola sign, See's-category boxed chocolates, Duracell-category marching batteries, McDonald's-category BURGERS sign, Fruit of the Loom-category textile mill, GEICO-category insurance card, Clayton-category mobile homes, NetJets-category executive plane, Borsheims-category jewels. DQ returns in colour at 231.0 and in the field at 276.9.
- **Little houses:** the engraved house re-bitten as hard cuts (244.9–249.0), row houses, the shack (222.6, 227.5), the tiny grey house in full colour (263.8, 266.5, 270.7), the 1952 tract (269.6).
- **Empty chair** (21.9 archival, 132.2, 138.7 drawn silhouette, 140.2, 267.0 rocking in full colour), **clocks/hourglass** (19.6, 190.0), **coins/widow's coins** (the palm).
- **Lyric of record** cut into the plates as gold type: EVERYBODY RELAX. / THIS A BARN. (34.9) / THIS BERKSHIRE. (45.8) / THIS A WILL. (117.4) / THIS IS BILL. (120.1) / THIS A GRAVE. (199.4) / THIS HOW YOU SAVE. (208.2). No other text; no UI, labels or quotes attributed to anyone.

## Money shots (library, all genuine archive)
1. Colossal round vault door swings, suited man walks in (*Using the Bank*, 1947) 26.4, 239.4
2. Mint men over a hand-cart of bullion bars (*Golden Gate City*) 27.3
3. Coins pour in a glittering cascade at the mint (*The Money Story*) 28.4, 175.0, 244.5 (colour), in the lenses 116.3/243.6
4. Uncut sheets of $100 bills (*The Money Story*) 32.2, 121.3, 137.3
5. A hand plunges into a golden heap of new coins (*The Money Story*) 33.3, 64.4, in the lenses 206.1
6. Bricks of banknotes ride a conveyor into the Fed vault; $100s shovelled into a cart (*Inside the Fed*, 1994) 122.6, 123.2
7. Armoured truck leaves the Federal Reserve dock (*Money Connection*) 128.4
8. Gold coins tumble in the dark (*Where the Bankers Bank*) 130.8, 164.1
9. Gold ingots heaped in an iron-bound chest (*Spanish Empire in the New World*) in the lenses 151.6, colour 233.4
10. Gilded mansions: palace staircase (1920, HD) 144.7, domed rotunda 145.1, coffered ceiling 146.5, Beaux-Arts rotunda 73.8/159.3/183.9, colonnaded hall 158.0/265.0
11. Mansion banquet table in red, crystal and silver 147.6, 236.4 (colour); 1932 ballroom revellers 224.5; Rotary banquet 223.5
12. NYSE trading floor 58.5, 184.9 (colour); 1949 board room 63.7; ticker tape 31.0, 58.9
13. Motor yacht slamming through blue swell (*Story of Television*) 234.4 (colour)
14. Molten silver poured at the mint 133.4, field 280.2; gold eagle proof coin 134.5, 192.3, field 278.7

## Cut list (shot, film in, dur s, kind E engraved / C colour / K drawn cast / F field, plate, source id, description)
```
0    0.00 2.07 K        cast:desk    cast: desk
  1    2.07 1.53 E        b4153531     Empty tall window, spire and Kodachrome sunset - the Oracle'
  2    3.60 1.80 E        9e9fce2e     LUTHER BURBANK, ca. 1917
  3    5.40 1.93 E        d13e4999     How Our Country Grew
  4    7.33 1.07 E        81961dbe     Midwest Holiday (Part II)
  5    8.39 1.74 E        8070ee80     American Frontier (Part I)
  6   10.14 1.30 E        fa3ded4a     Uncle Jim's Dairy Farm
  7   11.44 1.12 E        324c9e79     Uncle Jim's Dairy Farm
  8   12.56 0.81 E        bd7991e0     Singing Wires
  9   13.38 1.42 E        9f574a24     Shock Troops of Disaster: The Story of the New Eng
 10   14.79 0.26 E        67f1daa0     Agriculture USA
 11   15.05 1.25 E        ddf9f8ef     We Use Power
 12   16.30 1.47 E        1bc218fc     We Use Power
 13   17.77 1.97 E        bdcf0d5c     Big Trains Rolling
 14   19.75 1.04 E steel  d799093a     Hourglass running out (1948 life-insurance film)
 15   20.79 1.11 E        408b1444     Empty carved leather armchair, hard light: 'the empty chair 
 16   21.90 1.18 E        ba81ec8c     Het crematorium Westerveld
 17   23.08 2.25 K        cast:frog    cast: frog
 18   25.33 1.08 E gold   8070ee80     American Frontier (Part I)
 19   26.41 0.84 E gold   db558592     Colossal round vault door swings, a suited man walks into th
 20   27.25 1.13 E gold   b7c2d9ea     Mint men stand over a hand-cart stacked with bullion bars (S
 21   28.38 0.87 E gold   8d13b8fc     Coins pour in a glittering cascade at the mint
 22   29.25 1.76 E gold   aab1cec3     Engraved stock certificate: Imperial Steel Co., 50 shares
 23   31.01 1.17 E gold   8287cff3     Stock ticker tape with symbols and prices spools past - real
 24   32.18 1.15 E gold   e5836bb8     Uncut sheets of $100 bills, then a giant close-up of Ben Fra
 25   33.33 1.61 E gold   5b5fe38d     A hand plunges into a glowing golden heap of new coins
 26   34.94 1.11 E        8ba293db     Old Barn
 27   36.05 2.46 E        c3bc9cd6     Old Barn
 28   38.51 1.09 E        600f0eb3     [Gilmore Bros., Aviation Pioneers]
 29   39.60 0.95 E bronze 67f1daa0     Agriculture USA
 30   40.55 0.72 E        bdcf0d5c     Big Trains Rolling
 31   41.27 1.13 E steel  f0fa9f44     Big Train, The (Part I)
 32   42.40 1.10 E        599b1a2e     Cities How They Grow
 33   43.50 1.11 E verd   c2682a79     Principles of Electricity
 34   44.61 1.17 E gold   f942c683     Southern Pacific streamliner glides past orange poppies, 194
 35   45.78 1.76 E bronze c511aae4     Aerial: endless freight train across the plains
 36   47.54 0.55 E gold   b60d2e57     DAIRY QUEEN branded cone floats through a starfield; real 19
 37   48.09 0.55 E steel  8fc42ff9     DRINK Coca-Cola sign, crisp 640x480
 38   48.64 0.55 E copper 683d17db     HD 1930 boxed chocolates packed by hand, branded lid
 39   49.19 0.55 E steel  edfe5b00     Stop-motion parade of marching batteries, 1940 industrial ad
 40   49.74 0.55 E bronze b58f0372     BURGERS 23c roadside sign: burgers, malts, fries
 41   50.29 0.55 E copper 18d9bf16     Textile mill spindles, cotton-goods manufacturing
 42   50.84 0.55 E steel  48cf5a50     38,500 persons die actuarial card: the arithmetic of insuran
 43   51.39 0.55 E gold   95189fec     Trailer park, rows of mobile homes, colour: the Clayton Home
 44   51.94 0.55 E steel  a71b33dd     Converted executive plane on the apron, two men walk to it (
 45   52.49 0.85 E gold   45cc7bca     Rings and brooches glitter on velvet pedestals in 1939 Kodac
 46   53.34 0.98 E        c511aae4     Aerial: endless freight train across the plains
 47   54.32 1.12 E steel  f0fa9f44     Big Train, The (Part I)
 48   55.44 0.93 E verd   f9d2bac5     Inside a giant penstock pipe at Boulder Dam, a man small in 
 49   56.37 0.94 E steel  c2682a79     Principles of Electricity
 50   57.31 1.19 E        8070ee80     American Frontier (Part I)
 51   58.50 0.44 E gold   f036a407     NYSE trading floor from above - booths, screens, crowd
 52   58.94 1.41 E gold   0755ead4     Paper tape spools out of a printing ticker
 53   60.35 2.46 E        600f0eb3     [Gilmore Bros., Aviation Pioneers]
 54   62.81 0.87 E steel  3b9d2889     Bespectacled 1927 paymaster at his ledger; calendar page fli
 55   63.68 0.72 E steel  9af58e95     1949 brokerage board room: men crowd the counter under the q
 56   64.40 0.67 E gold   5b5fe38d     A hand plunges into a glowing golden heap of new coins
 57   65.07 0.89 E steel  3ad13043     Instructor chalks a chart for a trainee, 1950 training film
 58   65.97 2.02 E bronze c8e6dab7     Cartoon broker in giant round glasses pitches the market (Wo
 59   67.99 0.59 E bronze ba572c86     Cartoon investor snoozes on the sofa, financial pages at his
 60   68.58 1.04 E steel  3b9d2889     Bespectacled 1927 paymaster at his ledger; calendar page fli
 61   69.62 1.22 E gold   b4153531     Empty tall window, spire and Kodachrome sunset - the Oracle'
 62   70.84 1.30 K        cast:back    cast: back
 63   72.14 1.62 K        cast:bust    cast: bust ticker
 64   73.76 1.44 E gold   c8187763     Camera tilts up into a painted Beaux-Arts rotunda ceiling
 65   75.20 0.96 K        cast:bust    cast: bust
 66   76.16 0.93 E gold   b4153531     Empty tall window, spire and Kodachrome sunset - the Oracle'
 67   77.09 1.74 K        cast:desk    cast: desk
 68   78.83 1.09 K copper cast:can     cast: can
 69   79.92 1.07 E        54555588     A man in a fedora at the wheel, seen only from behind - the 
 70   80.99 1.11 E gold   e929bb69     Hands punching the keys of a cash register / adding machine,
 71   82.10 1.18 K gold   cast:palm    cast: palm
 72   83.28 0.78 E steel  ac2008e0     Kitchen wall clock in time-lapse, the hands racing through t
 73   84.06 1.24 E        5a8ed43b     Worker in cap punches his card in a wall time clock (Two Pay
 74   85.30 1.47 E        d2ed8576     Crowd of workers pouring through a factory gate at shift cha
 75   86.77 1.23 E        c2a64396     Workers in white overalls streaming out of a hangar at shift
 76   88.00 1.01 E steel  c7d6c14d     Office wall clock strikes nine, 1927
 77   89.01 1.09 E steel  2ffdfa49     Roman-numeral office clock 'Self Winding Clock Company', 640
 78   90.11 1.81 K        cast:bust    cast: bust 
 79   91.92 1.54 K        cast:stroke  cast: stroke
 80   93.46 1.24 K        cast:bust    cast: bust ticker
 81   94.70 0.90 E steel  b42b8986     Tilt up the Empire State Building to its spire, 1946
 82   95.60 1.47 E steel  f2894ed0     An endless hall of clerks hunched under identical lamps
 83   97.07 1.23 E bronze 07519298     Office-tower grid of lit windows from directly below, night
 84   98.30 1.23 K        cast:frog    cast: frog
 85   99.53 1.47 K        cast:burner  cast: burner
 86  101.00 1.20 E        704b05e2     Saucepan on a gas ring, burner lit, nobody there: the pot sl
 87  102.20 1.10 E steel  d1a53bd9     Typing pool: rows of women at typewriters in a big bright of
 88  103.30 1.13 E steel  5470d346     Typist's fingers on the keys, close, 640x480 (Telephone and 
 89  104.43 1.07 K        cast:frog    cast: frog
 90  105.50 1.10 E verd   7d284657     Water in a steel pot just starting to stir and simmer, close
 91  106.60 0.67 E steel  693dc5be     Switchboard operators plugging cords, rows: the human switch
 92  107.27 1.09 E        0dcb05f1     Car bodies moving down the assembly line, workers on both si
 93  108.36 2.24 K        cast:shadow  cast: shadow
 94  110.60 1.20 E steel  f5f048cf     Hand slides a ticket into a stamping clock (operator calcula
 95  111.80 2.29 K        cast:burner  cast: burner
 96  114.09 1.16 E        0407058f     Glass pot bubbling on a gas burner, Kodachrome 640x480 (This
 97  115.25 1.09 E        c2a64396     Workers in white overalls streaming out of a hangar at shift
 98  116.34 1.08 K        cast:bust    cast: bust ticker
 99  117.42 2.48 E steel  a589e5d3     Court to Court \(Aug 2002\)
100  119.90 1.40 E gold   b8bd8d63     Hands fan a 1-dollar silver certificate close-up
101  121.30 1.31 E gold   e5836bb8     Uncut sheets of $100 bills, then a giant close-up of Ben Fra
102  122.61 0.60 E gold   f221f77a     Bricks of banknotes ride a conveyor into the Fed vault - mon
103  123.22 1.08 E gold   c20c3729     Loose $100 bills shovelled into a steel cart
104  124.30 1.12 E gold   623e9711     A mountain of silver coins heaped in a tray, shot from above
105  125.42 1.67 K gold   cast:palm    cast: palm
106  127.09 1.31 E        000f3579     One hand passes a coin into another: the transaction.
107  128.40 1.30 E steel  c40401a6     An armoured truck noses out of the Federal Reserve loading d
108  129.70 1.14 E gold   6a6f1d6a     Heaps of fresh coins spill across the press table
109  130.84 1.36 E gold   f22b6dc8     Gold coins tumble and glint in the dark - pure treasure-ches
110  132.20 1.23 E steel  b1c278e3     Empty chair pushed back from a desk: someone just left.
111  133.43 1.09 E gold   91eea98b     Molten silver poured steaming from a crucible at the San Fra
112  134.53 1.06 E gold   715d2a98     Gold eagle proof coin in capsule on black
113  135.58 1.72 K        cast:bust    cast: bust gold
114  137.30 1.44 E gold   e5836bb8     Uncut sheets of $100 bills, then a giant close-up of Ben Fra
115  138.74 1.47 K        cast:chair   cast: chair
116  140.21 0.56 E steel  408b1444     Empty carved leather armchair, hard light: 'the empty chair 
117  140.77 1.53 K        cast:frog    cast: frog
118  142.30 2.36 K        cast:burner  cast: burner
119  144.66 0.41 E gold   72581186     Palace exterior, then a grand marble staircase and carved ar
120  145.07 1.43 E gold   799360eb     Domed mansion rotunda: columns, statues, tall clock (640x480
121  146.50 1.10 E gold   86990282     Gilded coffered ceiling and carved panelling of a grand hall
122  147.60 1.70 E gold   8ffeee5d     Mansion dining table laid in red, candles, crystal and silve
123  149.30 2.31 K        cast:shadow  cast: shadow
124  151.62 2.11 K        cast:bust    cast: bust gold
125  153.73 2.12 E gold   8ba44aa3     Gothic office tower soars into the clouds, 1941
126  155.85 1.14 E        14b7801e     Belmont Festival Orchestra Winter Concert
127  156.99 1.02 E steel  0c0f4cbf     California Is Climate
128  158.01 1.29 E gold   ec168197     Colonnaded sculpture hall, gold and blue Kodachrome, 1960
129  159.30 1.36 E gold   c8187763     Camera tilts up into a painted Beaux-Arts rotunda ceiling
130  160.66 2.15 K        cast:desk    cast: desk
131  162.81 1.32 K        cast:bust    cast: bust
132  164.13 1.29 E gold   f22b6dc8     Gold coins tumble and glint in the dark - pure treasure-ches
133  165.42 1.18 E steel  bbccfe44     Insurance clerks' pool, rows of heads bent over paper
134  166.60 1.06 E steel  70032bb6     Banks And Credits
135  167.66 0.84 E steel  88b6baf2     Endless rows of workers bent over long tables, 1931
136  168.50 1.23 E steel  a9712ff1     Typewriter keys struck in close-up, 1944 training film
137  169.73 1.27 E steel  2ffdfa49     Roman-numeral office clock 'Self Winding Clock Company', 640
138  171.00 1.19 K        cast:frog    cast: frog
139  172.19 1.43 K        cast:desk    cast: desk
140  173.62 1.38 E gold   c511aae4     Aerial: endless freight train across the plains
141  175.00 0.70 E gold   8d13b8fc     Coins pour in a glittering cascade at the mint
142  175.70 1.34 K        cast:bust    cast: bust white
143  177.04 1.74 K        cast:burner  cast: burner
144  178.78 1.22 E        ffa9938b     A huge cauldron at a rolling boil, steam pouring off (Fundo 
145  180.00 0.92 E verd   6e3fa731     Boiling surface seen from straight above, churning white: th
146  180.92 1.88 K        cast:bust    cast: bust ticker
147  182.80 1.10 C        221ee09a     Glowing digits climb: +11076, +15570, +17555
148  183.90 1.00 E gold   c8187763     Camera tilts up into a painted Beaux-Arts rotunda ceiling
149  184.90 1.82 C        8813bc14     Packed NYSE floor, traders under the screens (avoid the 9/11
150  186.72 2.18 K        cast:can     cast: can
151  188.90 1.12 E steel  1f856017     Empty symmetrical hall, rows of empty seats, 1438x1080 (crem
152  190.02 1.52 E steel  d799093a     Hourglass running out (1948 life-insurance film)
153  191.54 0.71 E gold   e929bb69     Hands punching the keys of a cash register / adding machine,
154  192.25 1.25 E gold   715d2a98     Gold eagle proof coin in capsule on black
155  193.50 1.09 E verd   85675fa1     Dam spillway sheeting water down a concrete apron, colour: w
156  194.59 0.48 E verd   c0011d91     Rowboat paddled down a flooded street between houses: life i
157  195.07 1.33 E verd   c3557b98     Row houses standing in flood water to the windows: water ris
158  196.40 1.60 K verd   cast:sink    cast: sink
159  198.00 1.44 E verd   aebd6237     Funnel throat with liquid spiralling into the hole: the drai
160  199.44 0.86 E steel  d4d951cf     Het crematorium Westerveld
161  200.29 1.75 E steel  ba81ec8c     Het crematorium Westerveld
162  202.05 1.25 E steel  1f856017     Empty symmetrical hall, rows of empty seats, 1438x1080 (crem
163  203.30 1.63 K        cast:frog    cast: frog
164  204.93 1.15 K        cast:shadow  cast: shadow
165  206.08 1.10 K        cast:bust    cast: bust gold
166  207.18 1.04 E        2b7dc36c     Kettle over an open fire boiling over, steam (Kentucky Pione
167  208.22 2.38 E steel  69209186     Hand drops a coin into a china piggy bank, 640x480: the litt
168  210.60 1.70 E gold   ed6c2a94     A sack dumps a flood of pennies into the counting bin
169  212.30 1.71 C        6308d91b     Pig-shaped bank and barrel bank, colour 400x300.
170  214.01 1.59 K gold   cast:palm    cast: palm
171  215.60 1.69 K        cast:frog    cast: frog
172  217.29 1.16 E steel  69209186     Hand drops a coin into a china piggy bank, 640x480: the litt
173  218.45 1.05 E        adf899c9     White-haired man walks through iron gate from behind; skip o
174  219.50 0.67 C        4d9c1fbd     Green alarm clock on red table, colour 640x480: Kodachrome a
175  220.17 0.80 E steel  97cda27d     Packed crowd in the financial district, 1920s panic
176  220.97 0.90 E steel  c3be0375     CLOSED on the bank door; top-hatted crowd mills outside
177  221.88 0.72 E        16746242     Tar-paper shack, 640x480: the poor house.
178  222.60 0.90 E        1f1d2403     Woman working a yard hand-pump: domestic water labour.
179  223.50 0.98 C        2afc78a1     Rotary banquet: rows of businessmen in a red-draped ballroom
180  224.48 0.79 E gold   32d6cbbc     Packed banquet hall, revellers on their feet, 1932
181  225.27 1.14 K        cast:bust    cast: bust white
182  226.41 1.04 E        206f4074     Film Mystery, A (Dreft Screen Ad)
183  227.45 0.58 E        87cbc3ca     Woman in a doorway of a wooden shack, 1920x1080 (Modesta).
184  228.03 1.03 E steel  a43e2358     Depression bank-run queue, hats as far as the eye can see
185  229.06 1.08 E        704b05e2     Saucepan on a gas ring, burner lit, nobody there: the pot sl
186  230.15 0.85 C        05242181     Sundae parfait in a tall glass, saturated 1972 food-ad colou
187  231.00 0.62 C        b60d2e57     DAIRY QUEEN branded cone floats through a starfield; real 19
188  231.62 1.74 K        cast:bust    cast: bust white
189  233.36 1.08 C        c7589243     Gold ingots heaped in an iron-bound chest, glowing (1992 col
190  234.44 1.37 C        325aa49a     A motor yacht slams through deep-blue swell
191  235.81 0.59 E        206f4074     Film Mystery, A (Dreft Screen Ad)
192  236.40 1.15 C        8ffeee5d     Mansion dining table laid in red, candles, crystal and silve
193  237.55 0.74 E gold   fae13ae5     Round steel hatch with locking lever - a sealed chamber
194  238.29 1.11 E gold   988e2d32     Machined vault-door bolts in raking light - the fortress of 
195  239.40 0.71 E gold   db558592     Colossal round vault door swings, a suited man walks into th
196  240.11 0.57 K        cast:frog    cast: frog
197  240.68 0.92 C        35524093     Pan bursts into flame on a stove (safety film): the water fi
198  241.60 1.30 K        cast:burner  cast: burner
199  242.90 0.70 E verd   6e3fa731     Boiling surface seen from straight above, churning white: th
200  243.60 0.92 K        cast:bust    cast: bust gold
201  244.52 0.36 C        8d13b8fc     Coins pour in a glittering cascade at the mint
202  244.88 0.78 E        2829a4c6     Boulder Dam (Part I)
203  245.66 1.10 E        2f6a257f     Man walks up to a tiny white clapboard house and goes in: 'j
204  246.76 1.37 E        2829a4c6     Boulder Dam (Part I)
205  248.13 0.89 E        211e6206     Row of identical brick row-houses down a hill: the street of
206  249.02 1.23 E        2829a4c6     Boulder Dam (Part I)
207  250.25 0.62 E        600f0eb3     [Gilmore Bros., Aviation Pioneers]
208  250.87 0.53 E bronze bdcf0d5c     Big Trains Rolling
209  251.40 0.56 E steel  599b1a2e     Cities How They Grow
210  251.96 0.53 E verd   c2682a79     Principles of Electricity
211  252.49 2.09 E gold   f0fa9f44     Big Train, The (Part I)
212  254.58 0.78 E verd   c2682a79     Principles of Electricity
213  255.36 0.88 E steel  599b1a2e     Cities How They Grow
214  256.24 0.84 E bronze bdcf0d5c     Big Trains Rolling
215  257.08 1.52 E gold   c511aae4     Aerial: endless freight train across the plains
216  258.60 1.88 K        cast:back    cast: back
217  260.48 1.12 K        cast:burner  cast: burner
218  261.60 1.39 K        cast:frog    cast: frog
219  262.99 0.39 E        600f0eb3     [Gilmore Bros., Aviation Pioneers]
220  263.38 0.46 E        2829a4c6     Boulder Dam (Part I)
221  263.84 1.16 C        1f05d828     Tiny grey house alone on a bare lot, colour: the little hous
222  265.00 1.45 C        ec168197     Colonnaded sculpture hall, gold and blue Kodachrome, 1960
223  266.45 0.59 C        1f05d828     Tiny grey house alone on a bare lot, colour: the little hous
224  267.04 1.42 K        cast:chair   cast: chair
225  268.46 1.16 C        b4153531     Empty tall window, spire and Kodachrome sunset - the Oracle'
226  269.62 1.09 C        b28831bb     Tract of little houses 1952 colour; affordable housing
227  270.71 0.99 C        1f05d828     Tiny grey house alone on a bare lot, colour: the little hous
228  271.70 13.25 F        F            dollar field: house glyphs re-flow train->jewels->floor->skyline->gold
```

## Sources
Every archival clip (129) with id, URL, title, year, source in/out, resolution and every use (film in/out, treatment) is in `source-ledger.json`. 103 come from `library/library.json`; the rest from the earlier reel and movingimagearchive.com searches. Rights are unverified for every row (a later clearance pass). Caricature check: every used frame was viewed on the 1 fps strips, and full frames of the riskier period sources (1932 banquet, Rotary banquet, 1937 Dreft ad, 1927 *Two Pay Days*, *Working Dollars* cartoon) were inspected; no racist caricature is present.

## Watched
`final-strip.jpg` (0–142 s) and `final-strip-2.jpg` (143–284 s), plus full frames either side of each act turn. Known soft spots: most sources are 320x240, so the burin re-engraving is what keeps them sharp; the drawn Oracle bust is the concurrent cast.py version, staged sinister by angle, opaque lenses, underlight and the burner hand, but its 'smile' expression (162.8) still reads friendly, and is used once as the mask.

## Repair (v8, after the critic's watch: `WATCH.json`)
Re-rendered from scratch at `VERSION = 'v8'` (240 shots, mean 1.19 s, **no shot over 2.5 s**; the old 13.25 s field shot is now eight cuts, one per re-sort). Every must-fix and content flag was handled at the root in `final.py`:

**Ending rebuilt (4:31.7 → 4:44.955).** The 700,000-point "dollar field" is gone. New `mosaic_frame()`: the fortune is a mosaic of LITTLE HOUSES on a grid, each a drawn house glyph (roof, chimney, lit window, door) 32 → 24 → 20 → 16 → 14 → 12 px (880 → 6,400 houses), every house one cell of a sharp target picture, coloured by it (targets area-averaged from the source, so 320x240 stock reads crisply at 80x45 cells, then contrast-stretched). On each onset the houses get up and fly in arcs to the cell whose brightness matches their own colour (0.3 s, staggered), so the same houses become: the drawn little house (271.7) → the Kodachrome streamliner (272.7) → jewels (273.9) → the Dairy Queen ad (274.7) → the gold eagle (276.0) → the red banquet table (276.9) → the NYSE floor (278.7) → **a Manhattan skyline built of little houses** (280.7). A brass **tally counter** (seven engraved wheels, the millions wheel never turns) counts the houses from 1 toward a million on a log curve and lands on **0,100,000** at 284.6: one power short. The film ends at full brightness on the reveal: 282.5 an ECU of his lens with the house-skyline inside it, 283.8 pull back to the underlit, tilted Oracle with both lenses full of houses, counter at 100,000, hard cut on the master's last sample. No grain pour, nothing repeats the opening.

**Content flags.**
- Gallows-like pole (old 263.84/266.45/270.71, source `1f05d828`): source dropped everywhere. The colour release (263.84) is now the drawn little house in its own full colour, burin lines letting go (eng 1 → 0); 266.45 is the gabled tract `7ab1892c` cropped (c=0.62, z 1.22-1.32) clear of a distant utility pole; 270.71 is the suburban street `f318ecae`.
- 1932 costume-dance banquet `32d6cbbc` (224.48): cut without keeping it. Replaced by the HD 1922 lunch party `8b94b9e1`; the Rotary colour banquet (223.5, soft) replaced by the HD 1919 toast at a sunlit window `8654fdf2`. Both checked at native resolution, frames every 0.5 s.
- '38,500 PERSONS DIE' card `48cf5a50` (0:51): cut from the brand run; insurance is now the 1948 insurance men at paired desks `e0e5ab5a`.
- Porky-style figural piggy bank `6308d91b` (212.3): cut; replaced by the diegetic SAVINGS teller window `2bb4feb2`.
- Brand marks are now logged per source in `source-ledger.json` (`brand_marks`).
- Every new source in this pass was viewed out of the burin at native resolution, frames every 0.5 s across the used window (`content_check` in the ledger).

**The Oracle made sinister.** The closed-eye 'smile' bust is deleted (162.81 is now his hand on the frog's pot lid, the water warmer). Every bust now uses the cast's MAN registers with overrides `EV` (menace brows, one brow up, camera below, a one-corner smirk instead of the U-grin) and a 3/4 turn plus head tilt (`EVL`/`EVR`), and a new post-burin `underlight()` that sinks the forehead and sockets and lights the chin from below. No two busts share a framing: 72.1 low ticker push into the lenses; 75.2 gold lenses glowing in a dark face from far below; 90.1 hooded eyes in ember; 116.3 lens ECU with the coin pour; 135.6 ECU of a single gold lens; 151.6 from below to gold lenses with the gold chest; 172.2 ECU of the hooded flat eyes behind clear glass; 175.7 extreme low with the white flare; 180.9/206.1/243.6 lens ECUs reflecting money; 225.3 the haloed saint on gold; 231.6 extreme low, tilted the other way; 282.5/283.8 the lenses full of houses. The shirt is no longer pure white so the flare keep-mask never makes it glitter.

**Window silhouette.** New `desk_parts()` + `hair_overlay()`: the lens rings and ear puffs that read as headphones are removed from the from-behind head; over the silhouette the light now catches fine white hair fanning off the skull, the thin glasses arms over the ears, the outer edge of the lens frames and a star glint (kept out of the burin by the keep mask). The opener (0.0) is the Cherry Coke pose with the morning paper folded on the desk; 77.1 is the paper pose, closer; 160.7 is the same room seen from far back, the man tiny at the window in the dark (no repeat of the opener framing).

**Holds and dead spots.** 0:12.6-0:17.8: the barns are now torn down by a wrecking ball (`13490c03`, `1039f3d2`) before the bigger silo. 0:36-0:39: cut on 37.1 to a bronze push on a different barn with 'THIS A BARN.' landing. 1:00-1:03: cut on 61.55 to the engraved stock certificate, which lifts on its hinge to reveal the balance sheet ('we replaced the barn with a balance sheet'). Act VII strata: the recap of act II plates is replaced by the empire the lyric lists, plates never seen before: the safes (ownership, `50c3bced` HD), the factory floor (`0fa14077` HD), the pylons (utilities, `aefd8722`), the rails from the cab (`70d2b297`), slammed in with hard cuts and hinges alternating, then lifted one per "not". Act III loop: the bust at 93.5 is now the archival bespectacled stand-in turned half away (`623f5067`), and the frog at 104.4 is now the coin sliding into his palm after the burner click, so the burner turns lead to the pot, the palm, then the shadow.

**Type.** `type_mask()` shrinks any line to fit 80 % of the frame ('THIS HOW YOU SAVE.' no longer touches the edges); `type_layer()` cuts every letter into a dark counter-sunk bed, and 'THIS IS BILL.' sits on a plate darkened to 0.62, so gold-on-gold reads.

**Soft sources.** The crowd plate (220.17) is now the BANK on the corner (`2bb4feb2`, 640x480); the shack is the 1920x1080 `5d528b30`; the hand-pump smear is replaced by the 1920x1080 household basin `fd923380` (verdigris, the sink motif); the Rotary colour banquet by the HD toast.

**Still weak (honest).** The mosaic's DQ and gold-coin targets are near-monochrome, so those two re-sorts read more as texture-with-houses than as pictures; the busts still carry the cast's grin (smaller, one-sided, but present); most archival stock is still 320x240 under the burin.

### v8 cut list (supersedes the v7 list above; shot, in, out, dur, kind, source/cast, plate)
```
  0    0.00    2.07  2.07 K cast:desk              
  1    2.07    3.60  1.53 E b4153531               
  2    3.60    5.40  1.80 E 9e9fce2e               
  3    5.40    7.33  1.93 E d13e4999               
  4    7.33    8.39  1.07 E 81961dbe               
  5    8.39   10.14  1.74 E 8070ee80               
  6   10.14   11.44  1.30 E fa3ded4a               
  7   11.44   12.56  1.12 E 324c9e79               
  8   12.56   13.38  0.81 E bd7991e0               
  9   13.38   14.79  1.42 E 13490c03               
 10   14.79   15.05  0.26 E 67f1daa0               
 11   15.05   16.30  1.25 E 1039f3d2               
 12   16.30   17.77  1.47 E 1bc218fc               
 13   17.77   19.75  1.97 E bdcf0d5c               
 14   19.75   20.79  1.04 E d799093a       steel   
 15   20.79   21.90  1.11 E 408b1444               
 16   21.90   23.08  1.18 E ba81ec8c               
 17   23.08   25.33  2.25 K cast:frog              
 18   25.33   26.41  1.08 E 8070ee80       gold    
 19   26.41   27.25  0.84 E db558592       gold    
 20   27.25   28.38  1.13 E b7c2d9ea       gold    
 21   28.38   29.25  0.87 E 8d13b8fc       gold    
 22   29.25   31.01  1.76 E aab1cec3       gold    
 23   31.01   32.18  1.17 E 8287cff3       gold    
 24   32.18   33.33  1.15 E e5836bb8       gold    
 25   33.33   34.94  1.61 E 5b5fe38d       gold    
 26   34.94   36.05  1.11 E 8ba293db               
 27   36.05   37.10  1.05 E c3bc9cd6               
 28   37.10   38.51  1.41 E 8ba293db       bronze  
 29   38.51   39.60  1.09 E 600f0eb3               
 30   39.60   40.55  0.95 E 67f1daa0       bronze  
 31   40.55   41.27  0.72 E bdcf0d5c               
 32   41.27   42.40  1.13 E f0fa9f44       steel   
 33   42.40   43.50  1.10 E 599b1a2e               
 34   43.50   44.61  1.11 E c2682a79       verd    
 35   44.61   45.78  1.17 E f942c683       gold    
 36   45.78   47.54  1.76 E c511aae4       bronze  
 37   47.54   48.09  0.55 E b60d2e57       gold    
 38   48.09   48.64  0.55 E 8fc42ff9       steel   
 39   48.64   49.19  0.55 E 683d17db       copper  
 40   49.19   49.74  0.55 E edfe5b00       steel   
 41   49.74   50.29  0.55 E b58f0372       bronze  
 42   50.29   50.84  0.55 E 18d9bf16       copper  
 43   50.84   51.39  0.55 E e0e5ab5a       steel   
 44   51.39   51.94  0.55 E 95189fec       gold    
 45   51.94   52.49  0.55 E a71b33dd       steel   
 46   52.49   53.34  0.85 E 45cc7bca       gold    
 47   53.34   54.32  0.98 E c511aae4               
 48   54.32   55.44  1.12 E f0fa9f44       steel   
 49   55.44   56.37  0.93 E f9d2bac5       verd    
 50   56.37   57.31  0.94 E c2682a79       steel   
 51   57.31   58.50  1.19 E 8070ee80               
 52   58.50   58.94  0.44 E f036a407       gold    
 53   58.94   60.35  1.41 E 0755ead4       gold    
 54   60.35   61.55  1.20 E 600f0eb3               
 55   61.55   62.81  1.26 E aab1cec3       gold    
 56   62.81   63.68  0.87 E 3b9d2889       steel   
 57   63.68   64.40  0.72 E 9af58e95       steel   
 58   64.40   65.07  0.67 E 5b5fe38d       gold    
 59   65.07   65.97  0.89 E 3ad13043       steel   
 60   65.97   67.99  2.02 E c8e6dab7       bronze  
 61   67.99   68.58  0.59 E ba572c86       bronze  
 62   68.58   69.62  1.04 E 3b9d2889       steel   
 63   69.62   70.84  1.22 E b4153531       gold    
 64   70.84   72.14  1.30 K cast:back              
 65   72.14   73.76  1.62 K cast:bust              
 66   73.76   75.20  1.44 E c8187763       gold    
 67   75.20   76.16  0.96 K cast:bust              
 68   76.16   77.09  0.93 E b4153531       gold    
 69   77.09   78.83  1.74 K cast:desk              
 70   78.83   79.92  1.09 K cast:can       copper  
 71   79.92   80.99  1.07 E 54555588               
 72   80.99   82.10  1.11 E e929bb69       gold    
 73   82.10   83.28  1.18 K cast:palm      gold    
 74   83.28   84.06  0.78 E ac2008e0       steel   
 75   84.06   85.30  1.24 E 5a8ed43b               
 76   85.30   86.77  1.47 E d2ed8576               
 77   86.77   88.00  1.23 E c2a64396               
 78   88.00   89.01  1.01 E c7d6c14d       steel   
 79   89.01   90.11  1.09 E 2ffdfa49       steel   
 80   90.11   91.92  1.81 K cast:bust      ember   
 81   91.92   93.46  1.54 K cast:stroke            
 82   93.46   94.70  1.24 E 623f5067       steel   
 83   94.70   95.60  0.90 E b42b8986       steel   
 84   95.60   97.07  1.47 E f2894ed0       steel   
 85   97.07   98.30  1.23 E 07519298       bronze  
 86   98.30   99.53  1.23 K cast:frog              
 87   99.53  101.00  1.47 K cast:burner            
 88  101.00  102.20  1.20 E 704b05e2               
 89  102.20  103.30  1.10 E d1a53bd9       steel   
 90  103.30  104.43  1.13 E 5470d346       steel   
 91  104.43  105.50  1.07 K cast:palm      gold    
 92  105.50  106.60  1.10 E 7d284657       verd    
 93  106.60  107.27  0.67 E 693dc5be       steel   
 94  107.27  108.36  1.09 E 0dcb05f1               
 95  108.36  110.60  2.24 K cast:shadow            
 96  110.60  111.80  1.20 E f5f048cf       steel   
 97  111.80  114.09  2.29 K cast:burner            
 98  114.09  115.25  1.16 E 0407058f               
 99  115.25  116.34  1.09 E c2a64396               
100  116.34  117.42  1.08 K cast:bust              
101  117.42  119.90  2.48 E a589e5d3       steel   
102  119.90  121.30  1.40 E b8bd8d63       gold    
103  121.30  122.61  1.31 E e5836bb8       gold    
104  122.61  123.22  0.60 E f221f77a       gold    
105  123.22  124.30  1.08 E c20c3729       gold    
106  124.30  125.42  1.12 E 623e9711       gold    
107  125.42  127.09  1.67 K cast:palm      gold    
108  127.09  128.40  1.31 E 000f3579               
109  128.40  129.70  1.30 E c40401a6       steel   
110  129.70  130.84  1.14 E 6a6f1d6a       gold    
111  130.84  132.20  1.36 E f22b6dc8       gold    
112  132.20  133.43  1.23 E b1c278e3       steel   
113  133.43  134.53  1.09 E 91eea98b       gold    
114  134.53  135.58  1.06 E 715d2a98       gold    
115  135.58  137.30  1.72 K cast:bust              
116  137.30  138.74  1.44 E e5836bb8       gold    
117  138.74  140.21  1.47 K cast:chair             
118  140.21  140.77  0.56 E 408b1444       steel   
119  140.77  142.30  1.53 K cast:frog              
120  142.30  144.66  2.36 K cast:burner            
121  144.66  145.07  0.41 E 72581186       gold    
122  145.07  146.50  1.43 E 799360eb       gold    
123  146.50  147.60  1.10 E 86990282       gold    
124  147.60  149.30  1.70 E 8ffeee5d       gold    
125  149.30  151.62  2.31 K cast:shadow            
126  151.62  153.73  2.11 K cast:bust              
127  153.73  155.85  2.12 E 8ba44aa3       gold    
128  155.85  156.99  1.14 E 14b7801e               
129  156.99  158.01  1.02 E 0c0f4cbf       steel   
130  158.01  159.30  1.29 E ec168197       gold    
131  159.30  160.66  1.36 E c8187763       gold    
132  160.66  162.81  2.15 K cast:desk              
133  162.81  164.13  1.32 K cast:stroke            
134  164.13  165.42  1.29 E f22b6dc8       gold    
135  165.42  166.60  1.18 E bbccfe44       steel   
136  166.60  167.66  1.06 E 70032bb6       steel   
137  167.66  168.50  0.84 E 88b6baf2       steel   
138  168.50  169.73  1.23 E a9712ff1       steel   
139  169.73  171.00  1.27 E 2ffdfa49       steel   
140  171.00  172.19  1.19 K cast:frog              
141  172.19  173.62  1.43 K cast:bust              
142  173.62  175.00  1.38 E c511aae4       gold    
143  175.00  175.70  0.70 E 8d13b8fc       gold    
144  175.70  177.04  1.34 K cast:bust              
145  177.04  178.78  1.74 K cast:burner            
146  178.78  180.00  1.22 E ffa9938b               
147  180.00  180.92  0.92 E 6e3fa731       verd    
148  180.92  182.80  1.88 K cast:bust              
149  182.80  183.90  1.10 C 221ee09a               
150  183.90  184.90  1.00 E c8187763       gold    
151  184.90  186.72  1.82 C 8813bc14               
152  186.72  188.90  2.18 K cast:can               
153  188.90  190.02  1.12 E 1f856017       steel   
154  190.02  191.54  1.52 E d799093a       steel   
155  191.54  192.25  0.71 E e929bb69       gold    
156  192.25  193.50  1.25 E 715d2a98       gold    
157  193.50  194.59  1.09 E 85675fa1       verd    
158  194.59  195.07  0.48 E c0011d91       verd    
159  195.07  196.40  1.33 E c3557b98       verd    
160  196.40  198.00  1.60 K cast:sink      verd    
161  198.00  199.44  1.44 E aebd6237       verd    
162  199.44  200.29  0.86 E d4d951cf       steel   
163  200.29  202.05  1.75 E ba81ec8c       steel   
164  202.05  203.30  1.25 E 1f856017       steel   
165  203.30  204.93  1.63 K cast:frog              
166  204.93  206.08  1.15 K cast:shadow            
167  206.08  207.18  1.10 K cast:bust              
168  207.18  208.22  1.04 E 2b7dc36c               
169  208.22  210.60  2.38 E 69209186       steel   
170  210.60  212.30  1.70 E ed6c2a94       gold    
171  212.30  214.01  1.71 E 2bb4feb2       gold    
172  214.01  215.60  1.59 K cast:palm      gold    
173  215.60  217.29  1.69 K cast:frog              
174  217.29  218.45  1.16 E 69209186       steel   
175  218.45  219.50  1.05 E adf899c9               
176  219.50  220.17  0.67 C 4d9c1fbd               
177  220.17  220.97  0.80 E 2bb4feb2       steel   
178  220.97  221.88  0.90 E c3be0375       steel   
179  221.88  222.60  0.72 E 5d528b30               
180  222.60  223.50  0.90 E fd923380       verd    
181  223.50  224.48  0.98 E 8654fdf2       gold    
182  224.48  225.27  0.79 E 8b94b9e1       gold    
183  225.27  226.41  1.14 K cast:bust      gold    
184  226.41  227.45  1.04 E 206f4074               
185  227.45  228.03  0.58 E 87cbc3ca               
186  228.03  229.06  1.03 E a43e2358       steel   
187  229.06  230.15  1.08 E 704b05e2               
188  230.15  231.00  0.85 C 05242181               
189  231.00  231.62  0.62 C b60d2e57               
190  231.62  233.36  1.74 K cast:bust              
191  233.36  234.44  1.08 C c7589243               
192  234.44  235.81  1.37 C 325aa49a               
193  235.81  236.40  0.59 E 206f4074               
194  236.40  237.55  1.15 C 8ffeee5d               
195  237.55  238.29  0.74 E fae13ae5       gold    
196  238.29  239.40  1.11 E 988e2d32       gold    
197  239.40  240.11  0.71 E db558592       gold    
198  240.11  240.68  0.57 K cast:frog              
199  240.68  241.60  0.92 C 35524093               
200  241.60  242.90  1.30 K cast:burner            
201  242.90  243.60  0.70 E 6e3fa731       verd    
202  243.60  244.52  0.92 K cast:bust              
203  244.52  244.88  0.36 C 8d13b8fc               
204  244.88  245.66  0.78 E 2829a4c6               
205  245.66  246.76  1.10 E 2f6a257f               
206  246.76  248.13  1.37 E 2829a4c6               
207  248.13  249.02  0.89 E 211e6206               
208  249.02  250.25  1.23 E 2829a4c6               
209  250.25  250.87  0.62 E 50c3bced       gold    
210  250.87  251.40  0.53 E 0fa14077       steel   
211  251.40  251.96  0.56 E aefd8722       verd    
212  251.96  252.49  0.53 E 70d2b297       copper  
213  252.49  254.58  2.09 E 70d2b297       copper  
214  254.58  255.36  0.78 E aefd8722       verd    
215  255.36  256.24  0.88 E 0fa14077       steel   
216  256.24  257.08  0.84 E 50c3bced       gold    
217  257.08  258.60  1.52 E c511aae4       gold    
218  258.60  260.48  1.88 K cast:back              
219  260.48  261.60  1.12 K cast:burner            
220  261.60  262.99  1.39 K cast:frog              
221  262.99  263.38  0.39 E 600f0eb3               
222  263.38  263.84  0.46 E 2829a4c6               
223  263.84  265.00  1.16 K cast:house             
224  265.00  266.45  1.45 C ec168197               
225  266.45  267.04  0.59 C 7ab1892c               
226  267.04  268.46  1.42 K cast:chair             
227  268.46  269.62  1.16 C b4153531               
228  269.62  270.71  1.09 C b28831bb               
229  270.71  271.70  0.99 C f318ecae               
230  271.70  272.71  1.01 M M                      
231  272.71  273.86  1.15 M M                      
232  273.86  274.74  0.88 M M                      
233  274.74  275.95  1.21 M M                      
234  275.95  276.88  0.93 M M                      
235  276.88  278.72  1.85 M M                      
236  278.72  280.74  2.02 M M                      
237  280.74  282.49  1.75 M M                      
238  282.49  283.82  1.32 K cast:bust              
239  283.82  284.95  1.14 K cast:bust              
240 shots; mean 1.19 s
```
