"""Trial, not used: the GM1 rank after the successor screen (M16, Z06, A15, AB03 out), with and without |bias|."""
import pandas as pd
import yaml

from psha9.gmm import scores as S

run = "runs/gmm/gmm-02"
cfg = yaml.safe_load(open("config/gmm.yaml"))
sc = pd.read_csv(f"{run}/scores.csv")
mt = pd.read_csv(f"{run}/model_table.csv")
sc = sc.merge(mt[["cls", "subset", "gmm", "imt", "bias"]], on=["cls", "subset", "gmm", "imt"])
out = ["M16", "Z06", "A15", "AB03"]
for cls in ("interface", "inslab"):
    G = {k: v.get("group") for k, v in cfg[cls]["gmms"].items()}
    for sk in ("all", "m65"):
        t = sc[(sc.cls == cls) & (sc.subset == sk) & ~sc.gmm.isin(out)]
        r, m = S.ranks(t)
        a = S.top(m, G, 4)[0]
        l = t.groupby("imt").llh.rank(method="min")
        e = t.groupby("imt").edr.rank(method="min")
        b = t.bias.abs().groupby(t.imt).rank(method="min")
        mb = pd.DataFrame(dict(gmm=t.gmm, mean_rank=(l + e + b) / 3, llh_rank=l)).groupby("gmm").mean().reset_index()
        print(cls, sk, "LLH+EDR:", a, "| +|bias|:", S.top(mb, G, 4)[0])

# the bias condition (Question 6): walk the rank, keep a model whose 90 % bias interval holds zero at all periods
for cls in ("interface", "inslab"):
    G = {k: v.get("group") for k, v in cfg[cls]["gmms"].items()}
    for sk in ("all", "m65"):
        t = sc[(sc.cls == cls) & (sc.subset == sk) & ~sc.gmm.isin(out)]
        m = S.ranks(t)[1].sort_values(["mean_rank", "llh_rank"])
        b = mt[(mt.cls == cls) & (mt.subset == sk)]
        ok = (b.bias.abs() <= 1.645 * b.bias_se).groupby(b.gmm).all()
        print(cls, sk, "bias ok:", S.top(m[m.gmm.map(ok)], G, 4)[0], "| fail:", sorted(ok.index[~ok]))
