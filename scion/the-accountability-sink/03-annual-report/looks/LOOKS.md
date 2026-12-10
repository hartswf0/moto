# 03 · The Oracle's Annual Report: look test

Lead **OUL:un-homme-qui-dort** (second-person voice). Support **ALL:092** (Hands of Bresson) and **ALL:090** (The Clock). Regime: **Competition**. Apparatus: **second-person 35mm split diptych**.

The pilot (`../METHOD.md`, `../the-oracles-annual-report.mp4`, `../src/film.py`) is untouched. These looks import its drawn sleeper (`film.left_panel`), its ledgers (`tape_left`, `tape_right`) and its spring (`recoil`) unchanged. The new part is the workers' side: **in all four looks, the drawn gloves are replaced by real archive hands from *Master Hands*, cut only on the four measured hits.**

* **Rebuild:** `python3 -I src/looks.py`. It downloads the shots into `out/clips/`, decodes them into `out/cache/`, then writes `test-sheet.jpg`, `motion-test.mp4` (look B), `motion-test-A.mp4` (extra), `measurements.json`, `edl.json` and `sheet-cells.json`.
  * With a warm cache the run takes about 2 min on 1 process.
  * **Determinism (measured):** I deleted `edl.json` and reran. The edit search rebuilt a byte-identical EDL, and the sheet md5 matched (`fcd71a24…`).
* **Code:**
  * `src/shots.py` holds the shot ledger, the hands-only crops, the decoder and per-frame motion.
  * `src/edit.py` is the hit-registered edit search.
  * `src/looks.py` has the four looks, the sheet, the motion tests and the measurements.

## The three moments (same for every look)

| moment | t | lyric of record | timing source |
|---|---|---|---|
| M1 | 11.700 s | "Your workers made money losing sleep. (Ow!)" | hit 1 at 11.633 s (percussive-RMS peak, `../src/cues.json`), plus 2 frames |
| M2 **defining** | 30.000 s | voice-free hold after "Deserves to rest in peace." | the line ends at 27.62 s (cues.json); hit 4 is at 33.088 s |
| M3 **defining** | 33.150 s | "(Ow!)", the last hit; the hard cut is at 34.412 s | hit 4 at 33.088 s, plus 1.5 frames |

The defining passage is the pilot's: 26.28–34.41 s. Both motion tests run from **23.000 s to 34.375 s** (frame 552 to the last frame), muxed with the same excerpt of `.masters/03.ogg`, so they include hits 3 and 4.
* **Sync check (measured):** the percussive-RMS peaks in the muxed audio fall at 26.431 and 33.089 s. In the master they fall at 26.430 and 33.088 s.

## The workers' edit (shared by all looks): `edit.py` → `edl.json`

| film in–out (s) | cut on | shot | clip time (s) | archive time (s) | what the hands do |
|---|---|---|---|---|---|
| 4.208–11.625 | lamp strike (section boundary 4.226 s) | e2da5e75 | 15.30–22.72 | 371.55–378.97 | night foundry floor, no readable figure |
| 11.625–19.250 | **hit 1** | eadc1a8a | 38.13–45.75 | 1044.88–1052.50 | hand on a turret-lathe chuck |
| 19.250–26.417 | **hit 2** | 92378b16 | 12.19–19.36 | 999.27–1006.44 | gloved hand at the grinder, sparks |
| 26.417–33.083 | **hit 3** | d74bbb01 | 0.21–6.88 | 825.00–831.67 | hands seating cylinder liners |
| 33.083–34.375 | **hit 4** | 1702537b | 8.92–10.21 | 433.71–435.00 | a hand slapping sand into a mould |

**How the edit is made:**
* **Cuts.** There are exactly five cuts: the measured lamp strike, plus the four measured hits, each rounded to the nearest 24 fps frame (at most 8 ms early). This is measured: `cuts.all_cuts_on_measured_cues = true`.
* **Speed.** Every shot plays at its native 24 fps, with no speed change.
* **Contact registration.** For each hit, the search (`edit.build`) picks a shot and an in-point so that a **measured motion peak in the source** lands exactly on the hit frame. That peak is a local maximum over ±6 frames, at 3.9×, 1.8×, 1.8× and 7.5× the shot's median motion (measured). The search keeps each shot to one use.
* **The rest segment.** Hit 3 to hit 4 is scored jointly: a strong contact at the cut, then the stillest hands in the voice-free hold.
* **Crops.** Faces are excluded by the crop boxes and valid ranges. I checked by eye on contact sheets of every shot. *eadc1a8a* has faces in its first 26 s, which are never used.

## Swarm reading

**OUL:un-homme-qui-dort (lead).**
* **Theorem:** "Make a spectator feel personally addressed while an anonymous figure stays available to observation… one interval in which the voice's address and the image's point of view become perceptibly separate."
* **Hard proof:** 35 s. A person wakes, ignores a ringing telephone and takes an identical staircase twice. There are two second-person tracks with identical words, one ahead of the action and one delayed, and "a held shot with only room sound."
* **What I took:**
  1. **The voice-free hold.** "Keep a voice-free passage long enough for the spectator to notice the body or place on its own." Here that is 27.62–33.09 s, after "rest in peace". It is M2, and every look is built to make something happen to the body there.
  2. **The address/observation split.** "You" (the sleeper) is a drawn, anonymous figure. The workers are observed from outside, never from their point of view.
* **What I refused:**
  * The two voice takes. The song may not be altered, so there is only one voice.
  * The telephone and the staircase. They belong to Perec's sleeper, not this song's.
  * The waking. Here the addressee never wakes, and that is the accusation.

**ALL:092, Hands of Bresson (support).**
* **Theorem:** "Use a small set of hand actions to make a precise claim… then include a case that resists the claim."
* **Hard proof:** three excerpts in which a hand offers, holds or withdraws an object. The consequential interval is repeated, "the third excerpt should resist the emerging account."
* **What it changed, concretely:**
  1. **Gesture phases as working objects.** "Contact" is measured as a motion peak and placed on the cut. "Hold" is measured as the stillest available stretch and placed in the rest.
  2. **Hands only.** The crops exclude faces.
  3. **The resisting case is real.** The pilot (and the BIBLE's note on it) gave the workers' gloves the sleeper's pose after "rest in peace". The archive refuses this:
     * Across the five hand shots, even the stillest decile moves 1.27–10.73 grey levels per frame.
     * In the chosen rest segment the workers' hands move **8.6** per frame, against the sleeper's **0.041**: 211× more (measured).
     * No worker in this corpus rests. I kept that result and did not fake a rest by freezing a frame.
* **What I refused:**
  * Bresson excerpts. None are authorised here.
  * Essay narration.
  * Any claim about the workers' interior states.

**ALL:090, The Clock (support).**
* **Theorem:** "Make the spectator's present time become a formal obligation that continually interrupts and reconnects fictional situations."
* **Hard proof:** a 2½-minute minute-boundary proof (15:58:40 → 16:01), with a kettle sound bridging sources.
* **What it changed, concretely:**
  1. **One declared clock: film time t.** Every visible time claim agrees with it:
     * the pilot's bedside clock is drawn at 03:14 + t;
     * in C the playhead of the ledger is x = 12 + t/34.412 × 936, with a rule of the measured beats and the four hits.
  2. **Source time is never bent.** "Do not secretly speed a source clock to repair scheduling" becomes native 24 fps for every archive shot. The only freedom used is the choice of in-point.
* **What I refused:**
  * Wall-clock playback. This is a 34 s music video, not an installation.
  * Archive clock faces. The *Two Pay Days* (1927) time clock was inspected: its reading is ambiguous at 320×240, so it could not meet "agree at its recorded precision", and it was not used.

**On BIBLE §03.** The slate's next step was "replace the drawn right-panel hands with real public-domain factory hands… time them to the measured hits." All four looks do this, using *Master Hands* from the shortlist, not the three titles the BIBLE names. I overturn one part of the pilot's thesis: the gloves taking the sleeper's pose (see the resisting case above). In B the rest is not given to the workers. It is **annexed from them**.

## The looks

### A · Seam Ledger
* **Mechanism:** a hit-registered archive diptych. The **width of each panel is the ledger**: the sleeper's share of the frame is `clip(0.5 + (tape_left − tape_right)/2000 − 0.035·recoil/72, 0.30, 0.72)`.
  * The sleeper's ticker earns 26 px/s asleep, so the seam creeps into the workers' panel every second.
  * Each hit pays the workers 120 px (the pilot's time-card step), and the pilot's damped spring shoves the seam back.
* **Genome:** gutter 8, panel height 516 (96 % of the frame), clip bounds 0.30/0.72, spring 0.035.
* **Regime made literal:** the two images compete for one finite resource, the frame width.
  * The sleeper's share rises from 0.50 to a plateau of 0.70–0.72.
  * Before hits 1–4 it measures 0.651, 0.690, 0.720 and 0.720; 0.5 s after each hit it is 0.591, 0.630, 0.665 and 0.680. The workers win ground only on impact and never keep it (measured).
* **Risks:**
  * The seam movement is slow and may read as a layout choice, not a fight.
  * The drawn left versus photographed right is an asymmetry of register that some viewers may read as a mistake.

### B · Stillness Rent (the pick, and the look I believe is new)
* **Mechanism:** one frame and two tenants. Each grid cell (192×108) has a tenancy O ∈ [0,1], updated each frame as
  `O ← O·2^(−1/(1.4 s·24)) + 0.0025·max(0, blur|Δframe| − 5)`.
  * **Rent.** The sleeper's night (the pilot's drawn room) takes every pixel that stops moving: a constant 1.4 s half-life.
  * **Holding ground.** The workers' footage holds a pixel only by moving in it.
  * **The cut.** A cut sets O = 1 everywhere, and every cut is a measured hit. **Only an "Ow!" retakes the whole frame.**
  * **The scar.** For 0.6 s after a hit, the line the sleeper's territory had reached stays burnt into the picture.
  * **The front.** The contested front burns sodium orange.
* **What you see:**
  * In the voice-free hold (M2), the blue room with its bedside clock and ticker rises through the overalls and the cylinder block.
  * Only the working hand stays photographic. The sleeper's drawn hand surfaces under the worker's hand.
  * On the last hit the whole frame snaps back to the archive, with a white coastline of the lost territory, and the master cuts out 1.3 s later.
* **Genome:** `B_HALF_LIFE = 1.4`, `B_GAIN = 0.0025`, `B_FLOOR = 5`, `B_GRID = 192×108`, front sharpness 1.6, scar τ 0.30 s.
* **Regime made literal:** competition for substrate, pixel by pixel. "You made money in your sleep" is the compositing rule itself: stillness accrues to the sleeper at a fixed rate, and labour has to keep paying (moving) to stay visible.
* **Why I think it is new:** motion-difference mattes and "motion reveals" exist. A matte that is an *economy* is the new part:
  * a constant rent charged by one image;
  * tenancy bought by the other image's measured motion;
  * the only full repossession triggered by contact-registered cuts locked to the song's percussive peaks.

  I know of no film that composites by this rule. This is unknown, not verified: I did no literature search.
* **Risks:**
  * Fast hands can paint "ghost" trails of ownership.
  * The sparks shot (hit 2) holds about 80 % of the frame because sparks move everywhere. That is truthful to the rule, but the effect weakens there.
  * In stills the drawn room can read as a double exposure. It needs motion to read as annexation.

### C · One Roll
* **Mechanism:** a diptych over **one shared paper ledger** on the film's clock. Each column (936 over 34.412 s) is a photographic slit through whichever image *owns* that instant:
  * by default the sleeper (a slit through the sleeping hand and sheet; it records the breath);
  * the workers only in the 12 frames (0.5 s) after each hit (a slit through the centre of the hands crop).
  * Under the ledger, on bare paper, a trace prints the workers' **measured motion** for every frame, paid or not.
* **Genome:** `C_PAID = 12` frames, strip 92 px, trace 22 px, beat rule from `cues.json`, hit markers.
* **Regime made literal:** one roll, two claimants, and the column goes to whoever the rule pays. **The workers win 55 of 936 columns. They worked in 713** (motion > 2). Paid ÷ worked = **0.077** (measured).
* **Risks:**
  * The bottom third reads as an instrument panel, which is close to the "UI" failure mode.
  * At 960 px the slit textures are small.

### D · Tenant Hand
* **Mechanism:** the sleeper's drawn hand (`film.hand_mask`, enlarged to 230 px, breathing) is removed from the drawn room and used as a **matte**. Inside it play the workers' archive hands.
  * An erosion field accumulates the workers' motion (half-life 2 s) and wears the outline in where they work.
  * Each cut (hit) tears the outline everywhere at once.
* **Genome:** `D_S = 230`, `D_ERODE_GAIN = 0.7`, wear 0.004 per grey level above 4, +0.45 per cut, a fixed noise seed (77) for the torn edge.
* **Regime made literal:** the pose (capital's shape) and the labour inside it compete for the outline.
* **Risks:**
  * The torn edge can look like a filter.
  * The metaphor ("your body is their work") is the most literal of the four and the closest to an illustration.

## Pick: B, Stillness Rent

**Why B:**
* It is the only look in which the defining passage *changes the image's ownership*. A, C and D show the voice-free hold. B makes the hold expensive for the workers:
  * the sleeper's room takes 47 % of the frame by 30.0 s;
  * it reaches its maximum (61 %) at the rest's minimum.
* The last "Ow!" is then a total repossession that the hard cut interrupts while the scar is still burning.
* It answers OUL (the address, "you", literally takes the place of what is observed), ALL:092 (contact and hold are measured, and the resisting case is visible: the hands never stop) and ALL:090 (the drawn bedside clock surfaces inside the annexed area, still at 03:14 + t).

**A is the safe fallback.** It is the cleanest delivery of the BIBLE's archival plan. `motion-test-A.mp4` is included for comparison.

## Measured invariant (B)

**Only a hit retakes the frame.** The workers' tenancy (the mean of O) is ≥ 0.999 on exactly four frames after the lamp: **279, 462, 634, 794. These are the four hit frames.**
* **On those frames** tenancy rises by 0.891, 0.718, 0.235 and 0.582.
* **On every other frame** the largest one-frame rise is **0.0256**.
* **Just before each hit** the workers hold 0.109, 0.282, 0.765 and 0.418 of the frame. During the rest their tenancy falls to 0.389.

Source: `measurements.json → B_tenancy`, plus the frame list printed by `looks.b_ownership()`.

**Also measured:**
* **Cuts.** Every cut is a measured cue.
* **Contact registration.** A source motion peak lands on every hit frame.
* **Rest.** The workers' hands move 211× more than the sleeper in the hold.
* **Audio.** The muxed audio's hit peaks are within 1 ms of the master's.

**Only perceptual (not yet judged):**
* whether a viewer reads annexation, and not a double exposure;
* whether the scar reads as "lost ground";
* whether "you" lands on the sleeper or on the viewer.

**No independent critic has seen these looks.** This is self-review only, and acceptance is pending.

## Source ledger (rights: candidate, unchecked)

| id | title | year | archive in/out (s) | used in picture | url |
|---|---|---|---|---|---|
| e2da5e75-aac3-567c-84c8-0b7e570ed647 | Master Hands | n.d. | 356.25–386.75 (used 371.55–378.97) | yes: establishing | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/master-hands/clips/0000356250-0000386750.mp4 |
| eadc1a8a-6989-5d12-915d-920f2c1493a2 | Master Hands | n.d. | 1006.75–1053.33 (used 1044.88–1052.50) | yes: hit 1 | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/master-hands/clips/0001006750-0001053330.mp4 |
| 92378b16-5aa1-57c3-8678-fed5d106aec5 | Master Hands | n.d. | 987.083–1006.75 (used 999.27–1006.44) | yes: hit 2 | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/master-hands/clips/0000987083-0001006750.mp4 |
| d74bbb01-9435-54e3-af6c-076e2ac2e115 | Master Hands | n.d. | 824.792–832.5 (used 825.00–831.67) | yes: hit 3 / rest | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/master-hands/clips/0000824792-0000832500.mp4 |
| 1702537b-cb85-53f4-b4bc-213cb1207920 | Master Hands | n.d. | 424.792–435.208 (used 433.71–435.00) | yes: hit 4 | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/master-hands/clips/0000424792-0000435208.mp4 |
| e45bdf96-35aa-5ce1-9673-28df7d6e5e53 | Master Hands | n.d. | 1106.5–1118.42 | searched, not selected (its hands run is too short for a hit segment) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/master-hands/clips/0001106500-0001118420.mp4 |
| d9d31df6-318a-513c-a6f1-fe2891ed3355 | Telegram for America | 1956 | 905.173–939.439 | downloaded, inspected, not used | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/190fa1d7-4225-532d-a62f-7a121952917c/v5-windowed-clip-split-1/clips/d9d31df6-318a-513c-a6f1-fe2891ed3355.mp4 |
| 5a8ed43b-abdc-5798-afa5-181a28e22814 | Two Pay Days (Part I) | 1927 | 73.04–77.711 | inspected for its clock (ambiguous), not used | see `../../archive/shortlist.json` |

* **Year.** "Master Hands" has no year in these records. The shortlist's "Master Hands (Part II)" record says 1936 (unverified).
* **Not used:** *All My Babies*, and every sleeping-person shot. The sleeper stays code-drawn, so no private individual is used.
* **No text from any real statement appears on screen.**
