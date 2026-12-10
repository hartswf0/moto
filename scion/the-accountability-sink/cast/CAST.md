# CAST — the recurring animated cast

Drawn in code (`cast.py`, PIL + numpy + OpenCV), so every film can render the same
characters in its own medium and palette. A character is a pure function of time and pose
that returns **parts** in character units. One renderer turns those parts into pixels in
four media:

| style | look | used for (FINAL-BRIEF table) |
|---|---|---|
| `cutout` | Bass / Reiniger cut paper: scissor-jittered edges, a drop shadow per layer, paper grain and fibre, a lit cut rim | 02 (saturated reds), 10 (pastel palette override), 11 |
| `line` | bold brush-ink caricature: tapered, variable-width outline that is heavier on the underside, **boils at 12 fps**, over a slightly mis-registered watercolour wash | 06, 12 (black/white: pass a grey `pal`), 08 (phosphor: `opts={"ink": "#6dff8a"}` on a black paper) |
| `silhouette` | one black shape (the union of all parts), cut-lace holes of light, warm rim light; translucent layers (newspaper, distant skyline) keep their z-order | 04 (Reiniger), 07, 13 (dawn) |
| `glass` | leaded light: panes subdivided by Voronoi cames, light-table luminance, lead outlines with a highlight, bloom | 04 (stained glass), 09 |

Craft notes: every polygon and stroke is rasterised at 4× supersampling with sub-pixel
OpenCV fills and area-averaged down, so edges hold at 1920×1080. Grain is fixed per canvas,
so the paper never crawls; only `line` boils, and it does so on purpose. A limb drawn as a
stroke automatically gets a wash and an ink or lead outline taken from its own coverage
contour.

## Use

```python
import sys; sys.path.insert(0, "cast"); import cast as C
W, H = 1920, 1080
cv = C.Canvas(W, H, bg=C.bg_paper(W, H, "cutout"))      # or C.bg_glow(...) / C.bg_glass(...)
C.render(cv, C.frog(t, heat=0.6), "cutout", C.fit(C.FROG_BOX, W, H), t=t)
C.finish(cv, "cutout")                                  # glass bloom; no-op otherwise
frame = cv.array()                                      # HxWx3 uint8
```

* `C.fit(box, W, H, margin, anchor)` frames a box in character units. Interpolate boxes to
  get push-ins (see `build.lerp_box`).
* `C.place(parts, tx, ty, s, rot, pivot, prefix)` moves a whole character or prop into a
  scene. Prefix names when you place two copies.
* Palettes: `render(..., pal={"frog": "#33aa55", "paper": "#000"})` overrides any role for
  one film. Style knobs: `opts=` (see `STYLE_DEFAULTS`: jitter, shadow, lw, boil, lead,
  rim_light...).
* Several characters share one canvas: call `render` once per character, back to front.
* Speed at 1920×1080 on one core: about 0.5 s per frame (frog, desk), and about 1.4 s for
  glass with bloom. `build.py` renders with a pool of 4.

## The cast

### 1. THE ORACLE (felt, never shown)
A drawn emblem built only from his cues: **round-square glasses wider than the face**,
thick bushy brows, white wisps (a thin combed top, puffs over the ears, flyaways), the
grandfather grin, plus props (cherry cola, breakfast bag, broadsheet, ukulele, the little
house). It is a caricature in paper or ink, never a portrait. No text is put in his mouth,
and no document looks genuine (newsprint is grey bars, with no legible words).

| function | what | params |
|---|---|---|
| `oracle(t, expr, look, blink, glare, ticker, talk, **override)` | front bust: (a) cut paper, (c) bold line | `expr` ∈ smile, laugh, wink, surprise, listen, **sly**, chew, **oracle**. Override any field: `raise_`, `tilt`, `grin`, `open`, `glare`, `lop`, `menace`, `eyes` |
| `oracle_profile(t, expr)` | profile, facing right | |
| `oracle_back(t, turn)` | back of the head: glasses poke out past the skull on both sides | |
| `oracle_desk(t, pose, turn, sip)` | **(b)** the silhouette from behind, at a desk before a Venetian-blind window, Omaha skyline in haze | `pose` ∈ paper (reads the broadsheet against the light), coke (raises the can), still |
| `oracle_hand_can(t, lift, tilt)` | the old freckled hand round the cherry cola, with cuff and cufflink | `lift` 0..1 |
| `cherry_can`, `burger_bag`, `newspaper`, `ukulele` | traces and props | `ukulele(strum=)` makes the strings shiver |

**Charming on top, sinister underneath.** The kind registers are smile, laugh, wink and
chew. The two sinister ones work on the same face:
* `sly` brings the brows down into a V, narrows the eyes into a side-glance, tips the grin
  lopsided, and lets the brow's shadow fall across the lens.
* `oracle` turns the lenses into opaque glare full of **mirrored scrolling numbers** (a
  ticker he is reading, seen from our side). The eyes vanish, the grin widens, and the face
  takes an underlight.

Push in on the glasses with `fit((270,300,730,560), ...)`: the glasses close-up comes free
from the same geometry. `ticker=[...]` sets the numbers; the defaults are invented
quotes, with `31,500 1958` and `∞ forever ∞` hidden among them.

### 2. THE FROG (never notices)
`frog(t, heat, blink, lid, pot, look, steam, flame, arms)` sits in the pot with its arms
over the rim, as if in a bath.
* `heat` 0..1 drives the skin (green → gold → boiled red), the cheek blush, steam wisps,
  surface bubbles popping, flame height, and sweat beads from the temple. **The smile never
  changes.**
* `pot="enamel"` is the chipped blue enamel stockpot. `pot="glass"` is see-through, so the
  folded legs and the bubbles rising from the bottom show. `pot=None` gives the frog alone.
* Idle loop: bob on the water, throat pulse, ripple rings, shimmer, and an automatic blink
  schedule (`blink_curve`) with a double blink every third time. Pass `blink=` to drive it
  yourself.
* Media: cutout (`sheet-frog.jpg` row 1), line, glass (glass pot in a leaded window), and
  silhouette (the eyes and grin are cut out as light).

### 3. Supporting

| function | notes |
|---|---|
| `camel(t, walk, speed, load)` | a dromedary that **paces**, as camels do (the near legs move together). Its knees fold only in the swing phase. `load` 0 is bare, 1 adds a tasselled blanket, 2+ add money sacks piling on the hump (the parade bounty of film 02). Lashes, a chewing lip, a blink. `needle(cx, cy, h, eye)` is its partner: grow `eye` to let it through (film 08) |
| `little_house(t, lights, smoke, tree, wind, night)` | the $31,500 house, 1958: gabled front, receding side, shingles, shutters, a porch hood, chimney smoke, and a tree that breathes. `lights` 0..1 lights the windows (they are holes of light in silhouette); `night` 0..1 sinks every colour toward blue dusk while the windows stay warm |
| `widows_coins(t, offer, drop)` / `coin(...)` | two worn bronze lepta (anchor stamp, patina) in an old cupped palm with a shawl. `offer` tips the hand. `drop` sends the coins tumbling and spinning, rendered as a true edge-on flip, onto a stone step, where they ring and wobble down to lie flat |
| `empty_chair(t, rock, decay, period, props)` | a rocking chair that **rolls** on its runners (rotation about the runner circle plus a slide of R·θ) and keeps rocking with `decay=0`. A folded paper is left on the cushion and a can on the floor |
| `sink(t, swirl, level, things, speed)` | top-down basin: log-spiral arms rotate into the drain, the tap drips into rings, and `things` (coins, a tiny frog, a tiny house) circle in and go down in turn |
| `sink_front(t, level, drip, pipe_glass, gurgle)` | front elevation on legs with the P-trap and the pipe into the wall, for the pipes and septic motif. Drips splash into the bowl |

## Sheets (look at these first)
* `sheet-oracle-turnaround.jpg`: front, profile and back in cut paper and in line; the front
  in silhouette (lens holes) and in glass.
* `sheet-oracle-expressions.jpg`: the eight expressions, alternating line and cut paper.
* `sheet-oracle-parts.jpg`: the glasses (kind, then reflecting numbers), the hand and can,
  the desk silhouette (paper, sip, cut paper), and the props in all four media.
* `sheet-frog.jpg`: heat 0, .35, .7 and 1 in cut paper; line; glass pot in leaded glass; the
  glass pot in cut paper; silhouette; a blink cycle close-up.
* `sheet-supporting.jpg`: the camel (four strides, four loads, four media), the house
  (day, night, glass, line), the coins, the chair and the sinks.

## Animation tests (`build.py tests`)
These are 1920×1080 at 24 fps, in `out/test-*.mp4` (gitignored), each with a 2 fps strip
`test-*.jpg`:

| test | s | what it proves |
|---|---|---|
| frog-heat | 6 | cut paper on a tiled kitchen: heat ramps .08→.94 while the camera pushes in. Skin, steam, bubbles and flame escalate; it blinks and smiles throughout |
| frog-glass | 4 | the leaded-glass medium: see-through pot, rising bubbles, bloom |
| frog-line | 4 | the line boil on a close-up idle (blink, throat, ripples) |
| oracle-glare | 5 | charming → sinister in one shot: smile, blink, wink, then the glare comes down and the numbers scroll as we push into the lenses |
| oracle-line | 4 | the bold line caricature boiling: smile → laugh → chew |
| oracle-desk | 6 | (b) silhouette from behind: rustles the paper and turns his head; then a hard cut to the sip with the can against an ember sky |
| hand-can | 4 | the hand lifts the can toward an unseen mouth and sets it down |
| camel-walk | 5 | the laden camel paces across frame, silhouette → cut paper mid-walk |
| chair | 5 | the empty chair rocking, rolling on its runners, in dawn silhouette |
| sink | 6 | the drain swirl as the level falls; coins, a frog and a little house go down in turn |
| coins | 4 | the widow's palm tips and two coins fall, spinning edge-on, ring on the step and settle (line) |
| house | 4 | night falls on the little house (`night` ramps); windows light one pair at a time; the smoke rises |

## Rules carried
* No photoreal likeness and no generated "footage". The Oracle is assembled from cues.
* Brand props carry generic colour and no reproduced logo or wordmark. The can is maroon
  with cherries. The bag carries a red band and a hand-drawn golden double hump; drop it
  with `burger_bag(mark=False)` if clearance prefers. **Flag for the rights pass.**
* No racist caricature anywhere in the cast. The frog, the camel and the widow are drawn
  with dignity; the widow is a hand only.
