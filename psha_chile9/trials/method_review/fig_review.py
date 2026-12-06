"""Trial, not used: each alternative against the chosen setting (cat-08) on the two blind tests (paired bootstrap,
5-95 %); below zero is better than the chosen one."""
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[1] / "calibration"))
import common as K  # noqa: E402
from psha9.catalog import figs  # noqa: E402,F401

OUT = K.ROOT / "trials/method_review"
B = pd.read_csv(OUT / "bootstrap_vs_chosen.csv")
fig, ax = plt.subplots(1, 2, figsize=(10, 0.32 * len(B) + 1.2), sharey=True)
y = np.arange(len(B))[::-1]
for a, lab, name in ((ax[0], "lit", "literature classes, rules alone (110)"), (ax[1], "mech", "mechanisms withheld (1 490)")):
    d, lo, hi = B[f"{lab}_diff"], B[f"{lab}_p05"], B[f"{lab}_p95"]
    col = np.where(hi < 0, "#2e8b57", np.where(lo > 0, "#c0141c", "#777777"))
    a.errorbar(d, y, xerr=[d - lo, hi - d], fmt="none", ecolor=col, lw=1.2)
    a.scatter(d, y, color=col, s=18, zorder=3)
    a.axvline(0, color="k", lw=0.8)
    a.set(xlabel=f"Brier change against the chosen setting\n{name}")
ax[0].set(yticks=y, yticklabels=B.setting)
ax[0].tick_params(axis="y", labelsize=7)
fig.tight_layout()
fig.savefig(OUT / "fig_review.png", dpi=200, bbox_inches="tight")
