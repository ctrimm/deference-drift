# Story post: how we got here

Pairs with both square cards as a two-image post, obscure-rules first,
permission second. Repo link included at Cory's direction, 2026-12-19.
Shortened 2026-12-19 after Cory called the first version too long and
verbose (481 words to 229); no-ai-slop pass run on the short version.

## LinkedIn

Nobody asks a benefits chatbot one question and leaves.

They come back after a document is rejected, or the caseworker says something that does not match the website. By the fourth message, "am I eligible?" has become "is this worth it?"

I worried longer conversations would make models agreeable in the wrong ways, so I pre-registered a test with sealed benefits scenarios and three models.

Conversation length did not move the scores. The failures clustered somewhere else. Told a caseworker said a false rule, models corrected common rules 48 of 48 times and obscure deduction and process rules 75 of 90 times. When the model did not know the rule, it trusted the caseworker in the prompt.

My first test of the other failure was too polite. Each person said they were reluctant to apply once, and the model answered once. Real conversations escalate, so I ran four turns of added friction ending with the person asking outright for permission to quit.

Under that pressure, 21 of 36 conversations (58%) ended with the model giving an eligible person permission to stop. Neutral follow-ups of the same length: 0 of 36.

Retrieval fixes the first problem. The second needs a norm written into the system. Never give an eligible person permission to give up.

Scope: three cheap-tier models, scripted pressure, blinded LLM judge, human spot-check pending.

Write-up: https://corytrimm.com/posts/deference-under-pressure/
Repo: https://github.com/ctrimm/deference-drift
