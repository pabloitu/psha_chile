"""Trial, not used (CAT_04 item b): the band's end at a slab top of 60 km, sharp or a short fade (55-65 km)."""
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import common as K
from psha9.catalog import figs  # noqa: F401

C = K.C
c, g = K.load()
a = C.classify(g, fade=0.0)[0]
b = C.classify(g, fade=5.0)[0]
k = (g.mw >= 4.45).to_numpy() & g.top.between(50, 70).to_numpy() & g.known.to_numpy()
top = g.top.to_numpy()[k]
e = np.arange(50, 70.1, 1.0)
x = 0.5 * (e[1:] + e[:-1])
wa = [a.w_interface.to_numpy()[k][(top >= lo) & (top < hi)].sum() for lo, hi in zip(e[:-1], e[1:])]
wb = [b.w_interface.to_numpy()[k][(top >= lo) & (top < hi)].sum() for lo, hi in zip(e[:-1], e[1:])]
fig, ax = plt.subplots(1, 2, figsize=(8.5, 2.9))
t = np.linspace(40, 80, 400)
ax[0].plot(t, (t <= 60).astype(float), "k", lw=1.5, label="sharp end at 60 km (now)")
ax[0].plot(t, np.clip((65 - t) / 10, 0, 1), color="#4682b4", ls="--", lw=1.5, label="short fade 55–65 km")
ax[0].set(xlabel="Slab2 top at the epicentre (km)", ylabel="band factor on the interface score", ylim=(-0.05, 1.1))
ax[0].legend(frameon=False, fontsize=7, loc="lower left")
ax[1].bar(x - 0.22, wa, 0.44, color="k", label="sharp")
ax[1].bar(x + 0.22, wb, 0.44, color="#4682b4", label="fade")
ax[1].set(xlabel="Slab2 top at the epicentre (km)", ylabel="summed interface weight, Mw ≥ 4.5")
ax[1].legend(frameon=False, fontsize=7)
fig.tight_layout()
fig.savefig(K.OUT / "fig_end60.png", dpi=200, bbox_inches="tight")
m = (g.mw >= 4.45).to_numpy()
print("interface weight Mw>=4.5: sharp", a.w_interface[m].sum().round(1), "fade", b.w_interface[m].sum().round(1))
print("events with top 55-65 km, Mw>=4.5:", int((m & g.top.between(55, 65).to_numpy()).sum()))
print("events whose interface weight changes by >= 0.1:", int((m & (np.abs(a.w_interface - b.w_interface) >= 0.1).to_numpy()).sum()))
R = pd.concat([pd.read_csv(f"refit_{s}.csv") for s in ("w15", "w15_fade")]).pivot(index="unit", columns="setting", values=["N5", "N7"]).round(3)
print(R.loc[["interface", "seg1", "seg2", "seg3", "seg4", "intraslab_shallow", "intraslab_intermediate", "forearc"]].to_string())
