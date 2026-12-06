"""Trial, not used (CAT_04 item d, Q-60): class totals of good-depth events with the depth withheld, by the shares
and by a default depth with a large sigma, against their classes from the real depth."""
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import common as K
from psha9.catalog import figs  # noqa: F401

T = pd.read_csv(K.OUT / "nodepth_trial.csv")
cl = [("interface", "#4682b4"), ("inslab", "#a50f15"), ("crustal", "#ffb000")]
fig, ax = plt.subplots(1, 2, figsize=(9, 2.9))
for a, part in zip(ax, ["slab top <= 60 km", "slab top > 60 km"]):
    q = T[T.events == part].set_index("method")
    rows = [("real depth", [q[f"true_{c}"].iloc[0] for c, _ in cl]), ("shares", [q.loc["shares", f"sum_{c}"] for c, _ in cl]),
            ("33 ± 25 km", [q.loc["default 33 ± 25 km", f"sum_{c}"] for c, _ in cl]), ("10 ± 25 km", [q.loc["default 10 ± 25 km", f"sum_{c}"] for c, _ in cl])]
    x = np.arange(len(rows))
    b = np.zeros(len(rows))
    for j, (c, col) in enumerate(cl):
        v = np.array([r[1][j] for r in rows])
        a.bar(x, v, 0.6, bottom=b, color=col, label={"inslab": "in-slab"}.get(c, c))
        b += v
    a.set(xticks=x, xticklabels=[r[0] for r in rows], ylabel="summed weight, Mw ≥ 4.5")
    a.text(0.02, 0.97, part.replace("<=", "≤"), transform=a.transAxes, va="top", fontsize=8)
h, l = ax[1].get_legend_handles_labels()
fig.legend(h, l, frameon=False, fontsize=7, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.06))
fig.tight_layout()
fig.savefig(K.OUT / "fig_nodepth.png", dpi=200, bbox_inches="tight")
