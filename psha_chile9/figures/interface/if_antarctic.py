"""The Antarctic interface source on the house basemap (topic 59 A: presentations/261104_catalog_review ant_geometry,
redrawn in the house style on the DATA and IF runs of config/fig.yaml): the plane of data-09 (antarctic_plane_edges.csv,
dip 30°, top 5 km to 50 km, north end 45.55° S, config/data.yaml) with its nine depth edges, the PB2002 AN\\SA trench
and the Antarctic trench outline, and the southern end of the Nazca footprint to 50 km (seg1, 45.1° S, D-IF-12);
area and Mmax from the IF run (areas.csv, rates.csv). D-CLS-14 replaces this plane (dip 15° from 46.2° S) at the next
base update; not drawn here."""
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

from if_common import BLUE, DAT, IF

from psha9.common import plots as P
from psha9.common.plots import maps as M

sys.path.insert(0, str(Path(__file__).parents[1]))
from style import BOX, box  # noqa: E402

EXT = [-78.0, -71.0, -53.0, -43.5]
AN = P.CLASS_COLOR["antarctic_interface"]
cfg = yaml.safe_load((P.ROOT / "config" / "data.yaml").read_text())
pl = [v for v in cfg.values() if isinstance(v, dict) and "antarctic" in v and isinstance(v["antarctic"], dict) and "dip" in v["antarctic"]][0]["antarctic"]
ed = pd.read_csv(DAT / "antarctic_plane_edges.csv")
E = [g.sort_values("lat") for _, g in ed.groupby("edge")]
fp = gpd.read_file(DAT / "interface_footprints.geojson")
fp = fp[(fp.bottom == 50) & (fp.segment == "seg1")].geometry
ar = pd.read_csv(IF / "tables" / "areas.csv")
area = ar[(ar.source == "antarctic") & (ar.bottom == 50)].area_km2.iloc[0]
rt = pd.read_csv(IF / "tables" / "rates.csv")
mmax = rt[rt.source == "antarctic"].m_top.max()
pb = gpd.read_file(P.ROOT / cfg[[k for k in cfg if isinstance(cfg[k], dict) and "pb2002" in cfg[k]][0]]["pb2002"])
P.apply()
w, h = M.panel_size(EXT, 3.0)
fig = plt.figure(figsize=(w + 0.5, h + 0.35))
ax = M.domain_map(fig, ([0.4 / (w + 0.5), 0.3 / (h + 0.35), w / (w + 0.5), h / (h + 0.35)],), EXT, labels="left", dlat=1.0, trench=False)
ax.add_geometries(fp, M.PC, fc=BLUE["margin"], alpha=0.3, ec=BLUE["margin"], lw=0.6, zorder=3)
xs = np.r_[E[0].lon, E[-1].lon[::-1]]
ys = np.r_[E[0].lat, E[-1].lat[::-1]]
ax.fill(xs, ys, color=AN, alpha=0.45, lw=0, transform=M.PC, zorder=3)
for i, e in enumerate(E):
    ax.plot(e.lon, e.lat, color="0.25" if i in (0, len(E) - 1) else "0.45", lw=0.8 if i in (0, len(E) - 1) else 0.35,
            ls="-" if i in (0, len(E) - 1) else (0, (2, 2)), transform=M.PC, zorder=4)
    if i in (0, len(E) - 1):
        ax.text(e.lon.iloc[0], e.lat.iloc[0] - 0.08, f"{e.depth.iloc[0]:.0f} km", fontsize=5.5, ha="right" if i == 0 else "left", va="top", color="0.2",
                transform=M.PC, zorder=6)
pb.plot(ax=ax, color="k", lw=0.9, transform=M.PC, zorder=5)
tr = gpd.read_file(P.ROOT / P.CFG["outlines"]["trench_an"])
tr.plot(ax=ax, color="k", lw=0.5, ls="--", transform=M.PC, zorder=5)
ax.text(0.04, 0.985, f"Antarctic interface\ndip {pl['dip']:g}°, {pl['top']:g}–{pl['bottom']:g} km\n{area / 1e3:.0f} 000 km², $M_\\mathrm{{max}}$ {mmax:g}",
        transform=ax.transAxes, fontsize=6, va="top", ha="left", zorder=7, bbox=dict(fc="white", ec="none", alpha=0.7, pad=1.5))
h_ = [plt.Rectangle((0, 0), 1, 1, fc=AN, alpha=0.45, label="Antarctic plane"), plt.Line2D([], [], color="0.45", lw=0.35, ls=(0, (2, 2)), label="Depth edges"),
      plt.Rectangle((0, 0), 1, 1, fc=BLUE["margin"], alpha=0.3, ec=BLUE["margin"], label="Nazca footprint, 45.55–37° S"),
      plt.Line2D([], [], color="k", lw=0.9, label="PB2002 AN\\SA trench"), plt.Line2D([], [], color="k", lw=0.5, ls=(0, (3, 2)), label="Antarctic trench outline")]
box(ax.legend(handles=h_, loc="center right", bbox_to_anchor=(0.99, 0.42), fontsize=5.5, **BOX))
P.save(fig, "interface", "if_antarctic")
print(pl, round(area), mmax)
