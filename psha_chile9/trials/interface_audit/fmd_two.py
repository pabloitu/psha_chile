"""Trial, not used by the pipeline (interface audit, Pablo 5 Dec). The frequency-magnitude distributions of the units of
the two-unit interface in the format of figure 28 of the paper (figures/stats/fmd_segments.py; its drawing code,
psha9.stats.figs.fmd, unchanged): the whole margin, the north-central unit (37-15.5 deg S) and Valdivia (45.55-37 deg S),
each with its tapered fit, the 95 % band of its whole-sequence bootstrap (twounits.py, 2000 replicates) and the
completeness years; the moment-constrained list of each (rule H, chi 0.8) is added as a line.

Usage: python trials/interface_audit/fmd_two.py (after twounits.py 2000)
"""
import re
import sys
from pathlib import Path

TD = Path(__file__).resolve().parent
sys.path.insert(0, str(TD.parents[1] / "figures" / "stats"))
import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely

from fmd_common import DAT, events, units
from stats_common import FG

from psha9.common.plots import maps as M
from psha9.stats import gr as G

Z = np.load(TD / "twounits_boot.npz")
T = pd.read_csv(TD / "twounits.csv").set_index("unit")
NAMES = {"interface": "Whole margin", "m234567": "37–15.5° S", "seg1": "45.55–37° S"}
ORANGE = "#e0641e"


def fit(u):
    b, rate, corner, m_lo, mmax = Z[f"{u}|fit"]
    return dict(shape="taper", b=float(b), rate=float(rate), corner=float(corner), m_lo=float(m_lo), mmax=float(mmax), cnt=Z[f"{u}|cnt"],
                T=Z[f"{u}|T"], bb=Z[f"{u}|bb"], rr=Z[f"{u}|rr"])


def table(u):
    return [(float(a), int(b)) for a, b in re.findall(r"([\d.]+) from (\d+)", T.loc[u, "table"])]


def geo(u, rate):
    t = (TD / "sources" / f"two_{rate}_strasser.xml").read_text() if u != "interface" else \
        (TD.parents[1] / "runs/interface/if-06/nrml" / f"if_margin_full_own_taper_ml_{rate}_strasser.xml").read_text()
    a = t.index({"interface": 'id="interface_', "seg1": 'id="two_seg1_', "m234567": 'id="rest_'}[u])
    s = t[a:t.index("</complexFaultSource>", a)]
    m0, r = float(re.search(r'minMag="([^"]+)"', s)[1]), np.array(re.search(r"<occurRates>([^<]*)</occurRates>", s)[1].split(), float)
    c = np.round(m0 + G.DM * np.arange(len(r)), 2)
    return c - G.DM / 2, np.cumsum(r[::-1])[::-1]


MAP_EXT = [-77.5, -68.5, -46.5, -15.0]
TONES = ["#9dc3e0", "#5b9bd5"]
U = units()
U["m234567"] = dict(U["seg2"], name="interface, 37–15.5° S")
d = events()
FG.rc()
fig = plt.figure(figsize=(6.9, 2.6))
gs = matplotlib.gridspec.GridSpec(1, 4, figure=fig, width_ratios=[1, 1, 1, 0.75], wspace=0.08, left=0.065, right=0.995, top=0.98, bottom=0.17)
for k, u in enumerate(("interface", "m234567", "seg1")):
    a = fig.add_subplot(gs[0, k])
    FG.fmd(a, d, u, U[u], fit(u), table(u), (4.9, 9.85), name=NAMES[u])
    x, y = geo(u, "geo08")
    a.plot(x, y, color=ORANGE, lw=0.9, zorder=3.5)
    a.set(ylim=(1e-4, 3e2), xticks=[5, 6, 7, 8, 9])
    a.tick_params(labelleft=not k)
    a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
    if not k:
        a.set_ylabel("Annual rate", fontsize=7)
sub = gs[0, 3].subgridspec(1, 2, width_ratios=[0.8, 1], wspace=0.02)
m = M.domain_map(fig, (sub[0],), MAP_EXT, labels=None, trench=True)
fp = gpd.read_file(DAT / "interface_footprints.geojson")
fp = fp[(fp.bottom == 50) & (fp.segment != "margin")].set_index("segment").geometry
for i, (g, lab) in enumerate(((["seg1"], "Valdivia"), ([f"seg{j}" for j in range(2, 8)], "North-central"))):
    p = shapely.union_all([fp[q] for q in g])
    m.add_geometries([p], M.PC, fc=TONES[i % 2], ec=TONES[1], lw=0.4, alpha=0.6, zorder=3)
m.text(MAP_EXT[1] + 0.3, -37.0, "37°S", fontsize=5, va="center", ha="left", color="0.3", transform=M.PC, clip_on=False)
for s in m.spines.values():
    s.set_edgecolor("0.3")
    s.set_linewidth(0.5)
lg = fig.add_subplot(sub[1])
lg.axis("off")
h, l, kw = FG.handles(U["interface"])
h.append(plt.Line2D([], [], color=ORANGE, lw=0.9))
l.append("Moment-constrained,\nχ 0.8 (cumulative)")
lg.legend(h, l, loc="center left", fontsize=5.3, frameon=False, handlelength=2.4, borderaxespad=0.0, **kw)
fig.savefig(TD / "fmd_two.png", dpi=300, bbox_inches="tight")
print(TD / "fmd_two.png")
