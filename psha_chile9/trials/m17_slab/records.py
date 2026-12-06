"""Trial, not used: the in-slab records of gmm-02 by Rhypo and Mw, and each model's bias on the near-source ones."""
import numpy as np
import pandas as pd

from psha9.gmm import residuals as R

run = "runs/gmm/gmm-02"
d = pd.read_csv(f"{run}/records.csv")
d = d[d.cls == "inslab"]
d["rb"] = pd.cut(d.rhypo, [0, 70, 100, 150, 300])
d["mb"] = pd.cut(d.mw, [5, 6, 6.5, 7, 8], right=False)
print(d.groupby(["rb", "mb"], observed=False).agg(rec=("record_id", "size"), ev=("event_id", "nunique")).unstack("mb").to_string())
print("hypo depth of events with a record at Rhypo < 100:",
      d[d.rhypo < 100].groupby("event_id").hypo_depth.first().describe().round(0).to_dict())
e = d[(d.rhypo < 100) & (d.mw >= 6.5)].groupby("event_id").agg(mw=("mw", "first"), z=("hypo_depth", "first"),
                                                                 n=("record_id", "size"), rmin=("rhypo", "min"))
print(e.round(1).to_string())
r = pd.read_csv(f"{run}/residuals_inslab.csv.gz").merge(d[["record_id", "rhypo", "mw"]], on="record_id")
r = r[r.imt == "PGA"]
rows = []
for (k, b), f in r.groupby(["gmm", pd.cut(r.rhypo, [0, 100, 150, 300])], observed=True):
    c, se, t, p = R.bias(f.r.to_numpy(), f.event_id.to_numpy())
    rows.append(dict(gmm=k, rb=str(b), n_ev=f.event_id.nunique(), bias=c, se=se))
    if b.right == 100:
        g = f[f.mw >= 6.0]
        if g.event_id.nunique() >= 3:
            c, se, t, p = R.bias(g.r.to_numpy(), g.event_id.to_numpy())
            rows.append(dict(gmm=k, rb="(0, 100], Mw>=6", n_ev=g.event_id.nunique(), bias=c, se=se))
t = pd.DataFrame(rows)
t.to_csv("trials/m17_slab/near_bias.csv", index=False)
print(t.assign(v=t.bias.round(2).astype(str) + " ± " + t.se.round(2).astype(str)).pivot(index="gmm", columns="rb", values="v").to_string())
print(t.groupby("rb").n_ev.first())

# the records closest to what the coast's hazard is made of (Rhypo < 60 km; hypocentres above 50 km)
for lab, m in (("Rhypo < 60", r.rhypo < 60), ("depth < 50", r.merge(d[["record_id", "hypo_depth"]], on="record_id").hypo_depth.to_numpy() < 50)):
    f = r[m]
    print(lab, f.event_id.nunique(), "events", f.record_id.nunique(), "records, Mw", f.mw.min(), "-", f.mw.max(),
          "Rhypo", round(f.rhypo.min()), "-", round(f.rhypo.max()))
    print(" ".join(f"{k}:{R.bias(g.r.to_numpy(), g.event_id.to_numpy())[0]:+.2f}±{R.bias(g.r.to_numpy(), g.event_id.to_numpy())[1]:.2f}"
                   for k, g in f.groupby("gmm") if k in ("M17", "A15", "AG20_SAM", "Y97", "P20_SA", "Z16", "K20_SAM", "I17")))
