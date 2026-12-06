"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). The large interface events of cat-23 per segment as
the fits count them: Mw >= 7 with their class weight, the completeness year of their magnitude (D-STA-03) and whether
they lie inside the table. Writes trials/interface_audit/events.csv and counts.csv.

Usage: python trials/interface_audit/events.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parent / "interface_bridge"))
import complete as CP

from psha9.stats import run as R

d, U, T, te = CP.setup()
nm = pd.read_csv(CP.ROOT / R.S["named"]).set_index("event_id").name
rows = []
for u in CP.UNITS[1:]:
    tb = R.table_of(U[u], T)
    w = d["W_" + u].to_numpy()
    for r in d[(w > 0.05) & (d.mw >= 6.95)].itertuples():
        y = max((yy for mf, yy in tb if r.mw >= mf - 1e-6), default=np.inf)
        yr = [yy for mf, yy in sorted(tb) if r.mw >= mf - 1e-6][-1]
        rows.append(dict(unit=u, year=int(r.t), mw=r.mw, weight=round(getattr(r, "W_" + u), 3), lat=round(r.lat, 2), lon=round(r.lon, 2),
                         depth=round(r.depth, 0) if hasattr(r, "depth") else np.nan, complete_since=yr, in_table=bool(r.t >= yr),
                         name=nm.get(r.event_id, "")))
x = pd.DataFrame(rows).sort_values(["unit", "year"])
x.to_csv(TD / "events.csv", index=False)
pd.set_option("display.width", 220, "display.max_rows", 400)
print(x[x.in_table].to_string(index=False))
c = x[x.in_table].assign(cls=lambda q: pd.cut(q.mw, [6.9, 7.45, 7.95, 8.45, 10], labels=["7.0-7.4", "7.5-7.9", "8.0-8.4", "8.5+"]))
c = c.pivot_table(index="unit", columns="cls", values="weight", aggfunc="sum", observed=False).fillna(0).round(2)
c["all"] = c.sum(1)
c.to_csv(TD / "counts.csv")
print(c.to_string())
print("outside the table (before the completeness year):")
print(x[~x.in_table & (x.mw >= 7.5)].to_string(index=False))
