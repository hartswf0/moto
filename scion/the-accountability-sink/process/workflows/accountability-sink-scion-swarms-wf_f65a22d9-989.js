export const meta = {
  name: 'accountability-sink-scion-swarms',
  description: 'Run each film\'s lead+support SCION swarms to make look test sheets, then independent critics, then repair passes',
  phases: [
    { title: 'Swarm', detail: 'one SCION swarm per film: read 3 prompts, render >=3 looks x 3 measured moments + motion test' },
    { title: 'Critic', detail: 'independent critic per film, sees outputs and the bar, not the notes' },
    { title: 'Repair', detail: 'one bounded repair pass where the critic did not pass the sheet' },
  ],
}

const ROOT = '/home/user/moto/scion/the-accountability-sink'
const FILMS = args.films

const MAKER = {
  type: 'object',
  properties: {
    film: { type: 'string' },
    folder: { type: 'string' },
    looks: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, mechanism: { type: 'string' } }, required: ['name', 'mechanism'] } },
    pick: { type: 'string' },
    never_seen: { type: 'string' },
    swarm_roles: { type: 'string', description: 'what lead and each support swarm concretely contributed' },
    invariant: { type: 'string', description: 'the measured invariant and its value' },
    archive_shots_used: { type: 'array', items: { type: 'string' } },
    files: { type: 'array', items: { type: 'string' } },
    problems: { type: 'string' },
  },
  required: ['film', 'folder', 'looks', 'pick', 'never_seen', 'swarm_roles', 'invariant', 'files', 'problems'],
}
const CRITIC = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['PASS', 'DOES NOT PASS', 'INCONCLUSIVE'] },
    best_look: { type: 'string' },
    looks_really_distinct: { type: 'boolean' },
    swarms_honoured: { type: 'string', description: 'does the work actually do what the lead and support prompts demand? cite' },
    failures: { type: 'array', items: { type: 'object', properties: { where: { type: 'string' }, what: { type: 'string' }, condition: { type: 'string' } }, required: ['where', 'what', 'condition'] } },
    protect: { type: 'array', items: { type: 'string' } },
    rules_breach: { type: 'string', description: 'any likeness, fake-document, private-person or music-alteration breach, else "none"' },
  },
  required: ['verdict', 'best_look', 'looks_really_distinct', 'swarms_honoured', 'failures', 'protect', 'rules_breach'],
}

const makerPrompt = (n, f) => `You are SCION swarm for film ${n} "${f.title}" of THE ACCOUNTABILITY SINK.
Lead swarm ${f.lead}; supporting swarms ${f.support.join(' and ')}; regime ${f.regime}; cinematic apparatus "${f.apparatus}".
Work in ${ROOT}. First read ${ROOT}/SWARM-BRIEF.md and follow it exactly. Then read in full: ${[f.lead, ...f.support].map(s => ROOT + '/swarms/' + s.replace(':', '_') + '.md').join(', ')}; your film's section of BIBLE.md; your lyrics in lyrics.md; cues.json["${n}"]; src/beatgrids.json["${n}"]; archive/shortlist.json["${n}"] (if present) and archive/sheets/${n}.jpg (if present).
Your folder is ${ROOT}/${n}-${f.slug}/.${n === '03' ? ' It already holds the code-drawn pilot (read its METHOD.md). Do not delete it. Your looks go in 03-annual-report/looks/ and 03-annual-report/src/looks.py; at least one look must replace the drawn worker hands with real archive footage (e.g. Master Hands), cut on the four measured hits.' : ''}${n === '09' ? ' Track 09 is instrumental: no lyrics; take your moments from beatgrids sections and onsets.' : ''}${['04', '08'].includes(n) ? ' Your BIBLE section uses no archive footage by design; you may keep it that way or argue otherwise.' : ''}
Be ambitious and inventive. The producer wants things nobody has imagined before, built in code, not mood boards. Render every cell. Look at your own sheet (Read the jpg) and fix what you see before returning.
Return the structured summary.`

const criticPrompt = (n, f, m) => `You are an independent critic for a SCION look test sheet. You did not make it, and you are not given the makers' notes beyond the files they delivered.
Film ${n} "${f.title}" from THE ACCOUNTABILITY SINK. Lead swarm ${f.lead}; support ${f.support.join(', ')}; regime ${f.regime}; apparatus "${f.apparatus}".
THE BAR: read ${ROOT}/SWARM-BRIEF.md (the deliverable contract and hard rules) and the three swarm prompts ${[f.lead, ...f.support].map(s => ROOT + '/swarms/' + s.replace(':', '_') + '.md').join(', ')} (each has a creative thesis, hard proof and acceptance bar), and the film's lyrics in ${ROOT}/lyrics.md.
THE WORK: ${ROOT}/${n}-${f.slug}/looks/ (view test-sheet.jpg with the Read tool; for motion-test.mp4 extract frames with ffmpeg into /tmp/claude-0/s/643520473045/scratchpad/critic-${n}/ and view them; check its duration and that it has the master's audio). You may read LOOKS.md only AFTER you have formed your visual verdict, and only to check its claims (e.g. whether the measured invariant is real: rerun the measurement if cheap).
Judge severely:
(1) Are the looks really different in mechanism, or recolours?
(2) Does each look do what the lead swarm's theorem demands, and does each support swarm visibly change something?
(3) Is the regime literal?
(4) Does the strongest look read at 640 px wide without its labels?
(5) Is anything genuinely new?
(6) Any breach of the hard rules?
Do not modify any files under ${ROOT}. Return the structured verdict with falsifiable conditions.`

const repairPrompt = (n, f, m, c) => `You are SCION swarm for film ${n} "${f.title}", round 2. Lead ${f.lead}; support ${f.support.join(', ')}; regime ${f.regime}; apparatus "${f.apparatus}".
Work in ${ROOT}/${n}-${f.slug}/. Read ${ROOT}/SWARM-BRIEF.md, the three swarm prompts in ${ROOT}/swarms/, and your folder's looks/LOOKS.md and src/. An independent critic judged your sheet:
${JSON.stringify(c, null, 1)}
Per the doctrine: repair the root cause of each failure (not the symptom), protect what the critic said to protect, and meet each falsifiable condition. If the same failure persists after a parameter change, change the model.
Re-render test-sheet.jpg and motion-test.mp4. View them yourself. Append a "Critic round 1 and repairs" table to LOOKS.md (failure | cause | repair | condition met?).
If a breach of the hard rules was reported, remove it first. Return the structured summary.`

const results = await pipeline(
  Object.keys(FILMS),
  (n) => agent(makerPrompt(n, FILMS[n]), { label: `swarm ${n} · ${FILMS[n].lead}`, phase: 'Swarm', schema: MAKER }),
  (m, n) => m ? agent(criticPrompt(n, FILMS[n], m), { label: `critic ${n}`, phase: 'Critic', schema: CRITIC }).then(c => ({ m, c })) : null,
  (mc, n) => {
    if (!mc) return null
    if (mc.c && mc.c.verdict === 'PASS' && mc.c.rules_breach === 'none') return { n, maker: mc.m, critic: mc.c, repair: null }
    return agent(repairPrompt(n, FILMS[n], mc.m, mc.c), { label: `repair ${n}`, phase: 'Repair', schema: MAKER })
      .then(r => ({ n, maker: mc.m, critic: mc.c, repair: r }))
  },
)
const done = results.filter(Boolean)
log(`${done.length}/13 films completed; ${done.filter(r => r.critic && r.critic.verdict === 'PASS').length} passed first critic`)
return done