export const meta = {
  name: 'accountability-sink-final-films',
  description: 'Build the 13 full-length final music videos, each with an independent watch critic and a repair pass',
  phases: [
    { title: 'Build', detail: 'one maker per film, full song' },
    { title: 'Critique', detail: 'independent watch critic per film' },
    { title: 'Repair', detail: 'fix what the critic flagged' },
  ],
}
const ROOT = '/home/user/moto/scion/the-accountability-sink'
const FILMS = [
  ['03','03-annual-report',34.4], ['05','05-unaccountability-machine',71.5], ['07','07-charitable-trust',81.6],
  ['13','13-eulogy',107.6], ['12','12-warren-buffett',112.9], ['11','11-empty-plate',144.9],
  ['06','06-buck-stops-nowhere',148.0], ['04','04-oracles-moat',206.3], ['02','02-warren-buffett-1',214.7],
  ['08','08-camel-through-the-needle',228.9], ['09','09-golden-calf',256.3], ['10','10-unaccountability-machine-1',278.2],
  ['01','01-oracle-of-omaha',285.0],
]
const COMMON = (n, slug, dur) => `You are making the FINAL full-length music video for track ${n} of the album THE ACCOUNTABILITY SINK. Folder: ${ROOT}/${slug}/final/ (create it; work ONLY there — never edit other films, library/, or cast/).
Read first, in order: ${ROOT}/FINAL-BRIEF.md (BINDING — the director's decisions incl. the SINISTER ORACLE note, motifs, money shots, watchability rules, per-film medium/palette table), ${ROOT}/BIBLE.md (this film's concept), ${ROOT}/lyrics.md and ${ROOT}/cues.json (timed lyric lines, key '${n}'), ${ROOT}/src/beatgrids.json, this film's earlier reel: ${ROOT}/${slug}/reel/ (reel.py, REEL.md, WATCH.json — the critic's verdict: build on what worked, fix where it lost the viewer).
Shared assets: ${ROOT}/library/LIBRARY.md + library.json (495 tagged clips: money shots, corporate/training/ads, Berkshire brands, Oracle stand-ins, frog, sink/water, workers, little houses, clocks, chairs, camels, coins) and ${ROOT}/cast/cast.py + CAST.md (drawn cast: the Oracle caricature, the Frog in the pot, camel, little house, widow's coins, empty chair, sink). cast.py is being revised concurrently to make the Oracle more sinister — import it (sys.path) rather than copying, and stage the Oracle per the brief's sinister note (opaque glinting lenses, underlight, scale, the hand turning up the burner) regardless. Helpers: ${ROOT}/sweep/harness.py (clip(), search(), write_reel() which muxes the unaltered master ${ROOT}/.masters/${n}.ogg). More archive search: movingimagearchive.com POST /api/search, the offline CLIP index /home/user/cineosis-lab/lab/cache/corpus.json + emb.npy. archive.org downloads are currently blocked by the proxy — don't probe other hosts.
The song is ${dur} s. The film must cover the WHOLE song, 0 → end, with the master audio unaltered.`

const SPEC = `
REQUIREMENTS:
- Render 1280x720, 24 fps, H.264 (crf ~20-23), master muxed, to final/out/final.mp4 (< ~120 MB). Code in final/final.py (re-runnable). Cache heavy intermediates under final/out/.
- ACTS: a real structure with a turn every 30-45 s (scale, medium, POV, reveal) and an escalating midpoint. The second half must be MORE intense than the first. No holds > 2.5 s unless the music is near-silent. Cut on measured onsets.
- Use the album motifs where they fit this film's concept: the Frog in the heating pot, sink/water, workers, money shots, corporate/training/ad stock, the Berkshire brands; and the Oracle's PRESENCE (sinister caricature, from-behind stand-in, or traces: Cherry Coke can, McDonald's bag, glasses, newspaper, shadow) — felt, never his real face. At least 6 genuine money shots from the library (or better ones you find).
- Keep this film's own medium/palette from the brief's table; no generic sepia wash unless the table says so.
- Full frame, no UI, no labels; text only as lyric-of-record typography or diegetic.
- Hard line: no racist caricature anywhere (check every archival frame you use, including fills/mattes).
- Watch your own film: make a 1 fps strip final/final-strip.jpg (tiles; keep < ~1.5 MB, split into final-strip-2.jpg etc. if long) and LOOK at it plus full frames around each act turn; iterate until it never sags.
- Write final/FINAL.md (acts with timecodes, motifs/cast used, money shots used, cut list) and final/source-ledger.json (every archival clip: id, url, title, year, in/out, resolution, where used).`

const BUILD_SCHEMA = { type: 'object', properties: { mp4: { type: 'string' }, duration_s: { type: 'number' }, acts: { type: 'array', items: { type: 'string' } }, money_shots: { type: 'integer' }, motifs: { type: 'array', items: { type: 'string' } }, self_doubts: { type: 'array', items: { type: 'string' } } }, required: ['mp4', 'duration_s', 'acts', 'money_shots', 'motifs', 'self_doubts'] }
const CRIT_SCHEMA = { type: 'object', properties: { watchable: { type: 'boolean' }, lost_interest_at_s: { type: ['number', 'null'] }, best_moments: { type: 'array', items: { type: 'string' } }, dead_spots: { type: 'array', items: { type: 'string' } }, content_flags: { type: 'array', items: { type: 'string' } }, must_fix: { type: 'array', items: { type: 'string' } } }, required: ['watchable', 'lost_interest_at_s', 'best_moments', 'dead_spots', 'content_flags', 'must_fix'] }

const results = await pipeline(FILMS,
  ([n, slug, dur]) => agent(COMMON(n, slug, dur) + SPEC + (n === '05' ? `
REBUILD (per brief): 05 is a VISIBLE running cybernetic sink-machine — relays, pipes, valves, a water clock, gauges — that swallows complaints/workers and drains them away; switchboard archive feeds it. Institutional green/steel + water cyan.` : n === '10' ? `
REBUILD (per brief): 10 is a six-storey cutaway dollhouse with marionettes passing blame floor to floor (the buck drops down the stairwell / dumbwaiter / pipes to the sink in the basement); the Oracle's shadow on the roof. Dollhouse pastels, escalating chaos.` : ''), { label: `build:${n}`, phase: 'Build', schema: BUILD_SCHEMA }),
  (r, [n, slug, dur]) => agent(`You are an INDEPENDENT, demanding viewer-critic for the music video of track ${n} (${slug}) of THE ACCOUNTABILITY SINK. Read ${ROOT}/FINAL-BRIEF.md (the bar) and ${ROOT}/BIBLE.md for this film. The maker's report: ${JSON.stringify(r)}.
WATCH the film ${ROOT}/${slug}/final/out/final.mp4: extract frames yourself with ffmpeg at 2 fps into a scratch dir under ${ROOT}/${slug}/final/out/critic/ and look at them in order (tile them into contact sheets to read them), plus full-size frames at each claimed act turn. Judge as a viewer: where would you reach for the remote? Is the second half more intense than the first? Real money shots? Is the Oracle's presence felt and sinister? Repeated presets? Holds > 2.5 s? Muddy/upscaled mush? Lyric typography readable and on time? Any racist caricature in any archival frame (check fills too)? Be specific with timecodes. must_fix = concrete changes, most important first.`, { label: `critic:${n}`, phase: 'Critique', schema: CRIT_SCHEMA }).then(c => ({ r, c })),
  ({ r, c }, [n, slug, dur]) => agent(COMMON(n, slug, dur) + SPEC + `
You (or a previous maker) already built this film: report ${JSON.stringify(r)}. An independent critic watched it: ${JSON.stringify(c)}.
Fix every must_fix and content flag at the root, kill every dead spot, then re-render final/out/final.mp4, rebuild the strip, re-watch the passages you changed, and append a 'Repair' section to final/FINAL.md. Also save the critic's verdict as final/WATCH.json. Return a short summary of what changed and anything still weak.`, { label: `repair:${n}`, phase: 'Repair' }).then(x => ({ n, report: r, critic: c, repair: x }))
)
return results
