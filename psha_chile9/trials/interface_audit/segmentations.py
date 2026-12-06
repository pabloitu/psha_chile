"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). Which of the six segment limits of D-IF-03 does the
record of large events support as a limit between different rates? Every one of the 64 segmentations that the six
limits allow (each unit a run of neighbouring segments, its own tapered fit from Mw 5.0 as stats fits a unit, its rate
spread inside the unit by fault area), scored on the seven segments with the five scores of audit.py: Poisson on the
0.1 bins from Mw 7.0, negative binomial with the cluster dispersion on the classes, Poisson on whole sequences, and the
last two with every unit fitted before 1990 and scored on 1990 to the end of the catalogue. Two parameters per unit.

Writes trials/interface_audit/segmentations.csv (the 64 segmentations) and segmentation_limits.csv (per limit: the mean score of the
32 segmentations that keep it minus the mean of the 32 that do not).

Usage: python trials/interface_audit/segmentations.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import gammaln

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD)); sys.path.insert(0, str(TD.parent / "interface_bridge"))
import audit as AU
import complete as CP

from psha9.stats import gr as G
from psha9.stats import run as R

SEGS, C, A = AU.SEGS, AU.C, AU.A
LIMITS = [37.0, 32.0, 29.9, 26.0, 23.3, 19.1]  # between seg1|seg2 ... seg6|seg7


def units(d, U, T, te):
    """Rates per 0.1 bin, area and fit of every run of neighbouring segments."""
    out = {}
    for i in range(1, 8):
        for j in range(i, 8):
            g = list(range(i, j + 1))
            k = f"seg{i}" if i == j else AU.pooled(d, U, T, g)
            f = R.fit(d, k, dict(U[k]), te, T, "taper", done={}, nboot=0)
            out[(i, j)] = (G.rates(f), sum(A[f"seg{q}"] for q in g), f)
    return out


def runs(mask):
    out, i = [], 1
    for k in range(1, 7):
        if mask >> (k - 1) & 1:
            out.append((i, k))
            i = k + 1
    return out + [(i, 7)]


def rates(un, mask):
    return {f"seg{q}": un[(i, j)][0] * A[f"seg{q}"] / un[(i, j)][1] for i, j in runs(mask) for q in range(i, j + 1)}


def main():
    d, U, T, te = CP.setup()
    nn = pd.read_csv(CP.ST / "declustered_nn.csv")
    d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
    fm = R.fit(d, "interface", dict(U["interface"]), te, T, "taper", done={}, nboot=0)
    Tf = {u: G.table_years(R.table_of(U[u], T), te, R.F["floor"])[1] for u in SEGS}
    un = units(d, U, T, te)
    own = {f"seg{i}": un[(i, i)][2] for i in range(1, 8)}
    seq = AU.sequences(d, fm, own)
    dp = d[d.t < AU.T0].copy()
    Tp = {k: [(m, y) for m, y in v if y < AU.T0] for k, v in T.items()}
    up = units(dp, dict(U), Tp, AU.T0)
    after = (d.t >= AU.T0).to_numpy()
    m = d.mw.to_numpy()
    oev = {u: np.array([d["W_" + u].to_numpy()[after & (m >= a - 1e-6) & (m < b - 1e-6)].sum() for a, b in AU.CLS]) for u in SEGS}
    sq = d[after & (d.W_interface > 0) & (d.mw >= 7.0 - 1e-6)]
    sq = sq.loc[sq.groupby("cl").mw.idxmax()]
    osq = {u: np.array([sq.loc[(sq.mw >= a - 1e-6) & (sq.mw < b - 1e-6), "W_" + u].sum() for a, b in AU.CLS]) for u in SEGS}
    rows = []
    for mask in range(64):
        r = rates(un, mask)
        nb, ls, x2 = AU.classes(r, own, Tf, seq)
        rp = rates(up, mask)
        pe, ps = 0.0, 0.0
        for u in SEGS:
            ec = np.array([rp[u][(C >= a - 1e-6) & (C < b - 1e-6)].sum() for a, b in AU.CLS]) * (te - AU.T0)
            pe += float((oev[u] * np.log(ec) - ec - gammaln(oev[u] + 1)).sum())
            es = ec * AU.RHO
            ps += float((osq[u] * np.log(es) - es - gammaln(osq[u] + 1)).sum())
        kept = [LIMITS[k - 1] for k in range(1, 7) if mask >> (k - 1) & 1]
        e7 = {u: float((r[u] * Tf[u])[C >= 7.0 - 1e-6].sum()) for u in SEGS}
        rows.append(dict(code=mask, units=len(kept) + 1, limits=" | ".join(f"{x:g}" for x in kept) or "none", loglik=AU.loglik(r, own, Tf),
                         loglik_nb=nb, loglik_seq=ls, pro_loglik=pe, pro_loglik_seq=ps,
                         max_e_o7=max(e7[u] / own[u]["cnt"][C >= 7.0 - 1e-6].sum() for u in SEGS),
                         min_e_o7=min(e7[u] / own[u]["cnt"][C >= 7.0 - 1e-6].sum() for u in SEGS)))
    x = pd.DataFrame(rows)
    sc = ["loglik", "loglik_nb", "loglik_seq", "pro_loglik", "pro_loglik_seq"]
    for k in sc:
        x["d_" + k] = x[k] - x.loc[x["code"] == 63, k].iloc[0]
    for k in sc[:3]:
        x["aic_" + k] = 2 * 2 * x.units - 2 * x[k]
        x["aic_" + k] -= x.loc[x["code"] == 63, "aic_" + k].iloc[0]
    x["mean_d"] = x[["d_" + k for k in sc]].mean(1)
    x.to_csv(TD / "segmentations.csv", index=False, float_format="%.4g")
    lim = []
    for k in range(1, 7):
        on = (x["code"].to_numpy() >> (k - 1) & 1).astype(bool)
        best = x.sort_values("mean_d", ascending=False).head(8)
        lim.append(dict(limit=LIMITS[k - 1], between=f"seg{k} | seg{k + 1}", **{q: x.loc[on, q].mean() - x.loc[~on, q].mean() for q in sc},
                        in_top8=int((best["code"].to_numpy() >> (k - 1) & 1).sum())))
    lim = pd.DataFrame(lim)
    lim.to_csv(TD / "segmentation_limits.csv", index=False, float_format="%.4g")
    return x, lim


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_rows", 80)
    x, lim = main()
    c = ["units", "limits", "d_loglik", "d_loglik_nb", "d_loglik_seq", "d_pro_loglik", "d_pro_loglik_seq", "mean_d", "aic_loglik", "aic_loglik_seq",
         "min_e_o7", "max_e_o7"]
    print(x.sort_values("mean_d", ascending=False)[c].round(2).to_string(index=False))
    print(lim.round(2).to_string(index=False))
