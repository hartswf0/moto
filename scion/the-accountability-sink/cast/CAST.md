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
| `oracle(t, expr="watch", look, blink, glare, ticker, talk, **override)` | the bust: (a) cut paper, (c) bold line. **Default is the man, not the mask** | MASK (front, level, cosy): smile, laugh, wink, surprise, listen, chew. MAN: **watch** (default), **sly**, **lean**, **oracle** (ticker lenses), **gold**, **flare**. Override any field: `raise_ tilt grin open glare lop eyes`, plus `menace` (hard underlight 0..1), `brow_up` (one brow raised), `yaw` (3/4 turn, ±0.45), `roll` (head tilt), `low` (camera below him, 0..1), `lean` (leans in), `lens` (None / 'ticker' / 'white' / 'gold' = opaque, no eyes), `flare` (0..1 white flare on a beat) |
| `oracle_profile(t, expr)` | profile, facing right | |
| `oracle_back(t, turn)` | back of the head: bald crown with three combed strands, white horseshoe fringe and tufts over the ears, flyaway wisps, thin glasses arms over the ears hooked behind them, lenses poking out past the skull both sides, wide old neck with folds, shirt collar | |
| `oracle_desk(t, pose, turn, sip)` | **(b)** the silhouette from behind, at a desk before a Venetian-blind window, Omaha skyline in haze | `pose` ∈ paper (broadsheet held open IN FRONT, his fists on its edges, head above it), coke (the can lifted in a fist beside his head: lid ring, shine and base cut as light), still |
| `oracle_hand_can(t, lift, tilt, squeeze)` | long bony old fingers (swollen knuckles, wrinkles, nails, age spots, veins) wrapped across the can, tips curling round its far edge, thumb over the top; can and hand fill `HAND_BOX`, sleeve a sliver | `lift` 0..1 |
| `oracle_hand(pose)` | the old hand alone, wrist at (0,0), fingers toward −x | `pose` ∈ flat (stroking), pinch (a knob), palm (receiving) |
| `oracle_stroke_lid(t, heat, period)` | his hand strokes the **glass lid** of the frog's pot along its curve; the frog smiles up through it (`STROKE_BOX`) | |
| `oracle_burner(t, turn, heat)` + `stove_knob` | he turns the burner up a notch; the frog above heats with `turn` (`BURNER_BOX`; close-up on the knob: `(280,860,1120,1260)`) | `turn` 0..1, animate in notches |
| `coins_to_palm(t, k, n, close)` | coins slide off a ledge into his upturned palm and stack; the fingers fold over them (`PALM_BOX`) | `k` 0..1 arrived, `close` 0..1 |
| `render_shadow_wall(cv, t, view, grow, glint, workers)` | **his shadow cast huge on a factory wall behind small walking workers**; the lenses are the only light in it. Draws straight onto a canvas (`cast_shadow` is the reusable multiply) | `grow` 0..1 looms/leans in, `glint` 0..1 |
| `worker(t, x, phase, carry, tone)` | a small generic worker (hard hat, overalls, box), walk cycle | |
| `cherry_can`, `burger_bag`, `newspaper`, `ukulele`, `pot_lid` | traces and props | `burger_bag(mark=False)` default: plain red band. `ukulele(strum=)` makes the strings shiver |
| `stack(a, b, ...)` | join part lists so each later one draws in front | |

**The man under the mask (director's binding note).** The default `oracle()` is `watch`:
3/4 turn, head tilted, camera below him, one brow raised, flat hooded eyes (a heavy straight
lid over half an iris, a bag under it), no rosy cheeks, and a hard underlight that sinks the
forehead and the eye sockets into cold violet shadow and lights the jowls and chin from below.
The grin is unchanged: the smile never reaches the eyes. `sly` turns the other way with a
side-glance, `lean` pushes the head at the camera. The cosy registers (smile, laugh, wink,
surprise, listen, chew) are kept only as the **mask**: front, level, blushing.
* Lenses go **opaque**: `lens="ticker"` (near-black with large bright green mirrored numbers),
  `"gold"` (a gold glint and a four-point star), `"white"` (blank and blinding). `flare=`
  0..1 blooms them white with a star on a beat (also in silhouette, where it is the only light).
* `low=1` framed `(200,250,800,1150)` gives the looming shot from his chest; `fit((230,250,770,560))`
  fills the frame with the lenses. Camera params are continuous, so they can be animated
  (see `build._oracle_seq`: the mask slips in 1.2 s).
* `ticker=[...]` sets the numbers. The defaults are **obviously invented** (FROG 98.6,
  SINK 0.00, WIDOW 0.02, `31,500 1958`, `forever +∞`): no real ticker symbols or quotes.

### 2. THE FROG (never notices)
`frog(t, heat, blink, lid, pot, look, steam, flame, arms)` sits in the pot with its arms
over the rim, as if in a bath.
* `heat` 0..1 drives the skin (green → gold → boiled red), the cheek blush, steam wisps,
  surface bubbles popping, flame height, and sweat beads from the temple. From ≈0.6 the gas
  turns orange and **roars** (tongues up the pot's belly and round its sides, in front of it,
  light in silhouette); from ≈0.62 a **rolling boil** (domes heaving, foam, spitting drops) and a
  **steam column** rising behind the head; from ≈0.7 the pupils shrink to **pinpoints** and the
  whites go bloodshot. **The smile never changes**, which at 1.0 is the horror.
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
| `widows_coins(t, offer, drop)` / `coin(...)` | two worn bronze lepta (anchor stamp, patina) in an old woman's palm: thin bony fingers, wrinkled joints, age spots, a worn wedding band, the wrist bone, and a faded madder woollen shawl with woven stripes, a fringed drape and knotted tassels (never a suit sleeve). `offer` tips the hand. `drop` sends the coins tumbling and spinning, rendered as a true edge-on flip, onto a stone step, where they ring and wobble down to lie flat |
| `empty_chair(t, rock, decay, period, props)` | a rocking chair that **rolls** on its runners (rotation about the runner circle plus a slide of R·θ) and keeps rocking with `decay=0`. A folded paper is left on the cushion and a can on the floor |
| `sink(t, swirl, level, things, speed)` | top-down basin: log-spiral arms rotate into the drain, the tap drips into rings, and `things` (coins, a tiny frog, a tiny house) circle in and go down in turn |
| `sink_front(t, level, drip, pipe_glass, gurgle)` | front elevation on legs with the P-trap and the pipe into the wall, for the pipes and septic motif. Drips splash into the bowl |

## Sheets (look at these first)
* `sheet-oracle-turnaround.jpg`: the 3/4 'watch' and 'sly' fronts, profile and back in cut
  paper and line; the front in silhouette (lenses flaring) and in glass (ticker lenses); the back
  in silhouette (glasses poking out).
* `sheet-oracle-expressions.jpg`: the mask (smile, laugh, wink, chew) on top; the man below
  (watch, sly, lean, oracle, gold, flare), the looming low angle and the lenses filling the frame.
* `sheet-oracle-parts.jpg`: the glasses (ticker, gold, white flare), the hand and can (cut
  paper and silhouette), the desk silhouette (paper, can), the desk in cut paper, the props.
* `sheet-oracle-hands.jpg`: stroking the pot lid (cut paper, silhouette), the burner knob
  (wide, close), coins into the palm (arriving, fingers folding), the shadow on the wall (and
  looming with the glint).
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
| oracle-glare | 5 | the mask slips: front smile and wink, then he turns 3/4, tilts, the camera drops below him, a brow goes up, eyes go hooded, the underlight comes on; the lenses go opaque with numbers, flare white on the beat at 3.9 s, then gold |
| oracle-line | 4 | the sly look in boiling line: his head turns slowly across us, eyes following, then he leans in from below |
| oracle-desk | 6 | (b) silhouette from behind: rustles the paper and turns his head; then a hard cut to the sip with the can against an ember sky |
| hand-can | 4 | the long old fingers squeeze, lift the can toward an unseen mouth and set it down |
| stroke-lid | 5 | his hand strokes the glass lid along its curve; the frog smiles up through it |
| burner | 5 | three notches, click click click; the frog above heats; the camera tilts up from the knob to the pot |
| coins-palm | 5 | coins slide off a ledge one by one into his palm, stack, and the fingers fold over them |
| shadow-wall | 6 | workers walk under his shadow on the wall; it looms and leans in; the lenses glint at 4.6 s |
| camel-walk | 5 | the laden camel paces across frame, silhouette → cut paper mid-walk |
| chair | 5 | the empty chair rocking, rolling on its runners, in dawn silhouette |
| sink | 6 | the drain swirl as the level falls; coins, a frog and a little house go down in turn |
| coins | 4 | the widow's palm tips and two coins fall, spinning edge-on, ring on the step and settle (line) |
| house | 4 | night falls on the little house (`night` ramps); windows light one pair at a time; the smoke rises |

## Rules carried
* No photoreal likeness and no generated "footage". The Oracle is assembled from cues.
* Brand props carry generic colour and no reproduced logo or wordmark. The can is maroon
  with cherries. The bag carries a plain red band; `mark=False` is the **default**. The
  golden double hump (`mark=True`) reads as a real trademark: only for a film that has cleared it.
* Lens tickers are invented symbols and numbers, never real quotes.
* No racist caricature anywhere in the cast. The frog, the camel and the widow are drawn
  with dignity; the widow is a hand only.

## Repair (critic pass, 2026-12-10)

Fixes for every must-fix item from the critic, made against FINAL-BRIEF's binding note
"THE ORACLE: make him SINISTER". All sheets and tests were re-rendered and checked by eye.

1. **Default Oracle is now sinister.** `oracle()` defaults to the new `watch` expression,
   with new MAN expressions `sly`, `lean`, `oracle`, `gold` and `flare`. A 2.5-D head camera
   (`_head_xf`) adds:
   * `yaw`: 3/4 turn on a head cylinder. The glasses and nose sit on planes in front of it, and
     the near temple arm runs back to the ear.
   * `roll`: head tilt.
   * `low`: camera below him. The forehead recedes, the jaw widens and the nostrils show.
   * `lean`: he leans in.

   Every MAN expression also has:
   * `brow_up`: one brow raised and arched.
   * Hooded eyes: a heavy flat lid over half an iris, a fold above and a bag below.
   * No blush.
   * A hard underlight: cold violet shadow on the forehead, a dark pit for each socket, brow
     shadows thrown up the forehead, and warm light on the chin and jowls.

   The cosy smile, laugh, wink, surprise, listen and chew stay as the front-facing MASK.
2. **Opaque lenses.** The `lens` modes are `ticker` (near-black, large bright mirrored
   numbers), `gold` (gold with a glint star) and `white` (blank). `flare` (0..1) blooms them
   white with a star on a beat. The flare is light in silhouette too.
3. **Back view and desk redone.** `oracle_back` now has:
   * a bald crown with three combed strands and flyaway wisps;
   * a white horseshoe fringe with tufts puffing out over the ears;
   * thin glasses arms over the ears, hooked behind them;
   * lenses poking out past the skull on both sides (they read clearly in silhouette);
   * a wide neck with folds and the shirt collar.

   In the `oracle_desk` paper pose he holds the broadsheet open **in front** of him: his head is
   above it, thick sleeves bend at the elbows, and his fists (`_fist`) grip its edges. In the
   coke pose the can is lifted beside his head in a fist, never hidden by it. Its lid ring, a
   shine stripe and the base are cut as light, so it reads as a cylinder and not as an axe.
4. **`oracle_hand_can` rebuilt.** Long bony fingers (`_bony_finger`: three phalanges, swollen
   knuckles, wrinkles, nails) wrap across the can, with the tips curling round its far edge. The
   thumb lies over the top, and the hand has big knuckles, tendons, a vein and age spots. The can
   and hand fill the new `HAND_BOX`, and the sleeve is a sliver. In silhouette, gaps between the
   fingers are cut as light and the curled tips show past the can.
5. **New hand actions and the shadow.**
   * `oracle_hand(pose)` draws the hand alone: flat, pinch or palm.
   * `oracle_stroke_lid`: he strokes a glass bell lid; the frog smiles up through it.
   * `oracle_burner` + `stove_knob`: he turns the knob by notches and the frog heats.
   * `coins_to_palm`: coins slide off a ledge, stack in his palm, and the fingers fold over them.
   * `render_shadow_wall` + `cast_shadow` + `worker`: his 3/4 low-angle shadow is cast huge on a
     factory wall behind walking workers. The lenses are the only light in it; `grow` makes it
     loom and `glint` flares the lenses.

   See the new sheet `sheet-oracle-hands.jpg` and the new tests stroke-lid, burner, coins-palm
   and shadow-wall.
6. **Rights.** `burger_bag(mark=False)` is now the default: a plain red band with no arches. The
   desk scene uses the default. The lens ticker now carries invented symbols and numbers only
   (FROG, SINK, WIDOW, HEAT...); no real ticker symbols or quotes remain.
7. **Frog boils.**
   * Flames: from heat ≈0.6 they turn orange and roar up the pot's belly and round its sides,
     drawn in front of the pot and lit in silhouette.
   * Water: from ≈0.62 there is a rolling boil (heaving domes, foam, spitting drops) and a steam
     column rising behind the head.
   * Eyes: from ≈0.7 the pupils shrink to pinpoints and the whites go bloodshot.
   * The smile is untouched. The frog-heat test now ramps heat to 1.0.
8. **The widow is a woman.** The suit sleeve is gone. In its place:
   * a faded madder woollen shawl with woven stripes, a fringed drape and knotted tassels;
   * thin bony fingers with wrinkled joints;
   * age spots, criss-cross palm lines and a worn wedding band;
   * the wrist bone showing.
9. **Camel.** Each leg is now one continuous tapered stroke: thigh, a knobbly knee swelling,
   then the cannon and fetlock. The ball joints are gone in line and glass. The stride and the
   swing-phase knee bend are smaller (fore 0.24 rad / 0.85, hind 0.3 / 0.6), so the silhouette
   gait no longer splays like stilts.
10. **House and chair.**
    * The house: the lawn rises to meet it, and the front and side foundations reach the
      ground, so it no longer floats in silhouette.
    * The chair: it is squatter (sy 0.8 above the runners). Its runners are longer and more
      curved (R 950, about ±0.4 rad) with curled toes, so it reads as a rocker.

Still weak:
* The back of the head in colour (cut paper/line) can still read a little like a white beard
  at a glance. In silhouette and at the desk it reads as him.
* The flare star is faint on light paper. It is strong on dark and silhouette grounds.
* The workers are deliberately plain shapes.

`oracle_back`, `oracle_desk`, `oracle_hand_can` and `oracle()` keep their signatures, so the
films importing the cast (03-annual-report) keep running. `oracle(t, 'oracle', ...)` there now
gets the sinister 3/4 version with opaque ticker lenses.
