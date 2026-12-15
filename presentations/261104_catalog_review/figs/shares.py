# Share of interface / intraslab / crustal in the PGA 475 yr hazard per city (fr_summary.csv)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import CITIES, CITY, PAL, SUMMARY, save

PAL.apply(9)
d = pd.read_csv(SUMMARY)
d = d[d["imt"].eq("PGA") & d["return_period"].eq("475 yr")].set_index("site")
cs = [c for c in CITIES if c != "puerto_williams"]   # 0.02 g in this run, no interface term: see NOTES_v2
d = d.loc[cs]
cols = [("share_interface", "interface", "interface"), ("share_in-slab", "in-slab", "intraslab"), ("share_crustal", "crustal", "crustal")]

fig, a = plt.subplots(figsize=(5.4, 3.4))
y = np.arange(len(cs))[::-1]
left = np.zeros(len(cs))
for col, key, lab in cols:
    v = 100 * d[col].to_numpy()
    a.barh(y, v, left=left, color=PAL.FAMILY[key], height=0.72, label=lab)
    for yi, l, x in zip(y, left, v):
        if x > 7:
            a.text(l + x / 2, yi, f"{x:.0f}", ha="center", va="center", fontsize=8, color="w")
    left += v
for yi, c in zip(y, cs):
    a.text(102, yi, f"{d.loc[c, 'mean']:.2f} g", va="center", fontsize=8)
a.set_yticks(y, [CITY[c] for c in cs])
a.set(xlim=(0, 118), xlabel="share of the PGA 475 yr hazard [%]", title="mean of the full tree, Vs30 800 m/s; PGA at the right")
a.set_xticks([0, 25, 50, 75, 100])
a.legend(loc="lower right", ncol=3, bbox_to_anchor=(0.95, -0.24))
save(fig, "shares.png")
