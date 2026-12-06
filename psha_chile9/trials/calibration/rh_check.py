"""Trial, not used (CAT_04 task 3): our weights with our depths against Riedel-Hornig et al. (2026) on the matched
events inside Chile, 2017-2021. Their class (Type) and our rules run on their depths. A check, not ground truth."""
import numpy as np
import pandas as pd

import common as K
from psha9.stats import depth as DP
from psha9.stats.gr import CFG

C = K.C
R = CFG["depth"]["rh"]
c, g = K.load()
r = pd.read_csv(K.ROOT / R["file"], usecols=["Date", "Time", "Lat", "Lon", "Dep", "Dep_Error", "Ml", "Type"])
r = r[r.Ml >= R["ml"]]
r["t"] = (pd.to_datetime(r.Date + "T" + r.Time, format="ISO8601") - pd.Timestamp("1970-01-01")).dt.total_seconds()
r = r.sort_values("t").reset_index(drop=True)
tq = (pd.to_datetime(c.time.str[:23], format="ISO8601") - pd.Timestamp("1970-01-01")).dt.total_seconds().to_numpy()
k = (g.known & (c.depth_kind == "measured")).to_numpy() & (tq >= r.t.min() - 60) & (tq <= r.t.max() + 60)
ia, ib = DP.match(tq[k], c.lat.to_numpy()[k], c.lon.to_numpy()[k], r.t.to_numpy(), r.Lat.to_numpy(), r.Lon.to_numpy(), R["dt"], R["dd"])
idx = np.flatnonzero(k)[ia]
rr = r.iloc[ib].reset_index(drop=True)
print("matched", len(idx))
keep = (g.top.to_numpy()[idx] <= C.SI["top"] + 5) & ~g.sea.to_numpy()[idx] & ~g.nonquake.to_numpy()[idx] & (rr.Type != "NC").to_numpy()
idx, rr = idx[keep], rr[keep].reset_index(drop=True)
lab = rr.Type.map({"Interplate": 0, "Intraslab": 1, "Crustal": 2, "Outerrise": 3}).to_numpy()
print("over the shallow slab, classed by RH:", len(idx), rr.Type.value_counts().to_dict())
# our rules on their depths
gr = g.copy()
gr.loc[gr.index[idx], "z"] = -rr.Dep.to_numpy()
gr.loc[gr.index[idx], "sig"] = np.maximum(np.nan_to_num(rr.Dep_Error.to_numpy(), nan=2.0), 2.0)
gr["d"] = gr.z - gr.top
rows, conf = [], []
names = ["interface", "in-slab", "crustal"]
for nm, s in K.SET.items():
    o = C.classify(g, w=s["w"], fade=s["fade"])[0]
    W = o[["a_interface", "a_inslab", "a_crustal"]].to_numpy()[idx]
    o2 = C.classify(gr, w=s["w"], fade=s["fade"])[0]
    W2 = o2[["a_interface", "a_inslab", "a_crustal"]].to_numpy()[idx]
    for j, cl in enumerate(names):
        y = (lab == j).astype(float)
        rows.append({"setting": nm, "class": cl, "n_rh": int(y.sum()), "ours_sum": W[:, j].sum(), "ours_on_rh_depths_sum": W2[:, j].sum(),
                     "brier_vs_rh_type": np.mean((W[:, j] - y) ** 2), "brier_rh_depths_vs_rh_type": np.mean((W2[:, j] - y) ** 2),
                     "brier_ours_vs_ours_on_rh_depths": np.mean((W[:, j] - W2[:, j]) ** 2)})
    if nm in (K.REF, "w12.5", "w10"):
        for j, cl in enumerate(["Interplate", "Intraslab", "Crustal"]):
            m = lab == j
            conf.append({"setting": nm, "rh_type": cl, "n": int(m.sum()), **{f"our_{q}": W[m, i].sum() for i, q in enumerate(names)}})
T = pd.DataFrame(rows)
T.round(4).to_csv(K.OUT / "rh_check.csv", index=False)
Cf = pd.DataFrame(conf)
Cf.round(1).to_csv(K.OUT / "rh_confusion.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 20)
print(T.round(3).to_string(index=False))
print(Cf.round(1).to_string(index=False))
