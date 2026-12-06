"""Magnitude distribution per period from Mw 4.0 for each class (topic 23 E: psha_chile8 explore/B9/figs/mc_from_40.png,
redrawn on the STATS run of config/fig.yaml; Pablo, 2 Dec: clearer): annual rate at and above each magnitude (events by
class weight, psha9.stats.extend.setup; cumulative, which smooths the small classes) in the five periods of 23 D, coloured from early to late on one scale; on each curve a dot at
the period's Mc, the median of the run's margin Mc(t) series (mc_series.csv) in the period, the series the class
tables are cut from. Where a curve flattens below its dot the period is incomplete; the flattening moves to smaller
magnitudes with time."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import ST

from psha9.common import plots as P
from psha9.stats import extend as E

PER = [(1964, 1976), (1976, 1990), (1990, 2000), (2000, 2011), (2011, 2027)]
US = ["interface", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc", "backarc", "crustal"]
X = np.round(np.arange(4.0, 7.51, 0.1), 2)
cm = plt.get_cmap("viridis")
COL = [cm(v) for v in np.linspace(0.0, 0.85, len(PER))]
info, cat, dat, U, d, te, T, dec = E.setup(ST)
t, m = d.t.to_numpy(), d.mw.to_numpy()
ms = pd.read_csv(ST / "mc_series.csv")
ms = ms[ms.series == "margin"]
MC = [float(ms[(ms.t >= a) & (ms.t < b)].mc.median()) for a, b in PER]
P.apply()
fig, ax = plt.subplots(2, 4, figsize=(6.9, 3.9), sharex=True, layout="constrained")
for a, u in zip(ax.flat, US):
    P.darkgrid(a)
    w = d[f"W_{u}"].to_numpy()
    for (y0, y1), col, mc in zip(PER, COL, MC):
        k = (t >= y0) & (t < min(y1, te)) & (w > 0)
        r = np.array([w[k & (m >= x - 0.05)].sum() for x in X]) / (min(y1, te) - y0)
        ok = r > 0
        a.plot(X[ok], r[ok], color=col, lw=1.1, zorder=3, drawstyle="steps-mid")
        if np.isfinite(mc) and ok.any():
            i = np.argmin(np.abs(X - mc))
            if r[i] > 0:
                a.plot(X[i], r[i], "o", ms=4.5, mfc=col, mec="white", mew=0.6, zorder=4)
    a.set_yscale("log")
    nm = U[u]["name"]
    a.text(0.96, 0.96, nm[0].upper() + nm[1:], transform=a.transAxes, ha="right", va="top", fontsize=6, zorder=5)
    a.set_xlim(3.95, 7.5)
for a in ax[-1]:
    a.set_xlabel("$M_\\mathrm{w}$")
for a in ax[:, 0]:
    a.set_ylabel("Annual rate at and above $M_\\mathrm{w}$")
h = [plt.Line2D([], [], color=col, lw=1.2, label=f"{a}–{str(min(b, 2027) - 1)[2:]}") for (a, b), col in zip(PER, COL)]
h += [plt.Line2D([], [], ls="", marker="o", ms=4.5, mfc="0.4", mec="white", label="Mc of the period (margin series)")]
fig.legend(handles=h, loc="outside lower center", ncol=6, fontsize=6, frameon=False, handlelength=1.6)
P.save(fig, "stats", "mc_per_period")
print("Mc per period:", dict(zip([f"{a}" for a, _ in PER], np.round(MC, 2))))
