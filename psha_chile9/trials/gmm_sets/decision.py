"""Trial, not used: the GMM_02 decision figure. Top: bias of each set (equal-weight mean of its members) per Mw band and
near source, with 90 % intervals. Bottom: hazard of each set over haz-07's fit at the 25 sites, 475 yr."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P

T = Path(__file__).resolve().parent
P.apply(11)
b = pd.read_csv(T / "set_bias.csv")
h = pd.read_csv(T / "hazard_sets.csv")
SETS = {"fit": P.INK, "fit65": P.SERIES[1], "proposed": P.SERIES[0], "csn": P.SERIES[3]}
SUBS = ["Mw 5.0–6.0", "Mw 6.0–6.5", "Mw 6.5–7.5", "Mw ≥ 7.5", "Mw ≥ 6.5", "near < 60 km"]
IMTS = ["PGA", "SA(0.2)", "SA(1.0)"]
fig, axs = plt.subplots(3, 3, figsize=(14, 11), gridspec_kw={"height_ratios": [1, 1, 1.3]})
for r, cls in enumerate(["interface", "inslab"]):
    for c, imt in enumerate(IMTS):
        a = axs[r, c]
        a.axhline(0, color=P.INK, lw=0.8)
        a.axhspan(-0.2, 0.2, color=P.INK, alpha=0.06, lw=0)
        for j, (s, col) in enumerate(SETS.items()):
            f = b[(b.cls == cls) & (b.set == s) & (b.imt == imt)].set_index("subset").reindex(SUBS)
            x = np.arange(len(SUBS)) + (j - 1.5) * 0.16
            a.errorbar(x, f.bias, 1.645 * f.se, fmt="o", ms=4, lw=1.1, color=col, label=s)
        n = b[(b.cls == cls) & (b.set == "fit") & (b.imt == imt)].set_index("subset").reindex(SUBS).n_ev
        a.set_xticks(range(len(SUBS)), [f"{s}\n({k:.0f})" if k == k else f"{s}\n(0)" for s, k in zip(SUBS, n)], fontsize=7.5)
        a.set_ylim(-1.1, 0.8)
        a.set_title(f"{'in-slab' if cls == 'inslab' else cls}, {imt}")
        P.darkgrid(a)
    axs[r, 0].set_ylabel("set bias ln(obs/pred)")
axs[0, 0].legend(fontsize=8, loc="lower left")
f0 = h[(h.set == "fit") & (h.rp == 475)].set_index(["site", "imt"])
order = list(dict.fromkeys(h.site))
SH = {"fit65": P.SERIES[1], "proposed": P.SERIES[0], "csn_nga_crustal": P.SERIES[2], "csn": P.SERIES[3]}
for c, imt in enumerate(IMTS):
    a = axs[2, c]
    a.axvline(1, color=P.INK, lw=0.8)
    a.axvspan(0.95, 1.05, color=P.INK, alpha=0.06, lw=0)
    for j, (s, col) in enumerate(SH.items()):
        g = h[(h.set == s) & (h.rp == 475) & (h.imt == imt)].set_index("site").total
        q = g.reindex(order) / f0.xs(imt, level="imt").total.reindex(order)
        a.scatter(q.clip(upper=2.0), np.arange(len(order)) + (j - 1.5) * 0.18, s=14, color=col,
                  marker=">" if s == "csn" else "o", label=s.replace("_", " "))
    a.set_xlim(0.6, 2.05)
    a.set_yticks(range(len(order)), order if c == 0 else [], fontsize=7.5)
    a.invert_yaxis()
    a.set_xlabel(f"{imt} 475 yr / fit (csn clipped at 2)")
    P.darkgrid(a)
axs[2, 2].legend(fontsize=8, loc="lower right")
fig.suptitle("GMM_02: set bias per Mw band (shaded ±0.2) and hazard over haz-07 fit at the 25 sites; trial, not used",
             x=0.01, ha="left", fontsize=12)
fig.tight_layout()
fig.savefig(T / "decision.png", dpi=150, bbox_inches="tight")
