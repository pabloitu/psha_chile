"""Trial, not used (CAT check of 3 Dec): why CSN events of MWconv >= 6 have no match in cat-23. For each, the nearest
event of the whole cat-23 (any magnitude) in time, and the reason: outside our box, a candidate beyond the time or
distance window, a candidate with |dMw| > 1, a merged duplicate (our event already matched to another CSN event),
or none (missing).

Usage: python trials/csn_magnitudes/unmatched.py   (after compare.py)
"""
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.stats import run as R
from psha9.stats.decluster import km

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
x = pd.read_csv(H / "matched.csv", low_memory=False)
o = pd.read_csv(ROOT / "runs/catalog/cat-23/catalog.csv", low_memory=False,
                usecols=["event_id", "time", "lon", "lat", "mw", "mw_kind", "nonquake", "w_interface", "cls"])
o["t"] = R.decyear(o.time.to_numpy())
used = set(x.o_event_id.dropna())
u = x[~x.matched].copy()
box = (u.lon.between(-80, -60)) & (u.lat.between(-58, -15.5))
rows = []
for r in u.itertuples():
    hist = r.t < 1900
    dt = np.abs(o.t.to_numpy() - r.t) * 365.25 * 86400
    k = np.flatnonzero(dt <= (5 * 86400 if hist else 600))
    d = km(r.lon, r.lat, o.lon.to_numpy()[k], o.lat.to_numpy()[k]) if len(k) else np.array([])
    best = k[np.argmin(dt[k] + d * 10)] if len(k) else None
    rec = dict(datetime=r.datetime, lon=r.lon, lat=r.lat, depth=r.depth, MWconv=r.MWconv, mag_agency=r.mag_agency, author=r.author,
               in_box=bool(box[r.Index]))
    if best is not None:
        b = o.iloc[best]
        rec.update(o_event_id=b.event_id, o_time=b.time, o_mw=b.mw, o_kind=b.mw_kind, o_cls=b.cls, o_nonquake=b.nonquake,
                   dt_s=float(dt[best]), dkm=float(km(r.lon, r.lat, b.lon, b.lat)), o_used=b.event_id in used)
    rows.append(rec)
t = pd.DataFrame(rows)
win_t = np.where(pd.to_datetime(t.datetime).dt.year < 1900, 86400.0, 60.0)
win_d = np.where(pd.to_datetime(t.datetime).dt.year < 1900, 400.0, 150.0)
has = t.o_event_id.notna()
t["reason"] = np.select(
    [~t.in_box,
     has & t.o_used,
     has & (t.dt_s <= win_t) & (t.dkm <= win_d) & ((t.o_mw - t.MWconv).abs() > 1.0),
     has & (t.dt_s > win_t),
     has & (t.dkm > win_d),
     ~has],
    ["outside our box", "our event matched to another CSN event (duplicate in theirs)", "|dMw| > 1",
     "time beyond the window", "distance beyond the window", "no event in ours (missing)"], "other")
t["year"] = pd.to_datetime(t.datetime).dt.year
t["period"] = pd.cut(t.year, [0, 1900, 1964, 3000], labels=["before 1900", "1900-1963", "1964 on"], right=False)
t.to_csv(H / "unmatched.csv", index=False, float_format="%.3f")
print(len(t))
print(pd.crosstab(t.reason, t.period, margins=True).to_string())
print(t.groupby("reason").author.value_counts().to_string())
