"""Trial, not used (CAT_04 item a): why the interface band is Slab2 ± 15 km, in three panels."""
import matplotlib
import numpy as np
import pandas as pd
from scipy.stats import norm

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import common as K
from psha9.catalog import figs  # noqa: F401

O = K.OUT
xs = [10, 12.5, 15]
IF, IS, FA = "#4682b4", "#f0505a", "#ffb000"
H = pd.read_csv(O / "rh_check.csv")
h = H[H["class"] == "interface"].set_index("setting")
R = pd.concat([pd.read_csv(O / f"refit_w{x:g}.csv") for x in xs]).pivot(index="unit", columns="setting", values="N5")

fig, ax = plt.subplots(1, 3, figsize=(10, 3.0), gridspec_kw={"width_ratios": [1.1, 1, 1]})
z = np.linspace(-40, 40, 400)
p = norm.pdf(z, 10, 10)
ax[0].axvspan(-15, 15, color=IF, alpha=0.12, lw=0)
ax[0].axvspan(-10, 10, color=IF, alpha=0.18, lw=0)
ax[0].plot(z, p, "k", lw=1.2)
ax[0].fill_between(z, p, where=np.abs(z) <= 15, color=IF, alpha=0.5, lw=0)
ax[0].axvline(0, color="k", lw=0.8)
ax[0].set(xlabel="depth below the Slab2 top (km)", ylabel="probability density", yticks=[], xlim=(-40, 40), ylim=(0, None))
f15, f10 = norm.cdf(15, 10, 10) - norm.cdf(-15, 10, 10), norm.cdf(10, 10, 10) - norm.cdf(-10, 10, 10)

ax[0].text(0.97, 0.95, "a", transform=ax[0].transAxes, va="top", ha="right", fontweight="bold")

ax[1].plot(xs, [h.ours_sum[f"w{x:g}"] / h.ours_on_rh_depths_sum[f"w{x:g}"] for x in xs], "o-", color=IF, ms=4)
ax[1].axhline(1, color="k", ls=":", lw=0.8)
ax[1].set(xlabel="band half-width (km)", ylabel="interface total, our depths\nover Riedel-Hornig depths", xticks=xs, ylim=(0.75, 1.05))
ax[1].text(0.97, 0.95, "b", transform=ax[1].transAxes, va="top", ha="right", fontweight="bold")

for u, col, lab in (("interface", IF, "interface"), ("intraslab_shallow", IS, "in-slab, shallow"), ("forearc", FA, "crustal, forearc")):
    ax[2].plot(xs, [R.loc[u, f"w{x:g}"] / R.loc[u, "w15"] for x in xs], "o-", color=col, ms=4, label=lab)
ax[2].axhline(1, color="k", ls=":", lw=0.8)
ax[2].set(xlabel="band half-width (km)", ylabel="rate above Mw 5.0,\nratio to ± 15 km", xticks=xs)
ax[2].legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=3)
ax[2].text(0.97, 0.95, "c", transform=ax[2].transAxes, va="top", ha="right", fontweight="bold")
fig.tight_layout()
fig.savefig(O / "fig_why15.png", dpi=200, bbox_inches="tight")
