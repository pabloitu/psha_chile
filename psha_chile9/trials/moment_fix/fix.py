"""UCERF3's fault moment-rate fix on the LOFS inversion branch (trial, not used): the implied coupling c = moment of
the target rows over the moment of the budget (psi x slip rate), every fault's budget scaled by c, the same weights
(page_2014 Table 1) and solver; against cr-19 (do nothing). Figure: the bin totals, the slip released per fault
against its budget, and the release share by slip rate.

python trials/moment_fix/fix.py runs/crustal/cr-19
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


def setup():
    S_ = {k: MF.system(k) for k in MF.SY}
    sA, _ = F.load("A", pad=RF["fault_pad"])
    xi = np.flatnonzero(B.mf_other(S_, sA) & J.unit_masks(sA)["lofs"])
    s, extra = S_["lofs"], sA.iloc[xi]
    n = len(s)
    fit = J.fits()[("lofs", "taper")]
    sub, pth = U.rule_paths(s, jump, True)
    s2, bud2 = MF.members(s, extra, psi)
    s2["cls"] = s.cls[0]
    sub = pd.concat([sub, RS.subsections(s2.iloc[n:])[["fault", "k", "L"]]], ignore_index=True)
    tg, nm = U.target(fit, None)
    src, A = U.sources(s2, sub, pth, z, scl, cap=min(float(C.FC[nm > 0].max()), MFC["u3"]["mtop"]))
    fa = sub.fault.to_numpy()
    return s2, n, sub, src, A, fa, bud2, tg, nm


def moments(src, A, fa, bud, tg):
    mo_b = F.MU * (A * 1e6 * bud[fa] * 1e-3).sum()
    mo_t = (tg * F.m0(U.MB)).sum()
    return mo_t, mo_b


def main(run):
    s2, n, sub, src, A, fa, bud2, tg, nm = setup()
    mo_t, mo_b = moments(src, A, fa, bud2, tg)
    c = mo_t / mo_b
    print(f"target moment {mo_t:.3e}, budget moment {mo_b:.3e} N m/yr, implied coupling c {c:.3f}")
    S = U.slipmat(src, len(sub))
    f = OUT / f"{run.name}_x_fix.npz"
    if f.exists():
        x1 = np.load(f)["x"]
    else:
        G, d, xmin, kb = U.system(src, S, A, bud2[fa] * c, tg, np.ones(len(src), bool), norm=nm)
        rate, x1, st = U.solve(G, d, xmin, kb)
        np.savez_compressed(f, x=x1, c=c, **st)
        print("solved", st)
    name = f"U3_z{z:g}_psi{psi:g}_{scl}_rules_j{jump:g}c_x{n and len(s2) - n}"
    x0 = np.load(run / "u3" / f"{name}.npz")["x"]
    mw = np.array([q["mw"] for q in src])
    kb = np.rint((mw - F.MMIN) / F.DM).astype(int)
    kind = np.array(["off-system" if q["faults"][0] >= n else ("linked" if len(q["faults"]) > 1 else "own") for q in src])
    Aw = np.bincount(fa, A, minlength=len(s2))
    rows = []
    for lab, x, bud in (("cr-19, do nothing", x0, bud2), (f"moment fix, c {c:.2f}", x1, bud2 * c)):
        tot = np.bincount(kb, x, minlength=F.NB)
        rel = np.asarray(S @ x).ravel()
        per = np.array([np.average(rel[fa == i], weights=A[fa == i]) for i in range(len(s2))])
        mo = (x * F.m0(mw)).sum()
        rows.append(dict(model=lab, tot=tot, per=per, bud=bud, N6=x.sum(), N7=x[mw >= 6.95].sum(), ratio=(tot[nm > 0] / nm[nm > 0]),
                         moment=mo, mo_share=mo / mo_b, left_full=1 - (per @ Aw) / (bud2 @ Aw), left_bud=1 - (per @ Aw) / (bud @ Aw),
                         own=x[kind == "own"].sum(), linked=x[kind == "linked"].sum(), off=x[kind == "off-system"].sum(), above=(x > 1e-12).sum()))
    sr = bud2 / psi
    print(f"{'model':22s} N(>=6)  fit    N(>=7)   bins/fit        own    linked  off    moment/budget  slip left (of psi x sr)  slip left (of the row budget)")
    for r in rows:
        print(f"{r['model']:22s} {r['N6']:.4f} {nm.sum():.4f} {r['N7']:.5f} {r['ratio'].min():.2f}-{r['ratio'].max():.2f}  {r['own']:.4f} {r['linked']:.4f} {r['off']:.4f}  {r['mo_share']:.2f}  {r['left_full']:.2f}  {r['left_bud']:.2f}")
    for r in rows:
        q = r["per"] / sr
        fast, slow = sr >= 2, sr < 1
        print(f"{r['model']}: released / (psi x sr): fast traces (sr >= 2) {q[fast].min():.2f}-{q[fast].max():.2f} median {np.median(q[fast]):.2f}; slow (sr < 1) {q[slow].min():.2f}-{q[slow].max():.2f} median {np.median(q[slow]):.2f}; all {np.median(q):.2f}")

    apply(size=10)
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.2), layout="constrained")
    m = C.FC
    ax = axs[0]
    ax.plot(m, pos(nm), "--", color=CLASS_COLOR["arc"], lw=2, label="Fit")
    for r, col, mk in zip(rows, (SERIES[1], SERIES[3]), ("o", "s")):
        ax.plot(m, pos(r["tot"]), mk, color=col, ms=6, mfc="none", mew=1.4, label=r["model"])
    ax.set_yscale("log"); ax.set_ylim(1e-5, 1e-1); ax.set_xlim(5.9, 8.1)
    ax.set_xlabel("Mw"); ax.set_ylabel("Events per year, 0.1 bin")
    ax.legend(frameon=False, fontsize=8); darkgrid(ax)
    ax = axs[1]
    o = np.argsort(-sr)
    y = np.arange(len(o))
    for r, col, off in zip(rows, (SERIES[1], SERIES[3]), (-0.2, 0.2)):
        ax.barh(y + off, (r["per"] / sr)[o], height=0.4, color=col, label=r["model"])
    ax.axhline(n - 0.5, color="k", lw=0.8)
    ax.set_yticks(y); ax.set_yticklabels([f"{f} {v:g}" for f, v in zip(s2.fid.to_numpy()[o], sr[o])], fontsize=5)
    ax.invert_yaxis(); ax.set_xlim(0, 1)
    ax.set_xlabel("Slip released / (ψ × slip rate)"); ax.set_ylabel("Fault, slip rate mm/yr")
    ax.legend(frameon=False, fontsize=8, loc="lower right"); darkgrid(ax)
    ax = axs[2]
    for r, col, mk in zip(rows, (SERIES[1], SERIES[3]), ("o", "s")):
        ax.plot(sr + np.random.default_rng(0).uniform(-0.05, 0.05, len(sr)), r["per"], mk, color=col, ms=5, mfc="none", mew=1.2, label=r["model"])
    xx = np.linspace(0, 3.2, 10)
    ax.plot(xx, psi * xx, "--", color="0.4", lw=1, label="Budget, ψ × slip rate")
    ax.plot(xx, psi * c * xx, ":", color="0.4", lw=1, label=f"Budget × c, c {c:.2f}")
    ax.set_xlabel("Slip rate, mm/yr"); ax.set_ylabel("Slip released, mm/yr")
    ax.set_xlim(0, 3.3); ax.set_ylim(0, 2.6)
    ax.legend(frameon=False, fontsize=8, loc="upper left"); darkgrid(ax)
    fig.savefig(OUT / f"{run.name}_moment_fix.png", dpi=150)


if __name__ == "__main__":
    main(C.ROOT / sys.argv[1])
