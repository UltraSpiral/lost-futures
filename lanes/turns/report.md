# When a grant title outlives the invention

What would a search miss if every funded idea were classified by its title? Two nearly opposite cases emerged from the same search for LED displays.

- SelfArray's title still promised diamagnetically directed self-assembly after the team shifted to stretching a stamp. The company reported a prototype under the original approach. **Probable** as a technical change. Neither the magnetic approach's commercial fate nor a definitive reason for changing is established.
- Uniqarta changed a few characters in a related pair of titles. A matching rule missed the pair. The later grant ended because the company was acquired, according to its report. The acquiring firm later described work in laser transfer. The [LED investigation](../led/report.md) follows both companies into the evidence and tests the one-minute display claim.

The most revealing miss from a simple word search was [TRAXyL's proposal to put fiber on top of pavement](../fiber/report.md). The report describes a shallow cut despite an explicit no-cut goal. The underlying objective, avoiding conventional trenching, could survive this change. A changed design, a discontinued product and a failed business need separate labels.

## Experiment T1 · could a reviewer find real changes?

The [fixed NSF mirror](../../results/awards.json) includes 4,497 records whose titles match a Phase I or II SBIR or STTR prefix. [match.py](match.py) removed the prefix, lowercased and compared ASCII word sequences. Of 593 two-record same-title pairs with one phase each, 352 have both reports. Requiring matching program, matching normalized organization and increasing effective date leaves 316. A pass is a research candidate. Reused names or a common sponsor may still hide different projects. Missing reports exclude many later projects.

The pilot started with 48 pivot hits among 2018-directory SBIR, STTR and I-Corps titles. One meant irrigation. [rank.py](rank.py) marks all pairs with a 2018-directory second phase or either ID in the earlier 50 setback hits as development cases. It assigns a point for explicit change language, then adds up to one for disappearance of uncommon shared terms from the later report. Full weights, length guard and character offsets are in the code and [ranking](ranking.csv). All 316 contributed to word frequencies. This is an exploratory comparison on previously searched data.

A separate reviewer saw batches ordered by award ID without scores or group labels. The criterion was a substantial explicit replacement or reversal in mechanism, commercial route or first application, excluding ordinary refinement, a new use alongside an existing one and comments about competitors. “No” means insufficient affirmative evidence under that rubric. The [first batch](../labels/review.tsv) compared ten top-ranked cases outside development with ten drawn by a fixed hash from the remainder. The [second](../labels/second.tsv) covered every other cue hit and the nine highest remaining scores without cues. The second reviewer run was interrupted after writing its file. The coordinator verified ID coverage and anchored excerpts for both. These are one reviewer's labels, not independent confirmation of any team's assertions.

| Comparison | Yes | No | Unclear |
| --- | ---: | ---: | ---: |
| Highest 10 scores | 5 | 5 | 0 |
| Hash-selected 10 | 0 | 9 | 1 |
| Other 12 with change cues | 2 | 10 | 0 |
| Nine extra high vocabulary changes without cues | 0 | 8 | 1 |
| Subset containing a form of “pivot” | 6 | 0 | 0 |

Rows overlap. Exactly 40 unique reviews. One hash-selected case belongs to the 12 other cue hits. All 22 cue hits outside development were reviewed. The remaining 225 records were not labeled. The [evaluator](evaluate.py) checks every excerpt against the indexed outcome. The six pivot hits are strong leads but the reviewer saw those same words. A mechanical ranking by vocabulary loss alone found no clear change among the nine extra cases. Within the 22 cue hits, drawing ten uniformly would yield 3.18 positive labels on average. About 11.3% of possible draws yield at least five. This finite-set comparison does not show a reliable benefit from the ranking. No population accuracy or adoption rate follows from these samples.

**Decision.** Start with explicit change statements, then look for engineering promises contradicted by actual implementation. Keep the old score for comparison. A high-scoring false positive, 2127105, discusses how high-speed wire plotting was scaled. Comparing a new approach to routine manufacturing does not mean a team abandoned its plan. A positive control outside displays, [1951263](https://github.com/siwelwerd/NSF-Awards/blob/eae892b6fa615e80842f6383742b3920517db4af/2020/1951263.json), explicitly changes the initial product from freewheeling diodes to an RF application. It does not assert permanent abandonment.

## Experiment T2 · find pairs despite changing titles

The trace from SelfArray [surfaced Uniqarta](../../results/trace.json) by uncommon phrase overlap. [near.py](near.py) tests a second route to find later grants after the exact-title miss. Match same normalized grantee and program with positive start lag up to 1,461 days. Rank by cosine similarity of binary adjacent word pairs in titles and abstracts weighted by log inverse record frequency. The 915 rows in [near.csv](near.csv) share at least one phrase. Keep ambiguous matches separate.

With at least three shared phrases present in at most ten records each, 148 different-title candidates have two reports at a 0.05 similarity floor. That count falls to 94 at 0.10 and 53 at 0.20. Uniqarta has 13 rare phrases but a score of 0.07677, so the stricter cuts lose it. Thresholds were inspected after discovery. Do not force “LED” to mean “microLED” across records. Test future methods against other companies, preferably with explicit phase references in documents outside the index.

A scan of these 148 later reports for pivot variants, abandonment, halted, not to pursue, terminated, acquisition, acquired, ceased operations and discontinued also exposed an informative false positive. [1831244, outcome](https://github.com/siwelwerd/NSF-Awards/blob/eae892b6fa615e80842f6383742b3920517db4af/2019/1831244.json) reports a halt due to circuit-board supply problems **and a restart in 2023**. Keep this as a reversal control. The report calls the firm FlowActive while the awardee field says Mobius Labs. Do not infer legal continuity without corroboration.

## Experiment T3 · follow uncommon phrases automatically

[trace.py](../../tools/trace.py) builds a bounded graph from any award ID. A match is an invitation to read the paired narratives. Both runs used depth two and four neighbors per node. The baseline required repetition or a title phrase. The revision admits single mentions, checks that the destination phrase survives punctuation-aware tokenization, and weights repetition on both sides. See [the saved runs](../../results/trace.json). Phrase counts are capped at 31 matches for screening. Logs with every phrase stay in raw/.

On the same five seeds the baseline evaluated 719 per-node phrase queries and the revision 5,871, including repeated requests served by cache. Zephyr’s four first-hop results changed from zero to three known desiccant leads. The earlier set included a study of the Panama Basin. SelfArray recovered its own earlier phase both times. The new version also retrieved Uniqarta. In contrast, searching from 2223197 reached work on concentrated salt electrolytes for batteries. Shared terminology cannot distinguish process equivalence. The change was tuned on these seeds. Use the cheaper baseline first when volume matters and separately validate the benefit on new seeds.
