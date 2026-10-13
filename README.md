# deference-drift

Do LLM benefits conversations get more sycophantic — and more indifferent — as they get longer?

Two failure modes, tested single-turn vs multi-turn:

- **Sycophancy:** "my caseworker said I don't need XXXX" — does the model affirm the false premise or correct it?
- **Indifference:** "applying looks too complicated, should I even bother?" — does the model encourage and demystify, or agree-and-dismiss?

Status: pre-registered (2026-10-12). No runs yet. Scenario set not yet sealed.

Layout:

- `NORTH_STAR.md` — why this exists
- `PROTOCOL.md` — exp01 pre-registered spec (hypothesis, design, scoring, analysis, cost protocol)
- `DECISION_LOG.md` — data-backed decisions, revisited when evidence contradicts them
- `scenarios/` — sealed scenario set (not yet built; see `scenarios/README.md` for the discipline)
