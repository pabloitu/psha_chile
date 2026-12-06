"""The LOFS inversion branch of a run read the way of the toy (trial, not used): the rupture list by kind and bin, the
target and the result split into one-trace, linked and off-system ruptures, and where each fault's slip went.

python trials/u3_toy/lofs_read.py runs/crustal/cr-16
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import SERIES, apply, darkgrid
from psha9.crustal import common as C, faults as F, join as J, multifault as MF, rupset as RS, u3 as U, build as B

OUT = Path(__file__).parent
RF, MFC = C.MODEL["reference"], C.CFG["multifault"]
W = MFC["u3"]
psi, scl, z, jump = RF["psi"], RF["scaling"], MFC["thickness"][0], MFC["jump"]


def main(run):
    apply(size=10)
    S_ = {k: MF.system(k) for k in MF.SY}
    sA, _ = F.load("A", pad=RF["fault_pad"])
    xi = np.flatnonzero(B.mf_other(S_, sA) & J.unit_masks(sA)["lofs"])
    s, extra = S_["lofs"], sA.iloc[xi]
    n, nx = len(s), len(extra)
    fit = J.fits()[("lofs", "taper")]
    name = f"U3_z{z:g}_psi{psi:g}_{scl}_rules_j{jump:g}c_x{nx}"
    x = np.load(run / "u3" / f"{name}.npz")["x"]
    sub, pth = U.rule_paths(s, jump, True)
    s2, bud2 = MF.members(s, extra, psi)
    s2["cls"] = s.cls[0]
    sub = pd.concat([sub, RS.subsections(s2.iloc[n:])[["fault", "k", "L"]]], ignore_index=True)
    tg, nm = U.target(fit, None)
    cap = min(float(C.FC[nm > 0].max()), W["mtop"])
    src, A = U.sources(s2, sub, pth, z, scl, cap=cap)
    assert len(src) == len(x), (len(src), len(x))
    fa = sub.fault.to_numpy()
    bud = bud2[fa]
    S = U.slipmat(src, len(sub))
    mw = np.array([q["mw"] for q in src])
    kind = np.array(["off-system" if q["faults"][0] >= n else ("linked" if len(q["faults"]) > 1 else ("whole trace" if q.get("whole") else "floating run")) for q in src])
    kb = np.rint((mw - F.MMIN) / F.DM).astype(int)
    m = C.FC
    by = lambda msk: np.bincount(kb[msk], x[msk], minlength=F.NB)
    parts = {k: by(kind == k) for k in ("whole trace", "floating run", "linked", "off-system")}
    tot = by(np.ones(len(src), bool))
    # slip released per subsection by kind, then per fault (area-weighted), mm/yr
    rel = {k: np.asarray(S[:, kind == k] @ x[kind == k]).ravel() for k in parts}
    per = pd.DataFrame({k: [np.average(v[fa == i], weights=A[fa == i]) for i in range(len(s2))] for k, v in rel.items()})
    per["budget"] = bud2
    per["L"] = [float(sub.L[fa == i].sum()) for i in range(len(s2))]
    per["fid"] = s2.fid.to_numpy()
    per["own"] = per["whole trace"] + per["floating run"] + per["off-system"]
    per["left"] = per.budget - per.own - per.linked
    counts = pd.DataFrame({k: np.bincount(kb[kind == k], minlength=F.NB) for k in parts})
    ok = nm > 0
    ratio = np.where(ok, tot / np.where(ok, nm, 1), np.nan)
    print(f"{len(src)} ruptures: " + ", ".join(f"{k} {int((kind == k).sum())}" for k in parts) + f"; {len(pth)} paths before the magnitude rule")
    print(f"target: the fit, {int(ok.sum())} bins to {m[ok].max():.1f}; result N(>= 6) {x.sum():.4f} (fit {nm.sum():.4f}); ratio in the reachable bins {np.nanmin(ratio[tot > 0]):.2f}–{np.nanmax(ratio[tot > 0]):.2f}; empty bins {', '.join(f'{v:.1f}' for v in m[ok & (tot == 0)])}")
    print("by kind N(>= 6): " + ", ".join(f"{k} {v.sum():.4f}" for k, v in parts.items()))
    print(f"slip, mm/yr summed over the 48 traces: own {per.own[:n].sum():.1f}, linked {per.linked[:n].sum():.1f}, left {per.left[:n].sum():.1f} of {per.budget[:n].sum():.1f}; the {nx}: own {per.own[n:].sum():.1f}, left {per.left[n:].sum():.1f} of {per.budget[n:].sum():.1f}")

    fig, axs = plt.subplots(1, 3, figsize=(18, 5.6), layout="constrained", width_ratios=[0.9, 1.1, 1.2])
    cols = {"whole trace": SERIES[1], "floating run": SERIES[3], "linked": SERIES[0], "off-system": SERIES[2]}
    bottom = np.zeros(F.NB)
    for k, c in cols.items():
        axs[0].bar(m, counts[k], width=0.08, bottom=bottom, color=c, label=k)
        bottom += counts[k].to_numpy()
    axs[0].set_yscale("log")
    axs[0].set_xlim(5.9, 8.1)
    axs[0].set_xlabel("Mw of the rupture")
    axs[0].set_ylabel("number of ruptures in the bin")
    axs[0].set_title(f"the unknowns: {len(src)} ruptures by kind", loc="left", fontsize=10)
    axs[0].legend(fontsize=8, loc="upper right")
    darkgrid(axs[0])
    pos = lambda v: np.where(v > 0, v, np.nan)
    axs[1].plot(m, pos(nm), "-", color="0.45", lw=4, alpha=0.7, label="the target: the regional fit")
    for k, c in cols.items():
        axs[1].plot(m, pos(parts[k]), "o-", color=c, ms=3, lw=1, label=f"{k} ruptures: N(≥6) {parts[k].sum():.4f}")
    axs[1].plot(m, pos(tot), "-", color="k", lw=2, label=f"all: N(≥6) {tot.sum():.4f} ({np.nanmin(ratio[tot > 0]):.2f}–{np.nanmax(ratio[tot > 0]):.2f} of the fit where filled)")
    axs[1].set_yscale("log")
    axs[1].set_ylim(1e-6, 1e-1)
    axs[1].set_xlim(5.9, 8.1)
    axs[1].set_xlabel("Mw")
    axs[1].set_ylabel("rate per 0.1 bin, per yr")
    axs[1].set_title("the answer per bin, split by kind of rupture", loc="left", fontsize=10)
    axs[1].legend(fontsize=7.5, loc="lower left")
    darkgrid(axs[1])
    o = np.argsort(-per.L.to_numpy()[:n])
    ox = n + np.argsort(-per.L.to_numpy()[n:])
    idx = np.r_[o, ox]
    y = np.arange(len(idx))
    q = per.iloc[idx]
    axs[2].barh(y, q.own / q.budget, color=SERIES[1], label="own ruptures (whole trace + floating runs)")
    axs[2].barh(y, q.linked / q.budget, left=q.own / q.budget, color=SERIES[0], label="linked ruptures")
    axs[2].barh(y, q.left / q.budget, left=(q.own + q.linked) / q.budget, color="0.75", label="unspent")
    axs[2].axhline(n - 0.5, color="k", lw=0.8)
    axs[2].text(1.01, n / 2, f"the {n} traces, longest at the top", rotation=90, va="center", fontsize=8)
    axs[2].text(1.01, n + nx / 2, f"the {nx} off-system faults", rotation=90, va="center", fontsize=8)
    axs[2].set_yticks(y)
    axs[2].set_yticklabels([f"{f} ({l:.0f} km)" for f, l in zip(q.fid, q.L)], fontsize=5)
    axs[2].invert_yaxis()
    axs[2].set_xlim(0, 1.08)
    axs[2].set_xlabel("share of the slip budget (ψ × slip rate)")
    axs[2].set_title("where each fault's slip went", loc="left", fontsize=10)
    axs[2].legend(fontsize=7.5, loc="lower right")
    fig.suptitle(f"The LOFS inversion branch of {run.name} read as the toy: ψ {psi:g}, {scl}, {z:g} km, jump {jump:g} km with the Coulomb filter; the code's weights (wn {W['wn']:g}, wu {W['wu']:g}, wmfd {W['wmfd']:g}) and floor (wl {W['wl']:g})", x=0.01, ha="left")
    fig.savefig(OUT / f"{run.name}_lofs_read.png", dpi=150)


if __name__ == "__main__":
    main(C.ROOT / sys.argv[1])
