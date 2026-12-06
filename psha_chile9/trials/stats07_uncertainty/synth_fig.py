"""STATS_07 trial, not used: coverage of the 5-95 % bands on the synthetic catalogues of `synth.py` (nominal 0.90), for
all catalogues and for the quarter with the largest cluster dispersion at Mw 5 (the real units lie there).

Usage: python trials/stats07_uncertainty/synth_fig.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from psha9.common.plots import INK, SERIES, apply, darkgrid

OUT = Path(__file__).parent
M = ["a", "b", "c1", "c2", "d1"]
NAMES = {"a": "(a) whole clusters", "b": "(b) single events", "c1": "(c1) Poisson cov.", "c2": "(c2) count × φ", "d1": "(d1) declustered"}
CASES = {"seg1": "seg1-like", "interface": "margin-like", "backarc": "backarc-like"}
QTY = {"b": "b", "N5": "N(≥ 5)", "N7": "N(≥ 7)", "Nc": "N(≥ $M_\\mathrm{c}$)"}


def main():
    x = pd.read_csv(OUT / "synth.csv")
    top = x.groupby(["case", "alpha"]).phi5.transform(lambda v: v >= v.quantile(0.75))
    cv = {"all": x.groupby(["case", "alpha", "method", "qty"]).covered.mean(),
          "top": x[top].groupby(["case", "alpha", "method", "qty"]).covered.mean()}
    apply(7)
    fig, ax = plt.subplots(3, 4, figsize=(6.89, 4.6), sharex=True, sharey=True)
    darkgrid(ax, minor=False)
    for i, u in enumerate(CASES):
        for j, k in enumerate(QTY):
            a = ax[i, j]
            a.axvline(0.9, color=INK, lw=0.6)
            for r, m in enumerate(M):
                for s, al, dy in (("all", 0.8, -0.18), ("all", 1.0, -0.06), ("top", 0.8, 0.06), ("top", 1.0, 0.18)):
                    v = cv[s][(u, al, m, k)]
                    a.plot(v, r + dy, "o" if s == "all" else "D", ms=3.2, mew=0.8, color=SERIES[r],
                           mfc=SERIES[r] if al == 0.8 else "white")
            if i == 0:
                a.set_title(QTY[k], fontsize=7)
            if j == 0:
                a.set_ylabel(CASES[u])
    ax[0, 0].set_yticks(range(5), [NAMES[m] for m in M])
    ax[0, 0].set_ylim(4.5, -0.5)
    ax[0, 0].set_xlim(0, 1.02)
    for a in ax[-1]:
        a.set_xlabel("Coverage of the true rate")
    h = [plt.Line2D([], [], ls="", marker=mk, color="0.3", mfc=fc, ms=4) for mk, fc in (("o", "0.3"), ("o", "white"), ("D", "0.3"), ("D", "white"))]
    fig.legend(h, ["all, α 0.8", "all, α 1.0", "most clustered quarter, α 0.8", "most clustered quarter, α 1.0"], loc="lower center", ncol=4)
    fig.tight_layout(rect=(0, 0.05, 1, 1), h_pad=0.3, w_pad=0.3)
    fig.savefig(OUT / "figs" / "synth_coverage.png", dpi=200)
    print(OUT / "figs" / "synth_coverage.png")


if __name__ == "__main__":
    main()
