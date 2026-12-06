"""Faults, background and the join per region, database A (block C item 21, 56 BG / BQ; paper): cumulative rates of the
regional fit, the single faults of the region as the band of their branches (psi x six shapes) with the mean, the
background as it goes into the files (cut at Mw 6 where faults are mapped, the join elsewhere), their sum, and the
observed rates inside the fit table (psha9.crustal.figs joins, read only, at page width)."""
import pickle

import matplotlib.pyplot as plt
import numpy as np

import cr_common as K
from cr_common import M, P, cum, cumf, pos

J, C = K.J, K.C
CA = K.CACHE.with_name(f"join_{K.RUN.name}.pkl")
if CA.exists():
    D = pickle.load(open(CA, "rb"))
else:
    from psha9.crustal.figs import Run
    R = Run(K.RUN)
    D = {}
    for c in C.REGIONS:
        fit, (fm, fb) = R.ft[(c, "taper")], R.fc["A"][c]
        D[c] = dict(fit=fit, fm=fm, fb=fb, bg=J.model_bg(fit, fm, c), obs=J.observed(R.d, c, R.b[c], R.T)[0])
    pickle.dump(D, open(CA, "wb"))
UN = {"forearc_inland": "Forearc, inland", "forearc_offshore": "Forearc, offshore", "arc_north": "Arc north of 38° S",
      "lofs": "Arc south of 38° S", "backarc": "Backarc", "patagonia": "Patagonia"}
mf = M >= 5.95
key = (K.RF["psi"], K.RF["scaling"])
L = K.lofs()
z = np.load(K.RUN / "tables" / "mf_rates.npz", allow_pickle=True)
MULTI = {"lofs": {me: {k: v["sys"] + v["oth"] for k, v in L[me].items()} for me in ("sherifs", "u3")},
         "patagonia": {"sherifs": {k: J.on_centres(z[f"FAG_z15_psi{k[0]:g}_{k[1]}"].sum(axis=0)) for k in L["sherifs"]}}}
BGM = {"lofs": L["sherifs"][key]["bg"], "patagonia": J.model_bg(D["patagonia"]["fit"], None, "patagonia", 6.0)}
P.apply()
fig, axs = plt.subplots(2, 3, figsize=(6.9, 4.6), sharex=True, sharey=True, layout="constrained")
for ax, (c, q), tg in zip(axs.ravel(), D.items(), "abcdef"):
    cc = P.CLASS_COLOR[C.unit_class(c)]
    bg, tot = q["bg"], None
    if c in MULTI:
        for me, br in MULTI[c].items():
            fs = np.array([cumf(v) for v in br.values()])
            ax.fill_between(M[mf], np.fmax(fs.min(0), 1e-7)[mf], pos(fs.max(0))[mf], color=K.LIGHT[me], alpha=0.55, lw=0, zorder=3)
            ax.plot(M[mf], pos(cumf(br[key]))[mf], color=K.COL[me], lw=1.3, zorder=5)
        bg = BGM[c]
        tot = np.mean([br[key] for br in MULTI[c].values()], axis=0) + bg
    else:
        fs = np.array([cumf(v) for v in q["fb"]])
        if q["fm"].any():
            ax.fill_between(M[mf], np.fmax(fs.min(0), 1e-7)[mf], pos(fs.max(0))[mf], color=P.SERIES[0], alpha=0.3, lw=0, zorder=3)
            ax.plot(M[mf], pos(cumf(q["fm"]))[mf], color=P.SERIES[0], lw=1.3, zorder=5)
        tot = q["bg"] + q["fm"]
    ax.plot(M, pos(cum(q["fit"])), ":", color=cc, lw=1.1, zorder=4)
    ax.plot(M, pos(cumf(bg)), "--", color=cc, lw=1.3, zorder=5)
    ax.plot(M, pos(cum(tot)), color="k", lw=1.1, zorder=6)
    k = q["obs"] > 0
    ax.plot(M[k], cum(q["obs"])[k], "o", ms=2.8, color=cc, mec="white", mew=0.3, zorder=8)
    ax.text(0.96, 0.96, f"{tg}  {UN.get(c, c)}", transform=ax.transAxes, ha="right", va="top", fontsize=6.5)
    P.darkgrid(ax)
    ax.set(yscale="log", ylim=(1e-5, 30), xlim=(4.9, 8.4))
    print(c, "N6 fit", round(J.nge(q["fit"], 6), 4), "faults", round(J.nge(q["fm"], 6), 4))
for ax in axs[:, 0]:
    ax.set_ylabel(r"Events per year, $\geq M_\mathrm{w}$")
for ax in axs[1]:
    ax.set_xlabel(r"$M_\mathrm{w}$")
h = [(plt.Rectangle((0, 0), 1, 1, color=P.SERIES[0], alpha=0.3, lw=0), plt.Line2D([], [], color=P.SERIES[0], lw=1.3)),
     (plt.Rectangle((0, 0), 1, 1, color=K.LIGHT["sherifs"], alpha=0.55, lw=0), plt.Line2D([], [], color=K.COL["sherifs"], lw=1.3)),
     (plt.Rectangle((0, 0), 1, 1, color=K.LIGHT["u3"], alpha=0.55, lw=0), plt.Line2D([], [], color=K.COL["u3"], lw=1.3)),
     plt.Line2D([], [], color="0.3", ls="--", lw=1.3), plt.Line2D([], [], color="k", lw=1.1),
     plt.Line2D([], [], color="0.3", ls=":", lw=1.1), plt.Line2D([], [], ls="", marker="o", ms=4, color="0.3", mec="white")]
fig.legend(h, ["Single faults", "SHERIFS", "Inversion", "Background", "Total", "Catalogue fit", "Observed"], loc="outside lower center", ncol=4, fontsize=6.5, frameon=False)
print(P.save(fig, "crustal", "join_regions"))
