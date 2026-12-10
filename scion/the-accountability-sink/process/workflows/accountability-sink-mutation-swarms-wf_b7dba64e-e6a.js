export const meta = {
  name: 'accountability-sink-mutation-swarms',
  description: 'Second swarm layer for the unmade films: graft extra SCION lineages from the Atlas, render radical hybrid looks, judge, escalate the best',
  phases: [
    { title: 'Mutate', detail: 'per film: pick 2-3 extra swarms from the 443-lineage Atlas, render 3 hybrid looks' },
    { title: 'Judge', detail: 'independent critic compares mutations with the first-layer sheet' },
    { title: 'Escalate', detail: 'push the single strongest mutation into a longer locked proof' },
  ],
}
const ROOT = '/home/user/moto/scion/the-accountability-sink'
const FILMS = args.films
const ORDER = args.order

const MUT = {
  type: 'object',
  properties: {
    film: { type: 'string' },
    grafted_swarms: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, why: { type: 'string' } }, required: ['id', 'why'] } },
    looks: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, hybrid_of: { type: 'string' }, mechanism: { type: 'string' } }, required: ['name', 'hybrid_of', 'mechanism'] } },
    never_seen: { type: 'string' },
    invariant: { type: 'string' },
    problems: { type: 'string' },
  },
  required: ['film', 'grafted_swarms', 'looks', 'never_seen', 'invariant', 'problems'],
}
const JUDGE = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['PASS', 'DOES NOT PASS', 'INCONCLUSIVE'] },
    strongest_look: { type: 'string' },
    stronger_than_layer1: { type: 'string', description: 'compare with looks/test-sheet.jpg if it exists; else say it did not exist yet' },
    escalate: { type: 'boolean', description: 'true if one mutation is strong enough to deserve a longer proof' },
    escalate_brief: { type: 'string', description: 'what the longer proof must demonstrate, with a falsifiable condition' },
    failures: { type: 'array', items: { type: 'string' } },
    rules_breach: { type: 'string' },
  },
  required: ['verdict', 'strongest_look', 'stronger_than_layer1', 'escalate', 'escalate_brief', 'failures', 'rules_breach'],
}

const mutatePrompt = (n, f) => `You are a SCION MUTATION SWARM, the second layer for film ${n} "${f.title}" of THE ACCOUNTABILITY SINK. A first-layer swarm is making (or has made) the conventional look sheet for this film in ${ROOT}/${n}-${f.slug}/looks/. Do NOT touch looks/ or src/. Your work goes only in ${ROOT}/${n}-${f.slug}/mutations/ (create it; its own src/, out/ for downloads).
Read ${ROOT}/SWARM-BRIEF.md: its tools, data, rules and honesty labels all apply to you. Read the film's assigned swarms in full: ${[f.lead, ...f.support].map(s => ROOT + '/swarms/' + s.replace(':', '_') + '.md').join(', ')}. Read its section of BIBLE.md, its lyrics, cues.json["${n}"] and src/beatgrids.json["${n}"].
YOUR JOB IS STRONGER EXPERIMENTS.
1. Browse ${ROOT}/swarms/atlas-catalog.json: 443 SCION lineages across PAE (animation swarms), ALL (ALLWAYS cinema), OUL (OuLiPo potential media), IOW (In Other Worlds: archives, machines, worlds, physical systems), VID and MESA.
   - Graft 2–3 swarms NOT already assigned to this film that would push it hardest and most surprisingly. At least one must come from a family far from the film's current register (e.g. a physical machine, a scientific instrument, a constraint from literature, an archival method).
   - Copy each grafted prompt verbatim into ${ROOT}/swarms/<NS>_<key>.md if it is not already there. The sources are those named in ${ROOT}/src/gather_swarms.py: PAE in /home/user/bolas/paeleo/scion/swarms.json; MESA in /home/user/bolas/paeleo/mesa-chip/swarms.json; ALL in /home/user/bolas/paeleo/allways/scion/prompts/scion-NNN-*.md; OUL in /home/user/bolas/paeleo/scion/oulipo/prompts/<slug>.md; VID in /home/user/bolas/paeleo/scion/videotext/; IOW as the JSON object with that site_id in /home/user/in-other-worlds/library/scion.html.
   - Read them in full.
2. Design 3 hybrid looks. Each is the film's LEAD swarm crossed with one grafted swarm, and each runs a real computational mechanism: a simulation, a solver, an optical model, a constraint system, a physical process, or a data-driven edit of archive footage.
   - One look must carry a motif across the album. Album motifs: the 03:14 clock bound to running time (from film 03), the paper strip as ledger (03), the basement sink where responsibility drains (10), the receipt that replaces the object (11), the press flash that never shows the man (12).
   - The regime "${f.regime}" must be a literal mechanic.
3. Render ${n}-${f.slug}/mutations/mutation-sheet.jpg (3 looks × the same 3 measured moments, labelled with the grafted swarm id and primitive), mutation-test.mp4 (≤ 12 s, ≤ 960×540, your strongest look on the defining passage, muxed with the master excerpt from .masters/${n}.ogg) and MUTATIONS.md (graft rationale with short quotes, the looks, genome, measured invariant, source ledger).
4. Render with 1 process only; another swarm layer shares the CPU. Look at your sheet yourself (Read the jpg) and fix what you see.
${n === '09' ? 'Track 09 is instrumental: take moments from beatgrids sections and onsets.' : ''}${n === '03' ? 'Film 03 already has a pilot; mutate beyond it.' : ''}
Return the structured summary.`

const judgePrompt = (n, f) => `You are an independent critic. Film ${n} "${f.title}" of THE ACCOUNTABILITY SINK.
Judge the MUTATION layer in ${ROOT}/${n}-${f.slug}/mutations/: view mutation-sheet.jpg with Read; extract frames from mutation-test.mp4 with ffmpeg into /tmp/claude-0/s/643520473045/scratchpad/judge-${n}/ and view them; check its duration and audio.
Compare with the first-layer sheet ${ROOT}/${n}-${f.slug}/looks/test-sheet.jpg if it exists.
The bar: ${ROOT}/SWARM-BRIEF.md (contract and hard rules) and the film's lead swarm ${ROOT}/swarms/${f.lead.replace(':', '_')}.md. Read MUTATIONS.md only after forming your visual verdict, and then only to check its claims.
Judge severely:
- Is each mechanism real and visible?
- Is the graft doing work, or is it a label?
- Is anything genuinely unprecedented?
- Does the strongest look read at 640 px?
- Any breach of the rules?
Do not modify any files. Return the structured verdict.`

const escalatePrompt = (n, f, j) => `You are a SCION ESCALATION SWARM for film ${n} "${f.title}". Work only in ${ROOT}/${n}-${f.slug}/mutations/. Read ${ROOT}/SWARM-BRIEF.md and MUTATIONS.md, and the grafted swarm prompts it cites.
The independent critic chose "${j.strongest_look}" to escalate:
${j.escalate_brief}
Failures noted: ${JSON.stringify(j.failures)}
Build the hard proof of that one look:
- proof.mp4, 20–40 s, ≤ 960×540, locked to measured cues and muxed with the master excerpt;
- render with 1 process.
- Fix the noted failures at their root, and meet the critic's falsifiable condition with a measurement.
- Append a "Escalation proof" section to MUTATIONS.md: the condition, the measurement, and what is still perceptual.
- Save a 6-frame contact strip as proof-strip.jpg.
Return the structured summary.`

const out = await pipeline(
  ORDER,
  (n) => agent(mutatePrompt(n, FILMS[n]), { label: `mutate ${n}`, phase: 'Mutate', schema: MUT }),
  (m, n) => m ? agent(judgePrompt(n, FILMS[n]), { label: `judge ${n}`, phase: 'Judge', schema: JUDGE }).then(j => ({ m, j })) : null,
  (mj, n) => {
    if (!mj) return null
    if (!mj.j || !mj.j.escalate || mj.j.rules_breach.toLowerCase() !== 'none') return { n, ...mj, proof: null }
    return agent(escalatePrompt(n, FILMS[n], mj.j), { label: `escalate ${n}`, phase: 'Escalate', schema: MUT }).then(p => ({ n, ...mj, proof: p }))
  },
)
const done = out.filter(Boolean)
log(`${done.length} films mutated; ${done.filter(d => d.proof).length} escalated to proofs`)
return done