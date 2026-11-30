"""Declustered rates per unit against the full catalogue, slide 16:9 (topic 29 B: the 16 Nov deck figure fig_decluster
redrawn on the STATS run): N(>= 5) and N(>= 7) of the tapered fit on each declustered catalogue over the full
catalogue's, for the margin, the seven segments and the classes. The deck had the psha_chile8 GK and NN families;
the run's four methods are drawn, the two GK window variants as small marks beside Gardner-Knopoff."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import ST, save

from psha9.common import plots as P

UNITS = ["interface"] + [f"seg{i}" for i in range(1, 8)] + ["intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc",
                                                             "backarc", "patagonia"]
METH = {"gk": ("Gardner–Knopoff", "#c9a227", 9, 0.18), "gk_gruenthal": ("GK, Grünthal window", "#c9a227", 5, 0.18),
        "gk_uhrhammer": ("GK, Uhrhammer window", "#c9a227", 5, 0.18), "nn": ("Nearest neighbour", "#6a3d9a", 9, -0.18)}
MK = {"gk_gruenthal": "<", "gk_uhrhammer": ">"}

P.apply(16)
x = pd.read_csv(ST / "declustered_compare.csv").set_index(["method", "unit"])
name = {u: n for (m, u), n in x.name.items() if m == "full"}
y = np.arange(len(UNITS))[::-1]
fig, ax = plt.subplots(1, 2, figsize=(12.5, 6.2), sharey=True, gridspec_kw=dict(wspace=0.08))
for a, col in zip(ax, ("r_N5", "r_N7")):
    for m, (lab, c, ms, dy) in METH.items():
        v = x.loc[m].reindex(UNITS)[col]
        a.plot(v, y + dy, MK.get(m, "o"), ms=ms, color=c, mew=0, label=lab, zorder=3 if ms > 5 else 2)
    a.axvline(1, color="0.3", lw=0.8)
    a.set_xlim(0, 2.0)
    a.set_xlabel(f"N(Mw ≥ {col[-1]}) declustered / full catalogue")
    P.darkgrid(a)
ax[0].set_yticks(y, [name[u][0].upper() + name[u][1:] for u in UNITS])
ax[1].legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=11, frameon=False)
save(fig, "declustered_rates.png")
