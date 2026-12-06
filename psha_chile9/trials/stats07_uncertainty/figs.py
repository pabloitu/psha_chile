"""STATS_07 trial, not used: one figure per family, the 5-95 % band of b and of N(>= 5), N(>= 7), N(>= control) by
the five methods of `methods.py`, relative to the maximum-likelihood fit.

Usage: python trials/stats07_uncertainty/figs.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

from psha9.common.plots import CLASS_NAME, INK, SERIES, apply, darkgrid

OUT = Path(__file__).parent
NAMES = {"a": "(a) whole clusters (now)", "b": "(b) single events", "c1": "(c1) Poisson covariance",
         "c2": "(c2) (c1), count × φ", "d1": "(d1) (c1) of the declustered fit"}
LIM = {"seg1": "37–45.55", "seg2": "32–37", "seg3": "29.9–32", "seg4": "26–29.9", "seg5": "23.3–26", "seg6": "19.1–23.3",
       "seg7": "15.5–19.1"}
FAM = {"interface": ["interface"] + [f"seg{i}" for i in range(7, 0, -1)],
       "inslab": ["intraslab_shallow", "intraslab_intermediate", "jujuy_nest"],
       "crustal": ["forearc", "arc", "backarc", "patagonia"]}


def label(u, mc):
    s = "margin" if u == "interface" else f"{u}, {LIM[u]}° S" if u in LIM else CLASS_NAME[u].replace("crustal, ", "")
    return f"{s} ($M_\\mathrm{{c}}$ {mc:g})"


def main():
    x = pd.read_csv(OUT / "methods.csv")
    apply(7)
    out = OUT / "figs"
    out.mkdir(exist_ok=True)
    for fam, units in FAM.items():
        q = x[x.unit.isin(units)]
        n = len(units)
        H = 0.55 * n + 0.9
        fig, ax = plt.subplots(1, 4, figsize=(6.89, H), sharey=True)
        darkgrid(ax, minor=False)
        for j, k in enumerate(["b", "N5", "N7", "Nc"]):
            a = ax[j]
            for i, u in enumerate(units):
                for r, m in enumerate(NAMES):
                    o = q[(q.unit == u) & (q.method == m)].iloc[0]
                    y = i + (r - 2) * 0.15
                    lo, hi = (o.b_lo - o.b, o.b_hi - o.b) if k == "b" else (o[f"{k}_lo"] / o[k], o[f"{k}_hi"] / o[k])
                    a.plot([lo, hi], [y, y], color=SERIES[r], lw=2, solid_capstyle="round")
            a.axvline(0 if k == "b" else 1, color=INK, lw=0.6)
            if k != "b":
                a.set_xscale("log")
                lo, hi = a.get_xlim()
                t = (0.5, 0.8, 1, 1.25, 2) if hi / lo < 5 else (0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5)
                t = [v for v in t if lo <= v <= hi]
                a.xaxis.set_major_locator(FixedLocator(t))
                a.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
                a.xaxis.set_minor_locator(NullLocator())
            a.set_xlabel({"b": "b − b(ML)", "N5": "N(≥ 5) / ML", "N7": "N(≥ 7) / ML", "Nc": "N(≥ $M_\\mathrm{c}$) / ML"}[k])
        mc = {u: q[q.unit == u].mc.iloc[0] for u in units}
        ax[0].set_yticks(range(n), [label(u, mc[u]) for u in units])
        ax[0].set_ylim(n - 0.5, -0.5)
        ax[0].tick_params(axis="y", length=0)
        h = [plt.Line2D([], [], color=SERIES[r], lw=2) for r in range(5)]
        fig.legend(h, NAMES.values(), loc="lower center", ncol=5, bbox_to_anchor=(0.55, 0), handlelength=1.5, columnspacing=1.2)
        fig.tight_layout(rect=(0, 0.22 / H, 1, 1), w_pad=0.6)
        fig.savefig(out / f"{fam}.png", dpi=200)
        plt.close(fig)
        print(out / f"{fam}.png")


if __name__ == "__main__":
    main()
