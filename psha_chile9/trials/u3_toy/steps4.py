"""One fault in the inversion form, step F (trial, not used): the floor (water level): every rupture gets at least a
small rate from a b = 1 GR that carries wl of the fault's moment, split evenly among the ruptures of each bin; the solver
works above it. Half-moment target, the code's weights; checked against u3.system / u3.solve on the same inputs."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import sparse

sys.path.insert(0, str(Path(__file__).parent))
import toy
from psha9.crustal import common as C, faults as F, u3 as U

OUT = Path(__file__).parent
n, SR, S, M, m, kb, order, rups, mw = toy.n, toy.SR, toy.S, toy.M, toy.m, toy.kb, toy.order, toy.rups, toy.mw
W = C.CFG["multifault"]["u3"]
TXT = dict(fontsize=9.5, va="top")
half = toy.gr * 0.5
ok = half > 0
G = np.vstack([W["wn"] * S / SR, W["wu"] * S * 1e-3, W["wmfd"] * M[ok] / half[ok][:, None]])
d = np.r_[W["wn"] * np.ones(n), W["wu"] * np.full(n, SR * 1e-3), W["wmfd"] * np.ones(ok.sum())]
# the floor: a b = 1 GR over the bins that hold ruptures, carrying wl of the fault's moment, split evenly in each bin
ub = np.unique(kb)
g = 10 ** (-1.0 * m[ub])
g *= W["wl"] * toy.MO / (g * F.m0(m[ub])).sum()
xmin = np.zeros(len(rups))
for b_, r in zip(ub, g):
    xmin[kb == b_] = r / (kb == b_).sum()
x0 = toy.solve(G, d)
x = toy.solve(G, d - G @ xmin) + xmin
floor = toy.by_bin(xmin)
# the code on the same inputs
src = [dict(members=tuple(range(a, b)), mw=float(mw[i]), area=float(toy.area[i])) for i, (a, b) in enumerate(rups)]
tg = np.zeros(F.NB)
tg[:m.size] = half
Gc, dc, xmc, kbc = U.system(src, sparse.csr_matrix(S), toy.A, np.full(n, SR), tg, smooth=0.0, norm=None)
_, xc, _ = U.solve(Gc, dc, xmc, kbc)
print(f"floor: {W['wl']:g} of the moment; max |toy - code| / code over the ruptures {np.max(np.abs(x - xc) / xc):.2e}; xmin equal {np.allclose(xmin, xmc)}")
print(f"without the floor: {int((x0 > 1e-12).sum())} ruptures carry a rate, N6 {x0.sum():.4f}; with it: all {len(rups)}, N6 {x.sum():.4f}, smallest rate {x.min():.2e}; moment released {float((x * F.m0(mw)).sum()) / toy.MO:.3f}")

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained")
a1.plot(m, half, "--", color="0.3", lw=2, label="the target: GR at half the moment")
a1.plot(m, np.where(floor > 0, floor, np.nan), ":", color="C2", lw=2, label=f"the floor: b = 1 GR carrying {W['wl']:.0%} of the moment")
a1.plot(m, np.where(toy.by_bin(x0) > 0, toy.by_bin(x0), np.nan), "o", color="C0", ms=7, mfc="none", label="step E: no floor")
a1.plot(m, np.where(toy.by_bin(x) > 0, toy.by_bin(x), np.nan), "o-", color="k", ms=4, label="step F: with the floor (the code's form)")
a1.set_yscale("log")
a1.set_ylim(1e-6, 1e-1)
a1.set_xlabel("Mw")
a1.set_ylabel("rate per 0.1 bin, per yr")
a1.grid(alpha=0.3)
a1.legend(fontsize=8, loc="lower left")
a1.set_title("F: the sums per bin do not change", loc="left", fontsize=10)
a1.text(0.02, 0.98, f"N(>= 6) {x0.sum():.4f} without, {x.sum():.4f} with the floor\nthe code (u3.system + u3.solve) on the same inputs: the same rates to {np.max(np.abs(x - xc) / xc):.0e}",
        transform=a1.transAxes, **TXT)
i = np.arange(len(rups))
a2.plot(i, np.where(x0[order] > 1e-12, x0[order], np.nan), "o", color="C0", ms=4, mfc="none", label=f"no floor: {int((x0 > 1e-12).sum())} of {len(rups)} ruptures carry a rate")
a2.plot(i, x[order], ".", color="k", ms=4, label=f"with the floor: every rupture has at least {x.min():.1e} per yr")
a2.plot(i, xmin[order], "-", color="C2", lw=1, label="the floor itself")
a2.set_yscale("log")
a2.set_xlabel("rupture (sorted by length: 2 subsections at the left, the whole fault at the right)")
a2.set_ylabel("rate, per yr")
a2.set_title("rate per rupture", loc="left", fontsize=10)
a2.legend(fontsize=8, loc="lower left")
a2.grid(alpha=0.3)
fig.suptitle("Step F: the floor. Every rupture keeps a small rate so none is exactly zero; the solver works above it; the magnitude distribution is unchanged", x=0.01, ha="left", fontsize=11)
fig.savefig(OUT / "one_fault_F_floor.png", dpi=130)
