"""SHERIFS against the UCERF3-form inversion on the LOFS region (decision 4; trial, not used): the fault model of the
nine tree branches (ψ × scaling law) of each method as a band with the reference branch (ψ 0.8, Le2010) as a line,
the fault model being the system plus the 22 off-system faults as they stand in the files (inside the run, or single
sources at their shape mean beside it), with the seismicity model, the fit, the observed rates,
the old events and the test event.

python trials/method_branch/sherifs_vs_u3.py runs/crustal/cr-15
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import SERIES, apply, darkgrid
from psha9.crustal import common as C, faults as F, join as J
from psha9.crustal.figs import Run, old_events

OUT = Path(__file__).parent
RF, MF = C.MODEL["reference"], C.CFG["multifault"]
NAME = {"sherifs": "original SHERIFS", "u3": "UCERF3-form inversion"}
COL = {"sherifs": SERIES[1], "u3": SERIES[3]}
pos = lambda r: np.where(np.asarray(r) > 0, r, np.nan)
cum = lambda v: np.cumsum(v[::-1])[::-1]


def branches(R):
    t = pd.read_csv(R.tab / "mf_branches.csv")
    z = np.load(R.tab / "mf_rates.npz", allow_pickle=True)
    sA, rA = R.srcs["A"], R.rates["A"]
    oth_m = J.unit_masks(sA)["lofs"] & ~sA.fid.isin(set(z["lofs_fid"])).to_numpy()
    ref = (t.thickness == MF["thickness"][0]) & (t.jump == MF["jump"]) & t.coulomb
    out = {}
    for r in t[ref].itertuples():
        if f"{r.name}_x" in z.files:
            oth = J.on_centres(z[f"{r.name}_x"].sum(axis=0))
        else:
            j = [i for i, (p, zz, k) in enumerate(F.BR) if p == r.psi]
            oth = J.on_centres(rA[oth_m][:, j].mean(axis=1).sum(axis=0))
        out.setdefault(r.method, {})[(r.psi, r.scaling)] = dict(fm=J.on_centres(z[r.name].sum(axis=0)) + oth, row=r, inside=f"{r.name}_x" in z.files)
    return out


def main(run):
    apply(size=10)
    R = Run(run)
    m, fit = C.CENTRES, R.ft[("lofs", "taper")]
    obs = J.observed(R.d, "lofs", R.b["lofs"], R.T)[0]
    old = old_events(R, "lofs", R.b["lofs"], m)
    bgc = J.model_bg(fit, None, "lofs")
    B = branches(R)
    key = (RF["psi"], RF["scaling"])
    up, fm = m >= J.CUT - 0.06, m >= F.MMIN - 0.06
    n6 = lambda v: J.nge(v, 6)
    txt = [f"regional fit: N(≥6) {n6(fit):.4f}, N(≥7) {J.nge(fit, 7):.4f}, P({MF['test']['m']:g} since {MF['test']['since']:.0f}) {B['sherifs'][key]['row'].fit_p_test:.2f}"]
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.8), layout="constrained")
    for ax, f, yl in ((axs[0], lambda v: v, "events per year in the 0.1 bin"), (axs[1], cum, "events per year, Mw ≥ M")):
        ax.plot(m, pos(f(bgc)), color="0.45", lw=3, zorder=3, label=f"seismicity model in the files: the regional fit, cut at Mw {J.CUT:g}")
        ax.plot(m[up], pos(f(fit))[up], color="0.45", lw=0.8, zorder=3, label="the fit above the cut (not in the files)")
        for me, br in B.items():
            fs = np.array([f(q["fm"]) for q in br.values()])
            ax.fill_between(m[fm], pos(fs.min(0))[fm], pos(fs.max(0))[fm], color=COL[me], alpha=0.25, lw=0, zorder=4,
                            label=f"{NAME[me]}, fault model: the {len(br)} tree branches (ψ {', '.join(f'{p:g}' for p in C.FM['psi'])} × {', '.join(MF['scaling'])})")
            ax.plot(m[fm], pos(f(br[key]["fm"]))[fm], color=COL[me], lw=2.2, zorder=6, label=f"{NAME[me]}, fault model, ψ {key[0]:g}, {key[1]}")
            ax.plot(m, pos(f(br[key]["fm"] + bgc)), color=COL[me], lw=0.9, ls=":", zorder=6, label=f"{NAME[me]}, fault model + seismicity model")
        ko = obs > 0
        ax.plot(m[ko], pos(f(obs))[ko], "o", ms=5, color="steelblue", mec="black", mew=0.4, zorder=8, label="observed, inside the table")
        if ax is axs[0]:
            ax.plot(m, pos(old), "D", ms=5, mfc="white", mec="darkred", mew=1.2, zorder=8, label="Mw ≥ 7 since 1905 (≥ 7.5 since 1830)")
        else:
            ax.plot(MF["test"]["m"], 1 / (R.te - MF["test"]["since"]), "*", ms=11, color="darkred", mec="white", mew=0.6, zorder=8, label=f"one Mw ≥ {MF['test']['m']:g} since {MF['test']['since']:.0f}")
        darkgrid(ax)
        ax.set_yscale("log")
        ax.set_ylim(1e-5, 1)
        ax.set_xlim(4.9, 8.4)
        ax.set_xlabel("Mw")
        ax.set_ylabel(yl)
    for me, br in B.items():
        rows = pd.DataFrame([q["row"]._asdict() for q in br.values()])
        v6 = [n6(q["fm"]) for q in br.values()]
        txt.append(f"{NAME[me]}, {len(br)} branches: fault model N(≥6) {min(v6):.3f}–{max(v6):.3f} ({min(v6) / n6(fit):.2f}–{max(v6) / n6(fit):.2f} of the fit), "
                   f"N(≥7) {rows.faults_N7.min():.4f}–{rows.faults_N7.max():.4f}, top {rows.top.min():.1f}–{rows.top.max():.1f}, "
                   f"P({MF['test']['m']:g}) {rows.p_test.min():.2f}–{rows.p_test.max():.2f}, slip left {rows.slip_left.min():.2f}–{rows.slip_left.max():.2f}, count test p {rows.p6.min():.2f}–{rows.p6.max():.2f}")
    axs[0].text(0.02, 0.02, "\n".join(txt), transform=axs[0].transAxes, ha="left", va="bottom", fontsize=6.5)
    axs[1].legend(fontsize=6.5, loc="lower left", frameon=False)
    fig.suptitle(f"LOFS region, {run.name}: the two partition methods of the multi-fault branch ({MF['thickness'][0]:g} km, jump {MF['jump']:g} km, Coulomb filter); "
                 "the 22 off-system faults " + "; ".join(f"{'inside' if br[key]['inside'] else 'single sources beside'} {NAME[me]}" for me, br in B.items()), x=0.01, ha="left")
    fig.savefig(OUT / f"{run.name}_sherifs_vs_u3.png", dpi=150)
    print("\n".join(txt))


if __name__ == "__main__":
    main(C.ROOT / sys.argv[1])
