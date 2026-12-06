"""DATA_03 choice a: the northern end, 13.5-20.5° S. Events of cat-07 by their largest class weight; new interface
segments; areas now (17.1° S) and the rough extension to 15.5° S."""
import sys

import cartopy.crs as ccrs
import cartopy.io.shapereader as shpreader
import geopandas as gpd
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from psha9.data_processing import figs as F

plt = F.plt
R = F.ROOT
shp, dr = R / "data/raw/shapes", R / "trials/data_shapes/draft_north"
c = pd.read_csv(R / "runs/catalog/cat-07/catalog.csv", usecols=["time", "lon", "lat", "depth", "mw", "w_interface", "w_inslab",
                                                                 "w_crustal", "w_outer_rise", "sub_inslab", "sub_crustal"])
c = c[(c.mw >= 4.5) & (c.lat > -20.5) & (c.lon.between(-78, -64))].sort_values("mw")
w = c[["w_interface", "w_inslab", "w_crustal", "w_outer_rise"]].fillna(0)
fam = w.idxmax(axis=1).str[2:]
c["k"] = np.select([fam == "interface", fam == "inslab", fam == "crustal"],
                   ["interface", c.sub_inslab.fillna("intraslab_shallow"), c.sub_crustal.fillna("outside")], "outer_rise")
c["k"] = c.k.replace({"crustal": "outside"})

fig = plt.figure(figsize=(6.9, 5.6))
ext = (-77.5, -64.5, -20.5, -13.5)
ax = F.axes(fig, [0.06, 0.15, 0.9, 0.82], ext)
ax.add_geometries(shpreader.Reader(shpreader.natural_earth("50m", "physical", "land")).geometries(), ccrs.PlateCarree(),
                  fc="#e6e6e6", ec="#9a9a9a", lw=0.4, zorder=0)
F.basemap(ax, ext, 900)
ax.scatter(c.lon, c.lat, s=F.size(c.mw), c=[F.CLASS.get(k, ("", "#999"))[1] for k in c.k], alpha=0.6, lw=0.15,
           edgecolor="#333", transform=F.PC, zorder=3)
fp = gpd.read_file(shp / "interface_footprints.geojson")
F.outline(ax, fp[(fp.bottom == 60) & fp.segment.isin(["seg6", "seg7"])].geometry, F.IF, 1.0)
F.outline(ax, gpd.read_file(shp / "interface_segment_limits.geojson").geometry, F.IF, 0.7, ":")
for k, col, ls in (("inslab", F.IS, "--"), ("crustal", F.CR, "-")):
    F.outline(ax, gpd.read_file(shp / f"{k}_area.geojson").geometry, col, 1.1, ls)
    F.outline(ax, gpd.read_file(dr / f"{k}_area.geojson").geometry, col, 0.6, ls)
F.outline(ax, gpd.read_file(R / "data/raw/shapes/western_edge.geojson").geometry, "k", 1.0, z=5)
ax.plot([-80, -60], [-15.5, -15.5], color="#555", lw=0.6, ls=(0, (4, 3)), transform=F.PC, zorder=5)
for n, x, y in (("Arica", -70.3126, -18.4783), ("Arequipa", -71.537, -16.409), ("Ilo", -71.34, -17.64)):
    ax.plot(x, y, "s", ms=3, color="k", transform=F.PC, zorder=6)
    ax.text(x + 0.12, y, n, transform=F.PC, fontsize=6, zorder=6)
ax.text(-77.3, -15.42, "box edge 15.5° S", transform=F.PC, fontsize=6)
extra = [Line2D([], [], color=F.IF, lw=1, label="interface seg6, seg7, edge–60 km"),
         Line2D([], [], color=F.IS, lw=1.1, ls="--", label="in-slab area now (thin: draft)"),
         Line2D([], [], color=F.CR, lw=1.1, label="crustal area now (thin: draft)")]
F.legend_classes(fig, [k for k in F.CLASS if k in set(c.k)], extra, ncol=4)
fig.savefig(R / "trials/data_choices/a03_northern_end.png", dpi=250)

n = c[c.lat > -17.1]
t = pd.DataFrame({"Mw ≥ 4.5": n.groupby("k").size(), "Mw ≥ 7": n[n.mw >= 7].groupby("k").size()}).fillna(0).astype(int)
print(t)
print(n[n.mw >= 7][["time", "lon", "lat", "depth", "mw", "k"]].to_string())
