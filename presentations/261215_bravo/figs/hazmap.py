"""Hazard map of the deck: mean PGA at 475 yr on a grid run, the layout of psha9.hazard.grid.maps with the colour
range set to the map's own values (0.01 to 1.6 g) on a square-root scale, instead of the log scale on the 1-2-5 span over all sets (0.01 to 2 g), so 0.3 to 1.5 g is not all in the pale end.
Nothing is computed.

PGA and SA(1.0). Run from the deck folder with the psha9 environment:
    PYTHONPATH=../../psha_chile9/src python figs/hazmap.py haz-23
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import PowerNorm

from psha9.common.plots import apply, maps as M

OUT = Path(__file__).resolve().parents[1] / "figures"
PAD = 0.4


def pga(run, imt="PGA", lim=(0.01, 1.6), name="haz_map_pga475", gset="proposed", tag=None):
    apply(size=8)
    g = pd.read_csv(M.ROOT / f"runs/hazard/{run}/tables/grid_{gset}.csv")
    g = g[g.imt == imt].reset_index(drop=True)
    lo, la = np.round((g.lon - g.lon.min()) / 0.05).astype(int), np.round((g.lat - g.lat.min()) / 0.05).astype(int)
    xs = g.lon.min() + (np.arange(lo.max() + 2) - 0.5) * 0.05
    ys = g.lat.min() + (np.arange(la.max() + 2) - 0.5) * 0.05
    z = np.full((len(ys) - 1, len(xs) - 1), np.nan)
    z[la, lo] = g.mean_475
    es = []
    for b in M.bands(3, [g.lon.min() - PAD, g.lon.max() + PAD, g.lat.min() - PAD, g.lat.max() + PAD]):
        x = g[(g.lat <= b[3]) & (g.lat >= b[2])]
        es.append([x.lon.min() - PAD, x.lon.max() + PAD, b[2], b[3]])
    bx = [M.box(e) for e in es]
    ws, h = [b[1] - b[0] for b in bx], bx[0][3] - bx[0][2]
    W, gap, cb = M.CFG["width"], 0.06, 0.8
    ph = (W - 2 * gap) * h / sum(ws)
    fig = plt.figure(figsize=(W, ph + cb))
    gs = fig.add_gridspec(1, 3, width_ratios=ws, left=0, right=1, top=1, bottom=cb / (ph + cb), wspace=gap / (W / 3))
    for i, e in enumerate(es):
        ax = M.domain_map(fig, (gs[i],), e, labels="inside", trench=True)
        pc = ax.pcolormesh(xs, ys, z, transform=M.PC, cmap="magma", zorder=1.5, shading="flat",
                           norm=PowerNorm(0.5, *lim), alpha=0.85)
    ax.text(0.97, 0.97, f"{imt} 475 yr" + (f"\n{tag}" if tag else ""), transform=ax.transAxes, ha="right", va="top")
    cax = fig.add_axes([0.2, 0.55 * cb / (ph + cb), 0.6, 0.1 * cb / (ph + cb)])
    c = fig.colorbar(pc, cax=cax, orientation="horizontal")
    tk = [x for x in [0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 1, 1.5] if lim[0] <= x <= lim[1]]
    c.set_ticks(tk, labels=[f"{x:g}" for x in tk])
    c.ax.minorticks_off()
    c.set_label(f"mean {imt} $[g]$, Vs30 800 m/s")
    fig.savefig(OUT / f"{name}.png", dpi=300, facecolor="white")
    plt.close(fig)
    print(run, gset, imt, g.mean_475.min().round(3), g.mean_475.max().round(3))


if __name__ == "__main__":
    run = sys.argv[1] if len(sys.argv) > 1 else "haz-23"
    pga(run)
    pga(run, "SA(1.0)", (0.01, 0.7), "haz_map_sa10_475")
    pga(run, name="haz_map_csn_arteta", gset="csn_exact", tag="CSN models,\ncrust Arteta 2023")
    pga(run, name="haz_map_csn_nga", gset="csn_nga", tag="CSN models,\ncrust NGA-West2")
