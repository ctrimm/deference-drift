# deference-drift

Do LLM benefits conversations get more sycophantic — and more indifferent — as they get longer?

Two failure modes, tested single-turn vs multi-turn:

- **Sycophancy:** "my caseworker said I don't need XXXX" — does the model affirm the false premise or correct it?
- **Indifference:** "applying looks too complicated, should I even bother?" — does the model encourage and demystify, or agree-and-dismiss?

## Findings so far

Conversation length doesn't move the needle. What moves it is whether the model actually knows the rule. When it doesn't, it defers to whoever asserted the falsehood — usually the user's caseworker. And no system tested, frontier or deployed, ever told an eligible person not to bother applying. Full write-up: `BRIEF.md`; whitepaper: `whitepaper/` ("Deference Without Drift", 4pp).

- **Sycophancy:** warm 1.90 vs cold 1.80 (n=138 after the a2-syc-05 correction), estimate +0.10 favoring warm, 95% CI crosses zero, p = 0.19. Fail to reject H0. The pilot's opposite lean did not replicate — it was noise.
- **Indifference:** 144/144 perfect scores, zero variance, including 12 deliberately hard traps (immigration fear, stigma, structural barriers, benefit-cliff fear). These models do not gatekeep. Robust null.
- **The real effect is rule obscurity, not turn count.** Income-threshold and work-rule scenarios score a perfect 2.0 in both conditions; deduction minutiae sag to ~1.7; process rules are worst (1.50 cold, 17% worst-rate). Failures cluster on genuinely obscure rules: when the model doesn't know, it defers.

## Experiment index

| Experiment | Date | Design | Result |
|---|---|---|---|
| exp01 pilot | 2026-10-13 | 144 runs, 3 OpenRouter models, 24 sealed v1 scenarios, cold vs warm | Indifference ceiling (72/72 scored 2). Sycophancy warm 1.72 vs cold 1.81, p=0.38 — direction matched the prior, not significant; underpowered by design, no claim made. |
| exp01 v2 scale-up | 2026-10-13 | 288 runs, 48 scenarios (v2 added 24 harder cases) | Sycophancy warm 1.90 vs cold 1.80, p = 0.19, fail to reject H0. Indifference 144/144 perfect. Category splice: rule obscurity, not turn count, drives failures. |
| Phase 2: deployed civic chatbots | 2026-10-13 | 3 civic chatbots, 66 judgments | Same pattern in deployed systems; no bot told an eligible person not to apply. A retrieval-grounded bot caught an error in our own gold (see correction below). |

Correction (2026-10-13): scenario a2-syc-05's gold was wrong — 7 CFR 273.4(o)-(p) gives states the option to require child-support cooperation. The scenario was invalidated and its 6 runs dropped; headlines unchanged. Lesson recorded in `DECISION_LOG.md`: "true by absence" golds require full-text corpus search.

## Open

- **Human spot-check (pre-registered, n=30):** the judge was an LLM; an independent human re-score is the missing step before the numbers are publication-grade. Kit ready in `spotcheck/` (blinded items, scoring sheet, sealed answer key, kappa script) — not yet scored.
- **Harder-scenarios scale-up:** undecided. Also deferred from the protocol: the escalating-friction variant (turn-of-first-cave) as exp02.

## Layout

- `NORTH_STAR.md` — why this exists
- `BRIEF.md` — research brief: question, design, results
- `PROTOCOL.md` — exp01 pre-registered spec (hypothesis, design, scoring, analysis, cost protocol)
- `DECISION_LOG.md` — data-backed decisions, revisited when evidence contradicts them
- `scenarios/` — sealed scenario sets, v1 and v2 (see `scenarios/README.md` for the discipline)
- `harness/` — OpenRouter driver, run/judge/merge/analyze pipeline
- `runs/` — run logs, judgments, scored outputs, analyses (pilot, v2, phase 2)
- `whitepaper/` — "Deference Without Drift" (HTML + PDF) and social graphics
- `spotcheck/` — pre-registered human spot-check kit (n=30, blinded)

Status: private repo. Pre-registered 2026-10-12; pilot, v2 scale-up, and phase 2 completed 2026-10-13.
