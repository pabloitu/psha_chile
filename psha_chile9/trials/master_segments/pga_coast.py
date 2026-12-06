"""Trial, not used by the pipeline (Brief IF_07, Pablo 5 Dec). PGA 475 yr at the coastal sites of haz-07 under three
interface trees (hazard.py, hazard.csv): the tree now (if-06), the full margin alone, and the full margin with the
master segments as the segmented half (limit at 25.5 deg S; the tick is the limit at 26 deg S). a) total hazard
(interface, in-slab and crustal trees); b) the interface alone. Writes pga_coast.png and pga_coast.csv.

Usage: python trials/master_segments/pga_coast.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import INK, SERIES, apply, darkgrid

TD = Path(__file__).resolve().parent
SITES = ["Arica", "Iquique", "Mejillones", "Antofagasta", "Chañaral", "Huasco coast", "La Serena", "Fray Jorge coast", "Los Vilos", "Valparaíso",
         "Concepción", "Valdivia", "Puerto Montt", "Hornopirén", "Puerto Aysén", "Punta Arenas", "Puerto Williams"]
SER = (("now", "tree now: full margin 0.5 + seven segments 0.5", "0.55"), ("margin", "full margin alone", SERIES[1]),
       ("m255", "full margin 0.5 + master segments 0.5", SERIES[2]))

apply()
h = pd.read_csv(TD / "hazard.csv")
h = h[(h.imt == "PGA") & (h.rp == 475)].set_index("site").loc[SITES]
f, ax = plt.subplots(2, 1, figsize=(11.5, 7.4), sharex=True)
i, w = np.arange(len(SITES)), 0.27
for a, p, t in zip(ax, ("tot", "if"), ("a) total PGA 475 yr (interface, in-slab and crustal trees)", "b) interface alone")):
    for j, (k, lab, c) in enumerate(SER):
        a.bar(i + (j - 1) * w, h[f"{p}_{k}"], w, color=c, label=lab)
    a.plot(i + w, h[f"{p}_m26"], "_", ms=11, mew=1.4, color=INK, label="master segments with the limit at 26° S")
    a.set_ylabel("PGA 475 yr (g), tree mean, GMM set fit")
    a.set_title(t, fontsize=9.5, loc="left")
    darkgrid(a)
ax[0].legend(fontsize=7.5, frameon=False, loc="upper right")
ax[1].set_xticks(i, [x.replace(" coast", "\ncoast").replace("Puerto ", "Pto. ").replace("Punta ", "Pta. ") for x in SITES], fontsize=7)
f.suptitle("Trial, not used: PGA 475 yr at the coastal sites of haz-07 under three interface trees (5 Dec)", fontsize=10.5, x=0.01, ha="left")
f.tight_layout()
f.savefig(TD / "pga_coast.png", dpi=200)
o = h[["tot_now", "tot_margin", "tot_m255", "tot_m26", "if_now", "if_margin", "if_m255", "if_m26"]].copy()
for k in ("margin", "m255", "m26"):
    o[f"tot_{k}_pct"] = 100 * (o[f"tot_{k}"] / o.tot_now - 1)
o.to_csv(TD / "pga_coast.csv", float_format="%.4g")
pd.set_option("display.width", 220)
print(o.round(3).to_string())
print(TD / "pga_coast.png")
