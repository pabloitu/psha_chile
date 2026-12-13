"""The join of faults and background (D-CR-13) and its checks against the catalogue.

Per crustal class the background is the catalogue fit below Mw 6.0 and, from the bin 6.0 on, the fit minus the
summed fault MFD of the class (the mean over the fault branches), bin by bin, never below zero, and zero from the
first bin where the faults reach the fit (the background does not come back above the faults). Where the faults alone
exceed the fit (the bulge) the background is zero and the faults set the rate; the bulge is reported (D-CR-13).
"""
import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial import cKDTree

from . import common as C
from . import faults as F
from ..stats import gr as G

J, CK = C.CFG["join"], C.CFG["checks"]
CENTRES = C.CENTRES
MJOIN = J["mjoin"]
CUT, CUTR, WHOLE = J["cut"], set(J["cut_regions"]), set(J["whole_regions"])
K0 = int(round((F.MMIN - CENTRES[0]) / C.DM))


def on_centres(r):
    """Fault rates (on the fault grid) placed on CENTRES."""
    out = np.zeros(CENTRES.size)
    n = min(F.NB, CENTRES.size - K0)
    out[K0:K0 + n] = np.asarray(r)[..., :n]
    return out


def fits(rates="full", pad=None):
    """The fit lists per unit (classes and regions) and shape on CENTRES."""
    return {(u, sh): C.mfd(C.unit_fit(u, sh, rates, pad)) for u in C.UNITS for sh in ("taper", "trunc")}


def unit_masks(s):
    """Per unit the sources that belong to it: by class, or by the region of the midpoint."""
    reg = C.region_of(s.cls, s.lon, s.lat)
    return {u: ((s.cls == u).to_numpy() if u in C.CLASSES else reg == u) for u in C.UNITS}


def fault_classes(s, rr):
    """Per unit: the branch-mean fault rates on CENTRES and the branch rates (branches, CENTRES)."""
    out = {}
    for u, k in unit_masks(s).items():
        br = np.array([on_centres(r) for r in rr[k].sum(axis=0)]) if k.any() else np.zeros((len(F.BR), CENTRES.size))
        out[u] = (F.W @ br, br)
    return out


def cut(fit, m):
    """The seismicity model up to m: the fit below m, zero from m."""
    return np.where(CENTRES >= m - 1e-6, 0.0, fit)


# share of each unit's pattern outside the fault buffers, set by the build (D-CR-13 as reversed on 13 Dec)
OUT = {}


def model_bg(fit, fm, r, m=None):
    """The background of a unit as it goes into the files: in a region with mapped faults (CUTR) the fit cut at CUT, or
    at m when given (the first bin the faults of the branch fill, D-CR-18), the faults carrying the rest; elsewhere,
    and for a class as a whole (the checks), the join."""
    if r in OUT:
        # the buffers: the fit below the cut everywhere; above it only the share of the unit outside the buffers
        c = cut(fit, CUT if m is None else m)
        return c + (fit - c) * OUT[r]
    return cut(fit, CUT if m is None else m) if r in CUTR else background(fit, fm)


def background(fit, fault):
    """The join: the fit below MJOIN; from the bin MJOIN on, fit - faults, and zero from the first bin where the
    faults reach the fit."""
    up = CENTRES >= MJOIN - 1e-6
    full = up & (fault >= fit) & (fault > 0)
    stop = CENTRES >= CENTRES[full].min() - 1e-6 if full.any() else np.zeros(CENTRES.size, bool)
    return np.where(up, np.where(stop, 0.0, np.maximum(fit - fault, 0.0)), fit)


def nge(r, M):
    return float(r[CENTRES >= M - 1e-6].sum())


def mom(r):
    return float((r * G.moment(CENTRES)).sum())


def observed(d, u, b, table):
    """Yearly observed rate per bin of a unit inside the completeness table (unit weight times the magnitude-error
    count with b) on CENTRES, and the observation time per bin."""
    yr, T = G.table_years(table, d.attrs["te"])
    k = G.kbin(d.mw)
    w = C.weight(d, u) * G.magw(d.mw_sigma.fillna(0).to_numpy(), b)
    ok = (w > 0) & (k >= 0) & (k < yr.size)
    ok[ok] = d.t.to_numpy()[ok] >= yr[k[ok]]
    n = np.bincount(k[ok], w[ok], minlength=yr.size)
    i = G.kbin(CENTRES)
    return np.where(T[i] > 0, n[i] / np.where(T[i] > 0, T[i], 1), 0.0), T[i], n[i]


def periods(d, u, b, table):
    """Observed N(>= M) per completeness period of the table, for the figures: [(label, magnitudes, rates)]."""
    te = d.attrs["te"]
    tb = sorted(table)
    w = C.weight(d, u) * G.magw(d.mw_sigma.fillna(0).to_numpy(), b)
    out = []
    for (mc, y0), y1 in zip(tb, [y for _, y in tb[1:]] + [te]):
        s = (w > 0) & (d.t.to_numpy() >= y0) & (d.t.to_numpy() < y1) & (d.mw.to_numpy() >= mc - 1e-6)
        m = np.sort(np.unique(np.round(d.mw.to_numpy()[s], 1)))
        if len(m):
            out.append((f"{y0:.0f}–{int(min(y1, te))}, Mw ≥ {mc:g}", m,
                        np.array([w[s & (d.mw.to_numpy() >= x - 1e-6)].sum() for x in m]) / (min(y1, te) - y0)))
    return out


def bulge(fit, fault):
    up = (CENTRES >= MJOIN - 1e-6) & (fault > fit)
    ex = np.where(up, fault - fit, 0.0)
    bins = CENTRES[up]
    txt = "" if not up.any() else f"{bins.min():.1f}–{bins.max():.1f}" + ("" if np.all(np.diff(bins) < 0.15) else " (gaps)")
    return txt, ex


def tables(ft, fc, obs):
    """The join per database, class and shape at the reference magnitudes (join.csv), the step at Mw 6.0 (jump.csv)
    and the background lists (background_mfd.csv). fc: {db: fault_classes}, obs: {cls: observed rates}."""
    rows, jump, mfds = [], [], []
    for db in list(fc) + ["none"]:
        for sh in ("taper", "trunc"):
            for c in C.UNITS:
                fm = fc[db][c][0] if db != "none" else np.zeros(CENTRES.size)
                bg = model_bg(ft[(c, sh)], fm, c)
                mfds += [dict(db=db, shape=sh, cls=c, mag=m, rate=r) for m, r in zip(CENTRES, bg) if r > 0]
    for db in fc:
        for c in C.UNITS + ["all"]:
            cs = list(C.CLASSES) if c == "all" else [c]
            fm = sum(fc[db][k][0] for k in cs)
            fb = sum(fc[db][k][1] for k in cs)
            ob = sum(obs[k] for k in cs)
            for sh in ("taper", "trunc"):
                fit = sum(ft[(k, sh)] for k in cs)
                bg = sum(model_bg(ft[(k, sh)], fc[db][k][0], k) for k in cs)
                if c == "all":
                    ex = sum(bulge(ft[(k, sh)], fc[db][k][0])[1] for k in cs)
                    txt = "; ".join(f"{k}: {bulge(ft[(k, sh)], fc[db][k][0])[0]}" for k in cs if bulge(ft[(k, sh)], fc[db][k][0])[0])
                else:
                    txt, ex = bulge(fit, fm)
                for M in J["ref"]:
                    fb_ = fb[:, CENTRES >= M - 1e-6].sum(axis=1)
                    rows.append(dict(db=db, cls=c, shape=sh, M=M, fit=nge(fit, M), observed=nge(ob, M), faults=nge(fm, M),
                                     faults_lo=fb_.min(), faults_hi=fb_.max(), background=nge(bg, M), total=nge(bg + fm, M),
                                     ratio=nge(bg + fm, M) / nge(fit, M), bulge_bins=txt, bulge_N=nge(ex, M),
                                     bulge_mo=mom(np.where(CENTRES >= M - 1e-6, ex, 0.0)),
                                     fit_mo=mom(np.where(CENTRES >= M - 1e-6, fit, 0.0))))
                i5, i6 = np.argmin(np.abs(CENTRES - (MJOIN - C.DM))), np.argmin(np.abs(CENTRES - MJOIN))
                jump.append(dict(db=db, cls=c, shape=sh, fit59=fit[i5], fit60=fit[i6], bg59=bg[i5], bg60=bg[i6],
                                 faults60=fm[i6], total60=bg[i6] + fm[i6], step=(bg[i6] + fm[i6]) / bg[i5] if bg[i5] > 0 else np.nan))
    return pd.DataFrame(rows), pd.DataFrame(jump), pd.DataFrame(mfds)


def xyz(lon, lat):
    lo, la = np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float))
    return 6371.0 * np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


def dense(tr, step=1.0):
    """Points along a trace at most step km apart with the length each stands for."""
    t = np.asarray(tr, float)
    pts, w = [], []
    for (x0, y0), (x1, y1) in zip(t[:-1], t[1:]):
        d = float(np.linalg.norm(xyz([x0], [y0]) - xyz([x1], [y1])))
        n = max(int(np.ceil(d / step)), 1)
        u = (np.arange(n) + 0.5) / n
        pts.append(np.c_[x0 + u * (x1 - x0), y0 + u * (y1 - y0)])
        w.append(np.full(n, d / n))
    return np.vstack(pts), np.concatenate(w)


def trees(srcs):
    """One point tree per source trace, {db: [cKDTree]}."""
    return {db: [cKDTree(xyz(*dense(t, 0.5)[0].T)) for t in s.trace] for db, s in srcs.items()}


def near_events(d, srcs, mlow=6.0):
    """Events of Mw >= mlow with a crustal weight within near_event_km of a fault trace of a database: the nearest
    fault of each database and its distance."""
    d = C.crustal(d[d.mw >= mlow - 1e-6])
    w = d[C.WCOLS]
    d = d.assign(cls=w.idxmax(axis=1).str[2:], w_crustal=w.sum(axis=1))
    tr = trees(srcs)
    rows = []
    for e in d.itertuples():
        o = dict(event_id=e.event_id, year=int(e.time[:4]), date=e.time[:10], mw=e.mw, cls=e.cls, w_crustal=e.w_crustal, lon=e.lon, lat=e.lat)
        hit = False
        p = xyz([e.lon], [e.lat])
        for db, s in srcs.items():
            dd = np.array([t.query(p)[0][0] for t in tr[db]])
            j = int(np.argmin(dd))
            o[f"fault_{db}"], o[f"km_{db}"] = s.name.iloc[j], float(dd[j])
            hit |= dd[j] <= J["near_event_km"]
        o["near"] = hit
        rows.append(o)
    return pd.DataFrame(rows).sort_values("mw", ascending=False)


def large_events(d, srcs):
    """Crustal events of Mw >= large.m: the nearest fault and distance per database, and the class Mmax (largest
    event of class weight >= w_min + pad) with and without the events within near_km of a trace (report only)."""
    L = CK["large"]
    t = near_events(d, srcs, L["m"])
    t["near"] = t[[f"km_{db}" for db in srcs]].min(axis=1) <= L["near_km"]
    mm = []
    for c in C.CLASSES:
        x = t[(t.cls == c) & (t.w_crustal >= L["w_min"])].sort_values("mw", ascending=False)
        y = x[~x.near]
        mm.append(dict(cls=c, mmax=x.mw.max() + C.FT["pad"] if len(x) else np.nan, event=x.iloc[0].date if len(x) else "",
                       mmax_without_near=(y.mw.max() + C.FT["pad"]) if len(y) else np.nan,
                       event_without=y.iloc[0].date if len(y) else "", near_dropped=int(x.near.sum())))
    return t, pd.DataFrame(mm)


def fault_points(s, n6):
    """Points along the traces of the sources (1 km) with their share of the source N(>= 6)."""
    pts, val = [], []
    for t, n in zip(s.trace, n6):
        p, w = dense(t, 1.0)
        pts.append(p)
        val.append(n * w / w.sum())
    return np.vstack(pts), np.concatenate(val)


def cities(fcs, ft, pat, pts):
    """Per city and database: fault N(>= 6) within near_city_km (the share of each trace inside), background N(>= 6)
    there (reference pattern) and the fault share."""
    from .smooth import hav
    rows = []
    for city, (lon, lat) in C.cities().items():
        d = hav(pat.lon.to_numpy(), pat.lat.to_numpy(), lon, lat) <= J["near_city_km"]
        o = dict(city=city)
        for db in list(fcs) + ["none"]:
            bg = 0.0
            for c in C.CLASSES:
                fm = fcs[db][c][0] if db != "none" else np.zeros(CENTRES.size)
                bg += pat[c].to_numpy()[d].sum() * nge(background(ft[(c, "taper")], fm), 6.0)
            o[f"bg_{db}"] = bg
            if db != "none":
                p, v = pts[db]
                fl = float(v[hav(p[:, 0], p[:, 1], lon, lat) <= J["near_city_km"]].sum())
                o[f"faults_{db}"], o[f"share_{db}"], o[f"total_{db}"] = fl, fl / (fl + bg) if fl + bg > 0 else np.nan, fl + bg
        rows.append(o)
    return pd.DataFrame(rows)


def count_test(d, c, fit, fb, b, table):
    """Fault count test of a unit: the events of Mw in each band the model expects inside the completeness table
    (faults of the branch plus the background after the join, rates times the observation time of each bin) against
    the weighted count observed there; per branch the Poisson probability of observing that few; the weight of the
    branches that pass; the effective psi that would match the count (the branch mean stands for the reference psi).
    fb: branch fault rates (branches, CENTRES)."""
    n, T, cnt = observed(d, c, b, table)
    rows, brs = [], []
    fm = F.W @ fb
    bg = background(fit, fm)
    for lo, hi in CK["bands"]:
        s = (CENTRES >= lo - 1e-6) & (CENTRES <= hi + 1e-6)
        obs = float(cnt[s].sum())
        e = ((fb[:, s] + bg[s]) * T[s]).sum(axis=1)
        p = stats.poisson.cdf(np.round(obs), e)
        ef, eb = float((F.W @ fb[:, s] * T[s]).sum()), float((bg[s] * T[s]).sum())
        rows.append(dict(cls=c, band=f"{lo:.1f}–{hi:.1f}" if hi < 9 else f"≥ {lo:.1f}", observed=obs,
                         fit=float((fit[s] * T[s]).sum()), expected=float(F.W @ e), faults=ef, background=eb,
                         exp_lo=float(e.min()), exp_hi=float(e.max()), p_mean=float(stats.poisson.cdf(np.round(obs), F.W @ e)),
                         weight_pass=float(F.W[p >= CK["p_pass"]].sum()), psi_eff=max(obs - eb, 0) / ef * C.MODEL["reference"]["psi"] if ef > 0 else np.nan))
        if lo == MJOIN and hi > 9:
            brs += [dict(cls=c, psi=ps, thickness="class", shape=k, weight=F.W[j], expected=e[j], p=p[j]) for j, (ps, z, k) in enumerate(F.BR)]
    return pd.DataFrame(rows), pd.DataFrame(brs)


def hist_checks(d, c, tot, fit, b, bg=None):
    """Expected against observed counts of a unit for the fault + background MFD `tot` (faults on CENTRES): Mw >= 6
    inside the fit table and the historical windows of Mw >= 7 and 7.5 (out of the fit). `bg` the joined background
    when it is not the join of `fit` and `tot` (the cut LOFS region)."""
    tb = C.tables()["fit"]
    n, T, cnt = observed(d, c, b, tb)
    bg = background(fit, tot) if bg is None else bg
    r = tot + bg
    s6 = CENTRES >= 5.95
    o6, e6 = float(cnt[s6].sum()), float((r[s6] * T[s6]).sum())
    out = dict(obs6=o6, exp6=e6, p6=float(stats.poisson.cdf(round(o6), e6)), bg_N6=nge(bg, 6.0), bg_N7=nge(bg, 7.0),
               fit_N6=nge(fit, 6.0), fit_N7=nge(fit, 7.0), faults_N6=nge(tot, 6.0), faults_N7=nge(tot, 7.0),
               share6=nge(tot, 6.0) / max(nge(fit, 6.0), 1e-12), mmax_faults=float(CENTRES[tot > 0].max()) if (tot > 0).any() else np.nan)
    for M, y in CK["hist"]:
        o = C.hist_count(d, c, b, M, y)
        e = float(r[CENTRES >= M - 0.05].sum() * (d.attrs["te"] - y))
        out[f"obs{M:g}_hist"], out[f"exp{M:g}_hist"], out[f"p{M:g}_hist"] = o, e, float(1 - stats.poisson.cdf(round(o) - 1, e))
    return out
