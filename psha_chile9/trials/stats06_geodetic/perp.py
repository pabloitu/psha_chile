"""Trial, not used: interface events assigned to seg1-seg7 by the segment limits drawn perpendicular to the trench
(data-08 interface_segment_limits, each line extended), instead of by epicentre latitude bands (run.load). Refits the
tapered full-catalogue segment fits with the cluster bootstrap and rule H (stats-09 settings) and compares with stats-09.
Completeness tables unchanged (latitude bands). Writes perp_moves.csv, perp_compare.csv."""
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.stats import geodetic as Q

OUT = Path(__file__).parent
Q.setup(Q.ROOT / "runs" / "stats" / Q.X["base"])
dat = Q.ROOT / "runs" / "data" / "data-08"
A = Q.area(dat)[0]
L = sorted(json.loads((dat / "interface_segment_limits.geojson").read_text())["features"], key=lambda f: f["properties"]["lat"])
D = Q.D
lon, lat = D.lon.to_numpy(), D.lat.to_numpy()
north = []
for f in L:
    (x0, y0), (x1, y1) = f["geometry"]["coordinates"][0], f["geometry"]["coordinates"][-1]
    k = np.cos(np.radians((y0 + y1) / 2))
    north.append(((x1 - x0) * k * (lat - y0) - (y1 - y0) * (lon - x0) * k) > 0)
north = np.array(north)
idx = north.sum(0)
segs = [f"seg{i}" for i in range(1, 8)]
wi = D[[f"W_{s}" for s in segs]].sum(1).to_numpy()
old = np.array([int(c[5:]) if v > 0 else 0 for c, v in zip(D[[f"W_{s}" for s in segs]].idxmax(1), wi)])
new = np.where((idx >= 1) & (idx <= 7) & (wi > 0), idx, 0)
mv = D.assign(old=old, new=new, w=wi)[(old != new) & (wi > 0)]
mv[["event_id", "time", "lon", "lat", "mw", "w", "old", "new"]].sort_values("mw", ascending=False).to_csv(OUT / "perp_moves.csv", index=False)
print("moved events (weighted, Mw>=5):", round(mv[mv.mw >= 5].w.sum(), 1), "of", round(wi[D.mw >= 5].sum(), 1), "; Mw>=7:", round(mv[mv.mw >= 7].w.sum(), 1))
print(mv[mv.mw >= 7.0][["time", "lat", "lon", "mw", "old", "new"]].to_string(index=False))
print(pd.crosstab(mv[mv.mw >= 5].old, mv[mv.mw >= 5].new, values=mv[mv.mw >= 5].w, aggfunc="sum").round(1))
for i, s in enumerate(segs, 1):
    D[f"W_{s}"] = np.where(new == i, wi, 0.0)


def job(a):
    return Q.fit_all(a)


if __name__ == "__main__":
    with Pool(2) as p:
        r = dict(p.map(job, [("full", Q.F["pad"], "taper", Q.F["nboot"], False), ("full", Q.F["pad"], "taper", Q.F["nboot"], True)]))
    x = Q.geodetic(r[("full", Q.F["pad"], "taper", False)], r[("full", Q.F["pad"], "taper", True)], A, "full", bottoms=[50.0], kinds=("H",))[0]
    o = pd.read_csv(Q.ROOT / "runs/stats/stats-09/fits_geodetic.csv")
    o = o[(o["shape"] == "taper") & (o.catalogue == "full") & ((o.construction == "seismic") | ((o.construction == "H") & (o.bottom == 50)))]
    k = ["unit", "construction", "chi"]
    c = ["b", "rate_mlo", "mmax", "corner", "mdot", "cap", "char", "n75_obs", "n75_exp", "n85_obs", "n85_exp", "LR", "p_cluster"]
    m = o[k + c].merge(x[k + c], on=k, how="inner", suffixes=("_lat", "_perp"))
    m = m[m.chi.isna() | (m.chi == 0.8)]
    m.round(4).to_csv(OUT / "perp_compare.csv", index=False)
    pd.set_option("display.width", 300)
    print(m[["unit", "construction"] + [f"{q}_{s}" for q in ("b", "mmax", "corner", "char", "n85_obs", "n85_exp", "n75_obs", "n75_exp", "p_cluster") for s in ("lat", "perp")]].round(3).to_string(index=False))
    for s in ("lat", "perp"):
        h = m[(m.construction == "H") & m.unit.str.startswith("seg")]
        print(s, "seven summed H: n75", round(h[f"n75_obs_{s}"].sum(), 1), round(h[f"n75_exp_{s}"].sum(), 1), " n85", round(h[f"n85_obs_{s}"].sum(), 1), round(h[f"n85_exp_{s}"].sum(), 1))
