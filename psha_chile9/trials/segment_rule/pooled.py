"""Trial, not used by the pipeline (Brief IF_05; Pablo, 5 Dec: "una regla general, simple, que aplique a todos los
segmentos"). Partial pooling of the segment rates, a first estimate: each segment's log rate density of Mw 5.0-6.9 (own
fit / fault area) is pulled toward the mean of the seven by its own precision, the variance of a count with the cluster
dispersion of stats (D-STA-08: var / mean = phi, so var(ln n) = phi / n), and the between-segment variance from the
seven themselves (DerSimonian-Laird random effects, as D-IF-09 pools b). The whole own MFD is scaled by the pooled
factor (own b kept); the record check at Mw >= 7 is then exp * factor against obs.

Reads rules.csv, moderate.csv, record.csv. Writes trials/segment_rule/pooled.csv.
Usage: python trials/segment_rule/pooled.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
r = pd.read_csv(TD / "rules.csv").query("rule == 'own'").set_index("unit")
m = pd.read_csv(TD / "moderate.csv").query("rule == 'own'").set_index("unit")
c = pd.read_csv(TD / "record.csv").query("rule == 'own'")
x = pd.DataFrame(dict(area_share=r.area_share, n=m.obs, phi=m.phi))
x["y"] = np.log(r.N5 / r.area_share)
x["v"] = x.phi / x.n
w = 1 / x.v
mu0 = (w * x.y).sum() / w.sum()
q = (w * (x.y - mu0) ** 2).sum()
tau2 = max(0.0, (q - (len(x) - 1)) / (w.sum() - (w ** 2).sum() / w.sum()))
ws = 1 / (x.v + tau2)
mu = (ws * x.y).sum() / ws.sum()
x["y_pooled"] = (x.y / x.v + mu / tau2) / (1 / x.v + 1 / tau2) if tau2 > 0 else mu
x["factor"] = np.exp(x.y_pooled - x.y)
x["weight_own"] = (1 / x.v) / (1 / x.v + 1 / tau2) if tau2 > 0 else 0.0
for M in (7.0, 8.0):
    v = c[c.M == M].set_index("unit")
    x[f"eo{M:g}_own"] = v.exp / v.obs
    x[f"eo{M:g}_pooled"] = v.exp * x.factor / v.obs
x["mod_eo_pooled"] = x.factor * m.exp / m.obs
x.to_csv(TD / "pooled.csv", float_format="%.4g")
pd.set_option("display.width", 200)
print(f"tau {np.sqrt(tau2):.3f}, pooled mean density x {np.exp(mu - mu0):.3f} of the fixed-effect mean")
print(x.round(3).to_string())
