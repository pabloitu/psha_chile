"""Trial, not used by the pipeline. Along the margin: top, our full-margin rates (seismic, ML, Strasser) over the CSN
interface per band, for Mw >= 5, 6, 7, 8 (band_rates.csv); bottom, our interface PGA 475 yr over theirs with the same
GMMs (fit): the tree along the coast (westernmost grid point of each row, runs/compare/csn-01/tables/grid.csv) and
our branches at the sites (sites.csv).

Writes trials/interface_drivers/drivers.png

Usage: python trials/interface_drivers/figure.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter

from psha9.common.plots import INK, SERIES, apply, darkgrid
from psha9.hazard import jobs as J

OUT = Path(__file__).parent
CMP = J.ROOT / "runs" / "compare" / "csn-01" / "tables"
LAT = {"Arica": -18.48, "Iquique": -20.22, "Calama": -22.46, "Mejillones": -23.10, "Antofagasta": -23.65,
       "Chañaral": -26.35, "Copiapó": -27.37, "La Serena": -29.90, "Los Vilos": -31.91, "Valparaíso": -33.05,
       "Santiago centro": -33.44, "Talca": -35.43, "Concepción": -36.83, "Valdivia": -39.81, "Puerto Montt": -41.47,
       "Fray Jorge coast": -30.63, "28.88 S coast": -28.88}
BR = {"margin, seismic": ("o", SERIES[0]), "segments, seismic": ("s", SERIES[1]), "segments, moment": ("^", SERIES[3])}


def main():
    apply(size=9)
    b = pd.read_csv(OUT / "band_rates.csv", index_col=0)
    s = pd.read_csv(OUT / "sites.csv")
    g = pd.read_csv(CMP / "grid.csv")
    g = g[(g.lat > -45) & (g.theirs_fit_interface_475 >= 0.02)]
    c = g.loc[g.groupby(g.lat.round(2)).lon.idxmin()].sort_values("lat")
    fig, ax = plt.subplots(2, 1, figsize=(7.2, 5.6), sharex=True, layout="constrained")
    for j, M in enumerate(["5", "6", "7", "8"]):
        for k, (band, r) in enumerate(b.iterrows()):
            n, so = [-float(x) for x in band.split("-")]
            ax[0].plot([n, so], [r[f"ours_{M}"] / r[f"csn_{M}"]] * 2, color=SERIES[j], lw=2,
                       label=f"Mw ≥ {M}" if k == 0 else None)
    ax[0].axhline(1, color=INK, lw=0.8)
    ax[0].set_yscale("log")
    ax[0].set_ylim(0.3, 4)
    ax[0].set_yticks([0.5, 1, 2, 3], labels=["0.5", "1", "2", "3"])
    ax[0].yaxis.set_minor_formatter(NullFormatter())
    for z in (-25, -36):
        for a in ax:
            a.axvline(z, color="0.3", lw=0.8, ls="--")
        ax[0].annotate("CSN zone edge", (z, 3.6), rotation=90, ha="right", va="top", fontsize=7, color="0.3")
    ax[0].set_ylabel("rates per degree,\nour full margin / CSN")
    ax[0].legend(ncol=4, loc="upper left", frameon=False)
    ax[1].plot(c.lat, c.ours_fit_interface_475 / c.theirs_fit_interface_475, color="0.55", lw=1.2,
               label="our tree, coast")
    for k, (m, col) in BR.items():
        x = s[s.site.isin(LAT)]
        ax[1].plot(x.site.map(LAT), x[k] / x.theirs, m, color=col, ms=5, ls="", label=f"our {k}, sites")
    for n, la in LAT.items():
        if n in ("Antofagasta", "Copiapó", "La Serena", "Valparaíso", "Concepción", "Puerto Montt", "Fray Jorge coast"):
            ax[1].annotate(n, (la, 0.62), xytext=(-3, 0), textcoords="offset points", rotation=90, ha="center", va="bottom", fontsize=7, color="0.35")
    ax[1].axhline(1, color=INK, lw=0.8)
    ax[1].set_ylim(0.6, 1.8)
    ax[1].set_ylabel("interface PGA 475 yr,\nours / CSN (same GMMs)")
    ax[1].set_xlabel("latitude (°)")
    ax[1].set_xlim(-17.5, -45)
    ax[1].legend(ncol=2, loc="upper right", frameon=False)
    for a in ax:
        darkgrid(a)
    fig.savefig(OUT / "drivers.png", dpi=200, facecolor="white")


if __name__ == "__main__":
    main()
