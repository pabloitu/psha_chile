"""Trial, not used by the pipeline (Brief IF_08, Pablo 5 Dec). The frequency-magnitude distributions of the master
segments with their own fits (ownfits.py), panels of figure 28 of the paper (psha9.stats.figs.fmd unchanged): top row
the fit on the margin's completeness table, bottom row the fit on the automatic table of each unit; units north to
south; the band is the fit's own whole-sequence bootstrap (2000 replicates); the completeness years are those of the
table the fit used.

Usage: python trials/master_segments/fmd_own.py (after ownfits.py)
"""
import re
import sys
from pathlib import Path

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parents[1] / "figures" / "stats"))
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import FG

UN = ["seg7", "seg6", "n255", "s255", "m23", "seg1"]
ROW = {"margin": "margin's table", "auto": "automatic table per unit"}
Z = np.load(TD / "own_boot.npz")
X = pd.read_csv(TD / "own_units.csv").set_index(["table", "unit"])
S = dict(cls="interface", family="interface", name="interface")


def fit(tb, u):
    b, rate, corner, m_lo, mmax = Z[f"{tb}|{u}|fit"]
    return dict(shape="taper", b=float(b), rate=float(rate), corner=float(corner), m_lo=float(m_lo), mmax=float(mmax), cnt=Z[f"{tb}|{u}|cnt"],
                T=Z[f"{tb}|{u}|T"], bb=Z[f"{tb}|{u}|bb"], rr=Z[f"{tb}|{u}|rr"])


FG.rc()
fig = plt.figure(figsize=(10.6, 4.3))
gs = matplotlib.gridspec.GridSpec(2, 7, figure=fig, width_ratios=[1] * 6 + [0.62], wspace=0.08, hspace=0.12, left=0.05, right=0.995, top=0.99, bottom=0.105)
for j, tb in enumerate(ROW):
    for k, u in enumerate(UN):
        a = fig.add_subplot(gs[j, k])
        t = [(float(m), int(y)) for m, y in re.findall(r"([\d.]+) from (\d+)", X.loc[(tb, u), "completeness"])]
        FG.fmd(a, None, u, S, fit(tb, u), t, (4.9, 9.85), fs=5.8, name=X.loc[(tb, u), "limits"] + "° S")
        a.set(ylim=FG.SEG_YLIM, xticks=[5, 6, 7, 8, 9])
        a.tick_params(labelleft=not k, labelbottom=j == 1)
        if not k:
            a.set_ylabel(f"Annual rate, {ROW[tb]}", fontsize=6.5)
        if j:
            a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
lg = fig.add_subplot(gs[:, 6])
lg.axis("off")
h, l, kw = FG.handles(S)
lg.legend(h, l, loc="center left", fontsize=6, frameon=False, handlelength=2.6, borderaxespad=0.0, **kw)
fig.savefig(TD / "fmd_own.png", dpi=300, bbox_inches="tight")
print(TD / "fmd_own.png")
