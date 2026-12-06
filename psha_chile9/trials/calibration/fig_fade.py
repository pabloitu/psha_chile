"""Trial, not used (CAT_04 item e): the crustal / in-slab boundary at the slab top over the shallow slab: a fade from
20 km above to 20 km below (now), a fade ending at the slab top, or a sharp boundary at the slab top (the depth error
alone spreads it, as over the deeper slab); the near-pass rule of item c in all."""
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import common as K
from psha9.catalog import figs  # noqa: F401

C = K.C
OPT = [("now: fade ± 20 km", [-20.0, 20.0], "#ffb000", "w15_near2"), ("sharp at the slab top", [-0.01, 0.01], "#1a1a1a", "w15_near2_sharp"),
       ("fade ending at the slab top", [-20.0, 0.0], "#8c6d1f", "w15_near2_diff0")]
fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.0))
z = np.linspace(-30, 30, 400)
for lab, diff, col, _ in OPT:
    C.SC["diff"] = diff
    for s, ls in ((0.1, "-"), (10.0, ":")):
        q = C.by_depth(30 + z, np.full(z.size, s), np.full(z.size, 30.0), 15.0, 0.0, np.zeros(z.size))
        ax[0].plot(z, q[:, 2], color=col, ls=ls, lw=1.4, label=lab if s < 1 else None)
ax[0].axvline(0, color="k", lw=0.6)
ax[0].set(xlabel="depth below the slab top (km); solid exact, dotted σ 10 km", ylabel="crustal score\n(mechanism not interface)")
ax[0].legend(frameon=False, fontsize=6, loc="upper right")
R = pd.concat([pd.read_csv(K.OUT / f"refit_{t}.csv") for _, _, _, t in OPT]).pivot(index="unit", columns="setting", values="N5")
units = [("interface", "interface"), ("intraslab_shallow", "in-slab, shallow"), ("forearc", "crustal, forearc")]
x = np.arange(len(units))
for k, (lab, _, col, t) in enumerate(OPT):
    nm = t.replace("_", " ")
    ax[1].bar(x + (k - 1) * 0.27, [R.loc[u, nm] for u, _ in units], 0.27, color=col, label=lab)
ax[1].set(xticks=x, xticklabels=[n for _, n in units], ylabel="N(≥ 5) per year")
ax[1].legend(frameon=False, fontsize=6)
fig.tight_layout()
fig.savefig(K.OUT / "fig_fade.png", dpi=200, bbox_inches="tight")
