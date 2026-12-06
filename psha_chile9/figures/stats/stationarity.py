"""Stationarity of the rate of Mw >= 5.5 per period for each class (topic 53 C: psha_chile8 explore/B9/b9_7_figs.py
fig_stationarity, redrawn on the STATS run of config/fig.yaml in the house style; Pablo, 2 Dec: on the newest
analysis): the rate in each period over its 1964-2026 mean, with the Poisson 5-95 % band of a constant rate, for all
events and for the run's reference declustering (nearest neighbour, decluster.cluster; B9 used Gardner-Knopoff);
events by class weight (psha9.stats.extend.setup); p: chi-square of the period counts against a constant rate. The
panels of 23 D."""
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from stats_common import ST

from psha9.common import plots as P
from psha9.stats import extend as E
from psha9.stats.run import S

PER = [(1964, 1976), (1976, 1990), (1990, 2000), (2000, 2011), (2011, 2027)]
US = ["interface", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc", "backarc", "crustal"]
M0 = 5.5
info, cat, dat, U, d, te, T, dec = E.setup(ST)
t, m = d.t.to_numpy(), d.mw.to_numpy()
ref = S["decluster"]["cluster"]
keep = E.keep(d, dec, ref)
Tp = np.array([min(b, te) - a for a, b in PER])
CAT = [("All events", np.ones(len(d), bool), P.SERIES[0]), ("Declustered, nearest neighbour", keep, P.SERIES[1])]
P.apply()
fig, ax = plt.subplots(2, 4, figsize=(6.9, 3.9), sharex=True, sharey=True, layout="constrained")
for a, u in zip(ax.flat, US):
    P.darkgrid(a)
    w = d[f"W_{u}"].to_numpy()
    txt = []
    for j, (lab, k, col) in enumerate(CAT):
        n = np.array([w[k & (m >= M0 - 0.05) & (t >= y0) & (t < y1)].sum() for y0, y1 in PER])
        mean = n.sum() / Tp.sum()
        if mean <= 0:
            continue
        lo, hi = stats.poisson.ppf(0.05, mean * Tp) / Tp, stats.poisson.ppf(0.95, mean * Tp) / Tp
        x = np.arange(len(PER)) + (j - 0.5) * 0.25
        a.vlines(x, lo / mean, hi / mean, color=col, lw=4, alpha=0.25, zorder=2)
        a.plot(x, n / Tp / mean, "o", ms=3, color=col, zorder=3)
        e = mean * Tp
        p = stats.chi2.sf(((n - e) ** 2 / e).sum(), len(PER) - 1)
        txt.append((col, f"p {p:.2f}"))
    a.axhline(1, color="0.45", lw=0.6, zorder=1)
    nm = U[u]["name"]
    a.text(0.04, 0.96, nm[0].upper() + nm[1:], transform=a.transAxes, va="top", fontsize=6, zorder=5)
    for i, (col, s) in enumerate(txt):
        a.text(0.96, 0.96 - 0.09 * i, s, transform=a.transAxes, ha="right", va="top", fontsize=5.5, color=col, zorder=5)
for a in ax[-1]:
    a.set_xticks(range(len(PER)), ["1964–75", "1976–89", "1990–99", "2000–10", "2011–26"], fontsize=5.5, rotation=30)
for a in ax[:, 0]:
    a.set_ylabel(f"Rate of $M_\\mathrm{{w}}$ ≥ {M0:g} / mean")
ax[0, 0].set_ylim(0, 3)
h = [plt.Line2D([], [], ls="", marker="o", ms=3.5, color=col, label=lab) for lab, _, col in CAT]
h += [plt.Rectangle((0, 0), 1, 1, color="0.5", alpha=0.3, label="Poisson 5–95 % of a constant rate"), plt.Line2D([], [], ls="", label="p: chi-square against a constant rate")]
fig.legend(handles=h, loc="outside lower center", ncol=4, fontsize=6, frameon=False)
P.save(fig, "stats", "stationarity")
