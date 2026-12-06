"""STATS_07 trial, not used: the band of the tapered fits of `stats-06` by five methods (D-STA-08, Q-85).

(a) whole nearest-neighbour clusters resampled (as `stats-06`); (b) single events resampled; (c1) Poisson covariance of
the fit (expected Fisher information in log10 rate and b, corner fixed); (c2) (c1) with the count variance at fixed b
times the cluster dispersion above Mw 5; (d1) (c1) of the nearest-neighbour declustered fit, put around the full fit.

Usage: python trials/stats07_uncertainty/methods.py [nboot]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from psha9.stats import extend as X
from psha9.stats import gr as G
from psha9.stats import run as R

OUT = Path(__file__).parent
BASE = G.ROOT / "runs" / "stats" / "stats-06"
UNITS = ["interface"] + [f"seg{i}" for i in range(1, 8)] + ["intraslab_shallow", "intraslab_intermediate", "jujuy_nest",
                                                            "forearc", "arc", "backarc", "patagonia"]
METHODS = ["a", "b", "c1", "c2", "d1"]
Z = stats.norm.ppf(0.95)


def info(f, wsq=True):
    """Information of the binned Poisson likelihood of a fit in (log10 rate, b), corner fixed: H (expected) and J, the
    variance of the score with each bin's count variance the sum of its squared event weights (wsq; the bootstrap
    treats weights so) or its weighted count (the textbook fit)."""
    c, h = G.centres(), 1e-5
    q = lambda b: G.surv(dict(f, b=b), c - G.DM / 2) - G.surv(dict(f, b=b), c + G.DM / 2)
    lam = G.rates(f) * f["T"]
    k = (f["T"] > 0) & (lam > 0)
    s = (np.log(q(f["b"] + h)[k]) - np.log(q(f["b"] - h)[k])) / (2 * h)
    e = f["w"] > 0
    v = np.bincount(f["k"][e], f["w"][e] ** 2, minlength=lam.size)[k] if wsq else lam[k]
    a = np.c_[np.full(s.size, G.LN10), s]
    return (a.T * lam[k]) @ a, (a.T * v) @ a


def cov(f, vb=None, wsq=True):
    """Covariance of (log10 rate, b), H^-1 J H^-1; vb the variance of a b taken from the family (the rate then
    refitted at that b)."""
    H, J = info(f, wsq)
    if vb is None:
        Hi = np.linalg.inv(H)
        return Hi @ J @ Hi
    g = -H[0, 1] / H[0, 0]
    return np.array([[J[0, 0] / H[0, 0] ** 2 + g * g * vb, g * vb], [g * vb, vb]])


def phi(f, M=5.0):
    """Cluster dispersion against single events above M: sum of squared cluster counts over sum of squared event
    weights (1 when every cluster holds one event)."""
    s = (f["w"] > 0) & (f["k"] >= G.kbin(M))
    c = np.bincount(np.unique(np.asarray(f["cl"])[s], return_inverse=True)[1], f["w"][s])
    return float((c ** 2).sum() / (f["w"][s] ** 2).sum())


def widen(C, phi):
    """The count variance at fixed b times phi; b and its link to the rate unchanged."""
    g = C[0, 1] / C[1, 1]
    r = C[0, 0] - g * g * C[1, 1]
    return np.array([[phi * r + g * g * C[1, 1], C[0, 1]], [C[0, 1], C[1, 1]]])


def ctrl(f):
    return round(min(R.F["ab"]["m"], f["mmax"] - G.DM / 2 - R.F["ab"]["back"]), 1)


def row(u, m, f, C=None):
    """b and N(>= 5, 7, control) with their 5-95 % from the replicates (bootstrap) or a normal on C."""
    M = [5.0, 7.0, ctrl(f)]
    o = dict(unit=u, method=m, b=f["b"], mc=M[2])
    x = [np.asarray(M) - G.DM / 2 - f["m_lo"]]
    if C is None:
        q = G.boot(f)
        lr = np.log10(q["rate"])
        ok = np.isfinite(q["b"]) & np.isfinite(lr)
        C = np.cov(np.c_[lr, q["b"]][ok].T)
        o.update(b_sd=np.nanstd(q["b"]), b_lo=np.nanpercentile(q["b"], 5), b_hi=np.nanpercentile(q["b"], 95))
        for k, Mk in zip(("N5", "N7", "Nc"), M):
            o[k] = float(G.n_ge(f, Mk))
            o[f"{k}_lo"], o[f"{k}_hi"] = np.nanpercentile(G.n_ge(q, Mk), [5, 95])
    else:
        sb = np.sqrt(C[1, 1])
        o.update(b_sd=sb, b_lo=f["b"] - Z * sb, b_hi=f["b"] + Z * sb)
        for k, Mk, dx in zip(("N5", "N7", "Nc"), M, x[0]):
            g = np.array([1.0, -dx])
            sd = np.sqrt(g @ C @ g)
            o[k] = float(G.n_ge(f, Mk))
            o[f"{k}_lo"], o[f"{k}_hi"] = o[k] * 10 ** (-Z * sd), o[k] * 10 ** (Z * sd)
    g = np.array([1.0, -x[0][2]])
    o["sd_logNc"] = np.sqrt(g @ C @ g)
    o["ratio"] = o["Nc_hi"] / o["Nc_lo"]
    o["ratio_normal"] = 10 ** (2 * Z * o["sd_logNc"])
    o["r_sd_logN5"] = np.sqrt(C[0, 0] + x[0][0] ** 2 * C[1, 1] - 2 * x[0][0] * C[0, 1])
    return o


def curves(u, m, f, C=None):
    """5-95 % of N(>= M) at every bin centre from 5.0 to Mmax: from the replicates, or a normal on C."""
    M = np.round(np.arange(5.0, f["mmax"] - G.DM / 2 + 1e-6, G.DM), 1)
    ml = G.n_ge(f, M)
    if C is None:
        lo, hi = np.nanpercentile(np.array([G.n_ge(G.boot(f), x) for x in M]), [5, 95], axis=1)
    else:
        g = np.c_[np.ones(M.size), -(M - G.DM / 2 - f["m_lo"])]
        sd = np.sqrt(np.einsum("ij,jk,ik->i", g, C, g))
        lo, hi = ml * 10 ** (-Z * sd), ml * 10 ** (Z * sd)
    return pd.DataFrame(dict(unit=u, method=m, mw=M, ml=ml, lo=lo, hi=hi))


def observed(u, f):
    """Observed cumulative rate at each used bin: each bin's count over its own observation time, summed from the
    top."""
    k = f["T"] > 0
    r = np.where(k, f["cnt"] / np.where(k, f["T"], 1), 0.0)
    c = np.cumsum(r[::-1])[::-1]
    return pd.DataFrame(dict(unit=u, mw=G.centres()[k], count=f["cnt"][k], years=f["T"][k], cum_rate=c[k]))


def main(nboot=R.F["nboot"]):
    info_, cat, dat, U, d, te, T, dec = X.setup(BASE)
    tops = {u: R.top(d, u) for u in U}
    A, _ = R.fits(d, U, te, T, "taper", nboot=nboot, tops=tops)
    B, _ = R.fits(d.assign(cl=np.arange(len(d))), U, te, T, "taper", nboot=nboot, tops=tops)
    dd = X.declustered(d, X.keep(d, dec, "nn"))
    D, _ = R.fits(dd, U, te, T, "taper", nboot=0, tops=tops)
    P, _ = R.fits(d, U, te, T, "taper", nboot=0, tops=tops)
    Cf = {u: cov(P[u]) for u in U if "b_from" not in U[u]}
    Cd = {u: cov(D[u]) for u in U if "b_from" not in U[u]}
    for u in U:
        if "b_from" in U[u]:
            Cf[u] = cov(P[u], Cf[U[u]["b_from"]][1, 1])
            Cd[u] = cov(D[u], Cd[U[u]["b_from"]][1, 1])
    Ct = {u: cov(P[u], wsq=False) for u in U if "b_from" not in U[u]}
    Ct |= {u: cov(P[u], Ct[U[u]["b_from"]][1, 1], wsq=False) for u in U if "b_from" in U[u]}
    rows = []
    for u in UNITS:
        p = phi(P[u])
        e = dict(counted=P[u]["n"], counted_nn=D[u]["n"], phi5=p, phi7=phi(P[u], 7.0), b_nn=D[u]["b"],
                 b_sd_textbook=np.sqrt(Ct[u][1, 1]), b_sd_textbook_nn=np.sqrt(np.linalg.inv(info(D[u], False)[0])[1, 1]))
        rows += [dict(row(u, "a", A[u]), **e), dict(row(u, "b", B[u]), **e), dict(row(u, "c1", P[u], Cf[u]), **e),
                 dict(row(u, "c2", P[u], widen(Cf[u], p)), **e), dict(row(u, "d1", P[u], Cd[u]), **e)]
    x = pd.DataFrame(rows)
    x.round(6).to_csv(OUT / "methods.csv", index=False)
    cv = [curves(u, "a", A[u]) for u in UNITS] + [curves(u, "b", B[u]) for u in UNITS]
    cv += [curves(u, m, P[u], C) for u in UNITS for m, C in (("c1", Cf[u]), ("c2", widen(Cf[u], phi(P[u]))), ("d1", Cd[u]))]
    pd.concat(cv).to_csv(OUT / "bands.csv", index=False)
    pd.concat([observed(u, P[u]) for u in UNITS]).to_csv(OUT / "fmd_obs.csv", index=False)
    # (a) against stats-06
    s6 = pd.read_csv(BASE / "fits.csv").query("shape == 'taper'").set_index("unit")
    a = x[x.method == "a"].set_index("unit")
    chk = pd.DataFrame({"b": a.b - s6.b[a.index], "b_sd": a.b_sd - s6.b_sd[a.index], "N5_lo": a.N5_lo / s6.N5_lo[a.index] - 1,
                        "N7_hi": a.N7_hi / s6.N7_hi[a.index] - 1, "ratio": a.ratio_normal / (s6.Nctrl_p95 / s6.Nctrl_p05)[a.index] - 1})
    print("(a) against stats-06:\n", chk.abs().max().to_string())
    pd.set_option("display.width", 250)
    print(x.pivot(index="unit", columns="method", values="b_sd").loc[UNITS].round(3).to_string())
    print(x.pivot(index="unit", columns="method", values="ratio").loc[UNITS].round(1).to_string())
    return x


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else R.F["nboot"])
