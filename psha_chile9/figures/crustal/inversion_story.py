"""The UCERF3-form inversion told step by step on CR's toys (trials/u3_toy, read only): one fault of 100 x 15 km at
3 mm/yr cut into 5 km subsections, then two such faults; the same inputs, weights (page_2014 Table 1) and floor as
psha9.crustal.u3, so the numbers are CR's. The annealed solve and the moment-rate fix (trials/anneal,
trials/moment_fix, both on the LOFS) are shown on the toys as well. Writes figures/out/crustal/inversion_explanation/.

python figures/crustal/inversion_story.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm
from matplotlib.patches import Rectangle
from scipy import sparse

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "trials" / "u3_toy"))
sys.path.insert(0, str(ROOT / "figures"))
import toy
from style import BOX, box

from psha9.common import plots as P
from psha9.crustal import common as C, faults as F, u3 as U

OUT = "crustal/inversion_explanation"
W = C.CFG["multifault"]["u3"]
PU = plt.cm.Purples
MAIN, DARK, LIGHT, PALE = "#7b3294", "#3f007d", PU(0.5), PU(0.25)
TG = dict(color="0.25", ls="--", lw=1.0)
F1, F2 = P.SERIES[0], P.SERIES[2]
MW, RATE = r"$M_\mathrm{w}$", "Annual rate, 0.1 bin"
NOTE = dict(fontsize=5.5, va="top", ha="left", color="0.15")
L, Z, SR, n, MO = toy.L, toy.Z, toy.SR, toy.n, toy.MO
rups, nsub, mw, m, kb, Dm, S, M, order, gr = toy.rups, toy.nsub, toy.mw, toy.m, toy.kb, toy.D * 1e3, toy.S, toy.M, toy.order, toy.gr
start = np.array([a for a, b in rups])
k = len(rups)
pos = lambda v: np.where(v > 0, v, np.nan)


def tag(ax, s, x=0.0, y=1.02, ha="left"):
    ax.text(x, y, s, transform=ax.transAxes, fontsize=7, fontweight="bold", va="bottom" if y > 1 else "top", ha=ha)


def leg(ax, **kw):
    return box(ax.legend(**(BOX | dict(fontsize=5.5, handlelength=1.6) | kw)))


def mfd_ax(ax, lo=1e-5, hi=1e-1):
    P.darkgrid(ax)
    ax.set(yscale="log", ylim=(lo, hi), xlim=(5.95, m.max() + 0.05), xlabel=MW, ylabel=RATE)


def code_system(src, Sm, A, bud, tgt):
    """The system of psha9.crustal.u3 (code weights and floor) on a toy: G, d above the floor, the floor, bins."""
    t = np.zeros(F.NB)
    t[:tgt.size] = tgt
    return U.system(src, sparse.csr_matrix(Sm), A, bud, t, smooth=0.0, norm=None)


P.apply()
src = [dict(members=tuple(range(a, b)), mw=float(mw[i]), area=float(toy.area[i])) for i, (a, b) in enumerate(rups)]
half = gr * 0.5

# 01 the ruptures are the unknowns
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 2.5), layout="constrained", width_ratios=[1.25, 1])
a1.add_patch(Rectangle((0, 0), L, Z, fc="0.88", ec="0.2", lw=0.6))
for j in range(1, n):
    a1.plot([j * toy.SUB] * 2, [0, Z], color="0.45", lw=0.35)
a1.text(L / 2, Z / 2, f"{n} subsections of {toy.SUB:g} km", ha="center", va="center", fontsize=6)
a1.text(L / 2, Z + 2, f"One fault, {L:g} × {Z:g} km, {SR:g} mm/yr", ha="center", va="bottom", fontsize=6)
ex = [(0, 2), (3, 8), (6, 16), (0, n)]
for i, (a, b) in enumerate(ex):
    y = -5 - 4.2 * i
    a1.add_patch(Rectangle((a * toy.SUB, y), (b - a) * toy.SUB, 3, fc=PU(0.35 + 0.15 * i), ec="none"))
    a1.text(L + 3, y + 1.5, f"{(b - a) * toy.SUB:g} km, {MW} {mw[rups.index((a, b))]:.1f}", va="center", fontsize=5.5)
a1.text(0, -5 - 4.2 * len(ex) + 0.5, f"Every run of {toy.MIN_SUBS} or more subsections is a rupture:\n{k} ruptures, each with one magnitude and an unknown annual rate",
        fontsize=5.5, va="top")
a1.set(xlim=(-2, L + 38), ylim=(-5 - 4.2 * len(ex) - 9, Z + 6), aspect="equal")
a1.axis("off")
tag(a1, "a")
P.darkgrid(a2)
a2.plot(nsub * toy.SUB, mw, "o", ms=3, color=MAIN, mec="white", mew=0.3)
for mm in m:
    c = int((mw == mm).sum())
    a2.text(L + 6, mm, f"{c}" if c else "0", va="center", fontsize=5, color="0.2" if c else "#c0141c")
a2.text(L + 6, m.max() + 0.12, "Ruptures", fontsize=5, ha="center", va="bottom")
a2.set(xlim=(0, L + 14), ylim=(5.95, m.max() + 0.2), xlabel="Rupture length (km)", ylabel=f"{MW} (Le2010, 0.1 bin)")
a2.text(0.04, 0.97, "Bins 6.0, 6.1 and 6.4\nhold no rupture", transform=a2.transAxes, **NOTE)
tag(a2, "b")
P.save(fig, OUT, "01_ruptures")

# 02 the slip-rate rows
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 2.5), layout="constrained", width_ratios=[1, 1.35])
P.darkgrid(a1)
a1.plot(mw, Dm, "o", ms=3, color=MAIN, mec="white", mew=0.3)
a1.set(yscale="log", xlabel=MW, ylabel="Slip per event (mm)", ylim=(300, 3000))
a1.text(0.04, 0.97, f"$D = M_0 / (\\mu A)$\n{Dm[nsub == 2][0]:.0f} mm for 10 km, {Dm.max():.0f} mm for the whole fault", transform=a1.transAxes, **NOTE)
tag(a1, "a")
im = a2.imshow(np.where(S[:, order] > 0, S[:, order], np.nan), aspect="auto", cmap="Purples", interpolation="nearest", vmin=0, vmax=Dm.max())
a2.set(xlabel="Rupture (short to long)", ylabel="Subsection", xticks=[], yticks=[0, n - 1], yticklabels=["1", str(n)])
for s_ in a2.spines.values():
    s_.set_visible(False)
fig.colorbar(im, ax=a2, label="Slip per event (mm)", shrink=0.85, pad=0.02)
a2.text(0.02, 0.03, f"One row per subsection: $\\Sigma_i\\, S_{{ki}}\\, x_i = {SR:g}$ mm/yr\n{n} rows, {k} unknowns $x_i \\geq 0$", transform=a2.transAxes,
        fontsize=5.5, va="bottom", ha="left", bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
tag(a2, "b")
P.save(fig, OUT, "02_slip_rows")

# 03 the slip rows alone
xc = toy.solve(S, np.full(n, SR))
rc = toy.by_bin(xc)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 2.5), layout="constrained")
mfd_ax(a1)
a1.plot(m, gr, label="GR with the same moment (reference)", **TG)
a1.plot(m, pos(rc), "o-", ms=3, color=MAIN, mec="white", mew=0.3, label="Slip rows alone")
leg(a1, loc="lower left")
a1.text(0.04, 0.97, f"Slip met on every subsection ({(S @ xc).min():.2f} mm/yr)\n$N(\\geq 6)$ {xc.sum():.4f} against {gr.sum():.4f} for the GR\nThe slip fixes the moment, not the shape",
        transform=a1.transAxes, **NOTE)
tag(a1, "a")
P.darkgrid(a2)
a2.bar(np.arange(k), xc[order] * 1e4, width=1.0, color=MAIN)
a2.set(xlabel="Rupture (short to long)", ylabel="Annual rate × 10⁴, one rupture", xlim=(-2, k + 1))
a2.text(0.04, 0.97, f"{int((xc > 1e-12).sum())} of {k} ruptures carry a rate: one corner\nof the many splits that meet the slip", transform=a2.transAxes, **NOTE)
tag(a2, "b")
P.save(fig, OUT, "03_slip_rows_alone")

# 04 the MFD rows
ok = gr > 0
xd = toy.solve(np.vstack([S / SR, M[ok] / gr[ok][:, None]]), np.r_[np.ones(n), np.ones(ok.sum())])
rd = toy.by_bin(xd)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 2.5), layout="constrained")
mfd_ax(a1)
a1.plot(m, gr, label="Target: GR with the slip moment", **TG)
a1.plot(m, pos(rc), "o", ms=3, color=PALE, mec=LIGHT, mew=0.5, label="Slip rows alone")
a1.plot(m, pos(rd), "o-", ms=3, color=MAIN, mec="white", mew=0.3, label="Slip rows + MFD rows")
leg(a1, loc="lower left")
q = rd[rd > 0] / gr[rd > 0]
a1.text(0.04, 0.97, f"One row per bin: the rates of its ruptures add up to the GR\n{q.min():.2f}–{q.max():.2f} of the target where a rupture exists\nSlip released {(S @ xd).mean():.2f} of {SR:g} mm/yr",
        transform=a1.transAxes, **NOTE)
tag(a1, "a")
P.darkgrid(a2)
a2.bar(np.arange(k), xd[order] * 1e4, width=1.0, color=MAIN)
a2.set(xlabel="Rupture (short to long)", ylabel="Annual rate × 10⁴, one rupture", xlim=(-2, k + 1))
a2.text(0.04, 0.97, f"The sums per bin are fixed now;\nwhich ruptures carry them is not ({int((xd > 1e-12).sum())} of {k})", transform=a2.transAxes, **NOTE)
tag(a2, "b")
P.save(fig, OUT, "04_mfd_rows")

# 05 the system as the code writes it
ok = half > 0
G = np.vstack([W["wn"] * S / SR, W["wu"] * S * 1e-3, W["wmfd"] * M[ok] / half[ok][:, None]])
d = np.r_[W["wn"] * np.ones(n), W["wu"] * np.full(n, SR * 1e-3), W["wmfd"] * np.ones(ok.sum())]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 2.6), layout="constrained", width_ratios=[1, 0.05])
nrm = LogNorm(0.1, 1e5)
a1.imshow(np.where(G[:, order] > 0, G[:, order], np.nan), aspect="auto", cmap="Purples", norm=nrm, interpolation="nearest")
im = a2.imshow(d[:, None], aspect="auto", cmap="Purples", norm=nrm, interpolation="nearest")
for a in (a1, a2):
    for y in (n - 0.5, 2 * n - 0.5):
        a.axhline(y, color="0.2", lw=0.6)
    a.set_xticks([])
    for s_ in a.spines.values():
        s_.set_visible(False)
a1.set_yticks([n / 2 - 0.5, 1.5 * n - 0.5, 2 * n + ok.sum() / 2 - 0.5],
              [f"Slip ÷ slip rate\nweight {W['wn']:g}", f"Slip in m/yr\nweight {W['wu']:g}", f"MFD ÷ target\nweight {W['wmfd']:g}"])
a1.tick_params(axis="y", length=0)
a1.set_xlabel(f"Rupture (short to long), {k} unknowns $x$")
a2.set_xlabel("$d$")
a2.set_yticks([])
for y, v in ((n / 2, d[0]), (1.5 * n, d[n]), (2 * n + ok.sum() / 2, d[-1])):
    a2.text(0, y - 0.5, f"{v:g}", ha="center", va="center", fontsize=5.5, color="white" if v > 3 else "0.1")
fig.colorbar(im, ax=a2, label="Entry of $G$ and $d$", shrink=0.9, pad=0.15)
fig.text(0.01, -0.01, "Minimise $\\| G x - d \\|^2$ with every $x \\geq$ its floor. $d$ is what a full miss of a row costs: "
         f"{d[0]:g} on a slip row, {d[n]:g} in m/yr, {d[-1]:g} on an MFD row", fontsize=5.5, va="top", ha="left")
P.save(fig, OUT, "05_system")

# 06 a slip budget above the target: the weights decide
run = {}
for lab, (wn, wu, wm) in (("Equal weights", (1.0, 0.0, 1.0)), (f"Code weights ({W['wn']:g}, {W['wu']:g}, {W['wmfd']:g})", (W["wn"], W["wu"], W["wmfd"]))):
    Gw = np.vstack([wn * S / SR, wu * S * 1e-3, wm * M[ok] / half[ok][:, None]])
    dw = np.r_[wn * np.ones(n), wu * np.full(n, SR * 1e-3), wm * np.ones(ok.sum())]
    x = toy.solve(Gw, dw)
    run[lab] = (x, toy.by_bin(x), (S @ x).mean())
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 2.5), layout="constrained", width_ratios=[1.2, 1])
mfd_ax(a1)
a1.plot(m, gr, color="0.6", lw=0.8, label="GR with the slip moment")
a1.plot(m, half, label="Target: GR at half the moment", **TG)
for (lab, (x, r, _)), c, ms in zip(run.items(), (LIGHT, MAIN), (3, 3.5)):
    a1.plot(m, pos(r), "o-", ms=ms, color=c, mec="white", mew=0.3, label=lab)
leg(a1, loc="lower left")
a1.text(0.04, 0.97, "The slip asks for twice what the target allows:\nboth cannot hold", transform=a1.transAxes, **NOTE)
tag(a1, "a")
P.darkgrid(a2, minor=False)
y = np.arange(len(run))[::-1]
rel = np.array([v[2] for v in run.values()])
a2.barh(y, rel, color=[LIGHT, MAIN], height=0.55, label="Released")
a2.barh(y, SR - rel, left=rel, color="0.75", height=0.55, label="Unspent")
for yy, (lab, (x, r, rr)) in zip(y, run.items()):
    q = r[ok & (r > 0)] / half[ok & (r > 0)]
    a2.text(0.05, yy + 0.4, f"{lab}: {q.min():.2f}–{q.max():.2f} of the target", fontsize=5.5, va="bottom")
    a2.text(rr / 2, yy, f"{rr:.2f}", ha="center", va="center", fontsize=5.5, color="white")
    a2.text(rr + (SR - rr) / 2, yy, f"{SR - rr:.2f}", ha="center", va="center", fontsize=5.5)
a2.set(xlim=(0, SR), ylim=(-0.6, len(run) - 0.1), yticks=[], xlabel="Slip on every subsection (mm/yr)")
leg(a2, loc="lower right", bbox_to_anchor=(1, -0.02), ncol=2)
tag(a2, "b")
P.save(fig, OUT, "06_budget_above_target")

# 07 the floor (water level)
Gc, dc, xmin, kbc = code_system(src, S, toy.A, np.full(n, SR), half)
x0 = toy.solve(G, d)
_, xf, stf = U.solve(Gc, dc, xmin, kbc)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 2.5), layout="constrained")
mfd_ax(a1, 1e-6)
a1.plot(m, half, label="Target", **TG)
a1.plot(m, pos(toy.by_bin(xmin)), ":", color=LIGHT, lw=1.2, label=f"Floor: $b$ = 1 GR with {W['wl']:.0%} of the moment")
a1.plot(m, pos(toy.by_bin(x0)), "o", ms=4.5, mfc="none", mec=LIGHT, mew=0.8, label="No floor")
a1.plot(m, pos(toy.by_bin(xf)), "o-", ms=2.5, color=MAIN, mec="white", mew=0.3, label="With the floor")
leg(a1, loc="lower left")
a1.text(0.04, 0.97, f"The sums per bin do not change\n$N(\\geq 6)$ {x0.sum():.4f} without, {xf.sum():.4f} with the floor", transform=a1.transAxes, **NOTE)
tag(a1, "a")
P.darkgrid(a2)
i = np.arange(k)
a2.plot(i, pos(np.where(x0[order] > 1e-12, x0[order], 0)), "o", ms=3, mfc="none", mec=LIGHT, mew=0.6, label=f"No floor: {int((x0 > 1e-12).sum())} of {k} above zero")
a2.plot(i, xf[order], ".", ms=2.5, color=MAIN, label=f"With the floor: all, at least {xf.min():.0e}")
a2.plot(i, xmin[order], "-", color=DARK, lw=0.7, label="The floor")
a2.set(yscale="log", xlabel="Rupture (short to long)", ylabel="Annual rate, one rupture", xlim=(-2, k + 1), ylim=(1e-7, 1e-2))
leg(a2, loc="upper right")
a2.text(0.04, 0.97, "Every rupture keeps a small rate;\nthe solver works above it", transform=a2.transAxes, **NOTE)
P.save(fig, OUT, "07_floor")

# 08 two faults, not linked and linked (steps5: the gap of 1 km, the path rule of u3.sources)
n1, n2 = n, 2 * n
A2 = np.full(n2, L / n1 * Z)
MO2 = 2 * MO


def two(linked, sr=(SR, SR)):
    """Ruptures of two identical faults (and the linked runs across the gap), their slip matrix and fault labels."""
    rr, fl = [], []
    for f in (0, 1):
        for kk in range(toy.MIN_SUBS, n1 + 1):
            for a in range(n1 - kk + 1):
                rr.append((f * n1 + a, f * n1 + a + kk))
                fl.append(f)
    w = [F.on_grid(F.leonard(A2[a:b].sum(), 0.0)) for a, b in rr]
    if linked:
        for a in range(n1):
            for b in range(n1 + 1, n2 + 1):
                hi = F.on_grid(F.leonard(A2[a:b].sum(), 0.0))
                lo = max(F.on_grid(F.leonard(A2[a:n1].sum(), 0.0)), F.on_grid(F.leonard(A2[n1:b].sum(), 0.0))) + F.DM
                if hi >= lo - 1e-9:
                    rr.append((a, b))
                    fl.append(2)
                    w.append(hi)
    w = np.array(w)
    ar = np.array([A2[a:b].sum() for a, b in rr]) * 1e6
    Sm = np.zeros((n2, len(rr)))
    for j, (a, b) in enumerate(rr):
        Sm[a:b, j] = F.m0(w[j]) / (F.MU * ar[j]) * 1e3
    return dict(rups=rr, fl=np.array(fl), mw=w, area=ar, S=Sm, src=[dict(members=tuple(range(a, b)), mw=float(w[j]), area=float(ar[j])) for j, (a, b) in enumerate(rr)])


R2 = {}
for lab, linked in (("Not linked", False), ("Linked", True)):
    q = two(linked)
    mm = np.round(np.arange(F.MMIN, q["mw"].max() + 1e-9, F.DM), 1)
    cg, rg = F.mfd("al2", toy.B, q["mw"].max(), MO2)
    tg = F.grid(cg, rg, mm.size)
    Gq, dq, xq0, kq = code_system(q["src"], q["S"], A2, np.full(n2, SR), tg)
    _, x, _ = U.solve(Gq, dq, xq0, kq)
    by = lambda msk: np.bincount(kq[msk], x[msk], minlength=mm.size)[:mm.size]
    own = [(q["S"][:, q["fl"] == f] @ x[q["fl"] == f])[f * n1:(f + 1) * n1].mean() for f in (0, 1)]
    lk = [(q["S"][:, q["fl"] == 2] @ x[q["fl"] == 2])[f * n1:(f + 1) * n1].mean() for f in (0, 1)]
    R2[lab] = dict(q=q, m=mm, tg=tg, x=x, f1=by(q["fl"] == 0), f2=by(q["fl"] == 1), lk=by(q["fl"] == 2), tot=by(np.ones(len(x), bool)), own=own, lks=lk)
fig, axs = plt.subplots(1, 3, figsize=(6.9, 2.5), layout="constrained", width_ratios=[1, 1, 0.75])
for ax, (lab, r) in zip(axs[:2], R2.items()):
    P.darkgrid(ax)
    ax.plot(r["m"], r["tg"], label="Target", **TG)
    ax.plot(r["m"], pos(r["f1"]), "o-", ms=2.5, color=F1, mec="white", mew=0.3, label="Fault 1 alone")
    ax.plot(r["m"], pos(r["f2"]), "s--", ms=2, color=F2, lw=0.8, label="Fault 2 alone")
    if lab == "Linked":
        ax.plot(r["m"], pos(r["lk"]), "^-", ms=2.5, color=LIGHT, mec="white", mew=0.3, label="Linked ruptures")
    ax.plot(r["m"], pos(r["tot"]), "-", color=MAIN, lw=1.4, label="All ruptures")
    ax.set(yscale="log", ylim=(5e-6, 1e-1), xlim=(5.95, 7.55), xlabel=MW)
    tag(ax, lab, x=0.97, ha="right")
    q = r["q"]
    nl = int((q["fl"] == 2).sum())
    ax.text(0.04, 0.97, f"{len(q['rups'])} ruptures" + (f", {nl} across the gap\nonly they reach {MW} 7.3–{q['mw'].max():.1f}" if nl else f", $M_\\mathrm{{max}}$ {q['mw'].max():.1f}\nthe split between the twin faults is arbitrary"),
            transform=ax.transAxes, **NOTE)
axs[0].set_ylabel(RATE)
leg(axs[1], loc="lower left")
ax = axs[2]
P.darkgrid(ax, minor=False)
xx, lbl = [], []
for j, (lab, r) in enumerate(R2.items()):
    for f, c in ((0, F1), (1, F2)):
        p = j * 2.6 + f
        o, l_ = r["own"][f], r["lks"][f]
        ax.bar(p, o, color=c, width=0.8)
        ax.bar(p, l_, bottom=o, color=LIGHT, width=0.8)
        ax.bar(p, SR - o - l_, bottom=o + l_, color="0.75", width=0.8)
        for v, b0, tc in ((o, 0, "white"), (l_, o, "white"), (SR - o - l_, o + l_, "0.1")):
            if v > 0.15:
                ax.text(p, b0 + v / 2, f"{v:.2f}", ha="center", va="center", fontsize=5, color=tc)
        xx.append(p)
        lbl.append(f"F{f + 1}")
ax.set_xticks(xx, lbl)
for j, lab in enumerate(R2):
    ax.text(j * 2.6 + 0.5, -0.42, lab, ha="center", va="top", fontsize=5.5)
ax.set(ylim=(0, SR * 1.02), ylabel="Slip (mm/yr)")
h = [Rectangle((0, 0), 1, 1, color=c) for c in (F1, F2, LIGHT, "0.75")]
box(ax.legend(h, ["Own, fault 1", "Own, fault 2", "Linked", "Unspent"], loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=2, **(BOX | dict(fontsize=5))))
P.save(fig, OUT, "08_two_faults")

# 09 the exact solve is one corner (one fault, half-moment target, code weights and floor: the system of 07)
k7 = kb == int(round((7.0 - F.MMIN) / F.DM))
atf = xf <= xmin * (1 + 1e-6)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 2.6), layout="constrained")
P.darkgrid(a1)
jit = np.random.default_rng(0).uniform(-0.03, 0.03, k)
a1.plot(mw[atf] + jit[atf], xf[atf], "o", ms=2.2, color="0.6", mec="none", label="At the floor")
a1.plot(mw[~atf] + jit[~atf], xf[~atf], "o", ms=2.5, color=MAIN, mec="white", mew=0.25, label="Above the floor")
a1.plot(m, pos(half), label="Target (the bin total)", **TG)
a1.set(yscale="log", ylim=(1e-7, 1e-2), xlim=(5.95, m.max() + 0.05), xlabel=MW, ylabel="Annual rate, one rupture")
leg(a1, loc="lower left")
a1.text(0.04, 0.97, f"{int((~atf).sum())} of {k} ruptures above the floor carry the bins;\nthe rest sit on it (on the LOFS 305 of 42 649)", transform=a1.transAxes, **NOTE)
tag(a1, "a")
P.darkgrid(a2)
for ln, c, mk in zip(np.unique(nsub[k7]), (LIGHT, MAIN, DARK), ("o", "s", "^")):
    j = k7 & (nsub == ln)
    a2.plot(start[j] * toy.SUB, xf[j], mk + "-", ms=3, lw=0.7, color=c, mec="white", mew=0.3, label=f"{ln * toy.SUB:g} km")
a2.set(yscale="log", ylim=(1e-7, 1e-2), xlim=(-1.5, 37.5), xlabel="Rupture start along the fault (km)", ylabel="Annual rate, one rupture")
leg(a2, loc="center", bbox_to_anchor=(0.5, 0.45), title=f"{MW} 7.0 bin", title_fontsize=5.5)
a2.text(0.04, 0.97, f"The {int(k7.sum())} ruptures of the {MW} 7.0 bin: the {int((~atf[k7]).sum())} that touch a fault end\n"
        "carry the bin, the others sit on the floor. Other splits fit\nas well; the exact solver returns one corner of them", transform=a2.transAxes, **NOTE)
tag(a2, "b")
P.save(fig, OUT, "09_corner")

# 10 simulated annealing, averaged
_, xa, sa = U.anneal(Gc, dc, xmin, kbc, runs=10, iters=int(2e6), seed=0)
X = sa["X"] + xmin
eb = float(((Gc @ (xf - xmin) - dc) ** 2).sum())
big = mw >= 6.95
part = lambda x: (S[:, big] > 0).astype(float) @ x[big]
fig, axs = plt.subplots(1, 3, figsize=(6.9, 2.5), layout="constrained", width_ratios=[1, 1.1, 1])
ax = axs[0]
mfd_ax(ax)
ax.plot(m, half, label="Target", **TG)
ax.plot(m, pos(toy.by_bin(xf)), "o", ms=4.5, mfc="none", mec=DARK, mew=0.8, label="Exact solve")
ax.plot(m, pos(toy.by_bin(xa)), "s", ms=2.2, color=MAIN, label="Annealed, mean of 10")
leg(ax, loc="lower left")
ax.text(0.04, 0.97, "Same sums per bin;\nmisfit within " + f"{(sa['energies'].max() / eb - 1) * 100:.2f} %", transform=ax.transAxes, **NOTE)
tag(ax, "a")
ax = axs[1]
P.darkgrid(ax)
j = k7 & (nsub == 13)
for r in range(X.shape[0]):
    ax.plot(start[j] * toy.SUB, X[r][j], "-", color=PU(0.35), lw=0.5, label="One annealing run" if r == 0 else None)
ax.plot(start[j] * toy.SUB, xf[j], "o", ms=3.5, mfc="none", mec=DARK, mew=0.8, label="Exact solve")
ax.plot(start[j] * toy.SUB, xa[j], "s-", ms=2.5, color=MAIN, lw=1.3, label="Mean of 10 runs")
ax.set(yscale="log", ylim=(1e-7, 1e-1), xlim=(-1.5, 36.5), xlabel="Rupture start along the fault (km)", ylabel="Annual rate, one rupture")
leg(ax, loc="upper left", bbox_to_anchor=(0, 0.8))
ax.text(0.04, 0.97, f"The 65 km ruptures ({MW} 7.0): each run lands on\nanother split; the mean spreads the rate. Above the\n"
        f"floor: exact {(xf - xmin > 1e-12).mean():.0%}, runs {sa['above'].min():.0%}–{sa['above'].max():.0%}, mean {sa['above_mean']:.0%}",
        transform=ax.transAxes, **NOTE)
tag(ax, "b")
ax = axs[2]
P.darkgrid(ax)
xs = (np.arange(n) + 0.5) * toy.SUB
ax.step(xs, part(xf) * 1e4, where="mid", color=DARK, lw=0.8, ls="--", label="Exact solve")
ax.step(xs, part(xa) * 1e4, where="mid", color=MAIN, lw=1.3, label="Annealed mean")
ax.set(xlim=(0, L), ylim=(0, part(xf).max() * 1e4 * 1.45), xlabel="Along the fault (km)", ylabel=f"Rate of {MW} ≥ 7 × 10⁴, subsection")
leg(ax, loc="lower center")
ax.text(0.04, 0.97, "Where the large events happen\nmoves; the hazard follows it", transform=ax.transAxes, **NOTE)
tag(ax, "c")
P.save(fig, OUT, "10_annealing")

# 11 the moment-rate fix: one implied coupling coefficient on every budget (two faults, 3 and 0.5 mm/yr, not linked)
q = two(False)
srs = (SR, 0.5)
bud = np.r_[np.full(n1, srs[0]), np.full(n1, srs[1])]
mob = F.MU * (A2 * 1e6 * bud * 1e-3).sum()
mm = np.round(np.arange(F.MMIN, q["mw"].max() + 1e-9, F.DM), 1)
cg, rg = F.mfd("al2", toy.B, q["mw"].max(), mob / 3)
reach = np.bincount(np.rint((q["mw"] - F.MMIN) / F.DM).astype(int), minlength=mm.size)[:mm.size] > 0
tg = np.where(reach, F.grid(cg, rg, mm.size), 0.0)
cc = (tg * F.m0(mm)).sum() / mob
R3 = {}
for lab, bb in (("No fix", bud), (f"Fix, budgets × {cc:.2f}", bud * cc)):
    Gq, dq, xq0, kq = code_system(q["src"], q["S"], A2, bb, tg)
    _, x, _ = U.anneal(Gq, dq, xq0, kq, runs=10, iters=int(2e6), seed=0)
    rel = q["S"] @ x
    R3[lab] = dict(x=x, f=[np.bincount(kq[q["fl"] == f], x[q["fl"] == f], minlength=mm.size)[:mm.size] for f in (0, 1)],
                   rel=[rel[:n1].mean(), rel[n1:].mean()], tot=np.bincount(kq, x, minlength=mm.size)[:mm.size])
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.9, 2.6), layout="constrained", width_ratios=[1.1, 1])
P.darkgrid(a1)
a1.plot(mm, pos(tg), **TG)
for (lab, r), ls, mk in zip(R3.items(), ("--", "-"), ("o", "s")):
    for f, c in ((0, F1), (1, F2)):
        a1.plot(mm, pos(r["f"][f]), mk, ls=ls, ms=2.4, lw=0.8 if ls == "--" else 1.1, color=c, mfc="none" if ls == "--" else c, mew=0.6)
a1.plot(mm, pos(R3[f"Fix, budgets × {cc:.2f}"]["tot"]), "-", color=MAIN, lw=1.3, alpha=0.8)
a1.set(yscale="log", ylim=(1e-5, 1e-1), xlim=(5.95, mm.max() + 0.05), xlabel=MW, ylabel=RATE)
h = [plt.Line2D([], [], color=F1, marker="o", ms=2.4, lw=0, label=f"Fault 1, {srs[0]:g} mm/yr"), plt.Line2D([], [], color=F2, marker="o", ms=2.4, lw=0, label=f"Fault 2, {srs[1]:g} mm/yr"),
     plt.Line2D([], [], color=MAIN, lw=1.3, label="Both faults"), plt.Line2D([], [], color="0.3", ls="--", lw=0.8, mfc="none", marker="o", ms=2.4, label="No fix"),
     plt.Line2D([], [], color="0.3", ls="-", lw=1.1, marker="s", ms=2.4, label="Fix"), plt.Line2D([], [], label="Target, a third of the slip moment", **TG)]
box(a1.legend(handles=h, loc="upper left", bbox_to_anchor=(0, 0.86), ncol=2, **(BOX | dict(fontsize=5, handlelength=2.0))))
a1.text(0.04, 0.97, "Both cases sit on the target (annealed, mean of 10);\nthe fix moves rate from the slow fault to the fast one", transform=a1.transAxes, **NOTE)
tag(a1, "a")
P.darkgrid(a2, minor=False)
for j, (lab, r) in enumerate(R3.items()):
    for f, c in ((0, F1), (1, F2)):
        v = r["rel"][f] / srs[f]
        a2.bar(j * 2.6 + f, v, color=c, width=0.8, alpha=0.55 if j == 0 else 1.0)
        a2.text(j * 2.6 + f, v + 0.02, f"{v:.2f}", ha="center", va="bottom", fontsize=5.5)
    a2.text(j * 2.6 + 0.5, -0.13, lab, ha="center", va="top", fontsize=5.5)
a2.axhline(cc, color=DARK, lw=0.8, ls=":")
a2.text(1.8, cc + 0.02, f"$c$ = {cc:.2f}", fontsize=5.5, color=DARK, ha="center", va="bottom")
a2.set_xticks([0, 1, 2.6, 3.6], ["F1", "F2", "F1", "F2"])
a2.set(ylim=(0, 1.3), yticks=np.arange(0, 1.01, 0.2), xlim=(-0.6, 4.2), ylabel="Slip released / slip rate")
a2.text(0.02, 0.97, "$c$ = moment of the target / moment of the budget\nNo fix: the slow fault is filled first, the fast one keeps\nthe unspent slip. Fix: every budget × $c$, every fault releases $c$",
        transform=a2.transAxes, **NOTE)
tag(a2, "b")
P.save(fig, OUT, "11_moment_fix")

print(f"C carriers {int((xc > 1e-12).sum())}, N6 {xc.sum():.4f}; D N6 {xd.sum():.4f} slip {(S @ xd).mean():.3f} carriers {int((xd > 1e-12).sum())}")
print("E", {kk: (round(v[2] / SR, 2)) for kk, v in run.items()}, "F N6", round(x0.sum(), 4), round(xf.sum(), 4), stf["solver"])
for lab, r in R2.items():
    print(lab, len(r["x"]), "N6 %.4f target %.4f" % (r["x"].sum(), r["tg"].sum()), "own", np.round(r["own"], 2), "linked", np.round(r["lks"], 2))
print("anneal energy exact %.4f runs %.4f-%.4f mean %.4f" % (eb, sa["energies"].min(), sa["energies"].max(), sa["energy"]))
print("fix c %.3f" % cc, {kk: np.round(np.array(v["rel"]) / srs, 3) for kk, v in R3.items()}, {kk: np.round(v["tot"][tg > 0] / tg[tg > 0], 3) for kk, v in R3.items()})
