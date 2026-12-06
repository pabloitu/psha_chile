"""The annealed, averaged solve on the LOFS inversion branch (trial, not used): UCERF3's simulated annealing (u3.anneal,
10 runs averaged) against the exact bounded least squares of cr-19, on the branch as it is (do nothing) and with the
moment-rate fix (trials/moment_fix). Per case: the bin totals, the ruptures above the water level per bin, the slip
released per fault.

python trials/anneal/anneal.py runs/crustal/cr-19
"""
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "moment_fix"))
import fix
from psha9.common.plots import SERIES, CLASS_COLOR, apply, darkgrid
from psha9.crustal import common as C, faults as F, u3 as U

OUT = Path(__file__).parent
pos = lambda v: np.where(v > 0, v, np.nan)


def main(run, iters=int(1e8), runs=10):
    s2, n, sub, src, A, fa, bud2, tg, nm = fix.setup()
    mo_t, mo_b = fix.moments(src, A, fa, bud2, tg)
    c = mo_t / mo_b
    S = U.slipmat(src, len(sub))
    mw = np.array([q["mw"] for q in src])
    kb = np.rint((mw - F.MMIN) / F.DM).astype(int)
    name = f"U3_z{fix.z:g}_psi{fix.psi:g}_{fix.scl}_rules_j{fix.jump:g}c_x{len(s2) - n}"
    sr = bud2 / fix.psi
    Aw = np.bincount(fa, A, minlength=len(s2))
    m = C.FC
    cases = {"nothing": (bud2, np.load(run / "u3" / f"{name}.npz")["x"]), "fix": (bud2 * c, np.load(OUT.parent / "moment_fix" / f"{run.name}_x_fix.npz")["x"])}
    for case, (bud, xb) in cases.items():
        G, d, xmin, kb_ = U.system(src, S, A, bud[fa], tg, np.ones(len(src), bool), norm=nm)
        eb = float(((G @ (xb - xmin) - d) ** 2).sum())
        f = OUT / f"{run.name}_{case}_anneal.npz"
        if f.exists():
            z = np.load(f)
            xa, X, E = z["x"], z["X"], z["energies"]
        else:
            t = time.time()
            _, xa, st = U.anneal(G, d, xmin, kb_, runs=runs, iters=iters)
            X, E = st["X"], st["energies"]
            np.savez_compressed(f, x=xa, X=X, energies=E, energy=st["energy"], c=c)
            print(f"{case}: annealed {runs} runs x {iters:.0e} steps in {time.time() - t:.0f} s")
        em = float(((G @ (xa - xmin) - d) ** 2).sum())
        bb, ba = np.bincount(kb, xb, minlength=F.NB), np.bincount(kb, xa, minlength=F.NB)
        ok = bb > 0
        ab_b, ab_a = xb - xmin > 1e-12, xa - xmin > 1e-12
        ab_runs = (X > 1e-12).mean(axis=1)
        relb, rela = np.asarray(S @ xb).ravel(), np.asarray(S @ xa).ravel()
        perb = np.array([np.average(relb[fa == i], weights=A[fa == i]) for i in range(len(s2))])
        pera = np.array([np.average(rela[fa == i], weights=A[fa == i]) for i in range(len(s2))])
        print(f"{case}: energy exact {eb:.4g}, runs {E.min():.4g}-{E.max():.4g}, mean solution {em:.4g}; N(>=6) exact {xb.sum():.4f} annealed {xa.sum():.4f}; "
              f"bins annealed/exact {np.min(ba[ok] / bb[ok]):.3f}-{np.max(ba[ok] / bb[ok]):.3f}; above the floor: exact {ab_b.mean():.1%}, runs {ab_runs.min():.1%}-{ab_runs.max():.1%}, mean {ab_a.mean():.1%}; "
              f"slip left exact {1 - perb @ Aw / (bud @ Aw):.3f} annealed {1 - pera @ Aw / (bud @ Aw):.3f}; per-fault release, max |annealed - exact| / budget {np.max(np.abs(pera - perb) / bud):.3f}")
        q = pera / bud
        fast, slow = sr >= 2, sr < 1
        print(f"  annealed release / budget: fast {q[fast].min():.2f}-{q[fast].max():.2f}, slow {q[slow].min():.2f}-{q[slow].max():.2f}, the 22 {q[n:].min():.2f}-{q[n:].max():.2f}")

        apply(size=10)
        fig, axs = plt.subplots(1, 3, figsize=(16, 5.2), layout="constrained")
        ax = axs[0]
        ax.plot(m, pos(nm), "--", color=CLASS_COLOR["arc"], lw=2, label="Fit")
        ax.plot(m, pos(bb), "o", color=SERIES[1], ms=6, mfc="none", mew=1.4, label="Exact solve")
        ax.plot(m, pos(ba), "s", color=SERIES[3], ms=6, mfc="none", mew=1.4, label=f"Annealed, mean of {runs}")
        ax.set_yscale("log"); ax.set_ylim(1e-5, 1e-1); ax.set_xlim(5.9, 8.1)
        ax.set_xlabel("Mw"); ax.set_ylabel("Events per year, 0.1 bin")
        ax.legend(frameon=False, fontsize=8); darkgrid(ax)
        ax = axs[1]
        cnt = np.bincount(kb, minlength=F.NB)
        ax.bar(m[cnt > 0], cnt[cnt > 0], width=0.08, color="0.8", label="Ruptures in the bin")
        ax.bar(m[cnt > 0] - 0.02, np.bincount(kb[ab_a], minlength=F.NB)[cnt > 0], width=0.04, color=SERIES[3], label="Above the floor, annealed")
        ax.bar(m[cnt > 0] + 0.02, np.bincount(kb[ab_b], minlength=F.NB)[cnt > 0], width=0.04, color=SERIES[1], label="Above the floor, exact")
        ax.set_yscale("log"); ax.set_xlim(5.9, 8.1)
        ax.set_xlabel("Mw"); ax.set_ylabel("Number of ruptures")
        ax.legend(frameon=False, fontsize=8); darkgrid(ax)
        ax = axs[2]
        o = np.argsort(-sr)
        y = np.arange(len(o))
        ax.barh(y - 0.2, (perb / bud)[o], height=0.4, color=SERIES[1], label="Exact solve")
        ax.barh(y + 0.2, (pera / bud)[o], height=0.4, color=SERIES[3], label=f"Annealed, mean of {runs}")
        ax.axhline(n - 0.5, color="k", lw=0.8)
        ax.set_yticks(y); ax.set_yticklabels([f"{f} {v:g}" for f, v in zip(s2.fid.to_numpy()[o], sr[o])], fontsize=5)
        ax.invert_yaxis(); ax.set_xlim(0, 1)
        ax.set_xlabel("Slip released / budget"); ax.set_ylabel("Fault, slip rate mm/yr")
        ax.legend(frameon=False, fontsize=8, loc="lower right"); darkgrid(ax)
        fig.savefig(OUT / f"{run.name}_{case}_anneal.png", dpi=150)


if __name__ == "__main__":
    main(C.ROOT / sys.argv[1])
