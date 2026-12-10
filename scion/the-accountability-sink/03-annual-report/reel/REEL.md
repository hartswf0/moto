# 03 · The Oracle's Annual Report: reference reel

* **File:** `out/reel.mp4`. 1280x720, 24 fps, 826 frames, **34.412 s**, 21.5 MB (x264 crf 23, AAC 160k). The audio is `.masters/03.ogg`, unaltered and muxed by `harness.write_reel`.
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
