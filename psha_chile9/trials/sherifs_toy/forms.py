"""The single-fault MFD forms of psha9 on the toy fault (trial, not used): same Mmax, same moment, six shapes."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from psha9.crustal import faults as F

OUT = Path(__file__).parent
MU, L, Z, SR, B, MX = 30e9, 100.0, 15.0, 3.0, 1.0, 7.2
MO = MU * L * 1e3 * Z * 1e3 * SR * 1e-3
FORMS = {"al2": ("truncated GR (Anderson & Luco 2; OpenQuake TruncatedGR)", "C0", "-"),
         "al1": ("Anderson & Luco 1: GR with a step at Mmax (characteristic spike in the last bin)", "C1", "-"),
         "al3": ("Anderson & Luco 3: GR tapered to zero at Mmax", "C2", "-"),
         "yc": ("Youngs & Coppersmith 1985: GR below, flat box 0.5 wide at the top", "C3", "-"),
         "tap": ("tapered GR (Kagan), corner at Mmax", "C4", "--"),
         "u2": ("UCERF2 Type-B: 0.67 of the moment in a Gaussian on Mmax (sigma 0.12, 2 sigma), 0.33 in a GR", "C5", "--")}


def cum(r):
    return np.cumsum(r[::-1])[::-1]


rows = []
fig, axs = plt.subplots(1, 3, figsize=(15, 4.8), layout="constrained")
for k, (lab, col, ls) in FORMS.items():
    c, r = F.mfd(k, B, MX, MO)
    mo = r * F.m0(c)
    axs[0].plot(c, r, ls, color=col, lw=1.6, label=lab)
    axs[1].plot(c, cum(r), ls, color=col, lw=1.6)
    axs[2].plot(c, mo / mo.sum(), ls, color=col, lw=1.6)
    n7 = cum(r)[np.argmin(abs(c - 7.0))]
    rows.append((k, cum(r)[0], n7, mo[c >= 6.95].sum() / mo.sum(), 1 / cum(r)[0], 1 / n7, c[-1]))
for ax, yl in zip(axs, ("incremental rate per yr (0.1 bins)", "cumulative rate N(>= M) per yr", "share of the moment rate per bin")):
    ax.set_xlabel("Mw")
    ax.set_ylabel(yl)
    ax.grid(alpha=0.3)
axs[0].set_yscale("log")
axs[1].set_yscale("log")
axs[0].legend(fontsize=7.5, loc="lower left")
fig.suptitle(f"Single-fault forms on the toy fault: {L:g} x {Z:g} km, {SR:g} mm/yr, mu 30 GPa -> moment rate {MO:.2e} N m/yr; "
             f"Mmax {MX} for all, b {B:g}; every form carries the whole moment rate", x=0.01, ha="left", fontsize=10)
fig.savefig(OUT / "forms.png", dpi=150)
print(f"Leonard 2014 (psha9 single-fault branches) would give Mmax {F.leonard(L * Z, 0.0):.2f} for the same fault; Le2010 in SHERIFS gives 7.2")
print("form   N(>=6)   N(>=7)   moment share Mw>=7   yrs per Mw>=6   yrs per Mw>=7   last bin")
for k, n6, n7, sh, t6, t7, top in rows:
    print(f"{k:5s}  {n6:.4f}   {n7:.4f}   {sh:.2f}                 {t6:6.0f}        {t7:6.0f}      {top:.1f}")
