"""STATS_07 trial, not used: cumulative MFDs of `stats-06` (tapered) with the 5-95 % band of one method per column,
units in rows; each column names the published use of the method, or none.

Usage: python trials/stats07_uncertainty/fmd_split.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from psha9.common.plots import CLASS_COLOR, CLASS_NAME, INK, SERIES, apply, darkgrid, tones

OUT = Path(__file__).parent
COLS = {"a": ("Whole sequences resampled\n(now)", "not published"),
        "b": ("Single events resampled", "published: USGS 2023, NZ 2022\n(for b only)"),
        "c1": ("Poisson covariance", "published: ESHM20\n(on a declustered catalogue)"),
        "c2": ("Poisson covariance,\ncount widened (NB)", "published: Kagan 2002b,\nNZ 2022 (count only)"),
        "d1": ("Poisson covariance of\nthe declustered fit", "published: ESHM20, CEUS-SSC\n(Poisson on mainshocks)")}
LIM = {"seg1": "37–45.55", "seg2": "32–37", "seg3": "29.9–32", "seg4": "26–29.9", "seg5": "23.3–26", "seg6": "19.1–23.3",
       "seg7": "15.5–19.1"}
SETS = {"fmd_split_interface": ["interface", "seg7", "seg6", "seg5", "seg4", "seg3", "seg2", "seg1"],
        "fmd_split_classes": ["intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc", "backarc", "patagonia"]}


def main():
    bd, ob = pd.read_csv(OUT / "bands.csv"), pd.read_csv(OUT / "fmd_obs.csv")
    x = pd.read_csv(OUT / "methods.csv").set_index(["unit", "method"])
    apply(7)
    for name, units in SETS.items():
        fig, ax = plt.subplots(len(units), 5, figsize=(6.89, 1.08 * len(units) + 0.75), sharex=True, sharey=True)
        darkgrid(ax, minor=False)
        for i, u in enumerate(units):
            col = CLASS_COLOR.get(u, CLASS_COLOR["interface"])
            o = ob[ob.unit == u]
            for j, (m, (title, ref)) in enumerate(COLS.items()):
                a, q = ax[i, j], bd[(bd.unit == u) & (bd.method == m)]
                r = x.loc[(u, m)]
                a.fill_between(q.mw, q.lo, q.hi, color=SERIES[j], alpha=0.35, lw=0)
                a.plot(q.mw, q.ml, color=INK, lw=0.8)
                a.plot(o.mw, o.cum_rate, "o", color=tones(col)[0], mec="white", mew=0.3, ms=2.2, zorder=5)
                a.axvline(r.mc, color=INK, lw=0.5, ls=":")
                a.text(0.96, 0.94, f"×{r.ratio:.3g}", transform=a.transAxes, ha="right", va="top", fontsize=6)
                a.set_yscale("log")
                if i == 0:
                    a.set_title(f"{title}\n", fontsize=6.5, loc="center", pad=8)
                    a.text(0.5, 1.03, ref, transform=a.transAxes, ha="center", va="bottom", fontsize=5.2,
                           color="#a50f15" if m == "a" else "0.3")
            nm = "margin" if u == "interface" else f"{u}, {LIM[u]}° S" if u in LIM else CLASS_NAME[u].replace("crustal, ", "")
            ax[i, 0].set_ylabel(nm, fontsize=6.5)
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
