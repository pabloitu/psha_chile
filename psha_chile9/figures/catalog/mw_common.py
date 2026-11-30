"""Inputs of the magnitude figures: the cat-15 build (catalogue, native magnitudes, relations, reference Mw), the two
published Chilean catalogues and their conversions (ported from psha_chile8 catalog/magnitude_check.py)."""
import csv
import json
import re
import zipfile
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

from psha9.catalog import magnitude as G
from psha9.catalog.figs import K
from psha9.catalog.match import tsec, year
from psha9.common import plots as P

CAB, CAN = "Cabello et al. (2025)", "Candia and Macedo (2026)"
# the catalogue of Candia and Macedo (2026) as published (supplement B); read here because it is not in data/raw
CANDIA = P.ROOT / "refs/candia_2026_supp_b.xlsx"
CACHE = P.ROOT / P.CFG["out"] / "cache"
NAME = {"GUC ML": "CSN ML", "SJA ML": "INPRES ML"}
COLOR = {"this study": "0.12", CAB: "#e0641e", CAN: "#2e8b57", "native magnitude": "#8a8a8a"}
LIN = lambda k, c: (lambda x: k * x + c)
# published relations, Mw from the native value: Cabello et al. (2025), CSN ML with one line down to 50 km and one
# below; Candia and Macedo (2026, Table 6); (catalogue, label, function, valid Mw range)
PUB = {"NEIC mb": [(CAB, "", LIN(1.04, -0.02), (4.5, 6.5)), (CAN, "", LIN(0.994, 0.179), (3.0, 6.5))],
       "ISC mb": [(CAB, "", LIN(0.87, 0.75), (4.5, 6.5))],
       "GUC ML": [(CAB, "≤ 50 km", LIN(0.80, 1.15), (4.5, 6.5)), (CAB, "> 50 km", LIN(0.94, 0.30), (4.5, 6.5)),
                  (CAN, "", LIN(0.907, 0.417), (3.0, 6.0))],
       "ISC MS": [(CAB, "", lambda x: np.exp(-0.22 + 0.23 * x) + 2.86, (4.5, 9)),
                  (CAN, "", lambda x: np.where(x < 6.2, 0.696 * x + 1.879, x), (3.3, 9))]}


def build():
    """Catalogue (earthquakes, with t and yr), native magnitudes M, relations F, reference R and the events e."""
    r = P.run("build")
    c = pd.read_csv(r / "catalog.csv", low_memory=False)
    c = c[c.nonquake.isna()].copy()
    c["t"] = tsec(c.time)
    c["yr"] = year(c.t)
    M = pd.read_csv(r / "magnitudes.csv", dtype=str).assign(mag=lambda d: d.mag.astype(float))
    F = json.load(open(r / "relations.json"))
    R = G.reference(M)[0]
    e = pd.DataFrame({"event_id": c.event_id, "z": c.depth, "yr": c.yr})
    return c, M, F, R, e


def residuals(M, F, R, e, scales=("ISC mb", "NEIC mb", "GUC ML", "SJA ML")):
    """Native value, converted value, reference Mw and depth of every event with a reference Mw, per scale."""
    a = e.set_index("event_id")
    out = []
    for sc in scales:
        p = M[M.scale == sc].drop_duplicates("event_id").join(R[["y"]], on="event_id", how="inner").join(a, on="event_id", how="inner")
        p = p[p.y >= G.C["fit_min"]]
        conv = G.convert(F[sc], p.mag.to_numpy(float), p.z.to_numpy(float), p.yr.to_numpy(float))[0]
        out.append(pd.DataFrame({"scale": sc, "x": p.mag.to_numpy(), "conv": conv, "ref": p.y.to_numpy(), "z": p.z.to_numpy(),
                                 "yr": p.yr.to_numpy()}))
    return pd.concat(out, ignore_index=True)


def published(sc, x, z):
    """Mw of each published relation of a scale on native values x at depths z: {catalogue: values}."""
    out = {}
    for cat, lab, f, _ in PUB.get(sc, []):
        v = f(x)
        if lab == "≤ 50 km":
            out[cat] = v
        elif lab == "> 50 km":
            out[cat] = np.where(np.nan_to_num(z) > 50, v, out[cat])
        else:
            out[cat] = v
    return out


def read_xlsx(src, out, sheet="sheet2"):
    """The catalogue sheet of the Candia and Macedo supplement as csv (plain xml read; the file has 250 000 rows)."""
    N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(src)
    ss = []
    for _, el in ET.iterparse(z.open("xl/sharedStrings.xml")):
        if el.tag == N + "si":
            ss.append("".join(t.text or "" for t in el.iter(N + "t")))
            el.clear()
    col = lambda r: sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(re.match(r"[A-Z]+", r).group()))) - 1
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        for _, el in ET.iterparse(z.open(f"xl/worksheets/{sheet}.xml")):
            if el.tag == N + "row":
                row = {}
                for c in el.findall(N + "c"):
                    v = c.find(N + "v")
                    if v is None:
                        t = c.find(N + "is")
                        row[col(c.get("r"))] = "".join(x.text or "" for x in t.iter(N + "t")) if t is not None else ""
                    else:
                        row[col(c.get("r"))] = ss[int(v.text)] if c.get("t") == "s" else v.text
                if row:
                    w.writerow([row.get(i, "") for i in range(max(row) + 1)])
                el.clear()


def others():
    """Cabello's own catalogue (data/raw) and Candia and Macedo (2026) without their duplicate rows (flag 1), cut to
    the collection box."""
    src = P.ROOT / "data/raw/catalog"
    c = pd.read_csv(src / "cabello_2026-11-10_events.csv", usecols=["src_id", "time", "lat", "lon"], dtype={"src_id": str}).drop_duplicates("src_id")
    m = pd.read_csv(src / "cabello_2026-11-10_mags.csv", dtype={"src_id": str})
    c["mw"] = c.src_id.map(m[m.agency == "cabello"].drop_duplicates("src_id").set_index("src_id").mag)
    out = {CAB: c}
    f = CACHE / "candia_macedo.csv"
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        read_xlsx(CANDIA, f)
    c = pd.read_csv(f, low_memory=False)
    out[CAN] = c[c.GK != 1].assign(time=lambda d: d.time.str.replace("Z", ""))
    b = G.CFG["box"]
    for k, v in out.items():
        v = v[v.lat.between(*b["lat"]) & v.lon.between(*b["lon"])].copy()
        v["t"] = tsec(v.time)
        v["yr"] = year(v.t)
        out[k] = v.reset_index(drop=True)
    return out
