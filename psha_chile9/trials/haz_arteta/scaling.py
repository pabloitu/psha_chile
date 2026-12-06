"""Trial, not used: Q3. Median PGA (Vs30 800) against distance for Mw 6, 7, 7.5 and 8, vertical strike-slip,
hypocentre 8 km: Arteta et al. 2023 (hypocentral distance) against the four crustal models of the fitted set
(rupture distance; the hypocentre above the rupture centre)."""
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openquake.hazardlib import valid
from openquake.hazardlib.contexts import simple_cmaker

from psha9.common.plots import apply, darkgrid
from psha9.hazard import jobs as J

OUT = J.ROOT / "trials" / "haz_arteta"
G = {"Arteta23": "ArtetaEtAl2023_Vs30", "ASK14": "AbrahamsonEtAl2014", "BSSA14": "BooreEtAl2014",
     "CB14": "CampbellBozorgnia2014", "CY14": "ChiouYoungs2014"}
gs = [valid.gsim(v) for v in G.values()]
R = np.geomspace(1, 300, 60)
M = [6.0, 7.0, 7.5, 8.0]
cm = simple_cmaker(gs, ["PGA"], mags=[f"{m:.2f}" for m in M])
apply(size=9)
fig, axs = plt.subplots(1, len(M), figsize=(12, 3.6), sharey=True, layout="constrained")
for ax, m in zip(axs, M):
    ctx = cm.new_ctx(len(R))
    w = 15.0
    for k, v in dict(mag=m, rrup=R, rjb=R, rx=R, ry0=0.0, rhypo=np.hypot(R, 8.0), rvolc=0.0, hypo_depth=8.0,
                     ztor=0.0, dip=90.0, rake=180.0, width=w, vs30=800.0, vs30measured=True, z1pt0=-999.0,
                     z2pt5=-999.0, sids=np.arange(len(R)), occurrence_rate=1e-3).items():
        if k in ctx.dtype.names:
            ctx[k] = v
    mu = cm.get_mean_stds([ctx])[0][:, 0]
    for (lab, _), y in zip(G.items(), mu):
        ax.plot(R, np.exp(y), lw=2.2 if lab == "Arteta23" else 1.0, color="k" if lab == "Arteta23" else None,
                label=lab)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title(f"Mw {m:g}")
    ax.set_xlabel("distance (km)")
    darkgrid(ax)
axs[0].set_ylabel("median PGA $[g]$")
axs[0].set_ylim(1e-3, 2)
fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncol=5, frameon=False)
fig.savefig(OUT / "scaling.png", dpi=170)
for m in M:
    ctx = cm.new_ctx(3)
    r = np.array([10.0, 50.0, 150.0])
    for k, v in dict(mag=m, rrup=r, rjb=r, rx=r, ry0=0.0, rhypo=np.hypot(r, 8.0), rvolc=0.0, hypo_depth=8.0, ztor=0.0,
                     dip=90.0, rake=180.0, width=15.0, vs30=800.0, vs30measured=True, z1pt0=-999.0, z2pt5=-999.0,
                     sids=np.arange(3), occurrence_rate=1e-3).items():
        if k in ctx.dtype.names:
            ctx[k] = v
    mu = np.exp(cm.get_mean_stds([ctx])[0][:, 0])
    print(f"Mw {m}: Arteta " + " ".join(f"{x:.3f}" for x in mu[0]) + " | fit mean " +
          " ".join(f"{x:.3f}" for x in np.exp(np.log(mu[1:]).mean(0))) + "  (10, 50, 150 km)")
