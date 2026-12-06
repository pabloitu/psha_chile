"""b, rate above Mw 5.0 and N(Mw >= 7) of every unit under the three completeness-table choices of decision a (Q-48):
as the run (segments their own Mc(t) series, the rest the margin), the margin table for every unit, every event by
the table of its latitude band; against the 5-95 % bootstrap spread of the run's fit (topic 27 U: Pablo, 1 Dec, the
dot plot of trials/stats_a_e/fig_a.py, a_compare, in place of the kept a_fmd panels; on the STATS run of
config/fig.yaml, the alternatives computed by trials/stats_a_e/alt.py, imported, which runs on stats-11 unchanged:
its b as the run reproduces fits.csv). Darkgrid."""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from stats_common import ST

from psha9.common import plots as P

sys.path.insert(0, str(P.ROOT / "trials" / "stats_a_e"))
import alt  # noqa: E402

OPT = [("run", "As the run: segments their own, the rest the margin", P.SERIES[0]), ("margin", "Margin table for every unit", P.SERIES[1]),
       ("band", "Each event by its latitude band", P.SERIES[2])]

d, U, te, T, lim = alt.setup(ST)
x, A, B, C = alt.tables(d, U, te, T, lim)
ref = pd.read_csv(ST / "fits.csv")
ref = ref[ref["shape"] == "taper"].set_index("unit").loc[x.unit]
P.apply()
yy = np.arange(len(x))[::-1]
fig, ax = plt.subplots(1, 3, figsize=(6.9, 3.8), sharey=True, layout="constrained")
for a in ax:
    P.darkgrid(a)
ax[0].barh(yy, 2 * 1.645 * ref.b_sd, left=ref.b - 1.645 * ref.b_sd, height=0.62, color="0.55", alpha=0.3, lw=0)
for a, k in zip(ax[1:], ("N5", "N7")):
    a.barh(yy, (ref[k + "_hi"] - ref[k + "_lo"]) / ref[k], left=ref[k + "_lo"] / ref[k], height=0.62, color="0.55", alpha=0.3, lw=0)
    a.axvline(1, color="0.4", lw=0.6)
for j, (k, lab, col) in enumerate(OPT):
    y = yy + 0.2 * (1 - j)
    ax[0].plot(x["b_" + k], y, "o", ms=2.8, color=col, label=lab)
    ax[1].plot(x["N5_" + k] / x.N5_run, y, "o", ms=2.8, color=col)
    ax[2].plot(x["N7_" + k] / x.N7_run, y, "o", ms=2.8, color=col)
ax[0].set_yticks(yy, [n[0].upper() + n[1:] for n in x.name], fontsize=6)
ax[0].set_xlabel("b")
ax[1].set(xlim=(0.5, 1.5), xlabel=r"Rate above $M_\mathrm{w}$ 5.0, over the run")
ax[2].set(xlim=(0.5, 1.5), xlabel=r"$N(M_\mathrm{w} \geq 7)$, over the run")
h, l = ax[0].get_legend_handles_labels()
fig.legend(h + [plt.Rectangle((0, 0), 1, 1, color="0.55", alpha=0.3, lw=0)], l + ["5–95 % of the run's bootstrap"], loc="outside lower center", ncol=2,
           fontsize=6, frameon=False)
P.save(fig, "stats", "table_choice")
print(x[["unit", "b_run", "b_margin", "b_band"]].assign(n7m=x.N7_margin / x.N7_run, n7b=x.N7_band / x.N7_run).round(3).to_string(index=False))
