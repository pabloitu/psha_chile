"""How SHERIFS turns slip rates into fault MFDs, told in numbered figures (FIG, for Pablo's own reference): one fault
from its budget to its MFD, the on-fault share table and the SHERIFS background, two faults linked, the target rule
and the slip written off, the table against R = 1, and the single-fault forms SHERIFS is compared with. Numbers from
the toy runs of trials/sherifs_toy (read only, SHERIFS not rerun); the draw replay is numpy with the same
probabilities. Writes figures/out/crustal/sherifs_explanation/NN_name.png and .pdf."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from matplotlib.ticker import MultipleLocator
from matplotlib.transforms import blended_transform_factory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "trials" / "sherifs_toy"))
import steps4
import toy
from style import BOX, box

from psha9.common import plots as P
from psha9.crustal import faults as F

OUT = "crustal/sherifs_explanation"
OR, OL, OD, OF = "#d95f02", "#fdae6b", "#a63603", "#fee6ce"
F1, F2 = P.SERIES[0], P.SERIES[2]
GR = dict(color="0.25", ls=(0, (3, 2)), lw=0.9)
NMS = "0.72"
MU, L, Z, SR, B, DSR, K0 = toy.MU, toy.L, toy.Z, toy.SR, toy.B, toy.DSR, toy.K0
A = L * 1e3 * Z * 1e3
MO = MU * A * SR * 1e-3
dsr = DSR * 1e-3
NI = int(round(SR / DSR))
MW = r"$M_\mathrm{w}$"
m0 = lambda m: 10 ** (1.5 * np.asarray(m) + 9.1)
cum = lambda x: np.cumsum(x[::-1])[::-1]
nan = lambda y: np.where(np.asarray(y) > 0, y, np.nan)
sci = lambda x: "${:.2f} \\times 10^{{{}}}$".format(x / 10 ** np.floor(np.log10(x)), int(np.floor(np.log10(x))))
m = np.round(np.arange(6.0, 7.2 + 1e-9, 0.1), 1)
d = m0(m) / (MU * A)
buy = dsr / d
p = 10 ** (-B * m) * m0(m)
p /= p.sum()
cg, rg = F.mfd("al2", B, 7.2, MO / K0)
TM, TR = toy.R_M[:-1], toy.BG["BG_1"]
R = np.interp(m, TM, TR)

r1 = toy.sherifs("step1_1f_none", toy.model(1), "none", [])
r2 = toy.sherifs("step2_1f_BG_1", toy.model(1), "BG_1", [])
rk = toy.sherifs("step6_2f_BG_1_unlinked", toy.model(2), "BG_1", [])
rl = toy.sherifs("step5_2f_BG_1", toy.model(2), "BG_1", [[0, 1]])
sm, sn = steps4.model([100.0, 30.0], [3.0, 3.0]), steps4.model([100.0, 30.0], [3.0, 10.0])
rm = toy.sherifs("step7_unequal_M", sm, "BG_1", [[0, 1]])
rn = toy.sherifs("step8_unequal_N", sn, "BG_1", [[0, 1]])
r9 = toy.sherifs("step9_unequal_M_none", sm, "none", [[0, 1]])
rep = {k: steps4.sliprep(k) for k in ("step6_2f_BG_1_unlinked", "step5_2f_BG_1", "step7_unequal_M", "step8_unequal_N", "step9_unequal_M_none")}
P.apply()


def note(ax, s, x=0.03, y=0.04, ha="left", va="bottom", **kw):
    return ax.text(x, y, s, transform=ax.transAxes, ha=ha, va=va, fontsize=5.8, linespacing=1.35, **kw)


def budget(ax, runs, ticks, groups):
    """Stacked increments per fault and run: own rupture (fault colour), the two-fault rupture, written off."""
    x = np.arange(len(runs))
    top = max(sum(rep[k][str(i)].values()) for k, i in runs)
    for j, (k, i) in enumerate(runs):
        v = [rep[k][str(i)].get(str(i), 0), rep[k][str(i)].get("2", 0), rep[k][str(i)].get("NMS", 0)]
        y0 = 0
        for vi, c in zip(v, ((F1, F2)[i], OL, NMS)):
            ax.bar(x[j], vi, 0.7, bottom=y0, color=c, lw=0)
            if vi > 0.06 * top:
                ax.text(x[j], y0 + vi / 2, f"{vi:.0f}", ha="center", va="center", fontsize=5.5, color="white" if c in (F1, F2) else "k")
            y0 += vi
    ax.set_xticks(x, ticks, fontsize=5.8)
    tr = blended_transform_factory(ax.transData, ax.transAxes)
    for g, xc in zip(groups, (0.5, 2.5)):
        ax.text(xc, -0.12, g, transform=tr, ha="center", va="top", fontsize=5.8)
    ax.set_ylabel("Slip increments")


# 01 the schematic
fig, ax = plt.subplots(figsize=(6.9, 3.7))
ax.set(xlim=(0, 100), ylim=(0, 68))
ax.axis("off")
W, H = 22.6, 20
BX = [(1, 47, "Inputs", "Faults: area $A$, slip rate $s$, $\\mu$\nScenarios: faults that may\nbreak together\nScaling law, $b$, $M_\\mathrm{min}$, dsr\nOn-fault share $R(M)$", "white"),
      (26, 47, "1  Ruptures and bins", "$M_\\mathrm{max}$ of every fault and\nevery scenario from its area\nBins of 0.1 from $M_\\mathrm{min}$ up\nA scenario hosts only the bins\nits parts cannot host alone", OF),
      (51, 47, "2  Budget", "Each fault: $s$ / dsr increments\n(3 mm/yr / 0.001 = 3000)\nMoment rate $\\Sigma\\,\\mu A s$:\nthe only level that goes in", OF),
      (76, 47, "3  Target shape", "$p_i \\propto 10^{-bM_i}\\,M_0(M_i)\\,R(M_i)$\nthe share of the moment per\nbin = the chance to draw bin $i$\nA shape only, no rate yet", OF),
      (1, 18, "4a  Draw a bin", "with $p_i$; pushed up when\nthe bin is behind its share,\ndown when it is ahead", OL),
      (26, 18, "4b  Draw a rupture", "among those that host the bin\nwith budget on all their faults;\nfaults with much budget left\nare favoured", OL),
      (51, 18, "4c  Spend one increment", "dsr off every fault of it\nslip per event $d = M_0 / (\\mu A_\\mathrm{rup})$\nrate added to the bin: dsr / $d$", OL),
      (76, 18, "4d  Fix the level", "when the top three bins have\nno host left, their mean rate\nsets the target; full bins close;\nslip that fits nowhere is\nwritten off", OL)]
for x, y, t, s, c in BX:
    ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.3,rounding_size=1.2", fc=c, ec=OD if c != "white" else "0.3", lw=0.6))
    ax.text(x + 1.2, y + H - 1.2, t, fontsize=6.6, weight="bold", va="top", color=OD if c != "white" else P.INK)
    ax.text(x + 1.2, y + H - 4.8, s, fontsize=5.7, va="top", linespacing=1.35)
ar = dict(arrowstyle="-|>", mutation_scale=7, lw=0.7, color="0.3")
for x in (23.6, 48.6, 73.6):
    for y in (47, 18):
        ax.add_patch(FancyArrowPatch((x + 0.3, y + H / 2), (x + 2.1, y + H / 2), **ar))
ax.add_patch(FancyArrowPatch((87.3, 46.6), (87.3, 38.4), **ar))
ax.plot([82, 82, 12.3], [17.6, 13.4, 13.4], color=OD, lw=0.7)
ax.add_patch(FancyArrowPatch((12.3, 13.4), (12.3, 17.6), **dict(ar, color=OD)))
ax.text(47, 14.2, "next increment, until the budget is spent or every bin is full", fontsize=5.7, color=OD, ha="center")
ax.add_patch(FancyArrowPatch((93, 17.6), (93, 11.4), **ar))
ax.add_patch(FancyBboxPatch((26, 0.6), 72.6, 10.4, boxstyle="round,pad=0.3,rounding_size=1.2", fc="white", ec="0.3", lw=0.6))
ax.text(27.2, 9.8, "5  Output", fontsize=6.6, weight="bold", va="top")
ax.text(27.2, 6.6, "Rate per 0.1 bin of every fault alone and of every scenario; the share written off per fault;\n"
                   "a background = fault × (1 − $R$) / $R$ per bin (none when $R$ = 1)", fontsize=5.7, va="top", linespacing=1.35)
ax.text(1, 9.6, "Forward: slip in, rates out;\nno inversion, no catalogue.\nThe level of the rates comes\nfrom the budget alone.", fontsize=5.7, va="top", color="0.35", linespacing=1.35)
P.save(fig, OUT, "01_schematic")

# 02 one fault: its budget and its Mmax
fig, (a, b) = plt.subplots(1, 2, figsize=(6.9, 2.3), layout="constrained", width_ratios=[1.25, 1])
a.set(xlim=(-4, 150), ylim=(-42, 27))
a.axis("off")
a.add_patch(Rectangle((0, 5), L, Z, fc=OF, ec=OD, lw=0.7))
a.annotate("", (0, 23), (L, 23), arrowprops=dict(arrowstyle="<->", lw=0.6))
a.text(L / 2, 24, f"$L$ = {L:g} km", ha="center", fontsize=6)
a.annotate("", (L + 3, 5), (L + 3, 5 + Z), arrowprops=dict(arrowstyle="<->", lw=0.6))
a.text(L + 5, 5 + Z / 2, f"$W$ = {Z:g} km", va="center", fontsize=6)
a.text(L / 2, 5 + Z / 2, "One vertical strike-slip fault", ha="center", va="center", fontsize=6, color=OD)
a.text(L + 5, -4, f"$A$ = {A / 1e6:.0f} km²\n$s$ = {SR:g} mm/yr\n$\\mu$ = 30 GPa\n$\\mu A s$ = {sci(MO)}\nN m/yr", fontsize=5.8, va="top", linespacing=1.45)
for i in range(30):
    a.add_patch(Rectangle((i * L / 30, -12), L / 30 * 0.85, 8, fc=OR, ec="none"))
a.text(0, -15, f"The slip rate cut into {NI} increments of\ndsr = {DSR:g} mm/yr (one block = 100).\n"
               f"Each carries $\\mu A$ dsr = {sci(MU * A * dsr)} N m/yr\nand is spent on earthquakes of one magnitude.",
       fontsize=5.8, va="top", linespacing=1.45)
P.darkgrid(b)
ar_ = np.logspace(8, 10.5, 200)
lo, hi = (2 / 3 * (c + 1.5 * np.log10(ar_)) - 6.07 for c in (5.69, 6.47))
b.fill_between(ar_ / 1e6, lo, hi, color=OL, alpha=0.45, lw=0, label="Range of the constant")
b.plot(ar_ / 1e6, (lo + hi) / 2, color=OR, label="Mean, used")
mx = 2 / 3 * (6.08 + 1.5 * np.log10(A)) - 6.07
b.plot(A / 1e6, mx, "o", color=OD, ms=3.5, zorder=5)
b.annotate(f"{A / 1e6:.0f} km² → {mx:.2f} → bin 7.2", (A / 1e6, mx), (2.6e3, 6.45), fontsize=5.8, arrowprops=dict(arrowstyle="-", lw=0.5, color="0.3"))
b.set(xscale="log", xlabel="Rupture area (km²)", ylabel=MW, ylim=(5.7, 8.8))
note(b, "Leonard 2010, strike-slip, on area\n$M = \\frac{2}{3}(c + 1.5 \\log_{10} A) - 6.07$\n13 bins of 0.1 from $M_\\mathrm{min}$ 6.0 to 7.2,\nall hosted by this one fault",
     y=0.96, va="top")
box(b.legend(loc="lower right", fontsize=5.8, **BOX))
P.save(fig, OUT, "02_fault_budget_mmax")

# 03 a draw: which bin, and what one increment buys
fig, axs = plt.subplots(1, 3, figsize=(6.9, 2.1), layout="constrained")
P.darkgrid(axs)
q = 10 ** (-B * m)
q /= q.sum()
axs[0].bar(m - 0.022, 100 * q, 0.042, color=OL, label="Share of the events (GR)")
axs[0].bar(m + 0.022, 100 * p, 0.042, color=OR, label="Share of the moment = $p_i$")
axs[0].set(ylabel="Share per bin (%)", ylim=(0, 40))
box(axs[0].legend(loc="center right", fontsize=5.6, **BOX))
note(axs[0], f"The next increment goes to bin $i$\nwith probability $p_i$: {100 * p[0]:.1f} % at 6.0,\n{100 * p[-1]:.0f} % at 7.2", y=0.96, va="top")
axs[1].bar(m, d, 0.07, color=OR)
axs[1].set(yscale="log", ylabel="Slip per event (m)")
note(axs[1], f"Every event breaks the whole $A$:\n$d = M_0(M) / (\\mu A)$\n{100 * d[0]:.1f} cm at 6.0, {d[-1]:.2f} m at 7.2", y=0.96, va="top")
axs[2].bar(m, buy, 0.07, color=OR)
axs[2].set(yscale="log", ylabel="Events per yr per increment")
note(axs[2], f"One increment buys dsr / $d$ events per yr\n6.0: one every {round(1 / buy[0], -2):,.0f} yr\n7.2: one every {1 / buy[-1] / 1e6:.1f} million yr",
     x=0.97, y=0.96, ha="right", va="top")
for ax in axs:
    ax.set_xlabel(MW)
    ax.xaxis.set_major_locator(MultipleLocator(0.4))
P.save(fig, OUT, "03_one_draw")

# 04 the draws add up to the truncated GR
k1 = r1["flt"][0] / buy
dr = np.random.default_rng(1).choice(len(m), NI, p=p)
fig, axs = plt.subplots(2, 3, figsize=(6.9, 3.6), layout="constrained", sharex=True)
P.darkgrid(axs)
for j, (k, t) in enumerate(((np.bincount(dr[:30], minlength=len(m)), "30 of 3000 increments,\neach drawn with $p_i$ (replay)"),
                            (np.bincount(dr[:300], minlength=len(m)), "300 of 3000"), (k1, "All 3000: the SHERIFS run,\ndots 3000 $p_i$"))):
    axs[0, j].bar(m, k, 0.07, color=OL)
    axs[1, j].bar(m, nan(k * buy), 0.07, color=OR)
    axs[1, j].plot(cg, rg, **GR)
    axs[1, j].set(yscale="log", ylim=(1e-6, 1e-2), xlabel=MW)
    axs[0, j].text(0.03, 0.96, t, transform=axs[0, j].transAxes, fontsize=6, va="top", linespacing=1.35)
    axs[0, j].set_ylim(0, 1.3 * k.max())
    axs[1, j].xaxis.set_major_locator(MultipleLocator(0.4))
axs[0, 2].plot(m, NI * p, "o", color="k", ms=2)
axs[0, 0].set_ylabel("Increments $k_i$")
axs[1, 0].set_ylabel("Annual rate per 0.1 bin")
note(axs[1, 0], "Rate = $k_i$ × dsr / $d_i$", x=0.97, y=0.96, ha="right", va="top")
note(axs[1, 1], "Truncated GR at $\\mu A s$", x=0.97, y=0.96, ha="right", va="top")
note(axs[0, 2], f"$k_i \\propto 10^{{-bM}} M_0$, dsr / $d_i \\propto 1 / M_0$\n$\\rightarrow n_i \\propto 10^{{-bM}}$: the truncated GR\n"
                f"$\\Sigma k_i \\mu A$ dsr = $\\mu A s$, nothing left", y=0.7, va="top")
P.save(fig, OUT, "04_draws_to_gr")

# 05 the on-fault share R(M) bends the fault MFD
n2 = r2["flt"][0]
fig, axs = plt.subplots(1, 3, figsize=(6.9, 2.2), layout="constrained")
P.darkgrid(axs)
axs[0].plot(TM, TR, "o-", color=OD, ms=2.5, lw=0.8, label="Table")
axs[0].plot(m, R, "s", color=OR, ms=2.2, label="At the bins")
axs[0].set(ylim=(0, 1.05), xlabel=MW, ylabel="On-fault share $R$")
box(axs[0].legend(loc="lower right", fontsize=5.6, **BOX))
note(axs[0], "Set by the user (the SHERIFS\nexample values); linear between,\n0.40 at 6.0, 0.83 at 7.2", y=0.96, va="top")
axs[1].bar(m, n2 / buy, 0.07, color=OR, label="With $R$")
axs[1].plot(m, k1, "-", color="0.25", lw=0.8, marker="o", ms=1.8, label="$R$ = 1")
axs[1].set(xlabel=MW, ylabel="Increments $k_i$")
box(axs[1].legend(loc="upper left", fontsize=5.6, **BOX))
note(axs[1], "$p_i \\propto 10^{-bM_i} M_0 R$:\nthe same 3000 increments,\nfewer low, more high", y=0.7, va="top")
axs[2].plot(cg, rg, **GR, label="Truncated GR")
axs[2].plot(m, n2, "o-", color=OR, ms=2, label="Fault, with $R$")
axs[2].set(yscale="log", xlabel=MW, ylabel="Annual rate per 0.1 bin")
box(axs[2].legend(loc="upper right", fontsize=5.6, **BOX))
note(axs[2], "A GR bent by $R(M)$: lower at 6,\nhigher at the top; the same $\\mu A s$")
for ax in axs[1:]:
    ax.xaxis.set_major_locator(MultipleLocator(0.4))
P.save(fig, OUT, "05_share_table")

# 06 the SHERIFS background makes up the rest
bg = r2["bg"]
fig, axs = plt.subplots(1, 2, figsize=(6.9, 2.4), layout="constrained")
P.darkgrid(axs)
for ax, f in zip(axs, (lambda x: x, cum)):
    ax.plot(cg, f(rg), **GR, label="Truncated GR at $\\mu A s$")
    ax.plot(m, f(n2), "o-", color=OR, ms=2, label="Fault, with $R$")
    ax.plot(m, f(bg), "--", color=OL, lw=1.1, label="Background = fault × (1 − $R$) / $R$")
    ax.plot(m, f(n2 + bg), "-", color=OD, lw=1.2, label="Fault + background")
    ax.set(yscale="log", xlabel=MW)
axs[0].set_ylabel("Annual rate per 0.1 bin")
axs[1].set_ylabel("Annual rate $N(\\geq M)$")
box(axs[0].legend(loc="lower left", fontsize=5.6, **BOX))
mb, mf = (bg * m0(m)).sum(), (n2 * m0(m)).sum()
note(axs[1], f"Fault + background is a straight GR again,\nbut 1 / $R$ times the fault's level.\n"
             f"Moment: fault {sci(mf)} N m/yr (= $\\mu A s$),\nbackground {sci(mb)} on top ({mb / mf:.2f} of it, from no slip)\n"
             f"$N(\\geq 6)$: fault {n2.sum():.4f}, sum {(n2 + bg).sum():.4f}; GR {rg.sum():.4f}")
P.save(fig, OUT, "06_background")

# 07 two faults: alone, then linked
fig, axs = plt.subplots(1, 3, figsize=(6.9, 2.6), layout="constrained", width_ratios=[1, 1, 0.75])
P.darkgrid(axs)
for ax, r, t in ((axs[0], rk, "Not linked"), (axs[1], rl, "Linked")):
    mm, fl, sc = r["mags"], r["flt"], r["sc"]
    ax.plot(cg, 2 * rg, **GR)
    ax.plot(mm, nan(fl[0]), "-", color=F1, lw=0.9)
    ax.plot(mm, nan(fl[1]), ":", color=F2, lw=1.2)
    if len(sc):
        ax.plot(mm, nan(sc[0]), "s-", color=OL, ms=2, lw=0.9)
    ax.plot(mm, nan(fl.sum(0) + (sc.sum(0) if len(sc) else 0)), "-", color=OR, lw=1.3)
    ax.set(yscale="log", ylim=(5e-6, 1.5e-2), xlim=(5.95, 7.55), xlabel=MW)
    ax.xaxis.set_major_locator(MultipleLocator(0.5))
    ax.text(0.97, 0.97, t, transform=ax.transAxes, fontsize=6.2, ha="right", va="top")
axs[0].set_ylabel("Annual rate per 0.1 bin")
note(axs[0], f"Two 100 km faults, 3 mm/yr, $M_\\mathrm{{max}}$ 7.2 each\n(share table in the run, fault rates only):\n"
             f"twice the one-fault run, no interaction;\n$N(\\geq 6)$ {rk['flt'].sum():.4f}")
note(axs[1], f"One two-fault rupture, $M_\\mathrm{{max}}$ {rl['mmax'][2]:.1f}, hosts\nonly 7.3–7.5; it takes 47 % of each budget,\n"
             f"so 6–7.2 drop by 40 %; $N(\\geq 6)$ {rl['flt'].sum() + rl['sc'].sum():.4f};\nnothing written off")
budget(axs[2], [("step6_2f_BG_1_unlinked", 0), ("step6_2f_BG_1_unlinked", 1), ("step5_2f_BG_1", 0), ("step5_2f_BG_1", 1)],
       ["Fault 1", "Fault 2", "Fault 1", "Fault 2"], ["Not linked", "Linked"])
axs[2].set_ylim(0, 3000)
hh = [plt.Line2D([], [], **GR, label="2 × truncated GR"), plt.Line2D([], [], color=F1, lw=0.9, label="Fault 1 alone"),
      plt.Line2D([], [], color=F2, ls=":", lw=1.2, label="Fault 2 alone"), plt.Line2D([], [], color=OL, marker="s", ms=2, lw=0.9, label="Two-fault rupture"),
      plt.Line2D([], [], color=OR, lw=1.3, label="All ruptures"), Rectangle((0, 0), 1, 1, color=NMS, label="Written off")]
fig.legend(handles=hh, loc="outside lower center", ncol=6, fontsize=5.8, frameon=False, handlelength=1.8)
P.save(fig, OUT, "07_two_faults")

# 08 the target rule: the top bins fix the level, the rest is written off
fig, axs = plt.subplots(1, 3, figsize=(6.9, 2.7), layout="constrained", width_ratios=[1, 1, 0.75])
P.darkgrid(axs)
for ax, r, t in ((axs[0], rm, "Fault 2: 30 km, 3 mm/yr"), (axs[1], rn, "Fault 2: 30 km, 10 mm/yr")):
    mm = r["mags"]
    tot = r["flt"].sum(0) + r["sc"].sum(0)
    s = 10 ** (-B * mm) * np.interp(mm, TM, TR)
    ax.plot(mm, nan(r["flt"][0]), "-", color=F1, lw=0.9)
    ax.plot(mm, nan(r["flt"][1]), "-", color=F2, lw=1.1)
    ax.plot(mm, nan(r["sc"][0]), "s-", color=OL, ms=2, lw=0.9)
    ax.plot(mm, tot, "-", color=OR, lw=1.6)
    ax.plot(mm, tot[-3:].mean() * s / s[-3:].mean(), **dict(GR, lw=1.0), zorder=6)
    ax.plot(mm[-3:], tot[-3:], "o", color="k", ms=2.6, zorder=7)
    ax.set(yscale="log", ylim=(1e-5, 3e-2), xlim=(5.95, 7.35), xlabel=MW)
    ax.xaxis.set_major_locator(MultipleLocator(0.4))
    ax.text(0.97, 0.97, t, transform=ax.transAxes, fontsize=6.2, ha="right", va="top")
axs[0].set_ylabel("Annual rate per 0.1 bin")
note(axs[0], "7.1–7.3 have only fault 1 as host: when it is\nspent, their mean rate (dots) fixes the target,\n"
             "GR × $R$ through the dots. Fault 2 ($M_\\mathrm{max}$ 6.6)\nfills 6.0–6.6 to it; the rest of its slip is\nwritten off")
note(axs[1], f"More slip on fault 2 cannot raise the level:\n$N(\\geq 6)$ {rn['flt'].sum() + rn['sc'].sum():.4f} against {rm['flt'].sum() + rm['sc'].sum():.4f};"
             f"\nfault 2 converts {100 * (1 - rep['step8_unequal_N']['1']['NMS'] / 10000):.0f} % of its slip")
budget(axs[2], [("step7_unequal_M", 0), ("step7_unequal_M", 1), ("step8_unequal_N", 0), ("step8_unequal_N", 1)],
       ["Fault 1", "Fault 2", "Fault 1", "Fault 2"], ["3 mm/yr", "10 mm/yr"])
hh = [plt.Line2D([], [], **GR, label="Target"), plt.Line2D([], [], color=F1, lw=0.9, label="Fault 1 (100 km) alone"),
      plt.Line2D([], [], color=F2, lw=1.1, label="Fault 2 (30 km) alone"), plt.Line2D([], [], color=OL, marker="s", ms=2, lw=0.9, label="Two-fault rupture"),
      plt.Line2D([], [], color=OR, lw=1.6, label="All ruptures"), plt.Line2D([], [], ls="", marker="o", color="k", ms=2.6, label="Bins that fix the target"),
      Rectangle((0, 0), 1, 1, color=NMS, label="Written off")]
fig.legend(handles=hh, loc="outside lower center", ncol=7, fontsize=5.6, frameon=False, handlelength=1.6, columnspacing=1.0)
P.save(fig, OUT, "08_target_rule")

# 09 the same two faults with the table and with R = 1
mo2 = MU * (100e3 + 30e3) * Z * 1e3 * 3e-3
c2, g2 = F.mfd("al2", B, 7.2, mo2 / K0)
fig, axs = plt.subplots(1, 3, figsize=(6.9, 2.6), layout="constrained", width_ratios=[1, 1, 0.75])
P.darkgrid(axs)
for ax, r, t in ((axs[0], rm, "Share table"), (axs[1], r9, "$R$ = 1")):
    mm, tot, b_ = r["mags"], r["flt"].sum(0) + r["sc"].sum(0), r["bg"]
    ax.plot(c2, cum(g2), **GR)
    ax.plot(mm, cum(tot), "-", color=OR, lw=1.3)
    if b_.sum() > 0:
        ax.plot(mm, nan(cum(b_)), "--", color=OL, lw=1.1)
        ax.plot(mm, cum(tot + b_), "-", color=OD, lw=1.2)
    ax.set(yscale="log", ylim=(1e-4, 4e-2), xlabel=MW)
    ax.xaxis.set_major_locator(MultipleLocator(0.4))
    ax.text(0.97, 0.97, t, transform=ax.transAxes, fontsize=6.2, ha="right", va="top")
    conv = (m0(mm) * tot).sum() / mo2
    note(ax, f"$N(\\geq 6)$: faults {tot.sum():.4f}" + (f", background {b_.sum():.4f},\nsum {(tot + b_).sum():.4f}" if b_.sum() > 0 else "") +
         f"\nmoment on the faults {100 * conv:.0f} % of $\\mu A s$")
axs[0].set_ylabel("Annual rate $N(\\geq M)$")
budget(axs[2], [("step7_unequal_M", 0), ("step9_unequal_M_none", 0), ("step7_unequal_M", 1), ("step9_unequal_M_none", 1)],
       ["Table", "$R$ = 1", "Table", "$R$ = 1"], ["Fault 1", "Fault 2"])
axs[2].set_ylim(0, 3000)
note(axs[2], "Written off either way:\nthe target rule, not the table", y=1.01, va="bottom")
hh = [plt.Line2D([], [], **GR, label="Truncated GR, both faults' moment"), plt.Line2D([], [], color=OR, lw=1.3, label="All ruptures"),
      plt.Line2D([], [], color=OL, ls="--", lw=1.1, label="Background"), plt.Line2D([], [], color=OD, lw=1.2, label="Faults + background"),
      Rectangle((0, 0), 1, 1, color=F1, label="Fault 1 alone"), Rectangle((0, 0), 1, 1, color=F2, label="Fault 2 alone"),
      Rectangle((0, 0), 1, 1, color=OL, label="Two-fault rupture"), Rectangle((0, 0), 1, 1, color=NMS, label="Written off")]
fig.legend(handles=hh, loc="outside lower center", ncol=4, fontsize=5.6, frameon=False, handlelength=1.6)
P.save(fig, OUT, "09_table_vs_r1")

# 10 the single-fault forms against SHERIFS on one fault
FM = [("al2", "Truncated GR (Anderson & Luco 2)", r"$n(M) = K\beta\,e^{\beta(M_\mathrm{max}-M)}$"),
      ("al1", "Anderson & Luco 1", r"$N(\geq M) = K\,e^{\beta(M_\mathrm{max}-M)}$" "\na step at $M_\\mathrm{max}$"),
      ("al3", "Anderson & Luco 3", r"$n(M) = K\beta\,(e^{\beta(M_\mathrm{max}-M)} - 1)$" "\ntapered to zero at $M_\\mathrm{max}$"),
      ("yc", "Youngs & Coppersmith 1985", "GR below $M_\\mathrm{max}$ − 0.5, a flat box above\n(the box rate of the GR at $M_\\mathrm{max}$ − 1.5)"),
      ("tap", "Tapered GR (Kagan 2002)", "corner at $M_\\mathrm{max}$, tail 0.5 above"),
      ("u2", "UCERF2 Type-B (WGCEP 2008)", "0.67 of the moment in a Gaussian on $M_\\mathrm{max}$\n($\\sigma$ 0.12, ±2$\\sigma$), 0.33 in a GR")]
fig, axs = plt.subplots(2, 3, figsize=(6.9, 3.9), layout="constrained", sharex=True, sharey=True)
P.darkgrid(axs)
for ax, (k, t, e) in zip(axs.ravel(), FM):
    c, n = F.mfd(k, B, 7.2, MO / K0)
    ax.plot(cg, rg, **GR)
    ax.plot(r1["mags"], r1["flt"][0], "o", color=OR, ms=2, zorder=4)
    ax.plot(c, nan(n), "-", color="k", lw=1.0, zorder=5)
    n7 = cum(n)[np.argmin(abs(c - 7.0))]
    ax.text(0.03, 0.97, t, transform=ax.transAxes, fontsize=6.2, va="top", weight="medium")
    note(ax, e + f"\n$N(\\geq 7)$: one per {1 / n7:,.0f} yr", y=0.04)
    ax.set(yscale="log", ylim=(1.5e-5, 3e-2), xlim=(5.95, 7.6))
    ax.xaxis.set_major_locator(MultipleLocator(0.5))
for ax in axs[1]:
    ax.set_xlabel(MW)
for ax in axs[:, 0]:
    ax.set_ylabel("Annual rate per 0.1 bin")
hh = [plt.Line2D([], [], color="k", lw=1.0, label="Single-fault form, $M_\\mathrm{max}$ 7.2, all of $\\mu A s$"),
      plt.Line2D([], [], **GR, label="Truncated GR"), plt.Line2D([], [], ls="", marker="o", color=OR, ms=2.5, label="SHERIFS, one fault, $R$ = 1")]
fig.legend(handles=hh, loc="outside lower center", ncol=3, fontsize=6, frameon=False, handlelength=1.8)
P.save(fig, OUT, "10_single_fault_forms")
