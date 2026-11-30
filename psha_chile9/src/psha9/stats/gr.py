"""T4: Gutenberg-Richter estimators on a completeness table (D-STA-08 to 11), ported from psha_chile8 fits/gr.py.

Every estimator takes event weights (the class weight) and, where `sig` is given, counts each event
exp(-beta^2 sigma^2 / 2) with the beta of its own fit (D-MAG-09). Magnitudes are 0.1 bin centres; a completeness
table is a list of (magnitude from, complete since). A fit is a dict: the shape of the line ("gr" open, "trunc" cut
at mmax, "taper" with a corner magnitude), b, the yearly rate at and above the edge m_lo, and what the large-event
check needs (T, cnt).
"""
import os
from pathlib import Path

import numpy as np
import yaml
from scipy import optimize, stats
from scipy.special import gamma

ROOT = Path(__file__).resolve().parents[3]
CFG = yaml.safe_load((ROOT / "config" / "stats.yaml").read_text())
# an alternative run: PSHA9_STATS_ALT names a file in config/ whose keys replace those of stats.yaml (dictionaries one
# level deep), as PSHA9_CATALOG_ALT for the catalogue
if os.environ.get("PSHA9_STATS_ALT"):
    for k, v in yaml.safe_load((ROOT / "config" / os.environ["PSHA9_STATS_ALT"]).read_text()).items():
        CFG[k] = {**CFG[k], **v} if isinstance(v, dict) and isinstance(CFG.get(k), dict) else v
DM, M0, MTOP = (CFG["grid"][k] for k in ("dm", "m0", "mtop"))
LN10 = np.log(10)


def kbin(m):
    return np.rint((np.asarray(m, float) - M0) / DM).astype(int)


def centres():
    return M0 + DM * np.arange(kbin(MTOP) + 1)


def table_years(table, te, floor=None, top=None):
    """Year of completeness per 0.1 bin (inf where the bin is not used) and the observation time per bin.

    floor cuts the table from below; top leaves out the bins at and above that magnitude."""
    m = centres()
    yr = np.full(m.size, np.inf)
    for mf, y in sorted(table):
        yr[m >= max(mf, floor or mf) - 1e-6] = y
    if top is not None:
        yr[m >= top - 1e-6] = np.inf
    return yr, np.where(np.isfinite(yr), te - yr, 0.0)


def magw(sig, b):
    """Count of an event with magnitude error sigma: exp(-beta^2 sigma^2 / 2) (CEUS-SSC 2012, eq. 3.3.1-1)."""
    return np.exp(-(b * LN10) ** 2 * np.asarray(sig, float) ** 2 / 2)


def weichert(n, T, bfix=None):
    """Weichert (1980) for binned counts with unequal observation times.

    Parameters
    ----------
    n : array (..., nbin)
        Weighted counts per 0.1 bin; leading axes are replicates.
    T : array (nbin,)
        Observation time per bin, 0 where the bin is not used.
    bfix : float or array, optional
        b held fixed; the rate is refitted.

    Returns
    -------
    b, rate : arrays
        b and the yearly rate of the used bins together (a line cut at the last used bin).
    m_lo : float
        Lower edge of the first used bin.
    """
    n = np.atleast_2d(np.asarray(n, float))
    use = T > 0
    m, T, n = centres()[use], T[use], n[:, use]
    N = n.sum(1)
    mbar = (n * m).sum(1) / np.where(N > 0, N, 1)
    if bfix is None:
        be = np.full(n.shape[0], 2.0)
        for _ in range(60):
            e = T * np.exp(-np.outer(be, m - m[0]))
            s0, s1, s2 = e.sum(1), (e * m).sum(1), (e * m * m).sum(1)
            dg = -(s2 / s0 - (s1 / s0) ** 2)
            step = np.clip((s1 / s0 - mbar) / np.where(dg != 0, dg, -1e-9), -1, 1)
            be = np.clip(be - step, 0.05, 12)
            if np.all(np.abs(step) < 1e-9):
                break
    else:
        be = np.broadcast_to(np.asarray(bfix, float) * LN10, n.shape[:1]).copy()
    e = np.exp(-np.outer(be, m - m[0]))
    return np.where(N > 1, be / LN10, np.nan), N * e.sum(1) / (T * e).sum(1), m[0] - DM / 2


def moment(m):
    return 10 ** (1.5 * np.asarray(m, float) + 9.05)


def kagan_corner(mx, b):
    """Corner magnitude of the tapered line with the moment rate of a line cut at the magnitude edge mx and the same b
    and rate above the threshold (Kagan 2002b, eq. 12): M0c = M0x (beta / Gamma(2 - beta))^(1 / (1 - beta)),
    beta = 2b / 3."""
    be = 2 * np.asarray(b, float) / 3
    return mx + np.log10(be / gamma(2 - be)) / (1 - be) / 1.5


def surv(f, x):
    """Share of the events of a fit at and above the magnitude x (an edge), 1 at m_lo."""
    x = np.asarray(x, float)
    b, lo = np.asarray(f["b"], float), f["m_lo"]
    s = 10 ** (-b * (x - lo))
    if f["shape"] == "trunc":
        c = 10 ** (-b * (f["mmax"] - lo))
        s = np.clip((s - c) / (1 - c), 0, None)
    if f["shape"] == "taper":
        s = s * np.exp((moment(lo) - moment(x)) / moment(np.asarray(f["corner"], float)))
    return s


def n_ge(f, M):
    """Yearly rate at and above the bin centre M."""
    return f["rate"] * surv(f, np.asarray(M, float) - DM / 2)


def rates(f):
    """Yearly rate per 0.1 bin of the grid (for the likelihood and the checks; the source lists are made by the
    source stages, D-STA-11)."""
    c = centres()
    return f["rate"] * (surv(f, c - DM / 2) - surv(f, c + DM / 2))


def loglik(f, n, T):
    """Poisson log-likelihood of binned counts under a fit, without the terms that do not depend on the fit."""
    lam = rates(f) * T
    u = T > 0
    if np.any((lam[u] <= 0) & (n[u] > 0)):
        return -np.inf
    ok = u & (lam > 0)
    return float((n[ok] * np.log(lam[ok])).sum() - lam[u].sum())


def ml_shape(n, T, m_lo, shape, corner=None, mmax=None, bfix=None):
    """Maximum-likelihood b of a tapered or truncated line on binned counts, the rate profiled out (b held at bfix
    where given)."""
    c = centres()
    u = T > 0
    N = n[u].sum()

    def nll(b):
        f = dict(shape=shape, b=b, m_lo=m_lo, corner=corner, mmax=mmax)
        p = (surv(f, c - DM / 2) - surv(f, c + DM / 2))[u]
        if np.any((p <= 0) & (n[u] > 0)):
            return 1e12
        k = p > 0
        return -(n[u][k] * np.log(p[k] * T[u][k])).sum() + N * np.log((p * T[u]).sum())

    b = bfix if bfix is not None else optimize.minimize_scalar(nll, bounds=(0.2, 3.0), method="bounded", options=dict(xatol=1e-6)).x
    f = dict(shape=shape, b=b, m_lo=m_lo, corner=corner, mmax=mmax)
    p = surv(f, c - DM / 2) - surv(f, c + DM / 2)
    return b, N / (p * T).sum(), -nll(b)


def fit(m, t, w, table, te, sig=None, shape="gr", top=None, corner=None, bfix=None, floor=None, nboot=0, rng=None,
        bboot=None, cl=None):
    """Fit of one unit on a completeness table, with a bootstrap of the events or of their clusters.

    Parameters
    ----------
    m, t, w : arrays
        Magnitude (0.1 grid), decimal year and class weight of the events.
    table : list of (magnitude, year)
    te : float
        End of the catalogue.
    sig : array, optional
        Magnitude error; each event then counts exp(-beta^2 sigma^2 / 2), beta from this fit.
    shape : "gr", "trunc" or "taper"
        gr: Weichert (1980), an open line. trunc: the same likelihood, the line ends at top - DM / 2 (needs top).
        taper: tapered Gutenberg-Richter (Kagan 2002a) with the corner magnitude given.
    top : float, optional
        Bins at and above this magnitude are left out of the likelihood (the Mmax of the unit plus one bin). For gr
        and taper the rate is still that of the whole line.
    bfix : float, optional
        b held fixed, the rate refitted.
    nboot : int
        Poisson bootstrap, the weights carried.
    cl : array of int, optional
        Cluster of every event (mainshock with its fore- and aftershocks). The bootstrap then draws whole clusters;
        without it every event is drawn alone.
    bboot : array (nboot,), optional
        With bfix: the b of each replicate (the replicates of the unit the b is taken from).

    Returns
    -------
    dict : shape, b, rate (yearly, at and above m_lo), m_lo, mmax, corner, n (weighted events), nev, T, cnt, lnL, w
        (the count of every event used in the fit, 0 outside the table), k, cl and, with nboot, bb, rr.
    """
    m, t, w = np.asarray(m, float), np.asarray(t, float), np.asarray(w, float)
    yr, T = table_years(table, te, floor, top)
    k = kbin(m)
    ok = (k >= 0) & (k < yr.size) & (w > 0) & (t < te)
    ok[ok] = t[ok] >= yr[k[ok]]
    mmax = top - DM / 2 if top is not None else None

    def one(n, bfix=bfix):
        if shape == "taper":
            m_lo = centres()[T > 0][0] - DM / 2
            b, r, _ = ml_shape(n, T, m_lo, shape, corner, bfix=bfix)
            return b, r, m_lo
        b, r, m_lo = weichert(n, T, bfix)
        if shape == "gr" and top is not None:
            r = r / (1 - 10 ** (-b * (mmax - m_lo)))
        return b[0], r[0], m_lo

    cnt = lambda ww: np.bincount(k[ok], ww[ok], minlength=yr.size)
    ww = w
    b, r, m_lo = one(cnt(ww))
    if sig is not None:
        for _ in range(6):
            ww = w * magw(sig, b)
            b, r, m_lo = one(cnt(ww))
    n = cnt(ww)
    f = dict(shape=shape, b=b, rate=r, m_lo=m_lo, mmax=mmax, corner=corner, n=n.sum(), nev=int(ok.sum()), T=T, cnt=n,
             w=np.where(ok, ww, 0.0), k=k, cl=cl)
    f["lnL"] = loglik(f, n, T)
    if nboot and ok.sum() > 2:
        rng = rng or np.random.default_rng(1)
        if cl is None:
            mult = rng.poisson(1.0, (nboot, int(ok.sum())))
        else:
            u, inv = np.unique(np.asarray(cl)[ok], return_inverse=True)
            mult = rng.poisson(1.0, (nboot, u.size))[:, inv]
        nb = np.zeros((nboot, yr.size))
        for j in range(nboot):
            nb[j] = np.bincount(k[ok], ww[ok] * mult[j], minlength=yr.size)
        if shape == "taper":
            q = [one(x) if bboot is None else one(x, bboot[j]) for j, x in enumerate(nb)]
            f.update(bb=np.array([v[0] for v in q]), rr=np.array([v[1] for v in q]))
        else:
            bb, rr, _ = weichert(nb, T, bfix if bboot is None else bboot)
            f.update(bb=bb, rr=rr / (1 - 10 ** (-bb * (mmax - m_lo))) if shape == "gr" and top is not None else rr)
    return f


def boot(f):
    """The bootstrap replicates of a fit as a fit (arrays in b and rate)."""
    return dict(f, b=f["bb"], rate=f["rr"])


def a_value(f):
    """a of the fit: N(>= M) = 10^(a - b M) for an open line, 10^(a - b M) - 10^(a - b mmax) for a line cut at mmax,
    and 10^(a - b M) times the taper (1 at m_lo) for a tapered line; M an edge."""
    r = f["rate"] / (1 - 10 ** (-f["b"] * (f["mmax"] - f["m_lo"]))) if f["shape"] == "trunc" else f["rate"]
    return np.log10(r) + f["b"] * f["m_lo"]


def dispersion(f, M):
    """Variance over mean of the count at and above M when clusters, not events, are independent: sum c^2 / sum c
    over the weighted counts c of each cluster (compound Poisson); 1 without clusters, never below 1."""
    if f.get("cl") is None:
        return 1.0
    s = (f["w"] > 0) & (np.clip(f["k"], 0, None) >= kbin(M))
    c = np.bincount(np.unique(np.asarray(f["cl"])[s], return_inverse=True)[1], f["w"][s]) if s.any() else np.zeros(0)
    return max(1.0, float((c ** 2).sum() / c.sum())) if c.sum() > 0 else 1.0


def band(e, phi=1.0, q=(0.05, 0.95)):
    """5-95 % band of a count with mean e and variance phi e: Poisson for phi 1, negative binomial above."""
    if phi <= 1 + 1e-9 or e <= 0:
        return stats.poisson.ppf(q, e)
    return stats.nbinom.ppf(q, e / (phi - 1), 1 / phi)


def check(f, M, q=(0.05, 0.95)):
    """Large-event check: events the fit expects inside the table at and above M, the weighted count observed there,
    and whether the count lies in the band of the expected number (negative binomial with the dispersion of the
    clusters, Poisson without clusters)."""
    s = centres() >= M - 1e-6
    e, o = (rates(f) * f["T"])[s].sum(), f["cnt"][s].sum()
    lo, hi = band(e, dispersion(f, M), q)
    return e, o, bool(lo - 0.5 <= o <= hi + 0.5)


# checks of b that need no fit of ours
def tinti(m, w, mc):
    """Maximum-likelihood b for 0.1-binned magnitudes at and above the bin centre mc (Tinti and Mulargia 1987)."""
    ok = m >= mc - 1e-6
    sw = w[ok].sum()
    if sw <= 1:
        return np.nan, sw
    mean = (m[ok] * w[ok]).sum() / sw
    if mean - mc <= 0:
        return np.nan, sw
    return np.log(1 + DM / (mean - mc)) / DM / LN10, sw


def kijko_smit(m, t, w, table, te):
    """Kijko and Smit (2012): b from the Aki-Utsu values of the periods of a table, weighted by their events. A check
    of the table: it agrees with Weichert on a table that fits the catalogue."""
    tb = sorted(table)
    num, den = 0.0, 0.0
    for (mc, y0), y1 in zip(tb, [te] + [y for _, y in tb[:-1]]):
        s = (t >= y0) & (t < y1) & (m >= mc - 1e-6)
        bi, ni = tinti(m[s], w[s], mc)
        if ni > 1 and np.isfinite(bi):
            num, den = num + ni, den + ni / bi
    return num / den if den else np.nan


def bpositive(m, w, dmc=0.2):
    """b-positive (van der Elst 2021): b from the positive magnitude differences of consecutive events (m in time
    order); a pair counts with the product of the two weights."""
    d = np.rint(np.diff(m) / DM) * DM
    return tinti(d, w[1:] * w[:-1], dmc)
