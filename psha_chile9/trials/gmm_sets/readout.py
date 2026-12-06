"""Trial, not used: the sets read out of the three local jobs of run.py (per-model curves, single source branch per
family). A family's curve is the weighted mean of its models' curves; the total is 1 − Π(1 − P_family). PGA, SA(0.2),
SA(1.0) at 475 and 2475 yr, per set, at the 25 haz-07 sites."""
from pathlib import Path

import numpy as np
import pandas as pd
import psha9.gmm.gsims  # noqa: F401
from openquake.commonlib import datastore

J = Path(__file__).resolve().parent / "jobs"
NGA = {"AbrahamsonEtAl2014": 0.25, "BooreEtAl2014": 0.25, "CampbellBozorgnia2014": 0.25, "ChiouYoungs2014": 0.25}
SETS = {
    "fit": ({"MontalvaEtAl2017SInter": .25, "ZhaoEtAl2016SInter": .25, "AbrahamsonGulerce2020SInter": .25,
             "YoungsEtAl1997SInter": .25},
            {"MontalvaEtAl2017SSlab": .25, "AbrahamsonEtAl2015SSlab": .25, "AbrahamsonGulerce2020SSlab": .25,
             "YoungsEtAl1997SSlab": .25}, NGA),
    "fit65": ({"ParkerEtAl2020SInter": .25, "AbrahamsonGulerce2020SInter": .25, "ZhaoEtAl2016SInter": .25,
               "MontalvaEtAl2017SInter": .25},
              {"ParkerEtAl2020SSlab": .25, "ZhaoEtAl2016SSlab": .25, "AbrahamsonGulerce2020SSlab": .25,
               "KuehnEtAl2020SSlab": .25}, NGA),
    "proposed": ({"ParkerEtAl2020SInter": 1 / 3, "AbrahamsonGulerce2020SInter": 1 / 3, "ZhaoEtAl2016SInter": 1 / 3},
                 {"ParkerEtAl2020SSlab": .5, "ZhaoEtAl2016SSlab": .5}, NGA),
    "csn": ({"ContrerasBoroschek2015SInter": .2, "IdiniEtAl2017SInter": .2, "MontalvaEtAl2017SInter": .2,
             "YoungsEtAl1997SInter": .2, "ZhaoEtAl2016SInter": .2},
            {"ContrerasBoroschek2015SSlab": .34, "MontalvaEtAl2017SSlab": .34, "YoungsEtAl1997SSlab": .32},
            {"ArtetaEtAl2023_Vs30": 1.0}),
    "csn_without_cb15": ({"IdiniEtAl2017SInter": .25, "MontalvaEtAl2017SInter": .25, "YoungsEtAl1997SInter": .25,
                          "ZhaoEtAl2016SInter": .25},
                         {"MontalvaEtAl2017SSlab": .5, "YoungsEtAl1997SSlab": .5}, {"ArtetaEtAl2023_Vs30": 1.0}),
}
SETS["csn_nga_crustal"] = (SETS["csn"][0], SETS["csn"][1], NGA)
POE = {"475": 0.002105, "2475": 0.000404}


def curves(k):
    ds = datastore.read(int((J / k / "calc_id.txt").read_text()))
    oq = ds["oqparam"]
    rl = ds["full_lt"].get_realizations()
    names = [str(r.gsim_rlz.value[0]).split("]")[0].strip("[") for r in rl]
    hc = ds["hcurves-rlzs"][:]
    sites = pd.read_csv(J / k / "sites.csv")
    ds.close()
    return names, hc, oq.imtls, sites


def level(lv, p, poe):
    return np.exp(np.interp(np.log(poe), np.log(p[::-1] + 1e-30), np.log(lv[::-1])))


C = {k: curves(k) for k in ("if", "is", "cr")}
import json
NAMES = json.loads((Path(__file__).resolve().parents[2] / "runs/hazard/haz-07/jobs/row_if_gmm_csn/build.json")
                   .read_text())["site_names"]
rows = []
for s, ws in SETS.items():
    fam = []
    for (k, w) in zip(("if", "is", "cr"), ws):
        nm, hc, imtls, _ = C[k]
        idx = {n: i for i, n in enumerate(nm)}
        fam.append(sum(v * hc[:, idx[g]] for g, v in w.items()))
    tot = 1 - np.prod([1 - f for f in fam], axis=0)
    imtls = C["if"][2]
    for m, imt in enumerate(imtls):
        lv = np.asarray(imtls[imt])
        for i in range(tot.shape[0]):
            for rp, poe in POE.items():
                rows.append(dict(set=s, site=i, imt=imt, rp=rp, total=level(lv, tot[i, m], poe),
                                 interface=level(lv, fam[0][i, m], poe), inslab=level(lv, fam[1][i, m], poe),
                                 crustal=level(lv, fam[2][i, m], poe)))
t = pd.DataFrame(rows)
t["site"] = t.site.map(dict(enumerate(NAMES)))
t.to_csv(Path(__file__).resolve().parent / "hazard_sets.csv", index=False)
f = t[t.set == "fit"].set_index(["site", "imt", "rp"])
r = []
for s_, g in t[t.set != "fit"].groupby("set"):
    g = g.set_index(["site", "imt", "rp"])
    for c in ("total", "interface", "inslab", "crustal"):
        q = (g[c] / f[c]).replace([float("inf")], float("nan")).dropna()
        for (imt, rp), v in q.groupby(level=[1, 2]):
            r.append(dict(set=s_, family=c, imt=imt, rp=rp, median=v.median(), p10=v.quantile(.1), p90=v.quantile(.9),
                          min=v.min(), max=v.max()))
pd.DataFrame(r).round(2).to_csv(Path(__file__).resolve().parent / "hazard_ratios.csv", index=False)
print(t[(t.imt == "PGA") & (t.rp == "475")].pivot_table(index="site", columns="set", values="total").round(2)
      .to_string())
