"""Trial, not used: the GMM_02 choice rule on the large interface events of gmm-03 (Mw >= 6.5, 7.0, 7.5), and the
residual against distance on them. Screened candidates as in rule.py; per subset the crossed decomposition (bias c,
90 %), the event bootstrap of the mean rank (LLH, EDR, |bias|) and p_best; the total residual ln(obs/pred) per Rrup bin
with an event-bootstrap 90 % interval, per model and for the equal-weight proposed set (mean of the ln medians)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

from psha9.common import plots as P
from psha9.gmm import decomp as D
from psha9.gmm.run import common

ROOT = Path(__file__).resolve().parents[2]
T = Path(__file__).resolve().parent
run = ROOT / "runs/gmm/gmm-03"
cfg = yaml.safe_load(open(ROOT / "config/gmm.yaml"))
IMTS = cfg["map_imts"]
G = cfg["interface"]["gmms"]
keep = [k for k, v in G.items() if not v.get("successor") and not v.get("congress") and not k.endswith("_GLO")]
d = pd.read_csv(run / "records.csv", usecols=["record_id", "event_id", "station", "cls", "mw", "rrup"],
                low_memory=False)
d = d[d.cls == "interface"]
res = pd.read_csv(run / "residuals_interface.csv.gz",
                  usecols=["record_id", "event_id", "station", "gmm", "imt", "obs", "mu", "sig", "r", "mde"])
res = common(res[res.gmm.isin(keep) & res.imt.isin(IMTS)])
SUBS = {"m65": 6.5, "m70": 7.0, "m75": 7.5}
PROP = ["P20_SA", "AG20_SAM", "Z16"]

# decomposition and the rule per subset
st, bt = [], []
for sk, mw in SUBS.items():
    rs = res[res.record_id.isin(d[d.mw >= mw].record_id)]
    n_ev = rs.event_id.nunique()
    rows = []
    for (k, imt), f in rs.groupby(["gmm", "imt"]):
        x = D.crossed(f.r.to_numpy(), f.event_id.to_numpy(), f.station.to_numpy())
        rows.append(dict(gmm=k, imt=imt, bias=x["c"], bias_se=x["se"], tau=x["tau"],
                         phi=np.hypot(x["phi_s2s"], x["phi_ss"])))
    s = pd.DataFrame(rows)
    b = D.boot(rs, s, IMTS, 1000, 2)
    # the equal-weight proposed set: ln median the mean of the three
    f = rs[rs.gmm.isin(PROP)].groupby(["record_id", "imt"]).agg(obs=("obs", "first"), mu=("mu", "mean"),
                                                                event_id=("event_id", "first"),
                                                                station=("station", "first")).reset_index()
    for imt, g in f.groupby("imt"):
        x = D.crossed((g.obs - g.mu).to_numpy(), g.event_id.to_numpy(), g.station.to_numpy())
        rows.append(dict(gmm="proposed set", imt=imt, bias=x["c"], bias_se=x["se"]))
    st.append(pd.DataFrame(rows).assign(subset=sk, n_ev=n_ev, n_rec=rs.record_id.nunique()))
    bt.append(b.assign(subset=sk, n_ev=n_ev))
st, bt = pd.concat(st, ignore_index=True), pd.concat(bt, ignore_index=True)
st.round(3).to_csv(T / "large_events_bias.csv", index=False)
bt.round(3).to_csv(T / "large_events_ranks.csv", index=False)

# total residual against distance, event bootstrap
EDGES = [0, 30, 60, 100, 150, 200, 300]
rng = np.random.default_rng(3)
dist = []
for sk, mw in (("m65", 6.5), ("m70", 7.0), ("m75", 7.5)):
    rs = res[res.record_id.isin(d[d.mw >= mw].record_id) & (res.imt == "PGA")].merge(d[["record_id", "rrup"]])
    s = rs[rs.gmm.isin(PROP)].groupby("record_id").agg(obs=("obs", "first"), mu=("mu", "mean"),
                                                       event_id=("event_id", "first"), rrup=("rrup", "first"))
    s = s.assign(gmm="proposed set", r=s.obs - s.mu).reset_index()
    for k, f in pd.concat([rs, s]).groupby("gmm"):
        f = f.assign(bin=pd.cut(f.rrup, EDGES))
        for bn, g in f.groupby("bin", observed=True):
            ev = g.event_id.unique()
            em = g.groupby("event_id").r.agg(["sum", "size"])
            bs = []
            for _ in range(500):
                pk = rng.choice(ev, len(ev))
                q = em.loc[pk]
                bs.append(q["sum"].sum() / q["size"].sum())
            dist.append(dict(subset=sk, gmm=k, lo=bn.left, hi=bn.right, x=g.rrup.median(), mean=g.r.mean(),
                             p5=np.percentile(bs, 5), p95=np.percentile(bs, 95), n_rec=len(g), n_ev=len(ev)))
dist = pd.DataFrame(dist)
dist.round(3).to_csv(T / "large_events_distance.csv", index=False)

# figures
P.apply(11)
COL = {"P20_SA": P.SERIES[0], "AG20_SAM": P.SERIES[1], "Z16": P.SERIES[2], "M17": "#8a8a8a", "I17": "#3a3a3a",
       "proposed set": "#c0392b"}
LAB = {"P20_SA": "Parker 2020 SA (SA_S)", "AG20_SAM": "Abrahamson–Gülerce 2020 SAM", "Z16": "Zhao 2016",
       "M17": "Montalva 2017 (out)", "I17": "Idini 2017 (out)", "proposed set": "proposed set (equal weights)"}
LS = {"M17": "--", "I17": ":", "proposed set": "-"}
SL = {"m65": "Mw ≥ 6.5", "m70": "Mw ≥ 7.0", "m75": "Mw ≥ 7.5"}

fig, axs = plt.subplots(1, 3, figsize=(16, 4.8), sharey=True)
for a, imt in zip(axs, IMTS):
    for j, k in enumerate(COL):
        f = st[(st.gmm == k) & (st.imt == imt)].set_index("subset").reindex(list(SUBS))
        x = np.arange(3) + (j - 2.5) * 0.12
        a.errorbar(x, f.bias, 1.645 * f.bias_se, fmt="D" if k == "proposed set" else "o", ms=6 if k == "proposed set"
                   else 5, color=COL[k], lw=2 if k == "proposed set" else 1, label=LAB[k])
    n = st[st.imt == imt].groupby("subset").n_ev.first().reindex(list(SUBS))
    a.set_xticks(range(3), [f"{SL[s]}\n({int(v)} events)" for s, v in n.items()])
    a.axhline(0, color=P.INK, lw=0.8)
    a.axhspan(-0.2, 0.2, color=P.INK, alpha=0.06, lw=0)
    a.set_title(imt, fontsize=11)
    P.darkgrid(a)
axs[0].set_ylabel("bias c = ln(obs / pred), 90 %")
axs[0].legend(fontsize=8, loc="lower left")
fig.suptitle("Interface bias on the large events (below 0 the model predicts too high; shaded ±0.2)", x=0.01,
             ha="left", fontsize=12)
fig.tight_layout()
fig.savefig(T / "large_events_bias.png", dpi=150, bbox_inches="tight")

fig, axs = plt.subplots(1, 3, figsize=(18, 5), sharey=True)
for a, sk in zip(axs, ("m65", "m70", "m75")):
    for j, k in enumerate(COL):
        f = dist[(dist.subset == sk) & (dist.gmm == k)]
        x = f.x * (1 + 0.02 * (j - 2.5))
        a.errorbar(x, f["mean"], [f["mean"] - f.p5, f.p95 - f["mean"]], fmt="D" if k == "proposed set" else "o",
                   ms=6 if k == "proposed set" else 4, color=COL[k], ls=LS.get(k, "-"),
                   lw=2.2 if k == "proposed set" else 1.1, label=LAB[k])
    f = dist[(dist.subset == sk) & (dist.gmm == "proposed set")]
    for _, r in f.iterrows():
        a.annotate(f"{r.n_ev} ev\n{r.n_rec} rec", (r.x, 0.93), xycoords=("data", "axes fraction"), ha="center",
                   fontsize=7.5, color=P.INK)
    a.axhline(0, color=P.INK, lw=0.8)
    a.axhspan(-0.2, 0.2, color=P.INK, alpha=0.06, lw=0)
    a.set_xscale("log")
    a.set_xticks([20, 30, 60, 100, 200], ["20", "30", "60", "100", "200"])
    a.minorticks_off()
    a.set_xlabel("Rrup (km)")
    a.set_title(f"{SL[sk]}, PGA", fontsize=11)
    P.darkgrid(a)
axs[0].set_ylabel("total residual ln(obs / pred), 90 % over events")
axs[0].legend(fontsize=8, loc="lower left")
fig.suptitle("Interface PGA residual against distance on the large events (bins 0–30, 30–60, 60–100, 100–150, "
             "150–200, 200–300 km)", x=0.01, ha="left", fontsize=12)
fig.tight_layout()
fig.savefig(T / "large_events_distance.png", dpi=150, bbox_inches="tight")

pd.set_option("display.width", 250)
for sk in SUBS:
    b = bt[bt.subset == sk].set_index("gmm")[["mean_rank", "mean_rank_5", "mean_rank_95", "p_best"]]
    v = st[(st.subset == sk)].assign(v=lambda x: x.bias.round(2).astype(str) + "±" + (1.645 * x.bias_se).round(2)
                                     .astype(str)).pivot(index="gmm", columns="imt", values="v")[IMTS]
    print(f"\n{SL[sk]}, {st[st.subset == sk].n_ev.iloc[0]} events")
    print(v.join(b, how="left").sort_values("mean_rank").round(2).to_string())
print(dist[dist.gmm.isin(["proposed set", "M17"]) & (dist.lo < 100)].round(2).to_string(index=False))
