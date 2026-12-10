# 04 · The Oracle's Moat: look test

Lead **MESA:M1** (Afewerk Tekle lineage, leaded-light monumental glass). Support **PAE:002** (Lotte Reiniger lineage, articulated shadow theatre) and **PAE:005** (Yuri Norstein lineage, atmospheric multiplane). Regime: **Mutualism**. Apparatus: **backlit leaded glass & shadow play**. The swarm names are lineages. They are not claims that these artists made or endorsed anything here.

* **Rebuild:** run `python3 -I src/looks.py` from `04-oracles-moat/`. It writes:
  * `looks/test-sheet.jpg` (4 looks × 3 moments)
  * `looks/motion-test.mp4` (look A, 141.30–153.30 s, 960×540, 24 fps, with the master excerpt)
  * `looks/motion-test-C.mp4` (look C, same window, an extra)
  * `looks/measurements.json`

  The first run caches a mel spectrogram of the master in `out/mel16.npy`. A full run takes about 2.3 min with 2 processes.
* **Code (`src/`):**
  * `glass.py`: the cutting. This is the only place glass is made: 412 pieces, seed 4.
  * `puppets.py`: the hinged rigs and the exposure-sheet sampler.
  * `timeline.py`: word-locked events, the light timeline, the break schedule and the puppet stage.
  * `common.py`: the mutualism fixed point, bloom, stone and the fallen light.
  * `look_a.py` … `look_d.py`: one renderer per look.
  * `looks.py`: the sheet, the motion tests and the measurements.
* **Archive:** none, by design (see "Why no archive" below).

## The three moments (same for every look)

| moment | t (s) | lyric of record | timing source |
|---|---|---|---|
| M1 the struck light | 28.60 | ("…this night thy soul shall be required of thee!") | ASR word "soul" 28.26 s +0.34. cues.json merges this shout into the 25.54 s line; the ASR words put it at 27.56–29.92 s |
| M2 **the moat (defining)** | 145.34 | "And whether the kingdom of God had a defensible economic moat." | ASR word "moat" 145.12 s +0.22 (ASR spells it "mode.") |
| M3 the last light | 192.62 | "Just the little house." | ASR word "house" 192.52 s +0.10 |

Every light event is an ASR word onset or a beat:

| event | time |
|---|---|
| the lancets light in turn on "This" / "song" / "YouTube" | 0.86 / 2.02 / 3.82 s |
| big-barn glass lights on "bigger" | 23.70 s |
| struck light on "this (night)", left lancet dies "night"→"thee" | 27.56 s; 27.74→29.92 s |
| relit on "Everybody relax, this a barn" | 38.16 s |
| torch pose "oracle"→"youth" | 59.28→66.56 s |
| GIVE pose lured on "kingdom" | 143.00 s |
| moat floods "defensible"→"moat" | 144.16→145.12 s |
| headstone lit on "This (a grave)" | 146.96 s |
| the breaking, ≤3 pieces per beat, from "Everybody relax, this how you save" to the last audible sound | 147.92 s → 204.43 s |

I set the 0.34 / 0.22 / 0.10 s offsets myself so that each cell shows the result of its word. They are the only hand choices.

## Swarm reading

**MESA:M1, Tekle (lead).**
* **Theorem:** "Make a fixed window perform. The glass is cut once and never moves; the drama is carried by light passing through it … Lead is drawing, not support."
* **Hard proof:** "A figure in a fixed window becomes a moving figure without any piece of glass moving … then the figure breaks: pieces go dark one by one and their light lies at the foot of the window in the colours that broke them."
* **Taken:**
  * The cutting is a fixed label map with provenance per piece (region, replacement bits, lancet, colour).
  * The backlight is a field over window and time: dawn → struck → last light.
  * There is a then/now/after triptych.
  * Calligraphic lead does the drawing: robe folds, brows and nose are lead, not paint.
  * The icon figure has large eyes, a white shamma and a tibeb border.
  * The figure moves by **replacement profiles cut into the glass**. The arms exist in three poses, hoard, torch and give, and light chooses between them.
  * The breaking is staged literally. Every broken piece deposits a lozenge of its own colour on the floor.
  * From §6: "let two or three pieces carry each move". This is now a measured cap of 3 per beat.
* **Refused:** the bell-and-choir composer, because the song is unaltered. Look D reverses that role instead: the master becomes the light source.

**PAE:002, Reiniger (support).** What it changes: **who acts in front of the glass, and how they move.**
* **Theorem:** "Make emotional action legible through contour, positive/negative space and precisely limited articulation."
* **Hard proof:** "A small figure climbs a gate, hesitates, offers a hand to another figure, then chooses whether to let go."
* **Taken:**
  * Pinned FK rigs with joint limits and a pin disc at every joint, so limbs cannot detach.
  * Stance feet are pinned to contact planes (the sill, the floor).
  * Hands have a separate, splayed thumb.
  * The animation is an exposure sheet sampled at 12 fps.
* **The proof scene** is restaged as the defining passage. The poor man walks to the moat edge and offers his plate toward the icon ("kingdom"). He hesitates ("defensible"). When the ring closes ("moat") his glass is cut off and he is erased piece by piece. He re-enters at the foot, kneeling in the fallen light. The gate becomes the near plane of look C.
* **Refused:** a gesture animator's freedom. Puppets never move at 24 fps, and no blur.

**PAE:005, Norstein (support).** What it changes: **depth and attention.**
* **Theorem:** "Make depth, obscurity, and reveal carry emotional information … focus, parallax, and occlusion become dramatic events."
* **Hard proof:** "A figure follows a light through three foreground occluders into fog, momentarily loses its position, and finds a nearer hand."
* **Taken:**
  * In look B: z-planes (10 / 6 / 1.6 m), parallax by 1/z, and a non-uniform drifting fog field that carries the shafts.
  * Also in B, a focus schedule that racks to the glass on "defensible…moat", so the puppet "loses its position" exactly as the moat closes.
  * In look C, the parallax as a per-pinhole depth term, and an attention target: the pinholes look at whoever is acting.
* **Refused:** the "nearer hand" resolution. In this song nobody is found; the light goes to the floor instead.

**Thesis (from BIBLE, kept).** A radio play staged as a church window that never moves. **Bland if** the glass animates, or if the puppets are just stickers on a pretty window.

**Why no archive.** I kept the BIBLE's plan. The theorem is "nothing moves that glass could not". Moving-image footage inside a leaded window would make the glass "play film", which is exactly what Tekle forbids. Look C finds the honest version of that wish: the moving image is produced by optics through fixed glass, not pasted into it.

## The looks

### A · The Mutual Window (`look_a.py`)

* **Mechanism:**
  * A frontal triptych.
  * Per-piece gain comes from the light timeline, times a scalar backlight field, times a fixed seedy-glass texture.
  * Hinged silhouette puppets stand in front of the glass.
  * Broken pieces drop their light on the floor.
* **Regime made literal: a fixed point of two maps** (`common.couple`).
  * Window → puppet: a puppet pixel is drawn only over glass whose gain is ≥ 0.22. Over dark glass, stone or lead the puppet does not exist.
  * Puppet → window: pieces covered by the visible puppet are warmed (+0.30). The warmth flows piece to piece along the puppet's own body, but never into dead glass (< 0.06).
  * Iteration: `L_{k+1} = Seeds ∪ (Touch ∩ Adj(L_k)) \ Dead`, run to stability (max 5 iterations in the motion test).
  * Consequence: the moat does not just darken glass. It **removes the poor man from the world**, piece by piece. On the floor he is visible only inside the fallen light.
* **Genome:** LIT 0.22, DEAD 0.06, HALO 0.30; inactive pose 0.30; moat water 1.25× → 0.02 after flood; side cut-off to 16% within 0.14 s + 0.30 s × distance; break flare 1.5 for 0.09 s, then 0.012; 3 pieces per beat; deposit lozenge superellipse p=1.4.
* **Risks:**
  * At phone size the puppets are small against a 55%-width window.
  * The ghost (inactive) arm poses read as clutter until a viewer learns the rule.
  * The icon's eyes are outlined by thick lead and can read as spectacles. That is a likeness hazard, so I re-cut the iris smaller. I cannot judge it myself.

### B · The Nave in Fog (`look_b.py`)

* **Mechanism:**
  * A multiplane stack under a drifting camera (60 px sinusoid, 47 s period).
  * The window plane is at z=10 and zoomed 0.8.
  * Light shafts: the glass emission is zoom-blurred toward the camera and multiplied by a two-octave drifting fog field that is denser low.
  * The window is thrown onto the floor by one homography (the pool, with the image of the window in it).
  * Puppets on z=6 stand in that pool and cast shadows toward the camera.
  * Two near pillars and a lamp chain are at z=1.6, heavily defocused.
  * The focus schedule racks from the puppet plane to the glass over "defensible…moat" and back on "grave".
* **Regime:**
  * Optical: puppet alpha = luminance of whatever light is behind it.
  * Coupled: the same fixed point runs on the puppet's projection onto the glass.
* **Risks:** everything blurs. In the dark M3 the look is mostly fog and colour. It is the least faithful to Tekle's "read at cathedral distance", and the most Norstein. The floor shadow of the puppets is a crude flipped mask.

### C · The Pinhole Window (`look_c.py`). The one I believe is new.

* **Mechanism:** the shadow theatre is **behind** the glass, and **every leaded piece is its own pinhole lens**. A pixel `p` in piece `i` (centre `c_i`) sees stage plane `k` at
  `s_k = S0 + a_k (c_i − C0 − v) − M (p − c_i)`
  with M = 4.2 (inverted, minified), depth parallax a = 0.10 / 0.30 / 0.55 (far skyline of barns and silos, puppets, Reiniger's gate), and S0 = the acting puppet (Norstein's attention).
  * Each lit piece shows the **whole play upside down in its own colour**, with lens fall-off to its lead (vignette 0.6). The window becomes 412 cameras.
  * The glass never moves. The image inside it moves because the light passing through it carries an image. That is Tekle's rule taken literally: "the drama is carried by light passing through it".
  * In `motion-test-C.mp4` the viewer offset `v` sways ±55 px, and the near and far planes slide differently in every piece. It is a static light field cut in lead.
* **Regime:** dark glass is a **closed pinhole**, so the play cannot be seen through it. The glass is warmed only where a pinhole is looking at a puppet. The moat literally blinds the ring of glass, and the cut-off lancets go blind.
* **Why new (claim: unknown/perceptual, not verified by a search).**
  * I know of leaded windows, camera obscuras, lenslet light-field displays and shadow theatre.
  * I know of no work that treats each came-bounded piece of a stained-glass window as an independent pinhole onto a live shadow play behind it. In this look the window's pictorial cutting (icon, barn, grave) and a second, moving picture (the play, ×412, inverted) coexist in the same glass.
* **Risks:** at sheet size, the 400 tiny inverted figures read as texture ("drips", "little trees"). They read as figures only at full size or in motion. The look also competes with the icon's legibility.

### D · The Voice-Lit Window (`look_d.py`)

* **Mechanism:** no puppets.
  * Each piece is assigned one of 16 mel bands by height: bass at the sill, air at the apex.
  * Its light is that band's energy in the unaltered master, delayed by height (0.5 s per window-height, so sound climbs the window).
  * The light is **sampled and held on the beat** and approached with a 0.12 s thermal lag, a lamp rather than an LED.
  * Only energy above a band floor becomes light, so the window shows horizontal registers.
  * The moat is a gate: on "moat" the side lancets go deaf.
  * Pieces break on the same schedule as A.
  * Pose choice still uses the timeline, so D is not script-free.
* **Regime:** voice and glass. A piece is lit only while its band sounds, and a sound is seen only through glass still whole.
* **Risk:** this is exactly the "cheap LED sign" MESA:M1 §6 warns about. Beat-hold and lag are the mitigation. Untested by a viewer.

## Pick: **A**, with C as the second act

A is the only look in which the defining passage *acts*:
1. attention: the poor man walks to the moat edge;
2. intention: he offers the plate on "kingdom", and the icon's GIVE pose is lured half-lit;
3. resistance: "defensible", the GIVE glass goes dark;
4. changed state: on "moat" the ring closes, his glass is cut off, and the fixed point erases him.

The figures stay dignified and readable with colour removed. The lead holds at low light (lead 0.06 grey against dead glass at 0.012).

C is the image nobody has seen. I would use it for "Everybody relax, this a will / this is Bill", where one gesture multiplied 400 times is the point. I would not use it for the moat, where legibility matters most.

## Measured invariants (`looks/measurements.json`)

| invariant | value | label |
|---|---|---|
| **Mutualism: a puppet never appears over unlit glass.** Motion test A, 288 frames: the frame is compared with a twin rendered with identical light but no occlusion. Over the 100 943 puppet pixels lying on unlit glass, the max 8-bit difference is **0**. Over the 277 779 puppet pixels on lit glass, the mean difference is **138** (the puppet is there) | 0 / 138 | measured |
| **The glass never moves.** Lead pixels in every motion-test-A frame are identical to frame 0: max diff **0**. Label-map md5 `f1855b60…` from one cutting | 0 | measured (lead); structural (label map) |
| **"Two or three pieces carry each move."** Max pieces breaking in any beat interval: **3** (364 breaks, 147.92–204.6 s) | 3 | measured on the schedule |
| The moat closes on the word | ring floods 144.18 → 145.10 s; ASR "moat" 145.12 s | measured on the schedule |
| Last piece dark vs last audible sound | 204.63 s vs 204.43 s. Black only at the master's last sample, 206.29 s | measured |
| Fixed point converges | ≤ 5 iterations per frame | measured |
| Limbs cannot detach; support foot stays on its contact plane | FK + pin discs; stance foot solved to contact y | structural |
| A viewer reads the poor man's offer, hesitation and erasure without words. The pinhole figures in C read as figures. The icon has dignity, not spectacles. D does not read as a VU meter | — | **perceptual, untested** |

## Honesty

* **No independent critic was run.** I had no means to spawn one from this session. All three swarm prompts require one. The verdicts above are the builder's, which the doctrine says cannot approve. Next step: a fresh critic who watches `motion-test.mp4` at normal speed first.
* I read the sheet myself and fixed what I saw:
  * spectacle-like eyes (re-cut, partly fixed);
  * an unreadable Hand of God (redrawn);
  * a near-black M3 (moved from the piano tail to "house");
  * a C that looked like A (switched to whole-play pinholes);
  * a D that looked like A (thresholded into registers);
  * labels overflowing their cells.
* Timing rests on ASR alignment. The ASR hears "moat" as "mode" and "this a grave" as "This is great". The words are the right ones; the onsets are as aligned.
* The puppets are emblematic Reiniger profiles (a cap, a tall hat). There is no likeness of any real person. No real statements are quoted on screen, and there is no on-screen text in the frames.

## Source ledger

No archive shots used. Every pixel is generated by `src/` (fonts: DejaVu, sheet labels only). Audio: `.masters/04.ogg`, excerpt 141.30–153.30 s, unaltered, AAC-encoded once.
