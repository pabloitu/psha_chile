"""Trial, not used: the proposed sets read out of haz-07's full-tree jobs (every model was run once; post.pick), PGA
mean at 475 and 2475 yr per family and all three, against haz-07 fit."""
import pandas as pd

from psha9.hazard import combine as K
from psha9.hazard import post as P

RUN = "haz-07"
SETS = {"fit": {"interface": ["MontalvaEtAl2017SInter", "ZhaoEtAl2016SInter", "AbrahamsonGulerce2020SInter",
                              "YoungsEtAl1997SInter"],
                "inslab": ["MontalvaEtAl2017SSlab", "AbrahamsonEtAl2015SSlab", "AbrahamsonGulerce2020SSlab",
                           "YoungsEtAl1997SSlab"]},
        "proposed": {"interface": ["ParkerEtAl2020SInter", "AbrahamsonGulerce2020SInter", "ZhaoEtAl2016SInter"],
                     "inslab": ["ParkerEtAl2020SSlab", "ZhaoEtAl2016SSlab"]}}
CR = ["AbrahamsonEtAl2014", "BooreEtAl2014", "CampbellBozorgnia2014", "ChiouYoungs2014"]
F = {f: P.family(f, RUN) for f in ("interface", "inslab", "crustal")}


def sel(r, names):
    trt = r["info"]["trt"]
    ids = [k for k, g in zip(r["info"]["gmm_ids"][trt], r["info"]["gmm"][trt]) if g.split("]")[0].strip("[") in names]
    return P.pick(r, ids)


out = []
for s, fs in SETS.items():
    rs = {"interface": sel(F["interface"], fs["interface"]), "inslab": sel(F["inslab"], fs["inslab"]),
          "crustal": sel(F["crustal"], CR)}
    parts = {f: [(r["curves"], r["w"])] for f, r in rs.items()}
    parts["all"] = [(r["curves"], r["w"]) for r in rs.values()]
    r0 = rs["interface"]
    lv = r0["imtls"]["PGA"]
    j = list(r0["imtls"]).index("PGA")
    for k, ps in parts.items():
        m = K.mean(ps)
        for i, n in enumerate(r0["names"]):
            for poe, rp in ((0.002105, 475), (0.000404, 2475)):
                out.append(dict(set=s, site=n, model=k, rp=rp, pga=P.iml(m[i, j], lv, poe)))
t = pd.DataFrame(out)
t.to_csv("trials/gmm_sets/haz07_proposed.csv", index=False)
p = t[t.rp == 475].pivot_table(index="site", columns=["model", "set"], values="pga", sort=False)
print("| site | interface fit → proposed | in-slab fit → proposed | total fit → proposed | ratio |")
for n in dict.fromkeys(t.site):
    c = [f"{p.loc[n, (k, 'fit')]:.2f} → {p.loc[n, (k, 'proposed')]:.2f}" for k in ("interface", "inslab", "all")]
    print(f"| {n} | " + " | ".join(c) + f" | {p.loc[n, ('all', 'proposed')] / p.loc[n, ('all', 'fit')]:.2f} |")
