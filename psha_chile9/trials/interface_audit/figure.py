"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). One figure for the decision on the interface rates:
a) the 64 segmentations of the six limits scored on the record of Mw >= 7 (mean of the five score differences against the
seven segments, segmentations.py) against their number of rate units; b) expected (5-95 % band) and observed Mw >= 7 per
segment under the seven own fits, the two units and the full margin; c) N(>= 7) of a unit against its fit floor,
relative to the floor 5.0 (floors.py; stats-11 fits_floor.csv for the segments); d) interface PGA 475 yr of the tree now,
with the two units and with the full margin alone (hazard.py).

Usage: python trials/interface_audit/figure.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import INK, SERIES, apply, darkgrid

TD = Path(__file__).resolve().parent
ROOT = TD.parents[1]
COL = {"seven": "0.45", "two": SERIES[0], "margin": SERIES[1]}
LAB = {"seven": "seven segments, own fits (now)", "two": "two units: Valdivia | 37–15.5° S", "margin": "full margin, one fit"}
SEGS = [f"seg{i}" for i in range(1, 8)]
LAT = ["45.6–37", "37–32", "32–29.9", "29.9–26", "26–23.3", "23.3–19.1", "19.1–15.5"]
SITES = ["Arica", "Iquique", "Antofagasta", "Huasco coast", "La Serena", "Fray Jorge coast", "Los Vilos", "Valparaíso", "Concepción", "Valdivia",
         "Puerto Montt"]

apply()
f, ax = plt.subplots(2, 2, figsize=(12.5, 8.6))
# a
a = ax[0, 0]
s = pd.read_csv(TD / "segmentations.csv")
rng = np.random.default_rng(1)
a.scatter(s.units + rng.uniform(-0.18, 0.18, len(s)), s.mean_d, s=16, color="0.6", lw=0, zorder=2)
for code, k in ((63, "seven"), (1, "two"), (0, "margin")):
    r = s[s["code"] == code].iloc[0]
    a.scatter(r.units, r.mean_d, s=70, color=COL[k], zorder=3, label=LAB[k])
a.set_xlabel("number of rate units")
a.set_ylabel("gain in log-likelihood against the seven segments\n(mean of five scores of the Mw ≥ 7 record)")
a.set_title("a) the 64 segmentations of the six limits", fontsize=9.5, loc="left")
a.legend(fontsize=7.5, frameon=False, loc="upper right")
darkgrid(a)
# b
a = ax[0, 1]
r = pd.read_csv(TD / "audit_record.csv")
r = r[(r.M == 7.0) & r.unit.isin(SEGS)]
for j, (m, k) in enumerate((("own7", "seven"), ("G2", "two"), ("margin", "margin"))):
    v = r[r.model == m].set_index("unit").loc[SEGS]
    i = np.arange(7) + (j - 1) * 0.2
    a.vlines(i, v.lo.clip(lower=0.5), v.hi, color=COL[k], lw=1.1, alpha=0.7)
    a.plot(i, v.exp, "o", ms=5, color=COL[k], zorder=3)
o = r[r.model == "own7"].set_index("unit").loc[SEGS].obs
a.plot(np.arange(7), o, "o", ms=11, mfc="none", mec=INK, mew=1.3, zorder=4, label="observed")
a.set_yscale("log")
a.set_xticks(range(7), [f"{u}\n{l}° S" for u, l in zip(SEGS, LAT)], fontsize=6.5)
a.set_ylabel("events of Mw ≥ 7 inside the completeness windows")
a.set_title("b) expected (5–95 % band) and observed per segment (colours as in a)", fontsize=9.5, loc="left")
a.legend(fontsize=7.5, frameon=False, loc="lower left")
darkgrid(a)
# c
a = ax[1, 0]
fl = pd.read_csv(TD / "floors.csv")
st = pd.read_csv(ROOT / "runs/stats/stats-11/fits_floor.csv")
for u, lab, c, ls, lw in (("interface", "full margin", COL["margin"], "-", 2.0), ("m234567", "37–15.5° S", COL["two"], "-", 2.0),
                          ("seg1", "Valdivia (seg1)", COL["two"], "--", 2.0)):
    v = fl[fl.unit == u]
    a.plot(v.floor, v.N7 / v.N7.iloc[0], color=c, ls=ls, lw=lw, marker="o", ms=3.5, label=lab)
for u, lab in (("seg3", "seg3 Illapel"), ("seg7", "seg7"), ("seg6", "seg6"), ("seg5", "seg5")):
    v = st[(st.unit == u) & (st.floor >= 5.0)]
    a.plot(v.floor, v.N7 / v.N7.iloc[0], color="0.45", lw=1.0, marker="o", ms=2.5)
    a.text(v.floor.iloc[-1] + 0.03, (v.N7 / v.N7.iloc[0]).iloc[-1], lab, fontsize=6.5, color="0.35", va="center")
a.axhline(1, color=INK, lw=0.6)
a.set_xlim(4.95, 6.85)
a.set_xlabel("fit floor (Mw)")
a.set_ylabel("N(≥ 7) of the fit, relative to the floor 5.0")
a.set_title("c) is the fit from Mw 5 stable?", fontsize=9.5, loc="left")
a.legend(fontsize=7.5, frameon=False, loc="upper left")
darkgrid(a)
# d
a = ax[1, 1]
h = pd.read_csv(TD / "hazard.csv")
h = h[(h.imt == "PGA") & (h.rp == 475)].set_index("site").loc[SITES]
w = 0.27
for j, (c, k) in enumerate((("if_now", "seven"), ("if_two", "two"), ("if_margin", "margin"))):
    a.bar(np.arange(len(SITES)) + (j - 1) * w, h[c], w, color=COL[k], label={"seven": "tree now (if-06)", "two": "full margin 0.5 + two units 0.5",
                                                                           "margin": "full margin alone"}[k])
a.set_xticks(range(len(SITES)), [x.replace(" coast", "\ncoast").replace("Puerto ", "Pto. ") for x in SITES], fontsize=6.3, rotation=0)
a.set_ylabel("interface PGA 475 yr (g), tree mean, GMM set fit")
a.set_title("d) the interface tree", fontsize=9.5, loc="left")
a.legend(fontsize=7.5, frameon=False, loc="upper right")
darkgrid(a)
f.suptitle("Trial, not used: audit of the interface rates (5 Dec)", fontsize=10.5, x=0.01, ha="left")
f.tight_layout()
f.savefig(TD / "audit.png", dpi=200)
print(TD / "audit.png")
