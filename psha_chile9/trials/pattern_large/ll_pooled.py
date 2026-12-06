"""Trial, not used (IS_05 addendum): log-likelihood per target against n of the pooled pattern, one line per floor;
the present two patterns together (n 3, 5 km) as the dashed reference. Learning Mw >= 5.0.

Usage: python trials/pattern_large/ll_pooled.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import pandas as pd

H = Path(__file__).resolve().parent
s = pd.read_csv(H / "scores.csv").query("window == 'pooled' and mlow == 5.0")
MM = [6.0, 6.5, 7.0]
DS = [("prospective", "prospective (T 1964-2010)"), ("loo", "leave one out")]
fig, axs = plt.subplots(2, 3, figsize=(10, 6), sharex=True)
cm = plt.get_cmap("viridis")
for i, (ds, dl) in enumerate(DS):
    for j, mm in enumerate(MM):
        ax = axs[i, j]
        q = s[(s.design == ds) & (s.mmin == mm)]
        p = q[q.group == "pooled"]
        for k, (fl, r) in enumerate(p.groupby("floor")):
            r = r.sort_values("n")
            ax.plot(r.n, r.ll, "o-", ms=3, lw=1, color=cm(k / 4), label=f"floor {fl:g} km")
        b = p.loc[p.ll.idxmax()]
        ax.plot(b.n, b.ll, "r*", ms=10, zorder=5)
        t = q[(q.group == "together") & (q.n == 3) & (q.floor == 5)].ll.iloc[0]
        ax.axhline(t, color="k", ls="--", lw=0.8, label="present (two, n 3, 5 km)")
        ax.set_xscale("log")
        ax.set_title(f"{dl}, Mw ≥ {mm:g}  (N {int(b.targets)})", fontsize=8)
        if j == 0:
            ax.set_ylabel("LL per target")
        if i == 1:
            ax.set_xlabel("n (neighbour)")
axs[0, 0].legend(fontsize=6)
fig.suptitle("Pooled in-slab pattern (shallow + intermediate), learning Mw ≥ 5.0; star = best", fontsize=9)
fig.tight_layout()
fig.savefig(H / "ll_pooled_n.png", dpi=150)
