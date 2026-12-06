"""Rough crustal sub-class polygons over the 17g crustal events (Mw >= 4.5), two panels."""
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

from psha9.data_processing import build as B, figs as F

c = gpd.read_file(B.ROOT / "data/raw/shapes/crustal_classes.geojson")
e = F.catalog()
e = e[e.family == "crustal"]
fig = plt.figure(figsize=(6.9, 6.6))
for i, ext in enumerate([(-76.5, -63, -36, -17), (-77.5, -63, -56.5, -36)]):
    ax = F.axes(fig, [0.04 + 0.49 * i, 0.1, 0.45, 0.88], ext)
    F.basemap(ax, ext)
    for _, r in c.iterrows():
        ax.add_geometries([r.geometry], crs=F.PC, facecolor=F.CLASS[r.cls][1], edgecolor=F.CLASS[r.cls][1], alpha=0.3, lw=0.8, zorder=2)
    F.events(ax, e, 0.8)
    F.outline(ax, gpd.read_file(B.ROOT / "data/raw/shapes/western_edge.geojson").geometry, "k", 1.0, z=5)
h = [Patch(facecolor=F.CLASS[k][1], alpha=0.5, label=F.CLASS[k][0]) for k in c.cls]
fig.legend(handles=h, loc="lower center", ncol=4, frameon=False, fontsize=6)
fig.savefig(B.ROOT / "trials/data_choices/c_crustal_classes.png", dpi=300)
