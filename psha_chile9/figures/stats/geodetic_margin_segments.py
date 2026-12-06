"""Construction B at chi 0.8 on the margin against the sum of the seven segments, with the
seismic fits, tapered, pad 0.2, edge-50 surface areas; N(>= M) per year, and the seismic moment rate over mu A v per unit (topic 42 A: trials/stats06_geodetic/fig_item_b.py on stats-07, redrawn on the STATS
run of config/fig.yaml, darkgrid)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import DAT, ST

from psha9.common import plots as P
from psha9.stats import figs as FG
from psha9.stats import geodetic as Q

x = pd.read_csv(ST / "fits_geodetic.csv")
x = x[(x.catalogue == "full") & (x["shape"] == "taper")]
segs = [f"seg{i}" for i in range(1, 8)]
f = lambda r: dict(shape="taper", b=r.b, rate=r.rate_mlo, m_lo=r.m_lo, mmax=r.mmax + 0.05, corner=r.corner)
row = lambda u, k: x[(x.unit == u) & (x.construction == k) & ((x.chi == 0.8) | x.chi.isna()) & ((x.bottom == 50) | x.bottom.isna())].iloc[0]
m = np.arange(5.0, 10.5, 0.01)
cur = lambda u, k: Q.cum(f(row(u, k)), m) * (m <= (10.5 if k == "B" else row(u, k).mmax + 0.05) + 1e-9)
FG.rc()
fig, ax = plt.subplots(1, 2, figsize=(6.9, 2.8))
for k, ls in (("seismic", "-"), ("B", "-")):
    c = Q.COL[k]
    ax[0].plot(m, cur("interface", k), color=c, lw=1.0, label=f"Margin, {Q.NAMES[k].lower() if k == 'B' else 'seismic fit'}")
    ax[0].plot(m, sum(cur(u, k) for u in segs), color=c, lw=1.0, ls=(0, (4, 2)), label=f"Seven segments, {Q.NAMES[k].lower() if k == 'B' else 'seismic fit'}")
ax[0].set(yscale="log", ylim=(1e-5, 50), xlim=(5, 10.5), xlabel="$M_\\mathrm{w}$", ylabel="Annual rate at and above $M_\\mathrm{w}$")
ax[0].legend(frameon=False, fontsize=5.5, loc="lower left")
mr = pd.read_csv(ST / "moment_rates.csv")
mr = mr[(mr.catalogue == "full") & (mr["shape"] == "taper") & (mr.pad == 0.2) & (mr.bottom == 50) & (mr.chi == 0.8)].set_index("unit")
us = ["interface"] + segs[::-1]
yy = np.arange(len(us))[::-1]
z = mr.loc[us]
ax[1].axvspan(0.7, 0.9, color="0.6", alpha=0.25, lw=0)
ax[1].errorbar(z.chi_seis, yy, xerr=[z.chi_seis - z.ratio_lo * 0.8, z.ratio_hi * 0.8 - z.chi_seis], fmt="o", color="0.15", ms=3, lw=0.6)
s = z.loc[segs].mdot.sum() / z.loc["interface"].budget * 0.8
ax[1].plot(s, len(us) - 0.4, "D", color=Q.COL["B"], ms=3.5)
ax[1].set_yticks(list(yy) + [len(us) - 0.4], ["Margin"] + [f"seg{u[3:]}" for u in segs[::-1]] + ["Seven segments together"])
ax[1].set(xscale="log", xlabel="Seismic moment rate / $\\mu A v$")
ax[1].set_xticks([0.1, 0.2, 0.5, 1], ["0.1", "0.2", "0.5", "1"])
fig.tight_layout()
for a_ in fig.axes:
    P.darkgrid(a_)
P.save(fig, "stats", "geodetic_margin_segments")
t = []
for u in us:
    s_, b_ = row(u, "seismic"), row(u, "B")
    t.append(dict(unit=u, chi_seis=mr.loc[u].chi_seis, corner_seis=s_.corner, corner_B=b_.corner, m_fill=s_.m_fill, mmax=s_.mmax,
                  unreachable=b_.unreachable, N8_seis=s_.N8, N8_B=b_.N8))
t = pd.DataFrame(t)
for k in ("seismic", "B"):
    for M in (8.0, 9.0):
        i = np.argmin(abs(m - (M - 0.05)))
        print(k, M, "margin", 1 / cur("interface", k)[i], "segments", 1 / sum(cur(u, k) for u in segs)[i])
print(t.round(3).to_string(index=False))
