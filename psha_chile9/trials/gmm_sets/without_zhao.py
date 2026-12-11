"""Trial, not used: the hazard of haz-08 (full trees, every model of the GMM union run once) read out with the
proposed set and without Zhao 2016 (interface only; interface and in-slab); post.pick, equal shares; PGA mean at 475
and 2475 yr per family and all three."""
import pandas as pd

from psha9.hazard import combine as K
from psha9.hazard import post as P

RUN = "haz-08"
IF = {"P": "ParkerEtAl2020SInter", "A": "AbrahamsonGulerce2020SInter", "Z": "ZhaoEtAl2016SInter"}
IS = {"P": "ParkerEtAl2020SSlab", "Z": "ZhaoEtAl2016SSlab"}
CR = ["AbrahamsonEtAl2014", "BooreEtAl2014", "CampbellBozorgnia2014", "ChiouYoungs2014"]
SETS = {"proposed": ("PAZ", "PZ"), "no Zhao interface": ("PA", "PZ"), "no Zhao both": ("PA", "P")}
import numpy as np


def join(ns):
    """The tree jobs of haz-08 joined with their part shares (post.family reads the parts of the current config)."""
    rs = [P.load(n, RUN) for n in ns]
    r = dict(rs[0])
    r["w"] = np.concatenate([x["w"] * x["info"]["part"] for x in rs])
    r["curves"] = np.concatenate([x["curves"] for x in rs], axis=1)
    r["gmm"] = sum((x["gmm"] for x in rs), [])
    return r


F = {"interface": join(["tree_if"]), "inslab": join(["tree_is"]), "crustal": join(["tree_cr_A_t15", "tree_cr_A_t15_u3"])}


def sel(r, names):
    trt = r["info"]["trt"]
    ids = [k for k, g in zip(r["info"]["gmm_ids"][trt], r["info"]["gmm"][trt])
           if g.split("]")[0].strip("[") in names and ('region = "GLO"' not in g)]
    return P.pick(r, ids)


out = []
for s, (fi, fs) in SETS.items():
    rs = {"interface": sel(F["interface"], [IF[c] for c in fi]), "inslab": sel(F["inslab"], [IS[c] for c in fs]),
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
t.to_csv("trials/gmm_sets/without_zhao.csv", index=False)
p = t[t.rp == 475].pivot_table(index="site", columns=["model", "set"], values="pga", sort=False).round(2)
print(p.to_string())
