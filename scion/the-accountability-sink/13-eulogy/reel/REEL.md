# 13 · Eulogy For Warren Buffett: reel

* **File:** `out/reel.mp4`, 1280x720, 24 fps, 1261 frames, 52.54 s, **9.2 MB**. Audio: `.masters/13.ogg` excerpt 55.008–107.555 s, muxed unaltered by `harness.write_reel` (AAC 160k). The video stream alone is then re-encoded at crf 27 for size, with the audio stream-copied.
* **Code:** `reel.py`. Run `python3 -I reel.py` (about 12 min on 4 processes). `--frames 0,300` writes probe stills. Other outputs: `out/onsets.json` (measured onsets), `out/edl.json` (edit list), and `out/frames.json` (holder and colonisation fraction per frame).
* **Strip:** `reel-strip.jpg` (2 fps, 10x12). Strips were watched after render 1 and render 2; render 2 is the one shipped.

## Passage: 55.008–107.555 s (section boundary → the master's last sample)

The passage runs from the section boundary at 55.008 s (beatgrids) to the end. It covers refrains 4–12 of the measured 12x "Tell me which one of you deserves to rest in peace", including the defining refrain at 61.765 s, and the fade (last audible sound at 107.16 s).

The arc of the picture is night to day. A 1948 worker carries his crate into a dark doorway. At the defining line he is overtaken by the first dawn light. After that, attention relays through nonhuman holders, and the last one, a morning tree, is overexposed by its own compounding light. The reel cuts on the last sample. The master is not a hard cut (it fades), so the picture does not fade early; it simply ends.

## Ideas fused (and why these)

1. **ALL:088 Le Quattro Volte relay + Succession regime (lead).** Nine holders, each played **once, contiguously, at 1.0x**, and no holder ever returns: worker → low fog → bird on a wire → loading tank → barn rafters → swallows' chase → coffee pot → foggy field → morning tree. I chose it because the film's strongest pictures (on the sheets and the contact sheet) are the real archival shots, not the apparatus.
2. **Look A, TENURE SUCCESSION (the best still on the look sheet).** The next holder grows into the frame only where the current one has been **still the longest**. This uses the measured stillness tenure from `looks.stillness_tenure`, 60/40 with seeded value noise, and gives a warm rim on the matte edge. It reads as dawn eating the dark doorway around the worker, and as swallows dissolving into the coffee pot. Colonisation runs for 2.4 s up to 68 % of the frame. It then **snaps to 100 % as a hard cut on the measured downbeat hit**. So every handover is organic and also percussive.
3. **Look D, INTEREST ON LIGHT (the light only, not the satire panel).** Global exposure rises from night (0.92) to morning (1.04) between 60 and 90 s. On the last holder, the light compounds at 4 % per beat from 104.037 s, reaching 55 % of the way to warm white at the last sample. The light grows while the song fades.
4. **Strength-3 single ALL:057 Moments (microevents):** the worker's crate, his crossing into the dark, the empty doorway. This is why the worker shot is the opener.

Refused: Look C's ring camera (seasick, and the 4:3 frame lines are boxy), Look B's ledger, and every diagram-shaped single (Kinoautomat tallies, SHRDLU, Ouarchpo grids). They are clever, but they are not pictures.

## Measured timing (librosa)

`onset_strength` / `onset_detect`, sr 22050, hop 256 (11.6 ms), on the mix and on the HPSS percussive part (`out/onsets.json`).

* **Measured fact:** the strongest percussive hit in each refrain lands **0.975 s after the refrain onset**. Examples: 55.867 → 56.842 (strength 0.97), 61.765 → 62.740 (0.83), 67.663 → 68.638 (0.69), 73.561 → 74.536 (0.57). Each handover target is refrain onset + 0.975 s, snapped to the nearest measured percussive onset (asserted within 0.25 s).
* **Handover cuts (s):** 56.842 (rail yard → worker), **62.740** (worker → fog: the defining line is being sung), 68.638, 74.536, 80.434, 86.332, 92.230, 98.139, 104.037.
* **Punch-in cuts (s):** one per tenure, on the strongest percussive onset clear of the colonisation window. The zoom is 1.34x toward the holder's measured motion-energy centroid, with a 1-frame settle: 64.215 (0.40), 70.113 (0.31), 76.011 (0.26), 83.023 (0.31), 87.806 (0.19), 95.190 (0.47), 101.088 (0.44).
* **Light accents:** every percussive onset kicks the exposure by 0.07 x strength (decay 0.22 s). Each handover hit adds a flash of 0.22 (decay 0.09 s).
* **Motion check (render 2, 160x90 grey):**
  * The mean |Δframe| per second is 1.4–15.3. The swallows peak at 86–92 s. The lowest stretches are the fog (63–66 s), the bird (69–72 s), the rafters (81–83 s) and the foggy field (99–100 s).
  * The minimum frame-to-frame difference is 0.58, so no frame is held still.
  * There are 0 black frames.
  * Video runs 52.542 s against 52.522 s of audio.

## Edit list (master time; footage source seconds)

| reign (s) | holder | source in–out |
|---|---|---|
| 55.008–56.842 | *What Is Business?* (1948): night rail yard, steam | 0.80–2.63 |
| 56.842–62.740 | same film: worker from behind carrying a crate into the dark doorway (B&W, cool) | 9.00–14.90 |
| 62.740–68.638 | Low-Lying Fog: pink first light (plays from 60.34 inside the matte) | 0.00–8.30 |
| 68.638–74.536 | Bird On A Wire: sunrise through cloud | 4.00–12.30 |
| 74.536–80.434 | Loading Tank And Railroad Spur In Morning | 0.00–8.30 |
| 80.434–86.332 | Anatomy Of An Ancient Barn 6: rafters, hard light | 2.00–10.30 |
| 86.332–92.230 | Swallows: Chasing An Intruder | 0.00–8.30 |
| 92.230–98.139 | *This is Coffee* (1961): pot, hands, the little dial, "Coffee" canister (diegetic type) | 0.00–8.31 |
| 98.139–104.037 | Foggy Field: time lapse | 0.00–8.30 |
| 104.037–107.555 | Morning Tree: light compounds; cut on the last sample | 0.00–5.92 |

## Archive sources (all candidates; rights unchecked)

These are the shots already in the film's ledger (`13-eulogy/src/clips.json`, `looks/LOOKS.md` source table), via movingimagearchive.com / the Cineosis Lab CDN:

48e57102 *What Is Business?* (1948) · f96fce81 Low-Lying Fog (2007) · d9902e1d Bird On A Wire (2007) · 5968b39b Loading Tank And Railroad Spur In Morning (2007) · d7afd25e Anatomy Of An Ancient Barn 6 – Rafters (2007) · 34dfbaf9 Swallows – Chasing An Intruder (2007) · 232e5533 *This is Coffee* (1961) · 7258f9e7 Foggy Field – Time Lapse (2007) · 2040b895 Morning Tree (2006).

No new searches were run; the earlier searches found no sleeping worker, sparrow or grain elevator.

Hard rules:
* There is no likeness of Buffett and no synthesised person. The only person shown is an anonymous 1948 sponsored-film worker, seen from behind and used without satire. The coffee film shows hands only.
* There are no quotations, no burned-in text, no panels and no fake documents.
* The song is unaltered.

## Honest weak points

* **Low-resolution sources.** Most sources are 320–426 px wide, upscaled 3–4x. The grain and halation hide this, but the image is soft, especially the bird and tree.
* **Slow middle stretches.** The tank and rafters tenures are mostly camera push plus grain (Δ about 1.6–2.5 grey). They are the slowest 5 s blocks and the likeliest place to lose a viewer before the swallows arrive at 86 s.
* **The worker never reaches the doorway on screen.** He is still mid-walk when the fog takes him at 62.74 s. The worker shot ends at source 14.9, just before he disappears. This is arguably better (dawn takes him, not the dark), but it is not the bible's "worker finally asleep", which no archive shot supports.
* **The colonisation can read as mould or cutout blobs** on warm frames (swallows → coffee at 90–92 s). The matte edge is hard (0.05 rank band), by choice.
* **The relay is nine shots of about 5.9 s each, one per refrain.** The rhythm is regular by design (the refrain is regular). The variety comes from the subjects, not the cutting pattern.
* **No 03:14 clock.** The coffee film's little dial is the only clock, and it is an accident of the archive, not bound to master time.
* **No independent critic has watched it yet.** The motion figures are measured; whether a viewer would keep watching is perceptual and unverified.
