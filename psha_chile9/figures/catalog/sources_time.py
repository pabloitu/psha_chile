"""The source catalogues through time: one lane per source, every event coloured by the largest magnitude the source
gives (the time axis stretched towards the present). Ported from psha_chile8 catalog/sources_figs.py (time lanes).
Audit note (6 F, Pablo 24 Nov): the x label says "year" only."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from sources_maps import NAME, RUN, handles, load, size  # noqa: E402

from psha9.common import plots as P  # noqa: E402

P.apply()
d = load()
fig, ax = plt.subplots(figsize=(6.9, 3.4), layout="constrained")
P.darkgrid(ax, minor=False)
for i, s in enumerate(RUN):
    ev = d[s]
    t = pd.to_datetime(ev.time, errors="coerce", format="ISO8601")
    x = (t.dt.year + (t.dt.day_of_year - 0.5) / 365.25).fillna(ev.year + 0.5)
    y = i + np.random.default_rng(0).uniform(-0.32, 0.32, len(ev))
    ax.scatter(x, y, s=size(ev.m), c=ev.b.map(P.BAND), alpha=0.55, edgecolors="none", rasterized=True)
ax.set_yticks(range(len(RUN)), [NAME[s] for s in RUN])
ax.invert_yaxis()
ax.set_xlim(1500, 2027)
ax.set_xscale("function", functions=(lambda x: np.sign(x - 1500) * np.abs(x - 1500) ** 3, lambda x: 1500 + np.sign(x) * np.abs(x) ** (1 / 3)))
ax.set_xticks([1500, 1700, 1800, 1850, 1900, 1950, 1975, 2000, 2025])
ax.set_xlabel("year")
fig.legend(handles=handles(), loc="outside lower center", ncol=5, columnspacing=1.0, title="M < 5 as dots", fontsize=6, title_fontsize=6)
P.save(fig, "catalog", "sources_time")
