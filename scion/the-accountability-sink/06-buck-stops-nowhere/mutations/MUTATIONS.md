# 06 · The Buck Stops Nowhere: mutation layer (SCION second layer)

This folder holds stronger experiments. They sit next to the conventional look sheet in `../looks/`, which this layer did not touch. Everything here is rendered by one deterministic single-process script:

```
cd /home/user/moto/scion/the-accountability-sink
python3 -I 06-buck-stops-nowhere/mutations/src/graft_swarms.py /home/user/in-other-worlds   # copies the grafted prompts verbatim
python3 -I 06-buck-stops-nowhere/mutations/src/mutations.py all                              # sheet + test + invariant.json + state logs
```

* `mutation-sheet.jpg`: the 3 looks, each shown at the same 3 measured moments.
* `mutation-test.mp4`: look C, 93.50–105.50 s, 960×540, 24 fps, muxed with the unaltered master excerpt from `.masters/06.ogg`.
* `invariant.json`: the measured values below.
* `out/statelog_{A,B,C}.json`: the full decision trace. Each forward decision stores the mark values it read.

## Lead and supports (unchanged)

* **Lead ALL:086** is one fixed tableau. The film obeys "one continuous view without editorial rescue" and "at least two depth planes remain meaningfully active". The camera matrix is a constant (sha `c13386db431a`). The whole look is one room: a ring of 8 desks around a coffin, with an org chart on the back wall ("There's a chart on the wall, every box has a name"). The name lines are left blank.
* **PAE:048** supplies the clerks. Each clerk is a finite-state machine with the states watch / receive(stamp) / hold / offer / refuse / file / still. Refusal has a visible consequence: the buck bounces back, and the holder's next guard forces an offer to its other neighbour. After two refusals the holder files the note, which means a drawer and one held beat. No clerk may keep the buck.
* **OUL:cercle-vicieux** says the "mirrored suffix is derived from the same IDs". The single hinge is the coffin, placed at "A moment of silence…". The backward leg is not scripted. Each clerk pops the top slip from its own pile, a LIFO stack of the slips it stamped on the way in. That slip names the event to undo. The palindrome therefore comes from stigmergy and is not imposed afterwards.

## 1 · The grafts (not assigned to film 06; copied verbatim into `swarms/`)

| id | family | why it pushes 06 hardest | short quote |
|---|---|---|---|
| **IOW:S026** Drip Music (George Brecht, 1959–62) | physical / Fluxus event score | ALL:086's own hard proof has "a cleaner … tries to mop a small leak", so the leak is already in the lead swarm. Brecht turns the leak into the score. Each beat a drop falls on the buck, and the wet ink is the mark. The floor slopes to the **basement sink** (album motif, film 10) under the coffin. | "Minimal instructions transfer creative decisions to material circumstances"; "log actual vs predicted drops" |
| **IOW:S048** Korsakov's information machines (1832) | archive / mechanical query instrument | This graft is the furthest from Andersson. It is a pre-computer pin-and-hole comparator, and responsibility becomes a query that matches records against cards. The **paper strip as ledger** (film 03) becomes the only medium clerks read, and the wall clock is bound to **03:14 + running time**. | "Reconstruct a mechanical comparison rule as an inspectable query instrument"; "Which questions could the apparatus not answer?" |
| **IOW:S013** The Colloquy of Mobiles (Pask & Sonnabend, 1968) | physical / cybernetic sculpture | Pask's mobiles talk to each other through light and mirrors. Here, passing the buck means reflecting a press lamp onto the next person's box on the chart. The photosensitive wall records each implication. The **press flash that never shows the man** (film 12) fires at the hinge. | "Build a responsive sculptural ecology whose interactions can be probed rather than merely filmed"; "Measure response timing and cross-object effects" |

Rejected candidates: IOW:S047 Jacquard, S081 Marey, S108 Magnet TV and S205. Other mutation layers on this album already graft these (see 08 and 09), so using them here would make the album converge. IOW:S111 Homeostat leads film 05.

## 2 · The looks (each is lead ALL:086 × one graft)

All three share the same clock: forward passes on every 4th measured beat from 14.56 s ("Bring the coffin in") to the hinge, the hinge at 95.89 s, and the backward leg on evenly spaced beats from 101.63 s ("Make it quick, make it quick") to 143.77 s. The backward leg is **twice as fast** as the forward leg (49 events in 42 s against 48 in 81 s). The music gives the reversal its own meaning, which is the "second function" that Cercle vicieux asks for. Beats after 133.68 s, where the measured beat list ends, are continued on the measured grid (t0 + n·period).

### A · Drip Ledger: ALL:086 × IOW:S026 (physical process; album motif: the basement sink, 10)
* **Mechanism.** A 216×160 height-field flow simulation on the floor, with 5 cm cells. The terrain is a cone falling 3 cm/m toward the drain under the coffin, plus a fixed-seed roughness. On every measured beat one drop lands on the buck. Water and ink run off at the holder's desk edge and move by pipe-style downhill flux. Ink deposits into the linoleum as a permanent stain (1.2 % per substep), and the drain takes 20 % of whatever reaches it.
* **Stigmergy, literally.** The only routing input is the ink mass in each desk's floor zone. The holder offers the buck to the cleaner neighbour. The receiver refuses if its own stain is more than 0.85 × the holder's + 0.02.
* **Pressure accumulates (ALL:086).** Stained spokes run from desks to the sink. Clerks lift their feet as the wet front reaches their chairs, and this posture state persists.
* **Genome.** `REFUSE=0.85, EPS=0.02, flux k=2.2, deposit=0.012, drain=0.8/substep, drop=1 per beat from 2.276 s`.
* **Measured.** 346 drops; ink in 6.92, left on the floor at the end 6.49, drained 0.43. Most responsibility stays on the floor, and the sink takes about 6 %. Decisions: 37 pass / 16 refuse / 6 file. The forward route sweeps the whole ring twice.
* **Risks.** The ink is legible only once enough has built up (first cell). The drip itself is small at 960 px.

### B · Comparator Tape: ALL:086 × IOW:S048 (constraint system / mechanical query; album motifs: paper strip as ledger and the 03:14 clock, 03)
* **Mechanism.** Every event punches one row of 11 holes into a paper strip lying on a low trestle in the foreground depth plane. The holes record from, offered, and action (pass/refuse/file). Each desk owns a fixed pin card: its own column, the column of the desk three places away, and one action column. Korsakov comparison: the desk's match count is the number of its pins that fall through the OR of the last 4 live rows, shown as amber pins lit on each desk.
* **Stigmergy, literally.** The holder offers to the less-matched neighbour, and the receiver refuses if 2 or more of its pins drop through. On the way back the strip rewinds and the read head backs over each mirrored row. Rows are never un-punched, because paper keeps its holes. Each row is stamped with 03:14 + its event time, and the analog wall clock reads 03:14:00 + master time (03:15:38 at the hinge).
* **Genome.** `CARDS[k] = {k, k+3 mod 8, 8 + k mod 3}`, `window=4 rows`, `refuse if match >= 2`.
* **Measured.** 31 pass / 28 refuse / 6 file. This look has the most refusals: the query machine implicates the desks that most recently handled the buck.
* **Risks.** The hole rows read as texture at sheet size. The strip is readable in motion but small in stills.

### C · Colloquy of Mirrors: ALL:086 × IOW:S013 (optical model + data-driven archive edit; album motif: the press flash that never shows the man, 12). **Strongest; this is the motion test.**
* **Mechanism.** A press lamp sits high on the left. Its beam strikes the holder's hand mirror. The mirror normal is computed from the law of reflection (n = normalize(d_out − d_in)) so that the reflection lands on **the next clerk's box** on the org chart. Holding the buck means pointing at someone. On a refusal the beam takes two bounces, lamp → holder → refuser, and lands back on the holder's box. The back wall is a photosensitive plate. Exposure integrates a Gaussian spot that the angle of incidence stretches into an ellipse, and density follows an H&D curve with a toe, D = 1 − exp(−(E − 0.05)/0.9). When a wall pixel passes D > 0.35 it **fixes the archive frame current at that instant**, taken from *Consumers Want to Know (Part I)* (1960), an office of clerks at desks. The wall becomes a time-stamped mosaic of the archive, developed only where blame was pointed.
* **Stigmergy, literally.** Clerks read only the developed density of the boxes on the wall. They offer to the neighbour with the paler box, and refuse if their own box is darker than 1.3 × the holder's + 0.06.
* **Hinge (95.89–101.63 s).** The buck is laid on the coffin, every clerk goes still, and the lid lifts 10 mm. A flash exposes the whole wall, and the whole archive office develops at once. The **board box at the top is masked from the flash** and from the beam's exposure (measured density at the end = 0.0). The man is never shown.
* **Genome.** `REFUSE=1.3, EPS=0.06, spot sigma=0.16 m, H&D toe 0.05 / scale 0.9, fix threshold 0.35, flash 0.9 over 0.5 s, archive shot 3.10–8.95 s of clip at 8 fps`.
* **Measured.** 44 pass / 6 refuse / 2 file. 99.3 % of the wall is developed by the end. The route is a **trap**: after a first sweep (0→7→…→3) the buck ping-pongs between desks 3, 4 and 5 for most of the film. Pointing exposes the box you point at, so the two neighbours keep implicating each other. I did not design this; the mechanism produced it. It is a real Andersson-style rule consequence, but it leaves five desks idle. A repair experiment would be to let exposure bleed into adjacent boxes, then check whether the ring reopens.
* **Risks.** The beam is the brightest thing in frame, so it could become a "spotlight" that orders attention, against ALL:086. The archive plate after the flash is busy behind the silhouettes.

## 3 · Never seen before (claim: structural; the novelty is unverified)
Look C is a stigmergic photographic plate. It is a back wall that is literally exposed by the act of passing blame, and each developed pixel freezes the archival frame of the moment it was implicated. The routing of blame is read back from that same exposure. The press flash develops everything except the box where the man would be. I know of no film where the decision medium, the photographic record and the archive edit are one and the same buffer. Treat this as a belief, not a survey.

## 4 · Measured invariants (`invariant.json`)
* **Palindrome (measured, all three looks).** The buck's location sequence (99 entries: desks 0–7, coffin = 8) equals its reverse. There is one centre, the coffin, at index 49. The final holder is desk 0, where the buck started. Every backward event's `mirrors` field points to the exact forward event it undoes, and all 9 slip piles are empty at the end.
* **Stigmergy audit (measured).** In every forward decision the logged inputs are mark values for desks only (`routing_inputs_are_marks_only: true`). No input names another clerk's state. Backward decisions read one slip id.
* **Beat lock (measured).** Every pass event lies within 0.4 ms of a measured or grid-continued beat. The hinge and its release sit on ASR segment starts.
* **Fixed camera (measured on the test frames).** The right side-wall strip (rows 20–200, cols 900–959) has max |Δ| = 0 between the first and last frame. The only non-zero differences (≤ 64) fall during the flash decay.
* **Coffin lid (measured in the model).** Peak lift = 0.010 m. On screen this is 1–2 px, so it is perceptual at best, and the glow line under the lid carries it.
* **Asymmetry kept on purpose (measured).** The logical state reverses, but the physical marks do not. A's ink only accumulates or drains, B's holes stay punched, and C's exposure stays developed. That follows S026: "do not automatically reverse physical events". The palindrome holds for the log and fails for the room, and that gap is the satire.
* **Only perceptual (not tested).** Whether a viewer discovers the rule without a key. Whether C's beam over-directs attention. Whether the double-speed return reads as "make it quick". No independent critic has watched this; acceptance is **pending**.

## 5 · Honest notes
* The defining passage "A moment of silence…" is `timed:false` in `cues.json`. I used the ASR segment 95.89–100.87 s from `src/asr.json` and label it as ASR on the sheet. A human should confirm the time.
* I overturned one part of the bible. Its invariant puts the palindrome over film time. Here the palindrome is over **event index**, with the hinge at the moment of silence, not at the film's midpoint (74.0 s). The return leg is compressed into "Make it quick".
* Clerks are emblematic: featureless heads and grey boxes, no likeness. No text quotes anyone, and the chart's name lines are blank. No sound was added; the master is unaltered.
* Rendering used 1 process (ffmpeg `-threads 1`). `out/frames/` holds the 288 test frames.

## 6 · Source ledger
| id | title | year | in/out used | url | rights |
|---|---|---|---|---|---|
| 6bce1199-4b81-59f8-bdeb-5910d7c8c39e | Consumers Want to Know (Part I) | 1960 | shot = clip 3.10–8.95 s (source 111.18–117.03 s; clip in 108.075) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/9f629665-daea-5629-ad6a-7b7a200edea2/v3-ffmpeg-openclip-1/clips/6bce1199-4b81-59f8-bdeb-5910d7c8c39e.mp4 | candidate, unchecked. The workers are visible only as a degraded wall plate and are not singled out. Even so, a check is needed on whether they are identifiable private individuals. |

Swarm prompts: `swarms/IOW_S026.md`, `swarms/IOW_S048.md`, `swarms/IOW_S013.md`, extracted verbatim from `/home/user/in-other-worlds/library/scion.html` by `src/graft_swarms.py` with the same method as `src/gather_swarms.py`.
