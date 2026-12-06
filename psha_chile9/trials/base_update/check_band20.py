"""Trial, not used (CAT_10): shallow in-slab under 26-34 S at Mw >= 5 and 6.5, and the Mw >= 6.5 events whose weights
move by more than 0.1, cat-30 (band +- 20 km) against cat-27. Writes check_band20_m65.csv."""
from pathlib import Path

import pandas as pd

H = Path(__file__).resolve().parent
R = H.parents[1] / "runs" / "catalog"
A, B = (pd.read_csv(R / r / "catalog.csv", low_memory=False).set_index("event_id") for r in ("cat-27", "cat-30"))
for c in (A, B):
    c["sh"] = c.w_inslab * (c.sub_inslab == "intraslab_shallow")
    c["im"] = c.w_inslab * (c.sub_inslab == "intraslab_intermediate")
band = (A.lat <= -26) & (A.lat >= -34)
for m in (4.95, 6.45):
    k = band & (A.mw >= m)
    a, b = A.loc[k, "sh"].sum(), B.loc[k, "sh"].sum()
    print(f"shallow in-slab 26-34 S, Mw >= {m + 0.05:.1f}: {a:.1f} -> {b:.1f} ({100 * (b - a) / a:+.1f} %)")
W = ["w_interface", "w_inslab", "w_crustal", "sh", "im"]
k = A.index[A.mw >= 6.45]
D = B.loc[k, W] - A.loc[k, W]
ch = k[(D.abs().max(axis=1) > 0.1).to_numpy()]
o = A.loc[ch, ["time", "lon", "lat", "depth", "depth_sigma", "mw", "mech_kind"]].join(A.loc[ch, W].add_suffix("_27")).join(B.loc[ch, W].add_suffix("_30"))
o.sort_values("time").to_csv(H / "check_band20_m65.csv", float_format="%.3g")
pd.set_option("display.width", 250, "display.max_columns", 30)
print(f"Mw >= 6.5 events moving by > 0.1: {len(ch)} of {len(k)}")
print(o.sort_values("time").round(2).to_string())
