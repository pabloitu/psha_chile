"""One fault in SHERIFS, one figure per step (trial, not used): A budget, B Mmax and bins, C target share, D one increment,
E the draws replayed, F the result. Numbers of the step-1 run where a run is needed."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).parent))
import toy
from psha9.crustal import faults as F

OUT = Path(__file__).parent
MU, L, Z, SR, B, DSR = toy.MU, toy.L, toy.Z, toy.SR, toy.B, toy.DSR
A = L * 1e3 * Z * 1e3
MO = MU * A * SR * 1e-3
dsr = DSR * 1e-3
NINC = int(round(SR / DSR))
m0 = lambda m: 10 ** (1.5 * np.asarray(m) + 9.1)
m = np.round(np.arange(6.0, 7.2 + 1e-9, 0.1), 1)
p = 10 ** (-B * m) * m0(m)
p /= p.sum()
d = m0(m) / (MU * A)
buy = dsr / d
cg, rg = F.mfd("al2", B, 7.2, MO / toy.K0)
TXT = dict(fontsize=10, va="top")


def save(fig, name):
    fig.savefig(OUT / name, dpi=130)
    plt.close(fig)


# A: the fault and its budget
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.6), layout="constrained", width_ratios=[1.1, 1])
a1.add_patch(Rectangle((0, 0), L, Z, fc="#d9c7a0", ec="k"))
a1.annotate("", (0, Z + 2), (L, Z + 2), arrowprops=dict(arrowstyle="<->"))
a1.text(L / 2, Z + 3, f"L = {L:g} km", ha="center")
a1.annotate("", (L + 4, 0), (L + 4, Z), arrowprops=dict(arrowstyle="<->"))
a1.text(L + 6, Z / 2, f"W = {Z:g} km", va="center")
a1.text(L / 2, -4, f"area A = L W = {A / 1e6:.0f} km²      slip rate s = {SR:g} mm/yr      rigidity μ = 30 GPa", ha="center", va="top", fontsize=11)
a1.set_xlim(-5, L + 25)
a1.set_ylim(-12, Z + 8)
a1.axis("off")
a1.set_title("A1. The fault: one plane, one slip rate", loc="left")
a2.axis("off")
a2.set_title("A2. The slip rate becomes a budget of increments", loc="left")
for i in range(30):
    a2.add_patch(Rectangle((i * 0.1, 0.55), 0.095, 0.25, fc="C0", ec="white"))
a2.annotate("", (0, 0.5), (3, 0.5), arrowprops=dict(arrowstyle="<->"))
a2.text(1.5, 0.42, f"s = {SR:g} mm/yr  =  {NINC} increments of dsr = {DSR:g} mm/yr (each block drawn = 100 increments)", ha="center", **TXT)
a2.text(0, 0.3, f"moment rate of the fault:  μ A s = {MO:.3g} N m/yr\nmoment rate of one increment:  μ A dsr = {MU * A * dsr:.3g} N m/yr\n"
                f"SHERIFS hands out the {NINC} increments one by one;\nevery increment becomes earthquakes of one magnitude.", **TXT)
a2.set_xlim(-0.1, 3.2)
a2.set_ylim(0, 1)
save(fig, "one_fault_A_budget.png")

# B: Mmax and the bins
fig, (b1, b2) = plt.subplots(1, 2, figsize=(13, 4.6), layout="constrained")
ar = np.logspace(8, 10.5, 200)
lo = 2 / 3 * (5.69 + 1.5 * np.log10(ar)) - 6.07
hi = 2 / 3 * (6.47 + 1.5 * np.log10(ar)) - 6.07
mid = (lo + hi) / 2
b1.fill_between(ar / 1e6, lo, hi, color="C0", alpha=0.2, label="Leonard 2010 strike-slip, area form: band of the constant")
b1.plot(ar / 1e6, mid, color="C0", label="mean (SHERIFS sample 1)")
mx = 2 / 3 * ((5.69 + 6.47) / 2 + 1.5 * np.log10(A)) - 6.07
b1.plot([A / 1e6], [mx], "o", color="C3", ms=8)
b1.annotate(f"A = {A / 1e6:.0f} km² → Mw {mx:.2f} → rounded to the bin 7.2", (A / 1e6, mx), (300, 7.6), arrowprops=dict(arrowstyle="->"), fontsize=10)
b1.set_xscale("log")
b1.set_xlabel("rupture area, km²")
b1.set_ylabel("Mw")
b1.grid(alpha=0.3)
b1.legend(fontsize=8, loc="lower right")
b1.set_title("B1. Mmax of the fault from its area (Leonard 2010, strike-slip)", loc="left", fontsize=10)
b1.text(120, 8.4, r"$M = \frac{2}{3}\,(c + 1.5\log_{10}A\,[\mathrm{m}^2]) - 6.07$,  $c$ = 5.69 to 6.47", fontsize=10)
b2.axis("off")
for i, mi in enumerate(m):
    b2.add_patch(Rectangle((i, 0.4), 0.96, 0.3, fc="#cfe3f5", ec="k"))
    b2.text(i + 0.48, 0.55, f"{mi:.1f}", ha="center", va="center", fontsize=9)
b2.text(0, 0.9, f"Mmin = 6.0 (our fault Mmin)  …  Mmax = 7.2:  {len(m)} bins of 0.1", **TXT)
b2.text(0, 0.3, "A single fault can host every bin from Mmin to its Mmax:\nevery increment, whatever the bin drawn, is a rupture of this one fault.\n"
                "(With two faults, a bin above the single-fault Mmax can only be hosted by the two-fault rupture.)", **TXT)
b2.set_xlim(-0.3, len(m) + 0.3)
b2.set_ylim(0, 1)
b2.set_title("B2. The magnitude bins the fault must fill", loc="left")
save(fig, "one_fault_B_mmax.png")

# C: the target share
fig, (c1, c2, c3) = plt.subplots(1, 3, figsize=(15, 4.4), layout="constrained")
q = 10 ** (-B * m)
q /= q.sum()
c1.bar(m, q, width=0.08, color="C0")
c1.set_title(f"C1. The shape asked for: GR with b = {B:g}\nshare of the events per bin, $\\propto 10^{{-bM}}$", loc="left", fontsize=10)
c1.set_ylabel("share of events")
c2.bar(m, m0(m), width=0.08, color="C1")
c2.set_yscale("log")
c2.set_title("C2. The moment of one event per bin\n$M_0 = 10^{1.5 M + 9.1}$ N m (SHERIFS's constant)", loc="left", fontsize=10)
c2.set_ylabel("N m")
c3.bar(m, p, width=0.08, color="C2")
c3.set_title("C3. Their product, normalized: the share of the MOMENT per bin\n= the probability SHERIFS draws that bin for the next increment", loc="left", fontsize=10)
c3.set_ylabel("share of moment = draw probability $p_i$")
for ax in (c1, c2, c3):
    ax.set_xlabel("Mw")
    ax.grid(alpha=0.3, axis="y")
c3.text(6.0, p.max() * 0.95, f"Mw 6.0: {100 * p[0]:.1f} %\nMw 7.2: {100 * p[-1]:.1f} %\n(GR has more small events,\nbut the big ones carry the moment)", fontsize=9, va="top")
save(fig, "one_fault_C_target.png")

# D: one increment
fig, (d1, d2) = plt.subplots(1, 2, figsize=(13, 4.6), layout="constrained")
d1.bar(m, 100 * d, width=0.08, color="C1")
d1.set_yscale("log")
d1.set_ylabel("slip of one event over the whole fault, cm")
d1.set_xlabel("Mw")
d1.grid(alpha=0.3, axis="y")
d1.set_title("D1. Every event is a rupture of the whole fault area A,\nso one event of magnitude M slips $d = M_0(M) / (\\mu A)$ on all of A", loc="left", fontsize=10)
for mi, di in ((6.0, d[0]), (6.6, d[6]), (7.2, d[-1])):
    d1.text(mi, 100 * di * 1.3, f"{100 * di:.0f} cm" if di < 1 else f"{di:.2f} m", ha="center", fontsize=9)
d2.bar(m, buy, width=0.08, color="C2")
d2.set_yscale("log")
d2.set_ylabel("events per year bought by one increment")
d2.set_xlabel("Mw")
d2.grid(alpha=0.3, axis="y")
d2.set_title("D2. One increment is dsr = 0.001 mm/yr of slip; divided by the slip of one event\nit buys  dsr / d  events per year of that magnitude", loc="left", fontsize=10)
d2.text(0.98, 0.97, f"Mw 6.0: one increment = {buy[0]:.1e} events/yr (one Mw 6 every {1 / buy[0]:.0f} yr)\n"
                    f"Mw 7.2: one increment = {buy[-1]:.1e} events/yr (one Mw 7.2 every {1 / buy[-1] / 1e6:.1f} million yr)",
        fontsize=9, va="top", ha="right", transform=d2.transAxes, bbox=dict(fc="white", ec="0.7"))
save(fig, "one_fault_D_increment.png")

# E: the draws, replayed, and the run
s = toy.model(1)
run = toy.sherifs("step1_1f_none", s, "none", [])
n_run = run["flt"][0]
k_run = n_run / buy
rng = np.random.default_rng(1)
draws = rng.choice(len(m), NINC, p=p)
snaps = [30, 300, 3000]
fig, axs = plt.subplots(2, 4, figsize=(17, 7.5), layout="constrained", sharex=True)
for j, nd in enumerate(snaps):
    k = np.bincount(draws[:nd], minlength=len(m))
    axs[0, j].bar(m, k, width=0.08, color="C0")
    axs[0, j].set_title(f"after {nd} of {NINC} increments\n(replay of the draw with $p_i$)", fontsize=10)
    axs[1, j].bar(m, k * buy, width=0.08, color="C3")
    axs[1, j].plot(cg, rg, "-", color="0.6", lw=3, alpha=0.6, label="truncated GR, full budget")
    axs[1, j].set_yscale("log")
    axs[1, j].set_ylim(1e-6, 1e-2)
axs[0, 3].bar(m, k_run, width=0.08, color="C0")
axs[0, 3].plot(m, NINC * p, "ko", ms=3, label="$3000\\,p_i$")
axs[0, 3].legend(fontsize=8)
axs[0, 3].set_title("the SHERIFS run itself\n(its increments per bin, from its rates)", fontsize=10)
axs[1, 3].bar(m, n_run, width=0.08, color="C3")
axs[1, 3].plot(cg, rg, "-", color="0.6", lw=3, alpha=0.6, label="truncated GR, full budget")
axs[1, 3].set_yscale("log")
axs[1, 3].set_ylim(1e-6, 1e-2)
axs[1, 3].legend(fontsize=8)
axs[0, 0].set_ylabel("increments received, $k_i$")
axs[1, 0].set_ylabel("rate per bin = $k_i$ x (events per increment)")
for ax in axs[1]:
    ax.set_xlabel("Mw")
for ax in axs.ravel():
    ax.grid(alpha=0.3, axis="y")
fig.suptitle("E. Handing out the increments: each draw picks a bin with probability $p_i$ and adds dsr/d events per year to it", x=0.01, ha="left")
save(fig, "one_fault_E_draws.png")

# F: the result
fig, (f1, f2) = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained")
f1.plot(cg, rg, "-", color="0.6", lw=4, alpha=0.6, label="truncated GR at the full moment (Anderson & Luco 2)")
f1.plot(m, n_run, "o-", color="C3", ms=4, label="SHERIFS, one fault, no background")
f1.set_yscale("log")
f1.set_ylabel("rate per 0.1 bin, per yr")
f2.plot(cg, np.cumsum(rg[::-1])[::-1], "-", color="0.6", lw=4, alpha=0.6)
f2.plot(m, np.cumsum(n_run[::-1])[::-1], "o-", color="C3", ms=4)
f2.set_yscale("log")
f2.set_ylabel("N(>= M) per yr")
for ax in (f1, f2):
    ax.set_xlabel("Mw")
    ax.grid(alpha=0.3)
f1.legend(fontsize=9)
f1.set_title(r"F1. $n_i = k_i \cdot \mathrm{dsr}/d_i$ with $k_i \propto 10^{-bM_i} M_0$ and $1/d_i \propto 1/M_0$: the moment cancels, $n_i \propto 10^{-bM_i}$", loc="left", fontsize=10)
f2.set_title(f"F2. Moment check: Σ k_i μ A dsr = {k_run.sum() * MU * A * dsr:.3g} = μ A s;  slip left 0 %", loc="left", fontsize=10)
save(fig, "one_fault_F_result.png")
print("done; increments in the run:", k_run.sum().round(), " N(>=6):", n_run.sum().round(5))
