"""Trial, not used (IS_06): is-06 against is-05. Class rates and Mmax of the reference (tables/rates.csv); the in-slab
rate within 50 km of the five coastal sites of IS_05 (sites_n7p2.py), Mw >= 5 and >= 6.5, read from the source files
of the reference, the from50 row and the catalogue rows.

Usage: python trials/base_update/check_is06.py. Writes check_is06_{classes,sites}.csv.
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
R = H.parents[1] / "runs" / "inslab"
SITES = {"Fray Jorge coast": (-71.736415178, -30.631588208), "Huasco coast": (-71.536415178, -28.881588208),
         "Mejillones": (-70.45, -23.10), "Valparaíso": (-71.6127, -33.0472), "Calama": (-68.9333, -22.4667)}

a, b = (pd.read_csv(R / r / "tables" / "rates.csv") for r in ("is-05", "is-06"))
K = ["b", "mmax", "corner", "N5", "N6", "N7", "N8"]
x = a[a.branch == "ref"].set_index("cls")[K].join(b[b.branch == "ref"].set_index("cls")[K], lsuffix="_is05", rsuffix="_is06")
for k in ("N5", "N6", "N7", "N8"):
    x[f"{k}_%"] = 100 * (x[f"{k}_is06"] / x[f"{k}_is05"] - 1)
x.to_csv(H / "check_is06_classes.csv", float_format="%.5g")


def near(f):
    t = f.read_text()
    lo, la, n5, n65 = [], [], [], []
    for s in re.finditer(r"<gml:pos>([-\d.]+) ([-\d.]+)</gml:pos>.*?minMag=\"([\d.]+)\".*?<occurRates>([^<]*)</occurRates>", t, re.S):
        r = np.array(s.group(4).split(), float)
        m = float(s.group(3)) + 0.1 * np.arange(len(r))
        lo.append(float(s.group(1))), la.append(float(s.group(2))), n5.append(r[m > 4.95].sum()), n65.append(r[m > 6.45].sum())
    lo, la, n5, n65 = map(np.array, (lo, la, n5, n65))
    out = {}
    for k, (x0, y0) in SITES.items():
        d = 6371.0 * 2 * np.arcsin(np.sqrt(np.sin(np.radians(la - y0) / 2) ** 2 + np.cos(np.radians(la)) * np.cos(np.radians(y0))
                                           * np.sin(np.radians(lo - x0) / 2) ** 2))
        out[k] = (n5[d <= 50].sum(), n65[d <= 50].sum())
    return out


F = {"is-05 ref": R / "is-05/nrml/is_slab_ref.xml", "is-06 ref": R / "is-06/nrml/is_slab_ref.xml",
     "is-06 from50": R / "is-06/nrml/is_slab_crop-from50.xml", "is-06 nll": R / "is-06/nrml/is_slab_cat-nll.xml",
     "is-06 band20": R / "is-06/nrml/is_slab_cat-band20.xml"}
rows = []
for k, f in F.items():
    for s, (u, v) in near(f).items():
        rows.append(dict(site=s, branch=k, N5_50km=u, N65_50km=v))
S = pd.DataFrame(rows).pivot(index="site", columns="branch", values=["N5_50km", "N65_50km"])
S.to_csv(H / "check_is06_sites.csv", float_format="%.5g")
pd.set_option("display.width", 250)
print(x.round(4).to_string())
print(S.round(4).to_string())
for q in ("N5_50km", "N65_50km"):
    print(q, "is-06 / is-05 ref:", (S[q]["is-06 ref"] / S[q]["is-05 ref"] - 1).mul(100).round(1).to_dict())
    for r in ("from50", "nll", "band20"):
        print(q, r, "/ is-06 ref:", (S[q][f"is-06 {r}"] / S[q]["is-06 ref"] - 1).mul(100).round(1).to_dict())
