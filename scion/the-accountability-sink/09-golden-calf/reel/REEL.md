# 09 · The Gospel of the Golden Calf: reel

* **File:** `out/reel.mp4`. 1280×720, 24 fps, 59.302 s, 22.6 MB. h264, with the unaltered master excerpt 197.000–256.302 s muxed by `sweep/harness.py: write_reel()`.
* **Strip:** `reel-strip.jpg` (2 fps).
* **Code:**
  * `reel.py`: `OMP_NUM_THREADS=1 python3 reel.py`, about 4 min on 4 cores. Stills: `--still t …`.
  * `calfshape.py`: re-draws the mutations' shard calf at 1280×720.
  * Timing log: `out/reel-timing.json`.
* **Text:** wordless, with no text in frame. The track is instrumental and has no lyric of record.

## Passage: 197.000 → 256.302 s (the master's last sample)
The passage runs from the last 4.7 s of section 8, through the album's only drop (201.665–218.871 s, −26.9 dB), to the full final section and the natural end of the track. The music stops at about 253.3 s and the last audible sound is at 255.211 s (beatgrids). The picture fades over 253.3–255.211 s and stays black to the last sample. This passage holds the BIBLE's defining passage complete, with a loud approach into it and a loud way out.

**Arc.** Exodus 32 runs forward and then back:
1. Fire.
2. The idol comes out of the fire.
3. In the quiet it stands lit by nothing but its own cooling heat and the flashes of the notes.
4. The music returns and the idol blazes.
5. The song takes it back, shard by shard, into the fire.

## Ideas fused (from `../mutations/MUTATIONS.md`; there is no looks/ folder and no sweep/09 singles)
I picked these for their picture, not for their diagram value.

* **MESA:M2 convex-shard calf**, the lead. There are 114 Voronoi shards, each with a convex normal field and a Blinn specular.
* **OUL:le-chant-du-styrene (look C)**, the strongest picture. Real foundry and fire footage plays full-frame. In the calf shots every shard is a thin lens holding an inverted image of the current archive frame, so the idol is literally made of the footage.
* **IOW:S081 Marey plate (look B)**, which carries the quiet section. Light comes only from flashes on measured onsets. Each flash exposes shards in proportion to their resonator ring, so every note lights a different constellation.
  * I added a blackbody cooling glow (white → orange → dull red over about 6.5 s, floor 0.16). Without it the B-look constellation was near-black and unreadable in my first pass.
  * The glow also gives the "lit by nothing" passage something physical: the idol cools on screen.
  * Embers drift off it.
* **IOW:S083 glass-harmonica resonator bank (look A).** There are 114 `iirpeak` bowls at Q 30 on the master, 98–1568 Hz, with tilt compensation. The bank decides three things:
  * the order in which shards fly in (energy 190–199.5 s);
  * which shards flash in the quiet;
  * which shards leave first: at each of 24 onsets ≥ 0.40 in 234.0–246.5 s, the bowls ringing hardest depart.
* **MESA:M4 Mœbius/Otomo light trails** run behind the blazing calf. They are the archive frame's highlights smeared horizontally, plus a field of speed lines whose gain is RMS plus onset.

Look A's ledger strip and every other label were dropped.

## Measured cuts (librosa onset_detect on `.masters/09.ogg`, hop 512; strength normalised to the track max)
Each cut is snapped to the nearest onset with strength ≥ 0.40 within ±0.35 s of a target on the 2-beat grid.

| cut (s) | shot |
|---|---|
| 197.000 | lava fountain (full frame), with shards streaking in |
| 198.530 | ladle pour (full) |
| 199.620 | calf assembles over the lava flow. Shards land white-hot at 197.25–200.18 s, snapped to onsets ≥ 0.25 |
| 201.665 | section boundary (drop): the footage goes out and the calf cools. 36 flash onsets ≥ 0.30 fall in 201.665–218.43 s. The camera pushes from 1.05× to 1.6× |
| 218.430 | ignition. This is the strongest onset of the return, 0.87, which falls 0.44 s before the 218.871 s section boundary. Two frames of over-exposure |
| 220.357 | horse statue (full) |
| 221.449 | calf, close |
| 223.631 | sparks pour (full) |
| 224.723 | calf over the money melt |
| 226.348 | ladle pour (full) |
| 227.718 | money melt (full) |
| 229.088 | calf over the banknote conveyor |
| 232.083 | horse statue (full) |
| 232.896 | calf, dissolution begins (first departure at the 234.266 s onset) |
| 240.536 | calf, second angle, as the fire shows through |
| 247.084 | lava fountain (full) at 0.85× speed, then the fade |

**Within-shot accents:**
* The camera kicks on onsets ≥ 0.45 (τ 0.12 s).
* The specular gain follows the onset envelope.
* Footage brightness pulses on onsets ≥ 0.4.

## Archive (candidate, rights unchecked; via `harness.clip`/`search`; the 4:3-in-16:9 files go through a local pillarbox-crop copy of `clip`)
| key | id | title | year |
|---|---|---|---|
| lava_fountain | ff6c70ce | Lava Fountain 1 | 1955 |
| lava_flow | 1d223dcf | Lava Flow – Night 2 | 1955 |
| money_melt | a24f8930 | The Money Story | 2000 |
| sparks_pour | 98bec736 | Master Hands | c.1936 |
| ladle_pour | 21b10200 | Why Study Science? (from 10.6 s) | 1955 |
| horse_statue | 7a360aa1 | Wording standbeeld van stadhouder Willem III | 1921 |
| banknotes | f221f77a | Inside the Fed (lens/background only) | 1994 |

* URLs are in `out/live-extra.json` and `archive/live.json`.
* Workers seen in *Master Hands* are silhouettes from a public industrial film and are not used as satire.
* No real person's likeness is synthesised, and there are no documents or quotations.

## Honest weak points
* **The quiet section is dark.** Mean luma is about 6–15/255 over 208–217 s. The calf reads in the strip, but a dim screen or heavy compression may lose it. It is also 16.8 s of one slowly pushing shot. That is deliberate, but it is the place a viewer may drift.
* **Rigid calf.** It is a rigid emblem: it does not walk or breathe. In the blaze shots only the light, the lens images, the trails and the camera move.
* **Upscaled archive.** Three sources are 320×240 upscaled 4×. The gold grade and bloom hide this, but the lava and money shots are soft.
* **Zoomed shards soften.** Shards are rasterised at 1280×720 and then camera-zoomed, so they go soft at 1.6–1.7×.
* **Banknote footage.** Only the reflections show the banknotes. As a full-frame shot it read as muddy and was cut.
* **Mechanisms are not visible.** The resonance logic (which shard flashes or leaves) is real but not perceptible as such. A viewer sees "random" order.
* **No independent critic** has watched this.
