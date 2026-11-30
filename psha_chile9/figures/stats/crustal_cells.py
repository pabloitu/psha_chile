"""Class of every crustal cell (forearc, arc, backarc, Patagonia) with the class polygons of the DATA run (psha9
stats/planes_figs.py, fig_cells, drawn here with Pablo's changes of 27 Nov: on the house basemap with the trench and
the coastline over the catalogue extent, half-transparent cells, the legend inside the map titled "Crustal domains"
with short labels)."""
import json

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import shapely

from stats_common import DAT, PF, ST, save

from psha9.common import plots as P
from psha9.common.plots import maps as M

CLS = {"forearc": "Forearc", "arc": "Arc", "backarc": "Backarc", "patagonia": "Patagonia"}
WIDTH = 2.6

P.apply()
cells = pd.read_csv(ST / "crustal_cell_class.csv")
x = cells.assign(k=cells.cls.map({c: i for i, c in enumerate(CLS)}))
w, h = M.panel_size(M.EXTENT, WIDTH)
fig = plt.figure(figsize=(w + 0.4, h + 0.3), layout="constrained")
ax = M.domain_map(fig, (1, 1, 1), M.EXTENT, labels="left", fs=7)
cmap = matplotlib.colors.ListedColormap([P.CLASS_COLOR[c] for c in CLS])
PF.mesh(ax, x, "k", cmap=cmap, vmin=-0.5, vmax=3.5, alpha=0.5)
for f in json.loads((DAT / "crustal_classes.geojson").read_text())["features"]:
    for p in getattr(shapely.geometry.shape(f["geometry"]), "geoms", [shapely.geometry.shape(f["geometry"])]):
        ax.plot(*p.exterior.xy, color="0.15", lw=0.4, transform=M.PC, zorder=4)
hs = [plt.Rectangle((0, 0), 1, 1, color=P.CLASS_COLOR[c], alpha=0.6) for c in CLS]
ax.legend(hs, list(CLS.values()), loc="center right", bbox_to_anchor=(0.97, 0.31), title="Crustal domains", fontsize=8, handlelength=1.8, handleheight=1.2, labelspacing=0.6,
          title_fontsize=8.5, frameon=False)
save(fig, "crustal_cells.png")
