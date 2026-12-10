# 02 · Warren Buffett (1): reel

* **File:** `reel/out/reel.mp4`. It is 1280×720 at 24 fps, 56.77 s and 32.2 MB (after the repair; see "Repair" below).
* **Code:** `reel/reel.py`. Run `python3 -I reel.py` for the reel, or `python3 -I reel.py 170 195` to render stills at those times.
* **Audio:** the master excerpt, muxed with `harness.write_reel()`. A second pass re-encodes the picture only, at CRF 27, and stream-copies the audio.
* **Strip:** `reel/reel-strip.jpg`, 2 fps.

## Passage: 157.965 → 214.738 s (the master's hard cut)
* **Start.** The reel starts on the short loud section boundary (`beatgrids.json` sections[5].t0 = 157.965, −14.9 dB): "…the resources of a Renaissance prince, the artistic ambitions of a parking meter".
* **Middle.** It runs through Michelangelo/Carnegie, "Still doesn't fit", "$100 billion and an ordinary little dresser", and the quiet percussive break (193–204 s, about −23 dB measured).
* **End.** "Now your financial biography has reached its inevitable ending: … increasing the size of the camel, making the needle and wider—". The last video frame is the master's last sample.
* **Why not the widow passage.** The hard cut gives the strongest arc. The parade grows fat, the camel is assembled from the parade, and the needle widens until the cut.

## Ideas fused (from `looks/LOOKS.md`)
I picked these for the strength of the picture:
1. **MESA:M3 griot parade.** The diagram stage is replaced by real 1941 Kodachrome Mardi Gras floats and crowds on Canal Street (Krewe of Rex). In two shots (169.1 and 173.0 s), and throughout the camel break, the picture jumps back 0.48 s on each strong onset and re-tells the gesture.
2. **Look B, Pixel Tithe** (the film's strongest new idea).
   * From 162.725 s, on every other measured beat (31 tokens), a 52×72 deckled rectangle is cut out of the moving picture. The cut pixels slide out of frame toward the camel (linear, 0.33 s). The hole stays as bare paper in screen space across every later cut, including the camels and the coins. This is the debt that accumulates (ALL:087).
   * At the instrumental onset (193.004 s) the paper patches fall like ticker tape, staggered on 16ths.
   * Real camel silhouettes appear (*Wonderful World*). Every dark body above the horizon is matted and filled with the moving parade footage, so the camel is literally made of the parade. The fill footage changes on each retell hit.
3. **TITLE_AFTER_BASS paper.** The ending is one paper-cut image, with no type. It is a cream needle with a deckled edge on oxblood ground. Its eye widens in linear 0.33 s steps on the measured onsets, and the parade-filled camel walks inside the eye.

There is no text, no chart, no UI and no likeness of anyone real. There are no quotations, so no source line is needed.

## Measured onsets
* **Method:** librosa onset_strength / onset_detect on `.masters/02.ogg`, at sr 22050 and hop 256. Strength is normalised to the track maximum. "Strong" means ≥ 0.35.
* **Cuts** (in parentheses: strength):
  * 157.965 (section start)
  * 160.740 (.44)
  * 162.725 (.42)
  * 165.175 (.32)
  * 169.111 (.37)
  * 173.035 (.37)
  * 175.984 (.32)
  * 178.898 (.28)
  * 181.696 (.35)
  * 183.612 (.28)
  * 185.435 (.33)
  * 187.617 (.32)
  * 188.743 (.32)
  * 191.901 (.29)
  * 193.004 (.30)
  * 204.777 (.42)
  * 209.212 (.36)
* **Retell jumps and lamp flashes** (+10% exposure for 0.12 s) fall on the strong onsets: 160.74, 162.725, 162.969, 169.111, 173.035, 180.895, 181.696, 196.87, 197.846, 198.089, 198.345, 199.819, 200.075, 200.562, 201.793, 202.048, 202.304, 202.536, 204.777, 209.212 and 212.126.
* **Needle eye steps:** 209.212, 209.676, 211.255, 212.126 and 212.973.
* **Tithes:** every second beat of `beatgrids.json` beat_times from 162.725 to 193.0.
* **Constant motion:** every shot has a slow push (5–12%), gate weave, projector flicker and grain. The archive plays as footage throughout.

## Archive (candidate, rights unchecked)
| id | title | year | used |
|---|---|---|---|
| c64af8dd, a2b68f44, 7bc6e30c, 260b7ebc, d6f222be, 1c9b670c, 3140091e, 91ebc064 | [Amateur film: Parade of Krewe of Rex, New Orleans, February 25, 1941] | 1941 | parade shots and camel fills |
| 23d38b11 | *Afghanistan* | 1973 | camel caravan, 178.9–183.6 s |
| 8d9a9fc4 | *Wonderful World (Part II)* | n.d. | camel silhouettes, 193 s to the end |
| 6f4290de | *Golden Gate City* | n.d. | B&W coins |
| 6a6f1d6a, 8d13b8fc | *The Money Story* | 2000 | colour coins |

* **URLs** are in `reel/clips/urls.txt`. The 8d9a9fc4 URL is in `src/fetch.py`.
* **Search:** I searched via `harness.search()` with these queries: "ticker tape parade", "parade confetti street crowd", "camels caravan desert", "camel walking", "pouring coins money" and "parade float procession".

## Honest weak points
* **Sources are 320×240,** upscaled 4× with sharpening and grain. The picture reads as soft home-movie film, not as crisp footage.
* **Rights:**
  * *The Money Story* (2000) is unlikely to be public domain and is the first thing to replace.
  * The Rex film is an amateur film. Crowds appear only wide or mid shot, and no individual is singled out or satirised, but the rights are unchecked.
  * *Afghanistan* (1973) shows working cameleers briefly in the caravan shot.
* **The tithe holes may read as random confetti,** not as payment. The tokens fly only 0.33 s and leave frame, so the link "holes → camel" is made by montage, not by an unbroken path. The exact pixel conservation from Look B is **not** carried into this reel.
* **The Canal Street wide (162.7–165.2 s) is dark and bluish,** the weakest picture.
* **The camel shots keep a black ground band** (about 15–20% of frame) from the source composition.
* **The needle is legible as a needle,** but the camel is seen *inside* the eye rather than physically half-through it. The "half through" beat of the BIBLE is only implied.
* **Not done:**
  * No independent critic or viewer test; this is self-review from two full renders plus still passes.
  * Iteration 1 fixes: 62 holes became 31 because they swamped the image. Holes were dropped from the needle scene. The patches now fall at the break. The needle got a visible rounded head and a larger eye. The caravan was reframed out of a half-black frame.
  * Iteration 2 fixes: the caravan framing, and size (46 MB → 15.8 MB).

## Repair (2026-12-10, after the viewer-critic's WATCH.json)
The critic lost interest at 22 s, and two rule 4 breaches were open. Where this section disagrees with the sections above, this section wins. Those sections describe the earlier reel.

### Breaches (rule 4: "unknown is not permission")
* **Rights check, now recorded in `02-warren-buffett-1/source-ledger.json`.** Each source was checked against two records: the movingimagearchive.com source page ("Provenance and rights") and the archive.org metadata API (`licenseurl`). The reel now uses only items whose own holding collection dedicates them to the public domain:
  * **Rex 1941 amateur film:** Prelinger Home Movies, `Paradeof1941`.
  * ***Wonderful World (Part II)*:** Prelinger, `wonderful_world_2`.
  * ***Time For Coffee*:** Prelinger, `TimeForCoffe`. This is the new coin plate.
  * This is recorded evidence, not a legal opinion. The producer still has to sign off before release.
* ***The Money Story* (2000) is removed.** Both records say "US Bureau of the Mint, PD". However, a 2000 agency video can contain contracted material, so it is replaced. The new coin plate is *Time For Coffee* (Prelinger, colour): a tray of coins tipped into tins by hand, 183.612–191.901 s, cut on the same onsets. It is graded brighter and warmer (gain 1.22, warm 0.13).
* ***Afghanistan* (1973) is removed.** NARA marks it CC0, but its original producer is not stated, and it shows identifiable cameleers. At 178.898 and 181.696 s it is replaced by the *Wonderful World* caravan, left unfilled as plain shadow. The same camels come back filled with the parade at 193 s, so the replacement also gives a rhyme.
* ***Golden Gate City*** (Prelinger, PD) is cleared, but it is cut for picture reasons: it was the overexposed B&W coin plate.
* **Crowds and likeness:** only the Rex crowds and riders appear, in wide and mid shots. Nobody is singled out or satirised. There is still no text, quote, document or likeness, and the master is untouched (`harness.write_reel`; the reel ends on its last sample).

### Root cause of "loses me at 22 s"
The tithe holes lived in **screen space** and never healed. By 17–40 s about 30 cream rectangles sat in fixed positions over every cut, and the tokens flew 0.33 s off-frame. Nothing on screen connected a hole to debt. The mechanism is now rebuilt (`apply_tithe`, `ledger_geom`, `_slots`):
* **Holes are pinned to the image.** Each hole is mapped through its shot's push transform (`hole_rect`), rides the image, and leaves with the shot. At most 8 are visible; in practice 1–4 per shot.
* **Each token flies, unbroken and on screen, to a paper camel and sticks there.** The flight is linear over 0.45 s, under one beat, and the token shrinks into its slot. The camel sits bottom-right from the first tithe (162.725 s). Its shape is matted from the real *Wonderful World* camel at 25.0 s. It begins as blank cream paper and is assembled from the parade's own pixels, legs first. It grows from 190 to 420 px wide with each landing, in a linear 0.33 s step, and sways on the half bar. The debt accumulates in the camel, not on the screen.
* At 193.004 s the hard cut to the real camel silhouettes, filled with the parade, pays off the paper camel. The falling screen-space "ticker tape" is gone, because there are no screen-space patches left to drop.

### Other fixes from the critic's list
* **Macroblocking at 0–6 s:** each source now goes through `deblock=strong` and `hqdn3d` *before* the 2× lanczos upscale. The grade's unsharp is cut from 0.55 to 0.28 and grain from 5 to 4. The output is a single CRF 23 encode; the old second CRF 27 pass is dropped.
* **Dark blue Canal St wide (162.725 s):** replaced by Rex `cffe70f3` (bright orange riders). The 191.901 s return uses `91ebc064` (teal float over the crowd), and the muddy crowd at 173.035 s is now `4e207544` (red jackets).
* **Black ground band in the camel shots:** the camel shots are now framed top-anchored. The close camels use zoom 1.18, which puts the frame's bottom at the source horizon. The caravan uses zoom 2.4 with y-anchor 0.18. Where a sliver of ground remains in the filled caravan, it is filled with the parade.
* **Ending (209.212 s to the cut):**
  * **Layout.** The needle now fills the frame's height: a cream deckled paper strip with its rounded head at the top and its point off the bottom. A parade-filled paper camel, 700 px and up, is **physically half through the eye**. Its head and neck are on the left of the shaft and its rear on the right. Its torso shows only through the eye, and it inches forward.
  * **Steps.** On each measured onset (209.212, 209.676, 211.255, 212.126, 212.973) the eye widens (64→~380 px), the needle widens, and the camel grows ("increasing the size of the camel, making the needle and wider—"). Each step is linear over 0.33 s.
  * **Ground.** The background is the real dusk sky sampled from *Wonderful World*, with the Rex crowd low in frame. It replaces the flat oxblood.
  * **Cut.** The reel hard-cuts on the master's last sample, mid-widening.

### Check
* **Strip.** I re-rendered and rebuilt the strip (`reel-strip.jpg`, 2 fps) and read it.
  * The parade plays clean with 1–4 pinned holes, and the paper camel visibly fills with parade patches.
  * The coins are warm and readable, and the camel shots have no black band.
  * The ending reads as needle-plus-camel-half-through at every step.
* **Remaining weak points:**
  * The sources are still 320×240, so the picture is soft home-movie film.
  * The hump of the paper camel is never fully covered (31 tokens).
  * The dusk sky in the caravan shots is large and plain for about 2 s at a time.
  * No second critic pass has been run yet.

## Content fix (2026-12-10, racial-caricature check)
Where this section disagrees with the sections above, this section wins. The shot table above (Archive, "Ideas fused") describes the earlier cut.

### Why
1940s New Orleans carnival floats often used racist caricature, including blackface-style figures. At reel time 0:07–0:11 one float showed dark masked faces on a gilded cage. We cannot verify what these figures depict, so the album rule applies: remove it. I then checked every Rex source window the reel used, as shots, as camel fills, and as the needle background, for any figure that could read the same way.

### How I checked
* **The old reel at 1 fps.** I extracted all 57 frames with timestamps and read them in 2×2 tiles.
* **Every Rex clip in `clips/` at 2 fps,** across the whole clip, as contact sheets. Then I pulled full-size frames (2× upscale of the 320×240 source) at about 40 candidate times and read each one.

### Removed (source id: clip seconds used → reel time; reason)
* **`260b7ebc` 0.0–3.9 → 165.175–169.111 s (reel 0:07.2–0:11.1). This is the float in question.** It shows a gilded birdcage float with dark masked faces on its side. It was also camel fill 1, at clip 0.3–5.3 s. That window includes the cage and, from 4.5 s, a float of "oriental" costumed riders, one with a dark face, next to sculpted apes. The fill appeared in the camel shots from 193 s and in the needle camel.
* **`c64af8dd` 2.6–5.4 → 157.965–160.740 s (reel 0:00–0:02.8),** and camel fill 0. On the grape float, a rider in white with a dark-faced mask is visible at clip 3.5 s and 4.6 s, which is reel 0:01.
* **`a2b68f44` 0.2–2.2 → 160.740–162.725 s (reel 0:02.8–0:04.8),** and camel fill 3. It shows white-robed, hooded mule handlers with dark faces in close-up (clip 0.5–1.5 s), and a masked rider in dark costume bending over the float (clip 2–4 s). Whatever they depict, they could read as caricature.
* **`cffe70f3` 0.0–2.45 → 162.725–165.175 s (reel 0:04.8–0:07.2),** and camel fill 2. These are masked, costumed float riders: the "orange riders". Their faces cannot be verified at this resolution. Fill window 0.3–5.3 s also reached the checkered-shirt group and the title card.
* **`d6f222be` 5.5–9.4 → 169.111–173.035 s (reel 0:11.1–0:15.1),** and camel fill 5. A sculpted dark face sits at the base of the float (clip 5.5 s), with turbaned riders above it.
* **`1c9b670c` 7.0–12.5 s as the needle's background crowd (209.2 s to the end).** It shows costumed maskers marching (clip 4–11 s). They are small and dim, but they cannot be verified.

Tithe tokens are cut from the live picture, so the paper ledger camel (162.7–193 s) no longer carries any pixels from the removed shots.

### Replacement (same Rex 1941 film, Prelinger PD; cut points unchanged)
| cut (s) | was | now | picture |
|---|---|---|---|
| 157.965 | c64af8dd 2.6 | `8bfdd568` 0.2 | pink arch float (no figures) over the packed Canal St crowd |
| 160.740 | a2b68f44 0.2 | `3ab00958` 0.2 | crowd, sailors' group, streamers |
| 162.725 | cffe70f3 0.0 | `7bc6e30c` 9.6 | balloon-and-pinwheel vendor cart in the Canal St crowd |
| 165.175 | 260b7ebc 0.0 (cage) | `7bc6e30c` 13.0 | Canal St wide: the palm, the crowd, the street |
| 169.111 | d6f222be 5.5 | `8bfdd568` 0.0 | the opening crowd shot returns, reframed (griot retell flag kept) |
| 173.035 | 4e207544 0.3 | `4e207544` 0.0 | unchanged shot, started 0.3 s earlier so that it ends before the costumed maskers enter |

* **Fills.** `FILLS` is now a list of checked windows (clip, start, span) that ping-pong inside the window:
  * 8bfdd568 0–3.5
  * 7bc6e30c 9.6–12.0
  * 3ab00958 0–3.3
  * 7bc6e30c 13–16.5
  * 4e207544 0–2.8
  * 3140091e 0–6.5
  * 91ebc064 0–2.3 (this stops before the harlequin masker enters)
* **Needle background:** `8bfdd568`, ping-ponging over 0–3.4 s (the plain crowd under the pink arch).
* **Grade.** The darker Canal St wide (`7bc6e30c`) gets a gain of 1.18.
* **`260b7ebc` is not used anywhere now.** A first pass used its later Canal St crowd section (11.7–19.9 s), but at full size, after the push-in, it shows masked riders on the teal float and white-robed figures at its base. That section was dropped as well.
* **`1c9b670c` is not used anywhere now.** The second pass tried its crowd-and-band section (12–21 s) for the 169.1 s shot. It shows "Fiesta" ethnic-costume walkers (sombrero-type hats) in mid-ground, which could read as ethnic caricature, so it was dropped from the shot, the fills and the needle.
* **Unchanged:** every cut time, the retell onsets, the Pixel Tithe, the camel filled with the parade, the paper needle ending and the hard cut on the master's last sample.

### Verification
* **Re-rendered** `out/reel.mp4`: 56.77 s, 1280×720, 24 fps, about 31.5 MB, with the master excerpt muxed untouched by `harness.write_reel`.
* **Rebuilt `reel-strip.jpg`** (2 fps, 10×12) and read it.
* **Read the new reel at 1 fps,** every second, in 2×2 tiles.
* **Read full 1280×720 frames at:**
  * every former float time: 1.5, 3.5, 5.5, 7.5, 9.0, 10.5, 12.0 and 13.5 s;
  * the camel fills: 36, 39, 41.5, 44 and 48 s;
  * the needle and eye: 52, 54 and 56.3 s.
* **Result.** I found no float rider, mask, sculpted head or dark-faced costumed figure anywhere, including inside the camel fills, the ledger-camel tokens and the needle's eye.
* **Remaining uncertainty.** The sources are 320×240, so distant crowds can't be resolved face by face. These are crowd wides (8bfdd568, 7bc6e30c, 3ab00958), the red-costumed walking group in 3ab00958 at mid-distance, and the white-draped mules at the base of the teal float (91ebc064, at 191.9 s and in fills). I saw nothing there that reads as caricature, but I could not verify individual faces.
