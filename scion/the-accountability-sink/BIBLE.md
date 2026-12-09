# THE ACCOUNTABILITY SINK: SCION film slate

There are 13 tracks and 13 films. Each film has one lead SCION swarm, two supporting swarms, a regime and a cinematic apparatus, as assigned by the producer, and each is built with the SCION doctrine (`bolas/paeleo/scion/README.md`):

* a thesis and a "bland if";
* a hard proof scene first;
* measured invariants;
* an independent critic who never sees the makers' notes;
* honest evidence labels.

Swarm names are lineages, not endorsements.

* **Source of truth for words:** `lyrics.md` (the producer's transcription of the masters).
* **Source of truth for time:** `src/beatgrids.json` (beats, sections, endings) and `cues.json` (each lyric line timed by ASR alignment, or marked `timed: false` for a human). Every cue below is in seconds from the master's first sample and comes from those files. Nothing is hand-timed.
* **Pilot:** `03-annual-report/` (rendered, tests pass, critic round 2 pending).

## Album-wide rules (apply to every film)

1. **The masters are unaltered.** Films lock to the master. The three mid-phrase endings are measured: 01 and 02 are still loud in their last 250 ms, so they are true hard cuts. 03 also ends at full level. 04 trails off (its last audible sound is at 204.4 s of 206.3 s, which matches the "[trails into solo piano chords]" note), so its vocal is cut mid-phrase but the master does not hard-cut. Every film cuts to black on the master's last sample, and none fades early.
2. **No likeness of a real person is fabricated.** Warren Buffett is a living public figure as far as this slate assumes, and the songs are satire that address him as if eulogised. The films:
   * may use genuine, sourced archival material;
   * may not synthesise photorealistic footage, voices or "news" of him, or of anyone real;
   * may not stage a fake broadcast, obituary or document that could be clipped and passed off as real.
   Drawn figures stay emblematic (hands, silhouettes, a man-shaped cut-out, a voting card), never a portrait likeness. The pilot shows hands only.
3. **Quotations.** The lyrics quote real public statements: "Our favorite holding period is forever"; "We delegate almost to the point of abdication"; "My family and I will give up nothing we need or want"; "There's class warfare, all right…". On-screen text may quote these only with a source line, and only once the exact wording is verified against the primary source (the Berkshire shareholder letters, the Giving Pledge letter, the *New York Times* 2006). Lyric paraphrase is never set in quotation marks as his words. The Graeber and Davies lines get the same treatment: cite the book.
4. **Archival footage.** The primary source is the Cineosis Lab archive (movingimagearchive.com shots; see `ARCHIVE-LEDGER.md` and `archive/sheets/`). Use only items whose rights are positively established. "Unknown is not permission" (SCION input `[RIGHTS_SCOPE]`). The candidates in `ARCHIVE-LEDGER.md` carry a public-domain mark in archive.org's own metadata, or are US-government FSA/OWI photographs. That metadata is a lead, not a clearance: each needs a check before release. Press, TV and Berkshire-meeting footage of Buffett is **not** cleared and is not planned. If wanted, it is a fair-use commentary question for the producer to decide with counsel, not one for the swarm.
5. **Text on screen** is diegetic or absent. The critic of the pilot was right that burned-in lyrics break the films' "see it without words" bar. Exceptions are designed into the apparatus: Title after Bass in 02, Identity after Scher in 12, the Life A User's Manual card index in 10, and the ledger strips in 03.
6. **One clock.** Every film that shows a clock binds it to the master's running time from 03:14:00, the pilot's hour. Across the album it is the same night.

---

## 01 · The Oracle of Omaha (4:45 · ~105 BPM · hard cut)
**Lead** PAE:003 Max Ernst, Surreal Collage Grammar · **Support** ALL:068 Powers of Ten, IOW:S184 Harris Matrix · **Regime** Stratigraphic · **Apparatus** hinged copperplate scale collage

* **Thesis.** The barn and the balance sheet are the same object at different scales. A Luke 12 barn, engraved in 19th-century copperplate, is collaged (Ernst, *Une semaine de bonté* grammar) and then zoomed out by powers of ten. Barn → grain elevator → rail yard → holding company → the whole American economy as one engraved granary.
* **Harris Matrix.** Each zoom is a stratum. A stratigraphic graph builds in the corner as each layer is deposited, and the film is literally read from the bottom up.
* **Defining passage.** "$31,500, purchased in 1958" (244.9 s) → "Just the little house" (262.9 s). The zoom finally *reverses*: from the economy back down through every stratum to one small engraved house. Everything above it remains in the matrix.
* **Hard cut** at 284.95 s mid-"means to do—". The last zoom is cut off one power of ten short of its arrival.
* **Archival.** FSA 1938 Omaha photographs of grain elevators and rail yards (LoC 2017762791, 2017762716, 2017762787), engraved into copperplate texture as the middle strata. *American Harvest* (1955) and *Midwest Holiday* (1952) supply grain-motion plates.
* **Bland if** the zoom is a smooth Ken Burns push, rather than hinged plates that visibly swing on their pins.
* **Proof scene.** 244.9–270 s (the reverse zoom to the house).

## 02 · Warren Buffett (1) (3:35 · ~122 BPM · hard cut)
**Lead** MESA:M3 Djibril Diop Mambéty, Griot Collage Cinema · **Support** VID:TITLE_AFTER_BASS, ALL:087 Pigeon (recurrence with accumulating debt) · **Regime** Parasitism · **Apparatus** paper-cut civic parade & bounty

* **Thesis.** A griot's parade passes the same paper-cut civic stage again and again; each pass adds a debt.
  * **Andersson / Pigeon logic.** Recurring tableaux, each slightly worse.
  * **Bass logic.** Title cards cut like Saul Bass paper. Every "Everybody relax. This a ___" (camel 31.6 s, ruler 87.0 s, capital, sow 144.9 s) is a Bass-cut title in which the noun is a paper object that joins the parade.
* **Parasitism.** The parade's bounty (a paper camel loaded with goods) grows only by taking a paper token from each marcher it passes. This is countable, and it is an invariant: the bounty equals the marchers' losses.
* **Defining passage.** "the widow gave two coins" (136.8 s). Two paper coins are the only gift in the film that makes a marcher's stack go to zero.
* **Hard cut** at 214.74 s, mid "making the needle and wider—", as the camel is half through a needle that the parade has been widening.
* **Archival.** *Working Dollars* (1957) and *The Big Board* (NYSE) for stock-ticker parade streamers, cut into paper.
* **Bland if** the titles are just typography on black.
* **Proof scene.** 136.8–160 s.

## 03 · The Oracle's Annual Report (0:34 · pilot) → see `03-annual-report/METHOD.md`
**Lead** OUL:un-homme-qui-dort · **Support** ALL:092 Hands of Bresson, ALL:090 The Clock · **Regime** Competition · **Apparatus** second-person 35mm split diptych

* **Status.** Rendered; all measured invariants pass; critic round 1 answered; round 2 pending.
* **Next.** Replace the drawn right-panel hands with real public-domain factory hands: *Labor of Thy Hands* (1950), *Curtiss-Wright Shorts* (1944), *Look to Lockheed for Leadership* (1940). Time them to the measured hits.

## 04 · The Oracle's Moat (3:26 · radio play · trails off)
**Lead** MESA:M1 Afewerk Tekle, Leaded-Light Monumental Glass · **Support** PAE:002 Lotte Reiniger, PAE:005 Norstein · **Regime** Mutualism · **Apparatus** backlit leaded glass & shadow play

* **Thesis.** "This is not a song. Please watch our video" (0.9 s): the radio play is staged as a church window that never moves. Tekle's rule applies: the glass is cut once, and drama is only light passing through it.
  * **The window.** A triptych: barn (then), Berkshire (now), grave (after).
  * **The shadows.** Reiniger silhouette puppets act the multi-voice parts in front of the glass.
  * **Depth.** Norstein multiplane depth between the puppets and the window.
* **Mutualism.** Puppets and window need each other. A puppet is only visible where the window is lit, and the window only changes where a puppet stands.
* **Defining passage.** "defensible economic moat" (142.6 s). A ring of dark glass (the moat) floods around the central panel and cuts its light off from everyone else.
* **End.** "how reasonably priced…" (trails at about 204.4 s). The light fails one piece at a time as the piano plays out.
* **Archival.** None by design: an all-glass film.
* **Bland if** the glass animates; it must not.
* **Proof scene.** 142.6–170 s.

## 05 · The Unaccountability Machine (1:11)
**Lead** IOW:S111 Homeostat · **Support** IOW:S235 Operational Images, IOW:S080 Mechanical Turk · **Regime** Homeostasis · **Apparatus** 1954 cybernetic relay & vector HUD

* **Thesis.** Ashby's homeostat in a working simulation: four coupled units, each with a needle in a water trough, re-wiring themselves by uniselector until they are stable. The question "where is responsibility?" (40.4 s on) is put to the machine as a disturbance. It absorbs every one, and its needles return to centre. That return *is* the accountability sink.
* **Operational Images (Farocki).** A vector HUD labels what the machine "sees". It never sees a person.
* **Mechanical Turk.** At "Who is responsible…" (64.7 s) the cabinet door opens and shows that the "automation" had an operator inside all along. The operator is drawn as hands only.
* **Invariant.** The homeostat is a real simulation (Ashby's equations); the needles are not keyframed.
* **Archival.** *A Communications Primer* (Eames, 1953; its PD status needs checking, see the ledger) and *The Nation at Your Fingertips* (1951; telephone switching) for relay inserts.
* **Bland if** it looks like a sci-fi UI.
* **Proof scene.** 40.4–71.5 s.

## 06 · The Buck Stops Nowhere (2:28 · ~142 BPM)
**Lead** ALL:086 Songs from the Second Floor (a tableau that accumulates pressure) · **Support** OUL:cercle-vicieux, PAE:048 State Machines · **Regime** Stigmergy · **Apparatus** palindromic grey desk-ring tableau

* **Thesis.** One fixed grey office tableau: a ring of desks around a coffin ("Bring the coffin in", 14.6 s). A single banknote (the buck) passes desk to desk.
  * **State machines.** Each clerk is a state machine that can *refuse*: they pass the note on, stamp it, or file it. None is allowed to keep it.
  * **Stigmergy.** Clerks act only on marks left by the previous clerk (stamps, sticky notes), never on each other.
  * **Cercle vicieux.** The ring is palindromic. The second half of the film is the first half's state sequence reversed, so the buck ends where it started.
* **Invariant.** The buck's location over time is a palindrome, measurable from the state log.
* **Defining passage.** "A moment of silence…" (untimed: ASR missed it; a human sets it). Every clerk stops. The tableau's pressure peaks and the coffin lid lifts a centimetre.
* **Archival.** *Basic Typing* (1944) and *Powers of Congress* (1947) office plates, rephotographed as the grey back wall.
* **Proof scene.** 34.6–62.7 s.

## 07 · The Charitable Trust (1:22 · ~92 BPM)
**Lead** ALL:067 (nostalgia) (anticipated image, vanishing evidence) · **Support** OUL:exercices-de-style-animated, PAE:024 Live2D · **Regime** Decomposition · **Apparatus** eight gilded frames over a hotplate

* **Thesis.** *(nostalgia)* (Frampton) structure: the voice ("You cannot make a king. / You can only ask.", repeated eight times) always describes the *next* image while the current one burns.
  * **The frames.** Eight gilded frames on a hotplate, one per repetition. Each holds the same empty throne rendered in a different style (Queneau, *Exercices de style*).
  * **The throne.** The Live2D layer gives it a parametric breath, as if it could be occupied.
  * **Decomposition.** Each frame chars and curls on the hotplate as the next is placed.
* **Defining passage.** The telephone vocal ("I'm finna face it", near the end). The eighth frame holds no throne, only the hotplate's own coil.
* **Archival.** *Your Social Security* (1940) and *Hope Is in Your Hand* as the "vanishing evidence" plates that burn.
* **Proof scene.** 0–30.5 s.

## 08 · Camel Through the Needle (3:49 · ~96 BPM)
**Lead** PAE:008 Ivan Sutherland, Constraint Sketchpad · **Support** OUL:anemic-cinema, PAE:006 John Whitney · **Regime** Coevolution · **Apparatus** 1963 vector CRT solver & optical rotor

* **Thesis.** On a 1963 vector CRT a camel and a needle's eye are joined by Sketchpad constraints. "Camel passes through eye" is unsatisfiable, so the solver relaxes it the only ways it can: it grows the eye, it never shrinks the camel. That is the song's punchline as constraint math.
  * **Duchamp *Anémic Cinéma*.** Rotor discs with spiral text between verses.
  * **Whitney.** Harmonic rosettes of the coins for the Giving Pledge verse (129.7 s).
* **Coevolution.** Camel and needle scale together. Invariant: the eye/camel width ratio stays below 1 until the final line.
* **Defining passage.** "(pitched-down tape slow) …making the needle any wider" (221.5 s). The CRT refresh visibly slows with the tape. The eye finally exceeds the camel by exactly one pixel, and the beam goes off.
* **Archival.** None. Pure vector, period-faithful.
* **Proof scene.** 190–228.9 s.

## 09 · The Gospel of the Golden Calf (4:16 · instrumental)
**Lead** MESA:M2 Lucasfilm Computer Division 1985 (convex-shard CG) · **Support** IOW:S020 Synchromy, MESA:M4 Mœbius/Otomo · **Regime** Resonance · **Apparatus** ray-traced glass shards & light trails

* **Thesis.** The only wordless film, and the album's idol. A golden calf assembled from convex glass shards, ray-traced (1985 André & Wally B. vocabulary), slowly reassembles itself from market light trails (Mœbius ligne claire, Otomo speed lines).
* **Synchromy (McLaren).** One common source drives sound and image. The arpeggio's pitch classes set shard colour, and its onsets set shard placement. This is measured from the master, not keyed.
* **Resonance.** A shard locks in only when its frequency matches the calf's.
* **Defining passage.** The measured quiet section 201.7–218.9 s (−26.9 dB, the album's only drop). The calf is complete, and the light trails that built it go out. It stands lit by nothing.
* **Archival.** World's Fair 1939 home movies (Medicus collection) refracted inside the shards.
* **Proof scene.** 195–225 s.

## 10 · The Unaccountability Machine (1) (4:38 · ~154 BPM)
**Lead** PAE:114 Niu Lai, Architectural Naïvism · **Support** IOW:S093 Life A User's Manual, PAE:001 Gilliam · **Regime** Confluence · **Apparatus** 6-story cutaway maquette & marionettes

* **Thesis.** Perec's 11 rue Simon-Crubellier, rebuilt as a naïve architectural maquette: six storeys in cutaway, one room per subsidiary.
  * **Room order.** A knight's tour through the rooms, as in Perec.
  * **The "This a sink!" scratches.** Each one is a Gilliam cut-out foot flushing a room's responsibility down a shared pipe stack to the basement.
* **Confluence.** All pipes meet at one basement sink, and all cash risers meet at one rooftop cup ("only Omaha gets the cup").
* **Invariant.** The cash-up and blame-down flows are conserved, and they are visible as a count.
* **Defining passage.** "Here lies Warren Buffett" ×3 (untimed: a human sets it). Three inscription cards in the Perec card-index style, each crossed out, before the scratched "Ev-ev-everybody needs a puppet show" (≈ 224 s per the producer's note "at 3:44"). The marionette strings go slack.
* **Archival.** *A Great Railroad at Work* (1942) on the railroad floor ("When the railroad makes money", 62.8 s); *Twenty-Four Hours of Progress* (1950).
* **Proof scene.** 116.7–150.7 s (the thermostat to "holding period is forever").

## 11 · The Oracle's Empty Plate (2:25 · ~150 BPM)
**Lead** ALL:084 Pickpocket (object transfer as dramatic grammar) · **Support** IOW:S215 Circulating Reference, ALL:061 Matter · **Regime** Extraction · **Apparatus** Bressonian hand-relay & paper swap

* **Thesis.** A Bressonian relay of hands, built from Latour's circulating reference. Farmer's hand → butcher's → chef's → a plate; at each handoff a paper receipt replaces the object (*Matter*: each material keeps its affordance).
* **Extraction.** The final hand receives only paper: "the richest man was the one who brought an empty plate" (76.2 s).
* **Invariant.** Every object passes through exactly one hand per beat-pair, and the chain of reference is unbroken: each receipt names its predecessor.
* **Defining passage.** The gospel choir section (lines untimed, so a human sets it). The relay runs backwards and every receipt is redeemed for its object, except the last.
* **Archival.** *Another Cup of Coffee* (1948) diner plates; *Labor of Thy Hands* (1950); harvest from *American Harvest* (1955).
* **Proof scene.** 58.3–80 s.

## 12 · Warren Buffett (1:53 · ~78 BPM)
**Lead** ALL:070 Report (event and broadcast divergence) · **Support** VID:IDENTITY_AFTER_SCHER, ALL:071 Standard Gauge · **Regime** Occlusion · **Apparatus** strobe press ambush & slab-type walls

* **Thesis.** Conner's *Report* logic: the same short event loops and diverges with each pass. The event is a doorway that a reporter's question never gets through ("Mr. Buffett! I'm sorry, I'll be brief", 31.3 s).
  * **Scher type.** Slab type walls built from the questions themselves ("WHERE DOES IT GO?") occlude the doorway more with each loop.
  * **Morrison's *Standard Gauge*.** The film strip's own edge codes and gauge show as evidence.
* **Rule 2 applies hard here.** The ambushed figure is never shown. The doorway is empty, and the occlusion is the image.
* **Defining passage.** "Who's responsible for the unaccountability machine?" (104.4 s). The type walls close completely and the strobe fires on solid type.
* **Archival.** Newsreel press-pack flashbulb material from *News Magazine of the Screen* (1950–57, Prelinger PD-marked). Strobe frames only; no identifiable subject is presented as Buffett.
* **Proof scene.** 85–112.8 s.

## 13 · Eulogy For Warren Buffett (1:48 · neo-soul; the tracked 163 BPM is likely double-time, about 81)
**Lead** ALL:088 Le Quattro Volte (relaying attention beyond the human lead) · **Support** ALL:085 Jeanne Dielman, IOW:S124 La Région Centrale · **Regime** Succession · **Apparatus** natural-light 35mm post-satire dawn

* **Thesis.** After twelve films of satire, the joke is put down. A real prairie dawn in natural-light 35mm register:
  * **Frammartino's relay.** Attention passes from a grain elevator to a sparrow, to dust in the light, to a worker's thermos, never to a man.
  * **Akerman's routine.** A night-shift worker's commute home, as a measuring instrument.
  * **Snow's nonhuman camera.** The final minute, while "Tell me which one of you deserves to rest in peace" repeats 12 times.
* **Succession.** Each attention-holder hands the frame on. No shot returns to an earlier subject.
* **Defining passage.** The 12× refrain (from 61.8 s). The camera's sweep finds the 03:14 clock from film 03 at 03:16, and the worker finally asleep.
* **Archival.** Ivan Besse amateur films, Britton SD 1938–39 (natural light); *Henry Browne, Farmer* (1942); FSA 1938 Nebraska. This is the most archival film of the slate.
* **Proof scene.** 61.8–107.6 s.

---

## Pipeline (all films)

```
src/analyze.py    masters → src/beatgrids.json   (tempo, beat times, straight-grid fit and residual, sections, vocal proxy, ending)
src/transcribe.py masters → src/asr.json         (word-timed ASR; only for timing)
src/align.py      lyrics.md + asr.json → cues.json (294/347 lyric lines timed; the rest marked untimed)
src/archive_search.py  Cineosis Lab index (offline CLIP search) → archive/candidates.json
src/archive_live.py    movingimagearchive.com live search → archive/live.json
src/archive_sheets.py  → archive/shortlist.json + archive/sheets/NN.jpg (contact sheets)
NN-slug/src/cues.py   film-specific cues measured from the master
NN-slug/src/film.py   frame(i) → PIL image; deterministic
NN-slug/src/render.py frames → ffmpeg, master muxed
NN-slug/tests/        measured invariants → *-tests.json
```

* **Grid caveat (measured).** Several masters drift from a straight tempo grid (p95 residual up to 432 ms on 04, the radio play, and 375 ms on 01). Films lock to the measured `beat_times`, not the straight-grid fit, wherever the p95 residual exceeds 60 ms.
* **Tempo octave.** The tempo octave is not verified for 07, 11 and 13.
* **Audio.** The masters are not committed here; they are already in `The Accountability Sink/`. Point the scripts at a folder holding `01.ogg … 13.ogg` in `sequence.json` order. Their sha256 hashes are in `beatgrids.json`.
