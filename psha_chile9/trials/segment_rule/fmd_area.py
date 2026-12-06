"""Trial, not used by the pipeline (Brief IF_05; Pablo, 5 Dec: "el mismo fit pero a los segmentos como por área, en el
formato de la figura del paper, con los mismos intervalos de confianza"). Figure 28 of the paper (figures/stats/
fmd_segments.py, stats-11) with each segment's fit replaced by the whole margin's fit shared out by fault area (rule (b)
of rules.py): b and the bootstrap replicates of the margin, the rate and its replicates times the segment's share of
the fault area (stats-11 moment_rates.csv), the corner from the segment's Mmax and the margin's b (Kagan 2002b, as
stats.run.fit), fixed over the replicates as in the fits (D-STA-08). The observed rates are the segment's own. The
drawing code is figure 28's, unchanged; the output goes here, not to figures/.

Usage: python trials/segment_rule/fmd_area.py
"""
import sys
from pathlib import Path

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parents[1] / "figures" / "stats"))
import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fmd_common import DAT, events, fit, table, units
from stats_common import FG, ST

from psha9.common.plots import maps as M
from psha9.stats import gr as G

A = pd.read_csv(ST / "moment_rates.csv").drop_duplicates("unit").set_index("unit").area_km2
FM = fit("interface")


def area(u):
    f = fit(u)
    assert abs(f["m_lo"] - FM["m_lo"]) < 1e-9, u
    sh = A[u] / A["interface"]
    return dict(f, b=FM["b"], rate=FM["rate"] * sh, corner=round(float(G.kagan_corner(f["mmax"], FM["b"])), 3), bb=FM["bb"],
                rr=FM["rr"] * sh), sh


MAP_EXT = [-77.5, -68.5, -46.5, -15.0]
TONES = ["#9dc3e0", "#5b9bd5"]
U = units()
d = events()
FG.rc()
fig = plt.figure(figsize=(6.9, 4.2))
gs = matplotlib.gridspec.GridSpec(2, 5, figure=fig, width_ratios=[1, 1, 1, 1, 0.55], wspace=0.08, hspace=0.12, left=0.065, right=0.995,
                                  top=0.99, bottom=0.11)
rows = []
for k, u in enumerate(FG.SEGS):
    a = fig.add_subplot(gs[k // 4, k % 4])
    if u == "interface":
        f, name = fit(u), "Whole margin"
    else:
        f, sh = area(u)
        name = U[u]["name"].replace("interface, ", "") + f" ({100 * sh:.0f} %)"
        g = fit(u)
        rows.append(dict(unit=u, area_share=sh, b_own=g["b"], b_area=f["b"], N7_own=G.n_ge(g, 7.0), N7_area=G.n_ge(f, 7.0),
                         N8_own=G.n_ge(g, 8.0), N8_area=G.n_ge(f, 8.0)))
    FG.fmd(a, d, u, U[u], f, table(u), (4.9, 9.85), name=name)
    a.set(ylim=FG.SEG_YLIM, xticks=[5, 6, 7, 8, 9])
    a.tick_params(labelleft=not k % 4, labelbottom=k >= 4)
    if not k % 4:
        a.set_ylabel("Annual rate", fontsize=7)
    if k >= 4:
        a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
sub = gs[:, 4].subgridspec(2, 1, height_ratios=[1.6, 1], hspace=0.05)
m = M.domain_map(fig, (sub[0],), MAP_EXT, labels=None, trench=True)
fp = gpd.read_file(DAT / "interface_footprints.geojson")
fp = fp[(fp.bottom == 50) & (fp.segment != "margin")].set_index("segment").geometry
for i, u in enumerate(FG.SEGS[1:]):
    m.add_geometries([fp[u]], M.PC, fc=TONES[i % 2], ec=TONES[1], lw=0.4, alpha=0.6, zorder=3)
    c = fp[u].representative_point()
    m.text(MAP_EXT[1] - 0.3, c.y, u[3:], fontsize=5, va="center", ha="right", color="0.25", transform=M.PC, zorder=6)
for la in (-20, -30, -40):
    m.text(MAP_EXT[1] + 0.3, la, f"{-la}°S", fontsize=5, va="center", ha="left", color="0.3", transform=M.PC, clip_on=False)
for s in m.spines.values():
    s.set_edgecolor("0.3")
    s.set_linewidth(0.5)
lg = fig.add_subplot(sub[1])
lg.axis("off")
h, l, kw = FG.handles(U["interface"])
lg.legend(h, l, loc="upper left", fontsize=6, frameon=False, handlelength=2.8, borderaxespad=0.0, **kw)
lg.text(0.0, 0.0, "Trial, not used: each segment\nthe whole margin's fit\nshared out by fault area\n(% of the area)", fontsize=5.5, color="0.3",
        va="bottom", transform=lg.transAxes)
fig.savefig(TD / "fmd_area.png", dpi=300, bbox_inches="tight")
x = pd.DataFrame(rows)
x.to_csv(TD / "fmd_area.csv", index=False, float_format="%.5g")
pd.set_option("display.width", 200)
print(x.round(4).to_string(index=False))
print(TD / "fmd_area.png")
