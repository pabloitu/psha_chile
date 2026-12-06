"""DATA_03 choice b (Q-79): crustal mechanisms of stats-04 around the arc, by Frohlich type (stats.yaml limits); the
reverse events in the arc labelled with their distance to the backarc polygon."""
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from matplotlib.lines import Line2D

from psha9.data_processing import figs as F

plt = F.plt
R = F.ROOT
m = pd.read_csv(R / "runs/stats/stats-04/mech_events.csv")
m = m[(m.family == "crustal") & m.sub_crustal.isin(["arc", "backarc", "forearc"])]
m["typ"] = np.select([m.pT >= 50, m.pB >= 60, m.pP >= 60], ["reverse", "strike-slip", "normal"], "oblique")
col = {"reverse": "#b2182b", "strike-slip": "#2166ac", "normal": "#1b7837", "oblique": "#9a9a9a"}
c = gpd.read_file(R / "data/raw/shapes/crustal_classes.geojson").set_index("cls").geometry
arc, back = c["arc"], c["backarc"]
cea = "+proj=cea +lat_ts=-30"
L = gpd.GeoSeries([back], crs=F.PC.proj4_init).to_crs(cea).iloc[0]
r = m[(m.sub_crustal == "arc") & (m.typ == "reverse")].copy()
r["km"] = gpd.GeoSeries(gpd.points_from_xy(r.lon, r.lat), crs=F.PC.proj4_init).to_crs(cea).distance(L).div(1e3).round(0).values

fig = plt.figure(figsize=(6.9, 6.4))
for i, ext in enumerate([(-72.5, -66, -31, -17), (-74, -67.5, -45, -31)]):
    ax = F.axes(fig, [0.04 + 0.49 * i, 0.1, 0.45, 0.88], ext)
    F.basemap(ax, ext, 1200)
    ax.add_geometries([arc], F.PC, fc=F.CLASS["arc"][1], alpha=0.2, ec=F.CLASS["arc"][1], lw=1.2, zorder=1)
    x = m[m.lon.between(*ext[:2]) & m.lat.between(*ext[2:])].sort_values("mw")
    ax.scatter(x.lon, x.lat, s=F.size(x.mw) * 1.5, c=[col[t] for t in x.typ], lw=0.3, ec="k", alpha=0.85,
               transform=F.PC, zorder=4)
    for _, e in r[r.lon.between(*ext[:2]) & r.lat.between(*ext[2:])].iterrows():
        ax.text(e.lon + 0.15, e.lat, f"{e.time[:4]} {e.mw:.1f}, {e.km:.0f} km{'' if e.inside else ' *'}",
                transform=F.PC, fontsize=5.5, zorder=6)
h = [Line2D([], [], ls="", marker="o", ms=5, mfc=v, mec="k", mew=0.3, label=k) for k, v in col.items()]
h += [Line2D([], [], ls="", marker="s", ms=6, mfc=F.CLASS["arc"][1], alpha=0.5, mec=F.CLASS["arc"][1], label="arc polygon")]
fig.legend(handles=h, loc="lower center", ncol=7, frameon=False, fontsize=6)
fig.savefig(R / "trials/data_choices/b03_arc_backarc.png", dpi=250)
print(r[["time", "lon", "lat", "depth", "mw", "w", "inside", "km"]].sort_values("lat", ascending=False).to_string())
