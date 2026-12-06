"""The faithful UCERF3 form on the LOFS reference branch (trial, not used): two subsections at least (min_subs 2, the
UCERF3 rule, so the smallest fault rupture is Mw 6.1 and the background keeps the 6.0 bin), the moment-rate fix and
the annealed, averaged solve. Against cr-19 (one subsection, do nothing, exact solve).

python trials/anneal/rules.py runs/crustal/cr-19
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "moment_fix"))
from psha9.crustal import u3 as U
U.U["min_subs"] = 2
import fix
from psha9.common.plots import SERIES, CLASS_COLOR, apply, darkgrid
from psha9.crustal import common as C, faults as F

OUT = Path(__file__).parent
pos = lambda v: np.where(v > 0, v, np.nan)


def main(run, iters=int(1e8), runs=10):
    s2, n, sub, src, A, fa, bud2, tg, nm = fix.setup()
    mo_t, mo_b = fix.moments(src, A, fa, bud2, tg)
    mw = np.array([q["mw"] for q in src])
    kb = np.rint((mw - F.MMIN) / F.DM).astype(int)
    m = C.FC
    # the rows: bins the faults can reach (6.1 up); the 6.0 bin stays with the background
    reach = np.bincount(kb, minlength=F.NB) > 0
    tg2 = np.where(reach, tg, 0.0)
    mo_t2 = (tg2 * F.m0(U.MB)).sum()
    c = mo_t2 / mo_b
    print(f"{len(src)} sources (min_subs 2), smallest Mw {mw.min():.1f}; target rows {reach.sum()} bins from {m[reach].min():.1f}; target moment {mo_t2:.3e} (all bins {mo_t:.3e}), budget {mo_b:.3e}, c {c:.3f}")
    S = U.slipmat(src, len(sub))
    G, d, xmin, kb_ = U.system(src, S, A, bud2[fa] * c, tg2, np.ones(len(src), bool), norm=nm)
    f = OUT / f"{run.name}_rules_anneal.npz"
    if f.exists():
        z = np.load(f)
        xa, X = z["x"], z["X"]
    else:
        _, xa, st = U.anneal(G, d, xmin, kb_, runs=runs, iters=iters)
        X = st["X"]
        np.savez_compressed(f, x=xa, X=X, energies=st["energies"], energy=st["energy"], c=c)
        print(f"annealed: energy {st['energy']:.4g}, runs {st['energies'].min():.4g}-{st['energies'].max():.4g}")
    ba = np.bincount(kb, xa, minlength=F.NB)
    ok = tg2 > 0
    sr = bud2 / fix.psi
    Aw = np.bincount(fa, A, minlength=len(s2))
    rel = np.asarray(S @ xa).ravel()
    per = np.array([np.average(rel[fa == i], weights=A[fa == i]) for i in range(len(s2))])
    kind = np.array(["off-system" if q["faults"][0] >= n else ("linked" if len(q["faults"]) > 1 else "own") for q in src])
    print(f"faults N(>=6.1) {xa.sum():.4f} (fit above 6.05 {nm[ok].sum():.4f}), bins/fit {np.min(ba[ok] / nm[ok]):.3f}-{np.max(ba[ok] / nm[ok]):.3f}; background keeps the 6.0 bin {nm[0]:.4f}; "
          f"own {xa[kind == 'own'].sum():.4f} linked {xa[kind == 'linked'].sum():.4f} off-system {xa[kind == 'off-system'].sum():.4f}; above the floor runs {(X > 1e-12).mean(axis=1).min():.1%}-{(X > 1e-12).mean(axis=1).max():.1%} mean {(xa - xmin > 1e-12).mean():.1%}; "
          f"release / (psi x sr) {np.min(per / bud2):.2f}-{np.max(per / bud2):.2f}, slip left of the row budget {1 - per @ Aw / (bud2 * c @ Aw):.3f}")

    apply(size=10)
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 5.2), layout="constrained", width_ratios=[1, 1.1])
    ax = axs[0]
    ax.plot(m, pos(nm), "--", color=CLASS_COLOR["arc"], lw=2, label="Fit")
    ax.plot(m[0], nm[0], "D", color=CLASS_COLOR["arc"], ms=7, label="Background, Mw 6.0 bin")
    ax.plot(m, pos(ba), "s", color=SERIES[3], ms=6, mfc="none", mew=1.4, label="Faults, annealed mean of 10")
    ax.set_yscale("log"); ax.set_ylim(1e-5, 1e-1); ax.set_xlim(5.9, 8.1)
    ax.set_xlabel("Mw"); ax.set_ylabel("Events per year, 0.1 bin")
    ax.legend(frameon=False, fontsize=8); darkgrid(ax)
    ax = axs[1]
    o = np.argsort(-sr)
    y = np.arange(len(o))
    ax.barh(y, (per / bud2)[o], height=0.7, color=SERIES[3], label="Released / (ψ × slip rate)")
    ax.axvline(c, color="k", lw=0.8, ls=":", label=f"Implied coupling c {c:.2f}")
    ax.axhline(n - 0.5, color="k", lw=0.8)
    ax.set_yticks(y); ax.set_yticklabels([f"{f} {v:g}" for f, v in zip(s2.fid.to_numpy()[o], sr[o])], fontsize=5)
    ax.invert_yaxis(); ax.set_xlim(0, 1)
    ax.set_xlabel("Slip released / (ψ × slip rate)"); ax.set_ylabel("Fault, slip rate mm/yr")
    ax.legend(frameon=False, fontsize=8, loc="lower right"); darkgrid(ax)
    fig.savefig(OUT / f"{run.name}_rules_anneal.png", dpi=150)


if __name__ == "__main__":
    main(C.ROOT / sys.argv[1])
