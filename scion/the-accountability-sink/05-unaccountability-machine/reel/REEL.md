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
