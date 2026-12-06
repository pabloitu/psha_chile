"""Trial, not used: does a minimum sigma (floor) improve the reported depth errors? Each source's free depths with a
reported error, matched to GCCEL (sigma_ref = GCCEL error) and Sippl et al. 2018 (no error, sigma_ref = 0); scored as
compare.py with sigma = max(reported, floor). ComCat and ISC-GEM from their raw tables; ISC, ISC-EHB, GUC (CSN in
ISC) and NEIC from the ISC origins with the ISF errors."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).parent
ROOT = H.parents[1]
sys.path.insert(0, str(H / "nonlinloc"))
sys.path.insert(0, str(ROOT / "src"))
from compare import PY_T, score  # noqa: E402
from psha9.stats import depth as DP  # noqa: E402

F = [0, 1, 2, 3, 4, 5, 6, 8, 10]
raw = ROOT / "data/raw/catalog"
o = pd.read_csv(raw / "isf_2026-11-22_origins.csv", low_memory=False)
S = {a: o[o.agency == a] for a in ("ISC", "ISC-EHB", "GUC", "NEIC")}
for s, n in (("comcat", "ComCat"), ("iscgem", "ISC-GEM")):
    S[n] = pd.read_csv(raw / f"{s}_2026-11-10_events.csv", low_memory=False)
g = pd.read_csv(raw / "gccel_2026-11-11_events.csv")
g = g[g.depth_fixed.astype(str) != "True"].assign(sr=lambda d: d.depth_err.fillna(3.0))
q = pd.read_csv(H / "sippl_2018/IPOC_seismicity_catalogue_2007_2014.txt", sep=r"\s+", comment="#", header=None,
                names=["year", "month", "day", "hour", "minute", "s", "lat", "lon", "depth", "ml", "c"])
q = q[q.ml >= 2.5].assign(time=lambda d: pd.to_datetime(d[["year", "month", "day", "hour", "minute"]]).dt.strftime("%Y-%m-%dT%H:%M:00")
                          , sr=0.0)
q["t"] = PY_T(q.time) + q.s
g["t"] = PY_T(g.time)
rows = []
for name, x in S.items():
    x = x[(x.depth_fixed.astype(str) != "True") & (x.depth_err > 0)].copy()
    x["t"] = PY_T(pd.Series(pd.to_datetime(x.time.astype(str).str.strip().str.replace(" ", "T"), format="ISO8601", errors="coerce")).dt.strftime("%Y-%m-%dT%H:%M:%S.%f"))
    for rn, r in (("GCCEL", g), ("Sippl 2018", q)):
        r = r.sort_values("t")
        ia, ib = DP.match(x.t.to_numpy(), x.lat.to_numpy(), x.lon.to_numpy(), r.t.to_numpy(), r.lat.to_numpy(), r.lon.to_numpy(), 10.0, 50.0)
        if len(ia) < 30:
            continue
        dz = x.depth.to_numpy()[ia] - r.depth.to_numpy()[ib]
        e, sr = x.depth_err.to_numpy()[ia], r.sr.to_numpy()[ib]
        for f in F:
            rows.append(dict(source=name, ref=rn, floor=f, med_reported=np.median(e), **score(dz, np.maximum(e, f), sr)))
d = pd.DataFrame(rows).round(3)
d.to_csv(H / "floors.csv", index=False)
print(d[["source", "ref", "floor", "n", "med_reported", "within_1sigma", "loglik"]].to_string(index=False))
