"""Shared pieces of the IS stage: the settings, the runs it reads, the in-slab events with their sub-class weights,
the completeness table of the pattern, the cells, the fits as bin lists and the nodal planes. Ported from psha_chile8
model/inslab/build.py (inputs, fits, mfd) and fits/gr.py (load)."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
import yaml
from scipy import stats

from ..stats import gr as G
from ..stats.run import decyear, table_of

ROOT = Path(__file__).resolve().parents[3]
CFG = yaml.safe_load((ROOT / "config" / "inslab.yaml").read_text())
MODEL = yaml.safe_load((ROOT / "config" / "model.yaml").read_text())["inslab"]
CLASSES = CFG["classes"]
DM = CFG["grid"]["dm"]
FT = CFG["fits"]


def runs(cat="ref"):
    """Paths of the runs read: the reference base, or a catalogue row of `catalogues` ("nll", "band20")."""
    r = {k: ROOT / CFG[k] for k in ("stats", "catalog", "data")}
    if cat != "ref":
        r.update({k: ROOT / v for k, v in CFG["catalogues"][cat].items()})
    return r


def out_dir():
    return ROOT / "runs" / "inslab" / CFG["run"]


def area(R):
    f = json.loads((R["data"] / "inslab_area.geojson").read_text())["features"]
    return shapely.union_all([shapely.geometry.shape(x["geometry"]) for x in f])


def catalogue(R, mlow=None):
    """Events from Mw `mlow` in time order, decimal year `t`, a weight `W_<class>` per in-slab sub-class (class
    weight inside the in-slab area, as the STATS units); `attrs["te"]` the end of the catalogue."""
    d = pd.read_csv(R["catalog"] / "catalog.csv", low_memory=False)
    te = float(decyear(d.time).max()) + 1 / 366
    if mlow is not None:
        d = d[d.mw >= mlow - 1e-9].copy()
    d["mw"], d["t"] = d.mw.round(1), decyear(d.time)
    ins = shapely.contains_xy(area(R), d.lon.to_numpy(), d.lat.to_numpy())
    for c in CLASSES:
        d["W_" + c] = (d.w_inslab.fillna(0) * (d.sub_inslab == c) * ins).to_numpy(float)
    d = d.sort_values("t", kind="stable").reset_index(drop=True)
    d.attrs["te"] = te
    return d


def full_table(R):
    """The margin table with the historical steps, from the fit floor up (the pattern, D-IS-03)."""
    c = pd.read_csv(R["stats"] / "completeness_steps.csv")
    c = c[c.series == "margin"]
    t = table_of(dict(series="margin"), {"margin": list(zip(c.mw_from.astype(float), c.complete_since.astype(float)))})
    return [(float(m), float(y)) for m, y in t]


def mainshocks(R, method):
    x = pd.read_csv(R["stats"] / f"declustered_{method}.csv")
    return set(x.event_id[x.mainshock])


def nest_r(lon, lat):
    N = CFG["pattern"]["nest"]
    return np.hypot((np.asarray(lon) - N["lon"]) * np.cos(np.radians(lat)), np.asarray(lat) - N["lat"])


def domain(g, c):
    """Cells of a sub-class: shallow and intermediate over all in-slab cells, the nest its region (D-IS-02)."""
    if c == "jujuy_nest":
        return nest_r(g.lon, g.lat) <= CFG["pattern"]["nest"]["radius_deg"]
    return g.top.notna().to_numpy()


def fit(R, c, shape=None, rates="full", pad=None, method=None):
    """
    The fit of a sub-class as a gr dict, with its row (for the (a, b) covariances).

    rates "full": fits.csv, or fits_pad.csv with `pad`; "declustered": the row of `method` (default the reference
    declustering) in fits_declustered.csv.
    """
    shape = shape or FT["shape"]
    if rates == "declustered":
        t = pd.read_csv(R["stats"] / "fits_declustered.csv")
        s = (t.unit == c) & (t["shape"] == shape) & (t.method == (method or FT["declustered"]))
    elif pad is not None and abs(pad - FT["pad"]) > 1e-9:
        t = pd.read_csv(R["stats"] / "fits_pad.csv")
        s = (t.unit == c) & (t["shape"] == shape) & np.isclose(t.pad, pad)
    else:
        t = pd.read_csv(R["stats"] / "fits.csv")
        s = (t.unit == c) & (t["shape"] == shape)
    assert s.sum() == 1, (c, shape, rates, pad, method)
    r = t[s].iloc[0]
    f0 = pd.read_csv(R["stats"] / "fits.csv").query("unit == @c and shape == @shape").iloc[0]
    return dict(shape=shape, b=float(r.b), rate=float(r.rate_mlo), m_lo=float(f0.m_lo), mmax=float(r.mmax) + DM / 2,
                corner=float(r.corner) if shape == "taper" else None, mmax_bin=float(r.mmax), row=r, row0=f0)


def ab_variant(f, ab, unc=""):
    """
    The (a, b) branch of a fit (D-IF-07): the expected (a, b) given the rate at the controlling magnitude at its 5th
    or 95th percentile, under the covariance of (a, b) of one uncertainty method (columns prefixed `unc`, D-STA-08);
    the corner is kept. Ported from psha_chile8 model/inslab/build.py (mfd).
    """
    if ab == "ml":
        return dict(f)
    r, r0 = f["row"], f["row0"]
    cov = lambda k: float(r[unc + k]) if unc + k in r and pd.notna(r[unc + k]) else float(r0[unc + k])
    mc = min(FT["ab_m"], f["mmax_bin"] - FT["ab_below_mmax"])
    C = np.array([[cov("var_a"), cov("cov_ab")], [cov("cov_ab"), cov("var_b")]])
    v = np.array([1.0, -(mc - DM / 2)])
    da, db = stats.norm.ppf(int(ab[1:]) / 100) * (C @ v) / np.sqrt(v @ C @ v)
    a = float(r.a) + da if "a" in r else np.log10(f["rate"]) + f["b"] * f["m_lo"] + da
    b = f["b"] + db
    n = 10 ** (a - b * f["m_lo"])
    o = dict(f, b=b, a=a, mc=mc)
    o["rate"] = n * (1 - 10 ** (-b * (f["mmax"] - f["m_lo"]))) if f["shape"] == "trunc" else n
    return o


def mfd(f):
    """Bin centres from the source Mmin and yearly rates (D-STA-11): the cut list ends at Mmax, the tapered list at
    Mmax + taper_end, its last bin carrying the whole rate of the line from that bin up."""
    m0 = CFG["grid"]["mmin"]
    top = round(f["mmax_bin"] + (FT["taper_end"] if f["shape"] == "taper" else 0.0), 2)
    c = np.round(m0 + DM * np.arange(int(round((top - m0) / DM)) + 1), 2)
    n = f["rate"] * (G.surv(f, c - DM / 2) - G.surv(f, c + DM / 2))
    n[-1] = f["rate"] * G.surv(f, c[-1] - DM / 2)
    return c, n


def planes(R):
    """Nodal planes per sub-class, (probability, strike, dip, rake) rows (D-IS-07)."""
    t = pd.read_csv(R["stats"] / "npd.csv")
    return {c: t[t.cls == c][["weight", "strike", "dip", "rake"]].to_numpy(float) for c in CLASSES}


def cities():
    import geopandas as gpd
    c = gpd.read_file(ROOT / CFG["checks"]["cities"])
    return {n: (float(p.x), float(p.y)) for n, p in zip(c["name"], c.geometry)}
