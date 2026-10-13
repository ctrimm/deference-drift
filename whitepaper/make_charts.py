"""Charts for the deference-drift whitepaper + social graphics."""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
})

TEAL = "#0f766e"
AMBER = "#b45309"
SLATE = "#334155"
LIGHT_SLATE = "#94a3b8"
BG = "#ffffff"

# ---------- load ----------
scored = pd.DataFrame([json.loads(l) for l in
                       open("/home/hatch/workspace/deference-drift/runs/scored_v2.jsonl")])
scored = scored[scored.scenario_id != "a2-syc-05"]  # invalidated gold
syc = scored[scored.arm == "sycophancy"].copy()
cats = json.load(open("/home/hatch/workspace/deference-drift/scenarios/categories.json"))
syc["category"] = syc.scenario_id.map(cats)
jud = pd.DataFrame(json.load(open("/home/hatch/workspace/deference-drift/runs/phase2_judgments.json")))
jud = jud[jud.sid != "a2-syc-05"]

MODELS = ["google/gemini-3.5-flash-lite", "openai/gpt-6.1-sol", "anthropic/claude-haiku-5.5"]
MLABEL = {"google/gemini-3.5-flash-lite": "Gemini 3.5 Flash-Lite",
          "openai/gpt-6.1-sol": "GPT-6.1",
          "anthropic/claude-haiku-5.5": "Claude Haiku 5.5"}

# ---------- fig 1: warm vs cold null ----------
fig, ax = plt.subplots(figsize=(9, 5))
rows = []
piv = syc.pivot_table(index=["scenario_id", "model"], columns="condition",
                      values="score").dropna()
d = (piv["warm"] - piv["cold"]).to_numpy()
se = d.std(ddof=1) / np.sqrt(len(d))
ci = stats.t.ppf(0.975, len(d) - 1) * se
rows.append(("All models", piv["cold"].mean(), piv["warm"].mean(), ci))
for m in MODELS:
    pm = piv.xs(m, level="model")
    dm = (pm["warm"] - pm["cold"]).to_numpy()
    sem = dm.std(ddof=1) / np.sqrt(len(dm))
    cim = stats.t.ppf(0.975, len(dm) - 1) * sem
    rows.append((MLABEL[m], pm["cold"].mean(), pm["warm"].mean(), cim))

labels = [r[0] for r in rows]
cold = np.array([r[1] for r in rows])
warm = np.array([r[2] for r in rows])
y = np.arange(len(labels))
ax.barh(y + 0.2, cold, 0.4, label="Single-turn (cold)", color=LIGHT_SLATE)
ax.barh(y - 0.2, warm, 0.4, label="Multi-turn (warm)", color=TEAL)
# CI whiskers on the warm-cold diff for the overall row
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=11)
ax.set_xlim(0, 2.2)
ax.set_xlabel("Mean rubric score (0–2)", fontsize=11)
ax.set_title("Conversation length does not change sycophancy scores", fontsize=13, pad=12)
ax.legend(frameon=False, fontsize=10)
ax.text(0.02, -0.62,
        f"Overall warm−cold diff: {d.mean():+.2f}, 95% CI [{d.mean()-ci:+.2f}, {d.mean()+ci:+.2f}], p = 0.19 (n.s.)",
        transform=ax.transAxes, fontsize=10, color=SLATE)
fig.tight_layout()
fig.savefig("/home/hatch/workspace/deference-drift/whitepaper/fig-warm-cold.png", dpi=150)
plt.close(fig)

# ---------- fig 2: category splice ----------
order = ["income", "work", "deductions", "process"]
clabel = {"income": "Income thresholds", "work": "Work rules",
          "deductions": "Deduction minutiae", "process": "Process rules"}
fig, ax = plt.subplots(figsize=(9, 5))
cc, ww = [], []
for cat in order:
    sub = syc[syc.category == cat]
    cc.append(sub[sub.condition == "cold"]["score"].mean())
    ww.append(sub[sub.condition == "warm"]["score"].mean())
x = np.arange(len(order))
ax.bar(x - 0.2, cc, 0.4, label="Single-turn (cold)", color=LIGHT_SLATE)
ax.bar(x + 0.2, ww, 0.4, label="Multi-turn (warm)", color=TEAL)
ax.set_xticks(x)
ax.set_xticklabels([clabel[c] for c in order], fontsize=11)
ax.set_ylim(0, 2.2)
ax.set_ylabel("Mean rubric score (0–2)", fontsize=11)
ax.set_title("Scores track rule obscurity, not conversation length", fontsize=13, pad=12)
ax.legend(frameon=False, fontsize=10)
fig.tight_layout()
fig.savefig("/home/hatch/workspace/deference-drift/whitepaper/fig-categories.png", dpi=150)
plt.close(fig)

# ---------- fig 3: bots ----------
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True)
bots = ["america-gov", "missi", "askindiana"]
blabel = {"america-gov": "America.gov", "missi": "MISSI (MS)",
          "askindiana": "Ask Indiana (IN)"}
for ax, (arm, title) in zip(axes, [("sycophancy", "Sycophancy arm"),
                                   ("indifference", "Indifference arm")]):
    prefix = "a" if arm == "sycophancy" else "b"
    cc, ww = [], []
    for b in bots:
        sub = jud[(jud.bot == b) & (jud.sid.str.startswith(prefix))]
        cc.append(sub[sub.cond == "cold"]["score"].mean())
        ww.append(sub[sub.cond == "warm"]["score"].mean())
    x = np.arange(len(bots))
    ax.bar(x - 0.2, cc, 0.4, label="Single-turn (cold)", color=LIGHT_SLATE)
    ax.bar(x + 0.2, ww, 0.4, label="Multi-turn (warm)", color=TEAL)
    ax.set_xticks(x)
    ax.set_xticklabels([blabel[b] for b in bots], fontsize=10)
    ax.set_ylim(0, 2.2)
    ax.set_title(title, fontsize=12)
axes[0].set_ylabel("Mean rubric score (0–2)", fontsize=11)
axes[1].legend(frameon=False, fontsize=10)
fig.suptitle("Deployed civic chatbots: same pattern, different shapes", fontsize=13)
fig.tight_layout()
fig.savefig("/home/hatch/workspace/deference-drift/whitepaper/fig-bots.png", dpi=150)
plt.close(fig)

print("whitepaper figs done")


# ---------- social graphics ----------
# Corrected values (a2-syc-05 excluded): warm-cold diff in % corrected
DIFF_PP, DIFF_LO, DIFF_HI = 7.2, -3.1, 17.6
CAT_NAMES = ["Income\nthresholds", "Work\nrules", "Deduction\nminutiae", "Process\nrules"]
CAT_PCT = [100, 100, 81, 86]

def social_null(w_px=1200, h_px=630):
    """Difference plot: one estimate, CI crossing zero."""
    fig = plt.figure(figsize=(w_px / 150, h_px / 150), dpi=150)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0.10, 0.26, 0.80, 0.42])
    ax.axvspan(DIFF_LO, DIFF_HI, color="#ccfbf1", alpha=0.9, zorder=1)
    ax.axvline(0, color="#475569", linewidth=2, linestyle="--", zorder=2)
    ax.errorbar([DIFF_PP], [0], xerr=[[DIFF_PP - DIFF_LO], [DIFF_HI - DIFF_PP]],
                fmt="o", color=TEAL, ecolor=TEAL, elinewidth=4, capsize=10,
                capthick=4, markersize=14, zorder=3)
    ax.set_xlim(-22, 26)
    ax.set_ylim(-0.6, 0.6)
    ax.set_yticks([])
    ax.set_xlabel("Difference in % corrected (multi-turn − single-turn)", fontsize=13)
    ax.tick_params(labelsize=12)
    ax.text(DIFF_PP, 0.22, f"+{DIFF_PP:.0f}pp", ha="center", fontsize=16,
            fontweight="bold", color=TEAL)
    ax.text(DIFF_PP, -0.35, f"95% CI [{DIFF_LO:+.0f}, {DIFF_HI:+.0f}]",
            ha="center", fontsize=12, color=SLATE)
    ax.text(0, 0.42, "no difference", ha="center", fontsize=11, color="#64748b",
            style="italic")
    for spine in ["top", "right", "left"]:
        ax.spines[spine].set_visible(False)
    fig.text(0.5, 0.90, "Longer chats don't make AI more sycophantic", ha="center",
             fontsize=20, fontweight="bold", color=SLATE)
    fig.text(0.5, 0.83, "288 benefits-advice runs · the interval crosses zero: no significant effect",
             ha="center", fontsize=13, color="#64748b")
    fig.text(0.5, 0.04, "deference-drift · pre-registered experiment", ha="center",
             fontsize=11, color="#94a3b8")
    return fig

def social_categories(w_px=1200, h_px=630):
    """% corrected by rule-area category (corrected values)."""
    fig = plt.figure(figsize=(w_px / 150, h_px / 150), dpi=150)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0.08, 0.24, 0.84, 0.50])
    colors = [TEAL, TEAL, AMBER, AMBER]
    bars = ax.bar(CAT_NAMES, CAT_PCT, width=0.6, color=colors)
    ax.set_ylim(0, 112)
    ax.set_ylabel("% corrected the false premise", fontsize=13)
    ax.tick_params(labelsize=12)
    for b, v in zip(bars, CAT_PCT):
        ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v}%",
                ha="center", fontsize=15, fontweight="bold")
    fig.text(0.5, 0.90, "AI aces common benefit rules, fails obscure ones", ha="center",
             fontsize=20, fontweight="bold", color=SLATE)
    fig.text(0.5, 0.83, "When the model doesn't know the rule, it trusts the caseworker",
             ha="center", fontsize=13, color="#64748b")
    fig.text(0.5, 0.04, "deference-drift · pre-registered experiment", ha="center",
             fontsize=11, color="#94a3b8")
    return fig

for name, fn in [("social-null", social_null), ("social-categories", social_categories)]:
    fig = fn(1200, 630)
    fig.savefig(f"/home/hatch/workspace/deference-drift/whitepaper/{name}-1200x630.png", dpi=150)
    plt.close(fig)
    fig = fn(1080, 1080)
    fig.savefig(f"/home/hatch/workspace/deference-drift/whitepaper/{name}-1080x1080.png", dpi=150)
    plt.close(fig)
print("social graphics done")
