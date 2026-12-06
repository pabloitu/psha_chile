"""Trial, not used by the pipeline: figures for decision a of brief STATS_01 (which completeness table each unit takes).
a_compare.png: b, rate above 5.0 and N(>= 7) of every unit under the three choices, against the bootstrap spread of the
run. a_fmd.png: observed cumulative rates and fitted lines under the three choices.

Usage: python trials/stats_a_e/fig_a.py runs/stats/stats-01
"""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import alt
from psha9.stats import figs as FG
from psha9.stats import gr as G
from psha9.stats import run as R

OPT = [("run", "As now: segments their own, the rest the margin", "#2166ac"), ("margin", "Margin table for every unit", "#e0641e"),
       ("band", "Each event by its latitude band", "#2e8b57")]

if __name__ == "__main__":
    run = R.ROOT / sys.argv[1]
    d, U, te, T, lim = alt.setup(run)
    x, A, B, C = alt.tables(d, U, te, T, lim)
    fits = dict(run=A, margin=B, band=C)
    ref = pd.read_csv(run / "fits.csv")
    ref = ref[ref["shape"] == "taper"].set_index("unit").loc[x.unit]
    FG.rc()
    # dot plot
    yy = np.arange(len(x))[::-1]
    fig, ax = plt.subplots(1, 3, figsize=(6.9, 3.6), sharey=True)
    ax[0].barh(yy, 2 * 1.645 * ref.b_sd, left=ref.b - 1.645 * ref.b_sd, height=0.62, color="0.55", alpha=0.3, lw=0)
    for a, k in zip(ax[1:], ("N5", "N7")):
        a.barh(yy, (ref[k + "_hi"] - ref[k + "_lo"]) / ref[k], left=ref[k + "_lo"] / ref[k], height=0.62, color="0.55", alpha=0.3, lw=0)
        a.axvline(1, color="0.5", lw=0.5)
    for j, (k, lab, col) in enumerate(OPT):
        y = yy + 0.2 * (1 - j)
        ax[0].plot(x["b_" + k], y, "o", ms=3.2, color=col, label=lab)
        ax[1].plot(x["N5_" + k] / x.N5_run, y, "o", ms=3.2, color=col)
        ax[2].plot(x["N7_" + k] / x.N7_run, y, "o", ms=3.2, color=col)
    ax[0].set_yticks(yy, [n[0].upper() + n[1:] for n in x.name])
    ax[0].set_xlabel("b")
    ax[1].set(xlim=(0.5, 1.5), xlabel=r"Rate above $M_\mathrm{w}$ 5.0, over the fit as now")
    ax[2].set(xlim=(0.5, 1.5), xlabel=r"$N(M_\mathrm{w} \geq 7)$, over the fit as now")
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h + [plt.Rectangle((0, 0), 1, 1, color="0.55", alpha=0.3, lw=0)], l + ["5–95 % of the bootstrap, fit as now"], loc="lower center", ncol=2,
               fontsize=6, frameon=False)
    FG.save(fig, alt.HERE / "a_compare.png")
    # frequency-magnitude panels
    us = [u for u in U if "b_from" not in U[u]]
    c = G.centres()
    fig, ax = plt.subplots(3, 3, figsize=(6.9, 6.2), sharey=True)
    for a, u in zip(ax.ravel(), us):
        xx = np.arange(5.0, A[u]["mmax"] + 0.3, 0.01)
        txt = []
        for k, lab, col in OPT:
            f = fits[k][u]
            r = f["obs"] if "obs" in f else np.where(f["T"] > 0, f["cnt"] / np.where(f["T"] > 0, f["T"], 1), 0.0)
            e7, o7 = (f["exp7"], f["obs7"]) if "obs" in f else G.check(f, 7.0)[:2]
            cum = np.cumsum(r[::-1])[::-1]
            s = (r > 0) & (c >= 4.95)
            a.plot(c[s], cum[s], "o", ms=2.2, color=col, mec="white", mew=0.25, alpha=0.9)
            a.plot(xx, G.n_ge(f, xx), color=col, lw=0.8)
            txt.append(f"$b$ {f['b']:.2f}, $M_\\mathrm{{w}} \\geq 7$: {e7:.1f} fitted, {o7:.1f} observed")
        nm = U[u]["name"]
        a.text(0.96, 0.97, nm[0].upper() + nm[1:], transform=a.transAxes, ha="right", va="top", fontsize=6.5)
        for j, ((k, lab, col), q) in enumerate(zip(OPT, txt)):
            a.text(0.04, 0.17 - 0.06 * j, q, transform=a.transAxes, ha="left", va="bottom", fontsize=5.2, color=col)
        a.set(yscale="log", xlim=(4.9, A[u]["mmax"] + 0.3), ylim=(8e-5, 100))
        a.tick_params(labelsize=6)
    for a in ax[:, 0]:
        a.set_ylabel("Annual rate", fontsize=7)
    for a in ax[-1]:
        a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
    fig.tight_layout(rect=(0, 0.04, 1, 1), pad=0.4)
    fig.legend([plt.Line2D([], [], color=col, lw=0.8, marker="o", ms=2.2) for _, _, col in OPT], [lab for _, lab, _ in OPT], loc="lower center", ncol=3,
               fontsize=6, frameon=False)
    FG.save(fig, alt.HERE / "a_fmd.png")
    print(x[["unit"] + [f"{q}_{k}" for q in ("b", "N5", "N7", "counted") for k, _, _ in OPT]].round(3).to_string(index=False))
