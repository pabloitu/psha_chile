"""Frequency-magnitude distributions of the interface margin and its seven segments, north to south (topic 28 R:
psha9 stats/figs.py fig_segments on the STATS run of config/fig.yaml). Pablo, 26 Nov: two rows of four panels and a
fifth column with the segment map on the house basemap over the legend."""
import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt

from fmd_common import DAT, events, fit, table, units
from stats_common import FG, save

from psha9.common.plots import maps as M

MAP_EXT = [-77.5, -68.5, -46.5, -15.0]
TONES = ["#9dc3e0", "#5b9bd5"]
U = units()
d = events()
FG.rc()
fig = plt.figure(figsize=(6.9, 4.2))
gs = matplotlib.gridspec.GridSpec(2, 5, figure=fig, width_ratios=[1, 1, 1, 1, 0.55], wspace=0.08, hspace=0.12, left=0.065, right=0.995,
                                  top=0.99, bottom=0.11)
for k, u in enumerate(FG.SEGS):
    a = fig.add_subplot(gs[k // 4, k % 4])
    FG.fmd(a, d, u, U[u], fit(u), table(u), (4.9, 9.85), name="Whole margin" if u == "interface" else U[u]["name"].replace("interface, ", ""))
    a.set(ylim=FG.SEG_YLIM, xticks=[5, 6, 7, 8, 9])
    a.tick_params(labelleft=not k % 4, labelbottom=k >= 4)
    if not k % 4:
        a.set_ylabel("Annual rate", fontsize=7)
    if k >= 4:
        a.set_xlabel(r"$M_\mathrm{w}$", fontsize=7)
# fifth column: the segment map over the legend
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
save(fig, "fmd_interface_segments.png")
