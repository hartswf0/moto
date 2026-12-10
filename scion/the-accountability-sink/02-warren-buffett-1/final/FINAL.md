# FINAL — 02 Warren Buffett (1)

Render: `out/final.mp4`, 1280x720, 24 fps, H.264 (crf 25). Master Opus is stream-copied, so the audio is bit-identical. Runtime is 0–214.738 s.
Code: `engine.py` (grading, paper, type, cast helpers) and `final.py` (scenes, renderers, chunked render). To re-run: `python3 -I final.py`, `python3 -I final.py strip`, or `python3 -I final.py shots`.
Strips: `final-strip.jpg`, `final-strip-2.jpg` (1 fps). Sources: `source-ledger.json` (80 entries).
Medium: full-colour Saul Bass paper cutouts over parade archive, graded oxblood/red/cream. Mono archive is duotoned; Kodachrome is pushed warm.
Cuts: 153 shots, each 0.45–2.5 s, every one snapped to a measured librosa onset. Heat rises from 0.05 to 1.0 across the acts.

## Acts
- **I. The Parade Forms (0–23.6):** proscenium opener; Rex parade; Oracle back silhouette and desk silhouette; $157 / BILLION over vault and bullion; diptychs; hand on a Cherry Coke can; traces.
- **II. The Corporate Celebration (23.6–48.1):** Chevrolet chorus, Rotary banquet, Frigidaire; camel silhouette. Bass title EVERYBODY RELAX. / THIS A CAMEL. (31–35). The camel joins the parade. Frog first appears (43.1). A hand turns the burner and strokes the lid.
- **III. We Ran the Numbers (48.1–87.0):** ticker, clerks, broker; Oracle reveal at 62.3 (mask smile, slip, ticker lenses). Money barrage 69.4–87.
- **IV. The Ruler (87.0–127.8):** ruler titles; palace vs. bank-run queue and shift gate; breakfast bag and BURGERS sign. MIDPOINT shadow wall over the workers (105.6–111). Castle, yacht, mansion, limo. Burner notches intercut with the frog; the sink drain swallows coins, house and frog.
- **V. Capital / Widow / Sow (127.8–158.0):** RELAX. THIS CAPITAL.; banquets; the widow's two coins (137.1–140.8); his palm; watches; sow/sprout titles; freight; frog at heat 0.74.
- **VI. The Annual Meeting (158.0–193.0):** loudest act. The tithe: on every other beat a token is cut from the frame into the ledger camel. Then ceilings, insurance clerks, brand-parade floats (172.4–178.9), the camel vs. the needle, empty chairs, silver dollars, a flaring Oracle.
- **VII. The Inevitable Ending (193.0–214.738):** camels filled with parade intercut with the boiling frog; shadow wall; white lenses; desk sip against an ember sky; rocking chair; empty window. Needle ending: the eye widens on onsets 209.2 / 209.7 / 211.3 / 212.1 / 213.0, then a hard cut on the last sample.

## Motifs / cast
- frog (5+ passes, heating); sink/drain
- workers (clerks, shift gate, assembly, shadow wall); corporate ads (Chevrolet, Frigidaire, Rotary, drive-in)
- Berkshire brand analogues on paper floats: Duracell, DQ, See's, Coca-Cola, Heinz, BNSF, Benjamin Moore, Clayton, NetJets, Fruit of the Loom, Borsheims
- Oracle, never with a real face: sinister caricature, back view, desk silhouette, hands, shadow wall, traces
- camel, needle, widow's coins, empty chair, little house, clocks, Rex parade

## Money shots (archival)
db558592 vault door, b7c2d9ea bullion cart, 72f206a1 bullion bars, c7589243 gold ingots, 91eea98b molten silver, 6f4290de silver dollars, 43c87583 counting room, f221f77a cash conveyor, c20c3729 $100 bills, ed6c2a94 pennies, d480d9ba coin sacks, 4ac66a9f counting machine, 72581186 palace, 7a4f7c1d island castle, 325aa49a yacht, 1e13e74d mansion, 99084d6e limousine, 39d6b8c4 watches, cde15650 jewels, plus gilded interiors and banquets.

## Content check
I viewed every archival window on a 460-tile contact sheet and found no racist caricature. Two clips were cut for safety:
- 6973c4e1: caricatured faces.
- 7fc0a4be: identifiable cameleer.

## Cut list (start, dur, kind, source)
```
   0.000  1.75 opener   
   1.753  2.00 a        rex_crowd
   3.750  1.47 a        rex_flower
   5.224  1.96 cast     rex_palm
   7.187  1.61 a        rex_teal
   8.800  2.22 cast     desk
  11.020  1.81 num      db558592
  12.829  1.51 num      72f206a1
  14.340  1.50 dip      
  15.836  1.61 dip      
  17.450  1.70 dip      
  19.145  1.81 cast     hand_can
  20.956  0.75 a        rex_red
  21.711  1.87 cast     traces
  23.580  1.07 a        933fd809
  24.648  1.71 a        2afc78a1
  26.355  0.99 a        dc821998
  27.341  0.71 a        b3794af0
  28.050  1.61 a        933fd809
  29.663  1.38 cast     camel_sil
  31.045  1.98 title    ['EVERYBODY', 'RELAX.']
  33.030  1.95 title    ['THIS A CAMEL.']
  34.981  1.74 cast     rex_arch
  36.722  1.48 a        camelsil
  38.197  2.21 a        camelsil
  40.403  0.51 cast     rex_flower
  40.914  2.20 a        662b7668
  43.119  1.24 cast     frog
  44.362  0.74 a        36819db7
  45.105  1.96 cast     frog
  47.067  1.02 cast     lid
  48.090  1.38 a        8287cff3
  49.470  0.80 a        f2894ed0
  50.271  0.50 a        221ee09a
  50.770  1.25 a        9af58e95
  52.024  1.26 a        e3d16032
  53.283  0.68 a        c8e6dab7
  53.963  1.40 a        4ac66a9f
  55.360  1.49 cast     needle_camel
  56.854  1.52 a        camelsil
  58.375  1.45 a        c8187763
  59.826  2.48 a        86990282
  62.311  1.34 cast     oracle
  63.646  1.11 cast     oracle
  64.760  1.49 a        18d9bf16
  66.247  0.48 cast     oracle
  66.723  1.73 a        f6433334
  68.452  0.91 a        b5bb1c4f
  69.358  1.05 a        db558592
  70.403  1.47 a        b7c2d9ea
  71.877  1.01 a        c7589243
  72.887  1.99 a        ac2008e0
  74.873  0.72 a        91eea98b
  75.593  2.23 cast     frog
  77.822  1.11 a        43c87583
  78.929  1.60 a        f221f77a
  80.527  1.14 a        c20c3729
  81.664  0.84 a        ed6c2a94
  82.500  2.19 cast     palm
  84.695  1.52 a        221ee09a
  86.216  0.92 a        d480d9ba
  87.133  2.16 title    ['EVERYBODY RELAX.', 'THIS A RULER.']
  89.292  1.95 title    ['THIS A RULER.']
  91.240  0.87 a        72581186
  92.114  1.59 a        799360eb
  93.704  1.98 a        d0efafc1
  95.689  1.35 a        a43e2358
  97.036  1.46 a        d2ed8576
  98.499  1.48 cast     d2ed8576
  99.974  1.45 a        7c8cecb3
 101.425  1.87 cast     bag
 103.294  1.52 a        96beebf8
 104.815  0.79 a        b58f0372
 105.604  2.37 cast     shadow
 107.973  1.42 a        97e9dfbc
 109.397  1.59 cast     shadow
 110.991  1.96 a        7a4f7c1d
 112.953  0.99 a        325aa49a
 113.940  1.67 a        1e13e74d
 115.606  1.54 a        99084d6e
 117.145  1.00 cast     burner
 118.143  0.97 cast     frog
 119.118  0.74 cast     burner
 119.861  1.23 cast     frog
 121.092  0.74 cast     oracle
 121.835  1.49 cast     sink
 123.321  0.50 a        f79b2427
 123.820  1.23 a        1f05d828
 125.051  1.00 a        7346d01a
 126.050  1.71 a        rex_crowd
 127.756  1.72 a        rex_palm
 129.474  0.91 a        rex_cart
 130.380  1.31 a        rex_red
 131.692  2.46 title    ['RELAX.', 'THIS CAPITAL.']
 134.153  0.98 a        8654fdf2
 135.129  1.94 a        2afc78a1
 137.067  1.85 cast     widow
 138.919  1.85 cast     widow
 140.771  1.51 cast     palm
 142.280  1.37 a        39d6b8c4
 143.650  1.29 a        e19c52da
 144.939  2.22 title    ['EVERYBODY RELAX.', 'WATCH ME SOW.']
 147.156  1.19 a        3e0c591a
 148.341  2.25 title    ['WATCH ME SOW.']
 150.593  1.23 a        c511aae4
 151.822  0.96 a        b63bf343
 152.787  1.49 cast     frog
 154.281  1.03 a        221ee09a
 155.307  1.43 cast     oracle
 156.740  1.23 a        db558592
 157.970  0.80 a        c8187763
 158.766  1.72 a        72581186
 160.485  0.84 a        47caf0ed
 161.328  1.40 a        rex_arch
 162.725  0.74 a        c7589243
 163.468  0.98 a        e9b6df36
 164.444  1.68 a        8ffeee5d
 166.127  0.80 a        bbccfe44
 166.924  1.12 a        rex_cart
 168.043  1.07 a        86990282
 169.111  1.21 a        d0efafc1
 170.318  1.02 a        eaf16419
 171.341  1.10 a        dc821998
 172.440  1.83 brands   
 174.266  1.72 brands   
 175.984  1.30 brands   
 177.284  1.61 brands   
 178.898  2.00 cast     needle_camel
 180.895  0.80 a        408b1444
 181.696  1.92 cast     chair
 183.612  1.20 a        coffee
 184.808  0.91 cast     oracle
 185.713  1.90 a        6f4290de
 187.617  1.13 a        27650769
 188.743  0.75 a        coffee
 189.498  1.16 a        db558592
 190.656  1.25 cast     palm
 191.901  1.10 a        rex_teal
 193.004  1.15 camelfill 
 194.154  1.47 cast     frog
 195.620  1.25 camelfill 
 196.870  0.98 cast     shadow
 197.846  2.23 camelfill 
 200.075  0.49 cast     oracle
 200.562  1.74 cast     frog
 202.304  1.72 cast     burner
 204.022  0.75 camelfill 
 204.777  1.71 cast     desk
 206.483  1.24 cast     chair
 207.726  1.49 a        b4153531
 209.212  2.04 needle   
 211.255  1.72 needle   
 212.973  1.76 needle   
```
