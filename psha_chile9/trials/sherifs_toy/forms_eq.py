"""One row per single-fault form: the equations next to its incremental and cumulative MFD on the toy fault (trial, not used)."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from psha9.crustal import faults as F

OUT = Path(__file__).parent
MU, L, Z, SR, B, MX = 30e9, 100.0, 15.0, 3.0, 1.0, 7.2
MO = MU * L * 1e3 * Z * 1e3 * SR * 1e-3
ROWS = [
    ("al2", "Truncated GR\n(Anderson & Luco 2)",
     r"$n(M) = K\beta\, e^{\beta d} \propto 10^{-bM}$",
     r"$N(\geq M) = K\,(e^{\beta d} - 1)$"),
    ("al1", "Anderson & Luco 1\n(GR with a step at Mmax)",
     r"$n(M) = K\beta\, e^{\beta d} + K\,\delta(M - M_{max})$",
     r"$N(\geq M) = K\, e^{\beta d}$"),
    ("al3", "Anderson & Luco 3\n(GR tapered to zero at Mmax)",
     r"$n(M) = K\beta\,(e^{\beta d} - 1)$",
     r"$N(\geq M) = K\,(e^{\beta d} - 1 - \beta d)$"),
    ("yc", "Youngs & Coppersmith 1985\n(characteristic box)",
     r"$n(M) = K e^{-\beta M}$ for $M < M_{max}-0.5$" "\n" r"$n(M) = K e^{-\beta (M_{max}-1.5)}$ in the box",
     r"$N(\geq M) = \frac{K}{\beta}\,(e^{-\beta M} - e^{-\beta (M_{max}-0.5)}) + 0.5\,K e^{-\beta (M_{max}-1.5)}$" "\n"
     r"$N(\geq M) = K e^{-\beta (M_{max}-1.5)}\,(M_{max} - M)$ in the box"),
    ("tap", "Tapered GR (Kagan 2002)\ncorner at Mmax, tail 0.5 above",
     r"$n_i = N(\geq M_i - 0.05) - N(\geq M_i + 0.05)$",
     r"$N(\geq M) = K\,10^{-b(M-M_{min})}\exp\!\left(\frac{M_0(M_{min}) - M_0(M)}{M_0(M_{max})}\right)$"),
    ("u2", "UCERF2 Type-B form (WGCEP 2008)\nGaussian on Mmax with 0.67 of the moment, GR with 0.33",
     r"$n(M) = r\,\frac{g(M)}{\sum g M_0} + (1-r)\,\frac{10^{-bM}}{\sum 10^{-bM} M_0}$" "\n"
     r"$g(M) = \exp\!\left[-\frac{1}{2}\left(\frac{M - M_{max}}{\sigma}\right)^2\right]$ for $|M - M_{max}| \leq 2\sigma$;  $r=0.67$, $\sigma=0.12$",
     r"$N(\geq M_i) = \sum_{j \geq i} n_j$"),
]


def cum(r):
    return np.cumsum(r[::-1])[::-1]


cg, rg = F.mfd("al2", B, MX, MO)
fig, axs = plt.subplots(len(ROWS), 3, figsize=(16, 3.1 * len(ROWS)), layout="constrained", width_ratios=[1.0, 1.1, 1.1])
for (k, name, eqi, eqc), (a0, a1, a2) in zip(ROWS, axs):
    c, r = F.mfd(k, B, MX, MO)
    a0.axis("off")
    a0.text(0.0, 0.5, name, fontsize=12, va="center", weight="bold", transform=a0.transAxes)
    for ax, y, yg, eq, yl in ((a1, r, rg, eqi, "IMFD: rate per 0.1 bin, per yr"), (a2, cum(r), cum(rg), eqc, "CMFD: N(>= M) per yr")):
        if k != "al2":
            ax.plot(cg, yg, "-", color="0.75", lw=3, label="truncated GR, same moment")
        ax.plot(c, y, "-", color="C3", lw=1.8, label=name.split("\n")[0])
        ax.set_yscale("log")
        ax.set_ylim(2e-5, 3e-2)
        ax.set_xlim(5.95, 7.75)
        ax.set_ylabel(yl, fontsize=9)
        ax.grid(alpha=0.3)
        ax.set_title(eq, fontsize=10.5, loc="left")
        ax.legend(fontsize=8, loc="lower left")
    a2.set_xlabel("Mw")
    a1.set_xlabel("Mw")
fig.suptitle(f"Single-fault forms on the toy fault, Mmax {MX}, b {B:g}, moment rate {MO:.2e} N m/yr for every form.  "
             r"$\beta = b\ln 10$,  $d = M_{max} - M$,  $K$ from  $\sum_i n_i M_0(M_i) = \mu A s$,  $M_0 = 10^{1.5 M + 9.05}$",
             x=0.01, ha="left", fontsize=11)
fig.savefig(OUT / "forms_eq.png", dpi=130)
