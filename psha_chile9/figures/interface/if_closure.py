"""Moment closure per interface unit: the seismic moment rate of the tapered maximum-likelihood fit over mu A v, for the
full catalogue and the four declustered catalogues, against the couplings chi 0.7, 0.8 and 0.9 (topic 59 H: psha9
interface/figs.py closure, the IF run's check figure, from tables/closure.csv, at page width in the house style;
units in the house order, full margin then the segments north to south)."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from if_common import IF, UNITS, names

from psha9.common import plots as P

CONV = {"full": "Full catalogue", "gk": "Gardner–Knopoff", "gk_gruenthal": "GK, Grünthal windows", "gk_uhrhammer": "GK, Uhrhammer windows",
        "nn": "Nearest neighbour"}
cl = pd.read_csv(IF / "tables" / "closure.csv")
NAME = names()
P.apply()
fig, ax = plt.subplots(figsize=(6.9, 2.9), layout="constrained")
P.darkgrid(ax)
x = np.arange(len(UNITS))
bw = 0.8 / len(CONV)
for i, (k, lab) in enumerate(CONV.items()):
    v = cl[cl.convention == k].set_index("source").loc[UNITS, "chi_seismic"]
    ax.bar(x + (i - (len(CONV) - 1) / 2) * bw, v, bw * 0.9, color=P.SERIES[i], label=lab, zorder=3)
for c in (0.7, 0.8, 0.9):
    ax.axhline(c, color="k", lw=0.7 if c == 0.8 else 0.5, ls=(0, (4, 2)) if c == 0.8 else (0, (1, 1.5)), zorder=4)
ax.text(len(UNITS) - 0.45, 0.905, "χ 0.7 / 0.8 / 0.9", va="bottom", ha="right", fontsize=6)
ax.set_xticks(x, [NAME[u] for u in UNITS], fontsize=6)
ax.set_xlim(-0.5, len(UNITS) - 0.5)
ax.set_ylabel("Seismic moment rate / $\\mu A v$")
ax.tick_params(length=0)
fig.legend(loc="outside lower center", ncol=5, fontsize=6, frameon=False, handlelength=1.2)
P.save(fig, "interface", "if_closure")
