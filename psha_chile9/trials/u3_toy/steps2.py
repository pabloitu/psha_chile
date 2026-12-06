"""One fault in the inversion form, step D (trial, not used): the MFD rows added to the slip rows, the target the
truncated GR at the full moment of the fault; both sets of rows normalized (slip rows by the slip rate, MFD rows by the
target) with the same weight."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import toy
from psha9.crustal import faults as F

OUT = Path(__file__).parent
n, SR, S, M, m, gr, order, rups, mw = toy.n, toy.SR, toy.S, toy.M, toy.m, toy.gr, toy.order, toy.rups, toy.mw
TXT = dict(fontsize=9.5, va="top")
ok = gr > 0
G = np.vstack([S / SR, M[ok] / gr[ok][:, None]])
d = np.r_[np.ones(n), np.ones(ok.sum())]
x = toy.solve(G, d)
rate = toy.by_bin(x)
x0 = toy.solve(S, np.full(n, SR))
rate0 = toy.by_bin(x0)
rel = S @ x
empty = [f"{v:.1f}" for v in m[(gr > 0) & (rate == 0)]]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained")
a1.plot(m, gr, "-", color="0.6", lw=4, alpha=0.6, label="the target: truncated GR at the full moment (b 1, Mmax 7.2)")
a1.plot(m, np.where(rate0 > 0, rate0, np.nan), "o:", color="C3", ms=4, alpha=0.5, label="step C: slip rows alone")
a1.plot(m, np.where(rate > 0, rate, np.nan), "o-", color="k", ms=5, label="step D: slip rows + MFD rows")
a1.set_yscale("log")
a1.set_ylim(1e-5, 1e-1)
a1.set_xlabel("Mw")
a1.set_ylabel("rate per 0.1 bin, per yr")
a1.grid(alpha=0.3)
a1.legend(fontsize=8, loc="lower left")
a1.set_title("D: one more equation per magnitude bin: the rates in the bin add up to the GR there", loc="left", fontsize=10)
a1.text(0.02, 0.98, f"{n} slip rows + {int(ok.sum())} MFD rows, {len(rups)} unknowns\n"
        f"N(>= 6) {x.sum():.4f} per yr (GR {gr.sum():.4f}); bins {', '.join(empty)} stay empty (no rupture that small)\n"
        f"slip met: {rel.min():.2f}–{rel.max():.2f} mm/yr of {SR:g}; moment released {float((x * F.m0(mw)).sum()) / toy.MO:.2f} of the budget\n"
        f"ratio to the GR, bins 6.2–7.2: {np.min(rate[ok & (rate > 0)] / gr[ok & (rate > 0)]):.2f}–{np.max(rate[ok & (rate > 0)] / gr[ok & (rate > 0)]):.2f}",
        transform=a1.transAxes, **TXT)
a2.bar(np.arange(len(rups)), x[order], color="k", width=1.0)
a2.set_xlabel("rupture (sorted by length: 2 subsections at the left, the whole fault at the right)")
a2.set_ylabel("rate, per yr")
a2.set_title(f"rate per rupture: {int((x > 1e-12).sum())} of {len(rups)} carry a rate", loc="left", fontsize=10)
a2.grid(alpha=0.3, axis="y")
fig.suptitle("Step D: add the GR demand. Slip rows and MFD rows together: the shape is the GR, the slip adds up, the single ruptures are still one corner of the set", x=0.01, ha="left", fontsize=11)
fig.savefig(OUT / "one_fault_D_mfd_rows.png", dpi=130)
print(f"N6 {x.sum():.4f} GR {gr.sum():.4f}; slip met {rel.min():.3f}-{rel.max():.3f}; moment {float((x * F.m0(mw)).sum()) / toy.MO:.3f}; empty {empty}; carriers {int((x > 1e-12).sum())}")
print("ratio per bin", np.round(np.where(gr > 0, rate / np.where(gr > 0, gr, 1), np.nan), 3))
