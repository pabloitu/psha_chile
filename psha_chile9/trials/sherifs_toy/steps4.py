"""Two unequal faults, linked, with the share table BG_1, only the fault rates kept (trial, not used): M a long and a short
fault at the same slip rate; N the short fault slipping fast. Shows the target rules and the slip written off (NMS)."""
import pickle
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import toy
from psha9.crustal import faults as F

OUT = Path(__file__).parent
MU, Z, B, KM, LAT, GAP = toy.MU, toy.Z, toy.B, toy.KM, toy.LAT, toy.GAP
cum = lambda x: np.cumsum(x[::-1])[::-1]
CASES = {"M": ("step7_unequal_M", [100.0, 30.0], [3.0, 3.0], "long and short fault, same slip rate"),
         "N": ("step8_unequal_N", [100.0, 30.0], [3.0, 10.0], "long slow fault and short fast fault")}


def model(Ls, srs):
    x0, tr = -73.0, []
    for L in Ls:
        tr.append([(x0, LAT), (x0 + L / KM, LAT)])
        x0 += (L + GAP) / KM
    return pd.DataFrame(dict(trace=tr, dip=90.0, rake=0.0, sr=srs, fid=range(len(Ls)), main=1))


def sliprep(name):
    w = OUT / "sherifs" / name / "ssm"
    b = next(int(l.split("\t")[0]) for l in (w / "lt_branches_id.txt").read_text().splitlines() if l[:1].isdigit())
    return pickle.load(open(w / f"log_b_{b}" / "sliprep_sample_1.pkl", "rb"))


if __name__ == "__main__":
    for tag in sys.argv[1:] or CASES:
        name, Ls, srs, title = CASES[tag]
        s = model(Ls, srs)
        r = toy.sherifs(name, s, "BG_1", [[0, 1]])
        m, flt, sc, bg, mx = r["mags"], r["flt"], r["sc"], r["bg"], r["mmax"]
        rep = sliprep(name)
        tot = flt.sum(0) + sc.sum(0)
        mo = [MU * L * 1e3 * Z * 1e3 * sr * 1e-3 for L, sr in zip(Ls, srs)]
        gr = [F.mfd("al2", B, mx[i], mo[i] / toy.K0) for i in range(2)]
        n = [int(round(sr / toy.DSR)) for sr in srs]
        fig, axs = plt.subplots(1, 3, figsize=(17, 5), layout="constrained", width_ratios=[1.1, 1.1, 0.8])
        for ax, f, yl in ((axs[0], lambda x: x, "rate per 0.1 bin, per yr"), (axs[1], cum, "N(>= M) per yr")):
            for i, (cg, rg) in enumerate(gr):
                ax.plot(cg, f(rg), "-" if i == 0 else "--", color="0.6", lw=4, alpha=0.6, label=f"truncated GR, fault {i + 1} alone at its full moment (Mmax {mx[i]:.1f})")
            ax.plot(m, f(flt[0]), "-", color="C0", lw=1.2, label=f"fault 1 alone ({Ls[0]:g} km, {srs[0]:g} mm/yr, Mmax {mx[0]:.1f})")
            ax.plot(m, f(flt[1]), "-", color="C9", lw=2, label=f"fault 2 alone ({Ls[1]:g} km, {srs[1]:g} mm/yr, Mmax {mx[1]:.1f})")
            ax.plot(m, f(sc[0]), "s-", color="C1", ms=3.5, label=f"the two-fault rupture (Mmax {mx[2]:.1f})")
            ax.plot(m, f(tot), "-", color="k", lw=2, label="all ruptures on the faults")
            ax.set_yscale("log")
            ax.set_ylabel(yl)
            ax.set_xlabel("Mw")
            ax.grid(alpha=0.3)
        axs[0].legend(fontsize=8, loc="lower left")
        axs[0].set_ylim(5e-6, 5e-2)
        # slip repartition per fault
        labels = [f"fault 1\n({n[0]} increments)", f"fault 2\n({n[1]} increments)"]
        keys = sorted({k for d in rep.values() for k in d if k != "NMS"}, key=int)
        names = {k: ("own rupture" if int(k) < 2 else "two-fault rupture") for k in keys}
        bottom = np.zeros(2)
        seen = set()
        for k in keys + ["NMS"]:
            v = np.array([rep[str(i)].get(k, 0) for i in range(2)], float)
            lab = names.get(k, "unspent, written off (NMS)")
            axs[2].bar(labels, v, bottom=bottom, label=lab if lab not in seen else None, color="0.75" if k == "NMS" else ("C0" if int(k) < 2 else "C1"))
            seen.add(lab)
            for i in range(2):
                if v[i] > 0:
                    axs[2].text(i, bottom[i] + v[i] / 2, f"{v[i]:.0f} ({100 * v[i] / n[i]:.0f} %)", ha="center", va="center", fontsize=9, color="k" if k == "NMS" else "white")
            bottom += v
        axs[2].set_ylabel("increments of 0.001 mm/yr")
        axs[2].legend(fontsize=8, loc="upper right")
        axs[2].set_title("where each fault's budget went (SHERIFS log)", fontsize=10, loc="left")
        rules = "\n".join(r["rule"]) or "no rule line"
        left = np.round(r["left"], 2)
        axs[1].text(0.02, 0.02, f"{rules}\nslip left per fault {left}\nN(>=6): all ruptures {tot.sum():.4f}; SHERIFS background (not kept) {bg.sum():.4f}",
                    transform=axs[1].transAxes, fontsize=8, va="bottom", bbox=dict(fc="white", ec="0.7"))
        fig.suptitle(f"Step {tag}: {title}, linked by one two-fault rupture; {Z:g} km thick, b 1; share table BG_1 in the run, only the fault rates kept",
                     x=0.01, ha="left", fontsize=11)
        fig.savefig(OUT / f"two_faults_{tag}.png", dpi=130)
        plt.close(fig)
        print(f"{tag}: Mmax {mx}; rules {r['rule']}; slip left {left}")
        print(f"   N6 all {tot.sum():.4f}  f1 {flt[0].sum():.4f}  f2 {flt[1].sum():.4f}  joint {sc.sum():.4f}  bg {bg.sum():.4f}")
        print(f"   moment in: {sum(mo):.3g}; converted: {(toy.K0 * F.m0(m) * tot).sum():.3g}")
        print("   repartition:", {f"fault {i + 1}": rep[str(i)] for i in range(2)})
