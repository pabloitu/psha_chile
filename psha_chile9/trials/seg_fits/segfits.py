"""Trial, not used by the pipeline. Why the seismic fits of seg3 and seg4 expect more large events than their record
(HAZ_02 Q10, Q-92.1; Pablo, 3 Dec: "Yes, seg3 trial"). Interface units of stats-11 (tapered ML, cat-23, the stats-11
completeness tables), with the large-event check of stats (expected and observed Mw >= 7 inside the table):
- own: the stats-11 fit (own b);
- shared: b of the margin, the rate refitted (D-IF-09's other branch);
- noseq: own b, without the events of the first year after each Mw >= 7.5 inside the unit (the mainshock kept); a
  sensitivity, not a rule;
- split: the margin's MFD shared out by the unit's share of the declustered (nearest-neighbour, the spatial-pattern
  declustering of D-LT-08) Mw >= 5.1 weight since 1964: the rule in-slab and crustal follow (D-STA-07: full catalogue
  for rates, declustering for the spatial pattern).

Writes trials/seg_fits/segfits.csv, shares.csv, years.csv.

Usage: python trials/seg_fits/segfits.py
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

SEGS = [f"seg{i}" for i in range(1, 8)]
NN = CP.ST / "declustered_nn.csv"


def seqmask(d, u, mmain=7.5, dt=1.0):
    """Events of the first year after each Mw >= mmain of unit u (the mainshock itself kept)."""
    w, m, t = d["W_" + u].to_numpy(), d.mw.to_numpy(), d.t.to_numpy()
    out = np.zeros(len(d), bool)
    for t0 in t[(w > 0) & (m >= mmain - 1e-6) & (t >= 1964)]:
        out |= (t > t0) & (t <= t0 + dt)
    return out


def row(u, tag, f):
    e, o, ok = G.check(f, 7.0)
    e8, o8, _ = G.check(f, 8.0)
    return dict(unit=u, fit=tag, b=f["b"], N5=float(G.n_ge(f, 5.0)), N7=float(G.n_ge(f, 7.0)), N8=float(G.n_ge(f, 8.0)),
                exp7=e, obs7=o, ok7=ok, exp8=e8, obs8=o8)


def main():
    d, U, T, te = CP.setup()
    nn = pd.read_csv(NN)
    d["main"] = d.event_id.map(dict(zip(nn.event_id, nn.mainshock))).fillna(True).astype(bool).to_numpy()
    m, t = d.mw.to_numpy(), d.t.to_numpy()
    k5 = (m >= 5.1 - 1e-6) & (t >= 1964)
    fm = R.fit(d, "interface", dict(U["interface"]), te, T, "taper", done={}, nboot=0)
    rows, sh, yr = [row("interface", "own", fm)], [], []
    W0 = {k: d["W_interface"].to_numpy()[k5 & q].sum() for k, q in (("full", True), ("nn", d.main.to_numpy()))}
    for u in SEGS:
        s = dict(U[u])
        w = d["W_" + u].to_numpy()
        f = R.fit(d, u, s, te, T, "taper", done={}, nboot=0)
        rows.append(row(u, "own", f))
        fs = R.fit(d, u, dict(s, b_from="interface"), te, T, "taper", done={"interface": fm}, nboot=0)
        rows.append(row(u, "shared", fs))
        q = seqmask(d, u)
        d2 = d.copy()
        d2.loc[q, "W_" + u] = 0.0
        rows.append(row(u, "noseq", R.fit(d2, u, s, te, T, "taper", done={}, nboot=0)))
        share = {k: w[k5 & qq].sum() / W0[k] for k, qq in (("full", True), ("nn", d.main.to_numpy()))}
        fsp = dict(fs, rate=fs["rate"] * share["nn"] * G.n_ge(fm, 5.0) / G.n_ge(fs, 5.0))
        rows.append(row(u, "split", fsp))
        big = d[(w > 0) & (m >= 7.0 - 1e-6) & (t >= 1905)]
        sh.append(dict(unit=u, share_full=share["full"], share_nn=share["nn"], seq_year=float(w[k5 & q].sum()),
                       mw5_weight=float(w[k5].sum()), seq_pct=100 * w[k5 & q].sum() / w[k5].sum(),
                       obs7_share=float((big["W_" + u]).sum()) / float(d.loc[(d.W_interface > 0) & (m >= 7.0 - 1e-6) & (t >= 1905), "W_interface"].sum())))
        for y in range(1964, int(te) + 1):
            yr.append(dict(unit=u, year=y, w5=float(w[k5 & (t >= y) & (t < y + 1)].sum()),
                           w5_nn=float(w[k5 & (t >= y) & (t < y + 1) & d.main.to_numpy()].sum())))
    x = pd.DataFrame(rows)
    x["exp/obs7"] = x.exp7 / x.obs7
    x.to_csv(TD / "segfits.csv", index=False, float_format="%.5g")
    pd.DataFrame(sh).to_csv(TD / "shares.csv", index=False, float_format="%.4g")
    pd.DataFrame(yr).to_csv(TD / "years.csv", index=False, float_format="%.4g")
    return x, pd.DataFrame(sh)


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    x, s = main()
    print(x.round(4).to_string(index=False))
    print(s.round(3).to_string(index=False))
