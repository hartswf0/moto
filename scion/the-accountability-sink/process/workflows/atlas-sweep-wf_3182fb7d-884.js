export const meta = {
  name: 'atlas-sweep',
  description: 'Layer 3: test every remaining Atlas lineage per film as singles, then ensembles, then an independent critic',
  phases: [{ title: 'Singles' }, { title: 'Ensembles' }, { title: 'Critic' }],
}
const ROOT = '/home/user/moto/scion/the-accountability-sink'
const BRIEF = `Read ${ROOT}/sweep/SWEEP-BRIEF.md first and follow it exactly. Also skim ${ROOT}/BIBLE.md (the film's treatment), ${ROOT}/lyrics.md (the film's lyrics), ${ROOT}/sweep/harness.py (the shared harness — import it with sys.path.insert(0, '${ROOT}/sweep')). Work only inside ${ROOT}/sweep/`
const VERDICT = { type: 'object', properties: {
  film: { type: 'string' }, real: { type: 'number' }, nominal: { type: 'number' }, refused: { type: 'number' },
  ensembles_pass: { type: 'number' }, ensembles_fail: { type: 'number' },
  promote: { type: 'array', items: { type: 'string' } }, breaches: { type: 'array', items: { type: 'string' } },
  summary: { type: 'string' } }, required: ['film', 'promote', 'breaches', 'summary'] }

const films = args
const res = await pipeline(films,
  (f) => parallel(['a', 'b'].map(half => () => agent(
    `${BRIEF}NN/. You are STAGE S (singles), film ${f}, half "${half}". Your lineages: the ${half === 'a' ? 'first' : 'second'} half (ceil split) of pools["${f}"] in ${ROOT}/sweep/pools.json. Test EVERY one: read its verbatim text with sweep/scion_text.py, write cells in sweep/${f}/cells_${half}.py, render sweep/${f}/singles-${half}.jpg and sweep/${f}/singles-${half}.json. Be inventive: translate each lineage's actual mechanism onto this song so the cell could not belong to any other lineage. Use archival plates (harness.plate / search) where the lineage is archival. Look at your sheet with the Read tool before finishing and fix cells that are blank, off-frame or generic. Return a 3-line summary: counts by strength and the two most surprising cells.`,
    { label: `singles ${f}${half}`, phase: 'Singles' }))),
  (_, f) => agent(
    `${BRIEF}${f}/. You are STAGE E (ensembles), film ${f}. Singles are done: sweep/${f}/singles-a.json, singles-b.json and the matching jpgs (look at them with Read). Also read the film's layer-1 ${ROOT}/${f}-*/looks/LOOKS.md and layer-2 ${ROOT}/${f}-*/mutations/MUTATIONS.md if present, and other films' sweep/*/singles-*.json if you want to borrow up to 2 lineages. Build >= 8 ensembles with the named operators, render sweep/${f}/ensembles.jpg, sweep/${f}/ensembles.py, sweep/${f}/ENSEMBLES.md and sweep/${f}/out/ensemble-test.mp4 (master is ${ROOT}/.masters/${f}.ogg). Push for combinations nobody has imagined: the combination must say something no single says. Look at your sheet with Read and repair weak rows before finishing. Return a short summary naming the best ensemble and why.`,
    { label: `ensembles ${f}`, phase: 'Ensembles' }),
  (_, f) => agent(
    `You are STAGE V, the independent critic for film ${f} of the album project at ${ROOT}. Read ${ROOT}/sweep/SWEEP-BRIEF.md (rules and verdict format) and ${ROOT}/BIBLE.md. Do NOT trust the makers' notes: look at sweep/${f}/singles-a.jpg, singles-b.jpg, ensembles.jpg with Read, read the cell code in sweep/${f}/cells_*.py and ensembles.py, and for a sample of at least 8 lineages read their verbatim text with python3 ${ROOT}/sweep/scion_text.py ID and check whether the cell structurally performs that mechanism or is nominal. Check every hard rule (likeness, fake documents, private individuals, unsourced quotes). Write sweep/${f}/VERDICT.json. Edit nothing else.`,
    { label: `critic ${f}`, phase: 'Critic', schema: VERDICT }),
)
return res