"""Trial, not used by the pipeline (Brief IF_05). One figure for the segment-rule question: a) and b) expected Mw >= 7 and
Mw >= 8 per segment inside the completeness tables under each rule (marker) with its 5-95 % band (line), against the
observed count (ring); c) the interface tree's PGA 475 yr under each rule against the own fits at the seven sites.

Usage: python trials/segment_rule/figure.py (after rules.py and hazard.py table)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import INK, SERIES, apply, darkgrid

TD = Path(__file__).resolve().parent
RULES = {"own": "own fits (now)", "area": "margin shared by area", "switch": "own < Mw 7, area ≥ Mw 7",
         "gem_max": "larger of own and area (GEM)", "seismicity": "margin shared by Mw 5 seismicity"}
SEGS = [f"seg{i}" for i in range(1, 8)]
LAT = ["45.6–37", "37–32", "32–29.9", "29.9–26", "26–23.3", "23.3–19.1", "19.1–15.5"]
SITES = ["Fray Jorge coast", "Los Vilos", "La Serena", "Huasco coast", "Valparaíso", "Valdivia", "Puerto Montt"]

apply()
r, h = pd.read_csv(TD / "record.csv"), pd.read_csv(TD / "hazard.csv")
f, ax = plt.subplots(1, 3, figsize=(15, 4.6), gridspec_kw=dict(width_ratios=[1, 1, 1.1]))
dx = np.linspace(-0.3, 0.3, len(RULES))
for a, M in zip(ax[:2], (7.0, 8.0)):
    x = r[(r.M == M) & r.unit.isin(SEGS)]
    for j, (q, lab) in enumerate(RULES.items()):
        v = x[x.rule == q].set_index("unit").loc[SEGS]
        i = np.arange(len(SEGS)) + dx[j]
        a.vlines(i, v.lo.clip(lower=0.05), v.hi, color=SERIES[j], lw=1.0, alpha=0.6)
        a.plot(i, v.exp, "o", ms=4.5, color=SERIES[j], label=lab, zorder=3)
    o = x[x.rule == "own"].set_index("unit").loc[SEGS].obs
    a.plot(np.arange(len(SEGS)), o, "o", ms=11, mfc="none", mec=INK, mew=1.3, label="observed", zorder=4)
    a.set_yscale("log")
    a.set_xticks(range(len(SEGS)), [f"{s}\n{l}° S" for s, l in zip(SEGS, LAT)], fontsize=6.5)
    a.set_ylabel(f"events of Mw ≥ {M:g} inside the table")
    a.set_title(f"{'ab'[int(M == 8)]}) Mw ≥ {M:g}: expected (5–95 % band) and observed", fontsize=9, loc="left")
    darkgrid(a)
ax[0].legend(fontsize=6.5, loc="lower left", frameon=False)
a = ax[2]
y = h[h.site.isin(SITES)]
w = 0.8 / (len(RULES) - 1)
for j, q in enumerate(list(RULES)[1:]):
    v = y[y.rule == q].set_index("site").loc[SITES]
    a.bar(np.arange(len(SITES)) - 0.4 + w * (j + 0.5), v.interface_pct, w, color=SERIES[j + 1], label=RULES[q])
a.axhline(0, color=INK, lw=0.8)
a.set_xticks(range(len(SITES)), [s.replace(" coast", "\ncoast") for s in SITES], fontsize=6.5)
a.set_ylabel("interface PGA 475 yr against the own fits (%)")
a.set_title("c) the interface tree under each rule (colours as in a)", fontsize=9, loc="left")
darkgrid(a)
f.suptitle("Trial, not used: one rule for the segment rates (IF_05)", fontsize=10, x=0.01, ha="left")
f.tight_layout()
f.savefig(TD / "segment_rule.png", dpi=200)
print(TD / "segment_rule.png")
