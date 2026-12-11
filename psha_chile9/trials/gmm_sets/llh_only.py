"""Trial, not used: the choice on LLH alone (scherbaum_2009, not read), Mw >= 6.5, screened candidates of gmm-03.
Per class: mean LLH over PGA, SA(0.2), SA(1.0); event bootstrap (1000) of it; p_best = share of resamples where a
model's mean LLH is at most the full-sample best model's; the LLH weights 2^-LLH normalised; the bias of the
equal-weight set of the models with p_best >= 0.05."""
import numpy as np
import pandas as pd
import yaml
from scipy.stats import norm

from psha9.gmm import decomp as D
from psha9.gmm.run import common

run = "runs/gmm/gmm-03"
cfg = yaml.safe_load(open("config/gmm.yaml"))
IM = cfg["map_imts"]
d = pd.read_csv(f"{run}/records.csv", usecols=["record_id", "cls", "mw"], low_memory=False)
rng = np.random.default_rng(2)
for cls in ("interface", "inslab"):
    G = cfg[cls]["gmms"]
    keep = [k for k, v in G.items() if not v.get("successor") and not v.get("congress") and not k.endswith("_GLO")]
    res = pd.read_csv(f"{run}/residuals_{cls}.csv.gz", usecols=["record_id", "event_id", "station", "gmm", "imt", "obs",
                                                                "mu", "sig"])
    res = common(res[res.gmm.isin(keep) & res.imt.isin(IM)])
    res = res[res.record_id.isin(d[(d.cls == cls) & (d.mw >= 6.5)].record_id)]
    res["lp"] = -norm.logpdf(res.obs, res.mu, res.sig) / np.log(2)
    ev = np.unique(res.event_id)
    e = res.groupby(["event_id", "gmm", "imt"]).lp.agg(["sum", "size"]).reset_index()
    S = e.pivot_table(index="event_id", columns=["imt", "gmm"], values="sum").loc[ev]
    N = e.pivot_table(index="event_id", columns=["imt", "gmm"], values="size").loc[ev]
    gm = sorted(res.gmm.unique())
    def llh(c):
        return np.mean([(c @ S[i][gm].to_numpy()) / (c @ N[i][gm].to_numpy()) for i in IM], 0)
    full = llh(np.ones(len(ev)))
    C = np.stack([np.bincount(rng.integers(0, len(ev), len(ev)), minlength=len(ev)) for _ in range(1000)])
    B = np.array([llh(c) for c in C])
    best = int(np.argmin(full))
    t = pd.DataFrame(dict(gmm=gm, llh=full, llh_5=np.percentile(B, 5, 0), llh_95=np.percentile(B, 95, 0),
                          p_best=np.mean(B <= B[:, [best]], 0), w_llh=2.0 ** -full / (2.0 ** -full).sum()))
    print(f"\n{cls}, Mw >= 6.5, {len(ev)} events, LLH alone")
    print(t.sort_values("llh").round(3).to_string(index=False))
    kept = t[t.p_best >= 0.05].gmm.tolist()
    f = res[res.gmm.isin(kept)].groupby(["record_id", "imt"]).agg(obs=("obs", "first"), mu=("mu", "mean"),
                                                                 event_id=("event_id", "first"),
                                                                 station=("station", "first")).reset_index()
    out = []
    for imt in IM:
        g = f[f.imt == imt]
        x = D.crossed((g.obs - g.mu).to_numpy(), g.event_id.to_numpy(), g.station.to_numpy())
        out.append(f"{imt} {x['c']:+.2f} ± {1.645 * x['se']:.2f}")
    print("kept", kept, "| set bias:", "; ".join(out))
