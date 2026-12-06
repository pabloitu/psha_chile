"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). The record of large events along the margin on a
partition finer than the segments: bands of 2 degrees of latitude (by hypocentre). Observed Mw >= 7 and Mw >= 7.5 inside
the completeness windows (the fit's weights; whole sequences at their largest event) against three models, each spread
by footprint area inside its units: the full margin (one fit), the two units (Valdivia, the rest), the seven segments
(own fits). Poisson log-likelihood of the bands under each.

Writes trials/interface_audit/along.csv and along_scores.csv. Usage: python trials/interface_audit/along.py
"""
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from scipy.special import gammaln

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD)); sys.path.insert(0, str(TD.parent / "interface_bridge"))
import audit as AU
import complete as CP

from psha9.stats import gr as G
from psha9.stats import run as R

SEGS, C = AU.SEGS, AU.C
EDGES = np.arange(-45.55, -15.5 + 1e-6, 2.0).tolist()
EDGES[-1] = -15.5
EDGES = [-45.55, -43.5, -41.5, -39.5, -37.5, -35.5, -33.5, -31.5, -29.5, -27.5, -25.5, -23.5, -21.5, -19.5, -17.5, -15.5]


def main():
    d, U, T, te = CP.setup()
    nn = pd.read_csv(CP.ST / "declustered_nn.csv")
    d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
    fm = R.fit(d, "interface", dict(U["interface"]), te, T, "taper", done={}, nboot=0)
    own = {u: R.fit(d, u, dict(U[u]), te, T, "taper", done={}, nboot=0) for u in SEGS}
    k = AU.pooled(d, U, T, [2, 3, 4, 5, 6, 7])
    fr = R.fit(d, k, dict(U[k]), te, T, "taper", done={}, nboot=0)
    Tf = {u: G.table_years(R.table_of(U[u], T), te, R.F["floor"])[1] for u in SEGS}
    y = __import__("yaml").safe_load((CP.ST / "run.yaml").read_text())["reads"]
    fp = gpd.read_file(CP.ROOT / y["data"] / "interface_footprints.geojson") if (CP.ROOT / y["data"] / "interface_footprints.geojson").exists() \
        else gpd.read_file(CP.ROOT / "data/raw/shapes/interface_footprints.geojson")
    fp = fp[(fp.bottom == 50) & (fp.segment != "margin")].set_index("segment").geometry
    area = lambda g: shapely.area(g) * np.cos(np.radians(g.centroid.y)) if not g.is_empty else 0.0
    A = {u: area(fp[u]) for u in SEGS}
    rest = sum(A[f"seg{i}"] for i in range(2, 8))
    rows = []
    e = d[fm["w"] > 0].assign(w=fm["w"][fm["w"] > 0])
    for M in (7.0, 7.5):
        s = C >= M - 1e-6
        ex = {"margin": {u: float((G.rates(fm) * Tf[u])[s].sum()) * A[u] / sum(A.values()) for u in SEGS},
              "two": {u: float(((G.rates(own["seg1"]) if u == "seg1" else G.rates(fr) * A[u] / rest) * Tf[u])[s].sum()) for u in SEGS},
              "seven": {u: float((G.rates(own[u]) * Tf[u])[s].sum()) for u in SEGS}}
        ev = e[e.mw >= M - 1e-6]
        top = ev.loc[ev.groupby("cl").mw.idxmax()]
        for a, b in zip(EDGES[:-1], EDGES[1:]):
            box = shapely.box(-85, a, -60, b)
            sh = {u: area(fp[u].intersection(box)) / A[u] for u in SEGS}
            q = (ev.lat >= a) & (ev.lat < b)
            qt = (top.lat >= a) & (top.lat < b)
            rows.append(dict(M=M, south=a, north=b, obs=ev.w[q].sum(), sequences=top.w[qt].sum(),
                             **{m: sum(v[u] * sh[u] for u in SEGS) for m, v in ex.items()}))
    x = pd.DataFrame(rows)
    sc = []
    for M, g in x.groupby("M"):
        rho = g.sequences.sum() / g.obs.sum()
        for m in ("margin", "two", "seven"):
            ll = float((g.obs * np.log(g[m]) - g[m] - gammaln(g.obs + 1)).sum())
            es = g[m] * rho
            ls = float((g.sequences * np.log(es) - es - gammaln(g.sequences + 1)).sum())
            sc.append(dict(M=M, model=m, expected=g[m].sum(), observed=g.obs.sum(), loglik=ll, loglik_seq=ls,
                           chi2=float(((g.obs - g[m]) ** 2 / g[m]).sum()), chi2_seq=float(((g.sequences - es) ** 2 / es).sum())))
    sc = pd.DataFrame(sc)
    x.to_csv(TD / "along.csv", index=False, float_format="%.4g")
    sc.to_csv(TD / "along_scores.csv", index=False, float_format="%.4g")
    return x, sc


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    x, sc = main()
    print(x.round(2).to_string(index=False))
    print(sc.round(2).to_string(index=False))
