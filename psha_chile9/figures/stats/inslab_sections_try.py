"""Trial sheet for Pablo (29 Nov): two sections (C 23° S, G 31° S) in four ways of showing the seismicity against the
in-slab depth model, to pick one for 37 AH/AI. Every panel: relief, Slab2 plate, zone, slice hypocentres as
weight-scaled lines, one layer, and at the top the in-slab shallow / intermediate bands by the slab top (shallow_top)
and the interface's downdip end (slab top at interface.top). Not a registry figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mc
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio

import inslab_sections as I
from stats_common import ST, save

from psha9.common import plots as P
from psha9.stats.run import S

LATS = [-23.0, -31.0]
COL = {"intraslab_shallow": P.CLASS_COLOR["intraslab_shallow"], "intraslab_intermediate": P.CLASS_COLOR["intraslab_intermediate"],
       "interface": P.CLASS_COLOR["interface"], "forearc": P.CLASS_COLOR["forearc"], "arc": P.CLASS_COLOR["arc"],
       "backarc": P.CLASS_COLOR["backarc"], "split": "0.6"}
WAYS = ["A  dots shaded by in-slab weight", "B  hexagon counts", "C  depth histograms per 25 km", "D  catalogue classes, Mw ≥ 3.5"]

ev = pd.read_csv(ST / "depth_events.csv", low_memory=False)
ev = ev[(ev.source == S["depth"]["set"]) & (ev.w >= 0.05)]
cells = pd.read_csv(ST / "depth_cells.csv")
cat = P.events(3.5)
cat = cat[cat.depth.notna() & cat.depth_assigned.isna()]
top, ftop = I.slab("dep")
_, fthk = I.slab("thk")
import geopandas as gpd, shapely
tr = gpd.read_file(P.ROOT / P.CFG["outlines"]["trench"]).geometry
line = shapely.line_merge(shapely.union_all(tr))
line = max(line.geoms, key=lambda q: q.length) if line.geom_type != "LineString" else line
topo = rasterio.open(I.TOPO)
IF_TOP, SH_TOP = I.CAT["interface"]["top"], I.CAT["inslab"]["shallow_top"]

P.apply(7)
fig, axs = plt.subplots(2, 4, figsize=(13.5, 4.3), layout="constrained", sharey=True)
fig.get_layout_engine().set(w_pad=0.02, h_pad=0.02, wspace=0.01, hspace=0.02)
s = np.arange(I.X0, I.X1 + 1, 5.0)
for r, lat in enumerate(LATS):
    p = I.profile(line, lat)
    lo, la = I.unproject(s, s * 0, p)
    zt, zb = ftop(np.c_[la, lo]), None
    zb = zt + fthk(np.c_[la, lo])
    rel = np.array([q[0] for q in topo.sample(zip(lo, la))], float) / 1e3
    rel = np.where(rel < -15, np.nan, rel)
    d = -np.where(rel > 0, rel * I.EXAG, rel)
    u, v = I.project(ev.lon.to_numpy(), ev.lat.to_numpy(), p)
    k = np.abs(v) <= I.STRIP
    eu, ez, ew = u[k], ev.z.to_numpy()[k], ev.w.to_numpy()[k]
    cu, cv = I.project(cells.lon.to_numpy(), cells.lat.to_numpy(), p)
    kc = (np.abs(cv) <= I.CELL_STRIP) & (cu >= I.X0) & (cu <= I.X1)
    j = np.argsort(cu[kc])
    x, c = cu[kc][j], cells[kc].iloc[j]
    x_if, x_sh = (s[np.argmax(zt >= z)] if (zt >= z).any() else I.X1 for z in (IF_TOP, SH_TOP))
    qu, qv = I.project(cat.lon.to_numpy(), cat.lat.to_numpy(), p)
    kq = np.abs(qv) <= I.STRIP
    q = cat[kq].assign(u=qu[kq])
    for w, ax in enumerate(axs[r]):
        P.darkgrid(ax)
        ax.fill_between(s, 0, d, where=d > 0, color="#a9cce3", lw=0, zorder=1)
        ax.fill_between(s, d, 0, where=d < 0, color="0.55", lw=0, zorder=1)
        ax.plot(s, d, color="0.3", lw=0.4, zorder=2)
        ax.fill_between(s, zt, zb, color="0.55", alpha=0.12, lw=0, zorder=1.5)
        ax.plot(s, zb, color="0.4", lw=0.4, zorder=3)
        ax.plot(s, zt, color="k", lw=0.9, zorder=3)
        # the seismicity, four ways
        if w == 0:
            o = np.argsort(ew)
            ax.scatter(eu[o], ez[o], s=1.6, c=ew[o], cmap=mc.LinearSegmentedColormap.from_list("w", ["0.85", "0.25"]), vmin=0, vmax=1, lw=0, alpha=0.8, zorder=2.2, rasterized=True)
        elif w == 1:
            ax.hexbin(eu, ez, C=ew, reduce_C_function=np.sum, gridsize=(46, 14), extent=(I.X0, I.X1, 0, I.ZMAX), mincnt=1, cmap=mc.LinearSegmentedColormap.from_list("h", ["0.82", "0.12"]),
                      norm=mc.LogNorm(vmin=0.5), linewidths=0.1, edgecolors="white", zorder=2.2, rasterized=True)
        elif w == 2:
            edges, zz = np.arange(0, I.X1 + 1, 25.0), np.arange(0, I.ZMAX + 1, 5.0)
            for a, b in zip(edges, edges[1:]):
                m = (eu >= a) & (eu < b)
                if m.sum() < 5:
                    continue
                h, _ = np.histogram(ez[m], zz, weights=ew[m])
                h = h / h.max() * 22.0
                zc = (zz[:-1] + zz[1:]) / 2
                ax.fill_betweenx(zc, a, a + h, color="0.35", alpha=0.5, lw=0, zorder=2.2)
                ax.plot(np.where(h > 0, a + h, np.nan), zc, color="0.25", lw=0.3, zorder=2.3)
        else:
            qq = q.sort_values("mw")
            ax.scatter(qq.u, qq.depth, s=np.clip(qq.mw - 2.8, 0.5, 5) ** 2 * 1.4, c=[COL.get(k, "0.6") for k in qq.show], alpha=0.8, lw=0.15, ec="white",
                       zorder=2.2, rasterized=True)
        ax.fill_between(x, c.usd, c.lsd, color=I.ZONE, alpha=0.2, lw=0, zorder=2.5)
        for l in range(3):
            ww = c[f"w{l + 1}"].to_numpy()
            hh = c[f"h{l + 1}"].to_numpy()
            for i in range(len(x) - 1):
                ax.plot(x[i:i + 2], hh[i:i + 2], color=I.LAYER[l], lw=0.3 + 2.6 * ww[i:i + 2].mean(), solid_capstyle="butt", zorder=4)
        ax.plot(x, c.h_one_median, color="k", lw=0.7, ls=(0, (3, 2)), zorder=5)
        ax.plot(x, c.h_one, color=I.ONE, lw=1.1, zorder=5)
        # the bands at the top: interface to its downdip end, in-slab shallow to shallow_top, intermediate beyond
        yb = -8 * I.EXAG - 7
        ax.plot([0, x_if], [yb, yb], color=COL["interface"], lw=3.5, solid_capstyle="butt", zorder=6)
        ax.plot([0, x_sh], [yb + 6, yb + 6], color=COL["intraslab_shallow"], lw=3.5, solid_capstyle="butt", zorder=6)
        ax.plot([x_sh, I.X1], [yb + 6, yb + 6], color=COL["intraslab_intermediate"], lw=3.5, solid_capstyle="butt", zorder=6)
        for xx in (x_if, x_sh):
            ax.axvline(xx, color="0.3", lw=0.4, ls=(0, (4, 2, 1, 2)), zorder=3)
        ax.axvline(0, color="0.3", lw=0.5, zorder=3)
        ax.set(xlim=(I.X0, I.X1), ylim=(I.ZMAX, yb - 6), yticks=[0, 50, 100, 150, 200])
        ax.set_aspect(1)
        ax.tick_params(length=0, labelbottom=r == 1)
        ax.text(0.98, 0.06, f"{-lat:.1f}° S", transform=ax.transAxes, ha="right", va="bottom", fontsize=7.5)
        if r == 0:
            ax.set_title(WAYS[w], fontsize=8, loc="left")
        if r == 1:
            ax.set_xlabel("Distance from the trench (km)")
    axs[r, 0].set_ylabel("Depth (km)")
h = [plt.Line2D([], [], color=COL["interface"], lw=3.5, label="Interface, to its downdip end"),
     plt.Line2D([], [], color=COL["intraslab_shallow"], lw=3.5, label="In-slab shallow"), plt.Line2D([], [], color=COL["intraslab_intermediate"], lw=3.5, label="In-slab intermediate"),
     plt.Rectangle((0, 0), 1, 1, color=I.ZONE, alpha=0.2, label="Zone"),
     *[plt.Line2D([], [], color=I.LAYER[l], lw=2.0, label=f"Slice {l + 1}, width: weight") for l in range(3)],
     plt.Line2D([], [], color="k", lw=0.7, ls=(0, (3, 2)), label="One layer: median"), plt.Line2D([], [], color=I.ONE, lw=1.1, label="One layer: top + fraction"),
     plt.Line2D([], [], color="k", lw=0.9, label="Slab2 top"),
     *[plt.Line2D([], [], ls="", marker="o", ms=4, color=COL[k], label=t) for k, t in (("forearc", "D: forearc"), ("arc", "D: arc"), ("backarc", "D: backarc"), ("split", "D: shared class"))]]
fig.legend(handles=h, loc="outside lower center", ncol=7, fontsize=6.5, frameon=False, handlelength=1.8)
save(fig, "inslab_sections_try.png")
