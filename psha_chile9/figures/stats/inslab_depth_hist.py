"""Distance of the events of the in-slab depth model below the Slab2 top in 2° latitude bands, catalogue and
Riedel-Hornig apart, the dashed line at q_low % of the band (topic 37 AD: psha_chile8 model/inslab/figs.py fig_hist, redrawn
on the STATS run of config/fig.yaml). Counts as in the kept figure (not weighted); bands 44° S to 14° S, the run's
northern end being 15.5° S. The kept figure's title goes to the caption; one legend below; page width on the darkgrid (Pablo, 1 Dec: the default style)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import ST

from psha9.common import plots as P
from psha9.stats.run import S

SRC = {"catalogue": ("Catalogue", P.SERIES[1]), "rh": ("Riedel-Hornig", P.SERIES[0])}
Q = S["depth"]["q_low"]

ev = pd.read_csv(ST / "depth_events.csv", low_memory=False)
P.apply()
bands = np.arange(-44.0, -14.0, 2.0)[::-1]
fig, axs = plt.subplots(4, 4, figsize=(6.9, 6.2), layout="constrained", sharex=True)
bins = np.arange(-40, 121, 2.5)
for ax, lo in zip(axs.flat, bands):
    k = (ev.lat >= lo) & (ev.lat < lo + 2)
    for s in ("catalogue", "rh"):
        q = ev[k & (ev.source == s)]
        if len(q):
            ax.hist(q.d, bins, histtype="step", lw=0.9, color=SRC[s][1], label=SRC[s][0])
    if k.sum() >= 20:
        ax.axvline(np.percentile(ev.d[k], Q), color="0.3", lw=0.6, ls="--")
    ax.axvline(0, color="k", lw=0.6)
    ax.text(0.02, 0.98, f"{-lo - 2:.0f}–{-lo:.0f}° S", transform=ax.transAxes, va="top", fontsize=6.5)
    P.darkgrid(ax)
    ax.set_yticklabels([])
    ax.tick_params(length=0)
    print(f"{-lo - 2:.0f}-{-lo:.0f}", {s: int((k & (ev.source == s)).sum()) for s in SRC}, round(np.percentile(ev.d[k], Q), 1) if k.sum() >= 20 else "")
for ax in axs.flat[len(bands):]:
    ax.set_visible(False)
for ax in axs.flat:
    if ax.get_visible():
        ax.tick_params(labelbottom=True)
for ax in [*axs[-1, :len(bands) - 12], *axs[-2, len(bands) - 12:]]:
    ax.set_xlabel("Distance below the Slab2 top (km)")
h = [plt.Line2D([], [], color=SRC[s][1], lw=1.2, label=SRC[s][0]) for s in SRC] + [plt.Line2D([], [], color="0.3", lw=0.6, ls="--", label=f"{Q:g} % of the band")]
fig.legend(handles=h, loc="outside lower center", ncol=3, fontsize=6, frameon=False)
P.save(fig, "stats", "inslab_depth_hist")
