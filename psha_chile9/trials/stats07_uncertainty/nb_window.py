"""STATS_07 trial, not used: the negative-binomial band from counts in time windows, which needs no sequences
(kagan_2010 eq. 32, after Evans 1953). The count variance of the fit at fixed b is multiplied by D, the variance of
the weighted count in windows of 1 or 5 years over its Poisson variance (D = 1 + a of Evans); b keeps its Poisson
variance. Compared with (a), whole sequences resampled, in `fmd_nb.py`.

Usage: python trials/stats07_uncertainty/nb_window.py
"""
import numpy as np
import pandas as pd

import methods as M
from psha9.stats import extend as X
from psha9.stats import run as R

DT = (1, 5)


def disp(f, t, te, dt):
    """D of a fit: windows of dt years inside each completeness epoch (the years in which the same bins are
    complete), counted back from the epoch's end, partial windows left out; the variance of the weighted counts per
    epoch, summed, over the sum of the squared weights in the same windows."""
    e = f["w"] > 0
    t, w = t[e], f["w"][e]
    s = np.unique(np.round(te - f["T"][f["T"] > 0], 3))
    v = p = 0.0
    for a, b in zip(s, np.r_[s[1:], te]):
        n = int((b - a) // dt)
        if n < 2:
            continue
        j = np.floor((b - t) / dt).astype(int)
        k = (t >= a) & (t < b) & (j < n)
        c = np.bincount(j[k], w[k], minlength=n)
        v += c.var(ddof=1) * n
        p += (w[k] ** 2).sum()
    return v / p


def main():
    _, _, _, U, d, te, T, _ = X.setup(M.BASE)
    tops = {u: R.top(d, u) for u in U}
    P, _ = R.fits(d, U, te, T, "taper", nboot=0, tops=tops)
    t = d.t.to_numpy()
    C = {u: M.cov(P[u]) for u in U if "b_from" not in U[u]}
    C |= {u: M.cov(P[u], C[U[u]["b_from"]][1, 1]) for u in U if "b_from" in U[u]}
    rows, cv = [], []
    for u in M.UNITS:
        for dt in DT:
            D = disp(P[u], t, te, dt)
            rows.append(dict(M.row(u, f"nb{dt}", P[u], M.widen(C[u], D)), D=D))
            cv.append(M.curves(u, f"nb{dt}", P[u], M.widen(C[u], D)))
    x = pd.DataFrame(rows)
    x.round(6).to_csv(M.OUT / "nb.csv", index=False)
    pd.concat(cv).to_csv(M.OUT / "nb_bands.csv", index=False)
    a = pd.read_csv(M.OUT / "methods.csv").query("method == 'a'").set_index("unit")
    y = x.pivot(index="unit", columns="method", values=["D", "b_sd", "ratio"]).loc[M.UNITS]
    y[("N5", "a")] = a.N5_hi / a.N5_lo
    y[("N5", "nb1")] = (x.set_index(["unit", "method"]).eval("N5_hi / N5_lo")).xs("nb1", level=1)
    y[("N5", "nb5")] = (x.set_index(["unit", "method"]).eval("N5_hi / N5_lo")).xs("nb5", level=1)
    y[("phi5", "seq")], y[("b_sd", "a")], y[("ratio", "a")] = a.phi5, a.b_sd, a.ratio
    pd.set_option("display.width", 250)
    print(y.round(3).sort_index(axis=1).to_string())


if __name__ == "__main__":
    main()
