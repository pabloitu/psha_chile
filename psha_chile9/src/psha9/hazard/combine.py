"""Combination of family jobs (D-LT-03). The families share no logic-tree branch (source branches are per family,
the GMM branch set is per tectonic region), so their realizations are independent and
PoE_total = 1 - prod_f (1 - PoE_f) holds realization by realization. The mean follows exactly: the family mean rates
-ln(1 - mean PoE_f) add. Fractiles are weighted quantiles over the joint realizations, every combination of one
realization per family with the product of their weights: exact() enumerates them by OpenQuake's quantile rule, at
the sites and on the grid (hazard.grid; the final run has 8 640 to 21 600 combinations per GMM set); fractiles() draws
them at random and is left for a product too large to enumerate. Ported from psha_chile8 hazard/combine.py; the
quantile rule is OpenQuake's since DECISIONS item 29 (14 Dec)."""

import numpy as np

QUANTILES = (0.05, 0.16, 0.5, 0.84, 0.95)


def rate(p):
    return -np.log(1 - np.clip(np.asarray(p, float), 0, 1 - 1e-12))


def mean(parts):
    """Exact mean PoE curves (sites, imts, levels) of independent parts, each (curves, w)."""
    r = sum(rate(np.einsum("r,srml->sml", w / w.sum(), c)) for c, w in parts)
    return 1 - np.exp(-r)


def fractiles(parts, q=QUANTILES, n=10000, seed=0):
    """
    Weighted Monte Carlo fractiles of the combined PoE curves.

    Parameters
    ----------
    parts : list of (curves (sites, rlzs, imts, levels), weights (rlzs))
    q : quantiles
    n : draws; each draw picks one realization per part with its weight

    Returns
    -------
    array (len(q), sites, imts, levels)
    """
    rng = np.random.default_rng(seed)
    tot = np.zeros((n,) + parts[0][0].shape[:1] + parts[0][0].shape[2:])
    for c, w in parts:
        k = rng.choice(len(w), size=n, p=w / w.sum())
        tot += rate(c[:, k]).transpose(1, 0, 2, 3)
    return np.quantile(1 - np.exp(-tot), q, axis=0)


def exact(parts, q=QUANTILES, nmax=5e6):
    """
    Exact weighted quantiles over all combinations of one realization per part.

    The quantile rule of OpenQuake 3.26 (hazardlib.stats.quantile_curve), as hazard.post.wquant: the curves sorted,
    equal curves in the order of their weights, and the quantile read by linear interpolation on their cumulative
    weight. It is what a job enumerating the joint tree gives from its realization curves. To haz-22 the knots were
    the cumulative weight minus half the weight.

    Parameters
    ----------
    parts : list of (curves (sites, rlzs, imts, levels), weights (rlzs))
    q : quantiles
    nmax : largest number of combinations accepted

    Returns
    -------
    array (len(q), sites, imts, levels)
    """
    n = int(np.prod([len(w) for _, w in parts]))
    if n > nmax:
        raise ValueError(f"{n} combinations; use fractiles()")
    k = len(parts)
    w = np.ones([1] * k)
    for i, (_, wi) in enumerate(parts):
        w = w * (wi / wi.sum()).reshape([len(wi) if j == i else 1 for j in range(k)])
    w = np.broadcast_to(w, [len(p[1]) for p in parts]).reshape(n)
    o = np.zeros((len(q),) + parts[0][0].shape[:1] + parts[0][0].shape[2:])
    for s in range(o.shape[1]):
        for m in range(o.shape[2]):
            t = 0
            for i, (c, _) in enumerate(parts):
                t = t + rate(c[s, :, m]).reshape([len(c[s]) if j == i else 1 for j in range(k)] + [-1])
            t = 1 - np.exp(-t.reshape(n, -1))
            r = np.lexsort((np.broadcast_to(w[:, None], t.shape), t), axis=0)
            cs = np.cumsum(w[r], axis=0)
            v = np.take_along_axis(t, r, axis=0)
            for l in range(t.shape[1]):
                o[:, s, m, l] = np.interp(q, cs[:, l], v[:, l])
    return o


def quantiles(parts, q=QUANTILES, nmax=5e6, **kw):
    """Exact when the product of realizations is at most nmax, else Monte Carlo (fractiles)."""
    return exact(parts, q, nmax) if np.prod([len(w) for _, w in parts]) <= nmax else fractiles(parts, q, **kw)
