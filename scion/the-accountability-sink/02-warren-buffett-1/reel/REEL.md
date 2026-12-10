# 02 · Warren Buffett (1): reel

* **File:** `reel/out/reel.mp4`. It is 1280×720 at 24 fps, 56.77 s and 15.8 MB.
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
