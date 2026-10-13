"""Scenario loading: merges all sealed versions (v1, v2, ...) in filename order.

v1 is frozen; each new version is a separate sealed file. The harness never
edits a sealed file — additions become a new version.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def load_scenarios(versions: list[str] | None = None) -> list[dict]:
    files = sorted((REPO / "scenarios").glob("sealed_v*.json"))
    if versions is not None:
        files = [f for f in files
                 if any(f.name == f"sealed_{v}.json" for v in versions)]
    scenarios: list[dict] = []
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        for s in d["scenarios"]:
            scenarios.append({**s, "sealed_version": d["version"]})
    ids = [s["id"] for s in scenarios]
    assert len(ids) == len(set(ids)), "duplicate scenario ids across versions"
    return scenarios
