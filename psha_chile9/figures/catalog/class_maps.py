"""Tectonic classes, one map per family (interface and outer rise, in-slab, crustal), Mw >= 4.5: each event in the
colour of the sub-class of its weight-1 class; events shared between classes grey in every family they take a weight
from. Ported from psha_chile8 catalog/classify_check.py (fig_maps) on the colour basemap with the trench; outlines of the family's area.
Audit note (2 B, Pablo 24 Nov): gentler magnitude scaling (GROW), the legend inside each panel with that panel's classes
and the count of events at and above the shown magnitude; legend boxes as approved on the class map (1 M)."""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shapely
from matplotlib.legend import Legend

from psha9.common import plots as P
from psha9.common.plots import maps as M

PANELS = [("Interface and outer rise", ["interface", "antarctic_interface", "outer_rise"], ["w_interface", "w_outer_rise"]),
          ("In-slab", ["intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "deep_focus"], ["w_inslab"]),
          ("Crustal", ["forearc", "arc", "backarc", "patagonia", "outside"], ["w_crustal"])]
W_SHARED = 0.2
GROW = 2.5
LABEL = {"interface": "Interface", "antarctic_interface": "Antarctic interface", "intraslab_shallow": "In-slab shallow",
         "intraslab_intermediate": "In-slab intermediate", "jujuy_nest": "Jujuy nest", "deep_focus": "Deep focus", "forearc": "Forearc",
         "arc": "Arc", "backarc": "Backarc", "patagonia": "Patagonia", "outside": "Outside the area", "outer_rise": "Outer rise"}
sys.path.insert(0, str(Path(__file__).parents[1]))
from style import BOX, box as frame  # noqa: E402

P.apply()
c = P.events()
d = P.run("data")
edge = shapely.get_coordinates(gpd.read_file(d / "edge.geojson").geometry.iloc[0])
fp = gpd.read_file(d / "interface_footprints.geojson")
lines = [[shapely.get_coordinates(g.boundary) for g in fp[(fp.segment == "margin") & (fp.bottom == 50)].geometry],
         [shapely.get_coordinates(g.boundary) for g in gpd.read_file(d / "inslab_area.geojson").geometry],
         [shapely.get_coordinates(p) for g in gpd.read_file(d / "crustal_classes.geojson").geometry for p in shapely.get_parts(g.boundary)]]
w, h = M.panel_size(M.EXTENT, 1.8)
fig = plt.figure(figsize=(3 * w + 0.3, h + 0.15), layout="constrained")
fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, wspace=0.01, hspace=0.0)
for i, (tag, keys, wc) in enumerate(PANELS):
    ax = M.domain_map(fig, (1, 3, i + 1), M.EXTENT, labels="left" if i == 0 else "bottom")
    sh = c[(c.show == "split") & (c[wc].sum(axis=1) >= W_SHARED)]
    ax.scatter(sh.lon, sh.lat, s=M.size(sh.mw, grow=GROW), c=P.CLASS_COLOR["split"], alpha=M.ALPHA, lw=0, transform=M.PC, zorder=3, rasterized=True)
    x = c[c.show.isin(keys)]
    ax.scatter(x.lon, x.lat, s=M.size(x.mw, grow=GROW), c=x.show.map(P.CLASS_COLOR), alpha=M.ALPHA, lw=0, transform=M.PC, zorder=4, rasterized=True)
    ax.plot(edge[:, 0], edge[:, 1], color="k", lw=0.6, transform=M.PC, zorder=5)
    for q in lines[i]:
        ax.plot(q[:, 0], q[:, 1], color="0.25", lw=0.4, ls="--", transform=M.PC, zorder=5)
    ax.text(0.03, 0.985, tag, transform=ax.transAxes, va="top", fontsize=7.5, zorder=6)
    n = x.show.value_counts()
    lab = [f"{LABEL[k]}: {n[k]:,}" for k in keys if k in n] + [f"Shared class: {len(sh):,}"]
    hc = M.color_handles([P.CLASS_COLOR[k] for k in keys if k in n] + [P.CLASS_COLOR["split"]], lab, ms=4)
    frame(ax.legend(handles=hc, loc="lower right", bbox_to_anchor=(0.985, 0.015), fontsize=5.5, labelspacing=0.4, handletextpad=0.3, **BOX))
a = fig.axes[0]
hs = [plt.scatter([], [], s=M.size(m, grow=GROW), c="0.4", edgecolors="none", label=f"{m:g}") for m in (5, 6, 7, 8, 9)]
ls = Legend(a, hs, [x.get_label() for x in hs], loc="lower left", bbox_to_anchor=(0.015, 0.015), title="Mw", fontsize=5.5,
            title_fontsize=5.5, labelspacing=0.9, **BOX)
frame(ls)
a.add_artist(ls)
P.save(fig, "catalog", "class_maps")
