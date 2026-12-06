"""The corner solution of the LOFS inversion branch (trial, not used): the bin totals of two runs against the fit (the
Mw 6.0 bin before and after min_subs 1), how many ruptures of each bin carry rate, and the split inside one bin.

python trials/u3_toy/jagged.py runs/crustal/cr-16 runs/crustal/cr-19
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import SERIES, CLASS_COLOR, apply, darkgrid
from psha9.crustal import common as C, faults as F, join as J, multifault as MF, rupset as RS, u3 as U, build as B

OUT = Path(__file__).parent
RF, MFC = C.MODEL["reference"], C.CFG["multifault"]
psi, scl, z, jump = RF["psi"], RF["scaling"], MFC["thickness"][0], MFC["jump"]
pos = lambda v: np.where(v > 0, v, np.nan)


def main(a, b):
    apply(size=10)
    S_ = {k: MF.system(k) for k in MF.SY}
    sA, _ = F.load("A", pad=RF["fault_pad"])
    xi = np.flatnonzero(B.mf_other(S_, sA) & J.unit_masks(sA)["lofs"])
    s, extra = S_["lofs"], sA.iloc[xi]
    n, nx = len(s), len(extra)
    fit = J.fits()[("lofs", "taper")]
    name = f"U3_z{z:g}_psi{psi:g}_{scl}_rules_j{jump:g}c_x{nx}"
    m = C.FC
    tg, nm = U.target(fit, None)
    ok = nm > 0

    # bin totals of both runs from the saved tables
    tot = {}
    for run in (a, b):
        zz = np.load(run / "tables/mf_rates.npz", allow_pickle=True)
        v = zz[name].sum(axis=0) + zz[f"{name}_x"].sum(axis=0)
        tot[run.name] = v

    # per-rupture rates of run b
    x = np.load(b / "u3" / f"{name}.npz")["x"]
    sub, pth = U.rule_paths(s, jump, True)
    s2, _ = MF.members(s, extra, psi)
    s2["cls"] = s.cls[0]
    sub = pd.concat([sub, RS.subsections(s2.iloc[n:])[["fault", "k", "L"]]], ignore_index=True)
    cap = min(float(C.FC[ok].max()), MFC["u3"]["mtop"])
    src, A = U.sources(s2, sub, pth, z, scl, cap=cap)
    assert len(src) == len(x)
    mw = np.array([q["mw"] for q in src])
    kind = np.array(["off-system" if q["faults"][0] >= n else ("linked" if len(q["faults"]) > 1 else ("whole trace" if q.get("whole") else "floating run")) for q in src])
    kb = np.rint((mw - F.MMIN) / F.DM).astype(int)
    cols = {"whole trace": SERIES[1], "floating run": SERIES[3], "linked": SERIES[0], "off-system": SERIES[2]}
    fa = sub.fault.to_numpy()
    bud = MF.members(s, extra, psi)[1][fa]
    S = U.slipmat(src, len(sub))
    _, _, xmin, _ = U.system(src, S, A, bud, tg, np.ones(len(src), bool), norm=nm)
    atf = x <= xmin * (1 + 1e-6)
    cnt = np.bincount(kb, minlength=F.NB)
    cfl = np.bincount(kb[atf], minlength=F.NB)
    bt, bf = np.bincount(kb, x, minlength=F.NB), np.bincount(kb, xmin, minlength=F.NB)
    print(f"{len(x)} ruptures, {atf.sum()} at the floor ({atf.mean():.1%}), {(~atf).sum()} above it; the floor holds {bf.sum() / bt.sum():.1%} of N(>= 6)")
    print("per bin: at floor / all, floor share: " + ", ".join(f"{mm:.1f} {c}/{t} {f / b:.0%}" for mm, c, t, f, b in zip(m[cnt > 0], cfl[cnt > 0], cnt[cnt > 0], bf[cnt > 0], bt[cnt > 0])))
    for k in cols:
        kk = kind == k
        print(f"  {k}: {kk.sum()} ruptures, {(kk & ~atf).sum()} above the floor, N(>= 6) {x[kk].sum():.4f} of which floor {xmin[kk].sum():.4f}")
    big = np.argsort(-x)[:20]
    print("the 20 largest rates: " + ", ".join(f"{x[i]:.4f} Mw {mw[i]:.1f} {kind[i]}" for i in big))

    fig, axs = plt.subplots(1, 3, figsize=(16, 5.2), layout="constrained")
    ax = axs[0]
    ax.plot(m, pos(nm), "--", color=CLASS_COLOR["arc"], lw=2, label="Fit")
    for (k, v), c, mk in zip(tot.items(), (SERIES[3], SERIES[1]), ("s", "o")):
        ax.plot(m, pos(v), mk, color=c, ms=6, mfc="none", mew=1.4, label=f"Inversion, {k}")
    ax.set_yscale("log")
    ax.set_ylim(1e-5, 1e-1)
    ax.set_xlim(5.9, 8.1)
    ax.set_xlabel("Mw")
    ax.set_ylabel("Events per year, 0.1 bin")
    ax.legend(frameon=False, fontsize=8)
    darkgrid(ax)

    ax = axs[1]
    ax.bar(m[cnt > 0], cnt[cnt > 0], width=0.08, color="0.8", label="Ruptures in the bin")
    ax.bar(m[cnt > 0], cnt[cnt > 0] - cfl[cnt > 0], width=0.08, color=SERIES[1], label="Ruptures above the floor")
    ax.set_yscale("log")
    ax.set_xlim(5.9, 8.1)
    ax.set_xlabel("Mw")
    ax.set_ylabel("Number of ruptures")
    ax.legend(frameon=False, fontsize=8)
    darkgrid(ax)

    ax = axs[2]
    rng = np.random.default_rng(0)
    jit = rng.uniform(-0.03, 0.03, len(x))
    ax.plot(mw[atf] + jit[atf], x[atf], ".", color="0.75", ms=2, alpha=0.5, label="At the floor")
    for k, c in cols.items():
        kk = (kind == k) & ~atf
        ax.plot(mw[kk] + jit[kk], x[kk], ".", color=c, ms=3, alpha=0.7, label=k.capitalize())
    ax.plot(m, pos(nm), "--", color=CLASS_COLOR["arc"], lw=2, label="Fit (the bin total)")
    ax.set_yscale("log")
    ax.set_ylim(1e-8, 1e-1)
    ax.set_xlim(5.9, 8.1)
    ax.set_xlabel("Mw")
    ax.set_ylabel("Events per year, one rupture")
    ax.legend(frameon=False, fontsize=8, loc="lower left", markerscale=3)
    darkgrid(ax)
    fig.savefig(OUT / f"{b.name}_jagged.png", dpi=150)


if __name__ == "__main__":
    main(C.ROOT / sys.argv[1], C.ROOT / sys.argv[2])
