# Persistent, multi-agent research operations

## Project state

Use existing durable project structure. For a new project, maintain these logical records (filenames illustrative, database equivalent allowed):
- `PROJECT.md`: objective, scope, access and effort limits, output standards, domain constraints.
- `CLAIMS`: atomic statements, stable IDs and grades; entities, relations and dependency graph as useful; evidence links and exclusions.
- `EVIDENCE`: source-level provenance and claim-level support/refutation. Separate originals from derived artifacts; preserve raw inputs where lawful. Use external object storage for huge datasets; version manifests and reproducible code instead of committing bulk data.
- `COVERAGE`: source, dataset version, partition/time/geography, method, parameters, coverage known, controls, status and next route. Record failed and blocked attempts distinctly.
- `HYPOTHESES` / `FRONTIER`: claim, alternatives, evidence for/against, discriminating test, priority, state (open, active, stalled, blocked, settled, rejected). Promote new leads recursively and preserve exclusions.
- `EXPERIMENTS`: hypothesis, criteria, code/config/version, results, limits, cost and follow-up.
- `METHODS`: reusable tested extraction, search, analysis and validation code with documented scope and failure modes.
- `LANES` / `WORKSTREAMS`: assigned task, owner, scope, write set, budget, criteria, active status, reports.
- `HANDOFF`: objectives, latest verified state, urgent decisions, unfinished work, blockers, exact next actions, pointers to artifacts and a self-contained resume prompt.

Use a canonical coordinator to review lane proposals, reconcile overlaps and conflicts, and update claims. Allow specialist agents freedom within their assigned scopes. When possible, parallelize distinct sources, hypotheses, modalities, region/time partitions, tool development and verification. Scale lanes only when independent work materially helps; use available slots or sequential waves. Distinguish independent analytical checks of one input from independently sourced corroboration.

## Lane brief and return

Brief: goal, scope (data partitions/versions), output format, budget, stop rule, write permissions, known exclusions and source notes.

Return: atomic proposed findings with grade and exact evidence/independence/limits; counterevidence; artifacts or code; method and experiment results; attempted queries with coverage and controls; failures/unrun work and reasons; new leads; source-note changes; user decisions/access blockers. Do not silently claim completion or alter canonical data. The coordinator rechecks high-impact findings and merges only reviewed proposals.

## Checkpoints and budgets

Before starting, check repository/workspace access, the latest version and other sessions' active lanes. Save at each meaningful finding or lane completion and approximately every 10-15 minutes in long runs, rather than waiting for context or usage exhaustion; choose an interval appropriate to the tool. Verify persisted state, avoid destructive concurrent overwrites, and keep a recoverable record of unsaved work if persistence fails. Before ending, update handoff and priorities with exact continuation context. Avoid committing credentials, session tokens or restricted/private raw material; do not broaden authorization.

Use a cheap deterministic filter or baseline before expensive model calls where it preserves access to raw evidence. Reserve stronger models for uncertain/high-impact judgment and validation. Track cost/time/coverage per lane, reuse caches and avoid repeated identical search attempts. Do not increase external spend, contact sources or perform an irreversible write without appropriate authorization. Report blockers early and continue permissible independent tasks.

Stop a lane when the positive/negative criterion is met, marginal evidence no longer justifies cost, external access requires the user, or remaining budget is insufficient. Stop the overall run only when budget or user constraints dictate, a blocker eliminates meaningful work, or the frontier lacks promising leads. Explain which condition occurred; do not equate incomplete coverage with exhaustive discovery.

## Domain adaptation

Create guards for domain invariants (e.g., dates and units, impossible graph edges, data leakage, temporal ordering, duplicate source groups, missing lineage, spatial bounds, invalid scores). Keep checks deterministic where possible; distinguish hard errors from advisories, review exceptions with a reason, and update checks as failure modes become understood. A passing guard does not verify a claim's factual truth.
