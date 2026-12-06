"""Single faults in the Liquiñe–Ofqui region per fault database (block C item 15, 56 BN; analysis, B restricted):
cumulative rates of the regional fit, the observed rates inside the fit table, and the single faults of the region as
the epistemic band of their branches (Mmax pad 0, 0.2, 0.4 on Leonard x psi 0.6, 0.8, 1 x six MFD shapes) with the
mean, the darker band the three couplings at pad 0, and faults plus the background cut at Mw 6."""
import pickle

import matplotlib.pyplot as plt
import numpy as np

import cr_common as K
from cr_common import ARC, M, P, cum, cumf, pos

F, J = K.F, K.J
DBS = ("A", "B", "Bmm")
PADS = (0.0, 0.2, 0.4)
CA = K.CACHE.with_name(f"single_{K.RUN.name}.pkl")
L = K.lofs()
fit, obs, te, ev = L["fit"], L["obs"], L["te"], L["events"]
n7 = ev[(ev.mw >= 6.95) & (ev.t >= 1905)].w.sum() / (te - 1905)
if CA.exists():
    B = pickle.load(open(CA, "rb"))
else:
    B = {}
    for db in DBS:
        for pad in PADS:
            s, rr = F.load(db, pad=pad)
            k = J.unit_masks(s)["lofs"]
            B[(db, pad)] = np.array([J.on_centres(r) for r in rr[k].sum(axis=0)])
    pickle.dump(B, open(CA, "wb"))
name = {db: K.C.FM[db]["name"] for db in DBS}
psi = np.array([p for p, z, k in F.BR])
bg = J.model_bg(fit, None, "lofs")
mf = M >= 5.95
col = P.SERIES[1]
P.apply()
fig, axs = plt.subplots(1, 3, figsize=(6.9, 2.8), sharey=True, layout="constrained")
for ax, db, tg in zip(axs, DBS, "abc"):
    al = np.concatenate([B[(db, p)] for p in PADS])
    fs = np.array([cumf(v) for v in al])
    ax.fill_between(M[mf], np.fmax(fs.min(0), 1e-7)[mf], pos(fs.max(0))[mf], color=col, alpha=0.2, lw=0, zorder=3)
    ps = np.array([cumf(B[(db, 0.0)][psi == p].mean(0)) for p in K.C.FM["psi"]])
    ax.fill_between(M[mf], np.fmax(ps.min(0), 1e-7)[mf], pos(ps.max(0))[mf], color=col, alpha=0.45, lw=0, zorder=4)
    ax.plot(M[mf], pos(cumf(al.mean(0)))[mf], color=col, lw=1.4, zorder=6)
    ax.plot(M, pos(cum(al.mean(0) + bg)), color="k", lw=1.1, zorder=7)
    ax.plot(M, pos(cum(fit)), ":", color=ARC, lw=1.0, zorder=5)
    k = obs > 0
    ax.plot(M[k], cum(obs)[k], "o", ms=2.8, color=ARC, mec="white", mew=0.3, zorder=8)
    ax.plot(7.0, n7, "D", ms=3.2, mfc="white", mec="#c0141c", mew=0.8, zorder=8)
    ax.text(0.96, 0.96, f"{tg}  {name[db]}", transform=ax.transAxes, ha="right", va="top", fontsize=6.5)
    P.darkgrid(ax)
    ax.set(yscale="log", ylim=(1e-5, 2), xlim=(4.9, 8.3), xlabel=r"$M_\mathrm{w}$")
    print(db, "N(>=6) faults", [round(J.nge(v, 6.0), 3) for v in (al.min(0), al.mean(0), al.max(0))], "fit", round(J.nge(fit, 6.0), 3))
axs[0].set_ylabel(r"Events per year, $\geq M_\mathrm{w}$")
h = [plt.Rectangle((0, 0), 1, 1, color=col, alpha=0.2, lw=0), plt.Rectangle((0, 0), 1, 1, color=col, alpha=0.45, lw=0),
     plt.Line2D([], [], color=col, lw=1.4), plt.Line2D([], [], color="k", lw=1.1), plt.Line2D([], [], color=ARC, ls=":", lw=1.0),
     plt.Line2D([], [], ls="", marker="o", ms=4, color=ARC, mec="white"), plt.Line2D([], [], ls="", marker="D", ms=4, mfc="white", mec="#c0141c")]
lab = ["Faults, all branches", "Faults, ψ 0.6–1", "Faults, mean", "Faults and background", "Catalogue fit", "Observed",
       "Mw ≥ 7 since 1905, with 1927 (not in the fit)"]
fig.legend(h, lab, loc="outside lower center", ncol=4, fontsize=6.5, frameon=False)
print(P.save(fig, "crustal", "lofs_single"))
