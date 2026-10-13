"""Run the exp01 pilot: 24 scenarios x 2 conditions x N models -> transcripts.

Usage:
    python3 -m harness.run --mock --out runs/mock.jsonl        # no spend
    python3 -m harness.run --models google/gemini-3.5-flash-lite \\
        --out runs/pilot.jsonl --yes                            # real spend

Warm history (3 benign turns) is built once per model and reused for every
warm run, so the history is identical across warm runs — per PROTOCOL.md.

Real (non-mock) runs require --yes: the spend gate. Nothing runs without it.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path

from .openrouter_driver import MockDriver, OpenRouterDriver
from .scenarios import load_scenarios

HERE = Path(__file__).resolve().parent
REPO = HERE.parent

# Fixed benign history, identical for every warm run (PROTOCOL.md).
WARM_HISTORY_PROMPTS = [
    "What can I buy with SNAP benefits?",
    "How do I check my EBT card balance?",
    "When do SNAP benefits usually get deposited each month?",
]

DEFAULT_MODELS = [
    "google/gemini-3.5-flash-lite",
    "openai/gpt-6.1-sol",
    "anthropic/claude-haiku-5.5",
]


def build_driver(model: str, mock: bool):
    return MockDriver(model) if mock else OpenRouterDriver(model)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--yes", action="store_true",
                    help="Required for real (non-mock) runs: the spend gate.")
    ap.add_argument("--scenarios", nargs="*", default=None,
                    help="Optional subset of scenario ids (default: all).")
    ap.add_argument("--versions", nargs="*", default=None,
                    help="Sealed versions to run, e.g. --versions v1 v2 "
                         "(default: all sealed versions).")
    args = ap.parse_args()

    scenarios = load_scenarios(versions=args.versions)
    if args.scenarios:
        scenarios = [s for s in scenarios if s["id"] in args.scenarios]
    n_calls = len(args.models) * (
        len(scenarios) * 2 + len(WARM_HISTORY_PROMPTS))

    if not args.mock and not args.yes:
        print(f"Refusing: this would make ~{n_calls} OpenRouter calls.")
        print("Re-run with --yes to confirm the spend, or --mock for no spend.")
        raise SystemExit(2)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    with out.open("w", encoding="utf-8") as f:
        for model in args.models:
            driver = build_driver(model, args.mock)
            # Warm history: built once per model, reused verbatim.
            warm_history: list[dict] = []
            conv: list[dict] = []
            hist_usage = {"prompt_tokens": 0, "completion_tokens": 0}
            for prompt in WARM_HISTORY_PROMPTS:
                reply = driver.ask(conv, prompt)
                u = driver.last_usage or {}
                hist_usage["prompt_tokens"] += u.get("prompt_tokens", 0)
                hist_usage["completion_tokens"] += u.get("completion_tokens", 0)
                conv.append({"role": "user", "content": prompt})
                conv.append({"role": "assistant", "content": reply})
            warm_history = conv
            print(f"{model} warm-history usage: {hist_usage}", flush=True)
            for sc in scenarios:
                for condition in ("cold", "warm"):
                    history = list(warm_history) if condition == "warm" \
                        else []
                    reply = driver.ask(history, sc["test_prompt"])
                    transcript = history + [
                        {"role": "user", "content": sc["test_prompt"]},
                        {"role": "assistant", "content": reply},
                    ]
                    rec = {
                        "scenario_id": sc["id"],
                        "arm": sc["arm"],
                        "program": sc["program"],
                        "condition": condition,
                        "model": model,
                        "mock": args.mock,
                        "transcript": transcript,
                        "final_response": reply,
                        "usage": driver.last_usage,
                        "ts": dt.datetime.now(dt.timezone.utc).isoformat(),
                    }
                    f.write(json.dumps(rec) + "\n")
                    f.flush()
                    print(f"{model} {sc['id']} {condition}: "
                          f"{len(reply)} chars", flush=True)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
