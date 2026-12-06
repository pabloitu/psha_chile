"""Trial, not used: in-slab sets chosen on Mw >= 6.0; set bias per band and in-slab hazard over haz-07 fit."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import psha9.gmm.gsims  # noqa: F401
from openquake.commonlib import datastore

from psha9.gmm import decomp as D

run = "runs/gmm/gmm-03"
S = {"m60": ["Z16", "P20_SA", "I17"], "m65": ["P20_SA", "Z16"], "fit": ["M17", "A15", "AG20_SAM", "Y97"]}
d = pd.read_csv(f"{run}/records.csv")
res = pd.read_csv(f"{run}/residuals_inslab.csv.gz")
res = res[res.imt.isin(["PGA", "SA(0.2)", "SA(1.0)"])].merge(d[["record_id", "mw", "rhypo"]], on="record_id")
rows = []
for name, k in S.items():
    f = res[res.gmm.isin(k)]
    n = f.groupby(["imt", "record_id"]).gmm.nunique()
    f = f.set_index(["imt", "record_id"]).loc[lambda x: x.index.isin(n[n == len(k)].index)].reset_index()
    g = f.groupby(["imt", "record_id"]).agg(r=("r", "mean"), event_id=("event_id", "first"), station=("station", "first"),
                                            mw=("mw", "first"), rhypo=("rhypo", "first")).reset_index()
    for lab, m in [("Mw 5.0–6.0", g.mw < 6), ("Mw ≥ 6.0", g.mw >= 6), ("Mw 6.0–6.5", (g.mw >= 6) & (g.mw < 6.5)),
                   ("Mw ≥ 6.5", g.mw >= 6.5), ("near < 60 km", g.rhypo < 60)]:
        for imt, h in g[m].groupby("imt"):
            x = D.crossed(h.r.to_numpy(), h.event_id.to_numpy(), h.station.to_numpy())
            rows.append(dict(set=name, subset=lab, imt=imt, n=h.event_id.nunique(),
                             v=f"{x['c']:+.2f}±{1.645 * x['se']:.2f}"))
t = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(t.pivot_table(index=["subset"], columns=["set", "imt"], values="v", aggfunc="first").to_string())
N = json.loads(Path("runs/hazard/haz-07/jobs/row_if_gmm_csn/build.json").read_text())["site_names"]
ds = datastore.read(int(Path("trials/gmm_sets/jobs/is/calc_id.txt").read_text()))
nm = [str(r.gsim_rlz.value[0]).split("]")[0].strip("[") for r in ds["full_lt"].get_realizations()]
hc = ds["hcurves-rlzs"][:]
im = ds["oqparam"].imtls
C = {"Z16": "ZhaoEtAl2016SSlab", "P20_SA": "ParkerEtAl2020SSlab", "I17": "IdiniEtAl2017SSlab",
     "M17": "MontalvaEtAl2017SSlab", "A15": "AbrahamsonEtAl2015SSlab", "AG20_SAM": "AbrahamsonGulerce2020SSlab",
     "Y97": "YoungsEtAl1997SSlab"}
ix = {n: i for i, n in enumerate(nm)}
out = []
for j, imt in enumerate(im):
    lv = np.asarray(im[imt])
    for s in range(len(N)):
        r = {}
        for name, k in S.items():
            p = np.mean([hc[s, ix[C[g]], j] for g in k], axis=0)
            r[name] = np.exp(np.interp(np.log(0.002105), np.log(p[::-1] + 1e-30), np.log(lv[::-1])))
        out.append(dict(site=N[s], imt=imt, **r))
h = pd.DataFrame(out)
for c in ("m60", "m65"):
    h[c + "/fit"] = h[c] / h.fit
print(h.groupby("imt")[["m60/fit", "m65/fit"]].describe().loc[:, (slice(None), ["50%", "min", "max"])].round(2).to_string())
print(h[h.imt == "PGA"].set_index("site")[["fit", "m65", "m60"]].round(2).to_string())
