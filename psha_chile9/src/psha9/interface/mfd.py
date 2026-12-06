"""Interface MFDs: bin lists from the fit parameters of STATS (D-STA-11), the (a, b) pairs (D-IF-07), rule H (D-IF-01,
D-IF-13) and the record check of rule H.

Ported from psha_chile8 model/interface/if_mfd.py. The lists are
those of the STATS moment code (`psha9.stats.geodetic.mlist`): bin rates are differences of the fitted cumulative
function at the bin edges, centres from Mw 5.0, the tapered tail in the last bin, so a list holds the moment STATS
reports. Moments at bin centres with the constant 9.05 (`gr.moment`).
"""
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import truncnorm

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


def rule_h(r, up, lo, k=1.0):
    """
    Fit dict of a construction-H row of fits_geodetic.csv: the tapered line and the Gaussian on the cap.

    The Gaussian (sigma of STATS) is cut at cap - lo sigma and cap + up sigma, and the list runs to the larger of Mmax
    and the last bin of the Gaussian. Its rate is set so that the list's moment equals the row's budget times k (as
    `geodetic.construct`); where the line alone reaches that budget, the corner is solved below the cap and there is
    no Gaussian. With the cut of STATS (± 2 sigma) and k = 1 the row as STATS wrote it (the lists of if-03).
    """
    sd, cut = GD.X["mw_area"]["sigma"], GD.X["mw_area"]["cut"]
    cap, g = float(r["cap"]), float(r["budget"]) * k
    f = dict(shape="taper", b=float(r["b"]), rate=float(r["rate_mlo"]), m_lo=float(r["m_lo"]), mmax=float(r["mmax"]) + DM / 2,
             corner=float(r["corner"]), budget=g)
    if not np.isfinite(cap):
        return f
    top = max(round(float(r["mmax"]), 1), round(np.floor((cap + up * sd) / DM + 1e-9) * DM, 1))
    f.update(cap_m=cap, top=top, lo=lo, up=up)
    if up == lo == cut and k == 1:
        return dict(f, char=float(r["char"]) if pd.notna(r["char"]) else 0.0)
    c = np.round(np.arange(GD.F["floor"], top + 1e-6, DM), 1)
    h = lambda x: GD.mdot(dict(f, corner=x), top) - g
    if h(cap) >= 0:
        return dict(f, corner=brentq(h, cap - 1.5, cap), char=0.0)
    return dict(f, corner=cap, char=float(-h(cap) / (gauss(c, cap, lo, up) * G.moment(c)).sum()))


def gauss(c, mu, lo, up):
    """Weights of the characteristic Gaussian on the bin centres c, cut at mu - lo sigma and mu + up sigma, summing
    to 1 (`geodetic.gauss` with its two sides apart)."""
    sd = GD.X["mw_area"]["sigma"]
    w = truncnorm.pdf(c, -lo, up, loc=mu, scale=sd) * ((c - mu >= -lo * sd - 1e-9) & (c - mu <= up * sd + 1e-9))
    return w / w.sum()


def bins(f, mmin):
    """Bin centres and yearly rates of a fit dict from mmin (a bin centre)."""
    c, n = GD.mlist({k: v for k, v in f.items() if k != "char"})
    if f.get("char"):
        n = n + f["char"] * gauss(c, f["cap_m"], f["lo"], f["up"])
    k = c >= mmin - 1e-9
    return c[k], np.asarray(n)[k]


def record(c, n, x, span, M=(7.5, 8.5)):
    """Events of Mw >= m in the record (weighted; x the unit's rows of STATS fmd_counts.csv) against the count the list
    expects over each bin's complete years (7.5 from 1830, 8.5 from 1550, D-STA-03; bins above 7.0 that the counts do not
    hold take `span`, the years of the highest step), as `geodetic.record`."""
    T = np.array(x.set_index(x.mw.round(1)).years.reindex(np.round(c, 1)).fillna(0.0), float)
    T[(T == 0) & (c > 7.0)] = span
    o = {}
    for m in M:
        o[f"n{m * 10:.0f}_obs"] = float(x["count"][x.mw > m - DM / 2 + 1e-6].sum())
        o[f"n{m * 10:.0f}_exp"] = float((n * T)[c > m - DM / 2 + 1e-6].sum())
    return o


def moment(c, n):
    return float((n * G.moment(c)).sum())


def n_ge(c, n, m):
    """N(>= m) of a list, m an edge."""
    return float(n[c > m].sum())
