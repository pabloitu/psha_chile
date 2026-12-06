"""Where the unspent slip of SHERIFS comes from (CR_02 Part C, trial, not used). From the runs that exist (cr-20): the
unspent share against psi for the three laws, and per trace against its slip rate, its length and the number of the
largest scenarios it takes part in (the reference branch, mean of its five runs). One new SHERIFS run of the reference
branch with the arc rate shared among the strands that cross each latitude (the rule of trials/partition/latitude.py:
at every latitude the summed rate of the LOFS traces is capped at the class rate 3 mm/yr, each trace scaled by the
mean of its factors along its span): unspent share, N(Mw >= 6), top magnitudes, against the reference.

python trials/sherifs_shared_rate/unspent.py runs/crustal/cr-20
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import SERIES, CLASS_COLOR, apply, darkgrid
from psha9.crustal import build as B, common as C, faults as F, join as J, multifault as MF

OUT = Path(__file__).parent
RF, MFC = C.MODEL["reference"], C.CFG["multifault"]
psi, scl, z, jump = RF["psi"], RF["scaling"], MFC["thickness"][0], MFC["jump"]
ARC = 3.0
pos = lambda v: np.where(v > 0, v, np.nan)


def crossing(s, lat):
    lo = np.array([np.asarray(t)[:, 1].min() for t in s.trace])
    hi = np.array([np.asarray(t)[:, 1].max() for t in s.trace])
    return (lo <= lat) & (hi >= lat)


def shared(s, step=0.01):
    """Slip rate per trace with the arc rate shared: at each latitude the factor min(1, ARC / sum of the rates of the
    traces crossing it); a trace takes the mean of the factors along its span."""
    lats = np.arange(-47.0, -37.0, step)
    sr = s.sr.to_numpy()
    fac = np.ones((len(s), 0)).tolist()
    tot = np.array([sr[crossing(s, y)].sum() for y in lats])
    f = np.minimum(1.0, ARC / np.where(tot > 0, tot, 1))
    cr = np.array([crossing(s, y) for y in lats])
    out = np.array([sr[i] * (f[cr[:, i]].mean() if cr[:, i].any() else 1.0) for i in range(len(s))])
    return out


def per_trace(run, name, n, bud):
    w = run / "sherifs"
    k = int(MF.SH.get("runs", 1))
    res = [MF.read_run(w, f"{name}_r{i + 1}" if k > 1 else name, n, bud) for i in range(k)]
    left = np.mean([r[4] for r in res], axis=0)
    mem = res[0][2]
    sc = np.mean([r[3] for r in res], axis=0)
    return left, mem, sc, res[0][0]


def main(run):
    apply(size=10)
    t = pd.read_csv(run / "tables/mf_branches.csv")
    t = t[(t.method == "sherifs") & (t.thickness == z) & (t.jump == jump) & t.coulomb]
    S_ = {k: MF.system(k) for k in MF.SY}
    sA, _ = F.load("A", pad=RF["fault_pad"])
    xi = np.flatnonzero(B.mf_other(S_, sA) & J.unit_masks(sA)["lofs"])
    s, extra = S_["lofs"], sA.iloc[xi]
    n = len(s)
    b = C.unit_fit("lofs")["b"]
    fit = J.fits()[("lofs", "taper")]
    s2, bud = MF.members(s, extra, psi)
    name = f"LOFS_z{z:g}_psi{psi:g}_{scl}_j{jump:g}c_x{len(extra)}"
    left, mem, sc, mags = per_trace(run, name, len(s2), bud)
    # the largest scenarios: the top quarter by magnitude; how many each trace joins
    top = np.array([mags[np.nonzero(x > 0)[0].max()] if (x > 0).any() else np.nan for x in sc])
    big = top >= np.nanpercentile(top, 75)
    nbig = np.array([sum(1 for m, bg in zip(mem, big) if bg and i in m) for i in range(n)])
    nsc = np.array([sum(1 for m in mem if i in m) for i in range(n)])
    pt = pd.DataFrame(dict(fid=s.fid, sr=s.sr.round(2), L=s.L, unspent=left[:n], scenarios=nsc, largest=nbig))
    print("unspent share against psi (cr-20, budget-weighted):")
    print(t[["psi", "scaling", "slip_left", "x_slip_left", "lofs_N6", "top"]].sort_values(["scaling", "psi"]).to_string(index=False))
    print("per trace (reference branch, mean of 5 runs): unspent share by slip rate")
    for v, g in pt.groupby("sr"):
        print(f"  {v:g} mm/yr: {len(g)} traces, unspent {g.unspent.min():.2f}-{g.unspent.max():.2f} median {g.unspent.median():.2f}; L {g.L.min():.0f}-{g.L.max():.0f} km; in {g.largest.min()}-{g.largest.max()} of the largest scenarios")
    for col in ("L", "scenarios", "largest"):
        print(f"  corr(unspent, {col}) within the 3 mm/yr traces: {np.corrcoef(pt[pt.sr >= 2].unspent, pt[pt.sr >= 2][col])[0, 1]:.2f}")

    # the shared-rate run
    s3 = s.copy()
    s3["sr"] = shared(s)
    print(f"shared rates: summed over the traces {s.sr.sum():.1f} -> {s3.sr.sum():.1f} mm/yr; 3 mm/yr traces now {s3.sr[s.sr >= 2].min():.2f}-{s3.sr[s.sr >= 2].max():.2f}")
    chains, _ = MF.scenarios(s, "lofs", jump, True)
    log = OUT / "sherifs.log"
    r0 = MF.branch(run, "lofs", s, chains, z, psi, scl, b, log, jump=jump, coulomb=True, extra=extra)
    r1 = MF.branch(OUT, "lofs", s3, chains, z, psi, scl, b, log, jump=jump, coulomb=True, extra=extra)
    rows = []
    for lab, r in (("reference", r0), ("shared rate", r1)):
        tot = J.on_centres(r["fault_rates"].sum(axis=0) + r["scenario_rates"].sum(axis=0))
        oth = J.on_centres(r["extra_rates"].sum(axis=0))
        uns = float(np.average(r["slip_left"], weights=r["budget"]))
        rows.append(dict(model=lab, budget=float(r["budget"].sum()), unspent=uns, unspent_22=float(np.average(r["extra_left"], weights=r["extra_budget"])),
                         N6=J.nge(tot, 6), N6_22=J.nge(oth, 6), N6_fit=J.nge(fit, 6), N7=J.nge(tot, 7), top=float(C.CENTRES[tot > 0].max()), moment=J.mom(tot),
                         N6_runs=", ".join(f"{v:.4f}" for v in r["n6_runs"])))
    tab = pd.DataFrame(rows)
    print(tab.round(4).to_string(index=False))
    tab.to_csv(OUT / f"{run.name}_shared_rate.csv", index=False)
    pt["unspent_shared"] = r1["slip_left"]
    pt["sr_shared"] = s3.sr.to_numpy()
    pt.to_csv(OUT / f"{run.name}_per_trace.csv", index=False)

    fig, axs = plt.subplots(1, 3, figsize=(16, 5), layout="constrained")
    ax = axs[0]
    ls = {"Le2010": "-", "WC1994": "--", "HB08": ":"}
    for sc_, g in t.groupby("scaling"):
        g = g.sort_values("psi")
        ax.plot(g.psi, g.slip_left, "o", ls=ls[sc_], color=SERIES[1], label=f"LOFS traces, {sc_}")
        ax.plot(g.psi, g.x_slip_left, "s", ls=ls[sc_], color=SERIES[2], label=f"The 22, {sc_}")
    ax.set_xlabel("ψ"); ax.set_ylabel("Unspent share of the budget"); ax.set_ylim(0, 1); ax.set_xlim(0.5, 1.05)
    ax.legend(frameon=False, fontsize=7.5); darkgrid(ax)
    ax = axs[1]
    sz = 10 + 2 * pt.largest
    ax.scatter(pt.sr + np.random.default_rng(0).uniform(-0.05, 0.05, n), pt.unspent, s=sz, color=SERIES[1], alpha=0.7, label="Reference, size: largest scenarios joined")
    ax.scatter(pt.sr_shared, pt.unspent_shared, s=sz, facecolors="none", edgecolors=SERIES[3], label="Shared rate")
    ax.set_xlabel("Slip rate, mm/yr"); ax.set_ylabel("Unspent share of the trace"); ax.set_ylim(0, 1); ax.set_xlim(0, 3.3)
    ax.legend(frameon=False, fontsize=7.5); darkgrid(ax)
    ax = axs[2]
    m = C.CENTRES
    ax.plot(m, pos(fit), "--", color=CLASS_COLOR["arc"], lw=2, label="Fit")
    for lab, r, col in (("Reference", r0, SERIES[1]), ("Shared rate", r1, SERIES[3])):
        tot = J.on_centres(r["fault_rates"].sum(axis=0) + r["scenario_rates"].sum(axis=0) + r["extra_rates"].sum(axis=0))
        ax.plot(m, pos(tot), "-", color=col, lw=2, label=f"{lab}, faults of the region")
    ax.set_yscale("log"); ax.set_ylim(1e-5, 1e-1); ax.set_xlim(5.9, 8.1)
    ax.set_xlabel("Mw"); ax.set_ylabel("Events per year, 0.1 bin")
    ax.legend(frameon=False, fontsize=8); darkgrid(ax)
    fig.savefig(OUT / f"{run.name}_unspent.png", dpi=150)


if __name__ == "__main__":
    main(C.ROOT / sys.argv[1])
