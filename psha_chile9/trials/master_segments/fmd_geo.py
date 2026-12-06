"""Trial, not used by the pipeline (Brief IF_09, Pablo 5 Dec). The moment-constrained lists of the six master units
(geofits.py: rule H, chi 0.8, as the full margin's) over their own seismic fits, panels of figure 28 of the paper
(psha9.stats.figs.fmd unchanged) as trials/interface_audit/fmd_two.py: the whole margin first (the tree's two rate
models), then the units north to south. Orange: the moment-constrained list, cumulative (solid) and per 0.1 bin
(dashed), with the magnitude and the recurrence of its characteristic part.

Usage: python trials/master_segments/fmd_geo.py (after ownfits.py and geofits.py)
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

from stats_common import FG

from psha9.common.plots import maps as M
from psha9.stats import gr as G

UN = ["seg7", "seg6", "n255", "s255", "m23", "seg1"]
ORANGE = "#e0641e"
MAP_EXT = [-77.5, -68.5, -46.5, -15.0]
TONES = ["#9dc3e0", "#5b9bd5"]
Z, Z0, L = np.load(TD / "own_boot.npz"), np.load(TD.parent / "interface_audit" / "twounits_boot.npz"), np.load(TD / "geo_lists.npz")
X = pd.read_csv(TD / "own_units.csv").query("table == 'margin'").set_index("unit")
H = pd.read_csv(TD / "geo_units.csv").set_index("unit")
S = dict(cls="interface", family="interface", name="interface")
TB = [(5.0, 1990), (5.1, 1964), (7.0, 1905), (7.5, 1830), (8.5, 1550)]


def fit(z, k):
    b, rate, corner, m_lo, mmax = z[f"{k}|fit"]
    return dict(shape="taper", b=float(b), rate=float(rate), corner=float(corner), m_lo=float(m_lo), mmax=float(mmax), cnt=z[f"{k}|cnt"], T=z[f"{k}|T"],
                bb=z[f"{k}|bb"], rr=z[f"{k}|rr"])


def panel(a, f, r, name, note):
    FG.fmd(a, None, None, S, f, TB, (4.9, 9.85), fs=5.8, name=name)
    k = (L["C"] >= 5.0 - 1e-6) & (r > 0)
    a.plot(L["C"][k] - G.DM / 2, np.cumsum(r[k][::-1])[::-1], color=ORANGE, lw=0.9, zorder=3.5)
    a.plot(L["C"][k], r[k], color=ORANGE, lw=0.6, ls=(0, (3, 1.5)), zorder=3.4)
    a.text(0.97, 0.84, note, transform=a.transAxes, ha="right", va="top", fontsize=5.2, color=ORANGE, linespacing=1.3)
    a.set(ylim=FG.SEG_YLIM, xticks=[5, 6, 7, 8, 9])


FG.rc()
fig = plt.figure(figsize=(6.9, 4.2))
gs = matplotlib.gridspec.GridSpec(2, 5, figure=fig, width_ratios=[1, 1, 1, 1, 0.55], wspace=0.08, hspace=0.12, left=0.065, right=0.995, top=0.99, bottom=0.11)
rm = L["interface"]
for k, u in enumerate(["interface"] + UN):
    a = fig.add_subplot(gs[k // 4, k % 4])
    if u == "interface":
        panel(a, fit(Z0, u), rm, "Whole margin", f"$M_\\mathrm{{w}}$ {L['margin'][0]:.1f} every\n{1 / L['margin'][1]:.0f} yr")
    else:
        h = H.loc[u]
        panel(a, fit(Z, f"margin|{u}"), L[u], X.loc[u, "limits"] + "° S", f"$M_\\mathrm{{w}}$ {h.cap:.1f} every\n{h.T_char:.0f} yr")
    a.tick_params(labelleft=not k % 4, labelbottom=k >= 3)
    if not k % 4:
        a.set_ylabel("Annual rate", fontsize=7)
    if k >= 3:
        a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
lg = fig.add_subplot(gs[1, 3])
lg.axis("off")
h, l, kw = FG.handles(S)
h += [plt.Line2D([], [], color=ORANGE, lw=0.9), plt.Line2D([], [], color=ORANGE, lw=0.6, ls=(0, (3, 1.5)))]
l += ["Moment-constrained,\nχ 0.8, cumulative", "Moment-constrained,\nper 0.1 bin"]
lg.legend(h, l, loc="center left", fontsize=5.6, frameon=False, handlelength=2.6, borderaxespad=0.0, **kw)
m = M.domain_map(fig, (gs[:, 4],), MAP_EXT, labels=None, trench=True)
fp = gpd.read_file(TD.parents[1] / "data/raw/shapes/interface_footprints.geojson")
fp = fp[(fp.bottom == 50) & (fp.segment != "margin")].set_index("segment").geometry
box = shapely.box(-85, -30.5, -60, -25.5)
un = [fp["seg7"], fp["seg6"], fp["seg5"].difference(box), shapely.union_all([fp["seg4"], fp["seg5"].intersection(box)]),
      shapely.union_all([fp["seg3"], fp["seg2"]]), fp["seg1"]]
for i, p in enumerate(un):
    m.add_geometries([p], M.PC, fc=TONES[i % 2], ec=TONES[1], lw=0.4, alpha=0.6, zorder=3)
for la in (19.1, 23.3, 25.5, 29.9, 37):
    m.text(MAP_EXT[1] + 0.3, -la, f"{la:g}°S", fontsize=5, va="center", ha="left", color="0.3", transform=M.PC, clip_on=False)
for s in m.spines.values():
    s.set_edgecolor("0.3")
    s.set_linewidth(0.5)
fig.savefig(TD / "fmd_geo.png", dpi=300, bbox_inches="tight")
print(TD / "fmd_geo.png")
