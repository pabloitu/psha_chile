"""Trial, not used: median PGA (g, Vs30 800) of the in-slab models against Rhypo for a site above the source."""
import numpy as np
import pandas as pd

from psha9.gmm import residuals as R

GM = {"M17": "MontalvaEtAl2017SSlab", "A15": "AbrahamsonEtAl2015SSlab",
      "AG20_SAM": '[AbrahamsonGulerce2020SSlab]\nregion = "SAM"', "Y97": "YoungsEtAl1997SSlab",
      "P20_SA": '[ParkerEtAl2020SSlab]\nregion = "SA"\nsaturation_region = "SA_S"', "Z16": "ZhaoEtAl2016SSlab",
      "K20_SAM": '[KuehnEtAl2020SSlab]\nregion = "SAM"', "I17": "IdiniEtAl2017SSlab"}
rows = []
for mw in (6.0, 7.0, 7.5):
    for z in (30.0, 50.0, 70.0):
        repi = np.array([0, 20, 40, 70, 100, 150.0])
        rh = np.hypot(repi, z)
        half = 0.5 * np.sqrt(10 ** (-3.225 + 0.89 * mw))
        d = pd.DataFrame(dict(event_id=0, mw=mw, rake=-90.0, dip=45.0, ztor=max(z - 0.7 * half, 0), width=2 * half,
                              hypo_depth=z, hypo_lat=-30.6, hypo_lon=-71.5, rrup=np.maximum(rh - half, 5.0), rjb=repi,
                              rhypo=rh, repi=repi, rvolc=0.0, vs30=800.0, vs30measured=False, backarc=False,
                              soiltype=1, sta_lon=-71.7, sta_lat=-30.6))
        for k, g in GM.items():
            mu = R.evaluate(R.gsim(g), d, ["PGA"])[0][0]
            rows += [dict(mw=mw, depth=z, repi=a, rhypo=round(b), gmm=k, pga=np.exp(m)) for a, b, m in zip(repi, rh, mu)]
t = pd.DataFrame(rows)
t.to_csv("trials/m17_slab/medians.csv", index=False)
for mw, z in ((7.0, 30.0), (7.0, 50.0), (7.5, 50.0), (6.0, 50.0), (7.0, 70.0)):
    print(f"Mw {mw}, depth {z}")
    print(t[(t.mw == mw) & (t.depth == z)].pivot(index="gmm", columns="rhypo", values="pga").round(2).to_string())
