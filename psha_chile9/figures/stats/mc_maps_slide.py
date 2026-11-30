"""Mc per window on the nodes of the STATS run (events within r_km, at least nmin) in four classes, one map per window
on the house basemap, 16:9 (topic 25 E: the 16 Nov deck figure fig_mcmap, redrawn on the final run and the new basemap,
Pablo 26 Nov; the windows are the run's seven, mc_nodes.csv, where the deck had three of psha_chile8; cells half-transparent
so the basemap shows, Pablo 27 Nov)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mc
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import ST

from psha9.common import plots as P
from psha9.common.plots import maps as M
from psha9.stats.run import S

EXT = [-77.5, -63.5, -56.0, -15.5]
K = S["completeness"]["maps"]
cmap = mc.ListedColormap(["#d9ead3", "#93c47d", "#f6b26b", "#cc4125"])
norm = mc.BoundaryNorm([3.45, 4.05, 4.55, 5.05, 5.55], cmap.N)

P.apply(16)
g = pd.read_csv(ST / "mc_nodes.csv")
win = K["windows"]
w, h = M.panel_size(EXT, 1.55)
fig = plt.figure(figsize=(len(win) * (w + 0.08) + 2.2, h + 0.9), layout="constrained")
gs = fig.add_gridspec(1, len(win) + 1, width_ratios=[w] * len(win) + [2.0])
for i, (a, b) in enumerate(win):
    ax = M.domain_map(fig, (gs[i],), EXT, labels="bottom" if i else "left", fs=10, trench=False)
    q = g[(g.start == a)].pivot(index="lat", columns="lon", values="mc")
    n = g[(g.start == a)].pivot(index="lat", columns="lon", values="n")
    hs = K["step"] / 2
    z = np.where(n.to_numpy() >= K["nmin"], q.to_numpy(float), np.nan)
    few = np.where((n.to_numpy() > 0) & (n.to_numpy() < K["nmin"]), 1.0, np.nan)
    xe, ye = np.r_[q.columns - hs, q.columns[-1] + hs], np.r_[q.index - hs, q.index[-1] + hs]
    ax.pcolormesh(xe, ye, few, cmap=mc.ListedColormap(["0.75"]), transform=M.PC, alpha=0.35, zorder=3)
    ax.pcolormesh(xe, ye, z, cmap=cmap, norm=norm, transform=M.PC, alpha=0.55, zorder=3)
    ax.text(0.5, 1.01, f"{a}–{b - 1}", transform=ax.transAxes, va="bottom", ha="center", fontsize=14)
lg = fig.add_subplot(gs[-1])
lg.axis("off")
hh = [plt.Rectangle((0, 0), 1, 1, color=cmap(k), alpha=0.7) for k in range(4)] + [plt.Rectangle((0, 0), 1, 1, color="0.75", alpha=0.5)]
lg.legend(hh, ["4.0 or less", "4.1–4.5", "4.6–5.0", "above 5.0", "too few events"], title="Mc", loc="center left", fontsize=13, title_fontsize=14,
          frameon=False)
P.save(fig, "stats", "mc_maps_slide", pdf=False, slide=True)
