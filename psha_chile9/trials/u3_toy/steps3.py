"""One fault in the inversion form, step E (trial, not used): the slip budget larger than the GR target allows (the
target the truncated GR at half the fault's moment, as the LOFS fit against the slip budget); the solution with equal
weights and with the weights of the code (slip rows normalized, wn 1, and in m/yr, wu 100; MFD rows normalized, wmfd 10)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import toy
from psha9.crustal import common as C, faults as F

OUT = Path(__file__).parent
n, SR, S, M, m, order, rups, mw = toy.n, toy.SR, toy.S, toy.M, toy.m, toy.order, toy.rups, toy.mw
U = C.CFG["multifault"]["u3"]
TXT = dict(fontsize=9.5, va="top")
half = toy.gr * 0.5
ok = half > 0


def run(target, wn, wu, wmfd):
    G = np.vstack([wn * S / SR, wu * S * 1e-3, wmfd * M[ok] / target[ok][:, None]])
    d = np.r_[wn * np.ones(n), wu * np.full(n, SR * 1e-3), wmfd * np.ones(ok.sum())]
    x = toy.solve(G, d)
    rel = S @ x
    return dict(x=x, rate=toy.by_bin(x), rel=rel, left=1 - rel.mean() / SR, n6=x.sum(), mo=float((x * F.m0(mw)).sum()) / toy.MO)


cases = {"full-moment target, equal weights (step D)": (toy.gr, 1.0, 0.0, 1.0),
         "half-moment target, equal weights": (half, 1.0, 0.0, 1.0),
         f"half-moment target, the code's weights (wn {U['wn']:g}, wu {U['wu']:g}, wmfd {U['wmfd']:g})": (half, U["wn"], U["wu"], U["wmfd"])}
R = {k: run(*v) for k, v in cases.items()}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8), layout="constrained")
a1.plot(m, toy.gr, "-", color="0.6", lw=4, alpha=0.6, label="GR at the full moment of the fault (what the slip rate would give)")
a1.plot(m, half, "--", color="0.3", lw=2, label="the target: GR at half the moment (what the catalogue says)")
for (k, r), c in zip(R.items(), ("0.5", "C0", "k")):
    a1.plot(m, np.where(r["rate"] > 0, r["rate"], np.nan), "o-", color=c, ms=4 if c != "k" else 5, lw=1 if c != "k" else 1.8, label=k)
a1.set_yscale("log")
a1.set_ylim(1e-5, 1e-1)
a1.set_xlabel("Mw")
a1.set_ylabel("rate per 0.1 bin, per yr")
a1.grid(alpha=0.3)
a1.legend(fontsize=7.5, loc="lower left")
a1.set_title("E: the two demands disagree; the weights decide who wins", loc="left", fontsize=10)
txt = []
for k, r in R.items():
    q = r["rate"][ok & (r["rate"] > 0)] / cases[k][0][ok & (r["rate"] > 0)]
    txt.append(f"{k.split(' (')[0]}: {q.min():.2f}–{q.max():.2f} of the target, slip released {1 - r['left']:.2f}, slip left {r['left']:.2f}")
a1.text(0.02, 0.98, "\n".join(txt), transform=a1.transAxes, **TXT)
w = 0.27
for i, ((k, r), c) in enumerate(zip(R.items(), ("0.5", "C0", "k"))):
    a2.bar(np.arange(n) + (i - 1) * w, r["rel"], width=w, color=c, label=k.split(" (")[0])
a2.axhline(SR, color="C3", lw=1.5, ls="--", label=f"the budget, {SR:g} mm/yr")
a2.set_xlabel("subsection")
a2.set_ylabel("slip released, mm/yr")
a2.set_title("slip released on each subsection", loc="left", fontsize=10)
a2.legend(fontsize=7.5, loc="lower right")
a2.grid(alpha=0.3, axis="y")
fig.suptitle("Step E: a slip budget larger than the GR allows. Equal weights: a compromise between the two. The code's weights: the GR wins and the extra slip is left unspent", x=0.01, ha="left", fontsize=11)
fig.savefig(OUT / "one_fault_E_budget_above_target.png", dpi=130)
for k, r in R.items():
    print(f"{k}: N6 {r['n6']:.4f}, moment released {r['mo']:.2f}, slip left {r['left']:.2f}")
