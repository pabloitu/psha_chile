"""Trial, not used: the GMM_02 rule (R2 on Mw >= 6.5, screened candidates of gmm-03) with κ of the EDR as Kale & Akkar
(2013, eq. 9-10, p. 1075) define it: the medians Y corrected by the line of Y regressed on the observations a, so
DE_corr² is the residual sum of squares of Y on a. decomp.boot regresses a on Y. Everything else as decomp.boot."""
import numpy as np
import pandas as pd
import yaml
from scipy.stats import norm, rankdata

from psha9.gmm import decomp as D
from psha9.gmm.run import common

run = "runs/gmm/gmm-03"
cfg = yaml.safe_load(open("config/gmm.yaml"))
IM = cfg["map_imts"]
d = pd.read_csv(f"{run}/records.csv", usecols=["record_id", "cls", "mw"], low_memory=False)
st = pd.read_csv(f"{run}/stats.csv")
src = open(D.__file__).read()
assert "syy - sxy ** 2 / sxx" in src
ns = {}
exec(src.replace("from . import residuals as R", "from psha9.gmm import residuals as R").replace(
    "from .records import CFG", "from psha9.gmm.records import CFG").replace(
    "syy - sxy ** 2 / sxx", "sxx - sxy ** 2 / syy"), ns)
out = []
for cls in ("interface", "inslab"):
    G = cfg[cls]["gmms"]
    keep = [k for k, v in G.items() if not v.get("successor") and not v.get("congress") and not k.endswith("_GLO")]
    res = pd.read_csv(f"{run}/residuals_{cls}.csv.gz")
    res = common(res[res.gmm.isin(keep) & res.imt.isin(IM)])
    for mw in (6.5, 6.0):
        rs = res[res.record_id.isin(d[(d.cls == cls) & (d.mw >= mw)].record_id)]
        sk = "m65" if mw == 6.5 else "m60"
        for lab, f in (("code", D.boot), ("paper", ns["boot"])):
            b = f(rs, st[(st.cls == cls) & (st.subset == sk)], IM, 1000, 2)
            out.append(b.assign(cls=cls, subset=sk, kappa=lab))
B = pd.concat(out)
B.round(3).to_csv("trials/gmm_sets/edr_paper.csv", index=False)
pd.set_option("display.width", 200)
for (cls, sk), f in B.groupby(["cls", "subset"], sort=False):
    t = f.pivot(index="gmm", columns="kappa", values=["mean_rank", "p_best"]).round(2)
    print(f"\n{cls} {sk}")
    print(t.sort_values(("mean_rank", "paper")).to_string())
