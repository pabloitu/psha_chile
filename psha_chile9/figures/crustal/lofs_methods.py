"""The Liquiñe–Ofqui region as one model (block C items 38 and 39; CR req. 1 and 3): the seismicity model (the regional
fit, cut where the faults start), the fault model of each multi-fault method (the system and the off-system faults)
as the band of its nine tree branches (psi x scaling law) with the reference branch as a line, the linked ruptures of
the reference branch, the single-fault model of the region (six shapes), and the observed rates inside the fit table
(the 1960 Mw 7.7 is in it, Mw >= 7.5 from 1905; the 1927 Mw 7.0 is not, Mw < 7.5 from 1976). Writes
lofs_model (one panel per method, cumulative), lofs_model_inc (the same per 0.1 bin) and lofs_methods (both methods
on one axes, per bin and cumulative)."""
import matplotlib.pyplot as plt
import numpy as np

import cr_common as K
from cr_common import ARC, COL, LIGHT, M, NAME, P, cum, cumf, pos

L = K.lofs()
key = (K.RF["psi"], K.RF["scaling"])
fit, obs, te = L["fit"], L["obs"], L["te"]
ev = L["events"]
old = ev[(ev.mw >= 6.95) & (ev.t >= 1905)]
n7 = old.w.sum() / (te - 1905)
mf = M >= 5.95
P.apply()


def fm(q):
    return q["sys"] + q["oth"]


def method(ax, me, f, inc, tot=True):
    br = L[me]
    fs = np.array([f(fm(q)) for q in br.values()])
    ax.fill_between(M[mf], pos(fs.min(0))[mf], pos(fs.max(0))[mf], color=LIGHT[me], alpha=0.55, lw=0, zorder=4)
    ax.plot(M[mf], pos(f(fm(br[key])))[mf], color=COL[me], lw=1.6, zorder=6)
    ax.plot(M[mf], pos(f(br[key]["linked"]))[mf], color=COL[me], lw=0.9, ls="-.", zorder=6)
    if tot and not inc:
        ts = np.array([cum(fm(q) + q["bg"]) for q in br.values()])
        ax.fill_between(M, pos(ts.min(0)), pos(ts.max(0)), color="k", alpha=0.12, lw=0, zorder=3)
        ax.plot(M, pos(cum(fm(br[key]) + br[key]["bg"])), color="k", lw=1.3, zorder=7)


def common(ax, f, inc, bg):
    sf = np.array([f(v) for v in L["single"]])
    ax.fill_between(M[mf], pos(sf.min(0))[mf], pos(sf.max(0))[mf], color="0.55", alpha=0.25, lw=0, zorder=2)
    ax.plot(M, pos(f(fit)), ":", color=ARC, lw=1.0, zorder=3)
    lo = M < 5.95 if inc else np.ones(M.size, bool)
    ax.plot(M[lo], pos(f(bg))[lo], "--", color=ARC, lw=1.4, zorder=5)
    k = obs > 0
    if inc:
        ax.plot(M[k], obs[k], "o", ms=3.2, mfc="white", mec=ARC, mew=0.9, zorder=8)
        ax.plot(7.0, 1 / (te - 1905), "D", ms=3.6, mfc="white", mec="#c0141c", mew=0.9, zorder=8)
    else:
        ax.plot(M[k], cum(obs)[k], "o", ms=3.2, color=ARC, mec="white", mew=0.4, zorder=8)
        ax.plot(7.0, n7, "D", ms=3.6, mfc="white", mec="#c0141c", mew=0.9, zorder=8)
    P.darkgrid(ax)
    ax.set(yscale="log", ylim=(1e-5, 1), xlim=(4.9, 8.3), xlabel=r"$M_\mathrm{w}$")


def handles(mes, tot):
    h, lab = [], []
    for me in mes:
        h += [(plt.Rectangle((0, 0), 1, 1, color=LIGHT[me], alpha=0.55, lw=0), plt.Line2D([], [], color=COL[me], lw=1.6)),
              plt.Line2D([], [], color=COL[me], lw=0.9, ls="-.")]
        lab += [f"{NAME[me]}, faults", f"{NAME[me]}, linked ruptures"]
    if tot:
        h.append((plt.Rectangle((0, 0), 1, 1, color="k", alpha=0.12, lw=0), plt.Line2D([], [], color="k", lw=1.3)))
        lab.append("Total")
    h += [plt.Rectangle((0, 0), 1, 1, color="0.55", alpha=0.25, lw=0), plt.Line2D([], [], color=ARC, ls="--", lw=1.4),
          plt.Line2D([], [], color=ARC, ls=":", lw=1.0), plt.Line2D([], [], ls="", marker="o", ms=4.5, color=ARC, mec="white"),
          plt.Line2D([], [], ls="", marker="D", ms=3.6, mfc="white", mec="#c0141c")]
    lab += ["Single faults", "Background", "Catalogue fit", "Observed", "Mw ≥ 7 since 1905, with 1927 (not in the fit)"]
    return h, lab


def legend(fig, mes, tot, ncol=4):
    h, lab = handles(mes, tot)
    fig.legend(h, lab, loc="outside lower center", ncol=ncol, fontsize=6.5, frameon=False, handlelength=2.2)


# one panel per method
for inc, name in ((False, "lofs_model"), (True, "lofs_model_inc")):
    f = (lambda v: v) if inc else cumf
    fig, axs = plt.subplots(1, 2, figsize=(6.9, 3.4), sharey=True, layout="constrained")
    for ax, me, tg in zip(axs, ("sherifs", "u3"), "ab"):
        common(ax, f, inc, L[me][key]["bg"])
        method(ax, me, f, inc)
        ax.text(0.97, 0.97, f"{tg}  {NAME[me]}", transform=ax.transAxes, ha="right", va="top", fontsize=8)
    axs[0].set_ylabel("Events per year in the 0.1 bin" if inc else r"Events per year, $\geq M_\mathrm{w}$")
    legend(fig, ["sherifs", "u3"], not inc, ncol=5)
    print(P.save(fig, "crustal", name))

# both methods on one axes
fig, axs = plt.subplots(1, 2, figsize=(6.9, 3.4), layout="constrained")
for ax, inc in zip(axs, (True, False)):
    f = (lambda v: v) if inc else cumf
    common(ax, f, inc, L["sherifs"][key]["bg"])
    for me in ("sherifs", "u3"):
        method(ax, me, f, inc, tot=False)
axs[0].set_ylabel("Events per year in the 0.1 bin")
axs[1].set_ylabel(r"Events per year, $\geq M_\mathrm{w}$")
legend(fig, ["sherifs", "u3"], False, ncol=5)
print(P.save(fig, "crustal", "lofs_methods"))

for me in ("sherifs", "u3"):
    v6 = [K.J.nge(fm(q), 6.0) for q in L[me].values()]
    print(me, "faults N(>=6)", round(min(v6), 4), round(max(v6), 4), "fit", round(K.J.nge(fit, 6.0), 4), "N7 obs 1905", round(n7, 4))
