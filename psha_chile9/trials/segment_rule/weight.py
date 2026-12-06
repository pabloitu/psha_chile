"""Trial, not used by the pipeline (Pablo, 5 Dec: "si fiteo hasta magnitud 5, le estaré dando demasiado peso a
magnitudes pequeñas?"). How much the Mw >= 7 events weigh in the fits from Mw 5.0: every unit refitted on the bins
5.0-6.9 alone (the same table, weights, corner and Mmax; the bins from 7.0 out of the likelihood), against the fit on
all bins. Also each unit's share of fitted events at Mw >= 7 and their share of the summed magnitude excess over m_lo
(what sets b in the maximum likelihood of an exponential).

Writes trials/segment_rule/weight.csv. Usage: python trials/segment_rule/weight.py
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
rows = []
for u in CP.UNITS:
    s = dict(U[u])
    f = R.fit(d, u, s, te, T, "taper", done={}, nboot=0)
    w = d["W_" + u].to_numpy()
    g = G.fit(d.mw.to_numpy(), d.t.to_numpy(), w, R.table_of(s, T), te, sig=d.mw_sigma.to_numpy(), shape="taper",
              top=7.0, corner=f["corner"], floor=5.0)
    c = G.centres()
    k7 = c >= 7.0 - 1e-6
    n = f["cnt"]
    rows.append(dict(unit=u, events=float(n.sum()), events_ge7=float(n[k7].sum()), share_ge7=float(n[k7].sum() / n.sum()),
                     excess_share_ge7=float((n * (c - f["m_lo"]))[k7].sum() / (n * (c - f["m_lo"])).sum()),
                     b_all=f["b"], b_lt7=g["b"], N5_all=G.n_ge(f, 5.0), N5_lt7=G.n_ge(g, 5.0),
                     N7_all=G.n_ge(f, 7.0), N7_lt7=G.n_ge(g, 7.0), N8_all=G.n_ge(f, 8.0), N8_lt7=G.n_ge(g, 8.0)))
x = pd.DataFrame(rows)
x["N7_ratio"], x["N8_ratio"] = x.N7_all / x.N7_lt7, x.N8_all / x.N8_lt7
x.to_csv(TD / "weight.csv", index=False, float_format="%.4g")
pd.set_option("display.width", 220)
print(x.round(3).to_string(index=False))
