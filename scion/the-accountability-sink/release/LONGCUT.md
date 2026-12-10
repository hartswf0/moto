# THE ACCOUNTABILITY SINK: the long continuous cut

**File:** `release/out/accountability-sink-album.mp4` (gitignored; 820.7 MB / 783 MiB)
**Chapters:** `release/out/chapters.txt` (YouTube format)
**Built by:** `release/longcut.py` (re-runnable; see "Rebuild" below)

| | |
|---|---|
| Video | H.264 High@4.0, 1280x720, 24 fps CFR, yuv420p, SAR 1:1, libx264 `-preset slow -crf 25`, ~2.78 Mb/s |
| Audio | AAC-LC 192 kb/s, 48 kHz stereo, encoded once for the whole timeline |
| Frames | 52,900 (= round(T_total x 24)) |
| Running time | 2204.167 s = 36:44.17 (formula 2204.147 s; the difference is under one frame) |
| Container | MP4, `+faststart`, title "The Accountability Sink", artist "Cool Radio" |

## Layout

4.0 s album card ("COOL RADIO / THE ACCOUNTABILITY SINK / a film in 13 songs", 0.5 s fade from black),
then the 13 films in playlist order. After each of films 1-12 there is a 2.0 s interstitial card:
near-black ground, the next track's number and title, no fade (so the hard mid-word cuts at the
ends of 01 and 02 still tear). After film 13 there is a 6.0 s end card: title, "songs by Cool Radio",
and the credit and satire lines, with a 1 s fade to black. All cards are silent (digital silence,
measured at -91 dB).

The end card credit reads "archival footage: Internet Archive / Moving Image Archive collections".
It does **not** say "public domain", because every source ledger still marks rights as *unverified*
(see RELEASE.md, Rights). Change `card_end()` once the clearance pass is done.

Chapter start of film k: **T_k = 4.0 + sum over j<k of (D_j + 2.0)**, where D is the ffprobe
format duration of `<folder>/final/out/final.mp4`.
Total: **T_total = T_13 + D_13 + 6.0 = 2204.147 s**.

| # | film folder | D (ffprobe, s) | T_k formula (s) | T_k (m:ss.ms) | first frame F_k | F_k / 24 (s) | film frames |
|---|---|---|---|---|---|---|---|
| 1 | 03-annual-report | 34.412000 | 4.000000 | 0:04.000 | 96 | 4.0000 | 825 |
| 2 | 01-oracle-of-omaha | 284.955000 | 40.412000 | 0:40.412 | 970 | 40.4167 | 6838 |
| 3 | 02-warren-buffett-1 | 214.750000 | 327.367000 | 5:27.367 | 7857 | 327.3750 | 5154 |
| 4 | 08-camel-through-the-needle | 228.916667 | 544.117000 | 9:04.117 | 13059 | 544.1250 | 5494 |
| 5 | 07-charitable-trust | 81.541667 | 775.033667 | 12:55.034 | 18601 | 775.0417 | 1957 |
| 6 | 04-oracles-moat | 206.291667 | 858.575334 | 14:18.575 | 20606 | 858.5833 | 4951 |
| 7 | 09-golden-calf | 256.333333 | 1066.867001 | 17:46.867 | 25605 | 1066.8750 | 6152 |
| 8 | 05-unaccountability-machine | 71.471000 | 1325.200334 | 22:05.200 | 31805 | 1325.2083 | 1715 |
| 9 | 10-unaccountability-machine-1 | 278.208333 | 1398.671334 | 23:18.671 | 33568 | 1398.6667 | 6677 |
| 10 | 06-buck-stops-nowhere | 148.004000 | 1678.879667 | 27:58.880 | 40293 | 1678.8750 | 3552 |
| 11 | 11-empty-plate | 144.833333 | 1828.883667 | 30:28.884 | 43893 | 1828.8750 | 3476 |
| 12 | 12-warren-buffett | 112.875000 | 1975.717000 | 32:55.717 | 47417 | 1975.7083 | 2709 |
| 13 | 13-eulogy | 107.555000 | 2090.592000 | 34:50.592 | 50174 | 2090.5833 | 2581 |

The timeline is a 24 fps frame grid, so film k starts on frame F_k = round(T_k x 24). Its first
frame is never more than 1/48 s (20.8 ms) from the formula time. The largest offset here is 8.3 ms
(films 3, 4 and 7). Each film's audio starts at sample F_k x 2000 (48 kHz), the same instant as its
first video frame, so every film keeps its own A/V alignment exactly. The card after a film fills
every frame up to F_(k+1). The frame counts sum to 52,900.

These T_k values match the independent table in `RELEASE.md` (written by `chapters.py`).

### YouTube chapters (`out/chapters.txt`)

```
00:00 Album card + 1. The Oracle's Annual Report
00:40 2. The Oracle of Omaha
05:27 3. Warren Buffett (1)
09:04 4. Camel Through the Needle
12:55 5. The Charitable Trust
14:18 6. The Oracle's Moat
17:46 7. The Gospel of the Golden Calf
22:05 8. The Unaccountability Machine
23:18 9. The Unaccountability Machine (1)
27:58 10. The Buck Stops Nowhere
30:28 11. The Oracle's Empty Plate
32:55 12. Warren Buffett
34:50 13. Eulogy For Warren Buffett
```

Stamps are floor(T_k), so each one lands inside the 2.0 s card that names the track. Chapter 1
is at 00:00 because YouTube requires that, and the 4 s album card is shorter than YouTube's 10 s
minimum chapter length. This block is identical to the CHAPTERS block in the RELEASE.md long-cut
description.

On screen, the interstitial cards print the song titles without the record's "(1)" suffixes. The
number on the card tells the two versions apart. Card 9 reads "THE UNACCOUNTABILITY MACHINE (FULL
SIZE)" and card 12 reads "WARREN BUFFETT (WHO'S RESPONSIBLE?)", a lyric line. To use the record
titles on the cards too, edit `ORDER` in `longcut.py` and rebuild. A rebuild re-encodes everything.

## How it is built

1. **Probe.** ffprobe reads each `final.mp4`. The script asserts 1280x720, 24/1, 48 kHz stereo.
   Two masters have Opus audio (02, 12). The rest are AAC.
2. **Cards.** PIL draws the cards (`out/cards/*.png`) in the album's look: a warm near-black
   vignetted ground with film grain, heavy slab capitals (DejaVu Serif Bold) with engraving hatch
   and a drop shadow, gold and copper ink, Charter and Caladea for the small type, and a drain
   roundel as the album's mark.
3. **Video.** Each of the 27 segments (album card, 13 films, 12 interstitials, end card) gets its
   own encode with identical libx264 settings: `-preset slow -crf 25 -profile high -level 4.0
   keyint=96:min-keyint=24:scenecut=40:bframes=3:ref=4`, `setsar=1`, timescale 12288. Each encode
   writes an exact frame count, and the script recounts the frames. The script then asserts that
   all 27 segments carry **byte-identical SPS/PPS** (avcC MD5 `baf30de1...`, listed in
   `out/sps-hashes.txt`). The concat demuxer joins them as a stream copy, so nothing is re-encoded
   at a join and the decoder never changes parameters.
   - Bug found and fixed: in the first pass, the card segments lacked `setsar=1`. Their SPS
     omitted the aspect-ratio VUI while the films' SPS included it, so the hashes split into two
     groups. Cards now go through the same `setsar=1`, and the build refuses to concat if the
     hashes differ.
4. **Audio.** One float32 stereo 48 kHz timeline, zero-filled, 52,900 x 2,000 samples. ffmpeg
   decodes each film's own audio master with no gain, resampling, fade or trim, and the script
   writes it at sample F_k x 2000. It then asserts that the master fits before the next film's
   first frame. Some masters run a few tens of ms past their last video frame (largest: 03, +57 ms;
   01, +54 ms). That tail plays at the start of the following card, unaltered. Then a single
   AAC 192k encode, muxed with the copied video.
5. **Quality and size.** The brief suggested CRF 23. An earlier test at CRF 23 projected about
   1.2 GB (that figure comes from an earlier run and was not re-measured here). CRF 25 gives
   820.7 MB, inside the 600-900 MB target. The average is 2.78 Mb/s, above YouTube's own 720p24
   delivery rate, so YouTube's re-encode stays the quality bottleneck.

## Checks (run `python3 -I longcut.py --verify`; results in `out/verify.json`)

**Duration against the formula.**
- Formula T_total = 2204.147 s.
- Built file: 52,900 video frames (expected 52,900), video duration 2204.1667 s, audio duration
  2204.166 s, container duration 2204.1667 s.
- Difference: +0.0197 s, less than one frame. It is the rounding of the end onto the 24 fps grid.
- Video and audio end within 1 ms of each other.

**Full decode.** `ffmpeg -v error -i accountability-sink-album.mp4 -f null -` reports no errors
over the full 36:44.

**Join check.** The script extracted frames 0.5 s before and after all 26 joins (card to film and
film to card) into `out/joincheck/joins-1.jpg` and `joins-2.jpg`, and every pair was looked at.
Every join shows the expected card, with the right number and title for the next track, on one
side, and the right film's opening or closing image on the other:
- 03's hand; 01's glowing-glasses Oracle at the end and the window silhouette at its start.
- 02's parade and its 0,084,942 counter at the end.
- 08's needle and camel, ending on a green dot.
- 07's "YOU CANNOT MAKE A KING."
- 04's stained glass.
- 09's shards, ending in black.
- 05's machine.
- 10's dollhouse.
- 06's "RELAX." sink.
- 11's red banquet and the silhouette at its end.
- 12's empty revolving door and the fading Oracle.
- 13's city at its start and "REST IN PEACE." with the cherry can at its end, then the end card.

No join shows a grey frame, a smear, a macroblock burst or a frame from the wrong film. The order
matches the director-approved playlist.

**A/V sync** (start, middle and end of the album). Two points inside each film (25% and 75%) are
compared with the film's own `final.mp4`. The video lag is the best match among frames -2..+2;
the audio lag comes from FFT cross-correlation of a 2 s window.

| film | t in film (s) | album t (s) | video lag (frames) | audio lag (samples @48k) | audio corr |
|---|---|---|---|---|---|
| 03-annual-report (start) | 8.583 | 12.583 | 0 | 0 | 1.00000 |
| 03-annual-report | 25.792 | 29.792 | 0 | 0 | 0.99915 |
| 01-oracle-of-omaha | 71.250 | 111.667 | 0 | -2 | 0.99983 |
| 01-oracle-of-omaha | 213.708 | 254.125 | 0 | -2 | 0.99987 |
| 09-golden-calf (middle) | 64.083 | 1130.958 | 0 | 0 | 0.99988 |
| 09-golden-calf | 192.250 | 1259.125 | 0 | 0 | 0.99963 |
| 12-warren-buffett | 28.208 | 2003.917 | 0 | -4 | 0.99984 |
| 12-warren-buffett | 84.667 | 2060.375 | 0 | 2 | 0.99961 |
| 13-eulogy (end) | 26.875 | 2117.458 | 0 | 2 | 0.99984 |
| 13-eulogy | 80.667 | 2171.250 | 0 | 2 | 0.99971 |

Every video lag is 0 frames: the matched frame's mean absolute difference is 0.2-0.8 against 2-70
for its neighbours. Every audio lag is within ±4 samples (≤0.08 ms), which is AAC
re-encode jitter. Correlation with the master is ≥0.999 throughout. Each film plays in the album
exactly as it plays on its own.

**Silence on cards.** Max volume measured 0.5 s into the album card, cards 2, 3 and 10, and the
end card: -91 dB in each (digital zero).

## Rebuild

```
cd release
python3 -I longcut.py --layout   # print the layout table (ffprobe), no encoding
python3 -I longcut.py --cards    # render out/cards/*.png only
python3 -I longcut.py            # full build (~15 min): segments -> out/tmp, concat, audio, mux;
                                 #   writes chapters.txt, layout.json, sps-hashes.txt; deletes out/tmp
python3 -I longcut.py --meta     # rewrite chapters.txt + layout.json only
python3 -I longcut.py --verify   # duration, join sheets, A/V sync -> out/verify.json
```

The build resumes. A segment counts as done only once its `.ok` marker exists, so an interrupted
build (this one was interrupted by a machine restart) picks up where it stopped. Delete
`out/tmp/` to force a clean build. Peak scratch is about 0.8 GB of segments plus a 0.85 GB float
PCM file. All of it is deleted at the end.
