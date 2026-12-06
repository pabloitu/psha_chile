"""Fault maps on the house colour basemap, north and south halves (block C items 2-4): database A against the CHAF
strands (Maldonado et al. 2021; 54 L), database A against database B (54 U, analysis only, B restricted), and the
model's faults (database A) in the colour of their crustal class with the class polygons (54 X, paper)."""
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely

import cr_common as K
from cr_common import BOX, box, P
from psha9.common.plots import maps as M

A = gpd.read_file(P.ROOT / "data" / "raw" / "faults" / "faults_A_2026-11-22.shp")
CH = gpd.read_file(P.ROOT / "data" / "raw" / "faults" / "chaf_pangea_v1_2026-11-15.shp")
B = gpd.read_file(P.ROOT / "data" / "restricted" / "faults" / "faults_B_2026-11-22.gpkg", layer="faults")
cls = pd.read_csv(K.RUN / "tables" / "fault_sources.csv").query("db == 'A' and fault_pad == 0").drop_duplicates("fid").set_index("fid").cls
A["cls"] = A.fid.map(cls).where(A.system != "Magallanes–Fagnano", "patagonia")
poly = gpd.read_file(P.run("data") / "crustal_classes.geojson")
P.apply()


def lines(ax, g, **kw):
    for p in shapely.get_parts(g.geometry.values):
        x = shapely.get_coordinates(p)
        ax.plot(x[:, 0], x[:, 1], transform=M.PC, solid_capstyle="round", **kw)


def two(name, layers, extra=None):
    w, h = M.panel_size(M.halves()[0][1], 3.35)
    fig = plt.figure(figsize=(2 * w + 0.2, h + 0.1), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.01, h_pad=0.01, wspace=0.02)
    for i, (tg, ext) in enumerate(M.halves()):
        ax = M.domain_map(fig, (1, 2, i + 1), ext, labels="left" if i == 0 else "right", trench=False)
        if extra:
            extra(ax)
        for g, kw in layers:
            lines(ax, g, **kw)
        if i == 0:
            hs = [plt.Line2D([], [], color=kw["color"], lw=max(kw["lw"], 1.2)) for _, kw in layers if kw.get("label")]
            box(ax.legend(hs, [kw["label"] for _, kw in layers if kw.get("label")], loc="lower left", fontsize=6, **BOX))
    print(P.save(fig, "crustal", name))


two("faults_A_chaf", [(CH, dict(color=P.SERIES[0], lw=1.6, alpha=0.9, zorder=3, label="CHAF strands")),
                      (A, dict(color="k", lw=0.8, zorder=4, label="Database A"))])
two("faults_A_B", [(B, dict(color=P.SERIES[1], lw=1.6, alpha=0.9, zorder=3, label="Database B (MASCSN26)")),
                   (A, dict(color="k", lw=0.8, zorder=4, label="Database A"))])


def classes(ax):
    for p in shapely.get_parts(poly.boundary.values):
        x = shapely.get_coordinates(p)
        ax.plot(x[:, 0], x[:, 1], color="0.25", lw=0.4, ls="--", transform=M.PC, zorder=2)


CN = {"forearc": "Forearc", "arc": "Arc", "backarc": "Backarc", "patagonia": "Patagonia"}
two("faults_model", [(A[A.cls == c], dict(color=P.CLASS_COLOR[c], lw=1.5, zorder=4, label=CN[c])) for c in CN] +
    [(A[A.cls.isna()], dict(color="0.3", lw=1.0, zorder=3))], classes)
print("A without class:", A.cls.isna().sum(), "of", len(A))
