"""How SHERIFS turns the slip of one fault into an MFD, with the numbers of the step-1 run (trial, not used)."""
import sys
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import toy
from psha9.crustal import faults as F

OUT = Path(__file__).parent
MU, A = toy.MU, toy.L * 1e3 * toy.Z * 1e3
s = toy.model(1)
r = toy.sherifs("step1_1f_none", s, "none", [])
m, n = r["mags"], r["flt"][0]
M0 = 10 ** (1.5 * m + 9.1)
dsr = toy.DSR * 1e-3
d = M0 / (MU * A)
buy = dsr / d
k = n / buy
beta = toy.B * np.log(10)
p = 10 ** (-toy.B * m) * M0
p /= p.sum()
K = k.sum()

fig, axs = plt.subplots(2, 2, figsize=(13, 9), layout="constrained")
a, b_, c, e = axs.ravel()
a.bar(m, k, width=0.08, color="C0", label=f"increments the run put in each bin ({K:.0f} in all)")
a.plot(m, K * p, "o", color="k", ms=4, label=r"target share: $3000 \cdot p_i$,  $p_i \propto 10^{-b M_i}\, M_0(M_i)$")
a.set_ylabel("slip increments of 0.001 mm/yr")
a.set_title("1. The budget is split between the bins by the target share\n(3 mm/yr = 3000 increments; the share grows with M because it is a share of moment)", fontsize=10, loc="left")
a.legend(fontsize=8)
b_.semilogy(m, d, "s-", color="C1", ms=4)
b_.set_ylabel("slip per event d = M0 / (mu A), m")
b2 = b_.twinx()
b2.semilogy(m, buy, "o-", color="C2", ms=4)
b2.set_ylabel("events per yr bought by one increment, dsr / d", color="C2")
b_.set_title("2. What one increment buys: every rupture is the whole fault area A,\n"
             f"so an Mw 6 is {100 * d[0]:.1f} cm of slip on A and an Mw {m[-1]:.1f} is {d[-1]:.2f} m", fontsize=10, loc="left")
c.semilogy(m, n, "o-", color="C3", ms=4, label=r"SHERIFS rate $n_i = k_i \cdot$ dsr / $d_i$")
cc, rr = F.mfd("al2", toy.B, m[-1], MU * A * toy.SR * 1e-3 / toy.K0)
c.semilogy(cc, rr, "-", color="0.6", lw=3, alpha=0.6, label="truncated GR at the full moment")
c.set_ylabel("rate per 0.1 bin, per yr")
c.set_title(f"3. Rate = increments x what each buys\nmoment check: sum k_i dsr mu A = {K * dsr * MU * A:.3g} N m/yr = mu A s = {MU * A * toy.SR * 1e-3:.3g}",
            fontsize=10, loc="left")
c.legend(fontsize=8)
for ax in (a, b_, c):
    ax.set_xlabel("Mw")
    ax.grid(alpha=0.3)
img = mpimg.imread(OUT / "sherifs/step1_1f_none/ssm/log_b_0/Log_target_fit_1.png")
e.imshow(img)
e.axis("off")
e.set_title("4. SHERIFS's own progress plot of this run: the MFD after 1, 25, 50, 75, 90 %\nof the increments (light to dark grey), final in red, target shape dotted blue", fontsize=10, loc="left")
fig.suptitle("One fault, no background: how SHERIFS distributes the slip into the MFD (step-1 run, 100 x 15 km, 3 mm/yr, b 1, Mmax 7.2)", x=0.01, ha="left")
fig.savefig(OUT / "schematic1.png", dpi=140)
print("bin  increments  target  slip/event m  events per increment  rate")
for mi, ki, pi, di, bi, ni in zip(m, k, K * p, d, buy, n):
    print(f"{mi:.1f}  {ki:7.0f}  {pi:7.0f}   {di:8.3f}     {bi:.2e}        {ni:.2e}")
