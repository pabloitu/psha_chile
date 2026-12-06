"""Trial, not used (CAT_09): a new classified catalogue against cat-23. Class and sub-class totals (summed weights) at
Mw >= 4.5, 5, 6, 7; events whose class or sub-class weight moves by more than 0.1; the Antarctic interface; 1647.

Usage: python trials/base_update/check_cat.py cat-27 [cat-23]. Writes check_<new>_{totals,changed}.csv.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
R = H.parents[1] / "runs" / "catalog"
new, old = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "cat-23"
K = ["interface", "inslab", "crustal", "outer_rise"]
MS = [4.45, 4.95, 5.95, 6.95]


def load(r):
    c = pd.read_csv(R / r / "catalog.csv", low_memory=False).set_index("event_id")
    for k in K:
        s = c[f"sub_{k}"].fillna(k) if f"sub_{k}" in c else pd.Series(k, c.index)
        for v in s.unique():
            c[f"{k}:{v}"] = c[f"w_{k}"] * (s == v)
    return c


A, B = load(old), load(new)
cols = sorted({x for x in A.columns.union(B.columns) if ":" in x and x.split(":")[0] in K})
cols = [f"w_{k}" for k in K] + cols
rows = []
for m in MS:
    for x in cols:
        a = A.loc[A.mw >= m, x].sum() if x in A else 0.0
        b = B.loc[B.mw >= m, x].sum() if x in B else 0.0
        rows.append(dict(mw=round(m + 0.05, 1), col=x, old=a, new=b, change_pct=100 * (b - a) / a if a else np.nan))
T = pd.DataFrame(rows)
T.to_csv(H / f"check_{new}_totals.csv", index=False, float_format="%.4g")

i = A.index.intersection(B.index)
x = [c for c in cols if ":" in c or c.startswith("w_")]
D = (B.loc[i, x].reindex(columns=x, fill_value=0) - A.loc[i, x].reindex(columns=x, fill_value=0)).fillna(0)
mv = D.abs().max(1)
ch = i[(mv > 0.1).to_numpy() & (A.loc[i, "mw"] >= 4.45).to_numpy()]
out = pd.DataFrame(dict(time=A.loc[ch, "time"], lon_old=A.loc[ch, "lon"], lat_old=A.loc[ch, "lat"], lon=B.loc[ch, "lon"],
                        lat=B.loc[ch, "lat"], depth=B.loc[ch, "depth"], mw_old=A.loc[ch, "mw"], mw=B.loc[ch, "mw"],
                        cls_old=A.loc[ch, "cls"], cls=B.loc[ch, "cls"], rule_old=A.loc[ch, "rule"], rule=B.loc[ch, "rule"]))
for c in x:
    if D.loc[ch, c].abs().max() > 0:
        out[f"d_{c}"] = D.loc[ch, c].round(3)
out = out.sort_values("time")
out.to_csv(H / f"check_{new}_changed.csv", float_format="%.4g")

pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_columns", 40)
print(f"{new} against {old}: events {len(A)} / {len(B)}, Mw >= 4.5 {int((A.mw >= 4.45).sum())} / {int((B.mw >= 4.45).sum())}")
print(T.pivot(index="col", columns="mw", values=["old", "new", "change_pct"]).round(1).to_string())
print(f"\nevents Mw >= 4.5 with a class or sub-class weight moving by > 0.1: {len(out)}"
      f" (south of 45 S: {int((out.lat < -45).sum())}, north: {int((out.lat >= -45).sum())})")
print(out.drop(columns=["lon_old", "lat_old"]).round(2).to_string())
an = "interface:antarctic_interface"
for m in (4.45, 4.95):
    a, b = A[A.mw >= m], B[B.mw >= m]
    print(f"\nAntarctic interface, Mw >= {m + 0.05:.1f}: {a[an].sum():.1f} -> {b[an].sum():.1f} weighted events")
la = A.index[(A[an] > 0) & (A.mw >= 4.45)]
lv = la[B.loc[la.intersection(B.index), an].reindex(la).fillna(0).to_numpy() < A.loc[la, an].to_numpy() - 1e-9]
print(f"events leaving it (Mw >= 4.5, weight down): {len(lv)}; to: crustal {(B.loc[lv, 'w_crustal'] - A.loc[lv, 'w_crustal']).sum():.1f}, "
      f"interface (Nazca) {(B.loc[lv, 'interface:interface'] - A.loc[lv, 'interface:interface']).sum():.1f}, "
      f"in-slab {(B.loc[lv, 'w_inslab'] - A.loc[lv, 'w_inslab']).sum():.1f}, outer rise {(B.loc[lv, 'w_outer_rise'] - A.loc[lv, 'w_outer_rise']).sum():.1f}")
print(pd.DataFrame(dict(time=A.loc[lv, "time"], lat=A.loc[lv, "lat"], depth=B.loc[lv, "depth"], mw=A.loc[lv, "mw"],
                        an_old=A.loc[lv, an], an_new=B.loc[lv, an].fillna(0), crustal_new=B.loc[lv, "w_crustal"],
                        rule=B.loc[lv, "rule"])).sort_values("time").round(2).to_string())
e = "cl16470514023000"
for n, c in ((old, A), (new, B)):
    r = c.loc[e]
    print(f"\n1647 {n}: lon {r.lon}, lat {r.lat}, depth {r.depth}, assigned {r.depth_assigned}, mw {r.mw}, cls {r.cls}, "
          f"sub_inslab {r.sub_inslab}, top {r.top}, rule {r.rule}")
for e in ("cl17510525053000", "cl15751216183000"):
    print(e, "mw", A.loc[e, "mw"], "->", B.loc[e, "mw"], "sigma", A.loc[e, "mw_sigma"], "->", B.loc[e, "mw_sigma"])
