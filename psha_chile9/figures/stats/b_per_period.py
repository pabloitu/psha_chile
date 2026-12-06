"""b per period and fit floor for each in-slab and crustal class and the interface (topic 23 D: psha_chile8
explore/B9/b9_7_figs.py fig_periods, redrawn on the STATS run of config/fig.yaml in the house style): b by maximum
likelihood (Aki 1965, Utsu's correction for 0.1 bins) on the events at and above the floor in each period, each event
with its class weight (psha9.stats.extend.setup), with ± 1.96 b / sqrt(n); periods with 20 or more events by weight.
Floors Mw 4.5, 5.0 and 5.5 as kept; the run's fits use 5.0 from the completeness year of each step. Patagonia has no
period of 20 events; its panel shows all crustal classes together."""
import matplotlib.pyplot as plt
import numpy as np

from stats_common import ST

from psha9.common import plots as P
from psha9.stats import extend as E

PER = [(1964, 1976), (1976, 1990), (1990, 2000), (2000, 2011), (2011, 2100)]
FL = [(4.5, P.SERIES[0]), (5.0, P.SERIES[1]), (5.5, P.SERIES[2])]
US = ["interface", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc", "backarc", "crustal"]
info, cat, dat, U, d, te, T, dec = E.setup(ST)
t, m = d.t.to_numpy(), np.round(d.mw.to_numpy(), 1)
P.apply()
fig, ax = plt.subplots(2, 4, figsize=(6.9, 3.9), sharex=True, sharey=True, layout="constrained")
for a, u in zip(ax.flat, US):
    P.darkgrid(a)
    w = d[f"W_{u}"].to_numpy()
    for i, (y0, y1) in enumerate(PER):
        for j, (f, col) in enumerate(FL):
            k = (t >= y0) & (t < y1) & (m >= f - 1e-6) & (w > 0)
            n = w[k].sum()
            if n < 20:
                continue
            b = np.log10(np.e) / ((w[k] * m[k]).sum() / n - (f - 0.05))
            a.errorbar(i + (j - 1) * 0.2, b, yerr=1.96 * b / np.sqrt(n), fmt="o", ms=2.5, color=col, lw=0.8, zorder=3)
    nm = U[u]["name"]
    a.text(0.04, 0.96, nm[0].upper() + nm[1:], transform=a.transAxes, va="top", fontsize=6, zorder=5)
    a.axhline(1.0, color="0.45", lw=0.5, zorder=2)
for a in ax[-1]:
    a.set_xticks(range(len(PER)), ["1964–75", "1976–89", "1990–99", "2000–10", "2011–26"], fontsize=5.5, rotation=30)
for a in ax[:, 0]:
    a.set_ylabel("b")
ax[0, 0].set_ylim(0.3, 1.9)
h = [plt.Line2D([], [], ls="", marker="o", ms=3.5, color=col, label=f"Floor $M_\\mathrm{{w}}$ {f:g}") for f, col in FL]
fig.legend(handles=h, loc="outside lower center", ncol=3, fontsize=6, frameon=False)
P.save(fig, "stats", "b_per_period")
