"""A deep root under the main LOFS traces (bem_learning examples/lofs_3, build_root.py, run_fm.py root): relative slip
rates of the 70 faults with no root, a root to 50 km (r50) and a root to the slab (rslab), each with the dipping base
free or at plate speed; and the slip on the root (trial, not used)."""
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyvista as pv
from cutde.geometry import compute_efcs_to_tdcs_rotations
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap, LogNorm, TwoSlopeNorm
from pyproj import Transformer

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
T = np.loadtxt(E / "root_trace.csv", delimiter=",", skiprows=1)
s, P = T[:, 0], T[:, 1:3]
rlo, rla = bw.transform(P[:, 0], P[:, 1])
cmap = LinearSegmentedColormap.from_list("div", ["#104281", "#5598e7", "#d9d8d4", "#e9734f", "#a3241b"])
norm = LogNorm(1 / 3, 3)
ROOT = {"": ("no root", "#8a8984", "s", "none"), "r50_": ("root to 50 km", "#2a78d6", "o", "to 50 km"),
        "rslab_": ("root to the slab", "#eb6834", "D", "to the slab")}
BASE = {"free": ("base free", "--"), "plate": ("base at plate speed", "-")}
main = (rel.grp == "main").to_numpy()


def root_slip(k):
    m = pv.read(E / f"kin_fm_{k}_surf.vtu")
    tg = np.asarray(m.cell_data["tag"]).astype(str)
    j = np.char.startswith(tg, "root")
    tri = np.ascontiguousarray(m.points[m.cells_dict[5][j]], float)
    rot = compute_efcs_to_tdcs_rotations(tri)
    sl = np.asarray(m.cell_data["slip"])[j]
    rgt = np.cross(rot[:, 2], [0, 0, 1.0])
    rgt /= np.linalg.norm(rgt, axis=1)[:, None]
    dex = ((sl[:, :1] * rot[:, 0] + sl[:, 1:2] * rot[:, 1]) * rgt).sum(1) * 1e3
    a = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    c = tri.mean(1)
    ok = np.abs(sl).sum(1) > 0
    return dict(tri=tri[ok], dex=dex[ok], a=a[ok], la=np.asarray(bw.transform(c[ok, 0], c[ok, 1])[1]), z=-c[ok, 2] / 1e3)


rs = {f"{r}{b}": root_slip(f"{r}{b}") for r in ("r50_", "rslab_") for b in BASE}

fig = plt.figure(figsize=(17, 15))
gs = fig.add_gridspec(3, 4, width_ratios=[1, 1, 1.15, 1.15], height_ratios=[1, 1, 0.62], hspace=0.42, wspace=0.42)

# maps: relative rate with the root over the rate without, base at plate speed
for i, (k, ttl) in enumerate([("r50_", "a) root to 50 km / no root"), ("rslab_", "b) root to the slab / no root")]):
    a = fig.add_subplot(gs[:2, i])
    a.set_anchor("N")
    land.plot(ax=a, color="#efeeea", edgecolor="#b5b3ad", lw=0.3)
    a.plot(rlo, rla, color="#6a3d9a", lw=5, alpha=0.18, solid_capstyle="round")
    q = rel[f"kin_fm_{k}plate"] / rel.kin_fm_plate
    for fid, g in A.iterrows():
        x, y = np.asarray(g.geometry.coords).T[:2]
        a.plot(x, y, color=cmap(norm(np.clip(q[fid], 0.34, 2.95))), lw=2.2, solid_capstyle="round")
    a.axhline(-45, color="#5f5e5a", lw=0.8, ls="--")
    a.set_xlim(-76.5, -70.3)
    a.set_ylim(-48.3, -37.5)
    a.set_aspect(1 / np.cos(np.radians(43)))
    a.set_title(ttl, loc="left", fontsize=10)
    if i == 0:
        a.text(-76.3, -48.1, "purple band: root trace", fontsize=8, color="#6a3d9a")
sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
cb = fig.colorbar(sm, ax=fig.axes[:2], orientation="horizontal", fraction=0.025, pad=0.04, ticks=[1 / 3, 0.5, 1, 2, 3])
cb.ax.xaxis.set_minor_formatter(plt.NullFormatter())
cb.ax.set_xticklabels(["1/3", "0.5", "1", "2", "3"])
cb.set_label("relative slip rate with the root / without, dipping base at plate speed")

# shares of sum(L x rate) by group
c = fig.add_subplot(gs[0, 2])
G = [("main", "main traces", "#2b2b29"), ("secondary", "secondary LOFS", "#2a78d6"),
     ("transverse+other", "transverse and other", "#b5b3ad")]
lab, y = [], 0
for r, (_, _, _, rs_) in ROOT.items():
    for b, (bn, _) in BASE.items():
        x = rel[f"kin_fm_{r}{b}"] * rel.L
        sh = x.groupby(rel.grp).sum() / x.sum()
        left = 0
        for gk, gn, col in G:
            c.barh(y, sh[gk], left=left, color=col, height=0.7, edgecolor="#fcfcfb", lw=2,
                   label=gn if y == 0 else None)
            if gk == "main":
                c.text(sh[gk] / 2, y, f"{sh[gk]:.2f}", color="#fcfcfb", fontsize=8, ha="center", va="center")
            left += sh[gk]
        lab.append(f"{rs_} · {b}")
        y += 1
c.set_yticks(range(len(lab)), lab, fontsize=8)
c.invert_yaxis()
c.set_xlim(0, 1)
c.set_xlabel("share of Σ (length × relative rate)")
c.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False)
c.set_title("c) share by group; rows: root · dipping base", loc="left", fontsize=10)

# main traces, dextral rate by latitude band
d = fig.add_subplot(gs[0, 3])
z = t["z15"].set_index("fid")
band = [(-38, -40), (-40, -42), (-42, -44), (-44, -46), (-46, -48)]
for r, (rn, col, mk, _) in ROOT.items():
    for b, (bn, ls) in BASE.items():
        x = t[f"kin_fm_{r}{b}"].set_index("fid")
        v = [np.sum((x.dex * z.L)[main & (z.lat <= lo) & (z.lat > hi)]) / z.L[main & (z.lat <= lo) & (z.lat > hi)].sum()
             for lo, hi in band]
        d.plot(v, [(lo + hi) / 2 for lo, hi in band], color=col, marker=mk, ls=ls, lw=1.8, ms=5)
d.axvline(0, color="#5f5e5a", lw=0.8)
d.axhline(-45, color="#5f5e5a", lw=0.8, ls="--")
d.set_xlabel("dextral rate, mm/yr (negative = sinistral)")
d.set_ylabel("latitude band of the main traces")
d.set_title("d) main traces 0-15 km, length-weighted", loc="left", fontsize=10)

# root dextral rate by latitude, with Stanton-Yonge's LOFS-East end values
e = fig.add_subplot(gs[1, 2])
lb = np.arange(-38, -47.5, -0.5)
for k, v in rs.items():
    r, b = k.split("_")
    med = [np.sum((v["dex"] * v["a"])[(v["la"] <= u) & (v["la"] > u - 0.5)]) /
           v["a"][(v["la"] <= u) & (v["la"] > u - 0.5)].sum() if ((v["la"] <= u) & (v["la"] > u - 0.5)).any() else np.nan
           for u in lb]
    e.plot(med, lb - 0.25, color=ROOT[r + "_"][1], ls=BASE[b][1], lw=1.8, label=f"{ROOT[r + '_'][0]}, {BASE[b][0]}")
e.scatter([0.5, 3.5], [rla[0], rla[-1]], s=70, color="#2b2b29", marker="*", zorder=5)
e.text(0.75, rla[0], "Stanton-Yonge 2016, LOFS-East,\nnorth end (p. 2001)", fontsize=7, va="center")
e.text(3.3, rla[-1] + 0.35, "south end", fontsize=7, ha="right")
e.axvline(0, color="#5f5e5a", lw=0.8)
e.axhline(-45, color="#5f5e5a", lw=0.8, ls="--")
e.set_xlabel("root dextral, mm/yr (mean per 0.5°)")
e.set_ylabel("latitude")
e.set_title("e) root, by latitude", loc="left", fontsize=10)

# root dextral rate by depth
f = fig.add_subplot(gs[1, 3])
zb = np.arange(15, 115, 5)
for k, v in rs.items():
    r, b = k.split("_")
    med = [np.sum((v["dex"] * v["a"])[(v["z"] >= u) & (v["z"] < u + 5)]) / v["a"][(v["z"] >= u) & (v["z"] < u + 5)].sum()
           if ((v["z"] >= u) & (v["z"] < u + 5)).sum() > 3 else np.nan for u in zb]
    f.plot(med, zb + 2.5, color=ROOT[r + "_"][1], ls=BASE[b][1], lw=1.8, label=f"{ROOT[r + '_'][0]}, {BASE[b][0]}")
f.axhline(50, color="#5f5e5a", lw=0.8, ls=":")
f.set_ylim(112, 10)
f.set_xlabel("root dextral, mm/yr (mean per 5 km)")
f.set_ylabel("depth, km")
f.set_title("f) root, by depth", loc="left", fontsize=10)
h = [plt.Line2D([], [], color=v[1], marker=v[2], lw=1.8, ms=5) for v in ROOT.values()]
h += [plt.Line2D([], [], color="#5f5e5a", ls=v[1], lw=1.8) for v in BASE.values()]
f.legend(h, [v[0] for v in ROOT.values()] + [f"dipping {v[0]}" for v in BASE.values()], fontsize=8, loc="lower left",
         frameon=False, title="d, e, f", title_fontsize=8)

# section along the root, root to the slab, base at plate speed
g = fig.add_subplot(gs[2, :])
v = rs["rslab_plate"]
cen = v["tri"].mean(1)
sv = s[np.hypot(*(cen[:, None, :2] - P[None]).transpose(2, 0, 1)).argmin(1)]
ds = np.hypot(*(v["tri"][:, :, None, :2] - P[None, None]).transpose(3, 0, 1, 2)).argmin(2)
nr = TwoSlopeNorm(0, -1.5, 6)
pc = PolyCollection(np.dstack([s[ds], -v["tri"][:, :, 2]]) / 1e3, array=v["dex"], cmap=cmap, norm=nr, lw=0)
g.add_collection(pc)
g.plot(s / 1e3, T[:, 3] / 1e3, color="#1baf7a", lw=1.8, label="plate interface")
g.axhspan(0, 15, color="#d62728", alpha=0.08, lw=0)
g.text(5, 8, "A faults, 0-15 km", fontsize=8, color="#a3241b", va="center")
g.axhline(50, color="#5f5e5a", lw=0.5, ls=":")
for la in np.arange(-38, -48, -1):
    g.text(np.interp(-la, -rla, s) / 1e3, 122, f"{-la}° S", fontsize=7, ha="center", color="#5f5e5a")
g.set_xlim(0, s[-1] / 1e3)
g.set_ylim(125, 0)
g.set_xlabel("distance along the root from its north end, km")
g.set_ylabel("depth, km")
g.legend(fontsize=8, loc="lower left", frameon=False)
fig.colorbar(pc, ax=g, fraction=0.02, pad=0.01, label="dextral, mm/yr")
g.set_title("g) slip on the root to the slab, base at plate speed", loc="left", fontsize=10)

for a in fig.axes:
    if a is cb.ax or a.get_label() == "<colorbar>":
        continue
    for q in ("top", "right"):
        a.spines[q].set_visible(False)
for a in (d, e, f):
    a.grid(color="#e4e3df", lw=0.5)
fig.savefig(TR / "bem_root_compare.png", dpi=140, bbox_inches="tight")
