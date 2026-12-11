"""GMM_02 Part C: the residuals of every candidate decomposed into bias, event, station and within-event terms, their
trends, and the scores LLH, EDR and |bias| with an event bootstrap of the ranks."""
import numpy as np
import pandas as pd
from scipy.stats import norm, rankdata

from . import residuals as R
from .records import CFG


def crossed(r, ev, st, it=500, tol=1e-9):
    """Mixed-effects split r = c + δB_e + δS2S_s + δWS with crossed event and station random intercepts (Al Atik et
    al. 2010 notation; Abrahamson & Youngs 1992 for the event part), fitted by expectation-maximisation with the
    conditional variances of each term and the covariance between the event and station terms left out.

    Returns
    -------
    dict
        c, its standard error 1/sqrt(Σ n_e / (φ² + n_e τ²)) with φ² = φS2S² + φSS² (stations treated as within-event
        for the error), τ, φS2S, φSS, and the terms: b (per event), a (per station), w (per record).
    """
    e, ie = np.unique(ev, return_inverse=True)
    s, js = np.unique(st, return_inverse=True)
    ne, ns = np.bincount(ie).astype(float), np.bincount(js).astype(float)
    v = r.var()
    t2, s2, p2 = v / 3, v / 3, v / 3
    c, b, a = r.mean(), np.zeros(len(e)), np.zeros(len(s))
    for _ in range(it):
        b = t2 * np.bincount(ie, r - c - a[js]) / (ne * t2 + p2)
        vb = t2 * p2 / (ne * t2 + p2)
        a = s2 * np.bincount(js, r - c - b[ie]) / (ns * s2 + p2)
        va = s2 * p2 / (ns * s2 + p2)
        c = np.mean(r - b[ie] - a[js])
        w = r - c - b[ie] - a[js]
        new = (np.mean(b ** 2 + vb), np.mean(a ** 2 + va), np.mean(w ** 2 + vb[ie] + va[js]))
        done = max(abs(x - y) for x, y in zip(new, (t2, s2, p2))) < tol
        t2, s2, p2 = new
        if done:
            break
    se = 1 / np.sqrt((ne / (s2 + p2 + ne * t2)).sum())
    return dict(c=c, se=se, tau=np.sqrt(t2), phi_s2s=np.sqrt(s2), phi_ss=np.sqrt(p2),
                b=pd.Series(b, index=e), a=pd.Series(a, index=s), w=w)


def subset(d, s):
    return d[d.mw >= s.get("mw_min", -9)]


def near(d, cls, km):
    return (d.rhypo if cls == "inslab" else d.rrup) < km


def decompose(res, d, cls, cfg=CFG):
    """Per model, period and subset: bias, τ, φS2S, φSS of the data, the model's own σ (τ, φ where published), z,
    the bias on the near-source records; and the record terms of the subset 'all'."""
    rec = d.set_index("record_id")
    km = cfg["trends"]["near_km"]
    rows, terms = [], []
    for (k, imt), f in res.groupby(["gmm", "imt"], sort=False):
        f = f.join(rec[["mw", "rrup", "rhypo"]], on="record_id")
        for sk, s in cfg["subsets"].items():
            g = subset(f, s)
            if g.event_id.nunique() < 5:
                continue
            x = crossed(g.r.to_numpy(), g.event_id.to_numpy(), g.station.to_numpy())
            n = g[near(g, cls, km)]
            cn = R.bias(n.r.to_numpy(), n.event_id.to_numpy()) if n.event_id.nunique() >= 3 else (np.nan,) * 4
            split = bool((g.tau > 0).all())
            rows.append(dict(cls=cls, subset=sk, gmm=k, imt=imt, n_ev=g.event_id.nunique(), n_rec=len(g),
                             n_sta=g.station.nunique(), n_sta_rep=int((g.station.value_counts() >= 2).sum()),
                             bias=x["c"], bias_se=x["se"], tau=x["tau"], phi_s2s=x["phi_s2s"], phi_ss=x["phi_ss"],
                             phi=np.hypot(x["phi_s2s"], x["phi_ss"]), sig=np.sqrt(x["tau"] ** 2 + x["phi_s2s"] ** 2
                                                                                   + x["phi_ss"] ** 2),
                             tau_m=np.sqrt((g.tau ** 2).mean()) if split else np.nan,
                             phi_m=np.sqrt((g.phi ** 2).mean()) if split else np.nan,
                             sig_m=np.sqrt((g.sig ** 2).mean()), z_mean=g.z.mean(), z_sd=g.z.std(),
                             z_out=np.mean(np.abs(g.z) > 2), near_n_ev=n.event_id.nunique(), near_bias=cn[0],
                             near_se=cn[1]))
            if sk == "all":
                terms.append(pd.DataFrame(dict(record_id=g.record_id, event_id=g.event_id, station=g.station, gmm=k,
                                               imt=imt, r=g.r, z=g.z, c=x["c"], db=g.event_id.map(x["b"]).to_numpy(),
                                               ds2s=g.station.map(x["a"]).to_numpy(), dws=x["w"])))
    return pd.DataFrame(rows), pd.concat(terms, ignore_index=True)


def trends(t, d, cls, cfg=CFG):
    """Binned means (with standard errors) and straight-line slopes (with standard errors): bias per Mw band (c + mean
    δB of the band) and δB against depth; δWS against Rrup and Rhypo per Mw band and against Vs30."""
    T = {k: np.asarray(v, float) for k, v in cfg["trends"].items() if isinstance(v, list)}
    rec = d.set_index("record_id")
    rows, bins = [], []
    for (k, imt), f in t.groupby(["gmm", "imt"], sort=False):
        f = f.join(rec[["mw", "hypo_depth", "rrup", "rhypo", "vs30"]], on="record_id")
        ev = f.groupby("event_id").agg(mw=("mw", "first"), hypo_depth=("hypo_depth", "first"), db=("db", "first"),
                                       c=("c", "first"))
        jobs = [("mw", "all", ev.mw, ev.c + ev.db, "bias per band (c + δB)"),
                ("hypo_depth", "all", ev.hypo_depth, ev.db, "δB"), ("vs30", "all", f.vs30, f.dws, "δWS")]
        mb = T["mw_bands"]
        for lo, hi in zip(mb[:-1], mb[1:]):
            g = f[(f.mw >= lo) & (f.mw < hi)]
            lab = f"{lo:g}–{hi:g}"
            jobs += [("rrup", lab, g.rrup, g.dws, "δWS"), ("rhypo", lab, g.rhypo, g.dws, "δWS")]
        for x, band, xs, ys, term in jobs:
            if len(ys) < 10:
                continue
            b, sl, se = R.binned(xs, ys, T[x])
            if x in ("rrup", "rhypo"):
                xs = np.log(np.maximum(xs, 1.0))
                sl, se = R.binned(xs, ys, np.log(np.maximum(T[x], 1.0)))[1:]
            rows.append(dict(cls=cls, gmm=k, imt=imt, x=x, band=band, term=term, slope=sl, slope_se=se, n=len(ys),
                             slope_unit="per ln km" if x in ("rrup", "rhypo") else f"per unit of {x}"))
            bins.append(b.assign(cls=cls, gmm=k, imt=imt, var=x, band=band, term=term))
    return pd.DataFrame(rows), pd.concat(bins, ignore_index=True)


def boot(res, stats, imts, nboot=1000, seed=2, scores=("llh", "edr", "abs_bias")):
    """Event bootstrap of the scores at the periods imts, any of LLH, EDR (as scores.boot_ranks) and |bias| (the
    generalised least-squares mean with the full-sample τ and φ of each model); the mean rank is over the scores
    and periods. Returns per model the 5, 50, 95 % of
    its mean rank and place, the share of resamples where it is first, and p_best: the share where its mean rank is at
    most the full-sample best model's."""
    rng = np.random.default_rng(seed)
    ev = np.unique(res.event_id)
    cnt = np.stack([np.bincount(rng.integers(0, len(ev), len(ev)), minlength=len(ev)) for _ in range(nboot)])
    gm = list(dict.fromkeys(res.gmm))
    Rk, full = [], []
    for imt in imts:
        f = res[res.imt == imt]
        p = f.pivot(index="record_id", columns="gmm")
        e = f.drop_duplicates("record_id").set_index("record_id").event_id.loc[p.index].to_numpy()
        ie = np.searchsorted(ev, e)
        o = p["obs"][gm[0]].to_numpy()
        mu, sg, md, r = (p[k][gm].to_numpy().T for k in ("mu", "sig", "mde", "r"))
        lp = -norm.logpdf(o, mu, sg) / np.log(2)
        W1 = np.ones((1, len(ev)))
        out = []
        for C in (cnt, W1):
            Wt = C[:, ie].astype(float)
            sw = Wt.sum(1)[:, None]
            mean = lambda x: Wt @ x.T / sw
            mx, my = mean(mu), (Wt @ o)[:, None] / sw
            sxy, sxx = mean(mu * o) - mx * my, mean(mu ** 2) - mx ** 2
            syy = (Wt @ o ** 2)[:, None] / sw - my ** 2
            kap = np.sqrt(mean((o - mu) ** 2) / (syy - sxy ** 2 / sxx))
            llh, edr = mean(lp), np.sqrt(kap * mean(md ** 2))
            ab = np.zeros_like(llh)
            sq = stats[stats.imt == imt].set_index("gmm")
            ne = np.bincount(ie, minlength=len(ev)).astype(float)
            for j, k in enumerate(gm):
                q = sq.loc[k]
                se_ = np.bincount(ie, r[j], minlength=len(ev))
                w = 1 / (q.phi ** 2 + ne * q.tau ** 2)
                ok = ne > 0
                ab[:, j] = np.abs((C[:, ok] * w[ok] * se_[ok]).sum(1) / (C[:, ok] * w[ok] * ne[ok]).sum(1))
            sc = dict(llh=llh, edr=edr, abs_bias=ab)
            out.append([rankdata(sc[k], "min", axis=1) for k in scores])
        Rk += out[0]
        full += out[1]
    mr, m0 = np.mean(Rk, 0), np.mean(full, 0)[0]
    best = int(np.argmin(m0))
    place = rankdata(mr, "min", axis=1)
    q = lambda x: np.percentile(x, [5, 50, 95], axis=0)
    m5, m50, m95 = q(mr)
    p5, p50, p95 = q(place)
    return pd.DataFrame(dict(gmm=gm, mean_rank=m0, place=rankdata(m0, "min"), mean_rank_5=m5, mean_rank_50=m50,
                             mean_rank_95=m95, place_5=p5, place_50=p50, place_95=p95, first=np.mean(place == 1, 0),
                             p_best=np.mean(mr <= mr[:, [best]], 0)))
