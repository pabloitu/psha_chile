"""cr-14 against cr-15 on the LOFS region (trial, not used): the 22 off-system faults as separate single sources (cr-14)
or as unlinked members of the SHERIFS run (cr-15); the SHERIFS system, the off-system faults and the fault model of
each run at the reference branch, with the regional fit and the observed rates.

python trials/lofs_inside/compare.py runs/crustal/cr-14 runs/crustal/cr-15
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

OUT = Path(__file__).parent
RF, MF = C.MODEL["reference"], C.CFG["multifault"]
m, fit = C.CENTRES, J.fits()[("lofs", "taper")]
psi, zs, rs = RF["psi"], C.FM["thickness"][0], RF["scaling"]
pos = lambda r: np.where(np.asarray(r) > 0, r, np.nan)
cum = lambda v: np.cumsum(v[::-1])[::-1]


def parts(run):
    t = pd.read_csv(run / "tables/mf_branches.csv")
    z = np.load(run / "tables/mf_rates.npz", allow_pickle=True)
    r = t[(t.thickness == MF["thickness"][0]) & (t.jump == MF["jump"]) & t.coulomb & (t.method == "sherifs") & (t.psi == psi) & (t.scaling == rs)].iloc[0]
    nl = len(z["lofs_fid"])
    v = z[r["name"]]
    sysr, one, lnk = (J.on_centres(x.sum(axis=0)) for x in (v, v[:nl], v[nl:]))
    if f"{r['name']}_x" in z.files:
        oth, xleft = J.on_centres(z[f"{r['name']}_x"].sum(axis=0)), r.x_slip_left
        xfid = z["lofs_xfid"]
    else:
        fr = np.load(run / "tables/fault_rates_A_fpad00.npz", allow_pickle=True)
        s, rr = F.load("A", pad=RF["fault_pad"])
        inreg = J.unit_masks(s)["lofs"]
        oth_m = inreg & ~s.fid.isin(set(z["lofs_fid"])).to_numpy()
        jb = [i for i, (p, zz, k) in enumerate(F.BR) if p == psi and zz == zs]
        oth, xleft, xfid = J.on_centres(rr[oth_m][:, jb].mean(axis=1).sum(axis=0)), np.nan, s.fid[oth_m].to_numpy()
    return dict(sys=sysr, one=one, lnk=lnk, oth=oth, fm=sysr + oth, top=r.top, left=r.slip_left, xleft=xleft, nx=len(xfid))


def main(a, b):
    apply(size=10)
    d = C.crustal(C.catalogue(5.0))
    obs = J.observed(d, "lofs", C.unit_fit("lofs")["b"], C.tables()["fit"])[0]
    P = {a.name: parts(a), b.name: parts(b)}
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.8), layout="constrained")
    fm = m >= F.MMIN - 0.06
    for ax, f, yl in ((axs[0], lambda v: v, "events per year in the 0.1 bin"), (axs[1], cum, "events per year, Mw ≥ M")):
        ax.plot(m, pos(f(fit)), color="0.45", lw=3, zorder=3, label="regional fit")
        for (k, q), ls in zip(P.items(), ("--", "-")):
            lab = f"{k}: off-system faults {'inside SHERIFS' if not np.isnan(q['xleft']) else 'single sources'}"
            ax.plot(m[fm], pos(f(q["fm"]))[fm], color="k", lw=2.2, ls=ls, zorder=7, label=f"{lab}, fault model")
            ax.plot(m[fm], pos(f(q["sys"]))[fm], color=SERIES[1], lw=1.8, ls=ls, zorder=6, label=f"{k}, SHERIFS system ({rs})")
            ax.plot(m[fm], pos(f(q["oth"]))[fm], color=SERIES[2], lw=1.6, ls=ls, zorder=6, label=f"{k}, the {q['nx']} off-system faults")
        ko = obs > 0
        ax.plot(m[ko], pos(f(obs))[ko], "o", ms=5, color="steelblue", mec="black", mew=0.4, zorder=8, label="observed, inside the table")
        darkgrid(ax)
        ax.set_yscale("log")
        ax.set_ylim(1e-5, 1)
        ax.set_xlim(4.9, 8.4)
        ax.set_xlabel("Mw")
        ax.set_ylabel(yl)
    axs[1].legend(fontsize=7, loc="lower left", frameon=False)
    txt = [f"regional fit N(≥6) {J.nge(fit, 6):.4f}"]
    for k, q in P.items():
        txt.append(f"{k}: fault model N(≥6) {J.nge(q['fm'], 6):.4f} ({J.nge(q['fm'], 6) / J.nge(fit, 6):.2f} of the fit), N(≥7) {J.nge(q['fm'], 7):.4f}; "
                   f"system {J.nge(q['sys'], 6):.4f} (one-trace {J.nge(q['one'], 6):.4f}, linked {J.nge(q['lnk'], 6):.4f}), top {q['top']:.1f}, slip left {q['left']:.2f}; "
                   f"off-system {J.nge(q['oth'], 6):.4f}" + ("" if np.isnan(q["xleft"]) else f", slip left {q['xleft']:.2f}"))
    axs[0].text(0.02, 0.02, "\n".join(txt), transform=axs[0].transAxes, ha="left", va="bottom", fontsize=6.5)
    fig.suptitle(f"LOFS region, {a.name} (off-system faults as single sources) against {b.name} (inside the SHERIFS run, unlinked); ψ {psi:g}, {rs}, 15 km, jump 15 km, Coulomb filter", x=0.01, ha="left")
    fig.savefig(OUT / f"{a.name}_vs_{b.name}.png", dpi=150)
    print("\n".join(txt))


if __name__ == "__main__":
    main(C.ROOT / sys.argv[1], C.ROOT / sys.argv[2])
