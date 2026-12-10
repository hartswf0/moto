# 10 · The Unaccountability Machine (1): REEL

* **File:** `reel/out/reel.mp4`. It runs 57.54 s at 1280×720 and 24 fps, H.264 at about 2.9 Mb/s, and is 22.8 MB.
* **Audio:** the unaltered master excerpt, muxed by `harness.write_reel`. The size-cap re-encode stream-copies the AAC, so the audio is untouched.
* **Code:** `reel/reel.py` (renders the reel) and `reel/measure.py` (measures the master).
* **Check strip:** `reel/reel-strip.jpg` (2 fps).

## Passage: 187.695 → 245.234 s (the epitaph passage)

Both ends sit on measured onsets: 187.695 s has strength 0.95 and 245.234 s has 0.59. The excerpt runs from the "(This-this a sink!)" tail through the epitaph section and into the groove that follows it:

1. "What should we write? 'Great Investor'? 'Financial Innovator'? 'Legendary Capital Allocator'?"
2. "No."
3. The album's quiet trough, measured at −40 to −49 dB from 211 to 215 s: "After studying your entire organizational configuration… a more accurate inscription".
4. "Here lies…" three times.
5. "Ev-ev-everybody needs a puppet show".
6. 22 s of full-level groove (−12 to −18 dB).

The arc is loud flattery, then silence, then three blows, then the show. It is the film's defining passage, and it has the best arc in the track.

## Ideas fused (picked for the picture, not the diagram)

1. **Look C, Gilliam archive cut-out → the strung puppet theatre** (LOOKS.md, plus the 1939 Medicus puppet stage the look test already found). There are no maquette diagrams. Real 1939 World's Fair marionettes play as footage:
   * the orange Pegasus stage;
   * the curtained stage;
   * the "Seven Ages of Man" giant figures hung on a building façade on converging strings. This is the maquette idea found in the archive: an organisation whose figures all hang from one rig.

   These are intercut with 1937 machine footage (*Precisely So*, *Master Hands*). The machine keeps running under the show ("the machine remained the same").
2. **The empty inscription.** This takes the PAE:016 JibJab recasting (strength 2) and the IOW:S096 / ALL:089 empty-name slot (ALL:089 is strength 3). The lyric of record is set as the image itself, cut into stone:
   * The three proposed epitaphs arrive as **gilt letters** on the ASR word starts. A glint sweeps across them on each measured onset.
   * At "No." the gilt is **scraped off** left to right in a burst of gold dust.
   * In the quiet, the stone keeps a smeared residue of all three flatteries while the raking light rises.
   * On each "Here lies" a bare V-cut **HERE LIES** strikes in with a flash, chips and a camera shake. Under it is a scored, empty name line: the name is never written.
   * The last image is that stone lit by the puppet show: the Pegasus stage footage is multiplied into the polished face, and the reel cuts to black on the final onset.
3. **The archival carver** (*Willy Mullens* 1926, framed to the hands only) plays on "What should we write?" and on "a more accurate inscription". It ties the type to real hands at work.

Rejected for the reel:
* the 36-officers card index, the scoreboards and the ledgers (they are diagrams);
* Frank Mouris's "passed" torrent (strength 3, but outside this passage);
* the code-drawn maquette, which is unreadable at phone size.

## Measured cut times (song seconds)

* **Source:** librosa `onset_strength` / `onset_detect` on the master, 186–250 s, in `reel/measure.json`. Strengths are normalised to the window peak.
* **Words:** faster-whisper small.en word starts.

| t (s) | what | evidence |
|---|---|---|
| 187.695 | gears (*Precisely So*) | onset 0.95 |
| 188.485 | big gear (*Master Hands*) | onset 0.44 |
| 189.251 | freight yard | onset 0.68 |
| 190.860 | carver's hands, "What should we write?" | cues.json t0 |
| 192.362 | blank stone | onset 0.52 |
| 193.00 / 194.36 / 196.28 | GREAT INVESTOR / FINANCIAL INNOVATOR / LEGENDARY CAPITAL ALLOCATOR gild in, each with a new framing | ASR word starts (p 0.64 / 0.98 / 0.97) |
| 193.918 / 195.474 / 197.029 | glint and camera punch | onsets 0.64 / 0.99 / 0.77 |
| 197.88 | "No.": the gilt is scraped off, with a flare | ASR (p 0.96) |
| 198.562 | cemetery garden (Westerveld) | onset 0.43 |
| 200.118 | marionette stage, far off | onset 0.51 |
| 202.277 | "Seven Ages" figures on strings, "organizational configuration" | onset 0.66 |
| 204.808 | crankshaft conveyor | onset 0.62 |
| 206.364 | carver, "a more accurate inscription" (ASR 209.06–210.1) | onset 0.51 |
| 211.008 | garden headstones | onset 0.58 |
| 212.564 | stone with gilt residue; chisel taps at 212.564 and 214.119 | onsets 0.95 / 0.96 (relative, in the −40 dB trough) |
| 215.675 | HERE LIES, strike 1 | onset 0.99; ASR "Here … Warren Buffett" 215.5–216.7 |
| 216.465 | strung figures | onset 0.45 |
| 217.246 | HERE LIES, strike 2 (tight) | beat; LOOKS.md H2 = 217.29 |
| 218.802 | strung acrobats (*Berlin*) | beat (no onset >0.35 here) |
| 220.342 | HERE LIES, strike 3 (pull back) | onset 0.37; LOOKS.md H3 = 220.36 |
| 221.898 | closed yellow curtain, push in ("Ev-ev-") | onset 0.39 |
| 223.454 | Pegasus puppet stage ("…puppet show") | onset 0.44; ASR "puppet" 223.06 |
| 226.565, 228.121, 229.677, 231.232, 232.788, 234.344, 235.900, 237.455, 239.011, 240.567, 242.123 | groove cuts: puppets / machine / puppets | onsets 0.49, 0.44, 0.46, 0.74, 0.71, 0.96, 0.74, 0.98, 0.79, 0.94, 0.76 (every 1.556 s = 4 beats) |
| 243.284 | HERE LIES lit by the stage | onset 0.71 |
| 245.234 | cut to black (end of excerpt) | onset 0.59 |

Every cut also gets a one-frame exposure kick. Every shot is a moving clip with a push or drift and gate weave, or a stone shot with a moving camera, moving light and particles. No frame is held still.

## Archive (candidate, rights unchecked)

| key | id | source | year | clip span (s) |
|---|---|---|---|---|
| gears | 8794dc91 | *Precisely So* (Part II) | 1937 | 371.4–426.4 |
| conveyor | affa540b | *Precisely So* (Part II) | 1937 | 346.5–371.4 |
| big gear | 017608b3 | *Master Hands* | (1936) | 229.9–252.8 (framed so the worker's face is cropped out) |
| rail | 87ac8277 | *This Is My Railroad* (Part I) | 1940 | 709.2–715.8 |
| carver | 3be2143b | *Indië-materiaal van Willy Mullens* | 1926 | 108.9–125.8 (hands only) |
| garden, garden2 | d4d951cf, 55677429 | *Het crematorium Westerveld* | 1925 | 356.8–388.5 (plaque text illegible at source res) |
| ages | 6e70452c | Medicus collection, NY World's Fair, Reel 5 Pt I | 1939 | 358.4–392.0 |
| curtain | 9494a434 | Medicus, Reel 3 Pt II | 1939 | 1027.7–1034.8 |
| stage | 3d112400 | Medicus, Reel 5 Pt I | 1939 | 45.9–61.2 |
| stage2 | 016b2487 | Medicus, Reel 3 Pt II | 1939 | 1034.8–1060.3 |
| acro | a0786004 | *Berlin: Symphony of a Great City* | 1927 | 3297.3–3307.7 (first ~5 s per use; tiny trapeze figures) |

The URLs are in the hit records. Reproduce them with `harness.plates('10', <query in reel.py SRC>)`. All the clips are 320×240 at source.

## Compliance

* No likeness of Buffett is shown or synthesised: no face, body or voice.
* The only words on screen are the lyric of record, set as carved or gilt type. Nothing is in quotation marks, so no quotation needs a source line. The name line stays empty, so no card or stone can pass as a real inscription.
* No document or news imitation appears.
* The song is unaltered.

## Honest weak points

* **Soft picture.** Every source is 320×240 upscaled to 720p. The grain and grade hide some of that, but the reel looks like old 16 mm because it is. The colour Medicus shots have a purple/blue cast on the "Seven Ages" wall.
* **Stone time.** About 15 s of the 57 s is code-rendered stone. It moves (light, camera, dust), but it is the least photographic part. The quiet stretch at 212.6–215.7 s is a dim residue palimpsest, and some viewers may read it as "nothing happening", although the song is nearly silent there.
* **Untimed lines.** H2, H3 and the "puppet show" timing are untimed in cues.json. H1 (215.5–216.7) and "puppet" (223.06) are ASR hits at low/medium probability. H2 is placed on a beat that agrees with the LOOKS.md measurement. A human should confirm all three.
* **Groove rhythm.** The groove cuts all fall on a 4-beat (1.556 s) lattice. It is musical but a little metronomic. Reused clips (`ages` ×4, `stage` ×4) show by the end.
* **People in frame.** The *Berlin* acrobats and the 1939 puppet-show performers are real people at tiny scale. They are judged not identifiable, and the producer should confirm. Rights for every clip are unchecked.
* **No critic yet.** No independent critic has watched the reel.
