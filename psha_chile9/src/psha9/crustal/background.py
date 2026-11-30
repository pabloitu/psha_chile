"""Smoothed background per crustal class (D-CR-03, D-CR-04). Ported from psha_chile8 model/crustal/background.py.

Pattern: the complete declustered events of a class as rates (class weight over the completeness period of the
magnitude, the full margin table with the historical steps, D-IS-03), Helmstetter et al. (2007) kernel, exponent 1.5.
n per class: the S-test log-likelihood on one split (before `split` against after) scored at the candidates, n the
first local maximum from n_min; Patagonia fixed. One pattern per declustering algorithm, the reference the nearest
neighbour (D-STA-13); each sums to 1 over the grid. Rates: the class fits as lists on the source grid (common.mfd).
"""
import numpy as np
import pandas as pd

from . import common as C
from . import smooth as S
from ..stats import gr as G

B = C.CFG["background"]
CAL = B["calibration"]


def events():
    """Crustal events from Mw mlow with class weights, the completeness flag and year of their bin (full table) and
    the mainshock flag of every declustering option."""
    d = C.crustal(C.catalogue(B["mlow"]))
    yr, _ = G.table_years(C.tables()["full"], d.attrs["te"])
    k = G.kbin(d.mw)
    ok = (k >= 0) & (k < yr.size)
    ok[ok] = d.t.to_numpy()[ok] >= yr[k[ok]]
    d["complete"] = ok
    d["yc"] = np.where(ok, yr[np.clip(k, 0, yr.size - 1)], np.nan)
    for m in B["patterns"]:
        d[f"keep_{m}"] = d.event_id.isin(C.mainshocks(m))
    return d


def sel(d, c, m, t0=-np.inf, t1=np.inf, until=None):
    """(lon, lat, w) of the complete declustered events of class c (c 'crustal': all classes) in [t0, t1). With
    `until`, w is a rate: the class weight over the completeness period of the event's magnitude, until - T_c(m)."""
    w = d[C.WCOLS].sum(axis=1) if c == "crustal" else d[f"W_{c}"]
    s = d.complete & d[f"keep_{m}"] & (w > 0) & (d.t >= t0) & (d.t < t1)
    w = w[s].to_numpy()
    if until is not None:
        w = w / (until - d.yc[s].to_numpy())
    return d.lon[s].to_numpy(), d.lat[s].to_numpy(), w


def calibration(d, g):
    """Log-likelihood against n per class, the crustal family and declustering option, and the n used per class."""
    rows, pick = [], []
    gl, ga = g.lon.to_numpy(), g.lat.to_numpy()
    sp = CAL["split"]
    for m in B["patterns"]:
        for c in list(C.CLASSES) + ["crustal"]:
            tr, ts = sel(d, c, m, t1=sp, until=sp), sel(d, c, m, t0=sp)
            idx = S.cells(gl, ga, ts[0], ts[1])
            uni = S.loglik(np.ones(len(g)), idx, ts[2])
            for n, ll in S.calibrate(tr, ts, gl, ga, CAL["cands"]):
                rows.append(dict(option=m, unit=c, n=n, exponent=S.POWER, loglik=ll, gain_uniform=ll - uni,
                                 train_events=len(tr[2]), test=ts[2].sum(), test_events=len(ts[2]),
                                 test_outside=float(ts[2][idx < 0].sum())))
    t = pd.DataFrame(rows)
    for (m, c), q in t.groupby(["option", "unit"]):
        r = q[q.n >= CAL["n_min"]]
        t.loc[q.index, "best"] = q.n == S.first_max(r.n, r.loglik)
        t.loc[q.index, "best_all"] = q.n == S.first_max(q.n, q.loglik)
        t.loc[q.index, "dloglik"] = q.loglik - q.loglik.max()
    for m in B["patterns"]:
        fam = int(t[(t.option == m) & (t.unit == "crustal") & t.best].n.iloc[0])
        for c in C.CLASSES:
            q = t[(t.option == m) & (t.unit == c)]
            own = int(q[q.best].n.iloc[0])
            n = B["n_fixed"].get(c, own)
            lon, lat, _ = sel(d, c, m, t1=sp)
            pick.append(dict(option=m, unit=c, test=q.test.iloc[0], n_own=own, n_all=int(q[q.best_all].n.iloc[0]),
                             n_family=fam, n=n, exponent=S.POWER, source="fixed" if c in B["n_fixed"] else "own",
                             median_d_train=float(np.median(S.radii(lon, lat, n)))))
    return t, pd.DataFrame(pick)


def patterns(d, g, pick):
    """Final pattern per option and class (all complete declustered events), each summing to 1 over the grid."""
    out = {}
    for m in B["patterns"]:
        p = g.copy()
        for c in C.CLASSES:
            lon, lat, w = sel(d, c, m, until=d.attrs["te"])
            k = pick[(pick.option == m) & (pick.unit == c)].iloc[0]
            f = S.field(S.dist(lon, lat, p.lon, p.lat), w, S.radii(lon, lat, int(k.n)), power=float(k.exponent))
            p[c] = f / f.sum()
        out[m] = p
    return out


def outside(d, g, pick):
    """How much of each final pattern the grid pulls in: the same field on a grid extended to the whole box, the
    share of it outside the crustal grid, and the share inside the eastern 0.5 degrees with and without the extension."""
    lo = np.round(np.arange(-80.04, -59.95, 0.1), 3)
    la = np.round(np.arange(g.lat.min(), g.lat.max() + 1e-6, 0.1), 3)
    X, Y = np.meshgrid(lo, la)
    x = pd.DataFrame({"lon": X.ravel(), "lat": Y.ravel()})
    ing = S.cells(g.lon.to_numpy(), g.lat.to_numpy(), x.lon.to_numpy(), x.lat.to_numpy()) >= 0
    east = g.groupby(np.round(g.lat, 3)).lon.transform("max")
    edge_g = (g.lon >= east - 0.5).to_numpy()
    rows = []
    for m in B["patterns"]:
        for c in C.CLASSES:
            lon, lat, w = sel(d, c, m, until=d.attrs["te"])
            k = pick[(pick.option == m) & (pick.unit == c)].iloc[0]
            h = S.radii(lon, lat, int(k.n))
            fx = S.field(S.dist(lon, lat, x.lon, x.lat), w, h, power=float(k.exponent))
            fg = S.field(S.dist(lon, lat, g.lon, g.lat), w, h, power=float(k.exponent))
            i = S.cells(g.lon.to_numpy(), g.lat.to_numpy(), lon, lat)
            gi = S.cells(x.lon.to_numpy(), x.lat.to_numpy(), g.lon.to_numpy(), g.lat.to_numpy())
            rows.append(dict(option=m, unit=c, events_outside=float(w[i < 0].sum() / w.sum()),
                             mass_outside=float(fx[~ing].sum() / fx.sum()),
                             edge_share_grid=float(fg[edge_g].sum() / fg.sum()),
                             edge_share_extended=float(fx[gi[edge_g]].sum() / fx.sum())))
    return pd.DataFrame(rows)


def npd_rows(key):
    """Nodal planes of a cell as (probability text, strike, dip, rake), probabilities in 1e-4 summing to 1."""
    nd = C.planes()[key]
    q = np.floor(nd[:, 0] / nd[:, 0].sum() * 1e4).astype(int)
    q[np.argmax(nd[:, 0])] += 10000 - q.sum()
    return [(f"{a / 1e4:.4f}", s, d, r) for a, (s, d, r) in zip(q, nd[:, 1:]) if a > 0]


def run(out):
    """Calibration, kernel n and patterns of every option, written to out/tables."""
    tab = out / "tables"
    tab.mkdir(parents=True, exist_ok=True)
    d, g = events(), C.grid()
    cal, pick = calibration(d, g)
    cal.round(4).to_csv(tab / "calibration.csv", index=False)
    pick.to_csv(tab / "kernel_n.csv", index=False)
    with pd.option_context("display.width", 200):
        print(cal.pivot_table(index=["option", "unit"], columns="n", values="dloglik").round(1).to_string())
        print(pick.to_string(index=False))
    pats = patterns(d, g, pick)
    for m, p in pats.items():
        p.to_csv(tab / f"pattern_{m}.csv", index=False, float_format="%.6e")
    o = outside(d, g, pick)
    o.round(4).to_csv(tab / "grid_outside.csv", index=False)
    print(o.round(3).to_string(index=False))
    return pats
