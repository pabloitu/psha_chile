# One LOFS panel of mf_arc, curve by curve (psi 0.8, Le2010, 15 km, jump 15 km + Coulomb), cr-09. Trial, not used.
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from psha9.crustal import common as C, faults as F, join as J
from psha9.crustal.figs import Run, old_events, pos, darkgrid

OUT = Path(__file__).parent
R = Run(C.ROOT / "runs/crustal/cr-09")
z = np.load(R.tab / "mf_rates.npz", allow_pickle=True)
m = C.CENTRES
fit = R.ft[("lofs", "taper")]
obs = J.observed(R.d, "lofs", R.b["lofs"], R.T)[0]
old = old_events(R, "lofs", R.b["lofs"], m)
nf = len(z["lofs_fid"])
sA = R.srcs["A"]
inreg = J.unit_masks(sA)["lofs"] & ~sA.fid.isin(set(z["lofs_fid"])).to_numpy()
j = [i for i, (p, zz, k) in enumerate(F.BR) if p == 0.8]
oth = J.on_centres(R.rates["A"][inreg][:, j].mean(axis=1).sum(axis=0))
bg = J.model_bg(fit, None, "lofs")
fig, axs = plt.subplots(1, 2, figsize=(13, 5.6), layout="constrained", sharey=True)
for ax, name, lab in zip(axs, ("LOFS_z15_psi0.8_Le2010_j15c", "U3_z15_psi0.8_Le2010"), ("SHERIFS (mean of 5 runs)", "UCERF3-form inversion")):
    a = z[name]
    single = J.on_centres(a[:nf].sum(axis=0))
    linked = J.on_centres(a[nf:].sum(axis=0))
    ax.plot(m, pos(fit), color="0.55", lw=3, label="1. catalogue fit of the region (grey)", zorder=2)
    ax.plot(m, pos(bg), color="gold", lw=2.5, label="2. background in the files: the fit cut at Mw 6", zorder=3)
    ax.plot(m, pos(single), color="tab:orange", lw=1.8, label="3. LOFS traces as single sources (SHERIFS/inversion rates)", zorder=4)
    ax.plot(m, pos(linked), color="tab:red", lw=1.8, ls="--", label="4. LOFS linked ruptures (multi-fault source)", zorder=4)
    ax.plot(m, pos(oth), color="tab:green", lw=1.5, ls=":", label="5. the 22 other arc faults inside the region (0.5 mm/yr, single sources)", zorder=4)
    ax.plot(m, pos(bg + single + linked + oth), color="k", lw=1.2, label="6. total = 2 + 3 + 4 + 5", zorder=5)
    ax.plot(m, pos(obs), "o", ms=6, color="steelblue", mec="black", mew=0.4, zorder=7, label="observed, inside the table")
    ax.plot(m, pos(old), "D", ms=6, mfc="white", mec="darkred", mew=1.2, zorder=7, label="Mw ≥ 7 since 1905 (≥ 7.5 since 1830)")
    ax.set_yscale("log"); ax.set_xlim(5, 8.3); ax.set_ylim(1e-5, 1)
    ax.set_xlabel("Mw (0.1 bins)"); ax.set_title(f"{lab}: ψ 0.8, Le2010, 15 km, jump 15 km with the Coulomb filter", fontsize=10)
    darkgrid(ax)
    n6 = lambda v: v[m >= 5.95].sum()
    ax.text(0.02, 0.03, f"N(≥ 6)/yr: fit {n6(fit):.3f}, single {n6(single):.3f}, linked {n6(linked):.4f}, other {n6(oth):.3f}; top single {m[single > 0].max():.1f}, top linked {m[linked > 0].max():.1f}",
            transform=ax.transAxes, fontsize=8)
axs[0].set_ylabel("events per year in the bin")
axs[0].legend(fontsize=7.5, loc="upper right")
fig.suptitle("LOFS region, cr-09: the curves of mf_arc one by one", x=0.01, ha="left")
fig.savefig(OUT / "lofs_curves.png", dpi=150)
