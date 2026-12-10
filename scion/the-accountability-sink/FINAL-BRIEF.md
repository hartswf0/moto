# FINAL FILMS — director's brief (supersedes earlier briefs where they disagree)

The reels proved the ideas. Now: **full-length finished films, one per song, that go for
the jugular** and play as one album film. Excitement over politeness. Never bore.

## Director's decisions (from the user, 2026-12-10)
- **Money shots, lots of them.** Extreme wealth from the archive: vaults, gold, mints,
  counting rooms, trading floors, armoured cars, mansions, yachts, private rail cars,
  banquets, boardrooms, Gilded Age excess. Cut it hard against workers, sinks, little houses.
- **Recurring motifs across the album** (each film renders them in its own medium):
  - **the FROG** (slowly boiling — never notices the water heating),
  - **the SINK and WATER** (drains, pipes, rising water, septic tank),
  - **WORKERS** (hands, lines, shifts, clocks),
  - **STOCK FOOTAGE OF BUSINESS**: corporate films, training films, sales films, ads,
    office instructionals, annual-report films, newsreels of commerce,
  - **the BRANDS** of the empire: Dairy Queen, See's Candies, GEICO, BNSF / railroads,
    Fruit of the Loom, Duracell, Coca-Cola (Cherry Coke), McDonald's (his breakfast),
    Clayton Homes, NetJets, Borsheims, Benjamin Moore, Kraft Heinz — archival ads and
    product footage of these (or of their category: soft-serve, candy shops, insurance
    ads, freight trains, underwear ads, batteries, burgers).
- **Buffett's PRESENCE, not his face.** Feel him everywhere; never show him straight.
  Allowed devices:
  - **an animated cartoon caricature** — stylized, clearly drawn (cutout / silhouette /
    paper / line), built from his signature cues (big glasses, eyebrows, Cherry Coke,
    McDonald's bag, ukulele, newspaper, Omaha house, Berkshire letter). Never
    photoreal, never a deepfake, never generated "footage".
  - **a stand-in seen from behind / out of focus / in silhouette** (archival older man
    in glasses and suit from behind, at a desk, in a car, at a window).
  - **traces**: the Cherry Coke can, the McDonald's bag on the passenger seat, the
    newspaper, the empty chair still warm, the shadow on the wall, the glasses on a desk.
  - Do NOT put fabricated quotes in his mouth as if real, and no fake news/documents
    that could pass as genuine. On-screen text = lyrics of record or obvious invention.
- **Hard line we keep:** no racist caricature (e.g. blackface figures on old floats or in
  old ads/cartoons). Cut any such shot on sight — it would sink the film.
- Other earlier restrictions are relaxed: people may be shown (workers, crowds, office
  staff, ad actors); crematorium footage may stay. Rights are a later clearance pass —
  log every source in `source-ledger.json`, but do not let unknown rights stop the edit.

## Watchability rules (the critics' lessons)
- **No second-half sag.** Critics lost interest at 22–28 s on every reel. Every film needs
  **acts** — a turn every 30–45 s: change of scale, medium, POV, or a reveal. The
  midpoint must escalate, not repeat.
- **No holds > 2.5 s** unless the song is near-silent and stillness is the point.
- **No repeated preset**: a mechanism may recur but must vary in what it reveals.
- **Cut on measured onsets** (librosa from the master). The song is unaltered.
- **Sharp sources**: prefer the highest-resolution copy; never upscale 320×240 beyond 2×
  without grain/texture to hide it. archive.org downloads may become available (try;
  if the proxy refuses `*.archive.org` download nodes, use movingimagearchive.com).
- Full frame, no UI, no labels. Text only as lyric-of-record typography or diegetic.
- **Each film keeps its own medium and palette** (see table). Don't let everything be
  sepia-amber; at most 4 of 13 films may be predominantly sepia.

| # | medium (keep / build) | palette |
|---|---|---|
| 01 | copper engraving + gold grain | copper/gold → full colour at the end |
| 02 | full-colour Bass paper cutouts + parade archive | saturated reds/oxblood/cream |
| 03 | foundry hands + the tenant hand | night blue vs sodium amber |
| 04 | leaded glass + Reiniger silhouettes | stained-glass colour |
| 05 | REBUILD: a visible running cybernetic sink-machine (relays, pipes, water clock) + switchboard archive | institutional green/steel, water cyan |
| 06 | office archive palindrome + NOWHERE stamps | grey office + stamp red |
| 07 | burning prints, empty thrones | fire on monochrome |
| 08 | needle's eye + green vector CRT | phosphor green + desert gold |
| 09 | glass-shard calf — must move, turn, have mass | gold/black, foundry orange |
| 10 | REBUILD: 6-storey cutaway dollhouse with marionettes passing blame floor to floor | dollhouse pastels |
| 11 | workers' pixels become the meal; brands/ads | Kodachrome food colour |
| 12 | empty revolving door, press flashes, Scher type wall | black/white + flash |
| 13 | natural dawn relay | natural colour, no grade tricks |

## Shared assets (build first, reuse everywhere)
- `library/` — `library/LIBRARY.md` + `library/library.json`: tagged clip catalogue
  (motif, brand, wealth, worker, sink, frog, corporate, ad), with source URLs, in/out,
  resolution, and 1 contact frame each in `library/frames/`.
- `cast/` — `cast/CAST.md`, `cast/cast.py`: the recurring animated cast drawn in code,
  usable in several media: **the Oracle** (Buffett caricature, cutout/silhouette/line
  variants), **the Frog**, **the Camel**, **the Little House**, **the Widow's two coins**,
  **the Empty Chair**, plus turnaround/expression sheets and short animation tests.

## Deliverables per film (in `NN-slug/final/`)
- `final/final.py` (renders), `final/out/final.mp4` (whole song, 1920×1080 or 1280×720,
  24 fps, master muxed unaltered, < ~120 MB), `final/FINAL.md` (acts with timecodes,
  motifs/cast used, money shots used, cut list, sources), `final/final-strip.jpg`
  (1 fps tile), `final/source-ledger.json`.

## THE ORACLE — make him SINISTER (director's note, 2026-12-10, binding for cast critic/repair and all films)
The first pass is too cuddly — a friendly grandpa avatar. Keep the charm as the MASK and let
the menace show through it:
- **The smile that never reaches the eyes.** Mouth grins; eyes are flat, hooded, watching.
  Glasses lenses go **opaque with reflected numbers / ticker tape / gold glint** so we often
  can't see his eyes at all. Lenses that flare white on a beat.
- **Scale and angle.** Shoot him from below, huge, or as a vast shadow on the wall behind
  workers; or tiny and far away while his shadow/glasses fill the frame. Never eye-level cosy.
- **Asymmetry and attitude:** one eyebrow raised, head tilted, 3/4 views, leaning in.
- **Hands:** long fingers around the Cherry Coke can; a hand stroking the frog's pot lid;
  a hand turning the burner up a notch while the smile holds; coins sliding into the palm.
- **Light:** hard underlight or a single desk lamp; deep shadows; the glint of the glasses
  the only highlight. The back-view silhouette must read as HIM (glasses arms over the ears,
  white wisps, Coke can in hand, newspaper) and feel like someone watching the world from a window.
- **Behaviour in films:** he is never seen doing anything wrong — he just smiles, sips,
  and the water gets hotter. He turns the burner up. He folds the newspaper and the
  workers vanish. That calm is the horror.
Still drawn/stylized, never photoreal, never generated "footage".

## DISK BUDGET (binding — the disk filled up once)
Disk is shared by all agents and limited. Keep each film's caches under ~1.5 GB: cache decoded
clips at render size only (uint8, not float), delete frame dumps / critic frames / debug
renders once used, and never cache full-length raw frame arrays. Before finishing, delete
everything under final/out/ except final.mp4 and small json.
