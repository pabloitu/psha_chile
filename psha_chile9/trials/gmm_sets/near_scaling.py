"""Trial, not used: PGA medians of the proposed interface models against Mw at Rrup 25 km (the distance that carries
89 % of the interface hazard at Fray Jorge coast, disagg_fjc), with Montalva 2017 for reference, and the interface
records of gmm-03 within 30 km. Scenario: site above the rupture (rjb 0, rx 20 km), dip 15, rake 90, ztor 10 km,
hypocentre 25 km deep, Rhypo 60 km, Vs30 800, z1.0 and z2.5 each model's default."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P
from psha9.gmm import residuals as R

ROOT = Path(__file__).resolve().parents[2]
T = Path(__file__).resolve().parent
M = np.round(np.arange(6.5, 9.61, 0.05), 2)
d = pd.DataFrame(dict(event_id=np.arange(len(M)), mw=M, rake=90.0, dip=15.0, ztor=10.0, width=200.0,
                      hypo_depth=25.0, hypo_lat=-30.6, hypo_lon=-72.0, rrup=25.0, rjb=0.0, rhypo=60.0, repi=55.0,
                      rx=20.0, ry0=0.0, rvolc=0.0, vs30=800.0, vs30measured=False, backarc=False, soiltype=1,
                      sta_lon=-71.74, sta_lat=-30.63))
G = {"P20_SA": '[ParkerEtAl2020SInter]\nregion = "SA"\nsaturation_region = "SA_S"',
     "AG20_SAM": '[AbrahamsonGulerce2020SInter]\nregion = "SAM"', "Z16": "[ZhaoEtAl2016SInter]",
     "M17": "[MontalvaEtAl2017SInter]", "K20_SAM": "[KuehnEtAl2020SInter]\nregion = \"SAM\""}
med, sig = {}, {}
for k, s in G.items():
    mu, sg, _, _ = R.evaluate(R.gsim(s), d, ["PGA"])
    med[k], sig[k] = np.exp(mu[0]), sg[0]
lnset = np.mean([np.log(med[k]) for k in ("P20_SA", "AG20_SAM", "Z16")], 0)
sset = np.mean([sig[k] for k in ("P20_SA", "AG20_SAM", "Z16")], 0)
rec = pd.read_csv(ROOT / "runs/gmm/gmm-03/records.csv", usecols=["record_id", "event_id", "cls", "mw", "rrup",
                                                                 "vs30", "PGA"], low_memory=False)
rec = rec[(rec.cls == "interface") & (rec.rrup < 30) & (rec.mw >= 6.5)]

P.apply(11)
COL = {"P20_SA": P.SERIES[0], "AG20_SAM": P.SERIES[1], "Z16": P.SERIES[2], "M17": "#8a8a8a", "K20_SAM": "#7b3fa0"}
LAB = {"P20_SA": "Parker 2020 SA (SA_S)", "AG20_SAM": "Abrahamson–Gülerce 2020 SAM", "Z16": "Zhao 2016",
       "M17": "Montalva 2017 (out)", "K20_SAM": "Kuehn 2020 SAM (candidate)"}
fig, a = plt.subplots(figsize=(9, 5.6))
a.axvspan(8.0, 9.6, color=P.INK, alpha=0.06, lw=0)
a.text(8.05, 0.03, "Mw 8–9.5: about 70 % of the interface\nhazard at Fray Jorge coast", fontsize=8,
       transform=a.get_xaxis_transform(), va="bottom")
for k in G:
    a.plot(M, med[k], color=COL[k], lw=1.4, ls="--" if k == "M17" else "-", label=LAB[k])
a.plot(M, np.exp(lnset), color="#c0392b", lw=2.6, label="proposed set, median")
a.plot(M, np.exp(lnset + 1.5 * sset), color="#c0392b", lw=1.2, ls=":", label="proposed set, median × e^(1.5σ)")
sc = a.scatter(rec.mw, rec.PGA, c=rec.rrup, cmap="viridis", s=36, edgecolor=P.INK, lw=0.5, zorder=5,
               label="records, Rrup < 30 km")
fig.colorbar(sc, ax=a, label="record Rrup (km)")
a.axhline(1.09, color=P.INK, lw=0.8, ls="-.")
a.text(9.55, 1.13, "interface PGA 475 yr at Fray Jorge coast (1.09 g)", fontsize=8, ha="right")
a.set_yscale("log")
a.set_ylim(0.05, 4)
a.set_xlim(6.5, 9.6)
a.set_xlabel("Mw")
a.set_ylabel("PGA (g)")
a.legend(fontsize=8, loc="upper left")
P.darkgrid(a)
fig.suptitle("Interface PGA at Rrup 25 km against magnitude (Vs30 800); records at their own Vs30 (243–842); "
             "trial, not used", x=0.01, ha="left", fontsize=11)
fig.tight_layout()
fig.savefig(T / "near_scaling.png", dpi=150, bbox_inches="tight")
out = pd.DataFrame({"mw": M, **{f"{k}_g": med[k] for k in G}, "set_g": np.exp(lnset), "set_sigma": sset,
                    "set_p1.5sig_g": np.exp(lnset + 1.5 * sset)})
out.round(3).to_csv(T / "near_scaling.csv", index=False)
print(out[out.mw.isin([7.0, 7.5, 8.0, 8.3, 8.5, 9.0, 9.5])].round(2).to_string(index=False))
print(rec.sort_values("mw").round(2).to_string(index=False))
