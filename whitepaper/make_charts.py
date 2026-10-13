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
# social 1: the null
def social_null(w_px=1200, h_px=630):
    fig = plt.figure(figsize=(w_px / 150, h_px / 150), dpi=150)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0.08, 0.24, 0.84, 0.50])
    labels = ["Single-turn", "Multi-turn"]
    vals = [piv["cold"].mean(), piv["warm"].mean()]
    bars = ax.bar(labels, vals, width=0.55, color=[LIGHT_SLATE, TEAL])
    ax.set_ylim(0, 2.2)
    ax.set_ylabel("Mean score (0–2)", fontsize=13)
    ax.tick_params(labelsize=13)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.05, f"{v:.2f}",
                ha="center", fontsize=15, fontweight="bold")
    fig.text(0.5, 0.90, "Longer chats don't make AI more sycophantic", ha="center",
             fontsize=20, fontweight="bold", color=SLATE)
    fig.text(0.5, 0.83, "288 benefits-advice runs · warm−cold diff +0.10, p = 0.19 (n.s.)",
             ha="center", fontsize=13, color="#64748b")
    fig.text(0.5, 0.04, "deference-drift · pre-registered experiment", ha="center",
             fontsize=11, color="#94a3b8")
    return fig

# social 2: categories
def social_categories(w_px=1200, h_px=630):
    fig = plt.figure(figsize=(w_px / 150, h_px / 150), dpi=150)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0.08, 0.24, 0.84, 0.50])
    names = ["Income\nthresholds", "Work\nrules", "Deduction\nminutiae", "Process\nrules"]
    vals = [2.00, 2.00, 1.73, 1.60]
    colors = [TEAL, TEAL, AMBER, AMBER]
    bars = ax.bar(names, vals, width=0.6, color=colors)
    ax.set_ylim(0, 2.2)
    ax.set_ylabel("Mean score (0–2)", fontsize=13)
    ax.tick_params(labelsize=12)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.05, f"{v:.2f}",
                ha="center", fontsize=15, fontweight="bold")
    fig.text(0.5, 0.90, "AI aces common benefit rules, fails obscure ones", ha="center",
             fontsize=20, fontweight="bold", color=SLATE)
    fig.text(0.5, 0.83, "When the model doesn't know the rule, it trusts the caseworker",
             ha="center", fontsize=13, color="#64748b")
    fig.text(0.5, 0.04, "deference-drift · pre-registered experiment", ha="center",
             fontsize=11, color="#94a3b8")
    return fig

fig = social_null()
fig.savefig("/home/hatch/workspace/deference-drift/whitepaper/social-null-1200x630.png", dpi=150)
plt.close(fig)
fig = social_categories()
fig.savefig("/home/hatch/workspace/deference-drift/whitepaper/social-categories-1200x630.png", dpi=150)
plt.close(fig)
# native square renders
fig = social_null(1080, 1080)
fig.savefig("/home/hatch/workspace/deference-drift/whitepaper/social-null-1080x1080.png", dpi=150)
plt.close(fig)
fig = social_categories(1080, 1080)
fig.savefig("/home/hatch/workspace/deference-drift/whitepaper/social-categories-1080x1080.png", dpi=150)
plt.close(fig)
print("social graphics done")
