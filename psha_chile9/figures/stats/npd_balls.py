"""The planes of the nodal-plane table (D-IS-07, D-CR-05) as beach balls, one per type and class, sized by the type's
weight, with strike / dip / rake; stats-06 `npd.csv`. Ported from psha_chile8 model/mechanisms/npd.py (balls)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from stats_common import ST

from psha9.common import plots as P
from psha9.common.plots import maps as M

P.apply()
n = pd.read_csv(ST / "npd.csv")
cls = list(dict.fromkeys(n.cls))
fig, ax = plt.subplots(figsize=(6.9, 0.55 * len(cls) + 0.3), layout="constrained")
for i, c in enumerate(cls):
    y = len(cls) - 1 - i
    k = c.split("_north")[0] if c not in P.CLASS else c
    name = P.CLASS_NAME.get(k, k) + (", north of 19.1° S" if c != k else "")
    ax.text(-0.6, y, name[0].upper() + name[1:], ha="right", va="center", fontsize=6, zorder=6)
    for j, r in enumerate(n[n.cls == c].itertuples()):
        x = 2.0 * j
        M.beach(ax, x, y, 0.35 + 0.5 * r.weight, (r.strike, r.dip, r.rake), P.CLASS_COLOR.get(k, "0.4"), alpha=0.9)
        ax.text(x + 0.5, y, f"{r.kind}, {r.weight:.2f}\n{r.strike:.0f} / {r.dip:.0f} / {r.rake:.0f}", va="center", fontsize=5.5, zorder=6)
ax.set(xlim=(-4.2, 3.6), ylim=(-0.6, len(cls) - 0.4), aspect="equal")
ax.axis("off")
P.save(fig, "stats", "npd_balls")
