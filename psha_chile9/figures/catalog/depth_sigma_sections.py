"""Depth errors along trench-normal sections (topic 17 M: trials/depth_error/sections_sigma.py on cat-10, redrawn on the
classified catalogue of config/fig.yaml in the section format of 37 AH/AI: figures/stats/inslab_sections.py, whose
projection, slab, relief and swath map are imported): Mw >= 4.5 events with a measured depth within ±25 km of the line
at 20.3, 30.3 and 35.0° S (the trial's latitudes), as dots in the colour of their class, each with a vertical bar of
± its depth sigma coloured by where the sigma comes from (depth_sigma_kind: reported by the source, the tables per
source and depth range, literature; D-CAT-14, at least catalog.yaml depth.sigma.floor); the Slab2 plate and the
interface band (slab top ± w where the top is not below `top`, config/catalog.yaml). The trial's grey part added by the
5 km minimum is not drawn: cat-23 keeps the final sigma only."""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
import shapely

sys.path.insert(0, str(Path(__file__).parents[1] / "stats"))
from inslab_sections import EXAG, SWATH, TOPO, X0, X1, profile, project, slab, unproject  # noqa: E402

from psha9.catalog import classify as C  # noqa: E402
from psha9.catalog.class_figs import show  # noqa: E402
from psha9.common import plots as P  # noqa: E402
from psha9.common.plots import maps as M  # noqa: E402

LATS, STRIP, ZMAX = [-20.3, -30.3, -35.0], 25.0, 250.0
I = C.S["interface"]
KC = {"reported": "#2a78b5", "table": "#e0a030", "literature": "#7b4fa0", "low quality": "0.4"}
KN = {"reported": "Reported by the source", "table": "Table per source and depth", "literature": "Literature", "low quality": "Low quality"}

c = pd.read_csv(P.run("classes") / "catalog.csv", low_memory=False)
c = c[(c.mw >= 4.45) & c.depth.notna() & (c.depth_kind == "measured")].copy()
c["show"] = show(c)
c = c.sort_values("mw")
top, ftop = slab("dep")
_, fthk = slab("thk")
tr = gpd.read_file(P.ROOT / P.CFG["outlines"]["trench"]).geometry
line = shapely.line_merge(shapely.union_all(tr))
line = max(line.geoms, key=lambda q: q.length) if line.geom_type != "LineString" else line
prof = [profile(line, la) for la in LATS]
names = "ABC"
P.apply(6.5)
fig = plt.figure(figsize=(6.9, 6.4), layout="constrained")
fig.get_layout_engine().set(w_pad=0.02, h_pad=0.02, wspace=0.02, hspace=0.02)
gs = fig.add_gridspec(3, 2, width_ratios=[1.0, 2.9])
ext = [-76.5, -65.5, -37.0, -18.5]
m = M.domain_map(fig, (gs[:, 0],), ext, labels="left", dlat=3.0, fs=5.5, trench=True)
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
seen = set()
for i, (pr, lat, nm) in enumerate(zip(prof, LATS, names)):
    ax = fig.add_subplot(gs[i, 1])
    P.darkgrid(ax)
    x = np.arange(X0, X1 + 1, 5.0)
    lo, la = unproject(x, x * 0, pr)
    zt = ftop(np.c_[la, lo])
    zb = zt + fthk(np.c_[la, lo])
    ax.fill_between(x, zt, zb, color="0.55", alpha=0.12, lw=0, zorder=1.5)
    ax.plot(x, zb, color="0.4", lw=0.4, zorder=3)
    ok = zt <= I["top"]
    ax.fill_between(x, np.where(ok, zt + I["offset"] - I["w"], np.nan), np.where(ok, zt + I["offset"] + I["w"], np.nan),
                    color=P.CLASS_COLOR["interface"], alpha=0.2, lw=0, zorder=1.6)
    ax.plot(x, zt, color="k", lw=0.9, zorder=3)
    r = np.array([q[0] for q in topo.sample(zip(lo, la))], float) / 1e3
    r = np.where(r < -15, np.nan, r)
    d = -np.where(r > 0, r * EXAG, r)
    ax.fill_between(x, 0, d, where=d > 0, color="#a9cce3", lw=0, zorder=1)
    ax.fill_between(x, d, 0, where=d < 0, color="0.55", lw=0, zorder=1)
    ax.plot(x, d, color="0.3", lw=0.4, zorder=2)
    u, v = project(c.lon.to_numpy(), c.lat.to_numpy(), pr)
    k = (np.abs(v) <= STRIP) & (u >= X0) & (u <= X1)
    e = c[k]
    ue = u[k]
    sg = e.depth_sigma.to_numpy(float)
    ax.vlines(ue, e.depth - sg, e.depth + sg, color=[KC.get(q, "0.4") for q in e.depth_sigma_kind], lw=0.6, alpha=0.8, zorder=4)
    ax.scatter(ue, e.depth, s=np.clip(e.mw - 3.5, 0.3, 5) ** 2 * 1.4, c=[P.CLASS_COLOR.get(q, "0.55") for q in e.show], lw=0.2, ec="w", zorder=5)
    for xx, r_ in zip(ue[e.mw.to_numpy() >= 6.95], e[e.mw >= 6.95].itertuples()):
        ax.annotate(f"{r_.time[:4]} {r_.mw:.1f}", (xx, r_.depth), xytext=(3, -4), textcoords="offset points", fontsize=4.8, zorder=6)
    seen |= set(e.show)
    kc = e.depth_sigma_kind.value_counts()
    ax.axvline(0, color="0.3", lw=0.5, zorder=3)
    ax.set(xlim=(X0, X1), ylim=(ZMAX, yb + 2), aspect=1, yticks=[0, 50, 100, 150, 200, 250])
    ax.text(0.98, 0.05, f"{nm}  {-lat:.1f}° S, ± {STRIP:.0f} km", transform=ax.transAxes, ha="right", va="bottom", fontsize=7)
    ax.tick_params(labelbottom=i == 2, length=0)
    ax.set_ylabel("Depth (km)")
    print(nm, len(e), kc.to_dict(), "median sigma", e.groupby("depth_sigma_kind").depth_sigma.median().round(1).to_dict())
ax.set_xlabel("Distance from the trench (km)")
h = [plt.Line2D([], [], color=KC[q], lw=1.2, label=f"σ: {KN[q]}") for q in KC if q != "low quality"]
h += [plt.Line2D([], [], color="k", lw=0.9, label="Slab2 top"), plt.Rectangle((0, 0), 1, 1, color=P.CLASS_COLOR["interface"], alpha=0.3, label=f"Interface band ± {I['w']:g} km")]
lab = {}
for q in P.CLASS_COLOR:
    if q in seen:
        nm = "Shared class" if q == "split" else P.CLASS_NAME.get(q, q)
        lab.setdefault(nm[0].upper() + nm[1:], P.CLASS_COLOR[q])
h += [plt.Line2D([], [], ls="", marker="o", ms=3.5, color=v, mec="w", label=k) for k, v in lab.items()]
fig.legend(handles=h, loc="outside lower center", ncol=5, fontsize=5.5, frameon=False, handlelength=1.6, columnspacing=1.0)
P.save(fig, "catalog", "depth_sigma_sections")
