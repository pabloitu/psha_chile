"""Trial: E-W sections of a trial classification (trials/data_classify/<tag>/cat), in the style of the psha_chile8 X4
class sections: every class coloured, events with weight < 1 as "shared", Slab2 top, topography (x `ex`) and the
crustal classes along the line as a bar on top; a map of the section at the left. One PNG per latitude in
<tag>/sections/. Trial, not used.
Usage: python sections.py <tag> [lat lat ...]
"""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd
import rasterio
import shapely

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from psha9.catalog.classify import slab_at
from psha9.data_processing import figs as F

R = F.ROOT
d = Path(__file__).parent / sys.argv[1]
lats = [float(x) for x in sys.argv[2:]] or [-16.3, -18.0, -20.3, -22.5, -24.0, -25.8, -27.0, -28.5, -30.3, -31.75,
                                            -32.3, -33.0, -35.0, -38.0]
half, x0, x1, zmax, ex, mmin = 0.225, -74.0, -64.0, 250.0, 3.0, 3.5
COL = {"interface": ("interface", "#2166ac"), "antarctic_interface": ("Antarctic interface", "#6baed6"),
       "intraslab_shallow": ("in-slab, shallow", "#f0505a"), "intraslab_intermediate": ("in-slab, intermediate depth", "#a50f15"),
       "jujuy_nest": ("Jujuy nest", "#6b3d1a"), "deep_focus": ("in-slab, deep focus", "#8c7b75"),
       "forearc": ("crustal, forearc", "#ffb000"), "arc": ("crustal, arc", "#2e8b57"),
       "backarc": ("crustal, backarc", "#8c6d1f"), "patagonia": ("crustal, Patagonia", "#c2a5cf"),
       "outside": ("crustal, outside the area", "#c8cdbf"), "outer_rise": ("outer rise", "#17a2a2"),
       "split": ("shared between classes", "#8a8a8a")}
plt.rcParams.update({"font.family": "Ubuntu", "font.size": 9})

c = pd.read_csv(d / "cat/catalog.csv", low_memory=False,
                usecols=["lon", "lat", "depth", "mw", "cls", "sub_interface", "sub_inslab", "sub_crustal"])
c = c[(c.mw >= mmin) & c.depth.notna()]
c["show"] = np.select([c.cls == "interface", c.cls == "in-slab", c.cls == "crustal", c.cls == "outer rise"],
                      [c.sub_interface, c.sub_inslab, c.sub_crustal, "outer_rise"], "split")
c = c[c.show.isin(list(COL))].sort_values("mw")
cl = gpd.read_file(d / "data/crustal_classes.geojson").set_index("cls").geometry
topo = rasterio.open(R.parent / "data/basemaps/basemap_chile_gray/topo_masked.tif")
xs = np.linspace(x0, x1, 1200)
size = lambda m: np.clip(m - 3.0, 0.3, 6) ** 2 * 5
(d / "sections").mkdir(exist_ok=True)
big = c[c.mw >= 4.5]

for y in lats:
    fig = plt.figure(figsize=(11, 4.6))
    mx = F.axes(fig, [0.0, 0.2, 0.2, 0.76], (-77, -64, -46, -16))
    F.basemap(mx, (-77, -64, -46, -16), 500)
    mx.scatter(big.lon, big.lat, s=0.8, c=[COL[k][1] for k in big.show], lw=0, transform=F.PC, zorder=2)
    mx.plot([x0, x1], [y, y], color="k", lw=1.2, ls="--", transform=F.PC, zorder=3)
    ax = fig.add_axes([0.26, 0.24, 0.72, 0.72])
    ax.set_facecolor("#e5e5e5")
    ax.grid(color="w", lw=1)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    if y <= -17:
        z = np.array([p[0] for p in topo.sample([(x, y) for x in xs])], float)
        z = np.where(z < -9000, np.nan, z) / 1e3 * ex
        ax.fill_between(xs, 0, -z, where=z > 0, color="#9a9a9a", lw=0, zorder=1)
        ax.plot(xs, -z, color="#555555", lw=0.5, zorder=1)
    line = shapely.LineString([(x0, y), (x1, y)])
    for k, g in cl.items():
        s = g.intersection(line)
        for p in getattr(s, "geoms", [s]):
            if not p.is_empty:
                bx = np.array(p.coords)[:, 0]
                ax.plot([bx.min(), bx.max()], [-6 * ex - 3, -6 * ex - 3], color=COL[k][1], lw=5, solid_capstyle="butt", zorder=2)
    ax.plot(xs, slab_at(xs, np.full(xs.size, y))[0], color="k", lw=1.4, zorder=4)
    e = c[(c.lat - y).abs() <= half]
    ax.scatter(e.lon, e.depth, s=size(e.mw), c=[COL[k][1] for k in e.show], alpha=0.85, lw=0.3, ec="w", zorder=3)
    for _, r in e[e.mw >= 7].iterrows():
        ax.annotate(f"M {r.mw:.1f}", (r.lon, r.depth), xytext=(4, 4), textcoords="offset points", fontsize=8, zorder=5)
    ax.set_xlim(x0, x1)
    ax.set_ylim(zmax, -6 * ex - 6)
    ax.set_yticks([0, 50, 100, 150, 200, 250])
    ax.set_xlabel("longitude (°)")
    ax.set_ylabel("depth (km)")
    ax.text(0.99, 0.03, f"{-y:.2f}° S ± 25 km, Mw ≥ {mmin}", transform=ax.transAxes, ha="right", fontsize=8)
    keys = [k for k in COL if k in set(e.show) or k in ("arc", "backarc", "forearc")]
    h = [Line2D([], [], ls="", marker="o", ms=6, mfc=COL[k][1], mec="w", label=COL[k][0]) for k in keys]
    h.append(Line2D([], [], color="k", lw=1.4, label="Slab2 top"))
    fig.legend(handles=h, loc="lower center", ncol=6, frameon=False, fontsize=8, bbox_to_anchor=(0.6, 0.0))
    fig.savefig(d / "sections" / f"section_{-y:05.2f}S.png", dpi=200)
    plt.close(fig)
print("sections", len(lats), d / "sections")
