"""Class shares given to the events without a usable depth (D-CLS-06), per slab-top range, latitude band and magnitude
range, with the number of classified events behind each share (topic 19 L: psha9 catalog/class_figs.py fig_shares on
cat-17; Pablo, 1 Dec: redrawn in the house style from class_shares.csv of the classified catalogue of config/fig.yaml:
panel tags, capitalised labels, the legend in the house box, the note in the caption). A star marks a share borrowed
from the neighbouring magnitude bin (fewer events than the bin needs)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P

sys.path.insert(0, str(Path(__file__).parents[1]))
import style  # noqa: E402
from style import BOX, box  # noqa: E402

RUN = P.run("classes")
tab = pd.read_csv(RUN / "class_shares.csv").fillna({"borrowed": ""})
c = pd.read_csv(RUN / "catalog.csv", low_memory=False, usecols=["rule", "mw"])
nd = int(((c.rule == "nodepth_share") & (c.mw >= 4.45)).sum())
F = [("interface", "Interface", P.FAMILY_COLOR["interface"]), ("inslab", "In-slab", P.FAMILY_COLOR["in-slab"]),
     ("crustal", "Crustal", P.FAMILY_COLOR["crustal"])]
style.apply()
fig, ax = plt.subplots(1, tab.slab_top.nunique(), figsize=(6.9, 2.9), sharey=True, layout="constrained")
for a, (top, t) in zip(ax, tab.groupby("slab_top", sort=False)):
    P.darkgrid(a)
    t = t.reset_index(drop=True)
    y, left = np.arange(len(t))[::-1], np.zeros(len(t))
    for f, lab, col in F:
        a.barh(y, t[f].fillna(0), left=left, color=col, height=0.72, label=lab, zorder=3)
        left += t[f].fillna(0).to_numpy()
    for yy, r in zip(y, t.itertuples()):
        a.text(1.02, yy, f"{r.n_used:,}{'*' if r.borrowed else ''}", va="center", fontsize=5.5)
    a.set_yticks(y, t.lat + ", " + t.mag.str.replace("Mw", "$M_\\mathrm{w}$"), fontsize=5.5)
    a.set(xlim=(0, 1.18), xticks=[0, 0.25, 0.5, 0.75, 1.0], xlabel="Share")
    a.tick_params(length=0)
    a.text(0.0, 1.015, f"Slab top {top}", transform=a.transAxes, fontsize=6.5, va="bottom")
box(fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=3, fontsize=6, **BOX))
P.save(fig, "catalog", "class_shares")
print(f"{RUN.name}: {nd:,} events of Mw ≥ 4.5 take the shares; bins with a borrowed share {int((tab.borrowed != '').sum())} of {len(tab)}")
