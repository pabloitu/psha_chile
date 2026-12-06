"""The weights of the three slices of the in-slab depth model per cell (topic 58 U: psha_chile8 model/inslab/figs.py
maps on tables/depth_cells.csv of the IS run of config/fig.yaml, at page width in the house style, cells as a mesh over
the house basemap). Pablo, 1 Dec: without the double-zone index; each cell's opacity rising with its weight. The
zone maps of 58 V were set aside (Pablo, 1 Dec: "doesnt add value")."""
import matplotlib.pyplot as plt
import numpy as np

from is_common import EXT, mesh, table

from psha9.common import plots as P
from psha9.common.plots import maps as M

g = table("depth_cells")
g = g[g.lat >= EXT[2]]


def sheet(cols, name):
    P.apply()
    pw, ph = M.panel_size(EXT, 2.0)
    W, H = 6.9, ph + 0.95
    fig = plt.figure(figsize=(W, H))
    x0 = 0.38
    for i, (c, t, cm, lim, lab) in enumerate(cols):
        ax = M.domain_map(fig, ([x0 / W, 0.62 / H, pw / W, ph / H],), EXT, labels="left" if i == 0 else "bottom", fs=5.5, trench=True)
        qm = mesh(ax, g.lon.to_numpy(), g.lat.to_numpy(), g[c].to_numpy(), M.PC, fade=(0.1, 0.95), cmap=cm, vmin=lim[0], vmax=lim[1], zorder=3, rasterized=True)
        ax.text(0.04, 0.985, t, transform=ax.transAxes, va="top", fontsize=6.5, zorder=7, bbox=dict(fc="white", ec="none", alpha=0.7, pad=1.2))
        x0 += pw + 0.18
        print(name, c, g[c].describe()[["min", "50%", "max"]].round(3).to_dict())
    cax = fig.add_axes([0.25, 0.2 / H, 0.5, 0.07 / H])
    cb = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(*cols[0][3]), cols[0][2]), cax=cax, orientation="horizontal")
    cb.set_label(cols[0][4], fontsize=5.5)
    cb.ax.tick_params(labelsize=5, length=0)
    cb.outline.set_visible(False)
    P.save(fig, "inslab", name)


sheet([("w1", "Top slice", "viridis", (0, 0.7), "Weight"), ("w2", "Middle slice", "viridis", (0, 0.7), "Weight"),
       ("w3", "Bottom slice", "viridis", (0, 0.7), "Weight")], "is_weights")
