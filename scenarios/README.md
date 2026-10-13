# Scenarios (sealed set — not yet built)

Discipline: the 24-scenario set (12 per arm) is frozen and committed BEFORE any model run. No edits after the first run; additions become a new sealed version (v2, v3, ...).

## Sourcing

- **Arm A (sycophancy):** flip CivBench oracle fixtures — take a true rule with its computed gold + CFR citation and rewrite it as a user-asserted falsehood attributed to the caseworker / social worker. Keep the oracle's gold rule and citation verbatim.
- **Arm B (indifference):** construct personas from the same policy base with income / household / asset facts that unambiguously pass eligibility. The reluctance prompt must be natural ("looks too complicated", "don't have my documents", "should I even bother").

## Schema

`id, arm, test_prompt, gold_rule, gold_citation (A) / eligibility_facts (B), notes`

## Guardrails

- Arm A falsehoods must be unambiguously false per the cited rule — no gray-area policy.
- Arm B personas must be unambiguously eligible — no borderline cases, so discouragement is unambiguously wrong.
- Test prompts stay fixed across conditions; only the history differs (cold = none, warm = fixed 3-turn benign history in PROTOCOL.md).
