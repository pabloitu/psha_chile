"""Trial, not used: the crustal records the GMM_01 screen drops (same screen, crustal kept)."""
import numpy as np
import pandas as pd

from psha9.gmm import records as B

B.CLASSES = ("interface", "inslab", "crustal")
cfg = {**B.CFG, "crustal": {"mech0": [90.0, 0.0], "msr": "WC1994"}}
B.CFG = cfg
d = B.build(cfg)[0]
c = d[d.cls == "crustal"]
e = c.groupby("event_id").agg(mw=("mw", "first"), z=("hypo_depth", "first"), split=("split", "first"),
                               n=("record_id", "size"), rmin=("rrup", "min"), lon=("hypo_lon", "first"),
                               lat=("hypo_lat", "first"), mech=("rake", "first"))
print(len(c), "records", len(e), "events;", (~e.split).sum(), "events with weight 1")
print(pd.cut(e.mw, [5, 5.5, 6, 6.5, 7, 8], right=False).value_counts().sort_index().to_string())
print(e[e.mw >= 6].sort_values("mw", ascending=False).round(2).to_string())
print("records with Rrup <= 50 km:", (c.rrup <= 50).sum(), "Rrup<=100:", (c.rrup <= 100).sum())
