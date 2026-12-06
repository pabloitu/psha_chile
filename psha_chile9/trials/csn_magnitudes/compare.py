"""Trial, not used (CAT check of 3 Dec, HAZ_02 Q6): the CSN's MWconv (CAT_MASCSN26 version 3) against our mw (cat-23)
on the events matched as trials/interface_bridge/catalogue.py `match` (rounded Mw, |dMw| <= 1; nearest in time
within 60 s from 1900, the same day before; within 150 km, 400 km before 1900).

Writes matched.csv (every CSN event of MWconv >= 6 with its match), groups.csv, unmatched.csv.
Usage: python trials/csn_magnitudes/compare.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.stats import run as R
from psha9.stats.decluster import km

H = Path(__file__).parent
ROOT = H.parents[1]
c = pd.read_csv(ROOT / "data/restricted/mascsn26/github_73b5a8d/CATALOG/CAT_MASCSN26.csv", comment="#")
th = c.assign(time=c.datetime.str.replace(" ", "T"))
th["t"], th["mwr"] = R.decyear(th.time.to_numpy()), th.MWconv.round(1)
o = pd.read_csv(ROOT / "runs/catalog/cat-23/catalog.csv", low_memory=False)
o = o[o.mw >= 4.0 - 1e-9].reset_index(drop=True)
o["t"], o["mwr"] = R.decyear(o.time.to_numpy()), o.mw.round(1)

# match (as catalogue.py)
t2 = o.t.to_numpy()
s = np.argsort(t2)
j = np.full(len(th), -1)
for i, (t, lo, la, m) in enumerate(zip(th.t.to_numpy(), th.lon.to_numpy(), th.lat.to_numpy(), th.mwr.to_numpy())):
    dt, dk = (60 / 3.15576e7, 150.0) if t >= 1900 else (1 / 365.25, 400.0)
    q = s[np.searchsorted(t2[s], t - dt):np.searchsorted(t2[s], t + dt, side="right")]
    q = q[(km(lo, la, o.lon.to_numpy()[q], o.lat.to_numpy()[q]) <= dk) & (np.abs(o.mwr.to_numpy()[q] - m) <= 1.0)]
    if len(q):
        j[i] = q[np.argmin(np.abs(t2[q] - t))]
th["j"] = j
x = th[th.MWconv >= 5.95].copy()
cols = ["event_id", "time", "lon", "lat", "depth", "mw", "mw_kind", "mw_src", "mw_agency", "mw_type", "native_value",
        "relation_id", "mw_raw", "w_interface", "sub_interface", "cls", "in_domain_17g", "in_box"]
y = o.loc[np.maximum(x.j, 0), cols + ["t"]].astype(object).set_axis(x.index).add_prefix("o_")
y[(x.j < 0).to_numpy()] = np.nan
for k in ("o_lon", "o_lat", "o_depth", "o_mw", "o_native_value", "o_mw_raw", "o_w_interface", "o_t"):
    y[k] = pd.to_numeric(y[k])
x = pd.concat([x, y], axis=1)
x["matched"] = x.j >= 0
x["w_if"] = (x.o_w_interface * (x.o_sub_interface == "interface")).fillna(0.0)
x["dmw"] = x.MWconv - x.o_mw
x["dkm"] = km(x.lon.to_numpy(), x.lat.to_numpy(), x.o_lon.to_numpy(), x.o_lat.to_numpy())
x["dt_s"] = (x.t - x.o_t) * 3.15576e7
x["period"] = pd.cut(x.t, [0, 1900, 1964, 1976, 2000, 3000], labels=["before 1900", "1900–1963", "1964–1975", "1976–1999", "2000 on"], right=False)
x.to_csv(H / "matched.csv", index=False, float_format="%.4f")
m = x[x.matched & (x.w_if > 0)]
print("matched", int(x.matched.sum()), "of", len(x), "| interface in ours (w > 0):", len(m), "weight", round(m.w_if.sum(), 1))


def grp(by):
    g = m.groupby(by, observed=True)
    return pd.DataFrame(dict(events=g.size(), weight=g.w_if.sum(), dmw_mean=g.apply(lambda q: np.average(q.dmw, weights=q.w_if)),
                             dmw_median=g.dmw.median(), share_zero=g.dmw.apply(lambda d: (d.abs() < 0.005).mean()),
                             dmw_min=g.dmw.min(), dmw_max=g.dmw.max()))


out = []
for by in (["period"], ["o_mw_kind"], ["o_mw_src"], ["mag_type"], ["mag_agency"], ["o_mw_kind", "mag_agency"]):
    t = grp(by).reset_index()
    t.insert(0, "by", " × ".join(by))
    t["group"] = t[by].astype(str).agg(" × ".join, axis=1)
    out.append(t.drop(columns=by))
G = pd.concat(out, ignore_index=True)
G.to_csv(H / "groups.csv", index=False, float_format="%.3f")
with pd.option_context("display.width", 200, "display.max_rows", 200):
    print(G.round(3).to_string(index=False))
    for lo, hi in ((6, 7), (7, 8), (8, 10)):
        q = m[(m.MWconv >= lo - 0.05) & (m.MWconv < hi - 0.05)]
        print(f"MWconv {lo}-{hi}: {len(q)} events, weighted mean dMw {np.average(q.dmw, weights=q.w_if):+.3f}")
