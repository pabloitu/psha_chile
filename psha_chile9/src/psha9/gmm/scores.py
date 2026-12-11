"""Scores of the GMMs: LLH (scherbaum_2009 eq. 1, p. 3235) and the LLH weights (eq. 14, p. 3244), with an event
bootstrap. Ported from psha_chile8 gmm/scores.py."""
import numpy as np
import pandas as pd
from scipy.stats import norm


def llh(obs, mu, sig):
    """LLH = −(1/N) Σ log2 g(x_i), g the normal density of the GMM at the observation (ln units)."""
    return -np.mean(norm.logpdf(obs, mu, sig)) / np.log(2)


def llh_weights(v):
    w = 2.0 ** (-np.asarray(v, float))
    return w / w.sum()


def score(res, nboot=200, seed=1):
    """LLH per GMM and intensity measure on the records of res, with the 16–84 % range of an event bootstrap, the
    share of resamples where each GMM ranks first (lowest LLH) and the LLH weights."""
    rng = np.random.default_rng(seed)
    rows, boots = [], []
    for imt, f in res.groupby("imt", sort=False):
        ev = np.unique(f.event_id)
        gm = list(dict.fromkeys(f.gmm))
        pre = {}
        for k in gm:
            g = f[f.gmm == k]
            lp = -norm.logpdf(g.obs.to_numpy(), g.mu.to_numpy(), g.sig.to_numpy()) / np.log(2)
            pre[k] = (g.event_id.to_numpy(), lp)
            rows.append(dict(imt=imt, gmm=k, n_rec=len(g), n_ev=g.event_id.nunique(), llh=lp.mean()))
        cnt = np.stack([np.bincount(rng.integers(0, len(ev), len(ev)), minlength=len(ev)) for _ in range(nboot)])
        B = np.zeros((nboot, len(gm)))
        for j, k in enumerate(gm):
            e, lp = pre[k]
            W = cnt[:, np.searchsorted(ev, e)].astype(float)
            B[:, j] = (W * lp).sum(1) / W.sum(1)
        for j, k in enumerate(gm):
            boots.append(dict(imt=imt, gmm=k, llh_16=np.percentile(B[:, j], 16), llh_84=np.percentile(B[:, j], 84),
                              first_llh=np.mean(B.argmin(1) == j)))
    t = pd.DataFrame(rows).merge(pd.DataFrame(boots), on=["imt", "gmm"])
    t["w_llh"] = t.groupby("imt").llh.transform(llh_weights)
    return t
