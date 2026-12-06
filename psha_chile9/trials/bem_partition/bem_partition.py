"""CR_03 steps 3 and 4 with the BEM relative rates as the partition weights (trial, not used).

The relative rate of each of the 70 faults from the BEM run with a root to 50 km and the dipping base at plate speed
(`data/raw/faults/bem/bem_kin_fm_r50_plate_2026-12-02.csv`, `rel`, Pablo 2 Dec: "use r50 plate for the partition
weights"), times the length-weighted mean of the class rates, so the summed L × rate of the 70 is that of database A.
Then the CR_03 rule on these rates: transects every 0.01°, margin-parallel rate v from A's rake and dip (reading A,
net slip), factor min(1, V / Σ v) per transect, a fault takes the mean along its span; V = 3 and 6.5 mm/yr; and the
reference branch of SHERIFS (five runs) on each, with the inversion's implied coupling.

python trials/bem_partition/bem_partition.py [--run]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = Path(__file__).parent
sys.path.insert(0, str(OUT.parent / "slip_partition"))
import partition as P
from psha9.common.plots import SERIES, apply, darkgrid
from psha9.crustal import common as C, faults as F, join as J, multifault as MF, rupset as RS

TAB = C.ROOT / "data/raw/faults/bem/bem_kin_fm_r50_plate_2026-12-02.csv"
TOTALS = {"V3": 3.0, "V6.5": 6.5}

apply(size=10)
fl, s, extra, sA, xi = P.faults()
n = len(s)
rel = pd.read_csv(TAB).set_index("fid").rel.reindex(fl.fid).to_numpy()
assert not np.isnan(rel).any()
mean = np.sum(fl.L * fl.sr) / fl.L.sum()
sr0 = fl.sr.to_numpy().copy()
grp = np.select([fl.system.to_numpy(dtype=bool) & np.isclose(sr0, 3.0), fl.system.to_numpy(dtype=bool)], ["main traces", "secondary"],
                "other faults")
fl["sr"] = rel * mean
print(f"BEM weights: {TAB.name}; arc mean class rate {mean:.3f} mm/yr; BEM rates {fl.sr.min():.2f}-{fl.sr.max():.2f} "
      f"(median {np.median(fl.sr):.2f}); summed rate {sr0.sum():.1f} (class) -> {fl.sr.sum():.1f} (BEM), "
      f"summed L x rate {np.sum(fl.L * sr0):.0f} -> {np.sum(fl.L * fl.sr):.0f}")

# the sharing, as CR_03 reading A
cf = P.crossings(fl, P.transects(P.trench()))
pf = cf.groupby("lat").vA.sum()
fac = {"bem": np.ones(len(fl))}
for k, V in TOTALS.items():
    ft = (V / pf).clip(upper=1.0).where(pf > 0, 1.0)
    ff = cf.groupby("fid").lat.apply(lambda ls: float(ft.loc[ls].mean()))
    fac[f"bem_{k}"] = fl.fid.map(ff).fillna(1.0).to_numpy()
tab = pd.DataFrame({"fid": fl.fid, "name": fl.name, "system": fl.system, "L": fl.L, "sr_class": sr0, "rel": rel,
                    "sr_bem": fl.sr})
for k, v in fac.items():
    if k != "bem":
        tab[f"f_{k}"] = v
        tab[f"sr_{k}"] = fl.sr * v
cl = pd.read_csv(OUT.parent / "slip_partition/sharing_factors.csv").set_index("fid")
for k in TOTALS:
    tab[f"sr_class_{k}"] = cl[f"sr_{k}_A"].reindex(fl.fid).to_numpy()
tab.round(4).to_csv(OUT / "bem_sharing.csv", index=False)
print("summed slip rate after the sharing: " + "; ".join(
    f"{k}: {(fl.sr * v).sum():.1f} (system {(fl.sr * v)[fl.system].sum():.1f})" for k, v in fac.items()))

# figure: the margin-parallel profile and the rates per fault
fig, axs = plt.subplots(1, 3, figsize=(16, 6.5), layout="constrained", width_ratios=[1, 1, 1.1])
ax = axs[0]
c0 = pd.read_csv(OUT.parent / "slip_partition/crossings.csv").groupby("lat").vA.sum().reindex(pf.index).fillna(0)
ax.plot(c0, pf.index, color="0.55", lw=1.4, label="class rates (CR_03)")
ax.plot(pf, pf.index, color=SERIES[1], lw=1.8, label="BEM r50 plate × arc mean class rate")
for V, ls in ((3, "--"), (6.5, ":")):
    ax.axvline(V, color="k", lw=1, ls=ls, label=f"V = {V:g} mm/yr")
ax.set_xlim(-2, 16)
ax.set_xlabel("margin-parallel rate summed over a transect, mm/yr")
ax.set_ylabel("latitude")
ax.legend(frameon=False, fontsize=8, loc="upper right")
ax.set_title("a) before the sharing", loc="left", fontsize=10)
darkgrid(ax)
for ax, k, ttl in ((axs[1], "V3", "b) V = 3 mm/yr"), (axs[2], "V6.5", "c) V = 6.5 mm/yr")):
    for m, lab, col in ((fl.system.to_numpy() & np.isclose(sr0, 3.0), "main traces", "#2b2b29"),
                        (fl.system.to_numpy() & ~np.isclose(sr0, 3.0), "secondary", SERIES[1]),
                        (~fl.system.to_numpy(), "other faults", "#b5b3ad")):
        ax.scatter(tab[f"sr_class_{k}"][m], tab[f"sr_bem_{k}"][m], s=26, color=col, edgecolor="#fcfcfb", lw=0.6, label=lab)
    lim = [0.05, 4]
    ax.plot(lim, lim, color="#5f5e5a", lw=0.8)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.set_xlabel("shared rate from the class rates (CR_03), mm/yr")
    ax.set_ylabel("shared rate from the BEM weights, mm/yr")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title(ttl, loc="left", fontsize=10)
    darkgrid(ax)
fig.savefig(OUT / "bem_partition.png", dpi=150)

if "--run" in sys.argv:
    b = C.unit_fit("lofs")["b"]
    fit = J.fits()[("lofs", "taper")]
    chains, _ = MF.scenarios(s, "lofs", P.jump, True)
    log = OUT / "sherifs.log"
    k_ = np.rint((C.CENTRES - F.MMIN) / F.DM).astype(int)
    ok = (k_ >= 0) & (k_ < F.NB)
    inc = np.zeros(F.NB)
    inc[k_[ok]] = np.asarray(fit)[ok]
    inc = np.where((C.FC >= 6.05) & (C.FC <= P.MFC["u3"]["mtop"] + 1e-6), inc, 0.0)
    mo_t = float((inc * F.m0(C.FC)).sum())
    sub = RS.subsections(pd.concat([s, extra], ignore_index=True))
    W = P.z / np.sin(np.radians(pd.concat([s, extra]).dip.to_numpy()))
    A = sub.L.to_numpy() * W[sub.fault.to_numpy()]
    rows, per = [], {}
    cl_ = {"reference (cr-20)": (C.ROOT / "runs/crustal/cr-20", sr0.copy()),
           "class V3 (CR_03)": (OUT.parent / "slip_partition/V3_A", tab.sr_class_V3.to_numpy().copy()),
           "class V6.5 (CR_03)": (OUT.parent / "slip_partition/V6.5_A", tab["sr_class_V6.5"].to_numpy().copy())}
    for name, (o, r_) in cl_.items():
        s2, x2 = s.copy(), extra.copy()
        s2["sr"], x2["sr"] = r_[:n], r_[n:]
        if "sr_used" in x2:
            x2["sr_used"] = x2.sr
        r = MF.branch(o, "lofs", s2, chains, P.z, P.psi, P.scl, b, log, jump=P.jump, coulomb=True, extra=x2)
        per[name] = np.r_[r["slip_left"], r["extra_left"]]
    for name, v in fac.items():
        r_ = fl.sr.to_numpy() * v
        assert np.allclose(sr0, tab.sr_class), "class rates changed"
        s2, x2 = s.copy(), extra.copy()
        s2["sr"] = r_[:n]
        x2["sr"] = r_[n:]
        if "sr_used" in x2:
            x2["sr_used"] = x2.sr
        r = MF.branch(OUT / name, "lofs", s2, chains, P.z, P.psi, P.scl, b, log, jump=P.jump, coulomb=True, extra=x2)
        tot = J.on_centres(r["fault_rates"].sum(axis=0) + r["scenario_rates"].sum(axis=0) + r["extra_rates"].sum(axis=0))
        bud = np.r_[r["budget"], r["extra_budget"]]
        left = np.r_[r["slip_left"], r["extra_left"]]
        per[name] = left
        uns = float(np.average(left, weights=bud))
        mo_b = F.MU * (A * 1e6 * P.psi * r_[sub.fault.to_numpy()] * 1e-3).sum()
        rows.append(dict(case=name, budget_sum=float(bud.sum()), unspent=uns,
                         unspent_system=float(np.average(r["slip_left"], weights=r["budget"])), N6=J.nge(tot, 6),
                         N6_over_fit=J.nge(tot, 6) / J.nge(fit, 6), N7=J.nge(tot, 7), top=float(C.CENTRES[tot > 0].max()),
                         c_sherifs=P.psi * (1 - uns), c_inversion=mo_t / mo_b,
                         N6_runs=", ".join(f"{q:.4f}" for q in r["n6_runs"])))
        print(rows[-1], flush=True)
    ref = pd.read_csv(OUT.parent / "slip_partition/step4.csv").query("case in ['reference', 'V3_A', 'V6.5_A']")
    t = pd.concat([ref.assign(case=ref.case.map({"reference": "reference (cr-20)", "V3_A": "class V3 (CR_03)",
                                                  "V6.5_A": "class V6.5 (CR_03)"})), pd.DataFrame(rows)])
    t.to_csv(OUT / "step4.csv", index=False, float_format="%.4g")
    print(t.drop(columns="N6_runs").round(4).to_string(index=False))

    # where the unspent slip sits: share of the budget left, by group
    fid = np.r_[s.fid.to_numpy(), extra.fid.to_numpy()]
    u = pd.DataFrame(per, index=fid).reindex(fl.fid)
    u.round(4).to_csv(OUT / "unspent_per_fault.csv")
    t0 = pd.read_csv(OUT / "bem_sharing.csv")
    rates = {"reference (cr-20)": t0.sr_class.to_numpy(), "class V3 (CR_03)": t0.sr_class_V3.to_numpy(),
             "class V6.5 (CR_03)": t0["sr_class_V6.5"].to_numpy(),
             **{k: t0.sr_bem.to_numpy() * v for k, v in fac.items()}}
    W_ = t0.L.to_numpy()
    g = pd.DataFrame({k: [np.average(u[k][grp == q], weights=(W_ * rates[k])[grp == q]) for q in
                          ("main traces", "secondary", "other faults")] for k in u}, index=["main traces", "secondary", "other faults"])
    sh = pd.DataFrame({k: [np.sum((W_ * rates[k])[grp == q]) / np.sum(W_ * rates[k]) for q in g.index] for k in u}, index=g.index)
    print("\nunspent share by group (weighted by L x rate)\n" + g.round(2).to_string())
    print("\nshare of the budget (L x rate) by group\n" + sh.round(2).to_string())
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.5), layout="constrained", sharey=True)
    for ax, d, ttl in ((axs[0], sh, "a) share of the budget, L × rate"), (axs[1], g, "b) share of each group's budget left unspent")):
        x = np.arange(len(d.columns))
        for i, (q, col) in enumerate(zip(d.index, ("#2b2b29", SERIES[1], "#b5b3ad"))):
            ax.barh(x + (i - 1) * 0.26, d.loc[q], height=0.24, color=col, label=q)
        ax.set_yticks(x, d.columns)
        ax.set_xlim(0, 1)
        ax.set_title(ttl, loc="left", fontsize=10)
        darkgrid(ax)
    axs[0].invert_yaxis()
    axs[0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.savefig(OUT / "bem_unspent.png", dpi=150)
