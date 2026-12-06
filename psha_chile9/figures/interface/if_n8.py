"""N(Mw >= 8) of the Nazca interface for every branch the IF run writes, by factor (topic 59 J: psha9 interface/figs.py
n8, the IF run's check figure, from tables/rates.csv, at page width in the house style): one row per value of each
factor, a dot per branch holding it, the branches of the tree in the two interface blues (full margin, segments) and
the tornado rows in grey; the bar is the median of the row. The b options of the segments count only the segmented
branches."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from if_common import BLUE, IF

from psha9.common import plots as P

CONV = {"full": "Full catalogue", "gk": "Declustered, Gardner–Knopoff", "gk_gruenthal": "Declustered, Grünthal windows",
        "gk_uhrhammer": "Declustered, Uhrhammer windows", "nn": "Declustered, nearest neighbour"}
FAC = [("geometry", {"margin": "Full margin", "seg": "Seven segments"}), ("convention", CONV),
       ("rate", {"seis": "Seismic", "geo07": "Moment-constrained, χ 0.7", "geo08": "Moment-constrained, χ 0.8", "geo09": "Moment-constrained, χ 0.9"}),
       ("ab", {"p05": "(a, b) 5th percentile", "ml": "(a, b) maximum likelihood", "p95": "(a, b) 95th percentile"}),
       ("shape", {"taper": "Tapered", "trunc": "Cut at $M_\\mathrm{max}$"}),
       ("b_option", {"own": "b of each segment", "shared": "b shared by the segments", "margin": "b of the margin fit"})]
rt = pd.read_csv(IF / "tables" / "rates.csv")
t = rt[rt.source != "antarctic"].groupby(["id", "geometry", "convention", "b_option", "shape", "ab", "rate", "tree"], as_index=False).N8.sum()
rows = [(k, v, lab) for k, d in FAC for v, lab in d.items()]
P.apply()
fig, ax = plt.subplots(figsize=(6.9, 4.6), layout="constrained")
P.darkgrid(ax)
rng = np.random.default_rng(0)
for i, (k, v, lab) in enumerate(rows):
    s = t[t[k] == v]
    if k == "b_option":
        s = s[s.geometry == "seg"]
    c = [BLUE[g] if tr else "0.7" for g, tr in zip(s.geometry, s.tree)]
    ax.scatter(s.N8, i + rng.uniform(-0.25, 0.25, len(s)), s=7, c=c, lw=0, zorder=3)
    ax.plot(s.N8.median(), i, "|", color="k", ms=9, mew=1.4, zorder=4)
ax.set_yticks(range(len(rows)), [r[2] for r in rows], fontsize=6)
ax.invert_yaxis()
ax.set_xscale("log")
ax.set_xticks([0.02, 0.03, 0.04, 0.06, 0.08, 0.1], ["0.02", "0.03", "0.04", "0.06", "0.08", "0.1"])
ax.xaxis.set_minor_formatter(plt.NullFormatter())
ax.set_xlabel("N($M_\\mathrm{w}$ ≥ 8) per year, Nazca interface")
ax.tick_params(length=0)
h = [plt.Line2D([], [], ls="", marker="o", ms=3.5, color=BLUE["margin"], label="Tree branch, full margin"),
     plt.Line2D([], [], ls="", marker="o", ms=3.5, color=BLUE["seg"], label="Tree branch, segments"),
     plt.Line2D([], [], ls="", marker="o", ms=3.5, color="0.7", label="Tornado row"), plt.Line2D([], [], ls="", marker="|", ms=8, mew=1.4, color="k", label="Median")]
fig.legend(handles=h, loc="outside lower center", ncol=4, fontsize=6, frameon=False)
P.save(fig, "interface", "if_n8")
print(t[t.tree][["id", "N8"]].round(4).to_string(index=False))
