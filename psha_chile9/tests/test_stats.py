import numpy as np
import pandas as pd
import pytest

from psha9.stats import decluster as D
from psha9.stats import gr as G
from psha9.stats import run as R
from psha9.stats import table as T

TABLE = [(5.0, 1976)]


def sample(seed, n=4000, lo=5.0):
    rng = np.random.default_rng(seed)
    return np.round(lo + np.floor(rng.exponential(1 / G.LN10, n) / 0.1) * 0.1, 1), rng.uniform(1976, 2026, n)


def clustered(seed, nmain=400, kids=0):
    m, t = sample(seed, nmain)
    cl = np.arange(nmain)
    if kids:
        m, t, cl = np.r_[m, np.repeat(m, kids)], np.r_[t, np.repeat(t, kids) + 0.01], np.r_[cl, np.repeat(cl, kids)]
    return m, t, np.ones(m.size), cl


def test_bins_and_table_years():
    c = G.centres()
    assert abs(c[0] - 3.5) < 1e-9 and abs(c[G.kbin(5.0)] - 5.0) < 1e-9 and G.kbin(4.96) == G.kbin(5.04)
    yr, obs = G.table_years([(5.0, 1976), (7.0, 1905)], 2026.0, top=8.0)
    assert yr[G.kbin(4.9)] == np.inf and yr[G.kbin(5.0)] == 1976 and yr[G.kbin(6.9)] == 1976 and yr[G.kbin(7.0)] == 1905
    assert obs[G.kbin(7.9)] == 121 and obs[G.kbin(8.0)] == 0
    assert G.table_years([(5.0, 1976), (5.2, 1964)], 2026.0, floor=5.4)[0][G.kbin(5.3)] == np.inf


def test_decimal_year_is_exact_at_the_turn_of_a_year():
    t = R.decyear(["1964-01-01T00:00:00.000", "1513-01-01T00:00:00.000", "2026-07-02T12:00:00.000"])
    assert t[0] == 1964 and t[1] == 1513 and abs(t[2] - 2026.5) < 1e-6


def test_weights_scale_the_rate_not_b():
    m, t = sample(0)
    w = np.ones(m.size)
    a = G.fit(m, t, w, TABLE, 2026.0)
    h = G.fit(np.r_[m, m], np.r_[t, t], np.r_[0.3 * w, 0.7 * w], TABLE, 2026.0)
    p = G.fit(m, t, 0.4 * w, TABLE, 2026.0)
    assert abs(a["b"] - 1) < 0.05 and abs(a["rate"] / (m.size / 50) - 1) < 1e-9
    assert abs(a["b"] - h["b"]) < 1e-9 and abs(a["rate"] / h["rate"] - 1) < 1e-9
    assert abs(a["b"] - p["b"]) < 1e-9 and abs(p["rate"] / a["rate"] - 0.4) < 1e-9
    assert abs(G.magw(0.5, 2.2 / G.LN10) - 0.546) < 1e-3
    assert abs(G.fit(m, t, w, TABLE, 2026.0, bfix=a["b"] + 0.2)["rate"] / a["rate"] - 1) < 1e-9


def test_shapes():
    m, t = sample(1)
    w = np.ones(m.size)
    f = G.fit(m, t, w, TABLE, 2026.0)
    tr = G.fit(m, t, w, TABLE, 2026.0, shape="trunc", top=9.7)
    tp = G.fit(m, t, w, TABLE, 2026.0, shape="taper", corner=11.0)
    assert abs(tr["b"] - f["b"]) < 1e-3 and abs(tp["b"] - f["b"]) < 2e-3
    q = G.fit(m, t, w, TABLE, 2026.0, shape="trunc", top=8.6)
    assert G.n_ge(q, 8.6) == 0 and abs(G.n_ge(q, 5.0) - q["rate"]) < 1e-12
    assert abs(G.rates(q)[G.kbin(5.0):].sum() - q["rate"]) < 1e-9
    lo = G.fit(m, t, w, TABLE, 2026.0, shape="taper", corner=8.5)
    assert G.n_ge(dict(lo, b=f["b"], rate=f["rate"]), 9.0) < 0.5 * G.n_ge(f, 9.0)


@pytest.mark.parametrize("b, mx", [(0.96, 9.75), (0.92, 8.75), (1.15, 8.25), (1.0, 7.45), (1.23, 7.45)])
def test_corner_keeps_the_moment_rate(b, mx):
    def mrate(f, dm=0.001):
        e = np.arange(4.95, 13.0, dm)
        return (f["rate"] * -np.diff(G.surv(f, e)) * G.moment(e[:-1] + dm / 2)).sum()

    c = float(G.kagan_corner(mx, b))
    cut = dict(shape="trunc", b=b, rate=25.0, m_lo=4.95, mmax=mx, corner=None)
    tap = dict(shape="taper", b=b, rate=25.0, m_lo=4.95, mmax=None, corner=c)
    assert abs(mrate(tap) / mrate(cut) - 1) < 0.01


def test_cluster_bootstrap_and_band():
    m, t, w, cl = clustered(0)
    a = G.fit(m, t, w, TABLE, 2026.0, nboot=200, rng=np.random.default_rng(3))
    b = G.fit(m, t, w, TABLE, 2026.0, nboot=200, rng=np.random.default_rng(3), cl=cl)
    assert np.allclose(a["bb"], b["bb"]) and np.allclose(a["rr"], b["rr"])
    m, t, w, cl = clustered(1, kids=3)
    a = G.fit(m, t, w, TABLE, 2026.0, nboot=400, rng=np.random.default_rng(3))
    b = G.fit(m, t, w, TABLE, 2026.0, nboot=400, rng=np.random.default_rng(3), cl=cl)
    assert 1.7 < np.std(b["rr"]) / np.std(a["rr"]) < 2.3
    assert abs(G.dispersion(b, 5.0) - 4.0) < 1e-9 and G.dispersion(a, 5.0) == 1.0
    assert G.band(10.0, 3.0)[1] > G.band(10.0, 1.0)[1]
    e, o, ok = G.check(a, 6.0)
    assert ok and not G.check(dict(a, rate=3 * a["rate"]), 6.0)[2]


def test_table_of_a_unit():
    steps = {"margin": [(4.4, 2011), (4.7, 1999), (5.0, 1981), (5.1, 1964)]}
    assert T.cut(steps["margin"], 5.0) == [(5.0, 1981), (5.1, 1964)]
    assert T.cut(steps["margin"], 4.8) == [(4.8, 1999), (5.0, 1981), (5.1, 1964)]
    hist = [tuple(q) for q in G.CFG["completeness"]["historical"]]
    assert R.table_of(dict(series="margin"), steps) == [(5.0, 1981), (5.1, 1964)] + hist
    assert R.table_of(dict(series="margin", since=1976), steps) == [(5.0, 1981), (5.1, 1976)]


def test_steps_from_mc_series():
    x = pd.DataFrame(dict(start=[1964.2, 1970, 1980, 1990], end=[1972, 1981.5, 1992, 2003], mc=[5.2, 5.0, 4.6, 4.4], lo=[5.1, 4.9, 4.5, 4.4],
                          mean=[5.13, 5.03, 4.58, np.nan]))
    # the rule until stats-23: the window's estimate and its 16th percentile both above the magnitude
    assert T.steps(x, 2026.0, "percentile") == [(3.5, 2003), (4.4, 1992), (4.5, 1982), (4.9, 1972), (5.1, 1964)]
    # the bootstrap mean as the window's Mc (DECISIONS item 33): 5.03 leaves the 5.0 bin incomplete to the end of its
    # window, 4.58 the 4.5 bin; a window without a mean does not count
    assert T.G.CFG["completeness"]["step_rule"] == "mean" and T.G.CFG["completeness"]["series"]["nboot"] == 200
    assert T.steps(x, 2026.0) == [(3.5, 1992), (4.6, 1982), (5.1, 1972), (5.2, 1964)]


def test_mc_of_a_thinned_sample():
    m, _ = sample(1, 60000, 3.5)
    rng = np.random.default_rng(2)
    m = m[rng.uniform(size=m.size) < np.where(m >= 4.95, 1, 10 ** (-(5.0 - m) / 0.5))]
    # complete from 5.0: b-stability finds it; the cutoff of the smallest KS distance lies at it or a little above
    b, k = T.mc_both(m)
    assert b == 5.0 and 5.0 <= k <= 5.3 and T.mc(m) == k


def test_mc_where_one_estimate_fails(monkeypatch):
    m = np.full(20, 5.0)
    for a, k, v in ((5.0, np.nan, 5.0), (np.nan, 5.2, np.nan), (5.0, 5.2, 5.2)):
        monkeypatch.setattr(T, "mc_bstab", lambda *q: a)
        monkeypatch.setattr(T, "mc_ks", lambda *q, **kw: k)
        assert np.isclose(T.mc(m), v, equal_nan=True)
        if not np.isnan(v):
            r = T.mc_one((m, 1, 3))
            assert r[3:5] == (int(np.isnan(k)), 3 * int(np.isnan(k))) and np.isclose(r[5], v)


def test_bstab_averages_five_cutoffs(monkeypatch):
    # woessner_wiemer_2005 p. 689: b_ave over Mco to Mco + 0.4; a sixth cutoff would move b_ave by 0.1 here
    m = np.full(1000, 6.9)
    monkeypatch.setattr(T, "shibolt", lambda *q: 0.05)
    for b, mc in (([0.9] * 5 + [1.5] * 40, 3.5), ([0.9] * 4 + [1.5] * 40, 3.9)):
        monkeypatch.setattr(T.G, "tinti", lambda m, w, c, b=b: (b[int(round((c - 3.5) / 0.1))], 1000.0))
        assert T.mc_bstab(m, np.ones(m.size)) == mc


def plain_scan(h, nmin):
    # the cutoff of the smallest KS distance, one cutoff and one bin at a time
    best, D = -1, np.inf
    for i in range(36):
        t = h[i:]
        n = t.sum()
        mb = sum(j * v for j, v in enumerate(t)) / n if n else 0
        if n < nmin or mb <= 0:
            continue
        q, s, d = 1 + 1 / mb, 0.0, 0.0
        for j, v in enumerate(t):
            s += v
            d = max(d, abs(s / n - (1 if j == t.size - 1 else 1 - q ** -(j + 1))))
        if d < D:
            best, D = i, d
    return best, D


def thinned(seed, n=3000):
    m, _ = sample(seed, n, 3.5)
    rng = np.random.default_rng(seed + 50)
    return m[rng.uniform(size=m.size) < np.where(m >= 4.45, 1, 10 ** (-(4.5 - m) / 0.4))]


def test_ks_scan_against_a_plain_loop():
    H = np.array([np.bincount(G.kbin(thinned(s)), minlength=80) for s in range(6)])
    i, D = T.ks_scan(H, 50)
    for h, a, b in zip(H, i, D):
        assert (a, round(b, 12)) == tuple(np.round(plain_scan(h.astype(float), 50), 12))
    assert T.ks_scan(np.r_[np.zeros(30), 40.0, np.zeros(49)], 50)[0][0] == -1


def test_ks_of_clauset_finds_the_cutoff_or_rules_the_fit_out():
    K = T.S["ks"]
    r = [T.mc_ks(thinned(s, 6000), np.random.default_rng(5), **K) for s in range(8)]
    # complete from 4.5: never below it, at most 0.2 above, the fit plausible
    assert np.nanmin(r) >= 4.5 and np.nanmax(r) <= 4.7 and not np.isnan(r).any()
    # two spikes: no cutoff leaves an exponential, so the best one is ruled out (p <= 0.1)
    assert np.isnan(T.mc_ks(np.r_[np.full(500, 4.0), np.full(500, 6.0)], np.random.default_rng(5), **K))
    assert np.isnan(T.mc_ks(np.full(20, 5.0), np.random.default_rng(5), **K))


def test_published_checks_find_a_known_start():
    r = []
    for s in range(40):
        rng = np.random.default_rng(s)
        t = np.sort(rng.uniform(1600, 2026, 90))
        t = t[(t >= 1900) | (rng.uniform(size=t.size) < 0.2)]
        r.append((T.hg2012(t), T.albarello2001(t, 2026.0)))
    h, a = np.median(np.array(r), 0)
    assert abs(h - 1900) < 25 and abs(a - 1900) < 25


def test_gardner_knopoff_keeps_the_largest_inside_a_family():
    t, m = np.array([2000.0, 2000.01, 2000.02]), np.array([5.0, 6.5, 5.5])
    lon, lat = np.full(3, -70.0), np.array([-30.0, -30.05, -30.1])
    main, cl = D.gardner_knopoff(t, lon, lat, m, np.zeros(3, int))
    assert list(main) == [False, True, False] and list(cl) == [1, 1, 1]
    assert list(D.gardner_knopoff(t, lon, lat, m, np.array([0, 0, 1]))[0]) == [False, True, True]


def test_nearest_neighbour():
    rng = np.random.default_rng(0)
    t = np.r_[np.sort(rng.uniform(1964, 2020, 100)), 2021.0, 2021.001, 2021.002]
    lon, lat = np.r_[rng.uniform(-76, -64, 100), -70.0, -70.01, -70.02], np.r_[rng.uniform(-45, -18, 100), -30.0, -30.01, -30.02]
    m = np.r_[np.full(100, 5.0), 5.0, 6.0, 5.0]
    eta, par = D.nearest_neighbour(t, lon, lat, m, 1.0, 1.6)
    main, cl = D.nn_clusters(eta, par, -3.0, m)
    assert not main[100] and main[101] and not main[102] and list(cl[100:]) == [101, 101, 101]
    # an event at the same time is no parent
    eta, par = D.nearest_neighbour(np.array([2000.0, 2000.0, 2000.5]), np.full(3, -70.0), np.full(3, -30.0), np.array([6.0, 5.0, 5.0]), 1.0, 1.6)
    assert np.isinf(eta[1]) and par[1] == -1 and par[2] == 0


def test_windows_of_van_stiphout():
    d0, t0 = D.gk_window(np.array([7.0]))
    du, tu = D.gk_window(np.array([7.0]), "uhrhammer")
    dg, tg = D.gk_window(np.array([7.0]), "gruenthal")
    assert abs(d0[0] - 70) < 3 and abs(t0[0] - 915) < 40
    assert abs(du[0] - 100) < 2 and abs(tu[0] - 322) < 3 and abs(dg[0] - 86) < 2 and abs(tg[0] - 929) < 5


def test_table_of_crustal_step():
    T ={"margin": [(5.0, 1966), (5.5, 1964), (7.0, 1905)]}
    s = dict(since=1976, steps=[(7.5, 1905)], series="margin")
    tb = R.table_of(s, T)
    assert tb[0] == (5.0, 1976) and tb[-1] == (7.5, 1905)
    assert all(a[1] > b[1] for a, b in zip(tb, tb[1:]))
    assert R.table_of(dict(since=1976, series="margin"), T) == [(5.0, 1976)]


def test_segment_by_footprint_and_nearest():
    import shapely
    lim = [-40.0, -35.0, -30.0]
    area = {"seg1": shapely.box(-75, -40, -72, -35), "seg2": shapely.box(-74, -35, -72, -30)}
    lon = np.array([-73.0, -73.0, -74.5, -71.0, -73.0, -73.0])
    lat = np.array([-37.0, -32.0, -32.0, -36.0, -29.0, -41.0])
    # inside seg1, inside seg2, west of seg2 (nearest seg2), east of seg1 (nearest seg1), north and south of the margin
    assert list(R.segment(lon, lat, lim, area)) == [1, 2, 2, 1, 0, 0]


def test_master_unit_of_segment_and_split(monkeypatch):
    monkeypatch.setitem(R.S["interface"], "master", dict(limits=[-37.0, -29.9, -25.5, -23.3, -19.1], fill="AllenHayesInterfaceBilinear"))
    lim = [-45.55, -37.0, -32.0, -29.9, -26.0, -23.3, -19.1, -15.5]
    seg = np.array([1, 2, 3, 4, 5, 5, 5, 5, 6, 7, 0])
    lat = np.array([-40.0, -36.9, -30.0, -26.2, -25.5, -25.4, -26.3, -23.0, -20.0, -16.0, -10.0])
    # seg2 and seg3 one unit; seg5 split at 25.5 S by the epicentre, the limit to the south, beyond its ends to the near side
    assert list(R.master(seg, lat, lim)) == [1, 2, 2, 3, 3, 4, 3, 4, 5, 6, 0]
