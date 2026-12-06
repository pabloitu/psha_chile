"""T1-T4: one STATS run. Completeness tables, declustered catalogues, the magnitude-error weight and the reference
fits per unit (both shapes, Mmax, corner, cluster bootstrap, checks), with the check figures and the comparison with
psha_chile8. Ported from psha_chile8 fits/run.py, compare.py and sigma.py.

The fits give parameters (rate above the floor, b, Mmax, corner), not bin lists (D-STA-11).

Usage: python -m psha9.stats.run [out_dir] [quick]
"""
import datetime
import json
import sys
from functools import lru_cache

import numpy as np
import pandas as pd
import shapely
import yaml
from scipy import stats

from . import decluster as D
from . import gr as G
from . import table as TB

ROOT, S = G.ROOT, G.CFG
F = S["fit"]


def newest(stage):
    """The newest finished run of a stage (for the catalogue, the newest classified one)."""
    done = [p for p in (ROOT / "runs" / stage).glob("*-[0-9]*") if (p / "run.yaml").exists() and (stage != "catalog" or (p / "classes.csv").exists())]
    return max(done, key=lambda p: int(p.name.rsplit("-", 1)[1]))


def decyear(time):
    """Decimal year of ISO strings, exact at the turn of a year."""
    t = np.array([s[:23] for s in time], dtype="datetime64[ms]")
    y = t.astype("datetime64[Y]")
    y0, y1 = y.astype("datetime64[ms]"), (y + 1).astype("datetime64[ms]")
    return y.astype(int) + 1970 + (t - y0) / (y1 - y0)


def geometry(dat):
    """Segment limits (south to north), the two family areas and the segment footprints (to the slab depth of
    `interface.footprint`) of the DATA run."""
    g = lambda k: [shapely.geometry.shape(f["geometry"]) for f in json.loads((dat / f"{k}.geojson").read_text())["features"]]
    lim = sorted(f["properties"]["lat"] for f in json.loads((dat / "interface_segment_limits.geojson").read_text())["features"])
    fp = {f["properties"]["segment"]: shapely.geometry.shape(f["geometry"]) for f in json.loads((dat / "interface_footprints.geojson").read_text())["features"]
          if f["properties"]["bottom"] == S["interface"]["footprint"] and f["properties"]["segment"] != "margin"}
    return lim, {k: shapely.union_all(g(f"{k}_area")) for k in ("crustal", "inslab")} | fp


def segment(lon, lat, lim, area):
    """Segment number (1 south to 7 north) of each point inside the margin's latitudes: the footprint that holds it,
    else the nearest footprint; 0 outside the margin's latitudes."""
    fp = [area[f"seg{i + 1}"] for i in range(len(lim) - 1)]
    k = np.zeros(len(lon), int)
    for i, p in enumerate(fp):
        k[(k == 0) & shapely.contains_xy(p, lon, lat)] = i + 1
    o = k == 0
    if o.any():
        pts = shapely.points(lon[o], lat[o])
        k[o] = np.argmin([shapely.distance(p, pts) for p in fp], 0) + 1
    return np.where((lat >= lim[0]) & (lat < lim[-1]), k, 0)


def master(seg, lat, lim):
    """Master unit (1 south to n north, 0 for none) of interface events from their segment (D-IF-03): the unit that
    holds the segment, or, for a segment cut by a master limit, the unit of the epicentre (at the limit, the southern
    one)."""
    c = np.array(sorted(S["interface"]["master"]["limits"]))
    lo, hi = np.searchsorted(c, np.array(lim[:-1]) + 1e-3), np.searchsorted(c, np.array(lim[1:]) - 1e-3)
    s = np.clip(seg, 1, None) - 1
    return np.where(seg > 0, np.clip(np.searchsorted(c, lat), lo[s], hi[s]) + 1, 0)


@lru_cache(None)
def masters(dat):
    """Fault surface (km2) of every master unit, its footprint and the magnitude whose median rupture fills it. The
    surface is that of the segments' footprints to the slab depth of the budget (D-IF-02); a segment cut by a master
    limit counts on each side by the map area of its footprint there. The magnitude inverts the scaling relation
    `master.fill` of OpenQuake, to 0.1 (as the area check of IF)."""
    from openquake.hazardlib.valid import mag_scale_rel
    from scipy.optimize import brentq
    from .geodetic import X, area
    M = S["interface"]["master"]
    lim = geometry(dat)[0]
    A = area(dat)[0]
    fp = {f["properties"]["segment"]: shapely.geometry.shape(f["geometry"]) for f in json.loads((dat / "interface_footprints.geojson").read_text())["features"]
          if f["properties"]["bottom"] == X["bottom"]}
    c = np.array(sorted(M["limits"]))
    lo, hi = np.searchsorted(c, np.array(lim[:-1]) + 1e-3), np.searchsorted(c, np.array(lim[1:]) - 1e-3)
    e = np.r_[-90.0, c, 0.0]
    ar = lambda g: shapely.area(g) * np.cos(np.radians(g.centroid.y)) if not g.is_empty else 0.0
    out = {f"master{i + 1}": dict(area_km2=0.0, parts=[]) for i in range(c.size + 1)}
    for j in range(len(lim) - 1):
        g = fp[f"seg{j + 1}"]
        for i in range(lo[j], hi[j] + 1):
            q = g.intersection(shapely.box(-180, e[i] if i > lo[j] else -90, 180, e[i + 1] if i < hi[j] else 0)) if lo[j] < hi[j] else g
            out[f"master{i + 1}"]["area_km2"] += A[(f"seg{j + 1}", X["bottom"])] * ar(q) / ar(g)
            out[f"master{i + 1}"]["parts"].append(q)
    msr = mag_scale_rel(M["fill"])
    for o in out.values():
        o["m_fill"] = round(brentq(lambda x: np.log10(msr.get_median_area(x, 90.0)) - np.log10(o["area_km2"]), 5.0, 11.0), 1)
        o["footprint"] = shapely.union_all(o.pop("parts"))
    return out


def fills():
    """`masters` of the DATA run of the settings."""
    return masters(ROOT / S["data"] if S.get("data") else newest("data")) if "master" in S["interface"] else {}


def units(lim):
    """The units of the fits (D-STA-06): class or classes, family, latitude band, first year, the unit b is taken
    from, the Mc(t) series of its instrumental steps."""
    from ..catalog.class_figs import CLASS
    U = {"interface": dict(cls="interface", family="interface", lat=(lim[0], lim[-1]), series="margin", name="interface")}
    for i, (a, b) in enumerate(zip(lim, lim[1:])):
        U[f"seg{i + 1}"] = dict(cls="interface", family="interface", lat=(a, b), series=S["interface"]["series"][f"seg{i + 1}"],
                                name=f"interface, {-a:g}–{-b:g}° S")
    if "master" in S["interface"]:
        e = [lim[0]] + sorted(S["interface"]["master"]["limits"]) + [lim[-1]]
        for i, (a, b) in enumerate(zip(e, e[1:])):
            U[f"master{i + 1}"] = dict(cls="interface", family="interface", lat=(a, b), series="margin", name=f"interface master unit, {-a:g}–{-b:g}° S")
    for c in S["inslab"]["units"]:
        U[c] = dict(cls=c, family="in-slab", since=S["inslab"]["since"], series="margin", name=CLASS[c][0])
    cr = S["crustal"]
    st = [tuple(q) for q in cr.get("steps", [])]
    U["crustal"] = dict(cls="crustal", classes=cr["units"], family="crustal", since=cr["since"], steps=st, series="margin", name="crustal, all classes")
    for c in cr["units"]:
        U[c] = dict(cls=c, family="crustal", since=cr["since"], steps=st, series="margin", b_from="crustal", rule=True, name=CLASS[c][0])
    for r, q in cr.get("regions", {}).items():
        U[r] = dict(cls=q["cls"], family="crustal", since=cr["since"], steps=st, series="margin", b_from=q["cls"], region=q, name=q["name"])
    return U


def rule(d, U, T):
    """ESHM20 rule (D-STA-12): a unit marked `rule` keeps its own b with at least nmin complete events (events with
    weight > 0 inside its table), else it takes the b of `b_from`. Writes the count to `n_complete`."""
    nmin = S["crustal"]["b_rule"]["nmin"]
    for u, s in U.items():
        f = G.fit(d.mw.to_numpy(), d.t.to_numpy(), d["W_" + u].to_numpy(), table_of(s, T), float(d.t.max()) + 1 / 366, top=top(d, u))
        s["n_complete"] = f["nev"]
        if s.get("rule") and f["nev"] >= nmin:
            s.pop("b_from")
    return U


def load(cat, lim, area, U, mlow=G.M0):
    """Events of the catalogue from Mw `mlow` in time order, with decimal year `t`, `in_area` (inside the crustal or
    the in-slab area) and a weight column `W_<unit>` per unit: the class weight inside the unit's area (D-DAT-01)."""
    d = pd.read_csv(cat / "catalog.csv", low_memory=False)
    d = d[d.mw >= mlow - 1e-9].copy()
    d["mw"], d["t"] = d.mw.round(1), decyear(d.time)
    lon, lat = d.lon.to_numpy(), d.lat.to_numpy()
    ins = {k: shapely.contains_xy(area[k], lon, lat) for k in ("crustal", "inslab")}
    d["in_area"] = ins["crustal"] | ins["inslab"]
    seg, k = np.zeros(len(d), int), (d.w_interface > 0).to_numpy()
    seg[k] = segment(lon[k], lat[k], lim, area)
    ms = master(seg, lat, lim) if "master" in S["interface"] else seg
    for u, s in U.items():
        if s["family"] == "interface":
            q = seg > 0 if u == "interface" else ms == int(u[6:]) if u.startswith("master") else seg == int(u[3:])
            w = d.w_interface * (d.sub_interface == S["interface"]["sub"]) * q
        elif s["family"] == "in-slab":
            w = d.w_inslab * (d.sub_inslab == u) * ins["inslab"]
        else:
            w = d.w_crustal * d.sub_crustal.isin(s.get("classes", [s["cls"]])) * ins["crustal"]
            q = s.get("region", {})
            if "lat_max" in q:
                w = w * (lat < q["lat_max"])
            if "land" in q:
                import geopandas as gpd
                w = w * shapely.contains_xy(gpd.read_file(ROOT / q["land"]).union_all(), lon, lat)
        d["W_" + u] = w.to_numpy(float)
    return d.sort_values("t", kind="stable").reset_index(drop=True)


def table_of(s, T, floor=F["floor"]):
    """The completeness table of a unit: the measured steps of its series from the floor up, then the historical
    steps; every year moved to the unit's `since` year at the earliest."""
    tb = TB.cut(T[s["series"]], floor) + [tuple(q) for q in S["completeness"]["historical"]]
    y0 = s.get("since")
    if y0 is None:
        return sorted(tb)
    out = []
    for mf, y in sorted([(mf, max(y, y0)) for mf, y in tb] + list(s.get("steps", []))):
        if not out or y < out[-1][1]:
            out.append((mf, y))
    return out


def top(d, u, pad=None):
    """First magnitude bin above the Mmax of the unit: its largest event of class weight mmax_weight, any year, + pad
    (by default the class's own pad of `pad_of`, else `pad`); a regional unit takes the Mmax of its class; a master
    unit at least the magnitude that fills it (IF_07)."""
    c = S["crustal"].get("regions", {}).get(u, {}).get("cls", u)
    pad = F.get("pad_of", {}).get(c, F["pad"]) if pad is None else pad
    t = round(float(d.mw[d["W_" + c] >= F["mmax_weight"] - 1e-3].max()) + pad + G.DM, 1)
    return max(t, round(fills()[u]["m_fill"] + G.DM, 1)) if u.startswith("master") else t


def fit(d, u, s, te, T, shape="taper", done=None, split=True, nboot=F["nboot"], floor=F["floor"], tops=None):
    """Fit of a unit with one shape; `done` holds the fits already made (for a b taken from another unit). The corner
    of the tapered line comes from Mmax and the b of the line cut at Mmax (Kagan 2002b, eq. 12). `tops` gives the
    first bin above Mmax per unit when it is not read from `d` (declustered catalogues, other pads)."""
    w = d["W_" + u].to_numpy()
    a = (d.mw.to_numpy(), d.t.to_numpy(), w if split else np.where(w >= 0.999, 1.0, 0.0), table_of(s, T, floor), te)
    kw = dict(sig=d.mw_sigma.to_numpy(), top=top(d, u) if tops is None else tops[u], floor=floor)
    if "b_from" in s:
        kw.update(bfix=done[s["b_from"]]["b"], bboot=done[s["b_from"]].get("bb") if nboot else None)
    if shape == "taper":
        b0 = kw["bfix"] if "b_from" in s else G.fit(*a, shape="trunc", **kw)["b"]
        kw["corner"] = round(float(G.kagan_corner(kw["top"] - G.DM / 2, b0)), 3)
    return G.fit(*a, shape=shape, nboot=nboot, rng=np.random.default_rng(F["seed"]), cl=d.cl.to_numpy(), **kw)


def fits(d, U, te, T, shape, **kw):
    """Every unit with all events (bootstrap) and with the weight-1 events only (D-STA-15)."""
    A, W1 = {}, {}
    for u in sorted(U, key=lambda q: "b_from" in U[q]):
        A[u] = fit(d, u, U[u], te, T, shape, A, **kw)
        W1[u] = fit(d, u, U[u], te, T, shape, W1, split=False, **dict(kw, nboot=0))
    return {u: A[u] for u in U}, {u: W1[u] for u in U}


def branch(f, a, b):
    """The fit with another (a, b)."""
    r = 10 ** (a - b * f["m_lo"])
    return dict(f, b=b, rate=r * (1 - 10 ** (-b * (f["mmax"] - f["m_lo"]))) if f["shape"] == "trunc" else r)


def pairs(f, a, c):
    """The (a, b) branches of an interface fit (D-IF-07) from the covariance c of (a, b)."""
    # log10 N(>= M) = a - b (M - DM / 2) + a term of the shape: its variance and the (a, b) to expect at a
    # percentile follow from the covariance of (a, b)
    mc = round(min(F["ab"]["m"], f["mmax"] - G.DM / 2 - F["ab"]["back"]), 1)
    g = np.array([1.0, -(mc - G.DM / 2)])
    sd = np.sqrt(g @ c @ g)
    o = dict(ab_M=mc, ab_sd_logN=sd, Nctrl_ml=float(G.n_ge(f, mc)))
    for p in F["ab"]["pct"]:
        da, db = stats.norm.ppf(p / 100) * (c @ g) / sd
        o[f"a_p{p:02d}"], o[f"b_p{p:02d}"] = a + da, f["b"] + db
        o[f"Nctrl_p{p:02d}"] = float(G.n_ge(branch(f, a + da, f["b"] + db), mc))
    return o


def row(d, u, s, f, f1, te, T):
    """Every number of one unit and shape: f the fit on all events, f1 on the events with weight 1."""
    q = G.boot(f)
    a, aa = G.a_value(f), G.a_value(q)
    c = np.cov(np.c_[aa, q["b"]][np.isfinite(q["b"]) & np.isfinite(aa)].T)
    tb = table_of(s, T)
    o = dict(unit=u, name=s["name"], shape=f["shape"], events=f["nev"], weight=d["W_" + u].to_numpy()[f["w"] > 0].sum(), counted=f["n"],
             mmax=round(f["mmax"] - G.DM / 2, 1), corner=f["corner"], b=f["b"], b_sd=np.nanstd(q["b"]), b_from=s.get("b_from", ""),
             a=a, a_sd=np.sqrt(c[0, 0]), var_a=c[0, 0], var_b=c[1, 1], cov_ab=c[0, 1],
             corr_ab=c[0, 1] / np.sqrt(c[0, 0] * c[1, 1]) if c[1, 1] > 0 else np.nan, rate_mlo=f["rate"], m_lo=f["m_lo"], steps=TB.text(tb),
             n_complete=s.get("n_complete", np.nan), b_rule="family" if "b_from" in s else "own")
    if u.startswith("master"):
        o.update(area_km2=fills()[u]["area_km2"], m_fill=fills()[u]["m_fill"])
    for M in F["ref"]:
        o[f"N{M:g}"] = G.n_ge(f, M)
        o[f"N{M:g}_lo"], o[f"N{M:g}_hi"] = np.nanpercentile(G.n_ge(q, M), [5, 95])
    for M in F["check"]:
        o[f"exp{M:g}"], o[f"obs{M:g}"], o[f"ok{M:g}"] = G.check(f, M)
        o[f"phi{M:g}"] = G.dispersion(f, M)
    m, t = d.mw.to_numpy(), d.t.to_numpy()
    if "b_from" not in s:
        P = F["bpositive"]
        o["b_kijko"] = G.kijko_smit(m, t, f["w"], tb, te)
        k = (t >= P["since"]) & (m >= P["floor"] - 1e-6) & (f["w"] > 0)
        o["b_positive"], o["n_pairs"] = G.bpositive(m[k], f["w"][k], P["dmc"])
        dm, ww = np.rint(np.diff(m[k]) / G.DM) * G.DM, f["w"][k][1:] * f["w"][k][:-1]
        rng = np.random.default_rng(F["seed"])
        bb = [G.tinti(dm[j], ww[j], P["dmc"])[0] for j in (rng.integers(0, dm.size, dm.size) for _ in range(P["nboot"]))]
        o["b_positive_lo"], o["b_positive_hi"] = np.nanpercentile(bb, [5, 95])
    if s["family"] == "interface":
        o.update(pairs(f, a, c))
    o.update(events_w1=f1["nev"], b_w1=f1["b"], **{f"N{M:g}_w1": float(G.n_ge(f1, M)) for M in F["ref"]})
    return o


def floors(d, U, te, T, nboot):
    """b and the rates against the fit floor (Q-50): the line cut at Mmax, the unit's own b, the table cut at each
    floor (below the reference floor the measured steps of the unit's series)."""
    rows = []
    for u, s in U.items():
        if "b_from" in s:
            continue
        for fl in F["floors"]:
            f = fit(d, u, s, te, T, "trunc", nboot=nboot, floor=fl)
            e, o, ok = G.check(f, F["check"][0])
            rows.append(dict(unit=u, name=s["name"], floor=fl, events=f["nev"], counted=f["n"], b=f["b"], b_sd=np.nanstd(f["bb"]) if "bb" in f else np.nan,
                             **{f"N{M:g}": float(G.n_ge(f, M)) for M in F["ref"] if M >= fl}, exp7=e, obs7=o, ok7=ok,
                             steps=TB.text(table_of(s, T, fl))))
    return pd.DataFrame(rows)


def compare(x):
    """The tapered fits against those of psha_chile8: rate above 5.0, b, Mmax, N(>= 7), old and new, and whether the
    old value lies outside the 5-95 % bootstrap interval of the new one."""
    old = pd.read_csv(ROOT / S["compare"])
    old = old[old["shape"] == "taper"].set_index("unit")
    rows = []
    for _, r in x[x["shape"] == "taper"].iterrows():
        if r.unit not in old.index:
            continue
        o = old.loc[r.unit]
        q = dict(unit=r.unit, name=r["name"], events_old=o.events, events=r.events, counted_old=o.counted, counted=r.counted,
                 mmax_old=o.mmax, mmax=r.mmax, b_old=o.b, b=r.b, b_sd=r.b_sd)
        for k in ("N5", "N7"):
            q.update({f"{k}_old": o[k], k: r[k], f"{k}_lo": r[f"{k}_lo"], f"{k}_hi": r[f"{k}_hi"], f"{k}_ratio": r[k] / o[k]})
        q["beyond"] = ", ".join(k for k, bad in (("N5", not r.N5_lo <= o.N5 <= r.N5_hi), ("b", abs(r.b - o.b) > 1.645 * r.b_sd),
                                                 ("Mmax", r.mmax != o.mmax), ("N7", not r.N7_lo <= o.N7 <= r.N7_hi)) if bad)
        q["steps_old"], q["steps"] = o.steps, r.steps
        rows.append(q)
    return pd.DataFrame(rows)


def sigma(d):
    """Sigma and count per kind of Mw and period, events of Mw >= mmin inside the areas (T3; the count with the b of
    the config, every fit uses its own)."""
    K = S["sigma"]
    e = d[(d.mw >= K["mmin"] - 1e-6) & d.in_area]
    p = K["periods"]
    lab = [f"before {b}" if a == 0 else f"from {a}" if b == p[-1] else f"{a}–{b - 1}" for a, b in zip(p, p[1:])]
    e = e.assign(period=pd.cut(e.t, p, right=False, labels=lab), count=G.magw(e.mw_sigma, K["b"]))
    g = e.groupby(["mw_kind", "period"], observed=True)
    return g.agg(n=("mw", "size"), sigma_min=("mw_sigma", "min"), sigma_median=("mw_sigma", "median"), sigma_max=("mw_sigma", "max"),
                 count_mean=("count", "mean")).reset_index()


def main(out=None, quick=False):
    from . import figs
    out = ROOT / "runs" / "stats" / S["run"] if out is None else ROOT / out
    if (out / "run.yaml").exists():
        raise SystemExit(f"{out} exists; a run is never edited")
    (out / "figs").mkdir(parents=True, exist_ok=True)
    cat, dat = (ROOT / S[k] if S.get(k) else newest(k) for k in ("catalog", "data"))
    nboot = 100 if quick else F["nboot"]
    lim, area = geometry(dat)
    U = units(lim)
    d = load(cat, lim, area, U)
    te = float(d.t.max()) + 1 / 366
    e = d[d.in_area]
    m, t, lat = e.mw.to_numpy(), e.t.to_numpy(), e.lat.to_numpy()

    # completeness: Mc(t) of the margin and of each interface segment (the events in its footprint), the steps of each
    # series; or the tables of another run (`completeness_from`, a tornado row)
    band = {"margin": (lim[0], lim[-1])} | {U[u]["series"]: U[u]["lat"] for u in U if u.startswith("seg")}
    ref = S.get("completeness_from")
    if ref:
        ref = ROOT / "runs" / "stats" / ref
        cs = pd.read_csv(ref / "completeness_steps.csv")
        T = {k: [(float(a), int(b)) for a, b in zip(g.mw_from, g.complete_since)] for k, g in cs.groupby("series", sort=False)}
        mcs = {k: g.drop(columns="series").reset_index(drop=True) for k, g in pd.read_csv(ref / "mc_series.csv").groupby("series", sort=False)}
        print(f"completeness from {ref.name}")
    else:
        inf = {U[u]["series"]: shapely.contains_xy(area[u], e.lon.to_numpy(), lat) for u in U if u.startswith("seg")}
        mcs = {"margin": TB.mc_series(m, t)} | {k: TB.mc_series(m[q], t[q]) for k, q in inf.items()}
        T = {k: TB.steps(x, te) for k, x in mcs.items()}
    for k, v in T.items():
        print(f"measured steps, {k}: {TB.text(TB.cut(v, F['floor']))}")
    U = rule(d, U, T)
    print("b rule:", {u: (s["n_complete"], "family" if "b_from" in s else "own") for u, s in U.items()})
    k5 = m >= F["floor"] - 1e-6
    inst = TB.cut(T["margin"], F["floor"])
    auto = TB.historical(m[k5], t[k5], np.ones(int(k5.sum())), te, inst)
    hist = [tuple(q) for q in S["completeness"]["historical"]]
    ck = TB.checks(m, t, te)
    since = lambda tb, b: min((y for q, y in tb if q <= b + 1e-6), default=np.nan)
    ck = ck.assign(automatic=[since(inst + auto, b) for b in ck.mw_from], table=[since(inst + hist, b) for b in ck.mw_from])
    print("automatic historical:", TB.text(auto), "| table:", TB.text(hist))
    print(ck.to_string(index=False))
    pd.concat([x.assign(series=k) for k, x in mcs.items()]).round(4).to_csv(out / "mc_series.csv", index=False)
    pd.DataFrame([dict(series=k, lat_south=band[k][0], lat_north=band[k][1], mw_from=a, complete_since=b) for k, v in T.items() for a, b in v]).to_csv(
        out / "completeness_steps.csv", index=False)
    pd.DataFrame([dict(unit=u, mw_from=a, complete_since=b) for u, s in U.items() for a, b in table_of(s, T)]).to_csv(out / "completeness.csv", index=False)
    ck.to_csv(out / "historical_checks.csv", index=False)

    # declustering, with the b of the catalogue on the margin table
    bcat = float(G.fit(m, t, np.ones(m.size), inst + hist, te)["b"])
    dec, info = D.run(d, bcat)
    fam = np.array(["interface", "in-slab", "crustal", "outer rise", "non-earthquake"])
    rows = []
    for k, o in dec.items():
        o.to_csv(out / f"declustered_{k}.csv", index=False)
        g = o.merge(d[["event_id"] + D.FAMILY], on="event_id")
        g["family"] = fam[np.argmax(g[D.FAMILY].to_numpy(), 1)]
        for mm in (S["decluster"]["mmin"], 5.5, 7.0):
            q = g[g.mw >= mm - 1e-6]
            rows.append(dict(method=k, mw_from=mm, family="all", events=len(q), kept=int(q.mainshock.sum())))
            rows += [dict(method=k, mw_from=mm, family=a, events=len(v), kept=int(v.mainshock.sum())) for a, v in q.groupby("family")]
    kept = pd.DataFrame(rows)
    kept.to_csv(out / "declustered_kept.csv", index=False)
    print(kept[kept.family == "all"].to_string(index=False), info)
    c = dec[S["decluster"]["cluster"]].set_index("event_id").cluster
    d["cl"] = pd.factorize(d.event_id.map(c).fillna(d.event_id))[0]

    # magnitude-error weight and the fits
    sigma(d).round(3).to_csv(out / "sigma_kinds.csv", index=False)
    Fs = {sh: fits(d, U, te, T, sh, nboot=nboot) for sh in F["shapes"]}
    x = pd.DataFrame([row(d, u, U[u], Fs[sh][0][u], Fs[sh][1][u], te, T) for sh in F["shapes"] for u in U])
    x.round(5).to_csv(out / "fits.csv", index=False)
    pd.set_option("display.width", 300, "display.max_columns", 60)
    print(x[["unit", "shape", "events", "counted", "mmax", "corner", "b", "b_sd", "N5", "N6", "N7", "N8", "exp7", "obs7", "ok7", "exp8", "obs8", "ok8"]].round(3).to_string(index=False))
    fl = floors(d, U, te, T, 30 if quick else 300)
    fl.round(5).to_csv(out / "fits_floor.csv", index=False)
    cp = compare(x)
    cp.round(5).to_csv(out / "compare_psha8.csv", index=False)
    print(cp[["unit", "mmax_old", "mmax", "b_old", "b", "b_sd", "N5_old", "N5", "N7_old", "N7", "beyond"]].round(4).to_string(index=False))

    box = yaml.safe_load((dat / "run.yaml").read_text())["settings"]["box"]
    a = d[["mw", "t", "lon", "lat"]].to_numpy(float).T
    nodes = (pd.read_csv(ref / "mc_nodes.csv") if ref else TB.mc_nodes(*a, box)) if not quick else pd.DataFrame(columns=["start", "end", "lon", "lat", "n", "mc"])
    nodes.to_csv(out / "mc_nodes.csv", index=False)
    info = {"date": datetime.date.today().isoformat(), "reads": {"catalog": str(cat.relative_to(ROOT)), "data": str(dat.relative_to(ROOT))},
            "found": {"nn": info.get("nn"), "b_catalogue": round(bcat, 4), "end": round(te, 4)}, "settings": S}
    if ref:
        info["reads"]["completeness"] = str(ref.relative_to(ROOT))
    figs.run(out / "figs", d, U, te, T, mcs, Fs, x, fl, nodes, ck, dat)
    (out / "run.yaml").write_text(yaml.safe_dump(info, sort_keys=False, allow_unicode=True))
    return out


if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else None, "quick" in sys.argv))
