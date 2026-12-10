# THE ACCOUNTABILITY SINK: how it was made

> You made money in your sleep.
> They called it a masterpiece.
> Your workers made money losing sleep.
> Tell me which one of you deserves to rest in peace.
>
> *(tracks 03 and 13, [lyrics.md](../lyrics.md))*

Dearly beloved. This is the paperwork behind the funeral: how thirteen songs by Cool Radio became thirteen music videos and one 36-minute album film. It is pieced together from the repository, its git history, the agents' own notes and the critics' verdicts. Where something failed, it says so. Nobody signed a thing, so here is the ledger anyway.

> **Context note (2026-12-10).** Warren Buffett died on December 1, 2026, at 96 (Berkshire Hathaway announcement, reported by AP, CNN and Axios; recorded in [release/VOICE.md](../release/VOICE.md)). The songs were written while he was alive. The slate's rules ([BIBLE.md](../BIBLE.md)) treat him as "a living public figure as far as this slate assumes", and the early release copy said so too. The film build in this repository is dated 2026-12-09/10 and ran on that working assumption until the context change was recorded on 2026-12-10. The album is now released as a **satirical counter-eulogy**, and every "he is alive / the funeral is the bit" line in the copy is withdrawn.
>
> The guard-rails kept throughout:
> * he appears only as a drawn caricature or an archival stand-in seen from behind;
> * no footage, photograph or recording of him is used;
> * no words are put in his mouth beyond his published quotes, with sources;
> * nothing mocks his family, their grief, the burial or his body;
> * nothing is styled as news or as an official obituary.

Companion documents in this folder:

| doc | what it is |
|---|---|
| [PROCESS.md](PROCESS.md) | this narrative, stage by stage |
| [SCIONS.md](SCIONS.md) | every SCION Atlas lineage used or tested, with links to its source; verbatim prompts in [scion-prompts/](scion-prompts/) |
| [SOURCES.md](SOURCES.md) + [sources.csv](sources.csv) | every archival source in the 13 final films, grouped by collection, with rights-pass status |
| [REPLICATE.md](REPLICATE.md) | how to build a similar system: requirements, layout, commands, orchestration, lessons |
| [workflows/](workflows/) | the seven orchestration scripts, which hold every agent prompt used |

**Where things live.** Project root: [`moto/scion/the-accountability-sink`](https://github.com/hartswf0/moto/tree/ccr-0144d672-iu1vok/scion/the-accountability-sink) on branch `ccr-0144d672-iu1vok` of [hartswf0/moto](https://github.com/hartswf0/moto). All rendered video (`*.mp4`) and every `out/` folder are gitignored, so the films themselves are **not** in the repository. What is committed is the code that renders them, the notes, contact strips, ledgers and critics' verdicts. The masters (`.masters/NN.ogg`) are also not committed; their sha256 hashes are in [`src/beatgrids.json`](../src/beatgrids.json).

---

## 0. The goal

Thirteen satirical songs: Luke 12 and Matthew 19 read over Warren Buffett's balance sheet, and then the machine. "He calls it a sink, 'cause it's like a septic tank." Dan Davies' accountability sink is a system that absorbs blame, so that "Responsibility travels downward, profit travels up." The album's frame is a funeral: eulogy, sermon, roast. The brief was one finished music video per song, plus a release pack, made almost entirely by AI agents writing code: no generative video, no synthetic likeness. Every frame is either drawn by deterministic Python (PIL / numpy / OpenCV) or cut from public-domain-leaning archive film, and every cut is timed from measurements of the unaltered master.

The creative engine is **SCION**: a library ("Atlas") of 443 *lineages*. Each is a prompt that names a method or a maker (Max Ernst's collage grammar, Ashby's homeostat, Perec's *Life A User's Manual*, Bresson's hands...) and turns it into a thesis, native primitives, a hard proof scene, invariants and an acceptance bar. A lineage is a constraint generator, not a style filter. The Atlas lives in two sibling repositories:

* [hartswf0/bolas](https://github.com/hartswf0/bolas) `paeleo/`: the PAE, MESA, ALL, OUL and VID namespaces;
* [hartswf0/in-other-worlds](https://github.com/hartswf0/in-other-worlds) `library/scion.html`: the IOW namespace.

### The SCION doctrine (as applied here)

From [`bolas/paeleo/scion/README.md`](https://github.com/hartswf0/bolas/blob/main/paeleo/scion/README.md) (the 15-point doctrine), reduced to the five rules this project actually enforced (see [BIBLE.md](../BIBLE.md)):

1. **A thesis and a "bland if".** Every film states what it argues and the condition under which it has failed (e.g. 01 is bland "if the zoom is a smooth Ken Burns push").
2. **Hard proof first.** Build the hardest scene (the defining passage) before anything else. Track 03 was the pilot for the whole pipeline.
3. **Measured invariants.** Claims are measured from the master or the render (beat times, onsets, a palindrome in a state log, a width ratio), never asserted.
4. **An independent critic** who never sees the maker's notes and judges only the delivered files.
5. **Honest evidence labels.** Every claim is marked *measured*, *structural*, *perceptual* or *unknown*, and every archival frame is a *candidate* until its rights are checked.

To these, the production added **root-cause repair**: a repair agent receives the critic's verdict verbatim and must fix the cause (re-stage the scene, re-pick the source), not patch the symptom.

### The maker → critic → repair pattern

Every stage after the first was run as the same three-step pipeline, one item (film, library half, release task) per lane:

```
maker (builds, watches its own output, returns a structured report)
   → independent critic (gets only the report + the files; extracts frames itself; returns a JSON verdict)
      → repair (gets report + verdict; fixes at the root; re-renders; writes a Repair section; saves WATCH.json)
```

The scripts in [workflows/](workflows/) define it with `pipeline(items, make, critique, repair)`. The structured schemas matter: the critic must answer `watchable: bool`, `lost_interest_at_s: number|null`, `dead_spots`, `content_flags` and `must_fix` (ordered, concrete). The number "where would you reach for the remote?" turned out to be the single most useful signal in the project.

---

## Timeline at a glance (UTC, from git)

| when | stage | commit |
|---|---|---|
| 12-03 | project folder created in MOTO | "Add In Other Worlds and The Accountability Sink across MOTO" |
| 12-09 23:44 | 1. measured cues, BIBLE, archive ledger, pilot 03 | "SCION slate for THE ACCOUNTABILITY SINK..." |
| 12-09 23:57 | archive search (offline CLIP + live), contact sheets | "...search the Cineosis Lab archive for footage" |
| 12-10 00:23 | 2. lineage prompts gathered verbatim | "gather the 40 SCION prompts verbatim..." |
| 00:56 → 01:53 | 3-5. layers 1, 2 and 3 run concurrently; stopped | "Swarms/sweep: outputs at stop (layers 1-3 partial...)" |
| 01:31 / 01:32 | 6. director: "none of these are that good for watching" → image-first and watchable amendments | "image-first amendment", "watchable-reel amendment" |
| 01:59 → 03:49 | 7. 13 watchable reels, critics, repairs | "Reels: repairs for 05 and 07; all 13 reels critiqued" |
| 03:54 | 8. director's decisions: FINAL-BRIEF | "FINAL-BRIEF — director's decisions..." |
| 04:00 | 02 reel: 1941 float shots removed | "remove 1941 float shots with masked/dark-faced figures" |
| 04:47 → 05:21 | 9. shared library + drawn cast; Oracle made sinister; disk budget | "Oracle made sinister", "brief: disk budget" |
| 05:28 → 13:10 | 10. 13 full-length finals: build, critic, repair (container restart before 09:14) | "all 13 final films built, critiqued and repaired" |
| 15:59 → 16:22 | 11. release pack: titles, thumbnails, long cut; artist name set to Cool Radio | "release pack updates", "six long-cut thumbnail variants" |

About 16.5 hours of wall-clock from slate to release pack, on one 4-core CPU container with no GPU, shared by all agents.

---

## 1. Words and time: lyrics, transcription, beat grids, cues

**What it produced.** [`lyrics.md`](../lyrics.md) (the words of record), [`src/beatgrids.json`](../src/beatgrids.json) (tempo, beats, sections, vocal proxy, ending for each master), [`src/asr.json`](../src/asr.json) (word-timed ASR) and [`cues.json`](../cues.json) (every lyric line timed in seconds).

**How.**

* The **words of record** are the producer's transcription of the masters. The ASR is used only for *timing*, never as text.
* [`src/analyze.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/src/analyze.py) (librosa) measures each master: beat tracking, a straight-grid fit with its residual, sections, ending level. It also records the sha256 of each master.
* [`src/transcribe.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/src/transcribe.py) runs **faster-whisper `small.en`** (int8, CPU, 4 threads) with word timestamps.
* [`src/align.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/src/align.py) aligns `lyrics.md` to the ASR words with a monotone dynamic program and fuzzy token matching. A line counts as timed when at least 40% of its tokens match. Otherwise it is marked `timed: false` and left for a human, never guessed.

**Key numbers.** 13 masters. **294 of 347** lyric lines timed. The p95 grid residual reaches 432 ms (04, the radio play) and 375 ms (01), so films lock to measured `beat_times`, not a straight grid. Three songs end mid-phrase; levels in the last 250 ms show which are true hard cuts (01, 02, 03) and which trail off (04).

**Worked.** "Nothing is hand-timed" held for the whole project. Every later agent read `cues.json` and `beatgrids.json`, and most also measured onsets themselves with librosa to cut on.

**Failed / limits.** ASR missed several sung or crowd passages (the "moment of silence" in 06, the gospel choir in 11, "Here lies Warren Buffett" x3 in 10). Those stayed `timed: false`. In 10 the look-sheet agent re-ran faster-whisper on a window (206-232 s) to measure the passage, and in 11 the agent moved the defining passage to a timed line instead of guessing. The tempo octave was never verified for 07, 11 and 13.

## 2. The bible and lineage assignment

**What it produced.** [`BIBLE.md`](../BIBLE.md), the slate: for each film a **Lead** lineage, two **Support** lineages, a **regime** (an ecological relation such as Parasitism, Mutualism or Stigmergy, to be made literal in the mechanics), a cinematic **apparatus**, a thesis, a defining passage with measured times, a "bland if", a proof scene and an archival plan. Machine-readable twin: [`swarms/films.json`](../swarms/films.json). The 39 assigned prompts were copied verbatim into [`swarms/`](https://github.com/hartswf0/moto/tree/ccr-0144d672-iu1vok/scion/the-accountability-sink/swarms) by [`src/gather_swarms.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/src/gather_swarms.py). (The commit message says "40"; films.json yields 39 distinct ids.)

The full Lead/Support table, and what each lineage contributed, is in [SCIONS.md](SCIONS.md).

**Album-wide rules** written here and enforced to the end:

* the masters are unaltered, and every film cuts to black on the master's last sample;
* **no fabricated likeness of a real person** (no synthetic Buffett face, body, voice, "news" or document);
* real public statements appear on screen only with a source line;
* archive footage is a *candidate* until rights are checked ("unknown is not permission");
* text on screen is diegetic or absent.

**Archive search, same night.** [`src/archive_search.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/src/archive_search.py) queries the Cineosis Lab offline index ([cineosis-lab](https://github.com/hartswf0/cineosis-lab) `lab/cache/corpus.json` + `emb.npy`: 15,149 shots, CLIP **ViT-B-32 laion2b_s34b_b79k**). [`src/archive_live.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/src/archive_live.py) hits the live movingimagearchive.com API (`POST /api/search`, rate-limited at ≥ 2.5 s). 39 queries gave 468 live hits, and [`src/archive_sheets.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/src/archive_sheets.py) turned them into shortlists and contact sheets for 11 films. The ledger of candidates is [ARCHIVE-LEDGER.md](../ARCHIVE-LEDGER.md).

* **Lesson recorded at once:** querying the index with the *OpenAI* CLIP weights instead of the laion2b weights it was built with gives scores of about 0.15 and junk results.
* **Exclusions found by looking:** a "gospel choir" query returned identifiable high-school graduation home video, which was excluded. *All My Babies* (1953) was ruled out as ironic material.

**The pilot.** [`03-annual-report/`](https://github.com/hartswf0/moto/tree/ccr-0144d672-iu1vok/scion/the-accountability-sink/03-annual-report) was built first as the hard proof of the whole pipeline: a 34 s code-drawn split diptych with measured invariants and tests ([METHOD.md](../03-annual-report/METHOD.md), [`tests/test_film.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/03-annual-report/tests/test_film.py)).

## 3. Layer 1: SCION swarms and look test sheets

**Brief:** [SWARM-BRIEF.md](../SWARM-BRIEF.md). **Script:** [workflows/accountability-sink-scion-swarms-wf_f65a22d9-989.js](workflows/accountability-sink-scion-swarms-wf_f65a22d9-989.js).

Each film's swarm read its three prompts in full, then delivered `looks/test-sheet.jpg`: at least 3 looks, different in *mechanism* and not just in grade, each at the same 3 measured moments. It also delivered a ≤ 12 s `looks/motion-test.mp4` with the master excerpt, a `looks/LOOKS.md` (swarm reading, looks, pick, one measured invariant, source ledger) and deterministic code in `src/`. Renders were capped at ≤ 960x540 and ≤ 2 processes because four cores were shared.

**Produced.** Look sheets for **9 films** (01, 02, 03, 04, 05, 10, 11, 12, 13), e.g. [01 LOOKS.md](../01-oracle-of-omaha/looks/LOOKS.md) (hinged copperplates, a section in time, a "dollar field") and [05 LOOKS.md](../05-unaccountability-machine/looks/LOOKS.md) (a real Ashby homeostat simulation as an "ultrastable editor"). 06 got as far as `src/look_a.py` and `look_b.py` but no sheet. 07, 08 and 09 had no layer-1 sheet: they went straight to layer 2.

**Worked.** The lineages forced real mechanisms. 05's homeostat is a working simulation (needles are not keyframed); 13 measured its refrain; 01 locked every event to an ASR word onset.

**Failed.**

* **No independent critic verdict was ever written for a look sheet.** The script has Critic and Repair phases, but every LOOKS.md ends with some form of "self-review only, acceptance pending". The run was stopped before the critics reached most films. (01's sheet did get a repair pass.)
* Many cells were **diagrams**: panels, graphs and labelled UI that explain a mechanism beside the picture instead of performing it on the picture.

## 4. Layer 2: mutation sheets

**Script:** [workflows/accountability-sink-mutation-swarms-wf_b7dba64e-e6a.js](workflows/accountability-sink-mutation-swarms-wf_b7dba64e-e6a.js) (Mutate → Judge → Escalate).

For the films without a finished sheet, a mutation swarm browsed the whole 443-lineage [`swarms/atlas-catalog.json`](../swarms/atlas-catalog.json) and grafted 2-3 lineages not assigned to the film, at least one from a distant family. It then rendered 3 hybrid looks (lead x graft) as `mutations/mutation-sheet.jpg` plus `mutation-test.mp4` and `MUTATIONS.md`.

**Produced.** Mutation sheets for **05, 06, 07, 08, 09** ([05](../05-unaccountability-machine/mutations/MUTATIONS.md), [06](../06-buck-stops-nowhere/mutations/MUTATIONS.md), [07](../07-charitable-trust/mutations/MUTATIONS.md), [08](../08-camel-through-the-needle/mutations/MUTATIONS.md), [09](../09-golden-calf/mutations/MUTATIONS.md)). 04's mutation layer has code (`mutations/src/drip.py`, `homeostat.py`) but no sheet or notes. Grafts included IOW:S026 Drip Music, S047 Jacquard, S048 Korsakov's comparator, S081 Marey, S083 Glass Harmonica, S108 Magnet TV, S013, S126, S205, S265 and OUL:le-chant-du-styrene. Agents also refused grafts other films had already taken, to keep the album from converging (06 and 08 say so explicitly).

**Worked.** Several grafts survived all the way to the finals: 05's drip homeostat (the sink as a machine), 06's "Colloquy of Mirrors", 07's burnt prints as conserved particles, and 09's Marey plate and styrene-style process tour.

**Failed.** Same as layer 1: the swarms' own tribunals and the independent Judge step did not run (or did not write files). Every MUTATIONS.md is self-reviewed and "inconclusive".

## 5. Layer 3: the Atlas sweep of the remaining 398 lineages

**Brief:** [sweep/SWEEP-BRIEF.md](../sweep/SWEEP-BRIEF.md). **Script:** [workflows/atlas-sweep-wf_3182fb7d-884.js](workflows/atlas-sweep-wf_3182fb7d-884.js). **Code:** [`sweep/harness.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/sweep/harness.py), [`sweep/scion_text.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/sweep/scion_text.py), [`sweep/pools.json`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/sweep/pools.json).

Layers 1-2 had used 44 of the 443 lineages. Layer 3 dealt the other **398** round-robin across families into 13 pools of 30-31, so each film got lineages it would never have chosen. Two agents per film each took half a pool and wrote one `cell_<ID>(c)` function per lineage: a 480x270 frame at the film's defining moment, using only measured inputs from the harness (`ctx(film,t)`: lyric, beat phase, section, RMS/onset; `plate()`: archival frames; `search()`). Each lineage got an honest strength score from 0 to 3, and "a refusal with a reason is data". Stages E (ensembles: DRIVE, HOST/PARASITE, MATTE, RELAY, CONTRADICTION, SUCCESSION, CHORUS) and V (critic) were to follow.

**Produced.** Singles for **8 films** (03, 04, 05, 06, 10, 11, 12, 13): **244 cells** rendered (`sweep/NN/cells_a.py`, `cells_b.py`, `singles-*.jpg`), 199 of them with JSON rows. 05b and 06 have cells but no JSON. **No ensembles and no VERDICT.json were produced**, and films 01, 02, 07, 08 and 09 were never swept. Overall, 291 of the 443 lineages were touched in some layer and 152 never were (see [SCIONS.md](SCIONS.md)).

**Worked.** The universal resolver [`scion_text.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/sweep/scion_text.py) can print the verbatim text of any of the 443 ids from its home repo. Strength-3 singles fed the reels: IOW:S015 Musicolour (05), ALL:060 (04), ALL:089 (10), IOW:S097 (11), IOW:S028 Legible City (12), ALL:057 (13).

**Failed: diagrams instead of images.** After the first sheets (films 10-11) the conductor wrote the **image-first amendment**: most cells were "diagrams, code listings and UI panels. These are films." The new rules: the mechanism must act *on the picture*, text/UI may cover at most ~15% of a cell, and the critic gets a `diagram` verdict.

## 6. The director's verdict: "none of these are that good for watching"

Partway through the sweep, the user (acting as director) looked at the sheets and motion tests and said **"none of these are that good for watching."** It was the turning point of the project. The conductor wrote **amendment 2, "WATCHABLE OR IT DOESN'T COUNT"**, into the sweep brief: the primary deliverable became a 30-45 s, 1280x720 reel with real footage playing as footage, something moving every frame, no holds over 2 s, no UI, cuts on measured onsets, and a mandatory self-watch through a 1 fps contact strip. The critic had to give a `watchable` verdict and the second where it lost interest *before anything else*. Then the swarm layers were stopped (commit 01:53, "outputs at stop") and a dedicated reel stage replaced them.

**The lesson, plainly.** Three layers of conceptual rigour produced contact sheets that were clever and not watchable. The process should have started with a watchable reel.

## 7. Watchable reels (30-60 s), with maker, critic and repair

**Script:** [workflows/film-reels-wf_be5035ab-433.js](workflows/film-reels-wf_be5035ab-433.js). **Helpers:** `harness.clip()` (moving archival footage), `harness.write_reel()` (muxes the unaltered master excerpt).

Each maker read its film's looks, mutations and strength-3 sweep singles, picked the 2-3 ideas with the strongest *picture* (not the cleverest diagram), and fused them into one 40-60 s reel of one continuous passage. It had to watch its own reel at 2 fps and iterate at least twice. An independent critic then watched it, and one repair pass followed. Each folder has `reel/reel.py`, `reel/REEL.md`, `reel/reel-strip.jpg` and `reel/WATCH.json`. 03's reference reel went through three revisions under the conductor rather than through the critic pipeline.

**Critics' "lost interest at" (reels; the verdict before repair):**

| film | reel length | lost interest at | critic's reason (abridged from WATCH.json) |
|---|---|---|---|
| [01](../01-oracle-of-omaha/reel/WATCH.json) | 50.0 s | **23 s** | near-static barn hold; the hinge mechanic does not read |
| [02](../02-warren-buffett-1/reel/WATCH.json) | 56.8 s | **22 s** | middle sags from 17-40 s; the accumulation does not escalate |
| 03 | 34.4 s | – | reference reel; no independent critic (REEL.md says so) |
| [04](../04-oracles-moat/reel/WATCH.json) | 48.3 s | **26 s** | rich leaded glass, but a repetitive middle |
| [05](../05-unaccountability-machine/reel/WATCH.json) | 57.1 s | **50 s** | boxed near-black cabinet-slit tail; repeated keyset shots |
| [06](../06-buck-stops-nowhere/reel/WATCH.json) | 55.1 s | **37 s** | reversed outro turns dark and muddy (luma 45-55) |
| [07](../07-charitable-trust/reel/WATCH.json) | 58.4 s | **42 s** | last ~21 s is one soft, upscaled coil |
| [08](../08-camel-through-the-needle/reel/WATCH.json) | 49.4 s | **44.5 s** | literal opening; last ~5 s of dot and black |
| [09](../09-golden-calf/reel/WATCH.json) | 59.3 s | **13 s** | 16 s dark, static quiet section |
| [10](../10-unaccountability-machine-1/reel/WATCH.json) | 57.5 s | **24.5 s** | two dead stretches before the puppets-vs-machines half |
| [11](../11-empty-plate/reel/WATCH.json) | 44.3 s | **28 s** | strong hook and centrepiece, sag between |
| [12](../12-warren-buffett/reel/WATCH.json) | 58.8 s | **27 s** | five near-identical dark passes of the empty door |
| [13](../13-eulogy/reel/WATCH.json) | 52.5 s | **26 s** | tank and rafters (20-31 s); blob mattes "look like mould" |

All 12 critiqued reels were judged *watchable*, but the median critic **lost interest at about 26 s**. The FINAL-BRIEF turned that number into its first rule: no second-half sag, and a turn every 30-45 s.

**Content repairs at this stage (candid).**

* **02, the 1941 float shots.** The reel cut real 1941 Kodachrome Krewe of Rex parade floats. One float showed **dark masked faces on a gilded cage**, and other windows held dark-faced masked riders and sculpted faces. 1940s New Orleans carnival floats often used racist caricature. The figures could not be verified at 320x240, so six source windows were cut, including the camel fills and the needle background ([REEL.md, "Content fix"](../02-warren-buffett-1/reel/REEL.md)). The final film's remaining Rex windows were checked frame by frame: 602 frames with 2x crops.
* **03, the patient's hands.** Revision 2 used an elderly *patient's* hands from *Mental Hospital* (1953) as the sleeper plate. That breaks the rule against using patients and people in vulnerable settings for satire, so Revision 3 replaced it with a non-patient resting hand from *Hi Diddle Diddle* (1943), found by a CLIP search over 24 queries ([REEL.md, "Revision 3"](../03-annual-report/reel/REEL.md)).
* 02 and 06 also had rights and private-individual fixes in their repair passes.

## 8. The director's decisions

**Doc:** [FINAL-BRIEF.md](../FINAL-BRIEF.md) (supersedes the earlier briefs). The reels proved the ideas. The director then asked for full-length films that "go for the jugular" and play as one album film:

* **Money shots, lots of them:** vaults, gold, mints, counting rooms, trading floors, mansions, yachts, private rail cars, banquets, boardrooms, cut hard against workers, sinks and little houses.
* **Recurring motifs** across the album, each rendered in the film's own medium:
  * **the Frog** slowly boiling;
  * **the sink and water**;
  * **workers**;
  * **stock footage of business** (training films, ads, newsreels);
  * **the Berkshire brands**, or their category stand-ins.
* **Buffett's presence, not his face:**
  * a clearly drawn caricature;
  * an archival stand-in seen from behind or in silhouette;
  * traces (the Cherry Coke can, the McDonald's bag, the glasses, the newspaper, the warm empty chair).
  * Never photoreal, and no fabricated quotes or documents.
* **The sinister Oracle** (a binding note added at 04:48): the first cast pass was "too cuddly, a friendly grandpa avatar". Keep the charm as the *mask*:
  * a smile that never reaches the eyes;
  * opaque lenses full of ticker and gold glint;
  * shot from below, or as a vast shadow;
  * a hand turning the burner up under the frog's pot. "That calm is the horror."
* **Hard line:** no racist caricature anywhere. Cut it on sight.
* **Relaxed:** people may now appear, and rights became a later clearance pass: log every source in `source-ledger.json`, but do not let unknown rights stop the edit.
* **Watchability rules from the critics:**
  * acts, with a turn every 30-45 s;
  * no holds over 2.5 s;
  * no repeated preset;
  * cuts on measured onsets;
  * sharp sources;
  * each film keeps its own medium and palette (at most 4 of 13 may be predominantly sepia).

## 9. The shared library and the drawn cast

**Script:** [workflows/accountability-sink-library-and-cast-wf_8402b7d6-8da.js](workflows/accountability-sink-library-and-cast-wf_8402b7d6-8da.js) (three lanes: library-wealth, library-motifs, cast; each built, critiqued and repaired).

**Library:** [library/LIBRARY.md](../library/LIBRARY.md) + [`library/library.json`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/library/library.json).

* **Size.** It held **495 tagged clips** when the final-film makers were briefed. `library.json` now holds 505 records (333 wealth/business + 185 motif, with the overlap merged), each with a contact frame in `library/frames/`.
* **Method.**
  1. Offline CLIP search plus the live API over 60+ motif queries gave ~2,700 candidates.
  2. Thumbnail review grids cut those down to picks.
  3. Each pick was downloaded and viewed at the 15%, 50% and 85% points.
  4. In/out points were narrowed to the usable window.
* **Ranking and tags.** Top 25 money shots ranked; Oracle stand-ins tagged and re-audited so that only figures seen from behind or in silhouette remain; face-showing executives flagged `face-never-as-oracle`.
* **Critic → repair.** Re-viewed all 34 oracle clips (21 lost the tag), fixed false tags, and swept 143 risky clips at 1 fps (1,387 frames). Whole sources were dropped for content: *De Joodsche invalide* (1939), *Out West* (1918), and the Wathen World's Fair "Jungleland" frames (colonial human-zoo imagery).

**Cast:** [cast/CAST.md](../cast/CAST.md) + [`cast/cast.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/cast/cast.py).

* **Characters.** The Oracle, the Frog, the Camel, the Little House, the Widow's two coins, the Empty Chair and the Sink. Each is a pure function of time and pose, drawn in code.
* **Rendering.** One renderer draws them in four media (`cutout`, `line`, `silhouette`, `glass`) at 4x supersampling.
* **Assets.** Turnaround, expression and hand sheets, plus animation tests (`test-*.jpg`).
* **Repair.** The critic pass, together with the sinister note, made the Oracle menacing: opaque glinting lenses, underlight, a long hand on the Coke can and the burner.

**Failures here.**

* **320x240 sources:** 399 of the 505 library records are 320x240.
* **archive.org blocked by the proxy.** The obvious fix for low resolution was to fetch the 640x480 Prelinger masters from archive.org. The session's network proxy refused the archive.org download nodes (`dn*.archive.org`, HTTP 403), and a retry on 2026-12-10 failed the same way. The library therefore logs a `sharper_source_pending` item and file for 345 records and uses the movingimagearchive copy (see [SOURCES.md](SOURCES.md)). Only the archive.org *metadata* API was reachable.
* **The disk filled up** while library, cast and the first final builds ran at once. Agents had been caching decoded float frame arrays and full-length frame dumps. A binding **DISK BUDGET** went into the brief at 05:21: ≤ ~1.5 GB of cache per film, cache at render size in uint8, delete frame dumps once used, and leave only `final.mp4` and small json in `final/out/`.

## 10. Thirteen full-length finals: build, independent critic, repair

**Script:** [workflows/accountability-sink-final-films-wf_020ee911-e68.js](workflows/accountability-sink-final-films-wf_020ee911-e68.js). Films were queued shortest first (03, 05, 07, 13, 12, 11, 06, 04, 02, 08, 09, 10, 01), so early results arrived quickly.

* **Maker.** Covers the whole song at 1280x720, 24 fps, H.264, master muxed unaltered, under ~120 MB. Uses the library and imports `cast.py` (never copies it). Watches its own 1 fps strips and full frames at every act turn. Writes `final/final.py`, `final/FINAL.md` (acts, motifs, money shots, cut list) and `final/source-ledger.json`.
* **Critic.** An "independent, demanding viewer-critic". Extracts frames at 2 fps itself and checks:
  * where would you reach for the remote?
  * is the second half more intense than the first?
  * are the money shots real?
  * is the Oracle sinister?
  * any repeated presets, holds over 2.5 s, upscaled mush, or caricature in any frame (fills included)?
* **Repair.** Fixes every `must_fix` at the root, re-renders, re-watches, appends a Repair section to FINAL.md and saves the verdict as `final/WATCH.json`.
* **Rebuilds.** 05 was rebuilt as a visible running cybernetic sink-machine and 10 as a six-storey cutaway dollhouse.

**Critics' verdicts on the finals (before repair):**

| film | length | final.mp4 | lost interest at | must-fix items | first must-fix (abridged) |
|---|---|---|---|---|---|
| [01](../01-oracle-of-omaha/final/FINAL.md) | 4:45 | 110 MB | **271 s** (of 285) | 11 | rebuild the ending: the house-glyph field must read as little houses |
| [02](../02-warren-buffett-1/final/FINAL.md) | 3:35 | 113 MB | **48 s** | 11 | re-stage the ending so the needle is a real needle and escalates |
| [03](../03-annual-report/final/FINAL.md) | 0:34 | 45 MB | **31 s** (of 34) | 8 | re-stage the reveal so the Oracle is actually sinister (real low angle) |
| [04](../04-oracles-moat/final/FINAL.md) | 3:26 | 110 MB | never | 11 | make the moat flood actually happen on "defensible economic moat" |
| [05](../05-unaccountability-machine/final/FINAL.md) | 1:11 | 61 MB | never | 9 | Oracle sinister, not cuddly: from below, hard cyan underlight |
| [06](../06-buck-stops-nowhere/final/FINAL.md) | 2:28 | 106 MB | never | 10 | mirrored ticker text in the lenses reads backwards |
| [07](../07-charitable-trust/final/FINAL.md) | 1:22 | 63 MB | **14 s** | 10 | Act I preset fatigue: break the "tilted print + blob burn" loop |
| [08](../08-camel-through-the-needle/final/FINAL.md) | 3:49 | 90 MB | **177 s** | 11 | Act VI deflates at the song's loudest moment |
| [09](../09-golden-calf/final/FINAL.md) | 4:16 | 105 MB | **66 s** | 9 | all 7 Oracle shots use the same front-on, eye-level, grinning preset |
| [10](../10-unaccountability-machine-1/final/FINAL.md) | 4:38 | 107 MB | **120 s** | 11 | money shots play too small to be money shots |
| [11](../11-empty-plate/final/FINAL.md) | 2:25 | 87 MB | never | 8 | Oracle busts are frontal, eye-level, friendly |
| [12](../12-warren-buffett/final/FINAL.md) | 1:53 | 114 MB | **36 s** | 9 | the defining passage must land: the largest slabs on the wall |
| [13](../13-eulogy/final/FINAL.md) | 1:48 | 66 MB | **29.5 s** | 8 | Act I sag at 29.5-36.6 s: split the shadow holds |

"never" means the critic did not lose interest (`lost_interest_at_s: null`). Every WATCH.json is the verdict on the render *before* repair. The repairs are documented in each FINAL.md's "Repair" section, but **no second critic watched the repaired films**, so the post-repair watchability is the makers' claim, not a measured verdict. All 13 critics judged their film watchable. Compared with the reels' median of ~26 s, the critics stayed with 4 of 13 finals all the way through and with 3 more for at least 2 minutes (01, 08, 10).

**Recurring critic findings across films:**

* **The Oracle was not sinister enough.** He was too often a frontal, eye-level, friendly preset (03, 05, 09, 11). The fixes were low angles, opaque lenses, underlight and scale.
* **Preset fatigue.** The same move repeated without revealing more (07, 09).
* **Endings that deflate** (01, 02, 08).
* **Money shots too small or too soft** (10).
* **Text artefacts:** the mirrored lens text in 06.

**Failures here.**

* **Container restarts.** The container restarted at least once mid-build. The commit "save state after container restart" (09:14) and the autosave commits exist because uncommitted renders and caches were at risk, and the long-cut build in stage 11 was also interrupted by a machine restart (see [LONGCUT.md](../release/LONGCUT.md)). The scripts were made re-runnable and chunk-cached for this reason (e.g. 02's `out/chunks` keyed by shot spec).
* **Low-resolution sources everywhere.** Of 377 distinct clips across the finals, 276 are 320x240. The per-film media in the FINAL-BRIEF table (copper engraving, paper cutouts, leaded glass, green vector CRT, dollhouse) are partly a strategy to make 320x240 look intended.
* **Rights.** Every ledger row is marked unverified. See stage 11.

Sources for all 13 finals: [SOURCES.md](SOURCES.md).

## 11. Release pack: titles, thumbnails, long cut

**Script:** [workflows/accountability-sink-release-pack-wf_f2f6039b-fa7.js](workflows/accountability-sink-release-pack-wf_f2f6039b-fa7.js) (two makers in parallel, then one critic, then one repair). **Docs:** [release/RELEASE.md](../release/RELEASE.md), [`release/release.json`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/release/release.json), [release/LONGCUT.md](../release/LONGCUT.md), [release/RIGHTS.md](../release/RIGHTS.md).

* **Order and copy.** A playlist order with a rationale: an arc from cold open → myth → parade → needle → charity → moat → idol → machine → bigger machine → coffin → empty plate → ambush → eulogy, with the wordless calf as the hinge between side A and side B. Each video gets a YouTube title plus 2 A/B alternates, a logline, a description with credits and a satire disclaimer, a pinned comment, 15 tags, and 3 vertical Short cuts with exact timecodes. Built by [`build_release.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/release/build_release.py) and [`ledger_summary.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/release/ledger_summary.py).
* **Thumbnails.** 14 thumbnails at 1280x720 plus a 3000x3000 cover, chosen by a 2 fps scan of every film ([`thumbs.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/release/thumbs.py)). They were tested at 168x94 and 320x180 on white and dark backgrounds ([thumbs-mobile.jpg](../release/thumbs-mobile.jpg)), and six long-cut variants were made ([`thumbs_longcut.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/release/thumbs_longcut.py)).
* **The long cut.** One continuous album film, **36:44** and 820.7 MB at 1280x720: a 4 s album card, the 13 films in playlist order with 2 s silent interstitials, and a 6 s end card. Each film's audio is its own master, placed frame- and sample-exactly ([`longcut.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/release/longcut.py)). YouTube chapters come from ffprobe durations ([`chapters.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/release/chapters.py)).
* **Rights pass.** [`rights_pass.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/release/rights_pass.py) read every source page: **224 of 236 source films are cleared on record** (the archive page states public domain), and **12 need a decision**. This is evidence for a human sign-off, not a legal opinion.
* **Critic → repair.** "(satire)" was added to titles that could read as a death notice. Four thumbnails were rebuilt. The repair also added the line "Warren Buffett is alive. This is satire, not a death notice." That line was **withdrawn** on 2026-12-10, after the context change above. [release/VOICE.md](../release/VOICE.md) now governs all copy: lyrics are quoted verbatim from `lyrics.md`, the voice is the album's funeral/sermon/roast register, and the closing line is a dated counter-eulogy note.
* **Artist name.** Set to Cool Radio across the pack.

**Still open (publishing gates in RELEASE.md):**

* the playlist and long-cut links can only be filled in at upload time;
* the animation credit line needs director sign-off;
* rights sign-off for the 12 undecided sources.

---

## What worked and what didn't, overall

**Worked**

* **Measured time.** One source of truth for words (`lyrics.md`) and one for time (`beatgrids.json`, `cues.json`, onsets measured per film). Nothing was hand-timed.
* **The critic's single number.** "Lost interest at N s" was concrete, comparable between films and directly actionable.
* **Shared assets before films.** One library and one importable cast let 13 parallel makers share a visual language without copying code.
* **Hard lines enforced by looking.** The content problems that were found (the 1941 floats, the patient footage, the Jungleland frames, *De Joodsche invalide*) were found by agents viewing frames, not by metadata.
* **Honest labels.** The files say "self-review only", "pending" and "unverified" where that is the truth, which made this record possible.

**Didn't**

* **Concept before watchability.** Three SCION layers produced explanatory sheets and diagrams. The director's "not watchable" came after about 2 hours of work that mostly did not reach the screen, except for a handful of grafts.
* **Critics that were specified but never ran.** Layers 1-3 have no independent verdicts on file, and the finals got one critic pass with no re-check after repair.
* **Infrastructure.** archive.org downloads were blocked for the whole project, the disk filled, and the container restarted. Each was absorbed with workarounds: `sharper_source_pending`, the disk budget, autosave commits and re-runnable chunked renders.
* **Resolution.** Most of the archive is 320x240. The films hide it with stylised media rather than solving it.

How to do it better is in [REPLICATE.md](REPLICATE.md#lessons-learned-what-to-do-differently).
