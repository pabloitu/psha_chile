"""CAT_08 trial (not used): maps of the three trial planes next to the current one, in the frame of figure 39 N
(figures/data/zoom_45_47S.py, gray basemap without the trench), and an E-W section across Taitao.

Usage: python trials/antarctic_rule/figs.py
"""
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P
from psha9.common.plots import maps as M
from psha9.catalog import classify as C

D = Path(__file__).parent
EXT = [-79.0, -71.0, -52.5, -44.5]
CASES = {"a4555": -45.55, "b4620": -46.2, "c4700": -47.0}
TITLE = {"off": "Current rule (cat-23)", "a4555": "Plane from 45.55° S", "b4620": "Plane from 46.2° S", "c4700": "Plane from 47.0° S"}
CR, IS, IF, ANT = P.FAMILY_COLOR["crustal"], P.FAMILY_COLOR["in-slab"], P.FAMILY_COLOR["interface"], P.CLASS_COLOR["antarctic_interface"]
LAB = {"interface": "Interface", "antarctic_interface": "Antarctic interface", "intraslab_shallow": "In-slab shallow", "forearc": "Forearc",
       "arc": "Arc", "backarc": "Backarc", "patagonia": "Patagonia", "outer_rise": "Outer rise", "split": "Shared class"}
M.CFG["basemap"] = M.CFG["basemap_gray"]

P.apply(8)
d = P.run("data")
sh = lambda f: gpd.read_file(d / f"{f}.geojson")
fp = sh("interface_footprints")
pl = gpd.read_file(D / "planes.geojson")
cat = pd.read_csv(P.ROOT / "runs/catalog/cat-22/catalog.csv", low_memory=False,
                  usecols=["event_id", "time", "lon", "lat", "depth", "depth_sigma", "depth_kind", "mw", "nonquake"])
cat = cat[(cat.mw >= 4.45) & cat.nonquake.isna()]


def events(k):
    o = pd.read_csv(D / f"classes_{k}.csv", low_memory=False)
    c = cat.merge(o, on="event_id")
    c["show"] = P.show(c)
    return c.sort_values("mw").reset_index(drop=True)


E = {k: events(k) for k in ["off", *CASES]}

# maps
w, h = M.panel_size(EXT, 3.0)
fig = plt.figure(figsize=(4 * w + 0.8, h + 0.9))
for i, k in enumerate(["off", *CASES]):
    ax = M.domain_map(fig, ([0.04 + i * 0.24, 0.1, 0.22, 0.82],), EXT, labels="left" if i == 0 else None, dlat=1.0, fs=6, trench=False)
    c = E[k][E[k].lon.between(*EXT[:2]) & E[k].lat.between(*EXT[2:])]
    ax.scatter(c.lon, c.lat, s=M.size(c.mw, 0.5), c=[P.CLASS_COLOR.get(q, "0.3") for q in c.show], alpha=0.8, edgecolor="0.2", lw=0.25,
               transform=M.PC, zorder=4)
    for g, col, lw, ls in ((sh("crustal_area").geometry, CR, 0.8, "-"), (sh("inslab_area").geometry, IS, 0.8, "--"),
                           (fp[(fp.top == 0) & (fp.bottom == 50) & (fp.segment == "seg1")].geometry, IF, 0.8, "-"), (sh("edge").geometry, "k", 1.1, "-")):
        ax.add_geometries(g, M.PC, fc="none", ec=col, lw=lw, ls=ls, zorder=5)
    if k == "off":
        ax.add_geometries(sh("antarctic_plane").geometry, M.PC, fc="none", ec=ANT, lw=1.0, zorder=5)
    else:
        ax.add_geometries(pl[(pl.case == k) & (pl.kind == "footprint")].geometry, M.PC, fc="none", ec=ANT, lw=1.0, zorder=5)
        ax.add_geometries(pl[(pl.case == k) & (pl.kind == "contour_50km")].geometry, M.PC, fc="none", ec=ANT, lw=1.0, ls=(0, (3, 2)), zorder=5)
        ax.plot(EXT[:2], [CASES[k]] * 2, color="#555555", lw=0.5, ls=(0, (4, 3)), transform=M.PC, zorder=5)
    ax.plot(EXT[:2], [-45.55] * 2, color="#555555", lw=0.5, ls=(0, (1, 2)), transform=M.PC, zorder=5)
    ax.set_title(TITLE[k] + ("" if k == "off" else ", dip 15°"), fontsize=7)
seen = [q for q in LAB if any(q in set(E[k].show) for k in E)]
h1 = M.color_handles([P.CLASS_COLOR[q] for q in seen], [LAB[q] for q in seen], ms=4)
h2 = [plt.Line2D([], [], color="k", lw=1.1, label="Western edge"), plt.Line2D([], [], color=CR, lw=0.8, label="Crustal area"),
      plt.Line2D([], [], color=IS, lw=0.8, ls="--", label="In-slab area"), plt.Line2D([], [], color=IF, lw=0.8, label="Interface, edge to 50 km"),
      plt.Line2D([], [], color=ANT, lw=1.0, label="Antarctic plane (current 30°, new 15°)"),
      plt.Line2D([], [], color=ANT, lw=1.0, ls=(0, (3, 2)), label="New plane, 50 km contour")]
fig.legend(handles=h1 + h2, loc="lower center", ncol=7, fontsize=6, frameon=False)
fig.savefig(D / "maps_cases.png", dpi=200)
plt.close(fig)

# section across Taitao
LAT, HALF = -46.4, 0.25
la, lo = C.an_plane(LAT - 0.0, 15.0, 5.0, 50.0)[2][-1], None
xy = C.an_plane(-45.55, 15.0, 5.0, 50.0)[2]
x0 = np.interp(LAT, xy[:, 1], xy[:, 0])
km = lambda lon: (lon - x0) * 111.195 * np.cos(np.radians(LAT))
x = np.linspace(0, 260, 100)
fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.4), sharey=True)
for ax, k in zip(axs, ["off", "a4555"]):
    c = E[k][(E[k].lat - LAT).abs() <= HALF]
    ax.fill_between(x, np.clip(5 + x * np.tan(np.radians(15)), None, 50) - 15, np.clip(5 + x * np.tan(np.radians(15)), None, 50) + 15,
                    where=5 + x * np.tan(np.radians(15)) <= 50, color=ANT, alpha=0.18, lw=0, label="New plane ± 15 km")
    z15 = 5 + x * np.tan(np.radians(15))
    ax.plot(x[z15 <= 50], z15[z15 <= 50], color=ANT, lw=1.6, label="New plane, 15°")
    z30 = 5 + x * np.tan(np.radians(30))
    ax.plot(x[z30 <= 50], z30[z30 <= 50], color="0.3", lw=1.0, ls="--", label="Current plane, 30°")
    q = c[c.depth_kind.isin(["measured", "low quality"]) & c.depth.notna()]
    col = [P.CLASS_COLOR.get(v, "0.3") for v in q.show]
    ax.errorbar(km(q.lon), q.depth, yerr=q.depth_sigma.clip(lower=5, upper=60), fmt="none", ecolor="0.5", lw=0.6, zorder=3)
    ax.scatter(km(q.lon), q.depth, s=M.size(q.mw, 0.8), c=col, edgecolor="0.2", lw=0.3, zorder=4)
    n = c[~c.index.isin(q.index)]
    ax.scatter(km(n.lon), np.full(len(n), -4), s=M.size(n.mw, 0.8), c=[P.CLASS_COLOR.get(v, "0.3") for v in n.show], marker="v",
               edgecolor="0.2", lw=0.3, zorder=4)
    for r in c[c.mw >= 5.5].itertuples():
        ax.annotate(f"{r.time[:10]} Mw {r.mw:.1f}", (km(r.lon), r.depth if np.isfinite(r.depth) else -4), fontsize=5, xytext=(3, 3),
                    textcoords="offset points")
    ax.axhline(0, color="0.6", lw=0.4)
    ax.set_title(TITLE[k] + ("" if k == "off" else " (46.2° S the same here)"), fontsize=7)
    ax.set_xlabel("Distance east of the AN\\SA trench at 46.4° S (km)")
    ax.set_xlim(-20, 260)
axs[0].set_ylim(80, -8)
axs[0].set_ylabel("Depth (km); triangles: no depth")
seen = [q for q in LAB if any(q in set(E[k][(E[k].lat - LAT).abs() <= HALF].show) for k in ("off", "a4555"))]
axs[1].legend(handles=M.color_handles([P.CLASS_COLOR[q] for q in seen], [LAB[q] for q in seen], ms=4) + axs[1].get_legend_handles_labels()[0],
              fontsize=6, loc="lower left")
fig.suptitle(f"Events Mw ≥ 4.5 within {HALF}° of {-LAT}° S; depth error bars σ (5–60 km)", fontsize=7)
fig.tight_layout()
fig.savefig(D / "section_taitao.png", dpi=200)
plt.close(fig)
print("written")
