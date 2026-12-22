"""The source catalogues through time: one lane per source in the order and colours of the maps (sources_maps.py),
every event in the box coloured by the largest magnitude the source gives (the time axis stretched towards the
present), with the period limits of the rules figure as thin lines, their years above the axes: Cabello before, the old period,
the Mw of 1976, the network year and the end of Potin (the CSN lane changes source there). Ported from psha_chile8
catalog/sources_figs.py (time lanes); Pablo, 18 Dec (FIG_C): same panels as the maps, period limits marked, the
magnitude legend in the house box inside the axes (over the empty years before 1900)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.transforms import blended_transform_factory as blend

sys.path.insert(0, str(Path(__file__).parent))
from sources_maps import BUILD, FZ, LET, NAME, RUN, handles, load, size  # noqa: E402

from psha9.common import plots as P  # noqa: E402

sys.path.insert(0, str(Path(__file__).parents[1]))
import style  # noqa: E402
from style import BOX, box  # noqa: E402

style.apply()
d, cut = load()
L = FZ["locate"]
# limit, label, offset of the label from its line (pt; 1976 and 1982 lie close: moved apart, joined by an elbow)
lim = [(L["hist_before"], f"{L['hist_before']}", 0), (L["old_before"], f"{L['old_before']}", -4),
       (FZ["magnitude"]["pre76"], f"{FZ['magnitude']['pre76']}", -4), (L["network"]["from"], f"{L['network']['from']}", 4),
       (cut.year + (cut.dayofyear - 0.5) / 365.25, f"{cut:%b %Y}", 0)]
fig, ax = plt.subplots(figsize=(6.9, 3.0), layout="constrained")
P.darkgrid(ax, minor=False)
for i, s in enumerate(RUN):
    ev = d[s]
    x = (ev.t.dt.year + (ev.t.dt.day_of_year - 0.5) / 365.25).fillna(ev.year + 0.5)
    y = i + np.random.default_rng(0).uniform(-0.32, 0.32, len(ev))
    ax.scatter(x, y, s=size(ev.m), c=ev.b.map(P.BAND), alpha=0.55, edgecolors="none", rasterized=True, zorder=3)
for x, t, dx in lim:
    ax.axvline(x, color="0.35", lw=0.5, ls=(0, (3, 2)), zorder=2)
    ax.annotate(t, (x, 1.0), xycoords=blend(ax.transData, ax.transAxes), xytext=(dx, 4), textcoords="offset points", va="bottom",
                ha="center" if dx == 0 else ("right" if dx < 0 else "left"), fontsize=5.5, color="0.3",
                arrowprops=None if dx == 0 else dict(arrowstyle="-", color="0.35", lw=0.5, shrinkA=0, shrinkB=1,
                                                     connectionstyle="angle,angleA=0,angleB=90,rad=0"))
ax.set_yticks(range(len(RUN)), [NAME[s] for s in RUN])
for i in range(len(RUN)):
    ax.text(-0.225, i, LET[i], transform=blend(ax.transAxes, ax.transData), ha="left", va="center", fontweight="bold")
ax.set_ylim(len(RUN) - 0.5, -0.6)
ax.spines["top"].set_visible(False)
ax.set_xlim(1500, 2027)
ax.set_xscale("function", functions=(lambda x: np.sign(x - 1500) * np.abs(x - 1500) ** 3, lambda x: 1500 + np.sign(x) * np.abs(x) ** (1 / 3)))
ax.set_xticks([1500, 1700, 1800, 1850, 1900, 1950, 2000, 2025])
ax.set_xlabel("Year")
box(ax.legend(handles=handles(), loc="upper left", bbox_to_anchor=(0.01, 0.985), ncol=5, columnspacing=1.2, title="Magnitude",
              fontsize=6, title_fontsize=6, **BOX))
P.save(fig, "catalog", "sources_time")
print(f"{BUILD.name}: {len(RUN)} panels, {sum(len(v) for v in d.values()):,} prime events, "
      f"{int(min(v.year.min() for v in d.values()))}–{int(max(v.year.max() for v in d.values()))}; "
      f"limits {', '.join(t for _, t, _ in lim)}")
