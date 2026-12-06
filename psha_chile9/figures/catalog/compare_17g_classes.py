"""Classes against psha_chile8 17g, on the events in both with the new Mw, so the classification alone (topic 51 G:
psha9 catalog/class_figs.py compare, the CAT run's check figure, redrawn from cat-23 in the house style; Pablo, 2 Dec:
"no use if we dont know why are the changes showing up": the causes counted and written under the panels). Left, the
change of the summed class weight per Mw band (compare_17g_classes_same_events.csv). Right, the events of Mw >= 4.5
whose class changed (another label, or a weight changed by 0.2 or more; compare_17g_class_changed.csv), counted by
cause, first match: a literature class; the Antarctic interface rule; the outer-rise rules; the epicentre moved more
than 10 km; the depth changed more than 5 km, appeared or went; both without a depth (the shares); then, with the same
depth and position, the slab top between 50 and 60 km (the band end, 50 in 17g, 60 now, D-CLS-08); the depth error
changed by more than 2 km; a mechanism with 1 < m <= 2 (the reverse near-pass, new, D-CLS-04); the rest, the weights
not rounded and no crustal spread (D-CLS-05, D-CLS-03). The 17g settings from psha_chile8 catalog/classify.py:
IF_TOP 50, HARD 0.8, DIFF ± 20 with a Moho fade at 40 km, LR 3.9, no near-pass."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.common import plots as P

sys.path.insert(0, str(Path(__file__).parents[1]))
from style import BOX, box  # noqa: E402

RUN = P.run("classes")
same = pd.read_csv(RUN / "compare_17g_classes_same_events.csv", header=[0, 1], index_col=0)
x = pd.read_csv(RUN / "compare_17g_class_changed.csv")
c = pd.read_csv(RUN / "catalog.csv", low_memory=False, usecols=["event_id", "mech_m", "depth_sigma"])
o = pd.read_csv(P.ROOT / P.CFG.get("compare_17g", "../psha_chile8/catalog/frozen/2026-11-17g/catalog_2026-11-17g.csv"), low_memory=False,
                usecols=["event_id", "depth_sigma"]).rename(columns={"depth_sigma": "sig_17g"})
x = x.merge(c, on="event_id", how="left").merge(o, on="event_id", how="left")
dz = (x.depth - x.depth_17g).abs()
CAUSE = [("Literature class", x.rule.eq("hint") | x.rule_17g.eq("hint")),
         ("Antarctic interface rule", x.rule.eq("antarctic") | x.rule_17g.eq("antarctic")),
         ("Outer-rise rules", x.rule.eq("outer_rise") | x.rule_17g.eq("outer_rise")),
         ("Epicentre moved > 10 km", x.dkm > 10),
         ("Depth changed > 5 km, new or gone", (dz > 5) | (x.depth.isna() != x.depth_17g.isna())),
         ("No depth: the shares", x.rule.eq("nodepth_share") & x.rule_17g.eq("nodepth_share")),
         ("Band end 50 → 60 km", x.top.between(50, 60)),
         ("Depth error changed > 2 km", (x.depth_sigma - x.sig_17g).abs() > 2),
         ("Reverse near-pass (1 < m ≤ 2)", x.mech_m.between(1, 2, inclusive="right")),
         ("Weights not rounded, no crustal spread", pd.Series(True, index=x.index))]
x["cause"] = None
for lab, k in CAUSE:
    x.loc[x.cause.isna() & k.fillna(False).to_numpy(bool), "cause"] = lab
TO = [("interface", "To interface", P.FAMILY_COLOR["interface"]), ("in-slab", "To in-slab", P.FAMILY_COLOR["in-slab"]),
      ("crustal", "To crustal", P.FAMILY_COLOR["crustal"]), ("outer rise", "To outer rise", P.CLASS_COLOR["outer_rise"]),
      ("split", "To shared class", "0.6")]
P.apply()
fig = plt.figure(figsize=(6.9, 4.0))
a = fig.add_axes([0.08, 0.36, 0.33, 0.6])
b = fig.add_axes([0.66, 0.36, 0.32, 0.6])
P.darkgrid(a)
P.darkgrid(b)
lab = list(same.index)
xi = np.arange(len(lab))
for i, (f, nm, col) in enumerate([("w_interface", "Interface", P.FAMILY_COLOR["interface"]), ("w_inslab", "In-slab", P.FAMILY_COLOR["in-slab"]),
                                  ("w_crustal", "Crustal", P.FAMILY_COLOR["crustal"]), ("w_outer_rise", "Outer rise", P.CLASS_COLOR["outer_rise"])]):
    r = 100 * (same[(RUN.name, f)] / same[("17g", f)] - 1)
    a.bar(xi + 0.2 * i - 0.3, r, 0.2, color=col, label=nm, zorder=3)
a.axhline(0, color="0.2", lw=0.6, zorder=4)
a.set_xticks(xi, [f"$M_\\mathrm{{w}}$ {q}" for q in lab], fontsize=6)
a.set_ylabel("Summed weight, cat-23 against 17g (%)")
box(a.legend(loc="lower left", fontsize=5.5, ncol=2, **BOX))
t = pd.crosstab(x.cause, x.cls).reindex(index=[q for q, _ in CAUSE][::-1], columns=[k for k, _, _ in TO], fill_value=0)
left = np.zeros(len(t))
for k, nm, col in TO:
    b.barh(range(len(t)), t[k], left=left, color=col, height=0.7, label=nm, zorder=3)
    left += t[k].to_numpy()
for y, n in enumerate(left):
    b.text(n + 8, y, f"{int(n)}", va="center", fontsize=5.5)
b.set_yticks(range(len(t)), t.index, fontsize=5.8)
b.set(xlim=(0, left.max() * 1.15), xlabel=f"Events of $M_\\mathrm{{w}}$ ≥ 4.5 whose class changed ({len(x):,})")
box(b.legend(loc="upper right", fontsize=5.3, **BOX))
notes = [
    "Same events, new Mw: the change is the classification and the new locations and depths of the build, not the magnitudes.",
    "17g rules (psha_chile8): interface band to a slab top of 50 km; weights ≥ 0.8 rounded to 1; crustal fading ± 20 km across the slab top and from a",
    "    Moho at 40 km; no near-pass. Now: band to 60 km (D-CLS-08); weights as computed (D-CLS-05); crustal above the slab top, in-slab below, the",
    "    boundary sharp (D-CLS-03); a reverse mechanism with 1 < m ≤ 2 keeps its depth share (D-CLS-04); the mechanism factor 3.9 is unchanged.",
    "Outer rise up 11–12 % below Mw 7: an event west of the one western edge is outer rise (D-DAT-02); south of 45.55° S that edge is the PB2002",
    "    AN\\SA trench, so 90 Antarctic-interface events of 17g west of it are outer rise now. Above Mw 7 each bar is a few events.",
    "Causes counted in the order listed, first match; within the same depth and position the order is band end, depth error, near-pass, the rest."]
fig.text(0.02, 0.02, "\n".join(notes), fontsize=5.4, va="bottom", ha="left", linespacing=1.45)
P.save(fig, "catalog", "compare_17g_classes")
print(t.assign(total=left.astype(int)).to_string())
print((100 * (same[(RUN.name, "w_outer_rise")] / same[("17g", "w_outer_rise")] - 1)).round(1).to_dict())
