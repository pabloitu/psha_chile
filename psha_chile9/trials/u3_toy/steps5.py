"""Two identical faults in the inversion form (trial, not used), as the SHERIFS toy steps K and L: K not linked, L
linked by every run of subsections that crosses the 1 km gap (one magnitude each, kept only above what its larger part
gives alone, the path rule of u3.sources). Target the truncated GR at the full moment of the two faults up to the
largest rupture; the code's weights and floor. Against 2 x the one-fault solution of step D."""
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
L, Z, SR, B, SUB, MU = toy.L, toy.Z, toy.SR, toy.B, toy.SUB, toy.MU
W = C.CFG["multifault"]["u3"]
n1 = toy.n
n = 2 * n1
A = np.full(n, L / n1 * Z)
MO = 2 * toy.MO
cum = toy.cum
TXT = dict(fontsize=9, va="top")


def build(linked):
    rups, fault = [], []
    for f in (0, 1):
        for k in range(toy.MIN_SUBS, n1 + 1):
            for a in range(n1 - k + 1):
                rups.append((f * n1 + a, f * n1 + a + k))
                fault.append((f,))
    mw = [F.on_grid(F.leonard(A[a:b].sum(), 0.0)) for a, b in rups]
    if linked:
        for a in range(n1):
            for b in range(n1 + 1, n + 1):
                hi = F.on_grid(F.leonard(A[a:b].sum(), 0.0))
                lo = max(F.on_grid(F.leonard(A[a:n1].sum(), 0.0)), F.on_grid(F.leonard(A[n1:b].sum(), 0.0))) + F.DM
                if hi >= lo - 1e-9:
                    rups.append((a, b))
                    fault.append((0, 1))
                    mw.append(hi)
    mw = np.array(mw)
    area = np.array([A[a:b].sum() for a, b in rups]) * 1e6
    D = F.m0(mw) / (MU * area)
    S = np.zeros((n, len(rups)))
    for i, (a, b) in enumerate(rups):
        S[a:b, i] = D[i] * 1e3
    return rups, np.array([len(f) for f in fault]), mw, S


def solve(rups, nf, mw, S):
    mmax = mw.max()
    m = np.round(np.arange(F.MMIN, mmax + 1e-9, F.DM), 1)
    kb = np.rint((mw - F.MMIN) / F.DM).astype(int)
    Mx = np.zeros((m.size, len(rups)))
    Mx[kb, np.arange(len(rups))] = 1.0
    cg, rg = F.mfd("al2", B, mmax, MO)
    tg = F.grid(cg, rg, m.size)
    ok = tg > 0
    G = np.vstack([W["wn"] * S / SR, W["wu"] * S * 1e-3, W["wmfd"] * Mx[ok] / tg[ok][:, None]])
    d = np.r_[W["wn"] * np.ones(n), W["wu"] * np.full(n, SR * 1e-3), W["wmfd"] * np.ones(ok.sum())]
    ub = np.unique(kb)
    g = 10 ** (-1.0 * m[ub])
    g *= W["wl"] * MO / (g * F.m0(m[ub])).sum()
    xmin = np.zeros(len(rups))
    for b_, r in zip(ub, g):
        xmin[kb == b_] = r / (kb == b_).sum()
    x = toy.solve(G, d - G @ xmin) + xmin
    by = lambda msk: np.bincount(kb[msk], x[msk], minlength=m.size)
    rel = S @ x
    rel1 = S[:, nf == 1] @ x[nf == 1]
    return dict(m=m, tg=tg, x=x, kb=kb, single=by(nf == 1), linked=by(nf == 2), total=by(np.ones(len(rups), bool)), rel=rel, rel1=rel1, mmax=mmax)


one = toy.solve(np.vstack([toy.S / SR, toy.M[toy.gr > 0] / toy.gr[toy.gr > 0][:, None]]), np.r_[np.ones(n1), np.ones((toy.gr > 0).sum())])
one_rate = toy.by_bin(one)
for tag, linked, title in (("K", False, "two identical faults, NOT linked"), ("L", True, "two identical faults, linked by every run across the gap")):
    rups, nf, mw, S = build(linked)
    r = solve(rups, nf, mw, S)
    m, tg = r["m"], r["tg"]
    fig, axs = plt.subplots(1, 3, figsize=(17, 5), layout="constrained", width_ratios=[1.1, 1.1, 0.8])
    for ax, f, yl in ((axs[0], lambda v: v, "rate per 0.1 bin, per yr"), (axs[1], cum, "N(>= M) per yr")):
        ax.plot(m, f(tg), "-", color="0.6", lw=4, alpha=0.6, label=f"the target: truncated GR at the full moment of the two faults, Mmax {r['mmax']:.1f}")
        ax.plot(toy.m, 2 * f(one_rate), "--", color="k", lw=1.2, label="2 x the one-fault solution (step D)")
        ax.plot(m, np.where(r["single"] > 0, f(r["single"]), np.nan), "o-", color="C3", ms=3.5, label="single-fault ruptures, both faults")
        if linked:
            ax.plot(m, np.where(r["linked"] > 0, f(r["linked"]), np.nan), "s-", color="C1", ms=3.5, label=f"linked ruptures ({int((nf == 2).sum())} of them, Mw {mw[nf == 2].min():.1f}–{r['mmax']:.1f})")
            ax.plot(m, np.where(r["total"] > 0, f(r["total"]), np.nan), "-", color="k", lw=2, label="all ruptures")
        ax.set_yscale("log")
        ax.set_ylabel(yl)
        ax.set_xlabel("Mw")
        ax.grid(alpha=0.3)
    axs[0].legend(fontsize=8, loc="lower left")
    axs[0].set_ylim(5e-6, 1.5e-2)
    lab = ["fault 1", "fault 2"]
    s1 = np.array([r["rel1"][:n1].mean(), r["rel1"][n1:].mean()])
    s2 = np.array([r["rel"][:n1].mean(), r["rel"][n1:].mean()]) - s1
    left = SR - s1 - s2
    axs[2].bar(lab, s1, color="C3", label="single-fault ruptures")
    axs[2].bar(lab, s2, bottom=s1, color="C1", label="linked ruptures")
    axs[2].bar(lab, left, bottom=s1 + s2, color="0.7", label="unspent")
    for i in range(2):
        for v, b0 in ((s1[i], 0), (s2[i], s1[i]), (left[i], s1[i] + s2[i])):
            if v > 0.05:
                axs[2].text(i, b0 + v / 2, f"{v:.2f}", ha="center", va="center", fontsize=9)
    axs[2].set_ylabel(f"slip released, mm/yr (budget {SR:g} per fault)")
    axs[2].legend(fontsize=8, loc="upper right")
    axs[2].set_title("where each fault's slip went", fontsize=10, loc="left")
    q = r["total"][tg > 0] / tg[tg > 0]
    qq = q[r["total"][tg > 0] > 0]
    axs[1].text(0.02, 0.02, f"{len(rups)} ruptures; N(>= 6) {r['x'].sum():.4f} (target {tg.sum():.4f}); total / target in the filled bins {qq.min():.2f}–{qq.max():.2f}; "
                f"moment released {float((r['x'] * F.m0(mw)).sum()) / MO:.2f}" + (f"\nlinked ruptures: N(>= 6) {r['linked'].sum():.4f}, N(>= 7.3) {r['linked'][m >= 7.25].sum():.5f} (only they reach above 7.2)" if linked else ""),
                transform=axs[1].transAxes, fontsize=8, va="bottom", bbox=dict(fc="white", ec="0.7"))
    fig.suptitle(f"Step {tag}: {title}; 100 x 15 km each, 3 mm/yr, b 1; the inversion with the code's weights and floor, target at the full moment", x=0.01, ha="left", fontsize=11)
    fig.savefig(OUT / f"two_faults_{tag}.png", dpi=130)
    plt.close(fig)
    print(f"{tag}: ruptures {len(rups)} (linked {int((nf == 2).sum())}), Mmax {r['mmax']:.1f}, N6 {r['x'].sum():.4f} target {tg.sum():.4f}, single {r['single'].sum():.4f} linked {r['linked'].sum():.4f}, "
          f"moment {float((r['x'] * F.m0(mw)).sum()) / MO:.3f}, slip single {s1.round(2)} linked {s2.round(2)} left {left.round(2)}")
    print("   total/target", np.round(np.where(tg > 0, r["total"] / np.where(tg > 0, tg, 1), np.nan), 2))
