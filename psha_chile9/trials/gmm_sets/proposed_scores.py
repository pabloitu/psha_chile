"""Trial, not used: LLH and residuals of the models of `proposed` in gmm-03, with Montalva 2017 (a middle model on
Mw >= 6.5) and Idini 2017 (a bad one) for reference. Four figures, interface left, in-slab right: LLH (16-84 % event
bootstrap) and bias c (90 %) at the mapped periods on all events and Mw >= 6.5; c + δB per Mw band and δWS against
Rrup (Mw 6.5-9.5) at PGA."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P

R = Path(__file__).resolve().parents[2] / "runs/gmm/gmm-03"
T = Path(__file__).resolve().parent
P.apply(11)
m = pd.read_csv(R / "model_table.csv")
tb = pd.read_csv(R / "trends_bins.csv")
SETS = {"interface": ["P20_SA", "AG20_SAM", "Z16", "M17", "I17"], "inslab": ["P20_SA", "Z16", "M17", "I17"]}
COL = {"P20_SA": P.SERIES[0], "AG20_SAM": P.SERIES[1], "Z16": P.SERIES[2], "M17": "#8a8a8a", "I17": "#3a3a3a"}
LAB = {"P20_SA": "Parker 2020 SA (SA_S)", "AG20_SAM": "Abrahamson–Gülerce 2020 SAM", "Z16": "Zhao 2016",
       "M17": "Montalva 2017 (middle, out)", "I17": "Idini 2017 (bad, out)"}
LS = {"M17": "--", "I17": ":"}
IMTS = ["PGA", "SA(0.2)", "SA(1.0)"]
NAME = {"interface": "interface", "inslab": "in-slab"}


def frame(title):
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.6))
    fig.suptitle(title, x=0.01, ha="left", fontsize=12)
    return fig, axs


def done(fig, axs, name, zero=True):
    for a, cls in zip(axs, SETS):
        if zero:
            a.axhline(0, color=P.INK, lw=0.8)
        a.set_title(NAME[cls], fontsize=11)
        P.darkgrid(a)
    axs[0].legend(fontsize=8, loc="best")
    fig.tight_layout()
    fig.savefig(T / f"proposed_{name}.png", dpi=150, bbox_inches="tight")


def points(col, ylab, name, title, zero, err):
    fig, axs = frame(title)
    for a, (cls, ks) in zip(axs, SETS.items()):
        for j, k in enumerate(ks):
            for s, mk in (("all", "o"), ("m65", "s")):
                f = m[(m.cls == cls) & (m.gmm == k) & (m.subset == s)].set_index("imt").reindex(IMTS)
                x = np.arange(3) + (j - (len(ks) - 1) / 2) * 0.13 + (0.035 if s == "m65" else -0.035)
                a.errorbar(x, f[col], err(f), fmt=mk, ms=5, color=COL[k], mfc=COL[k] if s == "m65" else "white",
                           lw=1, label=LAB[k] if s == "m65" else None)
        a.set_xticks(range(3), IMTS)
        a.set_ylabel(ylab)
    done(fig, axs, name, zero)


points("llh", "LLH (lower is better)", "1_llh",
       "1. LLH per model, 16–84 % over event resamples; open: all events, filled: Mw ≥ 6.5", False,
       lambda f: [f.llh - f.llh_16, f.llh_84 - f.llh])
points("bias", "bias c = ln(obs / pred)", "2_bias",
       "2. Bias per model, 90 %; open: all events, filled: Mw ≥ 6.5; below 0 the model predicts too high", True,
       lambda f: 1.645 * f.bias_se)

for var, band, name, xl, title in (
        ("mw", "all", "3_bias_mw", "Mw", "3. Bias per Mw band (event terms c + δB), PGA, 90 %"),
        ("rrup", "6.5–9.5", "4_dws_rrup", "Rrup (km)",
         "4. Within-event residual δWS against distance, Mw 6.5–9.5, PGA, 90 %")):
    fig, axs = frame(title)
    for a, (cls, ks) in zip(axs, SETS.items()):
        for j, k in enumerate(ks):
            g = tb[(tb.cls == cls) & (tb.gmm == k) & (tb.imt == "PGA") & (tb["var"] == var) & (tb.band == band)]
            x = g.x * (1 + 0.015 * (j - 2)) if var == "rrup" else g.x + 0.02 * (j - 2)
            a.errorbar(x, g["mean"], 1.645 * g.se, fmt="o", ms=4, color=COL[k], lw=1.2, ls=LS.get(k, "-"),
                       label=LAB[k])
        a.set_xlabel(xl)
        a.set_ylabel("c + δB" if var == "mw" else "δWS")
        if var == "rrup":
            a.set_xscale("log")
            a.set_xticks([30, 60, 100, 200], ["30", "60", "100", "200"])
            a.minorticks_off()
    done(fig, axs, name)
