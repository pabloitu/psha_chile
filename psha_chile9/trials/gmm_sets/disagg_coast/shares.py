"""Trial, not used: distance and magnitude shares of the interface disaggregation at the coastal sites (calc_id.txt),
PGA 475 yr, mean of the realizations."""
from pathlib import Path

import numpy as np
import pandas as pd
from openquake.calculators.extract import extract
from openquake.commonlib import datastore

T = Path(__file__).resolve().parent
ds = datastore.read(int((T / "calc_id.txt").read_text()))
names = pd.read_csv(T / "site_names.csv").name
hm = ds["hmaps-stats"][:, 0, 0, 0]
EDGES = [0, 30, 60, 100, 150, 200, 600]
rows = []
for i, n in enumerate(names):
    a = extract(ds, f"disagg?kind=Mag_Dist&imt=PGA&site_id={i}&poe_id=0&spec=stats")
    md = a.array[:, :, 0, 0, 0]
    md = md / md.sum()
    dd, mm = md.sum(0), md.sum(1)
    r = dict(name=n, pga475=hm[i], mean_rrup=(dd * a.dist).sum(), mean_mw=(mm * a.mag).sum(),
             mw_ge8=100 * mm[a.mag >= 8].sum())
    for lo, hi in zip(EDGES[:-1], EDGES[1:]):
        r[f"{lo}–{hi}"] = 100 * dd[(a.dist >= lo) & (a.dist < hi)].sum()
    rows.append(r)
t = pd.DataFrame(rows).set_index("name")
t.round(1).to_csv(T / "distance_shares.csv")
print(t.round(1).to_string())
