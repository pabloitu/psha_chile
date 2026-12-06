"""Comparison figure: relative slip rate of database A and of the BEM scenarios on the 70 faults (trial, not used)."""
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyvista as pv
from matplotlib.colors import LogNorm, LinearSegmentedColormap
from pyproj import Transformer

TR = Path(__file__).resolve().parent
R = TR.parents[1]
t = pd.read_pickle(TR / "tabs.pkl")["tabs"]
rel = pd.read_csv(TR / "rel_all.csv", index_col=0)
A = gpd.read_file(R / "data/raw/faults/faults_A_2026-11-22.shp").set_crs(4326, allow_override=True)
A = A[A.fid.isin(rel.index)].set_index("fid")[["geometry"]].join(rel)
land = gpd.read_file(R / "data/raw/catalog/land/ne_10m_land.shp").set_crs(4326, allow_override=True)
land = land.clip((-77.5, -48.5, -69.5, -37.3))

slab = pv.read("/data/PyCharmProjects/bem_learning/examples/lofs/subduction.vtu")
tf = Transformer.from_crs("EPSG:32718", "EPSG:4326", always_xy=True)
lat_slab = tf.transform(600000, slab.bounds[2])[1]

cmap = LinearSegmentedColormap.from_list("div", ["#104281", "#5598e7", "#d9d8d4", "#e9734f", "#a3241b"])
norm = LogNorm(1 / 3, 3)

fig, ax = plt.subplots(1, 5, figsize=(19, 7.2), gridspec_kw=dict(width_ratios=[1, 1, 1, 1.1, 1.1]))
for a, col, ttl in [(ax[0], "A", "a) database A (now)"), (ax[1], "z15", "b) BEM z15 (remote stress)"),
                    (ax[2], "kin_a15", "c) BEM kin_a15 (plate motion)")]:
    land.plot(ax=a, color="#efeeea", edgecolor="#b5b3ad", lw=0.3)
    for fid, g in A.iterrows():
        x, y = np.asarray(g.geometry.coords).T[:2]
        a.plot(x, y, color=cmap(norm(np.clip(g[col], 0.34, 2.95))), lw=2.2, solid_capstyle="round")
    a.set_xlim(-76.5, -70.3)
    a.set_title(ttl, loc="left", fontsize=10)
    a.set_aspect(1 / np.cos(np.radians(43)))
for a in ax[:4]:
    a.axhline(-45, color="#5f5e5a", lw=0.8, ls="--")
    a.axhline(lat_slab, color="#5f5e5a", lw=0.8, ls=":")
    a.set_ylim(-48.3, -37.5)
ax[0].text(-76.3, -44.85, "45° S", fontsize=8, color="#5f5e5a")
ax[0].text(-76.3, lat_slab - 0.35, "old slab mesh ends", fontsize=8, color="#5f5e5a")
sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
cb = fig.colorbar(sm, ax=ax[:3], orientation="horizontal", fraction=0.04, pad=0.07, ticks=[1 / 3, 0.5, 1, 2, 3])
cb.ax.xaxis.set_minor_formatter(plt.NullFormatter())
cb.ax.set_xticklabels(["1/3", "0.5", "1", "2", "3"])
cb.set_label("slip rate / length-weighted mean of the 70 faults")

c = ax[3]
ser = [("A", "database A", "#2b2b29", "s"), ("z15", "z15", "#2a78d6", "o"), ("kin_a15", "kin_a15", "#eb6834", "D"),
       ("kin", "kin (old strands)", "#1baf7a", "D"), ("backslip", "backslip", "#eda100", "v")]
for k, lab, col, mk in ser:
    c.scatter(rel[k].clip(0.02), rel.lat, s=22 if k != "A" else 26, color=col, marker=mk, label=lab,
              edgecolor="#fcfcfb", lw=0.6, zorder=3 if k == "A" else 2)
c.set_xscale("log")
c.set_xlim(0.02, 5)
c.set_xlabel("relative slip rate (log)")
c.set_ylabel("latitude of the trace midpoint")
c.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False)
c.set_title("d) per fault, by latitude", loc="left", fontsize=10)
c.grid(color="#e4e3df", lw=0.5)

d = ax[4]
tau = t["z15"].set_index("fid").reindex(rel.index).tau
for k, col, mk in [("z15", "#2a78d6", "o"), ("kin_a15", "#eb6834", "D"), ("kin", "#1baf7a", "D")]:
    x = t[k].set_index("fid").reindex(rel.index)
    X = np.c_[np.ones(70), np.log(x.tau if k == "z15" else tau), np.log(rel.L)]
    y = np.log(rel[k])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    p = np.exp(X @ b)
    r2 = 1 - np.sum((y - np.log(p)) ** 2) / np.sum((y - y.mean()) ** 2)
    d.scatter(p, rel[k], s=22, color=col, marker=mk, edgecolor="#fcfcfb", lw=0.6,
              label=f"{k}: τ^{b[1]:.2f} L^{b[2]:.2f}, R² {r2:.2f}")
lim = [0.05, 4]
d.plot(lim, lim, color="#5f5e5a", lw=0.8)
d.set_xscale("log")
d.set_yscale("log")
d.set_xlim(lim)
d.set_ylim(lim)
d.set_xlabel("fit from driving shear τ and length L")
d.set_ylabel("BEM relative slip rate")
d.legend(fontsize=8, loc="upper left", frameon=False)
d.set_title("e) what sets the BEM rate (kin runs: τ of z15)", loc="left", fontsize=10)
d.grid(color="#e4e3df", lw=0.5)

for a in ax:
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
fig.savefig(TR / "bem_rel_compare.png", dpi=150, bbox_inches="tight")
print(f"slab mesh southern edge {lat_slab:.2f}")
