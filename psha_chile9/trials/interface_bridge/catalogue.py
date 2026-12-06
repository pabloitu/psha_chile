"""Trial, not used by the pipeline. The catalogue against the method: the CSN's interface fit reimplemented from
bravo_2026 and run on their catalogue (CAT_MASCSN26, a check against their Table 16) and on ours (cat-23); our
fit (stats.run.fit, tapered ML, own b) on their catalogue; each with their classification and with ours.

Their method (bravo_2026 pp. 30-38, 55):
- classes: interface where the hypocentre lies within 10 km (vertical) of the Slab2 surface and the surface is at
  most 50 km deep (p. 33); a historical event without depth is taken as interface where Slab2 under it is at most
  60 km deep (ours: the report does not say);
- declustering: windows d <= 100 km 3^(m - 7), |dt| <= 130 days 3^(m - 7), largest event first, over the whole
  catalogue (p. 30);
- zones 1-3: 15-25, 25-36, 36-45° S (p. 38); completeness per zone, Stepp, read off Figures 16, 19, 22 (complete.CSN);
- Weichert (1980) on 0.1 bins from Mw 5.0 (p. 55), an open line; Mmax 9.3, 9.3, 9.6 (Table 16).
Magnitudes: their MWconv; ours mw.

Writes trials/interface_bridge/catalogue.csv (the fits) and the source files: T-frame files of their method
(Tm_<cat>_<cls>.xml, their three faults, Leonard) and our method's full margin and segments (Oa_<cat>_<cls>.xml,
Sa_<cat>_<cls>.xml).

Usage: python trials/interface_bridge/catalogue.py
"""
import re

import numpy as np
import pandas as pd
import yaml
from scipy.interpolate import RegularGridInterpolator

from psha9.interface import mfd as MF
from psha9.stats import decluster as D
from psha9.stats import gr as G
from psha9.stats import run as R
from psha9.stats import table as TB

import bridge as B
import complete as CP
import decluster as DC

ROOT = B.ROOT
THEIRS = ROOT / "data" / "restricted" / "mascsn26" / "github_73b5a8d" / "CATALOG" / "CAT_MASCSN26.csv"
SLAB = ROOT / "data" / "raw" / "slab2" / "sam_slab2_dep_02.23.18_2026-11-15.xyz"
ZONES = {1: (-15.0, -25.0), 2: (-25.0, -36.0), 3: (-36.0, -45.0)}
ONLY_OURS = False
TABLE16 = {1: (4.83, 0.84, 9.3), 2: (5.57, 0.92, 9.3), 3: (4.38, 0.78, 9.6)}


def slab():
    a = np.loadtxt(SLAB, delimiter=",")
    a[:, 0] = np.where(a[:, 0] > 180, a[:, 0] - 360, a[:, 0])
    lo, la = np.unique(a[:, 0]), np.unique(a[:, 1])
    z = np.full((len(la), len(lo)), np.nan)
    z[np.searchsorted(la, a[:, 1]), np.searchsorted(lo, a[:, 0])] = -a[:, 2]
    f = RegularGridInterpolator((la, lo), z, bounds_error=False, fill_value=np.nan)
    return lambda lon, lat: f(np.c_[lat, lon])


def their_class(lon, lat, depth, zs):
    z = zs(lon, lat)
    with np.errstate(invalid="ignore"):
        return np.where(np.isnan(depth), z <= 60.0, (z <= 50.0) & (np.abs(depth - z) <= 10.0))


def zone(lat):
    out = np.zeros(len(lat), int)
    for k, (n, s) in ZONES.items():
        out[(lat <= n) & (lat > s if k < 3 else lat >= s)] = k
    return out


def catalogues(zs):
    """Both catalogues as frames: t, lon, lat, depth, mw, sigma, ours (our interface weight), theirs (their class)."""
    c = pd.read_csv(THEIRS, comment="#")
    th = pd.DataFrame(dict(event_id=[f"csn{i}" for i in range(len(c))], time=c.datetime.str.replace(" ", "T"),
                           t=R.decyear(c.datetime.str.replace(" ", "T").to_numpy()), lon=c.lon, lat=c.lat,
                           depth=c.depth, mw=c.MWconv.round(1), sigma=c.mag_error))
    th["theirs"] = their_class(th.lon.to_numpy(), th.lat.to_numpy(), th.depth.to_numpy(), zs)
    th["ours"] = np.nan
    o = pd.read_csv(ROOT / "runs" / "catalog" / "cat-23" / "catalog.csv", low_memory=False,
                    usecols=["event_id", "time", "lon", "lat", "depth", "mw", "mw_sigma", "w_interface",
                             "sub_interface"])
    o = o[o.mw >= 4.0 - 1e-9]
    ou = pd.DataFrame(dict(event_id=o.event_id, time=o.time, t=R.decyear(o.time.to_numpy()), lon=o.lon, lat=o.lat,
                           depth=o.depth, mw=o.mw.round(1), sigma=o.mw_sigma))
    ou["ours"] = (o.w_interface * (o.sub_interface == "interface")).to_numpy(float)
    ou["theirs"] = their_class(ou.lon.to_numpy(), ou.lat.to_numpy(), ou.depth.to_numpy(), zs)
    return {"theirs": th.reset_index(drop=True), "ours": ou.reset_index(drop=True)}


def their_fit(c, w, te):
    """Their method on a catalogue c with interface weights w: (a, b, rate of Mw >= 5, events) per zone."""
    D.gk_window = DC.window
    o = np.argsort(c.t.to_numpy(), kind="stable")
    keep = np.ones(len(c), bool)
    main, _ = D.gardner_knopoff(c.t.to_numpy()[o], c.lon.to_numpy()[o], c.lat.to_numpy()[o], c.mw.to_numpy()[o],
                                np.zeros(len(c), int), window="csn")
    keep[o] = main
    zz = zone(c.lat.to_numpy())
    m = c.mw.to_numpy()
    k = G.kbin(m)
    out = {}
    for z in ZONES:
        tb = CP.CSN[z]
        steps = [(5.0, tb["m5"])] + [tuple(x) for x in tb["hist"]]
        ww = w * keep * (zz == z) * (m >= 5.0 - 1e-6)
        n = np.bincount(k[ww > 0], weights=ww[ww > 0], minlength=len(G.centres()))[:len(G.centres())]
        T = np.zeros(len(G.centres()))
        for i, mc in enumerate(G.centres()):
            y = [yy for mf, yy in steps if mf <= mc + 1e-6]
            if mc >= 5.0 - 1e-6 and y:
                T[i] = te - min(y)
        b, rate, mlo = G.weichert(n, T)
        out[z] = dict(a=float(np.log10(rate[0]) + b[0] * mlo), b=float(b[0]), N5=float(rate[0]), m_lo=mlo,
                      events=float(n.sum()), kept=int(keep.sum()))
    return out


def tframe_file(name, fits):
    """Their three faults with the GR of each zone (open line to their Mmax), Leonard, on MAGS."""
    fr = B.frames()
    fs = []
    for f, z in zip(fr["T"], (1, 2, 3)):
        a, b = fits[z]["a"], fits[z]["b"]
        fs.append((f, B.gr_bins(a, b, TABLE16[z][2], 5.0), "L"))
    B.write(name, fs)


def our_fit(c, w, tag, te, T=None):
    """Our fit (tapered ML, own b, our completeness method and historical steps) of the full margin and the segments
    on catalogue c with interface weights w; writes Oa_<tag>, Sa_<tag>."""
    y = yaml.safe_load((CP.ST / "run.yaml").read_text())["reads"]
    lim, area = R.geometry(ROOT / y["data"])
    U = {u: v for u, v in R.units(lim).items() if u in CP.UNITS}
    d = c.copy()
    d["mw_sigma"] = d.sigma.fillna(0.2)
    d["cl"] = np.arange(len(d))
    lon, lat = d.lon.to_numpy(), d.lat.to_numpy()
    seg = np.zeros(len(d), int)
    k = w > 0
    seg[k] = R.segment(lon[k], lat[k], lim, area)
    d["W_interface"] = w * (seg > 0)
    for i in range(1, 8):
        d[f"W_seg{i}"] = w * (seg == i)
    d = d.sort_values("t", kind="stable").reset_index(drop=True)
    import shapely
    ins = shapely.contains_xy(area["crustal"], d.lon.to_numpy(), d.lat.to_numpy()) | \
        shapely.contains_xy(area["inslab"], d.lon.to_numpy(), d.lat.to_numpy())
    if T is None:
        e = d[ins]
        mm, tt = e.mw.to_numpy(), e.t.to_numpy()
        inf = {U[u]["series"]: shapely.contains_xy(area[u], e.lon.to_numpy(), e.lat.to_numpy()) for u in U
               if u != "interface"}
        mcs = {"margin": TB.mc_series(mm, tt)} | {s: TB.mc_series(mm[q], tt[q]) for s, q in inf.items()}
        T = {s: TB.steps(x, te) for s, x in mcs.items()}
    fits, rows = {}, []
    for u in CP.UNITS:
        f = R.fit(d, u, U[u], te, T, "taper", done={}, nboot=0)
        fits[u] = {q: f[q] for q in ("shape", "b", "rate", "m_lo", "mmax", "corner")}
        rows.append(dict(unit=u, b=f["b"], events=f["nev"], table=R.TB.text(R.table_of(U[u], T)), mmax=f["mmax"]))
    o = DC.files(tag, fits)
    for p in ("Od", "Sd"):
        (B.TD / "sources" / f"{p}_{tag}.xml").rename(B.TD / "sources" / f"{p[0]}a_{tag}.xml")
    for r in rows:
        u = r["unit"]
        r.update({f"N{q:g}": float(o[u][1][o[u][0] > q - 0.051].sum()) for q in (5, 6, 7, 7.5, 8, 8.5, 9)})
    return rows


def match(th, ou):
    """Index into ou of each event of th (-1 if none): the nearest in time within 60 s (from 1900; the same day
    before) and within 150 km (400 km before 1900), magnitudes within 1.0."""
    from psha9.stats.decluster import km
    t1, t2 = th.t.to_numpy(), ou.t.to_numpy()
    o = np.argsort(t2)
    t2s = t2[o]
    out = np.full(len(th), -1)
    for i, (t, lo, la, m) in enumerate(zip(t1, th.lon.to_numpy(), th.lat.to_numpy(), th.mw.to_numpy())):
        dt, dk = (60 / 3.15576e7, 150.0) if t >= 1900 else (1 / 365.25, 400.0)
        j = o[np.searchsorted(t2s, t - dt):np.searchsorted(t2s, t + dt, side="right")]
        if not len(j):
            continue
        j = j[(km(lo, la, ou.lon.to_numpy()[j], ou.lat.to_numpy()[j]) <= dk) & (np.abs(ou.mw.to_numpy()[j] - m) <= 1.0)]
        if len(j):
            out[i] = j[np.argmin(np.abs(t2[j] - t))]
    return out


def main():
    zs = slab()
    cats = catalogues(zs)
    th, ou = cats["theirs"], cats["ours"]
    j = match(th, ou)
    th["matched"] = j >= 0
    th["ours"] = np.where(j >= 0, ou.ours.to_numpy()[np.maximum(j, 0)], th.theirs.astype(float))
    om = ou.copy()
    mm = np.full(len(ou), np.nan)
    mm[j[j >= 0]] = th.mw.to_numpy()[j >= 0]
    om["mw"] = np.where(np.isfinite(mm), mm, ou.mw)
    cats["ours_theirmags"] = om
    mt = pd.DataFrame([dict(mw_from=m, events=int((th.mw >= m).sum()), matched=int((th.matched & (th.mw >= m)).sum()),
                            interface_ours=float(th.ours[th.mw >= m].sum()),
                            interface_buffer=int(th.theirs[th.mw >= m].sum()),
                            dmw_matched=float(np.nanmedian(th.mw[th.matched & (th.mw >= m)].to_numpy()
                                                           - ou.mw.to_numpy()[j[th.matched & (th.mw >= m)]])))
                       for m in (4.0, 5.0, 6.0, 7.0, 7.5, 8.0)])
    mt.to_csv(B.TD / "catalogue_match.csv", index=False, float_format="%.4g")
    print(mt.to_string(index=False))
    te = {k: float(c.t.max()) + 1 / 366 for k, c in cats.items()}
    rows = []
    for cat, cls in ([] if ONLY_OURS else (("theirs", "theirs"), ("theirs", "ours"), ("ours", "ours"),
                                          ("ours_theirmags", "ours"))):
        c = cats[cat]
        f = their_fit(c, c[cls].to_numpy(float), te[cat])
        for z, x in f.items():
            rows.append(dict(method="theirs", catalogue=cat, classes=cls, unit=f"zone{z}", **x,
                             a_table16=TABLE16[z][0], b_table16=TABLE16[z][1]))
        tframe_file(f"Tm_{cat}_{cls}", f)
        print(cat, cls, {z: (round(x["a"], 2), round(x["b"], 3)) for z, x in f.items()})
    for cat, cls in (("theirs", "ours"), ("ours_theirmags", "ours")):
        c = cats[cat]
        tag = f"{cat}_{cls}"
        DC.METHODS.append(tag)
        for r in our_fit(c, c[cls].to_numpy(float), tag, te[cat]):
            rows.append(dict(method="ours", catalogue=cat, classes=cls, **r))
    x = pd.DataFrame(rows)
    p = B.TD / "catalogue.csv"
    if ONLY_OURS and p.exists():
        x = pd.concat([pd.read_csv(p).query("method == 'theirs'"), x], ignore_index=True)
    x.to_csv(p, index=False, float_format="%.6g")
    return x


def fixed():
    """Our fit on their catalogue and on ours with their magnitudes, with the completeness tables of stats-11 held
    (the Mc(t) steps not re-measured): Oa_<tag>_T11, Sa_<tag>_T11."""
    zs = slab()
    cats = catalogues(zs)
    th, ou = cats["theirs"], cats["ours"]
    j = match(th, ou)
    th["ours"] = np.where(j >= 0, ou.ours.to_numpy()[np.maximum(j, 0)], th.theirs.astype(float))
    om = ou.copy()
    mm = np.full(len(ou), np.nan)
    mm[j[j >= 0]] = th.mw.to_numpy()[j >= 0]
    om["mw"] = np.where(np.isfinite(mm), mm, ou.mw)
    cs = pd.read_csv(CP.ST / "completeness_steps.csv")
    T = {k: [(float(a), int(b)) for a, b in zip(g.mw_from, g.complete_since)] for k, g in cs.groupby("series", sort=False)}
    rows = []
    for c, tag in ((th, "theirs_ours_T11"), (om, "ours_theirmags_ours_T11")):
        DC.METHODS.append(tag)
        for r in our_fit(c, c["ours"].to_numpy(float), tag, float(c.t.max()) + 1 / 366, T):
            rows.append(dict(tag=tag, **r))
    x = pd.DataFrame(rows)
    x.to_csv(B.TD / "catalogue_T11.csv", index=False, float_format="%.6g")
    return x


def check():
    """Their method on their catalogue against their Table 16."""
    zs = slab()
    c = catalogues(zs)["theirs"]
    f = their_fit(c, c.theirs.to_numpy(float), float(c.t.max()) + 1 / 366)
    for z, x in f.items():
        print(z, {k: round(v, 3) for k, v in x.items()}, "table 16:", TABLE16[z])
    print("interface events (their class):", int(c.theirs.sum()), "of", len(c), "; Mw >= 7:",
          int((c.theirs & (c.mw >= 7)).sum()))


if __name__ == "__main__":
    import sys
    pd.set_option("display.width", 250)
    if sys.argv[1:] == ["check"]:
        raise SystemExit(check())
    if sys.argv[1:] == ["ours"]:
        ONLY_OURS = True
    if sys.argv[1:] == ["fixed"]:
        x = fixed()
        print(x.drop(columns="table").round(4).to_string(index=False))
        print(x[x.unit == "interface"][["tag", "table"]].to_string(index=False))
        raise SystemExit
    x = main()
    print(x.drop(columns=[c for c in ("table",) if c in x]).round(4).to_string(index=False))
