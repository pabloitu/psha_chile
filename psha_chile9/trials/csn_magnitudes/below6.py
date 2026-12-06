"""Trial, not used (CAT check of 3 Dec): dMw = MWconv - our mw for the matched interface events of Mw 5.0-5.9
(either side) inside our margin table (5.0 from 1990, 5.1 from 1964), by our mw_kind / mw_type and their
mag_type / mag_agency.

Usage: python trials/csn_magnitudes/below6.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from psha9.stats import run as R

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
c = pd.read_csv(ROOT / "data/restricted/mascsn26/github_73b5a8d/CATALOG/CAT_MASCSN26.csv", comment="#")
c["time"] = c.datetime.str.replace(" ", "T")
c["t"] = R.decyear(c.time.to_numpy())
import sys
sys.path.insert(0, str(H.parents[0] / "interface_bridge"))
import catalogue as K  # noqa: E402
cats = K.catalogues(K.slab())
th, ou = cats["theirs"], cats["ours"]
j = K.match(th, ou)
k = j >= 0
m = pd.DataFrame(dict(MWconv=c.MWconv[k].to_numpy(), mag=c.mag[k].to_numpy(), mag_type=c.mag_type[k].to_numpy(),
                      mag_agency=c.mag_agency[k].to_numpy(), t=c.t[k].to_numpy()))
oo = pd.read_csv(ROOT / "runs/catalog/cat-23/catalog.csv", low_memory=False, usecols=["event_id", "mw", "mw_kind", "mw_type", "mw_agency", "relation_id", "w_interface", "sub_interface"]).set_index("event_id")
q = oo.loc[ou.event_id.to_numpy()[j[k]]].reset_index()
m = pd.concat([m, q], axis=1)
m["w"] = m.w_interface * (m.sub_interface == "interface")
m["dmw"] = m.MWconv - m.mw
lo = np.minimum(m.MWconv, m.mw)
s = (m.w > 0) & (lo >= 4.95) & (np.maximum(m.MWconv, m.mw) < 5.95) & (m.t >= 1990)
m = m[s]
m.to_csv(H / "below6.csv", index=False, float_format="%.3f")
print("events", len(m), "weight", round(m.w.sum(), 1), "weighted mean dMw", round(np.average(m.dmw, weights=m.w), 3))
pd.set_option("display.width", 200)
for by in (["mw_kind"], ["mw_kind", "mw_type"], ["mag_type", "mag_agency"], ["mw_kind", "mag_type"]):
    g = m.groupby(by)
    t = pd.DataFrame(dict(events=g.size(), weight=g.w.sum(), dmw_mean=g.apply(lambda q: np.average(q.dmw, weights=q.w)), dmw_median=g.dmw.median()))
    print(t[t.events >= 5].round(3).sort_values("weight", ascending=False).to_string())
# counts in the bins 5.0-5.9 against 6.0+ on each side
for col in ("mw", "MWconv"):
    print(col, "Mw 5.0-5.4", round(m.w[(m[col] >= 4.95) & (m[col] < 5.45)].sum(), 1), "Mw 5.5-5.9", round(m.w[(m[col] >= 5.45) & (m[col] < 5.95)].sum(), 1))

# events that cross Mw 5.0 (fit floor of the margin table) between the two magnitudes, 1990 on
m = pd.concat([pd.DataFrame(dict(MWconv=c.MWconv[k].to_numpy(), mag=c.mag[k].to_numpy(), mag_type=c.mag_type[k].to_numpy(),
                                 mag_agency=c.mag_agency[k].to_numpy(), t=c.t[k].to_numpy())), q], axis=1)
m["w"] = m.w_interface * (m.sub_interface == "interface")
m["dmw"] = m.MWconv - m.mw
m = m[(m.w > 0) & (m.t >= 1990)]
up = (m.mw < 4.95) & (m.MWconv.round(1) >= 4.95)
dn = (m.mw >= 4.95) & (m.MWconv.round(1) < 4.95)
print("cross up (ours < 5, theirs >= 5):", int(up.sum()), "weight", round(m.w[up].sum(), 1), "| cross down:", int(dn.sum()), "weight", round(m.w[dn].sum(), 1))
for nm, s in (("up", up), ("down", dn)):
    g = m[s].groupby(["mw_kind", "mw_type", "mag_type", "mag_agency"])
    print(nm, "\n", pd.DataFrame(dict(events=g.size(), weight=g.w.sum(), dmw=g.dmw.mean())).sort_values("weight", ascending=False).head(8).round(2).to_string())
s = (m.mw >= 4.45) & (m.mw < 4.95)
g = m[s].groupby(["mw_kind", "mw_type", "mag_type", "mag_agency"])
print("ours 4.5-4.9:\n", pd.DataFrame(dict(events=g.size(), weight=g.w.sum(), dmw=g.dmw.mean(), share_up=g.apply(lambda q: (q.MWconv.round(1) >= 4.95).mean()))).sort_values("weight", ascending=False).head(8).round(3).to_string())
m[up | dn].to_csv(H / "cross5.csv", index=False, float_format="%.3f")
