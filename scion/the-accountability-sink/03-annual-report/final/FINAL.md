# 03 · The Oracle's Annual Report: FINAL

* **File:** `out/final.mp4`. 1280x720, 24 fps, H.264 crf 21 (preset slow), AAC 192k, **34.412 s**, 46 MB, 826 frames. It covers the whole song, 0 to the master's last sample, and ends on a hard cut mid-tear, as the master does.
* **Audio:** `.masters/03.ogg`, unaltered and muxed directly (sha256 2c0d6556…). Cross-correlation against the master gives a lag of 0 samples, and the AAC residual is 2 %.
* **Code:** `final.py`, re-runnable with `python3 -I final.py` (about 2.3 min on 4 processes). The frames are piped straight to ffmpeg, so no raw chunks are written. `--frames a,b,c --probe-dir DIR` writes stills, and `--strip` writes the strip.
* **Strip:** `final-strip.jpg`, 1 fps, 34 tiles, 0.36 MB.
* **Edit list:** `out/edl.json`.
* **Sources:** `source-ledger.json` (26 archival items).
* **Onsets:** `out/onsets.json`. These are the reel's librosa measurement of the master (full mix and HPSS percussive), copied over. Every cut time is asserted by `on()` to lie within 15 ms of a measured onset or beat. The four slams sit on the measured percussive attacks (11.584, 19.230, 26.408, 33.041). An assertion in the code fails the build if any shot holds longer than 2.5 s; the longest is 1.49 s.

## Medium and palette (FINAL-BRIEF table, film 03)

Foundry hands and the tenant hand, in **night blue against sodium amber**. There is no sepia wash.

* **Night blue** is the sleeper's side: "you", money, and the Oracle.
  * Money shots get a **night-gilt** grade: moon-blue shadows with gold highlights. It is the gold spot of "masterpiece" turned into a grade.
* **Sodium amber** is the workers' side: *Master Hands* and the shift gates.
* The drawn cast (`cast/cast.py`, imported, never copied) is cut paper relit for this film. Night blue falls from above and a hard sodium **underlight** comes from below.
* Grain is raised on 320x240 sources so their upscale stays hidden.

## Acts (a turn at every slam; the second half cuts faster and hits harder)

| act | time | turn device | what happens |
|---|---|---|---|
| I. YOU MADE MONEY IN YOUR SLEEP | 0.000–4.226 | **medium:** photographed night | The sleeper's ringed hand in moonlight. A vault door swings as a suited man walks in, back to us (the first stand-in). The gold spot strikes the hand on "masterpiece". A hand plunges into gold coins. The first glimpse of him is two opaque lenses full of mirrored numbers, glinting. |
| II. THE NIGHT SHIFT | 4.226–11.584 | **palette flip:** the sodium lamp strikes on the section boundary | Molten iron. The shift pours through the gate. A spring coils. The Tenant Hand: the workers' footage plays *inside* the sleeper's outline (T1, T2). The frog's pot sits on a gas ring with nobody there. **His hand turns the burner up a notch** on the onset and the flames leap. The outline frays. |
| III. LOSING SLEEP | 11.584–19.230 | **the outline tears** (SLAM 1); the edit becomes a crosscut | Money is cut hard against work, alternating: Mint pour / shift exodus / silver dollars / slap / $100 sheets. Then the drawn frog, warm and still smiling. The time card clocks OUT on an onset. A safe wheel spins. He is seen from behind at his window, can raised, watching the sodium city. |
| IV. WHICH ONE OF YOU | 19.230–26.408 | **reveal and scale:** he is shown full | Grinder sparks (SLAM 2), then the **REVEAL**: the Oracle huge, keystoned from below, underlit, the grin holding and the eyes gone behind numbers. The lenses flare on the onsets. A "which one of you" A/B speeds up: press / trading floor / workers' faces / counting room / lenses ECU / molten iron. The brands (Dairy Queen cone, DRINK Coca-Cola) cut to the pan bursting into flame, then the underlit grin, then sparks pushing inside you. |
| V. REST IN PEACE | 26.408–34.412 | **scale ladder of water** (sink, then funnel, penstock, flood) | The card is stamped REST IN PEACE (SLAM 3). Hands at a basin. The drawn sink from above, where coins, a frog and a little house circle and go down. The funnel swirl. The Boulder Dam penstock. **His shadow grows over the workers at the gate,** with two lens glints the only highlights. The frog, boiled red and still smiling. The flood. Liners inside your outline. The $100 note in giant close-up. The lenses flare white. The seams give, the outline tears (SLAM 4), and the film hard-cuts mid-tear. |

**Intensity.** There are 21 shots in the first 17.2 s and 28 in the second (in Acts IV–V most shots run 0.16–0.65 s). Every strong percussive onset after SLAM 2 also kicks the camera with a 4.5 % zoom punch.

## Motifs and cast used
* **The Oracle's presence, never his face:**
  * the drawn caricature, `oracle(expr='oracle', glare=1)`, which is opaque lenses with mirrored scrolling numbers that flare on onsets, a smile under hard underlight, and a keystoned low angle (O1, O3, O4, O5, O7);
  * from behind at the window with the can (`oracle_desk`, O2);
  * as a growing shadow over the workers (`oracle_back` silhouette, O6);
  * **his hand turning the burner up** (`oracle_hand_can` with the can removed, gripping a drawn stove knob, H1);
  * the archival suited man walking into the vault, back to camera (M1).
* **The frog:** the archival empty pot heating (K1), then the drawn frog at heat 0.35→0.5 (K2) and 0.85→1.0 (K4) that never stops smiling, and the archival pan bursting into flame (K3). There is also a tiny frog circling the drain (S2).
* **Sink and water:** basin, drawn sink swirl, funnel, penstock, flood (S1–S5).
* **Workers:** *Master Hands* (pour, spring, sand, press, lathe, slap, liners), the Lockheed gate crowd, and the hangar shift exodus. There is also the time card.
* **Corporate and commerce stock:** *Using the Bank*, *Inside the Fed* era bank films, *Open and Operating* (the trading floor), *Where the Bankers Bank*, *The Money Story*.
* **Brands:** a Dairy Queen drive-in intermission ad, a DRINK Coca-Cola sign, and the drawn cherry-cola hand (as cast).
* **Text:** only the diegetic time card (03:14:00 / 03:14:11) and the REST IN PEACE rubber stamp, which is the lyric of record. The lenses show the cast's invented mirrored ticker; it is obvious invention, not a document.

## Money shots (9)
1. `db558592` *Using the Bank* (1947): the vault door, with the man walking in from behind.
2. `5b5fe38d` *The Money Story*: a hand plunges into gold coins.
3. `91eea98b` *Golden Gate City*: molten silver at the San Francisco Mint.
4. `6f4290de` *Golden Gate City*: a bin of silver dollars.
5. `e5836bb8` *The Money Story*: uncut sheets of $100 bills, and (M9) the giant $100 close-up.
6. `1dccd3c3` *Dordrecht* (1926, HD): a hand spins a safe-door wheel.
7. `f036a407` *Open and Operating*: the trading floor (and the American Stock Exchange sign).
8. `43c87583` *Where the Bankers Bank*: a counting room heaped with cash bricks.
9. `b60d2e57` / `8fc42ff9`: the brand ads (Dairy Queen, Coca-Cola).

## What was fixed from the reel
* The 5.4 s voice-free hold (27.6–33.0 s) broke the 2.5 s rule. It is now 11 shots: the water ladder, the shadow, the boiled frog and the final tenant fray.
* The reel had only two worlds. The album motifs now enter, each as a turn: money (I, III), the burner hand and frog (II), the Oracle reveal (IV), and the water and shadow (V).
* The muddy rod shot (6.2 s) is replaced by the spring coil. The opening fade is 0.30 s.

## Watched
* I looked at the 1 fps strip (`final-strip.jpg`), mid-frames of all 49 shots, and full frames around each act turn (4.2, 11.6, 19.2–20.6, 26.4, 29.3, 33.0–34.4 s).
* Iterations:
  * the gilt grade was lowered so the coins read as gold, not blue mud;
  * the lens glare was reduced so the ticker reads, with the bloom only on flares;
  * the Oracle was relit (top light 0.26, underlight 1.25) and the reveal reframed huge;
  * the burner was rebuilt: a dark pot, the knob turning toward the red marks, flame tongues that leap, and the sleeve kept still;
  * the conveyor, crowd and coin-cascade shots were swapped for sharper picks.
* **Racist caricature check:** none in any frame used. *De Joodsche invalide* clips were deliberately avoided, per the library's caution.

## Still weak (honest)
* Most archival sources are 320x240 (the movingimagearchive copies), because archive.org was blocked. The 640x480 masters are listed under `sharper_source_pending` in the ledger.
* The drawn hand slides a little off the knob as it turns. At 0.49 s this barely reads.
* There is no independent real-time critic viewing yet, and rights are unchecked for every clip.
* The disk was full (about 100 MB free), so the heavy intermediates were not cached on disk. Decoding is in memory. The reel's plate and card caches are read, never written.

## Cut list
| t in (s) | frame | dur | kind | source | shot |
|---|---|---|---|---|---|
| 0.000 | 0 | 0.97 | night | drawn | N1 you, at rest (the photographed hand) |
| 0.975 | 23 | 1.38 | lib | db558592 | M1 the vault door; a man in a suit walks in, back to us (Oracle stand-in) |
| 2.357 | 57 | 0.90 | night | drawn | N2 "masterpiece": the gold spot strikes the hand |
| 3.262 | 78 | 0.70 | lib | 5b5fe38d | M2 a hand plunges into a heap of new coins |
| 3.959 | 95 | 0.27 | oracle | drawn | O1 the lenses, opaque, numbers; a glint (first sight of him) |
| 4.226 | 101 | 1.49 | foot | cast | F1 the sodium lamp strikes: molten iron into the mould |
| 5.712 | 137 | 0.94 | lib | d2ed8576 | W1 the night shift pours through the factory gate |
| 6.653 | 160 | 0.96 | foot | spring | F2 a spring coils, red hot |
| 7.616 | 183 | 1.43 | tenant | sand | T1 your hand, rented: sand moulds inside your outline |
| 9.044 | 217 | 0.95 | lib | 704b05e2 | K1 a pot on the gas ring, nobody there (the frog's pot heats) |
| 9.996 | 240 | 0.95 | tenant | press | T2 closer: punch-press hands inside your outline |
| 10.948 | 263 | 0.49 | burner | drawn | H1 his hand turns the burner up a notch (on the onset) |
| 11.436 | 274 | 0.15 | tenant | lathe | T3 ECU, the outline frays |
| 11.584 | 278 | 0.78 | foot | lathe | SLAM 1: lathe contact; the outline tears |
| 12.365 | 297 | 0.95 | lib | 91eea98b | M3 molten silver poured at the Mint (the same gesture, but it is money) |
| 13.317 | 320 | 0.80 | lib | c2a64396 | W2 the shift streams out of the hangar |
| 14.118 | 339 | 0.64 | lib | 6f4290de | M4 a bin brimming with silver dollars |
| 14.756 | 354 | 0.66 | foot | slap | F3 a hand slaps sand into the mould |
| 15.418 | 370 | 0.77 | lib | e5836bb8 | M5 uncut sheets of $100 bills |
| 16.184 | 388 | 0.49 | frog | drawn | K2 the frog in the pot: warm now, still smiling |
| 16.672 | 400 | 1.11 | card | drawn | C1 the time card: OUT stamped on the onset |
| 17.786 | 427 | 0.81 | lib | 1dccd3c3 | M6 a hand spins the wheel of a steel safe door |
| 18.599 | 446 | 0.63 | desk | drawn | O2 from behind: he watches the sodium city from his window, can raised |
| 19.230 | 462 | 0.65 | foot | spring | SLAM 2: sparks at the grinder |
| 19.876 | 477 | 1.09 | oracle | drawn | O3 REVEAL: the Oracle from below, underlit; the grin holds, the lenses are numbers |
| 20.968 | 503 | 0.46 | foot | press | W3 hands feeding the punch press |
| 21.432 | 514 | 0.49 | lib | f036a407 | M7 the trading floor from above |
| 21.920 | 526 | 0.46 | lib | c2a64396 | W4 the shift, closer: faces in overalls |
| 22.384 | 537 | 0.34 | lib | 43c87583 | M8 a counting room heaped with wrapped bricks of cash |
| 22.721 | 545 | 0.64 | oracle | drawn | O4 the glasses, ECU: flare on the onset |
| 23.359 | 561 | 0.48 | foot | cast | W5 molten iron, close |
| 23.835 | 572 | 0.46 | lib | b60d2e57 | B1 a Dairy Queen cone floats in a starfield (drive-in ad) |
| 24.300 | 583 | 0.48 | lib | 8fc42ff9 | B2 DRINK Coca-Cola sign |
| 24.776 | 595 | 0.48 | lib | 35524093 | K3 the pan bursts into flame |
| 25.252 | 606 | 0.16 | oracle | drawn | O5 the grin, closer, lit from below |
| 25.414 | 610 | 0.99 | tenant | spring | T4 the push: sparks inside you |
| 26.408 | 634 | 0.60 | card | drawn | SLAM 3: REST IN PEACE stamped |
| 27.005 | 648 | 0.37 | lib | 7b113361 | S1 hands under the tap; the basin drains |
| 27.376 | 657 | 0.58 | sink | drawn | S2 the sink from above: coins, a frog, a little house go down |
| 27.957 | 671 | 0.61 | lib | aebd6237 | S3 the funnel swirl |
| 28.572 | 686 | 0.45 | lib | f9d2bac5 | S4 inside the penstock at Boulder Dam: a man small in the bore |
| 29.025 | 697 | 0.96 | shadow | d2ed8576 | O6 his shadow falls over the gate at the shift change; two lens glints |
| 29.989 | 720 | 0.48 | frog | drawn | K4 the frog, boiled red, still smiling |
| 30.465 | 731 | 0.48 | lib | 713208f9 | S5 the flood: a town smashed by the water |
| 30.941 | 743 | 0.96 | tenant | liners | T5 liners inside your outline: they work, you rest |
| 31.904 | 766 | 0.49 | lib | e5836bb8 | M9 the $100 note, giant close-up |
| 32.392 | 777 | 0.31 | oracle | drawn | O7 the lenses flare white |
| 32.705 | 785 | 0.34 | tenant | slap | T6 ECU, the seams give |
| 33.041 | 793 | 1.38 | foot | slap | SLAM 4: sand slapped; the outline tears; hard cut |
