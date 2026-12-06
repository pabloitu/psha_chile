"""Partitioning of the slip budget across latitude (trial, not used): at each latitude the traces that cross it, their
summed slip rate (the budget per unit of ψ, as the model books it) and the summed rate the catalogue supports (times
the implied coupling of the inversion), against the published LOFS rates (psha_chile8 model/faults/REPORT_D16.md:
Wang et al. 2007 GPS sliver 6.5 mm/yr; Astudillo-Sotomayor et al. 2021 Holocene 18.8 ± 2 at Liquiñe; De Pascale et
al. 2021 11.6–24.6 south of 45° S; none read here).

python trials/partition/latitude.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from psha9.common.plots import SERIES, CLASS_COLOR, apply, darkgrid
from psha9.crustal import build as B, common as C, faults as F, join as J, multifault as MF

OUT = Path(__file__).parent
C_IMPLIED = 0.338


def crossing(s, lat):
    lo = np.array([np.asarray(t)[:, 1].min() for t in s.trace])
    hi = np.array([np.asarray(t)[:, 1].max() for t in s.trace])
    return (lo <= lat) & (hi >= lat)


def main():
    apply(size=10)
    S_ = {k: MF.system(k) for k in MF.SY}
    sA, _ = F.load("A", pad=C.MODEL["reference"]["fault_pad"])
    s = S_["lofs"]
    x = sA[B.mf_other(S_, sA) & J.unit_masks(sA)["lofs"]]
    lats = np.arange(-47.0, -37.0, 0.05)
    tot = np.array([s.sr.to_numpy()[crossing(s, y)].sum() for y in lats])
    cnt = np.array([crossing(s, y).sum() for y in lats])
    main_ = np.array([s.sr.to_numpy()[crossing(s, y) & (s.sr.to_numpy() >= 2)].sum() for y in lats])
    nmain = np.array([(crossing(s, y) & (s.sr.to_numpy() >= 2)).sum() for y in lats])
    oth = np.array([x.sr.to_numpy()[crossing(x, y)].sum() for y in lats])
    print("lat    traces  main  sum sr (main)  +22   x c")
    for y in np.arange(-46.5, -37.5, 0.5):
        i = np.argmin(np.abs(lats - y))
        print(f"{y:6.1f}  {cnt[i]:3d}  {nmain[i]:3d}  {tot[i]:5.1f} ({main_[i]:4.1f})  {tot[i] + oth[i]:5.1f}  {tot[i] * C_IMPLIED:4.1f}")
    on = cnt > 0
    print(f"traces crossing a latitude: {cnt[on].min()}-{cnt[on].max()} (main traces {nmain[on].min()}-{nmain[on].max()}); summed slip rate {tot[on].min():.1f}-{tot[on].max():.1f} mm/yr, median {np.median(tot[on]):.1f}; times c {np.median(tot[on]) * C_IMPLIED:.1f}")

    fig, axs = plt.subplots(1, 2, figsize=(11, 6), layout="constrained", sharey=True, width_ratios=[1, 2])
    ax = axs[0]
    ax.plot(cnt, lats, color=SERIES[1], lw=1.6, label="All traces")
    ax.plot(nmain, lats, color=SERIES[1], lw=1.6, ls="--", label="Traces at 3 mm/yr")
    ax.set_xlabel("Traces crossing the latitude"); ax.set_ylabel("Latitude")
    ax.legend(frameon=False, fontsize=8); darkgrid(ax)
    ax = axs[1]
    ax.plot(tot, lats, color=SERIES[1], lw=2, label="Summed slip rate, LOFS traces")
    ax.plot(tot + oth, lats, color=SERIES[2], lw=1.4, ls="--", label="With the 22 off-system faults")
    ax.plot(tot * C_IMPLIED, lats, color=SERIES[3], lw=2, label=f"Summed rate × c, c {C_IMPLIED:.2f}")
    ax.axvline(6.5, color="0.3", lw=1, ls=":", label="GPS sliver rate 6.5 (Wang 2007)")
    ax.errorbar(18.8, -39.7, xerr=2.0, fmt="D", color="0.3", ms=6, capsize=3, label="Holocene, Liquiñe 18.8 ± 2 (Astudillo-Sotomayor 2021)")
    ax.plot([11.6, 24.6], [-45.5, -45.5], color="0.3", lw=3, solid_capstyle="butt", label="South of 45° S, 11.6–24.6 (De Pascale 2021)")
    ax.set_xlabel("Slip rate, mm/yr"); ax.set_xlim(0, 40)
    ax.legend(frameon=False, fontsize=8, loc="upper right"); darkgrid(ax)
    fig.savefig(OUT / "latitude.png", dpi=150)


if __name__ == "__main__":
    main()
