"""DATA_03 choice d: the half-height arc (trials/data_shapes/arc_fwhm) against the draft arc, over topography,
volcanoes, the trial crustal classes of t1 and the crustal mechanisms, 17-46° S. Trial, not used."""
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from matplotlib.lines import Line2D
from rasterio.enums import Resampling

from psha9.data_processing import figs as F

R = F.ROOT
a = gpd.read_file(R / "trials/data_shapes/arc_fwhm/arc_fwhm.geojson").geometry.iloc[0]
c = gpd.read_file(R / "data/raw/shapes/crustal_classes.geojson").set_index("cls").geometry
v = gpd.read_file(R / "trials/data_qgis/volcanoes/volcanoes_gvp.shp")
e = gpd.read_file(R / "trials/data_classify/t1/qgis/cat07_events_crustal.geojson")
m = pd.read_csv(R / "runs/stats/stats-04/mech_events.csv")
m = m[m.family == "crustal"]
m["typ"] = np.select([m.pT >= 50, m.pB >= 60, m.pP >= 60], ["reverse", "strike-slip", "normal"], "oblique")
col = {"reverse": "#b2182b", "strike-slip": "#2166ac", "normal": "#1b7837", "oblique": "#9a9a9a"}
fig = plt.figure(figsize=(6.9, 7.4))
with rasterio.open(R.parent / "data/basemaps/basemap_chile_gray/topo_masked.tif") as r:
    for i, ext in enumerate([(-72.5, -65.0, -31.5, -17.0), (-75.5, -68.0, -46.0, -31.5)]):
        ax = F.axes(fig, [0.05 + 0.49 * i, 0.1, 0.44, 0.88], ext)
        w = rasterio.windows.from_bounds(ext[0], ext[2], ext[1], ext[3], r.transform)
        z = r.read(1, window=w, out_shape=(int(w.height / 6), int(w.width / 6)), resampling=Resampling.average)
        bb = rasterio.windows.bounds(w, r.transform)
        z = np.where(z < -1000, np.nan, z)
        ax.contourf(np.linspace(bb[0], bb[2], z.shape[1]), np.linspace(bb[3], bb[1], z.shape[0]), z,
                    levels=[0, 1000, 2000, 3000, 4000, 7000], cmap="Greys", alpha=0.5, transform=F.PC, zorder=0)
        ax.add_geometries([a], F.PC, fc="#e7298a", alpha=0.15, ec="#e7298a", lw=1.2, zorder=2)
        ax.add_geometries([c["arc"]], F.PC, fc="none", ec=F.CLASS["arc"][1], lw=1.4, zorder=2)
        ax.scatter(e.lon, e.lat, s=F.size(e.mw), c=[F.CLASS.get(k, ("", "#999"))[1] for k in e.subclass], alpha=0.6,
                   lw=0.15, ec="#333", transform=F.PC, zorder=3)
        ax.scatter(m.lon, m.lat, s=F.size(m.mw) * 2.5, marker="*", c=[col[t] for t in m.typ], lw=0.3, ec="k",
                   transform=F.PC, zorder=4)
        ax.scatter(v.lon, v.lat, s=12, marker="^", c="#d95f02", ec="k", lw=0.3, transform=F.PC, zorder=5)
h = [Line2D([], [], color="#e7298a", lw=1.2, label="arc at half height"), Line2D([], [], color=F.CLASS["arc"][1], lw=1.4,
     label="arc draft"), Line2D([], [], ls="", marker="^", mfc="#d95f02", mec="k", label="volcano")]
h += [Line2D([], [], ls="", marker="*", ms=7, mfc=v_, mec="k", mew=0.3, label=k) for k, v_ in col.items()]
fig.legend(handles=h, loc="lower center", ncol=7, frameon=False, fontsize=6)
fig.savefig(R / "trials/data_choices/arc_fwhm.png", dpi=250)
