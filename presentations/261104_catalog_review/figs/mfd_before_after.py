# Observed cumulative annual rates (1/T-weighted with the C4 completeness table of the fit) and the fitted GR at floor 5.5,
# Cabello magnitudes (v2, C4 B2) against corrected (v3, C4 B2), for the three subduction classes
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import A2, PAL, ROOT, save

sys.path.insert(0, str(ROOT / "psha_chile7" / "a2"))
EDGES = [1900.0, 1964.0, 1980.0, 2000.0, 2007.0, 2014.0, 2023.0]
CLS = ["slab_interface", "intra_slab", "slab_deep"]
CAT = {"Cabello et al. (2025)": ROOT / "results" / "cat_handler_2" / "frozen" / "2026-11-04" / "catalog.csv",
       "corrected": A2 / "homog" / "catalog_mw.csv"}
FIT = {"Cabello et al. (2025)": A2 / "v2" / "real_fits.csv", "corrected": A2 / "v3" / "real_fits.csv"}
COL = {"Cabello et al. (2025)": "0.15", "corrected": "#c51b7d"}
MS = np.arange(4.0, 9.01, 0.1)


def observed(ev, mc):
    """N(>=M)/yr: for each M, events of the periods complete at M over their total duration."""
    yr = ev["year"].to_numpy(float)
    m = ev["mag"].to_numpy(float)
    out = np.full(len(MS), np.nan)
    for i, x in enumerate(MS):
        n, t = 0, 0.0
        for p in range(6):
            if mc[p] <= x + 1e-9:
                n += int(((yr >= EDGES[p]) & (yr < EDGES[p + 1]) & (m >= x - 0.05)).sum())
                t += EDGES[p + 1] - EDGES[p]
        out[i] = n / t if t else np.nan
    return out


PAL.apply(9)
fig, ax = plt.subplots(1, 3, figsize=(6.3, 2.9), sharey=True)
for a, k in zip(ax, CLS):
    for lab in CAT:
        f = pd.read_csv(FIT[lab])
        f = f[(f["C"] == "C4") & (f["B"] == "B2") & (f["F"] == "F3_5.5") & (f["class"] == k) & (f["variant"] == "raw")].iloc[0]
        mc = [float(x) for x in f["mc"].split(",")]
        ev = pd.read_csv(CAT[lab], usecols=["year", "mag", "class"], low_memory=False)
        ev = ev[ev["class"] == k]
        o = observed(ev, mc)
        a.plot(MS, o, "o", ms=2.2, color=COL[lab], alpha=0.8, label=f"{lab}" if k == CLS[0] else None)
        x = np.arange(f["floor"], f["mmax"] + 1e-9, 0.1)
        a.plot(x, f["rate"] * 10 ** (-f["b"] * (x - f["floor"])), "-", color=COL[lab], lw=1.4)
        a.text(0.97, 0.90 if lab == "corrected" else 0.97, f"b {f['b']:.2f}, N(≥6) {f['n6']:.2f}, N(≥7) {f['n7']:.3f}", transform=a.transAxes,
               fontsize=7, color=COL[lab], ha="right", va="top")
    a.set(yscale="log", ylim=(3e-3, 300), xlim=(4, 9), xlabel="$M_w$")
    a.set_title(PAL.NAME[k], fontsize=9)
    a.axvline(5.5, color="0.6", lw=0.8, ls=":")
    if k == CLS[0]:
        a.legend(fontsize=7.5, loc="lower left", handletextpad=0.3)
ax[0].set_ylabel("N(≥M) per year")
fig.subplots_adjust(wspace=0.08)
save(fig, "mfd_before_after.png")
