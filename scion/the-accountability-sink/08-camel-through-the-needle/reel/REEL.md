# 08 · Camel Through the Needle: REEL

`out/reel.mp4`: 1280x720, 24 fps, 49.40 s, 14.8 MB. h264 video plus the **unaltered** master excerpt muxed by `sweep/harness.py write_reel()`. Code: `reel.py` (`python3 08-camel-through-the-needle/reel/reel.py render`). The watch strip is `reel-strip.jpg`. It is taken at 2 fps; the last tiles of the 10x12 grid are padding.

## Passage: 179.504 s → 228.902 s (end of master)
The passage runs from "Michelangelo gave us the ceiling…" through "Still doesn't fit", "the most intelligent investor…", "$100 billion and an ordinary little dresser", "your financial biography has reached its inevitable ending", "You spent 96 years increasing the size of the camel" and "(pitched-down tape slow) …making the needle any wider", to the quiet tail. This is the BIBLE's proof scene (190–228.9 s), extended back 10.4 s so that it opens on the list of patrons. The track does not hard-cut (`ending.hard_cut=false`, last audible 226.836 s). The picture ends on the CRT switch-off dot, which fades out by the last audible sound, so the final ~2 s are black over near-silence (−77 to −100 dB).

## Ideas fused (picture first)
1. **The needle's eye as the only window.** This is the coevolution regime staged as a picture rather than a chart. A macro steel needle fills the frame, and the only sharp image is the archival sunset camel seen through its eye. The rest of the frame is the same footage, blurred and shadowed by the needle. On measured onsets the eye widens (191.196 s, 209.191 s), but the camel inside is pushed in harder at the same instant, so it never fits. The second eye shot is wider and the camel bigger. That carries the BIBLE invariant (eye/camel < 1 until the last line) without a number on screen.
2. **Lead PAE:008 Sutherland, from mutation Look C "Magnet Needle" (strongest lineage of `mutations/MUTATIONS.md`).** I reused `mutations/src/mutations.py` directly: the constraint-graph camel, the seed-8 GA trace, the dipole deflection with Sketchpad precompensation, and the needle strokes. The HUD text, the red ✕ marks and the field lines are removed. From the 214.81 s cut, the whole 353-generation trace replays in 5.5 s ("96 years"): the camel grows ×80 and overfills the tube, with P31 persistence trails and bloom. The archival camel legs burn in as a phosphor afterimage for 1 s. During the tape slow (from 220.311 s) the refresh fraction follows the master's measured RMS. At 221.46 s the Sketchpad equality sets eye = camel + 1 px and the camera pulls back. At 222.64 s the beam goes off as a real CRT switch-off: the picture collapses to a line, then to a dot **at the needle's eye**. The camel goes through the eye only as a dying dot. The dot pulses on the tail onsets 224.946 / 225.283 s and has faded to black by 226.836 s.
3. **Whitney (PAE:006) and the needle/Jacquard graft (IOW:S047) as real footage, not drawings.** A 1974 oscilloscope Lissajous figure plays for "$100 billion and an ordinary little dresser". Hands at a needle and a 1940 sewing-machine needle stabbing carry "the most intelligent investor, the most disciplined possessor".

The rest is literal archival rhyme on the lyric: rotunda murals for "the ceiling", stacks for "libraries", coins for "annual meeting…" and "making money without spending". Every shot moves: footage plays, and there is a camera push/rotation, frame-blended slow motion on the camels, a travelling specular light on the needle, and an exposure kick on measured onsets of strength ≥ 0.45. There is no text, UI or label in frame.

## Measured cuts (librosa onset_strength, hop 256 @ 22.05 kHz, from `.masters/08.ogg`; normalised strength)
| t (s) | strength | cut to |
|---|---|---|
| 179.504 | 0.52 | rotunda ceiling (reel start) |
| 182.442 | 0.54 | library stacks |
| 184.810 | 0.84 | coins pouring (B&W) |
| 189.942 | 0.59 | needle eye 1, sunset camel ("Still doesn't fit" 190.08) |
| 191.196 | 0.68 | accent: eye widens, camel pushes in more |
| 194.806 | 0.49 | hands at a needle |
| 198.556 | 0.73 | sewing-machine needle |
| 201.529 | 0.47 | oscilloscope Lissajous |
| 204.942 | 0.53 | coins, colour glints |
| 208.553 | 0.44 | needle eye 2 (wider), camel head |
| 209.191 | 1.00 | accent: eye widens again, camel pushes in |
| 213.557 | 0.70 | camel legs, full frame |
| 214.810 | 1.00 | vector CRT camel (growth replay) |
| 218.560 / 219.187 | 0.99 / 0.89 | accents: camel growth kick + beam flare |
| 220.311 | beatgrid section (−22.4 dB) | tape-slow refresh follows RMS |
| 221.46 / 222.64 | cues.json t0/t1 | eye = camel + 1 px / beam off → dot |
| 224.946 / 225.283 | 0.57 / 0.54 | dot pulses |

## Archive (movingimagearchive.com via `harness.search()`; candidate, rights unchecked)
| use | source (year) | clip id | in-point (clip s) |
|---|---|---|---|
| ceiling | Years of Grandeur: Alexander Hamilton U.S. Custom House (2007) | 36cfcc18-95e1-55be-9349-3d2f50a66d9a | 39.6 |
| library | The National Library of Medicine (1963) | 99466943-af4c-5741-8341-541a2c983a08 | 0.0 |
| coins B&W | Door to Heaven, The (1941) | 7a6ff37f-4c18-57eb-bf86-ce9e2601c989 | 0.0 |
| camels (both eye shots, 0.62–0.65x) | Wonderful World (Part II) (n.d.) | 8d9a9fc4-d05a-5f28-a7bb-45410cbc535a | 21.1–27.3 |
| hands | A Fortune in Two Old Trunks (Part I) (1951) | 31a9beb1-fe0d-5c52-8d98-5706b363ff75 | 1.0 |
| sewing needle | Easy Does It (1940) | 8f1c5620-820e-507e-9ae8-c0e5e081b4a7 | 2.4 |
| Lissajous | Mobile Lab: Any Questions? (1974) | 4331d3d5-6421-5174-9124-38e8e0181ac5 | 0.0 (ping-pong) |
| coins colour | The Money Story (2000) | 8d13b8fc-6c4c-575a-a9f8-7fcfc4ef80a7 | 0.0 |
| camel legs | Afghanistan (1973) | 23d38b11-bd45-517f-bf6f-5f1941f40b8b | 16.2 |

Year 2000/2007 items (The Money Story, Years of Grandeur) are unlikely to be public domain, so check or replace them first. People appear only as hands, or as distant unidentifiable silhouettes in the sunset caravan. There is no likeness of Buffett, no document or news, and no quotation on screen. `clip()` in reel.py is `harness.clip` plus an in-point and frame blending, because harness.clip has no seek.

## Honest weak points
* The first 15 s (ceiling → library → coins) is literal illustration of the lyric. It looks handsome but is the least original part, and the library shot is only a gentle push on a near-static frame.
* The hands footage is soft and slightly muddy. The 1940 sewing-machine shot is a little dark.
* Both eye shots reuse one 6 s sunset clip, slowed to ~0.63x. It is a deliberate rhyme, but a sharp viewer will notice the same camels. The eye shot's sharp interior is upscaled SD and looks soft at 720p.
* The vector camel is crude (Sketchpad linkage). When it overfills the frame (217–220 s) it reads as fragments of lines more than as a camel. The magnet bending was reduced to 0.55x of Look C to avoid spiky artefacts.
* The last ~2 s are black over near-silence. That is intended, but it could read as "ended early".
* No independent critic has watched it. The novelty and readability claims are perceptual and untested.
