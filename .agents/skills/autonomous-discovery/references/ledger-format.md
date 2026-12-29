# Optional portable JSON ledger

Use only if the project lacks an equivalent structure. Store raw records elsewhere if large or constrained. Schema is intentionally small; additional fields are welcome.

```json
{
  "artifacts": [
    {"id":"a1","locator":"dataset v1, table X, record 42","reading":"original","independence_group":"measurement-42"},
    {"id":"a2","locator":"dataset v2, table Y, record 7","reading":"original","independence_group":"independent-survey-7"}
  ],
  "claims": [
    {"id":"c1","statement":"Precisely specified, testable proposition","grade":"verified","rationale":"Explain scope, conflicts and independent evidence.",
     "evidence":[{"artifact_id":"a1","role":"support","detail":"Exact field or computed result"},{"artifact_id":"a2","role":"support","detail":"Independent result"}],
     "dependencies":[]}
  ],
  "searches": [
    {"id":"s1","scope":"exact version/partition/query","status":"not_found","control_passed":true,"coverage_verified":true,"expected_visible":true}
  ]
}
```

Allowed artifact readings: original, original_image, original_text, official_extract, measurement, transcription, ocr, index, snippet, summary, testimony, unknown, derived. Provide `independence_group` where known, using the same token for derivatives of a common source. Claim evidence may override an artifact's group for mixed-origin facts using `independence_group`, with a rationale in `detail`. Evidence roles: support, contradict, contextual, lead. Add metadata, provenance, reproducible code, novelty and significance separately.

Verified claim structure: either at least two distinct known supporting independence groups including at least one directly inspected original/measurement, or `proof_type: "rigorous"` and a nonempty `proof_locator` pointing to a reproducible proof. This structural condition does not itself establish verification. `dependencies` lists necessary claim IDs (use an independent claim or separately documented sufficient proof for alternate paths). A dependency cycle or overgraded necessary link is an error. Unresolved and contradicted dependencies cannot support a verified/probable/possible claim.

For search status use hit, not_found, partial, blocked, invalid, not_run. A not_found record requires all three control/coverage/expected-visibility booleans. Missing evidence ≠ evidence of absence.

Run `python3 scripts/audit_ledger.py /path/to/ledger.json` from the skill directory (or invoke by absolute script path). A nonzero exit means inspect and correct structural errors; factual truth, source independence, methodological adequacy and domain checks still need review.
