"""STATS_07 trial, not used: cumulative MFDs of `stats-06` (tapered) with the 5-95 % band of (a), whole sequences
resampled, and, side by side per window length, of the negative binomial (`nb_window.py`) and of the year blocks
resampled (`year_blocks.py`); units in rows.

Usage: python trials/stats07_uncertainty/fmd_years.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from psha9.common.plots import CLASS_COLOR, CLASS_NAME, INK, SERIES, apply, darkgrid, tones

OUT = Path(__file__).parent
COLS = {"a": ("Whole sequences\nresampled (now)", "needs the sequences", SERIES[0]),
        "nb1": ("Negative binomial,\n1-yr counts", "formula; b Poisson", SERIES[3]),
        "y1": ("1-yr blocks\nresampled", "no sequences needed", SERIES[2]),
        "nb5": ("Negative binomial,\n5-yr counts", "formula; b Poisson", SERIES[3]),
        "y5": ("5-yr blocks\nresampled", "no sequences needed", SERIES[2])}
LIM = {"seg1": "37–45.55", "seg2": "32–37", "seg3": "29.9–32", "seg4": "26–29.9", "seg5": "23.3–26", "seg6": "19.1–23.3",
       "seg7": "15.5–19.1"}
SETS = {"fmd_years_interface": ["interface", "seg7", "seg6", "seg5", "seg4", "seg3", "seg2", "seg1"],
        "fmd_years_classes": ["intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc", "backarc",
                              "patagonia"]}


def main():
    bd = pd.concat([pd.read_csv(OUT / "bands.csv").query("method == 'a'"), pd.read_csv(OUT / "nb_bands.csv"),
                    pd.read_csv(OUT / "years_bands.csv")])
    x = pd.concat([pd.read_csv(OUT / "methods.csv").query("method == 'a'"), pd.read_csv(OUT / "nb.csv"),
                   pd.read_csv(OUT / "years.csv")]).set_index(["unit", "method"])
    ob = pd.read_csv(OUT / "fmd_obs.csv")
    apply(7)
    for name, units in SETS.items():
        fig, ax = plt.subplots(len(units), 5, figsize=(6.89, 1.08 * len(units) + 0.8), sharex=True, sharey=True)
        darkgrid(ax, minor=False)
        for i, u in enumerate(units):
            col = CLASS_COLOR.get(u, CLASS_COLOR["interface"])
            o = ob[ob.unit == u]
            for j, (m, (title, ref, c)) in enumerate(COLS.items()):
                a, q, r = ax[i, j], bd[(bd.unit == u) & (bd.method == m)], x.loc[(u, m)]
                a.fill_between(q.mw, q.lo, q.hi, color=c, alpha=0.35, lw=0)
                a.plot(q.mw, q.ml, color=INK, lw=0.8)
                a.plot(o.mw, o.cum_rate, "o", color=tones(col)[0], mec="white", mew=0.3, ms=2.0, zorder=5)
                a.axvline(r.mc, color=INK, lw=0.5, ls=":")
                a.text(0.96, 0.94, f"×{r.ratio:.3g} at {r.mc:.1f}\n×{r.N5_hi / r.N5_lo:.2g} at 5",
                       transform=a.transAxes, ha="right", va="top", fontsize=5.2, linespacing=1.1)
                a.set_yscale("log")
                if i == 0:
                    a.set_title(f"{title}\n", fontsize=6.2, pad=7)
                    a.text(0.5, 1.03, ref, transform=a.transAxes, ha="center", va="bottom", fontsize=5.2, color="0.3")
            nm = "margin" if u == "interface" else f"{u}, {LIM[u]}° S" if u in LIM else CLASS_NAME[u].replace("crustal, ", "")
            ax[i, 0].set_ylabel(nm, fontsize=6.2)
        q = bd[bd.unit.isin(units)]
        ax[0, 0].set_ylim(max(q.lo.min(), 1e-6) * 0.7, q.hi.max() * 1.5)
        ax[0, 0].set_xlim(4.9, q.mw.max() + 0.2)
        for a in ax[-1]:
            a.set_xlabel("$M_\\mathrm{w}$")
        fig.tight_layout(h_pad=0.2, w_pad=0.2)
        fig.savefig(OUT / "figs" / f"{name}.png", dpi=200)
        plt.close(fig)
        print(OUT / "figs" / f"{name}.png")


if __name__ == "__main__":
    main()
