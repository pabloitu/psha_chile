"""Trial, not used by the pipeline (Brief IF_07, Pablo 5 Dec). The geometry of the master segments beside the seven
segments of the tree now, in the format of the segment-limit figures (figures/data/seg_pa_rm.py; figures/data/seg_common
unchanged): the units on the frozen footprints (edge to 50 km) with their limits and Mmax, each map with the
rupture-extent bars beside it (violet where the catalogue gives the event Mw >= 8.5). Right: the limit at 25.5 deg S
(cut along the parallel, as master.py); the limit at 26 deg S of the frozen footprints is the dashed line.

Usage: python trials/master_segments/geometry.py
"""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import shapely

TD = Path(__file__).resolve().parent
ROOT = TD.parents[1]
sys.path.insert(0, str(ROOT / "figures" / "data")); sys.path.insert(0, str(ROOT / "figures"))
import seg_common as S
from style import BOX, box

from psha9.common import plots as P
from psha9.common.plots import maps as M

EXT = (-78.0, -65.0, -46.5, -15.0)
LAT = 25.5
C = S.COL
MX = pd.read_csv(TD / "master_units.csv").query("variant == 'm255'").set_index("unit").mmax
OWN = pd.read_csv(ROOT / "runs/stats/stats-11/fits.csv").query("shape == 'taper'").set_index("unit").mmax

P.apply(7)
fp = gpd.read_file(P.run("data") / "interface_footprints.geojson")
fp = fp[(fp.bottom == 50) & (fp.segment != "margin")].set_index("segment").geometry
south = shapely.box(-85, -30.5, -60, -LAT)
# (north, south, label, colour, polygon)
NOW = [(15.5, 19.1, "S Peru–Arica", C[0], fp["seg7"]), (19.1, 23.3, "N Chile", C[1], fp["seg6"]), (23.3, 26, "Antofagasta", C[2], fp["seg5"]),
       (26, 29.9, "Atacama", C[3], fp["seg4"]), (29.9, 32, "Illapel", C[4], fp["seg3"]), (32, 37, "Central", C[5], fp["seg2"]),
       (37, 45.55, "Southern", C[6], fp["seg1"])]
NOW = [(a, b, f"{lab}\n$M_\\mathrm{{max}}$ {OWN[f'seg{7 - i}']:.1f}", c, g) for i, (a, b, lab, c, g) in enumerate(NOW)]
MAS = [(15.5, 19.1, "seg7", C[0], fp["seg7"]), (19.1, 23.3, "seg6", C[1], fp["seg6"]), (23.3, LAT, "n255", C[2], fp["seg5"].difference(south)),
       (LAT, 29.9, "s255", C[3], shapely.union_all([fp["seg4"], fp["seg5"].intersection(south)])),
       (29.9, 37, "m23", C[4], shapely.union_all([fp["seg3"], fp["seg2"]])), (37, 45.55, "seg1", C[6], fp["seg1"])]
MAS = [(a, b, f"{b:g}–{a:g}° S\n$M_\\mathrm{{max}}$ {MX[u]:.1f}", c, g) for a, b, u, c, g in MAS]
SCHEMES = [("Seven segments (tree now)", "if-06; limits: docs/methods/SEGMENTATION.md; own a, b and Mmax per segment", NOW, ()),
           ("Master segments", "limits at persistent barriers (philibosian_2020 pp. 7, 10; molina_2021 pp. 19–20); the margin's b and rate per km²",
            MAS, (26,))]

w, h = M.panel_size(EXT, 2.9)
fig = plt.figure(figsize=(3.4 * w + 0.8, h + 0.7), layout="constrained")
fig.get_layout_engine().set(w_pad=0.02, wspace=0.25)
gs = fig.add_gridspec(1, 2)
for k, (name, src, segs, alt) in enumerate(SCHEMES):
    ax = M.domain_map(fig, (gs[k],), EXT, labels="left" if k == 0 else "bottom", dlat=3.0, fs=6)
    for a, b, lab, c, g in segs:
        ax.add_geometries([g], M.PC, fc=c, ec="k", lw=0.5, alpha=0.75, zorder=3)
        ax.text(EXT[0] + 0.2, -(a + b) / 2, lab, fontsize=5.8, va="center", transform=M.PC, zorder=5, bbox=dict(fc="w", ec=c, lw=0.8, alpha=0.9, pad=2))
    for y in sorted({y for a, b, *_ in segs for y in (a, b)}):
        ax.plot([EXT[0], -68.4], [-y, -y], c="k", lw=0.8, transform=M.PC, zorder=4)
        ax.text(-68.3, -y, f"{y:g}° S", fontsize=6, va="center", transform=M.PC, zorder=5)
    for y in alt:
        ax.plot([EXT[0], -68.4], [-y, -y], c="k", lw=0.7, ls=(0, (3, 2)), transform=M.PC, zorder=4)
        ax.text(-68.3, -y - 0.12, f"{y:g}° S (now)", fontsize=5.2, va="center", color="0.25", transform=M.PC, zorder=5)
    ax.set_title(name, fontsize=7.5)
    ax.text(0.0, -0.045, src, fontsize=5.2, va="top", transform=ax.transAxes)
    S.ruptures(ax, EXT, width=0.62)
box(fig.axes[0].legend(handles=S.bar_handles(), loc="lower right", bbox_to_anchor=(0.985, 0.075), fontsize=6, handlelength=1.6, **BOX))
fig.savefig(TD / "geometry.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
print(TD / "geometry.png")
