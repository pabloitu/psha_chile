"""Trial, not used (Q-67): conversions fitted on GCMT pairs only against W-phase / regional pairs only."""
import numpy as np
import pandas as pd

from psha9.catalog import magnitude as G
from psha9.catalog.match import ROOT, tsec, year

r = ROOT / "runs/catalog/cat-01"
c = pd.read_csv(r / "catalog.csv", low_memory=False)
M = pd.read_csv(r / "magnitudes.csv", dtype=str).assign(mag=lambda d: d.mag.astype(float),
                                                       err=lambda d: pd.to_numeric(d.err, errors="coerce"))
e = pd.DataFrame({"event_id": c.event_id, "z": c.depth, "yr": year(tsec(c.time))})
R, _, _ = G.reference(M)
W = [s for s in G.WFAM]
F = {"all": G.relations(M, R, e, boot=0), "gcmt": G.relations(M, R, e, ref_scales=["GCMT Mw"], boot=0),
     "w": G.relations(M, R, e, ref_scales=W, boot=0)}
rows = []
for sc in ["ISC mb", "NEIC mb", "GUC ML", "SJA ML", "ISC MS", "NEIC MS"]:
    for q, f in F["all"][sc]["parts"].items():
        for mw in (4.5, 5.0, 5.5, 6.0):
            x = G.pl(f["p"], np.array([mw]))
            row = {"scale": sc, "group": q, "Mw (all pairs)": mw}
            for k in ("gcmt", "w"):
                g = F[k].get(sc)
                p = g["parts"].get(q) if g else None
                row[f"n {k}"] = p["n"] if p else 0
                row[k] = round(float(G.conv(p, x)[0][0]), 2) if p and g["split"] == F["all"][sc]["split"] else np.nan
                row[f"range {k}"] = f"{p['ymin']:.1f}–{p['ymax']:.1f}" if p else ""
            rows.append(row)
t = pd.DataFrame(rows)
t["gcmt − w"] = (t.gcmt - t.w).round(2)
t.to_csv(ROOT / "trials/reference/compare.csv", index=False)
print(t.to_string(index=False))
print({k: {s: (F[k][s]["form"], F[k][s]["split"]) for s in ["ISC mb", "NEIC mb", "GUC ML", "SJA ML"] if s in F[k]} for k in F})
