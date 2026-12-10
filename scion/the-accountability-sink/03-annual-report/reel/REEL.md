# 03 · The Oracle's Annual Report: reference reel

* **File:** `out/reel.mp4`. 1280x720, 24 fps, 826 frames, **34.412 s**, 20.3 MB (x264 crf 23, AAC 160k; Revision 2). The audio is `.masters/03.ogg`, unaltered and muxed by `harness.write_reel`.
* **Code:** `reel.py`. Run `python3 -I reel.py` (about 2.5 min on 4 processes with a warm cache). Use `--frames 0,279,...` to write probe stills.
* **Strip:** `reel-strip.jpg` (2 fps, 8x9).
* **Edit list:** `out/edl.json`.
* **Onsets:** `out/onsets.json`. Measured with librosa: onset_strength/onset_detect at sr 22050, hop 256, on the full mix and on the HPSS percussive part. Slam attacks are taken where the percussive RMS first reaches half of the peak.

## The idea on screen

There are two worlds and nothing else.

1. **"You."** The pilot's code-drawn sleeping hand (`film.hand_points`, the same pose) is enlarged and laid on a drawn sheet. It is lit by moonlight through a 4-pane window whose curtain shadow drifts, and it breathes on the pilot's 4.2 s period. A bedside clock reads 03:14 + t, out of focus.
2. **"Your workers."** The workers are archival *Master Hands* footage, played at native 24 fps and graded sodium-amber. Only hands, tools and silhouettes are shown.

**Tenant Hand, made big.** The sleeper's outline becomes a window, and the workers' footage plays *inside* it. Their light spills onto the sheet. The outline frays and cracks as the slams approach. At slams 1 and 4, the night around the hand shatters into Voronoi shards that fly outward from the hand, delayed by their distance from it, and the workers' shot takes the whole frame.

**Diegetic type.** The only type is a time card. Its clock-in is 03:14:00, and slam 1 is clocked out at 03:14:11. At slam 3 it is stamped **REST IN PEACE** in red rubber-stamp ink, the lyric of record.

**Motion throughout.** Every shot has a camera move (a push, pan or slight roll) plus handheld drift and gate weave. Footage plays live. After a slam the camera shakes (the pilot's recoil spring) and there is a 45 ms flash.

## Passages and measured cut times

Each cut time is asserted by `on()` to lie within 15 ms of a measured onset or beat. Slam cuts sit on the measured **attack** (11.584, 19.230, 26.408, 33.041), 30–50 ms before the pilot's RMS peaks (11.633, 19.261, 26.436, 33.088).

| t (s) | frame | shot | what it does |
|---|---|---|---|
| 0.000 | 0 | N1 wide | Up from black: you, asleep, in moonlight. Slow push 1.0→1.32. ("You made money in your sleep.") |
| 2.357 | 57 | N2 | Onset (strength 0.61). A gold spot strikes the hand, overshoots and settles. ("masterpiece") |
| 3.262 | 78 | N3 ECU | Onset (0.67). Gilt fingertips at shallow focus, slight roll. |
| 4.226 | 101 | F pour | The section boundary, beat 9. A sodium lamp strikes with a 0.5 s flicker: molten metal at night. |
| 6.188 | 149 | F casting | Onset. The night casting floor. |
| 7.616 | 183 | T1 | Onset (0.24). **Tenant Hand:** your hand is a window onto hands packing sand. |
| 9.044 | 217 | F spring | Onset (0.23). A spring coiling machine. |
| 9.996 | 240 | T2 | Onset. Closer: punch-press hands inside your outline. |
| 10.948 | 263 | F lathe | Onset. The lathe approaches. |
| 11.436 | 274 | T3 ECU | Onset (0.60). Cracks glow around the outline. |
| **11.584** | 278 | **SLAM 1** | The lathe chuck contact. The frozen night shatters off the frame and the lathe owns it. |
| 12.365 | 297 | F sand | Onset. Moulds. |
| 14.118 | 339 | F slap | Onset. A hand in the mould. |
| 15.720 | 377 | F pour | Onset. Sparks again. |
| 16.672 | 400 | C time card | Onset. The push goes from the whole card to the 03:14:11 stamp. ("Tell me which one of you") |
| **19.230** | 462 | **SLAM 2** | A gloved hand at the grinder, sparks, shake. |
| 20.968 / 22.384 / 23.371 / 24.311 / 24.776 / 25.252 | 503–606 | D1–D6 | The dialectic: you (gilt, still) cut against them (pour, press, spring) on six measured onsets. The cuts shorten toward the slam (1.4 s → 0.16 s). |
| 25.414 | 610 | T4 | Onset. A violent push into your outline, which is full of grinder sparks. Cracks grow. |
| **26.408** | 634 | **SLAM 3** | The card is stamped REST IN PEACE with a 2-frame overshoot and shake. ("Deserves to rest in peace") |
| 27.620 | 663 | HOLD | The line ends (cues.json). This is the voice-free hold: one 5.4 s accelerating push (z 1.15→3.7) until the cylinder-liner hands inside your outline fill the frame. The seams glow for the last 1.8 s. |
| **33.041** | 793 | **SLAM 4** | Sand is slapped into the mould. The night shatters with power 1.25, and the shake rings out. |
| 34.412 | 826 | end | **Hard cut:** the master's last sample, still at full level, mid-shatter. |

## Archive sources (candidates; rights unchecked)

All are *Master Hands* (n.d.; the shortlist's Part II record says 1936, unverified), via movingimagearchive.com / Cineosis Lab, under `https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/master-hands/clips/…`.

| key | id | archive in–out (s) | use |
|---|---|---|---|
| pour | 98bec736-20c7-5c6b-9d27-29ab8fc40861 | 335.417–353.375 | lamp strike, casting floor, D2 |
| sand | db4f1c89-4f01-5b13-aeca-bcdf139b8bf8 | 435.208–460.625 | T1, F sand |
| slap | 1702537b-cb85-53f4-b4bc-213cb1207920 | 424.792–435.208 | F slap, SLAM 4 |
| spring | 92378b16-5aa1-57c3-8678-fed5d106aec5 | 987.083–1006.75 | coiling, SLAM 2 grinder, T4, D6 |
| lathe | eadc1a8a-6989-5d12-915d-920f2c1493a2 | 1006.75–1053.33 (only clip time ≥ 30 s; faces are in the first 26 s) | lathe, T3, SLAM 1 |
| press | e45bdf96-35aa-5ce1-9673-28df7d6e5e53 | 1106.5–1118.42 | T2, D4 |
| liners | d74bbb01-9435-54e3-af6c-076e2ac2e115 | 824.792–832.5 | the HOLD |

* **What is not used:** no Buffett material, no sleeping people, no faces.
* **The sleeper is fully code-drawn.**
* **No real-person quotation is on screen.**

## Iterations (watched via strip and probes)

1. **Resumed the interrupted render.** It had stalled at 01:47 with partial chunk files. I cleared the chunks and re-rendered unchanged.
   * The strip showed a thin Voronoi line-web over the whole frame (diagrammatic).
   * The voice-free hold stayed a small hand in a big room: boxed-in, not a climax.
   * The time card sat nearly still for 2.5 s.
2. **Fixed those three:**
   * The crack glow is confined to around the outline (a super-gaussian falloff, 140 + 380·amount px).
   * The hold push now ends at z 3.7, so the workers' hands fill the frame.
   * The card push now travels from the whole card to the 03:14:11 stamp (z 1.0→1.85).
   * The opening push is stronger.
3. **Fixed muddy night footage.** The casting floor and lathe were near-black. I added a per-shot gamma lift (constant per shot so there is no exposure pumping; target mean 0.26, gamma clamped to [0.62, 1]).
   * The lifted shots are 0.62–0.86.
   * I re-checked the lifted frames: the silhouettes stay featureless.

## Still weak (honest)

* **The drawn hand is the weakest image.** It reads as a clay or rubber mitten (sausage fingers, a lit blob palm), and the slivers between the fingers read as glitches. Lit gold at 2.4–4.2 s and 21–25 s, it looks more like CG than like the 35mm night around it.
* **The cracks and shards are still graphic.** The Voronoi cells have straight edges and read as a "shatter effect", not paper or skin tearing. The tear is only an effect on the night, not the outline physically ripping along the hand.
* **The time card is mostly empty paper.** It holds 2.6 s with little happening, and a stamp landing on an onset inside it would help.
* **Not strictly hands only.** The pour/casting shots (4.2–7.6 s, 15.7 s, 22.4 s) show whole-body silhouettes against molten metal. No face is identifiable, but this is not "hands only" in the strict sense.
* **The first 0.9 s is a fade from black,** and the wide opening shot is dim: a slow start.
* **No colour or grain continuity pass.** The blue night and the amber footage are two looks butted together, with no light passing between them except the spill.
* **No independent critic has watched it.** Only the 2 fps strip and probe stills were inspected, not real-time playback.
* **Rights are not checked** for any *Master Hands* clip.

## Revision 2 (approved fix: a photographed sleeper; plus the tear, the card, the pour shots)

### Sources added (candidates; rights unchecked)

All found with `sweep/harness.search()` against movingimagearchive.com and cached in `out/live-extra.json`.

| use | film | clip id | archive in–out (s) | notes |
|---|---|---|---|---|
| **the sleeper's hand** ("you": every night, tenant and tear shot) | *Mental Hospital* (1953) | 4ffceaf3-… `sources/mental-hospital/clips/0000034701-0000038405.mp4` | 34.701–38.405 | 640x480 low-key close-up of resting hands on a blanket in darkness. **Hands only**: no face, no identifiable person, nothing of Warren Buffett. Copied to `out/clips/4ffceaf3.mp4`. |
| lamp strike (4.226) and D2 (22.384) | *Master Hands* | 98bec736 (already used) | 349.7–352.6 | New crop (900, 440, 720x405 of the 1920x1080 file): molten iron into the mould with sparks. The worker figure is outside the crop. |
| 6.188 | *Master Hands* | e2da5e75-aac3-567c-84c8-0b7e570ed647 | 367.75–369.18 | Crop (640, 0, 1040x585): a single hand raises a skimming rod over the glowing spout. A face enters the frame only at clip 13.0 s and in the left third, so both are excluded. |
| 15.720 | *Master Hands (Part II)* | 55312ab2 | 56.3–57.2 | A 320x240 file, so it is soft. It shows the molten stream, close, with no figure. |

**Searches tried:**
* "sleeping hand on pillow"
* "hand resting on bed sheet"
* "close-up of a hand at rest"
* "a sleeping man's hand on the blanket"
* "hand of a sleeping person on a bed"
* "a hand lying still on a white bed sheet"
* "arm hanging limp over the edge of the bed"
* "a man sleeping, his hand on the pillow beside his head"
* "relaxed open hand palm down on a table, close-up"
* "shadow of a hand on a wall"
* "patient's hand on hospital bed sheet"
* "an old man's hand resting on a blanket"
* "hand on a pillow in the dark"
* "limp hand of a sleeping man"
* "hand silhouette against a lit window at night"
* plus the cached "a person asleep in bed at night, hand on the pillow"

**Honest finding:** the archive has **no clean shot of a single sleeping hand on a pillow** without a face in frame. Every sleeper hit shows a face (*All My Babies*, *Sleep for Health*, *Our Community*), is a baby, or is a hand doing something.

The best photographic alternative is the *Mental Hospital* close-up. It shows two old hands at rest, one draped over the other on a dark blanket, lit by a single hard source. It is night-lit, still, hand-only, and real skin. On screen it reads as "a sleeper's hands", not specifically "a hand on a pillow".

**Runners-up:**
* 05d0d040 *The Inner City* (1958): a clasped hand on a white sheet, but 320x240 and held by a second person.
* 0f4dd907 *Hi Diddle Diddle*: a flat hand with a ring, but 320x240 and on a table.
* 228110dc *Care of the Skin* (1949): relaxed fingers, but 2 s long and holding an object.

### Matte method (`build_plate`, cached as `out/cache/plate_v2.npz`)

1. **Decode and clean.** Decode the clip as grey. Drop the cut frame at the end and the 29.97 telecine's repeated frames, which leaves 89 unique 24 fps film frames. Fade out the bright gate-edge strip at x > 596.
2. **Luminance key on the lit skin:** gaussian σ 2.2 px, then a soft ramp from 0.055 to 0.105.
3. **Temporal smoothing:** a gaussian with σ 1.2 frames, so the edge breathes and does not boil.
4. **Clean up the shape.** Drop blobs under 2500 px, apply binary closing (3), and fill holes.
5. **Signed distance field** per frame (scipy EDT, softened σ 1.5). Everything downstream works on the SDF:
   * the hole is the SDF eroded by a 2.6 px band of real skin, so a rim of actual skin survives;
   * the fray reaches outward by noise × SDF;
   * the tear front is measured from the outline.
6. **Playback.** The 3.7 s take plays forward and back on a 9 s cosine (`plate_time`), with a blend between neighbouring film frames. Its speed falls to zero at each reversal, so the hand's own small movements read as sleep-breathing.
7. **Inside the outline,** the workers' footage is a **double exposure** with the real hand. It is multiplied by the skin's high-pass texture (local ratio to a 6 px blur), so wrinkles and grain print through, and 14 % of the moonlit skin is added back over it.
8. **Grade.**
   * The night is the real B&W emulsion toned toward moonlight: silver skin, blue-black shadow.
   * The "gilt" spot re-tones the same pixels toward gold. Nothing is painted.
   * The drawn sheet, window, curtain and bedside clock are all gone.

### The tear (replaces the Voronoi glass shatter: `tear()`)

* **Where it starts.** At slams 1 and 4, the frozen last frame of the hand shot is torn open **from the hand's outline outward**, using that frame's SDF.
* **How it moves.** The front accelerates (R ∝ (t/0.6)^1.6). It is made ragged by low-frequency noise and runs ahead along seven narrow tear lines at random angles.
* **The torn edge:**
  * a white-hot **fibrous lip**, which is thresholded paper-fibre noise;
  * an amber **burn** just inside the rip;
  * a dark **char margin** on the paper side;
  * a 5 % outward lift of the remaining paper as it curls away.
* **Look.** It reads as torn paper or burning emulsion in the gate (see frames 281–290), not glass.
* **Fraying before the slam.** The pre-slam fraying (T3, T4, and the last 1.8 s of the HOLD) uses the same SDF. The footage eats outward past the skin rim in ragged fingers, with a glowing seam. The old Voronoi `crack_glow` is removed.

### Other fixes

* **The time card is shorter and filled.**
  * The card now holds 1.11 s (16.672 → 17.786) instead of 2.56 s.
  * It opens with only the IN row (03:14:00). The OUT row, **03:14:11**, is stamped on the measured onset **17.148** (percussive, strength 0.27), with a z-jolt, a vertical bounce and an ink flash.
  * At the onset **17.786** (percussive 0.27) it cuts to a new shot, **N4 "you, still asleep"**: the real hand in moonlight, held until slam 2 (19.230). This gives "Tell me which one of you" its image.
* **The pour shots are now hands and metal only.** All four of the old `pour` uses showed whole-body silhouettes, and they are replaced with the crops above:
  * the lamp strike;
  * a hand with a rod;
  * the molten stream;
  * D2, metal only.
* **Faster opening.** The fade from black at the open is now 0.35 s instead of 0.9 s.
* **HOLD framing.** The HOLD push now ends at z 2.2 instead of 3.7, which keeps an edge of the outline in frame so slam 4 has something to tear. The footage inside gets a 1.3 grade gain.

### Timing and output (re-verified)

* All 26 cuts are asserted by `on()` to lie within 15 ms of a measured onset or beat. Each is at **0.0 ms** from the onsets in `out/onsets.json`, except 4.226, which is the measured section beat (beat 9), unchanged.
* The slam cuts are unchanged: 11.584, 19.230, 26.408, 33.041.
* The ending is unchanged: a hard cut on the master's last sample.
* `out/reel.mp4` is 1280x720, 24 fps, 34.412 s, and 20.3 MB. Its audio is still the unaltered master via `harness.write_reel`.
* `out/edl.json` is regenerated.

### Iterations (watched: the 2 fps strip plus full-size frames from the mp4 at 60, 190, 280–290, 412, 462, 640, 700, 760, 790–825)

1. **First pass.**
   * The photographed hand reads at once as real skin. The double exposure was too faint, so the tenant shapes lost their "hand" read.
   * The tear was over in 5 frames, because the T3 and HOLD framings were so tight that almost no night was left to tear.
   * The 4.2 s spout shot was dull.
2. **Fixes after pass 1.**
   * Added the skin double exposure and a desaturated moon tone.
   * T3 is wider (z 1.5–1.75) and the HOLD ends at z 2.2.
   * The tear front is slower and accelerating.
   * The pour shots were re-assigned: the bright metal pour takes the lamp strike, and the rod-hand shot gets a gain of 1.45.
3. **Pass 3.** Slowed the slam-4 tear (power 0.42). Slam 1 now visibly rips over about 0.4 s.

### Still weak (honest)

* **It is not literally "a sleeping hand on a pillow".** It is two old hands at rest on a dark blanket. In a 1953 mental-hospital film this carries its own connotation, which a director should weigh.
* **The source is 640x480.** At the tighter framings (N3 ECU z 2.5, HOLD z 2.2) it is upscaled about 5x and goes soft, so its grain is coarser than the 1080p *Master Hands* grain. The finish grain only partly unifies them. The rod shot and the 15.7 s stream shot are soft too (320x240 and dark).
* **The slam-4 tear is short (about 0.3 s).** The HOLD's own fraying has already eaten most of the night by the slam. The hard cut now lands on clean footage, not mid-tear.
* **The tenant silhouettes are blobby.** Inside the outline, the lower hand's shape reads as "a hill of skin" more than as "a hand" when the footage is bright. The upper hand's finger and nail is the most legible part.
* **Inherited and unchanged:**
  * No independent critic has watched it in real time.
  * The blue night and the amber footage are still two looks.
  * Rights are unchecked for every clip, including *Mental Hospital*.
