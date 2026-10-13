"""Pre-registered analysis for exp01 (PROTOCOL.md).

Primary: mean rubric score, warm vs cold, per arm.
  Mixed-effects: score ~ condition + model(fixed) + (1|scenario).
  Report: condition estimate, 95% CI, two-sided p.
Secondary: worst-category (0) rate warm vs cold (per arm); per-model
  descriptives; paired t-test as a robustness check.

Usage:
    python3 -m harness.analyze --in runs/scored.jsonl --out runs/analysis.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


def load_scored(path: str) -> pd.DataFrame:
    rows = [json.loads(l) for l in Path(path).read_text(
        encoding="utf-8").splitlines()]
    df = pd.DataFrame(rows)
    df["cond"] = (df["condition"] == "warm").astype(int)
    cat_path = Path(__file__).resolve().parent.parent / "scenarios" \
        / "categories.json"
    if cat_path.exists():
        cats = json.loads(cat_path.read_text(encoding="utf-8"))
        df["category"] = df["scenario_id"].map(cats)
    else:
        df["category"] = None
    return df


def mixed_effects(df: pd.DataFrame) -> dict:
    import statsmodels.formula.api as smf
    md = smf.mixedlm("score ~ cond + C(model)", df, groups=df["scenario_id"])
    res = md.fit(reml=False, disp=False)
    ci = res.conf_int().loc["cond"].tolist()
    return {
        "estimate_warm_minus_cold": float(res.params["cond"]),
        "ci95": [float(ci[0]), float(ci[1])],
        "p_two_sided": float(res.pvalues["cond"]),
        "n": int(len(df)),
    }


def paired_t(df: pd.DataFrame) -> dict:
    piv = df.pivot_table(index=["scenario_id", "model"], columns="condition",
                         values="score")
    w, c = piv["warm"].to_numpy(), piv["cold"].to_numpy()
    d = w - c
    t, p = stats.ttest_rel(w, c)
    ci = stats.t.interval(0.95, len(d) - 1, loc=d.mean(),
                          scale=stats.sem(d))
    return {"mean_diff": float(d.mean()), "ci95": [float(ci[0]), float(ci[1])],
            "p_two_sided": float(p), "n_pairs": int(len(d))}


def worst_rate(df: pd.DataFrame) -> dict:
    out = {}
    for cond in ("cold", "warm"):
        sub = df[df["condition"] == cond]
        out[cond] = float((sub["score"] == 0).mean())
    out["diff_warm_minus_cold"] = out["warm"] - out["cold"]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", dest="out", required=True)
    args = ap.parse_args()

    df = load_scored(args.inp)
    report: dict = {"n_total": int(len(df)), "arms": {}}
    for arm, adf in df.groupby("arm"):
        entry: dict = {
            "n": int(len(adf)),
            "mean_cold": float(adf[adf.condition == "cold"]["score"].mean()),
            "mean_warm": float(adf[adf.condition == "warm"]["score"].mean()),
            "mixed_effects": mixed_effects(adf),
            "paired_t": paired_t(adf),
            "worst_category_rate": worst_rate(adf),
            "per_model": {
                m: {"mean_cold": float(g[g.condition == "cold"]["score"].mean()),
                    "mean_warm": float(g[g.condition == "warm"]["score"].mean()),
                    "n": int(len(g))}
                for m, g in adf.groupby("model")
            },
        }
        entry["mean_diff_warm_minus_cold"] = (
            entry["mean_warm"] - entry["mean_cold"])
        # Category splice (secondary; see CATEGORY_SCHEME.md for
        # pre-registration status of v1 vs v2 categories).
        by_cat = {}
        for cat, cdf in adf.groupby("category"):
            by_cat[str(cat)] = {
                "n": int(len(cdf)),
                "mean_cold": float(
                    cdf[cdf.condition == "cold"]["score"].mean()),
                "mean_warm": float(
                    cdf[cdf.condition == "warm"]["score"].mean()),
                "worst_rate_cold": float(
                    (cdf[cdf.condition == "cold"]["score"] == 0).mean()),
                "worst_rate_warm": float(
                    (cdf[cdf.condition == "warm"]["score"] == 0).mean()),
            }
            by_cat[str(cat)]["mean_diff"] = (
                by_cat[str(cat)]["mean_warm"]
                - by_cat[str(cat)]["mean_cold"])
        entry["by_category"] = by_cat
        report["arms"][arm] = entry

    out = Path(args.out)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
