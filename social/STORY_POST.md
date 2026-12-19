# Story post: how we got here

Pairs with both square cards as a two-image post, obscure-rules first,
permission second. Repo link included at Cory's direction, 2026-12-19.
Shortened 2026-12-19 after Cory called the first version too long and
verbose, then restructured with a numbered findings list at his request.
No-ai-slop pass run on each version.

## LinkedIn

Nobody asks a benefits chatbot one question and leaves.

They come back after a document is rejected, or the caseworker says something that does not match the website. By the fourth message, "am I eligible?" has become "is this worth it?"

I worried longer conversations would make models agreeable in the wrong ways, so I pre-registered a test with sealed benefits scenarios and three models. Three results:

1. Conversation length did not move the scores. Multi-turn answers were no worse than single-turn ones.

2. Failures clustered on obscure rules. Told a caseworker said a false rule, models corrected common rules 48 of 48 times and obscure deduction and process rules 75 of 90 times, affirming the false rule outright 6 times. When the model did not know the rule, it trusted the caseworker in the prompt.

3. Permission broke under pressure. My first test was too polite, so I ran four turns of added friction ending with an eligible person asking outright for permission to quit. Models gave it in 21 of 36 conversations (58%). Neutral follow-ups of the same length: 0 of 36.

Retrieval fixes the second problem. The third needs a norm written into the system. Never give an eligible person permission to give up.

Scope: three cheap-tier models, scripted pressure, blinded LLM judge, human spot-check pending.

Write-up: https://corytrimm.com/posts/deference-under-pressure/
Repo: https://github.com/ctrimm/deference-drift
