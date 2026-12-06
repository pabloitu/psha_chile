"""Trial, not used (CAT check of 3 Dec): which of the CSN magnitudes move our interface fit. Our margin fit (tapered,
own b, the stats-11 completeness tables held, as trials/interface_bridge/catalogue.py `fixed`) on cat-23 with the
CSN's MWconv put on a subset of the matched events only.

Usage: python trials/csn_magnitudes/effect.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
import yaml

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[0] / "interface_bridge"))
import catalogue as K  # noqa: E402
import complete as CP  # noqa: E402
from psha9.stats import gr as G  # noqa: E402
from psha9.stats import run as R  # noqa: E402

GREAT = {"1513": (1513, None), "1575": (1575, None), "1751": (1751, None), "1877": (1877, None), "1960 foreshock": (1960, "1960-05-22T18:5")}


def fit(c, w, te, T):
    y = yaml.safe_load((CP.ST / "run.yaml").read_text())["reads"]
    lim, area = R.geometry(K.ROOT / y["data"])
    U = R.units(lim)
    d = c.copy()
    d["mw_sigma"] = d.sigma.fillna(0.2)
    d["cl"] = np.arange(len(d))
    seg = np.zeros(len(d), int)
    k = w > 0
    seg[k] = R.segment(d.lon.to_numpy()[k], d.lat.to_numpy()[k], lim, area)
    d["W_interface"] = w * (seg > 0)
    d = d.sort_values("t", kind="stable").reset_index(drop=True)
    f = R.fit(d, "interface", U["interface"], te, T, "taper", done={}, nboot=0)
    return dict(b=f["b"], **{f"N{m:g}": float(G.n_ge(f, m)) for m in (5, 6, 7, 8, 8.5, 9)})


zs = K.slab()
cats = K.catalogues(zs)
th, ou = cats["theirs"], cats["ours"]
j = K.match(th, ou)
cs = pd.read_csv(CP.ST / "completeness_steps.csv")
T = {k: [(float(a), int(b)) for a, b in zip(g.mw_from, g.complete_since)] for k, g in cs.groupby("series", sort=False)}
te = float(ou.t.max()) + 1 / 366
yr = th.time.str[:4].astype(int).to_numpy()
big = th.mw.to_numpy() >= 5.95
great = np.zeros(len(th), bool)
for n, (y, t) in GREAT.items():
    great |= (yr == y) & big & (th.time.str.startswith(t).to_numpy() if t else True)
sets = {"none (cat-23)": np.zeros(len(th), bool), "all matched (HAZ)": np.ones(len(th), bool),
        "Mw < 6 only": ~big, "Mw >= 6 only": big, "Mw >= 6 without the five": big & ~great, "the five only": great}
for n, (y, t) in GREAT.items():
    sets[f"only {n}"] = (yr == y) & big & (th.time.str.startswith(t).to_numpy() if t else True)
rows = []
for name, s in sets.items():
    om = ou.copy()
    mm = np.full(len(ou), np.nan)
    k = (j >= 0) & s
    mm[j[k]] = th.mw.to_numpy()[k]
    om["mw"] = np.where(np.isfinite(mm), mm, ou.mw)
    rows.append(dict(swap=name, events=int(k.sum()), **fit(om, om["ours"].to_numpy(float), te, T)))
    print(rows[-1], flush=True)
x = pd.DataFrame(rows)
for m in ("N6", "N7", "N8", "N8.5", "N9"):
    x[f"{m}_ratio"] = x[m] / x[m].iloc[0]
x.to_csv(H / "effect.csv", index=False, float_format="%.5g")
print(x.round(4).to_string(index=False))
