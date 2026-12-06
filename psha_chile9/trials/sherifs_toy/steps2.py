"""One fault with the share table BG_1, one figure per step (trial, not used): G the table, H the draw probability,
I the run's increments and fault rates, J fault + SHERIFS background. Numbers of the step-2 run."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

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
TM, TR = toy.R_M[:-1], toy.BG["BG_1"]
R = np.interp(m, TM, TR)
p0 = 10 ** (-B * m) * m0(m)
p0 /= p0.sum()
p1 = 10 ** (-B * m) * m0(m) * R
p1 /= p1.sum()
d = m0(m) / (MU * A)
buy = dsr / d
cg, rg = F.mfd("al2", B, 7.2, MO / toy.K0)
s = toy.model(1)
run = toy.sherifs("step2_1f_BG_1", s, "BG_1", [])
n = run["flt"][0]
bg = run["bg"]
k = n / buy
cum = lambda x: np.cumsum(x[::-1])[::-1]


def save(fig, name):
    fig.savefig(OUT / name, dpi=130)
    plt.close(fig)


# G: the table
fig, (g1, g2) = plt.subplots(1, 2, figsize=(13, 4.6), layout="constrained", width_ratios=[1, 1.2])
g1.axis("off")
g1.set_title("G1. The share table BG_1, as given to SHERIFS (file bg_seismicity.txt)", loc="left")
rows = [["Mw"] + [f"{x:g}" for x in TM], ["on faults, R"] + [f"{x:g}" for x in TR], ["background, 1 − R"] + [f"{1 - x:.3g}" for x in TR]]
tb = g1.table(cellText=rows, loc="center right", cellLoc="center", colWidths=[0.2] + [0.075] * 9)
tb.auto_set_font_size(False)
tb.set_fontsize(9)
tb.scale(1, 1.8)
g1.text(0, 0.18, "Set by the user, not fitted: these are the values of the SHERIFS example, carried into psha_chile8 (BG_1) and cr-13.\n"
                 "The paper calls it a working hypothesis to check afterwards against the local catalogue (chartier_2019 p. 1680).", fontsize=9.5, va="top", transform=g1.transAxes)
g2.plot(TM, TR, "o-", color="C0", label="table values")
g2.plot(m, R, "s", color="C3", ms=4, label="interpolated at our bins 6.0 … 7.2")
g2.axvspan(6.0, 7.2, color="0.9", zorder=0)
g2.set_xlabel("Mw")
g2.set_ylabel("R(M): share of the earthquakes of that magnitude on the faults")
g2.set_ylim(0, 1.05)
g2.grid(alpha=0.3)
g2.legend(fontsize=9, loc="lower right")
g2.set_title("G2. R(M) interpolated linearly between the table magnitudes\nat Mw 6.0 the faults keep 40 %, at 7.2 they keep 83 %", loc="left", fontsize=10)
save(fig, "one_fault_G_table.png")

# H: draw probability with R
fig, (h1, h2) = plt.subplots(1, 2, figsize=(13, 4.6), layout="constrained")
w = 0.038
h1.bar(m - w / 2, p0, width=w, color="C2", label="no background: $p_i \\propto 10^{-bM_i} M_0(M_i)$")
h1.bar(m + w / 2, p1, width=w, color="C4", label="with the table: $p_i \\propto 10^{-bM_i} M_0(M_i)\\, R(M_i)$")
h1.set_ylabel("draw probability $p_i$ (share of the fault moment)")
h1.legend(fontsize=9)
h1.set_title("H1. The GR shape is multiplied by R(M) before it becomes the draw probability:\nthe low bins lose weight, the high bins gain", loc="left", fontsize=10)
h2.bar(m, p1 / p0, width=0.08, color="C4")
h2.axhline(1, color="k", lw=0.8)
h2.set_ylabel("ratio of the two probabilities")
h2.set_title("H2. Ratio with / without the table: the same as R(M) up to a constant\n(Mw 6.0 drawn 0.65 times as often, Mw 7.2 1.3 times)", loc="left", fontsize=10)
for ax in (h1, h2):
    ax.set_xlabel("Mw")
    ax.grid(alpha=0.3, axis="y")
save(fig, "one_fault_H_probability.png")

# I: the run
fig, (i1, i2) = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained")
i1.bar(m, k, width=0.08, color="C0", label=f"increments per bin in the step-2 run ({k.sum():.0f})")
i1.plot(m, NINC * p1, "ko", ms=4, label="$3000\\,p_i$ with the table")
i1.plot(m, NINC * p0, "o", mfc="none", mec="C2", ms=5, label="$3000\\,p_i$ without (step 1)")
i1.set_ylabel("slip increments")
i1.legend(fontsize=8.5)
i1.set_title("I1. The run hands out the same 3000 increments, now by the new shares", loc="left", fontsize=10)
i2.plot(cg, rg, "-", color="0.6", lw=4, alpha=0.6, label="truncated GR at the full moment")
i2.plot(m, n, "o-", color="C3", ms=4, label="SHERIFS fault rate with the table: $k_i \\cdot$ dsr / $d_i$")
i2.plot(m, n[0] / R[0] * R * 10 ** (-B * (m - 6.0)), "--", color="k", lw=1, label="a GR times R(M) (same start)")
i2.set_yscale("log")
i2.set_ylabel("rate per 0.1 bin, per yr")
i2.legend(fontsize=8.5)
i2.set_title("I2. Fault rate = increments x what each buys: a GR bent by R(M)\n(lower at Mw 6, where the fault keeps 40 %, higher at the top)", loc="left", fontsize=10)
for ax in (i1, i2):
    ax.set_xlabel("Mw")
    ax.grid(alpha=0.3)
save(fig, "one_fault_I_run.png")

# J: the background
fig, (j1, j2) = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained")
for ax, f, yl in ((j1, lambda x: x, "rate per 0.1 bin, per yr"), (j2, cum, "N(>= M) per yr")):
    ax.plot(cg, f(rg), "-", color="0.6", lw=4, alpha=0.6, label="truncated GR at the fault's moment")
    ax.plot(m, f(n), "o-", color="C3", ms=4, label="fault (what cr-13 keeps)")
    ax.plot(m, f(bg), "s--", color="C0", ms=4, label="SHERIFS background = fault x (1 − R) / R")
    ax.plot(m, f(n + bg), "-", color="C2", lw=2, label="fault + background")
    ax.set_yscale("log")
    ax.set_ylabel(yl)
    ax.set_xlabel("Mw")
    ax.grid(alpha=0.3)
j1.legend(fontsize=8.5)
mb = (bg * m0(m)).sum()
mf = (n * m0(m)).sum()
j1.set_title("J1. SHERIFS builds a background from the fault rates, bin by bin,\nso that fault + background is a GR again", loc="left", fontsize=10)
j2.set_title("J2. The same, cumulative", loc="left", fontsize=10)
j2.text(0.02, 0.03, f"moment: fault {mf:.3g} N m/yr (= μ A s); background {mb:.3g} on top ({mb / mf:.2f} of the fault's)\n"
                    f"N(>=6): fault {n.sum():.4f}, background {bg.sum():.4f}, sum {n.sum() + bg.sum():.4f}; truncated GR {rg.sum():.4f}",
        fontsize=9, transform=j2.transAxes, va="bottom", bbox=dict(fc="white", ec="0.7"))
save(fig, "one_fault_J_background.png")
print(f"R at bins: {np.round(R, 2)}\nincrements: {np.round(k).astype(int)}\nfault N6 {n.sum():.4f}  bg {bg.sum():.4f}  moment bg/fault {mb / mf:.2f}")
