"""Trial, not used: item d. Rate above Mw 5 and 7 of stats-05 over stats-03 per unit (old segments against the sums
of the new ones on the same band), with the 5-95 % bootstrap band of stats-05 where the unit is the same."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.stats import figs as FG
from psha9.stats.gr import ROOT

HERE = ROOT / "trials/stats04"
c = pd.read_csv(HERE / "compare_fits.csv")
n = pd.read_csv(ROOT / "runs/stats/stats-05/fits.csv")
n = n[n["shape"] == "taper"].set_index("unit")
FG.rc()
fig, axs = plt.subplots(1, 2, figsize=(6.9, 3.6), sharey=True)
for ax, kind, t in zip(axs, ("full", "nn"), ("full catalogue", "nearest neighbour")):
    q = c[c.kind == kind].reset_index(drop=True)
    y = np.arange(len(q))[::-1]
    for M, col, dy in (("N5", "#4c72b0", 0.15), ("N7", "#c44e52", -0.15)):
        ax.plot(q[f"r_{M}"], y + dy, "o", color=col, ms=4, label=f"N(≥ {M[1]})")
        for i, r in q.iterrows():
            if kind == "full" and " + " not in r.new:
                lo, hi = n.loc[r.new, f"{M}_lo"] / r[f"{M}_old"], n.loc[r.new, f"{M}_hi"] / r[f"{M}_old"]
                ax.plot([lo, hi], [y[i] + dy] * 2, color=col, lw=0.8, alpha=0.5)
    ax.axvline(1, color="0.4", lw=0.6)
    ax.set(xscale="log", xlim=(0.6, 1.7), title=t, xlabel="stats-05 / stats-03")
    ax.set_xticks([0.7, 0.8, 1, 1.25, 1.5], ["0.7", "0.8", "1", "1.25", "1.5"])
    ax.set_yticks(y, [f"{u} as {v}" if u != v else u for u, v in zip(q.unit, q.new)])
axs[0].legend(frameon=False, fontsize=6, loc="lower right")
fig.tight_layout(pad=0.3)
FG.save(fig, HERE / "d_moves.png")
print(c[c.kind == "full"][["unit", "new", "b_old", "b_new", "r_N5", "r_N7", "N5_out", "N7_out"]].round(2).to_string(index=False))
