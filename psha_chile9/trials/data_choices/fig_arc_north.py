"""DATA_03, arc in the north: elevation contours (topo_masked.tif of the repo basemap, 15"), GVP volcanoes, the arc
polygon, cat-07 crustal events and stats-04 crustal mechanisms, 17-31° S. Trial, not used."""
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from matplotlib.lines import Line2D
from rasterio.enums import Resampling

from psha9.data_processing import figs as F

R = F.ROOT
ext = (-73.0, -65.0, -31.0, -15.5)
with rasterio.open(R.parent / "data/basemaps/basemap_chile_gray/topo_masked.tif") as r:
    w = rasterio.windows.from_bounds(ext[0], ext[2], ext[1], ext[3], r.transform)
    z = r.read(1, window=w, out_shape=(int(w.height / 4), int(w.width / 4)), resampling=Resampling.average)
    b = rasterio.windows.bounds(w, r.transform)
z = np.where(z < -1000, np.nan, z)
x = np.linspace(b[0], b[2], z.shape[1])
y = np.linspace(b[3], b[1], z.shape[0])

c = gpd.read_file(R / "data/raw/shapes/crustal_classes.geojson").set_index("cls").geometry
v = gpd.read_file(R / "trials/data_qgis/volcanoes/volcanoes_gvp.shp")
e = gpd.read_file(R / "trials/data_qgis/cat07/cat07_events_crustal.geojson")
e = e[e.mw >= 4.0]
m = pd.read_csv(R / "runs/stats/stats-04/mech_events.csv")
m = m[m.family == "crustal"]
m["typ"] = np.select([m.pT >= 50, m.pB >= 60, m.pP >= 60], ["reverse", "strike-slip", "normal"], "oblique")
col = {"reverse": "#b2182b", "strike-slip": "#2166ac", "normal": "#1b7837", "oblique": "#9a9a9a"}

fig = plt.figure(figsize=(5.2, 8.6))
ax = F.axes(fig, [0.1, 0.1, 0.85, 0.88], ext)
ax.contourf(x, y, z, levels=[0, 1000, 2000, 3000, 3500, 4000, 7000], cmap="Greys", alpha=0.55, transform=F.PC, zorder=0)
cs = ax.contour(x, y, z, levels=[2000, 3500], colors=["#7a5c2e", "#2f2f2f"], linewidths=[0.6, 0.6], transform=F.PC, zorder=1)
ax.add_geometries([c["arc"]], F.PC, fc="none", ec=F.CLASS["arc"][1], lw=1.6, zorder=2)
old = R / "trials/data_shapes/before_data03/crustal_classes_after_b.geojson"
if old.exists():
    o = gpd.read_file(old).set_index("cls").geometry["arc"]
    ax.add_geometries([o], F.PC, fc="none", ec=F.CLASS["arc"][1], lw=0.9, ls="--", zorder=2)
ax.scatter(e.lon, e.lat, s=F.size(e.mw), c=[F.CLASS.get(k, ("", "#999"))[1] for k in e.subclass], alpha=0.6, lw=0.15,
           ec="#333", transform=F.PC, zorder=3)
ax.scatter(m.lon, m.lat, s=F.size(m.mw) * 2.5, marker="*", c=[col[t] for t in m.typ], lw=0.3, ec="k",
           transform=F.PC, zorder=4)
ax.scatter(v.lon, v.lat, s=14, marker="^", c="#d95f02", ec="k", lw=0.3, transform=F.PC, zorder=5)
h = [Line2D([], [], color=F.CLASS["arc"][1], lw=1.6, label="arc (dashed: before the draft)"),
     Line2D([], [], color="#7a5c2e", lw=0.6, label="2000 m"), Line2D([], [], color="#2f2f2f", lw=0.6, label="3500 m"),
     Line2D([], [], ls="", marker="^", mfc="#d95f02", mec="k", label="Holocene volcano (GVP)")]
h += [Line2D([], [], ls="", marker="*", ms=7, mfc=v_, mec="k", mew=0.3, label=k) for k, v_ in col.items()]
h += [Line2D([], [], ls="", marker="o", ms=5, mfc=F.CLASS[k][1], mec="#333", mew=0.3, label=F.CLASS[k][0])
      for k in ("forearc", "arc", "backarc", "outside")]
fig.legend(handles=h, loc="lower center", ncol=4, frameon=False, fontsize=5.5)
fig.savefig(R / "trials/data_choices/arc_north.png", dpi=250)
