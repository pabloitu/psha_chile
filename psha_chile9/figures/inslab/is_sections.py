"""In-slab point sources on trench-normal sections (topic 58 AJ: psha9 inslab/figs.py sections, the IS run's check
figure, in the section format of 37 AH/AI: figures/stats/inslab_sections.py, whose projection, slab, relief, palette
and swath map are imported): the in-slab events (weight >= 0.5, measured depth, Mw >= 4.5) within ±50 km of the line,
those of Mw >= 7 as stars with year and Mw; the zone of the sources (upper to lower seismogenic depth) and the three
slice hypocentres of the cells within ±5 km, each sized by its weight times the square root of the cell's share of the
largest rate (the run's reference pattern); the single layer dashed. Sections at the run's latitudes (20, 23, 30, 33,
38° S)."""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
import shapely

sys.path.insert(0, str(Path(__file__).parents[1] / "stats"))
from inslab_sections import EXAG, LAYER, STRIP, SWATH, TOPO, X0, X1, ZONE, profile, project, slab, unproject  # noqa: E402
from is_common import C, R, rates, table  # noqa: E402

from psha9.common import plots as P  # noqa: E402
from psha9.common.plots import maps as M  # noqa: E402

LATS = [-20.0, -23.0, -30.0, -33.0, -38.0]
ZMAX = 220.0
p, n5 = rates()
g = table("depth_cells")
r = (n5["intraslab_shallow"] + n5["intraslab_intermediate"]).to_numpy()
cat = C.catalogue(R, 4.45)
cat = cat[(cat.w_inslab >= 0.5) & (cat.depth_kind == "measured")].sort_values("mw")
top, ftop = slab("dep")
_, fthk = slab("thk")
tr = gpd.read_file(P.ROOT / P.CFG["outlines"]["trench"]).geometry
line = shapely.line_merge(shapely.union_all(tr))
line = max(line.geoms, key=lambda q: q.length) if line.geom_type != "LineString" else line
prof = [profile(line, la) for la in LATS]
names = "ABCDE"
P.apply(6.5)
fig = plt.figure(figsize=(6.9, 5.2), layout="constrained")
fig.get_layout_engine().set(w_pad=0.02, h_pad=0.02, wspace=0.02, hspace=0.02)
gs = fig.add_gridspec(3, 3, width_ratios=[1.3, 1.6, 1.6])
ext = [-76.5, -65.5, min(LATS) - 1.2, max(LATS) + 1.2]
m = M.domain_map(fig, (gs[:, 0],), ext, labels="left", dlat=2.0, fs=5.5, trench=True)
cs = m.contour(top.columns, top.index, -top.to_numpy(float), levels=[50, 100, 200], colors="0.25", linewidths=[0.7, 0.45, 0.45],
               linestyles=["-.", ":", ":"], transform=M.PC, zorder=4)
m.clabel(cs, fmt="%d km", fontsize=4.5)
s = np.linspace(X0, X1, 40)
for pr, nm in zip(prof, names):
    a, b = (unproject(s, s * 0 + t, pr) for t in (STRIP, -STRIP))
    m.fill(np.r_[a[0], b[0][::-1]], np.r_[a[1], b[1][::-1]], color=SWATH, alpha=0.18, lw=0, transform=M.PC, zorder=5)
    lo, la = unproject(s, s * 0, pr)
    m.plot(lo, la, color=SWATH, lw=0.7, transform=M.PC, zorder=5)
    lo, la = unproject(X0 - 15, 0, pr)
    m.text(lo, la, nm, fontsize=6, ha="right", va="center", transform=M.PC, zorder=6)
topo = rasterio.open(TOPO)
yb = -8 * EXAG - 8
for i, (pr, lat, nm) in enumerate(zip(prof, LATS, names)):
    ax = fig.add_subplot(gs[i // 2, 1 + i % 2])
    P.darkgrid(ax)
    u, v = project(cat.lon.to_numpy(), cat.lat.to_numpy(), pr)
    k = (np.abs(v) <= STRIP) & (u >= X0) & (u <= X1)
    ax.scatter(u[k], cat.depth.to_numpy()[k], s=1.2, color="0.45", lw=0, alpha=0.5, zorder=2.8, rasterized=True)
    big = k & (cat.mw.to_numpy() >= 7)
    ax.scatter(u[big], cat.depth.to_numpy()[big], s=28, marker="*", color=P.CLASS_COLOR["intraslab_intermediate"], edgecolor="k", lw=0.3, zorder=8)
    for x, z, mm, tm in zip(u[big], cat.depth.to_numpy()[big], cat.mw.to_numpy()[big], cat.time.to_numpy()[big]):
        ax.annotate(f"{tm[:4]} {mm:.1f}", (x, z), xytext=(3, -4), textcoords="offset points", fontsize=4.8, zorder=9)
    x = np.arange(X0, X1 + 1, 5.0)
    lo, la = unproject(x, x * 0, pr)
    zt = ftop(np.c_[la, lo])
    zb = zt + fthk(np.c_[la, lo])
    ax.fill_between(x, zt, zb, color="0.55", alpha=0.12, lw=0, zorder=1.5)
    ax.plot(x, zb, color="0.4", lw=0.4, zorder=3)
    ax.plot(x, zt, color="k", lw=0.9, zorder=3)
    rr = np.array([q[0] for q in topo.sample(zip(lo, la))], float) / 1e3
    rr = np.where(rr < -15, np.nan, rr)
    dd = -np.where(rr > 0, rr * EXAG, rr)
    ax.fill_between(x, 0, dd, where=dd > 0, color="#a9cce3", lw=0, zorder=1)
    ax.fill_between(x, dd, 0, where=dd < 0, color="0.55", lw=0, zorder=1)
    ax.plot(x, dd, color="0.3", lw=0.4, zorder=2)
    cu, cv = project(g.lon.to_numpy(), g.lat.to_numpy(), pr)
    c = np.flatnonzero((np.abs(cv) <= 5.0) & (cu >= X0) & (cu <= X1))
    c = c[np.argsort(cu[c])]
    ax.fill_between(cu[c], g.usd.to_numpy()[c], g.lsd.to_numpy()[c], color=ZONE, alpha=0.25, lw=0, zorder=2.5)
    sh = np.sqrt(r[c] / r.max())
    for l in range(3):
        ax.scatter(cu[c], g[f"h{l + 1}"].to_numpy()[c], s=40 * g[f"w{l + 1}"].to_numpy()[c] * sh + 0.3, color=LAYER[l], edgecolor="white", lw=0.2, zorder=5)
    ax.plot(cu[c], g.h_one.to_numpy()[c], color="k", lw=0.8, ls=(0, (3, 2)), zorder=6)
    ax.axvline(0, color="0.3", lw=0.5, zorder=3)
    ax.set_xlim(X0, X1)
    ax.set_ylim(ZMAX, yb + 2)
    ax.set_aspect(1)
    ax.set_yticks([0, 50, 100, 150, 200])
    ax.text(0.98, 0.06, f"{nm}  {-lat:.0f}° S", transform=ax.transAxes, ha="right", va="bottom", fontsize=7)
    ax.tick_params(labelleft=i % 2 == 0, labelbottom=i >= 3, length=0)
    if i % 2 == 0:
        ax.set_ylabel("Depth (km)")
    if i >= 3:
        ax.set_xlabel("Distance from the trench (km)")
h = [plt.Line2D([], [], ls="", marker="o", ms=3, color="0.45", label="In-slab event, Mw ≥ 4.5"),
     plt.Line2D([], [], ls="", marker="*", ms=6, color=P.CLASS_COLOR["intraslab_intermediate"], mec="k", mew=0.3, label="Mw ≥ 7"),
     *[plt.Line2D([], [], ls="", marker="o", ms=4, color=LAYER[l], label=f"Slice {l + 1} hypocentre, weight × rate") for l in range(3)],
     plt.Rectangle((0, 0), 1, 1, color=ZONE, alpha=0.3, label="Seismogenic depth"), plt.Line2D([], [], color="k", lw=0.8, ls=(0, (3, 2)), label="Single layer"),
     plt.Line2D([], [], color="k", lw=0.9, label="Slab2 top")]
fig.legend(handles=h, loc="outside lower center", ncol=4, fontsize=5.5, frameon=False, handlelength=1.8, columnspacing=1.2)
P.save(fig, "inslab", "is_sections")
