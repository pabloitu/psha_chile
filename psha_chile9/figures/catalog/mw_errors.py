"""Magnitude-error weight (topic 18 of the audit): each instrumental event counts exp(-beta^2 sigma^2 / 2) instead of 1.
Two panels from the psha_chile8 B9 tables (explore/B9/tables/magerr_fits.csv, magerr_paired.csv, 16 Nov): the change
of the fitted rates per class, and the events since 2000 that have both a measured and a converted Mw (the synthetic
test of B9 is left out: it needs the three cases of historical errors to make its point, Pablo, 26 Nov). Writes figures/out/catalog/mw_errors.png. Run from psha_chile9 with PYTHONPATH=src."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P
from psha9.common.plots.colors import CLASS_COLOR, CLASS_NAME, SERIES, apply, darkgrid

TAB = P.ROOT.parent / "psha_chile8/explore/B9/tables"
CLASSES = ["interface", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "forearc", "arc", "backarc", "patagonia"]
SINCE = 2000


def main(size=12):
    apply(size)
    f = pd.read_csv(TAB / "magerr_fits.csv")
    p = pd.read_csv(TAB / "magerr_paired.csv").query("since == @SINCE")
    fig, ax = plt.subplots(1, 2, figsize=(11.5, 4.8), gridspec_kw=dict(wspace=0.45, width_ratios=[1.15, 1]))
    # fitted rates with the weight on the instrumental events
    a = ax[0]
    x = f[f.variant == "instrumental"].set_index("cls").loc[CLASSES]
    y = np.arange(len(CLASSES))[::-1]
    col = [CLASS_COLOR[c] for c in CLASSES]
    a.barh(y + 0.19, 100 * (x.r5 - 1), 0.38, color=col)
    a.barh(y - 0.19, 100 * (x.r7 - 1), 0.38, color=col, alpha=0.45)
    a.axvline(0, color="0.3", lw=0.8)
    a.set_yticks(y, [CLASS_NAME[c] for c in CLASSES])
    a.set_xlabel("change of the fitted rate with $w = \\exp(-\\beta^2\\sigma^2/2)$ (%)")
    h = [plt.Rectangle((0, 0), 1, 1, color="0.35"), plt.Rectangle((0, 0), 1, 1, color="0.35", alpha=0.45)]
    a.legend(h, ["N(≥ 5)", "N(≥ 7)"], loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, frameon=False)
    # same events, measured and converted Mw
    a = ax[1]
    a.fill_between(p.m, p.ratio_lo, p.ratio_hi, color=SERIES[0], alpha=0.15, lw=0)
    a.plot(p.m, p.ratio, "o-", color=SERIES[0], label="converted Mw, each event counted 1")
    a.fill_between(p.m, p.weighted_lo, p.weighted_hi, color=SERIES[1], alpha=0.15, lw=0)
    a.plot(p.m, p.weighted, "s-", color=SERIES[1], label="converted Mw, with the weight")
    a.axhline(1, color="0.3", lw=0.8)
    a.set_xlabel("Mw at and above")
    a.set_ylabel("count / count with measured Mw")
    a.text(0.03, 0.97, f"same events, since {SINCE}", transform=a.transAxes, va="top")
    a.legend(loc="lower left", frameon=False)
    for a in ax:
        darkgrid(a)
    return P.save(fig, "catalog", "mw_errors", slide=True)


if __name__ == "__main__":
    print(main())
