"""Dipping base of the oceanic lithosphere free (Stanton-Yonge 2016) or at plate speed: relative slip rates of the 70
faults and slip at depth (bem_learning examples/lofs_3, run_fm.py; trial, not used)."""
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyvista as pv
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from pyproj import Transformer
from scipy.stats import spearmanr

TR = Path(__file__).resolve().parent
R = TR.parents[1]
E = Path("/data/PyCharmProjects/bem_learning/examples/lofs_3")
t = pd.read_pickle(TR / "tabs.pkl")["tabs"]
rel = pd.read_csv(TR / "rel_all.csv", index_col=0)
A = gpd.read_file(R / "data/raw/faults/faults_A_2026-11-22.shp").set_crs(4326, allow_override=True)
A = A[A.fid.isin(rel.index)].set_index("fid")[["geometry"]].join(rel)
land = gpd.read_file(R / "data/raw/catalog/land/ne_10m_land.shp").set_crs(4326, allow_override=True)
land = land.clip((-77.5, -48.5, -69.5, -37.3))
bw = Transformer.from_crs(32718, 4326, always_xy=True)
cmap = LinearSegmentedColormap.from_list("div", ["#104281", "#5598e7", "#d9d8d4", "#e9734f", "#a3241b"])
norm = LogNorm(1 / 3, 3)
RUN = [("kin_a15", "old mesh, base free", "#8a8984", "s"), ("kin_fm_free", "new mesh, base free", "#2a78d6", "o"),
       ("kin_fm_plate", "new mesh, base at plate speed", "#eb6834", "D")]

fig = plt.figure(figsize=(17, 11))
gs = fig.add_gridspec(2, 4, width_ratios=[1, 1, 1.15, 1.15], hspace=0.28, wspace=0.3)

# maps
for i, (k, ttl) in enumerate([("kin_fm_free", "a) base free"), ("kin_fm_plate", "b) base at plate speed")]):
    a = fig.add_subplot(gs[:, i])
    land.plot(ax=a, color="#efeeea", edgecolor="#b5b3ad", lw=0.3)
    for fid, g in A.iterrows():
        x, y = np.asarray(g.geometry.coords).T[:2]
        a.plot(x, y, color=cmap(norm(np.clip(g[k], 0.34, 2.95))), lw=2.2, solid_capstyle="round")
    a.axhline(-45, color="#5f5e5a", lw=0.8, ls="--")
    a.set_xlim(-76.5, -70.3)
    a.set_ylim(-48.3, -37.5)
    a.set_aspect(1 / np.cos(np.radians(43)))
    a.set_title(ttl, loc="left", fontsize=10)
sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
cb = fig.colorbar(sm, ax=fig.axes[:2], orientation="horizontal", fraction=0.03, pad=0.05, ticks=[1 / 3, 0.5, 1, 2, 3])
cb.ax.xaxis.set_minor_formatter(plt.NullFormatter())
cb.ax.set_xticklabels(["1/3", "0.5", "1", "2", "3"])
cb.set_label("slip rate / length-weighted mean of the 70 faults")

# per fault by latitude
c = fig.add_subplot(gs[0, 2])
for k, lab, col, mk in RUN:
    c.scatter(rel[k].clip(0.02), rel.lat, s=22, color=col, marker=mk, label=lab, edgecolor="#fcfcfb", lw=0.6)
c.set_xscale("log")
c.set_xlim(0.02, 5)
c.axhline(-45, color="#5f5e5a", lw=0.8, ls="--")
c.set_xlabel("relative slip rate (log)")
c.set_ylabel("latitude of the trace midpoint")
c.legend(fontsize=8, loc="lower left", frameon=False)
c.set_title("c) per fault, by latitude", loc="left", fontsize=10)

# plate against free
d = fig.add_subplot(gs[0, 3])
main = (rel.grp == "main").to_numpy()
for m, lab, col in [(main, "main traces", "#2b2b29"), (~main, "other faults", "#b5b3ad")]:
    d.scatter(rel.kin_fm_free[m], rel.kin_fm_plate[m], s=24, color=col, edgecolor="#fcfcfb", lw=0.6, label=lab)
lim = [0.03, 6]
d.plot(lim, lim, color="#5f5e5a", lw=0.8)
d.set_xscale("log")
d.set_yscale("log")
d.set_xlim(lim)
d.set_ylim(lim)
d.set_xlabel("relative rate, base free")
d.set_ylabel("relative rate, base at plate speed")
r = spearmanr(rel.kin_fm_free, rel.kin_fm_plate)[0]
q = np.log(rel.kin_fm_plate / rel.kin_fm_free).abs()
d.set_title(f"d) Spearman {r:.2f}, ratio within ×{np.exp(q.quantile(0.9)):.2f} for 90 %", loc="left", fontsize=10)
d.legend(fontsize=8, loc="upper left", frameon=False)

# main traces, dextral rate by latitude band
e = fig.add_subplot(gs[1, 2])
z = t["z15"].set_index("fid")
band = [(-38, -40), (-40, -42), (-42, -44), (-44, -46), (-46, -48)]
for k, lab, col, mk in RUN:
    x = t[k].set_index("fid")
    v = [np.sum((x.dex * z.L)[main & (z.lat <= lo) & (z.lat > hi)]) / z.L[main & (z.lat <= lo) & (z.lat > hi)].sum()
         for lo, hi in band]
    e.plot(v, [(lo + hi) / 2 for lo, hi in band], color=col, marker=mk, lw=2, ms=6, label=lab)
e.axvline(0, color="#5f5e5a", lw=0.8)
e.axhline(-45, color="#5f5e5a", lw=0.8, ls="--")
e.set_xlabel("dextral rate, mm/yr (negative = sinistral)")
e.set_ylabel("latitude band of the main traces")
e.set_title("e) main traces, length-weighted", loc="left", fontsize=10)
e.legend(fontsize=8, loc="upper left", frameon=False)

# slip at depth on the Nazca part
f = fig.add_subplot(gs[1, 3])
zb = np.arange(45, 200, 10)
for k, col in [("kin_fm_free", "#2a78d6"), ("kin_fm_plate", "#eb6834")]:
    m = pv.read(E / f"{k}_surf.vtu")
    tg = np.asarray(m.cell_data["tag"]).astype(str)
    cc = m.cell_centers().points
    la = np.asarray(bw.transform(cc[:, 0], cc[:, 1])[1])
    mag = np.linalg.norm(np.asarray(m.cell_data["slip"])[:, :2], axis=1) / 0.066
    for tt, ls, lab in [("det_dip_nz", "-", "base"), ("slab_free", "--", "interface")]:
        j = (tg == tt) & (la > -45.5)
        y = -cc[j, 2] / 1e3
        med = [np.median(mag[j][(y >= a) & (y < a + 10)]) if ((y >= a) & (y < a + 10)).sum() > 3 else np.nan for a in zb]
        f.plot(med, zb + 5, color=col, ls=ls, lw=2, label=f"{lab}, {'free' if 'free' in k else 'plate speed'}")
f.set_ylim(200, 0)
f.set_xlim(0, 1.05)
f.axhline(45, color="#5f5e5a", lw=0.8)
f.text(0.02, 42, "locking depth", fontsize=8, color="#5f5e5a")
f.set_xlabel("|slip| / Nazca speed (66 mm/yr), median per 10 km")
f.set_ylabel("depth, km")
f.set_title("f) slip at depth, north of 45.5° S", loc="left", fontsize=10)
f.legend(fontsize=8, loc="lower right", frameon=False)

for a in fig.axes:
    if a is cb.ax:
        continue
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
for a in (c, d, e, f):
    a.grid(color="#e4e3df", lw=0.5)
fig.savefig(TR / "bem_dip_compare.png", dpi=150, bbox_inches="tight")
