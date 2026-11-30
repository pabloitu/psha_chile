import numpy as np

from psha9.stats import gr as G
from psha9.stats import uncertainty as UN

TABLE, TE = [(5.0, 1976)], 2026.0


def sample(seed, n, kids=0):
    rng = np.random.default_rng(seed)
    m = np.round(5.0 + np.floor(rng.exponential(1 / G.LN10, n) / 0.1) * 0.1, 1)
    t = rng.uniform(1976, TE, n)
    cl = np.arange(n)
    if kids:
        m, t, cl = np.r_[m, np.repeat(m, kids)], np.r_[t, np.repeat(t, kids) + 0.01], np.r_[cl, np.repeat(cl, kids)]
    return m, t, cl


def test_dispersion_poisson_and_clusters():
    m, t, _ = sample(1, 4000)
    f = G.fit(m, t, np.ones(m.size), TABLE, TE, shape="taper", top=8.6, corner=8.5)
    assert abs(UN.dispersion(f, t, TE, 2) - 1) < 0.6
    m, t, cl = sample(2, 800, kids=4)
    f = G.fit(m, t, np.ones(m.size), TABLE, TE, shape="taper", top=8.6, corner=8.5)
    assert 3.0 < UN.dispersion(f, t, TE, 2) < 7.5


def test_poisson_covariance_matches_event_bootstrap():
    m, t, _ = sample(3, 3000)
    f = G.fit(m, t, np.ones(m.size), TABLE, TE, shape="taper", top=8.6, corner=8.5, nboot=600, rng=np.random.default_rng(4))
    C = UN.cov(f)
    assert abs(np.sqrt(C[1, 1]) / np.nanstd(f["bb"]) - 1) < 0.15
    assert abs(np.sqrt(C[0, 0]) / np.nanstd(np.log10(f["rr"])) - 1) < 0.15


def test_widen_keeps_b():
    C = np.array([[0.01, 0.002], [0.002, 0.003]])
    assert np.allclose(UN.widen(C, 1.0), C)
    W = UN.widen(C, 9.0)
    assert W[1, 1] == C[1, 1] and W[0, 1] == C[0, 1] and W[0, 0] > C[0, 0]
