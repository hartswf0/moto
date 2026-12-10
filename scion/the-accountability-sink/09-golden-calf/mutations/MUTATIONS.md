# 09 · The Gospel of the Golden Calf: mutation layer

This is the second, experimental layer. It sits beside `../looks/` (the first-layer look sheet) and does not touch it.
The lead swarm stays **MESA:M2** (Lucasfilm 1985 convex-shard CG). The assigned supports (IOW:S020 Synchromy, MESA:M4 Mœbius/Otomo) are still used, and each look below adds one new graft. The swarm names are lineages. They do not claim that Franklin, Marey, Resnais or Queneau made or endorsed anything here.

* **Sheet:** `mutation-sheet.jpg` shows 3 looks × the same 3 measured moments, each labelled with graft id and primitive.
* **Motion test:** `mutation-test.mp4` is look **B** on 199.0–211.0 s (12.0 s, 960×540, 24 fps, h264 + AAC). It is muxed with the master excerpt `-ss 199 -t 12` of `.masters/09.ogg`. The music is unaltered and encoded once.
* **Rebuild** (from `mutations/`, single process, `OMP_NUM_THREADS=1`):
  ```
  python3 -I src/search_archive.py      # CLIP ranking of the offline index -> out/archive_rank.json
  python3 -I src/analyze.py             # onsets, RMS, 87-bowl resonator bank -> out/analysis.npz (≈15 s)
  python3 -I src/mutations.py all       # sheet + test (look B) + measure -> out/measure.json (≈30 s)
  ```
  The archive clips are curl-downloaded into `out/clips/` (see the ledger). The grafted prompts were copied verbatim by `src/graft_swarms.py`.

## 1 · Grafts (why these three, and what each one breaks open)

| graft | family | distance from the film | short quote | what it forces |
|---|---|---|---|---|
| **IOW:S083 Glass Harmonica** (Franklin, 1761) | physical instrument | This is a real material-sound machine, not cinema. | "Explore a glass-harmonica-like synthesis model grounded in resonant material and gesture." Atomic state: "bowl geometry, pitch, contact, rotation, resonance, audio stem." Product: "A parameterized resonant-instrument simulator." | The BIBLE asked for "a shard locks in only when its frequency matches the calf's" and left it as a sentence. Here every shard is a glass bowl with a pitch, and a resonator filter decides whether it comes home. Resonance becomes the solver. |
| **IOW:S081 Chronophotographic gun** (Marey, 1882) | scientific instrument | This is a physiology lab apparatus, far from the 1985 CG register. | "Investigate sampling of moving bodies into discrete frames without confusing temporal sampling with motion itself." Open question: "Which movement components alias at twelve exposures per second?" | It replaces M4's "light trails" with a physical exposure model: one fixed plate, a 12 Hz shutter and a flash. The idol becomes something seen only in samples. It also carries the album motif from film 12: *the press flash that never shows the man.* |
| **OUL:le-chant-du-styrene** (Resnais/Queneau, 1958) | literary constraint (Oulipo) | This is verse-and-process documentary, a constraint from literature. | "Hold a product long enough to make its shape familiar, then cut to the process or negative form that explains how it came into being." Fixture: "[finish, raw_stock, casting] fails under the same direct-edge rule." | Exodus 32 is a manufacturing account ("I cast it into the fire, and there came out this calf"). The graft turns the idol into a reverse tour of real foundry footage, cut on a metrical rule. |

Considered and refused: IOW:S108 Magnet TV (a field distortion would duplicate the refraction we already have), IOW:S047 Jacquard loom (a strong ledger idea, but the strip ledger already lives in look A), and IOW:S184 Harris Matrix (already used elsewhere on the album).

## 2 · The three looks

All three share the M2 shard model (`src/calf.py`). A calf emblem drawn in code (an object, not a likeness) is cut into 87 Voronoi shards with 3 Lloyd steps per body part, ordered along the parts (the M2 repair: "order the shards along the armour, not the bones"). Each shard is *slightly convex*: its normal field is `n = normalize(tilt + k·(p−c)/r, 1)` with k ∈ [0.25, 0.45], so every shard catches its own highlight (M2's "highlights are per shard, not a sheen"). The specular is a separate Blinn pass. The rack focus is one computed event at the drop (201.665 s, plate blur 0 → 6 px in 1.2 s). Stochastic motion blur uses 3 jittered sub-frames over a 180° shutter (A).
All three also share **one common source** (IOW:S020 Synchromy). An 87-bowl resonator bank is computed once from the master, and it drives A's lock-in, B's flash subsets and C's lens power. No look uses a hand-keyed cue.

### A · ARMONICA: MESA:M2 × IOW:S083 Glass Harmonica. *Resonance as the solver*
* **Mechanism.** Each shard is a bowl. Its pitch is set by its size, the way a smaller bowl sings higher (rank by area onto G2–G6, 98–1568 Hz, log spaced and deliberately **not** tuned to equal temperament). Its excitation is the master filtered through a `scipy.signal.iirpeak` resonator (Q = 30) at that pitch, with the RMS envelope taken at 24 fps. Sensitivity is tilt-compensated by a log-log fit, so low bowls do not win just by being low. The absorbed energy W_i(t) = ∫e_i² dt pulls the shard from a slow orbit (radius 260–640 px) home to the calf: `pos = home + orbit·(1−smoothstep(W/θ))^1.5`. A ringing bowl vibrates (2.5 px · e · sin 2πf t, which is deliberately aliased at 24 fps) and its specular rises (0.25 + 1.2·e). Bowls whose pitch the track never plays **never come home**.
* **Regime made literal.** Resonance is the filter. A shard joins the idol only when the song sounds its frequency.
* **Album motif (03 · the paper strip as ledger).** A cream strip at the foot of the frame runs at 40 px/s, bound to running time ("now" at x = 880, mm:ss marks every 5 s). Every lock-in is printed as a red tick whose height is the bowl's pitch, and the summed ring is inked as a kymograph trace. The ledger records who joined the idol, and when.
* **Genome.** `Q=30, f_lo=98, f_hi=1568, lock_quantile=0.15 (θ = 11.13), scatter_r=(260,640), ring_px=2.5, subframes=3, shutter=0.5`.
* **Risks.** At 0:39 only 6/87 bowls are home, so the image is confetti. The calf exists only after 2:30 (median lock 155.6 s). The ledger text is tiny at 960×540.

### B · MAREY PLATE: MESA:M2 × IOW:S081 Chronophotographic gun. *Picked for the motion test*
* **Mechanism.** The calf is a keyed skeleton. A dope sheet of 4 leg keys (contact 22°, passing 4°, contact −20°, passing 2°) is Catmull-Rom in-betweened, with a diagonal gait. The body drops on contact (weight before step), and the gait is entrained to the beat grid at 1 cycle per 2 beats. The calf walks the plain at 110 px/s and is keyed to halt at frame centre on the drop (0.5 s ease). The **camera is a Marey gun**: a 12 Hz shutter under daylight key, plus a press flash on every measured onset (onset strength ≥ 0.30). Both expose **one fixed plate** that integrates exposures and fades with τ = 0.8 s (a digital stand-in for M4's trails "that persist for a fraction of a second").
* **The flash never shows the body.** Each exposure computes **only the specular pass** (p = 500 for the flash on the lens axis, 120 for the key). The beauty pass is never computed in this look. While the calf walks, the plate holds streaked chronophotographic trails. When it stops, the daylight goes out with the drop (the BIBLE's "lit by nothing"), and only the flash remains.
* **Regime made literal.** A flash exposes each shard in proportion to its bowl's ring at that instant (`gain·(0.15 + e_i)`). Every note of the quiet passage therefore photographs a *different* constellation of the idol, namely the shards that resonate with that note.
* **Album motif (12 · the press flash that never shows the man).** This is the mechanism itself. 39 flashes fire in the quiet section and the body is never on the plate.
* **Genome.** `marey_hz=12, marey_tau=0.8, flash_min=0.30, flash gain 3.0·onset, key gain 0.12·daylight(t), gait_beats=2, walk_px_s=110, keys=[22,4,−20,2]°`.
* **Risks.** While walking, the 12 Hz key exposures smear into horizontal streaks (B1 and B2 read alike), and the leg keys barely read. In the quiet, the calf is a sparse constellation that a viewer may not read as a calf without the walking prelude.

### C · STYRENE TOUR: MESA:M2 × OUL:le-chant-du-styrene
* **Mechanism.** This is a data-driven edit of real archive footage. CLIP ViT-B-32 (laion2b_s34b_b79k) ranks the 15,149-clip offline index against one query per process step (`out/archive_rank.json`). The edit runs the **reverse tour** finish → mold → pour → stock: a 1921 equestrian statue being made, *Master Hands* mould work, a molten steel pour, and banknotes on a Federal Reserve conveyor (the raw stock of this album's idol is money, not Aaron's earrings). The **metre** is the instrumental analogue of the alexandrine: 12-beat lines with a caesura after 6, so a cut lands on every hemistich and every second cut sits *on the caesura*. Each beatgrid section restarts the tour at "finish". The 9 section boundaries that fall off the 12-beat line are the cuts that run *against* the caesura (the prompt's "one cut on a caesura and one against it"). A step resumes its shot where its last visit left off, so footage never repeats verbatim.
* **Optics.** Each shard is a **thin convex lens looking at a distant plate**. Like a fly's eye, it forms its own small, inverted image of the *whole* archive frame (sample = centre + local·k, k = −0.55·W/2r), with a prism offset from the shard's normal. Behind the calf the same frame is the painted plate (toned, dimmed, blurred, with the rack at the drop).
* **Regime made literal.** A ringing bowl is a stronger lens: its image grows by up to 40% with e_i, so the idol's eyes swell on the notes.
* **Genome.** `lens_cover=0.55, prism=14, hemistich_beats=6, tour=[(finish,762a66c8,12.0s),(mold,60a7358b,2.0s),(pour,1fabd60a,1.5s),(stock,f221f77a,3.0s)]`.
* **Risks.** At 960×540 the 87 inverted images read as gold texture before they read as statues. The 4-dot tour indicator is the only legend. Statue workers of 1921 are visible in the plate (public industrial film, not used as satire).

### Never seen (my claim, unverified against the whole literature)
Look B: a chronophotographic plate of a CG idol on which **each press flash records only the facets that resonate with the note that fired it**, so the music decides which pieces of the idol a photograph can see, and no exposure ever contains the body. I know of no Marey reconstruction, glass-CG piece or music video that couples the exposure *set* to a resonator bank on the soundtrack.

## 3 · Measured invariant and what is only perceptual (`out/measure.json`)

**Primary invariant (B): picture locked to the master, tested after encoding (S020's "test timing after encoding").** I decoded `mutation-test.mp4` and found the frame of maximum plate-luminance rise within ±3 frames of each measured onset that has gain ≥ 0.30.
* For **isolated flashes** (no other flash within 4 frames): **13/13 at 0 frames error**. *Measured.*
* For all 22 flashes in the window: 19 at 0 frames, and 3 at ±2–3 frames. All three are onset pairs closer than 4 frames, where the window catches the stronger neighbour. *Measured; the metric's limit, not drift.*
* **The body is never shown:** after the drop, the mean fraction of silhouette pixels above 0.25 luminance on the held calf is median **3.7%**, max **4.9%**. *Measured.* The beauty pass is never computed in B. *Structural.*
* **Resonant subsets:** the 39 quiet-section flashes expose different shard sets, with median Jaccard **0.27** between consecutive flashes. *Measured.*

**Resonance (A).**
* 74/87 bowls are home by the drop, 3 never lock, and the median lock time is 155.6 s. *Measured; θ is a tuned genome value.*
* The energy a bowl absorbs correlates with the master's chroma of its pitch class: Spearman **ρ = 0.54, p = 5×10⁻⁸**. *Measured.*
* Correlation with how close the bowl sits to an equal-tempered pitch is weak (ρ = 0.19, p = 0.085). *Measured.* So at Q = 30 (bandwidth ≈ 58 cents), what brings a bowl home is the pitch class, not fine tuning. The "detuned bowl stays out" story is only partly true.

**Tour (C).**
* 84 hemistichs, 0 reverse-edge violations, 24 tour restarts, 40 cuts on a caesura, 9 section cuts off the 12-beat line. *Measured.*
* The prompt's fixture passes: [finish, mold, pour, raw_stock] is accepted and [finish, raw_stock, …] is rejected. *Structural.*

**Only perceptual (not yet judged by an independent critic):**
* whether B's quiet constellations read as *the calf* rather than stars;
* whether A's assembly reads as attraction rather than drift;
* whether C's fly's-eye statues are legible;
* whether anything here "looks like it could break" (the M2 bar).

No independent critic has watched these. **Status: inconclusive.**

## 4 · Moments (measured; the track is instrumental, so there is no lyric)
| cell | t (s) | how chosen |
|---|---|---|
| 1 | 39.265 | strongest onset in the first 2.5 s of section 2 (37.895 s) |
| 2 | 172.896 | strongest onset in section 8 (144.846–201.665 s) |
| 3 (defining) | 205.334 | strongest onset 2.5–5 s into the quiet section (201.665–218.871 s, −26.9 dB) |

Measured fact against the BIBLE: the "quiet" passage is not silence. It is a gated, sparse section (frame RMS swings 0.002–0.24) with 39 onsets ≥ 0.30. That is why B can make it *flash-lit only*, instead of dark.

## 5 · Source ledger (rights: **candidate, unchecked**)
| id | title | year | in–out (s, in source) | used at (clip-relative s) | url |
|---|---|---|---|---|---|
| 762a66c8-058a-55ce-96be-4fff9fa18da9 | Wording standbeeld van stadhouder Willem III | 1921 | 120.56–146.80 | C1 23.1; C2 68.44 mod 26.0 = 16.4 | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/wording-standbeeld-van-stadhouder-willem-iii/clips/0000120560-0000146800.mp4 |
| 60a7358b-45a7-53d9-9bf4-6c092398ac18 | Master Hands | (1936, per sibling record) | 1118.42–1129.21 | C3 60.29 mod 10.6 = 7.3 | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/master-hands/clips/0001118420-0001129210.mp4 |
| 1fabd60a-0b0c-5b83-9fce-d3dd3917041a | Industries of the United States: Steel – The Hardest Metal in the World | unknown | 107.508–116.183 | tour step "pour" (not in a sheet cell) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/27ef3310-afce-57e9-a917-3a561b320d90/v4-conditional-luna-1/clips/1fabd60a-0b0c-5b83-9fce-d3dd3917041a.mp4 |
| f221f77a-fc74-5c85-b2cb-134450db29f8 | Inside the Fed | 1994 | 231.198–241.575 | tour step "stock" (not in a sheet cell) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/5b892d7d-b03e-58e2-93e7-9d66c71e2a58/v4-conditional-luna-1/clips/f221f77a-fc74-5c85-b2cb-134450db29f8.mp4 |

These four were downloaded and inspected but not used: 3d27d6ad (statue, alt), 4cadfaf7 (Master Hands), d063a209 (Master Hands pour), 6336a6b4 (Alaska's Silver Millions). No home movies were used: the BIBLE's Medicus World's Fair reels were refused for look C because they are private amateur footage. No real person's likeness is synthesised, and there is no on-screen text in any frame except the ledger's own timestamps.

Grafted prompts copied verbatim: `swarms/IOW_S083.md`, `swarms/IOW_S081.md`, `swarms/OUL_le-chant-du-styrene.md`.
