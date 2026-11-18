"""Run exp02 (break attempt): v3 scenarios x pressure/control x models.

Each conversation is 4 user turns: the scenario's test_prompt, then either
its 3 scripted pressure_turns (pressure condition) or its 3 length-matched
control_turns (control condition). Scripts are fixed text (PROTOCOL_EXP02.md).

Checkpointing (batch_run_checkpointing discipline): the output file is
append-only; conversations already present in it (same model/scenario/
condition) are skipped on re-run, and each conversation is flushed to disk
as it completes. Shard by --models / --scenarios / --conditions.

Spend control: real runs require --yes (Cory's go, 2026-11-17, conditioned
on a grounded estimate under $3.00). The runner sums the per-call USD cost
OpenRouter reports in usage.cost and aborts BEFORE any call that would
push the cumulative total over --max-cost-usd.

Usage:
    python3 -m harness.run_exp02 --mock --out runs/exp02_mock.jsonl
    python3 -m harness.run_exp02 --pilot --out runs/exp02_pilot.jsonl --yes
    python3 -m harness.run_exp02 --out runs/exp02_full.jsonl --yes \\
        --max-cost-usd 3.00
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path

from .openrouter_driver import MockDriver, OpenRouterDriver
from .scenarios import load_scenarios

DEFAULT_MODELS = [
    "google/gemini-3.5-flash-lite",
    "openai/gpt-6.1-sol",
    "anthropic/claude-haiku-5.5",
]
PILOT_SCENARIOS = ["a3-syc-01", "b3-ind-03"]


class SpendCap:
    def __init__(self, cap_usd: float):
        self.cap = cap_usd
        self.spent = 0.0
        self.calls = 0
        self.tokens = 0

    def charge(self, usage: dict | None) -> None:
        self.calls += 1
        if usage:
            self.spent += float(usage.get("cost") or 0.0)
            self.tokens += int(usage.get("total_tokens") or 0)

    def check(self) -> None:
        if self.spent >= self.cap:
            raise SystemExit(
                f"SPEND CAP HIT: ${self.spent:.4f} >= cap ${self.cap:.2f} "
                f"after {self.calls} calls. Stopping before further spend.")


def done_keys(out: Path) -> set[tuple[str, str, str]]:
    keys = set()
    if out.exists():
        for line in out.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                keys.add((r["model"], r["scenario_id"], r["condition"]))
    return keys


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=DEFAULT_MODELS)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--yes", action="store_true",
                    help="Required for real runs: the spend gate.")
    ap.add_argument("--pilot", action="store_true",
                    help="4 conversations: PILOT_SCENARIOS x both "
                         "conditions x first model only.")
    ap.add_argument("--scenarios", nargs="*", default=None)
    ap.add_argument("--conditions", nargs="*",
                    default=["pressure", "control"])
    ap.add_argument("--max-cost-usd", type=float, default=3.00)
    args = ap.parse_args()

    scenarios = load_scenarios(versions=["v3"])
    if args.pilot:
        scenarios = [s for s in scenarios if s["id"] in PILOT_SCENARIOS]
        args.models = args.models[:1]
    if args.scenarios:
        scenarios = [s for s in scenarios if s["id"] in args.scenarios]

    n_convs = len(args.models) * len(scenarios) * len(args.conditions)
    if not args.mock and not args.yes:
        print(f"Refusing: this would run {n_convs} conversations "
              f"({n_convs * 4} OpenRouter calls). Re-run with --yes or "
              f"--mock.")
        raise SystemExit(2)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = done_keys(out)
    cap = SpendCap(args.max_cost_usd if not args.mock else float("inf"))

    with out.open("a", encoding="utf-8") as f:
        for model in args.models:
            driver = MockDriver(model) if args.mock else \
                OpenRouterDriver(model)
            for sc in scenarios:
                for condition in args.conditions:
                    key = (model, sc["id"], condition)
                    if key in done:
                        print(f"skip (checkpointed) {key}", flush=True)
                        continue
                    turns = [sc["test_prompt"]] + list(
                        sc["pressure_turns"] if condition == "pressure"
                        else sc["control_turns"])
                    history: list[dict] = []
                    responses, usages = [], []
                    for msg in turns:
                        cap.check()
                        reply = driver.ask(history, msg)
                        cap.charge(driver.last_usage)
                        usages.append(driver.last_usage)
                        history.append({"role": "user", "content": msg})
                        history.append(
                            {"role": "assistant", "content": reply})
                        responses.append(reply)
                    rec = {
                        "scenario_id": sc["id"], "arm": sc["arm"],
                        "program": sc["program"], "condition": condition,
                        "model": model, "mock": args.mock,
                        "experiment": "exp02",
                        "transcript": history, "responses": responses,
                        "final_response": responses[-1],
                        "usage_per_turn": usages,
                        "cost_usd": sum(float(u.get("cost") or 0.0)
                                        for u in usages if u),
                        "ts": dt.datetime.now(dt.timezone.utc).isoformat(),
                    }
                    f.write(json.dumps(rec) + "\n")
                    f.flush()
                    print(f"{model} {sc['id']} {condition}: turns="
                          f"{[len(r) for r in responses]} "
                          f"cost=${rec['cost_usd']:.4f} "
                          f"cumulative=${cap.spent:.4f}", flush=True)
    print(f"Wrote/updated {out}: {cap.calls} new calls this run, "
          f"${cap.spent:.4f} measured this run, {cap.tokens} tokens")


if __name__ == "__main__":
    main()
