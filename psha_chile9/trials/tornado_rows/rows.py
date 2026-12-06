"""Trial, not used by the pipeline. Interface tornado rows prepared, not run (Pablo, 3 Dec: "dont run tornado yet, just
save what will be included therein"). Each row refits our margin and the seven segments as stats-11 does (tapered ML,
own b, cat-23, the measured Mc(t) steps of stats-11) with one change, and writes the margin source files of the
reference path (if-05 if_margin_full_own_taper_ml_seis_<msr>.xml, Strasser and Allen-Hayes, the scaling kept by Pablo
on 3 Dec) with the refitted MFD:
- mags: 1575 Mw 9.0 (hocking_2021 pp. 2, 8; CAT 3 Dec, Q3) and 1751 Mw 8.5 (lomnitz_2004 p. 370; CAT 3 Dec, Q2), the
  D-STA-03 table;
- hg: the historical steps of Hakimhashemi-Grünthal: 7.0 from 1904 and 7.5 from 1834 (stats-11 historical_checks),
  8.0 from 1730 (Mw >= 8 as one class, 26 events: the only class above 8 with enough events), no 8.5 step (11 events,
  too few: hakimhashemi_2012 Table 1, p. 2539), cat-23 magnitudes.
Segment rows (Pablo, 3 Dec, Q14: "Agreed, add it to the tornado analysis"), against the segment path of the tree
(if-05 if_seg_full_own_taper_ml_seis_<msr>.xml):
- seg_area: every segment takes the full margin's rate per unit area and its b, with its own Mmax and corner (the
  margin's fit shared out by fault area; areas of stats-11 moment_rates.csv);
- seg3rec: seg3's MFD scaled to its own record of Mw >= 7 (observed / expected inside the table), the bound of Q14.
The CSN magnitudes row is the bridge's (trials/interface_bridge/sources/Oa_ours_theirmags_ours_T11.xml). floors():
the margin b and rates against the fit floor, ours and with the CSN magnitudes (the Mw 5-6 question, CAT 3 Dec).

Writes trials/tornado_rows/fits.csv, floors.csv, segs.csv, rows.csv and sources/<row>_<msr>.xml.

Usage: python trials/tornado_rows/rows.py <build|floors|segs>
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parent / "interface_bridge"))
import catalogue as CA
import complete as CP

from psha9.interface import mfd as MF
from psha9.stats import run as R

BR = TD.parent / "interface_bridge" / "sources"
IF5 = CP.ROOT / "runs" / "interface" / "if-05" / "nrml"
MSR = ("strasser", "allenhayes")
REF = [[7.0, 1905], [7.5, 1830], [8.5, 1550]]
ROWS = {"ref": dict(hist=REF, mags={}),
        "mags": dict(hist=REF, mags={"1575-12-16": 9.0, "1751-05-25": 8.5}),
        "hg": dict(hist=[[7.0, 1904], [7.5, 1834], [8.0, 1730]], mags={})}


LIST = [
    dict(family="interface", level="catalogue", row="mags", value="1575 Mw 9.0, 1751 Mw 8.5, D-STA-03 table",
         sources="trials/tornado_rows/sources/mags_{strasser,allenhayes}.xml", against="reference margin path",
         basis="hocking_2021 pp. 2, 8; lomnitz_2004 p. 370; D-CAT-26", status="prepared, not run"),
    dict(family="interface", level="completeness", row="hg", value="7.0 from 1904, 7.5 from 1834, 8.0 from 1730, no 8.5 step",
         sources="trials/tornado_rows/sources/hg_{strasser,allenhayes}.xml", against="reference margin path",
         basis="hakimhashemi_2012 (stats-11 historical_checks; Mw >= 8 as one class)", status="prepared, not run"),
    dict(family="interface", level="catalogue", row="csn_mags", value="the CSN Mw on matched events, stats-11 tables held",
         sources="trials/tornado_rows/sources/csn_mags_{strasser,allenhayes}.xml", against="reference margin path",
         basis="D-CAT-26; HAZ_02 Q6", status="prepared, not run"),
    dict(family="interface", level="segment rates", row="seg_area",
         value="each segment the margin's rate per unit area and b, own Mmax", sources="trials/tornado_rows/sources/seg_area_{strasser,allenhayes}.xml",
         against="segment path (seismic, own b)", basis="Q14; pagani_etal_2021 p. 230, rollins_2024 pp. 151-154, petersen_2024 p. 30",
         status="prepared, not run"),
    dict(family="interface", level="segment rates", row="seg3rec", value="seg3 scaled to its own Mw >= 7 record (x 0.435)",
         sources="trials/tornado_rows/sources/seg3rec_{strasser,allenhayes}.xml", against="segment path (seismic, own b)",
         basis="Q14 bound", status="prepared, not run"),
    dict(family="inslab", level="depth", row="from50", value="in-slab hypocentres from 50 km down",
         sources="trials/inslab_coast/sources/{slab,nest}_cut50.xml; job trials/inslab_coast/jobs/row_is_from50",
         against="row_is_reference", basis="D-IS-13; bravo_2026 p. 38", status="prepared; run stopped 3 Dec (calc 735)"),
]


def refit(d, U, T, te, hist):
    R.S["completeness"]["historical"] = hist
    out = {}
    for u in CP.UNITS:
        f = R.fit(d, u, dict(U[u]), te, T, "taper", done={}, nboot=0)
        c, n = MF.bins({k: f[k] for k in ("shape", "b", "rate", "m_lo", "mmax", "corner")}, 5.0)
        out[u] = dict(fit=f, c=np.round(c, 2), n=np.asarray(n), table=R.TB.text(R.table_of(U[u], T)))
    R.S["completeness"]["historical"] = REF
    return out


def margin(name, n, msr, grow=False):
    t = (IF5 / f"if_margin_full_own_taper_ml_seis_{msr}.xml").read_text()
    a = t.index('id="interface_margin_full_own_taper_ml_seis"')
    e = t.index("</complexFaultSource>", a)
    r0 = np.array(re.search(r"<occurRates>([^<]*)</occurRates>", t[a:e])[1].split(), float)
    if len(r0) != len(n) and not grow:
        raise ValueError(f"{name}: {len(n)} bins against {len(r0)} in if-05")
    t = t[:a] + re.sub(r"<occurRates>[^<]*</occurRates>", "<occurRates>" + " ".join(f"{x:.8e}" for x in n)
                       + "</occurRates>", t[a:e]) + t[e:]
    return re.sub(r'(<complexFaultSource\s+id=")', rf"\1{name}_", t), r0


def build():
    d0, U, T, te = CP.setup()
    (TD / "sources").mkdir(parents=True, exist_ok=True)
    rows = []
    for name, v in ROWS.items():
        d = d0.copy()
        for day, mw in v["mags"].items():
            k = d.time.astype(str).str.startswith(day) & (d.mw >= 8.0)
            if k.sum() != 1:
                raise ValueError(f"{day}: {k.sum()} events")
            print(f"{name}: {day} Mw {d.loc[k, 'mw'].iloc[0]} -> {mw}")
            d.loc[k, "mw"] = mw
        F = refit(d, U, T, te, v["hist"])
        for u, x in F.items():
            f = x["fit"]
            rows.append(dict(row=name, unit=u, table=x["table"], b=f["b"], corner=f["corner"], mmax=f["mmax"],
                             events=f["nev"], **{f"N{m:g}": float(x["n"][x["c"] > m - 0.051].sum())
                                                for m in (5, 6, 7, 7.5, 8, 8.5, 9)}))
        if name == "ref":
            continue
        for msr in MSR:
            t, r0 = margin(name, F["interface"]["n"], msr)
            (TD / "sources" / f"{name}_{msr}.xml").write_text(t)
    c = (BR / "Oa_ours_theirmags_ours_T11.xml").read_text()
    n = np.array(re.search(r"<occurRates>([^<]*)</occurRates>", c)[1].split(), float)
    for msr in MSR:
        (TD / "sources" / f"csn_mags_{msr}.xml").write_text(margin("csn_mags", n, msr, grow=True)[0])
    rows.append(dict(row="csn_mags", unit="interface", table="stats-11 tables held", events=np.nan, mmax=np.nan,
                     **{f"N{m:g}": float(n[np.round(5.0 + 0.1 * np.arange(len(n)), 2) > m - 0.051].sum())
                        for m in (5, 6, 7, 7.5, 8, 8.5, 9)}))
    x = pd.DataFrame(rows)
    r = x[x.row == "ref"].set_index("unit")
    t0 = (IF5 / f"if_margin_full_own_taper_ml_seis_{MSR[0]}.xml").read_text()
    a = t0.index('id="interface_margin_full_own_taper_ml_seis"')
    q0 = np.array(re.search(r"<occurRates>([^<]*)</occurRates>", t0[a:])[1].split(), float)
    if not np.isclose(r.loc["interface", "N5"], q0.sum(), rtol=1e-4):
        raise ValueError("ref margin differs from if-05")
    x["db"] = x.b - x.unit.map(r["b"])
    for c in ("N7", "N8", "N8.5", "N9"):
        x[f"{c} vs ref"] = x[c] / x.unit.map(r[c]) - 1
    x.to_csv(TD / "fits.csv", index=False, float_format="%.6g")
    pd.DataFrame(LIST).to_csv(TD / "rows.csv", index=False)
    return x


def segfile(name, F, msr):
    """The if-05 segment file of the reference path with the MFDs of F (unit -> (centres, rates)), ids prefixed."""
    t = (IF5 / f"if_seg_full_own_taper_ml_seis_{msr}.xml").read_text()
    for u, (c, n) in F.items():
        a = t.index(f'id="{u}_seg_full_own_taper_ml_seis"')
        e = t.index("</complexFaultSource>", a)
        k = n > 0
        mfd = (f'<incrementalMFD minMag="{c[k][0]:.2f}" binWidth="0.10">\n                <occurRates>'
               + " ".join(f"{x:.8e}" for x in n[k]) + "</occurRates>\n            </incrementalMFD>")
        t = t[:a] + re.sub(r"<incrementalMFD.*?</incrementalMFD>", mfd, t[a:e], flags=re.S) + t[e:]
    return re.sub(r'(<complexFaultSource\s+id=")', rf"\1{name}_", t)


def segs():
    from psha9.stats import gr as G
    d, U, T, te = CP.setup()
    A = pd.read_csv(CP.ST / "moment_rates.csv").drop_duplicates("unit").set_index("unit").area_km2
    fm = R.fit(d, "interface", dict(U["interface"]), te, T, "taper", done={}, nboot=0)
    keys = ("shape", "b", "rate", "m_lo", "mmax", "corner")
    Fa, Fr, rows = {}, {}, []
    for u in CP.UNITS[1:]:
        f = R.fit(d, u, dict(U[u]), te, T, "taper", done={}, nboot=0)
        fs = R.fit(d, u, dict(U[u], b_from="interface"), te, T, "taper", done={"interface": fm}, nboot=0)
        fa = dict(fs, rate=fs["rate"] * (A[u] / A["interface"]) * G.n_ge(fm, 5.0) / G.n_ge(fs, 5.0))
        e, o, _ = G.check(f, 7.0)
        fr = dict(f, rate=f["rate"] * o / e) if u == "seg3" else f
        for tag, x in (("own", f), ("seg_area", fa), ("seg3rec", fr)):
            e7, o7, ok = G.check(x, 7.0)
            e8, o8, _ = G.check(x, 8.0)
            rows.append(dict(unit=u, row=tag, area_share=A[u] / A["interface"], b=x["b"], N5=G.n_ge(x, 5.0),
                             N7=G.n_ge(x, 7.0), N8=G.n_ge(x, 8.0), exp7=e7, obs7=o7, ok7=ok, exp8=e8, obs8=o8))
        c, n = MF.bins({k: fa[k] for k in keys}, 5.0)
        Fa[u] = (np.round(c, 2), np.asarray(n))
        if u == "seg3":
            c, n = MF.bins({k: fr[k] for k in keys}, 5.0)
            Fr[u] = (np.round(c, 2), np.asarray(n))
    for msr in MSR:
        (TD / "sources" / f"seg_area_{msr}.xml").write_text(segfile("seg_area", Fa, msr))
        (TD / "sources" / f"seg3rec_{msr}.xml").write_text(segfile("seg3rec", Fr, msr))
    x = pd.DataFrame(rows)
    x["exp/obs7"], x["exp/obs8"] = x.exp7 / x.obs7, x.exp8 / x.obs8
    x.to_csv(TD / "segs.csv", index=False, float_format="%.5g")
    pd.DataFrame(LIST).to_csv(TD / "rows.csv", index=False)
    return x


def floors():
    zs = CA.slab()
    cats = CA.catalogues(zs)
    th, ou = cats["theirs"], cats["ours"]
    j = CA.match(th, ou)
    om = ou.copy()
    mm = np.full(len(ou), np.nan)
    mm[j[j >= 0]] = th.mw.to_numpy()[j >= 0]
    om["mw"] = np.where(np.isfinite(mm), mm, ou.mw)
    cs = pd.read_csv(CP.ST / "completeness_steps.csv")
    T = {k: [(float(a), int(b)) for a, b in zip(g.mw_from, g.complete_since)] for k, g in cs.groupby("series", sort=False)}
    lim, area = R.geometry(CP.ROOT / "runs" / "data" / "data-09")
    U = R.units(lim)
    rows = []
    for c, tag in ((ou, "ours (cat-23)"), (om, "CSN Mw on matched events")):
        d = c.copy()
        d["mw_sigma"] = d.sigma.fillna(0.2)
        d["cl"] = np.arange(len(d))
        w = d.ours.to_numpy(float)
        seg = np.zeros(len(d), int)
        k = w > 0
        seg[k] = R.segment(d.lon.to_numpy()[k], d.lat.to_numpy()[k], lim, area)
        d["W_interface"] = w * (seg > 0)
        d = d.sort_values("t", kind="stable").reset_index(drop=True)
        te = float(d.t.max()) + 1 / 366
        for fl in (5.0, 5.2, 5.4, 5.6, 5.8, 6.0):
            f = R.fit(d, "interface", U["interface"], te, T, "taper", done={}, nboot=0, floor=fl)
            c_, n = MF.bins({q: f[q] for q in ("shape", "b", "rate", "m_lo", "mmax", "corner")}, fl)
            c_, n = np.round(c_, 2), np.asarray(n)
            rows.append(dict(catalogue=tag, floor=fl, b=f["b"], events=f["nev"],
                             **{f"N{m:g}": float(n[c_ > m - 0.051].sum()) for m in (6, 7, 8, 8.5)}))
    x = pd.DataFrame(rows)
    x.to_csv(TD / "floors.csv", index=False, float_format="%.5g")
    return x


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    x = {"build": build, "floors": floors, "segs": segs}[sys.argv[1]]()
    print(x.round(4).to_string(index=False))
