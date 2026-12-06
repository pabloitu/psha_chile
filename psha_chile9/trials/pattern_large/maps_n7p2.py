"""Trial, not used (IS_05): in-slab rate maps with the kernel n 7, power 2.0, floor 2.5 km (chosen 5 Dec on the n-power
surface, learn 1964-2010, Mw >= 6 targets) against the present kernel n 3, power 1.5, floor 5 km.

Learning: all declustered complete Mw >= 5.0 events from 1964 to the end as rates (D-IS-03); each class its own pattern
over the in-slab cells x its fitted rate (stats-11, Mw >= 5); "together" the sum. Map style of psha9.inslab.figs.
Writes maps_n7p2.png, maps_n7p2.csv. Usage: python trials/pattern_large/maps_n7p2.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C, smooth as S  # noqa: E402
from psha9.inslab import figs as FG  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

SH, IM = "intraslab_shallow", "intraslab_intermediate"
RULES = {"new": (7, 2.0, 2.5), "present": (3, 1.5, 5.0)}
R = C.runs()
N = {c: C.fit(R, c)["rate"] for c in (SH, IM)}

d = C.catalogue(R, 4.45)
te = d.attrs["te"]
k = G.kbin(d.mw)
yr, _ = G.table_years(C.full_table(R), te)
kk = np.clip(k, 0, yr.size - 1)
d["yc"] = np.maximum(yr[kk], 1964.0)
ok = (k >= 0) & (k < yr.size) & (d.t.to_numpy() >= yr[kk]) & (d.t.to_numpy() >= 1964) & (d.mw.to_numpy() >= 4.95)
ok &= d.event_id.isin(C.mainshocks(R, "nn")).to_numpy()

g = pd.read_csv(R["stats"] / "depth_cells.csv")
dom = C.domain(g, SH)
out = g.loc[dom, ["lon", "lat", "top"]].reset_index(drop=True)
for r, (n, p, fl) in RULES.items():
    for c, s in ((SH, "sh"), (IM, "im")):
        w = d[f"W_{c}"].to_numpy()
        i = np.flatnonzero(ok & (w > 0))
        lo, la = d.lon.to_numpy()[i], d.lat.to_numpy()[i]
        f = S.field(lo, la, w[i] / (te - d.yc.to_numpy()[i]), S.bandwidth(lo, la, n, fl), out.lon, out.lat, power=p)
        out[f"{r}_{s}"] = N[c] * f / f.sum()
    out[f"{r}_all"] = out[f"{r}_sh"] + out[f"{r}_im"]
out["ratio"] = out.new_all / out.present_all
out.to_csv(H / "maps_n7p2.csv", index=False, float_format="%.5g")

import cartopy.crs as ccrs  # noqa: E402
from pituplots import plot_grid  # noqa: E402
from pituplots.io.containers import Grid  # noqa: E402
from pituplots.maps import dress_map  # noqa: E402
FG.plt_()
pc = ccrs.PlateCarree()
tr = __import__("shapely").get_coordinates(FG.geoms(FG.TRENCH))
bm = str(FG.BASEMAP) if FG.BASEMAP.exists() else None
fig = plt.figure(figsize=(21, 9.5), layout="constrained")
P = [("new_sh", "shallow, n 7, power 2"), ("new_im", "intermediate, n 7, power 2"),
     ("new_all", "all in-slab, n 7, power 2"), ("present_all", "all in-slab, present: n 3, power 1.5"),
     ("ratio", "n 7 power 2 / present")]
for j, (col, t) in enumerate(P):
    ax = fig.add_subplot(1, 5, j + 1, projection=pc)
    dress_map(ax, FG.EXTENT, basemap=bm, gridlines=j == 0)
    ax.plot(tr[:, 0], tr[:, 1], color="0.35", lw=0.8, transform=pc)
    v = out[col].to_numpy()
    if col == "ratio":
        sc = ax.scatter(out.lon, out.lat, c=v, s=2.2, marker="s", lw=0, cmap="RdBu_r", vmin=0.25, vmax=1.75,
                        transform=pc, zorder=3, rasterized=True)
        ax.tricontour(out.lon, out.lat, out.top, levels=[50], colors="k", linewidths=0.6, transform=pc, zorder=4)
        fig.colorbar(sc, ax=ax, orientation="horizontal", shrink=0.85, pad=0.02, label="ratio (black: Slab2 at 50 km)")
    else:
        on = v > 0
        plot_grid(Grid.from_points(out.lon[on], out.lat[on], v[on], dh=FG.DH), ax=ax, log=True, colorbar=False,
                  vmin=-5.5, vmax=-2.0, rasterized=True, zorder=3)
        fig.colorbar(ax.collections[-1], ax=ax, orientation="horizontal", shrink=0.85, pad=0.02,
                     label="log₁₀ N(≥ 5) per cell and year")
    ax.set_title(t, fontsize=11)
fig.suptitle("In-slab rate pattern, nearest-neighbour declustering; floor 2.5 km (new), 5 km (present)", x=0.01, ha="left")
fig.savefig(H / "maps_n7p2.png", dpi=150)
q = out.ratio
print(f"ratio new / present: 5-95 % {q.quantile(0.05):.2f}-{q.quantile(0.95):.2f}, median {q.median():.2f}")
for a, m in {"slab < 50 km": out.top < 50, "slab >= 50 km": out.top >= 50}.items():
    print(f"{a}: new {out.new_all[m].sum():.2f}, present {out.present_all[m].sum():.2f} per year (Mw >= 5)")
print("written")
