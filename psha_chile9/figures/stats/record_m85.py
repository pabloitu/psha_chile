"""Mw >= 8.5 since 1550 per interface unit: observed (weighted count) against the seismic fit and rule H at chi 0.7-0.9,
and the seven segments summed against the margin (topic 44 B, ported from trials/stats06_geodetic/fig_record.py to
the STATS run of config/fig.yaml)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import FG, ST, save

from psha9.stats import geodetic as Q

x = pd.read_csv(ST / "fits_geodetic.csv")
x = x[(x["shape"] == "taper") & (x.unit != "antarctic")]
us = FG.SEGS
s = x[x.construction == "seismic"].set_index("unit")
h = {c: x[(x.construction == "H") & (x.bottom == 50) & (x.chi == c)].set_index("unit") for c in (0.7, 0.8, 0.9)}
lab = [("Margin" if u == "interface" else u) for u in us] + ["Seven segments\nsummed"]
obs = list(s.loc[us, "n85_obs"]) + [s.loc[us[1:], "n85_obs"].sum()]
sei = list(s.loc[us, "n85_exp"]) + [s.loc[us[1:], "n85_exp"].sum()]
hh = {c: list(h[c].loc[us, "n85_exp"]) + [h[c].loc[us[1:], "n85_exp"].sum()] for c in h}
FG.rc()
fig, ax = plt.subplots(figsize=(6.9, 2.6))
i = np.arange(len(lab))
ax.bar(i - 0.27, obs, 0.25, color="0.55", label="Observed (weighted count)")
ax.bar(i, sei, 0.25, color=Q.COL["seismic"], label="Seismic fit")
ax.bar(i + 0.27, hh[0.8], 0.25, color=Q.COL["H"], label="Rule H, $\\chi$ 0.8")
ax.errorbar(i + 0.27, hh[0.8], yerr=[np.subtract(hh[0.8], hh[0.7]), np.subtract(hh[0.9], hh[0.8])], fmt="none", color="k", lw=0.6,
            label="$\\chi$ 0.7–0.9")
ax.axvline(len(us) - 0.5, color="0.3", lw=0.5)
ax.set_xticks(i, lab, fontsize=6)
ax.set_ylabel("$M_\\mathrm{w} \\geq 8.5$ events, 1550–2026")
ax.legend(frameon=False, fontsize=6, loc="upper left")
fig.tight_layout()
save(fig, "record_m85.png")
