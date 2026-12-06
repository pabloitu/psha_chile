"""Trial, not used (IS_05): the rate maps "together" and "pooled" (edge50.csv) against the observed rate in the same
cells. Observed: the full catalogue (aftershocks kept, as the class rates), complete, Mw >= 5.0, from 1964, the
in-slab weight W_sh + W_im of each event in the cell nearest to it, rate w / (t_end - T_c(m)). Interval: 90 % from
resampling whole nearest-neighbour clusters (an aftershock sequence goes in or out at once).

Areas: Slab2 depth of the cell < 50 km and >= 50 km, each north and south of 30 S, the whole slab.
Writes observed.csv. Usage: python trials/pattern_large/observed.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C, smooth as S  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

SH, IM = "intraslab_shallow", "intraslab_intermediate"
R = C.runs()
rng = np.random.default_rng(2)

d = C.catalogue(R, 4.45)
te = d.attrs["te"]
d["w"] = d[f"W_{SH}"] + d[f"W_{IM}"]
k = G.kbin(d.mw)
yr, _ = G.table_years(C.full_table(R), te)
kk = np.clip(k, 0, yr.size - 1)
d["yc"] = np.maximum(yr[kk], 1964.0)
ok = (k >= 0) & (k < yr.size) & (d.t.to_numpy() >= yr[kk]) & (d.t.to_numpy() >= 1964) & (d.mw.to_numpy() >= 4.95)
d = d[ok & (d.w > 0)].reset_index(drop=True)
cl = pd.read_csv(R["stats"] / "declustered_nn.csv", usecols=["event_id", "cluster"]).set_index("event_id").cluster
d["cluster"] = d.event_id.map(cl).fillna(d.event_id)
d["r"] = d.w / (te - d.yc)
d["r_sh"] = d[f"W_{SH}"] / (te - d.yc)

T = pd.read_csv(H / "edge50.csv")
g = T[T.rule == T.rule.iat[0]].reset_index(drop=True)
d["cell"] = S.cell_of(d.lon, d.lat, g.lon.to_numpy(), g.lat.to_numpy())
top, lat = g.top.to_numpy(), g.lat.to_numpy()
AR = {"slab < 50 km, north of 30 S": (top < 50) & (lat > -30), "slab < 50 km, south of 30 S": (top < 50) & (lat <= -30),
      "slab >= 50 km, north of 30 S": (top >= 50) & (lat > -30), "slab >= 50 km, south of 30 S": (top >= 50) & (lat <= -30),
      "slab < 50 km": top < 50, "slab >= 50 km": top >= 50, "whole slab": np.ones(len(g), bool)}

uc, inv = np.unique(d.cluster, return_inverse=True)
B = rng.multinomial(len(uc), np.full(len(uc), 1 / len(uc)), 2000)[:, inv]
rows = []
for a, m in AR.items():
    e = m[d.cell.to_numpy()]
    o = d.r.to_numpy() * e
    bs = np.percentile(B @ o, [5, 95])
    row = dict(area=a, cells=int(m.sum()), events=int(e.sum()), shallow_weight=d[f"W_{SH}"][e].sum(),
               observed=o.sum(), obs_lo=bs[0], obs_hi=bs[1], observed_shallow_class=(d.r_sh.to_numpy() * e).sum())
    for rule, q in T.groupby("rule", sort=False):
        tag = "present" if "present" in rule else "candidate"
        row[f"together_{tag}"] = q.together.to_numpy()[m].sum()
        row[f"pooled_{tag}"] = q.pooled.to_numpy()[m].sum()
    rows.append(row)
O = pd.DataFrame(rows)
O.to_csv(H / "observed.csv", index=False, float_format="%.4g")
print(f"class totals Mw >= 5 per year: fitted shallow {C.fit(R, SH)['rate']:.2f}, intermediate {C.fit(R, IM)['rate']:.2f};"
      f" observed shallow {d.r_sh.sum():.2f}, intermediate {(d.r - d.r_sh).sum():.2f}")
pd.set_option("display.width", 250)
print(O.round(2).to_string(index=False))
