"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). The Antarctic interface plane (D-IF-10: rates from a
moment budget alone, chi 0.5, 1.82 cm/yr, b of seg1, Mmax 8.5) against the catalogue: the events of cat-23 classified
as Antarctic interface (D-CLS-07) against the list of the if-06 source, in the windows of the other interface units
(Mw 5.0 from 1964, 7.0 from 1905, 7.5 from 1830).

Writes trials/interface_audit/antarctic.csv. Usage: python trials/interface_audit/antarctic.py
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.stats import poisson

TD = Path(__file__).resolve().parent
ROOT = TD.parents[1]
y = yaml.safe_load((ROOT / "runs/stats/stats-11/run.yaml").read_text())["reads"]
d = pd.read_csv(ROOT / y["catalog"] / "catalog.csv", low_memory=False)
d = d[(d.sub_interface == "antarctic_interface") & (d.w_interface > 0)]
d = d.assign(year=pd.to_datetime(d.time, errors="coerce").dt.year + pd.to_datetime(d.time, errors="coerce").dt.dayofyear / 366, mw=d.mw.round(1))
te = 2026.859
t = (ROOT / "runs/interface/if-06/nrml/if_margin_full_own_taper_ml_seis_strasser.xml").read_text()
a = t.index('id="antarctic_')
s = t[a:t.index("</complexFaultSource>", a)]
m0, r = float(re.search(r'minMag="([^"]+)"', s)[1]), np.array(re.search(r"<occurRates>([^<]*)</occurRates>", s)[1].split(), float)
c = np.round(m0 + 0.1 * np.arange(len(r)), 2)
rows = []
for M, y0 in ((5.0, 1964), (6.0, 1964), (7.0, 1905), (7.5, 1830)):
    n = float(r[c > M - 0.051].sum())
    o = float(d.w_interface[(d.mw >= M - 1e-6) & (d.year >= y0)].sum())
    e = n * (te - y0)
    rows.append(dict(M=M, since=y0, model_rate=n, expected=e, observed=o, ratio=e / o if o else np.inf, p_fewer=poisson.cdf(round(o), e)))
x = pd.DataFrame(rows)
x.to_csv(TD / "antarctic.csv", index=False, float_format="%.4g")
pd.set_option("display.width", 200)
print(x.round(4).to_string(index=False))
print("events in the class:", len(d), "largest:", d.nlargest(4, "mw")[["time", "mw", "lat"]].to_string(index=False))
print("observed rate of Mw >= 5 since 1964:", round(x.observed[0] / (te - 1964), 3), "per year; model", round(x.model_rate[0], 3))
