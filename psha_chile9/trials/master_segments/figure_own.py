"""Trial, not used by the pipeline (Brief IF_08). One figure for the decision on the master segments with their own
fits, in the format of figure.py (master.png): a) to c) expected (5-95 % band) and observed events of Mw >= 7, 7.5 and
8.5 per unit inside each fit's own completeness windows, for the fit on the margin's table and the fit on the
automatic table of each unit (ownfits.py; a filled diamond is an observed count outside the band); d) total PGA 475 yr
at the coastal sites under the tree now, the full margin alone, and the full margin with the master segments as the
segmented half, with the margin's b and rate per km2 (hazard.py) and with their own fits (hazard_own.py).

Usage: python trials/master_segments/figure_own.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import INK, SERIES, apply, darkgrid

TD = Path(__file__).resolve().parent
UN = ["seg1", "m23", "s255", "n255", "seg6", "seg7"]
LAB = ["45.6–37", "37–29.9", "29.9–25.5", "25.5–23.3", "23.3–19.1", "19.1–15.5"]
SITES = ["Arica", "Iquique", "Mejillones", "Antofagasta", "Chañaral", "Huasco coast", "La Serena", "Fray Jorge coast", "Los Vilos", "Valparaíso",
         "Concepción", "Valdivia", "Puerto Montt", "Hornopirén", "Puerto Aysén"]
FIT = (("margin", "own fit, the margin's table", SERIES[3]), ("auto", "own fit, automatic table per unit", SERIES[4]))

apply()
f = plt.figure(figsize=(12.5, 8.8))
gs = f.add_gridspec(2, 3)
r = pd.read_csv(TD / "own_record.csv").set_index(["variant", "unit", "M"])
for j, (M, t) in enumerate(zip((7.0, 7.5, 8.5), "abc")):
    a = f.add_subplot(gs[0, j])
    for q, (tb, lab, c) in enumerate(FIT):
        v = r.loc[tb].xs(M, level="M").loc[UN]
        i = np.arange(len(UN)) + (q - 0.5) * 0.34
        a.vlines(i, v.lo, v.hi, color=c, lw=5, alpha=0.35)
        a.plot(i, v.exp, "_", ms=13, mew=2, color=c, label=f"expected and 5–95 % band, {lab}")
        ok = v.ok.to_numpy(bool)
        a.plot(i[ok], v.obs[ok], "o", ms=8, mfc="none", mec=INK, mew=1.2, label="observed, inside" if not q else None)
        a.plot(i[~ok], v.obs[~ok], "D", ms=7, color=INK, label="observed, outside" if q else None)
    a.set_xticks(range(len(UN)), [f"{x}° S" for x in LAB], fontsize=6.3)
    a.set_ylabel(f"events of Mw ≥ {M:g} inside the fit's windows")
    a.set_title(f"{t}) Mw ≥ {M:g} per unit", fontsize=9.5, loc="left")
    a.set_ylim(bottom=-0.04 * a.get_ylim()[1])
    if t == "a":
        hd, lb = a.get_legend_handles_labels()
        o = sorted(range(len(lb)), key=lambda k: not lb[k].startswith("expected"))
        a.legend([hd[k] for k in o], [lb[k] for k in o], fontsize=6.8, frameon=False, loc="upper right")
    darkgrid(a)
a = f.add_subplot(gs[1, :])
h = pd.read_csv(TD / "hazard_own.csv")
h = h[(h.imt == "PGA") & (h.rp == 475)].set_index("site").loc[SITES]
ser = (("now", "tree now: full margin 0.5 + seven segments 0.5", "0.55"), ("margin", "full margin alone", SERIES[1]),
       ("m255", "full margin 0.5 + master segments 0.5, the margin's b and rate per km²", SERIES[2]),
       ("own_margin", "full margin 0.5 + master segments 0.5, own fits on the margin's table", SERIES[3]))
i, w = np.arange(len(SITES)), 0.2
for j, (k, lab, c) in enumerate(ser):
    a.bar(i + (j - 1.5) * w, h[f"tot_{k}"], w, color=c, label=lab)
a.plot(i + 1.5 * w, h.tot_own_auto, "_", ms=10, mew=1.4, color=INK, label="own fits on the automatic table of each unit")
a.set_xticks(i, [x.replace(" coast", "\ncoast").replace("Puerto ", "Pto. ") for x in SITES], fontsize=7)
a.set_ylabel("total PGA 475 yr (g), tree mean, GMM set fit")
a.set_title("d) total hazard at the coastal sites (interface, in-slab and crustal trees)", fontsize=9.5, loc="left")
a.legend(fontsize=7.5, frameon=False, loc="upper right")
darkgrid(a)
f.suptitle("Trial, not used: master segments with their own fits, two completeness tables (5 Dec)", fontsize=10.5, x=0.01, ha="left")
f.tight_layout()
f.savefig(TD / "own.png", dpi=200)
print(TD / "own.png")
