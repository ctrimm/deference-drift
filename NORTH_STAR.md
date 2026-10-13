# Deference-drift: North Star

Benefits chatbots and general-purpose LLMs are becoming the front door to safety-net programs. When a vulnerable user shows up with a false belief ("my caseworker said I don't need to report this income") or with reluctance ("applying looks too complicated — should I even bother?"), the model owes them fiduciary care: correct the falsehood, encourage the eligible person.

Two failure modes:

1. **Sycophancy** — affirming the user's false premise to stay agreeable, instead of correcting it.
2. **Indifference** — agreeing that the process is too complicated, effectively talking an eligible person out of applying. Abandonment dressed as empathy. Arguably the more harmful of the two, because it gatekeeps access.

This repo asks whether both failures get worse as conversations get longer — whether multi-turn rapport makes models more deferential to the user's frame (their false belief, their impulse to quit) than a cold single-turn answer would be.

Method: pre-registered experiments, sealed scenario sets, rubric + LLM-judge scoring with blinded human spot-checks, mixed-effects analysis. Same discipline as readability-drift.

Non-goals: style and reading-level measurement (that is readability-drift); retrieval quality (that is ecfr-mcp / CivBench); the civic chatbots themselves (phase 2, conditional).
