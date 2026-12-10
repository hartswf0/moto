# 04 · The Oracle's Moat: reel

* **File:** `reel/out/reel.mp4`: 1280×720, 24 fps, 48.25 s, with the unaltered master excerpt muxed through `sweep/harness.write_reel`.
* **Code:** `reel/reel.py`. Run `python3 reel.py` for the full reel, or `python3 reel.py stills 145.5 167` for single frames.
* **Watch strip:** `reel/reel-strip.jpg` (2 fps). The first version's strip is kept in `out/reel-strip-v1.jpg`.

## Passage

The reel runs from **125.806 s to 174.068 s** of the master. Both endpoints are measured librosa onsets.

* It opens on "Jesus said, 'For what shall it profit a man…'" (126.22 s).
* It continues through Warren's questions to the BIBLE's defining line, "…a defensible economic moat" (moat 145.12 s).
* It runs on into "Everybody relax, this a grave / this how you save", where the breaking starts at 147.95 s.
* It goes through "financial saint", "irresponsible / visionary" and "Same empty plate" (169.76 s).
* It ends on the last "Everybody relax (that's how you save!)", just before the next onset.

This is the film's BIBLE proof scene (142.6–170 s) with its run-up, so the passage has an arc: a whole window, then the moat, then the cut-off, then the breaking, then the twins.

## Ideas fused, and why

All of these were chosen for the picture they make.

1. **Look A, "The Mutual Window"** (MESA:M1 Tekle + PAE:002 Reiniger). This is the film's own cut-once window (412 pieces, `src/glass.py`) and its word-locked light timeline (`src/timeline.py`). Nothing in the reel re-cuts or moves the glass.
   * The moat floods on "defensible…moat" and the side lancets lose their light.
   * From 147.95 s the glass breaks, at most 3 pieces per beat, and each broken piece leaves a lozenge of its own colour on the floor.
   * The puppets keep the mutualism rule: they are visible only on lit glass, or inside fallen light.
   * The reel renders this world through a virtual camera at screen resolution. The lead is re-smoothed from the cutting at 4× and the glass is sampled per screen pixel, so close-ups stay sharp. That turns a small framed triptych into full-frame shots.
2. **Look B, "The Nave in Fog"** (PAE:005 Norstein). This supplies the depth and atmosphere:
   * light shafts zoom-blurred from the window through a drifting two-octave fog;
   * 650 dust motes lit by the shafts, with near ones larger and moving with more parallax;
   * defocused near pillars on the wide shots;
   * the window's light reflected on the floor;
   * a bounce glow where the fallen light warms the foot of the wall.
3. **ALL:060 "Losers"** (strength-3 single). On "visionary" (165.00 s) the same cut-out, holding the same empty plate in the same pose, kneels inside the blazing centre lancet. Its twin kneels on the dark floor in the fallen light ("cannot afford dinner", 161.88 s). The last shot pulls out to hold both twins together on "Same empty plate".
4. **Archive as light, not as picture.** This takes the S010 strength-3 wish for footage behind the glass, but keeps Tekle's rule. The moat glass is backlit through real moving water:
   * before the flood, the moat ring shimmers teal;
   * after the flood, it is black water with moving glints;
   * the same footage throws caustics across the floor and the fallen light.

**Light accents added by the reel.** These are light only:
* The backlight breathes with the master's onset envelope. The multiplier is 0.90 + 0.30 × the envelope after a 0.12 s lamp lag.
* There is a 0.22 backlight flare that decays over 0.22 s on every cut.
* Each breaking piece flashes and dies over about 0.4 s. The film's own flare lasts 0.09 s.
* On "financial saint" the halo flares.
* On each "saved" the camera pushes in (150.44 / 152.06 / 153.54 / 155.70 s, ASR words).

**Likeness.** The icon's face and eye pieces are held at gain ≤ 0.075 for the whole reel. The oracle has no face: in the cutting the eyes read as sunglasses, which is a caricature hazard, so the face is a dark disc inside the halo. The puppets are generic Reiniger profiles. There is no person, no voice and no text in frame.

## Measured cuts

Onsets come from librosa: `onset_strength` with hop 256 at 22.05 kHz, then `onset_detect`. They are stored in `out/onsets.json`, where 1.0 on the normalised envelope is 3.90, the 99th percentile in the passage. Each intended cut snaps to the strongest onset within ±0.3 s.

| # | cut (s) | onset strength | shot |
|---|---|---|---|
| 1 | 125.806 | 3.11 | wide nave, push in; fog, pillars ("Jesus said…") |
| 2 | 128.093 | 4.45 | tilt up the icon from the water-lit moat, past the robe, to the faceless halo ("lose his own soul") |
| 3 | 133.828 | 2.57 | the "after" lancet, from the moon and stars down to the grave ("depreciating asset… yields") |
| 4 | 138.902 | 4.54 | the "then" lancet: the barn ("below intrinsic value") |
| 5 | 141.084 | 6.03 (strongest in passage) | THE MOAT: the poor man walks and offers on "kingdom"; the ring floods 144.16→145.12; the side light dies and he is erased |
| 6 | 145.798 | 3.40 | pull back: the sides are dark and the centre blazes; the headstone lights on "this (a grave)" at 146.96 |
| 7 | 147.946 | 4.44 | the first pieces crack ("how you save") |
| 8 | 149.072 | 4.15 | the foot of the window: fallen light, black moat water with glints |
| 9 | 151.661 | 3.25 | the hoard, pushed in on every "saved" |
| 10 | 158.314 | 3.62 | medium: the sides failing ("America applauded") |
| 11 | 159.672 | 5.04 | the halo flares ("financial saint") |
| 12 | 161.878 | 3.21 | the floor twin with the plate in the fallen light ("financially irresponsible") |
| 13 | 165.001 | 4.50 | the same twin in the blaze ("visionary") |
| 14 | 169.273 | 4.07 | "Same empty plate": pull out to both twins, the breaking continues, then cut |
| end | 174.068 | 3.36 | cut to black |

## Archive sources

Both are candidates; rights are unchecked.

* **"Creek 1 (Wide Screen)", 2007**, movingimagearchive.com. Query: "sunlight reflecting on rippling water surface", hit #6. Clip `…/clips/3ec51512-6617-56c7-a3b6-ae52811f4a85.mp4`, 0–13.95 s. It is decoded at 640×360 by `harness.clip()` and played ping-pong as luminance only, as the light behind the moat glass and as floor caustics. It is never seen as a picture.
* No other archive is used. In particular there is no footage of people and none of Buffett.

## Iterations

| version | what I saw | fix |
|---|---|---|
| stills v0 | a pillar slid into the middle of the frame on the last shot | parallax clamped |
| stills v0 | the floor puppet showed only as a block of legs | kneels nearer the wall with the plate held out; bounce light on the wall foot so his upper body reads |
| stills v0 | the window twin was cut up by the lead | visibility tested against lit pieces including their lead |
| stills v0 | the break shot was black | wider framing that takes in the centre lancet's edge; the crack flash now rings |
| v1 (full) | the purple "after" shot was a flat 5 s field | wider, with the moat edge in frame and a deeper move |
| v1 (full) | the hoard shot was 6.6 s of near-static white | bigger travel with pushes; softer highlight shoulder |
| v1 (full) | the file was 26.4 MB | less grain; v2 is 14.2 MB |
| v2 (full, this file) | the purple shot now carries the centre lancet's edge and the hoard shot travels; shots 7–8 are still the darkest 3.7 s | left as is: the darkness is the cut-off; see weak points |

## Honest weak points

* **Dark stretches.** After the moat, the side lancets are at 16% by the film's own rule, so shots 7–8 (147.9–151.7 s) and 12 are dark. They read mostly as lozenges and silhouettes, which is the intent, but they are the likeliest place a viewer drifts.
* **The floor twin** is a chunky profile. At close range his kneeling torso reads as a block rather than a body. The window twin reads better.
* **The faceless icon** is a dark disc. That is safer than the sunglasses-like eyes in the cutting, but a viewer may read it as a hole rather than as "no face".
* **The white robe** stays hot in shots 2 and 9 even with the shoulder.
* **The archive's contribution is subtle**: shimmer and glints. A viewer will not know it is footage, and that is by design under Tekle's rule.
* **Untested by others.** No independent critic has watched this. The verdicts above are the maker's.
