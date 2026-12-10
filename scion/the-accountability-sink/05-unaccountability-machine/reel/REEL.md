# 05 · The Unaccountability Machine: REEL

* **Output.** `reel/out/reel.mp4`: 1280×720, 24 fps, 57.07 s, 14.5 MB.
  * **Audio.** The unaltered master excerpt, 14.40–71.471 s, muxed by `harness.write_reel`. The size pass re-encodes the picture only and stream-copies the AAC.
  * **Rebuild.** `cd reel && python3 -I reel.py` takes about 7 min. The cut list, accents and drip score are written to `out/cuts.json`.
* **Strip.** `reel/reel-strip.jpg` (2 fps). This is the third pass.

## Passage: 14.40 s → 71.471 s (end of master)

The passage runs from "He calls it a sink, 'cause it's like a septic tank" (cue 14.60) to the master's last sample, through every section boundary that `beatgrids.json` gives after 14.77 s:

| span (s) | what happens in the song | what the reel shows |
|---|---|---|
| 14.4–18.1 | quiet sink line (−35.5 dB) | water and drains |
| 18.1 | the beat enters | the machine |
| 28.6–35 | the dense groove | accents |
| 40.38–63.6 | the question block, the loudest section (−14.5 dB) | one cut per line, while the water rises over the picture |
| 64.70 | "Who is responsible…" | the cabinet |
| 65.76 on | the "machine… machine…" tail (−48.6 dB) | the cabinet slit |
| 69.85 | last audible sound | — |
| 71.47 | master ends | black |

The track is 71.5 s long and has no chorus. This is the only 40–60 s stretch that holds both the sink line and the question.

## Ideas fused (picked for the picture, not the diagram)

1. **The sink: IOW:S026 Drip Music × S111** (mutations look I, "the drip homeostat").
   * The plan-view troughs are gone. The lyric is still a drip score: every timed line drops volume, 0.03 + 0.10·(mean RMS of the line).
   * Measured onsets of strength ≥ 0.55 after the tap shot add 0.004 each.
   * The resulting **water level** is a real waterline rising over the full-frame archive. Under it, the picture is refracted by a damped 2-D wave field (320×180) that rings on every drop, then cooled and caustic-lit.
   * Level by moment:
     * 0.29 at 40 s, 0.73 at "Where does it go?";
     * drained by the vortex to 0.07 by 56.9 s;
     * refilling to 0.31 by the cabinet.
   * Real archival water carries the motif: a dripping tap, an empty drain, a tap filling a tin trough, bubbles to a drain, rushing water and sluices.
2. **IOW:S015 Musicolour** (strength 3 in `sweep/05/singles-a.json`).
   * All archive is shown black and white, lit only by six coloured light pools. There is one pool per mel band of the master. Each pool habituates as a leaky integral (τ 6 s), and its output is energy over habituation, capped at 0.85.
   * The pools drift every frame, so even a held shot is never still.
3. **OUL:99-ways-subjective × IOW:S080 Mechanical Turk** (strength 3). "Who is responsible…" is seen from inside the cabinet.
   * 63.51 s: black, with only the door seam as a hairline.
   * At 64.70 the slit opens, and its width tracks the measured cumulative RMS of the line, reaching 0.41 W by 65.76.
   * The operator's hands on a keyset are lit only by the slit and its spill.
   * On each "machine…" echo onset the slit closes a step and the drain's bubbles fill it.
     * 66.281, 66.990, 67.825, 68.232 and 69.474 s.
     * Widths: 0.27 → 0.16 → 0.08 → 0.05 → 0.02.
   * It is shut at 69.85, the last audible sound.

The only text in frame is the lyric of record, "WHERE DOES IT GO?" (cue 54.06).
* It lies in a real sink's basin for 0.8 s and is then swirled into the drain with the picture over 2.2 s.
* There are no labels, HUD, ledger or charts.

## Measured cut times

Onsets come from librosa `onset_detect` (hop 256), with strength normalised to the 99.5th percentile. Every cut is snapped to the strongest onset within ±0.15 s of its target.

* **Cut times (s), with onset strength in brackets.**
  * 14.400 (passage start)
  * 16.881 (0.72)
  * 18.077 (0.36)
  * 20.933 (0.27)
  * 23.081 (0.32)
  * 25.031 (0.57)
  * 27.179 (0.40)
  * 28.584 (0.46)
  * **29.663 (1.21)**
  * **30.557 (1.58)**
  * **31.092 (1.62)**
  * **32.520 (1.68)**
  * **33.948 (1.82)**
  * 35.376 (0.80)
  * 37.175 (0.41)
  * 40.368 (0.61)
  * **42.516 (1.20)**
  * 45.383 (0.86)
  * 46.277 (0.64)
  * 47.694 (0.86)
  * 49.133 (0.70)
  * 50.550 (0.88)
  * 51.989 (0.70)
  * 53.243 (0.73)
  * 53.952 (0.48, the vortex)
  * 56.993 (0.53)
  * 58.596 (0.63)
  * 60.024 (0.57)
  * 61.277 (0.71)
  * 62.520 (0.84)
  * 63.507 (0.30, the cabinet)
  * 66.281 (0.39, echo 1)
* **Accents.** Every onset of strength ≥ 1.0 gives an exposure lift and a 1.5 % micro-push lasting 0.30 s. There are seven: 29.663, 30.557, 31.092, 32.520, 33.948, 42.516 and 59.130.
* **Camera.** Every shot pushes in by about 7 % with a seeded drift, and the frame has gate weave and grain.

## Archive sources

All are from movingimagearchive.com. Every item is a **candidate, rights unchecked**. Hands, machines, maps and water only. The clips live in `reel/out/clips/`, with URLs in `meta.json`.

* **Machines and hands.**
  * fb98eb71 *The Electrician* (1942)
  * 0ad9d726 and 9d994bbe *Speeding Speech* (1950). For 9d994bbe the in-point is 5.3 s, chosen to avoid both the operator's face and an archival clock, which album rule 6 forbids unless it is bound to the master's running time.
  * 51f9f132 *Friendship Seven* (1962)
  * 17f3a803 *Speeding Speech* (1950)
  * 0198608c *Banks and Credits* (1948)
  * a4109b03 and 3784bf3e *Speeding Speech* (1950)
  * ff84179e and b0d2b96c *Story Without End* (1950)
  * c94eee31 *Behind Your Radio Dial* (1947)
  * 6b8a18e6 *Operator Toll Dialing* (1949), 0–1.4 s
  * 4774c7f6 *Bookkeeping and You* (1947), cropped to x ≥ 25 %
  * 5ffb1786 *Speeding Speech*, 0–1.6 s (hands writing a ticket)
  * 302f6306 *Network Broadcasting* (1934), the map only
  * d0544d59 and 42430e14 *Down the Gasoline Trail* (1935)
* **Water.**
  * 093bcd57 *This is Coffee* (1961)
  * 1f2bdd85 *Explosives – Tool for Progress* (1970), the empty drain
  * 6ba0c937 *Zuivel Friesche Coop.* (1923)
  * 7c421a3a *Chevrolet Leader News* (1936)
  * 3b200206 *Water* (1953)
  * b3ef2f32 *Command Performance* (1942), 0–1.4 s (before the man enters)
  * 48efa02c *We Use Power* (1956)
  * 4104a81c *WJR: One of a Kind* (1966)
* **Rejected for faces.** dc312517, f9c1e71d, and 5ffb1786 at 10 s (a profile).
* **Other notes.**
  * No real public statement is quoted on screen.
  * There is no likeness of Buffett.
  * The lyric "Mr. Buffett…" plays over a hand on a keyset.

## Honest weak points

* **Dark stretches.**
  * 63.5–64.7 s is a near-black hairline for 1.2 s. The song drops to −21 dB there, and stillness is the idea, but on a phone it may read as a dropout.
  * 68.3–69.85 s is a very thin slit.
  * 69.85–71.47 s is pure black, while the master is below −70 dB.
* **Resolution.** Most sources are 320×240, upscaled 4×, so the image is soft. Grain and the lighting hide some of this, not all of it.
* **The question block.** The cuts are steady at about 1.4 s, one per line or half-line. It is watchable but somewhat even. The rising waterline is the only escalation, and it is subtle: a cyan band in the lower third.
* **The light.**
  * Musicolour tends towards pink and amber. Overlapping pools wash out to the same warm tone, and individual band colours only read when one band dominates.
  * The habituation logic is not legible as such: it reads as "coloured light".
* **The vortex.** At its peak (about 56.3 s) it becomes an abstract pink spiral for roughly 0.7 s.
  * The type is legible only for about 1 s.
  * The swirl is a warp effect, not fluid simulation.
* **Exposure.** It was set by eye per clip (`GAIN`).
  * 4774c7f6 (about 52 s) is still dark.
  * b3ef2f32 opens almost white.
* **What was dropped.** The homeostat simulation itself (S111 needles and uniselector) is not in frame. Only its descendant survives: the drip score, water level and drain. The ultrastable editor of look D was not used, because its cut placement wasn't musical enough.
* **Clearance.** The Eames *Communications Primer* was tried and removed: its picture was weak and its PD status is unclear. Rights for every clip are unchecked.

## Repair (after the viewer critic's WATCH.json)

The critic called it watchable but lost interest at about 50 s (reel time), where the cabinet slit became a boxed, near-black frame for about 5 s and then 1.9 s of black. The changes below tackle the breach first, then the causes. Reel time = song time − 14.40.

* **Rule 5 breach fixed.** The burned-in "WHERE DOES IT GO?" type has been removed, and `type_plate` and `TYPE` are deleted.
  * The line is now answered by the picture alone: the real sink basin (4104a81c) holds for 0.8 s, then the drain swirls it away.
  * No text is set anywhere in the reel. The only lettering left is incidental archive: the "STORM THREAT" on the map and the lamp-panel labels.
  * No BIBLE exception is needed, so none was added.
* **Root cause of the 50 s loss: the slit concept.** It made the last 6 s depend on a strip 0.02–0.41 W wide, and it opened on a 1.2 s hairline, which was the 0.5 s "black gap".
  * The slit is replaced by an **open cabinet door** (`door_width`, `cabinet_frame`). At the 63.507 cut it already shows 0.62 W of lit hands (fb98eb71, hands lacing relay wiring), so there is no hairline and no gap.
  * It swings to 0.97 W on the measured cumulative RMS of "Who is responsible…" (64.70–65.76).
  * On the measured "machine…" echoes it pulls to a step each time: 0.88, 0.80, 0.74, 0.69 and 0.64. The echoes are at 66.281, 66.990, 67.825, 68.232 and 69.474 s.
  * The echo cut at 66.281 goes to a second hand shot (17f3a803 at 16.8 s: a hand with a ring writing beside a dial telephone).
  * The door leaf is dim wood with spill, not a black box.
  * It goes **hard black, with no grain**, at 69.85 s (reel 55.45), the last audible sound, and stays black to the master's end.
* **Repeated keysets cut to 2.** The two kept are 0198608c (adding machine, 30.56, accent 1.58) and a4109b03 ("Mr. Buffett…", 40.37). The others are replaced by different machinery:
  * 27.18: the lever-key panel and coiled cord (17f3a803 at 21 s).
  * 28.58: the whole relay rack (17f3a803 at 11.3 s).
  * 46.28: a hand on the ticket book (9d994bbe at 0–1.27 s, before the operator's face at 1.5 s).
  * 47.69: a hand sweeping the cable fan (fb98eb71 at 9 s).
  * 50.55: the network map again, now with its line running coast to coast (302f6306 at 9.5 s). This callback to 33.95 escalates the shot and avoids a second lamp-panel shot.
  * 58.60: a piston plunging into the bubbling well (42430e14 at 9.3 s).
  * 62.52: the brimming water channels (3b200206 at 5 s).
  * The old slit shot of a4109b03 is gone too.
* **Muddy shots fixed.**
  * 17–19 s reel: 3b200206 now enters at 3.5 s, past its dark head, with gain 0.85 instead of 0.62. b3ef2f32 gets gain 0.85 to tame its white opening.
  * 21–23 s reel: the dark riveted-panel lever (d0544d59) is swapped for a tap filling a pot (39d31cbb, *This is Coffee* 1961, a new candidate whose rights are unchecked).
  * 42430e14 gets gain 1.15 and 4774c7f6 gets gain 1.9.
* **The waterline now reads as water** (`submerge` rewritten).
  * The flat cyan tint and the uniform pale meniscus hairline are gone.
  * Underwater, the picture is refracted, softened and loses contrast and light with depth, with multiplicative caustics. Its colour comes only from the Musicolour light already on the picture.
  * The surface has a broken specular glint, scaled by the local surface slope and the scene's light, and a darker total-internal-reflection band 2–10 px below it.
  * Above the surface, a refraction lens about 9 px deep lifts the picture behind the meniscus.
* **Not done (optional).** There is no homeostat needle re-centring after each question line. A drawn needle would be an overlay against amendment 2 ("no UI"), and the archive has no real homeostat. The BIBLE's homeostat and vector-HUD apparatus therefore stays absent: the drip-score water level and drain carry the "absorbs every disturbance" thesis.
* **Rights.** Every clip is still a candidate whose rights are unchecked (Rule 4 ledger check outstanding), including the new 39d31cbb.
* **Re-rendered.** The strip `reel/reel-strip.jpg` was made with fps=2 and tile 10x12. The audio is still the unaltered master excerpt, stream-copied.
* **Strip check after the repair** (`reel-strip.jpg`).
  * There is no burned-in type.
  * Keysets appear twice: reel 16 s and 26 s.
  * From reel 49.1 to 55.4 s, lit hands fill 0.62–0.97 of the frame, then the picture is hard black to 57.07 s.
  * The outputs are now `out/reel.mp4` (57.04 s of picture, 57.07 s of AAC) and `out/cuts.json`, which lists the new cuts, the `door_steps` and `hard_black`.
  * The earlier "Honest weak points" about the slit, the hairline and the cyan band no longer apply.
* **Still weak.**
  * 4774c7f6 (reel about 37.6–38.8 s) remains the darkest shot. Its source is a lit typewriter on a black field.
  * b3ef2f32 still opens near-white.
  * 39d31cbb (reel 21 s) rhymes with the opening faucet.
