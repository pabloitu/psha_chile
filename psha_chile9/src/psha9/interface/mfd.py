"""Interface MFDs: bin lists from the fit parameters of STATS (D-STA-11), the (a, b) pairs (D-IF-07), rule H (D-IF-01)
and the b options of the segments (D-IF-09).

Ported from psha_chile8 model/interface/if_mfd.py, if_build.margin_b and fits/run_declustered.shared. The lists are
those of the STATS moment code (`psha9.stats.geodetic.mlist`): bin rates are differences of the fitted cumulative
function at the bin edges, centres from Mw 5.0, the tapered tail in the last bin, so a list holds the moment STATS
reports. Moments at bin centres with the constant 9.05 (`gr.moment`).
"""
from multiprocessing import Pool

import numpy as np
import pandas as pd

from ..stats import extend as E
from ..stats import geodetic as GD
from ..stats import gr as G
from ..stats import run as R

DM = G.DM


def fit(r, ab="ml", pre=""):
    """Fit dict from a row of the fit tables, with the (a, b) pair ab (p05, ml, p95) of the uncertainty set pre
    ('' whole sequences, 'nb_', 'poisson_')."""
    sh = r["shape"]
    f = dict(shape=sh, b=float(r["b"]), rate=float(r["rate_mlo"]), m_lo=float(r["m_lo"]), mmax=float(r["mmax"]) + DM / 2,
             corner=float(r["corner"]) if sh == "taper" else None)
    return f if ab == "ml" else R.branch(f, float(r[f"{pre}a_{ab}"]), float(r[f"{pre}b_{ab}"]))


def rule_h(r):
    """Fit dict of a construction-H row of fits_geodetic.csv: the tapered line and the characteristic part on the cap,
    the list to the larger of Mmax and the last bin of the cap's Gaussian (as `geodetic.construct`)."""
    k = GD.X["mw_area"]["cut"] * GD.X["mw_area"]["sigma"]
    cap, char = float(r["cap"]), float(r["char"]) if pd.notna(r["char"]) else 0.0
    f = dict(shape="taper", b=float(r["b"]), rate=float(r["rate_mlo"]), m_lo=float(r["m_lo"]), mmax=float(r["mmax"]) + DM / 2,
             corner=float(r["corner"]))
    if np.isfinite(cap):
        f.update(cap_m=cap, char=char, top=max(round(float(r["mmax"]), 1), round(np.floor((cap + k) / DM + 1e-9) * DM, 1)))
    return f


def bins(f, mmin):
    """Bin centres and yearly rates of a fit dict from mmin (a bin centre)."""
    c, n = GD.mlist(f)
    k = c >= mmin - 1e-9
    return c[k], np.asarray(n)[k]


def moment(c, n):
    return float((n * G.moment(c)).sum())


def n_ge(c, n, m):
    """N(>= m) of a list, m an edge."""
    return float(n[c > m].sum())


def shrink(b, s):
    """Random-effects pooling of the b of the units of a family (DerSimonian and Laird 1986): family mean,
    between-unit variance and the b of every unit pulled toward the mean by its own error (psha_chile8 fits/gr.py)."""
    b, s = np.asarray(b, float), np.asarray(s, float)
    w = 1 / s ** 2
    mu = (w * b).sum() / w.sum()
    tau2 = max(0.0, ((w * (b - mu) ** 2).sum() - (b.size - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
    ws = 1 / (s ** 2 + tau2)
    mu = (ws * b).sum() / ws.sum()
    k = tau2 / (tau2 + s ** 2)
    return mu, tau2, mu + k * (b - mu)


def refit(arg):
    """Segment fits of one catalogue, b option and shape with the b fixed: `margin` the b of the margin's line cut at
    Mmax, `shared` the random-effects mean of the segments' b (the cut lines); in every bootstrap replicate the margin's
    replicate b or the same mean of the replicate b. Rows as the STATS fit tables."""
    base, conv, opt, sh, segs = arg
    _, _, _, U, D, te, T, dec = E.setup(base)
    tops = {u: R.top(D, u) for u in U}
    d = E.declustered(D, E.keep(D, dec, conv))
    x = pd.read_csv(base / ("fits.csv" if conv == "full" else "fits_declustered.csv"))
    x = x[(x["shape"] == "trunc") & ((x.method == conv) if "method" in x else True)].set_index("unit")
    z = np.load(base / "fits_boot.npz")
    if opt == "margin":
        b, bb = float(x.loc["interface", "b"]), z[f"{conv}|trunc|interface|b"]
    else:
        bs = np.array([z[f"{conv}|trunc|{u}|b"] for u in segs])
        s = np.nanstd(bs, 1)
        b, tau2, _ = shrink(x.loc[segs, "b"], s)
        w = 1 / (s ** 2 + tau2)
        bb = (w[:, None] * bs).sum(0) / w.sum()
    done = {"fam": dict(b=b, bb=bb)}
    rows = []
    for u in segs:
        q = dict(U[u], b_from="fam")
        f = R.fit(d, u, q, te, T, sh, done, tops=tops)
        f1 = R.fit(d, u, q, te, T, sh, done, split=False, nboot=0, tops=tops)
        rows.append(dict(convention=conv, b_option=opt, b_family=b, **R.row(d, u, q, f, f1, te, T)))
    return pd.DataFrame(rows)


def b_options(base, segs, shapes, procs):
    """Shared b under the full and the declustered (nearest-neighbour) catalogue, margin b under the full one."""
    jobs = [(base, c, o, sh, segs) for c, opts in (("full", ("shared", "margin")), ("nn", ("shared",))) for o in opts for sh in shapes]
    with Pool(min(len(jobs), procs)) as p:
        return pd.concat(p.map(refit, jobs), ignore_index=True)
