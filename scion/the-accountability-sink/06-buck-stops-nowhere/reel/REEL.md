# 06 · The Buck Stops Nowhere — REEL

`out/reel.mp4`: 55.08 s, 1280×720, 24 fps, h264 + AAC, 14.7 MB. Code: `reel.py` (`python3 reel.py cuts` prints the cut list; `python3 reel.py` renders). Watch strip: `reel-strip.jpg` (2 fps).
The master excerpt was muxed unaltered by `sweep/harness.write_reel`. A second pass re-encoded the video only (`-c:v libx264 -crf 24`) and copied the audio stream bit for bit (`-c:a copy`).

## Passage: master 89.30 → 144.40 s
The passage runs from the second "Ask the manager, ask the board" (89.59 s) through the defining passage "A moment of silence…" (ASR 95.89 s), "Make it quick", and "…hourly wage". It continues through the last full chorus (109.75–123.53 s) and the quiet outro (section from 125.597 s, about −27 dB), with "Nowhere, nowhere, nowhere — nobody's wrong." The final "wrong." is at 143.33 s. The track has no hard cut: its last audible sample is at 144.10 s (beatgrids). The picture fades from 143.33 s and is black by 144.10 s. This passage has the album's arc in one minute: a quiet question, a hinge, acceleration, a chorus, then the return.

## The three ideas fused (picked for the picture)
1. **Colloquy of Mirrors** (mutation look C, IOW:S013 × ALL:086). The buck is a hot spot of reflected lamp light. The rest of the archival office is dimmed to 40 % and the spot jumps desk to desk on measured onsets, snapping across in about 3 frames like a mirror glint. Where it has pointed stays exposed for a while (a burn map, a stigmergic mark). It comes to rest only once, on the coffin, after a press flash at 96.223 s. That flash takes up mutation C's hinge flash; no man is shown.
2. **Stigmergic marks as the lyric of record** (regime Stigmergy, from mutation A's ink). At every sung "nowhere" (ASR word times snapped to librosa onsets), a red rubber-stamp impression reading NOWHERE slams onto the picture with a 14 px shake. The impressions pile up across cuts, so the chorus chokes on its own paperwork. This is the only text in frame, and it is lyric of record set as ink.
3. **OUL:cercle-vicieux.** After the last chorus the reel runs its own shots backwards, in reverse order. The coffin is carried back, the paper is handed back, and the clerks un-work, until the reel ends on its first shot, the endless 1947 office hall, with the light back at its first desk. The ink does not reverse. It soaks into the picture (to 10 %), and the outro's six "nowhere"s strike ever fainter as the stamp runs dry (strength 0.42 → 0.12). That is mutation layer's "the log reverses, the room doesn't".

I dropped the CG grey desk-ring tableau of layers 1–2. It read as a diagram. Its ideas (the passing, the hinge and the palindrome) now act on real moving footage.

## Measured cuts (librosa onset_detect on .masters/06.ogg, hop 512 @ 22.05 kHz; strength = onset envelope / max)
| master s | strength | shot (source id, in-point, speed) |
|---|---|---|
| 89.30 | (reel start; "Ask" 89.59, spot hops 89.466 / 90.488) | f2894ed0 Fire and Police Service 1947, endless office hall |
| 91.371 | .26 | 8a28a139 My Dad's Company 1946, drafting hall |
| 93.042 | .34 | 6bce1199 Consumers Want to Know 1960, clerks' floor |
| 94.737 | .04 (spot 95.202 .17) | bbccfe44 Life Insurance Occupations 1948; **freezes at 95.89** ("A moment…") and dims |
| 96.223 | .19 | press flash → 1919f7f7 Het crematorium Westerveld 1925, coffin, 0.5× slow; light settles at 96.897 "silence" |
| 98.917 | .29 | dc9cd0b7 Westerveld 1925: a paper held over the coffin, 0.5×, light at rest on the coffin |
| 101.982 / 102.632 / 103.213 / 103.677 / 104.304 | .23 / .31 / .16 / .29 / .17 | "Make it quick": five stamps, each cut with a punch-in that relaxes in 0.18 s: 0c08c64c Despotism 1946; 33b03161 Behind Your Radio Dial 1947; 8d1a8969 Iron Country 1952; be0dce77 Physical Efficiency Battery 1986; dc202ff1 Inside the Fed 1994 |
| 104.722 | .36 | 98d06e73 Bookbinders 1961 ("The people who made his fortune…") |
| 106.998 | .33 | 8a28a139 drafting tables |
| 108.484 | .18 | 46ec5e38 Basic Typing 1944, hand on keys ("hourly wage" 109.09) |
| 109.784 | .19 | f221f77a Inside the Fed 1994, cash on a conveyor |
| 112.477 | .47 | 1273d10a Money Connection 1997, a dollar bill slides along |
| 114.173 | .40 | 99c63263 What Makes Us Tick 1952, falling money (animation) ("watch it fall") |
| 115.868 | .57 | 1919f7f7, the wrapped coffin lifted |
| 117.563 | .47 | b7c2d9ea Golden Gate City, a cart of bars rolled along ("pass it along" 118.21) |
| 119.234 | .39 | 76552ec7 National Library of Medicine 1963, card file |
| 120.930 | .31 | f2894ed0, the hall again |
| 121.998 | .50 | 0c08c64c, stamp again |
| 122.625 | .61 (largest in the passage) | dc9cd0b7, coffin ("nobody's wrong" 122.99) |
| 125.597 | section boundary, no onset; 0.8 s dissolve | dc9cd0b7 **reversed** −0.6× |
| 129.40 | no onset in 123.25–133.68; 1.2 s dissolve | 1919f7f7 reversed −0.5× |
| 133.677 / 134.072 / 134.490 | .29 / .15 / .15 | reversed 6bce1199, 8a28a139, bbccfe44 |
| 136.139 | .17 | 98d06e73 reversed −0.6× |
| 140.481 / 140.875 | .28 / .17 | c26fb53f Look to Lockheed 1940 reversed; f2894ed0 reversed, pulling back; light out at 143.33 "wrong." |

NOWHERE strikes (ASR word time → snapped onset): 110.63→110.630, 111.63→111.688, 113.97→114.010, 117.39→117.377, 120.75→120.767, 132.97, 134.25, 134.37→134.490, 139.99, 141.07, 141.19.

Something moves in every frame. Footage plays (or runs backwards) under a push or pull of 4–18 % with lateral drift, 0.7–0.9 px gate weave, a 12-frame grain bank and ±2.5 % projector flicker. The light breathes. The one freeze (95.89–96.22 s, 0.33 s) is the "moment of silence" and keeps its push.

## Archive (all candidates, rights unchecked; streamed from movingimagearchive.com / R2 clips)
Already in `../out/clips` (layer 1–2 downloads; URLs in `../out/urls.txt`): f2894ed0 *Fire and Police Service* (1947); 8a28a139 *My Dad's Company* (1946); 6bce1199 *Consumers Want to Know (Part I)* (1960); bbccfe44 *Life Insurance Occupations* (1948); 1919f7f7, 75ea50b8 (not used in the final cut), dc9cd0b7 *Het crematorium Westerveld* (1925); 0c08c64c *Despotism* (1946); 33b03161 *Behind Your Radio Dial* (1947); 8d1a8969 *Iron Country* (1952); be0dce77 *Orientation to Physical Efficiency Battery* (1986); 98d06e73 *Bookbinders* (1961); c26fb53f *Look to Lockheed for Leadership* (1940); b7c2d9ea *Golden Gate City* (n.d.).
New this layer via `harness.search` (cached in the project-root `out/live-extra.json`, metadata in `out/clips/meta.json`): 99c63263 *What Makes Us Tick* (1952); f221f77a, dc202ff1 *Inside the Fed* (1994); 1273d10a *Money Connection* (1997); 46ec5e38 *Basic Typing, Part I* (1944); 76552ec7 *The National Library of Medicine* (1963). Searched but rejected: *De Joodsche invalide* (1939) funeral footage (too grave to borrow for satire); Bay Bridge groundbreaking (could contain identifiable public officials); *Justice Depends on You* (2004; an identifiable court clerk would be read as "nobody's wrong").

No public statements are quoted, no likeness of Buffett appears in any form, and no document is fabricated. The stamps read only the sung word.

## Honest weak points
* **The first 6 s are dim.** The light-spot conceit needs a dark room, and the 320×240 sources sit at about 40 % brightness under the vignette. The spot reads as a glint, not yet as "the buck". The opening may not hook on a small screen.
* **Resolution.** Most sources are 320×240 upscaled 4×, so the image is soft. Grain and the grade hide it as "old film", not as HD.
* **The two reversed coffin shots (125.6–133.7 s)** are 8 s of dark, slow material. Stillness fits the quiet there, but it is the likeliest place to lose a viewer.
* **The light does not track anything.** Spot positions are hand-placed per shot (normalised coordinates in `reel.py`), not detected desks or papers. The stigmergic routing rule of mutation C is not simulated here; only its picture survives.
* **The palindrome is approximate.** The reverse leg revisits 7 of the forward shots in reverse order, not all 23, and it is not a frame-exact mirror.
* **Stamp/stamp-hit sync in "Make it quick"** is cut on the onsets, but the in-points were chosen by eye. The physical impact inside each clip lands near the cut, not exactly on it.
* **People in frame.** 1940s–60s clerks and workers and 1925 crematorium staff are visible and could be identifiable. They are shown sympathetically (the "people who made his fortune") and are not satirised, but a rights and identity check is needed. Rights are unchecked for every clip, and *What Makes Us Tick* (1952 animation) and the 1990s Fed films especially need verification.
* "A moment of silence" is `timed:false` in cues.json; the reel uses ASR 95.89 s.

## Repair (2026-12-10, after WATCH.json: watchable, loses me at 37 s)
This section overrides the cut table, the Archive section and the weak-points list above wherever they disagree. `out/reel.mp4` was re-rendered: 55.08 s, 1280×720, 24 fps, h264 + AAC, master muxed unaltered by `harness.write_reel` (one pass, no re-encode after it). The strip `reel-strip.jpg` was remade at 2 fps (10×12) and read before this note was written.

**Breaches fixed**
1. **Bookbinders woman (old 46–52 s).** Both Bookbinders shots (104.722 forward, 134.072 reversed) are now framed at 2× on the bottom ~37 % of the frame. Only hands, paper and the edge of a pendant show; her face is outside the crop for the whole shot. No fresh stamp lands on the shot. The old 4.3 s reversed close-up at 136.139 is gone.
2. **Westerveld 1925 funeral footage.** All four uses (1919f7f7, dc9cd0b7) are withdrawn. The producer could not rule inside this pass, so I took WATCH's alternative and swapped in non-funeral material. The press flash now lands on a shipping crate being lowered into a rail car (*Big Trains Rolling* 1955, e915961c). The "moment of silence" rests on hands turning a page (*National Archives Building* 1937, a US government film). "Pass it along" is cargo lifted by a ship's derrick (*Rochester* 1963). "nobody's wrong" (122.625, the largest onset) falls on the crate again. The buck now ends up in a crate going nowhere, not a coffin, and that reads closer to the lyric with no eulogy borrowed.
3. **Rule 4 (rights).** There is a new `source-ledger.json` with one row per clip used. Each row records the producer, collection, archive page, the archive's own Rights field (all `public_domain`), the US-law basis, the use and the people in frame. It also records who checked it (this automated pass, not counsel), when (2026-12-10) and how. I removed every clip whose public-domain status I could not establish:
   * *Inside the Fed* 1994 (×2): Federal Reserve System, not clearly a 17 U.S.C. 105 agency.
   * *Money Connection* 1997: FRB San Francisco is a private corporation, so the film is in copyright by default.
   * *What Makes Us Tick* 1952: the PD status rests on the Prelinger designation alone.

   Their replacements are hands and money from *What Is Money?* (Coronet 1947) and a cash drawer from the same film. Three rows are US government works: FLETC 1986, NARA 1937 and PHS 1963. The other fifteen rest on the Prelinger designation of no notice or no renewal; renewal searches are still to do, and EB Films, NBC and Coronet are the priority. **Release is still blocked** until a named human sets each row to `cleared`. I documented rights; I cannot clear them.

**Root cause of "loses me at 37 s", and the listed fixes**
* **Cause.** The reverse leg was built from the darkest, slowest material (the two reversed coffin shots, 8 s), and the whole grade was dimmed (0.40 / 0.52) for the light-spot conceit. A dark scene played backwards does not read as backwards.
* **Fix.** The reverse leg now replays the most recognisable chorus shots in exact reverse order. It runs on measured beats, with dissolves because there are no onsets in 123.25–133.68 (beatgrid 125.597 / 127.292 / 128.987 / 130.728 / 132.400), then cuts on onsets again:
  * the crate rises back out of the car;
  * the bar cart rolls back;
  * the cargo comes back down;
  * the coin flies back up out of the register;
  * the dollar folds back up;
  * the bills are taken back (133.677);
  * the hands and paper go back (134.072);
  * clerks (134.490), drafting hall (136.139), insurance office (140.481) and the first hall (140.875).

  *Look to Lockheed* is dropped because it never appeared in the forward leg. Each shot in the palindrome is now a forward shot, mirrored.
* **Brightness.** The room dim is raised to 0.62 (forward) and 0.80 (outro), and there is a per-shot gamma `g` for the dark sources. Measured 1 fps luma of the new reel: outro 36–54 s mean **78** (it was ~45–55); 7–31 s mean ~95; the coffin dips are gone.
* **Hook.** The opening hall is lifted (g 0.65, luma ~60 at 0–2 s, it was ~40), and the buck has a hotter core (+50 %), so it reads as a lamp spot on the desk from the first frame. The opening is still a moody interior; it is not a bright action shot.
* **Stamp pile.** At most `PILE = 3` fresh impressions are visible; older ones sink to a 12 % ghost in 0.3 s. Impressions are smaller (0.62–0.78), and the big 5th strike moved from centre frame to the lower third. The cargo, the cart and the crate stay readable under the ink.

**Still weak.** The sources are still 320×240 upscaled. The page at 98.9–102 s is a near-blank sheet with a hand at the edge; it reads as quiet, not as a strong image. *Big Trains Rolling* is colour footage graded to silver like the rest.
