# Layer 3 — the Atlas sweep

Layers 1 and 2 tested 44 of the Atlas's 443 lineages. Layer 3 tests **every remaining
lineage** (398, partitioned into 13 pools of ~31 in `sweep/pools.json`, dealt round-robin
across families so each film gets lineages it would never have chosen) and then tests
**groups** of them as ensembles.

## Contract per film `NN` (work in `sweep/NN/`)

### Stage S — singles (two agents per film, pool halves "a" and "b")
For every lineage id in your half of `pools[NN]`:
1. Read its verbatim text: `python3 sweep/scion_text.py ID` (any namespace).
2. Extract **what it says**: its one mechanism / constraint / regime in ≤ 20 words,
   in your own words, plus its "bland if" if it states one.
3. Translate it onto THIS song: write `cell_<ID-sanitised>(c)` in
   `sweep/NN/cells_<half>.py` returning a 480×270 uint8 frame, using only measured inputs
   from `sweep/harness.py` (`ctx(film,t)`: lyric at t, beat phase, section, rms/onset
   curves; `plate(film,i,at,query=...)`: archival frames, candidate/rights unchecked;
   `search(q)`). The mechanism must be the lineage's mechanism, not a filter
   with its name on it. A cell that would look the same for any other lineage FAILS.
4. Render every cell at the film's defining moment `t_def` (choose it from the film's
   `looks/LOOKS.md` or `mutations/MUTATIONS.md`, or `harness.moments(NN)[2]`; state it)
   into `sweep/NN/singles-<half>.jpg` with `harness.grid(...)`.
5. Write `sweep/NN/singles-<half>.json`: list of
   `{id, title, family, says, mechanism_on_song, measured_inputs, t, strength 0-3, why}`.
   `strength` is your honest first read; 0 = the lineage does not translate (say why — a
   refusal with a reason is data, not failure).
No lineage may be silently skipped: every id in the half gets a cell or an explicit
`strength: 0` row with a reason.

### Stage E — ensembles (one agent per film)
Read both singles JSONs/sheets, the film's layer-1/2 picks, and BIBLE.md. Build **≥ 8
ensembles** of 2–5 lineages (any from this film's sweep, its assigned swarms, or up to 2
borrowed from other films' sweeps), each joined by a NAMED operator:
- **DRIVE** — a measured signal produced by A sets a parameter of B.
- **HOST/PARASITE** — B lives only on pixels/time A has produced; A pays.
- **MATTE** — A's shape cuts B's image (state who owns the alpha).
- **RELAY** — handoff on measured beats/lines; each lineage owns a span.
- **CONTRADICTION** — two regimes fight for the frame; a measured rule decides the winner.
- **SUCCESSION** — one lineage consumes another across song time (show 3 moments).
- **CHORUS** — ≥ 4 lineages each own one channel (geometry / light / text / time).
Requirements: at least one quintet; at least one ensemble spanning ≥ 3 namespaces; at
least one using a strength-0 single that becomes viable only in combination.
Render `sweep/NN/ensembles.jpg` with `harness.sheet` (row = ensemble, 3 measured moments),
code in `sweep/NN/ensembles.py`, notes in `sweep/NN/ENSEMBLES.md` (operator, who pays,
what the combination says that no single says), and a ≤ 10 s, ≤ 960×540
`sweep/NN/out/ensemble-test.mp4` of the best one with the master excerpt muxed.

### Stage V — independent critic (one agent per film)
Has not seen the makers' reasoning. Looks at the sheets, reads the code. For each
single and ensemble: does the image actually perform the lineage's mechanism (structural
check against the verbatim text), is any claim unmeasured, any rule breached. Writes
`sweep/NN/VERDICT.json` `{singles:[{id, verdict: real|nominal|refused, note}],
ensembles:[{name, verdict: PASS|FAIL, note}], promote:[up to 3 names], breaches:[]}`.
"nominal" = a filter wearing a lineage's name.

## Hard rules (from SWARM-BRIEF.md, unchanged)
- No synthesised likeness of any real person (no Buffett faces/bodies/voices); no fake
  news, broadcasts, filings, obituaries or documents that could pass as real.
- No identifiable private individuals used for satire; never *All My Babies* ironically.
- The song is unaltered. Real public statements on screen need a source line.
- Archive frames are candidates, rights unchecked; downloaded media stays in `out/`.
- Do not edit other films' folders or layer-1/2 files. Commit nothing; the conductor does.

## Conductor's amendment (after films 10–11 singles) — IMAGE FIRST
The first sheets proved the lineages translate, but most cells came out as diagrams,
code listings and UI panels. These are films. From here on:
- **Singles:** the lineage's mechanism must act ON THE PICTURE (archival plate, drawn
  world, light, matter, motion), not be described beside it. At most ~15% of a cell's
  area may be text/UI. If the lineage is itself an interface or code system, find what
  it would DO to an image (e.g. OpenUSD -> layers of film that override each other on
  screen; Builders' game -> the shots obey or refuse the call).
- **Ensembles:** every row must read as a frame from a music video with the sound off.
  Labels go in the caption strip, never in the frame. An ensemble whose frame is a
  diagram FAILS regardless of how clever it is.
- **Critic:** add verdict `diagram` for any cell/ensemble whose frame is mostly
  text/UI, and count them.

## Conductor's amendment 2 — WATCHABLE OR IT DOESN'T COUNT  (user: "none of these are that good for watching")
Supersedes the Stage E and Stage V deliverables above.

**Stage E primary deliverable is now a REEL, not a sheet:**
`sweep/NN/out/reel.mp4` — 30–45 s, 1280×720, 24 fps, the unaltered master excerpt
muxed (use `harness.write_reel`). Pick the 2–3 strongest ensembles and cut them together
on measured beats/lines across one continuous passage of the song (the chorus or the
defining passage). Rules:
- **Motion, not slides.** Archival footage plays as footage (`harness.clip`, never a
  frozen `plate`). Things move every frame: camera drift/push, matter, light, cuts on
  measured hits. No frame may hold still for more than 2 s unless stillness IS the idea
  and the song is quiet there.
- **Full-frame images.** No UI panels, code, charts, ledgers, checkboxes or labels in
  frame. Text only if it is diegetic (a sign, a card, a punched tape) or the lyric of
  record set as type that is itself the image. Explain the mechanism in ENSEMBLES.md.
- **Picture rhythm follows the music.** Cuts/accents land on measured onsets; quote the
  numbers in ENSEMBLES.md.
- **Watch it yourself before finishing:** extract one frame per second
  (`ffmpeg -i reel.mp4 -vf fps=1,scale=320:-1,tile=8x5 sweep/NN/reel-strip.jpg`), Read
  it, and fix anything that is a diagram, blank, static or muddy. Repeat until you would
  keep watching.
Then `sweep/NN/ensembles.jpg` = frames pulled from the reel (3 per ensemble), and the
≥8 ensembles may be documented more briefly in ENSEMBLES.md.

**Stage V critic** must Read `reel-strip.jpg` first and give a `watchable` verdict
(yes/no + the second where it loses you) before anything else, and put it in VERDICT.json
as `{"watchable": bool, "loses_me_at_s": number|null, ...}`.
