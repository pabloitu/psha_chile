"""Trial, not used by the pipeline. Our interface fits (full margin and the seven segments, tapered, ML, own b) on
declustered catalogues, and their source files for the bridge:
- nn, gk, gk_gruenthal, gk_uhrhammer: the declustered fits of stats-11 (fits_declustered.csv, stats.extend), as the
  rate-convention rows of our tornado;
- csn: cat-23 declustered with the CSN's windows, d <= 100 km 3^(m - 7) and |dt| <= 130 days 3^(m - 7) (bravo_2026
  eqs. 3-4, p. 30, from Poulos et al. 2019), largest event first, inside each family as our window methods, then
  refitted as stats.extend does (stats-11 tables, Mmax of the full catalogue);
- csn_complete: the same catalogue with the CSN's completeness (complete.py), their catalogue treatment as a whole.

Writes trials/interface_bridge/decluster.csv and sources/Od_<m>.xml (full margin, Strasser), Sd_<m>.xml (segments).

Usage: python trials/interface_bridge/decluster.py
"""
import re

import numpy as np
import pandas as pd

from psha9.interface import mfd as MF
from psha9.stats import decluster as D
from psha9.stats import extend as X
from psha9.stats import run as R

import bridge as B
import complete as CP

METHODS = ["nn", "gk", "gk_gruenthal", "gk_uhrhammer", "csn", "csn_complete"]
WIN = D.gk_window


def window(m, window="gk"):
    if window == "csn":
        f = 3.0 ** (np.asarray(m, float) - 7.0)
        return 100.0 * f, 130.0 * f
    return WIN(m, window)


def csn_catalogue(d):
    """The CSN windows on the events of Mw >= the declustering floor, in time order: mainshock flag per event."""
    D.gk_window = window
    D.S["methods"]["csn"] = {"kind": "gk", "window": "csn"}
    e = d[d.mw >= D.S["mmin"] - 1e-9].sort_values("t", kind="stable").reset_index(drop=True)
    _, o, _ = D.one(("csn", e, None))
    return o.set_index("event_id")


def files(name, fits):
    """Write Od_<name> (full margin) and Sd_<name> (segments) from fit dicts per unit."""
    fr = B.frames()
    o = {}
    for u, f in fits.items():
        c, n = MF.bins(f, 5.0)
        o[u] = (np.round(c, 2), np.asarray(n))
    c, n = o["interface"]
    if abs(c[0] - 5.0) > 1e-6 or not np.allclose(np.diff(c), 0.1):
        raise ValueError(f"{name}: margin MFD not on 0.1 bins from Mw 5.0")
    B.write(f"Od_{name}", [(fr["O"][0], n, "S")])
    t = CP.SEGFILE.read_text()
    for u in CP.UNITS[1:]:
        a = t.index(f'id="{u}_seg_full_own_taper_ml_seis"')
        e = t.index("</complexFaultSource>", a)
        t = t[:a] + re.sub(r"<incrementalMFD.*?</incrementalMFD>", CP.mfd_text(*o[u]), t[a:e], flags=re.S) + t[e:]
    t = re.sub(r'<complexFaultSource\s+id="antarctic[^"]*".*?</complexFaultSource>\s*', "", t, flags=re.S)
    t = re.sub(r'(<complexFaultSource\s+id=")', rf"\1Sd{METHODS.index(name)}_", t)
    (B.TD / "sources" / f"Sd_{name}.xml").write_text(t)
    return o


def main():
    rows = []
    x = pd.read_csv(CP.ST / "fits_declustered.csv")
    x = x[(x["shape"] == "taper") & x.unit.isin(CP.UNITS)]
    for m in METHODS[:4]:
        q = x[x.method == m].set_index("unit")
        fits = {u: MF.fit(q.loc[u]) for u in CP.UNITS}
        o = files(m, fits)
        f0 = (B.OURS / f"if_margin_{m}_own_taper_ml_seis_strasser.xml").read_text()
        a = f0.index('id="interface_margin')
        r0 = np.array(re.search(r"<occurRates>([^<]*)</occurRates>", f0[a:])[1].split(), float)
        if not np.allclose(o["interface"][1][:len(r0)], r0, rtol=1e-4):
            raise ValueError(f"{m}: margin MFD differs from if-05")
        rows += [dict(method=m, unit=u, b=fits[u]["b"], **{f"N{k:g}": float(o[u][1][o[u][0] > k - 0.051].sum())
                                                           for k in (5, 6, 7, 7.5, 8, 8.5, 9)}) for u in CP.UNITS]
    info, cat, dat, U, d, te, T, dec = X.setup(CP.ST)
    tops = {u: R.top(d, u) for u in CP.UNITS}
    o = csn_catalogue(d)
    k = d.event_id.map(o.mainshock).astype("boolean").fillna(False).to_numpy(bool)
    dd = X.declustered(d, k)
    for m in METHODS[4:]:
        fits = {}
        for u in CP.UNITS:
            Tu = dict(T)
            if m == "csn_complete":
                z = CP.CSN[CP.ZONE[u]]
                R.S["completeness"]["historical"] = z["hist"]
                Tu[U[u]["series"]] = [(5.0, z["m5"])]
            f = R.fit(dd, u, U[u], te, Tu, "taper", done={}, nboot=0, tops=tops)
            R.S["completeness"]["historical"] = CP.ALT["ref"]
            fits[u] = {q: f[q] for q in ("shape", "b", "rate", "m_lo", "mmax", "corner")}
        o2 = files(m, fits)
        rows += [dict(method=m, unit=u, b=fits[u]["b"], **{f"N{q:g}": float(o2[u][1][o2[u][0] > q - 0.051].sum())
                                                           for q in (5, 6, 7, 7.5, 8, 8.5, 9)}) for u in CP.UNITS]
    w = d[[c for c in d.columns if c == "w_interface"]].iloc[:, 0].to_numpy() > 0.5
    kept = dict(events_ge45=int((d.mw >= 4.5).sum()), kept_ge45=int(k[d.mw >= 4.5].sum()),
                interface_ge5=int((w & (d.mw >= 5)).sum()), interface_kept_ge5=int((w & (d.mw >= 5) & k).sum()),
                interface_ge7=int((w & (d.mw >= 7)).sum()), interface_kept_ge7=int((w & (d.mw >= 7) & k).sum()))
    c = pd.DataFrame(rows)
    c.to_csv(B.TD / "decluster.csv", index=False, float_format="%.6g")
    return c, kept


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    c, kept = main()
    print(kept)
    print(c.round(5).to_string(index=False))
