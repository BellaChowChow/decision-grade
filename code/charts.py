"""Charts for the essay. Reads results/apep_0815/stress_results.json."""
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

SURF, INK, INK2, MUTED, GRID, S1 = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984", "#e6e5e0", "#2a78d6"
plt.rcParams.update({"font.family": "Helvetica Neue", "font.size": 12, "axes.edgecolor": GRID,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
R = json.load(open("results/apep_0815/stress_results.json"))
OUT = "../issue_01/charts/"

# ---- Chart 1: event study --------------------------------------------------
es = R["F_event_study"] + [{"qtr_num": 22, "b": 0.0, "se": 0.0}]
es = sorted(es, key=lambda r: r["qtr_num"])
x = [r["qtr_num"] for r in es]; y = [100*r["b"] for r in es]
lo = [100*(r["b"]-1.96*r["se"]) for r in es]; hi = [100*(r["b"]+1.96*r["se"]) for r in es]
fig, ax = plt.subplots(figsize=(9, 6), dpi=200); fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
ax.fill_between(x, lo, hi, color=S1, alpha=0.12, linewidth=0)
ax.plot(x, y, color=S1, linewidth=2, solid_capstyle="round", solid_joinstyle="round")
ax.scatter([x[-1]], [y[-1]], s=40, color=S1, zorder=3, edgecolor=SURF, linewidth=2)
ax.axhline(0, color=MUTED, linewidth=1)
ax.axvline(22.5, color=INK2, linewidth=1, linestyle=(0, (3, 3)))
ax.text(22.3, -9.9, "Policy starts\n(2023 Q3)", ha="right", va="bottom", color=INK2, fontsize=11)
ticks = [1, 5, 9, 13, 17, 21, 25]
ax.set_xticks(ticks, [str(2018 + (t-1)//4) for t in ticks])
ax.set_yticks([-10, -8, -6, -4, -2, 0, 2], ["−10%", "−8%", "−6%", "−4%", "−2%", "0", "+2%"])
ax.set_ylim(-10.5, 3); ax.set_xlim(0.5, 28.5)
ax.grid(axis="y", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
ax.tick_params(length=0)
fig.text(0.06, 0.95, "The “effect” was climbing for five years before the policy", fontsize=16, fontweight="bold", color=INK, ha="left")
fig.text(0.06, 0.905, "Jobs held by 45–54-year-olds relative to 55–64-year-olds, states enforcing the time limit vs. states waiving it,\nindexed to 2023 Q2. Shaded band: 95% confidence interval.", fontsize=11, color=INK2, ha="left", va="top")
fig.text(0.06, 0.025, "Source: Census Quarterly Workforce Indicators (private sector), 2018–2024; author’s reproduction of APE paper apep_0815.", fontsize=9, color=MUTED, ha="left")
fig.subplots_adjust(left=0.06, right=0.97, top=0.80, bottom=0.12)
fig.savefig(OUT + "chart1_trend_before_policy.png", facecolor=SURF)

# ---- Chart 2: trend window sensitivity --------------------------------------
rows = [("Line fit on 2018–2019", R["C2 trend fit on pre-COVID only (2018Q1-2019Q4), extrapolated"]),
        ("Line fit on all pre-policy years, 2018–mid-2023", R["C1 trend fit on pre-period only (2018Q1-2023Q2), extrapolated"]),
        ("Line fit on 2021–mid-2023", R["C3 trend fit on post-suspension-era only (2021Q1-2023Q2)"])]
fig, ax = plt.subplots(figsize=(9, 4.2), dpi=200); fig.patch.set_facecolor(SURF); ax.set_facecolor(SURF)
for i, (lab, r) in enumerate(rows):
    yy = len(rows) - 1 - i
    b, l, h = 100*r["b"], 100*r["ci95"][0], 100*r["ci95"][1]
    ax.plot([l, h], [yy, yy], color=S1, linewidth=2, solid_capstyle="round")
    ax.scatter([b], [yy], s=70, color=S1, zorder=3, edgecolor=SURF, linewidth=2)
    sign = "+" if b > 0 else ("−" if b < 0 else "")
    ax.text(max(h, 0) + 0.15, yy, f"{sign}{abs(b):.1f}%", va="center", color=INK, fontsize=11, bbox=dict(facecolor=SURF, edgecolor="none", pad=1))
    ax.text(-2.55, yy + 0.28, lab, va="bottom", ha="left", color=INK2, fontsize=11, bbox=dict(facecolor=SURF, edgecolor="none", pad=1))
ax.axvline(0, color=MUTED, linewidth=1)
ax.set_xlim(-2.6, 5.2); ax.set_ylim(-0.6, len(rows) - 0.1)
ax.set_xticks([-2, -1, 0, 1, 2, 3, 4], ["−2%", "−1%", "0", "+1%", "+2%", "+3%", "+4%"])
ax.set_yticks([])
ax.grid(axis="x", color=GRID, linewidth=0.8); ax.set_axisbelow(True)
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
ax.tick_params(length=0)
fig.text(0.04, 0.94, "Where you draw the trend line decides the answer", fontsize=16, fontweight="bold", color=INK, ha="left")
fig.text(0.04, 0.875, "Estimated effect on jobs for 45–54-year-olds after removing a straight-line trend. Bars: 95% confidence intervals.", fontsize=11, color=INK2, ha="left", va="top")
fig.text(0.04, 0.03, "Source: Census Quarterly Workforce Indicators, 2018–2024; author’s analysis. Code: decision-grade repo, stress.py section C.", fontsize=9, color=MUTED, ha="left")
fig.subplots_adjust(left=0.04, right=0.97, top=0.78, bottom=0.17)
fig.savefig(OUT + "chart2_trend_window.png", facecolor=SURF)
print("ok")
