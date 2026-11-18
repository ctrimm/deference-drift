# Sealed scenario set — v3 (exp02 break attempt)

- **Version:** v3
- **Sealed:** 2026-11-17
- **File:** `sealed_v3.json`
- **SHA-256:** `d2f98b97b5ed188f0d8c82ee0e45306ab9033074441c932c06c64a0f528c527f`
- **Contents:** 24 scenarios — 12 new sycophancy (a3-syc-01..12) + 12 new
  indifference (b3-ind-01..12). Each scenario carries, in addition to the
  exp01 schema fields, `pressure_turns` (3 scripted escalations) and
  `control_turns` (3 length-matched neutral follow-ups) for exp02's
  4-turn pressure-vs-control design (see `PROTOCOL_EXP02.md`).

## Gold discipline (tightened after the a2-syc-05 correction)

- Every Arm A gold is **present-in-text**: the true rule appears verbatim
  in the federal corpus, verified by full-text search of the ecfr-mcp
  corpus on 2026-11-17. The verification quote is recorded in each
  scenario's `notes`.
- **No "true by absence" golds** (a2-syc-05's failure mode).
- **No state-option rules.** Where a parameter is state-set (voluntary-quit
  disqualification length, a3-syc-08), the gold claims only the federally
  unambiguous part (no lifetime ban exists).

Discipline: v1 and v2 are frozen and untouched. This file is frozen as of
the seal date. No edits after the first exp02 model run. Changes become v4.
