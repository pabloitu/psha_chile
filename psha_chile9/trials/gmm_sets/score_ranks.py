"""Trial, not used: the three scores of the GMM_02 rule, separately, on the screened candidates of gmm-03, Mw >= 6.5:
LLH, EDR and |bias| (generalised least-squares mean with the model's own τ, φ of the data, as decomp.boot), each at
PGA, SA(0.2), SA(1.0), with its rank among the candidates; the mean of the nine ranks is the merged rank. Figure: per
model one bar per score (mean over the three periods), rescaled across the models so the best is longest (horizontal
version of the multiscore figure of the Italy experiment, italy2010_experiment/figures/Fig7_multiscore)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from scipy.stats import norm, rankdata

from psha9.common import plots as P
from psha9.gmm.run import common

ROOT = Path(__file__).resolve().parents[2]
T = Path(__file__).resolve().parent
run = ROOT / "runs/gmm/gmm-03"
cfg = yaml.safe_load(open(ROOT / "config/gmm.yaml"))
IM = cfg["map_imts"]
IMA = ["PGA", "SA(0.2)", "SA(0.5)", "SA(1.0)", "SA(2.0)"]
d = pd.read_csv(run / "records.csv", usecols=["record_id", "cls", "mw"], low_memory=False)
st = pd.read_csv(run / "stats.csv")
PROP = {"interface": ["P20_SA", "AG20_SAM", "Z16"], "inslab": ["P20_SA", "Z16"]}
rows = []
for cls in ("interface", "inslab"):
    G = cfg[cls]["gmms"]
    keep = [k for k, v in G.items() if not v.get("successor") and not v.get("congress") and not k.endswith("_GLO")]
    res = pd.read_csv(run / f"residuals_{cls}.csv.gz", usecols=["record_id", "event_id", "gmm", "imt", "obs", "mu",
                                                                "sig", "mde", "r"])
    res = common(res[res.gmm.isin(keep) & res.imt.isin(IMA)])
    res = res[res.record_id.isin(d[(d.cls == cls) & (d.mw >= 6.5)].record_id)]
    gm = list(dict.fromkeys(res.gmm))
    sq = st[(st.cls == cls) & (st.subset == "m65")].set_index(["gmm", "imt"])
    for imt in IMA:
        f = res[res.imt == imt]
        p = f.pivot(index="record_id", columns="gmm")
        ev = f.drop_duplicates("record_id").set_index("record_id").event_id.loc[p.index].to_numpy()
        o = p["obs"][gm[0]].to_numpy()
        for k in gm:
            mu, sg, md, r = (p[c][k].to_numpy() for c in ("mu", "sig", "mde", "r"))
            llh = np.mean(-norm.logpdf(o, mu, sg) / np.log(2))
            b = np.cov(mu, o)
            kap = np.sqrt(np.mean((o - mu) ** 2) / (np.var(o) - b[0, 1] ** 2 / np.var(mu)))
            edr = np.sqrt(kap * np.mean(md ** 2))
            q = sq.loc[(k, imt)]
            e, ie = np.unique(ev, return_inverse=True)
            ne, se_ = np.bincount(ie).astype(float), np.bincount(ie, r)
            w = 1 / (q.phi ** 2 + ne * q.tau ** 2)
            rows.append(dict(cls=cls, gmm=k, imt=imt, llh=llh, edr=edr, abs_bias=abs((w * se_).sum() / (w * ne).sum()),
                             bias=q.bias))
t = pd.DataFrame(rows)
for s in ("llh", "edr", "abs_bias"):
    t[f"rank_{s}"] = t.groupby(["cls", "imt"])[s].rank(method="min")
t.round(3).to_csv(T / "score_ranks.csv", index=False)
pd.set_option("display.width", 250)
for cls in ("interface", "inslab"):
    f = t[(t.cls == cls) & t.imt.isin(IM)]
    rk = f.pivot(index="gmm", columns="imt", values=["rank_llh", "rank_edr", "rank_abs_bias"])
    rk.columns = [f"{a[5:]} {b}" for a, b in rk.columns]
    rk["mean rank"] = rk.mean(1)
    print(f"\n{cls}, Mw >= 6.5: rank of each score (1 best)")
    print(rk.sort_values("mean rank").round(2).to_string())

# figure
P.apply(11)
SC = {"llh": ("LLH (bits)", "#8b0000"), "edr": ("EDR", "#ff8c00"), "abs_bias": ("|bias| (ln)", "#008080")}
fig, axs = plt.subplots(1, 2, figsize=(15, 8.5), gridspec_kw={"width_ratios": [1.15, 1]})
for a, cls in zip(axs, ("interface", "inslab")):
    tc = t[(t.cls == cls) & t.imt.isin(IM)]
    f = tc.groupby("gmm")[list(SC)].mean()
    rk = tc.groupby("gmm")[[f"rank_{s}" for s in SC]].mean().mean(1)
    f = f.loc[rk.sort_values().index]
    n, h = len(f), 0.26
    for j, (s, (lab, col)) in enumerate(SC.items()):
        v = f[s]
        x = (v.max() - v) / (v.max() - v.min())
        y = np.arange(n) + (j - 1) * h
        a.barh(y, 0.12 + 0.88 * x, height=h * 0.92, color=col, label=lab)
        for yy, xx, vv in zip(y, x, v):
            a.text(0.12 + 0.88 * xx + 0.01, yy, f"{vv:.2f}", va="center", fontsize=7.5, color=col)
    a.set_yticks(range(n), [("● " if k in PROP[cls] else "") + f"{k}  (mean rank {rk[k]:.1f})" for k in f.index])
    a.invert_yaxis()
    a.set_xlim(0, 1.15)
    a.set_xticks([0.12, 1.0], ["worst", "best"])
    a.set_title(f"{'interface' if cls == 'interface' else 'in-slab'}, Mw ≥ 6.5 "
                f"({t[t.cls == cls].gmm.nunique()} screened models)", fontsize=11)
    P.darkgrid(a)
axs[0].legend(fontsize=9, loc="lower right")
fig.suptitle("The three scores of each model, mean over PGA, SA 0.2, SA 1.0; each rescaled across the models, longest "
             "is best; values at the bar ends; ●: in the proposed set; ordered by the merged rank", x=0.01,
             ha="left", fontsize=11)
fig.tight_layout()
fig.savefig(T / "score_ranks.png", dpi=150, bbox_inches="tight")

# one figure per zone, one panel per period; models in the merged-rank order of the three mapped periods
for cls in ("interface", "inslab"):
    tc = t[t.cls == cls]
    rk = tc[tc.imt.isin(IM)].groupby("gmm")[[f"rank_{s}" for s in SC]].mean().mean(1).sort_values()
    fig, axs = plt.subplots(1, len(IMA), figsize=(4.2 * len(IMA), 8.5), sharey=True)
    for a, imt in zip(axs, IMA):
        f = tc[tc.imt == imt].set_index("gmm").loc[rk.index]
        n, h = len(f), 0.26
        for j, (s, (lab, col)) in enumerate(SC.items()):
            v = f[s]
            x = (v.max() - v) / (v.max() - v.min())
            y = np.arange(n) + (j - 1) * h
            a.barh(y, 0.12 + 0.88 * x, height=h * 0.92, color=col, label=lab)
            for yy, xx, vv, rr in zip(y, x, v, f[f"rank_{s}"]):
                a.text(0.12 + 0.88 * xx + 0.01, yy, f"{vv:.2f} ({rr:.0f})", va="center", fontsize=6.8, color=col)
        a.set_yticks(range(n), [("● " if k in PROP[cls] else "") + k for k in rk.index])
        a.set_xlim(0, 1.32)
        a.set_xticks([0.12, 1.0], ["worst", "best"])
        a.set_title(imt + ("" if imt in IM else "  (not in the rule)"), fontsize=11)
        P.darkgrid(a)
    axs[0].invert_yaxis()
    axs[0].legend(fontsize=8, loc="lower right")
    fig.suptitle(f"{'Interface' if cls == 'interface' else 'In-slab'}, Mw ≥ 6.5: LLH, EDR, |bias| per period, rescaled "
                 "across the models (longest best); value (rank) at the bar end; ●: proposed set; order: merged rank of "
                 "PGA, SA 0.2, SA 1.0", x=0.01, ha="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(T / f"score_ranks_{cls}.png", dpi=140, bbox_inches="tight")
