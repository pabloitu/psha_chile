"""STATS_07 trial, not used: width of the 5-95 % band of each method per unit (95th / 5th of N(>= 5) and of
N(>= M_c), and the sd of b), from `methods.csv`, `nb.csv` and `years.csv`.

Usage: python trials/stats07_uncertainty/widths.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from psha9.common.plots import CLASS_NAME, SERIES, apply, darkgrid

OUT = Path(__file__).parent
M = {"b": ("Single events", SERIES[1]), "nb1": ("NB, 1-yr counts", SERIES[3]),
     "c2": ("NB, cluster dispersion (as the check)", SERIES[4]), "y1": ("1-yr blocks", SERIES[2]),
     "a": ("Whole sequences (now)", SERIES[0])}
UNITS = ["interface"] + [f"seg{i}" for i in range(1, 8)] + ["intraslab_shallow", "intraslab_intermediate", "jujuy_nest",
                                                            "forearc", "arc", "backarc", "patagonia"]


def main():
    x = pd.concat([pd.read_csv(OUT / f) for f in ("methods.csv", "nb.csv", "years.csv")]).set_index(["unit", "method"])
    x["N5r"] = x.N5_hi / x.N5_lo
    apply(7)
    fig, ax = plt.subplots(1, 3, figsize=(6.89, 4.0), sharey=True)
    darkgrid(ax, minor=False)
    for a, (k, t) in zip(ax, (("N5r", "95th / 5th of N(≥ 5)"), ("ratio", "95th / 5th of N(≥ $M_\\mathrm{c}$)"),
                              ("b_sd", "sd of b"))):
        for i, u in enumerate(UNITS):
            for m, (_, c) in M.items():
                a.plot(x.loc[(u, m), k], i, "o", ms=3.6, color=c, mec="white", mew=0.4, alpha=0.9)
        a.set_title(t, fontsize=7)
        if k != "b_sd":
            a.set_xscale("log")
            v = [1, 1.5, 2, 3, 4] if k == "N5r" else [2, 5, 10, 30, 100]
            a.set_xticks(v, [f"×{q:g}" for q in v])
            a.minorticks_off()
    nm = [("margin" if u == "interface" else u if u.startswith("seg") else CLASS_NAME[u].replace("crustal, ", ""))
          + (f" ({x.loc[(u, 'a'), 'mc']:.1f})") for u in UNITS]
    ax[0].set_yticks(range(len(UNITS)), nm)
    ax[0].set_ylim(len(UNITS) - 0.5, -0.5)
    for a in ax:
        a.axhline(7.5, color="0.6", lw=0.5)
    h = [plt.Line2D([], [], ls="", marker="o", color=c, ms=4) for _, c in M.values()]
    fig.legend(h, [v[0] for v in M.values()], loc="lower center", ncol=3)
    fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=0.4)
    fig.savefig(OUT / "figs" / "widths.png", dpi=200)
    print(OUT / "figs" / "widths.png")


if __name__ == "__main__":
    main()
