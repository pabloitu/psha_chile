"""Trial, not used: every crustal class with the step 7.5 from 1905 added to its table, b by the ESHM20 rule
(danciu_2021 p. 46-47: own b with at least 30 complete events, else the b of the family), against the tables from
1976 (family b now, and the ESHM20 rule)."""
import numpy as np
import pandas as pd

import crustal_b as C
from psha9.stats import extend as E
from psha9.stats import gr as G
from psha9.stats import run as R

base = E.ROOT / "runs" / "stats" / "stats-03"
info, cat, dat, U, d, te, T, dec = E.setup(base)
STEP = (7.5, 1905)
rows = []
for step in (False, True):
    tb = {u: R.table_of(U[u], T) + ([STEP] if step else []) for u in ["crustal"] + C.CR}
    m, t = d.mw.to_numpy(), d.t.to_numpy()
    fam = G.fit(m, t, d.W_crustal.to_numpy(), tb["crustal"], te, sig=d.mw_sigma.to_numpy(), shape="trunc", top=R.top(d, "crustal"))
    bf = fam["b"]
    for u in C.CR:
        own = G.fit(m, t, d["W_" + u].to_numpy(), tb[u], te, sig=d.mw_sigma.to_numpy(), shape="trunc", top=R.top(d, u))
        nc = int(own["nev"])
        rule = {"family": bf, "eshm20": own["b"] if nc >= 30 else bf}
        for k, b in rule.items():
            if not step and k == "family":
                pass
            f = C.refit(d, u, U[u], te, T, b, tb[u] if step else None)
            e7, o7, ok7 = G.check(f, 7.0)
            e75, o75, ok75 = G.check(f, 7.5)
            rows.append(dict(table="+7.5 from 1905" if step else "1976", option=k, unit=u, complete=nc, b_family=bf, b=b,
                             N5=f["rate"], N6=float(G.n_ge(f, 6.0)), N7=float(G.n_ge(f, 7.0)), exp7=e7, obs7=o7, ok7=ok7,
                             exp75=e75, obs75=o75, ok75=ok75, **C.old(d, u, f, b)))
r = pd.DataFrame(rows)
r.round(4).to_csv(C.HERE / "all_classes.csv", index=False)
pd.set_option("display.width", 250, "display.max_columns", 30)
print(r.round(3).to_string(index=False))
