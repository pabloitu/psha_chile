"""One fault in the inversion form, one figure per step (trial, not used): A the ruptures (the unknowns), B the
slip-rate rows, C the solve with the slip rows alone. The fault of the SHERIFS toy (100 x 15 km, 3 mm/yr, dip 90,
strike-slip), 5 km subsections, Le2010 on area, the psha9 moment constant (9.05)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
sys.path.insert(0, str(Path(__file__).parent))
import toy
from psha9.crustal import faults as F

OUT = Path(__file__).parent
L, Z, SR, B, SUB, MU, n, A, MO = toy.L, toy.Z, toy.SR, toy.B, toy.SUB, toy.MU, toy.n, toy.A, toy.MO
rups, nsub, mw, area, mmax, m, kb, D, S, order, cg, rg = toy.rups, toy.nsub, toy.mw, toy.area, toy.mmax, toy.m, toy.kb, toy.D, toy.S, toy.order, toy.cg, toy.rg
TXT = dict(fontsize=9.5, va="top")
# C: the slip rows alone
x = toy.solve(S, np.full(n, SR))
rate = toy.by_bin(x)


def save(fig, name):
    fig.savefig(OUT / name, dpi=130)
    plt.close(fig)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained", width_ratios=[1.15, 1])
a1.add_patch(Rectangle((0, 0), L, Z, fc="#d9c7a0", ec="k"))
for j in range(1, n):
    a1.plot([j * SUB, j * SUB], [0, Z], color="k", lw=0.5)
a1.text(L / 2, Z + 1.5, f"{n} subsections of {SUB:g} km ({L:g} x {Z:g} km, {SR:g} mm/yr)", ha="center")
ex = [(0, 2), (3, 8), (6, 16), (0, n)]
for k, (a, b) in enumerate(ex):
    y = -4 - 3.2 * k
    i = rups.index((a, b))
    a1.add_patch(Rectangle((a * SUB, y), (b - a) * SUB, 2.4, fc="C1" if b - a < n else "C3", ec="k", lw=0.5))
    a1.text(L + 2, y + 1.2, f"{b - a} subsections: {(b - a) * SUB:g} km, Mw {mw[i]:.1f}", va="center", fontsize=9)
a1.set_xlim(-2, L + 45)
a1.set_ylim(-4 - 3.2 * len(ex), Z + 5)
a1.set_aspect("equal")
a1.axis("off")
a1.set_title("A: the ruptures = the unknowns of the inversion (four of them drawn)", loc="left", fontsize=10)
a2.plot(nsub * SUB, mw, "o", ms=4, color="C1", alpha=0.6, label="a rupture (every run of 2 or more contiguous subsections)")
a2.plot([L], [mmax], "o", ms=7, color="C3", label=f"the whole fault, Mmax {mmax:.1f}")
for mm in m:
    c = int((mw == mm).sum())
    if c:
        a2.text(L + 3, mm, f"{c} ruptures in the {mm:.1f} bin", va="center", fontsize=8)
a2.set_xlim(0, L + 55)
a2.set_xlabel("rupture length (km)")
a2.set_ylabel("Mw from the area, Le2010, rounded to the 0.1 bin")
a2.set_title(f"{len(rups)} ruptures, {m.size} magnitude bins from {F.MMIN:g} to {mmax:.1f}", loc="left", fontsize=10)
a2.legend(fontsize=8, loc="upper left")
a2.grid(alpha=0.3)
fig.suptitle("Step A: cut the fault into subsections; every contiguous run of 2 or more is a rupture with one magnitude; its yearly rate is the unknown", x=0.01, ha="left", fontsize=11)
save(fig, "one_fault_A_ruptures.png")

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained", width_ratios=[1, 1.3])
a1.plot(mw, D * 1e3, "o", ms=4, color="C1", alpha=0.6)
a1.set_yscale("log")
a1.set_xlabel("Mw of the rupture")
a1.set_ylabel("slip per event D = M0 / (mu A), mm")
a1.set_title("B: each event of a rupture slips D on every one of its subsections", loc="left", fontsize=10)
a1.text(0.02, 0.98, f"D(Mw {mw.min():.1f}) = {D[nsub == 2][0] * 1e3:.0f} mm, D(Mw {mmax:.1f}) = {D[-1] * 1e3:.0f} mm\n"
        f"a rupture at rate x per year loads x D on its subsections\nthe slip rate of a subsection must be met:\n   sum over the ruptures that contain it of  x_i D_i  =  {SR:g} mm/yr\n"
        f"one equation per subsection: {n} equations, {len(rups)} unknowns, all x >= 0", transform=a1.transAxes, **TXT)
a1.grid(alpha=0.3)
im = a2.imshow(S[:, order], aspect="auto", cmap="YlOrBr", interpolation="nearest")
a2.set_xlabel("rupture (sorted by length: 2 subsections at the left, the whole fault at the right)")
a2.set_ylabel("subsection")
a2.set_title("the slip matrix S (mm per event): S x = slip rate, row by row", loc="left", fontsize=10)
fig.colorbar(im, ax=a2, label="mm per event", shrink=0.8)
fig.suptitle("Step B: the slip-rate rows: on every subsection the ruptures' rates times their slip per event must add up to the slip rate", x=0.01, ha="left", fontsize=11)
save(fig, "one_fault_B_slip_rows.png")

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained")
a1.plot(cg, rg, "-", color="0.6", lw=4, alpha=0.6, label=f"truncated GR at the full moment (b {B:g}, Mmax {mmax:.1f}), for reference")
a1.plot(m, np.where(rate > 0, rate, np.nan), "o-", color="C3", ms=5, label="the solution with the slip rows alone")
a1.set_yscale("log")
a1.set_ylim(1e-5, 1e-1)
a1.set_xlabel("Mw")
a1.set_ylabel("rate per 0.1 bin, per yr")
a1.grid(alpha=0.3)
a1.legend(fontsize=8, loc="lower left")
a1.set_title("C: the solver's answer with the slip rows only", loc="left", fontsize=10)
rel = S @ x
a1.text(0.02, 0.98, f"every subsection gets {rel.min():.2f}–{rel.max():.2f} mm/yr: the rows are met exactly\n"
        f"{int((x > 1e-12).sum())} of {len(rups)} ruptures carry a rate; N(>= 6) {x.sum():.4f} per yr\n"
        f"moment rate released {float((x * F.m0(mw)).sum()) / MO:.2f} of the budget", transform=a1.transAxes, **TXT)
a2.bar(np.arange(len(rups)), x[order], color="C3", width=1.0)
a2.set_xlabel("rupture (sorted by length, as in B)")
a2.set_ylabel("rate, per yr")
a2.set_title("rate per rupture", loc="left", fontsize=10)
a2.grid(alpha=0.3, axis="y")
fig.suptitle(f"Step C: the slip rows alone ({n} equations, {len(rups)} unknowns): every non-negative split that meets the slip rate is a solution; the solver returns one corner of that set", x=0.01, ha="left", fontsize=11)
save(fig, "one_fault_C_slip_rows_alone.png")
print(f"ruptures {len(rups)}, bins {m.size}, Mmax {mmax:.1f}; D(2 subs) {D[nsub == 2][0] * 1e3:.0f} mm, D(whole) {D[-1] * 1e3:.0f} mm")
print(f"slip rows alone: ruptures with rate {int((x > 1e-12).sum())}, N6 {x.sum():.4f}, moment released {float((x * F.m0(mw)).sum()) / MO:.3f}; rates by bin", np.round(rate, 5))
print("GR reference N6 %.4f" % rg.sum())
