# Change of PGA 475 yr from interface segmentation, per city (bars.csv, set C)
import matplotlib.pyplot as plt
import pandas as pd

from common import BARS, CITIES, CITY, PAL, ROOT, save

PAL.apply(9)
d = pd.read_csv(BARS)
d = d[d["axis"].eq("geometry: segmented")].set_index("site")
v = pd.Series({c: d.loc[c, "lo"] if d.loc[c, "lo"] < 0 else d.loc[c, "hi"] for c in CITIES if c in d.index and c != "puerto_williams"})
v.to_csv(ROOT / "presentations" / "261104_catalog_review" / "figs" / "seg_effect.csv")

fig, a = plt.subplots(figsize=(2.9, 3.4))
y = range(len(v))[::-1]
a.barh(y, v.values, color=PAL.FAMILY["interface"], height=0.7)
for yi, x in zip(y, v.values):
    a.text(x - 0.5 if x < 0 else x + 0.5, yi, f"{x:+.1f} %", va="center", ha="right" if x < 0 else "left", fontsize=8)
a.set_yticks(list(y), [CITY[c] for c in v.index])
a.axvline(0, color="0.3", lw=0.8)
a.set(xlim=(-21, 6), xlabel="change of PGA 475 yr [%]", title="segmented minus full margin")
save(fig, "seg_effect.png")
