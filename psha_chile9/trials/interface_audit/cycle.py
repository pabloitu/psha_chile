"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). Is the instrumental window representative of a single
segment? Per segment: the Mw >= 5.1 weight since 1964 per year, its share in the three years after the segment's Mw >= 7.5
events, and the Mw >= 6.0 weight per decade since 1920 (ISC-GEM era; not a complete count before 1964, a lower bound).
Writes trials/interface_audit/cycle.csv and decades.csv.

Usage: python trials/interface_audit/cycle.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parent / "interface_bridge"))
import complete as CP

d, U, T, te = CP.setup()
A = pd.read_csv(CP.ST / "moment_rates.csv").drop_duplicates("unit").set_index("unit").area_km2
m, t = d.mw.to_numpy(), d.t.to_numpy()
rows, dec = [], []
for u in CP.UNITS[1:]:
    w = d["W_" + u].to_numpy()
    k5 = (m >= 5.1 - 1e-6) & (t >= 1964) & (w > 0)
    big = t[(w > 0.5) & (m >= 7.5 - 1e-6) & (t >= 1964)]
    seq = np.zeros(len(d), bool)
    for t0 in big:
        seq |= (t > t0) & (t <= t0 + 3)
    yr = np.bincount((t[k5] - 1964).astype(int), w[k5], minlength=63)
    rows.append(dict(unit=u, area_share=A[u] / A["interface"], w5=w[k5].sum(), per_yr=w[k5].sum() / (te - 1964),
                     seq3_share=w[k5 & seq].sum() / w[k5].sum(), top_year=1964 + int(yr.argmax()), top_year_share=yr.max() / yr.sum(),
                     median_year_rate=float(np.median(yr)), mean_year_rate=float(yr.mean()), big_since_1964=", ".join(f"{int(x)}" for x in big)))
    k6 = (m >= 6.0 - 1e-6) & (t >= 1920) & (w > 0)
    for y0 in range(1920, 2030, 10):
        dec.append(dict(unit=u, decade=y0, w6=w[k6 & (t >= y0) & (t < y0 + 10)].sum()))
x = pd.DataFrame(rows)
x["density_vs_mean"] = (x.w5 / x.area_share) / (x.w5.sum())
x["background_density_vs_mean"] = (x.median_year_rate / x.area_share) / (x.median_year_rate.sum())
x.to_csv(TD / "cycle.csv", index=False, float_format="%.4g")
y = pd.DataFrame(dec).pivot(index="unit", columns="decade", values="w6").round(1)
y.to_csv(TD / "decades.csv")
pd.set_option("display.width", 220)
print(x.round(3).to_string(index=False))
print(y.to_string())
