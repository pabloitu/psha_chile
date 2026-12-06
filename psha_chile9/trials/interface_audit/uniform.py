"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). Is the rate of large interface events per unit fault
area the same along the margin? Observed counts per segment at and above Mw 7.0, 7.5, 8.0 and 8.5 inside the completeness
windows (events with their class weights, and whole nearest-neighbour sequences: one count per cluster whose largest
event reaches the threshold), against the full margin's fit spread by fault area (no parameter fitted to the segments).
Pearson chi-square over the seven segments (7 d.o.f. against the model's level; 6 d.o.f. on the shares alone).

Writes trials/interface_audit/uniform.csv. Usage: python trials/interface_audit/uniform.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parent / "interface_bridge"))
import complete as CP

from psha9.stats import gr as G
from psha9.stats import run as R

SEGS = [f"seg{i}" for i in range(1, 8)]
d, U, T, te = CP.setup()
nn = pd.read_csv(CP.ST / "declustered_nn.csv")
d["cl"] = pd.factorize(d.event_id.map(dict(zip(nn.event_id, nn.cluster))).fillna(d.event_id))[0]
A = pd.read_csv(CP.ST / "moment_rates.csv").drop_duplicates("unit").set_index("unit").area_km2
fm = R.fit(d, "interface", dict(U["interface"]), te, T, "taper", done={}, nboot=0)
C = np.round(G.centres(), 2)
rows = []
for M in (7.0, 7.5, 8.0, 8.5):
    s = C >= M - 1e-6
    for u in SEGS:
        tb = R.table_of(U[u], T)
        yr, Tw = G.table_years(tb, te, R.F["floor"])
        w, m, t = d["W_" + u].to_numpy(), d.mw.to_numpy(), d.t.to_numpy()
        k = G.kbin(m)
        inside = (w > 0) & (m >= M - 1e-6) & (t >= yr[np.clip(k, 0, len(yr) - 1)])
        obs = w[inside].sum()
        e = d[inside].assign(w=w[inside])
        seqs = e.groupby("cl").w.max().sum()
        rows.append(dict(M=M, unit=u, area_share=A[u] / A["interface"], obs=obs, sequences=seqs,
                         exp=float((G.rates(fm) * Tw)[s].sum() * A[u] / A["interface"])))
x = pd.DataFrame(rows)
out = []
for M, g in x.groupby("M"):
    for col in ("obs", "sequences"):
        e = g.exp if col == "obs" else g.exp * g.sequences.sum() / g.exp.sum()
        c7 = float(((g[col] - g.exp) ** 2 / g.exp).sum())
        es = g.area_share * g[col].sum() if M < 8 else g.exp * g[col].sum() / g.exp.sum()
        c6 = float(((g[col] - es) ** 2 / es).sum())
        out.append(dict(M=M, counted=col, total=g[col].sum(), expected=g.exp.sum(), chi2_level=c7, p_level=chi2.sf(c7, 7), chi2_share=c6,
                        p_share=chi2.sf(c6, 6), r_area=np.corrcoef(g.area_share, g[col])[0, 1]))
x.to_csv(TD / "uniform.csv", index=False, float_format="%.4g")
pd.set_option("display.width", 220)
print(x.pivot(index="unit", columns="M", values=["obs", "sequences", "exp"]).round(1).to_string())
print(pd.DataFrame(out).round(3).to_string(index=False))
