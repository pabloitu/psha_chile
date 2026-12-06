"""The events of Mw >= 7 whose Mw, depth or epicentre changed against psha_chile8 17g (topic 51 D: the CAT run's check
figure compare_17g_m7_changed, redrawn from compare_17g_m7_changed.csv of the catalogue build of config/fig.yaml in
the house style; Pablo, 2 Dec: notes in the figure on why they changed). Left, Mw in 17g against Mw now, coloured by
the reason; right, depth change against epicentre shift, labelled by year. The notes under the panels give the rule
behind each group (DECISIONS D-CAT-12, D-CAT-15, the overrides of overrides_applied.csv; config/catalog.yaml)."""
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

x = pd.read_csv(P.run("build") / "compare_17g_m7_changed.csv")
x["yr"] = x.time.str[:4]
abe = x.mw_flags.eq("converted_from_abe_mb")
gem = x.mw_kind.eq("iscgem") & x.mw_kind_17g.eq("centennial") & ~abe
lit = x.mw_kind.eq("a6")
newz = x.depth_17g.isna() & x.depth.notna()
G = [("Abe mB rule (Mw = mB − 0.08)", "#c0141c", abe), ("ISC-GEM in place of Centennial", "#e0a030", gem & ~lit),
     ("Literature (override)", "#7b4fa0", lit), ("Same Mw: depth or epicentre", "0.45", ~(abe | gem | lit))]
P.apply()
fig = plt.figure(figsize=(6.9, 4.4))
a = fig.add_axes([0.08, 0.36, 0.38, 0.6])
b = fig.add_axes([0.58, 0.36, 0.4, 0.6])
P.darkgrid(a)
P.darkgrid(b)
a.plot([6.3, 8.0], [6.3, 8.0], color="k", lw=0.6, zorder=2)
a.axhline(7.0, color="0.45", lw=0.5, ls=(0, (2, 2)), zorder=1)
for lab, col, k in G:
    q = x[k & x.mw_17g.notna()]
    a.scatter(q.mw_17g, q.mw, s=16, color=col, ec="white", lw=0.4, zorder=3, label=f"{lab}, {k.sum()}")
for r in x[(x.dmw.abs() >= 0.6) | x.mw_17g.isna()].itertuples():
    if np.isfinite(r.mw_17g):
        a.annotate(r.yr, (r.mw_17g, r.mw), xytext=(4, -2), textcoords="offset points", fontsize=5.2, zorder=4)
a.set(xlim=(6.3, 8.0), ylim=(6.3, 8.0), aspect=1, xlabel="$M_\\mathrm{w}$ in 17g", ylabel="$M_\\mathrm{w}$ now")
box(a.legend(loc="upper left", fontsize=5.3, handletextpad=0.2, **BOX))
m = (x.dkm > 0.5) | (x.dz.abs() > 0.5)
for lab, col, k in G:
    q = x[k & m]
    b.scatter(q.dkm.fillna(0), q.dz.fillna(0), s=16, color=col, ec="white", lw=0.4, zorder=3)
for r in x[m].itertuples():
    b.annotate(r.yr + ("*" if not np.isfinite(r.dz) else ""), (r.dkm if np.isfinite(r.dkm) else 0, r.dz if np.isfinite(r.dz) else 0),
               xytext=(4, 2), textcoords="offset points", fontsize=5.2, zorder=4)
b.axhline(0, color="0.2", lw=0.6, zorder=2)
b.set(xlim=(-10, 310), ylim=(-25, 25), xlabel="Epicentre shift (km)", ylabel="Depth now − 17g (km)")
notes = [
    f"Abe mB ({abe.sum()} events, −0.1 to −0.5): 17g converted Abe's mB of deep events (> 60 km) with Abe (1982) eqs. 5 and 7; now Mw = mB − 0.08,",
    "    the median Mw − mB of our deep events with both (slope 1, σ 0.3; D-CAT-15, Pablo 20 Nov). Abe's equations give 0.2–0.5 more.",
    f"ISC-GEM ({gem.sum()}): the ISC-GEM v13 magnitude now precedes the Centennial one before 1976 (magnitude.old); mostly −0.1 to −0.4, a few up.",
    "Depths: 2011 and 2015, Potin's 2.8 and 5.2 km, and 2014, Potin's 19 km, give way to the global order for depths above 30 km (potin_shallow):",
    "    GCCEL 24 and 22 km, ISC 11 km. 1918, 1926, 1927 and 1960 (22 May): the 17g depth of Centennial / EHB replaced by ISC-GEM's (low quality).",
    "Epicentres: 2011 (42 km) and 2016 (43 km), south of 36° S the global locations come first (D-CAT-12): GCCEL and ISC-EHB in place of Potin.",
    "    1918 (4 Dec, 294 km): ISC-GEM v13 location, an override; 1960 (6 Jun, 46 km): the Centennial location, an override. * no depth in 17g.",
    f"Literature: 1715 Mw 7.5 → 7.1 and 1768 added (Mw 7.7), the overrides of the catalogue; {int(newz.sum())} more events have a depth now and none in 17g."]
fig.text(0.02, 0.02, "\n".join(notes), fontsize=5.4, va="bottom", ha="left", linespacing=1.45)
P.save(fig, "catalog", "compare_17g_m7")
print({lab: int(k.sum()) for lab, _, k in G}, "| new depths", int(newz.sum()), "| moved", int((x.dkm > 0.5).sum()), "| depth changed", int((x.dz.abs() > 0.5).sum()))
