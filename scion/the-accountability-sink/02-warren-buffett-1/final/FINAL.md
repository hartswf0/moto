# FINAL — 02 Warren Buffett (1)

Render: `out/final.mp4`, 1280x720, 24 fps, H.264 (crf 21), 113 MB, 214.750 s. The master Opus stream is stream-copied, so the audio is bit-identical to `.masters/02.ogg` (see Repair, delivery). Runtime is 0–214.738 s.
Code: `engine.py` (sources, grading, paper, type, cast helpers) and `final.py` (scenes, renderers, chunked render). To re-run: `python3 -I final.py`, `python3 -I final.py strip`, `python3 -I final.py shots`, `python3 -I ledger.py`.
Strips: `final-strip.jpg`, `final-strip-2.jpg` (1 fps). Sources: `source-ledger.json`. Critic verdict on the pre-repair cut: `WATCH.json`.
Medium (FINAL-BRIEF row 02): full-colour Saul Bass paper cutouts over parade archive, graded oxblood/red/cream. Mono archive is duotoned red; Kodachrome stays saturated. No sepia wash.
Cuts: 168 shots, every cut on a measured librosa onset; longest shot 2.37 s; shots over 2.5 s: 0. Heat rises 0.05 → 1.0 across the acts.

## Acts
- **I. The Parade Forms (0–23.6):** proscenium opener; Rex parade; the Oracle's back cut out against the crowd; desk/window silhouette with the newspaper; $157 / BILLION over vault and bullion; diptychs; long fingers on the Cherry Coke can; traces.
- **II. The Corporate Celebration (23.6–48.1):** Chevrolet chorus, Rotary banquet, Frigidaire; camel silhouette. Bass titles in four hard cuts: EVERYBODY / RELAX. / THIS A CAMEL. / THIS A CAMEL. (closer). The camel joins the parade. The frog enters (43.1); the hand strokes the lid.
- **III. We Ran the Numbers (48.1–87.0):** ticker, clerks, digits, brokers, then an accelerating onset-cut run (52–62) of the 1928 clerks' floor, the quotation board, endless desks, the chalked exchange board, the 1927 paymaster, molten metal, hands passing money, the safe wheel, the 1920s panic crowd, ingot racks, the vault gate and the tiny silhouette inside the round vault hatch. **Reveal at 62.3:** the Oracle from below, 3/4, underlit, gold opaque lenses; the kind mask flickers in for 6 frames at 62.8; the ticker-lens slip lands at 63.6. Money barrage 69.4–87.
- **IV. The Ruler (87.0–127.8):** ruler titles; palace vs bank-run queue and shift gate; breakfast bag (second pass worse: crushed, cans piling up, underlit). MIDPOINT shadow wall over the workers (105.6–111). Full-bleed castle / bank-run crowd / yacht / clerks' pool / mansion / limousine (111–117). Burner notches and frog; the sink drain swallows coins, house and frog; CLOSED on the bank door.
- **V. Capital / Widow / Sow (127.8–158.0):** the parade has become the crowd at the exchange (Wall St crowd, columns, FIRST NATIONAL BANK hall); RELAX. / THIS CAPITAL.; banquets; the widow's two coins with a slow push-in and coin glints; his palm; watches; sow/sprout; freight; frog at heat 0.74; the Oracle leaning in, gold lenses; vault bolts.
- **VI. The Annual Meeting (158.0–193.0):** loudest act. The tithe: on every other beat a coin is punched out of the moving picture and flies on a gold-trailed arc into the ledger camel, which is assembled bottom-up from torn ledger paper and brand-label scraps. Ceilings, Berlin ballroom, banquet, insurance clerks, roulette; the brand parade intercut with full-bleed chocolate packing, the streamliner and the candy line; camel vs needle; empty chairs; silver dollars; the flaring Oracle from below; top hats.
- **VII. The Inevitable Ending (193.0–214.738):** camels filled with the parade and then with the money it paid in, intercut with the boiling frog, the shadow wall, the white-lens Oracle, the burner; desk sip on ember; rocking chair; empty window. **Needle ending (209.2–214.738):** a steel needle seen from below with a bevelled eye and a red thread; the parade camel's head and forelegs pass through the eye, which stretches on 8 measured onsets; cuts every 0.85–1.1 s: wide → gold-lens glint → camel head through the eye → the needle point dropping toward the crowd → the crowd inside the camel framed by the eye → widest; hard cut on the last sample.

## Motifs / cast (cast.py imported, never copied)
- frog in the heating pot (5+ passes), hand stroking the lid, hand turning the burner; sink/drain
- workers (clerks, quotation boards, shift gate, assembly, insurance pool, shadow wall); corporate ads (Chevrolet, Frigidaire, Rotary, drive-in)
- Berkshire brand analogues: paper floats and ledger scraps (See's, Coca-Cola, DQ, Duracell, Heinz, BNSF, GEICO, NetJets, Borsheims, Benjamin Moore, Fruit of the Loom, Clayton)
- the Oracle, never his real face: back view, desk silhouette, underlit low-angle caricature with opaque gold/ticker/white lenses, hands, shadow wall, traces (Cherry Coke, breakfast bag, newspaper)
- camel and needle, widow's coins, empty chair, little house, clocks, Rex parade

## Money shots (archival)
db558592 vault door, b7c2d9ea bullion cart, 72f206a1 bullion bars, c7589243 gold ingots, 91eea98b molten silver, a725e070 molten pour, 47af3fa7 ingot racks, 623e9711 silver-coin mountain, 6f4290de silver dollars, 7a6ff37f coins/gems, e8288b13 banker counting bills, f221f77a cash conveyor, c20c3729 $100 bills, 1dccd3c3 safe wheel, 64da8189 vault gate, 4c951b23 vault hatch, 988e2d32 vault bolts, fae13ae5 steel hatch, 72581186 palace, 7a4f7c1d island castle, 325aa49a yacht, 1e13e74d mansion, 99084d6e limousine, d0efafc1 marble staircase, e9b6df36 banquet, 39d6b8c4 watches, plus gilded ceilings, ballrooms and banquets. Castle, yacht, mansion, limousine, staircase and banquet now run full-bleed with a push-in.

## Content check
Every decoded frame of every Rex window was viewed on contact sheets (`out/audit/rex-*.jpg`, 602 frames) with 2x crops of the floats and street decorations; no blackface or minstrel imagery. The hanging jester street-decorations in the top third of rex_red / rex_crowd (faces unreadable at 320x240) are cropped at decode, so they reach no frame, fill or matte. Every new library source was viewed at 4 fps across its whole window (`out/audit/new-*.jpg`, `fae-0.jpg`). Cut for safety earlier: 6973c4e1 (caricatured faces), 7fc0a4be (identifiable cameleer). Dropped in this repair: c7589243 past 1.0 s (dissolve into costumed guards), f97b3f66 (1989 street with modern cars).

## Cut list (start, dur, kind, source)
```
   0.000  1.75 opener    
   1.753  2.00 a         rex_crowd
   3.750  1.47 a         rex_flower
   5.224  1.96 cast      rex_palm
   7.187  1.61 a         rex_teal
   8.800  2.22 cast      desk
  11.020  1.81 num       db558592
  12.829  1.51 num       72f206a1
  14.340  1.50 dip       
  15.836  1.61 dip       
  17.450  1.70 dip       
  19.145  1.81 cast      hand_can
  20.956  0.75 a         rex_red
  21.711  1.87 cast      traces
  23.580  1.07 a         933fd809
  24.648  1.71 a         2afc78a1
  26.355  0.99 a         dc821998
  27.341  0.71 a         b3794af0
  28.050  1.61 a         933fd809
  29.663  1.38 cast      camel_sil
  31.045  1.13 title     EVERYBODY
  32.171  0.86 title     RELAX.
  33.030  1.10 title     THIS A CAMEL.
  34.133  0.85 title     THIS A CAMEL.
  34.981  1.74 cast      rex_arch
  36.722  1.48 a         camelsil
  38.197  2.21 a         camelsil
  40.403  0.51 cast      rex_flower
  40.914  2.20 a         662b7668
  43.119  1.24 cast      frog
  44.362  0.74 a         36819db7
  45.105  1.96 cast      frog
  47.067  1.02 cast      lid
  48.090  0.90 a         8287cff3
  48.994  1.28 a         f2894ed0
  50.271  0.50 a         221ee09a
  50.770  1.25 a         9af58e95
  52.024  0.72 a         054c001e
  52.744  1.22 a         165014b7
  53.963  0.96 a         88b6baf2
  54.927  1.07 a         a27c3714
  56.000  0.85 a         3b9d2889
  56.854  0.55 a         a725e070
  57.400  0.97 a         c33d39ad
  58.375  0.43 a         1dccd3c3
  58.801  0.70 a         97cda27d
  59.501  0.94 a         47af3fa7
  60.438  0.94 a         64da8189
  61.374  0.94 a         4c951b23
  62.311  1.34 cast      oracle
  63.646  1.11 cast      oracle
  64.760  1.49 a         18d9bf16
  66.247  0.48 cast      oracle
  66.723  1.73 a         f6433334
  68.452  0.91 a         b5bb1c4f
  69.358  1.05 a         db558592
  70.403  1.47 a         b7c2d9ea
  71.877  1.01 a         c7589243
  72.887  1.99 a         7a6ff37f
  74.873  0.72 a         91eea98b
  75.593  2.23 cast      frog
  77.822  1.11 a         e8288b13
  78.929  1.60 a         f221f77a
  80.527  1.14 a         c20c3729
  81.664  0.84 a         623e9711
  82.500  2.19 cast      palm
  84.695  1.52 a         221ee09a
  86.216  0.92 a         50c3bced
  87.133  2.16 title     EVERYBODY RELAX. / THIS A RULER.
  89.292  1.95 title     THIS A RULER.
  91.240  0.87 a         72581186
  92.114  1.59 a         799360eb
  93.704  1.98 a         d0efafc1
  95.689  1.35 a         a43e2358
  97.036  1.46 a         d2ed8576
  98.499  1.48 cast      d2ed8576
  99.974  1.45 a         7c8cecb3
 101.425  1.87 cast      bag
 103.294  1.52 a         96beebf8
 104.815  0.79 a         b58f0372
 105.604  2.37 cast      shadow
 107.973  1.42 a         97e9dfbc
 109.397  1.59 cast      shadow
 110.991  1.24 a         7a4f7c1d
 112.234  0.72 a         d7f40e3b
 112.953  0.99 a         325aa49a
 113.940  1.15 a         bbccfe44
 115.094  1.03 a         1e13e74d
 116.119  1.03 a         99084d6e
 117.145  1.00 cast      burner
 118.143  0.97 cast      frog
 119.118  0.74 cast      burner
 119.861  1.23 cast      frog
 121.092  0.74 cast      oracle
 121.835  1.49 cast      sink
 123.321  0.50 a         f79b2427
 123.820  1.23 a         1f05d828
 125.051  1.00 a         7346d01a
 126.050  1.71 a         c3be0375
 127.756  1.72 a         d7f5da90
 129.474  0.91 a         4e8420ad
 130.380  1.31 a         9259a269
 131.692  1.23 title     RELAX.
 132.923  1.23 title     THIS CAPITAL.
 134.153  0.98 a         8654fdf2
 135.129  1.94 a         32d6cbbc
 137.067  1.85 cast      widow
 138.919  1.85 cast      widow
 140.771  1.51 cast      palm
 142.280  1.37 a         39d6b8c4
 143.650  1.29 a         e19c52da
 144.939  2.22 title     EVERYBODY RELAX. / WATCH ME SOW.
 147.156  1.19 a         3e0c591a
 148.341  2.25 title     WATCH ME SOW.
 150.593  1.23 a         c511aae4
 151.822  0.96 a         b63bf343
 152.787  1.49 cast      frog
 154.281  1.03 a         221ee09a
 155.307  1.43 cast      oracle
 156.740  1.23 a         988e2d32
 157.970  0.80 a         c8187763
 158.766  1.72 a         72581186
 160.485  0.84 a         47caf0ed
 161.328  1.40 a         8fa2b113
 162.725  0.74 a         c7589243
 163.468  0.98 a         e9b6df36
 164.444  1.68 a         925ae363
 166.127  0.80 a         e0e5ab5a
 166.924  1.12 a         33e35faa
 168.043  1.07 a         86990282
 169.111  1.21 a         d0efafc1
 170.318  1.02 a         eaf16419
 171.341  1.10 a         dc821998
 172.440  0.59 brands    rex_flower
 173.035  1.23 a         683d17db
 174.266  1.30 brands    rex_teal
 175.566  1.18 a         30f21f82
 176.745  1.08 brands    rex_palm
 177.822  1.08 a         10c52146
 178.898  2.00 cast      needle_camel
 180.895  0.80 a         408b1444
 181.696  1.92 cast      chair
 183.612  1.20 a         coffee
 184.808  0.91 cast      oracle
 185.713  1.90 a         6f4290de
 187.617  1.13 a         27650769
 188.743  0.75 a         coffee
 189.498  1.16 a         fae13ae5
 190.656  1.25 cast      palm
 191.901  1.10 a         98fd564a
 193.004  1.15 camelfill 
 194.154  1.47 cast      frog
 195.620  1.25 camelfill 
 196.870  0.98 cast      shadow
 197.846  2.23 camelfill 
 200.075  0.49 cast      oracle
 200.562  1.74 cast      frog
 202.304  1.72 cast      burner
 204.022  0.75 camelfill 
 204.777  1.71 cast      desk
 206.483  1.24 cast      chair
 207.726  1.49 a         b4153531
 209.212  1.09 needle2   wide
 210.303  0.95 cast      oracle
 211.255  0.87 needle2   head
 212.126  0.85 point     
 212.973  0.87 needle2   eye
 213.844  0.89 needle2   wide2
```

## Repair (after the independent critic pass, `WATCH.json`)
The critic lost interest at 48 s and listed 11 must-fixes, 6 content flags and 7 dead spots. Everything below was changed at the root in `final.py` / `engine.py`, the whole film was re-rendered, the strip was rebuilt, and the changed passages were re-watched as full frames.

**Must-fixes**
1. **Ending (209.2–214.738).** The cream column is replaced by `r_needle2` / `r_point`: a steel needle seen from below (shaded shaft, specular stripe, ember sky reflected in the steel, a bevelled stadium eye, the groove below it) with a red thread passing through the eye. The cast.py camel, its body filled with the parade and the money, has its head and neck through the eye, with the forelegs following. The eye stretches on 8 measured onsets (209.21, 209.68, 210.30, 211.26, 212.13, 212.97, 213.59, 214.10), and the camel advances and grows each time. There are 6 shots of 0.85–1.1 s: wide → the Oracle's gold lenses glinting → camel head out of the eye → the needle point dropping toward the bank-run crowd → the crowd inside the camel framed by the eye → widest. The film hard-cuts on the last sample.
2. **48–62 lull.** The eclipse disc, ceiling inset and static camel+needle are gone. 52.0–62.1 is now 12 full-bleed onset cuts (1.0 s shrinking to 0.7 s) that build to the vault-hatch silhouette at 61.4.
3. **Reveal at 62.3.** The reveal is sinister from frame one: low angle with a keystone (`menace()`), a dutch tilt, hard underlight on black, 3/4 view, the brow up, and gold opaque lenses. The kind mask flickers in for exactly 6 frames at the 62.80 onset, and the ticker-lens slip now lands at 63.6 instead of 66.5. All later Oracle busts (121, 155, 185) get the same staging. The 185 s frontal repeat is now low, 3/4 and underlit, and the white-flare lens close-up at 200 s is kept.
4. **Stray white rectangles.** These were the tithe holes, and they are removed. A tithe is now a round coin punched out of the picture: a dark hole that closes in 6 frames, then the coin flies on an arc with a gold dotted trail, spinning edge-on, into its scrap on the ledger camel. The newest scrap flashes cream as it lands.
5. **Ledger camel.** Rebuilt with the cast.py camel silhouette as an assembly of about 50 torn scraps (ruled ledger paper with a red margin and ink sums, and brand labels: See's, Coca-Cola, DQ, Duracell, Heinz 57, BNSF, GEICO, NetJets, Borsheims, Benjamin Moore). The scraps have deckled edges, white fibre rims and shadows, and are glued bottom-up. The unfilled part shows as a pencil outline on tracing paper.
6. **Holds.** No shot is over 2.5 s; the longest is 2.37 s (the midpoint shadow wall). The titles are now four hard cuts (EVERYBODY / RELAX. / THIS A CAMEL. / closer). RELAX. / THIS CAPITAL. are split. The widow scene keeps its stillness but adds a slow push-in across both shots and four-point coin glints on the strong onsets. The brand parade is broken by full-bleed chocolate packing, the streamliner and the candy line.
7. **Recycling.** The Act V–VII rewinds of the opener's Rex shots are replaced, and each recurrence now shows something worse. The parade becomes the crowd at the exchange and the bank (Wall St crowd, exchange columns, FIRST NATIONAL BANK hall, CLOSED on the door). The Berlin ballroom, roulette and top hats replace the arch, cart and teal float. The breakfast bag returns crushed, underlit and surrounded by empties. The vault door is replaced by vault bolts and a steel hatch. Act VII camels are filled alternately with the parade and with coins, bills and ingots, and the needle ground is the bank-run crowd. Rex footage now appears only in Act I–II, in the brand-parade grounds (red duotone) and inside the camels.
8. **Rex frame-by-frame check.** All 602 decoded frames of the 7 Rex windows were viewed (`out/audit/rex-*.jpg`), with 2x crops of the floats, riders and street decorations. No blackface or minstrel imagery was found. The hanging jester street-decorations in the top third of rex_red and rex_crowd have unreadable faces, so they are cropped at decode (`REX_CROP`) and never reach a frame, fill or matte.
9. **Money-shot scale.** The castle, yacht, mansion, limousine, staircase and banquet are full-bleed with a 0.2–0.24 push-in. Castle, bank-run crowd, yacht, clerks' pool, mansion and limousine are cut against each other (111–117).
10. **Period sources.** 43c87583 (1989 counting room) is replaced by e8288b13 (1948 banker counting bills). ed6c2a94 (1997 pennies) is replaced by 623e9711 (San Francisco mint silver-coin mountain). d480d9ba (2001 coin sacks) is replaced by 50c3bced (1926 safe factory). The static clock card ac2008e0 is replaced by 7a6ff37f (1941 coins/gems spilling). Sepia-tinted colour sources (054c001e, 4c951b23, 683d17db, 10c52146) are forced into the red duotone, so there is no sepia wash anywhere.
11. **Delivery.** Encoded with x264 crf 23, preset slow: 113 MB, 1280x720, 24 fps, 214.75 s. crf 21 made a 157 MB file, over the cap, so crf 23 was used. The audio is the master's Opus stream, stream-copied: the packet MD5 of `out/final.mp4` audio equals the packet MD5 of `.masters/02.ogg` (500778a3c6418eab56b5f6397b4ba9f0), so the audio is bit-identical, not re-encoded. Opus-in-MP4 plays in browsers, VLC and ffmpeg. QuickTime does not support it; a QuickTime deliverable would need an AAC sidecar, which would no longer be the unaltered master.

**Content flags.** (a) The Rex check is item 8. (b) The white rectangles are item 4. (c) The block-mosaic ledger camel is item 5. (d) The portrait-style frontal Oracle is item 3: every bust is now low-angle, keystoned, tilted and underlit with opaque lenses, and the only frontal, level frame is the 6-frame mask flicker. (e) The camcorder sources are item 10. (f) Delivery is item 11.

**New sources, checked.** Every new library source was viewed at 4 fps across its whole window (`out/audit/new-*.jpg`, `fae-0.jpg`), and none contains a caricature. Dropped while checking: f97b3f66, a 1989 street with modern cars, replaced by fae13ae5, a 1950 steel hatch. c7589243 is limited to its first second, before the dissolve into costumed guards.

**Still weak.**
- Most archive is 320x240, upscaled under paper texture and grain.
- Red duotone still dominates the middle acts.
- The needle eye's bevel is subtle at the wide framing.
- In the head close-up the right half of the frame is open sky.
- Rights for non-Prelinger library clips are unverified.
- No second independent critic pass has been run on the repaired cut.
