"""Trial, not used: (1) our catalogue depths against Riedel-Hornig depths on the matched events, by depth source,
offshore / onshore and segment; (2) the offset of the Riedel-Hornig interface seismicity from Slab2 per latitude band
(mode of depth - Slab2 top within ± 25 km over a slab top <= 50 km), as a candidate local shift of the slab."""
import sys

import numpy as np
import pandas as pd
from scipy.stats import gaussian_kde

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[1] / "calibration"))
import common as K  # noqa: E402
from psha9.stats import depth as DP  # noqa: E402
from psha9.stats.gr import CFG  # noqa: E402

C = K.C
OUT = K.ROOT / "trials/method_review"
c, g = K.load()
R = CFG["depth"]["rh"]
r = pd.read_csv(K.ROOT / R["file"], usecols=["Date", "Time", "Lat", "Lon", "Dep", "Dep_Error", "Ml", "Type"])
r = r[(r.Ml >= R["ml"])]
r["t"] = (pd.to_datetime(r.Date + "T" + r.Time, format="ISO8601") - pd.Timestamp("1970-01-01")).dt.total_seconds()
r = r.sort_values("t").reset_index(drop=True)
tq = (pd.to_datetime(c.time.str[:23], format="ISO8601") - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy()
k = (g.known & (c.depth_kind == "measured")).to_numpy() & (tq >= r.t.min() - 60) & (tq <= r.t.max() + 60)
ia, ib = DP.match(tq[k], c.lat.to_numpy()[k], c.lon.to_numpy()[k], r.t.to_numpy(), r.Lat.to_numpy(), r.Lon.to_numpy(), R["dt"], R["dd"])
ix, rr = np.flatnonzero(k)[ia], r.iloc[ib].reset_index(drop=True)
x = pd.DataFrame({"src": c.depth_src.to_numpy()[ix], "off": c.offshore.to_numpy()[ix], "lat": c.lat.to_numpy()[ix], "mw": c.mw.to_numpy()[ix],
                  "dz": c.depth.to_numpy()[ix] + rr.Dep.to_numpy(), "top": g.top.to_numpy()[ix]})
x = x[x.top <= 60]
lim = K.limits()
x["seg"] = K.blocks(x.lat.to_numpy(), lim)
f = lambda q: pd.Series({"n": len(q), "median": np.median(q.dz), "p25": np.percentile(q.dz, 25), "p75": np.percentile(q.dz, 75)})
print("our depth - Riedel-Hornig depth, matched events over a slab top <= 60 km (positive: ours deeper)")
x.to_csv(OUT / "matched_depths.csv", index=False)
A = x.groupby(["src", "off"]).apply(f, include_groups=False).round(1)
print(A[A.n >= 30].to_string())
B = x.groupby("seg").apply(f, include_groups=False).round(1)
print(B.to_string())
A.to_csv(OUT / "depth_bias_by_source.csv")
B.to_csv(OUT / "depth_bias_by_segment.csv")

# Riedel-Hornig interface seismicity against Slab2, per 1 degree
r = r[(r.Lat < -17.5) & (r.Dep_Error <= 5)]
top = C.slab_at(r.Lon.to_numpy(), r.Lat.to_numpy())[0]
d = -r.Dep.to_numpy() - top
q = np.isfinite(top) & (top <= 50) & (np.abs(d) <= 25) & ~C.west_of_edge(r.Lon.to_numpy(), r.Lat.to_numpy())
rows = []
for la in np.arange(-44, -17, 1.0):
    m = q & (r.Lat.to_numpy() >= la) & (r.Lat.to_numpy() < la + 1)
    if m.sum() < 200:
        continue
    v = d[m]
    z = np.linspace(-25, 25, 501)
    kd = gaussian_kde(v, bw_method=0.15)(z)
    bs = []
    rng = np.random.default_rng(1)
    for _ in range(100):
        s = rng.choice(v, min(v.size, 5000))
        bs.append(z[np.argmax(gaussian_kde(s, bw_method=0.15)(z))])
    rows.append({"lat": la + 0.5, "n": int(m.sum()), "mode": z[np.argmax(kd)], "mode_p05": np.percentile(bs, 5), "mode_p95": np.percentile(bs, 95),
                 "median": np.median(v)})
O = pd.DataFrame(rows).round(2)
O.to_csv(OUT / "rh_offset.csv", index=False)
print(O.to_string(index=False))
