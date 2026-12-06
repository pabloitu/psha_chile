"""Trial, not used by the pipeline. Our interface fits (full margin and the seven segments, tapered, ML, own b) refitted
with other completeness tables, as stats-11 fits them (stats.run.fit on cat-23, the measured Mc(t) steps of
stats-11), and their source files for the bridge:
- ref: the historical steps of D-STA-03 (7.0 from 1905, 7.5 from 1830, 8.5 from 1550), our model;
- hg2012, albarello2001, automatic: the tables of stats-11 historical_checks.csv (Hakimhashemi-Grünthal 2012 from
  Mw 7.0, as its 6.0 and 6.5 years lie after our measured steps; Albarello 2001 from 6.0; the automatic rule);
- instrumental: no historical step, Mw 7.0 from 1905 only;
- csn: the CSN's Stepp tables read off bravo_2026 Figures 16, 19, 22 (pp. 42, 45, 47), their Mw 5 year in place of
  our measured steps; the margin takes zone 2 (25-36° S), each segment the zone that holds most of it.

Writes trials/interface_bridge/complete.csv and sources/Oc_<alt>.xml (full margin, Strasser), Sc_<alt>.xml (the
seven segments, own b, seismic ML, Strasser).

Usage: python trials/interface_bridge/complete.py
"""
import re

import numpy as np
import pandas as pd
import yaml

from psha9.interface import mfd as MF
from psha9.stats import run as R

import bridge as B

ROOT = B.ROOT
ST = ROOT / "runs" / "stats" / "stats-11"
UNITS = ["interface"] + [f"seg{i}" for i in range(1, 8)]
CSN = {1: dict(m5=1971, hist=[[6.0, 1920], [7.0, 1905], [8.0, 1785]]),
       2: dict(m5=1972, hist=[[6.0, 1940], [7.0, 1825], [8.0, 1795], [9.0, 1730]]),
       3: dict(m5=1980, hist=[[6.0, 1942], [8.0, 1570]])}
ZONE = {"interface": 2, "seg1": 3, "seg2": 2, "seg3": 2, "seg4": 2, "seg5": 1, "seg6": 1, "seg7": 1}
ALT = {"ref": [[7.0, 1905], [7.5, 1830], [8.5, 1550]], "hg2012": [[7.0, 1904], [7.5, 1834], [8.0, 1570]],
       "albarello2001": [[6.0, 1947], [7.0, 1927], [8.0, 1747]], "automatic": [[7.0, 1905], [7.5, 1845], [8.0, 1500]],
       "instrumental": [[7.0, 1905]], "csn": None}
SEGFILE = B.OURS / "if_seg_full_own_taper_ml_seis_strasser.xml"


def setup():
    y = yaml.safe_load((ST / "run.yaml").read_text())["reads"]
    lim, area = R.geometry(ROOT / y["data"])
    U = R.units(lim)
    d = R.load(ROOT / y["catalog"], lim, area, U)
    d["cl"] = np.arange(len(d))
    cs = pd.read_csv(ST / "completeness_steps.csv")
    T = {k: [(float(a), int(b)) for a, b in zip(g.mw_from, g.complete_since)] for k, g in cs.groupby("series", sort=False)}
    return d, {u: U[u] for u in UNITS}, T, float(d.t.max()) + 1 / 366


def refit(d, U, T, te, alt):
    out = {}
    for u in UNITS:
        s, Tu = dict(U[u]), dict(T)
        if alt == "csn":
            z = CSN[ZONE[u]]
            R.S["completeness"]["historical"] = z["hist"]
            Tu[s["series"]] = [(5.0, z["m5"])]
        else:
            R.S["completeness"]["historical"] = ALT[alt]
        f = R.fit(d, u, s, te, Tu, "taper", done={}, nboot=0)
        c, n = MF.bins({k: f[k] for k in ("shape", "b", "rate", "m_lo", "mmax", "corner")}, 5.0)
        out[u] = dict(fit=f, c=np.round(c, 2), n=np.asarray(n), table=R.TB.text(R.table_of(s, Tu)))
    R.S["completeness"]["historical"] = ALT["ref"]
    return out


def mfd_text(c, n):
    k = n > 0
    c, n = c[k], n[k]
    return (f'<incrementalMFD minMag="{c[0]:.2f}" binWidth="0.10">\n                <occurRates>'
            + " ".join(f"{x:.8e}" for x in n) + "</occurRates>\n            </incrementalMFD>")


def main():
    d, U, T, te = setup()
    fr = B.frames()
    rows = []
    for alt in ALT:
        F = refit(d, U, T, te, alt)
        for u, x in F.items():
            f = x["fit"]
            rows.append(dict(alt=alt, unit=u, table=x["table"], b=f["b"], corner=f["corner"], events=f["nev"],
                             **{f"N{m:g}": float(x["n"][x["c"] > m - 0.051].sum()) for m in (5, 6, 7, 7.5, 8, 8.5, 9)}))
        o = F["interface"]
        if len(o["c"]) != len(B.MAGS) or not np.allclose(o["c"], B.MAGS):
            raise ValueError("margin MFD not on MAGS")
        B.write(f"Oc_{alt}", [(fr["O"][0], o["n"], "S")])
        t = SEGFILE.read_text()
        for u in UNITS[1:]:
            a = t.index(f'id="{u}_seg_full_own_taper_ml_seis"')
            e = t.index("</complexFaultSource>", a)
            t = t[:a] + re.sub(r'<incrementalMFD.*?</incrementalMFD>', mfd_text(F[u]["c"], F[u]["n"]), t[a:e],
                               flags=re.S) + t[e:]
        t = re.sub(r'<complexFaultSource\s+id="antarctic[^"]*".*?</complexFaultSource>\s*', "", t, flags=re.S)
        t = re.sub(r'(<complexFaultSource\s+id=")', rf"\1Sc{list(ALT).index(alt)}_", t)
        if alt == "ref":
            r0 = B.ours()["rates"]
            if not np.allclose(o["n"], r0, rtol=1e-4):
                raise ValueError(f"ref margin MFD differs from if-05: {np.max(np.abs(o['n'] / r0 - 1)):.2e}")
            s0 = SEGFILE.read_text()
            for u in UNITS[1:]:
                a0 = s0.index(f'id="{u}_seg_full_own_taper_ml_seis"')
                r1 = np.array(re.search(r"<occurRates>([^<]*)</occurRates>", s0[a0:])[1].split(), float)
                n1 = F[u]["n"][F[u]["n"] > 0]
                if len(r1) != len(n1) or not np.allclose(n1, r1, rtol=1e-4):
                    raise ValueError(f"ref {u} MFD differs from if-05")
        (B.TD / "sources" / f"Sc_{alt}.xml").write_text(t)
    c = pd.DataFrame(rows)
    c.to_csv(B.TD / "complete.csv", index=False, float_format="%.6g")
    return c


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    c = main()
    print(c.drop(columns="table").round(5).to_string(index=False))
    print(c[c.unit.isin(["interface", "seg3"])][["alt", "unit", "table"]].to_string(index=False))
