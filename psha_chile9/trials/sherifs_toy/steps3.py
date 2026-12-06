"""Two identical faults with the share table BG_1, only the fault rates kept (trial, not used): K not linked, L linked by
one two-fault rupture. Against 2 x the truncated GR and 2 x the one-fault SHERIFS run with the table."""
import pickle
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
m0 = lambda m: 10 ** (1.5 * np.asarray(m) + 9.1)
cum = lambda x: np.cumsum(x[::-1])[::-1]
one = toy.sherifs("step2_1f_BG_1", toy.model(1), "BG_1", [])
cg, rg = F.mfd("al2", B, 7.2, MO / toy.K0)


def sliprep(name):
    w = OUT / "sherifs" / name / "ssm"
    b = next(int(l.split("\t")[0]) for l in (w / "lt_branches_id.txt").read_text().splitlines() if l[:1].isdigit())
    return pickle.load(open(w / f"log_b_{b}" / "sliprep_sample_1.pkl", "rb"))


for tag, name, chains, title in (("K", "step6_2f_BG_1_unlinked", [], "two identical faults, NOT linked"),
                                 ("L", "step5_2f_BG_1", [[0, 1]], "two identical faults, linked by one two-fault rupture")):
    s = toy.model(2)
    r = toy.sherifs(name, s, "BG_1", chains)
    m, flt, sc, bg = r["mags"], r["flt"], r["sc"], r["bg"]
    rep = sliprep(name)
    tot = flt.sum(0) + (sc.sum(0) if len(sc) else 0)
    fig, axs = plt.subplots(1, 3, figsize=(17, 5), layout="constrained", width_ratios=[1.1, 1.1, 0.8])
    for ax, f, yl in ((axs[0], lambda x: x, "rate per 0.1 bin, per yr"), (axs[1], cum, "N(>= M) per yr")):
        ax.plot(cg, 2 * f(rg), "-", color="0.6", lw=4, alpha=0.6, label="2 x truncated GR at the full moment")
        ax.plot(one["mags"], 2 * f(one["flt"][0]), "--", color="k", lw=1.2, label="2 x the one-fault SHERIFS run with the table (step 2)")
        ax.plot(m, f(flt[0]), "-", color="C0", lw=1, label="fault 1 alone")
        ax.plot(m, f(flt[1]), ":", color="C9", lw=2, label="fault 2 alone")
        ax.plot(m, f(flt.sum(0)), "o-", color="C3", ms=3.5, label="single-fault ruptures, sum")
        if len(sc):
            ax.plot(m, f(sc[0]), "s-", color="C1", ms=3.5, label=f"the two-fault rupture (Mmax {r['mmax'][2]:.1f})")
            ax.plot(m, f(tot), "-", color="k", lw=2, label="all ruptures on the faults")
        ax.set_yscale("log")
        ax.set_ylabel(yl)
        ax.set_xlabel("Mw")
        ax.grid(alpha=0.3)
    axs[0].legend(fontsize=8, loc="lower left")
    axs[0].set_ylim(5e-6, 1.5e-2)
    # slip repartition per fault
    labels = ["fault 1", "fault 2"]
    keys = sorted({k for d in rep.values() for k in d if k != "NMS"}, key=int)
    names = {k: ("single rupture" if int(k) < 2 else "two-fault rupture") for k in keys}
    bottom = np.zeros(2)
    seen = set()
    for k in keys + ["NMS"]:
        v = np.array([rep[str(i)].get(k, 0) for i in range(2)], float)
        lab = names.get(k, "unspent (NMS)")
        axs[2].bar(labels, v, bottom=bottom, label=lab if lab not in seen else None, color="0.7" if k == "NMS" else ("C0" if int(k) < 2 else "C1"))
        seen.add(lab)
        for i in range(2):
            if v[i] > 0:
                axs[2].text(i, bottom[i] + v[i] / 2, f"{v[i]:.0f}", ha="center", va="center", fontsize=9, color="white" if k != "NMS" else "k")
        bottom += v
    axs[2].set_ylabel("increments of 0.001 mm/yr (3000 per fault)")
    axs[2].legend(fontsize=8, loc="upper right")
    axs[2].set_title("where each fault's budget went (SHERIFS log)", fontsize=10, loc="left")
    rules = "; ".join(r["rule"]) or "no rule line"
    tgt = [l for l in r["log"].splitlines() if "set target" in l or "target set" in l]
    axs[1].text(0.02, 0.02, f"{'; '.join(tgt)}\n{rules}\nN(>=6): faults {tot.sum():.4f} (one-fault run x 2: {2 * one['flt'][0].sum():.4f}); SHERIFS background (not kept) {bg.sum():.4f}",
                transform=axs[1].transAxes, fontsize=8, va="bottom", bbox=dict(fc="white", ec="0.7"))
    fig.suptitle(f"Step {tag}: {title}; 100 x 15 km each, 3 mm/yr, b 1, Mmax 7.2 each; share table BG_1 in the run, only the fault rates kept",
                 x=0.01, ha="left", fontsize=11)
    fig.savefig(OUT / f"two_faults_{tag}.png", dpi=130)
    plt.close(fig)
    print(f"{tag}: Mmax {r['mmax']}; {tgt}; {rules}")
    print(f"   N6 faults {tot.sum():.4f}  singles {flt.sum():.4f}  scenario {sc.sum() if len(sc) else 0:.4f}  bg {bg.sum():.4f}  slip left {np.round(r['left'], 2)}")
    print("   repartition:", {f"fault {i + 1}": rep[str(i)] for i in range(2)})
