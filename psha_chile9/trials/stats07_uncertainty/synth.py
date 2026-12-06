"""STATS_07 trial, not used: coverage of the five bands of `methods.py` on synthetic clustered catalogues with a known
long-term rate, sized and tabled like seg1, the margin and the backarc of `stats-06`.

A catalogue (ETAS-like): background events Poisson in time from 300 years before the record, magnitudes from the
tapered line of the unit (b and corner of `stats-06`); aftershocks in generations, an event of magnitude M giving
Poisson(K 10^(alpha (M - 4.95))) direct aftershocks with the same magnitude law and Omori-Utsu delays (c 0.01 d,
p 1.1, cut at 100 yr). K gives a branching ratio equal to the unit's aftershock share (1 - declustered / full count);
the rate gives the real count inside the unit's table. Weights 1, no magnitude errors, the families known, the corner
fixed at the true value. Declustered = the largest event of each family.

Usage: python trials/stats07_uncertainty/synth.py [ncat] [nboot] [procs]
"""
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from methods import Z, cov, phi, widen
from psha9.stats import gr as G

OUT = Path(__file__).parent
BASE = G.ROOT / "runs" / "stats" / "stats-06"
CASES = ["seg1", "interface", "backarc"]
ALPHA = [0.8, 1.0]
BURN, TMAX, C, P = 300.0, 100.0, 0.01 / 365.25, 1.1
S = {}


def mags(rng, n, b, mc):
    """Mw from the tapered line above 4.95: the smaller of a Pareto and an exponential moment."""
    be, m0 = 2 * b / 3, G.moment(4.95)
    x = np.minimum(m0 * rng.random(n) ** (-1 / be), m0 + rng.exponential(G.moment(mc), n))
    return (np.log10(x) - 9.05) / 1.5


def setup(u):
    f = pd.read_csv(BASE / "fits.csv").query("shape == 'taper' and unit == @u").iloc[0]
    tb = pd.read_csv(BASE / "completeness.csv").query("unit == @u")
    x = pd.read_csv(OUT / "methods.csv").query("unit == @u and method == 'a'").iloc[0]
    te = yaml.safe_load((BASE / "run.yaml").read_text())["found"]["end"]
    table, top = list(zip(tb.mw_from.round(1), tb.complete_since)), round(f.mmax + G.DM, 1)
    ft = dict(shape="taper", b=f.b, rate=1.0, m_lo=4.95, corner=f.corner, mmax=None)
    _, T = G.table_years(table, te, top=top)
    R = f.counted / (G.rates(ft) * T).sum()
    m = np.arange(4.9505, 11, 0.001)
    p = -np.diff(G.surv(ft, np.r_[m - 0.0005, m[-1] + 0.0005]))
    n = 1 - x.counted_nn / x.counted
    return dict(table=table, top=top, te=te, b=f.b, corner=f.corner, n=n, mc=x.mc, f=dict(ft, rate=R), R=R, t0=min(y for _, y in table),
                E={a: (p * 10 ** (a * (m - 4.95))).sum() for a in ALPHA})


def catalogue(rng, s, a):
    """Times, magnitudes and family of every event of one synthetic catalogue."""
    K = s["n"] / s["E"][a]
    t = rng.uniform(s["t0"] - BURN, s["te"], rng.poisson(s["R"] * (1 - s["n"]) * (s["te"] - s["t0"] + BURN)))
    m, fam = mags(rng, t.size, s["b"], s["corner"]), np.arange(t.size)
    out = [(t, m, fam)]
    q = 1 - P
    while t.size:
        par = np.repeat(np.arange(t.size), rng.poisson(K * 10 ** (a * (m - 4.95))))
        dt = (C ** q + rng.random(par.size) * ((C + TMAX) ** q - C ** q)) ** (1 / q) - C
        t, m, fam = t[par] + dt, mags(rng, par.size, s["b"], s["corner"]), fam[par]
        k = t < s["te"]
        t, m, fam = t[k], m[k], fam[k]
        out.append((t, m, fam))
    return (np.concatenate(v) for v in zip(*out))


def one(arg):
    u, a, seed, nboot = arg
    s = S[u]
    t, m, fam = catalogue(np.random.default_rng(seed), s, a)
    mm, w = np.round(m, 1), np.ones(t.size)
    kw = dict(shape="taper", top=s["top"], corner=s["corner"], nboot=nboot)
    fa = G.fit(mm, t, w, s["table"], s["te"], cl=fam, rng=np.random.default_rng(seed + 1), **kw)
    fb = G.fit(mm, t, w, s["table"], s["te"], rng=np.random.default_rng(seed + 2), **kw)
    o = np.lexsort((-m, fam))
    first = np.r_[True, fam[o][1:] != fam[o][:-1]]
    keep = np.zeros(t.size)
    keep[o[first]] = 1
    fd = G.fit(mm, t, keep, s["table"], s["te"], **dict(kw, nboot=0))
    Ms = dict(N5=5.0, N7=7.0, Nc=s["mc"])
    true = dict(b=s["b"], **{k: float(G.n_ge(s["f"], M)) for k, M in Ms.items()})
    est = dict(b=fa["b"], **{k: float(G.n_ge(fa, M)) for k, M in Ms.items()})
    band = {}
    for k, f in (("a", fa), ("b", fb)):
        q = G.boot(f)
        band[k] = dict(b=np.nanpercentile(q["b"], [5, 95]), **{j: np.nanpercentile(G.n_ge(q, M), [5, 95]) for j, M in Ms.items()})
    C1 = cov(fa)
    for k, Cm in (("c1", C1), ("c2", widen(C1, phi(fa))), ("d1", cov(fd))):
        sb = np.sqrt(Cm[1, 1])
        band[k] = dict(b=(fa["b"] - Z * sb, fa["b"] + Z * sb))
        for j, M in Ms.items():
            g = np.array([1.0, -(M - G.DM / 2 - fa["m_lo"])])
            sd = np.sqrt(g @ Cm @ g)
            band[k][j] = (est[j] * 10 ** (-Z * sd), est[j] * 10 ** (Z * sd))
    info = dict(case=u, alpha=a, seed=seed, counted=fa["n"], counted_nn=fd["n"], phi5=phi(fa), b_fit=fa["b"])
    return [dict(info, method=k, qty=j, lo=v[0], hi=v[1], est=est[j], true=true[j], covered=v[0] <= true[j] <= v[1])
            for k, d in band.items() for j, v in d.items()]


def main(ncat=300, nboot=500, procs=8):
    S.update({u: setup(u) for u in CASES})
    for u, s in S.items():
        print(u, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items() if k in ("b", "corner", "n", "mc", "R", "top")})
    jobs = [(u, a, 1000 * i + j, nboot) for i, (u, a) in enumerate((u, a) for u in CASES for a in ALPHA) for j in range(ncat)]
    with Pool(procs) as p:
        x = pd.DataFrame([r for rows in p.imap_unordered(one, jobs, chunksize=4) for r in rows])
    x.to_csv(OUT / "synth.csv", index=False)
    x["width"] = x.hi / x.lo
    cv = x.groupby(["case", "alpha", "method", "qty"]).agg(coverage=("covered", "mean"), width=("width", "median")).reset_index()
    cv.round(3).to_csv(OUT / "synth_coverage.csv", index=False)
    c = x.drop_duplicates(["case", "alpha", "seed"]).groupby(["case", "alpha"])[["counted", "counted_nn", "phi5"]].median()
    print(c.round(2).to_string())
    pd.set_option("display.width", 250)
    print(cv.pivot_table(index=["case", "alpha", "method"], columns="qty", values="coverage").round(2).to_string())
    print(cv[cv.qty == "Nc"].pivot_table(index=["case", "alpha"], columns="method", values="width").round(1).to_string())


if __name__ == "__main__":
    a = [int(v) for v in sys.argv[1:]]
    main(*a)
