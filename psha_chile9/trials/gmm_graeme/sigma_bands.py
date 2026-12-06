"""Trial, not used: the data's τ, φ and σ against the model's, per Mw band (gmm-02 residuals)."""
import numpy as np
import pandas as pd

from psha9.gmm import residuals as R

run = "runs/gmm/gmm-02"
edges = [5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 9.5]
rows = []
for cls in ("interface", "inslab"):
    res = pd.read_csv(f"{run}/residuals_{cls}.csv.gz")
    d = pd.read_csv(f"{run}/records.csv", usecols=["record_id", "mw", "hypo_depth", "rrup"])
    res = res.merge(d, on="record_id")
    res["band"] = pd.cut(res.mw, edges, right=False)
    for (k, imt, b), f in res.groupby(["gmm", "imt", "band"], observed=True):
        if f.event_id.nunique() < 3:
            continue
        c, t, p = R.mixed(f.r.to_numpy(), f.event_id.to_numpy())
        rows.append(dict(cls=cls, gmm=k, imt=imt, band=str(b), n_ev=f.event_id.nunique(), n_rec=len(f), bias=c,
                         tau=t, phi=p, sig=np.hypot(t, p), tau_m=np.sqrt((f.tau ** 2).mean()),
                         phi_m=np.sqrt((f.phi ** 2).mean()), sig_m=np.sqrt((f.sig ** 2).mean())))
    g = d[d.record_id.isin(res.record_id)].merge(res[["record_id", "event_id"]].drop_duplicates(), on="record_id")
    e = g.groupby("event_id").agg(mw=("mw", "first"), z=("hypo_depth", "first"))
    print(cls, "Mw", e.mw.min(), e.mw.max(), "depth", e.z.quantile([0, .05, .5, .95, 1]).round(0).tolist(),
          "rrup", g.rrup.quantile([0, .5, 1]).round(0).tolist())
t = pd.DataFrame(rows)
t["ratio"] = t.sig / t.sig_m
t.to_csv("trials/gmm_graeme/sigma_bands.csv", index=False)
p = t[t.imt == "PGA"].groupby(["cls", "band"]).agg(n_ev=("n_ev", "first"), tau=("tau", "median"),
                                                   phi=("phi", "median"), sig=("sig", "median"),
                                                   sig_m=("sig_m", "median"), ratio_min=("ratio", "min"),
                                                   ratio_med=("ratio", "median"), ratio_max=("ratio", "max"))
print(p.round(2).to_string())
q = t[t.gmm.isin(["M16", "M17", "Z06", "P20_SA", "AG20_SAM", "Z16"])].pivot_table(
    index=["cls", "gmm"], columns="band", values="ratio", aggfunc="mean")
print(q.round(2).to_string())
