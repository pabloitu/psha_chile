"""Trial, not used: the choice rule of GMM_02 Part D on gmm-03. Screen (Cotton et al. 2006 criteria 2 and 4, as the CSN
applied them, bravo_2026 p. 88; one version per group), then the bootstrap of the mean rank (LLH, EDR, |bias|) on the
screened candidates per subset, with each model's bias, near-source bias and Mw-band bias at the map periods."""
import numpy as np
import pandas as pd
import yaml

from psha9.gmm import decomp as D
from psha9.gmm.run import common

run = "runs/gmm/gmm-03"
cfg = yaml.safe_load(open("config/gmm.yaml"))
mi = cfg["map_imts"]
m = pd.read_csv(f"{run}/model_table.csv")
st = pd.read_csv(f"{run}/stats.csv")
d = pd.read_csv(f"{run}/records.csv")
tb = pd.read_csv(f"{run}/trends_bins.csv")
out = []
for cls in ("interface", "inslab"):
    G = cfg[cls]["gmms"]
    keep = [k for k, v in G.items() if not v.get("successor") and not v.get("congress") and not k.endswith("_GLO")]
    res = pd.read_csv(f"{run}/residuals_{cls}.csv.gz")
    res = common(res[res.gmm.isin(keep)])
    for sk in ("all", "m60", "m65"):
        ids = d[(d.cls == cls) & (d.mw >= cfg["subsets"][sk].get("mw_min", 0))].record_id
        rs = res[res.record_id.isin(ids)]
        b = D.boot(rs, st[(st.cls == cls) & (st.subset == sk)], mi, 1000, 2)
        out.append(b.assign(cls=cls, subset=sk, n_ev=rs.event_id.nunique()))
B = pd.concat(out, ignore_index=True)
B.to_csv("trials/gmm_sets/screened_boot.csv", index=False)
pd.set_option("display.width", 250)
for (cls, sk), f in B.groupby(["cls", "subset"], sort=False):
    s = st[(st.cls == cls) & (st.subset == sk) & st.imt.isin(mi)]
    bias = s.pivot(index="gmm", columns="imt", values="bias")[mi].round(2)
    ok = (s.assign(ok=(s.bias.abs() <= 1.645 * s.bias_se)).groupby("gmm").ok.all())
    nb = st[(st.cls == cls) & (st.subset == "all") & st.imt.isin(mi)].pivot(index="gmm", columns="imt", values="near_bias")[mi].round(2)
    nb.columns = ["near_" + c for c in nb.columns]
    t = f.set_index("gmm")[["mean_rank", "mean_rank_5", "mean_rank_95", "p_best"]].join(bias).join(ok.rename("bias0")).join(nb)
    print(f"\n{cls} {sk} n_ev={f.n_ev.iloc[0]}")
    print(t.sort_values("mean_rank").round(2).to_string())
# bias per Mw band at PGA, SA(1.0)
for cls in ("interface", "inslab"):
    f = tb[(tb.cls == cls) & (tb["var"] == "mw") & tb.imt.isin(["PGA", "SA(1.0)"])]
    f = f.assign(v=f["mean"].round(2).astype(str) + "±" + (1.645 * f.se).round(2).astype(str), band=f.lo.astype(str))
    print(f"\n{cls} bias per Mw band (c + δB), 90 %")
    print(f.pivot_table(index=["gmm", "imt"], columns="band", values="v", aggfunc="first").to_string())
