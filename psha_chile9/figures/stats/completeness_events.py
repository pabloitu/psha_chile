"""Every event of Mw >= 4.5 of the final catalogue against time, sized by magnitude, with the completeness table of
the margin fits as a step line (topic 23 F of the audit: presentations/261116_psha8_results figs.py fig_completeness,
on cat-23 and stats-11). The table is the unit "interface" of completeness.csv (the whole-margin table of the fits)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from psha9.common import plots as P

EV, MC = "#2166ac", "#c0262d"
X0, X1 = 1500, 2027

P.apply(12)
c = P.events(4.5)
c["t"] = c.time.str[:4].astype(float) + pd.to_numeric(c.time.str[5:7], errors="coerce").fillna(1) / 12
tb = pd.read_csv(P.run("stats") / "completeness.csv").query("unit == 'interface'").sort_values("mw_from")
tb = list(zip(tb.mw_from, tb.complete_since))
fig, ax = plt.subplots(figsize=(11, 4.6))
sz = 1.5 + 260 * ((c.mw.clip(4.5, 9.5) - 4.5) / 5) ** 3
ax.scatter(c.t, c.mw, s=sz, c=EV, lw=0.2, edgecolor="white", alpha=0.6)
x, y = [X1], [tb[0][0] - 0.05]
for (m, yr), nxt in zip(tb, tb[1:]):
    x += [yr, yr]
    y += [m - 0.05, nxt[0] - 0.05]
x += [X0]
y += [tb[-1][0] - 0.05]
ax.plot(x, y, color=MC, lw=2.4)
ax.set_xlim(X0, X1)
ax.set_ylim(4.4, 9.8)
ax.set_xlabel("year")
ax.set_ylabel("Mw")
P.darkgrid(ax)
P.save(fig, "stats", "completeness_events")
