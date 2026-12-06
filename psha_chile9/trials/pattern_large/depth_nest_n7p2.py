"""Trial, not used (IS_05): the depth model (D-IS-04) and the Jujuy nest pattern with the kernel n 7, power 2.0, floor
2.5 km, against the present kernel (n 3, power 1.5, floor 5 km), as build.depth and build.patterns do.

Depth: the STATS depth events and grid, stats.depth.model with the kernel set (nn, power, hmin). Compared per in-slab
cell: slice hypocentres h1-h3 and weights w1-w3; the share of each cell's hypocentres above 50 km under 26-32 S,
weighted by the in-slab rate of the same kernel (maps_n7p2.csv).
Nest: complete declustered nest events from 1964 to the end as rates over the nest region x its fitted rate.

Writes depth_n7p2.csv, nest_n7p2.csv, depth_nest_n7p2.png. Usage: python trials/pattern_large/depth_nest_n7p2.py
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
from psha9.inslab import common as C, smooth as S, build as B  # noqa: E402
from psha9.stats import depth as SD  # noqa: E402

RULES = {"present": (3, 1.5, 5.0), "new": (7, 2.0, 2.5)}
NEST = "jujuy_nest"
R = C.runs()

# depth
ev = SD.pick(pd.read_csv(R["stats"] / "depth_events.csv", low_memory=False), SD.Z["set"])
gd = SD.grid(R["data"])
DM = {}
for r, (n, p, fl) in RULES.items():
    SD.K.update(nn=n, power=p, hmin=fl)
    DM[r] = SD.model(ev, gd)[0]
    print("depth", r, "done", flush=True)
m = pd.read_csv(H / "maps_n7p2.csv")
rows = []
for r, D in DM.items():
    D = D[D.top.notna()].reset_index(drop=True)
    assert np.allclose(D.lon, m.lon) and np.allclose(D.lat, m.lat)
    hs, ws = D[["h1", "h2", "h3"]].to_numpy(), D[["w1", "w2", "w3"]].to_numpy()
    sh = ((hs < 50.0) * ws).sum(1) / ws.sum(1)
    DM[r] = D.assign(above50=sh)
    band = (m.lat <= -26) & (m.lat >= -32)
    x = m[f"{r}_all"]
    rows.append(dict(kernel=r, N5_band=x[band].sum(), N5_above50=(x * sh)[band].sum(), share_above50=(x * sh)[band].sum() / x[band].sum(),
                     share_above50_all=(x * sh).sum() / x.sum()))
A = pd.DataFrame(rows)
o = DM["present"][["lon", "lat", "top"]].copy()
for k in ("h1", "h2", "h3", "w1", "w2", "w3", "above50", "n_events"):
    o[f"present_{k}"], o[f"new_{k}"] = DM["present"][k], DM["new"][k]
o.to_csv(H / "depth_n7p2.csv", index=False, float_format="%.4g")
pd.set_option("display.width", 200)
print(A.round(4).to_string(index=False))
for k in ("h1", "h2", "h3", "w1", "w2", "w3"):
    dd = (o[f"new_{k}"] - o[f"present_{k}"]).abs()
    print(f"  {k}: |new - present| median {dd.median():.3f}, 95 % {dd.quantile(0.95):.3f}, max {dd.max():.3f}")

# nest
d = B.events(R)
g = pd.read_csv(R["stats"] / "depth_cells.csv")
dom = C.domain(g, NEST)
gl, ga = g.lon[dom].to_numpy(), g.lat[dom].to_numpy()
e = B.sel(d, NEST, "nn", until=d.attrs["te"])
N = C.fit(R, NEST)["rate"]
ne = pd.DataFrame(dict(lon=gl, lat=ga))
for r, (n, p, fl) in RULES.items():
    f = S.field(e.lon, e.lat, e.w, S.bandwidth(e.lon, e.lat, n, fl), gl, ga, power=p)
    ne[r] = N * f / f.sum()
ne["ratio"] = ne.new / ne.present
ne.to_csv(H / "nest_n7p2.csv", index=False, float_format="%.5g")
print(f"nest: {len(e)} events, N(>= 5) {N:.3f} per year, {len(ne)} cells; peak cell present {ne.present.max():.4f}, "
      f"new {ne.new.max():.4f}; ratio 5-95 % {ne.ratio.quantile(0.05):.2f}-{ne.ratio.quantile(0.95):.2f}, median {ne.ratio.median():.2f}")
for rad in (25, 50):
    c = S.hav(-66.9, -24.0, gl, ga) <= rad
    print(f"  within {rad} km of the nest centre: present {ne.present[c].sum():.3f}, new {ne.new[c].sum():.3f}")

# figure
fig, axs = plt.subplots(1, 5, figsize=(20, 7), gridspec_kw=dict(width_ratios=[1, 1, 1, 1, 1.1]))
for ax, (k, t) in zip(axs[:3], (("h1", "upper slice hypocentre"), ("h2", "middle slice hypocentre"), ("h3", "lower slice hypocentre"))):
    v = o[f"new_{k}"] - o[f"present_{k}"]
    sc = ax.scatter(o.lon, o.lat, c=v, s=2, marker="s", lw=0, cmap="RdBu_r", vmin=-10, vmax=10)
    ax.set_title(f"{t}: new − present (km)", fontsize=9)
    ax.set_aspect(1 / np.cos(np.radians(-30)))
    fig.colorbar(sc, ax=ax, shrink=0.6)
ax = axs[3]
v = o.new_above50 - o.present_above50
sc = ax.scatter(o.lon, o.lat, c=v, s=2, marker="s", lw=0, cmap="RdBu_r", vmin=-0.2, vmax=0.2)
ax.set_title("share of hypocentres above 50 km:\nnew − present", fontsize=9)
ax.set_aspect(1 / np.cos(np.radians(-30)))
fig.colorbar(sc, ax=ax, shrink=0.6)
ax = axs[4]
sc = ax.scatter(ne.lon, ne.lat, c=np.log10(ne.new), s=40, marker="s", lw=0, cmap="magma_r")
ax.tricontour(ne.lon, ne.lat, np.log10(ne.present), levels=6, colors="c", linewidths=0.6)
ax.plot(e.lon, e.lat, "k.", ms=2)
ax.set_title("Jujuy nest: log10 N(≥ 5) per cell and year, n 7 power 2\n(cyan: present, contours; dots: learning events)", fontsize=9)
ax.set_aspect(1 / np.cos(np.radians(-24)))
fig.colorbar(sc, ax=ax, shrink=0.6)
for ax in axs[:4]:
    ax.tick_params(labelsize=7)
fig.suptitle("Depth model (D-IS-04) and the nest with n 7, power 2.0, floor 2.5 km against n 3, power 1.5, floor 5 km", fontsize=10)
fig.tight_layout()
fig.savefig(H / "depth_nest_n7p2.png", dpi=140)
print("written")
