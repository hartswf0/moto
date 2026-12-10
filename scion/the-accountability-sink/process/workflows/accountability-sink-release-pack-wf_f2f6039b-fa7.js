export const meta = {
  name: 'accountability-sink-release-pack',
  description: 'Thumbnails, titles, loglines/descriptions, playlist order and the long continuous album cut for the 13 films',
  phases: [
    { title: 'Make', detail: 'metadata + thumbnails, long cut' },
    { title: 'Critique', detail: 'virality + accuracy critic' },
    { title: 'Repair', detail: 'apply critic notes' },
  ],
}
const ROOT = '/home/user/moto/scion/the-accountability-sink'
const ORDER = `PLAYLIST / LONG-CUT ORDER (director-approved; differs from the original track numbers — keep the original numbers as folder ids only):
 1. 03 The Oracle's Annual Report (0:34) — cold open, "you made money in your sleep"; the 03:14 clock is planted.
 2. 01 The Oracle of Omaha (4:45) — the origin myth: barn → granary → economy → "just the little house"; hard cut mid-word.
 3. 02 Warren Buffett (1) (3:35) — the parade of debts; hard cut mid "making the needle wider—" …
 4. 08 Camel Through the Needle (3:49) — … which this film picks up: the camel and the widening needle.
 5. 07 The Charitable Trust (1:22) — the giving that isn't: "You cannot make a king. You can only ask."
 6. 04 The Oracle's Moat (3:26) — radio play; the moat floods; trails off (side-A close / breath).
 7. 09 The Gospel of the Golden Calf (4:16) — wordless centrepiece: the idol assembles and stands lit by nothing.
 8. 05 The Unaccountability Machine (1:11) — the machine introduced.
 9. 10 The Unaccountability Machine (1) (4:38) — the machine at full size; "Here lies Warren Buffett" x3.
10. 06 The Buck Stops Nowhere (2:28) — the coffin is brought in; the buck circles the office.
11. 11 The Oracle's Empty Plate (2:25) — the meal made of workers; the gospel choir.
12. 12 Warren Buffett (1:53) — press ambush at an empty door: "Who's responsible?"
13. 13 Eulogy For Warren Buffett (1:48) — the satire is set down; prairie dawn; the 03:14 clock from track 1 returns at 03:16. Bookend.
Film folders: 01-oracle-of-omaha 02-warren-buffett-1 03-annual-report 04-oracles-moat 05-unaccountability-machine 06-buck-stops-nowhere 07-charitable-trust 08-camel-through-the-needle 09-golden-calf 10-unaccountability-machine-1 11-empty-plate 12-warren-buffett 13-eulogy ; each film is ${ROOT}/<folder>/final/out/final.mp4 (1280x720, 24 fps) with FINAL.md, WATCH.json, final-strip*.jpg.`
const LONGCUT = `LONG CUT LAYOUT (deterministic so chapter times can be computed independently): a 4.0 s opening album card ("THE ACCOUNTABILITY SINK" / "Cool Radio" / "a film in 13 songs"), then each film in ORDER, each film followed by a 2.0 s interstitial card (black, small next-track number + title; silent) except after the last film, which gets a 6.0 s end card (title + "archival footage: public-domain / Moving Image Archive; songs by Cool Radio" style credit). Chapter start of film k = 4.0 + sum over earlier films of (ffprobe duration + 2.0). Use ffprobe durations of the final.mp4 files.`
const COMMON = `Album: THE ACCOUNTABILITY SINK, 13 satirical songs by Cool Radio about Warren Buffett and 'accountability sinks' (systems that absorb blame so no one is responsible). 13 finished music videos exist. Read ${ROOT}/FINAL-BRIEF.md, ${ROOT}/BIBLE.md, ${ROOT}/lyrics.md and each film's final/FINAL.md as needed. Work only in ${ROOT}/release/ (create it). Big media go under release/out/ (gitignored via *.mp4/out/).
${ORDER}
${LONGCUT}
Satire guard-rails: titles/thumbnails may name Buffett and use the drawn Oracle caricature, but must not imply real footage of him, fabricated quotes, or endorsement; no fake news framing. Clickable yes, deceptive no (YouTube misleading-metadata rules matter for reach).`

const META_SCHEMA = { type: 'object', properties: { titles: { type: 'array', items: { type: 'string' } }, files: { type: 'array', items: { type: 'string' } } }, required: ['titles', 'files'] }
const THUMB_SCHEMA = { type: 'object', properties: { thumbs: { type: 'array', items: { type: 'string' } }, contact_sheet: { type: 'string' }, notes: { type: 'string' } }, required: ['thumbs', 'contact_sheet', 'notes'] }
const CUT_SCHEMA = { type: 'object', properties: { mp4: { type: 'string' }, duration_s: { type: 'number' }, size_mb: { type: 'number' }, chapters: { type: 'array', items: { type: 'string' } }, issues: { type: 'array', items: { type: 'string' } } }, required: ['mp4', 'duration_s', 'size_mb', 'chapters', 'issues'] }
const CRIT_SCHEMA = { type: 'object', properties: { verdict: { type: 'string' }, must_fix: { type: 'array', items: { type: 'string' } }, best: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix', 'best'] }

phase('Make')
const [pack, cut] = await parallel([
  async () => {
    const meta = await agent(`${COMMON}
TASK A — titles, loglines, descriptions, order. WATCH each film first via its strips and a few full frames (ffmpeg) so copy matches what's on screen. Write:
- release/RELEASE.md: the playlist order with a short rationale for the sequence (the arc: cold open → myth → parade → needle → charity → moat → idol → machine → bigger machine → coffin → empty plate → ambush → eulogy), then for each of the 13 videos AND the long cut: YouTube title (<= 70 chars, front-load the hook, curiosity gap, include 'Warren Buffett' or 'Oracle of Omaha' where it earns search, keep the real song title in it), 2 alternate titles for A/B testing, a one-line logline (<= 140 chars, the first line of the description — the hook shown in search), a full description (logline; 2-4 short paragraphs on what you're seeing and the idea; 'Track N of THE ACCOUNTABILITY SINK — full album film: [link]'; credits: songs by Cool Radio, animation/edit, archival sources summarised from source-ledger.json with years; a one-line satire disclaimer; 3-5 hashtags), the pinned-comment line, and 15 tags. The long cut's description must include YouTube chapters (00:00 format, first at 00:00 = the album card) computed exactly per the LONG CUT LAYOUT from ffprobe durations — write a script release/chapters.py that computes them and use its output.
- release/release.json with the same data machine-readable (order, per-video title/alt_titles/logline/description/tags/pinned_comment/thumbnail path release/thumbs/NN-slug.jpg, longcut chapters).
- Also a playlist title + playlist description.
Think hard about virality: which 2-3 videos are the lead singles / Shorts candidates (and give 3 vertical-Short cut suggestions with exact timecodes from the films — the most shareable 15-45 s moments).`, { label: 'make:titles+copy', phase: 'Make', schema: META_SCHEMA })
    const thumbs = await agent(`${COMMON}
TASK B — thumbnails. Titles/copy already drafted in ${ROOT}/release/RELEASE.md and release.json (read them so thumbnail text complements, never repeats, the title).
Make 14 YouTube thumbnails at 1280x720 JPG (< 2 MB each): release/thumbs/NN-slug.jpg for each film (NN = original folder number) and release/thumbs/00-longcut.jpg for the album film. Also a square 3000x3000 album/playlist cover release/thumbs/cover.jpg.
Method: scan each film at 2 fps (extract to release/out/scan/NN/, tile to look), pick the single most arresting frame (or composite 2 elements) — prefer the sinister Oracle lenses/shadow, the boiling frog, gold/money shots, the camel in the needle, the glass calf, the coffin. Then design: huge high-contrast focal subject, 0-4 words of heavy type max (big enough to read at 168x94 px), one consistent series brand mark (small 'THE ACCOUNTABILITY SINK' tab + track number) so the 14 read as a set, strong colour separation from YouTube's white/dark UI, no clutter, nothing in the bottom-right corner (timestamp overlay). Upscale sources cleanly (they're 1280x720 frames, some soft archival) and sharpen/grade for punch. Python PIL; write release/thumbs.py (re-runnable).
Test: make release/thumbs-mobile.jpg — all 14 at 168x94 and at 320x180 on both a white and a dark background — LOOK at it and iterate until every thumbnail reads instantly at small size and they're distinguishable from each other.`, { label: 'make:thumbnails', phase: 'Make', schema: THUMB_SCHEMA })
    return { meta, thumbs }
  },
  () => agent(`${COMMON}
TASK C — the long continuous cut. Build release/out/accountability-sink-album.mp4 per the LONG CUT LAYOUT: 1280x720, 24 fps, H.264 + AAC 192k. Each film's audio must remain its own unaltered master (just concatenated; silence on cards). Render the cards with PIL in the album's visual language (look at a few film frames for type/colour; heavy slab or engraved type, dark ground). Re-encode at a quality that keeps the whole thing around 600-900 MB (crf ~23, preset slow is fine); normalise every film to identical stream params before concat so there are no glitches at joins. Write release/longcut.py (re-runnable) and release/LONGCUT.md (layout, exact chapter timestamps — must equal the formula — and a join check: extract frames 0.5 s either side of every join and look at them; verify A/V sync at the start, middle and end; verify total duration equals the formula). Also write release/out/chapters.txt in YouTube format. Free disk is ~15 GB; clean temp files after.`, { label: 'make:longcut', phase: 'Make', schema: CUT_SCHEMA }),
])

phase('Critique')
const crit = await agent(`You are a ruthless YouTube growth strategist AND a careful editor reviewing the release pack for THE ACCOUNTABILITY SINK in ${ROOT}/release/ (RELEASE.md, release.json, thumbs/, thumbs-mobile.jpg, LONGCUT.md, out/chapters.txt). Reports: ${JSON.stringify({ pack, cut })}.
Check: (1) LOOK at every thumbnail at full size and at mobile size — would it stop a scroll? readable? distinct? consistent series? anything in the bottom-right? (2) titles: hooky but not misleading, length, keyword use, real song names present; (3) loglines/descriptions: hook in the first line, accurate to what's on screen, credits present, satire disclaimer, no fabricated quotes attributed to Buffett as real; (4) order and rationale; (5) long cut chapters: recompute from ffprobe durations and the layout formula and verify they match chapters.txt and the long-cut description; spot-check 3 joins in the long cut mp4 by extracting frames. List concrete must_fix items.`, { label: 'critic:release', phase: 'Critique', schema: CRIT_SCHEMA })

phase('Repair')
const fix = (crit && crit.must_fix && crit.must_fix.length) ? await agent(`${COMMON}
An independent critic reviewed the release pack in ${ROOT}/release/: ${JSON.stringify(crit)}. Fix every must_fix at the root (redo thumbnails, rewrite copy, regenerate chapters, rebuild the long cut only if a join/sync/chapter error requires it). Re-check thumbs-mobile.jpg after changes. Append a 'Repair' section to release/RELEASE.md. Return a short summary.`, { label: 'repair:release', phase: 'Repair' }) : 'no fixes needed'
return { pack, cut, crit, fix }
