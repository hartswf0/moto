# 12 · Warren Buffett: REEL

* `out/reel.mp4`: 58.805 s, 1280x720, 24 fps, H.264 plus AAC, 10.9 MB.
* Code: `reel.py`. Rebuild with `python3 reel/reel.py`, which takes about 2.5 min.
* Contact strip: `reel-strip.jpg` (2 fps).

## Passage: master 54.044 s to 112.849 s (end of track)

* **Start: 54.044 s.** This is a librosa onset (strength 0.68), the downbeat just before "There's a lot of money moving around" (ASR 55.28).
* **End: 112.849 s,** the master's last sample. The track does not hard-cut: its last audible sound is at 111.618 s. The picture runs to the last sample without fading early.
* **Why this passage:** it has the track's only real arc.
  * The three "There's a lot of…" lines, then about 22 s of instrumental (68–90.8 s; ASR puts "profit being extracted" at 90.82–91.78, not at the 67.66 cue start).
  * Then the questions from 92.42.
  * Then the defining line, "Who's responsible for the unaccountability machine?" (104.44 s), closing on "machine?" at 107.58 s (ASR).
* **Audio:** the master excerpt is unaltered, muxed by `harness.write_reel()`. That function encodes at crf 23, which came out at 31 MB because of the grain. The video stream alone was re-encoded at crf 27; the AAC audio stream is copied byte for byte.

## Ideas fused (picked for the picture)

1. **Look C, Flash Umbra (the LOOKS.md pick), combined with VID:IDENTITY_AFTER_SCHER.** From 92.42 s the questions of record become paper slabs with Inter Black ink type:
   * each word arrives at its ASR onset;
   * slab width is proportional to its sung duration;
   * rows split at sentence ends and stack bottom-up over the **empty** Berlin 1927 revolving door.

   I rebuilt the look to be bright and legible; the motion test was too dark and muddy. The door is lit by 7 press flashes on the measured beat grid (`beatgrids.json`, a seeded subset fires each beat), and each fired flash throws the slabs' shadow onto the door. At "machine?" the wall is complete. On the next beat (107.903 s) all 7 flashes fire and the frame whites out on solid type.
2. **ALL:070 Report (lead).** The instrumental is cut as returning *passes* of the same empty door. The loop uses frames 40–59 of `182ffbfe`, the only fully empty revolutions, which I checked frame by frame; the loop LOOKS.md used, 1.75–3.0 s, still shows a man inside. Each pass is pushed tighter (zoom 1.00, 1.05, 1.10, 1.20, 1.32, 1.45). Between passes the cut goes to the reverse angle: press photographers and camera apparatus. In the wall section there are three 2-frame reverse-angle inserts on strong onsets.
3. **IOW:S028 Legible City (strength 3), used as camera behaviour.** The type is architecture:
   * each word is first sung at full-frame scale and flies into its slot (0.30 s, cubic ease);
   * the camera pushes into the door (zoom 1.0 to 1.3);
   * after closure the wall pushes toward the lens until the type fills the frame edge to edge.

   The three nouns MONEY (56.20), PEOPLE (66.46) and PROFIT (91.22) are slammed full-frame at their ASR onsets. That is the lyric of record set as the image (3 frames on a paper ground, then the letters fade over the footage).

I rejected the diagram lineages (compiler tables, SAM masks, Memex desks). They were strong ideas but weak pictures.

## Measured cuts (librosa onset_strength, hop 256 @ 22.05 kHz; strength normalised to the track max)

| master s | strength | shot |
|---|---|---|
| 54.044 | 0.68 | banknotes into a stacker (Inside the Fed) |
| 58.665 | 0.58 | strapped bundles, a counting machine (Where the Bankers Bank) |
| 63.286 | 0.45 | bills riffling |
| 64.819 | 0.60 | 1932 press pack aiming at the lens ("people involved") |
| 67.884 | 0.49 | 1950 vault-door bolt mechanism |
| 70.972 | **1.00** (track max) | Report pass 1: the empty revolving door |
| 72.504 | 0.43 | the vault door swings |
| 75.593 | 0.43 | door pass 1b |
| 77.125 | 0.72 | Moonwalk One press photographers |
| 78.658 | 0.72 | door pass 2 |
| 80.585 | 0.61 | table of flash bulbs (Photography 1946) |
| 81.746 | 0.65 | door pass 3 |
| 83.278 | 0.82 | view camera and flash reflector (Photography 1946) |
| 86.355 | 0.86 | door pass 4 |
| 87.133 | 0.81 | press pack again |
| 89.432 | 0.86 | door pass 5 (tightest) |
| 90.964 | 0.49 | money bundles fall into a dark chute ("profit being extracted") |
| 92.42 | cue t0 (nearest onset 92.497, 0.26) | the wall begins over the door |

* **Inserts (2 frames each):** 93.275 (0.60), 101.738 (0.61), 105.581 (0.63).
* **Flash pops in the footage half:** every onset with strength ≥ 0.40, spaced at least 0.36 s apart (21 pops, under 3 Hz).
* **Wall section:** flashes on beats (1.3 Hz). Closure strobe at 107.903 (the first beat after "machine?" at 107.58). A final exposure at 110.968 (0.87), the track's last strong onset.

## Archive (candidate, rights unchecked)

| id | title | year | source in–out used | file |
|---|---|---|---|---|
| c20c3729-6eed-5406-8a1f-8b03d1abd4a3 | Inside the Fed | 1994 | clip 0–4.6 (src 205.47+) | `archive/4_6.mp4` |
| b1a9eb9b-4d3b-5f23-b502-4225cf29eb0b | Where the Bankers Bank | 1989 | clip 0.9–5.5 (src 268.40+) | `archive/4_4.mp4` |
| 4ac66a9f-e598-505a-bc03-a268649b7102 | Inside the Fed | 1994 | clip 0.4–1.9 (src 251.62+) | `archive/4_1.mp4` |
| f221f77a-fc74-5c85-b2cb-134450db29f8 | Inside the Fed | 1994 | clip 5.6–7.1 (src 231.20+) | `archive/4_7.mp4` |
| fae13ae5-7755-56b4-bcb6-198fa96378ca | Twenty-Four Hours of Progress (Part I) | 1950 | clip 5.7–8.8 and 12.4–15.5 (src 615.72+) | `archive/5_1.mp4` |
| fd98e48d-6088-5038-980f-58e7945ff517 | Besler Corporation promo | 1932 | 0.2–3.3, 6.0–8.3, insert 3.1 | `../out/fd98e48d.mp4` |
| 35fecf1b-c35b-55b7-9cae-a4a45c43e34f | Moonwalk One | ca. 1970 | 0.3–1.8, insert 4.0 | `../out/35fecf1b.mp4` |
| 52e4af85-a238-5d16-9708-9c8b4c3f50bd | Photography | 1946 | 3.3–4.5 | `../out/52e4af85.mp4` |
| 40bc6ea3-71a5-55b5-a5d0-b23371d2f922 | Photography | 1946 | 4.25–7.3, insert 1.0 | `../out/40bc6ea3.mp4` |
| 182ffbfe-368a-5e6b-bc12-d5fc6f33c6df | Berlin: Symphony of a Great City | 1927 | frames 40–59 only (2.00–2.95 s), looped | `../out/182ffbfe.mp4` |

* **New searches** (`harness.search`, results in `archive/search.json`): "stock exchange trading floor crowd", "ticker tape machine", "flashbulb photographers firing", "revolving door bank entrance", "counting money banknotes machine", "bank vault door closing".
* **Rights:** the 1989/1994 Federal Reserve-related films are the least certain. They are probably institutional and should be checked first.
* **Refused:** clips with identifiable children (Mary's Money Moment) and identifiable bank staff (the opening of `daafc48c`).

## Rules check

* **Likeness:** no likeness of Buffett. No figure is ever in the doorway; the door loop was chosen to exclude the 1927 passers-by.
* **Text in frame:** no labels, UI, charts or edge bands. The only text is the lyric of record, set as slabs or slammed nouns.
* **Quotations:** no real-person quotation appears, so no source line is needed.
* **Photosensitivity:** the strobe rate stays under 3 Hz.

## Honest weak points

* **Soft sources.** The archive is low-res: most sources are 320x240, upscaled 4x. Grain and an S-curve help, but the door and money shots are visibly soft at 720p.
* **Post-closure stretch is static.** The last about 4.9 s (107.9–112.85) are a closed type wall that only pushes in and takes two flashes. That is intended (nothing gets through), but it is the most static stretch. The song is quietening here.
* **Wall typography.** "I" stretched to a slab reads as a black block. Short words in long rows (DOES, IT, ACCOUNTABLE, RESPONSIBLE) are crushed narrow, so the Scher scale-is-voice rule costs legibility. The ASR heard "who's" for the lyric's "Who is", so WHO and IS take interpolated times.
* **Mixed eras.** The money footage is 1989/1994 colour video graded to the same warm mono as the 1927–1950 film. It matches in tone but not in texture.
* **Shot lengths.** Door passes 1 and 1b are each about 1.5 s; pass 1 has no internal cut. The loop has a visible wrap every 1.54 s; that is intended as the marked artist loop, but some will read it as a glitch.
* **Review status.** No independent critic has watched it; this is self-review from two strips and a 12 fps ending strip.
