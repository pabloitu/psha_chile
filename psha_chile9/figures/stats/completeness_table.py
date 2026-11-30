"""The completeness tables of the fits on the magnitude-time plot: every earthquake of Mw >= 4.5 (cat-17) by date and
Mw, the table of the whole margin (measured steps from Mw 5.0, then 7.0 from 1905, 7.5 from 1830, 8.5 from 1550) and
the tables of the in-slab (from 1964) and crustal units (from 1976, 7.5 from 1905); time stretched towards the
present. stats-06 `completeness.csv`; ported from the deck figure (fig_completeness)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import ST

from psha9.common import plots as P

TABLES = [("interface", "whole margin (interface units)", "#c0262d", 1.4, "-"),
          ("intraslab_intermediate", "in-slab units", P.FAMILY["in-slab"], 0.9, (0, (4, 2))),
          ("forearc", "crustal units", P.FAMILY["crustal"], 0.9, (0, (1.5, 1.5)))]

P.apply()
c = P.events()
t = pd.to_datetime(c.time.str[:19], errors="coerce", format="ISO8601")
c["t"] = (t.dt.year + (t.dt.day_of_year - 0.5) / 365.25).fillna(c.yr + 0.5)
tb = pd.read_csv(ST / "completeness.csv")
fig, ax = plt.subplots(figsize=(6.9, 2.8), layout="constrained")
ax.scatter(c.t, c.mw, s=0.4 + 60 * ((c.mw.clip(4.5, 9.5) - 4.5) / 5) ** 3, c=P.SERIES[0], lw=0.15, edgecolor="white", alpha=0.5, rasterized=True)
for u, lab, col, lw, ls in TABLES:
    q = sorted(zip(tb[tb.unit == u].mw_from, tb[tb.unit == u].complete_since))
    x, y = [2027], [q[0][0] - 0.05]
    for (m, yr), nx in zip(q, q[1:]):
        x += [yr, yr]
        y += [m - 0.05, nx[0] - 0.05]
    x += [q[-1][1], q[-1][1]]
    y += [q[-1][0] - 0.05, 10.0]
    ax.plot(x, y, color=col, lw=lw, ls=ls, label=lab)
ax.set_xlim(1500, 2027)
ax.set_xscale("function", functions=(lambda x: np.sign(x - 1500) * np.abs(x - 1500) ** 3, lambda x: 1500 + np.sign(x) * np.abs(x) ** (1 / 3)))
ax.set_xticks([1500, 1700, 1800, 1850, 1900, 1950, 1975, 2000, 2025])
ax.set(ylim=(4.4, 9.8), xlabel="year (stretched towards the present)", ylabel="Mw")
ax.legend(loc="upper left", title="completeness table of the fits", fontsize=6, title_fontsize=6)
P.darkgrid(ax, minor=False)
P.save(fig, "stats", "completeness_table")
