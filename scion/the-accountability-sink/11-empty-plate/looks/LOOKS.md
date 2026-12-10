# 11 · The Oracle's Empty Plate: look tests

Lead **ALL:084 Pickpocket** · support **IOW:S215 Circulating Reference**, **ALL:061 Matter** · regime **Extraction** · apparatus *Bressonian hand-relay & paper swap*.

* `test-sheet.jpg`: 4 looks × 3 moments. Every cell is rendered by `../src/looks.py`.
* `motion-test.mp4`: Look D, 69.98 to 81.19 s (11.21 s, 960×540, 24 fps, 269 frames). The audio is the unaltered master excerpt (`-ss 69.98 -t 11.208`), encoded once to AAC.
* `measurements.json`: the transfer schedule, the receipt chain and the conservation audits.
* Rebuild: `python3 -I src/looks.py`, run from `11-empty-plate/` (`--sheet` builds the sheet only). It needs about 18 s on one process and is deterministic: seeded RNGs, cue times from `../cues.json`, the beat grid from `../src/beatgrids.json`.

## The three moments (measured: cues.json)

| | t | lyric | why |
|---|---|---|---|
| 1 | 60.44 s (sampled at 60.74 s) | "Everybody relax, this a stake." | the steak→stake pun: the paper swap |
| 2 | 69.98 s (sampled at 70.28 s) | "The chef prepared the dinner—Warren owned the hut." | the last worker's hand |
| 3 | **76.24 s** (sampled at 77.14 s) | "Somehow, the richest man was the one who brought an empty plate." | **defining passage** |

**Where I overturned the BIBLE.** The BIBLE puts the defining passage in the gospel choir section, but those four lines are `timed:false`. A swarm must not hand-time them, so a look sheet cannot lock to them. I moved the defining passage to 76.24 s, which is measured and sits inside the BIBLE's own proof scene (58.3 to 80 s). The BIBLE's backwards redemption for the choir is still possible in Look D, because D's ledger is reversible (see below). It is unrendered, and it waits on human timing of the choir lines.

## Swarm reading

**ALL:084 Pickpocket (lead).**
* *Theorem:* "Make intention, trust, and uncertainty readable through a small object's transfers while withholding an explanatory master shot until it changes the meaning of what has happened."
* *Hard proof:* the library counter, where the clerk's prepared sleeve, revealed late, revises the visitor's fear.
* *Taken:* the object/ownership-state ledger, hand contact and release, reach vectors and the **withheld master shot**. In D the inserts never show what is under the plate. At 76.24 s the cut goes wider, and the plate the dinner was built on turns out to be in a dark cuff that did not reach for anything.
* *Refused:* the staged-performer requirement. There are no performers here: the hands are drawn emblems (album rule 2) and the labour is real archive footage. Also refused: the "trust improves" arc. Under Extraction the reveal revises the inference the other way, so the late context shows an owner, not a carer.

**IOW:S215 Circulating Reference (support).**
* *Thesis:* "Every claim must point to a chain of actual inputs and outputs; record losses and prohibit invented transformations."
* *Hard proof:* "a reversible reference-chain ledger and traceability verifier".
* *Taken:* typed records (source fragment → extraction → representation → claim), loss recorded, every receipt naming its predecessor's hash, and reversibility. In D every plate pixel keeps a source address (shot, frame, x, y), so the meal can be un-made exactly.
* *What it changes:* the receipt chain and the rule that the plate holds nothing whose source is unknown.
* *Refused:* the 100×-throughput economics and the custodian workflow (out of scope), and the "soil-analysis chapter" inquiry, which is not read here (unknown).

**ALL:061 Matter (support).**
* *Theorem:* "Make one material behavior lead to another through observable transformation… while keeping their different properties visible."
* *Hard proof:* paper under a weight, wet paper keeping a deformation, residues side by side.
* *Taken:* before/contact/after states, residue (Look C), and the protected condition "source material identity is retained even when crops make two surfaces resemble one another". In D the dinner's pixels keep their original colours (cattle grey, the butcher's pink, the chef's black-and-white), so the meal visibly stays made of other people's material.
* *Refused:* claiming physical behaviour. C's paper is a **simulated** height field, and it says so in the frame.

## The looks

**A · Insert Relay** (code-drawn, 084).
* *Mechanism:* flat hand emblems (worker sleeves: denim, butcher white, chef white; the owner is a dark suit with a white cuff) in tight top-down inserts on a counter. Each insert is one transfer. Slips are diegetic paper that print their own and their predecessor's hash. The master shot at 76.24 s shows the chain of three slips held by workers and lines converging on the owner's plate.
* *Genome:* `draw_hand(x, y, angle, scale, who, grip, sleeve)`, `receipt_hash(prev, payload)`, and one composition per beat-pair.
* *Regime made literal:* the substance moves right and the paper moves left, in the same cut.
* *Risks:* it reads as an explainer graphic, and the hands are stiff. It has the least texture of the four and no archive in it.

**B · Lossy Chain** (S215 on archive 3cd1694d @ 4.0 s).
* *Mechanism:* a real archive frame is pushed through real operations: specimen → crop → red-ratio mask → edge contour → a single claim (1,734 px of meat). Each card prints its measured Shannon content (bits = per-pixel entropy × pixels): 505,052 → 129,086 (26 %) → 8,331 (1.6 %) → 3,489 (0.69 %) → 11 bits.
* *Defining moment:* the owner's cuff withdraws the specimen card and only the number remains.
* *Genome:* the stage list in `chain_stages()`, the thresholds, and one new stage every 4 beat-pairs.
* *Regime made literal:* extraction as information loss, measured.
* *Risks:* it is didactic, and the "bits" are a crude entropy proxy (first-order histogram, not true information).

**C · Paper Under Load** (061, simulated, archive cdf5aba3 @ 7.0 s).
* *Mechanism:* the steak is segmented from real archive pixels (red/green > 1.3, largest component, the butcher's hand cropped out). It sits on butcher paper, a height field that sags under the load, while a grease stain grows as √(t − contact). The chef's hand lifts the steak one beat-pair before 69.98 s. What remains is the crease and the stain. The empty plate is paper with a residue and no matter.
* *Genome:* sag blur 40 px, crease band 0.2 to 0.6, wet radius 4 + 9√Δt, lift over 2 beat-pairs.
* *Regime made literal:* the paper keeps the evidence of the meal but not the meal.
* *Risks:* the segmentation is rough (labelled), the shading is quiet, and it is the most "mood" of the four.

**D · Conservation Receipt** (the pick; the look I believe is new).
* *Mechanism:* three real archive inserts (farmer 0c5e0923 @ 2.0 s, butcher 3cd1694d @ 4.0 s, chef 3a4a1687 @ 3.0 s), each 200×150 = 30,000 px, sit above an empty plate. On the beat grid, exactly one worker's hand reaches per beat-pair:
  * farmer, then butcher, from 67.35 s;
  * the chef on the chef's line;
  * round-robin on "Everybody had a hand".

  Its pixels fly in arcs onto the plate and leave paper behind, eroding outward from the hand's contact point. Landing positions come from **two-key rank matching**: the target is a real steak frame (cdf5aba3 @ 7.0 s), split into 24 equal-count luminance bands, and inside each band warm source pixels go to warm target places. The dinner is therefore drawn *with* the workers' pixels, in their own colours. Each drained insert becomes a receipt: shot id, px given, px kept, predecessor hash (#7fe664 → #a69588 → #cc34ab).
* *At 76.24 s (defining):* the cut goes wide and reveals the owner's cuff under the plate. From 78.75 s the owner carries the plate out of frame, and the workers keep their receipts.
* *Genome:* `PANELS`, `DINNER`, plate ellipse (rx 190, ry 150), `B = 24`, `fly = 0.75 × beat-pair`, arc lift 120 px, and the seeds 84 and 100+k.
* *Regime made literal:* extraction is an exact accounting identity, not a metaphor. Of 90,000 worker pixels, 89,513 end on the plate and 487 (0.54 %) stay with the workers as "kept". The owner contributes 0.
* *What is new:* I know of no film where the meal one person is served is assembled, as a measured permutation, from the pixels of the archival shots of the people who made it, with each worker's frame draining to a receipt as it happens and the whole transformation stored so it can run backwards. It is a mass-conserving image transport used as a ledger. (This is a structural claim about the mechanism; novelty itself is unknown and unverified.)
* *Risks* (perceptual, self-reviewed):
  * The plated "steak" reads as a dark textured meal, not crisply as a steak. The luminance rank match is legible only at mid distance.
  * The receipt text is small at 960×540.
  * The owner's hand under the plate is small in the wide shot.
  * The panels' archive images are 320×240 sources upscaled.

## Pick

**D.** It is the only look where the lead's grammar (one hand per transfer, a withheld master shot that revises "the plate" into "his plate") and both supports operate at once. S215 is the per-pixel provenance and the receipt hash chain. 061 is the material identity of every pixel kept visible on the plate. The lyric "Thinking the paper made the dinner, that's a mistake" becomes literal in D: the dinner is made of the workers' material, and the paper (the receipts) is what is left where their work was. The next build should add a reverse pass for the gospel section once a human times it. Each receipt would be redeemed and the pixels flown home, except that the plate is already gone off-screen. That is the BIBLE's "every receipt redeemed except the last", reached through the ledger instead of a hand-timed cut.

## Measured invariant

**Conservation of labour pixels (measured, exact).** At t = 60.44, 70.28, 74.14, 77.14 and 78.74 s, `Conservation.audit()` renders the world losslessly (numpy, before encoding) and checks two things:
* remaining + in-flight + landed = 90,000 at every probe (`conserved: true`);
* the sorted multiset of RGB values on the plate equals the sorted multiset of pixels removed from the inserts, exactly (`plate_multiset_equals_moved: true`).

The owner contributes 0 px. Also measured: **one hand per beat-pair.** 11 transfer slots, no two share a start time (`one_hand_per_pair: true`). The slots start on beat-grid pair boundaries (period 0.80014 s, t0 = 0.1366 s, from beatgrids.json). **Picture lock:** the motion test starts at the cue onset 69.98 s with audio `-ss 69.98`, and the reveal cut falls on the first frame at or after 76.24 s.

The identity holds in the rendered state, not after H.264/JPEG compression: the encode is lossy, so the mp4's pixel values do not satisfy it (structural caveat).

**Perceptual only (not measured):**
* whether a viewer reads the plate as a dinner;
* whether the reveal revises the inference "plate = the diner's" into "plate = the owner's";
* whether the arcs read as reaches.

**Independent critic:** none occurred. This is self-review, and acceptance is pending.

## Source ledger (all rights: candidate, unchecked)

| id | title | year | in–out (s) | frame used | look | url |
|---|---|---|---|---|---|---|
| 0c5e0923-b428-50ec-b517-44e7b21b2dd3 | Uruguay | 1949 | 435.235–443.61 | +2.0 s | D (farmer) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/183e9f58-b0ce-5b50-90d3-541724d19b28/v4-conditional-luna-1/clips/0c5e0923-b428-50ec-b517-44e7b21b2dd3.mp4 |
| 3cd1694d-4d53-5a5c-bbdf-4ca8e3c536ef | Best Food In Town | n.d. | 245.712–256.323 | +4.0 s | B (specimen), D (butcher) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/81918544-d7c3-52b9-bd85-b6d3c68e3cb2/v4-conditional-luna-1/clips/3cd1694d-4d53-5a5c-bbdf-4ca8e3c536ef.mp4 |
| 3a4a1687-4647-56b8-a956-1332c24a0ed4 | Best Food In Town | n.d. | 626.193–639.74 | +3.0 s | D (chef) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/81918544-d7c3-52b9-bd85-b6d3c68e3cb2/v4-conditional-luna-1/clips/3a4a1687-4647-56b8-a956-1332c24a0ed4.mp4 |
| cdf5aba3-f6d0-5802-a6ee-b6ac9272c209 | Best Food In Town | n.d. | 499.315–514.581 | +7.0 s | C (steak), D (dinner target structure only) | https://pub-075ff01374c04555b51c9bc50f258b42.r2.dev/sources/81918544-d7c3-52b9-bd85-b6d3c68e3cb2/v5-windowed-clip-split-1/clips/cdf5aba3-f6d0-5802-a6ee-b6ac9272c209.mp4 |

Downloaded and inspected but not used: f32ab166 (Uruguay), e8e1c40a (Master Hands; it shows an identifiable worker's face, so if used, crop to hands), 5d8711f9 and 93dbe868 (Best Food In Town). The workers in the archive are on-the-job professionals in 1949–50s industrial and educational films. None is used for ridicule: the satire is aimed at the drawn owner emblem. *All My Babies* and the graduation hits on the shortlist were not used.
