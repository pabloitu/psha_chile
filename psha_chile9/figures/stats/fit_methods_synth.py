"""The fitting methods on synthetic catalogues built like ours, where the truth is known (topic 53 U: psha_chile8
fits/figs.py fig_synth, redrawn in the house style from psha_chile8 fits/tables/synth_methods.csv, 400 catalogues per
case, made by fits/compare.py run(); the numbers unchanged; Pablo, 2 Dec): per method, the bias of b and of the rates
of Mw >= 5 and >= 7 with the scatter of one catalogue as a whisker, and how often the 5-95 % interval holds the truth
(nominal 90 %), for a large class like the interface and a small one like the forearc. It tests the methods, not the
catalogue, so it does not depend on the final runs."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P

z = pd.read_csv(P.ROOT.parent / "psha_chile8/fits/tables/synth_methods.csv")
ME = {"Weichert, open line (reference)": "Open line", "Weichert, line cut at Mmax": "Line cut at Mmax", "tapered, corner 9.6": "Tapered, corner 9.6",
      "Aki–Utsu, Mw ≥ 5.0 from 1976": "Aki–Utsu, from 1976", "Ogata–Katsura, Mw ≥ 3.5 from 1976": "Joint Mc–b (Ogata–Katsura)",
      "least squares, cumulative": "Least squares", "Weichert, no magnitude-error weight": "No magnitude-error weight"}
SC = [("large class (interface)", "Large class, like the interface", P.FAMILY_COLOR["interface"], "o"),
      ("small class (forearc)", "Small class, like the forearc", "#e0a030", "s")]
yy = np.arange(len(ME))[::-1]
P.apply()
fig, ax = plt.subplots(1, 4, figsize=(6.9, 2.9), sharey=True, layout="constrained")
for a in ax:
    P.darkgrid(a)
for i, (s, lab, col, mk) in enumerate(SC):
    q = z[z.scenario == s].set_index("method").loc[list(ME)]
    y = yy + 0.16 * (0.5 - i)
    kw = dict(fmt=mk, color=col, ms=3, capsize=0, lw=0.9, zorder=3)
    ax[0].errorbar(q.b_bias, y, xerr=q.b_sd, label=lab, **kw)
    ax[1].errorbar(q.N5_bias * 100, y, xerr=q.N5_sd * 100, **kw)
    ax[2].errorbar(q.N7_bias * 100, y, xerr=q.N7_sd * 100, **kw)
    ax[3].plot(q.b_cover * 100, y, mk, color=col, ms=3.5, zorder=3)
    ax[3].plot(q.N7_cover * 100, y, mk, mfc="white", mec=col, mew=0.8, ms=3.5, zorder=3)
for a in ax[:3]:
    a.axvline(0, color="0.2", lw=0.7, zorder=2)
ax[3].axvline(90, color="0.2", lw=0.7, zorder=2)
ax[0].set_yticks(yy, list(ME.values()), fontsize=6)
ax[0].set_xlabel("b − true")
ax[1].set_xlabel("N($M_\\mathrm{w}$ ≥ 5) − true (%)")
ax[2].set(xlabel="N($M_\\mathrm{w}$ ≥ 7) − true (%)", xlim=(-60, 80))
ax[3].set(xlabel="Interval holds the truth (%)", xlim=(73, 95))
for a in ax:
    a.tick_params(length=0, labelsize=6)
h, l = ax[0].get_legend_handles_labels()
h = [plt.Line2D([], [], ls="", marker=mk, ms=4, color=col) for _, _, col, mk in SC] + [
    plt.Line2D([], [], color="0.4", lw=0.9), plt.Line2D([], [], ls="", marker="o", ms=4, color="0.4"),
    plt.Line2D([], [], ls="", marker="o", ms=4, mfc="white", mec="0.4")]
l = [lab for _, lab, _, _ in SC] + ["Scatter of one catalogue", "Right: b", "Right: N($M_\\mathrm{w}$ ≥ 7)"]
fig.legend(h, l, loc="outside lower center", ncol=5, fontsize=6, frameon=False)
P.save(fig, "stats", "fit_methods_synth")
