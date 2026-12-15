"""Hazard figures of the 261116 deck from psha_chile8/hazard/out (S5, 16 Nov)."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import figs as F


# PGA 475 yr per city: psha_chile6, new sources with the old GMMs, new sources with the new GMMs
def fig_haz_steps():
    d = pd.read_csv(F.HERE / "ref_compare.csv")
    fig, a = plt.subplots(figsize=(7.2, 6.2))
    y = np.arange(len(d))[::-1]
    for k in range(len(d)):
        a.plot([d["psha6 ref"][k], d["now GMM-1R"][k], d["now GMM-FIT"][k]], [y[k]] * 3, color="0.75", lw=1.2, zorder=1)
    a.scatter(d["psha6 ref"], y, s=60, facecolor="white", edgecolor="0.3", lw=1.2, zorder=3, label="old model (psha_chile6)")
    a.scatter(d["now GMM-1R"], y, s=60, color="0.15", zorder=3, label="new sources, old GMMs")
    a.scatter(d["now GMM-FIT"], y, s=60, color="#2166ac", zorder=3, label="new sources, new GMMs")
    for k in range(len(d)):
        a.text(1.62, y[k], f"{d['FIT vs psha6 %'][k]:+.0f} %", va="center", ha="right", fontsize=11, color="#2166ac")
    a.set_yticks(y, d.site)
    a.set_xlim(0, 1.65)
    a.set_xlabel("PGA, 10 % in 50 yr (g)")
    a.legend(loc="lower left", fontsize=10, frameon=False, bbox_to_anchor=(0.0, 1.0), ncol=2)
    F.save(fig, "haz_steps")


if __name__ == "__main__":
    F.style()
    fig_haz_steps()
