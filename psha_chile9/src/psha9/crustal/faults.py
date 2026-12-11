"""Single-fault sources and their MFDs (D-CR-07 to D-CR-12, D-MF-01 to D-MF-03). Ported from psha_chile8
model/faults/rates.py, compare.sources and model/crustal/faults.py.

Moment rate psi mu L W s, W = thickness / sin dip, the fault from the surface to the thickness; Mmax Leonard (2014) on
the fault area (the system area for a joined system) on the 0.1 grid (centres 6.0, 6.1, ...), plus the single-fault
pad; six MFD shapes, each scaled so the moment at the bin centres is the target; b of the crustal class. The measured
traces of the Magallanes-Fagnano system are one joined source; every other row is a source alone. Class of a source:
the crustal cell nearest to its midpoint. A source with no trace point in a crustal cell is dropped (D-CR-09).
"""
import math
from itertools import product

import numpy as np
import pandas as pd

from . import common as C
from . import smooth as S

F = C.FM
MU, MMIN, DM, NB = F["mu"], F["mmin"], C.DM, F["nbins"]
SHAPES = tuple(F["shapes"])
SP = F["shape_pars"]
# branches of the fault tree: psi x thickness x shape, equal weights (D-CR-12, D-LT-04)
BR = [(p, z, k) for p, z, k in product(F["psi"], F["thickness"], SHAPES)]
W = np.full(len(BR), 1.0 / len(BR))
# FaultQuake aspect-ratio rows (Pace and Peruzza 2002) and the row of each scaling relation, for the MASCSN budget
AR = [[3.0939, 1.2501], [-4.4543, 2.1992], [-7.096, 2.9807], [-2.3725, 1.9354]]
AR_ROW = {"WC94-N": 0, "WC94-R": 1, "WC94-S": 2, "WC94-A": 3, "LE10-D": 3, "LE10-S": 2, "LE10-SCR": 3}


def m0(m):
    return 10 ** (1.5 * np.asarray(m, float) + 9.05)


def leonard(area, rake):
    from openquake.hazardlib.scalerel.leonard2014 import Leonard2014_Interplate
    return Leonard2014_Interplate().get_median_mag(area, rake)


def on_grid(m):
    """Last bin centre: the bin of the 0.1 grid that holds m; at least MMIN."""
    return max(MMIN, round(MMIN + DM * math.floor((m - MMIN) / DM + 0.5 + 1e-9), 6))


def shape(kind, b, mmax):
    """
    Unscaled incremental rates of one MFD shape on the bin centres MMIN..mmax (cut at the edge mmax + DM / 2).

    al1, al2, al3: Anderson and Luco (1983) cumulative forms; yc: Youngs and Coppersmith (1985), box of 0.5 below the
    top edge (al2 where Mmax < MMIN + 0.6); tap: tapered GR with the corner at Mmax, extended by taper_pad (al2 where
    Mmax < MMIN + 0.2); u2: the UCERF2 Type-B form (WGCEP 2008, OFR 2007-1437 pp. 41-42): the share u2_char of the
    moment in a Gaussian centred on Mmax (the magnitude-area magnitude), sigma u2_sig, cut at u2_cut sigma, the rest
    in a truncated incremental GR from u2_gr_mmin to Mmax; all of it in the Gaussian where Mmax <= u2_gr_mmin.

    Returns
    -------
    (array, array)
        Bin centres and rates.
    """
    if (kind == "yc" and mmax - MMIN < 0.6 - 1e-9) or (kind == "tap" and mmax - MMIN < 0.2 - 1e-9):
        kind = "al2"
    bb = b * math.log(10.0)
    if kind == "tap":
        top = mmax + DM / 2 + SP["taper_pad"]
        e = np.round(np.arange(MMIN - DM / 2, top + DM / 2, DM), 6)
        cum = 10 ** (-b * (e - e[0])) * np.exp((m0(e[0]) - m0(e)) / m0(mmax))
        cum[-1] = 0.0
        return e[:-1] + DM / 2, cum[:-1] - cum[1:]
    top = mmax + DM / 2
    e = np.round(np.arange(MMIN - DM / 2, top + DM / 2, DM), 6)
    c = e[:-1] + DM / 2
    d = np.clip(top - e, 0.0, None)
    if kind == "al1":
        cum = np.exp(bb * d)
    elif kind == "al2":
        cum = np.exp(bb * d) - 1.0
    elif kind == "al3":
        cum = np.exp(bb * d) - 1.0 - bb * d
    elif kind == "yc":
        bx = top - 0.5
        f = lambda m: np.exp(-bb * m)
        cum = (f(e) - f(bx)) / bb + 0.5 * f(bx - 1.0)
        k = e >= bx - 1e-9
        cum[k] = (top - e[k]) * f(bx - 1.0)
    elif kind == "u2":
        sig, cut, r, m1 = SP["u2_sig"], SP["u2_cut"], SP["u2_char"], SP["u2_gr_mmin"]
        c = np.round(np.arange(MMIN, mmax + cut * sig + 1e-9, DM), 6)
        wc = np.where(np.abs(c - mmax) <= cut * sig + 1e-9, np.exp(-0.5 * ((c - mmax) / sig) ** 2), 0.0)
        wg = np.where((c >= m1 - 1e-9) & (c <= mmax + 1e-9), 10 ** (-b * c), 0.0)
        r = r if mmax > m1 + 1e-9 else 1.0
        nu = r * wc / (wc * m0(c)).sum()
        if r < 1:
            nu = nu + (1 - r) * wg / (wg * m0(c)).sum()
        return c, nu
    else:
        raise ValueError(kind)
    cum[-1] = 0.0
    return c, np.maximum(cum[:-1] - cum[1:], 0.0)


def mfd(kind, b, mmax, mo):
    """Rates of a shape scaled to the moment rate mo (N m / yr) at the bin centres."""
    c, r = shape(kind, b, mmax)
    return c, r * mo / (r * m0(c)).sum()


def grid(c, r, n=NB):
    """Rates on the fixed grid of centres MMIN + DM k, k < n."""
    out = np.zeros(n)
    k = np.rint((np.asarray(c) - MMIN) / DM).astype(int)
    np.add.at(out, k[k < n], r[k < n])
    return out


def branch(L, dip, rake, sr, b, z, psi, k, fixed=0.0, Lsr=None, pad=0.0, mx=None):
    """Rates on the fault grid of one branch, its Mmax and its moment rate (N m / yr): L km, sr mm/yr; `fixed` a
    moment rate taken as given, carried by the length Lsr that has no slip rate of its own (the MASCSN budget)."""
    Lsr = L if Lsr is None else Lsr
    W_ = z / math.sin(math.radians(dip))
    mx = on_grid(leonard(L * W_, rake) + pad) if mx is None else mx
    mo = psi * (MU * Lsr * 1e3 * W_ * 1e3 * sr * 1e-3 + fixed)
    return grid(*mfd(k, b, mx, mo)), mx, mo


def read(db):
    import geopandas as gpd
    q = F[db]
    f = C.ROOT / q["file"]
    g = gpd.read_file(f, layer=q["layer"]) if "layer" in q else gpd.read_file(f)
    g = g.set_crs("EPSG:4326") if g.crs is None else g.to_crs("EPSG:4326")
    return g.reset_index(drop=True)


def budget(x):
    """MASCSN moment budget of MASCSN rows (FaultQuake: mu sr min(L, LAR) T / sin dip, their thickness and scaling
    relation), N m / yr, on the trace as kept in B."""
    out = 0.0
    for y in x.itertuples():
        Wd = float(y.t_fq) / np.sin(np.radians(y.dip))
        a = AR[AR_ROW[y.scr_fq]]
        out += MU * float(y.sr) * 1e-3 * min(float(y.length), a[0] + a[1] * Wd) * 1e3 * Wd * 1e3
    return out


def bearing(p, q):
    lo1, la1, lo2, la2 = map(math.radians, (*p, *q))
    y = math.sin(lo2 - lo1) * math.cos(la2)
    x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(lo2 - lo1)
    return math.degrees(math.atan2(y, x)) % 360.0


def trace(x):
    """Trace of a source as a list of (lon, lat), dipping to its right (OpenQuake). One row: reversed where its right
    side contradicts dip_dir. Joined system: the segments ordered west to east, each run west to east, joined end
    to end (the gaps bridged by a straight line)."""
    segs = []
    for y in x.itertuples():
        c = [p[:2] for p in y.geometry.coords]
        segs.append(c if c[0][0] <= c[-1][0] else c[::-1])
    if len(segs) > 1:
        segs.sort(key=lambda c: c[0][0])
        return [p for c in segs for p in c]
    c, y = segs[0], x.iloc[0]
    if pd.notna(y.dip_dir) and y.dip < 90:
        right = (bearing(c[0], c[-1]) + 90.0) % 360.0
        if abs((right - float(y.dip_dir) + 180.0) % 360.0 - 180.0) > 90.0:
            c = c[::-1]
    return c


def sources(f, split_system=False):
    """
    One row per fault source of a database: the measured traces of the joined system as one source, every other row
    alone; L, dip (length-weighted), rake and class (of the longest member), the slip rate (length-weighted) and the
    MASCSN budget of the MASCSN rows, the trace and the member rows.
    """
    f = f.copy()
    mid = [g.interpolate(0.5, normalized=True) for g in f.geometry]
    f["lon"], f["lat"] = [p.x for p in mid], [p.y for p in mid]
    f["cls"] = C.cell_class(f.lon, f.lat)
    sysk = (f.system == F["system"]) & (f.sr_kind == "measured") & (not split_system)
    groups = [[i] for i in f.index[~sysk]] + ([list(f.index[sysk])] if sysk.any() else [])
    rows = []
    for g in groups:
        x = f.loc[g]
        j = int(np.argmax(x["length"].to_numpy()))
        L = float(x["length"].sum())
        m, o = x[x.src == "MASCSN26"] if "mascsn_id" in x else x.iloc[0:0], x[x.src != "MASCSN26"] if "mascsn_id" in x else x
        Lo = float(o["length"].sum())
        rows.append(dict(fid="+".join(x.fid) if len(g) > 1 else x.fid.iloc[0],
                         name=f"{F['system']} system" if len(g) > 1 else x["name"].iloc[0], cls=x.cls.iloc[j], L=L,
                         dip=float(np.average(x.dip, weights=x["length"])), rake=float(x.rake.iloc[j]),
                         sr=float((x.sr * x["length"]).sum() / L), sr_other=float((o.sr * o["length"]).sum() / Lo) if Lo > 0 else 0.0,
                         L_other=Lo, budget_mascsn=budget(m) if len(m) else 0.0, lon=float(x.lon.mean()), lat=float(x.lat.mean()),
                         system=len(g) > 1, trace=trace(x), members=list(x.fid), geometry=x.geometry.union_all()))
    return pd.DataFrame(rows)


def load(db, pad=0.0, split_system=False, mmax=None):
    """
    Sources of a database with the rates of every branch.

    Parameters
    ----------
    db : a key of `faults` in crustal.yaml ("A", "B")
    pad : float
        Single-fault Mmax pad on Leonard.
    split_system : bool
        The measured traces of the joined system as separate sources (the Fagnano comparison).
    mmax : dict, optional
        A fixed Mmax per class in place of Leonard (the class-maximum check).

    Returns
    -------
    (DataFrame, array (n, len(BR), NB))
        Sources inside the crustal grid (with b, mmax per thickness, Lsr, sr_used, fixed) and their branch rates.
    """
    s = sources(read(db), split_system)
    b = C.bvals()
    mm = F[db]["mm"]
    rr, mx = np.zeros((len(s), len(BR), NB)), {}
    for i, q in s.iterrows():
        fixed, Lsr, sr = (q.budget_mascsn, q.L_other, q.sr_other) if mm else (0.0, q.L, q.sr)
        s.loc[i, ["fixed", "Lsr", "sr_used"]] = fixed, Lsr, sr
        for j, (p, z, k) in enumerate(BR):
            rr[i, j], m, _ = branch(q.L, q.dip, q.rake, sr, b[q.cls], z, p, k, fixed, Lsr, pad, None if mmax is None else mmax[q.cls])
            mx[(i, z)] = m
    s["b"] = [b[c] for c in s.cls]
    for z in F["thickness"]:
        s[f"mmax{z:g}"] = [mx[(i, z)] for i in s.index]
    g = C.grid()
    keep = np.array([(S.cells(g.lon.to_numpy(), g.lat.to_numpy(), *np.asarray(t).T) >= 0).any() for t in s.trace])
    if (~keep).any():
        print(db, "outside the crustal grid, not sources:", ", ".join(s.fid[~keep]), flush=True)
    return s[keep].reset_index(drop=True), rr[keep]


def n_ge(r, M):
    return r[..., C.FC >= M - 1e-6].sum(axis=-1)


def moment(r):
    return (r * m0(C.FC)).sum(axis=-1)


def summary(db, s, rr):
    """Per class and domain-wide: weighted mean, lowest and highest branch of N(>= 6, 6.5, 7) and the moment rate."""
    out = []
    for cl in C.CLASSES + ("all",):
        k = np.ones(len(s), bool) if cl == "all" else (s.cls == cl).to_numpy()
        tot = rr[k].sum(axis=0)
        o = dict(db=db, cls=cl, sources=int(k.sum()))
        for M, key in ((6.0, "N6"), (6.5, "N65"), (7.0, "N7")):
            v = n_ge(tot, M)
            o[key], o[key + "_lo"], o[key + "_hi"] = float(W @ v), float(v.min()), float(v.max())
        v = moment(tot)
        o["mo"], o["mo_lo"], o["mo_hi"] = float(W @ v), float(v.min()), float(v.max())
        out.append(o)
    return out


def table(db, s, rr):
    """One row per source: the weighted-mean N(>= 6, 6.5, 7), the branch range at Mw 6 and the moment rate."""
    mean = np.tensordot(W, rr, axes=(0, 1))
    n6 = n_ge(rr, 6.0)
    cols = {f"mmax{z:g}": s[f"mmax{z:g}"] for z in F["thickness"]}
    return pd.DataFrame({"db": db, "fid": s.fid, "name": s.name, "cls": s.cls, "L": s.L, "dip": s.dip, "rake": s.rake,
                         "sr": s.sr_used, "b": s.b, **cols, "N6": n_ge(mean, 6.0), "N6_lo": n6.min(1), "N6_hi": n6.max(1),
                         "N65": n_ge(mean, 6.5), "N7": n_ge(mean, 7.0), "mo": moment(mean), "lon": s.lon, "lat": s.lat})
