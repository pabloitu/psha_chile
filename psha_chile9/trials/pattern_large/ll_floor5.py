"""Trial, not used (IS_05): gain per target against n with the floor held at 5 km, relative to the present rule
(n 3, 5 km; for the pooled pattern, the present two patterns together), with the 95 % interval from resampling
target events. Learning Mw >= 5.0.

Usage: python trials/pattern_large/ll_floor5.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

H = Path(__file__).resolve().parent
s = pd.read_csv(H / "scores.csv").query("window == 'pooled' and mlow == 5.0 and floor == 5")
MM = [6.0, 6.5, 7.0]
DS = [("prospective", "prospective (T 1964-2010)"), ("loo", "leave one out")]
GR = [("shallow", "C1"), ("intermediate", "C0"), ("together", "k"), ("pooled", "C3")]
fig, axs = plt.subplots(2, 3, figsize=(10, 6), sharex=True)
for i, (ds, dl) in enumerate(DS):
    for j, mm in enumerate(MM):
        ax = axs[i, j]
        for g, c in GR:
            r = s[(s.design == ds) & (s.mmin == mm) & (s.group == g)].sort_values("n")
            if not len(r):
                continue
            ax.fill_between(r.n, r.lo, r.hi, color=c, alpha=0.12, lw=0)
            ax.plot(r.n, r.gain, "o-", ms=3, lw=1, color=c, label=f"{g} ({int(r.targets.iloc[0])})")
            b = r.loc[r.gain.idxmax()]
            ax.plot(b.n, b.gain, "*", color=c, ms=9, zorder=5)
        ax.axhline(0, color="grey", lw=0.6)
        ax.set_xscale("log")
        ax.set_ylim(-0.6, 0.25)
        ax.set_title(f"{dl}, Mw ≥ {mm:g}", fontsize=8)
        ax.legend(fontsize=6, loc="lower left", title="targets", title_fontsize=6)
        if j == 0:
            ax.set_ylabel("LL per target − present (n 3, 5 km)")
        if i == 1:
            ax.set_xlabel("n (neighbour)")
fig.suptitle("In-slab patterns, floor 5 km; star = best n; band = 95 % interval; pooled relative to present two together", fontsize=9)
fig.tight_layout()
fig.savefig(H / "ll_floor5_n.png", dpi=150)
