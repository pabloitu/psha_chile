"""Trial, not used by the pipeline (interface audit; Pablo, 5 Dec: keep the two hypotheses of the segmentation apart).
Existing results only, no new calculation.
1. hypotheses.csv: PGA 475 yr of the interface on the seismic ML path under (a) the full margin (haz-07 tree, read by
   hazard.py), (b) ruptures confined to the seven segments with the margin's rate per unit area (rule `area` of
   trials/segment_rule), (c) the same with each segment's own Mw 5.0-6.9 (rule `switch`), (d) the segments' own fits.
2. crossings.csv: the rupture extents of Ruiz and Madariaga (2018) as entered in data/raw/catalog (lat_n, lat_s) against
   the six limits: limits inside the extent by more than 0.25 deg, and limits within 0.5 deg of a rupture end.

Usage: python trials/interface_audit/hypotheses.py
"""
from pathlib import Path

import pandas as pd

TD = Path(__file__).resolve().parent
ROOT = TD.parents[1]
LIM = [19.1, 23.3, 26.0, 29.9, 32.0, 37.0]

r = pd.read_csv(TD.parent / "segment_rule" / "hazard.csv")
p = r.pivot(index="site", columns="rule", values="seg_path")
h = pd.read_csv(TD / "hazard.csv")
h = h[(h.imt == "PGA") & (h.rp == 475)].set_index("site")
x = pd.DataFrame({"margin": h.path_margin_seis_ml, "confined": p["area"], "confined_own_moderate": p["switch"], "own": p["own"]}).dropna()
x["confined_pct"] = 100 * (x.confined / x.margin - 1)
x["moderate_pct"] = 100 * (x.confined / x.confined_own_moderate - 1)
x["own_pct"] = 100 * (x.own / x.margin - 1)
x = x.loc[[s for s in h.index if s in x.index]]
x.to_csv(TD / "hypotheses.csv", float_format="%.4g")

e = pd.read_csv(ROOT / "data/raw/catalog/rm2018_2026-11-10_events.csv")
e = e[e.lat_n.notna() & e.lat_s.notna()].copy()
e["n"], e["s"] = -e.lat_n, -e.lat_s
e["crosses"] = [" ".join(f"{l:g}" for l in LIM if n + 0.25 < l < s - 0.25) for n, s in zip(e.n, e.s)]
e["ends_near"] = [" ".join(f"{l:g}" for l in LIM if min(abs(n - l), abs(s - l)) <= 0.5) for n, s in zip(e.n, e.s)]
c = e[["src_id", "time", "n", "s", "rm_class", "crosses", "ends_near", "basis"]].rename(columns={"src_id": "event", "n": "north", "s": "south"})
c.to_csv(TD / "crossings.csv", index=False)
pd.set_option("display.width", 220)
print(x.round(3).to_string())
print(c[c.crosses != ""].to_string(index=False))
