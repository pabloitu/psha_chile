"""Trial, not used: Montalva 2017 in-slab at the coastal sites. A point-source disaggregation of the is-04 reference
in-slab (is_slab_ref + is_nest_ref) at PGA, per in-slab model, and the medians against distance. Rhypo exact; Rrup
from Rhypo minus half the rupture side (Strasser et al. 2010 intraslab area, p. 944 Table 1), Rjb = Repi."""
import re

import numpy as np
import pandas as pd
import yaml
from scipy.stats import norm

from psha9.gmm import residuals as R

IS = "runs/inslab/is-04/nrml"
SITES = {"Fray Jorge coast": (-71.736415178, -30.631588208), "Huasco coast": (-71.536415178, -28.881588208),
         "Mejillones": (-70.45, -23.10), "Valparaíso": (-71.62, -33.05)}
GM = {"M17": "MontalvaEtAl2017SSlab", "A15": "AbrahamsonEtAl2015SSlab",
      "AG20_SAM": '[AbrahamsonGulerce2020SSlab]\nregion = "SAM"', "Y97": "YoungsEtAl1997SSlab",
      "P20_SA": '[ParkerEtAl2020SSlab]\nregion = "SA"\nsaturation_region = "SA_S"', "Z16": "ZhaoEtAl2016SSlab",
      "K20_SAM": '[KuehnEtAl2020SSlab]\nregion = "SAM"', "I17": "IdiniEtAl2017SSlab"}
FIT = ["M17", "A15", "AG20_SAM", "Y97"]


def sources():
    rows = []
    for f in ("is_slab_ref.xml", "is_nest_ref.xml"):
        for s in re.findall(r"<pointSource.*?</pointSource>", open(f"{IS}/{f}").read(), flags=re.S):
            lon, lat = map(float, re.search(r"<gml:pos>([-\d.]+) ([-\d.]+)<", s).groups())
            m0 = float(re.search(r'minMag="([\d.]+)"', s).group(1))
            rt = np.array(re.search(r"<occurRates>(.*?)</occurRates>", s).group(1).split(), float)
            hd = [(float(p), float(d)) for p, d in re.findall(r'probability="([\d.]+)" depth="([\d.]+)"', s)]
            for p, d in hd:
                n = len(rt)
                rows.append(np.column_stack([np.full(n, lon), np.full(n, lat), np.full(n, d), m0 + 0.1 * np.arange(n),
                                             rt * p]))
    return pd.DataFrame(np.vstack(rows), columns=["lon", "lat", "depth", "mw", "rate"])


def ctx(s, lon, lat):
    k = 111.2
    dx = (s.lon - lon) * k * np.cos(np.radians(lat))
    dy = (s.lat - lat) * k
    repi = np.hypot(dx, dy)
    rh = np.hypot(repi, s.depth)
    half = 0.5 * np.sqrt(10 ** (-3.225 + 0.89 * s.mw))
    return pd.DataFrame(dict(event_id=np.arange(len(s)), mw=s.mw, rake=-90.0, dip=45.0,
                             ztor=np.maximum(s.depth - half * 0.7, 0.0), width=2 * half, hypo_depth=s.depth,
                             hypo_lat=s.lat, hypo_lon=s.lon, rrup=np.maximum(rh - half, s.depth * 0 + 5.0),
                             rjb=repi, rhypo=rh, repi=repi, rvolc=0.0, vs30=800.0, vs30measured=False, backarc=False,
                             soiltype=1, sta_lon=lon, sta_lat=lat))


src = sources()
x = np.geomspace(0.05, 4.0, 40)
curves, dis = [], []


def one(site, k, p, mu, s, d):
    lam = p @ s.rate.to_numpy()
    a475 = np.exp(np.interp(np.log(1 / 475), np.log(lam[::-1] + 1e-30), np.log(x[::-1])))
    curves.append(dict(site=site, gmm=k, pga475=a475))
    i = min(max(np.searchsorted(x, a475) - 1, 0), len(x) - 2)
    f = (np.log(a475) - np.log(x[i])) / (np.log(x[i + 1]) - np.log(x[i]))
    w = ((1 - f) * p[i] + f * p[i + 1]) * s.rate.to_numpy()
    dis.append(pd.DataFrame(dict(site=site, gmm=k, rhypo=d.rhypo, mw=s.mw, depth=s.depth, w=w / w.sum(),
                                 med=np.exp(mu) if mu is not None else np.nan)))


for site, (lon, lat) in SITES.items():
    s = src[(np.abs(src.lat - lat) < 2) & (np.abs(src.lon - lon) < 2.5)].reset_index(drop=True)
    d = ctx(s, lon, lat)
    m = (d.rhypo < 200).to_numpy() & (s.rate > 0).to_numpy()
    s, d = s[m].reset_index(drop=True), d[m].reset_index(drop=True)
    pf = 0
    for k, g in GM.items():
        mu, sig = R.evaluate(R.gsim(g), d, ["PGA"])[:2]
        e = ((np.log(x)[:, None] - mu[0][None]) / sig[0][None]).astype(np.float32)
        p = np.where(e > 3, 0, (norm.sf(e) - norm.sf(3)) / norm.cdf(3)).astype(np.float32)
        del e
        one(site, k, p, mu[0], s, d)
        if k in FIT:
            pf = pf + p / len(FIT)
        del p
    one(site, "fit", pf, None, s, d)
    del pf
    print(site, len(s), flush=True)
c = pd.DataFrame(curves)
D = pd.concat(dis, ignore_index=True)
c.to_csv("trials/m17_slab/pga475.csv", index=False)
print(c.pivot(index="gmm", columns="site", values="pga475").round(2).to_string())
D["rb"] = pd.cut(D.rhypo, [0, 50, 70, 100, 150, 300])
D["mb"] = pd.cut(D.mw, [5, 6, 6.5, 7, 7.5, 8.5], right=False)
D["db"] = pd.cut(D.depth, [0, 50, 70, 100, 300])
for b in ("rb", "mb", "db"):
    t = D.groupby(["site", "gmm", b], observed=True).w.sum().unstack(b).round(2)
    t.to_csv(f"trials/m17_slab/disagg_{b}.csv")
    print(t.loc[pd.IndexSlice[["Fray Jorge coast", "Valparaíso"], ["M17", "A15", "AG20_SAM", "Y97", "P20_SA", "fit"]], :].to_string())
for k in ("rhypo", "mw", "depth"):
    D[k + "_w"] = D[k] * D.w
print(D.groupby(["site", "gmm"])[["rhypo_w", "mw_w", "depth_w"]].sum().round(1).unstack("site").to_string())
