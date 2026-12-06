"""Trial, not used: our mb and ML conversions and the published ones of Cabello et al. (2025) and Candia and Macedo
(2026, Table 6) against the regional Mw, on the same events (relations as listed in psha_chile8 magnitude_check.PUB)."""
import json

import numpy as np
import pandas as pd

from psha9.catalog import magnitude as G
from psha9.catalog.match import ROOT, tsec, year

r = ROOT / "runs/catalog/cat-02"
c = pd.read_csv(r / "catalog.csv", low_memory=False).set_index("event_id")
M = pd.read_csv(r / "magnitudes.csv", dtype=str).assign(mag=lambda d: d.mag.astype(float))
F = json.load(open(r / "relations.json"))
W = M[M.scale.isin(["GUC Mwr", "CSN web Mw", "NEIC Mwr"])].pivot(index="event_id", columns="scale", values="mag")
reg = pd.Series(G.first([(k, W[k].to_numpy()) for k in W])[0], index=W.index)
PUB = {"ISC mb": {"Cabello": lambda x, z: 0.87 * x + 0.75},
       "NEIC mb": {"Cabello": lambda x, z: 1.04 * x - 0.02, "Candia–Macedo": lambda x, z: 0.994 * x + 0.179},
       "GUC ML": {"Cabello": lambda x, z: np.where(z > 50, 0.94 * x + 0.30, 0.80 * x + 1.15)}}
rows = []
for sc, pub in PUB.items():
    p = M[(M.scale == sc) & M.event_id.isin(reg.index)].join(c[["depth", "time"]], on="event_id")
    x, z, y = p.mag.to_numpy(float), p.depth.to_numpy(float), p.event_id.map(reg).to_numpy(float)
    yr = year(tsec(p.time))
    v = {"ours": G.convert(F[sc], x, z, yr)[0], **{k: f(x, z) for k, f in pub.items()}}
    for lo in (4.5, 4.75, 5.0, 5.25):
        k = (y >= lo) & (y < lo + 0.25)
        rows.append({"scale": sc, "regional Mw": f"{lo}–{lo + 0.25}", "n": int(k.sum()),
                     **{n: round(float(np.median((u - y)[k])), 2) for n, u in v.items()}})
t = pd.DataFrame(rows)
t.to_csv(ROOT / "trials/reference/mb_others.csv", index=False)
print(t.to_string(index=False))
