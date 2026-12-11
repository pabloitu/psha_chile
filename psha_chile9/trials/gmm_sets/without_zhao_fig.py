"""Trial, not used: PGA 475 yr of haz-08 without Zhao 2016 over the proposed set, per site (without_zhao.csv)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P

t = pd.read_csv("trials/gmm_sets/without_zhao.csv")
t = t[t.rp == 475]
p = t.pivot_table(index="site", columns=["model", "set"], values="pga", sort=False)
sites = [s for s in dict.fromkeys(t.site) if p.loc[s, ("all", "proposed")] > 0.2]
P.apply(11)
fig, axs = plt.subplots(1, 3, figsize=(15, 7), sharey=True)
for a, fam in zip(axs, ("interface", "inslab", "all")):
    for j, (s, col) in enumerate((("no Zhao interface", P.SERIES[0]), ("no Zhao both", P.SERIES[1]))):
        q = (p.loc[sites, (fam, s)] / p.loc[sites, (fam, "proposed")]).to_numpy()
        a.barh(np.arange(len(sites)) + (j - 0.5) * 0.38, q - 1, left=1, height=0.36, color=col, label=s)
    a.axvline(1, color=P.INK, lw=0.8)
    a.set_title({"inslab": "in-slab", "all": "total"}.get(fam, fam))
    a.set_xlabel("PGA 475 yr / proposed set")
    P.darkgrid(a)
axs[0].set_yticks(range(len(sites)), [f"{s} ({p.loc[s, ('all', 'proposed')]:.2f} g)" for s in sites])
axs[0].invert_yaxis()
axs[0].legend(loc="lower right")
fig.suptitle("haz-08 full trees read without Zhao 2016 (interface only; interface and in-slab), over the proposed set; "
             "total PGA 475 yr of the proposed set in brackets; trial, not used", x=0.01, ha="left", fontsize=11)
fig.tight_layout()
fig.savefig("trials/gmm_sets/without_zhao.png", dpi=150, bbox_inches="tight")
