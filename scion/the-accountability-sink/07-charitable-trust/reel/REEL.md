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
