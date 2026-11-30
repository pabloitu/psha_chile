"""Where the depths come from, by period, and how a depth with its error becomes class weights (topic 17 K of the
audit: the 16 Nov deck figure fig_depth on cat-23, the right panel as redrawn in the audit, depth_weight.py).
Left: share of the events of Mw >= 4.5 whose depth comes from the catalogue that locates them, from another catalogue,
from the class in the literature (assigned), or none. Writes figures/out/catalog/depth_sources.png."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from depth_weight import panel  # noqa: E402

from psha9.common import plots as P  # noqa: E402

PER = ["before 1904", "1904–1963", "1964–1981", "1982–2026"]
COLS = {"from the catalogue that locates it": "#2166ac", "from another catalogue": "#74add1",
        "from the class in the literature": "#c9a227", "none": "0.82"}

P.apply(12)
c = P.events(4.5)
c["per"] = np.select([c.yr < 1904, c.yr < 1964, c.yr < 1982], PER[:3], PER[3])
c["k"] = np.select([(c.depth_kind == "measured") & (c.depth_src == c.loc_src), c.depth_kind == "measured", c.depth_kind == "assigned"],
                   list(COLS)[:3], "none")
t = pd.crosstab(c.per, c.k).reindex(PER)
print(t)
fig, ax = plt.subplots(1, 2, figsize=(13.5, 4.6), gridspec_kw=dict(wspace=0.35, width_ratios=[1.25, 1]))
a = ax[0]
y, left = np.arange(len(t))[::-1], np.zeros(len(t))
n = t.sum(1).to_numpy()
for k, col in COLS.items():
    v = t.get(k, pd.Series(0, index=t.index)).to_numpy() / n * 100
    a.barh(y, v, left=left, color=col, height=0.6, label=k)
    left += v
a.set_yticks(y, [f"{p}\n{int(q):,} events".replace(",", " ") for p, q in zip(t.index, n)])
a.set_xlim(0, 100)
a.set_xlabel("share of the events of Mw ≥ 4.5 (%)")
a.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=9.5, title="depth", title_fontsize=10)
panel(ax[1])
P.save(fig, "catalog", "depth_sources")
