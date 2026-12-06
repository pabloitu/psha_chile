"""Margin-parallel slip rate of the Liquiñe–Ofqui region per transect and the sharing factor (block C item 8, CR_03;
supplement), from the CR trial tables trials/slip_partition/crossings.csv (every 0.01°, read only): the plain sum of
the slip rates crossed, the margin-parallel component of all faults (net slip, reading A; strike-slip reading B) and of
the system traces, against the class rate and published rates (not read: Wang et al. 2007, Astudillo-Sotomayor et al.
2021, De Pascale et al. 2021); right, the factor that brings each transect to a total V of 3 or 6.5 mm/yr."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P

cf = pd.read_csv(P.ROOT / "trials" / "slip_partition" / "crossings.csv")
pf = cf.groupby("lat").agg(vA=("vA", "sum"), vB=("vB", "sum"))
sy = cf[cf.system].groupby("lat").vA.sum().reindex(pf.index).fillna(0)
pl = cf.groupby("lat").sr.sum().reindex(pf.index).fillna(0)
y = pf.index.to_numpy()
C1, C2 = P.SERIES[1], P.SERIES[3]
P.apply()
fig, axs = plt.subplots(1, 2, figsize=(6.9, 4.2), sharey=True, width_ratios=[1.5, 1], layout="constrained")
ax = axs[0]
ax.plot(pl, y, color="0.5", lw=0.8, ls="--", zorder=3)
ax.plot(pf.vA, y, color=C1, lw=1.2, zorder=5)
ax.plot(pf.vB, y, color=C1, lw=0.7, ls=":", zorder=4)
ax.plot(sy, y, color=C2, lw=0.9, zorder=6)
ax.axvline(3.0, color="k", lw=0.8, ls="--", zorder=2)
ax.axvline(6.5, color="0.3", lw=0.8, ls=":", zorder=2)
ax.errorbar(18.8, -39.7, xerr=2.0, fmt="D", color="0.25", ms=3.5, capsize=2, lw=0.8, zorder=7)
ax.plot([11.6, 24.6], [-45.5, -45.5], color="0.25", lw=2.2, solid_capstyle="butt", zorder=7)
ax.set(xlim=(-1, 26), xlabel="Slip rate (mm/yr)", ylabel="Latitude")
ax.yaxis.set_major_formatter(lambda v, _: f"{-v:g}° S")
P.darkgrid(ax)
ax = axs[1]
for V, col in ((3.0, C1), (6.5, C2)):
    ax.plot((V / pf.vA).clip(upper=1.0).where(pf.vA > 0), y, color=col, lw=0.9)
ax.set(xlim=(0, 1.05), xlabel="Sharing factor")
P.darkgrid(ax)
h = [plt.Line2D([], [], color="0.5", lw=0.8, ls="--"), plt.Line2D([], [], color=C1, lw=1.2), plt.Line2D([], [], color=C1, lw=0.7, ls=":"),
     plt.Line2D([], [], color=C2, lw=0.9), plt.Line2D([], [], color="k", lw=0.8, ls="--"), plt.Line2D([], [], color="0.3", lw=0.8, ls=":"),
     plt.Line2D([], [], color="0.25", marker="D", ms=3.5, lw=0.8), plt.Line2D([], [], color="0.25", lw=2.2)]
lab = ["Sum of slip rates", "Margin-parallel, all faults", "Margin-parallel, strike-slip reading", "Margin-parallel, system traces",
       "Class rate 3 mm/yr", "GPS sliver 6.5 mm/yr (Wang 2007)", "Holocene at Liquiñe (Astudillo-Sotomayor 2021)", "South of 45° S (De Pascale 2021)"]
fig.legend(h, lab, loc="outside lower center", ncol=3, fontsize=6, frameon=False)
axs[1].legend([plt.Line2D([], [], color=C1, lw=0.9), plt.Line2D([], [], color=C2, lw=0.9)], ["To V = 3 mm/yr", "To V = 6.5 mm/yr"],
              loc="lower left", fontsize=6, frameon=False)
print(P.save(fig, "crustal", "slip_profile"))
