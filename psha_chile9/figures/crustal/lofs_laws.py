"""The multi-fault branches of the Liquiñe–Ofqui region per method and scaling law (block C items 30 and 35; CR req. 2),
cumulative: the fault model over the three couplings psi as a band with psi 0.8 as a line, faults plus the
seismicity model, the fit and the observed rates inside the fit table; for SHERIFS with Le2010 the geometry rows (20 km
thickness, jumps 10 and 20 km, no Coulomb filter) as a grey band."""
import matplotlib.pyplot as plt
import numpy as np

import cr_common as K
from cr_common import ARC, COL, LIGHT, M, NAME, P, cum, cumf, pos

L = K.lofs()
fit, obs, te, ev = L["fit"], L["obs"], L["te"], L["events"]
n7 = ev[(ev.mw >= 6.95) & (ev.t >= 1905)].w.sum() / (te - 1905)
LAWS = K.MF["scaling"]
PSI = K.C.FM["psi"]
mf = M >= 5.95
P.apply()
fig, axs = plt.subplots(2, 3, figsize=(6.9, 4.6), sharex=True, sharey=True, layout="constrained")
for i, me in enumerate(("sherifs", "u3")):
    for j, sc in enumerate(LAWS):
        ax = axs[i, j]
        br = {p: L[me][(p, sc)] for p in PSI}
        fs = np.array([cumf(q["sys"] + q["oth"]) for q in br.values()])
        ts = np.array([cum(q["sys"] + q["oth"] + q["bg"]) for q in br.values()])
        r = br[0.8]
        if me == "sherifs" and sc == "Le2010":
            gs = np.array([cumf(q["sys"] + q["oth"]) for q in L["rows"].values()])
            ax.fill_between(M[mf], pos(gs.min(0))[mf], pos(gs.max(0))[mf], color="0.3", alpha=0.18, lw=0, zorder=3)
        ax.fill_between(M[mf], pos(fs.min(0))[mf], pos(fs.max(0))[mf], color=LIGHT[me], alpha=0.6, lw=0, zorder=4)
        ax.plot(M[mf], pos(cumf(r["sys"] + r["oth"]))[mf], color=COL[me], lw=1.4, zorder=6)
        ax.fill_between(M, pos(ts.min(0)), pos(ts.max(0)), color="k", alpha=0.12, lw=0, zorder=3)
        ax.plot(M, pos(cum(r["sys"] + r["oth"] + r["bg"])), color="k", lw=1.1, zorder=7)
        ax.plot(M, pos(cum(fit)), ":", color=ARC, lw=1.0, zorder=5)
        k = obs > 0
        ax.plot(M[k], cum(obs)[k], "o", ms=2.8, color=ARC, mec="white", mew=0.3, zorder=8)
        ax.plot(7.0, n7, "D", ms=3.2, mfc="white", mec="#c0141c", mew=0.8, zorder=8)
        ax.text(0.96, 0.95, f"{NAME[me]}, {sc}", transform=ax.transAxes, ha="right", va="top", fontsize=7)
        P.darkgrid(ax)
        ax.set(yscale="log", ylim=(1e-5, 1), xlim=(4.9, 8.3))
    axs[i, 0].set_ylabel(r"Events per year, $\geq M_\mathrm{w}$")
for ax in axs[1]:
    ax.set_xlabel(r"$M_\mathrm{w}$")
h = [(plt.Rectangle((0, 0), 1, 1, color=LIGHT[me], alpha=0.6, lw=0), plt.Line2D([], [], color=COL[me], lw=1.4)) for me in ("sherifs", "u3")]
h += [(plt.Rectangle((0, 0), 1, 1, color="k", alpha=0.12, lw=0), plt.Line2D([], [], color="k", lw=1.1)),
      plt.Rectangle((0, 0), 1, 1, color="0.3", alpha=0.18, lw=0), plt.Line2D([], [], color=ARC, ls=":", lw=1.0),
      plt.Line2D([], [], ls="", marker="o", ms=4, color=ARC, mec="white"), plt.Line2D([], [], ls="", marker="D", ms=4, mfc="white", mec="#c0141c")]
lab = ["SHERIFS, faults (ψ 0.6–1, line 0.8)", "Inversion, faults (ψ 0.6–1, line 0.8)", "Total", "Geometry rows",
       "Catalogue fit", "Observed", "Mw ≥ 7 since 1905, with 1927 (not in the fit)"]
fig.legend(h, lab, loc="outside lower center", ncol=4, fontsize=6.5, frameon=False)
print(P.save(fig, "crustal", "lofs_laws"))
