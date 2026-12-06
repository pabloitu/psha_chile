"""Trial, not used: annual rate of Mw >= M per class, cat-20 (baseline) against cat-21 (NonLinLoc depths for Potin),
1982-2020 (Potin's span), not declustered, no completeness: the same events in both, only the class weights differ."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).parent
ROOT = H.parents[2]
plt.rcParams.update({"font.family": "Ubuntu", "font.size": 7, "axes.facecolor": "#eaeaf2", "axes.edgecolor": "none",
                     "axes.grid": True, "grid.color": "white", "axes.axisbelow": True})
Y0, Y1 = 1982, 2020
m = np.arange(4.0, 7.01, 0.1)
cls = {"interface": lambda c: c.w_interface, "in-slab": lambda c: c.w_inslab,
       "crustal, forearc": lambda c: c.w_crustal * c.sub_crustal.eq("forearc")}
cat = {}
for r in ("cat-20", "cat-21"):
    c = pd.read_csv(ROOT / f"runs/catalog/{r}/catalog.csv", low_memory=False)
    y = c.time.str[:4].astype(int)
    cat[r] = c[y.between(Y0, Y1) & c.mw.notna() & c.in_box].fillna({"sub_crustal": ""})
fig, ax = plt.subplots(2, 3, figsize=(17.5 / 2.54, 9 / 2.54), sharex=True, gridspec_kw={"height_ratios": [3, 1]})
rows = []
for j, (k, f) in enumerate(cls.items()):
    N = {r: np.array([f(c)[c.mw >= x - 0.05].sum() for x in m]) / (Y1 - Y0 + 1) for r, c in cat.items()}
    for r, col in (("cat-20", "#4a4a4a"), ("cat-21", "#e6550d")):
        ax[0, j].semilogy(m, N[r], color=col, lw=1.2, label=r + (" baseline" if r == "cat-20" else " NonLinLoc"))
    ax[1, j].plot(m, 100 * (N["cat-21"] / N["cat-20"] - 1), color="#e6550d", lw=1.2)
    ax[1, j].axhline(0, color="k", lw=0.6)
    ax[0, j].set_title(k)
    ax[1, j].set(xlabel="Mw", ylim=(-10, 10))
    for x in (4.5, 5.0, 5.5, 6.0):
        i = np.argmin(abs(m - x))
        rows.append({"class": k, "Mw >=": x, "cat-20 /yr": round(N["cat-20"][i], 3), "cat-21 /yr": round(N["cat-21"][i], 3),
                     "change %": round(100 * (N["cat-21"][i] / N["cat-20"][i] - 1), 1)})
ax[0, 0].set_ylabel("annual rate of Mw ≥ M")
ax[1, 0].set_ylabel("change (%)")
ax[0, 0].legend(frameon=False)
fig.tight_layout()
fig.savefig(H / "rates_cat20_cat21.png", dpi=250)
t = pd.DataFrame(rows)
t.to_csv(H / "rates_cat20_cat21.csv", index=False)
print(t.to_string(index=False))
