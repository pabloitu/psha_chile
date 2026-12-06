"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). Is the fit from Mw 5.0 stable in the units of the
two-unit interface? b, its standard error (Poisson, from the number of events) and N(>= 7) of the margin, the
north-central unit and Valdivia against the fit floor, as stats-11 fits_floor.csv does for its units.

Writes trials/interface_audit/floors.csv. Usage: python trials/interface_audit/floors.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD)); sys.path.insert(0, str(TD.parent / "interface_bridge"))
import audit as AU
import complete as CP

from psha9.stats import gr as G
from psha9.stats import run as R

d, U, T, te = CP.setup()
k = AU.pooled(d, U, T, [2, 3, 4, 5, 6, 7])
rows = []
for u in ("interface", k, "seg1"):
    for fl in (5.0, 5.2, 5.4, 5.6, 5.8, 6.0, 6.5):
        f = R.fit(d, u, dict(U[u]), te, T, "taper", done={}, nboot=0, floor=fl)
        e, o, ok = G.check(f, 7.0)
        rows.append(dict(unit=u, floor=fl, events=f["nev"], b=f["b"], b_se=f["b"] / np.sqrt(f["n"]), N7=float(G.n_ge(f, 7.0)), N8=float(G.n_ge(f, 8.0)),
                         exp7=e, obs7=o))
x = pd.DataFrame(rows)
x.to_csv(TD / "floors.csv", index=False, float_format="%.4g")
pd.set_option("display.width", 200)
print(x.round(3).to_string(index=False))
