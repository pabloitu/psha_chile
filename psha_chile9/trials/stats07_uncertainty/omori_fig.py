"""STATS_07 trial, not used: cumulative number of aftershocks of every sequence of `omori.py` against time, with the
joint Omori-Utsu fit (one c and p), its background and the two durations.

Usage: python trials/stats07_uncertainty/omori_fig.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common.plots import INK, SERIES, apply, darkgrid

OUT = Path(__file__).parent
DAY = 365.25


def main():
    x = pd.read_csv(OUT / "omori.csv")
    z = np.load(OUT / "omori_seq.npz")
    c, p = x.c_joint.iloc[0], x.p_joint.iloc[0]
    apply(7)
    fig, ax = plt.subplots(2, 5, figsize=(6.89, 3.6), sharex=True)
    darkgrid(ax, minor=False)
    for i, (a, r) in enumerate(zip(ax.ravel(), x.itertuples())):
        s = z[f"s{i}"] / DAY
        a.step(np.r_[1e-4, s, r.years], np.r_[0, np.arange(1, s.size + 1), s.size], where="post", color=SERIES[0], lw=0.9)
        t = np.logspace(-4, np.log10(r.years), 200) * DAY
        G = ((t + c) ** (1 - p) - c ** (1 - p)) / (1 - p)
        a.plot(t / DAY, r.mu_joint * t + r.K_joint * G, color=INK, lw=0.7)
        a.plot(t / DAY, r.mu_joint * t, color="0.5", lw=0.6, ls="--")
        a.axvline(r.joint_T90bg_yr, color=SERIES[1], lw=0.8)
        a.axvline(r.joint_Tbg_yr, color=SERIES[3], lw=0.8, ls=":")
        a.set_xscale("log")
        a.set_title(r.seq, fontsize=6.5)
        a.text(0.04, 0.95, f"{r.n} events ≥ {r.mc:.1f}\nT90 {r.joint_T90bg_yr:.2g} yr\nTbg {r.joint_Tbg_yr:.2g} yr",
               transform=a.transAxes, va="top", fontsize=5.2, linespacing=1.1)
    ax[0, 0].set_xlim(1e-4, 20)
    for a in ax[-1]:
        a.set_xlabel("Years after the mainshock")
    for a in ax[:, 0]:
        a.set_ylabel("Aftershocks (cumulative)")
    h = [plt.Line2D([], [], color=SERIES[0], lw=0.9), plt.Line2D([], [], color=INK, lw=0.7),
         plt.Line2D([], [], color="0.5", lw=0.6, ls="--"), plt.Line2D([], [], color=SERIES[1], lw=0.8),
         plt.Line2D([], [], color=SERIES[3], lw=0.8, ls=":")]
    fig.legend(h, ["observed", f"Omori–Utsu + background (all fitted together: p {p:.2f}, c {c * 24 * 60:.0f} min)",
                   "background", "T90: 90 % of the sequence above background", "Tbg: sequence back to background"],
               loc="lower center", ncol=3, fontsize=5.8)
    fig.tight_layout(rect=(0, 0.1, 1, 1), h_pad=0.4, w_pad=0.3)
    fig.savefig(OUT / "figs" / "omori.png", dpi=200)
    print(OUT / "figs" / "omori.png")


if __name__ == "__main__":
    main()
