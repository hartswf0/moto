# 07 · The Charitable Trust · REEL

`out/reel.mp4`: 1280×720, 24 fps, 58.445 s. Code: `reel.py` (`python3 -I reel.py`; `--preview` renders every 6th frame to `out/preview/`). Contact strip: `reel-strip.jpg` (2 fps).

## Passage: master 23.104 s → 81.549 s (the last sample)
* **In point.** 23.104 s is a measured section boundary in `src/beatgrids.json["07"]`. It is about two bars before the loud 24.822–64.621 s section, so the reel opens on the loop as it settles.
* **Why this passage.** It is the track's only arc:
  * the piano loop builds;
  * "I saw my frame get refined, me" (cue 30.48 s) and "I fall in love in this side of me" (32.70 s);
  * a dense snare run at 48.9–54.1 s;
  * a breakdown in which the onsets thin out (55.4–60.0 s);
  * "I'm finna face it" (cue 60.0 s, the BIBLE's defining passage);
  * the filtered telephone tail fading out. Its last audible sound is at 78.623 s (`ending.last_audible_s`).
* **Out point.** The reel ends on the master's last sample. The track has no hard cut (`hard_cut: false`), so the picture goes to black at 78.623 s, together with the sound.
* **Not used.** The 0–23 s intro ("You cannot make a king. / You can only ask.") falls outside the 60 s budget if the ending is kept. It is the obvious alternative passage.

## Ideas fused (strongest picture, not cleverest diagram)
1. **ALL:067 *(nostalgia)*, the lead: burning prints.**
   * Every image is real archive footage that **keeps playing while it burns**.
   * A burn front starts from a hidden spiral (the hotplate). Ink burns first, because the arrival map mixes spiral distance, fBm noise and the darkness of the frame itself.
   * Ahead of the front the print toasts brown, the rim glows incandescent, and behind it the print chars. Where it burns through, you see what lies underneath.
   * There is heat shimmer at the front, firelight flicker, and a slow push and drift on every print.
   * From mutation look C I kept the core: the print burns while the music runs. I dropped the solver panel, the counters and the gilt-frame box.
2. **OUL:exercices-de-style: the same empty seat of power, again and again.**
   * The subjects are the carved empty chairs (*Something New From Something Old*, 1958), the flowered empty throne (*Tomorrow Always Comes*, 1941) and the crematorium's empty receiving room (*Het crematorium Westerveld*, 1925).
   * They return in different grades: silver, sepia, colour, negative and gold.
   * Each return is another attempt to "make a king" that burns away.
3. **IOW:S265, ash / "the eighth frame is the coil" (mutation look C).**
   * Under every print, seen only through its burn holes, is real 1936 footage of red-hot wire being wound into a coil (*Master Hands*). Its luminance is mapped to blackbody colour.
   * Embers spawn on the burning rims and rise.
   * At 60.024 s the last print, the crematorium intertitle "Kamer waarin de asch aan de familie wordt overgedragen" (a diegetic archival card meaning "room in which the ashes are handed to the family"), burns away. The coil then fills the frame: "the eighth frame holds no throne, only the hotplate's own coil" (BIBLE).
   * Through the quiet tail the camera pushes slowly into the coil, with heat shimmer and ash.
   * On each measured tail onset the burnt throne flashes back inside the glow as an afterimage. This is the (nostalgia) memory of the image that is gone.
   * The coil cools to black with the fade (76.0 → 78.623 s).

Real fire footage is cut between prints on the strongest hits: wildfire flame wall, a lava fountain and a *Master Hands* forge. These are the "matter" accents.

## Measured cut and accent times (from the master)
* **Onsets.** Measured with `librosa.onset.onset_detect` (22050 Hz, hop 512). Strength is normalised to the track maximum.
* **Cuts (print laid).**
  * 23.104 (section boundary)
  * 25.449 (.97)
  * 28.050 (.97)
  * 30.650 (.75, just after the cue at 30.48 "I saw my frame get refined"; that shot is *The Photographer*'s hands in a picture frame)
  * 33.274 (1.00)
  * 35.875 (.61)
  * 38.475 (.62)
  * 42.400 (.68, fire)
  * 43.700 (.70)
  * the snare run 48.924 (.91, lava) · 50.225 (.65) · 51.525 (.83, forge) · 52.825 (.43) · 54.149 (.80, the intertitle laid)
  * 60.024 (.29, cue "I'm finna face it" at 60.0: the coil alone)
  * 70.705 (.38, second coil take)
  * 78.623 (last audible: black)
* **Accents** (burn surge, ember burst, flicker): 26.749 (.60), 27.423 (.65), 32.647 (.64), 45.674 (.62), 57.702 (.29, the intertitle ignites after the slow toast through the breakdown), 66.548 (.43), 67.849 (.42).
* **Throne afterimages in the tail:** 66.548, 67.849, 70.705, 73.329 (.24), 75.952 (.23).

## Archive sources (candidate, rights unchecked)
All clips come from movingimagearchive.com (Cineosis Lab) at the r2 URLs listed in `reel.py` `SRC`.

| use | title | year | clip in-point used |
|---|---|---|---|
| carved empty chair (b/w) | Something New From Something Old (b1c278e3) | 1958 | 0.3 s, 1.5 s |
| empty armchair | Something New From Something Old (408b1444) | 1958 | 0.0 s, 3.0 s |
| flowered empty throne | Tomorrow Always Comes, Part II (0d780483) | 1941 | 0.0, 1.8, 2.5 s |
| hands holding a framed print | The Photographer (71771af2) | 1948 | 0.5 s |
| empty receiving room; intertitle | Het crematorium Westerveld (5b135863) | 1925 | 6.0 s; 0.0 s |
| flame wall | Watershed Wildfire (c9bdbe3b) | 1958 | 5.0 s |
| lava fountain | Lava Fountain 1 (ff6c70ce) | 1955 | 0.5 s |
| forge fire | Master Hands (3fcbe3f9) | 1936 | 0.3 s |
| red-hot wire wound into a coil | Master Hands, Part III (aab04bd9) | 1936 | 0–4.4 s, 5.5–9.7 s (slowed 0.38–0.53×) |

## Rule check
* **Image and motion.** Every frame is full-frame, with no UI, panels, counters or labels. The only text is the archival Dutch intertitle, which is a diegetic card.
* **Sound.** The song is unaltered; `harness.write_reel` muxes the master excerpt.
* **Likeness.** No likeness of Buffett and no fabricated document.
* **People.**
  * The throne clip has two child actors from a 1941 industrial/dramatised film beside the throne. They are not satirised, but they are visible and should be checked.
  * *The Photographer* shows hands only.
  * The forge clip shows a worker in silhouette.

## Honest weak points
* **The coil dominates.** The *Master Hands* coil is 320×240 source, upscaled. It reads as glowing and soft rather than sharp, and in the 18 s tail it is the only subject apart from five brief throne afterimages. That tail may feel long to some viewers, but the song is down to a telephone chop there.
* **The burn reads as overlay.** It is a stylised arrival-map burn, not physical paper. The print does not curl or lift, so at times it reads as a burn transition over footage rather than an object on a hotplate.
* **The throne is weak footage.** It is centred and its seat is washed out by the 1941 colour stock. The best "empty throne" picture is still the b/w carved chair.
* **"Refined" is partial.** The match of "I saw my frame get refined" to *The Photographer*'s frame shot lands, but the refinishing footage in *Something New From Something Old* (60bc215c, someone refinishing furniture) was not used.
* **Rights and verification.** Rights are unchecked for every clip. No independent critic has watched the reel.

## Iterations (watched as 2 fps strips)
1. **Preview v1.**
   * Prints burned almost completely within each 2.6 s shot, so the coil filled about half of every shot and the film read as one repeated image.
   * The wildfire in-point landed on a smoky landscape with no flame.
   * The crematorium room was murky.
   * The intertitle was side-cropped ("amer waarin…").
2. **Preview v2.**
   * Fixed the in-points, added a contain-fit for the black intertitle card, lifted the room with a "sepialift" grade and backlit the card with the coil while it toasts.
   * Added the throne afterimages to the tail.
   * Prints still burned out, because the arrival map was not uniform: p was not the burnt fraction.
   * There was a one-frame black dropout at 70.6 s, where the coil take ran into the clip's dark frame.
3. **v3, final.**
   * The arrival map is now rank-normalised, so p equals the burnt fraction. Each print is laid on its hit and is 35–62 % consumed by the next hit.
   * The coil take is shortened to 4.1 s, which removes the dropout.
   * Rendered in full.
   * The crf 23 encode was 49 MB because of the grain. It was re-encoded two-pass at 2.9 Mb/s (audio stream copied), giving **22.1 MB**.

## Repair (v4, after WATCH.json: watchable, loses the viewer at 42 s)
The reel was re-cut and re-rendered (`out/reel.mp4`, same passage 23.104 → 81.549 s, master unaltered and muxed by `harness.write_reel`). The strip is `reel-strip.jpg` (2 fps, 10×12). Sections above that describe v3 shots (the throne, *The Photographer*, the 18 s coil tail and the throne afterimages) are superseded by this section.

### Breaches and clearance flags
* **Child actors (rule 2).** *Tomorrow Always Comes* (0d780483) is removed from the reel entirely: from all four print slots and from the tail afterimages. Cropping was rejected because the two children stand inside the throne's silhouette in every frame. The critic also called the throne the weakest picture. Every remaining person is an adult shown as hands only, or with the face hidden: a welder with his mask down (*The Welding Operator*, 0.2–2.8 s), a forge worker in silhouette, and hands refinishing furniture. The identifiable man in the refinishing clip (5–10 s, 57 s) is not used.
* **HAGHE-FILM credit.** The intertitle is now decoded with a `card` fit that keeps the top 78 % of the frame, so the production credit (at about 93 % of the frame height) is no longer in picture. The card text itself is unchanged. It is a diegetic archival card.
* **Archive rights (rule 4).** I cannot establish positive public-domain clearance from here, so this is **not fixed. It is a release blocker.** `source-ledger.json` lists all 12 clips now in use (id, title, year, use, people visible). Every clip is marked `rights_status: "unchecked"`, and the file says release is blocked until each one has evidence. *The Photographer* was dropped, so there is one fewer source to clear.

### Root cause of "loses me at 42 s", and the fixes
The cause was structural, not cosmetic. **One under-layer, the coil, served every burn, and the coil was also the whole ending.** So each burn previewed the ending, the reveal was spent by 33 s, and the 18 s tail repeated a picture that had already appeared about ten times.
1. **Every burn reveals something different underneath.** The under-layer is now set per print: burning wastebasket paper (*Fire*, 1946), the forge, night lava, the flame wall, or **the next print** (the gilt frame burns into the receiving room, and the negative chair burns into the hand on wood). The coil never appears in a burn hole before the last print, so **the full coil reveal is saved for 67.849 s.**
2. **Prints keep burning through the breakdown.** At 54.149 s the refinishing hands (60bc215c, the critic's suggested clip) start a slow toast and ignite on 57.702. At 60.024 ("I'm finna face it") the crematorium card is laid, with the HAGHE credit cropped. It toasts, ignites on 62.926, and **burns to reveal the room it names**: the curtain parts on the empty chairs. That room burns away into the coil on 67.849.
3. **The coil alone now lasts about 8 s instead of 18.6 s, and it is broken up.** The tail runs: coil take A (67.849) → forge cut (70.705) → coil take B (71.773) → night lava (74.397) → coil take A, cooling (75.952 → black at 78.623). **Full-strength 4–5 frame flashes** of a different empty seat land on measured tail onsets: the carved chair at 69.172 (.28), the receiving room at 73.329 (.24) and the gold armchair at 75.952 (.23).
4. **The burn looks less like a sticker.**
   * Three front shapes are used: the hotplate spiral, burning in from an edge, and several ignition points.
   * Rim width and heat vary along the front through noise, so parts of the edge glow and parts are only charred.
   * There is a grey ash fringe at the hole.
   * The burning edge **lifts**: it is displaced away from the hole and catches light, and it casts a shadow into the hole.
   * A smoke field is injected at the rim and rises and curls.
5. **The coil is re-graded.**
   * A contrast curve gives a black ground and a white-hot core.
   * An unsharp mask is applied on the 320×240 upscale.
   * Grain goes up to 0.038 in the tail, and the heat shimmer is noise-modulated.
   * The coil now plays at 0.85–0.9×, not 0.38–0.53×, which removes the soft frame-blend smear.
   * The cooling starts at 76.6 s, so the coil stays incandescent, not red-brown, until the real fade.
   * The b/w forge, which used to come out as a grey-white blob, is now mapped to incandescence (`hotbw`).
6. **The washed-out throne is gone** (see the child-actor point above).

New measured onsets used, from the same `librosa` analysis: 62.926 (.27), 69.172 (.28), 71.773 (.21) and 74.397 (.22) as accents or cuts.

### Considered and not done: the 0–23 s "You cannot make a king" intro
I kept this passage. The intro is the obvious alternative, and the (nostalgia) idea of trying to make a king could carry it. But a reel from 0 s would have to stop inside the loud 24.8–64.6 s section, with no hard-cut ending. It would also lose "I'm finna face it" (60.0 s, the BIBLE's defining passage) and the telephone fade that the coil cools with. Adding the intro to this passage would make the reel 81.5 s long. The empty-seat prints now carry "make a king": a chair being welded, a frame being refined, a throne-like armchair. They do this without the spoken line. If the conductor prefers the intro, it is a separate cut.

### Remaining weak points
* **Rights.** All clips are unchecked. This blocks release.
* **The hall shot (50.2 s)** is mostly the bright garden seen through the door. The bier reads only briefly.
* **The coil is still 320×240 source.** Sharpening and grain hide the softness at 2 fps, but a close look still shows it.

### Watched (v4 strip, `reel-strip.jpg`, 2 fps)
The strip shows a different reveal under each burn:
* paper fire under the chair;
* the forge, now incandescent, under the sepia armchair;
* lava under the welder;
* the gilt frame burning into the receiving room;
* the flame wall under the room;
* the negative chair into the hand on wood.

Through the breakdown, prints keep burning: the refinishing hands burn onto the wastebasket fire, and the intertitle, with no HAGHE-FILM line, burns open onto the empty receiving room. The full coil reveal arrives only at 67.8 s. After it, the tail alternates coil, forge, coil (with the room flash at 73.3 s), lava, and the coil cooling.

Two things in the strip remain weak:
* The intertitle holds for about 2.9 s before it ignites. This is in the quiet breakdown and it is toasting, so it is an intended stillness.
* The hall shot at 50.2 s is mostly bright garden.

File: `out/reel.mp4`, 1280×720, 24 fps, 58.444 s, 22.5 MB.
