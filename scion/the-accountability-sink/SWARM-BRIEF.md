# SWARM BRIEF: look test sheets for THE ACCOUNTABILITY SINK

You are one SCION swarm making the **look test sheet** for one music video of the album *THE ACCOUNTABILITY SINK* (13 tracks, songs by Treblo). Your film's lead swarm and two supporting swarms are named in `swarms/films.json`. Their prompts are in `swarms/<ID>.md`, copied verbatim. **Read all three in full before you make anything, and work as they say:** the theorem, the native primitives, the hard proof, the invariants and the bar. The lead swarm leads; the two supporting swarms each change something specific that you can name. The regime (e.g. Parasitism, Mutualism) is an ecological relation between parts of the image. Make it literal in the mechanics, not a caption.

Everything is relative to `moto/scion/the-accountability-sink/` (absolute path `/home/user/moto/scion/the-accountability-sink`).

## What exists (read; do not rewrite)
- `BIBLE.md`: the slate. Your film's section has a thesis, a defining passage and an archival plan. It is a starting hypothesis; you may overturn it if the swarm prompts demand something stronger. Say why.
- `lyrics.md`: the words of record. `cues.json`: every lyric line timed in seconds (or `timed:false`). `src/beatgrids.json`: beat times, sections, ending.
- `.masters/NN.ogg`: the unaltered master for track NN. Never alter the music. You may excerpt it for the motion test.
- `archive/shortlist.json` and `archive/sheets/NN.jpg`: footage candidates from the Moving Image Archive (Cineosis Lab). Each hit has `videoUrl` (an mp4 shot, downloadable with curl from the r2.dev CDN), `thumbnailUrl`, title, year, in/out.
  - You may run new searches: `curl -s -X POST https://www.movingimagearchive.com/api/search -H 'content-type: application/json' -d '{"query":"..."}'` returns `clips[]` with the same fields. Wait ≥ 2.5 s between calls.
  - The lab's offline index is `/home/user/cineosis-lab/lab/cache/` (`corpus.json`, `emb.npy`: CLIP ViT-B-32 **laion2b_s34b_b79k**). There are 409 local clips in `/home/user/cineosis-lab/lab/clips/<id>.mp4`.
- `03-annual-report/`: the pilot (code-drawn split diptych, measured invariants, critic round 1). Its METHOD.md shows the house standard.
- Other SCION films for reference: `/home/user/bolas/paeleo/` (e.g. `the-universal-boxback/`, `corrugated-sky/`, `mesa-chip/m1-tekle` …) and `bolas/paeleo/scion/README.md` (the 15-point doctrine).
- Tools: Python 3 with numpy, PIL, librosa, open_clip + torch (CPU), ffmpeg, fonts in `/usr/share/fonts`. No GPU. Four CPU cores are shared with other swarms, so keep renders modest: ≤ 960×540, ≤ 12 s of motion, and render with ≤ 2 processes.

## Deliver (all inside `NN-<slug>/` from films.json; create it)
1. `looks/test-sheet.jpg`: **at least 3 genuinely different looks** (A, B, C…), each shown at **the same 3 measured moments** (the defining passage plus two others, times from `cues.json` or `beatgrids.json`), as a labelled grid.
   - Each label: look name, cue time, the lyric at that time, and which swarm primitive the cell demonstrates.
   - Looks must differ in *mechanism* (how the image is made and moves), not just in colour grading. At least one look must be something you believe has never been made: say what makes it new.
   - Every cell is rendered by your code. Where the look uses archive footage, use real frames from downloaded shots (cite each shot id).
2. `looks/motion-test.mp4`: ≤ 12 s, ≤ 960×540, of your strongest look on the defining passage, muxed with the matching excerpt of the master (`ffmpeg -ss <t0> -t <dur> -i .masters/NN.ogg`), with the picture locked to the measured cues.
3. `looks/LOOKS.md`:
   - **Swarm reading.** For each of the 3 prompts: its theorem/thesis, its hard-proof scene, the primitive you took from it, and what you refused from it and why. Quote briefly.
   - **The looks.** For each look: mechanism, genome (the parameters in code), the regime made literal, and its risks.
   - **Your pick and why.**
   - **One measured invariant** with the measurement, plus what is only perceptual.
   - **A source ledger:** every archive shot used (id, title, year, in/out, url), with rights marked "candidate, unchecked".
4. `src/` with the code that renders the sheet and the motion test, deterministic and rerunnable: `python3 -I src/looks.py`.

## Hard rules
- **No likeness of a real person is synthesised.** No faces or bodies drawn to resemble Warren Buffett, and no fake news, broadcasts, obituaries or documents that could pass as real. Emblems, hands, silhouettes, objects and real archival footage are fine.
- **Archive footage.** No identifiable private individuals (home video, graduations, patients) used for satire. Do not use *All My Babies* as ironic material.
- **The song is unaltered.** Do not quote real public statements as on-screen text without a source line.
- **Do not edit** files outside your `NN-<slug>/` folder. Downloaded clips go in `NN-<slug>/out/` (gitignored).
- **Honesty.** Label every claim measured, structural, perceptual or unknown. If something fails, say so.
