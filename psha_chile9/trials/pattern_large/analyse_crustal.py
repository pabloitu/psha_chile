"""Trial, not used (brief IS_05, part B): scores of the crustal candidates on the large crustal targets, per class and
all classes together (the class patterns added with the full fits' rates, as the sources). Present: n 5, floor 5 km
(cr-20). Gain per target against the present and the probability gain over uniform (Werner et al. 2011, eq. 9).

Writes scores_crustal.csv. Usage: python trials/pattern_large/analyse_crustal.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
ROOT = H.parents[1]
CL = ["forearc", "arc", "backarc", "patagonia"]
F = pd.read_csv(ROOT / "runs/crustal/cr-20/tables/class_fits.csv").query("rates == 'full' and shape == 'taper'").set_index("unit").rate
NB = 1000
rng = np.random.default_rng(1)


def boot(ev, w, z):
    e, inv = np.unique(ev, return_inverse=True)
    c = rng.multinomial(len(e), np.full(len(e), 1 / len(e)), NB)[:, inv]
    m = (c * w * z).sum(1) / (c * w).sum(1)
    return float((w * z).sum() / w.sum()), float(np.nanpercentile(m, 2.5)), float(np.nanpercentile(m, 97.5))


rows = []
for design in ("prospective", "loo"):
    s = pd.read_csv(H / f"scores_crustal_{design}.csv.gz", low_memory=False)
    s["T"] = s["T"].fillna(0)
    key = ["T", "event_id", "mw", "n", "floor"]
    p = s.pivot_table(index=key, columns="cls", values="p", aggfunc="first")
    w = s.pivot_table(index=key, columns="cls", values="w", aggfunc="first").fillna(0)
    u = s.groupby(key).u.first()
    p["all"] = sum(F[c] * p[c] for c in CL) / F[CL].sum()
    w["all"] = w[CL].sum(axis=1)
    p, w = p.reset_index(), w.reset_index()
    for mm in (6.0, 6.5):
        for grp in CL + ["all"]:
            ref = (p.n == 5) & (p.floor == 5.0) & (p.mw >= mm - 0.05)
            k = ref & (w[grp] > 0) & (p[grp] > 0)
            idx = p.loc[k, ["T", "event_id"]]
            ll0 = np.log(p.loc[k, grp].to_numpy())
            W = w.loc[k, grp].to_numpy()
            lu = np.log(u.reset_index().loc[k, "u"].to_numpy())
            ev = idx.event_id.to_numpy()
            if W.sum() < 1e-9:
                continue
            for (n, fl), q in p[p.mw >= mm - 0.05].groupby(["n", "floor"]):
                q = q.set_index(["T", "event_id"]).loc[pd.MultiIndex.from_frame(idx)]
                ll = np.log(q[grp].to_numpy())
                g, lo, hi = boot(ev, W, ll - ll0)
                rows.append(dict(design=design, group=grp, mmin=mm, n=n, floor=fl, targets=int(k.sum()), events=len(np.unique(ev)),
                                 weight=float(W.sum()), ll=float((W * ll).sum() / W.sum()), ll_total=float((W * ll).sum()),
                                 G_uniform=float(np.exp((W * (ll - lu)).sum() / W.sum())), gain=g, lo=lo, hi=hi))
S = pd.DataFrame(rows)
S.to_csv(H / "scores_crustal.csv", index=False, float_format="%.5g")
for (design, grp, mm), q in S.groupby(["design", "group", "mmin"]):
    b = q.loc[q.ll.idxmax()]
    r = q[(q.n == 5) & (q.floor == 5)].iloc[0]
    near = q[q.ll_total >= b.ll_total - 2]
    print(f"{design:11s} {grp:9s} M{mm}: rows {int(b.targets)}, events {int(b.events)}, weight {b.weight:.1f} | present G {r.G_uniform:.2f} | best n {b.n:g} floor {b.floor:g} "
          f"G {b.G_uniform:.2f}, gain {b.gain:+.3f} [{b.lo:+.3f},{b.hi:+.3f}] | within 2: n {near.n.min():g}-{near.n.max():g}, floor {near.floor.min():g}-{near.floor.max():g}")
