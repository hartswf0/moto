export const meta = {
  name: 'film-reels',
  description: 'One watchable 40-60 s reel per film from its strongest looks, a watchability critic, and one repair pass',
  phases: [{ title: 'Reel' }, { title: 'Watch' }, { title: 'Repair' }],
}
const ROOT = '/home/user/moto/scion/the-accountability-sink'
const W = { type: 'object', properties: {
  watchable: { type: 'boolean' }, loses_me_at_s: { type: ['number', 'null'] },
  breaches: { type: 'array', items: { type: 'string' } }, fixes: { type: 'array', items: { type: 'string' } },
  summary: { type: 'string' } }, required: ['watchable', 'breaches', 'fixes', 'summary'] }

const make = (f) => agent(`You are making the REEL for film ${f.n} "${f.title}" of the album THE ACCOUNTABILITY SINK. Project root ${ROOT}; the film's folder is ${ROOT}/${f.dir}. The user's verdict on everything so far: "none of these are that good for watching" — earlier swarm layers made contact sheets and short boxed motion tests, often diagrams. This reel must be something a person wants to keep watching.

Read first: ${ROOT}/BIBLE.md (this film's treatment + album rules), ${ROOT}/lyrics.md (this track), ${ROOT}/cues.json["${f.n}"] (timed lyric lines) and ${ROOT}/src/beatgrids.json["${f.n}"] (sections, beats, ending), ${ROOT}/sweep/SWEEP-BRIEF.md "amendment 2" (the watchable rules), and the film's prior looks: ${f.dir}/looks/LOOKS.md, ${f.dir}/mutations/MUTATIONS.md if present, ${ROOT}/sweep/${f.n}/singles-*.json if present (strength-3 lineages are candidates). Look at the film's sheets with Read to choose. Pick the 2–3 ideas with the strongest PICTURE (not the cleverest diagram) and fuse them into one reel. Reuse the film's existing src/ code where it helps.

Reel: ${ROOT}/${f.dir}/reel/out/reel.mp4 — 40–60 s of ONE continuous passage of the song (choose the passage with the best arc: usually a chorus into the defining passage, or the ending if the track has a hard cut), 1280x720, 24 fps, the unaltered master excerpt muxed (use ${ROOT}/sweep/harness.py: write_reel(); clip() for moving archival footage; search() for new archive queries on movingimagearchive.com). Code in ${f.dir}/reel/reel.py.
Rules: full-frame images; something moves every frame (footage plays, camera drift/push, light, matter); cuts and accents on onsets you measure from the master with librosa (quote numbers); no UI panels, charts, ledgers, code or labels in frame — text only as diegetic type or the lyric of record set as the image itself; no synthesised likeness of any real person (no Warren Buffett face, body or voice), no fake documents/news that could pass as real, no identifiable private individuals used for satire; real public statements need a source line; the song is unaltered; archive is candidate, rights unchecked; keep the mp4 under ~25 MB.
Watch it yourself: ffmpeg -i reel.mp4 -vf fps=2,scale=320:-1,tile=10x12 ${f.dir}/reel/reel-strip.jpg ; Read it; iterate at least twice fixing anything static, blank, muddy, boxed-in or diagrammatic. Write ${f.dir}/reel/REEL.md: passage chosen (t0–t1), ideas/lineages used and why, measured cut times, archive sources, honest weak points. Do not git commit; do not touch other films' folders. Return a 3-sentence honest summary.`,
  { label: `reel ${f.n}`, phase: 'Reel' })

const watch = (f) => agent(`You are an independent viewer-critic for the reel of film ${f.n} "${f.title}" at ${ROOT}/${f.dir}/reel/out/reel.mp4. You have not seen the maker's reasoning. Make your own strip: ffmpeg -i that file -vf fps=2,scale=320:-1,tile=10x12 /tmp/claude-0/s/643520473045/scratchpad/watch-${f.n}.jpg and Read it (also pull 3-4 full-size frames with ffmpeg -ss T -frames:v 1 and Read them). Judge as a viewer of music videos: would you keep watching? At what second do you lose interest? Is anything a diagram, static slide, blank, muddy, or boxed in? Then read ${ROOT}/BIBLE.md album rules and check breaches (likeness of a real person, fake documents/news, identifiable private individuals used for satire, unsourced real quotes, altered song). Give concrete fixes. Write ${ROOT}/${f.dir}/reel/WATCH.json with your verdict. Edit nothing else.`,
  { label: `watch ${f.n}`, phase: 'Watch', schema: W })

const repair = (v, f) => (v && (v.watchable && !v.breaches.length)) ? { ...v, repaired: false } :
  agent(`Repair the reel for film ${f.n} "${f.title}" at ${ROOT}/${f.dir}/reel/ (code reel.py, notes REEL.md). An independent viewer-critic wrote ${f.dir}/reel/WATCH.json: ${JSON.stringify(v)}. Fix every breach first, then the root causes behind the "loses me" point and the listed fixes — don't patch symptoms. Same rules as REEL.md / ${ROOT}/sweep/SWEEP-BRIEF.md amendment 2. Re-render, make the strip again (ffmpeg -i reel.mp4 -vf fps=2,scale=320:-1,tile=10x12 reel-strip.jpg), Read it, and append a "Repair" section to REEL.md. Do not git commit. Return a 2-sentence summary.`,
  { label: `repair ${f.n}`, phase: 'Repair' }).then(s => ({ ...(v || {}), repaired: true, repair: s }))

return await pipeline(args, make, (_, f) => watch(f), repair)