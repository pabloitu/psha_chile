"""Trial, not used: the GMM_02 rule without EDR (Pablo, 11 Dec: remove Kale and Akkar), on the screened candidates of
gmm-03: R2 = mean rank of LLH and |bias| at PGA, SA(0.2), SA(1.0), event bootstrap (1000), p_best >= 0.05; R3 = the
equal-weight set's 90 % bias interval holds zero on the subset and its bands >= 6.5, else drop the lowest p_best."""
import numpy as np
import pandas as pd
import yaml

from psha9.gmm import decomp as D
from psha9.gmm.run import common

run = "runs/gmm/gmm-03"
cfg = yaml.safe_load(open("config/gmm.yaml"))
IM = cfg["map_imts"]
d = pd.read_csv(f"{run}/records.csv", usecols=["record_id", "cls", "mw"], low_memory=False)
st = pd.read_csv(f"{run}/stats.csv")
src = open(D.__file__).read()
assert "for x in (llh, edr, ab)" in src
ns = {}
exec(src.replace("from . import residuals as R", "from psha9.gmm import residuals as R").replace(
    "from .records import CFG", "from psha9.gmm.records import CFG").replace(
    "for x in (llh, edr, ab)", "for x in (llh, ab)"), ns)


def setbias(res, ks, mws):
    f = res[res.gmm.isin(ks)].groupby(["record_id", "imt"]).agg(
        obs=("obs", "first"), mu=("mu", "mean"), n=("gmm", "size"), event_id=("event_id", "first"),
        station=("station", "first")).reset_index()
    f = f[f.n == len(ks)].merge(d[["record_id", "mw"]])
    out, ok = [], True
    for lab, lo, hi in mws:
        for imt in IM:
            g = f[(f.imt == imt) & (f.mw >= lo) & (f.mw < hi)]
            x = D.crossed((g.obs - g.mu).to_numpy(), g.event_id.to_numpy(), g.station.to_numpy())
            ok &= abs(x["c"]) <= 1.645 * x["se"]
            out.append(f"{lab} {imt} {x['c']:+.2f}±{1.645 * x['se']:.2f}")
    return ok, out


rows = []
for cls, sk, mw in (("interface", "m65", 6.5), ("inslab", "m65", 6.5), ("inslab", "m60", 6.0)):
    G = cfg[cls]["gmms"]
    keep = [k for k, v in G.items() if not v.get("successor") and not v.get("congress") and not k.endswith("_GLO")]
    res = pd.read_csv(f"{run}/residuals_{cls}.csv.gz")
    res = common(res[res.gmm.isin(keep) & res.imt.isin(IM)])
    res = res[res.record_id.isin(d[(d.cls == cls) & (d.mw >= mw)].record_id)]
    b = ns["boot"](res, st[(st.cls == cls) & (st.subset == sk)], IM, 1000, 2).sort_values("mean_rank")
    rows.append(b.assign(cls=cls, subset=sk))
    print(f"\n{cls} {sk}: LLH + |bias|")
    print(b[["gmm", "mean_rank", "mean_rank_5", "mean_rank_95", "p_best"]].round(2).to_string(index=False))
    kept = b[b.p_best >= 0.05].sort_values("p_best", ascending=False).gmm.tolist()
    bands = [(f"Mw ≥ {mw}", mw, 99), ("6.5–7.5", 6.5, 7.5), ("≥ 7.5", 7.5, 99)] if cls == "interface" else \
        [(f"Mw ≥ {mw}", mw, 99)] + ([("6.0–6.5", 6.0, 6.5)] if mw == 6.0 else []) + [("≥ 6.5", 6.5, 99)]
    while kept:
        ok, txt = setbias(res, kept, bands)
        print("set", kept, "passes" if ok else "fails", "|", "; ".join(txt))
        if ok:
            break
        kept = kept[:-1]
pd.concat(rows).round(3).to_csv("trials/gmm_sets/no_edr.csv", index=False)
