"""Shared pieces of the CR stage: the settings, the frozen runs it reads, the catalogue with class weights, the
completeness tables, the class fits as bin lists on the source grid, the nodal planes and the crustal grid.
Ported from psha_chile8 model/crustal/background.py (inputs, fits, lists) and fits/gr.py (load)."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
import yaml
from scipy.spatial import cKDTree

from ..stats import gr as G
from ..stats.run import decyear, table_of

ROOT = Path(__file__).resolve().parents[3]
CFG = yaml.safe_load((ROOT / "config" / "crustal.yaml").read_text())
MODEL = yaml.safe_load((ROOT / "config" / "model.yaml").read_text())["crustal"]
RUNS = {k: ROOT / CFG[k] for k in ("stats", "catalog", "data")}


def runs(cat="ref"):
    """Paths of the runs read: the reference base, or a catalogue row of `catalogues` (the NonLinLoc twin "nll", the
    interface band "band20"), the row's stats and catalogue runs over the reference ones."""
    r = {k: ROOT / CFG[k] for k in ("stats", "catalog", "data")}
    if cat != "ref":
        r.update({k: ROOT / v for k, v in CFG["catalogues"][cat].items() if k in ("stats", "catalog", "data")})
    return r
CLASSES = tuple(CFG["classes"])
DM = CFG["grid"]["dm"]
CENTRES = np.round(CFG["grid"]["mmin"] + DM * np.arange(CFG["grid"]["n"]), 2)
FT = CFG["fits"]
FM = CFG["faults"]
# bin centres of the fault lists
FC = np.round(FM["mmin"] + DM * np.arange(FM["nbins"]), 2)
WCOLS = [f"W_{c}" for c in CLASSES]


def out_dir():
    return ROOT / "runs" / "crustal" / CFG["run"]


def area():
    """The crustal source area of the DATA run."""
    f = json.loads((RUNS["data"] / "crustal_area.geojson").read_text())["features"]
    return shapely.union_all([shapely.geometry.shape(x["geometry"]) for x in f])


def catalogue(mlow=5.0):
    """Events of the catalogue from Mw `mlow` in time order, decimal year `t`, a weight `W_<class>` per crustal class
    (class weight inside the crustal area, D-DAT-01); `attrs["te"]` the end of the catalogue."""
    d = pd.read_csv(RUNS["catalog"] / "catalog.csv", low_memory=False)
    te = float(decyear(d.time).max()) + 1 / 366
    d = d[d.mw >= mlow - 1e-9].copy()
    d["mw"], d["t"] = d.mw.round(1), decyear(d.time)
    ins = shapely.contains_xy(area(), d.lon.to_numpy(), d.lat.to_numpy())
    for c in CLASSES:
        d["W_" + c] = (d.w_crustal.fillna(0) * (d.sub_crustal == c) * ins).to_numpy(float)
    d = d.sort_values("t", kind="stable").reset_index(drop=True)
    d.attrs["te"] = te
    return d


def crustal(d):
    """The events with a crustal class weight."""
    return d[d[WCOLS].sum(axis=1) > 0].reset_index(drop=True)


def tables():
    """Completeness tables, lists of (magnitude from, complete since) from the fit floor up: `fit` the table of the
    crustal fits (the `steps` of fits.csv, one table for the four classes), `full` the margin table with the
    historical steps (the pattern, D-IS-03)."""
    t = pd.read_csv(RUNS["stats"] / "fits.csv")
    s = set(t[t.unit.isin(CLASSES)].steps)
    assert len(s) == 1, s
    fit = sorted((float(m), float(y)) for m, y in (x.split(" from ") for x in s.pop().split(", ")))
    c = pd.read_csv(RUNS["stats"] / "completeness_steps.csv")
    c = c[c.series == "margin"]
    full = table_of(dict(series="margin"), {"margin": list(zip(c.mw_from.astype(float), c.complete_since.astype(float)))})
    return dict(fit=fit, full=[(float(m), float(y)) for m, y in full])


def mainshocks(method):
    x = pd.read_csv(RUNS["stats"] / f"declustered_{method}.csv")
    return set(x.event_id[x.mainshock])


def fit(c, shape=None, rates="full", pad=None):
    """
    The fit of a STATS unit (a class, or a regional unit such as arc_lofs) as a gr dict (D-CR-01, D-CR-02, D-CR-06).

    Parameters
    ----------
    c : str
        Unit of the STATS tables.
    shape : "taper" or "trunc"
        Default the reference shape.
    rates : "full" or "declustered"
        The full-catalogue row, or the declustered row of the reference method.
    pad : float, optional
        A class Mmax pad other than the main table (the rows of fits_pad.csv).

    Returns
    -------
    dict : shape, b, rate (at and above m_lo), m_lo, mmax (the edge), corner, mmax_bin (the last bin centre), nev
    (events), n (weighted complete counts), unit, cls, row
    """
    shape = shape or FT["shape"]
    fixed = FT["mmax_fixed"].get(unit_class(c))
    if rates == "declustered":
        t = pd.read_csv(RUNS["stats"] / "fits_declustered.csv")
        s = (t.unit == c) & (t["shape"] == shape) & (t.method == FT["declustered"])
    elif pad is not None and fixed is None:
        t = pd.read_csv(RUNS["stats"] / "fits_pad.csv")
        s = (t.unit == c) & (t["shape"] == shape) & (t.pad == pad)
    else:
        t = pd.read_csv(RUNS["stats"] / "fits.csv")
        s = (t.unit == c) & (t["shape"] == shape)
    assert s.sum() == 1, (c, shape, rates, pad)
    r = t[s].iloc[0]
    f = pd.read_csv(RUNS["stats"] / "fits.csv").query("unit == @c").iloc[0]
    m_lo = float(r.m_lo) if "m_lo" in r else float(f.m_lo)
    mx, corner = float(r.mmax), float(r.corner) if shape == "taper" else None
    if fixed is not None:
        assert abs(mx - fixed) < 1e-6, (c, rates, pad, mx, fixed)
    return dict(shape=shape, b=float(r.b), rate=float(r.rate_mlo), m_lo=m_lo, mmax=mx + DM / 2, corner=corner, mmax_bin=mx,
                nev=int(r.events if "events" in r else f.events), n=float(r.counted if "counted" in r else f.counted), unit=c, cls=unit_class(c), row=r)


def mfd(f):
    """Yearly rate per bin on CENTRES from a fit (D-STA-11): the cut line ends at Mmax; the tapered line at
    Mmax + taper_end, its last bin carrying the whole rate of the line from that bin up."""
    top = round(f["mmax_bin"] + (FT["taper_end"] if f["shape"] == "taper" else 0.0), 2)
    r = G.rates(f)[G.kbin(CENTRES)]
    s = CENTRES <= top + 1e-6
    r = np.where(s, r, 0.0)
    if f["shape"] == "taper":
        r[np.flatnonzero(s)[-1]] = float(G.n_ge(f, top))
    return r


def bvals():
    """b of the fault MFDs: the b of the class fit (reference shape; Patagonia carries the family b, D-STA-12)."""
    return {c: fit(c)["b"] for c in CLASSES}


def class_mmax(pad=None):
    """Class Mmax (last bin centre) at the main pad, or at a pad row."""
    return {c: fit(c, pad=pad)["mmax_bin"] for c in CLASSES}


def grid():
    return pd.read_csv(RUNS["data"] / "crustal_grid.csv")[["lon", "lat"]]


def cells():
    """The crustal cells with their class shares and class (stats, D-CR-04)."""
    return pd.read_csv(RUNS["stats"] / "crustal_cell_class.csv")


def cell_class(lon, lat):
    """Class of the nearest crustal cell of each point."""
    k = cells()
    _, i = cKDTree(np.c_[k.lon, k.lat]).query(np.c_[np.asarray(lon, float), np.asarray(lat, float)])
    return k.cls.to_numpy()[i]


def planes():
    """Nodal planes per class, (weight, strike, dip, rake) rows, with the arc_north part (D-CR-05)."""
    t = pd.read_csv(RUNS["stats"] / "npd.csv")
    return {c: t[t.cls == c][["weight", "strike", "dip", "rake"]].to_numpy(float) for c in list(CLASSES) + ["arc_north"]}


def plane_key(cls, lat):
    """The plane set of a cell: its class, the arc north of the split the arc_north set."""
    return np.where((np.asarray(cls) == "arc") & (np.asarray(lat, float) > CFG["background"]["arc_north"]), "arc_north", cls)


def cities():
    import geopandas as gpd
    c = gpd.read_file(ROOT / CFG["join"]["cities"])
    return {n: (float(p.x), float(p.y)) for n, p in zip(c["name"], c.geometry)}


def hist_count(d, u, b, M, y):
    """Weighted count (unit and magnitude-error weights with b) of the unit's events of Mw >= M (bin centre) since y."""
    w = weight(d, u) * G.magw(d.mw_sigma.fillna(0).to_numpy(), b)
    return float(w[(d.mw.to_numpy() >= M - 0.05) & (d.t.to_numpy() >= y)].sum())


# regions: the faults are compared with the seismicity of their own region (Pablo, 26 Nov)
RG = CFG["regions"]
REGIONS = {"forearc_inland": "forearc", "forearc_offshore": "forearc", "arc_north": "arc", "lofs": "arc", "backarc": "backarc", "patagonia": "patagonia"}
UNITS = list(CLASSES) + [r for r in REGIONS if r not in CLASSES]
_cache = {}


def land():
    if "land" not in _cache:
        import geopandas as gpd
        _cache["land"] = gpd.read_file(ROOT / RG["land"]).union_all()
    return _cache["land"]


def region_of(cls, lon, lat):
    """Region of points of a class: forearc inland / offshore by the land polygon, arc north of lofs_lat / lofs."""
    cls = np.asarray(cls, object)
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    on = shapely.contains_xy(land(), lon, lat)
    out = cls.copy()
    out[(cls == "forearc") & on], out[(cls == "forearc") & ~on] = "forearc_inland", "forearc_offshore"
    out[(cls == "arc") & (lat < RG["lofs_lat"])], out[(cls == "arc") & (lat >= RG["lofs_lat"])] = "lofs", "arc_north"
    return out


def unit_class(u):
    return REGIONS.get(u, u)


def weight(d, u):
    """Weight of the events in a unit: the class weight, times the region condition for a region."""
    c = unit_class(u)
    w = d[f"W_{c}"].to_numpy()
    if u in CLASSES:
        return w
    return w * (region_of(np.full(len(d), c, object), d.lon.to_numpy(), d.lat.to_numpy()) == u)


# the STATS regional units (stats-11, D-ORC-05) of the regions, and the regions that are a class minus a unit
STATS_REGION = {"lofs": "arc_lofs", "forearc_inland": "forearc_inland"}
REST = {"arc_north": ("arc", "lofs"), "forearc_offshore": ("forearc", "forearc_inland")}


def region_fit(r, shape=None, rates="full", pad=None):
    """
    Fit of a region from STATS: the row of its regional unit (the class's b, table, Mmax and corner; the region's own
    rate), or, for the rest of a class, the class row with the unit's rate and counts taken off.
    """
    if r in CLASSES:
        return fit(r, shape, rates, pad)
    if r in STATS_REGION:
        return {**fit(STATS_REGION[r], shape, rates, pad), "unit": r}
    c, u = REST[r]
    fc, fu = fit(c, shape, rates, pad), region_fit(u, shape, rates, pad)
    return {**fc, "rate": fc["rate"] - fu["rate"], "nev": fc["nev"] - fu["nev"], "n": fc["n"] - fu["n"], "unit": r, "row": None}


def unit_fit(u, shape=None, rates="full", pad=None):
    return fit(u, shape, rates, pad) if u in CLASSES else region_fit(u, shape, rates, pad)
