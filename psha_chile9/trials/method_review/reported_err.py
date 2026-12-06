"""Trial, not used: the depth error each source reports for an event against the error from the D-CAT-14 tables,
both scored on the difference to Riedel-Hornig depths (matched events, 2017-2021, slab top <= 60 km).
Scores: share of |dz| within 1 sigma (68 % if calibrated), median |z|, mean Gaussian log-likelihood (higher: better)."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(__import__("pathlib").Path(__file__).parents[1] / "calibration"))
import common as K  # noqa: E402
from psha9.catalog import locate  # noqa: E402
from psha9.stats import depth as DP  # noqa: E402
from psha9.stats.gr import CFG  # noqa: E402

OUT = K.ROOT / "trials/method_review"
c, g = K.load()
R = CFG["depth"]["rh"]
r = pd.read_csv(K.ROOT / R["file"], usecols=["Date", "Time", "Lat", "Lon", "Dep", "Dep_Error", "Ml"])
r = r[r.Ml >= R["ml"]]
r["t"] = (pd.to_datetime(r.Date + "T" + r.Time, format="ISO8601") - pd.Timestamp("1970-01-01")).dt.total_seconds()
r = r.sort_values("t").reset_index(drop=True)
tq = (pd.to_datetime(c.time.str[:23], format="ISO8601") - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy()
k = (g.known & (c.depth_kind == "measured")).to_numpy() & (tq >= r.t.min() - 60) & (tq <= r.t.max() + 60) & (g.top <= 60).to_numpy()
ia, ib = DP.match(tq[k], c.lat.to_numpy()[k], c.lon.to_numpy()[k], r.t.to_numpy(), r.Lat.to_numpy(), r.Lon.to_numpy(), R["dt"], R["dd"])
ix = np.flatnonzero(k)[ia]
x = pd.DataFrame({"event_id": c.event_id.to_numpy()[ix], "key": c.depth_src.to_numpy()[ix], "off": c.offshore.to_numpy()[ix],
                  "dz": c.depth.to_numpy()[ix] + r.Dep.to_numpy()[ib], "s_tab": c.depth_sigma.to_numpy()[ix],
                  "s_rh": r.Dep_Error.to_numpy()[ib]})

run = K.ROOT / "runs/catalog/cat-06"
e = pd.read_csv(run / "events_matched.csv", low_memory=False)
L = pd.read_csv(run / "links.csv", low_memory=False, dtype={"src_id": str, "origin_id": str})
rec = locate.records(e, L[L.event_id.isin(x.event_id)])[0][["event_id", "key", "depth_err"]]
x = x.merge(rec, on=["event_id", "key"], how="left").rename(columns={"depth_err": "s_rep"})
x.loc[x.s_rep <= 0, "s_rep"] = np.nan
x["s_rh"] = x.s_rh.fillna(0).clip(0, 20)


def score(q, s):
    v = np.sqrt(s ** 2 + q.s_rh ** 2)
    z = q.dz / v
    return pd.Series({"n": len(q), "med_sigma": np.median(s), "within_1sigma": np.mean(np.abs(z) <= 1), "med_absz": np.median(np.abs(z)),
                      "loglik": np.mean(-0.5 * z ** 2 - np.log(v) - 0.5 * np.log(2 * np.pi))})


rows = []
for (s, o), q in x.groupby(["key", "off"]):
    h = q[q.s_rep.notna()]
    rows.append({"src": s, "off": o, "n": len(q), "share_reported": len(h) / len(q),
                 **score(h, h.s_rep).add_prefix("rep_"), **score(h, h.s_tab).add_prefix("tab_")})
O = pd.DataFrame(rows)
O = O[O.n >= 30].round(3)
O.to_csv(OUT / "reported_vs_table.csv", index=False)
print(O.drop(columns=["rep_n", "tab_n"]).to_string(index=False))
h = x[x.s_rep.notna()]
print("all with a reported error:", len(h), "of", len(x))
print(pd.DataFrame({"reported": score(h, h.s_rep), "table": score(h, h.s_tab)}).round(3).to_string())
