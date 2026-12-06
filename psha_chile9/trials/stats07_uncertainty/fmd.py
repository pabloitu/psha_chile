"""STATS_07 trial, not used: cumulative MFD panels of `stats-06` (tapered fit) with the 5-95 % band of each method.

(b) is left out: it equals (c1) on every unit (`methods.csv`). Dotted line: the control magnitude of the (a, b)
branches.

Usage: python trials/stats07_uncertainty/fmd.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import CLASS_COLOR, CLASS_NAME, INK, SERIES, apply, darkgrid, tones

OUT = Path(__file__).parent
LINES = {"c1": (SERIES[2], "(c1) Poisson covariance = (b)"), "c2": (SERIES[3], "(c2) (c1), count × φ"),
         "d1": (SERIES[4], "(d1) (c1) of the declustered fit")}
LIM = {"seg1": "37–45.55", "seg2": "32–37", "seg3": "29.9–32", "seg4": "26–29.9", "seg5": "23.3–26", "seg6": "19.1–23.3",
       "seg7": "15.5–19.1"}


def panel(a, u, bd, ob, mc, b):
    col = CLASS_COLOR.get(u, CLASS_COLOR["interface"])
    q = bd[(bd.unit == u) & (bd.method == "a")]
    a.fill_between(q.mw, q.lo, q.hi, color=SERIES[0], alpha=0.25, lw=0)
    a.plot(q.mw, q.lo, q.mw, q.hi, color=SERIES[0], lw=0.6)
    for m, (c, _) in LINES.items():
        q = bd[(bd.unit == u) & (bd.method == m)]
        a.plot(q.mw, q.lo, q.mw, q.hi, color=c, lw=0.9)
    a.plot(q.mw, q.ml, color=INK, lw=1.0)
    o = ob[ob.unit == u]
    a.plot(o.mw, o.cum_rate, "o", color=tones(col)[0], mec="white", mew=0.4, ms=3.2, zorder=5)
    a.axvline(mc, color=INK, lw=0.6, ls=":")
    name = "margin" if u == "interface" else f"{u}, {LIM[u]}° S" if u in LIM else CLASS_NAME[u]
    a.text(0.97, 0.95, f"{name}\n$b = {b:.2f}$", transform=a.transAxes, ha="right", va="top", fontsize=6)
    a.set_yscale("log")


def handles():
    h = [plt.Line2D([], [], ls="", marker="o", color="0.35", mec="white", ms=4), plt.Line2D([], [], color=INK),
         plt.Rectangle((0, 0), 1, 1, fc=SERIES[0], alpha=0.35, ec=SERIES[0], lw=0.6)]
    h += [plt.Line2D([], [], color=c, lw=0.9) for c, _ in LINES.values()] + [plt.Line2D([], [], color=INK, lw=0.6, ls=":")]
    lab = ["Cumulative, observed", "Fit (ML)", "(a) whole clusters (now)"] + [v[1] for v in LINES.values()] + ["Control magnitude"]
    return h, lab


def main():
    bd, ob = pd.read_csv(OUT / "bands.csv"), pd.read_csv(OUT / "fmd_obs.csv")
    x = pd.read_csv(OUT / "methods.csv").query("method == 'a'").set_index("unit")
    apply(7)
    sets = {"fmd_interface": [["interface", "seg7", "seg6", "seg5"], ["seg4", "seg3", "seg2", "seg1"]],
            "fmd_classes": [["intraslab_shallow", "intraslab_intermediate", "jujuy_nest", None], ["forearc", "arc", "backarc", "patagonia"]]}
    for name, grid in sets.items():
        units = [u for r in grid for u in r if u]
        fig, ax = plt.subplots(2, 4, figsize=(6.89, 4.3), sharex=True, sharey=True)
        darkgrid(ax, minor=False)
        for i, r in enumerate(grid):
            for j, u in enumerate(r):
                if u is None:
                    ax[i, j].axis("off")
                    leg = ax[i, j]
                    continue
                panel(ax[i, j], u, bd, ob, x.mc[u], x.b[u])
        q = bd[bd.unit.isin(units)]
        ax[0, 0].set_ylim(max(q.lo.min(), 1e-6) * 0.7, q.hi.max() * 1.5)
        ax[0, 0].set_xlim(4.9, q.mw.max() + 0.2)
        for a in ax[-1]:
            a.set_xlabel("$M_\\mathrm{w}$")
        for a in ax[:, 0]:
            a.set_ylabel("Annual rate, $N(\\geq M)$")
        h, lab = handles()
        if name == "fmd_classes":
            leg.legend(h, lab, loc="center", fontsize=6, frameon=False)
            fig.tight_layout(h_pad=0.4, w_pad=0.4)
        else:
            fig.legend(h, lab, loc="lower center", ncol=4, fontsize=6, frameon=False)
            fig.tight_layout(rect=(0, 0.09, 1, 1), h_pad=0.4, w_pad=0.4)
        fig.savefig(OUT / "figs" / f"{name}.png", dpi=200)
        plt.close(fig)
        print(OUT / "figs" / f"{name}.png")


if __name__ == "__main__":
    main()
