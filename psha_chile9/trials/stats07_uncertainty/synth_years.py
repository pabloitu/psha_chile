"""STATS_07 trial, not used: coverage of the year-block bands (`year_blocks.py`, 1 and 5 yr) on the same synthetic
catalogues as `synth.py` (same cases, alpha and seeds), to set beside the five methods there.

Usage: python trials/stats07_uncertainty/synth_years.py [ncat] [nboot] [procs]
"""
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

import synth as Y
from methods import phi
from psha9.stats import gr as G
from year_blocks import L, replicates


def one(arg):
    u, a, seed, nboot = arg
    s = Y.S[u]
    t, m, fam = Y.catalogue(np.random.default_rng(seed), s, a)
    f = G.fit(np.round(m, 1), t, np.ones(t.size), s["table"], s["te"], shape="taper", top=s["top"], corner=s["corner"],
              cl=fam)
    Ms = dict(N5=5.0, N7=7.0, Nc=s["mc"])
    true = dict(b=s["b"], **{k: float(G.n_ge(s["f"], M)) for k, M in Ms.items()})
    est = dict(b=f["b"], **{k: float(G.n_ge(f, M)) for k, M in Ms.items()})
    info = dict(case=u, alpha=a, seed=seed, counted=f["n"], phi5=phi(f), b_fit=f["b"])
    rows = []
    for k in L:
        q = replicates(f, t, s["te"], k, nboot, np.random.default_rng(seed + 10 + k))
        g = G.boot(dict(f, bb=q[:, 0], rr=q[:, 1]))
        band = dict(b=np.nanpercentile(g["b"], [5, 95]), **{j: np.nanpercentile(G.n_ge(g, M), [5, 95]) for j, M in Ms.items()})
        rows += [dict(info, method=f"y{k}", qty=j, lo=v[0], hi=v[1], est=est[j], true=true[j], covered=v[0] <= true[j] <= v[1])
                 for j, v in band.items()]
    return rows


def main(ncat=300, nboot=500, procs=8):
    Y.S.update({u: Y.setup(u) for u in Y.CASES})
    jobs = [(u, a, 1000 * i + j, nboot) for i, (u, a) in enumerate((u, a) for u in Y.CASES for a in Y.ALPHA) for j in range(ncat)]
    with Pool(procs) as p:
        x = pd.DataFrame([r for rows in p.imap_unordered(one, jobs, chunksize=4) for r in rows])
    x.to_csv(Y.OUT / "synth_years.csv", index=False)
    s = pd.read_csv(Y.OUT / "synth.csv")
    k = ["case", "alpha", "seed"]
    c = x.drop_duplicates(k).merge(s.drop_duplicates(k)[k + ["counted"]], on=k, suffixes=("", "_s"))
    print("catalogues equal to synth.py:", int(np.isclose(c.counted, c.counted_s).sum()), "of", len(c))
    z = pd.concat([s[s.method.isin(["a", "b", "c2"])], x])
    z["top"] = z.groupby(["case", "alpha", "method", "qty"]).phi5.transform(lambda v: v >= v.quantile(0.75))
    pd.set_option("display.width", 250)
    for nm, q in (("all", z), ("most clustered quarter", z[z.top])):
        print(nm)
        print(q.pivot_table(index=["case", "alpha", "method"], columns="qty", values="covered").round(2).to_string())
    z["width"] = z.hi / z.lo
    print("median 95th / 5th at Mc")
    print(z[z.qty == "Nc"].pivot_table(index=["case", "alpha"], columns="method", values="width", aggfunc="median").round(1).to_string())


if __name__ == "__main__":
    main(*[int(v) for v in sys.argv[1:]])
