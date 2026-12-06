"""Trial, not used: class weights of cat-10 (reported depth sigma) against cat-08 (table sigma), same events."""
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).parents[2] / "runs/catalog"
W = ["w_interface", "w_inslab", "w_crustal", "w_outer_rise"]
a = pd.read_csv(R / "cat-08/catalog.csv", low_memory=False).set_index("event_id")
b = pd.read_csv(R / "cat-10/catalog.csv", low_memory=False).set_index("event_id")
k = a.index.intersection(b.index)
a, b = a.loc[k], b.loc[k]
rows = []
for lab, m in (("Mw >= 4.5", b.mw >= 4.45), ("Mw >= 5.0", b.mw >= 4.95), ("Mw >= 6.0", b.mw >= 5.95), ("Mw >= 7.0", b.mw >= 6.95)):
    for s in ("all", "reported", "table"):
        q = m & (True if s == "all" else b.depth_sigma_kind.eq(s))
        r = {"set": lab, "sigma": s, "n": int(q.sum())}
        for w in W:
            r[w.replace("w_", "") + "_08"], r[w.replace("w_", "") + "_10"] = a.loc[q, w].sum().round(1), b.loc[q, w].sum().round(1)
        d = (b.loc[q, W] - a.loc[q, W]).abs().sum(axis=1) / 2
        r["moved_weight"] = d.sum().round(1)
        r["events_change_gt_0.1"] = int((d > 0.1).sum())
        rows.append(r)
o = pd.DataFrame(rows)
o.to_csv(Path(__file__).parent / "compare_classes_cat-10.csv", index=False)
print(o.to_string(index=False))
lb = lambda d: d[W].idxmax(axis=1)
m = b.mw >= 4.45
print("Mw >= 4.5 events whose largest class changed:", int((lb(a[m]) != lb(b[m])).sum()))
print(pd.crosstab(lb(a[m]).str[2:], lb(b[m]).str[2:]))
