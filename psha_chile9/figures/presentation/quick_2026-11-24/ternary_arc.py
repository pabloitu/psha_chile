"""36AK for the slides: the Frohlich ternary of the intra-arc class only (stats-06 mech_events and npd), larger fonts.
Run from psha_chile9/figures/stats with PYTHONPATH=../../src in the psha9 environment; argv[1] = output folder."""
import sys
sys.path.insert(0, "/data/PyCharmProjects/psha_chile/psha_chile9/figures/stats")
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import PF, ST
from psha9.stats import mech as M
from psha9.stats.planes_figs import CLASS, CORNER

OUT = Path(sys.argv[1])
CLS = sys.argv[2] if len(sys.argv) > 2 else "arc"

PF.rc()
ev = pd.read_csv(ST / "mech_events.csv", low_memory=False)
npd = pd.read_csv(ST / "npd.csv")
q = ev[ev.inside & (ev.cls == CLS)].sort_values("mw")
name, colour = CLASS[CLS]
fig, ax = plt.subplots(figsize=(4.2, 4.0))
ax.set_aspect("equal")
ax.axis("off")
ax.set_xlim(-1.5, 1.5)
ax.set_ylim(-0.95, 1.75)
g = np.linspace(0, np.pi / 2, 100)
for i, k in enumerate(M.TYPES[:3]):
    lim = M.P["limits"][k]
    pl = np.zeros((g.size, 3))
    pl[:, i] = lim
    pl[:, [j for j in range(3) if j != i]] = np.degrees(np.arcsin(np.cos(np.radians(lim)) * np.c_[np.cos(g), np.sin(g)]))
    ax.plot(*M.ternary(pl), color="0.75", lw=0.7, zorder=1)
tri = np.array([CORNER["normal"], CORNER["reverse"], CORNER["strike-slip"], CORNER["normal"]])
ax.plot(*tri.T, color="0.4", lw=0.8, zorder=1)
ax.scatter(q.x, q.y, s=(q.mw - 4.2) ** 3 * 4, color=colour, alpha=0.2 + 0.5 * q.w, edgecolor="white", lw=0.3, zorder=2)
r = npd[npd.cls == CLS]
fx, fy = M.ternary(M.plunges(*r[["strike", "dip", "rake"]].to_numpy(float).T))
ax.scatter(fx, fy, marker="*", s=80 + 320 * r.weight, color=colour, edgecolor="0.1", lw=0.7, zorder=3)
for x, y, w in zip(fx, fy, r.weight):
    ax.text(x + 0.14, y - 0.12, f"{w:.2f}", fontsize=9, zorder=4)
for k, (x, y) in CORNER.items():
    ax.text(x, y + (0.17 if k == "strike-slip" else -0.1), k, ha="center", va="bottom" if k == "strike-slip" else "top",
            fontsize=9, color="0.35")
ax.text(-1.45, 1.55, f"{name}\n{q.w.sum():.0f} events by weight", fontsize=10, va="top")
for m in (5, 6, 7):
    ax.scatter([], [], s=(m - 4.2) ** 3 * 4, color="0.5", alpha=0.6, label=f"Mw {m}")
ax.scatter([], [], marker="*", s=120, color="0.7", edgecolor="0.1", lw=0.6, label="table plane\n(type weight)")
ax.legend(loc="upper right", frameon=False, labelspacing=1.0, fontsize=8, bbox_to_anchor=(1.05, 1.0))
fig.tight_layout(pad=0.3)
fig.savefig(OUT / f"36AK_ternary_{CLS}.png", dpi=300)
print(CLS, len(q), q.w.sum())
