"""GMM_03: the choice of the subduction sets (D-GMM-01) and the residuals by distance.

R1 screen: out are the candidates with a successor among the candidates, congress papers, and the global version of a
group whose regional version is a candidate (cotton_2006 p. 139, criteria 2 and 4, as bravo_2026 p. 88).
R2 scores: per class on the choosing subset, the event bootstrap of the mean rank of the scores of config rank.scores
(LLH and |bias|, Pablo 11 Dec) at the map periods (decomp.boot); kept: p_best >= select.p_best.
R3 set bias: the equal-weight set (the mean of the kept models' ln medians) has its 90 % bias interval (crossed event
and station terms) holding zero on the subset and on each of its bands, at each map period; else the kept model with the
lowest p_best is dropped and the test repeated.
"""
import numpy as np
import pandas as pd

from . import decomp as D
from .records import CFG

Z90 = 1.645


def screen(cls, cfg=CFG):
    """R1: the candidate keys of a class that pass the screen."""
    G = cfg[cls]["gmms"]
    reg = {v.get("group") for k, v in G.items() if v.get("group") and not k.endswith("_GLO")}
    return [k for k, v in G.items() if not v.get("successor") and not v.get("congress")
            and not (k.endswith("_GLO") and v.get("group") in reg)]


def set_bias(res, d, ks, bands, imts):
    """Bias c (± se) of the equal-weight set ks (mean of the ln medians) per band [lo, hi) and period; the records
    every model of ks holds."""
    f = res[res.gmm.isin(ks) & res.imt.isin(imts)].groupby(["record_id", "imt"]).agg(
        obs=("obs", "first"), mu=("mu", "mean"), n=("gmm", "size"), event_id=("event_id", "first"),
        station=("station", "first")).reset_index()
    f = f[f.n == len(ks)].merge(d[["record_id", "mw"]], on="record_id")
    rows = []
    for lo, hi in bands:
        for imt in imts:
            g = f[(f.imt == imt) & (f.mw >= lo) & (f.mw < hi)]
            x = D.crossed((g.obs - g.mu).to_numpy(), g.event_id.to_numpy(), g.station.to_numpy())
            rows.append(dict(lo=lo, hi=hi, imt=imt, n_ev=g.event_id.nunique(), n_rec=len(g), bias=x["c"], se=x["se"],
                             holds_zero=bool(abs(x["c"]) <= Z90 * x["se"])))
    return pd.DataFrame(rows)


def choose(res, d, stats, cls, cfg=CFG):
    """R2 and R3 on each choosing subset of select.<cls>. res: the residuals of the screened candidates on their
    common records. Returns the bootstrap table, the R3 steps and the final set per subset."""
    S, K, mi = cfg["select"], cfg["rank"], cfg["map_imts"]
    boots, steps, final = [], [], []
    for sk, c in S[cls].items():
        lo = cfg["subsets"][sk]["mw_min"]
        rs = res[res.record_id.isin(d[d.mw >= lo].record_id)]
        b = D.boot(rs, stats[stats.subset == sk], mi, K["nboot"], K["boot_seed"], K["scores"])
        b = b.assign(cls=cls, subset=sk, n_ev=rs.event_id.nunique(), kept=b.p_best >= S["p_best"])
        boots.append(b)
        kept = b[b.kept].sort_values("p_best", ascending=False).gmm.tolist()
        bands = [[lo, 99.0]] + [list(x) for x in c["bands"]]
        for step in range(len(kept)):
            ks = kept[:len(kept) - step]
            t = set_bias(rs, d, ks, bands, mi).assign(cls=cls, subset=sk, step=step, models=" ".join(ks))
            steps.append(t)
            if t.holds_zero.all():
                final.append(dict(cls=cls, subset=sk, role=c["role"], models=" ".join(ks), steps=step,
                                  kept_r2=" ".join(kept)))
                break
        else:
            final.append(dict(cls=cls, subset=sk, role=c["role"], models="", steps=len(kept), kept_r2=" ".join(kept)))
    return pd.concat(boots, ignore_index=True), pd.concat(steps, ignore_index=True), pd.DataFrame(final)


def stability(res, d, stats, cls, cfg=CFG):
    """p_best of the screened candidates on the choosing subsets for each seed of select.seeds."""
    S, K, mi = cfg["select"], cfg["rank"], cfg["map_imts"]
    out = []
    for sk in S[cls]:
        rs = res[res.record_id.isin(d[d.mw >= cfg["subsets"][sk]["mw_min"]].record_id)]
        for s in S["seeds"]:
            b = D.boot(rs, stats[stats.subset == sk], mi, K["nboot"], s, K["scores"])
            out.append(b[["gmm", "p_best", "mean_rank"]].assign(cls=cls, subset=sk, seed=s))
    return pd.concat(out, ignore_index=True)


def resid_distance(terms, d, cls, models, cfg=CFG):
    """Within-event residual δWS and total residual c + δB + δWS (the terms of the all-event decomposition of each
    model) per Rrup bin of select.distance, per model, period and magnitude subset: record mean, its standard error
    by event bootstrap inside the bin, record and event counts."""
    S = cfg["select"]["distance"]
    nboot, rng = S["nboot"], np.random.default_rng(S["seed"])
    t = terms[terms.gmm.isin(models) & terms.imt.isin(cfg["map_imts"])].merge(d[["record_id", "mw", "rrup"]],
                                                                             on="record_id")
    t["total"] = t.c + t.db + t.dws
    t["bin"] = pd.cut(t.rrup, S["edges"], right=False)
    rows = []
    for lab, lo in S["subsets"].items():
        for (k, imt, bn), g in t[t.mw >= lo].groupby(["gmm", "imt", "bin"], observed=True):
            ev = g.event_id.to_numpy()
            u, ie = np.unique(ev, return_inverse=True)
            n = np.bincount(ie)
            for term in ("dws", "total"):
                s = np.bincount(ie, g[term].to_numpy())
                C = np.stack([np.bincount(rng.integers(0, len(u), len(u)), minlength=len(u)) for _ in range(nboot)])
                bs = (C @ s) / (C @ n)
                rows.append(dict(cls=cls, subset=lab, gmm=k, imt=imt, term=term, lo=bn.left, hi=bn.right,
                                 mean=g[term].mean(), se=bs.std(), n_rec=len(g), n_ev=len(u),
                                 few=len(u) < S["min_events"]))
    return pd.DataFrame(rows)
