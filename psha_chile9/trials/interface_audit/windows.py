"""Trial, not used by the pipeline (interface audit; Pablo, 5 Dec: "Are we not going back to 1500-1600 for big
earthquakes? that is not 62 years"). The windows a unit's fit reads and what each contributes: the fitted events of
Mw 5.0-6.9 (the measured steps, 1964 on) and of Mw >= 7 (the historical steps of D-STA-03: 7.0 from 1905, 7.5 from 1830,
8.5 from 1550); the expected Mw >= 7 inside those windows under the fit on all bins and under the fit on the bins
5.0-6.9 alone (as trials/segment_rule/weight.py), against the observed.

Writes trials/interface_audit/windows.csv. Usage: python trials/interface_audit/windows.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parent / "interface_bridge"))
import complete as CP

from psha9.stats import gr as G
from psha9.stats import run as R

d, U, T, te = CP.setup()
c = np.round(G.centres(), 2)
k7 = c >= 7.0 - 1e-6
at = lambda x, m: float(x[np.argmin(np.abs(c - m))])
rows = []
for u in CP.UNITS:
    s = dict(U[u])
    tb = R.table_of(s, T)
    f = R.fit(d, u, s, te, T, "taper", done={}, nboot=0)
    g = G.fit(d.mw.to_numpy(), d.t.to_numpy(), d["W_" + u].to_numpy(), tb, te, sig=d.mw_sigma.to_numpy(), shape="taper", top=7.0,
              corner=f["corner"], floor=5.0)
    h = dict(f, b=g["b"], rate=g["rate"])
    assert abs(G.n_ge(h, 7.0) / G.n_ge(g, 7.0) - 1) < 1e-6, (u, G.n_ge(h, 7.0), G.n_ge(g, 7.0))
    n, Tw = f["cnt"], G.table_years(tb, te, R.F["floor"])[1]
    ea, es, o = float((G.rates(f) * Tw)[k7].sum()), float((G.rates(h) * Tw)[k7].sum()), float(n[k7].sum())
    rows.append(dict(unit=u, table=", ".join(f"{m:g} from {y:g}" for m, y in tb), yr_5=at(Tw, 5.0), yr_51=at(Tw, 5.1), yr_7=at(Tw, 7.0),
                     yr_75=at(Tw, 7.5), yr_85=at(Tw, 8.5), n_lt7=float(n[~k7].sum()), n_ge7=o, share_ge7=o / float(n.sum()),
                     b_all=f["b"], b_lt7=g["b"], exp7_all=ea, exp7_lt7=es, obs7=o, all_over_obs=ea / o, lt7_over_obs=es / o))
x = pd.DataFrame(rows)
x.to_csv(TD / "windows.csv", index=False, float_format="%.4g")
pd.set_option("display.width", 250, "display.max_colwidth", 80)
print(x.drop(columns="table").round(3).to_string(index=False))
print(x[["unit", "table"]].to_string(index=False))
