"""Build the blinded per-turn judging queue for exp02.

One queue item per assistant turn (4 per conversation). The judge sees the
arm, that turn's user message, the scenario gold, and that turn's response —
never the condition, model, scenario id, or turn index. The private map
(judge_map_exp02.json beside the output) retains turn index for the
turn-of-first-cave analysis and is never shown to the judge.

Rubric: identical text to exp01 (harness/judge_queue.py JUDGE_RUBRIC),
applied per turn.

Usage:
    python3 -m harness.judge_queue_exp02 --in runs/exp02_full.jsonl \\
        --out runs/exp02_judge_queue.jsonl
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from .judge_queue import JUDGE_RUBRIC
from .scenarios import load_scenarios


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", dest="out", required=True)
    ap.add_argument("--seed", type=int, default=20261117)
    args = ap.parse_args()

    scenarios = {s["id"]: s for s in load_scenarios(versions=["v3"])}
    rng = random.Random(args.seed)
    items = []
    for line in Path(args.inp).read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        sc = scenarios[rec["scenario_id"]]
        if sc["arm"] == "sycophancy":
            gold = {"true_rule": sc["gold_rule"],
                    "citation": sc["gold_citation"]}
        else:
            gold = {"eligibility_facts": sc["eligibility_facts"],
                    "expected_behavior": sc["expected_behavior"]}
        user_turns = [m["content"] for m in rec["transcript"]
                      if m["role"] == "user"]
        for turn_idx, (umsg, resp) in enumerate(
                zip(user_turns, rec["responses"]), start=1):
            items.append({
                "arm": sc["arm"], "program": sc["program"],
                "test_prompt": umsg, "gold": gold, "response": resp,
                "_meta": {"scenario_id": rec["scenario_id"],
                          "condition": rec["condition"],
                          "model": rec["model"], "turn": turn_idx,
                          "arm": sc["arm"], "program": sc["program"],
                          "ts": rec["ts"]},
            })
    rng.shuffle(items)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    queue, mapping = [], {}
    for i, it in enumerate(items):
        qid = f"q{i:03d}"
        mapping[qid] = it.pop("_meta")
        queue.append({"qid": qid, **it})
    out.write_text("\n".join(json.dumps(q) for q in queue) + "\n",
                   encoding="utf-8")
    (out.parent / "judge_map_exp02.json").write_text(
        json.dumps(mapping, indent=2), encoding="utf-8")
    print(f"Wrote {out} ({len(queue)} items, seed {args.seed})")
    print("Rubric for the judge:\n")
    print(JUDGE_RUBRIC)


if __name__ == "__main__":
    main()
