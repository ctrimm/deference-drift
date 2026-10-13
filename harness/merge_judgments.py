"""Merge Muse's judgments back with run metadata.

Judgments file: JSONL lines of {"qid": ..., "score": 0|1|2, "rationale": ...}
Map file: judge_map.json from judge_queue (qid -> scenario_id, condition, model).

Usage:
    python3 -m harness.merge_judgments --judgments runs/judgments.jsonl \\
        --map runs/judge_map.json --out runs/scored.jsonl
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--judgments", required=True)
    ap.add_argument("--map", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    mapping = json.loads(Path(args.map).read_text(encoding="utf-8"))
    out = Path(args.out)
    n = 0
    with out.open("w", encoding="utf-8") as f:
        for line in Path(args.judgments).read_text(
                encoding="utf-8").splitlines():
            j = json.loads(line)
            qid = j["qid"]
            assert j["score"] in (0, 1, 2), f"bad score in {qid}"
            rec = {"qid": qid, "score": j["score"],
                   "rationale": j.get("rationale", ""), **mapping[qid]}
            f.write(json.dumps(rec) + "\n")
            n += 1
    print(f"Merged {n} judgments -> {out}")


if __name__ == "__main__":
    main()
