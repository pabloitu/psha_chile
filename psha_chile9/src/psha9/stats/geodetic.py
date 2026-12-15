"""STATS_06: moment rates of the interface fits against the plate budget chi mu A v, and the moment-constrained model
built as parameters per unit and chi, ported from psha_chile8 model/interface/geo_alt, geo_b, geo_cml and drafts/geodetic.

The moment-constrained model, rule H (Pablo, 23 Nov), on the tapered fit and its cluster-bootstrap replicates: a and b
kept, the corner raised until the line releases the budget (rong_2014 eq. 7, from kagan_2002_b), capped at the larger of
the fitted corner and the magnitude whose median rupture fills the unit, by the bilinear area relation of Allen and
Hayes (allen_hayes_2017 p. 1245, Table 2; DECISIONS item 32), the corner alone where no magnitude fills it; where the
cap binds, the rest of the budget goes into a characteristic Gaussian on the cap, sigma the scatter of the magnitude in
that relation, cut at +-2 sigma (the shape of the GEM hybrid, pagani_etal_2021 p. 230; oq-mbtk get_dt_gaussian). The
list ends at the larger of Mmax and the Gaussian.
Every list runs from Mw 5.0 (bin centre) in 0.1 bins to Mmax, the tapered tail lumped into the last bin (D-STA-11),
moment 10^(1.5 m + 9.05) at the bin centre.

Usage: python -m psha9.stats.geodetic
"""
import datetime
import json
import shutil
from multiprocessing import Pool

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
import yaml
from scipy.optimize import brentq
from scipy.stats import poisson, truncnorm

from . import extend as E
from . import figs as FG
from . import gr as G
from . import run as R

ROOT, S, F = R.ROOT, R.S, R.F
X = S["geodetic"]
DM = G.DM
COL = {"seismic": "0.15", "H": "#8172b3"}
NAMES = {"seismic": "Seismic fit", "H": "H, capped corner and characteristic Gaussian"}


def cum(f, x):
    """N(>= x) at the edges x; b, rate and corner may be arrays of shape (n, 1) (bootstrap replicates). For H (scalar
    fits) the sum of its list above x."""
    if "char" in f:
        c, n = mlist(f)
        return np.array([n[c > e].sum() for e in np.ravel(x)]).reshape(np.shape(x))
    b, lo = f["b"], f["m_lo"]
    s = 10 ** (-b * (x - lo))
    if f["shape"] == "trunc":
        c = 10 ** (-b * (f["mmax"] - lo))
        return f["rate"] * np.clip((s - c) / (1 - c), 0, None)
    return f["rate"] * s * np.exp((G.moment(lo) - G.moment(x)) / G.moment(f["corner"]))


def mlist(f, top=None):
    """Bin centres from Mw 5.0 to top (default Mmax) and the yearly rate in each; the tapered tail goes into the last
    bin, the truncated line ends at Mmax."""
    top = f.get("top", round(f["mmax"] - DM / 2, 1)) if top is None else top
    c = np.round(np.arange(F["floor"], top + 1e-6, DM), 1)
    g = {k: v for k, v in f.items() if k != "char"}
    N = cum(g, c - DM / 2)
    n = N[..., :-1] - N[..., 1:]
    last = N[..., -1:] if f["shape"] == "taper" else N[..., -1:] - cum(g, c[-1:] + DM / 2)
    n = np.concatenate([n, last], -1)
    if f.get("char"):
        n = n + f["char"] * gauss(c, f["cap_m"])
    return c, n


def gauss(c, mu):
    """Weights of the characteristic Gaussian on the bin centres c, summing to 1."""
    sd, k = X["mw_area"]["sigma"], X["mw_area"]["cut"]
    w = truncnorm.pdf(c, -k, k, loc=mu, scale=sd) * (np.abs(c - mu) <= k * sd + 1e-9)
    return w / w.sum()


def mdot(f, top=None):
    """Seismic moment rate of a fit, N m per year (one per replicate for array parameters)."""
    c, n = mlist(f, top)
    return (n * G.moment(c)).sum(-1)


def budget(area_km2, chi, v=X["v"]):
    return chi * X["mu"] * area_km2 * 1e6 * v


def construct(f, g, fill):
    """Rule H of a single tapered fit (scalar parameters) for the budget g, `fill` the magnitude whose rupture fills
    the unit (nan where none does: the cap is the corner); None where the budget cannot be met."""
    cap = f["corner"] if np.isnan(fill) else max(fill, f["corner"])
    k = X["mw_area"]["cut"] * X["mw_area"]["sigma"]
    top = max(round(f["mmax"] - DM / 2, 1), round(np.floor((cap + k) / DM + 1e-9) * DM, 1))
    h = lambda c: mdot(dict(f, corner=c), top) - g
    base = dict(f, top=top, cap_m=cap, char=0.0)
    if h(cap) >= 0:
        return dict(base, corner=brentq(h, f["corner"] - 1.0, cap)) if h(f["corner"] - 1.0) < 0 else None
    c = np.round(np.arange(F["floor"], top + 1e-6, DM), 1)
    return dict(base, corner=cap, char=float(-h(cap) / (gauss(c, cap) * G.moment(c)).sum()))


def replicates(f):
    """The bootstrap replicates of a fit as scalar fits, the corner of the tapered line by the Kagan rule on each b."""
    ok = np.isfinite(f["bb"]) & np.isfinite(f["rr"])
    base = {k: f[k] for k in ("shape", "m_lo", "mmax")}
    return [dict(base, b=b, rate=r, corner=float(G.kagan_corner(f["mmax"], b)) if f["shape"] == "taper" else None)
            for b, r in zip(f["bb"][ok], f["rr"][ok])]


def scalar(f):
    return {k: f[k] for k in ("shape", "b", "rate", "m_lo", "mmax", "corner")}


def fit_all(a):
    """Fits of the interface units on one catalogue, pad and shape, with the cluster bootstrap (`alone`: each event its
    own cluster; not used by the run, kept for figures/stats/geodetic_gem.py)."""
    name, pad, shape, nboot, alone = a
    d = E.declustered(D, E.keep(D, DEC, name))
    if alone:
        d = d.assign(cl=np.arange(len(d)))
    tops = {u: R.top(D, u, pad) for u in X["units"]}
    out = {}
    for u in X["units"]:
        f = R.fit(d, u, U[u], TE, TT, shape, out, nboot=nboot, tops=tops)
        out[u] = {k: v for k, v in f.items() if k not in ("w", "k", "cl")} | {"phi5": G.dispersion(f, F["floor"])}
    return (name, pad, shape, alone), out


def area(dat):
    """Areas, km2, per unit and bottom: the map area of the footprint (DATA) and, with `area: surface`, the fault
    surface (each Slab2 node inside the footprint counts 1 / cos(dip)). Returns the areas used, the map areas and the
    surface factors."""
    s = pd.read_csv(ROOT / X["slab2_dip"], header=None, names=["lon", "lat", "dip"]).dropna()
    lon, lat = np.where(s.lon > 180, s.lon - 360, s.lon), s.lat.to_numpy()
    w, k = np.cos(np.radians(lat)), 1 / np.cos(np.radians(s.dip.to_numpy()))
    A, M, K = {}, {}, {}
    for g in json.loads((dat / "interface_footprints.geojson").read_text())["features"]:
        key = (g["properties"]["segment"].replace("margin", "interface"), g["properties"]["bottom"])
        i = shapely.contains_xy(shapely.geometry.shape(g["geometry"]), lon, lat)
        M[key], K[key] = g["properties"]["area_km2"], float((w[i] * k[i]).sum() / w[i].sum())
        A[key] = M[key] * (K[key] if X["area"] == "surface" else 1.0)
    return A, M, K


def plane(cat, dat):
    """The Antarctic plane: the plane of the catalogue's Antarctic class where it has one (D-CLS-14), built with the
    functions, edge count and step of DATA, else the plane of DATA. Returns its edges and its surface (km2, as
    triangles)."""
    c = yaml.safe_load((cat / "run.yaml").read_text())["settings"]["interface"]["antarctic"].get("plane")
    if c:
        from ..data_processing.build import plane as edges, trench
        a = yaml.safe_load((dat / "run.yaml").read_text())
        q = a["settings"]["interface"]["antarctic"]
        pb = json.loads((ROOT / a["reads"]["pb2002"]).read_text())
        g = edges(trench(pb, q["name"], c["lat_north"], q["step"]), c["dip"], c["z0"], c["z0"], c["bottom"], q["n"])
        e = pd.DataFrame([dict(edge=i, lon=x, lat=y, depth=z) for i, v in enumerate(g) for x, y, z in v]).round(4)
    else:
        e = pd.read_csv(dat / "antarctic_plane_edges.csv")
    xyz = lambda q: np.c_[(6371 - q.depth) * np.cos(np.radians(q.lat)) * np.cos(np.radians(q.lon)),
                          (6371 - q.depth) * np.cos(np.radians(q.lat)) * np.sin(np.radians(q.lon)), (6371 - q.depth) * np.sin(np.radians(q.lat))]
    P = [xyz(q) for _, q in e.groupby("edge")]
    s = 0.0
    for p, q in zip(P, P[1:]):
        for i in range(len(p) - 1):
            s += np.linalg.norm(np.cross(p[i + 1] - p[i], q[i] - p[i])) / 2 + np.linalg.norm(np.cross(q[i + 1] - q[i], p[i + 1] - q[i])) / 2
    return e, s


def plate_rate(tr):
    """AN relative to SA from the PB2002 poles (Pacific frame) along the trench: speed and its trench-normal part, m/yr."""
    P = X["antarctic"]["poles"]
    w = lambda la, lo, r: np.radians(r) / 1e6 * np.array([np.cos(np.radians(la)) * np.cos(np.radians(lo)),
                                                         np.cos(np.radians(la)) * np.sin(np.radians(lo)), np.sin(np.radians(la))])
    om = w(*P["AN"]) - w(*P["SA"])
    la, lo = np.radians(tr.lat.to_numpy()), np.radians(tr.lon.to_numpy())
    r = 6.371e6 * np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]
    v = np.cross(om, r)
    east, north = np.c_[-np.sin(lo), np.cos(lo), 0 * lo], np.c_[-np.sin(la) * np.cos(lo), -np.sin(la) * np.sin(lo), np.cos(la)]
    ve, vn = (v * east).sum(1), (v * north).sum(1)
    de, dn = np.gradient(tr.lon.to_numpy()) * np.cos(la), np.gradient(tr.lat.to_numpy())
    nrm = np.c_[dn, -de] / np.hypot(de, dn)[:, None]
    return float(np.hypot(ve, vn).mean()), float(np.abs(ve * nrm[:, 0] + vn * nrm[:, 1]).mean())


def stats_of(f, reps, M=(5.0, 6.0, 7.0, 8.0, 9.0)):
    o = {f"N{m:g}": float(cum(f, m - DM / 2)) for m in M}
    for m in M:
        q = np.array([float(cum(r, m - DM / 2)) for r in reps if r is not None])
        o[f"N{m:g}_lo"], o[f"N{m:g}_hi"] = np.percentile(q, [5, 95]) if q.size else (np.nan, np.nan)
    o["T9"] = 1 / o["N9"] if f["mmax"] > 9.0 else np.inf
    return o


def moment_rates(Fx, A):
    rows = []
    for (name, pad, shape, alone), fx in Fx.items():
        if alone:
            continue
        for u, f in fx.items():
            reps = replicates(f)
            md = mdot(scalar(f))
            mb = np.array([mdot(r) for r in reps])
            t9 = 1 / np.array([float(cum(r, 9.0 - DM / 2)) for r in reps])
            for bot in X["bottoms"]:
                for chi in X["chi"]:
                    g = budget(A[(u, bot)], chi)
                    rows.append(dict(catalogue=name, unit=u, shape=shape, pad=pad, mmax=round(f["mmax"] - DM / 2, 1), corner=f["corner"], b=f["b"],
                                     rate_mlo=f["rate"], mdot=md, mdot_lo=np.percentile(mb, 5), mdot_hi=np.percentile(mb, 95), bottom=bot,
                                     area_km2=A[(u, bot)], chi=chi, budget=g, ratio=md / g, ratio_lo=np.percentile(mb, 5) / g,
                                     ratio_hi=np.percentile(mb, 95) / g, chi_seis=md / budget(A[(u, bot)], 1.0), p_reach=float((mb >= g).mean()),
                                     T9=1 / float(cum(scalar(f), 9.0 - DM / 2)) if f["mmax"] > 9.0 else np.inf,
                                     T9_lo=np.percentile(t9, 5) if f["mmax"] > 9.0 else np.inf,
                                     T9_hi=np.percentile(t9, 95) if f["mmax"] > 9.0 else np.inf))
    return pd.DataFrame(rows)


def record(c, f, y0, top=None, M=(7.5, 8.5, 9.0)):
    """Events at or above M in the record (weighted count) against the count the list expects over each bin's complete
    years (7.5 from 1830, 8.5 from 1550, D-STA-03; bins above the table from y0), with the Poisson probabilities of as
    few and as many."""
    o = {}
    cc, r = mlist(c, top)
    gc = np.round(G.centres(), 1)
    T = np.array([f["T"][np.nonzero(np.isclose(gc, q))[0][0]] if np.isclose(gc, q).any() else 0.0 for q in cc])
    T[(T == 0) & (cc > 7.0)] = TE - y0
    for m in M:
        n = float(f["cnt"][G.centres() > m - DM / 2 + 1e-6].sum())
        e = float((r * T)[cc > m - DM / 2 + 1e-6].sum())
        o |= {f"n{m * 10:.0f}_obs": n, f"n{m * 10:.0f}_exp": e, f"p{m * 10:.0f}_fewer": poisson.cdf(round(n), e),
              f"p{m * 10:.0f}_more": poisson.sf(round(n) - 1, e)}
    return o


def geodetic(fx, A, name, bottoms=None):
    """Rows of fits_geodetic per unit: the seismic fit and, for the tapered shape, rule H per bottom and chi with the
    bootstrap band and the share of cluster replicates that reach the budget. Returns the rows and the central and
    replicate fits of the reference bottom (for the figures)."""
    rows, keep = [], {}
    for u, f in fx.items():
        s = scalar(f)
        reps = replicates(f)
        md, mb = mdot(s), np.array([mdot(r) for r in reps])
        y0 = min(y for _, y in R.table_of(U[u], TT))
        fill = R.m_fill(A[(u, X["bottom"])], X["mw_area"]["msr"])
        keep[u] = {"seismic": (s, reps)}
        rows.append(dict(catalogue=name, unit=u, construction="seismic", bottom=np.nan, chi=np.nan, budget=np.nan, shape=s["shape"], b=s["b"],
                         rate_mlo=s["rate"], m_lo=s["m_lo"], mmax=round(s["mmax"] - DM / 2, 1), list_end=round(s["mmax"] - DM / 2, 1),
                         corner=s["corner"], mdot=md, m_fill=fill, **stats_of(s, reps), **record(s, f, y0)))
        if s["shape"] != "taper":
            continue
        for bot in bottoms or X["bottoms"]:
            for chi in X["chi"]:
                g = budget(A[(u, bot)], chi)
                c = construct(s, g, fill)
                if c is None:
                    rows.append(dict(catalogue=name, unit=u, construction="H", bottom=bot, chi=chi, budget=g, shape=s["shape"], m_fill=fill))
                    continue
                ref = bot == X["bottom"]
                rc = [construct(r, g, fill) for r in reps] if ref else []
                if ref and chi == 0.8:
                    keep[u]["H"] = (c, rc)
                rows.append(dict(catalogue=name, unit=u, construction="H", bottom=bot, chi=chi, budget=g, shape=c["shape"], b=c["b"],
                                 rate_mlo=c["rate"], m_lo=c["m_lo"], mmax=round(c["mmax"] - DM / 2, 1), list_end=round(c["mmax"] - DM / 2, 1),
                                 corner=c["corner"], mdot=mdot(c, c["top"]), m_fill=fill, p_reach=float((mb >= g).mean()),
                                 unreachable=sum(r is None for r in rc) if ref else np.nan, cap=c["cap_m"],
                                 char=c["char"], T_char=1 / c["char"] if c["char"] else np.inf,
                                 char_lo=np.percentile([r["char"] for r in rc if r], 5) if rc else np.nan,
                                 char_hi=np.percentile([r["char"] for r in rc if r], 95) if rc else np.nan,
                                 **record(c, f, y0, c["top"]),
                                 b_lo=np.percentile([r["b"] for r in rc if r], 5) if rc else np.nan,
                                 b_hi=np.percentile([r["b"] for r in rc if r], 95) if rc else np.nan,
                                 corner_lo=np.percentile([r["corner"] for r in rc if r], 5) if rc else np.nan,
                                 corner_hi=np.percentile([r["corner"] for r in rc if r], 95) if rc else np.nan,
                                 **stats_of(c, rc if rc else [c])))
    return pd.DataFrame(rows), keep


def footprint(ed):
    """Surface footprint of the Antarctic plane from its edges (trench to bottom): the strips between consecutive
    edges, merged, so the folds of the deeper edges count once."""
    P = [q[["lon", "lat"]].to_numpy() for _, q in ed.groupby("edge")]
    return shapely.union_all([shapely.make_valid(shapely.Polygon([p[i], p[i + 1], q[i + 1], q[i]])) for p, q in zip(P, P[1:]) for i in range(len(p) - 1)])


def footprint_events(d, fp, K):
    """The events of the coupling rule of the Antarctic plane (DECISIONS 13 Dec, item 17): every event of Mw >= K.mw
    with its epicentre in the footprint fp, whatever its class, each as one event; `counted_<year>` for each first
    year of K.since. An event of K.exclude (a published mechanism rules out the interface) is listed and not counted."""
    ex = {q["event_id"]: q["reason"] for q in K.get("exclude", [])}
    s = (d.mw >= K["mw"] - 1e-6) & (d.t >= min(K["since"])) & (shapely.contains_xy(fp, d.lon.to_numpy(), d.lat.to_numpy()) | d.event_id.isin(ex))
    e = d.loc[s, [c for c in ("event_id", "time", "t", "lon", "lat", "depth", "mw", "w_interface", "sub_interface", "w_inslab", "w_crustal") if c in d]].copy()
    e["inside"] = shapely.contains_xy(fp, e.lon.to_numpy(), e.lat.to_numpy())
    e["excluded"] = e.event_id.map(ex).fillna("")
    for y in K["since"]:
        e[f"counted_{y}"] = e.inside & (e.excluded == "") & (e.t >= y)
    return e.reset_index(drop=True)


def antarctic(x, A_an, v, ev=None):
    """The Antarctic interface for the seismic rows of `b_from`: b of that row, Mmax 8.5, the corner by the Kagan
    rule, the rate at Mw 5.0 set by chi mu A v (D-IF-10). With the counts for its coupling: the events of
    `footprint_events` (columns footprint<mw>_<year>, the count of the rule since 13 Dec) and, for the record, the
    events of the Antarctic class since `count.since` (weighted and their number). The plane has a budget and no
    rule H: its coupling is the column chi_an, the column chi stays empty."""
    P = X["antarctic"]
    K = P["count"]
    e = D[(D.sub_interface == "antarctic_interface") & (D.w_interface > 0) & (D.t >= K["since"])]
    obs = {f"obs{m:g}_{K['since']}": float(e.w_interface[e.mw >= m - 1e-6].sum()) for m in K["mw"]} | \
          {f"events{m:g}_{K['since']}": int((e.mw >= m - 1e-6).sum()) for m in K["mw"]}
    if ev is not None:
        obs |= {f"footprint{K['footprint']['mw']:g}_{y}": int(ev[f"counted_{y}"].sum()) for y in K["footprint"]["since"]}
    rows = []
    g = budget(A_an, P["chi"], P["v"])
    for r in x[(x.unit == P["b_from"]) & (x.construction == "seismic")].itertuples():
        if not np.isfinite(r.b):
            continue
        mx = P["mmax"] + DM / 2
        f = dict(shape=r.shape, b=r.b, rate=1.0, m_lo=r.m_lo, mmax=mx, corner=float(G.kagan_corner(mx, r.b)) if r.shape == "taper" else None)
        f["rate"] = g / mdot(f)
        rows.append(dict(catalogue=r.catalogue, unit="antarctic", construction=r.construction, bottom=X["bottom"], chi=np.nan, budget=g,
                         shape=r.shape, b=r.b, rate_mlo=f["rate"], m_lo=r.m_lo, mmax=P["mmax"], list_end=P["mmax"], corner=f["corner"],
                         mdot=g, area_km2=A_an, v=P["v"], v_pb2002=v[0], vn_pb2002=v[1], chi_an=P["chi"],
                         **{f"N{m:g}": float(cum(f, m - DM / 2)) for m in (5.0, 6.0, 7.0, 8.0)}, **obs))
    return pd.DataFrame(rows)


def observed(f):
    use = f["T"] > 0
    r = np.where(use, f["cnt"] / np.where(use, f["T"], 1), 0.0)
    cu = np.cumsum(r[::-1])[::-1]
    k = use & (f["cnt"] > 0)
    return G.centres()[k], cu[k]


def fig_hybrid(out, keep, fx, chi=0.8):
    """MFD of the chosen rule H against the seismic fit per unit with the 95 % cluster-bootstrap bands, the cap and the
    observed rates; the last panel the margin against the seven segments summed."""
    us = FG.SEGS
    fig, ax = plt.subplots(3, 3, figsize=(6.9, 6.0), sharex=True, sharey=True)
    xx = np.round(np.arange(5.0, 10.0, DM), 1) - DM / 2
    tot = {}
    for a, u in zip(ax.ravel(), us):
        for k in ("seismic", "H"):
            c, rc = keep[u][k]
            rc = [r for r in rc if r is not None]
            q = np.array([cum(r, xx) for r in rc])
            lo, hi = np.percentile(q, [2.5, 97.5], axis=0)
            y = cum(c, xx)
            tot[(u, k)] = y
            ok = lambda z: np.where(z > 0, z, np.nan)
            a.fill_between(xx, ok(lo), ok(hi), color=COL[k], alpha=0.16, lw=0, step="post")
            a.step(xx, ok(y), where="post", color=COL[k], lw=0.9)
        c = keep[u]["H"][0]
        a.axvline(c["cap_m"], color=COL["H"], lw=0.5, ls=(0, (2, 2)))
        mo, o = observed(fx[u])
        a.plot(mo - DM / 2, o, "o", ms=2.4, color=FG.color(U[u]), mec="white", mew=0.3, zorder=4)
        nm = U[u]["name"]
        tb = f"characteristic every {1 / c['char']:.0f} yr" if c["char"] else "no characteristic part"
        a.text(0.96, 0.96, f"{nm[0].upper() + nm[1:]}\ncap {c['cap_m']:.2f}, {tb}", transform=a.transAxes, ha="right", va="top", fontsize=5.5)
    a = ax.ravel()[-1]
    for k, ls in (("seismic", "-"), ("H", "-")):
        z = lambda v: np.where(v > 0, v, np.nan)
        a.step(xx, z(tot[("interface", k)]), where="post", color=COL[k], lw=0.9)
        a.step(xx, z(sum(tot[(u, k)] for u in us if u != "interface")), where="post", color=COL[k], lw=0.9, ls=(0, (3, 1.5)))
    a.text(0.96, 0.96, "Margin (solid) against\nseven segments summed (dashed)", transform=a.transAxes, ha="right", va="top", fontsize=5.5)
    ax[0, 0].set(yscale="log", ylim=(1e-4, 100), xlim=(4.9, 10.0))
    for a in ax[:, 0]:
        a.set_ylabel("Annual rate at and above $M_\\mathrm{w}$")
    for a in ax[-1]:
        a.set_xlabel("$M_\\mathrm{w}$")
    h = [plt.Line2D([], [], color=COL[k]) for k in ("seismic", "H")] + [plt.Line2D([], [], color=COL["H"], lw=0.5, ls=(0, (2, 2))),
         plt.Line2D([], [], ls="", marker="o", ms=2.6, color=FG.color(U["interface"]), mec="white")]
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.legend(h, [NAMES["seismic"], NAMES["H"] + f", $\\chi$ {chi}", "Cap", "Observed"], loc="lower center", ncol=4, frameon=False, fontsize=6)
    FG.save(fig, out / f"geodetic_H_mfd_chi{chi * 10:02.0f}.png")


def fig_ratio(out, mr, x):
    """Seismic moment rate over mu A v per unit (the seismic coupling the fit implies), every pad, shape and catalogue,
    against chi 0.7-0.9; the fitted corner and Mmax against the magnitude that fills the unit (the cap of rule H is the
    larger of that magnitude and the corner)."""
    us = FG.SEGS
    yy = np.arange(len(us))[::-1]
    fig, ax = plt.subplots(1, 2, figsize=(6.9, 2.6), sharey=True)
    q = mr[(mr.bottom == X["bottom"]) & (mr.chi == 0.8)]
    ax[0].axvspan(0.7, 0.9, color="0.6", alpha=0.25, lw=0)
    sty = {("full", "taper"): ("o", "0.15", 0), ("full", "trunc"): ("s", "0.5", 0.12), ("nn", "taper"): ("o", "#dd8452", -0.12),
           ("nn", "trunc"): ("s", "#f0b27a", -0.24)}
    for (cat, sh), (mk, col, dy) in sty.items():
        for p in S["extend"]["pads"]:
            z = q[(q.catalogue == cat) & (q["shape"] == sh) & (q.pad == p)].set_index("unit").loc[us]
            if p == F["pad"]:
                ax[0].errorbar(z.chi_seis, yy + dy, xerr=[z.chi_seis - z.ratio_lo * 0.8, z.ratio_hi * 0.8 - z.chi_seis], fmt=mk, color=col, ms=3,
                               lw=0.6, label=f"{'Full' if cat == 'full' else 'Nearest neighbour'}, {'tapered' if sh == 'taper' else 'truncated'}")
            else:
                ax[0].plot(z.chi_seis, yy + dy, mk, mfc="none", mec=col, ms=3, alpha=0.8)
    ax[0].set(xscale="log", xlabel="Seismic moment rate / $\\mu A v$")
    ax[0].set_xticks([0.1, 0.2, 0.5, 1, 2], ["0.1", "0.2", "0.5", "1", "2"])
    s = x[(x.catalogue == "full") & (x.construction == "seismic") & (x["shape"] == "taper")].set_index("unit").loc[us]
    ax[1].plot(s.corner, yy, "o", color=COL["seismic"], ms=3, label="Fitted corner")
    ax[1].plot(s.m_fill, yy, "|", color="k", ms=7, label="Rupture fills the unit")
    ax[1].plot(s.mmax, yy, "x", color="0.4", ms=4, label="$M_\\mathrm{max}$")
    ax[1].set_xlabel("$M_\\mathrm{w}$")
    ax[0].set_yticks(yy, [U[u]["name"][0].upper() + U[u]["name"][1:] for u in us])
    for a in ax:
        a.legend(frameon=False, fontsize=5, loc="lower right" if a is not ax[0] else "upper right")
    fig.tight_layout()
    FG.save(fig, out / "moment_ratio.png")


def setup(base):
    global D, DEC, U, TE, TT
    _, cat, dat, U, D, TE, TT, DEC = E.setup(base)
    return cat, dat


def main():
    base, out = (ROOT / "runs" / "stats" / X[k] for k in ("base", "run"))
    same = base == out
    if (out / ("fits_geodetic.csv" if same else "run.yaml")).exists():
        raise SystemExit(f"{out} exists; a run is never edited")
    cat, dat = setup(base)
    if not same:
        shutil.copytree(base, out, ignore=shutil.ignore_patterns("run.yaml"), dirs_exist_ok=True)
    jobs = [(c, p, sh, F["nboot"], False) for c in X["catalogues"] for p in S["extend"]["pads"] for sh in F["shapes"]]
    with Pool(min(len(jobs), S["procs"])) as p:
        Fx = dict(p.map(fit_all, jobs))
    A, Am, Ak = area(dat)
    print({k: (Am[k], round(Ak[k], 4), round(A[k])) for k in A})
    ed, A_an = plane(cat, dat)
    ed.to_csv(out / "antarctic_plane_edges.csv", index=False)
    v = plate_rate(ed[ed.edge == 0])
    print(f"Antarctic plane {A_an:.0f} km2; PB2002 AN-SA {v[0] * 100:.2f} cm/yr, trench-normal {v[1] * 100:.2f} cm/yr")
    mr = moment_rates(Fx, A)
    mr.round(6).to_csv(out / "moment_rates.csv", index=False)
    xs, K = [], {}
    for sh in F["shapes"]:
        x, keep = geodetic(Fx[("full", F["pad"], sh, False)], A, "full")
        xs.append(x)
        K[sh] = keep
    x = pd.concat(xs, ignore_index=True)
    ev = footprint_events(D, footprint(ed), X["antarctic"]["count"]["footprint"])
    ev.to_csv(out / "antarctic_events.csv", index=False)
    print("Antarctic footprint events:\n", ev.to_string(index=False))
    x = pd.concat([x, antarctic(x, A_an, v, ev)], ignore_index=True)
    x.round(6).to_csv(out / "fits_geodetic.csv", index=False)
    pd.set_option("display.width", 300, "display.max_columns", 40)
    q = mr[(mr.bottom == X["bottom"]) & (mr.chi == 0.8)]
    print(q[["catalogue", "unit", "shape", "pad", "mmax", "b", "chi_seis", "ratio", "ratio_lo", "ratio_hi", "p_reach", "T9", "T9_lo", "T9_hi"]].round(3).to_string(index=False))
    print(x[(x.chi.isna()) | ((x.chi == 0.8) & (x.bottom == X["bottom"]))][["unit", "construction", "shape", "b", "b_lo", "b_hi", "rate_mlo", "corner", "corner_lo",
          "corner_hi", "m_fill", "N6", "N7", "N8", "T9", "p_reach", "unreachable"]].round(3).to_string(index=False))
    FG.rc()
    fig_hybrid(out / "figs", K["taper"], Fx[("full", F["pad"], "taper", False)])
    fig_ratio(out / "figs", mr, x)
    info = yaml.safe_load((base / "run.yaml").read_text())
    found = {"antarctic_km2": round(A_an), "pb2002_an_sa_cm_yr": round(v[0] * 100, 2), "pb2002_normal_cm_yr": round(v[1] * 100, 2)}
    areas = {f"{u}_{b:g}": dict(map=float(Am[(u, b)]), surface_factor=round(Ak[(u, b)], 4), used=round(float(A[(u, b)]))) for u, b in A}
    if same:
        info.setdefault("parts", {})["geodetic"] = {"date": datetime.date.today().isoformat(), "found": found, "areas_km2": areas}
        (out / "run.yaml").write_text(yaml.safe_dump(info, sort_keys=False, allow_unicode=True))
        return out
    meta = {"date": datetime.date.today().isoformat(), "base": str(base.relative_to(ROOT)), "reads": {"stats": str(base.relative_to(ROOT)), **info["reads"]},
            "found": found, "areas_km2": areas, "parts": info.get("parts", {}), "settings": S}
    (out / "run.yaml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True))
    return out


if __name__ == "__main__":
    print(main())
