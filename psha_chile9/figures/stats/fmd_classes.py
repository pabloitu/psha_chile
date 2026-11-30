"""Frequency-magnitude distributions of the in-slab (top row) and crustal classes (topic 27 X: psha9 stats/figs.py
fig_classes on the STATS run of config/fig.yaml), page width. Pablo, 26 Nov: the minimaps as in the psha_chile8
figure, the in-slab area with its shallow band (slab top above `shallow_top` of config/catalog.yaml, Slab2) and the
Jujuy nest, and the crustal classes, on the house basemap with their outlines, two maps in the free cell."""
import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
import yaml

from fmd_common import DAT, events, fit, named_events, table, units
from stats_common import FG, save

from psha9.common import plots as P
from psha9.common.plots import maps as M

MAP_EXT = [-76.5, -63.5, -56.0, -15.5]
CAT = yaml.safe_load((P.ROOT / "config" / "catalog.yaml").read_text())
IS = CAT["classify"]["inslab"]


def shallow(area):
    """The part of the in-slab area where the Slab2 top is above shallow_top (km): the shallow in-slab sub-class."""
    g = pd.read_csv(P.ROOT / CAT["classify"]["slab"].format(k="dep"), names=["lon", "lat", "z"])
    g["lon"] = g.lon - 360
    q = g.pivot(index="lat", columns="lon", values="z")
    cs = plt.figure().add_subplot().contourf(q.columns, q.index, -q.to_numpy(float), levels=[-1, IS["shallow_top"]])
    polys = [shapely.Polygon(p) for path in cs.get_paths() for p in path.to_polygons() if len(p) > 3]
    plt.close()
    return shapely.union_all([p.buffer(0) for p in polys]).intersection(area)
U = units()
d = events()
FG.rc()
fig, ax = plt.subplots(2, 4, figsize=(6.9, 3.9))
for k, (a, u) in enumerate(zip([*ax[0, :3], *ax[1]], FG.CLASSES)):
    f, tb = fit(u), table(u)
    nm = U[u]["name"].replace(", ", "\n")
    FG.fmd(a, d, u, U[u], f, tb, FG.CLASS_LIM["x"], loc="upper right", name=nm[0].upper() + nm[1:])
    for i, (mw, lab) in enumerate(sorted(named_events(d, u, tb))):
        y = 0.06 + 0.075 * i
        a.plot(mw, y, "o", ms=3.5, mfc="white", mec=FG.INK, mew=0.7, transform=a.get_xaxis_transform(), zorder=5)
        left = mw > 7.3
        a.text(mw + (-0.1 if left else 0.1), y, lab, transform=a.get_xaxis_transform(), fontsize=5, color="0.25", va="center",
               ha="right" if left else "left", zorder=5)
    a.set_ylim(*FG.CLASS_LIM["y"])
    a.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(1))
    a.tick_params(labelleft=a in ax[:, 0], labelbottom=k >= 3)
for a in ax[:, 0]:
    a.set_ylabel("Annual rate", fontsize=7)
for a in ax[-1]:
    a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
fig.subplots_adjust(left=0.065, right=0.995, top=0.99, bottom=0.17, wspace=0.07, hspace=0.07)
# the two minimaps in the free cell: in-slab area, crustal classes
ax[0, 3].remove()
gs = ax[0, 0].get_gridspec()[0, 3].subgridspec(1, 2, wspace=0.08)
cl = gpd.read_file(DAT / "crustal_classes.geojson").set_index("cls").geometry
ins = gpd.read_file(DAT / "inslab_area.geojson").geometry.union_all()
nest = shapely.Point(IS["nest"]["lon"], IS["nest"]["lat"]).buffer(IS["nest"]["radius_deg"])
for j, polys in enumerate([[(P.CLASS_COLOR["intraslab_intermediate"], ins)], [(P.CLASS_COLOR[c], cl[c]) for c in FG.S["crustal"]["units"]]]):
    m = M.domain_map(fig, (gs[j],), MAP_EXT, labels=None, trench=False)
    for col, g in polys:
        m.add_geometries([g], M.PC, fc=col, ec="0.2", lw=0.4, alpha=0.6, zorder=3)
    if j == 0:
        m.add_geometries([shallow(ins)], M.PC, fc=P.CLASS_COLOR["intraslab_shallow"], ec="0.2", lw=0.3, alpha=0.8, zorder=3.5)
        m.add_geometries([nest], M.PC, fc=P.CLASS_COLOR["jujuy_nest"], ec="0.2", lw=0.4, alpha=0.8, zorder=3.6)
    for s in m.spines.values():
        s.set_edgecolor("0.3")
        s.set_linewidth(0.5)
    if j == 1:
        for la in (-20, -30, -40, -50):
            m.text(MAP_EXT[1] + 0.4, la, f"{-la}°S", fontsize=5, va="center", ha="left", color="0.3", transform=M.PC, clip_on=False)
h, l, kw = FG.handles(U["intraslab_intermediate"], events=True)
fig.legend(h, l, loc="lower center", ncol=len(h), fontsize=6, frameon=False, handlelength=2.8, bbox_to_anchor=(0.5, 0), **kw)
save(fig, "fmd_classes.png")
