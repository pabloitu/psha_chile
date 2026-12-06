"""Trial, not used: bias of whole sets on gmm-03 (the weighted mean of the members' ln medians, equal weights unless
given), per subset, on the near-source records and per Mw band, at the map periods; crossed event/station split."""
import numpy as np
import pandas as pd

from psha9.gmm import decomp as D

run = "runs/gmm/gmm-03"
SETS = {"interface": {"proposed": ["P20_SA", "AG20_SAM", "Z16"], "fit": ["M17", "Z16", "AG20_SAM", "Y97"],
                      "fit65": ["P20_SA", "AG20_SAM", "Z16", "M17"],
                      "csn": {"CB15": 0.2, "I17": 0.2, "M17": 0.2, "Y97": 0.2, "Z16": 0.2}},
        "inslab": {"proposed": ["P20_SA", "Z16"], "fit": ["M17", "A15", "AG20_SAM", "Y97"],
                   "fit65": ["P20_SA", "Z16", "AG20_SAM", "K20_SAM"], "csn": {"CB15": 0.34, "M17": 0.34, "Y97": 0.32}}}
d = pd.read_csv(f"{run}/records.csv")
rows = []
for cls, S in SETS.items():
    res = pd.read_csv(f"{run}/residuals_{cls}.csv.gz")
    res = res[res.imt.isin(["PGA", "SA(0.2)", "SA(1.0)"])].merge(d[["record_id", "mw", "rrup", "rhypo"]], on="record_id")
    for name, w in S.items():
        w = w if isinstance(w, dict) else {k: 1 / len(w) for k in w}
        f = res[res.gmm.isin(w)]
        n = f.groupby(["imt", "record_id"]).gmm.nunique()
        full = n[n == len(w)].index
        f = f.set_index(["imt", "record_id"]).loc[lambda x: x.index.isin(full)].reset_index()
        f["wr"] = f.r * f.gmm.map(w)
        g = f.groupby(["imt", "record_id"]).agg(r=("wr", "sum"), event_id=("event_id", "first"),
                                                 station=("station", "first"), mw=("mw", "first"),
                                                 rrup=("rrup", "first"), rhypo=("rhypo", "first")).reset_index()
        near = (g.rhypo if cls == "inslab" else g.rrup) < 60
        for lab, m in [("all", g.mw >= 0), ("Mw ≥ 6.5", g.mw >= 6.5), ("near < 60 km", near),
                       ("Mw 5.0–6.0", (g.mw < 6.0)), ("Mw 6.0–6.5", (g.mw >= 6.0) & (g.mw < 6.5)),
                       ("Mw 6.5–7.5", (g.mw >= 6.5) & (g.mw < 7.5)), ("Mw ≥ 7.5", g.mw >= 7.5)]:
            for imt, h in g[m].groupby("imt"):
                if h.event_id.nunique() < 3:
                    continue
                x = D.crossed(h.r.to_numpy(), h.event_id.to_numpy(), h.station.to_numpy())
                rows.append(dict(cls=cls, set=name, subset=lab, imt=imt, n_ev=h.event_id.nunique(), bias=x["c"],
                                 se=x["se"]))
t = pd.DataFrame(rows)
t.to_csv("trials/gmm_sets/set_bias.csv", index=False)
t["v"] = t.bias.map("{:+.2f}".format) + "±" + (1.645 * t.se).map("{:.2f}".format)
pd.set_option("display.width", 250)
for cls in SETS:
    print(f"\n{cls}")
    print(t[t.cls == cls].pivot_table(index=["subset"], columns=["set", "imt"], values="v", aggfunc="first").to_string())
