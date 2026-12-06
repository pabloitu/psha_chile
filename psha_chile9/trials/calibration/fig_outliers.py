"""Trial, not used (CAT_04 item f): events with interface weight west of the western edge or > 50 km outside the
interface footprints and the Antarctic plane (outliers.csv), with the 1918 Copiapo locations."""
import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import common as K
from psha9.catalog import figs  # noqa: F401

D = K.ROOT / K.C.S["data"]
x = pd.read_csv(K.OUT / "outliers.csv")
fp = gpd.read_file(D / "interface_footprints.geojson")
fp = fp[(fp.segment == "margin") & (fp.bottom == 60)]
ap = gpd.read_file(D / "antarctic_plane.geojson")
ar = gpd.read_file(D / "crustal_area.geojson")
ed = gpd.read_file(D / "edge.geojson")
fig, ax = plt.subplots(1, 2, figsize=(8, 5.5), gridspec_kw={"width_ratios": [1, 1]})
for a, ext in zip(ax, [(-77, -66, -30, -14.5), (-79, -68, -56, -44)]):
    ar.boundary.plot(ax=a, color="#999999", lw=0.6)
    fp.plot(ax=a, color="#4682b4", alpha=0.25, lw=0)
    ap.plot(ax=a, color="#6baed6", alpha=0.35, lw=0)
    ed.plot(ax=a, color="k", lw=0.8)
    for rule, col in (("hint", "#c0141c"), ("great_no_depth", "#8c6d1f"), ("antarctic", "#2166ac")):
        q = x[x.rule == rule]
        a.scatter(q.lon, q.lat, s=4 + 3.5 ** (q.mw - 4), color=col, edgecolor="w", lw=0.4, zorder=5,
                  label={"hint": "literature class", "great_no_depth": "Mw ≥ 8 without depth (rule)", "antarctic": "Antarctic interface (rule)"}[rule])
    a.set(xlim=ext[:2], ylim=ext[2:], aspect=1 / np.cos(np.radians(np.mean(ext[2:]))))
ax[0].annotate("", xy=(-70.65, -26.462), xytext=(-73.464, -27.275), arrowprops=dict(arrowstyle="-|>", color="#c0141c", lw=1))
ax[0].scatter([-70.65], [-26.462], marker="*", s=90, color="#c0141c", edgecolor="k", lw=0.4, zorder=6, label="1918 at the ISC-GEM epicentre")
h, l = ax[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=2, frameon=False, fontsize=7)
for a in ax:
    a.set(xlabel="longitude", ylabel="latitude")
fig.tight_layout(rect=(0, 0.07, 1, 1))
fig.savefig(K.OUT / "fig_outliers.png", dpi=200, bbox_inches="tight")
