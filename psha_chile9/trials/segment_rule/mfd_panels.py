"""Trial, not used by the pipeline (Brief IF_05; Pablo, 4 Dec: "las MFD de todos los segmentos, incluido el grande").
N(>= M) per year of the full margin and the seven segments under the segment rules of rules.py (own fit, margin shared
by area, the switch at Mw 7), with the observed rates inside each unit's table (stats.geodetic.observed). The margin
panel adds the moment-constrained list of the tree (if-06, rule H chi 0.8) and the seven segments summed.

Writes trials/segment_rule/mfd_panels.png. Usage: python trials/segment_rule/mfd_panels.py
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD)); sys.path.insert(0, str(TD.parent / "interface_bridge"))
import rules as RU
import complete as CP

from psha9.common.plots import INK, SERIES, apply, darkgrid
from psha9.interface import mfd as MF
from psha9.stats import geodetic as GD
from psha9.stats import gr as G

LAB = {"own": "own fit (now)", "area": "margin shared by area", "switch": "switch: own < Mw 7, area ≥ Mw 7"}
COL = {"own": SERIES[0], "area": SERIES[1], "switch": SERIES[2]}
LS = {"own": "-", "area": "--", "switch": "-"}
LW = {"own": 1.3, "area": 1.3, "switch": 2.2}
NAME = {"seg1": "seg1 45.6–37° S", "seg2": "seg2 37–32° S", "seg3": "seg3 32–29.9° S", "seg4": "seg4 29.9–26° S",
        "seg5": "seg5 26–23.3° S", "seg6": "seg6 23.3–19.1° S", "seg7": "seg7 19.1–15.5° S"}
GRID = np.round(np.arange(5.0, 10.0 + 1e-9, G.DM), 2)


def cum(c, n):
    return np.array([n[c > m - G.DM / 2 + 1e-6].sum() for m in GRID])


def geo08():
    t = (RU.IF6 / "if_margin_full_own_taper_ml_geo08_strasser.xml").read_text()
    a = t.index('id="interface_margin_full_own_taper_ml_geo08_strasser"')
    s = t[a:t.index("</complexFaultSource>", a)]
    m0, r = float(re.search(r'minMag="([^"]+)"', s)[1]), np.array(re.search(r"<occurRates>([^<]*)</occurRates>", s)[1].split(), float)
    return np.round(m0 + G.DM * np.arange(len(r)), 2), r


d, U, T, te = CP.setup()
nn = pd.read_csv(CP.ST / "declustered_nn.csv")
mn = d.event_id.map(dict(zip(nn.event_id, nn.mainshock))).fillna(True).astype(bool)
fm, fs = RU.build(d, U, T, te, mn)
nan = lambda y: np.where(y > 0, y, np.nan)
apply()
f, ax = plt.subplots(2, 4, figsize=(15, 7.6), sharex=True)
a = ax.flat[0]
cm, nm = MF.bins({k: fm[k] for k in RU.KEYS}, 5.0)
a.plot(GRID, nan(cum(cm, np.asarray(nm))), color=INK, lw=2.0, label="full margin, seismic fit")
a.plot(GRID, nan(cum(*geo08())), color=SERIES[3], lw=1.6, label="full margin, moment-constrained χ 0.8")
for q in ("own", "switch"):
    a.plot(GRID, nan(sum(cum(fs[u]["c"], fs[u]["n"][q]) for u in RU.SEGS)), color=COL[q], lw=1.2, ls=":",
           label=f"seven segments summed, {q}")
m, o = GD.observed(fm)
a.plot(m - G.DM / 2, o, "o", ms=4, mfc="white", mec=INK, mew=0.8, label="observed")
a.set_title("full margin 45.6–15.5° S", fontsize=9.5, loc="left")
a.legend(fontsize=6.3, loc="lower left", frameon=False)
for a, u in zip(ax.flat[1:], RU.SEGS):
    for q in LAB:
        a.plot(GRID, nan(cum(fs[u]["c"], fs[u]["n"][q])), color=COL[q], ls=LS[q], lw=LW[q], label=LAB[q], zorder=3 if q == "switch" else 2)
    m, o = GD.observed(fs[u]["f"])
    a.plot(m - G.DM / 2, o, "o", ms=4, mfc="white", mec=INK, mew=0.8, label="observed", zorder=4)
    a.axvline(7.0 - G.DM / 2, color="0.5", lw=0.8, ls=":")
    sh = fs[u]["share"]["area"]
    a.set_title(f"{NAME[u]}: {100 * sh:.1f} % of the area", fontsize=9.5, loc="left")
ax.flat[1].legend(fontsize=6.5, loc="lower left", frameon=False)
for a in ax.flat:
    a.set_yscale("log")
    a.set_xlim(5.0, 10.0)
    a.set_ylim(1e-5, 60 if a is ax.flat[0] else 15)
    darkgrid(a)
for a in ax[1]:
    a.set_xlabel("Mw")
for a in ax[:, 0]:
    a.set_ylabel("N(≥ M) per year")
f.suptitle("Trial, not used: interface MFDs under the segment rules (IF_05); dotted line at Mw 7, where the switch changes from the own fit to the area share",
           fontsize=10, x=0.01, ha="left")
f.tight_layout()
f.savefig(TD / "mfd_panels.png", dpi=200)
print(TD / "mfd_panels.png")
