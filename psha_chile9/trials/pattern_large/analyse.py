"""Trial, not used (brief IS_05): scores of the in-slab candidates on the large targets.

For each design (prospective pooled over T, each T alone, leave one out), learning threshold, target set (shallow,
intermediate, the two together as the sources add them, the nest, and Part C: one pooled pattern of the shallow and
intermediate events, scored against the present two together) and target magnitude (6.0 reference, 6.5, 7.0):
the log-likelihood per target (weighted by in-slab weight) of every candidate (n, floor), the probability gain per
target over a uniform pattern, G = exp((LL - LL_unif) / N) (Werner et al. 2011, eq. 9; N the summed target weight),
and the gain against the present pattern (n 3, floor 5 km) with a 95 % interval from resampling target events (an
event and all its T rows together). Also the four declustering patterns at the present kernel.

Writes scores.csv, decl.csv. Usage: python trials/pattern_large/analyse.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C  # noqa: E402

MMIN = [6.0, 6.5, 7.0]
NB = 1000
R = C.runs()
N = {c: C.fit(R, c)["rate"] for c in ("intraslab_shallow", "intraslab_intermediate")}
SH, IM, NE = "intraslab_shallow", "intraslab_intermediate", "jujuy_nest"


def wide(fs):
    s = pd.concat([pd.read_csv(f, low_memory=False) for f in fs], ignore_index=True)
    s["T"] = s["T"].fillna(0)
    key = ["design", "T", "event_id", "mw", "pattern", "n", "floor"]
    p = s.pivot_table(index=key, columns="cls", values="p", aggfunc="first")
    w = s.pivot_table(index=key, columns="cls", values="w", aggfunc="first").add_prefix("w_")
    u = s.pivot_table(index=key, columns="cls", values="u", aggfunc="first").add_prefix("u_")
    return pd.concat([p, w, u], axis=1).reset_index()


def groups(x):
    out = {}
    if SH in x:
        out["shallow"] = (x[SH], x[f"u_{SH}"], x[f"w_{SH}"].fillna(0))
        out["intermediate"] = (x[IM], x[f"u_{IM}"], x[f"w_{IM}"].fillna(0))
        out["together"] = ((N[SH] * x[SH] + N[IM] * x[IM]) / (N[SH] + N[IM]), x[f"u_{SH}"],
                           x[f"w_{SH}"].fillna(0) + x[f"w_{IM}"].fillna(0))
    if "slab" in x:
        out["pooled"] = (x["slab"], x["u_slab"], x["w_slab"].fillna(0))
    if NE in x:
        out["nest"] = (x[NE], x[f"u_{NE}"], x[f"w_{NE}"].fillna(0))
    return out


def boot(ev, w, z, rng):
    e, inv = np.unique(ev, return_inverse=True)
    c = rng.multinomial(len(e), np.full(len(e), 1 / len(e)), NB)[:, inv]
    m = (c * w * z).sum(1) / (c * w).sum(1)
    return float((w * z).sum() / w.sum()), float(np.nanpercentile(m, 2.5)), float(np.nanpercentile(m, 97.5))


rows, dec = [], []
rng = np.random.default_rng(1)
for mlow in ("4.5", "5", "5.5"):
    for design in ("prospective", "loo"):
        f = H / f"scores_{design}_{mlow}.csv.gz"
        if not f.exists():
            continue
        fp = H / f"scores_{design}_{mlow}_pooled.csv.gz"
        x = wide([f, fp] if fp.exists() else [f])
        nn = x[x.pattern == "nn"]
        sets = [("pooled", nn)] + ([(f"T{int(t)}", nn[nn["T"] == t]) for t in sorted(nn["T"].unique())] if design == "prospective" else [])
        for win, xx in sets:
            ref = xx[(xx.n == 3) & (xx.floor == 5.0)].set_index(["T", "event_id"])
            for mm in MMIN:
                g0 = groups(ref[ref.mw >= mm - 0.05])
                for gname, (p0, u0, w0) in g0.items():
                    if gname == "pooled":
                        p0 = g0["together"][0]
                    k = (w0 > 0) & p0.notna() & (p0 > 0)
                    if not k.any():
                        continue
                    ll0, lu = np.log(p0[k]), np.log(u0[k])
                    ev = np.array([i[1] for i in p0[k].index])
                    W = w0[k].to_numpy()
                    for (n, fl), q in xx[xx.mw >= mm - 0.05].groupby(["n", "floor"]):
                        q = q.set_index(["T", "event_id"]).loc[p0[k].index]
                        p, u, w = groups(q)[gname]
                        ll = np.log(p)
                        g, lo, hi = boot(ev, W, (ll - ll0).to_numpy(), rng) if win == "pooled" else (float((W * (ll - ll0)).sum() / W.sum()), np.nan, np.nan)
                        rows.append(dict(mlow=float(mlow), design=design, window=win, group=gname, mmin=mm, n=n, floor=fl,
                                         targets=int(k.sum()), events=len(np.unique(ev)), weight=float(W.sum()),
                                         ll_total=float((W * ll).sum()), ll=float((W * ll).sum() / W.sum()),
                                         G_uniform=float(np.exp((W * (ll - lu)).sum() / W.sum())), gain=g, lo=lo, hi=hi))
                    if win != "pooled" or gname == "pooled":
                        continue
                    for pat in ("gk", "gk_gruenthal", "gk_uhrhammer"):
                        q = x[(x.pattern == pat)].set_index(["T", "event_id"])
                        q = q[q.index.isin(p0[k].index)]
                        if not len(q):
                            continue
                        q = q.reindex(p0[k].index)
                        p, u, w = groups(q)[gname]
                        z = (np.log(p) - ll0).to_numpy()
                        ok = np.isfinite(z)
                        g, lo, hi = boot(ev[ok], W[ok], z[ok], rng)
                        dec.append(dict(mlow=float(mlow), design=design, group=gname, mmin=mm, pattern=pat, targets=int(ok.sum()),
                                        gain=g, lo=lo, hi=hi, G_uniform=float(np.exp((W[ok] * (np.log(p) - lu).to_numpy()[ok]).sum() / W[ok].sum()))))
        print(mlow, design, flush=True)
S = pd.DataFrame(rows)
S.to_csv(H / "scores.csv", index=False, float_format="%.5g")
pd.DataFrame(dec).to_csv(H / "decl.csv", index=False, float_format="%.5g")
pd.set_option("display.width", 220)
P = S[S.window == "pooled"]
for (mlow, design, grp, mm), q in P.groupby(["mlow", "design", "group", "mmin"]):
    b = q.loc[q.ll.idxmax()]
    r = q[(q.n == 3) & (q.floor == 5)].iloc[0]
    near = q[q.ll_total >= b.ll_total - 2]
    print(f"{mlow} {design:11s} {grp:12s} M{mm}: N {int(b.targets)} ({b.weight:.0f}) | present G {r.G_uniform:.2f} | best n {b.n:g} floor {b.floor:g} "
          f"G {b.G_uniform:.2f}, gain {b.gain:+.3f} [{b.lo:+.3f},{b.hi:+.3f}] | within 2 LL units: n {near.n.min():g}-{near.n.max():g}, floor {near.floor.min():g}-{near.floor.max():g}")
