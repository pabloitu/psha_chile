"""Trial, not used (CAT, 3 Dec): draft for FIG of the comparison of the four homogenisations. b (Aki) against the
lowest magnitude fitted (1976 on, 2011 on), each catalogue on its own events, and the change of our margin rates when
each catalogue's Mw is put on our matched events (stats-11 tables held).

Usage: python trials/csn_homogenisation/figs.py   (after compare.py)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "figures/catalog"))
from mw_common import CAB, CAN, COLOR  # noqa: E402
from psha9.common import plots as P  # noqa: E402

CSN = "CSN (MASCSN26 v3)"
COL = {"ours (cat-23)": COLOR["this study"], CAB: COLOR[CAB], CAN: COLOR[CAN], CSN: "#2166ac"}
B = pd.read_csv(H / "b_floor.csv")
E = pd.read_csv(H / "effect.csv")
P.apply(8)
fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.2), layout="constrained")
for a, y0 in zip(ax[:2], (1976, 2011)):
    for name, col in COL.items():
        q = B[(B.catalogue == name) & (B.since == y0)]
        a.plot(q.floor, q.b, color=col, lw=1.5 if name.startswith("ours") else 1.1, label=name)
        a.fill_between(q.floor, q.b * (1 - 1.96 / np.sqrt(q.n)), q.b * (1 + 1.96 / np.sqrt(q.n)), color=col, alpha=0.12, lw=0)
    a.axvspan(4.7, 5.8, color="#f2c14e", alpha=0.3, lw=0, zorder=0)
    a.set(xlabel="lowest magnitude fitted", ylim=(0.6, 1.8), xlim=(4.3, 6.5), title=f"b, {y0}–2026, each on its own events")
ax[0].set_ylabel("b (Aki)")
a = ax[2]
lab = {"all matched": "all", "Mw < 6": "Mw < 6", "Mw >= 6": "Mw ≥ 6"}
names = [CAB, CAN, CSN]
for i, n in enumerate(names):
    for j, (s, sl) in enumerate(lab.items()):
        r = E[(E.catalogue == n) & (E.subset == s)].iloc[0]
        a.barh(i + (j - 1) * 0.27, (r["N8_ratio"] - 1) * 100, height=0.25, color=COL[n], alpha=(1.0, 0.6, 0.3)[j])
        a.text((r["N8_ratio"] - 1) * 100 - 1, i + (j - 1) * 0.27, f"{sl}, b {r.b:.3f}", ha="right", va="center", fontsize=6)
a.set_yticks(range(len(names)), names)
a.invert_yaxis()
a.axvline(0, color="k", lw=0.8)
a.set(xlabel="N(Mw ≥ 8) of our margin fit, change (%)", xlim=(-75, 8), title="their Mw on our matched events (ours: b 0.959)")
P.darkgrid(ax, minor=False)
fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=4)
fig.savefig(H / "compare.png", dpi=180)
print("written")
