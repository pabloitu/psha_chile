"""Trial, not used (brief IS_05): the score of every candidate against n, one line per floor; gain per target against
the present pattern (two patterns, n 3, floor 5 km), Mw >= 6.0 targets, learning Mw >= 5.0; prospective (pooled
over T) and leave one out; the groups of analyse.py. Writes scores_n.png.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.common import plots as P  # noqa: E402

P.apply(8)
S = pd.read_csv(H / "scores.csv")
S = S[(S.window == "pooled") & (S.mmin == 6.0)]
GR = ["together", "pooled", "shallow", "intermediate", "nest"]
ML = [4.5, 5.0, 5.5]
fig, axs = plt.subplots(len(ML) * 2, len(GR), figsize=(11, 11), sharex=True, sharey="row")
cm = plt.get_cmap("viridis")
for r, (mlow, des) in enumerate([(m, x) for m in ML for x in ("prospective", "loo")]):
    for c, grp in enumerate(GR):
        ax = axs[r, c]
        q = S[(S.mlow == mlow) & (S.design == des) & (S.group == grp)]
        for i, (fl, z) in enumerate(q.groupby("floor")):
            z = z.sort_values("n")
            ax.plot(z.n, z.gain, "-o", ms=2, lw=1, color=cm(i / 4), label=f"{fl:g} km")
        if len(q):
            b = q.loc[q.ll.idxmax()]
            ax.plot(b.n, b.gain, "r*", ms=7, zorder=5)
        ax.axhline(0, color="k", lw=0.5)
        ax.set_xscale("log")
        if r == 0:
            ax.set_title(grp, fontsize=8)
        if c == 0:
            ax.set_ylabel(f"learning {mlow:g}, {des}\ngain vs present", fontsize=7)
        if r == len(axs) - 1:
            ax.set_xlabel("n (neighbours)")
axs[0, 0].legend(title="floor", fontsize=6, title_fontsize=6)
fig.suptitle("Mean log-probability gain per Mw ≥ 6.0 target against the present pattern (n 3, 5 km); star: maximum", fontsize=8)
fig.tight_layout()
fig.savefig(H / "scores_n.png", dpi=180)
