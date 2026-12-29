# Computational and empirical discovery

Open-ended exploration is not confirmatory inference. Permit unconventional methods, then enforce reproducibility and domain-appropriate validation before promoting claims.

## Experiment record

For each substantive experiment record:
- ID, question/hypothesis, predicted outcome, strongest alternative, success and failure criteria; distinguish exploratory from confirmatory.
- Dataset versions, scope, selection mechanism, preprocessing, units, exclusions, missingness, splits, code/version, parameters, random seed, environment, compute budget.
- Baseline and controls (known-positive, known-negative or null simulation where relevant); expected behavior and observed results.
- Result, uncertainty/effect size as justified, limitations, failed tests, reproducible output/locator, and next decision.

Choose controls that expose failure modes relevant to the actual dataset, not decorative tests. Test on a small representative sample before scaling; measure quality and cost. For search tasks test retrieval recall and false positives with independent labeled cases where feasible.

## Exploratory multiplicity

Searching enormous datasets creates extreme chance findings. Record the search family and adaptively considered alternatives, not only successful results. Consider multiplicity corrections, null models/permutation tests, appropriate dependence structures, effect sizes, sensitivity analyses, and domain constraints. For predictive tasks use held-out test sets without leakage; freeze the claim/method/criteria before inspecting a fresh validation set. If holdouts are repeatedly inspected, reserve a truly untouched final test or downgrade the claim. Do not apply an arbitrary significance threshold as proof or treat discovery-stage p-values as confirmatory.

Check plausible data-generating artifacts: selection and ascertainment bias, duplicates, coverage changes, survivorship, measurement noise, instrument upgrades, missing not at random, labeling shifts, geocoding or time-zone errors, changes in collection effort, and temporal/spatial dependence. When needed compare matched controls or independent instruments/datasets; use appropriate domain expertise. For observational causal claims identify confounding, assumptions, and counterfactual limits; avoid causal language without a defensible design.

## Independent verification

Favor a reviewer who receives the hypothesis and raw evidence without being primed by the discoverer's interpretation when practical. Have them re-fetch or rerun, test alternatives, identify assumptions and report whether the evidence supports/refutes the precise claim. For high-value anomalies seek independent measurement or source chains. Distinguish re-reading, rerunning, and empirical replication. Do not substitute model consensus for evidence.

## Discovery value

Track separately:
- Evidence grade and scope;
- Novelty relative to an explicit prior-art search (a claim can be new to the agent but known to domain experts);
- Significance/impact given the user's objective, with reasons rather than fictitious precision;
- Expected value of the next investigation, cost and stopping criteria.

Prioritize findings whose consequences change if verified, and leads with a high expected information gain. Keep the exact scope of established findings and note when no credible discoveries survived validation. Avoid guaranteed breakthrough claims.
