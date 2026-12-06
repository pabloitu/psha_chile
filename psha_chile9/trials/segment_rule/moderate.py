"""Trial, not used by the pipeline (Brief IF_05, Pablo's question of 4 Dec): expected against observed Mw 5.0-6.9 inside
each segment's table under each rule of rules.py, with stats' band (negative binomial with the variance of whole
clusters, D-STA-08) and the Poisson probability. The counts are the fit's: class and magnitude-error weights, only the
events inside the completeness table (Mc(t) steps).

Writes trials/segment_rule/moderate.csv. Usage: python trials/segment_rule/moderate.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import poisson

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD)); sys.path.insert(0, str(TD.parent / "interface_bridge"))
import rules as RU
import complete as CP

from psha9.stats import gr as G

d, U, T, te = CP.setup()
nn = pd.read_csv(CP.ST / "declustered_nn.csv")
mn = d.event_id.map(dict(zip(nn.event_id, nn.mainshock))).fillna(True).astype(bool)
d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
fm, fs = RU.build(d, U, T, te, mn)
s = (RU.C >= 5.0 - 1e-6) & (RU.C < 7.0 - 1e-6)
rows = []
for u in RU.SEGS:
    f = fs[u]["f"]
    o = float(f["cnt"][s].sum())
    q = (f["w"] > 0) & (f["k"] >= G.kbin(5.0)) & (f["k"] < G.kbin(7.0))
    c = np.bincount(np.unique(np.asarray(f["cl"])[q], return_inverse=True)[1], f["w"][q])
    ph = max(1.0, float((c ** 2).sum() / c.sum()))
    for r in RU.RULES:
        e = float((fs[u]["r"][r] * f["T"])[s].sum())
        lo, hi = G.band(e, ph)
        rows.append(dict(unit=u, rule=r, obs=o, exp=e, ratio=e / o, phi=ph, lo=lo, hi=hi, ok=bool(lo - 0.5 <= o <= hi + 0.5),
                         p_poisson=float(min(poisson.cdf(round(o), e), poisson.sf(round(o) - 1, e)))))
x = pd.DataFrame(rows)
x.to_csv(TD / "moderate.csv", index=False, float_format="%.4g")
pd.set_option("display.width", 200)
print(x[x.rule.isin(["own", "area"])].round(3).to_string(index=False))
