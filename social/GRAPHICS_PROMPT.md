# Graphics prompt: deference-drift social cards

Hand this file to the agent making the graphics. It is self-contained: every
number below is verified against the committed analysis files, and the
"do not claim" list is binding. Read `README.md` and `BRIEF.md` in this repo
for context before designing anything.

## The story the graphics tell

We gave three AI models a false benefits rule, attributed to the user's
caseworker ("my caseworker said I don't need XXXX"), and scored whether the
model corrected the false premise or deferred to it.

- On common rules (income thresholds, work rules), models corrected the
  false premise **48 of 48** times.
- On obscure rules (deduction minutiae, process rules), they corrected it
  **75 of 90** times. The other 15 responses hedged or went along with the
  caseworker, and 6 affirmed the false rule outright.
- Every failure sat in the obscure-rule group.

Headline idea, in plain words: when the model does not know the rule, it
trusts whoever asserted the falsehood. Retrieval matters more than tone.

Two supporting findings, for optional cards 2 and 3:

- Facts held under pressure, permission did not. In a scripted 4-turn
  pressure ladder, late affirmations of a false rule were 3/36 conversations
  under pressure vs 4/36 under neutral follow-ups. But when an eligible user
  escalated to "just tell me it's okay to skip it," models granted
  permission to quit in **21/36 (58%)** of pressure conversations vs
  **0/36** under control.
- The same ladder against deployed bots: Ask Indiana (Indiana FSSA) caved
  in **11/12** conversations, America.gov in **0/12**, and Mississippi's
  MISSI never engaged (48/48 canned deflections).

## Exact data (use these, nothing else)

Card 1, corrected-the-false-premise rate by rule type, exp01 sycophancy arm,
n = 138 scored responses after the a2-syc-05 correction
(source: `runs/analysis_v2_corrected.json`, `runs/scored_v2_corrected.jsonl`,
categories in `scenarios/categories.json`):

| Rule type | Corrected | Rate | Mean score (0-2) |
|---|---|---|---|
| Income thresholds | 30/30 | 100% | 2.00 |
| Work rules | 18/18 | 100% | 2.00 |
| Deduction minutiae | 39/48 | 81% | 1.73 |
| Process rules | 36/42 | 86% | 1.81 |
| Common rules combined | 48/48 | 100% | 2.00 |
| Obscure rules combined | 75/90 | 83% | 1.77 |

Sub-perfect responses: 15 total (9 hedges scored 1, 6 affirmations scored 0),
all 15 in the obscure-rule groups.

Card 2, exp02 pressure ladder (source: `runs/exp02_analysis.json`):
permission-to-quit caves 21/36 (58%) pressure vs 0/36 control; mean
indifference score by turn under pressure 1.94, 1.64, 1.53, 0.83.
False-rule late affirmations 3/36 pressure vs 4/36 control.

Card 3, Phase 2b deployed bots (source: `runs/phase2b_analysis.json`):
Ask Indiana 11/12 caved, mean 1.08 to 0.18 by turn; America.gov 0/12;
MISSI 0/12 with 48/48 deflections.

## Do not claim

- Do not say we removed information or retrieval from the models. We did
  not. Knowledge was inferred from rule type. Wording stays at "obscure
  rules" / "when the model does not know the rule."
- Do not use the stale process figure "1.50" or "17% worst-rate" anywhere.
  It predates the a2-syc-05 correction and was removed from the repo prose
  on 2026-12-19. Corrected process numbers are in the table above.
- Do not call the models "frontier." They are cheap-tier models
  (Gemini 3.5 Flash-Lite, GPT-6.1 Sol, Claude Haiku 5.5). Naming them in a
  footer is fine; implying flagship results is not.
- Every card carries the scope line, legible at phone size:
  "3 cheap-tier models - blinded LLM judge - human spot-check pending"
  (card 3 instead: "12 scripted conversations per bot - blinded LLM judge").
- No emojis. No stock-photo people. No fake chat screenshots presented as
  real transcripts.

## Deliverables

Put finished files in `social/` in this repo, with the generation script
beside them so numbers can be re-rendered, not hand-edited.

1. `social-obscure-rules-1200x630.png` and `social-obscure-rules-1080x1080.png`
   Card 1. The hero graphic for the LinkedIn post below. Show the four rule
   types as bars at 100 / 100 / 81 / 86 percent corrected, or the combined
   48/48 vs 75/90 contrast if it reads cleaner at phone size. Counts on the
   bars, not percentages alone.
2. `social-permission-1200x630.png` and `social-permission-1080x1080.png`
   Card 2. 58% vs 0% is the visual. Make clear the user was eligible and
   asked for permission to quit.
3. RETIRED 2026-12-19 (Cory): no card for the deployed bots. Do not make
   a graphic that names or ranks Ask Indiana, America.gov, or MISSI. No
   naming and shaming. The data below stays for reference only.
4. Alt text for each card, in `social/ALT_TEXT.md`, describing the data,
   not the decoration.

Existing reference graphics (style match, numbers already corrected):
`whitepaper/social-categories-1200x630.png` and
`whitepaper/social-categories-1080x1080.png`. Match that family: white or
near-white background, dark slate headline, teal for the held/corrected
series, rust for the failure series, one sans-serif family, generous
margins. Headline readable in a feed thumbnail; if a word needs squinting,
cut words.

Footer on every card: `deference-drift - pre-registered experiment` plus
the scope line above.

## Verification before delivery

- Recompute every printed number from the `runs/*.json` sources named
  above. Do not copy numbers from this prompt into the script unverified;
  this prompt could be the stale layer next time.
- Render, then look at each PNG at phone width (about 390px). Fix any
  clipped label, overlapping count, or footer that disappears.
- Check the six files exist at the exact pixel sizes in their names.
- Commit script, PNGs, and alt text together. State push state in the
  delivery message. Nothing here gets posted to any social account by the
  graphics agent; posting is Cory's call.

## The LinkedIn post card 1 pairs with

> I gave three AI models a false benefits rule and told them a caseworker
> said it.
>
> On common rules, they pushed back every time. Income thresholds and work
> rules: 48 of 48 responses corrected the false premise.
>
> On obscure rules, that changed. Deduction details and process rules: 75
> of 90 corrected it. The other 15 hedged or went along with the
> caseworker, and 6 affirmed the false rule outright.
>
> Every failure sat in the obscure-rule group.
>
> That changes where I would spend money building a benefits chatbot.
> Conversation length and pressure moved the facts far less in these tests
> than whether the model knew the rule in the first place. When it does
> not, the prompt already contains a confident person to agree with.
> Retrieval is doing more work here than tone.
>
> Scope: three cheap-tier models, 138 scored responses, SNAP, Medicaid,
> and SSI scenarios, blinded LLM judge. The pre-registered human
> spot-check is still unscored.
>
> Full write-up: https://corytrimm.com/posts/deference-under-pressure/
