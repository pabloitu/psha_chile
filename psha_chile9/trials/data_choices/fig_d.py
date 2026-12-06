"""Choice d: Scotia-Antarctic boundary (SC/AN of PB2002, Bird 2003) and its rates against the crustal area and Ushuaia."""
import sys

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

from psha9.data_processing import build as B, figs as F

run = B.ROOT / sys.argv[1]
cols = ["n", "pair", "lon1", "lat1", "lon2", "lat2", "km", "az", "v", "vaz", "div", "rl", "elev", "age", "cls"]
s = pd.read_csv(B.ROOT / "data/raw/trenches/pb2002_steps.dat", sep=r"\s+", names=cols)
s["pair"], s["cls"] = s.pair.str.lstrip(":"), s.cls.str.lstrip(":")
s = s[s.pair.isin(["SC/AN", "AN\\SA", "SC-SA"]) & s.lat1.between(-60, -49) & s.lon1.between(-78, -60)]
c = F.catalog()
ext = (-78, -62, -59, -50)
c = c[c.lon.between(*ext[:2]) & c.lat.between(*ext[2:])]
fig = plt.figure(figsize=(5.5, 4.6))
ax = F.axes(fig, [0.08, 0.2, 0.88, 0.78], ext)
F.basemap(ax, ext, 800)
F.events(ax, c, 0.8)
F.outline(ax, gpd.read_file(run / "crustal_area.geojson").geometry, F.CR, 1.0)
F.outline(ax, gpd.read_file(run / "antarctic_plane.geojson").geometry, F.ANT, 0.9)
col = {"SC/AN": "#85638e", "AN\\SA": "k", "SC-SA": "#555555"}
for _, r in s.iterrows():
    ax.plot([r.lon1, r.lon2], [r.lat1, r.lat2], color=col[r.pair], lw=1.6, transform=F.PC, zorder=6)
for _, r in s[s.pair == "SC/AN"].iloc[::3].iterrows():
    ax.text(r.lon2 + 0.15, r.lat2 - 0.25, f"{r.v:.0f} ({-r['div']:.0f})", transform=F.PC, fontsize=5.5, zorder=7,
            color="#3b2a40")
for n in ("Ushuaia", "Punta Arenas"):
    x = pd.read_csv(run / "sites_cities.csv").set_index("name").loc[n]
    ax.plot(x.lon, x.lat, "s", ms=4, mfc="w", mec="k", transform=F.PC, zorder=8)
    ax.text(x.lon + 0.2, x.lat + 0.1, n, transform=F.PC, fontsize=6, zorder=8)
extra = [Line2D([], [], color="#85638e", lw=1.6, label="SC/AN, mm/yr (convergence)"),
         Line2D([], [], color="k", lw=1.6, label="AN\\SA trench"), Line2D([], [], color="#555555", lw=1.6, label="SC-SA"),
         Line2D([], [], color=F.CR, lw=1, label="crustal area"), Line2D([], [], color=F.ANT, lw=0.9, label="Antarctic plane")]
F.legend_classes(fig, [k for k in F.CLASS if k in set(c.subclass)], extra, ncol=4)
fig.savefig(B.ROOT / "trials/data_choices/d_scotia_antarctic.png", dpi=300)
print(s.groupby("pair")[["v", "div", "rl"]].agg(["min", "max"]).round(1).to_string())
x = pd.read_csv(run / "sites_cities.csv").set_index("name").loc["Ushuaia"]
import numpy as np
d = np.hypot((s.lon1 - x.lon) * np.cos(np.radians(x.lat)), s.lat1 - x.lat) * 111
print("nearest SC/AN step to Ushuaia km:", round(d[s.pair == "SC/AN"].min()))
print(c[c.lat < -54][["time", "lon", "lat", "depth", "mw", "subclass"]].sort_values("mw").tail(12).to_string())
