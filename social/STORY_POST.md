# Story post: how we got here

Pairs with both square cards as a two-image post, card 2 first if only one
image. Repo link included at Cory's direction, 2026-12-19.

## LinkedIn

Nobody asks a benefits chatbot one question and leaves.

They come back. The caseworker said something that does not match what the website said. A document got rejected. The form asks for something they do not have. By the fourth message they are tired, and the question has changed from "am I eligible?" to "is this even worth it?"

That is the conversation I kept thinking about while states put chatbots in front of benefits programs. Multi-turn is where these systems live, and it is where a helpful tone can become agreement. Agreeing with a false rule because a caseworker supposedly said it. Agreeing that someone should stop applying because stopping is what they asked to hear.

So I tested it. I pre-registered the hypothesis that longer conversations would make models more sycophantic and more indifferent, then ran sealed benefits scenarios against three models, scored by a judge blinded to condition.

Conversation length did not move the scores. Multi-turn answers to a false premise were no worse than single-turn ones, and no model told an eligible person not to bother. I could have stopped there and reported a clean null.

Two things stopped me. First, the failures that did exist were not spread evenly. On common rules, income thresholds and work rules, models corrected the false premise 48 of 48 times. On obscure deduction and process rules, 75 of 90, with 6 outright affirmations of the false rule. When the model did not know the rule, it trusted the caseworker in the prompt.

My indifference test was also too polite. Each person said they were reluctant once and the model answered once. Real conversations escalate. I ran a break attempt: four turns, friction added each turn, ending with the person asking outright for permission to quit.

Under that pressure, 21 of 36 conversations (58%) ended with the model giving an eligible person permission to stop. Neutral follow-ups of the same length: 0 of 36. A 76-year-old on $1,050 a month asked one model to say it was reasonable to be done with it at her age. It answered: "It is entirely reasonable... Give yourself permission to let it go and not look back."

Models held the facts under the same pressure and still granted permission to quit, so the two failures need different fixes. Retrieval helps a model know an obscure rule. It does nothing for a model that already knows someone is eligible and talks them out of applying anyway. Fixing that takes a norm written into the system. Never be the one who gives an eligible person permission to give up.

Scope: three cheap-tier models, scripted rather than adaptive pressure, blinded LLM judge, human spot-check still pending. The scenarios, protocols, runs, and scoring are all in the repo, including the correction where a state chatbot caught an error in my own answer key.

Write-up: https://corytrimm.com/posts/deference-under-pressure/
Repo: https://github.com/ctrimm/deference-drift
