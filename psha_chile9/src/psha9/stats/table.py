"""T2: the completeness table, read on all events (D-STA-01 to 03), ported from psha_chile8 fits/table.py and
mc_maps.py.

Instrumental steps (from hist_from) are measured: Mc(t) in moving windows of nwin events, each the larger of two
estimates, b-value stability (Woessner and Wiemer 2005, p. 689) and the lower bound of Clauset et al. (2009, sections
3.3 and 4.1; DECISIONS 13 Dec, item 19), with a bootstrap of the window. The Mc of a window is the mean of its
bootstrap samples (Woessner and Wiemer 2005, p. 690), and a magnitude is complete from the end of the last window whose
Mc is above it (DECISIONS item 33); the step rule is ours. Until stats-23: the window's own estimate and the 16th
percentile of 30 samples both above. Historical steps: the automatic rule (the earliest year from which the counts of a 0.5 band in 5-year
blocks stay consistent with the instrumental Gutenberg-Richter line, BIC) and two published checks, Hakimhashemi and
Grünthal (2012) and Albarello et al. (2001), run on the same events.
"""
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import gammaln

from . import gr as G
from .decluster import km

S = G.CFG["completeness"]
HIST_FROM = S["hist_from"]
BANDS = np.array(S["auto"]["bands"])


def shibolt(m, w, mc, b):
    ok = m >= mc - 1e-6
    sw = w[ok].sum()
    mean = (m[ok] * w[ok]).sum() / sw
    return 2.3 * b * b * np.sqrt((w[ok] * (m[ok] - mean) ** 2).sum() / max(sw * (sw - 1), 1))


def mc_bstab(m, w, span=S["bstab"]["span"], nmin=S["bstab"]["nmin"]):
    """Mc by b-value stability (Woessner and Wiemer 2005, p. 689; after Cao and Gao 2002): the first cutoff Mco where b
    differs from b_ave by no more than its Shi and Bolt (1982) error (eq. 4). b_ave is the mean b of the cutoffs in
    half a magnitude from Mco: five cutoffs at 0.1 bins, Mco to Mco + 0.4."""
    cuts = np.arange(G.M0, 7.01, G.DM)
    b = np.array([G.tinti(m, w, c)[0] for c in cuts])
    nn = np.array([w[m >= c - 1e-6].sum() for c in cuts])
    ns = int(round(span / G.DM))
    for i, c in enumerate(cuts[:cuts.size - ns + 1]):
        if nn[i] < nmin or np.isnan(b[i]):
            break
        if abs(np.nanmean(b[i:i + ns]) - b[i]) <= shibolt(m, w, c, b[i]):
            return round(float(c), 1)
    return np.nan


def ks_scan(h, nmin):
    """Per row of counts h in 0.1 bins from M0: the cutoff bin that minimises the Kolmogorov-Smirnov distance between
    the events at and above it and the binned exponential fitted to them (Clauset et al. 2009, eq. 3.9), and that
    distance. Cutoffs to Mw 7.0 that keep nmin events; -1 and inf where there is none. The last bin holds the tail."""
    h = np.atleast_2d(h).astype(float)
    nb = h.shape[1]
    best, D = np.full(h.shape[0], -1), np.full(h.shape[0], np.inf)
    for i in range(min(nb - 1, G.kbin(7.0) + 1)):
        t = h[:, i:]
        n = t.sum(1)
        if not (n >= nmin).any():
            break
        mb = (t * np.arange(nb - i)).sum(1) / np.where(n > 0, n, 1)
        ok = (n >= nmin) & (mb > 0)
        q = 1 + 1 / np.where(ok, mb, 1.0)
        P = 1 - q[:, None] ** -(np.arange(nb - i) + 1.0)
        P[:, -1] = 1
        d = np.where(ok, np.abs(np.cumsum(t, 1) / np.where(n > 0, n, 1)[:, None] - P).max(1), np.inf)
        k = d < D
        best[k], D[k] = i, d[k]
    return best, D


def mc_ks(m, rng, p, nsim, nmin):
    """Mc of a sample of binned magnitudes as the lower bound of Clauset et al. (2009): the cutoff that minimises the
    KS distance to the fitted exponential (section 3.3), kept only if the exponential is plausible above it
    (section 4.1): p is the share of nsim synthetic samples, each fitted again with its own cutoff, whose distance is
    larger than the sample's, and the fit is ruled out at p or below. A synthetic sample draws each event from the
    fitted exponential with probability n_tail / n and from the events below the cutoff otherwise. The exponential is
    the binned one with the maximum-likelihood b of the bins (Tinti and Mulargia 1987); nan where ruled out."""
    k = G.kbin(m)
    k = k[k >= 0]
    if k.size < nmin:
        return np.nan
    h = np.bincount(k, minlength=k.max() + 40).astype(float)
    i, D = ks_scan(h, nmin)
    i, D = int(i[0]), float(D[0])
    if i < 0:
        return np.nan
    t = h[i:]
    q = 1 + t.sum() / (t * np.arange(t.size)).sum()
    pm = q ** -np.arange(t.size) * (1 - 1 / q)
    pm[-1] = q ** -(t.size - 1.0)
    pv = np.r_[h[:i], t.sum() * pm] / h.sum()
    Ds = ks_scan(rng.multinomial(int(h.sum()), pv / pv.sum(), size=nsim), nmin)[1]
    return round(float(G.M0 + G.DM * i), 1) if (Ds > D).mean() > p else np.nan


def mc_both(m):
    """The two estimates of a sample: b-stability and KS (nan where one gives no Mc)."""
    w = np.ones(m.size)
    return mc_bstab(m, w), mc_ks(m, np.random.default_rng(5), **S["ks"])


def mc(m):
    """Mc of a sample: the larger of b-stability and KS; b-stability alone where KS gives none (the exponential ruled
    out at its best cutoff), none where b-stability finds none."""
    return max(mc_both(m))


def mc_one(a):
    mm, seed, nb = a
    rng = np.random.default_rng(seed)
    bs = [mc_both(mm[rng.integers(0, mm.size, mm.size)]) for _ in range(nb)]
    alone = lambda q: bool(np.isnan(q[1]) and not np.isnan(q[0]))
    v = [max(q) for q in bs]
    q = mc_both(mm)
    return max(q), np.nanpercentile(v, 16), np.nanpercentile(v, 84), int(alone(q)), sum(alone(k) for k in bs), np.nanmean(v)


def mc_series(m, t, n=S["series"]["nwin"], step=S["series"]["step"], nb=S["series"]["nboot"]):
    """Mc(t) of moving windows of n events in time order from hist_from, with the mean and the 16th and 84th percentiles
    of a bootstrap of each window; window start, end and median time; `ks_none` 1 where KS found no cut and the window
    took b-stability alone, `ks_none_boot` the number of its bootstrap samples that did."""
    s = t >= HIST_FROM
    m, t = m[s], t[s]
    o = np.argsort(t, kind="stable")
    m, t = m[o], t[o]
    js = list(range(0, m.size - n + 1, step))
    with Pool(G.CFG["procs"]) as p:
        r = p.map(mc_one, [(m[j:j + n], 1000 + j, nb) for j in js], chunksize=2)
    return pd.DataFrame([dict(start=t[j], end=t[j + n - 1], t=float(np.median(t[j:j + n])), n=n, mc=v, lo=lo, hi=hi, ks_none=a, ks_none_boot=b, mean=mn)
                         for j, (v, lo, hi, a, b, mn) in zip(js, r)])


def steps(x, te, rule=S["step_rule"]):
    """Steps of one series from its Mc(t): a magnitude on the 0.1 grid is complete from the end of the last window whose
    Mc is above it, from the first window if none is; a window without an Mc does not count. A step only where the
    year gets earlier.

    rule `mean`: the Mc of a window is the mean of its bootstrap samples, compared as it is (a mean of 5.03 leaves the
    5.0 bin incomplete). `percentile`, the rule until stats-23: the window's own estimate and the 16th percentile of
    its bootstrap both above the magnitude.
    """
    v = x["mean"] if rule == "mean" else np.minimum(x.lo, x.mc)
    tb = []
    for mf in np.round(np.arange(G.M0, v.max() + 1.1 * G.DM, G.DM), 1):
        bad = x[v > mf + 1e-6]
        y = int(np.ceil(np.floor(x.start.min()) if bad.empty else bad.end.max()))
        if y < te and (not tb or y < tb[-1][1]):
            tb.append((float(mf), y))
    return tb


def cut(tb, floor):
    """The table from floor up, for the fits: floor complete from the year of the largest step at or below it."""
    y = min((yy for mf, yy in tb if mf <= floor + 1e-6), default=None)
    if y is None:
        return sorted(q for q in tb if q[0] >= floor - 1e-6)
    return sorted([(floor, y)] + [q for q in tb if q[0] > floor + 1e-6 and q[1] < y])


def text(tb):
    return ", ".join(f"{mf:.1f} from {y}" for mf, y in sorted(tb))


# the automatic historical rule
def cells(m, t, w, te):
    """Weighted counts per magnitude band and time block, and the length of each block in years."""
    a = S["auto"]
    yb = np.arange(a["y0"], te + a["dt"], a["dt"], dtype=float)
    yb[-1] = te
    j = np.searchsorted(BANDS, m + 1e-6, side="right") - 1
    k = np.searchsorted(yb, t, side="right") - 1
    ok = (j >= 0) & (k >= 0) & (k < yb.size - 1)
    n = np.zeros((BANDS.size, yb.size - 1))
    np.add.at(n, (j[ok], k[ok]), w[ok])
    return n, np.diff(yb), yb


def cuts(n, dt, lam, pen):
    """Penalised log-likelihood of every band for every first complete block (last index: never complete).

    From the cut on the rate is the line; before it a step function below the line, each step costing pen."""
    J, K = n.shape
    out = np.empty((J, K + 1))
    cn, ct = np.c_[np.zeros(J), np.cumsum(n, 1)], np.r_[0, np.cumsum(dt)]
    for j in range(J):
        e = lam[j] * dt
        pois = n[j] * np.log(np.maximum(e, 1e-300)) - e - gammaln(n[j] + 1)
        tail = np.r_[np.cumsum(pois[::-1])[::-1], 0.0]
        fact = np.r_[0, np.cumsum(gammaln(n[j] + 1) - n[j] * np.log(dt))]
        F = np.zeros(K + 1)
        for c in range(1, K + 1):
            s = np.arange(c)
            N, T = cn[j, c] - cn[j, s], ct[c] - ct[s]
            r = np.minimum(N / T, lam[j])
            seg = np.where(N > 0, N * np.log(np.maximum(r, 1e-300)), 0.0) - r * T - (fact[c] - fact[s])
            F[c] = np.max(F[s] + seg - pen)
        out[j] = F + tail
    return out


def monotone(sc):
    """Cut per band with the best total, larger magnitudes complete no later than smaller ones."""
    J, K1 = sc.shape
    g, arg = np.empty_like(sc), np.zeros((J, K1), int)
    g[0] = sc[0]
    for j in range(1, J):
        arg[j] = [c + int(np.argmax(g[j - 1][c:])) for c in range(K1)]
        g[j] = sc[j] + np.maximum.accumulate(g[j - 1][::-1])[::-1]
    c = np.empty(J, int)
    c[-1] = int(np.argmax(g[-1]))
    for j in range(J - 1, 0, -1):
        c[j - 1] = arg[j][c[j]]
    return c


def historical(m, t, w, te, inst):
    """Steps before hist_from for the 0.5 bands above the top instrumental step, with the open line of the fit on the
    instrumental steps held fixed. A band with no event at or above it gets no step; a step that reaches less than
    min_back years before hist_from is not kept."""
    f = G.fit(m, t, w, inst, te)
    N = np.array([G.n_ge(f, M) for M in BANDS])
    lam = N - np.r_[N[1:], 0.0]
    s = t < HIST_FROM
    n, dt, yb = cells(m[s], t[s], w[s], HIST_FROM)
    top = max(mf for mf, _ in inst)
    use = (BANDS >= np.ceil(top * 2 - 1e-6) / 2) & (np.array([w[m >= q - 1e-6].sum() for q in BANDS]) >= 1)
    c = monotone(cuts(n[use], dt, lam[use], np.log(n[use].size)))
    tb = []
    for mf, cj in zip(BANDS[use], c):
        if cj < yb.size - 1 and yb[cj] <= HIST_FROM - S["auto"]["min_back"] and (not tb or yb[cj] < tb[-1][1]):
            tb.append((float(mf), int(yb[cj])))
    return tb


# published checks of the historical steps
def hg2012(t, level=S["checks"]["hg"]["level"], nmin=S["checks"]["hg"]["nmin"]):
    """Completeness time of one magnitude band by Hakimhashemi and Grünthal (2012, BSSA 102, 2530-2546): the sample
    variance of the interevent times taken back from the present one event at a time (eq. 3); the first time where an
    F-test finds consecutive variances different with probability >= level (0.8 in the paper, p. 2539). The first nmin
    intervals are not tested (p. 2533). Returns the younger event of that interval, the first event if never. One
    test per event: in a dense band (several events a year) a chance trigger near the present is likely."""
    t = np.sort(np.asarray(t, float))
    if t.size < nmin + 3:
        return np.nan
    dt = np.diff(t)[::-1]
    for i in range(nmin, dt.size):
        c = stats.f.cdf(dt[:i + 1].var(ddof=1) / dt[:i].var(ddof=1), i, i - 1)
        if 1 - 2 * min(c, 1 - c) >= level:
            return t[-(i + 1)]
    return t[0]


def albarello2001(t, te, dt=S["checks"]["albarello"]["dt"], t0=S["checks"]["albarello"]["t0"]):
    """Completeness time of a magnitude class by Albarello et al. (2001, BSSA 91, 1694-1703): for each start back
    from te, the counts of the 2N subintervals of dt years, early half against late half by a sign test (eq. 2); P
    weighted by the span (eq. 5), normalised (eq. 6); the median from the present back (eq. 7). Uninformative for a
    class with few events (the span weight alone puts the median about 1/sqrt(2) of the span back)."""
    t = np.asarray(t, float)
    ti, p = [], []
    for N in range(1, int((te - t0) // (2 * dt)) + 1):
        a = te - 2 * N * dt
        n = np.histogram(t, bins=a + dt * np.arange(2 * N + 1))[0]
        e, l = n[:N], n[N:]
        k = e != l
        pc = stats.binom.sf((e[k] < l[k]).sum() - 1, k.sum(), 0.5) if k.any() else 1.0
        ti.append(a)
        p.append(2 * N * dt * pc)
    c = np.cumsum(np.array(p) / np.sum(p))
    return float(np.array(ti)[np.searchsorted(c, 0.5)])


def checks(m, t, te, bands=S["checks"]["bands"]):
    """Both published methods on all events: H&G per band [mf, mf + 0.5) (monotone, as in the paper), Albarello per
    class Mw >= mf."""
    rows, prev = [], np.inf
    for b in bands:
        h = hg2012(t[(m >= b - 1e-6) & (m < b + 0.5 - 1e-6)] if b < bands[-1] else t[m >= b - 1e-6])
        h = min(h, prev) if np.isfinite(h) else h
        prev = h if np.isfinite(h) else prev
        rows.append(dict(mw_from=b, hg2012=round(h, 1), albarello2001=round(albarello2001(t[m >= b - 1e-6], te), 1)))
    return pd.DataFrame(rows)


# Mc maps
def node_window(a):
    (t0, t1), m, t, lon, lat, nodes = a
    K = S["maps"]
    s = (t >= t0) & (t < t1)
    m, lon, lat = m[s], lon[s], lat[s]
    rows = []
    for x, y in nodes:
        k = km(x, y, lon, lat) <= K["r_km"]
        rows.append(dict(start=t0, end=t1, lon=x, lat=y, n=int(k.sum()), mc=mc(m[k]) if k.sum() >= K["nmin"] else np.nan))
    return rows


def mc_nodes(m, t, lon, lat, box):
    """Mc per window on nodes every step degrees, from the events within r_km (as Wiemer and Wyss 2000)."""
    K = S["maps"]
    gx, gy = np.meshgrid(np.arange(box["lon"][0] + 0.5, box["lon"][1], K["step"]), np.arange(box["lat"][0] + 0.5, box["lat"][1], K["step"]))
    nodes = [(x, y) for x, y in zip(gx.ravel(), gy.ravel()) if (km(x, y, lon, lat) <= K["r_km"]).sum() >= K["nmin"]]
    with Pool(len(K["windows"])) as p:
        res = p.map(node_window, [(tuple(w), m, t, lon, lat, nodes) for w in K["windows"]])
    return pd.DataFrame([r for rr in res for r in rr])
