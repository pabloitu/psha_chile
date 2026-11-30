"""STATS_07: three bands for every fit (D-STA-08, Pablo 27 Nov): whole nearest-neighbour sequences resampled (the
bootstrap of the base run), the negative binomial from counts in windows of a few years, and the Poisson covariance
of the fit. Writes a new run: the files of the base run, the fit tables with the columns of the two new methods
(prefixes nb_ and poisson_), and for the figures the observed counts, the bands of every method, the replicates and
the covariances.

Usage: python -m psha9.stats.uncertainty [quick]
"""
import datetime
import shutil
import sys
from multiprocessing import Pool

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from scipy import stats

from . import extend as E
from . import figs as FG
from . import gr as G
from . import run as R
from ..common.plots import INK, SERIES

ROOT, S, F = R.ROOT, R.S, R.F
X = S["uncertainty"]
Z = stats.norm.ppf(0.95)
METHODS = {"sequences": ("Whole sequences resampled", SERIES[0]), "nb": ("Negative binomial, window counts", SERIES[3]),
           "poisson": ("Poisson covariance", SERIES[1])}


def info(f):
    """Information of the binned Poisson likelihood of a fit in (log10 rate, b), corner fixed: H expected, J the
    variance of the score with each bin's count variance the sum of its squared event weights."""
    c, h = G.centres(), 1e-5
    q = lambda b: G.surv(dict(f, b=b), c - G.DM / 2) - G.surv(dict(f, b=b), c + G.DM / 2)
    lam = G.rates(f) * f["T"]
    k = (f["T"] > 0) & (lam > 0)
    s = (np.log(q(f["b"] + h)[k]) - np.log(q(f["b"] - h)[k])) / (2 * h)
    e = f["w"] > 0
    v = np.bincount(f["k"][e], f["w"][e] ** 2, minlength=lam.size)[k]
    a = np.c_[np.full(s.size, G.LN10), s]
    return (a.T * lam[k]) @ a, (a.T * v) @ a


def cov(f, vb=None):
    """Poisson covariance of (log10 rate, b), H^-1 J H^-1; vb the variance of a b taken from the family (the rate
    refitted at that b)."""
    H, J = info(f)
    if vb is None:
        Hi = np.linalg.inv(H)
        return Hi @ J @ Hi
    g = -H[0, 1] / H[0, 0]
    return np.array([[J[0, 0] / H[0, 0] ** 2 + g * g * vb, g * vb], [g * vb, vb]])


def widen(C, D):
    """The variance of the rate at fixed b times D; b and its link to the rate unchanged."""
    g = C[0, 1] / C[1, 1]
    r = C[0, 0] - g * g * C[1, 1]
    return np.array([[D * r + g * g * C[1, 1], C[0, 1]], [C[0, 1], C[1, 1]]])


def dispersion(f, t, te, dt):
    """Variance of the weighted counts of a fit in windows of dt years over their Poisson variance (the sum of the
    squared event weights): the 1 + a of the negative binomial (Kagan 2010, eq. 32). Measured within each completeness
    period, the windows counted back from its end (a part window left out); 1 at least."""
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
    return max(1.0, v / p) if p > 0 else 1.0


def band(f, M, C=None):
    """5-95 % of N(>= M): percentiles of the replicates, or a normal of log10 N with the covariance C of
    (log10 rate, b)."""
    M = np.atleast_1d(np.asarray(M, float))
    if C is None:
        return np.nanpercentile(np.array([G.n_ge(G.boot(f), m) for m in M]), [5, 95], axis=1)
    h, x, n = 1e-5, M - G.DM / 2, G.n_ge(f, M)
    with np.errstate(divide="ignore", invalid="ignore"):
        g = (np.log10(G.surv(dict(f, b=f["b"] + h), x)) - np.log10(G.surv(dict(f, b=f["b"] - h), x))) / (2 * h)
        sd = np.sqrt(C[0, 0] + 2 * g * C[0, 1] + g * g * C[1, 1])
        return np.where(n > 0, n * 10 ** (-Z * sd), 0.0), np.where(n > 0, n * 10 ** (Z * sd), 0.0)


def columns(f, C, s, pre):
    """The uncertainty columns of the fit tables for a fit with the covariance C of (log10 rate, b)."""
    h = 1e-5
    a = G.a_value(f)
    da = (G.a_value(dict(f, b=f["b"] + h)) - G.a_value(dict(f, b=f["b"] - h))) / (2 * h)
    J = np.array([[1.0, da], [0.0, 1.0]])
    c = J @ C @ J.T
    o = dict(b_sd=np.sqrt(c[1, 1]), a_sd=np.sqrt(c[0, 0]), var_a=c[0, 0], var_b=c[1, 1], cov_ab=c[0, 1],
             corr_ab=c[0, 1] / np.sqrt(c[0, 0] * c[1, 1]))
    lo, hi = band(f, F["ref"], C)
    for M, l, u in zip(F["ref"], lo, hi):
        o[f"N{M:g}_lo"], o[f"N{M:g}_hi"] = l, u
    if s["family"] == "interface":
        o.update({k: v for k, v in R.pairs(f, a, c).items() if k not in ("ab_M", "Nctrl_ml")})
    return {f"{pre}_{k}": v for k, v in o.items()}


def one(arg):
    name, sh, nboot = arg
    dd = E.declustered(D, E.keep(D, DEC, name))
    A, W1 = R.fits(dd, U, TE, TT, sh, nboot=nboot, tops=TOPS)
    t = dd.t.to_numpy()
    Cp, Dn = {}, {}
    for u in sorted(U, key=lambda q: "b_from" in U[q]):
        Cp[u] = cov(A[u], Cp[U[u]["b_from"]][1, 1] if "b_from" in U[u] else None)
        Dn[u] = dispersion(A[u], t, TE, X["window"])
    key = dict(catalogue=name, shape=sh)
    rows, cv, cnt, bd, bt = [], [], [], [], {}
    for u in U:
        f, Cn = A[u], widen(Cp[u], Dn[u])
        rows.append(dict(method=name, **R.row(dd, u, U[u], f, W1[u], TE, TT), nb_D=Dn[u], **columns(f, Cn, U[u], "nb"),
                         **columns(f, Cp[u], U[u], "poisson")))
        q = G.boot(f)
        lr = np.log10(q["rate"])
        ok = np.isfinite(lr) & np.isfinite(q["b"])
        Cs = np.cov(np.c_[lr, q["b"]][ok].T)
        cv += [dict(key, unit=u, method=m, dispersion=dsp, m_lo=f["m_lo"], log10_rate=np.log10(f["rate"]), b=f["b"],
                    var_log10_rate=C[0, 0], var_b=C[1, 1], cov=C[0, 1])
               for m, C, dsp in (("sequences", Cs, np.nan), ("nb", Cn, Dn[u]), ("poisson", Cp[u], 1.0))]
        k = f["T"] > 0
        r = np.where(k, f["cnt"] / np.where(k, f["T"], 1), 0.0)
        cnt.append(pd.DataFrame(dict(key, unit=u, mw=np.round(G.centres()[k], 1), count=f["cnt"][k], years=f["T"][k],
                                     cum_rate=np.cumsum(r[::-1])[::-1][k])))
        M = np.round(np.arange(F["floor"], f["mmax"] - G.DM / 2 + 1e-6, G.DM), 1)
        for m, C in (("sequences", None), ("nb", Cn), ("poisson", Cp[u])):
            lo, hi = band(f, M, C)
            bd.append(pd.DataFrame(dict(key, unit=u, method=m, mw=M, ml=G.n_ge(f, M), lo=lo, hi=hi)))
        bt[f"{name}|{sh}|{u}|b"], bt[f"{name}|{sh}|{u}|rate"] = f["bb"], f["rr"]
    return rows, cv, pd.concat(cnt), pd.concat(bd), bt


def same(a, b):
    """Largest difference between two tables over the columns of a (numbers; text must match)."""
    worst = 0.0
    for c in a.columns:
        if pd.api.types.is_numeric_dtype(a[c]) and not pd.api.types.is_bool_dtype(a[c]):
            x, y = a[c].to_numpy(float), pd.to_numeric(b[c], errors="coerce").to_numpy(float)
            bad = np.isnan(x) != np.isnan(y)
            worst = max(worst, np.inf if bad.any() else float(np.nanmax(np.abs(x - y), initial=0.0)))
        elif not (a[c].fillna("").astype(str).to_numpy() == b[c].fillna("").astype(str).to_numpy()).all():
            worst = np.inf
    return worst


def fig(out, U, x):
    """Width of the three bands per unit, full catalogue, tapered line."""
    q = x[(x.method == "full") & (x["shape"] == "taper")].set_index("unit")
    us = list(U)
    FG.rc()
    fig, ax = plt.subplots(1, 3, figsize=(6.89, 4.0), sharey=True)
    for a, (k, t) in zip(ax, (("N5", "95th / 5th of N(≥ 5)"), ("N7", "95th / 5th of N(≥ 7)"), ("b_sd", "sd of b"))):
        for i, u in enumerate(us):
            for m, (_, c) in METHODS.items():
                p = "" if m == "sequences" else f"{m}_"
                v = q.loc[u, p + "b_sd"] if k == "b_sd" else q.loc[u, f"{p}{k}_hi"] / q.loc[u, f"{p}{k}_lo"]
                a.plot(v, i, "o", ms=3.6, color=c, mec="white", mew=0.4)
        a.set_title(t, fontsize=7)
        if k != "b_sd":
            a.set_xscale("log")
            a.minorticks_off()
            v = [1, 1.5, 2, 3, 5, 10]
            a.set_xticks(v, [f"×{z:g}" for z in v])
    ax[0].set_yticks(range(len(us)), [U[u]["name"][0].upper() + U[u]["name"][1:] for u in us])
    ax[0].set_ylim(len(us) - 0.5, -0.5)
    h = [plt.Line2D([], [], ls="", marker="o", color=c, ms=4) for _, c in METHODS.values()]
    fig.legend(h, [f"{v[0]} ({X['window']} yr)" if m == "nb" else v[0] for m, v in METHODS.items()], loc="lower center", ncol=3,
               frameon=False, labelcolor=INK)
    fig.tight_layout(rect=(0, 0.06, 1, 1), w_pad=0.4)
    FG.save(fig, out / "uncertainty_widths.png")


def main(quick=False):
    global D, DEC, U, TE, TT, TOPS
    base, out = (ROOT / "runs" / "stats" / X[k] for k in ("base", "run"))
    out = ROOT / "trials" / "stats07_uncertainty" / "quick" if quick else out
    inplace = base == out
    if (out / ("fits_cov.csv" if inplace else "run.yaml")).exists():
        raise SystemExit(f"{out} exists; a run is never edited")
    info, cat, dat, U, D, TE, TT, DEC = E.setup(base)
    TOPS = {u: R.top(D, u) for u in U}
    if not inplace:
        shutil.copytree(base, out, ignore=shutil.ignore_patterns("run.yaml"), dirs_exist_ok=True)
    nboot = 100 if quick else F["nboot"]
    jobs = [(c, sh, nboot) for c in E.COL for sh in F["shapes"]]
    with Pool(min(len(jobs), S["procs"])) as p:
        res = p.map(one, jobs)
    x = pd.DataFrame([r for rows, *_ in res for r in rows])
    new = [c for c in x.columns if c.startswith(("nb_", "poisson_"))]
    found = {}
    for name, sel in (("fits", x.method == "full"), ("fits_declustered", slice(None))):
        b0 = pd.read_csv(base / f"{name}.csv")
        y = x[sel].reset_index(drop=True)
        y = y.drop(columns="method") if name == "fits" else y
        keys = ["unit", "shape"] + (["method"] if name == "fits_declustered" else [])
        assert (b0[keys].astype(str).to_numpy() == y[keys].astype(str).to_numpy()).all()
        ml = ["b", "a", "rate_mlo", "corner", "mmax", "counted", "N5", "N6", "N7", "N8"]
        found[name] = dict(max_diff_ml=same(b0[ml], y[ml].round(5)), max_diff_all=same(b0, y[b0.columns].round(5)))
        pd.concat([b0, y[new].round(6)], axis=1).to_csv(out / f"{name}.csv", index=False)
    pd.DataFrame([c for _, cv, *_ in res for c in cv]).round(8).to_csv(out / "fits_cov.csv", index=False)
    pd.concat([r[2] for r in res]).round(6).to_csv(out / "fmd_counts.csv", index=False)
    pd.concat([r[3] for r in res]).to_csv(out / "fmd_bands.csv", index=False, float_format="%.6g")
    np.savez_compressed(out / "fits_boot.npz", **{k: v for r in res for k, v in r[4].items()})
    fig(out / "figs", U, x)
    q = x[(x.method == "full") & (x["shape"] == "taper")].set_index("unit")
    pd.set_option("display.width", 250)
    print(found)
    print(pd.DataFrame({"D": q.nb_D, "b_sd": q.b_sd, "nb_b_sd": q.nb_b_sd, "poisson_b_sd": q.poisson_b_sd,
                        "N5r": q.N5_hi / q.N5_lo, "nb_N5r": q.nb_N5_hi / q.nb_N5_lo, "poisson_N5r": q.poisson_N5_hi / q.poisson_N5_lo,
                        "Nc_p95/p05": q.Nctrl_p95 / q.Nctrl_p05, "nb": q.nb_Nctrl_p95 / q.nb_Nctrl_p05,
                        "poisson": q.poisson_Nctrl_p95 / q.poisson_Nctrl_p05}).round(3).to_string())
    found = {"base_columns_reproduced": found, "nb_D_full_taper": {u: round(float(v), 3) for u, v in q.nb_D.items()}}
    if inplace:
        info.setdefault("parts", {})["uncertainty"] = {"date": datetime.date.today().isoformat(), "found": found}
        (out / "run.yaml").write_text(yaml.safe_dump(info, sort_keys=False, allow_unicode=True))
        return out
    meta = {"date": datetime.date.today().isoformat(), "base": str(base.relative_to(ROOT)),
            "reads": {"stats": str(base.relative_to(ROOT)), **info["reads"]}, "found": found, "settings": S}
    (out / "run.yaml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True))
    return out


if __name__ == "__main__":
    print(main("quick" in sys.argv))
