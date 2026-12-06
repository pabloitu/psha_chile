"""Kernel calibration of the in-slab pattern (topic 58 T, with 58 I its earlier version: psha9 inslab/figs.py kernel_ll,
the IS run's check figure, at page width in the house style): test log-likelihood of the 2010-2026 events under the
pattern built on the events before 2010, against the kernel n (the neighbour that sets the bandwidth), relative to the
best n, per sub-class and for all in-slab events, one panel per declustering; circled the n the run uses (n = 3,
D-IS-01). From tables/calibration.csv and kernel_n.csv of the IS run of config/fig.yaml. Pablo, 1 Dec: the four
declusterings in one figure (is_kernel), and the nearest-neighbour pattern alone, the final model (is_kernel_nn)."""
import matplotlib.pyplot as plt

from is_common import SUB, C, table

from psha9.common import plots as P

NAME = {"nn": "Nearest neighbour", "gk": "Gardner–Knopoff", "gk_gruenthal": "GK, Grünthal windows", "gk_uhrhammer": "GK, Uhrhammer windows"}
PAT = C.CFG["pattern"]["patterns"]
CAND = C.CFG["pattern"]["calibration"]["cands"]
cal = table("calibration")
used = table("kernel_n").set_index(["option", "unit"]).n
P.apply()


def draw(pats, name, size):
    fig, axs = plt.subplots(1, len(pats), figsize=size, sharey=True, layout="constrained", squeeze=False)
    for ax, k in zip(axs[0], pats):
        P.darkgrid(ax)
        for c in list(SUB) + ["family"]:
            q = cal[(cal.option == k) & (cal.unit == c)].sort_values("n")
            col = P.CLASS_COLOR[c] if c in SUB else "0.35"
            ax.plot(q.n, q.dloglik, "--" if c == "family" else "-", marker="o", ms=2.2, lw=0.9, color=col, zorder=3)
            b = q[q.n == used[(k, c)]]
            ax.plot(b.n, b.dloglik, "o", ms=6, mfc="none", mec=col, mew=1.0, zorder=4)
        ax.set_xscale("log")
        ax.set(xlim=(0.85, 30), ylim=(-40, 3))
        ax.set_xticks([n for n in CAND if n <= 25], [str(n) for n in CAND if n <= 25], fontsize=5.5)
        ax.minorticks_off()
        ax.axhline(-2, color="0.45", lw=0.6, ls=(0, (1, 1.5)), zorder=2)
        if len(pats) > 1:
            ax.text(0.04, 0.04, NAME[k], transform=ax.transAxes, fontsize=6.5, va="bottom")
        ax.set_xlabel("Kernel n")
    axs[0, 0].set_ylabel("Test log-likelihood − best")
    h = [plt.Line2D([], [], color=P.CLASS_COLOR[c], marker="o", ms=2.5, lw=0.9, label=f"{nm}") for c, nm in SUB.items()]
    h += [plt.Line2D([], [], color="0.35", marker="o", ms=2.5, lw=0.9, ls="--", label="All in-slab"),
          plt.Line2D([], [], ls="", marker="o", ms=5, mfc="none", mec="0.2", label="n used, 3"),
          plt.Line2D([], [], color="0.45", lw=0.6, ls=(0, (1, 1.5)), label="2 below the best")]
    fig.legend(handles=h, loc="outside lower center" if len(pats) > 1 else "outside right center", ncol=6 if len(pats) > 1 else 1, fontsize=6,
               frameon=False, handlelength=1.8)
    P.save(fig, "inslab", name)


draw(PAT, "is_kernel", (6.9, 2.5))
draw(["nn"], "is_kernel_nn", (4.2, 2.6))
