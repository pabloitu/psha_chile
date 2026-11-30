"""Mmax pad: N(>= 6, 7, 8) of the tapered fits at each pad as a ratio to the reference pad (topic 35 G: psha9
stats/extend.py fig_pad on the STATS run of config/fig.yaml). Pablo, 26 Nov: markers in the class colours."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import FG, ST, save, units

from psha9.stats.run import F
from psha9.stats.extend import X

U = units()
p = pd.read_csv(ST / "fits_pad.csv")
us = [u for u in FG.SEGS] + [u for u in U if u not in FG.SEGS]
q = p[p["shape"] == "taper"]
FG.rc()
fig, ax = plt.subplots(1, 3, figsize=(9, 0.25 * len(us) + 1.2), sharey=True)
yy = np.arange(len(us))[::-1]
col = [FG.color(U[u]) for u in us]
for a, k in zip(ax, ("N6", "N7", "N8")):
    for pd_, mk in zip(X["pads"], ("<", "|", ">")):
        z = q[q.pad == pd_].set_index("unit").loc[us]
        a.scatter(z[f"r_{k}"], yy, marker=mk, c="0.15" if pd_ == F["pad"] else col, s=22, lw=0.8 if mk == "|" else 0, label=f"pad {pd_:.1f}")
    a.set_xscale("log")
    a.set_xticks([0.3, 0.5, 0.7, 1, 1.5, 2], ["0.3", "0.5", "0.7", "1", "1.5", "2"])
    a.set_xlim(0.3, 2.2)
    a.minorticks_off()
    a.axvline(1, color="0.5", lw=0.6)
    a.set_xlabel(f"N(≥ {k[1:]}), ratio to pad {F['pad']:.1f}")
ax[0].set_yticks(yy, [U[u]["name"][0].upper() + U[u]["name"][1:] for u in us])
h = [plt.Line2D([], [], ls="", marker=mk, color="0.4" if pd_ != F["pad"] else "0.15", ms=5) for pd_, mk in zip(X["pads"], ("<", "|", ">"))]
ax[0].legend(h, [f"pad {pd_:.1f}" for pd_ in X["pads"]], frameon=False, loc="lower left")
fig.tight_layout()
save(fig, "pad.png")
