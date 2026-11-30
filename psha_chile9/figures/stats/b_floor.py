"""b against the lowest magnitude fitted, per unit with its own b (topic 33 V: psha9 stats/figs.py fig_floor on the
STATS run of config/fig.yaml). Pablo, 26 Nov: a legend (the adopted b as the band, the fitted b with its spread, the
floor used). The spread drawn is one bootstrap standard deviation, as in the run's figure."""
import matplotlib.pyplot as plt
import pandas as pd

from stats_common import FG, ST, fits, save, units

from psha9.stats.run import F

U = units()
x, fl = fits(), pd.read_csv(ST / "fits_floor.csv")
us = [u for u in FG.SEGS + [u for u in U if u not in FG.SEGS] if "b_from" not in U[u]]
nr = -(-len(us) // 5)
FG.rc()
fig, ax = plt.subplots(nr, 5, figsize=(6.9, 1.6 * nr + 0.3), sharex=True, sharey=True)
for a, u in zip(ax.ravel(), us):
    r = x[(x.unit == u) & (x["shape"] == "trunc")].iloc[0]
    q = fl[fl.unit == u]
    a.axhspan(r.b - r.b_sd, r.b + r.b_sd, color="0.2", alpha=0.12, lw=0)
    a.errorbar(q.floor, q.b, yerr=q.b_sd, fmt="-o", ms=2.5, lw=0.8, elinewidth=0.5, color=FG.color(U[u]))
    a.axvline(F["floor"], color="0.45", lw=0.5, ls=(0, (3, 2)))
    a.text(0.96, 0.96, U[u]["name"][0].upper() + U[u]["name"][1:], transform=a.transAxes, ha="right", va="top", fontsize=6)
for a in ax.ravel()[len(us):]:
    a.axis("off")
ax[0, -1].tick_params(labelbottom=True)
ax[0, 0].set(ylim=(0.6, 1.6), xticks=[4.5, 5.0, 5.5, 6.0])
for a in ax[:, 0]:
    a.set_ylabel("b")
for a in ax[-1]:
    a.set_xlabel("Lowest magnitude fitted")
h = [plt.Line2D([], [], color="0.3", marker="o", ms=2.5, lw=0.8), plt.Rectangle((0, 0), 1, 1, color="0.2", alpha=0.12),
     plt.Line2D([], [], color="0.45", lw=0.5, ls=(0, (3, 2)))]
fig.legend(h, ["Fitted b from that floor, ± 1 sd (bootstrap)", f"Adopted b (floor {F['floor']:.1f}), ± 1 sd", f"Floor used, Mw {F['floor']:.1f}"],
           loc="lower center", ncol=3, frameon=False, fontsize=6)
fig.tight_layout(pad=0.4, rect=(0, 0.05, 1, 1))
save(fig, "b_floor.png")
