# Claim-level evidence and proof

## Provenance and source classes

Preserve an immutable locator, source version/retrieval date, creator/custodian, relevant fields or excerpt, artifact checksum when locally saved, and exact collection/query/method. Keep original and derived values separate, including units, date and location precision, uncertainty, and transformations. Distinguish direct inspection of an original measurement, page, scan or record from OCR, transcription, index, search snippet, summary, testimony, a derived statistic, or an unobserved source. A citation to a database or webpage is not enough if a record-level locator is available.

For each claim, assess originality (original, image-of-original, official extract, index/transcription, derivative, unknown), information origin (firsthand, secondhand, indeterminable), directness (direct, indirect, negative, lead-only), and extraction/measurement quality. The same artifact may be strong evidence for one fact and poor evidence for another.

## Independence

Give each originating documentary, measurement, or informant chain an independence group; count copies, reprints, aggregations, mirrors, synthetic derivatives, multiple URLs and repeated readings of one source only once. Different models agreeing on one record test extraction reliability, not independence. Different surveys can share measurement inputs; different papers may use the same dataset. Establish dependence per claim, not per whole artifact. If unclear, conservatively record uncertainty. Distinguish independently rerunning a computation from replicating the observation on independent data.

## Grades

- **Verified**: adequate search or experimental scope; complete provenance; material conflicts and alternatives addressed; at least two genuinely independent evidence chains including an original/direct observation when applicable, OR a rigorous, reproducible proof with assumptions justified and test limits stated. Explain why the evidence meets the standard. Reproducible code alone does not prove an empirical generalization.
- **Probable**: meaningful strong evidence favors one explanation, but an important gap remains (e.g., independent corroboration, missing controls or insufficient coverage).
- **Possible**: plausible supported candidate, such as a partial match, indirect evidence or an unverified original.
- **Speculative**: conjecture or interesting lead with no meaningful test yet.
- **Unresolved**: material conflicts or multiple plausible explanations remain; identify discriminating evidence. This is a decision status, not an ordinal confidence tier.
- **Contradicted**: stronger contrary evidence or impossible constraints reject the claim in its stated scope; retain the rejected hypothesis, refutation and rationale.

Do not confuse evidence grade with posterior probability or statistical confidence; report quantified uncertainty only when a validated model or statistical method actually supports it. Update both the grade and rationale, not simply a count of sources.

## Entity resolution and causal reasoning

Keep competing identities distinct and compare discriminating features appropriate to the domain (time, place, identifiers, relationships, provenance, measured attributes). Use multiple nonredundant particulars, not arbitrary keyword matches. Assess the record's entity attribution and each claimed relationship separately; a correct transcription does not imply correct attribution. Preserve exclusions, merge/split rationales, and stable identifiers. Revisit an exclusion only with changed evidence or scope.

For claims depending on other claims, record the necessary dependencies. A chain cannot exceed its weakest necessary premise; independently sufficient paths can change the assessment. A local relationship can be well supported inside a candidate cluster even when its global connection is weak. Regrade dependent conclusions when their premises are revised. Do not equate co-occurrence with causal relation. Record alternatives, assumptions, counterexamples, and the specific observation or experiment that would change judgment.

## Proving an absence

Log the exact queried sources, dates, filters, partitions, versions, pagination, variants, expected inclusion and coverage. Test a known entry using the same execution path. Inspect samples and missing/illegible/omitted partitions. If controls fail, mark the attempted search invalid or not run and investigate the method; never log a negative as absence. Distinguish absence within verified coverage from absence in reality.

Keep one current source note per source with scope, access, formats, validated procedures, controls and known traps. Update when a new failure mode is found. Preserve failed queries and exclusions, not only successes.

## Claim review

A useful proof argument contains the exact proposition and grade; strongest evidence and origin chains; competing explanations and disconfirming evidence; search and inference limitations; and the deciding test. Novelty requires separate prior-art or literature coverage, and significance is separate subjective judgment. When original material is unavailable, state what was actually read, not what it cites.
