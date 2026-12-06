"""Toy SHERIFS runs for Pablo (28 Nov; trial, not used): one fault, then two faults, each without background (shares 1)
and with the default share table BG_1, against the single-fault forms at the same Mmax and moment.

python trials/sherifs_toy/toy.py <step>      steps: 1 one fault / no bg, 2 one fault / BG_1, 3 two faults unlinked / no bg,
                                             4 two faults linked / no bg, 5 two faults linked / BG_1
"""
import math
import pickle
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.crustal import faults as F
from psha9.crustal import multifault as MF

OUT = Path(__file__).parent
Z, SR, B, DSR, SCL = 15.0, 3.0, 1.0, 0.001, "Le2010"
LAT, L, GAP = -40.0, 100.0, 1.0
KM = 111.32 * math.cos(math.radians(LAT))
MU = 30e9
BG = {"none": [1.0] * 9, "BG_1": [0.1, 0.1, 0.1, 0.1, 0.4, 0.6, 0.75, 0.95, 0.999]}
R_M = [4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 10.0]
STEPS = {1: ("one fault", 1, "none", []), 2: ("one fault", 1, "BG_1", []), 3: ("two faults, not linked", 2, "none", []),
         4: ("two faults, linked", 2, "none", [[0, 1]]), 5: ("two faults, linked", 2, "BG_1", [[0, 1]])}
FORMS = {"al2": "truncated GR (= Anderson & Luco 2)", "al1": "Anderson & Luco 1 (GR with a step at Mmax)", "al3": "Anderson & Luco 3", "yc": "Youngs & Coppersmith"}
K0 = 10 ** 0.05  # SHERIFS converts with 10^(1.5 M + 9.1), psha9 with 9.05; the forms here use the SHERIFS constant


def model(nf):
    tr = [[(-73.0 + k * (L + GAP) / KM, LAT), (-73.0 + (k * (L + GAP) + L) / KM, LAT)] for k in range(nf)]
    return pd.DataFrame(dict(trace=tr, dip=90.0, rake=0.0, sr=SR, fid=range(nf), main=1))


def sherifs(name, s, bg, chains):
    MF.SH = dict(MF.SH, bg=bg, bg_shares=BG[bg], dsr=DSR, mmin=6.0, runs=1)
    w = MF.workdir(OUT)
    bud = MF.budget(s, 1.0)
    if not (w / name / "ssm" / "lt_branches_id.txt").exists():
        MF.write_run(w, name, "TOY", s, bud, Z, SCL, chains, B)
        MF.run(w, name, OUT / f"{name}.log")
    mags, flt, mem, sc, left = MF.read_run(w, name, len(s), bud)
    b = next(int(l.split("\t")[0]) for l in (w / name / "ssm" / "lt_branches_id.txt").read_text().splitlines() if l[:1].isdigit())
    p = pickle.load(open(w / name / "ssm" / f"log_b_{b}" / "mfd_1.pkl", "rb"))
    bgr = np.asarray(p[0], float)[: len(mags)]
    mx = [float(l.split("\t")[-1]) for l in next((w / name / "LOG").glob("*Log_Mmax*")).read_text().splitlines()]
    log = (OUT / f"{name}.log").read_text()
    rule = [l.strip() for l in log.splitlines() if l.startswith("set target") or l.startswith("ratio")]
    return dict(mags=mags, flt=flt, sc=sc, mem=mem, bg=bgr, left=left, mmax=mx, rule=rule, log=log)


def forms(mx, mo):
    return {k: F.mfd(k, B, mx, mo) for k in FORMS}


def cum(r):
    return np.cumsum(r[::-1])[::-1]


def figure(step, s, r):
    title, nf, bg, chains = STEPS[step]
    mo1 = MU * L * 1e3 * Z * 1e3 * SR * 1e-3
    m1 = r["mmax"][0]
    fm = forms(m1, mo1 * nf / K0)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8), layout="constrained")
    for ax, f, yl in zip(axs, (lambda x: x, cum), ("incremental rate (per yr, 0.1 bins)", "cumulative rate N(>= M) per yr")):
        for k, (cc, rr) in fm.items():
            ax.plot(cc, f(rr), "-" if k == "al2" else ":", lw=4 if k == "al2" else 1.2, alpha=0.35 if k == "al2" else 1, label=f"{FORMS[k]}, Mmax {m1:.1f}, full moment of {nf} fault{'s' if nf > 1 else ''}")
        tot = r["flt"].sum(0)
        ax.plot(r["mags"], f(tot), "-", color="C3", lw=1.5, label=f"SHERIFS single-fault rates{' (sum of 2)' if nf == 2 else ''}")
        if len(r["mem"]):
            ax.plot(r["mags"], f(r["sc"].sum(0)), "-", color="C1", lw=2, label=f"SHERIFS two-fault rupture, Mmax {r['mmax'][nf]:.1f}")
            tot = tot + r["sc"].sum(0)
            ax.plot(r["mags"], f(tot), "-", color="k", lw=1.2, label="SHERIFS all ruptures")
        if bg != "none":
            ax.plot(r["mags"], f(r["bg"]), "--", color="C0", lw=1.5, label="SHERIFS background (its own, from the share table)")
            ax.plot(r["mags"], f(tot + r["bg"]), "-", color="C2", lw=1.2, label="SHERIFS ruptures + background")
        ax.set_yscale("log")
        ax.set_xlabel("Mw")
        ax.set_ylabel(yl)
        ax.grid(alpha=0.3)
    conv = 1 - np.average(r["left"], weights=np.ones(nf))
    axs[0].legend(fontsize=7.5, loc="lower left")
    txt = f"{'; '.join(r['rule'])}\nslip converted {100 * conv:.0f} % (rest NMS)"
    axs[1].text(0.02, 0.02, txt, transform=axs[1].transAxes, fontsize=7.5, va="bottom")
    fig.suptitle(f"Step {step}: {title}, {L:g} x {Z:g} km each, {SR:g} mm/yr, b {B:g}, {SCL} on area; SHERIFS background: "
                 f"{'none (shares = 1)' if bg == 'none' else 'default table BG_1 (0.4 on faults at Mw 6 ... 0.95 at 7.5)'}", x=0.01, ha="left", fontsize=10)
    fig.savefig(OUT / f"step{step}.png", dpi=150)
    return fig


if __name__ == "__main__":
    step = int(sys.argv[1])
    title, nf, bg, chains = STEPS[step]
    s = model(nf)
    r = sherifs(f"step{step}_{nf}f_{bg}", s, bg, chains)
    figure(step, s, r)
    print(f"step {step}: {title}, bg {bg}; Mmax per rupture {r['mmax']}; ", *r["rule"], sep="\n  ")
    print(f"  N(>=6) ruptures {r['flt'].sum() + r['sc'].sum():.4g}  background {r['bg'].sum():.4g}  slip left per fault {np.round(r['left'], 2)}")
    print(f"  moment: faults mu A s = {nf * MU * L * 1e3 * Z * 1e3 * SR * 1e-3:.3g} N m/yr; converted (SHERIFS constant) = {(K0 * F.m0(r['mags']) * (r['flt'].sum(0) + r['sc'].sum(0))).sum():.3g}")
