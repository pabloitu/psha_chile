"""STATS_07 trial, not used: the band from whole blocks of 1 or 5 calendar years resampled, which needs no sequences
(a circular block bootstrap, Politis and Romano 1992, not read). Within each completeness epoch (the years with the
same bins complete) the whole years are counted back from the epoch's end; a replicate joins blocks of L consecutive
years, each starting at a random year of the epoch and wrapping round its end, until the epoch's length is filled.
Every drawn year brings all its events, and the tapered fit is redone (corner fixed; a unit with a family b takes the
family's replicate b). The part year at an epoch's start, and epochs shorter than two years, are kept as they are.

Usage: python trials/stats07_uncertainty/year_blocks.py [nboot]
"""
import sys

import numpy as np
import pandas as pd

import methods as M
from psha9.stats import extend as X
from psha9.stats import gr as G
from psha9.stats import run as R

L = (1, 5)


def years(f, t, te):
    """Year number of every event (-1 where kept as it is) and the year numbers of each epoch."""
    s = np.unique(np.round(te - f["T"][f["T"] > 0], 3))
    yr, ep, ny = np.full(t.size, -1), [], 0
    for a, b in zip(s, np.r_[s[1:], te]):
        n = int(b - a)
        if n < 2:
            continue
        j = np.floor(b - t).astype(int)
        k = (f["w"] > 0) & (t >= a) & (t < b) & (j < n)
        yr[k] = ny + j[k]
        ep.append(np.arange(ny, ny + n))
        ny += n
    return yr, ep, ny


def replicates(f, t, te, L, nboot, rng, bb=None):
    """b and rate of every replicate."""
    yr, ep, ny = years(f, t, te)
    e = f["w"] > 0
    m_lo = G.centres()[f["T"] > 0][0] - G.DM / 2
    out = np.zeros((nboot, 2))
    for j in range(nboot):
        mult = np.ones(ny + 1)
        for q in ep:
            n = q.size
            i = ((rng.integers(0, n, -(-n // L))[:, None] + np.arange(L)) % n).ravel()[:n]
            mult[q] = np.bincount(i, minlength=n)
        c = np.bincount(f["k"][e], f["w"][e] * mult[yr[e]], minlength=f["T"].size)
        out[j] = G.ml_shape(c, f["T"], m_lo, "taper", f["corner"], bfix=None if bb is None else bb[j])[:2]
    return out


def main(nboot=R.F["nboot"]):
    _, _, _, U, d, te, T, _ = X.setup(M.BASE)
    tops = {u: R.top(d, u) for u in U}
    P, _ = R.fits(d, U, te, T, "taper", nboot=0, tops=tops)
    t = d.t.to_numpy()
    rows, cv = [], []
    for k in L:
        rng, Q = np.random.default_rng(R.F["seed"]), {}
        for u in sorted(U, key=lambda q: "b_from" in U[q]):
            Q[u] = replicates(P[u], t, te, k, nboot, rng, Q[U[u]["b_from"]][:, 0] if "b_from" in U[u] else None)
        for u in M.UNITS:
            f = dict(P[u], bb=Q[u][:, 0], rr=Q[u][:, 1])
            rows.append(M.row(u, f"y{k}", f))
            cv.append(M.curves(u, f"y{k}", f))
    x = pd.DataFrame(rows)
    x.round(6).to_csv(M.OUT / "years.csv", index=False)
    pd.concat(cv).to_csv(M.OUT / "years_bands.csv", index=False)
    a = pd.concat([pd.read_csv(M.OUT / "methods.csv").query("method == 'a'"), pd.read_csv(M.OUT / "nb.csv"), x])
    a = a.assign(N5r=a.N5_hi / a.N5_lo).pivot(index="unit", columns="method", values=["b_sd", "N5r", "ratio"]).loc[M.UNITS]
    pd.set_option("display.width", 250)
    print(a.round(3).to_string())


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else R.F["nboot"])
