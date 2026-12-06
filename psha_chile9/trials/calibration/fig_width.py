"""Trial, not used (CAT_04 item a): what the band width changes, in one figure."""
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import common as K
from psha9.catalog import figs  # noqa: F401

O = K.OUT
xs = [10, 12.5, 15]
W = pd.read_csv(O / "withheld_scores.csv")
H = pd.read_csv(O / "rh_check.csv")
F = pd.read_csv(O / "crustal_fractions.csv")
Rf = pd.concat([pd.read_csv(O / f"refit_w{x:g}.csv") for x in xs])
fig, ax = plt.subplots(1, 4, figsize=(12, 2.9))
a = W[W.block == "all"].set_index("setting")
ax[0].plot(xs, [a.brier[f"w{x:g}"] for x in xs], "ko-", ms=3, label="width")
ax[0].axhline(a.brier["constant"], color="k", ls=":", lw=0.7, label="one constant weight")
ax[0].set(xlabel="band half-width (km)", ylabel="Brier score, mechanism withheld", xticks=xs, title="a. withheld mechanisms (1 490)")
ax[0].legend(frameon=False, fontsize=6)
h = H[H["class"] == "interface"].set_index("setting")
ax[1].plot(xs, [h.ours_sum[f"w{x:g}"] / h.ours_on_rh_depths_sum[f"w{x:g}"] for x in xs], "o-", color="#c0141c", ms=3,
           label="our depths / Riedel-Hornig depths, same rule")
ax[1].plot(xs, [a.sum_ratio[f"w{x:g}"] for x in xs], "o-", color="#4682b4", ms=3, label="summed weight / interface-like thrusts")
ax[1].axhline(1, color="k", ls=":", lw=0.7)
ax[1].set(xlabel="band half-width (km)", ylabel="interface total, ratio", xticks=xs, title="b. interface totals")
ax[1].legend(frameon=False, fontsize=6)
f = F.set_index("setting")
ax[2].plot(xs, [f.forearc_crustal[f"w{x:g}"] for x in xs], "o-", color="#ffb000", ms=3, label="crustal (forearc)")
ax[2].plot(xs, [f.forearc_interface[f"w{x:g}"] / 10 for x in xs], "o-", color="#2166ac", ms=3, label="interface / 10")
ax[2].set(xlabel="band half-width (km)", ylabel="summed weight, Mw ≥ 4.5, slab top ≤ 60 km", xticks=xs, title="c. forearc over the shallow slab")
ax[2].legend(frameon=False, fontsize=6)
r = Rf.pivot(index="unit", columns="setting", values="N5")
for u, col in (("interface", "#2166ac"), ("intraslab_shallow", "#f0505a"), ("forearc", "#ffb000"), ("crustal", "#8c6d1f")):
    ax[3].plot(xs, [r.loc[u, f"w{x:g}"] / r.loc[u, "w15"] for x in xs], "o-", color=col, ms=3, label=u.replace("_", " "))
ax[3].axhline(1, color="k", ls=":", lw=0.7)
ax[3].set(xlabel="band half-width (km)", ylabel="rate above Mw 5.0, ratio to ± 15 km", xticks=xs, title="d. fits")
ax[3].legend(frameon=False, fontsize=6)
fig.tight_layout()
fig.savefig(O / "fig_width.png", dpi=200, bbox_inches="tight")
