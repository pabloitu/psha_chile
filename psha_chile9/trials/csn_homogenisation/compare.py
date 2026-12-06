"""Trial, not used (CAT, 3 Dec; dossier orchestration/CAT_handoff_csn_homogenisation.md): the CSN's homogenisation
(CAT_MASCSN26 version 3, MWconv) next to ours (cat-23), Cabello et al. (2025) and Candia and Macedo (2026).

1. b (Aki) against the lowest magnitude fitted, 1976 on and 2011 on, each catalogue on its own events in the
   collection box (as figures/catalog/mw_b_floor.py): b_floor.csv.
2. The scale each homogenisation chose for its events of Mw 4.8-5.2 from 1990: scale_near5.csv.
3. Each catalogue's Mw put on our matched events (match of trials/interface_bridge/catalogue.py), our margin fit with
   the stats-11 completeness tables held; all matched events, Mw < 6 and Mw >= 6 apart: effect.csv.

Usage: python trials/csn_homogenisation/compare.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
sys.path.insert(0, str(ROOT / "trials/interface_bridge"))
sys.path.insert(0, str(ROOT / "figures/catalog"))
import catalogue as K  # noqa: E402
import complete as CP  # noqa: E402
from mw_common import CAB, CAN, others  # noqa: E402
from psha9.catalog.figs import aki  # noqa: E402
from psha9.stats import gr as G  # noqa: E402
from psha9.stats import run as R  # noqa: E402

CSN = "CSN (MASCSN26 v3)"
SHOW = np.round(np.arange(4.3, 6.51, 0.1), 1)
BOX = {"lat": (-58.0, -15.5), "lon": (-80.0, -60.0)}

# the four catalogues on their own events
o = pd.read_csv(ROOT / "runs/catalog/cat-23/catalog.csv", low_memory=False,
                usecols=["event_id", "time", "lon", "lat", "mw", "mw_kind", "mw_type", "mw_agency", "nonquake"])
o = o[o.nonquake.isna()]
c = pd.read_csv(K.THEIRS, comment="#")
c = c.assign(time=c.datetime.str.replace(" ", "T"), mw=c.MWconv)
c = c[c.lat.between(*BOX["lat"]) & c.lon.between(*BOX["lon"])]
cats = {"ours (cat-23)": o, **others(), CSN: c}
rows = []
for name, d in cats.items():
    yr = R.decyear(d.time.astype(str).str.slice(0, 19).to_numpy())
    m = np.round(d.mw.to_numpy(float) + 1e-9, 1)
    for y0 in (1976, 2011):
        x = m[np.isfinite(m) & (yr >= y0)]
        for f in SHOW:
            rows.append(dict(catalogue=name, since=y0, floor=f, b=aki(x, f), n=int((x >= f - 1e-9).sum())))
B = pd.DataFrame(rows)
B.to_csv(H / "b_floor.csv", index=False, float_format="%.4f")
s = B[B.floor.between(4.65, 5.85)].groupby(["catalogue", "since"]).b.agg(["min", "max"])
s["range"] = s["max"] - s["min"]
print(s.round(3).to_string())

# the scale chosen near Mw 5
rows = []
for name, d, sc in (("ours (cat-23)", o, o.mw_kind + " " + o.mw_agency.astype(str) + " " + o.mw_type.astype(str)),
                    (CSN, c, c.mag_type + " " + c.mag_agency),
                    (CAN, cats[CAN], cats[CAN].magtype.astype(str) + " " + cats[CAN].agency.astype(str))):
    yr = R.decyear(d.time.astype(str).str.slice(0, 19).to_numpy())
    k = (d.mw.round(1) >= 4.8) & (d.mw.round(1) <= 5.2) & (yr >= 1990)
    v = sc[k].value_counts()
    for g, n in v.head(8).items():
        rows.append(dict(catalogue=name, scale=g, events=int(n), share=n / k.sum()))
S = pd.DataFrame(rows)
S.to_csv(H / "scale_near5.csv", index=False, float_format="%.3f")
print(S.round(3).to_string(index=False))


# their Mw on our events
def fit(d, w, te, T):
    y = yaml.safe_load((CP.ST / "run.yaml").read_text())["reads"]
    lim, area = R.geometry(ROOT / y["data"])
    U = R.units(lim)
    d = d.copy()
    d["mw_sigma"] = d.sigma.fillna(0.2)
    d["cl"] = np.arange(len(d))
    seg = np.zeros(len(d), int)
    k = w > 0
    seg[k] = R.segment(d.lon.to_numpy()[k], d.lat.to_numpy()[k], lim, area)
    d["W_interface"] = w * (seg > 0)
    d = d.sort_values("t", kind="stable").reset_index(drop=True)
    f = R.fit(d, "interface", U["interface"], te, T, "taper", done={}, nboot=0)
    return dict(b=f["b"], **{f"N{q:g}": float(G.n_ge(f, q)) for q in (5, 6, 7, 8, 8.5)})


ou = K.catalogues(K.slab())["ours"]
cs = pd.read_csv(CP.ST / "completeness_steps.csv")
T = {k: [(float(a), int(b)) for a, b in zip(g.mw_from, g.complete_since)] for k, g in cs.groupby("series", sort=False)}
te = float(ou.t.max()) + 1 / 366
rows = [dict(catalogue="ours (cat-23)", subset="-", matched=0, **fit(ou, ou.ours.to_numpy(float), te, T))]
for name in (CAB, CAN, CSN):
    d = cats[name]
    th = pd.DataFrame(dict(t=R.decyear(d.time.astype(str).str.slice(0, 19).to_numpy()), lon=d.lon.to_numpy(float), lat=d.lat.to_numpy(float),
                           mw=d.mw.astype(float).round(1).to_numpy()))
    th = th[th.mw.notna() & (th.mw >= 4.0)].reset_index(drop=True)
    j = K.match(th, ou)
    for sub, s in (("all matched", np.ones(len(th), bool)), ("Mw < 6", th.mw.to_numpy() < 5.95), ("Mw >= 6", th.mw.to_numpy() >= 5.95)):
        k = (j >= 0) & s
        mm = np.full(len(ou), np.nan)
        mm[j[k]] = th.mw.to_numpy()[k]
        om = ou.assign(mw=np.where(np.isfinite(mm), mm, ou.mw))
        rows.append(dict(catalogue=name, subset=sub, matched=int(k.sum()), **fit(om, om.ours.to_numpy(float), te, T)))
        print(rows[-1], flush=True)
E = pd.DataFrame(rows)
for q in ("N5", "N7", "N8", "N8.5"):
    E[f"{q}_ratio"] = E[q] / E[q].iloc[0]
E.to_csv(H / "effect.csv", index=False, float_format="%.5g")
print(E.round(4).to_string(index=False))
