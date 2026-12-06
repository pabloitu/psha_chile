"""Trial, not used by the pipeline (Brief IF_11, Pablo 5 Dec: "Our only playable variable is the coupling"). The
coupling of the Antarctic interface plane that the catalogue supports: its list (if-06; D-IF-10, chi 0.5, rate linear in
chi) against the events of cat-23, for several magnitudes and first years, with the 95 % Poisson range of the count.
Three sets of events: the Antarctic interface class (D-CLS-07), every event south of 46.2 deg S in the box (an upper
bound: as if all were on the plane), and the whole box from 45.5 deg S (with the triple-junction and Chile Rise events).
Also the events of the class by period (number, smallest magnitude, sources).

Writes trials/interface_audit/antarctic_chi.csv and antarctic_periods.csv. Usage: python trials/interface_audit/antarctic_chi.py
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq
from scipy.stats import chi2, poisson

TD = Path(__file__).resolve().parent
ROOT = TD.parents[1]
TE = 2026.859
BOX = dict(lat=(-54.0, -45.5), lon=(-78.5, -72.0))
PERIODS = [(1900, 1950), (1950, 1964), (1964, 1973), (1973, 1980), (1980, 1990), (1990, 2000), (2000, 2010), (2010, 2020), (2020, 2027)]
CASES = ((5.0, 1964), (5.0, 1973), (5.0, 1990), (5.5, 1964), (5.5, 1976), (6.0, 1950), (6.0, 1960), (6.0, 1964), (6.0, 1976), (6.0, 1990), (6.0, 2000))

y = yaml.safe_load((ROOT / "runs/stats/stats-11/run.yaml").read_text())["reads"]
d = pd.read_csv(ROOT / y["catalog"] / "catalog.csv", low_memory=False)
t = pd.to_datetime(d.time, errors="coerce")
d = d.assign(year=t.dt.year + t.dt.day_of_year / 366, mw=d.mw.round(1))
an = d[(d.sub_interface == "antarctic_interface") & (d.w_interface > 0)]
box = d[d.lat.between(*BOX["lat"]) & d.lon.between(*BOX["lon"]) & (d.w_nonquake < 0.5)]
s = (ROOT / "runs/interface/if-06/nrml/if_margin_full_own_taper_ml_seis_strasser.xml").read_text()
a = s.index('id="antarctic_')
s = s[a:s.index("</complexFaultSource>", a)]
m0, r = float(re.search(r'minMag="([^"]+)"', s)[1]), np.array(re.search(r"<occurRates>([^<]*)</occurRates>", s)[1].split(), float)
c = np.round(m0 + 0.1 * np.arange(len(r)), 2)
N = lambda M: float(r[c > M - 0.051].sum())
ci = lambda n: (chi2.ppf(0.025, 2 * n) / 2 if n else 0.0, chi2.ppf(0.975, 2 * n + 2) / 2)
rows = []
for name, e in (("Antarctic interface class", an), ("all classes south of 46.2 S", box[box.lat < -46.2]), ("all classes, box from 45.5 S", box)):
    for M, y0 in CASES:
        n = int(((e.mw >= M - 1e-6) & (e.year >= y0)).sum())
        ex = N(M) * (TE - y0)
        lo, hi = ci(n)
        rows.append(dict(events=name, M=M, since=y0, observed=n, expected_chi05=ex, chi=0.5 * n / ex, chi_lo=0.5 * lo / ex, chi_hi=0.5 * hi / ex,
                         p_fewer=poisson.cdf(n, ex)))
x = pd.DataFrame(rows)
x.to_csv(TD / "antarctic_chi.csv", index=False, float_format="%.4g")
per = []
for name, e in (("Antarctic interface class", an), ("all classes, box from 45.5 S", box)):
    for a, b in PERIODS:
        q = e[(e.year >= a) & (e.year < b)]
        per.append(dict(events=name, period=f"{a}-{b - 1}", n=len(q), min_mw=q.mw.min() if len(q) else np.nan,
                        **{f"ge{m:g}": int((q.mw >= m - 1e-6).sum()) for m in (4.5, 5.0, 5.5, 6.0)},
                        sources=" ".join(f"{k}:{v}" for k, v in q.mw_src.value_counts().head(4).items())))
pd.DataFrame(per).to_csv(TD / "antarctic_periods.csv", index=False)
T = brentq(lambda T: poisson.cdf(1, N(6.0) * T) - 0.05, 0.1, 200)
if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 40)
    print("list at chi 0.5: N5 %.3f, N5.5 %.3f, N6 %.4f, N7 %.4f, N8 %.5f per yr" % (N(5), N(5.5), N(6), N(7), N(8)))
    print(x.round(3).to_string(index=False))
    print(pd.DataFrame(per).to_string(index=False))
    print("chi 0.5 survives one event of Mw >= 6 at the 5 %% level only with a window under %.1f yr (from %.0f)" % (T, TE - T))
