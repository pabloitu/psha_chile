"""Trial, not used: residuals of the proposed interface set at the stations near the coastal hazard sites (gmm-03,
PGA). The set's residual ln(obs) - mean of the three ln medians is split over all interface events (crossed event and
station terms, decomp.crossed): c + δB + δS2S + δWS. Per site, the stations within 25 km: their station terms δS2S, and
δWS against Rrup (all Mw, Mw >= 6.5 marked), with the interface disaggregation's distance shares (disagg_coast)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P
from psha9.gmm import decomp as D
from psha9.gmm.records import km

ROOT = Path(__file__).resolve().parents[2]
T = Path(__file__).resolve().parent
R = 25.0
EDGES = [0, 30, 60, 100, 150, 200, 300]
d = pd.read_csv(ROOT / "runs/gmm/gmm-03/records.csv", usecols=["record_id", "event_id", "station", "cls", "mw", "rrup",
                                                               "vs30", "sta_lon", "sta_lat"], low_memory=False)
d = d[d.cls == "interface"]
res = pd.read_csv(ROOT / "runs/gmm/gmm-03/residuals_interface.csv.gz", usecols=["record_id", "gmm", "imt", "obs", "mu"])
res = res[(res.imt == "PGA") & res.gmm.isin(["P20_SA", "AG20_SAM", "Z16"])]
s = res.groupby("record_id").agg(obs=("obs", "first"), mu=("mu", "mean"), n=("gmm", "size"))
s = s[s.n == 3].join(d.set_index("record_id"), how="inner").reset_index()
x = D.crossed((s.obs - s.mu).to_numpy(), s.event_id.to_numpy(), s.station.to_numpy())
s["c"], s["db"] = x["c"], s.event_id.map(x["b"])
s["ds2s"], s["dws"] = s.station.map(x["a"]), x["w"]
GM = {"P20_SA": ("Parker 2020 SA (SA_S)", P.SERIES[0]), "AG20_SAM": ("Abrahamson–Gülerce 2020 SAM", P.SERIES[1]),
      "Z16": ("Zhao 2016", P.SERIES[2])}
tm = pd.read_csv(ROOT / "runs/gmm/gmm-03/terms_interface.csv.gz", usecols=["record_id", "station", "gmm", "imt", "ds2s",
                                                                        "dws"])
tm = tm[(tm.imt == "PGA") & tm.gmm.isin(list(GM)) & tm.record_id.isin(s.record_id)].merge(s[["record_id", "rrup"]])
print(f"set, all interface events, PGA: c {x['c']:+.2f} ± {x['se']:.2f}, tau {x['tau']:.2f}, "
      f"phiS2S {x['phi_s2s']:.2f}, phiSS {x['phi_ss']:.2f}")

sites = pd.read_csv(T / "disagg_coast/site_names.csv")
dis = pd.read_csv(T / "disagg_coast/distance_shares.csv", index_col=0) if (T / "disagg_coast/distance_shares.csv").exists() \
    else None
st = s.groupby("station").agg(lon=("sta_lon", "first"), lat=("sta_lat", "first"), vs30=("vs30", "first"),
                              ds2s=("ds2s", "first"), n=("record_id", "size"))
rows = []
P.apply(10)
fig, axs = plt.subplots(3, 4, figsize=(18, 11.5), sharey=True)
for a, (_, z) in zip(axs.flat, sites.iterrows()):
    st["dist"] = km(st.lon.to_numpy(), st.lat.to_numpy(), z.lon, z.lat)
    near = st[st.dist <= R]
    f = s[s.station.isin(near.index)]
    big = f[f.mw >= 6.5]
    a.scatter(f.rrup, f.dws, s=6, color="#9a9a9a", alpha=0.5, lw=0, label="records, all Mw (set)")
    a.scatter(big.rrup, big.dws, s=18, color=P.INK, edgecolor="white", lw=0.3, label="records, Mw ≥ 6.5 (set)")
    b = f.assign(bin=pd.cut(f.rrup, EDGES)).groupby("bin", observed=True).dws.agg(["mean", "sem", "size"])
    mid = [(i.left + i.right) / 2 for i in b.index]
    a.errorbar(mid, b["mean"], 1.645 * b["sem"].fillna(0), fmt="-D", ms=5, color="#c0392b", lw=1.6,
               label="proposed set, bin mean (90 %)", zorder=4)
    sm = {}
    for j, (k, (lab, col)) in enumerate(GM.items()):
        g = tm[(tm.gmm == k) & tm.station.isin(near.index)]
        q = g.assign(bin=pd.cut(g.rrup, EDGES)).groupby("bin", observed=True).dws.mean()
        a.plot([((i.left + i.right) / 2) * (1 + 0.04 * (j - 1)) for i in q.index], q.to_numpy(), "-o", ms=3.5,
               lw=1.1, color=col, label=f"{lab}, bin mean")
        w = g.groupby("station").agg(ds2s=("ds2s", "first"), n=("record_id", "size"))
        sm[k] = (w.ds2s * w.n).sum() / w.n.sum() if len(w) else np.nan
    a.axhline(0, color=P.INK, lw=0.8)
    a.set_xscale("log")
    a.set_xticks([10, 30, 60, 100, 200], ["10", "30", "60", "100", "200"])
    a.minorticks_off()
    a.set_xlim(8, 320)
    a.set_ylim(-2, 2)
    s2s = (near.ds2s * near.n).sum() / near.n.sum() if len(near) else np.nan
    txt = (f"{len(near)} stations ≤ {R:.0f} km, {len(f)} rec ({len(big)} Mw ≥ 6.5)\n"
           f"δS2S set {s2s:+.2f}; Parker {sm['P20_SA']:+.2f}, AG20 {sm['AG20_SAM']:+.2f}, Zhao {sm['Z16']:+.2f}")
    if dis is not None and z["name"] in dis.index:
        q = dis.loc[z["name"]]
        txt += f"\nhazard from Rrup < 30 km: {q['0–30']:.0f} %, < 60 km: {q['0–30'] + q['30–60']:.0f} %"
        top = max(["0–30", "30–60", "60–100"], key=lambda c: q[c])
        lo, hi = (float(v) for v in top.split("–"))
        a.axvspan(max(lo, 8), hi, color="#c0392b", alpha=0.10, lw=0)
        a.text((max(lo, 8) * hi) ** 0.5, 1.75, f"{q[top]:.0f} % of the hazard", ha="center", fontsize=7.5,
               color="#c0392b")
    a.text(0.02, 0.03, txt, transform=a.transAxes, fontsize=7.5, va="bottom")
    a.set_title(z["name"], fontsize=10)
    P.darkgrid(a)
    near30 = f[f.rrup < 30]
    rows.append(dict(site=z["name"], stations=len(near), records=len(f), records_m65=len(big),
                     ds2s=s2s, **{f"ds2s_{k}": v for k, v in sm.items()}, dws_lt30=near30.dws.mean() if len(near30) else np.nan, n_lt30=len(near30),
                     dws_30_60=f[(f.rrup >= 30) & (f.rrup < 60)].dws.mean(),
                     n_30_60=len(f[(f.rrup >= 30) & (f.rrup < 60)]),
                     total_lt60_m65=(big[big.rrup < 60].obs - big[big.rrup < 60].mu).mean(),
                     n_lt60_m65=len(big[big.rrup < 60])))
for a in axs[:, 0]:
    a.set_ylabel("δWS (within-event), PGA")
for a in axs[-1]:
    a.set_xlabel("Rrup (km)")
axs.flat[-1].axis("off")
h, l = axs.flat[0].get_legend_handles_labels()
axs.flat[-1].legend(h, l, loc="center", fontsize=9)
fig.suptitle(f"Proposed interface set: within-event residual against distance at the stations within {R:.0f} km of "
             "each coastal site (PGA; > 0 the set predicts too low); trial, not used", x=0.01, ha="left", fontsize=12)
fig.tight_layout()
fig.savefig(T / "coast_residuals.png", dpi=140, bbox_inches="tight")
t = pd.DataFrame(rows)
t.round(2).to_csv(T / "coast_residuals.csv", index=False)
print(t.round(2).to_string(index=False))
