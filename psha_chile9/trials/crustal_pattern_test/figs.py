"""Trial, not used (brief IS_03): information gain per event of the crustal window patterns against nearest neighbour, per
test window, with the 95 % intervals; full targets filled, nearest-neighbour declustered targets open.

Usage: python trials/inslab_pattern_test/figs.py   (after test.py)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.common import plots as P  # noqa: E402

t = pd.read_csv(H / "table.csv")
c = pd.read_csv(H / "aysen.csv").query("case == 'all' and window == 'five-year pooled'")
c["window"] = "Puerto Aysén ≤ 150 km"
t = pd.concat([t, c], ignore_index=True)
WIN = ["after 2000", "after 2005", "after 2010", "after 2015", "2000–2004", "2005–2009", "2010–2014", "2015–2019", "2020–end",
       "five-year pooled", "Puerto Aysén ≤ 150 km"]
X = np.r_[np.arange(4), np.arange(5) + 4.8, 10.6, 11.8]
PAT = {"gk": ("Gardner–Knopoff", P.SERIES[1]), "gk_gruenthal": ("Grünthal", P.SERIES[3]), "gk_uhrhammer": ("Uhrhammer", P.SERIES[2])}
CLS = {"forearc": "Forearc", "arc": "Arc", "backarc": "Backarc", "patagonia": "Patagonia", "together": "All classes"}

P.apply(9)
fig, axs = plt.subplots(2, 5, figsize=(22, 7.6), sharex=True, sharey=True, layout="constrained")
for i, mm in enumerate([5.0, 4.5]):
    for j, (cl, name) in enumerate(CLS.items()):
        ax = axs[i, j]
        P.darkgrid(ax)
        ax.axhline(0, color="k", lw=0.9, label="Nearest neighbour")
        for k, (m, (lab, col)) in enumerate(PAT.items()):
            for tg, mk, dx in (("full", "o", -0.12), ("nn", "o", 0.12)):
                q = t[(t.cls == cl) & (t.mmin == mm) & (t.target == tg) & (t.pattern == m)].set_index("window").reindex(WIN)
                x = X + (k - 1) * 0.07 + dx
                ax.errorbar(x, q.gain_vs_nn, yerr=[q.gain_vs_nn - q.gain_lo, q.gain_hi - q.gain_vs_nn], fmt=mk, ms=4.5, color=col,
                            mfc=col if tg == "full" else "white", lw=0.9, capsize=0,
                            label=(lab if tg == "full" else f"{lab}, NN-declustered targets") if i == j == 0 else None)
        u = t[(t.cls == cl) & (t.mmin == mm) & (t.target == "full") & (t.pattern == "uniform") & (t.window == "five-year pooled")].gain_vs_nn
        ax.text(0.99, 0.03, f"uniform, five-year pooled: {u.iloc[0]:+.2f}", transform=ax.transAxes, ha="right", fontsize=7)
        for xv in (3.4, 10.2, 11.2):
            ax.axvline(xv, color="0.55", lw=0.6, ls=":")
        ax.set_title(f"{name}, Mw ≥ {mm:.1f}")
        ax.set_ylim(-1.5, 0.4)
for ax in axs[:, 0]:
    ax.set_ylabel("gain against nearest neighbour\n(log-likelihood per event)")
for ax in axs[1]:
    ax.set_xticks(X, WIN, rotation=40, ha="right")
fig.legend(*axs[0, 0].get_legend_handles_labels(), loc="outside lower center", ncol=7, frameon=False, fontsize=8)
fig.suptitle("Crustal patterns built before each window, scored on the events inside it: Q-57 splits, five-year windows, "
             "the five-year windows pooled, and the pooled events within 150 km of Puerto Aysén (95 % intervals, paired)",
             x=0.01, ha="left", fontsize=9)
fig.savefig(H / "gain_windows.png", dpi=170)
print("written")
