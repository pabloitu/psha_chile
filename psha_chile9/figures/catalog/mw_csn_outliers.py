"""CSN regional Mw (GUC Mwr, CSN web Mw, GUC MW) against the median of the other moment magnitudes of the same event,
for the events more than tol from it (topic 14 A: the CAT run's check figure mw_csn_outliers, redrawn from
mw_reference_outliers.csv of the catalogue build of config/fig.yaml in the house style): left out where n or more
other magnitudes agree (D-MAG-06, config/catalog.yaml magnitude.reg), kept where fewer; the 1:1 line with the band of
± tol."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.catalog import magnitude as G
from psha9.common import plots as P

T, N = G.C["reg"]["tol"], G.C["reg"]["n"]
x = pd.read_csv(P.run("build") / "mw_reference_outliers.csv")
MK = {"GUC Mwr": "o", "CSN web Mw": "s", "GUC MW": "^"}
P.apply()
fig, ax = plt.subplots(figsize=(3.4, 3.3), layout="constrained")
P.darkgrid(ax)
s = np.array([3.5, 8.0])
ax.fill_between(s, s - T, s + T, color="0.55", alpha=0.25, lw=0, zorder=1)
ax.plot(s, s, color="k", lw=0.7, zorder=2)
for sc, mk in MK.items():
    for d, col in ((False, "0.5"), (True, "#c0141c")):
        q = x[(x.scale == sc) & (x.dropped == d)]
        ax.scatter(q.others, q.mag, s=9, marker=mk, color=col, edgecolor="white", lw=0.3, zorder=3 + d)
ax.set(xlim=(3.5, 8.0), ylim=(3.5, 8.0), aspect=1, xlabel="Median of the other moment magnitudes", ylabel="CSN regional $M_\\mathrm{w}$")
h = [plt.Line2D([], [], ls="", marker="o", ms=4, color="0.5", label=f"Kept, fewer than {N} others"),
     plt.Line2D([], [], ls="", marker="o", ms=4, color="#c0141c", label=f"Left out, {N} or more others")]
h += [plt.Line2D([], [], ls="", marker=mk, ms=4, color="0.25", mfc="none", label=sc.replace("GUC", "CSN")) for sc, mk in MK.items()]
h += [plt.Rectangle((0, 0), 1, 1, color="0.55", alpha=0.35, label=f"± {T:g}")]
ax.legend(handles=h, loc="upper left", fontsize=5.5, frameon=False, handletextpad=0.3)
P.save(fig, "catalog", "mw_csn_outliers")
print(len(x), int(x.dropped.sum()), x.groupby("scale").dropped.agg(["size", "sum"]).to_dict())
