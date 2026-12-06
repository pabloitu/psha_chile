"""Trial, not used (CAT_04 item c): what each mechanism range says about the interface, and the fits with the hard
cut at m = 1 against the near-pass rule (reverse mechanisms with 1 < m <= 2 leave the depth's share)."""
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import common as K
from psha9.catalog import figs  # noqa: F401

O = K.OUT
T = pd.read_csv(O / "mech_factor_ranges_type.csv")
T = T[T.depths.str.startswith("best")].reset_index(drop=True)
R = pd.concat([pd.read_csv(O / f"refit_{s}.csv") for s in ("w15", "w15_near2")]).pivot(index="unit", columns="setting")
fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.0))
lab = ["m ≤ 1", "1 < m ≤ 2\nreverse", "1 < m ≤ 2\nother", "m > 2\nreverse", "m > 2\nother"]
col = ["#2166ac", "#2166ac", "#999999", "#999999", "#999999"]
y = T.ratio.to_numpy()
lo, hi = T.p05.to_numpy(), np.minimum(T.p95.to_numpy(), 12)
ax[0].bar(range(5), y, color=col, alpha=0.8)
ax[0].errorbar(range(5), y, yerr=[y - lo, hi - y], fmt="none", ecolor="k", lw=1, capsize=3)
ax[0].axhline(1, color="k", ls=":", lw=0.8)
ax[0].set(xticks=range(5), xticklabels=lab, ylabel="share near the slab top /\nshare beyond the band", yscale="log", ylim=(0.03, 20))
ax[0].tick_params(axis="x", labelsize=7)
units = [("interface", "interface"), ("intraslab_shallow", "in-slab, shallow"), ("intraslab_intermediate", "in-slab, intermediate"),
         ("forearc", "crustal, forearc"), ("crustal", "crustal, all")]
x = np.arange(len(units))
for k, (q, off, c) in enumerate((("N5", -0.18, "#4682b4"), ("N7", 0.18, "#c0141c"))):
    v = [R[q]["w15 near2"][u] / R[q]["w15"][u] for u, _ in units]
    ax[1].bar(x + off, v, 0.36, color=c, label=f"N(≥ {q[1]})")
ax[1].axhline(1, color="k", ls=":", lw=0.8)
ax[1].set(xticks=x, xticklabels=[n for _, n in units], ylabel="rate, near-pass rule / hard cut", ylim=(0.7, 1.15))
ax[1].tick_params(axis="x", labelsize=7, rotation=20)
ax[1].legend(frameon=False, fontsize=7, ncol=2, loc="upper right")
fig.tight_layout()
fig.savefig(O / "fig_mech.png", dpi=200, bbox_inches="tight")
