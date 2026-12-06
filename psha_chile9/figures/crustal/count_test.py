"""Count test of the single faults per fault database (block C item 16, 56 BH / BO): in the Liquiñe–Ofqui region and
the inland forearc, the expected number of Mw >= 6 inside the fit table over the fault branches (weights), against
the weighted observed count with its Poisson 5-95 % range and the regional fit; the share of branches that pass in
the corner (run tables count_test.csv, count_branches.csv)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

import cr_common as K
from cr_common import ARC, P

t = pd.read_csv(K.RUN / "tables" / "count_test.csv")
bq = pd.read_csv(K.RUN / "tables" / "count_branches.csv")
DBS = ("A", "B", "Bmm")
U = {"lofs": "Arc south of 38° S", "forearc_inland": "Forearc, inland"}
name = {db: K.C.FM[db]["name"] for db in DBS}
P.apply()
fig, axs = plt.subplots(2, 3, figsize=(6.9, 4.0), sharey="row", layout="constrained")
for row, (u, un) in zip(axs, U.items()):
    q = bq[(bq.cls == u) & bq.db.isin(DBS)]
    ed = np.logspace(np.log10(max(q.expected.min(), 0.5) * 0.8), np.log10(q.expected.max() * 1.2), 28)
    for ax, db in zip(row, DBS):
        x = q[q.db == db]
        r = t[(t.cls == u) & (t.db == db) & (t.band == "≥ 6.0")].iloc[0]
        lo, hi = stats.poisson.ppf([0.05, 0.95], r.observed)
        ax.axvspan(max(lo, 0.1), hi, color=ARC, alpha=0.18, lw=0, zorder=1)
        ax.hist(x.expected, bins=ed, weights=x.weight, color=P.SERIES[1], alpha=0.85, zorder=3)
        ax.axvline(r.observed, color="k", lw=1.4, zorder=4)
        ax.axvline(r.fit, color=ARC, lw=1.1, ls="--", zorder=4)
        ax.text(0.04, 0.95, f"{un}\n{name[db]}\n{r.weight_pass:.0%} pass", transform=ax.transAxes, ha="left", va="top", fontsize=6)
        ax.set_xscale("log")
        P.darkgrid(ax)
    row[0].set_ylabel("Branch weight")
for ax in axs[1]:
    ax.set_xlabel(r"Expected $M_\mathrm{w} \geq 6$ in the fit table")
h = [plt.Rectangle((0, 0), 1, 1, color=P.SERIES[1], alpha=0.85, lw=0), plt.Line2D([], [], color="k", lw=1.4),
     plt.Rectangle((0, 0), 1, 1, color=ARC, alpha=0.18, lw=0), plt.Line2D([], [], color=ARC, lw=1.1, ls="--")]
fig.legend(h, ["Fault branches", "Observed", "Poisson 5–95 % of the observed", "Catalogue fit"], loc="outside lower center", ncol=4, fontsize=6.5, frameon=False)
print(P.save(fig, "crustal", "count_test"))
