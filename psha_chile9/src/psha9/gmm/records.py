"""G1 step 1: the record table. Flatfiles of Bastías et al. (2026) matched to the catalogue; Mw, hypocentre and class
from the catalogue, distances, spectra and site data from the flatfiles; rupture parameters the flatfiles do not hold
(rake, dip, width, ztor) from the catalogue mechanism and the OpenQuake scaling relations. One row per record.
Ported from psha_chile8 gmm/records.py; the class rule is new (GMM_01).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
import yaml

ROOT = Path(__file__).resolve().parents[3]
CFG = yaml.safe_load((ROOT / "config" / "gmm.yaml").read_text())
CLASSES = tuple(CFG.get("classes", ["interface", "inslab"]))
W = ["w_interface", "w_inslab", "w_crustal", "w_outer_rise", "w_nonquake"]


def vec(s):
    """A flatfile vector field such as "['0.01'; '0.05']" as a float array; -999 and empty fields give NaN."""
    if not isinstance(s, str) or not s.startswith("["):
        return np.array([np.nan])
    v = np.array([float(x.strip(" '\"")) for x in s.strip("[]").split(";") if x.strip(" '\"")])
    v[v == -999] = np.nan
    return v


def km(lon1, lat1, lon2, lat2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(np.radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def secs(t):
    return np.array([np.datetime64(s[:23], "ms") for s in t]).astype(np.int64) / 1e3


def load_events(cfg=CFG):
    e = pd.read_csv(ROOT / cfg["flatfiles"]["events"], dtype={"EventID": str}).replace(-999, np.nan)
    sec = e.Second.fillna(0)
    t = pd.to_datetime(dict(year=e.Year, month=e.Month, day=e.Day, hour=e.Hour, minute=e.Minute,
                            second=np.floor(sec).astype(int))) + pd.to_timedelta(sec % 1, unit="s")
    e["t"] = secs(t.dt.strftime("%Y-%m-%dT%H:%M:%S.%f"))
    return e


def load_catalogue(cfg=CFG):
    cols = ["event_id", "time", "lon", "lat", "depth", "depth_kind", "depth_assigned", "mw", "mw_kind", "cls",
            "sub_inslab", "strike1", "dip1", "rake1", "strike2", "dip2", "rake2"] + W
    c = pd.read_csv(ROOT / cfg["catalog"] / "catalog.csv", usecols=cols, low_memory=False)
    c = c[c.time.notna()].copy()
    c["t"] = secs(c.time)
    return c.sort_values("t").reset_index(drop=True)


def match(e, c, passes=CFG["match"]):
    """Catalogue index per flatfile event: the nearest in time inside the windows of the first pass (time dt s,
    epicentral distance km, |ΔMw| dmw), then the next pass for the rest. Returns the index (-1 unmatched), the time
    offset (s) and the pass."""
    ct = c.t.to_numpy()
    idx, dts, how = np.full(len(e), -1), np.full(len(e), np.nan), np.zeros(len(e), int)
    for k, p in enumerate(passes, 1):
        for i in np.flatnonzero(idx < 0):
            r = e.iloc[i]
            a, b = np.searchsorted(ct, [r.t - p["dt"], r.t + p["dt"]])
            if b == a:
                continue
            j = np.arange(a, b)
            ok = km(r.Longitude_deg, r.Latitude_deg, c.lon.to_numpy()[j], c.lat.to_numpy()[j]) <= p["km"]
            if p["dmw"] is not None:
                ok &= np.abs(c.mw.to_numpy()[j] - r.Mw) <= p["dmw"]
            if ok.any():
                j = j[ok]
                m = j[np.argmin(np.abs(ct[j] - r.t))]
                idx[i], dts[i], how[i] = m, r.t - ct[m], k
    return idx, dts, how


def class_of(c):
    """Class of the residuals: the class of the event's largest weight, kept if one of CLASSES (GMM_01: interface and
    in-slab; GMM_02 adds crustal), else None. Ties go to the first of interface, in-slab, crustal, outer rise, non-earthquake. Also returns whether
    the event is split (largest weight below 1)."""
    w = np.nan_to_num(c[W].to_numpy(float), nan=0.0)
    top = np.array(["interface", "inslab", "crustal", "outer_rise", "nonquake"])[w.argmax(1)]
    cls = np.where(np.isin(top, CLASSES) & (w.max(1) > 0), top, None)
    return cls, w.max(1) < 1


def arc_zone(lon, lat, f=ROOT / CFG["arc"]):
    """forearc / arc / backarc of points: inside the arc polygon, else east or west of its edge at that latitude
    (as psha_chile8 catalog/classify.py)."""
    fe = json.loads(Path(f).read_text())["features"]
    g = shapely.union_all([shapely.geometry.shape(x["geometry"]) for x in fe if x["properties"]["cls"] == "arc"])
    c = shapely.get_coordinates(shapely.boundary(g))
    b = np.round(c[:, 1] / 0.2)
    east, west = pd.Series(c[:, 0]).groupby(b).max(), pd.Series(c[:, 0]).groupby(b).min()
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    xe = np.interp(lat, east.index.to_numpy() * 0.2, east.to_numpy())
    xw = np.interp(lat, west.index.to_numpy() * 0.2, west.to_numpy())
    ins = shapely.contains_xy(g, lon, lat)
    return np.where(ins, "arc", np.where(lon > xe, "backarc", np.where(lon < xw, "forearc",
                    np.where(lon > (xe + xw) / 2, "backarc", "forearc"))))


def idini_soil(f0, a0, kind, vs30, cfg=CFG["idini"]):
    """Idini et al. (2017) soil type 1–6 from f0, the H/V amplitude and the curve type; 0 where f0 is missing."""
    f0, a0, vs30 = (np.asarray(x, float) for x in (f0, a0, vs30))
    kind = np.asarray(kind, object)
    flat = np.where(pd.isna(kind) | ~np.isin(kind, ["flat", "peak"]), a0 < cfg["hv_flat"], kind == "flat")
    tg = 1.0 / np.where(f0 > 0, f0, np.nan)
    st = np.zeros(len(f0), int)
    for hi, k in cfg["tg"][::-1]:
        st[tg < hi] = k
    st[flat] = np.where(vs30[flat] >= 900, 1, 2)
    st[~(f0 > 0)] = 0
    return st


def mechanism(c, cls):
    """strike, dip, rake of the plane used: interface the shallower plane, in-slab the steeper; the class default
    without a mechanism."""
    s = c[["strike1", "dip1", "rake1"]].to_numpy(float)
    t = c[["strike2", "dip2", "rake2"]].to_numpy(float)
    shallow = s[:, 1] <= t[:, 1]
    p = np.where(np.where(cls == "interface", shallow, ~shallow)[:, None], s, t)
    none = np.isnan(p).any(1)
    for k in CLASSES:
        m = none & (cls == k)
        p[m] = [np.nan, *CFG[k]["mech0"]]
    return p, ~none


def width(mag, cls):
    from openquake.hazardlib.scalerel import get_available_scalerel
    sr = get_available_scalerel()
    w = np.full(len(mag), np.nan)
    for k in CLASSES:
        m = cls == k
        r = sr[CFG[k]["msr"]]()
        w[m] = r.get_median_width(mag[m]) if hasattr(r, "get_median_width") else np.sqrt(r.get_median_area(mag[m], 0))
    return w


def ztor_nodes(s):
    if not isinstance(s, str) or "[" not in s:
        return np.nan
    v = np.array([x.strip(" []").split() for x in s.split(";") if x.strip(" []")], float)
    return np.nanmin(v[:, 2])


def rx_ry0(d):
    """Rx and Ry0 (the crustal models' hanging-wall terms) from a plane through the hypocentre with the event's strike,
    dip and the crustal scaling relation (aspect ratio 1), crustal events only (no other model reads them); without a
    strike, and for the other classes, Rx = −Rjb (footwall) and Ry0 = Rjb."""
    from openquake.hazardlib.geo import Mesh, Point
    from openquake.hazardlib.geo.surface import PlanarSurface
    from openquake.hazardlib.scalerel import get_available_scalerel
    sr = get_available_scalerel()
    rx, ry = -d.rjb.to_numpy(float).copy(), d.rjb.to_numpy(float).copy()
    for _, g in d.groupby("event_id"):
        e = g.iloc[0]
        if not np.isfinite(e.strike) or e.cls != "crustal":
            continue
        s = PlanarSurface.from_hypocenter(Point(e.hypo_lon, e.hypo_lat, max(e.hypo_depth, 0.5)), sr[CFG[e.cls]["msr"]](),
                                          e.mw, 1.0, e.strike % 360, e.dip, e.rake)
        m = Mesh(g.sta_lon.to_numpy(float), g.sta_lat.to_numpy(float), None)
        i = d.index.get_indexer(g.index)
        rx[i], ry[i] = s.get_rx_distance(m), s.get_ry0_distance(m)
    return rx, ry


def build(cfg=CFG):
    """Match, merge, class, screening. Returns the record table, the counts per step, the dropped records with the
    step that dropped them, and the unmatched events, duplicate pairs and Mw-review events."""
    S, imts = cfg["screen"], cfg["imts"]
    e, c = load_events(cfg), load_catalogue(cfg)
    i, dt, how = match(e, c, cfg["match"])
    e["cat_idx"], e["dt"], e["pass"] = i, dt, how
    un = e[i < 0][["EventID", "Latitude_deg", "Longitude_deg", "Depth_km", "Mw", "NoRecords"]]
    e = e[i >= 0].reset_index(drop=True)
    ce = c.iloc[e.cat_idx].reset_index(drop=True)
    for k in ["event_id", "lon", "lat", "depth", "depth_kind", "depth_assigned", "mw", "mw_kind", "cls", "sub_inslab",
              "strike1", "dip1", "rake1", "strike2", "dip2", "rake2"] + W:
        e["c_" + k] = ce[k].to_numpy()
    e["n_ff"] = e.groupby("c_event_id").EventID.transform("size")
    pairs = e[e.n_ff > 1].sort_values(["c_event_id", "t"])[["c_event_id", "EventID", "dt", "Mw", "c_mw", "NoRecords"]]

    # records
    cols = ["RecordID", "EventID", "StationID", "StationLatitude_deg", "StationLongitude_deg", "StationVs30_m_s",
            "Vs30Ind", "Repi_km_", "Rhyp_km_", "Rjb_km_", "Rrup_km_", "LowFrec_Filter_Hz_", "Tn", "PSa_RotD50",
            "EventLatitude_deg", "EventLongitude_deg", "EventDepth_km", "Mw"]
    r = pd.read_csv(ROOT / cfg["flatfiles"]["records"], usecols=cols, dtype={"EventID": str})
    n_all = len(r)
    tn = vec(r.Tn.iloc[0])
    assert (r.Tn == r.Tn.iloc[0]).all()
    sa = np.vstack([vec(s) if isinstance(s, str) else np.full(len(tn), np.nan) for s in r.PSa_RotD50])
    lc = np.vstack([vec(s)[:2] if isinstance(s, str) else [np.nan, np.nan] for s in r.LowFrec_Filter_Hz_])
    r["f_lc"] = np.nanmax(lc, 1)
    r["t_max"] = 1.0 / (S["lc_fac"] * r.f_lc)
    for k, T in imts.items():
        j = int(np.argmin(np.abs(tn - T)))
        assert abs(tn[j] - T) < 1e-6
        r[k] = np.where(sa[:, j] > 0, sa[:, j], np.nan)
    r = r.drop(columns=["Tn", "PSa_RotD50", "LowFrec_Filter_Hz_"])
    drop = [pd.DataFrame({"record_id": r.RecordID[~r.EventID.isin(e.EventID)], "step": "event not matched"})]
    r = r.merge(e[["EventID", "t", "dt", "pass", "n_ff"] + [k for k in e if k.startswith("c_")]], on="EventID")
    n_match = len(r)

    # duplicates: one record per station, from the flatfile entry closest in time to the catalogue origin
    r["adt"] = r.dt.abs()
    r = r.sort_values(["c_event_id", "StationID", "adt"])
    dup = r.duplicated(["c_event_id", "StationID"])
    drop.append(pd.DataFrame({"record_id": r.RecordID[dup], "step": "duplicate flatfile entry"}))
    r = r[~dup]

    # Mw check, flatfile against catalogue
    ev = r.groupby("c_event_id").agg(EventID=("EventID", "first"), mw_ff=("Mw", "first"), mw=("c_mw", "first"),
                                    cls=("c_cls", "first"), n=("RecordID", "size")).reset_index()
    bad = ev[(np.abs(ev.mw_ff - ev.mw) >= S["mw_tol"]) & (np.maximum(ev.mw_ff, ev.mw) >= S["mw_review"])]
    bad = bad.assign(dmw=bad.mw_ff - bad.mw)

    st = pd.read_csv(ROOT / cfg["flatfiles"]["stations"]).replace(-999, np.nan)
    st = st.rename(columns={"CodeSta": "StationID"})[["StationID", "f0_HVSR", "A0_HVSR", "TypeCurveHVSR"]]
    r = r.merge(st, on="StationID", how="left")
    cc = r.rename(columns={k: k[2:] for k in r if k.startswith("c_")})
    r["cls"], r["split"] = class_of(cc)

    # counts and drops at each step
    steps = [dict(step="flatfile records", cls="all", events=len(load_events(cfg)), records=n_all),
             dict(step="matched to the catalogue", cls="all", events=int((i >= 0).sum()), records=n_match),
             dict(step="after merging duplicate entries", cls="all", events=r.c_event_id.nunique(), records=len(r))]

    def count(lab, d):
        for k in CLASSES:
            g = d[d.cls == k]
            steps.append(dict(step=lab, cls=k, events=g.c_event_id.nunique(), records=len(g)))
        steps.append(dict(step=lab, cls="all", events=d.c_event_id.nunique(), records=len(d)))

    def keep(m, lab):
        drop.append(pd.DataFrame({"record_id": r.RecordID[~m], "step": lab}))
        return r[m].copy()

    r = keep(~r.c_event_id.isin(bad.c_event_id), f"|ΔMw| ≥ {S['mw_tol']}")
    steps.append(dict(step=f"|ΔMw| < {S['mw_tol']}", cls="all", events=r.c_event_id.nunique(), records=len(r)))
    r = keep(r.cls.notna(), "largest weight not a class scored")
    count("class scored", r)
    r = keep(r.c_mw >= S["mw_min"], f"Mw < {S['mw_min']}")
    count(f"Mw ≥ {S['mw_min']}", r)
    r = keep(r.Rrup_km_ <= S["rrup_max"], f"Rrup > {S['rrup_max']:.0f} km")
    count(f"Rrup ≤ {S['rrup_max']:.0f} km", r)
    for k, T in imts.items():
        r[k] = r[k].where(r[k].notna() & ((k == "PGA") | (T <= r.t_max)))
        for q in CLASSES:
            h = r[r[k].notna() & (r.cls == q)]
            steps.append(dict(step=f"usable at {k}", cls=q, events=h.c_event_id.nunique(), records=len(h)))
    r = keep(r[list(imts)].notna().any(axis=1), "no usable RotD50")
    count("usable at one measure", r)

    # event and rupture parameters
    out = pd.DataFrame({"record_id": r.RecordID, "event_id": r.c_event_id, "ff_event_id": r.EventID,
                        "station": r.StationID, "cls": r.cls, "split": r.split, "cat_cls": r.c_cls,
                        "w_interface": r.c_w_interface, "w_inslab": r.c_w_inslab, "sub_inslab": r.c_sub_inslab,
                        "mw": r.c_mw, "mw_ff": r.Mw, "mw_kind": r.c_mw_kind, "time": r.t, "dt_ff": r.dt,
                        "match_pass": r["pass"], "hypo_lon": r.c_lon, "hypo_lat": r.c_lat})
    d = r.c_depth.to_numpy(float).copy()
    src = np.where(np.isfinite(d), "catalogue", "")
    a = np.isnan(d) & np.isfinite(r.c_depth_assigned.to_numpy(float))
    d[a], src[a] = r.c_depth_assigned.to_numpy(float)[a], "catalogue, assigned"
    f = np.isnan(d)
    d[f], src[f] = r.EventDepth_km.to_numpy(float)[f], "flatfile"
    out["hypo_depth"], out["depth_src"] = d, src
    dh = km(r.EventLongitude_deg.to_numpy(), r.EventLatitude_deg.to_numpy(), r.c_lon.to_numpy(), r.c_lat.to_numpy())
    out["loc_dh"], out["loc_dz"] = dh, r.EventDepth_km.to_numpy() - d
    out["loc_flag"] = (dh > S["loc_km"]) | (np.abs(out.loc_dz) > S["loc_dz"])
    p, has = mechanism(r.rename(columns={k: k[2:] for k in r if k.startswith("c_")}), r.cls.to_numpy())
    out["strike"], out["dip"], out["rake"], out["mech"] = p[:, 0], p[:, 1], p[:, 2], has
    out["width"] = width(out.mw.to_numpy(), out.cls.to_numpy())
    nodes = load_events(cfg).set_index("EventID").Rupture_Lat_Lon_Dep_deg_deg_km
    zn = r.EventID.map(nodes).map(ztor_nodes).to_numpy(float)
    zc = np.maximum(d - 0.5 * out.width * np.sin(np.radians(out.dip)), 0)
    out["ztor"] = np.where(np.isfinite(zn), zn, zc)
    out["ztor_src"] = np.where(np.isfinite(zn), "rupture nodes", "hypocentre at mid-width")
    for k, n in [("repi", "Repi_km_"), ("rhypo", "Rhyp_km_"), ("rjb", "Rjb_km_"), ("rrup", "Rrup_km_")]:
        out[k] = r[n]
    out["sta_lon"], out["sta_lat"] = r.StationLongitude_deg, r.StationLatitude_deg
    out["rx"], out["ry0"] = rx_ry0(out)
    out["vs30"], out["vs30_code"] = r.StationVs30_m_s, r.Vs30Ind
    out["vs30measured"] = r.Vs30Ind == 1
    out["f0"], out["a0_hv"], out["hv_curve"] = r.f0_HVSR, r.A0_HVSR, r.TypeCurveHVSR
    out["arc_zone"] = arc_zone(out.sta_lon, out.sta_lat)
    out["backarc"] = out.arc_zone == "backarc"
    out["soiltype"] = idini_soil(out.f0, out.a0_hv, out.hv_curve, out.vs30)
    out["rvolc"] = 0.0
    out["f_lc"], out["t_max"] = r.f_lc, r.t_max
    for k in imts:
        out[k] = r[k]
    out = out.sort_values(["time", "station"]).reset_index(drop=True)
    return out, pd.DataFrame(steps), pd.concat(drop, ignore_index=True), dict(unmatched=un, pairs=pairs, review=bad)
