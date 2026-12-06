"""G1 step 4: scores of the GMMs: LLH (Scherbaum et al. 2009), LLH weights, EDR (Kale & Akkar 2013), event bootstrap;
the GM1 ranking rule and the bootstrap of the ranks (GMM_01). Ported from psha_chile8 gmm/scores.py and summary.py."""
import numpy as np
import pandas as pd
from scipy.stats import norm, rankdata

DD = 0.01
def llh(obs, mu, sig):
    """LLH = −(1/N) Σ log2 g(x_i), g the normal density of the GMM at the observation (ln units)."""
    return -np.mean(norm.logpdf(obs, mu, sig)) / np.log(2)


def llh_weights(v):
    w = 2.0 ** (-np.asarray(v, float))
    return w / w.sum()


def mde(obs, mu, sig):
    """Modified Euclidean distance of each record (Kale & Akkar 2013): D = obs − model is normal with mean a − μ and
    σ; MDE_i = Σ_j |d_j| [P(|D| < |d_j| + dd/2) − P(|D| < |d_j| − dd/2)], bins of width dd up to max |μ_D ± 3σ_D|."""
    from scipy.special import ndtr
    md, s = np.asarray(obs - mu, float), np.asarray(sig, float)
    dmax = np.maximum(np.abs(md + 3 * s), np.abs(md - 3 * s))
    x = np.arange(0, dmax.max() + 2 * DD, DD)
    d = x[:-1] + DD / 2
    out = np.zeros(len(md))
    for a in range(0, len(md), 1000):
        m, ss, dm = md[a:a + 1000, None], s[a:a + 1000, None], dmax[a:a + 1000, None]
        F = ndtr((x - m) / ss) - ndtr((-x - m) / ss)
        out[a:a + 1000] = (d * np.diff(F, axis=1) * (d <= dm)).sum(1)
    return out


def kappa(obs, mu):
    """κ = DE_orig / DE_corr, the medians corrected by the straight line fitted between observed and predicted."""
    b1, b0 = np.polyfit(mu, obs, 1)
    return np.sqrt(((obs - mu) ** 2).sum() / ((obs - (b0 + b1 * mu)) ** 2).sum())


def edr(obs, mu, sig, m=None):
    """MDE (root mean square of the record MDE), κ and EDR = √(κ · mean MDE²)."""
    m = mde(obs, mu, sig) if m is None else m
    k = kappa(obs, mu)
    return np.sqrt(np.mean(m ** 2)), k, np.sqrt(k * np.mean(m ** 2))


def score(res, nboot=200, seed=1):
    """LLH, MDE, κ, EDR per GMM and intensity measure on the records of res, with the 16–84 % range of an event
    bootstrap and the share of resamples where each GMM ranks first (lowest LLH, lowest EDR)."""
    rng = np.random.default_rng(seed)
    rows, boots = [], []
    for imt, f in res.groupby("imt", sort=False):
        ev = np.unique(f.event_id)
        gm = list(dict.fromkeys(f.gmm))
        pre = {}
        for k in gm:
            g = f[f.gmm == k]
            m = g.mde.to_numpy() if "mde" in g else mde(g.obs.to_numpy(), g.mu.to_numpy(), g.sig.to_numpy())
            lp = -norm.logpdf(g.obs, g.mu, g.sig) / np.log(2)
            pre[k] = (g.event_id.to_numpy(), g.obs.to_numpy(), g.mu.to_numpy(), m, lp)
            M, K, E = edr(g.obs.to_numpy(), g.mu.to_numpy(), g.sig.to_numpy(), m)
            rows.append(dict(imt=imt, gmm=k, n_rec=len(g), n_ev=g.event_id.nunique(), llh=lp.mean(), mde=M,
                             kappa=K, edr=E))
        cnt = np.stack([np.bincount(rng.integers(0, len(ev), len(ev)), minlength=len(ev)) for _ in range(nboot)])
        B = np.zeros((nboot, len(gm), 2))
        for j, k in enumerate(gm):
            e, o, mu, m, lp = pre[k]
            W = cnt[:, np.searchsorted(ev, e)].astype(float)
            sw = W.sum(1)
            mean = lambda x: (W * x).sum(1) / sw
            mx, my = mean(mu), mean(o)
            b1 = mean((mu - mx[:, None]) * (o - my[:, None])) / mean((mu - mx[:, None]) ** 2)
            fit = my[:, None] + b1[:, None] * (mu - mx[:, None])
            kap = np.sqrt(mean((o - mu) ** 2) / mean((o - fit) ** 2))
            B[:, j] = np.c_[mean(lp), np.sqrt(kap * mean(m ** 2))]
        for j, k in enumerate(gm):
            boots.append(dict(imt=imt, gmm=k, llh_16=np.percentile(B[:, j, 0], 16),
                              llh_84=np.percentile(B[:, j, 0], 84), edr_16=np.percentile(B[:, j, 1], 16),
                              edr_84=np.percentile(B[:, j, 1], 84), first_llh=np.mean(B[:, :, 0].argmin(1) == j),
                              first_edr=np.mean(B[:, :, 1].argmin(1) == j)))
    t = pd.DataFrame(rows).merge(pd.DataFrame(boots), on=["imt", "gmm"])
    t["w_llh"] = t.groupby("imt").llh.transform(llh_weights)
    return t


def ranks(sc):
    """Rank of every model per measure and score (1 best, ties share the lowest rank) and the mean rank over LLH and
    EDR at all measures (the GM1 rule). sc: one row per model and measure with llh and edr."""
    out = []
    for imt, f in sc.groupby("imt", sort=False):
        for s in ("llh", "edr"):
            out += [dict(imt=imt, score=s, gmm=g, rank=v) for g, v in zip(f.gmm, f[s].rank(method="min"))]
    r = pd.DataFrame(out)
    m = r.groupby("gmm")["rank"].mean().rename("mean_rank").to_frame()
    m["llh_rank"] = r[r.score == "llh"].groupby("gmm")["rank"].mean()
    return r, m.reset_index()


def top(m, group, n=4):
    """The n best models by mean rank (ties broken by the mean LLH rank), one model per group (the better of a
    model's global and South America versions). m: gmm, mean_rank, llh_rank. Returns the keys and whether the last
    place is tied with the next model taken."""
    o = m.sort_values(["mean_rank", "llh_rank"], kind="stable")
    keys, seen = [], set()
    for k in o.gmm:
        g = group.get(k) or k
        if g in seen:
            continue
        seen.add(g)
        keys.append(k)
    q = o.set_index("gmm").loc[keys[:n + 1], ["mean_rank", "llh_rank"]].to_numpy()
    tie = len(q) > n and (q[n - 1] == q[n]).all()
    return keys[:n], bool(tie)


def boot_ranks(res, group, nboot=1000, n=4, seed=2):
    """Whole events resampled nboot times; in each resample LLH and EDR of every model at every measure, the mean
    rank, the place by mean rank and the top n of `top`. res: residuals on the common records (every model on every
    record of a measure). Returns per model the share of resamples in the top n and the 5, 50, 95 % of its place and
    mean rank."""
    rng = np.random.default_rng(seed)
    ev = np.unique(res.event_id)
    cnt = np.stack([np.bincount(rng.integers(0, len(ev), len(ev)), minlength=len(ev)) for _ in range(nboot)])
    gm = list(dict.fromkeys(res.gmm))
    R, L = [], []
    for imt, f in res.groupby("imt", sort=False):
        p = f.pivot(index="record_id", columns="gmm")
        e = f.drop_duplicates("record_id").set_index("record_id").event_id.loc[p.index].to_numpy()
        o = p["obs"][gm[0]].to_numpy()
        mu, sg, md = (p[k][gm].to_numpy().T for k in ("mu", "sig", "mde"))
        lp = -norm.logpdf(o, mu, sg) / np.log(2)
        Wt = cnt[:, np.searchsorted(ev, e)].astype(float)
        sw = Wt.sum(1)[:, None]
        mean = lambda x: Wt @ x.T / sw
        mx, my = mean(mu), (Wt @ o)[:, None] / sw
        sxy = mean(mu * o) - mx * my
        sxx = mean(mu ** 2) - mx ** 2
        syy = (Wt @ o ** 2)[:, None] / sw - my ** 2
        kap = np.sqrt(mean((o - mu) ** 2) / (syy - sxy ** 2 / sxx))
        llh, edr = mean(lp), np.sqrt(kap * mean(md ** 2))
        r1, r2 = rankdata(llh, "min", axis=1), rankdata(edr, "min", axis=1)
        R += [r1, r2]
        L.append(r1)
    mr, lr = np.mean(R, 0), np.mean(L, 0)
    place = rankdata(mr, "min", axis=1)
    intop = np.zeros((nboot, len(gm)), bool)
    for b in range(nboot):
        t, _ = top(pd.DataFrame({"gmm": gm, "mean_rank": mr[b], "llh_rank": lr[b]}), group, n)
        intop[b, [gm.index(k) for k in t]] = True
    q = lambda x: np.percentile(x, [5, 50, 95], axis=0)
    p5, p50, p95 = q(place)
    m5, m50, m95 = q(mr)
    return pd.DataFrame(dict(gmm=gm, share_top=intop.mean(0), place_5=p5, place_50=p50, place_95=p95,
                             mean_rank_5=m5, mean_rank_50=m50, mean_rank_95=m95))
