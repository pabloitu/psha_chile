"""Trial, not used by the pipeline (Brief IF_07). One figure for the decision on the master segments: a) to c) expected
(5-95 % band) and observed events of Mw >= 7, 7.5 and 8.5 per unit of the variant with the limit at 26 deg S (master.py;
a filled diamond is an observed count outside the band); d) interface PGA 475 yr on the seismic ML path under the full
margin, the two variants and the seven own-fit segments (hazard.py; the own fits from trials/segment_rule).

Usage: python trials/master_segments/figure.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import INK, SERIES, apply, darkgrid

TD = Path(__file__).resolve().parent
UN = ["seg1", "m23", "seg4", "seg5", "seg6", "seg7"]
LAB = ["45.6–37", "37–29.9", "29.9–26", "26–23.3", "23.3–19.1", "19.1–15.5"]
SITES = ["Arica", "Iquique", "Antofagasta", "Chañaral", "Huasco coast", "La Serena", "Fray Jorge coast", "Los Vilos", "Valparaíso", "Concepción",
         "Valdivia", "Puerto Montt"]

apply()
f, ax = plt.subplots(2, 2, figsize=(12.5, 8.6))
r = pd.read_csv(TD / "master_record.csv")
r = r[r.variant == "m26"].set_index(["unit", "M"])
for a, M, t in zip(ax.flat[:3], (7.0, 7.5, 8.5), "abc"):
    v = r.xs(M, level="M").loc[UN]
    i = np.arange(len(UN))
    a.vlines(i, v.lo, v.hi, color=SERIES[0], lw=5, alpha=0.35, label="expected, 5–95 % band")
    a.plot(i, v.exp, "_", ms=16, mew=2, color=SERIES[0], label="expected")
    ok = v.ok.to_numpy(bool)
    a.plot(i[ok], v.obs[ok], "o", ms=9, mfc="none", mec=INK, mew=1.3, label="observed, inside")
    a.plot(i[~ok], v.obs[~ok], "D", ms=8, color=INK, label="observed, outside")
    a.set_xticks(i, [f"{x}° S" for x in LAB], fontsize=7)
    a.set_ylabel(f"events of Mw ≥ {M:g} inside the windows")
    a.set_title(f"{t}) Mw ≥ {M:g} per unit, limit at 26° S", fontsize=9.5, loc="left")
    a.set_ylim(bottom=-0.04 * a.get_ylim()[1])
    if t == "a":
        a.legend(fontsize=7.5, frameon=False, loc="upper right")
    darkgrid(a)
a = ax[1, 1]
h = pd.read_csv(TD / "hazard.csv")
h = h[(h.imt == "PGA") & (h.rp == 475)].set_index("site").loc[SITES]
o = pd.read_csv(TD.parent / "segment_rule" / "hazard.csv").query("rule == 'own'").set_index("site").seg_path_base.loc[SITES]
ser = (("full margin", h.path_margin_seis_ml, SERIES[1]), ("master segments, limit at 26° S", h.path_m26_ml, SERIES[0]),
       ("master segments, limit at 25.5° S", h.path_m255_ml, SERIES[2]), ("seven segments, own fits (now)", o, "0.55"))
w = 0.2
for j, (lab, v, c) in enumerate(ser):
    a.bar(np.arange(len(SITES)) + (j - 1.5) * w, v, w, color=c, label=lab)
a.set_xticks(range(len(SITES)), [x.replace(" coast", "\ncoast").replace("Puerto ", "Pto. ") for x in SITES], fontsize=6.3)
a.set_ylabel("interface PGA 475 yr (g), seismic ML path, GMM set fit")
a.set_title("d) the hazard of each geometry", fontsize=9.5, loc="left")
a.legend(fontsize=7.5, frameon=False, loc="upper right")
darkgrid(a)
f.suptitle("Trial, not used: master segments as rupture limits, the margin's rate per km² (5 Dec)", fontsize=10.5, x=0.01, ha="left")
f.tight_layout()
f.savefig(TD / "master.png", dpi=200)
print(TD / "master.png")
