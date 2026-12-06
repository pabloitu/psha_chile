"""Trial, not used by the pipeline: figure for decision d of brief STATS_01 (Q-52). Left: b and N(>= 7) of the tapered
fit with the bins above Mmax kept in the likelihood, against the fit of the run (left out). Middle and right: the
large-event check at Mw >= 7 and 8 with a 5-95 % and a 2.5-97.5 % band (cluster dispersion).

Usage: python trials/stats_a_e/fig_d.py runs/stats/stats-01   (after alt.py)
"""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import alt
from psha9.stats import figs as FG
from psha9.stats import gr as G
from psha9.stats import run as R

if __name__ == "__main__":
    run = R.ROOT / sys.argv[1]
    x = pd.read_csv(alt.HERE / "d_likelihood.csv")
    ref = pd.read_csv(run / "fits.csv")
    ref = ref[ref["shape"] == "taper"].set_index("unit").loc[x.unit]
    lim, _ = R.geometry(R.ROOT / "runs/data/data-07")
    U = R.units(lim)
    FG.rc()
    yy = np.arange(len(x))[::-1]
    col = [FG.color(U[u]) for u in x.unit]
    fig, ax = plt.subplots(1, 4, figsize=(6.9, 3.4), sharey=True)
    ax[0].barh(yy, 2 * 1.645 * ref.b_sd.to_numpy(), left=-1.645 * ref.b_sd.to_numpy(), height=0.6, color="0.55", alpha=0.3, lw=0)
    ax[0].scatter(x.b_all - x.b_cut, yy, c=col, s=12, zorder=3)
    ax[0].set(xlim=(-0.2, 0.2), xlabel="Change of b")
    ax[1].barh(yy, ((ref.N7_hi - ref.N7_lo) / ref.N7).to_numpy(), left=(ref.N7_lo / ref.N7).to_numpy(), height=0.6, color="0.55", alpha=0.3, lw=0)
    ax[1].scatter(x.N7_all / x.N7_cut, yy, c=col, s=12, zorder=3)
    ax[1].set(xlim=(0.5, 1.5), xlabel=r"$N(M_\mathrm{w} \geq 7)$, ratio")
    for a, M in zip(ax[2:], (7, 8)):
        for y, r, c in zip(yy, x.itertuples(), col):
            e, o, phi = getattr(r, f"exp{M}"), getattr(r, f"obs{M}"), getattr(r, f"phi{M}")
            if e < 0.05 and o == 0:
                continue
            for q, lw, al in (((0.025, 0.975), 3, 0.3), ((0.05, 0.95), 3, 0.6)):
                lo, hi = G.band(e, phi, q)
                a.plot([lo, hi], [y, y], color="0.45", lw=lw, solid_capstyle="butt", alpha=al)
            lo, hi = G.band(e, phi)
            a.plot(e, y, "|", color="0.15", ms=7, mew=1)
            a.plot(o, y, "o", color=c, ms=4, mec="k" if not lo - 0.5 <= o <= hi + 0.5 else "none", mew=0.9)
        a.set_xscale("symlog", linthresh=1)
        a.set(xlim=(-0.2, 90), xlabel=f"Events of $M_\\mathrm{{w}} \\geq$ {M}")
        a.set_xticks([0, 1, 3, 10, 30], ["0", "1", "3", "10", "30"])
    ax[0].set_yticks(yy, [n[0].upper() + n[1:] for n in x.name])
    for a in ax:
        a.tick_params(labelsize=6)
        a.xaxis.label.set_size(6.5)
    h = [plt.Rectangle((0, 0), 1, 1, color="0.55", alpha=0.3, lw=0), plt.Line2D([], [], ls="", marker="o", color="0.4", ms=3.5),
         plt.Line2D([], [], ls="", marker="|", color="0.15", ms=7, mew=1), plt.Line2D([], [], color="0.45", lw=3, alpha=0.6),
         plt.Line2D([], [], color="0.45", lw=3, alpha=0.3), plt.Line2D([], [], ls="", marker="o", color="0.4", ms=4, mec="k", mew=0.9)]
    l = ["5–95 % of the bootstrap", "Bins above $M_\\mathrm{max}$ kept", "Fitted number", "5–95 % band", "2.5–97.5 % band", "Observed, outside 5–95 %"]
    fig.tight_layout(rect=(0, 0.09, 1, 1), pad=0.4)
    fig.legend(h, l, loc="lower center", ncol=6, fontsize=5.8, frameon=False, columnspacing=1.0)
    FG.save(fig, alt.HERE / "d_likelihood.png")
    print((x.b_all - x.b_cut).abs().max(), (x.N7_all / x.N7_cut - 1).abs().max(), (x.N5_all / x.N5_cut - 1).abs().max())
