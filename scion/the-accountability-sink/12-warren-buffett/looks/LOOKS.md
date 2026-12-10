# 12 · Warren Buffett: look tests

Lead **ALL:070 Report** · support **VID:IDENTITY_AFTER_SCHER**, **ALL:071 Standard Gauge** · regime **Occlusion** · apparatus *strobe press ambush & slab-type walls*.

* `test-sheet.jpg`: 4 looks × 3 measured moments. `src/looks.py` renders every cell.
* `motion-test.mp4`: Look C (Flash Umbra), master 98.00 to 110.00 s, 12.0 s, 960×540, 24 fps, 288 frames. The audio is the unaltered master excerpt (`-ss 98 -t 12` of `.masters/12.ogg`), encoded once to AAC.
* `measurements.json`: the word wall (every brick with its time source), the loop transform, the per-frame log of the motion test (coverage, umbra, flashes fired, strobe, luma) and the invariants.
* Rebuild: `python3 -I src/looks.py` (or `--sheet`). It takes about 25 s on one process. It is deterministic: seeded RNGs; times from `../cues.json`, `../src/asr.json` (word onsets) and `../src/beatgrids.json`; pixels from shots in `out/`.

## The rule that shapes everything

The BIBLE says the ambushed figure is never shown. ALL:070 adds that missing images are not replaced by fabricated documentary evidence. So the *addressee is an unavailable-image state*: no source we hold shows him, and none may be made. Everything else follows from that.

* **The door.** A real revolving door (Berlin, 1927, shot `182ffbfe`). Its edge label says, in every frame, `RELATION TO ADDRESSEE: NONE`.
* **The name never becomes a brick.** "Mr. Buffett!" is the only part of the lyric excluded from the wall (structural: `build_words` skips MR/BUFFETT). The wall is built from everything said *after* the name: the apology, then the questions.

## The three moments (measured)

| | sampled t | cue | lyric | why |
|---|---|---|---|---|
| 1 | 37.94 s (first beat after "brief" @37.52, ASR) | 31.30 | "Mr. Buffett! I'm sorry, I'll be brief," | the ambush; the first slabs are the apology |
| 2 | 96.49 s (beat after "accountable" @95.60, +0.10) | 92.42 | "Where does it go? Who is accountable for it?" | the wall is two-thirds built |
| 3 | **107.90 s** (the beat after "machine?" @107.58) | **104.44** | "Who's responsible for the unaccountability machine?" | **defining passage**: the wall is complete and the strobe fires on solid type |

**Where I overturned the BIBLE.** It plans the press-pack strobe from *News Magazine of the Screen*. That footage is not in our downloaded set. Instead, the strobe material is a real 1932 press pack (`fd98e48d`, Besler promo): a crowd of newsreel and still photographers aiming *at the camera*, their subject off-frame. That is exactly the reverse angle of an empty doorway. Nobody in it is presented as the addressee.

## Swarm reading

**ALL:070 Report (lead).**
* *Theorem:* "Make viewers distinguish an event, its recorded fragments and the institutions that narrate it… without manufacturing a contradiction the sources do not support."
* *Hard proof:* an uninterrupted announcement, then "one short phrase in a visibly marked editorial loop", then "an interval of blank image when the announcement refers to something no available source shows".
* *Taken:* the event is the master's own question, a recording with a time base; the unavailable image is its addressee; every artist repetition is marked. In A, the loop is bracketed in red and counted (`ARTIST LOOP 58`), with its transform (`src 1.75–3.00 s ×0.81`). The door's own revolution is *source* repetition; the loop is *artist* repetition, and the edge band separates the two. Every strobe is labelled `ARTIST STROBE bNNN`. Word bricks whose timing is ASR-measured are ink; the 4 interpolated ones (BUT, WHO, IS, WE) are blue, which carries the native "known / inferred" state into the type itself. D makes "event time versus recording time" literal: each letter holds the press pack's frame from the instant the word was sung.
* *Refused:* the 75–90 s documentary-essay structure, and the sponsor/ident context-widening. Our "event" is a song, not a station reopening, and no broadcast context belongs to these sources. Inventing one would fabricate. I also refused any implication of concealment: the label says NONE, not REDACTED.

**VID:IDENTITY_AFTER_SCHER (support). It changes the type.**
* *Rules:* "Type is image", "Scale is voice … you can measure the change", "Lock the system, flex the instance".
* *Taken:* the wall *is* the image. Each lyric line is one row, and its height is ∝ the line's sung time. Each word's block width is ∝ its own sung duration (ASR onset to next onset, capped at 1.4 s), and the glyph is stretched to fill the block. Scale is therefore measured voice, not decoration. That is why "I'M" (1.18 s, drawn out) is a huge slab and "SORRY I'LL BE BRIEF" is crushed small: the sheet shows the singer's actual timing.
* *Locked zones:* a master-time hairline on the top edge (red ticks at the three cues) and an edge band at the bottom (source id · transform · state). *Colour pile:* ink, paper, flash white, red = artist-made, blue = inferred, gold = measured.
* *Refused:* the game HUD specifics (reel count, jellyfish bell), which belong to another project. The glance test is not run (judged, pending).

**ALL:071 Standard Gauge (support). It changes the carrier.**
* *Theorem:* "Make the carrier of an image reveal work, standards and decisions hidden by ordinary projection."
* *Hard proof:* a fixed-camera table, a ruler, a marked print, "a digital derivative represented through a plainly identified display… with its parent visible".
* *Taken (Look B):* a true-proportion 16 mm single-perf print on a table, at the same calibration as a mm ruler (8.2 px/mm at the sheet size). The pitch is 7.62 mm and the image 10.26×7.49 mm. Edge codes carry real provenance (shot id, source second, print frame number). The print is pulled one pitch per measured beat, eased over 0.22 s (handling chronology). A red grease bracket marks the gate. The derivative display is labelled `DERIVATIVE of print #NNNN … parent untouched`. **The occlusion exists only in the derivative:** at the defining moment the display is solid type while the parent strip beside it still shows the open door. You can check this on screen.
* *Refused:* artificial ageing and scratches (the prompt forbids "artificial damage as decoration"), and narration (none is available, and none may be invented).

## The looks

| | mechanism | genome (code) | Occlusion made literal | risks |
|---|---|---|---|---|
| **A · Report Loop** | Montage. The empty revolving door (`182ffbfe` 1.75–3.00 s, retimed ×0.81 to exactly 2 beats) loops in counted passes from 31.30 s. On every measured beat a 1-frame overexposed insert of the 1932 press pack cuts in. The slab wall grows over the door word by word. | `LOOP_BEATS=2`, `LOOP_SPEED=0.81`, strobe τ 50 ms, insert threshold 0.45 | The door is covered by the questions, a fraction that is measured per word. | It can read as a lyric video. Passes diverge only by the wall, so Conner's real divergence (differing records) is thin. |
| **B · Standard Gauge Bench** | Tabletop examination. The print is advanced per beat; the derivative display composites the wall over the gate frame. | `ppm=H/44`, pitch 7.62 mm, pull ease 0.22 s, reel order door/door/pack | The occlusion belongs to the derivative (the institution's version). The carrier keeps the evidence. | Small at phone size (071's own "objects too small" failure). The display dominates the strip. |
| **C · Flash Umbra** (new) | **A light simulation, not a composite.** The door is lit *only* by 7 press flashes at the pack's camera height. On each measured beat a seeded subset of 2–4 fires; at closure all 7 fire. The slab letters stand on a plane 90% of the way from flash to door. Each fired flash casts its own affine-projected shadow of the type (`shadow()`: wall p ← a·p + (1−a)·L). Light on the door = Σ over fired flashes of albedo × (1 − shadow). A photographic plate accumulates every exposure (the record), so between flashes you see only what has been recorded. The glyphs fatten row by row; at "machine?" every slab sets solid and the type is printed on its lit face. | `NFL=7`, `A_OCC=0.90`, flash τ 90 ms, `fired(bi)` seeded by beat index, `MaxFilter` weight ≤ 9 px, plate gain 0.10/beat | **The umbra:** door pixels that *no* flash reaches. More photographers make the shadows more plural, and the door goes fully dark only where every flash agrees. Measured umbra: 0.15 → 0.47 over the 12 flashes before closure, then **1.000** on all 3 full-flash frames after it. | The strobe rate is 1.25 Hz (measured; under the 3 Hz photosensitivity guideline). The mid-film letters smear into a penumbral grey; that is the point, but it costs legibility. Between flashes the frame is dark. |
| **D · Frozen-Time Type** | Temporal displacement. The 1932 press pack runs live on its own clock; each word, at its ASR onset, freezes the pack's frame inside its own letterforms (tagged `@sung>source s`). | live index `(t−31.3)·29.97 mod 355`; frozen tone sepia (ASR) / blue (inferred) | Frozen instants of asking cover the live record. | Busy. The tags are too small to read at sheet scale. It overlaps A's wall logic. |

**What makes C new (claim, perceptual and structural).** I know of no film in which the lyric's own type is a physical occluder in a multi-source flash-lighting model. Here the words' legibility on the far wall is governed by the *intersection* of the shadows from a press pack. The more cameras there are, the less a question can be read in shadow; the door goes black only by consensus of every flash. It is built from the 7-shadow sum, not drawn. Novelty is my belief, not a verified claim.

## Pick: C, Flash Umbra

It is the only look in which *Occlusion* is a mechanism rather than a layer:
* The strobe is the light source, so the "strobe press ambush" causes the image instead of decorating it.
* The Scher slabs are the occluders.
* The door's darkness at the defining passage is a physical consequence of the words: all 7 flashes fire and none reaches the door.

The motion test shows the cycle of plate (dim record), flash (one beat's light, shadows multiplied), dark, and the final white strobe on the solid wall. **For the full film:** take the carrier honesty of B (the edge band and a parent/derivative split near the end) and D's frozen letters for the "There's a lot of…" verses.

## Measured invariant (motion test, `measurements.json`)

* **Closure is locked to the voice.** Slab coverage of the door is monotone non-decreasing (`coverage_monotone: true`). It first reaches 1.0000 at frame t = 107.583 s, the first frame at or after the ASR onset of "machine?" (107.58 s).
* **The umbra closes on the measured beat.** On the 3 strobe frames where all 7 flashes fire (beats from 107.90 s), the umbra is **1.000** of the door. On the 12 earlier flashes in the window it is 0.13–0.47.
* **Strobes are on the beat grid.** Every strobe onset lands on a `beatgrids.json` beat to within one frame (max 34 ms < 41.7 ms). The strobe rate is 1.25 Hz.
* **Structural:** 66 bricks, 62 ASR-timed and 4 inferred (shown in blue); no likeness drawn; the name excluded from the wall.
* **Only perceptual (not tested):** whether the multiplied shadows read as "many cameras" without explanation; whether the dark between flashes feels like a press ambush or like an exposure error; whether the "I'M" giant slab reads as voice or as a glitch; the quarter-second glance test. **No independent critic has reviewed this. This is self-review only, and acceptance is pending.**

## Problems I saw on my own sheet and fixed

* Round 1: the top row of the wall was cropped off-frame; the rect is now clamped to the visible frame. The A insert was blown to white; its gain was lowered. The C umbra at the defining moment was only 0.007, because flashes below the frame threw the shadow upward off the door. I moved the flashes to camera height, made the slab plane wider than the door, and made it set solid at closure: the umbra is now 1.000. Moment 1 had no bricks yet; the apology now forms the first slabs and moment 1 is sampled on the beat after "brief".
* **Still open:** D's time tags are unreadable at sheet size; B is too small for a phone.

## Source ledger (rights: candidate, unchecked)

| id | title | year | clip in/out (s, source) | used | url |
|---|---|---|---|---|---|
| 182ffbfe-368a-5e6b-bc12-d5fc6f33c6df | Berlin: Symphony of a Great City | 1927 (archive year field empty) | 2205.75–2211.10 | clip 1.75–3.00 s (empty revolving door), retimed ×0.81; A, B, C | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/9eb528d5-f4a5-53fe-b9f0-a72959d839d1/v4-conditional-luna-1/clips/182ffbfe-368a-5e6b-bc12-d5fc6f33c6df.mp4 |
| fd98e48d-6088-5038-980f-58e7945ff517 | [Besler Corporation Promo Film: Steam-Driven Vehicles] | 1932 | 134.468–146.647 | clip 0.2–12.0 s (press pack); A inserts, B print, D | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/e5537e15-08ad-52cd-980a-c52c6a2cc677/v3-ffmpeg-openclip-1/clips/fd98e48d-6088-5038-980f-58e7945ff517.mp4 |

Downloaded and inspected but not used (listed in `src/ledger_shots.json`): `35fecf1b` *Moonwalk One* (1970, press cameras), `40bc6ea3` and `52e4af85` *Photography* (1946; a flash reflector and a table of flash bulbs, good material for a B table), `35e162d4` *Stemmen verkiezingen* (1922, a view out of a doorway). I refused `234b31fc` *De Joodsche invalide* (1939, a Jewish home for invalids: not satire material), `b266f7c4` (9/11 footage) and `167bf817` *Town Day 2014* (identifiable private individuals). I measured source luminance jumps: no clean flashbulb fire exists in the used shots (max frame-to-frame jump 20.8/255 in `fd98e48d`, 5.0 in `182ffbfe`). **Every strobe in these looks is artist-made and labelled as such.**
