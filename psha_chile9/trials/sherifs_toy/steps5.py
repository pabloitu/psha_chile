"""Case M (long and short fault, linked) with the share table BG_1 and with R = 1 (trial, not used): the fault rates, the
SHERIFS background and their sum in each, and where the budgets went."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import toy
import steps4
from psha9.crustal import faults as F

OUT = Path(__file__).parent
cum = lambda x: np.cumsum(x[::-1])[::-1]
Ls, srs = [100.0, 30.0], [3.0, 3.0]
s = steps4.model(Ls, srs)
runs = {"with the table BG_1 (R 0.40 at Mw 6, 0.83 at 7.2)": toy.sherifs("step7_unequal_M", s, "BG_1", [[0, 1]]),
        "R = 1 (no table: all moment on the faults)": toy.sherifs("step9_unequal_M_none", s, "none", [[0, 1]])}
mo = sum(toy.MU * L * 1e3 * toy.Z * 1e3 * sr * 1e-3 for L, sr in zip(Ls, srs))
fig, axs = plt.subplots(1, 3, figsize=(17, 5), layout="constrained", width_ratios=[1.1, 1.1, 0.8])
for ax, (lab, r) in zip(axs[:2], runs.items()):
    m, tot, bg, mx = r["mags"], r["flt"].sum(0) + r["sc"].sum(0), r["bg"], r["mmax"]
    cg, rg = F.mfd("al2", toy.B, mx[0], mo / toy.K0)
    ax.plot(cg, cum(rg), "-", color="0.6", lw=4, alpha=0.6, label="truncated GR, Mmax 7.2, moment of both faults")
    ax.plot(m, cum(r["flt"][0]), "-", color="C0", lw=1, label="fault 1 (100 km) alone")
    ax.plot(m, cum(r["flt"][1]), "-", color="C9", lw=1.5, label="fault 2 (30 km) alone")
    ax.plot(m, cum(r["sc"][0]), "s-", color="C1", ms=3, label="two-fault rupture")
    ax.plot(m, cum(tot), "-", color="k", lw=2, label="all ruptures on the faults")
    if bg.sum() > 0:
        ax.plot(m, cum(bg), "--", color="C0", lw=1.5, label="SHERIFS background (faults x (1 - R) / R)")
        ax.plot(m, cum(tot + bg), "-", color="C2", lw=1.5, label="faults + background")
    ax.set_yscale("log")
    ax.set_ylim(5e-5, 5e-2)
    ax.set_xlabel("Mw")
    ax.set_ylabel("N(>= M) per yr")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="lower left")
    ax.set_title(lab, fontsize=10, loc="left")
    conv = (toy.K0 * F.m0(m) * tot).sum() / mo
    ax.text(0.98, 0.98, f"N(>=6): faults {tot.sum():.4f}, background {bg.sum():.4f}, sum {(tot + bg).sum():.4f}\n"
            f"moment on the faults {100 * conv:.0f} % of mu A s; slip left per fault {np.round(r['left'], 2)}",
            transform=ax.transAxes, fontsize=8, va="top", ha="right", bbox=dict(fc="white", ec="0.7"))
# budgets
x = np.arange(2)
for j, (lab, r) in enumerate(runs.items()):
    rep = steps4.sliprep("step7_unequal_M" if j == 0 else "step9_unequal_M_none")
    bottom = np.zeros(2)
    for k, c, nm in (("own", "C0", "own rupture"), ("2", "C1", "two-fault rupture"), ("NMS", "0.75", "written off (NMS)")):
        v = np.array([rep[str(i)].get(str(i) if k == "own" else k, 0) for i in range(2)], float)
        axs[2].bar(x + (j - 0.5) * 0.38, v, 0.36, bottom=bottom, color=c, label=nm if j == 0 else None)
        for i in range(2):
            if v[i] > 150:
                axs[2].text(x[i] + (j - 0.5) * 0.38, bottom[i] + v[i] / 2, f"{v[i]:.0f}", ha="center", va="center", fontsize=8, color="k" if k == "NMS" else "white")
        bottom += v
    for i in range(2):
        axs[2].text(x[i] + (j - 0.5) * 0.38, 3050, "table" if j == 0 else "R = 1", ha="center", fontsize=8)
axs[2].set_xticks(x, ["fault 1 (100 km)", "fault 2 (30 km)"])
axs[2].set_ylim(0, 3400)
axs[2].set_ylabel("increments of 0.001 mm/yr (3000 per fault)")
axs[2].legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
axs[2].set_title("where each fault's budget went", fontsize=10, loc="left")
fig.suptitle("Case M, long and short fault linked, 3 mm/yr each: with the share table and with R = 1", x=0.01, ha="left", fontsize=11)
fig.savefig(OUT / "two_faults_M_table_vs_R1.png", dpi=130)
for lab, r in runs.items():
    tot = r["flt"].sum(0) + r["sc"].sum(0)
    print(lab, "| N6 faults %.4f bg %.4f sum %.4f | rules %s | left %s" % (tot.sum(), r["bg"].sum(), tot.sum() + r["bg"].sum(), r["rule"], np.round(r["left"], 2)))
