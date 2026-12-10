# REPLICATE: how to build a similar system

This is a practical guide to building a music-video pipeline in which AI agents write deterministic code, cut on measured audio and use public-domain archive film, and to reproducing this project. The story of what happened is in [PROCESS.md](PROCESS.md).

All paths are relative to the project root, `moto/scion/the-accountability-sink/` ([GitHub, branch `ccr-0144d672-iu1vok`](https://github.com/hartswf0/moto/tree/ccr-0144d672-iu1vok/scion/the-accountability-sink)), unless they start with a repo name.

---

## 1. Requirements

**Machine.** The project ran on one Linux container with 4 CPU cores and no GPU, with about 250 GB of disk shared with other work. It filled up once, so budget for it (see §7). Everything is CPU-only.

| need | version used | used for |
|---|---|---|
| Python | 3.13 | everything |
| numpy | 2.x | frames as `HxWx3 uint8` arrays |
| Pillow (PIL) | 13 | drawing, type, contact sheets |
| opencv-python (`cv2`) | 5.x | sub-pixel fills, mattes (GrabCut), warps |
| scipy | 1.x | filters, simulation (homeostat ODEs) |
| librosa (+ soundfile) | 1.x | beat grids, sections, onsets, RMS |
| faster-whisper | 1.2 | word-timed ASR (`small.en`, int8, CPU), for **timing only** |
| open_clip + torch (CPU) | open_clip 4.x | text→shot search over the offline index (ViT-B-32, `laion2b_s34b_b79k`) |
| ffmpeg / ffprobe | 6.1 | decode clips; encode H.264 + AAC; mux the master; strips (`fps=1,tile=`) |
| fonts | DejaVu (`/usr/share/fonts`) | lyric and diegetic type |

```bash
pip install numpy pillow opencv-python scipy librosa soundfile faster-whisper open_clip_torch torch
apt-get install -y ffmpeg fonts-dejavu
```

**Data.**

* **Masters:** `.masters/01.ogg … 13.ogg`, gitignored. Their sha256 hashes are in `src/beatgrids.json`.
* **SCION Atlas:**
  * [hartswf0/bolas](https://github.com/hartswf0/bolas) (default branch `main`), cloned to `/home/user/bolas`;
  * [hartswf0/in-other-worlds](https://github.com/hartswf0/in-other-worlds) (`main`), cloned to `/home/user/in-other-worlds`.
* **Archive index:** [hartswf0/cineosis-lab](https://github.com/hartswf0/cineosis-lab) (`main`), cloned to `/home/user/cineosis-lab`, for `lab/cache/corpus.json` (15,149 shots) and `lab/cache/emb.npy`.
  * Query it with the **same** CLIP weights that built it. With OpenAI weights, scores come out around 0.15 and the results are junk.
* **Network:**
  * `www.movingimagearchive.com` (`POST /api/search` with `{"query": "..."}` returns `clips[]` with `videoUrl`, `thumbnailUrl`, title, year and in/out; wait ≥ 2.5 s between calls);
  * the clip CDN `pub-075ff01374c04555b51c9bc50f258b42.r2.dev`;
  * if you can, the archive.org download nodes (`*.archive.org`) for higher-resolution masters. They were blocked here (see §7).

**Agents.** A workflow runner that can launch LLM agents with tool access (shell, file read/write, image viewing), take a JSON output schema, and compose them with `pipeline()` / `parallel()`. The seven scripts in [workflows/](workflows/) are written for Claude Code's workflow runner: a JS module with `export const meta`, plus `agent(prompt, {label, phase, schema})`, `pipeline(items, ...stages)`, `parallel([...])`, `phase()` and `args`. The prompts are plain text, so the pattern ports to any agent framework.

## 2. Directory layout

```
the-accountability-sink/
  lyrics.md                words of record (human transcription)
  cues.json                every lyric line timed (or timed:false) <- src/align.py
  BIBLE.md                 the slate: per film Lead/Support lineages, regime, apparatus, thesis, proof scene, "bland if"
  SWARM-BRIEF.md           layer-1 contract (look test sheets)        } briefs = templates
  FINAL-BRIEF.md           director's decisions for the finals       }
  ARCHIVE-LEDGER.md        archive candidates (not clearances)
  .masters/NN.ogg          unaltered masters (gitignored)
  src/                     analyze.py, transcribe.py, align.py, archive_search.py, archive_live.py,
                           archive_sheets.py, gather_swarms.py; beatgrids.json, asr.json
  archive/                 queries.json, candidates.json, live.json, shortlist.json, sheets/NN.jpg
  swarms/                  <NS>_<key>.md verbatim prompts, atlas-catalog.json (443), films.json
  sweep/                   harness.py, scion_text.py, pools.json, SWEEP-BRIEF.md, NN/cells_a|b.py, singles-*.json|jpg
  library/                 LIBRARY.md, library.json (+ wealth.json, motifs.json), frames/, sheet-*.jpg, wealth_*.py tools
  cast/                    cast.py (importable), build.py, CAST.md, sheet-*.jpg, test-*.jpg
  NN-slug/                 one per film
    src/  looks/           layer 1 (LOOKS.md, test-sheet.jpg)
    mutations/             layer 2 (MUTATIONS.md, mutation-sheet.jpg)
    reel/                  reel.py, REEL.md, reel-strip.jpg, WATCH.json      (out/reel.mp4 gitignored)
    final/                 final.py, FINAL.md, WATCH.json, source-ledger.json, final-strip*.jpg (out/final.mp4 gitignored)
  release/                 RELEASE.md, release.json, LONGCUT.md, RIGHTS.md, rights-pass.json, thumbs/,
                           build_release.py, chapters.py, longcut.py, thumbs.py, thumbs_longcut.py,
                           ledger_summary.py, rights_pass.py
  process/                 this documentation + workflows/ (the agent scripts)
  .gitignore               .masters/  out/  *.mp4  __pycache__/
```

The convention that makes this work: **heavy media only ever lives under an `out/` folder**, and every `out/` is gitignored. Code, notes, strips, ledgers and verdicts are committed, and each film can be rebuilt from its own script.

## 3. Running each stage

Run everything from the project root unless noted. Use `python3 -I` (isolated mode) for any script that reads downloaded data.

### 3.1 Measure the songs

```bash
python3 -I src/analyze.py .masters src/beatgrids.json           # librosa: beats, grid residual, sections, ending, sha256
python3 -I src/transcribe.py .masters src/asr.json              # faster-whisper small.en, word timestamps
python3 -I src/align.py lyrics.md src/asr.json src/beatgrids.json cues.json   # lines with <40% token match -> timed:false
```

### 3.2 Find archive candidates

```bash
python3 -I src/archive_search.py /home/user/cineosis-lab archive/queries.json archive/candidates.json   # offline CLIP
python3 -I src/archive_live.py archive/queries.json archive/candidates.json archive/live.json           # live API, rate-limited
python3 -I src/archive_sheets.py /home/user/cineosis-lab                                                # shortlist + contact sheets
```

### 3.3 Read any lineage verbatim

```bash
python3 sweep/scion_text.py PAE:003 IOW:S111 OUL:un-homme-qui-dort   # prints each prompt (CLI truncates at 6,000 chars)
python3 sweep/scion_text.py --list allways                           # list ids whose family/id matches
python3 -c "import sys; sys.path.insert(0,'sweep'); import scion_text as s; print(s.text('ALL:086'))"   # untruncated
python3 -I src/gather_swarms.py /home/user/bolas /home/user/in-other-worlds   # copy a slate's prompts into swarms/
```

How the resolver finds each namespace:

| namespace | home file |
|---|---|
| PAE | `bolas/paeleo/scion/swarms.json` |
| MESA | `bolas/paeleo/mesa-chip/swarms.json` |
| ALL | `bolas/paeleo/allways/scion/prompts/scion-NNN-*.md` |
| OUL | `bolas/paeleo/scion/oulipo/prompts/<slug>.md` |
| VID | `bolas/paeleo/scion/videotext/SCION_<KEY>.md` |
| IOW | the JSON object with that `site_id` in `in-other-worlds/library/scion.html` |

### 3.4 Harness helpers (layers 3 onward)

[`sweep/harness.py`](https://github.com/hartswf0/moto/blob/ccr-0144d672-iu1vok/scion/the-accountability-sink/sweep/harness.py):

| function | returns |
|---|---|
| `ctx(film, t)` | measured context at t: lyric of record, beat phase, section, RMS, onset |
| `moments(film)` | three measured moments (strongest onset early, loudest middle, quietest-after-loud late) |
| `search(query, n=8)` | live movingimagearchive.com search (cached) |
| `plate(film, i, at, query=)` | one archival still (candidate, rights unchecked), cached in `out/plates/` |
| `clip(film, i, query=, fps, w, h, max_s)` | **moving** archival frames as a list of `HxWx3 uint8`; use this for anything meant to be watched |
| `grid(cells, path, title)` / `sheet(rows, path, title)` | contact sheets |
| `write_reel(frames_iter, path, film, t0, dur, fps=24, w=1280, h=720)` | pipes frames to ffmpeg and muxes the **unaltered** master excerpt `[t0, t0+dur]` |

A sweep cell is just `def cell_<ID>(c): return frame` in `sweep/NN/cells_a.py`. The minimal reel loop is:

```python
import sys; sys.path.insert(0, 'sweep'); import harness as H
frames = (render(t0 + i / 24) for i in range(int(dur * 24)))   # your deterministic frame function
H.write_reel(frames, 'NN-slug/reel/out/reel.mp4', 'NN', t0, dur)
```

### 3.5 Shared library and cast

```bash
cd cast && python3 build.py sheets && python3 build.py tests      # turnaround/expression sheets, animation tests
python3 -I library/wealth_build.py   # rebuild wealth.json + sheets; needs library/out/work/ (picks, verdicts), which is not committed
```

Use the cast in any film:

```python
import sys; sys.path.insert(0, 'cast'); import cast as C
cv = C.Canvas(1280, 720, bg=C.bg_paper(1280, 720, 'cutout'))
C.render(cv, C.frog(t, heat=0.6), 'cutout', C.fit(C.FROG_BOX, 1280, 720), t=t)
C.finish(cv, 'cutout'); frame = cv.array()
```

### 3.6 Render a final film

Each `NN-slug/final/final.py` is self-contained, deterministic and re-runnable. It caches under `final/out/`, and most of them cache chunks keyed by shot spec so an interrupted render resumes. The usage line is at the top of each file. Examples:

```bash
cd 03-annual-report/final && python3 -I final.py            # -> out/final.mp4 ; --frames 0,279 probes ; --strip
cd 02-warren-buffett-1/final && python3 -I final.py         # ; final.py stills 31 62 107 ; final.py strip
cd 07-charitable-trust/final && python3 -I final.py fetch && python3 -I final.py render 4 && python3 -I final.py strip
cd 11-empty-plate/final && python3 final.py render          # ; render T0 T1 for a preview piece ; still T ; strip
cd 13-eulogy/final && python3 final.py                      # onsets -> edl -> segments -> out/final.mp4 + strips
cd 10-unaccountability-machine-1/final && python3 measure.py && python3 clips.py && python3 final.py --workers 4
```

Self-watch: `ffmpeg -i out/final.mp4 -vf fps=1,scale=320:-1,tile=10x12 final-strip.jpg`, then *look at it*, then look at full frames at each act turn.

### 3.7 Release pack

```bash
cd release
python3 -I build_release.py      # RELEASE.md + release.json (titles, loglines, descriptions, tags, shorts)
python3 chapters.py              # long-cut chapters from ffprobe durations: T_k = 4.0 + sum_{j<k}(D_j + 2.0)
python3 thumbs.py                # 14 thumbnails + cover + thumbs-mobile.jpg ; thumbs.py 11 05 for a subset
python3 thumbs_longcut.py        # six long-cut thumbnail variants + compare sheet
python3 longcut.py               # out/accountability-sink-album.mp4 + out/chapters.txt ; --cards ; --verify ; --layout
python3 -I ledger_summary.py     # archival credits from every source-ledger.json
python3 -I rights_pass.py        # rights-pass.json + RIGHTS.md from each source's archive page
```

## 4. How the workflow scripts orchestrate agents

The scripts are in [workflows/](workflows/). They are copied verbatim from the session, except that the artist name is updated to Cool Radio. Each one is the complete set of prompts for its stage.

| order | script | shape | per item |
|---|---|---|---|
| 1 | [accountability-sink-scion-swarms](workflows/accountability-sink-scion-swarms-wf_f65a22d9-989.js) | pipeline: Swarm → Critic → Repair | film (`args.films`) |
| 2 | [accountability-sink-mutation-swarms](workflows/accountability-sink-mutation-swarms-wf_b7dba64e-e6a.js) | pipeline: Mutate → Judge → Escalate | film (`args.films`, `args.order`) |
| 3 | [atlas-sweep](workflows/atlas-sweep-wf_3182fb7d-884.js) | pipeline: parallel(singles a, b) → Ensembles → Critic | film |
| 4 | [film-reels](workflows/film-reels-wf_be5035ab-433.js) | pipeline: Reel → Watch → Repair | film |
| 5 | [accountability-sink-library-and-cast](workflows/accountability-sink-library-and-cast-wf_8402b7d6-8da.js) | pipeline: Build → Critique → Repair (repair only if `must_fix` is non-empty) | library-wealth, library-motifs, cast |
| 6 | [accountability-sink-final-films](workflows/accountability-sink-final-films-wf_020ee911-e68.js) | pipeline: Build → Critique → Repair | film, shortest first |
| 7 | [accountability-sink-release-pack](workflows/accountability-sink-release-pack-wf_f2f6039b-fa7.js) | parallel(copy → thumbnails, long cut) → Critique → Repair | the pack |

**The pattern.** `pipeline(items, make, critique, repair)` streams each item through the stages on its own. Film 03's critic can start while film 01 is still being built. The conductor ran the lanes **two at a time**, because four CPU cores were shared and every maker also renders. Each stage:

* **Maker prompt.**
  * `COMMON`: where to work (one folder only), what to read first (the binding brief, the bible, cues, the earlier stage's verdict), the shared helpers and network notes.
  * `SPEC`: hard numeric requirements, the self-watch instruction and the files to write.
  * Returns a JSON schema, including `self_doubts` and `problems`, so the maker has to say what is weak.
* **Critic prompt.**
  * Says "INDEPENDENT", and gives the critic only the maker's report and the files. In layer 1 the critic may read the maker's notes only *after* forming a visual verdict.
  * The critic extracts frames itself (`ffmpeg … fps=2`) into a scratch folder and tiles them.
  * Its schema forces `watchable`, `lost_interest_at_s`, `dead_spots`, `content_flags` and an ordered `must_fix`.
* **Repair prompt.**
  * The maker's COMMON + SPEC again, plus `JSON.stringify(report)` and `JSON.stringify(critic)`.
  * "Fix every must_fix and content flag at the root, kill every dead spot, re-render, re-watch the passages you changed, append a Repair section, save the critic's verdict as WATCH.json."

**The briefs as templates.**

* [SWARM-BRIEF.md](../SWARM-BRIEF.md): a deliverable contract (what files, which sizes, which labels).
* [sweep/SWEEP-BRIEF.md](../sweep/SWEEP-BRIEF.md): a combinatorial sweep with named ensemble operators and two dated amendments.
* [FINAL-BRIEF.md](../FINAL-BRIEF.md): the director's decisions, binding rules, a per-film medium/palette table and the disk budget.

Write your own briefs as files the agents must read first, not as prompt text. You can then amend them mid-run (as happened twice here) and every later agent picks up the change.

## 5. The rules that kept the work honest

* **Words and time.** The song is never altered, every cut is measured, and lines that cannot be timed are marked untimed rather than guessed.
* **Likeness.** No synthesised likeness of a real person: presence through caricature, a figure seen from behind, or traces. No fake news, quotes or documents.
* **Hard content line.** No racist caricature; check every archival frame, including fills and mattes. No patients or identifiable private people used for satire.
* **Evidence labels.** Every claim is *measured*, *structural*, *perceptual* or *unknown*. Every archive clip is logged in a `source-ledger.json` with id, URL, page, in/out, resolution and rights status.
* **Watchability bar (from the critics).** A turn every 30-45 s; an escalating midpoint; no holds over 2.5 s; no repeated preset; full frame, with no UI or labels.

## 6. Reproducing this project's films

1. Clone `moto` (branch `ccr-0144d672-iu1vok`), `bolas`, `in-other-worlds` and `cineosis-lab` side by side under `/home/user/`. Several scripts use these absolute paths: change `ROOT`, `P` and `I` at the top of `sweep/scion_text.py`, `sweep/harness.py` and the workflow scripts if your paths differ.
2. Put the 13 masters in `.masters/` as `01.ogg … 13.ogg` and check them against the hashes in `src/beatgrids.json`.
3. Allow the archive hosts (§1). The final scripts re-download their clips into `final/out/` from the CDN URLs in each `source-ledger.json`.
4. Run each `NN-slug/final/final.py` (§3.6). Then run `release/longcut.py` and `release/thumbs.py`.

## 7. Lessons learned: what to do differently

1. **Start with watchable reels.** Make the first deliverable a 30-60 s reel cut to the music, with footage playing as footage, a 1 fps self-watch strip and a critic's "lost interest at" number. Here, three layers of concept sheets came first and the director's verdict was "none of these are that good for watching." Concept work should serve the reel, not replace it.
2. **Bake the critic's checklist into the maker's prompt from day one.** Every reel critic lost interest at around 22-28 s for the same reasons: holds, repeated presets, a middle that sags, dark muddy passages, a cuddly Oracle. Those rules reached the makers only in the FINAL-BRIEF. Put "turn every 30-45 s, no hold over 2.5 s, second half more intense, no diagram, cut on measured onsets" in the first maker prompt.
3. **Actually run the independent critics, and re-critique after repair.** Layers 1-3 specified critics but left none on file, and the finals got one critic pass with no second watch of the repaired render. Budget a second critic for anything you will publish.
4. **Enforce disk budgets from the start.** The disk filled once. Cache at render size as uint8, never as float or full-length raw frame arrays. Delete frame dumps and critic frames after use. Give each film a cap (~1.5 GB here) and have the orchestrator check `du` between stages.
5. **Autosave and commit in a loop.** The container restarted mid-run, and the long-cut build was interrupted by a restart. Commit code, notes and verdicts (not media) every few minutes, and make every render chunked, cached by spec and resumable.
6. **Unblock archive.org (or your best source) before starting.** The proxy refused archive.org download nodes for the whole project, so 276 of the 377 distinct clips in the finals are 320x240 when 640x480 masters exist for many of them (`sharper_source_pending` in [SOURCES.md](SOURCES.md)). Test every source host on day one and get the allowlist fixed before any creative work.
7. **Build shared assets first.** A tagged, eyeballed library (money shots, motifs, stand-ins with `face-never-as-oracle` flags) and an importable cast let 13 makers work in parallel and still look like one album.
8. **Make content checks a frame sweep, not a metadata check.** Every content problem found here (the 1941 parade floats, the patient's hands, "Jungleland", *De Joodsche invalide*) was found by looking at frames at 1 fps over the whole window, fills included. Automate the sweep and make an agent look at it.
9. **Do the rights pass early.** A rights pass that reads each source page and records what the archive states is cheap. Run it when the library is built, not at release, so NEEDS DECISION sources never reach a cut.
10. **Keep the concurrency honest.** Two concurrent lanes on four shared cores was about the limit. Cap each maker's render processes (`--workers`, `OMP_NUM_THREADS=1`) in the prompt.
