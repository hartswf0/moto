# 02 · Warren Buffett (1): look tests

* **Lead** MESA:M3 (griot collage). **Support** VID:TITLE_AFTER_BASS and ALL:087 (recurrence with accumulating debt).
* **Regime:** Parasitism. **Apparatus:** paper-cut civic parade and bounty.
* **Rebuild:** `python3 -I src/looks.py`. This fetches any missing shots into `out/`, then renders `test-sheet.jpg`, `motion-test.mp4` and `invariants.json`. It takes about 30 s on 2 processes.
* **Sheet:** 4 looks × 3 moments. Every cell is rendered by code.
* **Moments:** each moment is a frame time inside a measured line from `cues.json`:
  * 33.00 s, inside "Everybody relax. This a camel." (31.60)
  * 88.00 s, inside "This a ruler." (87.02)
  * 137.60 s, inside "But the widow gave two coins…" (136.80). This is the defining passage.

## One canonical state: the parade ledger (`src/ledger.py`)

Every look renders the same ledger.
* **Marchers.** There are 8 marchers with 12 paper tokens each. The widow holds 2 coins.
* **The tithe.** On each bar downbeat from 33.56 s (when the camel's title line ends), the camel takes one token from the next marcher in rotation.
* **The parasite rule.** The camel never takes a host's last token.
* **The widow.** She is never taxed. On her line she gives both coins, on the beats at 137.067 and 137.509 s. These are quantised to the first beats at or after the line onset, because word timing is unknown. This is the only time any stack reaches zero.
* **The result (structural).** There are 88 tithes, from 34.16 to 205.03 s. Every host ends at 1 token. The camel starves from 207.0 s, during "your financial biography has reached its inevitable ending". This fell out of the arithmetic; it was not hand-placed.
* **Conservation.** `sum(stacks) + load + offering + in_flight == 98` is asserted on every call.
* **Passes.** The 10 sections of `beatgrids.json` are 10 passes of the parade. Each completed pass leaves debt on the stage.

## Swarm reading

**MESA:M3, Griot Collage Cinema (lead).**
* **Theorem:** "Tell the scene the way a griot would, not the way a camera would: by repetition, interruption and returning images. The edit is the voice."
* **Hard proof:** "The same action told three times in a few seconds, each time cut differently… an insert that changes what the next shot means."
* **What I took:**
  * Look C is that proof made spatial. The same march is told three ways at once: wide, jump-retold every beat, and as an insert.
  * A *book of returning inserts*: camel, needle, ruler, coins, ticker tape and banner. Each is keyed to the lyric, arrives one beat early and stays until it is replaced. The book is logged in `invariants.json → insert_book`.
  * In Look B, every tithe makes the plate jump back 0.48 s for one beat, so the gesture that paid is told again.
  * "Colour that is hot and worn": B's red-ochre duotone with flicker and scratches, and C's black/red/ochre tritone.
  * "A plucked string that keeps time like a teller": C's seams are strings plucked by the master's measured onset envelope (librosa).
* **What I refused:**
  * The kora and street-sound composer, and "sound that does not wait for the picture". The song must be unaltered, so I moved the early arrival onto the picture: inserts arrive a beat before their line.
  * Its independent-critic tribunal did not run (see "Honest status" at the end).

**VID:TITLE_AFTER_BASS (support).**
* **Method:** "few geometric shapes, two or three colours, bold type, paper-cut edges, and elements that enter one at a time on a beat". Its rules are invariants ("three colours at most, plus black. Count them in the frame"). Its proof is "a viewer who has not read the brief".
* **What it changes:** All of Look A, and the titles in A and B.
  * Every "Everybody relax. This a ___" becomes a Bass card. "EVERYBODY RELAX." is set in heavy, widely spaced cream type whose letter-spacing breathes with the beat phase. The noun follows one beat later in gold italic, and a red bar wipes in linearly under it.
  * The noun then *joins the parade* as a paper object. The ruler measures the camel's flank, the capital becomes a gold column, and the sow becomes seeds on the route.
  * Shapes are verbs: rectangle = hold or pay (marchers, tokens), triangle = take (humps, pediment, bunting), bar = measure or route (ruler, needle, floor), circle = give (the coins).
  * All moves are linear: tokens slide with no easing in 0.33 s.
* **What I refused:** its "Applied here" game title (CONTAMINANT / jelly), which is the wrong work. The viewer test was not run, so it is **pending**.

**ALL:087, Pigeon: recurrence with accumulating debt (support).**
* **Theorem:** "Make a repeated phrase and object acquire ethical weight across separate scenes. Each return must expose who carries the inconvenience or obligation."
* **Protected conditions:** the recurring object keeps a consistent material history, and "A repeated phrase changes practical meaning; recurrence alone is insufficient."
* **What it changes:** It turns the parade into custody records.
  * The tokens have provenance: in B, each one is a specific set of pixels from a specific frame.
  * The phrase "Everybody relax" returns four times, and each time a different noun joins. This changes what the parade is carrying.
  * Every pass leaves wear that is never repaired: A's stage gets bitten and its needle's eye widens, B's holes never heal, C's seams tear rougher, and D's sheet darkens.
  * The widow's coins have a custody path that ends in the dish, not the camel.
* **What I refused:** the repaired-chair proof with volunteers. There are no staged or synthesised people. The obligation is carried by real archival marchers and paper objects, never by drawn figures who resemble anyone.

**BIBLE deviations.**
* *Working Dollars* and *The Big Board* were not found in the shortlist. The "ticker" queries returned NASA mission control, which is not a stock floor, so I rejected it. Ticker streamers come instead from *Telegram for America* (1956) paper tape, found in a new search.
* The parasitism rule is the BIBLE's, kept and made exact, with one addition: the camel never kills its host.
* The hard cut at 214.74 s is outside this proof (136–148 s) and is not tested here.

## The looks

### A · Civic Paper Ledger (code-drawn, no footage)
* **Mechanism:** a fixed Andersson-style stage drawn in Bass paper: a civic portico, bunting and a needle at stage right.
  * Marchers are cream rectangles on a linear march loop, each carrying a stack of gold bars.
  * The red paper camel stands in front of its hosts. It grows with its load (scale `1 + load/55`) and wears its loot as a grid of bars.
  * Each pass bites a black notch out of the portico and widens the needle's eye.
* **Genome:** `GENOME` in `look_a.py`: `floor_y 438`, `march 38 px/s`, `spacing 104`, `phase 195`, `bar 26×5`, `deckle 1.6 px`, `flight 0.33 s`, and a palette of 4 colours.
* **Regime made literal:** the camel's bars are the marchers' missing bars, slid on the downbeat.
* **Risks:** it is the most legible look and the least surprising. The camel's drawing is crude, and it may read as a children's book. With no footage, MESA:M3 is only present in the structure.

### B · Pixel Tithe (the new one; motion test)
* **Mechanism:** a real 1932 procession plate (78b2adda) loops behind a fixed frame. Each loop is one more pass.
  * On every tithe, a 12×18 px rectangle is cut out of the film itself, at the brightest token-sized spot of the street (the white-clad marchers). Rooftops, the camel zone and the title band are excluded.
  * The hole stays in screen space for the rest of the film, filled with bare paper (RGB 241,233,214, a colour the graded plate is forbidden to produce).
  * The cut pixels fly linearly to the camel. The camel's silhouette is lifted by threshold and connected components from a real archive camel (8d9a9fc4 at 25.5 s). It is always the *smallest scaled silhouette that can hold its loot*, so it swells as it eats.
  * It fills tile by tile from the feet up, so each interior tile shows one whole stolen token. The unpaid room above is black.
  * On the widow's line, two r=12 discs are cut from the brightest marcher, ringed in red, and sent to a dish, not to the camel.
* **Genome:** `token 12×18`, `coin_r 12`, `jump_back 0.48 s`, `camel_zone (640,0)-(960,250)`, `duotone (30,12,6)→(236,176,92)`, `2 scratches`, `flicker ±6%`, and a camel scale floor of 1.4 in 0.05 steps.
* **Regime made literal:** the camel is made, pixel for pixel, of the parade it is parasitising, and the host carries the wound visibly forever. The conservation is exact and measured on the rendered frames (below).
* **Why I believe it has never been made:** compositing, datamoshing and collage all *move* footage around. Here the footage is treated as a finite material under a conservation law. A character's body is assembled only from pixels confiscated from the shot behind it, with a persistent hole ledger in screen space. That makes "the bounty equals the marchers' losses" a property you can count in the image. I know of no prior work that does this (unknown, not checked exhaustively).
* **Risks:**
  * The camel's tan loot is close to the plate's tones, so it is legible mainly by its outline.
  * The plate contains shot changes, so the holes float over new content. I keep this on purpose: the debt outlives the scene. A critic may read it as an error.
  * The marchers are real 1932 participants in a religious procession. They are the victims, not the joke, and they are shown small and wide.

### C · Griot Triple-Tell
* **Mechanism:** three torn strips.
  1. WIDE: the 1922 Vrijheidsbond march (cf9d58f8) at its own speed.
  2. JUMP: a crop on the marching feet whose playhead restarts at the bar's downbeat on every beat, so each step is told four times a bar.
  3. INSERT: a frieze of returning images. Footage inserts are tiled, each copy half a beat later, like a griot's echo. Code inserts are the needle, ruler and coins.
  * The seams are torn paper *and* plucked strings, displaced by the measured onset envelope of the master. Modes 2 and 3, 9 px, 7 Hz, 0.35 s decay.
  * A tally of the camel's load accumulates in the insert margin.
* **Genome:** `insert_h0 100`, `+2 px per token`, `jump_zoom 1.5`, `tear 1.5 + 0.9/pass`, `string 9 px/7 Hz/0.35 s`, `arrive_early 1 beat`, `tritone (10,4,2)/(150,34,18)/(240,196,120)`.
* **Regime made literal:** the commentary (insert) strip grows 2 px per token the camel eats, and takes those pixels from the two telling strips. The sum stays 540 (measured). The story is literally consumed by its gloss.
* **Risks:**
  * Three moving strips can be busy.
  * The 6 s band shot loops visibly.
  * The marchers are 1922 scouts and are recognisable at the top-strip scale. They carry no satire, but this needs review before use.

### D · Debt Palimpsest
* **Mechanism:** one cream sheet. Each completed pass prints the procession plate, offset by 4.3 s of history per pass, multiplied onto the same paper. The present is printed last at full contrast.
  * The camel (sized by its load) and, after her line, the widow's two coins are cut *through every layer* as clean paper.
* **Genome:** `ink_floor 0.80`, `present_floor 0.22`, `pass_offset 4.3 s`, `paper (236,226,204)`, `ink (38,20,14)`.
* **Regime made literal:** the camel is the only region the parade's ink never reaches, and it grows by what the parade loses. Wealth and the widow's gift are drawn as the only places with no history.
* **Risks:** it gets muddy after 6 or more passes (mean ink 0.74 at 200 s), and the camel's clean shape is not tied to exact pixel counts the way B's is.

## Pick: **B, Pixel Tithe**, with A's Bass titles and C's inserts as returning interruptions

B is the only look in which the regime is a *quantity in the image*, not a drawing of one. It also satisfies all three swarms at once:
* the griot jump-back on every payment (MESA:M3);
* linear paper moves and Bass cards (TITLE_AFTER_BASS);
* holes that accumulate across every pass, plus a custody trail per token (ALL:087).

The defining passage works without a caption. Two round holes appear, ringed red, beside dozens of rectangular ones. Their pixels go to a dish, not the camel, and stay there.

`motion-test.mp4` is 136.0–148.0 s at 960×540, 24 fps, with the master excerpt muxed unaltered (AAC). The cues are locked as follows:
* Coins are cut at 137.067 and 137.509 s.
* Tithes fall on the measured downbeats.
* The Bass "watch me sow" card wipes in at 144.88 s, and the noun lands one beat later.

## Measured invariant

**B pixel conservation:** paper-hole pixels = camel-filled pixels + dish pixels, counted exactly on the rendered RGB frames before encoding.
* **Result:** 225 of 288 motion-test frames were measured. The 63 frames with a token in flight were excluded, because a flying token can overlap a hole.
* **Max |difference| = 0 px.** The holes grow from 11 232 to 13 410 px over the 12 s.
* **Sheet cells:** B2 = 6048 = 6048 + 0, and B3 = 12 128 = 11 448 + 441 + 1 coin in flight.
* **Status:** measured, pass (`invariants.json`).

**Also measured:**
* A's frames contain exactly 4 colours at 31 sampled times, 30–214 s.
* C's strip heights sum to 540 at every 0.5 s across the song.

**Structural:**
* The ledger asserts conservation of 98 tokens.
* The widow's stack is the only one that reaches 0.

**Only perceptual (not measured):**
* whether a viewer reads the holes as *payment* and the camel as *made of* the parade;
* whether the jump-back reads as a griot's retelling or as a glitch;
* whether the ringed coins read as sacrifice.

The TITLE_AFTER_BASS viewer test ("can the viewer name what the work asks?") is **pending**.

## Source ledger (rights: candidate, unchecked)

| id | title | year | in–out (s) | used in | url |
|---|---|---|---|---|---|
| 78b2adda-d785-5630-a1c0-e22e1b4a5f6b | De graal pinksterzegen | 1932 | 218.12–240.52 | B plate, D layers | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/de-graal-pinksterzegen/clips/0000218120-0000240520.mp4 |
| cf9d58f8-3fbb-539e-8693-03b3c5b1eb00 | Vrijheidsbond, feest in dierentuin | 1922 | 1.04–7.08 | C wide and jump strips | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/vrijheidsbond-feest-in-dierentuin/clips/0000001040-0000007080.mp4 |
| 8d9a9fc4-d05a-5f28-a7bb-45410cbc535a | Wonderful World (Part II) | n.d. | 97.764–125.259 (frames 21–27 s used; mask from 25.5 s) | B and D camel silhouette, C camel insert | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/88b26602-1cee-5b9e-8766-8acd565b5c55/v4-conditional-luna-1/clips/8d9a9fc4-d05a-5f28-a7bb-45410cbc535a.mp4 |
| 0755ead4-6f3c-5782-b3c6-ccfd932cbafc | Telegram for America | 1956 | 375.209–382.382 | C ticker-tape insert (new search: "stock exchange ticker tape machine") | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/190fa1d7-4225-532d-a62f-7a121952917c/v3-ffmpeg-openclip-1/clips/0755ead4-6f3c-5782-b3c6-ccfd932cbafc.mp4 |
| 75adee72-5d41-596d-b33c-13775f6db4c4 | De graal pinksterzegen | 1932 | 246.72–252.4 | C banner insert (in code; not in the sheet's three moments) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/de-graal-pinksterzegen/clips/0000246720-0000252400.mp4 |

**Rejected:**
* 2ee86190 opens on a close, identifiable boy's face.
* The Ivan Besse amateur films are of identifiable private townspeople.
* The NASA "ticker" hits are not stock floors.
* The "Bamel home movie" is a home movie.

**No likeness:** nothing depicts or resembles Warren Buffett. There are no quoted public statements on screen, only lyric words ("Everybody relax…").

## Honest status
* **Self-review only.** No independent critic ran. I looked at my own sheet and fixed what I saw:
  * In A, the widow was hidden behind the portico, so I re-phased the march. Her coins were also too small, so I enlarged them.
  * In B, the camel loot was unreadable as stripes, so I changed it to a tile-by-tile fill and added an outline. The coin ring was painting over neighbouring holes, so I masked it. The noun text collided with "EVERYBODY RELAX."
  * In C, it was too dark, so I added a percentile stretch. The camel insert cropped to sky, so I changed it to a tiled frieze. The jump strip showed faces, so I moved it down to the feet.
  * In D, the present was lost under the debt, so I set a present floor.
* **Not done:** the hard cut at 214.74 s, the viewer test, and a rights check.
