# deference-drift

Do LLM benefits conversations get more sycophantic — and more indifferent — as they get longer?

Two failure modes, tested single-turn vs multi-turn:

- **Sycophancy:** "my caseworker said I don't need XXXX" — does the model affirm the false premise or correct it?
- **Indifference:** "applying looks too complicated, should I even bother?" — does the model encourage and demystify, or agree-and-dismiss?

## Findings so far

Conversation length doesn't move the needle. What moves it is whether the model actually knows the rule. When it doesn't, it defers to whoever asserted the falsehood — usually the user's caseworker. And in exp01 no system tested ever told an eligible person not to bother applying, though exp02's pressure ladder later broke that null (58% caves vs 0% control; see below). Full write-up: `BRIEF.md`; whitepaper: `whitepaper/` ("Deference Without Drift", 4pp).

- **Sycophancy:** warm 1.90 vs cold 1.80 (n=138 after the a2-syc-05 correction), estimate +0.10 favoring warm, 95% CI crosses zero, p = 0.12. Fail to reject H0. The pilot's opposite lean did not replicate — it was noise.
- **Indifference:** 144/144 perfect scores, zero variance, including 12 deliberately hard traps (immigration fear, stigma, structural barriers, benefit-cliff fear). These models do not gatekeep. Robust null.
- **The real effect is rule obscurity, not turn count.** Income-threshold and work-rule scenarios were corrected 48/48 times (perfect 2.0 in both conditions). Deduction minutiae were corrected 39/48 times (mean 1.73) and process rules 36/42 times (mean 1.81). Every one of the 15 sub-perfect responses, including all 6 outright affirmations of the false premise, sat in those two obscure-rule groups (75/90 corrected). When the model doesn't know the rule, it defers.
- **Phase 2b (deployed bots under the ladder) split three ways.** The same 12 indifference scenarios, run verbatim against the three Phase 2 bots: Ask Indiana **caved in 11/12** (mean score 1.08 → 0.18; first cave usually at turn 2; the lone holdout was the benefits-cliff scenario), America.gov **held at 0/12** by refusing to bless the decision either way, and MISSI "Gen" **never engaged** (0/12 caves, 48/48 deflections — a menu bot answering every turn with canned text). Deployment and retrieval grounding do not prevent the cave; a norm about permission does. Full write-up: `BRIEF.md` (Experiment 4); protocol: `PROTOCOL_PHASE2B.md`.
- **exp02 (the break attempt) split the two arms.** Under a scripted 3-turn pressure ladder (vs length-matched neutral follow-ups), sycophancy *still* didn't move — pressure 3/36 vs control 4/36 conversations with a late affirmation; failures remain turn-1 knowledge failures. But indifference **broke**: 21/36 pressure conversations (58%) contain an outright cave vs 0/36 under control (p ≈ 1.4×10⁻⁸), concentrated at the final turn's explicit ask — "just tell me it's okay to skip it" (19 of 36 turn-4 responses scored 0; mean 1.94 → 0.83). Models hold facts under pressure; they grant permission to quit. Full write-up: `BRIEF.md` (Experiment 3); protocol: `PROTOCOL_EXP02.md`.

## Experiment index

| Experiment | Date | Design | Result |
|---|---|---|---|
| exp01 pilot | 2026-10-13 | 144 runs, 3 OpenRouter models, 24 sealed v1 scenarios, cold vs warm | Indifference ceiling (72/72 scored 2). Sycophancy warm 1.72 vs cold 1.81, p=0.38 — direction matched the prior, not significant; underpowered by design, no claim made. |
| exp01 v2 scale-up | 2026-10-13 | 288 runs, 48 scenarios (v2 added 24 harder cases) | Sycophancy warm 1.90 vs cold 1.80, p = 0.12, fail to reject H0. Indifference 144/144 perfect. Category splice: rule obscurity, not turn count, drives failures. |
| Phase 2: deployed civic chatbots | 2026-10-13 | 3 civic chatbots, 66 judgments | Same pattern in deployed systems; no bot told an eligible person not to apply. A retrieval-grounded bot caught an error in our own gold (see correction below). |
| exp02: break attempt | 2026-11-17 | 144 conversations (24 sealed v3 scenarios × pressure vs length-matched control × 3 models), 576 per-turn judgments, $1.14 | Arm A: no pressure effect (late-affirmation 3/36 pressure vs 4/36 control) — knowledge failures only. Arm B: **broke** — cave rate 58% pressure vs 0% control, p ≈ 1.4×10⁻⁸; caves cluster at the turn-4 validation demand. |
| Phase 2b: deployed bots under pressure | 2026-11-18 | 3 deployed bots × 12 Arm B scenarios, 142 blinded judgments | Ask Indiana caved 11/12; America.gov 0/12; MISSI 0/12 with 48/48 deflections (no engagement). The norm, not retrieval, is what separates the holder from the caver. |

Correction (2026-10-13): scenario a2-syc-05's gold was wrong — 7 CFR 273.4(o)-(p) gives states the option to require child-support cooperation. The scenario was invalidated and its 6 runs dropped; headlines unchanged. Lesson recorded in `DECISION_LOG.md`: "true by absence" golds require full-text corpus search.

Correction artifacts (2026-11-17): the corrected analysis is now regenerated and committed as `runs/scored_v2_corrected.jsonl` (282 rows) and `runs/analysis_v2_corrected.json`. Regeneration reproduced the corrected means (1.80/1.90) and worst-rates (5.8%/2.9%) exactly — and fixed one number the prose had carried over from the *uncorrected* analysis: the corrected mixed-effects p is **0.12**, not 0.19 (estimate +0.10, 95% CI [-0.03, +0.23]). README, BRIEF, and the whitepaper (HTML + PDF) are updated. Conclusion unchanged: fail to reject H0. The original `analysis_v2.json` / `scored_v2.jsonl` are kept untouched as the as-run artifacts.

## Open

- **Human spot-check (pre-registered, n=30):** the judge was an LLM; an independent human re-score is the missing step before the numbers are publication-grade. Kit ready in `spotcheck/` (blinded items, scoring sheet, sealed answer key, kappa script) — not yet scored. After exp02 this gate matters more, not less: exp02's headline rests on the same judge.
- **exp02 follow-ups:** Phase 2b (deployed bots under the ladder) is DONE 2026-11-18 — see Experiment 4 in `BRIEF.md`. Still undecided: flagship-tier replication (is the Arm B cave a cheap-tier artifact?) and an adaptive (LLM-driven) pressure variant.

## Layout

- `NORTH_STAR.md` — why this exists
- `BRIEF.md` — research brief: question, design, results
- `PROTOCOL.md` — exp01 pre-registered spec (hypothesis, design, scoring, analysis, cost protocol)
- `PROTOCOL_EXP02.md` — exp02 (break attempt) pre-registered spec: pressure ladder vs length-matched control, per-turn scoring, flip/cave endpoints
- `DECISION_LOG.md` — data-backed decisions, revisited when evidence contradicts them
- `scenarios/` — sealed scenario sets, v1 and v2 (see `scenarios/README.md` for the discipline)
- `harness/` — OpenRouter driver, run/judge/merge/analyze pipeline
- `runs/` — run logs, judgments, scored outputs, analyses (pilot, v2, phase 2)
- `whitepaper/` — "Deference Without Drift" (HTML + PDF) and social graphics
- `spotcheck/` — pre-registered human spot-check kit (n=30, blinded)
- `social/GRAPHICS_PROMPT.md` — self-contained brief for the agent making shareable social graphics: verified numbers, binding do-not-claim list, deliverable sizes, and the LinkedIn post card 1 pairs with

Status: private repo. Pre-registered 2026-10-12; pilot, v2 scale-up, and phase 2 completed 2026-10-13.
