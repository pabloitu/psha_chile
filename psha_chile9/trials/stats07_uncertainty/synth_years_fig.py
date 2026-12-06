"""STATS_07 trial, not used: coverage of the 5-95 % bands on the synthetic catalogues (nominal 0.90) for whole
sequences, year blocks of 1 and 5 yr, the count widened by the cluster dispersion and single events; all catalogues
and the quarter with the largest cluster dispersion at Mw 5.

Usage: python trials/stats07_uncertainty/synth_years_fig.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from psha9.common.plots import INK, SERIES, apply, darkgrid

OUT = Path(__file__).parent
M = {"a": ("Whole sequences (now)", SERIES[0]), "y1": ("1-yr blocks", SERIES[2]), "y5": ("5-yr blocks", SERIES[5]),
     "c2": ("Count × dispersion (NB)", SERIES[3]), "b": ("Single events", SERIES[1])}
CASES = {"seg1": "seg1-like", "interface": "margin-like", "backarc": "backarc-like"}
QTY = {"b": "b", "N5": "N(≥ 5)", "N7": "N(≥ 7)", "Nc": "N(≥ $M_\\mathrm{c}$)"}


def main():
    s = pd.read_csv(OUT / "synth.csv")
    x = pd.concat([s[s.method.isin(["a", "b", "c2"])], pd.read_csv(OUT / "synth_years.csv")])
    top = x.groupby(["case", "alpha", "method", "qty"]).phi5.transform(lambda v: v >= v.quantile(0.75))
    cv = {"all": x.groupby(["case", "alpha", "method", "qty"]).covered.mean(),
          "top": x[top].groupby(["case", "alpha", "method", "qty"]).covered.mean()}
    apply(7)
    fig, ax = plt.subplots(3, 4, figsize=(6.89, 4.6), sharex=True, sharey=True)
    darkgrid(ax, minor=False)
    for i, u in enumerate(CASES):
        for j, k in enumerate(QTY):
            a = ax[i, j]
            a.axvline(0.9, color=INK, lw=0.6)
            for r, (m, (_, c)) in enumerate(M.items()):
                for g, al, dy in (("all", 0.8, -0.18), ("all", 1.0, -0.06), ("top", 0.8, 0.06), ("top", 1.0, 0.18)):
                    a.plot(cv[g][(u, al, m, k)], r + dy, "o" if g == "all" else "D", ms=3.2, mew=0.8, color=c,
                           mfc=c if al == 0.8 else "white")
            if i == 0:
                a.set_title(QTY[k], fontsize=7)
            if j == 0:
                a.set_ylabel(CASES[u])
    ax[0, 0].set_yticks(range(len(M)), [v[0] for v in M.values()])
    ax[0, 0].set_ylim(len(M) - 0.5, -0.5)
    ax[0, 0].set_xlim(0, 1.02)
    for a in ax[-1]:
        a.set_xlabel("Coverage of the true rate")
    h = [plt.Line2D([], [], ls="", marker=mk, color="0.3", mfc=fc, ms=4) for mk, fc in (("o", "0.3"), ("o", "white"), ("D", "0.3"), ("D", "white"))]
    fig.legend(h, ["all, α 0.8", "all, α 1.0", "most clustered quarter, α 0.8", "most clustered quarter, α 1.0"], loc="lower center", ncol=4)
    fig.tight_layout(rect=(0, 0.05, 1, 1), h_pad=0.3, w_pad=0.3)
    fig.savefig(OUT / "figs" / "synth_years.png", dpi=200)
    print(OUT / "figs" / "synth_years.png")


if __name__ == "__main__":
    main()
