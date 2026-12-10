# 05 · The Unaccountability Machine: FINAL

* **Output.** `out/final.mp4`: 1280×720, 24 fps, H.264 (crf 20), 71.471 s, the whole song from 0 s to the end. About 60 MB.
* **Audio.** The master `.masters/05.ogg` is muxed unaltered from 0 s (AAC 192k). The picture follows it to the end.
* **Rebuild.** Run `python3 final.py`. It takes about 4 min on 4 cores and also writes `out/cuts.json` and the strips. `python3 final.py --frames 33.2 57.5` writes debug stills to `out/dbg/`.
  * Heavy caches (archive clips, decoded segments, the 4800×2700 machine plate) live in `/dev/shm/acc05`, because the shared disk is full. Set `ACC05_CACHE` to move them. They rebuild themselves.
* **Code.**
  * `final.py`: the cut list, state, grading, the Oracle staging and the render.
  * `machine.py`: the drawn machine.
  * `sources.py`: archive fetch and decode.
  * The cast is imported live from `cast/cast.py`. The lens geometry is read from the cast parts, so concurrent cast revisions carry through.
* **Strips.** `final-strip.jpg` (0–39 s) and `final-strip-2.jpg` (40–71 s), 1 fps.

## Medium and palette (brief table, REBUILD)

The machine is a wall-sized, visibly running cybernetic sink-machine drawn in code, shot through a moving camera.

* **Intake.** A switchboard porthole (archival operators) and a jack field.
* **Feed.** A conveyor of small worker figures and a glass pneumatic tube of complaint slips.
* **Hopper and relay bank.** The relays are 40 relays whose armatures and lamps flip on measured onsets.
* **Homeostat.** Four Ashby gauges: needles in water troughs, a real simulation (`_homeostat`). Every lyric line is a disturbance, and the needles return to centre.
* **Other parts.**
  * Valves.
  * A water clock that fills with song time.
  * A sink basin with a log-spiral drain vortex over a riveted septic tank.
  * A spout that pays brass coins into the money porthole.
  * The frog's pot as the boiler, with the burner knob.
* **Palette.**
  * Machine: institutional green and steel.
  * Water: cyan.
  * Archive: graded to green duotone, or cyan for water.
  * Brass is reserved for money (and the flame), so profit is the only warm thing in the film.
  * No sepia wash.

## Acts

| act | time | what turns |
|---|---|---|
| I · THE STRUCTURE | 0.00–18.08 | Near-silent spoken intro. The machine wakes part by part in close-up: a drip into the empty water clock with the lamp coming on at 0.73, relays clicking, the switchboard in the porthole, an operator at the jack wall. At 7.43 ("the unaccountability machine") comes the **first wide reveal of the whole machine**. Then slips ride the tube, the gauges, and the hands in the wiring. "He calls it a sink…" tilts down to the vortex basin, then into the funnel throat. |
| II · THE MACHINE RUNS | 18.08–40.37 | **The beat drops** and the machine runs. Workers march up the conveyor and fall into the hopper, intercut with archive: shift crowd, time clock, rows at long tables. The relays and the coins come out. In the dense accent run (29.66–33.95) money cuts hard against the machine. At **32.52 ("Warren Buffett—") his huge shadow slides across the machine wall** (glasses arms and wisps read). At 34.67 ("poster child") the hand sets the cherry-cola can on the gauge cabinet. At **35.38 the hand turns the burner up a notch** and the frog warms, smiling. Stand-ins: the silhouette at the tall window, the man in the fedora at the wheel, from behind. |
| III · WHERE IS RESPONSIBILITY? | 40.37–63.51 | The POV turns: the question is fed in. Fingers keying an adding machine, a call on the switchboard, then **a typed card (the lyric of record, diegetic) "BUT WE HAVE TO KNOW: / WHERE IS RESPONSIBILITY?"** slides into the machine's slot. The gauges are kicked and return to centre. **The room floods** line by line, the waterline rising over the picture. The cutting goes to about 0.5 s: money moving (conveyor of banknotes, pennies, counting machine, brokerage board, vault hatch), people involved (hangar exodus, the figure conveyor, TV-plant hall, typing pool, the hopper), profit extracted (molten silver, pennies). At "Where does it go?" the camera goes **straight down into the vortex**: slips, figures and coins spiral into the drain, then the penstock bore and the outflow pipe. "I know you're a busy man": **the Oracle, huge, from below, underlit cyan by the sink water, lenses opaque with mirrored ticker and the machine running in them**. The can sips; the lenses flare white on the 59.13 accent. "a lot of investments": a 0.35 s brands run. "we really need to know": the hand turns the burner **to the stop** and the pan bursts into flame. |
| IV · WHO IS RESPONSIBLE | 63.51–71.47 | The frog, boiled red, still smiling. At 64.70 ("Who is responsible…") the camera pulls back from the whole machine and **the machine turns out to be running inside his lenses**: he grins in the dark. On each measured "machine…" echo (66.28, 66.99, 67.83, 68.23, 69.47) the lenses flare white while we push into one lens. The light drains, then hard black at 69.85 (the last audible sound) to the master's end. |

* **Turns.** The acts turn at 18.08, 40.37 and 63.51/64.70, changing scale (parts → whole), POV (the question fed in, the flood, the drain) and showing the reveal (the machine is in his glasses).
* **Intensity.** The second half carries the money montage, the flood, the drain, his face and the boiling. Its average shot is 0.80 s (37 shots), against 1.39 s (29 shots) in the first half.
* **Holds.** The longest hold is 2.32 s (9.07–11.39, the near-silent intro tracking along the tube). The tail black is 1.62 s of silence after the last sound.

## Motifs and cast

* **The machine and switchboard archive (the rebuild).** Present throughout.
* **Frog** (cast `frog`, cutout, heat driven by the burner): 8.5, 26.6, 36.3, 63.5, and in every wide shot. Archive frog arc: the pan bursting into flame (35524093).
* **Sink and water.**
  * The drawn basin, vortex, septic tank, water clock, glass pipes and the flood.
  * Archive: funnel throat (aebd6237), penstock (f9d2bac5) and outflow pipe (7346d01a).
* **Workers.**
  * Drawn figures on the conveyor.
  * Archive: operators (693dc5be, 18687afb, 2a3b3410, 2ef1396a), shift gate (d2ed8576), time clock (5a8ed43b), long tables (88b6baf2), hangar exodus (c2a64396), TV plant (2293f718) and typing pool (d1a53bd9).
* **Corporate and training stock.** Speeding Speech, Operator Toll Dialing, Long Distance, The Electrician, Banks and Credits, Story of Television and Telephone and Telegraph.
* **Brands** (60.02–62.52):
  * Dairy Queen ad (b60d2e57)
  * Coca-Cola sign (8fc42ff9)
  * burger (96beebf8): McDonald's category
  * streamliner (f942c683): BNSF / rail
  * battery parade (edfe5b00): Duracell category
  * chocolates (ef293afc): See's category
  * freight aerial (c511aae4): BNSF
  * The cast cherry-cola can.
* **The Oracle's presence (never his face).** The sinister caricature carries the menace:
  * an opaque glinting ticker in the lenses, the smile, underlight, a low-angle keystone and huge scale;
  * the back silhouette as a wall shadow;
  * the long-fingered hand on the burner and with the can;
  * stand-ins from behind (b4153531 window, 54555588 driver, db558592 suit into the vault).
* **Text.** The only text is the typed lyric card. The ticker text inside the lenses is the cast's obvious invention, mirrored.

## Money shots (10)

| id | shot |
|---|---|
| 6f4290de | bin of silver dollars |
| 5b5fe38d | hand into gold coins |
| db558592 | vault door, suit from behind |
| 8d13b8fc | coin cascade in the money porthole |
| f221f77a | banknote bricks on the Fed conveyor |
| 4ac66a9f | counting machine |
| 9af58e95 | 1949 brokerage board room |
| 4c951b23 | HD vault hatch |
| 91eea98b | molten silver |
| ed6c2a94 | pennies flood the bin (full frame and in the porthole) |

## Cut list

Every cut is snapped to the strongest librosa onset within ±0.15 s; the onset strength is given in brackets. The full list is in `out/cuts.json`.

0.00 drip into clock · 1.97 relays (0.70) · 3.60 porthole 693dc5be (0.48) · 5.25 2ef1396a (0.67) · 7.43 WIDE reveal (0.92) · 9.07 tube/slips (0.81) · 11.39 gauges (0.55) · 13.17 fb98eb71 (0.76) · 14.86 sink (0.72) · 16.88 aebd6237 (0.72) · **18.08 machine runs** · 19.68 d2ed8576 · 21.20 conveyor · 22.52 5a8ed43b · 23.79 hopper · 25.03 88b6baf2 (0.57) · 26.64 frog · 28.24 0ad9d726 · 29.66 money porthole (1.21) · 30.56 6f4290de (1.58) · 31.09 relays all-on (1.62) · 31.81 5b5fe38d · 32.52 SHADOW (1.68) · 33.95 db558592 (1.82) · 34.67 can · 35.38 burner up · 36.27 frog · 37.18 b4153531 · 38.80 54555588 · **40.37 0198608c** · 41.45 porthole 18687afb · 42.52 typed card (1.20) · 44.13 gauges kicked · 45.38 needle returns (0.86) · 46.28 f221f77a · 46.80 porthole ed6c2a94 · 47.69 4ac66a9f (0.86) · 48.07 9af58e95 · 48.77 4c951b23 · 49.31 c2a64396 · 49.85 conveyor · 50.39 2293f718 (0.87) · 50.92 d1a53bd9 · 51.46 hopper · 51.99 91eea98b · 52.51 wide flooded · 53.24 ed6c2a94 · 53.95 DRAIN · 55.37 f9d2bac5 · 56.10 7346d01a · 56.99 FACE · 58.60 sip · 59.13 glasses flare (1.19) · 60.02–62.16 brands, about 0.36 s each · 62.52 burner to stop (0.84) · 63.04 35524093 · **63.51 boiled frog** · 64.70 REVEAL · 66.28 lens (echo) · 67.83 lens end · 69.85 black.

## Sources and checks

* **Ledger.** `source-ledger.json` lists 36 archival clips: id, url, page, title, year, resolution, in/out (clip file and parent film) and where each is used. All are movingimagearchive.com candidates; rights are unverified.
* **Hard line.** Every archival frame used was viewed on contact sheets at 10/50/90 % of each window. No racist caricature was found.
  * *Man of Action* cartoon crowds were left out as a precaution.
  * 4937833a (a real politician's face at its head) was not used.
  * *De Joodsche invalide* clips were dropped when the library removed them. a7ad169b was replaced by 0198608c.
* **Faces.** No real face is used for the Oracle. Archival people are workers and actors.
* **Resolution.** Most sources are 320×240, cover-scaled to 720p under heavier grain plus a duotone grade. HD exists only for 4c951b23.

## Honest weak points

* 0–2 s is very dark on purpose (the lamp comes on at 0.73 s, −36 dB intro).
* The 320×240 archive is soft at 720p.
* The brands run is 0.36 s per shot and green-graded with only 25–30 % of the original colour kept, so the DQ and Coke logos read but the category stand-ins are fleeting.

## Repair (after the critic's watch, WATCH.json)

Re-rendered `out/final.mp4` (1280x720, 24 fps, H.264 crf 20, 71.471 s, master muxed from 0 s, about 61 MB). Strips rebuilt. `source-ledger.json` is now generated by `python3 final.py --ledger` from the cut list (42 clips, with a `clearance` field for the trademarks on screen). The longest hold is 2.32 s, in the near-silent intro.

**Acts (as they now run)**
* **I · THE STRUCTURE 0.00–18.08.**
  * The water clock is lit from frame 1: the lamp is at 0.42 before it switches on at 0.33. A bright drip falls and rings the surface in the centre of the frame (`drip_fx`).
  * The 3–7 s holds are split: porthole operator 1.25 s, operator from behind 1.1 s with a push, the slip tube 0.74 s, a gauge close-up 0.73 s, then the wide reveal at 7.43.
* **II · THE MACHINE RUNS 18.08–40.37.**
  * The drop is now cut every 0.35–0.72 s on measured onsets (21 cuts in 11.6 s), and the relays flash on the drop.
  * Brass arrives at 20.21 (the coin-spout porthole) and again at 23.08 (hands fanning bills).
  * The frog is one 0.54 s beat at 26.10.
  * The money run at 29.66–32.52 is 7 straight cuts of wealth: the coin porthole, gold coins tumbling (f22b6dc8), the silver-dollar bin, the gold-ingot chest (c7589243), the armoured truck (c40401a6), the hand in the gold heap, and the mansion banquet table (8ffeee5d).
  * At 32.52 his shadow is thrown into a lamp pool on the relay wall. It is the front 3/4 sinister rig from below: raised brow, wisps, glasses with the lenses left as lit holes, and the long-fingered hand raising the can (`shadow_him`).
  * The stand-ins:
    * 37.18: his back-view silhouette at the World's Fair window, 1.02 s (`window_him`). It fills a third of the frame, with the glasses arms and lens ends, rim-lit wisps and the can.
    * 38.20: the driver from behind, cropped, 1.1 s.
    * 39.30: his hand strokes the frog's pot lid, 1.07 s (`stroke_lid`).
* **III · WHERE IS RESPONSIBILITY? 40.37–63.51.**
  * 56.99 and 57.70: two cuts of the sinister Oracle (`oracle_sinister`). The camera is low and the head is 3/4, turning the other way on the second cut. One brow is up and he leans in. A hard cyan underlight leaves the brow and forehead near black. A cold kicker outlines the skull, tufts and wisps. The lenses are opaque, with the machine running in them. Keystone from below.
  * 59.13: the glasses blow out on the accent: 3 frames of pure white, bloom and a streak.
  * 63.04: the pan burst now starts on the full flare-up (tin 1.25) with highlight bloom and a push.
* **IV · WHO IS RESPONSIBLE 63.51–71.47.**
  * 64.70: wide on the burning machine with both left portholes running archive, then the pull-back out of his lens.
  * Then 4 hard cuts on the measured 'machine...' echoes (66.28, 66.99, 67.83, 68.23). Each is a different angle, with a full lens blow-out on each echo and on 69.47.
  * Hard black at 69.85.

**Root fixes**
* The 'stray arc' under the chin was the cast's `dchin` stroke, which sits below the jaw across the collar. It is dropped in `sinister_parts`.
* Debug-only bug, not in the film: the debug driver had closed stdin, so ffmpeg decodes inside it returned black. The affected cache segments were purged.

**New archive** (all from library.json, with their caricature checks carried in the ledger): f22b6dc8, c7589243, c40401a6, 8ffeee5d, 78d2eed8, 43c87583. b4153531 is now used as the window plate behind his silhouette. 54555588 is cropped.

**Money shots now (16):**
* Act II: 8d13b8fc spout porthole (×2), 78d2eed8, f22b6dc8, 6f4290de, c7589243, c40401a6, 5b5fe38d, 8ffeee5d, db558592.
* Act III: f221f77a, ed6c2a94 (porthole and full frame), 4ac66a9f, 9af58e95, 4c951b23, 91eea98b.

**Content.** I checked every new frame in the strips and debug sheets: workers, clerks, mint and Fed footage, a 1990s armoured truck, a mansion table. No caricature. The c7589243 window ends before its dissolve into costumed soldiers. The Dairy Queen and Coca-Cola logos are flagged for clearance in the ledger.

**Still weak**
* The frog is still the cast's cute design. It stays under 1 s in act II, and the menace is carried by the burner and the hand.
* The Oracle's raised brow is mostly lost in the underlight black. Only the rim light suggests it.
* The act IV wide-on-the-machine phase is short (about 0.55 s) before the pull out of the lens.
* Most archive is still 320x240 upscaled.
* Coda frames render slowly (about 4 min for the last 2 s) because of the full-res lens machine and blooms.
