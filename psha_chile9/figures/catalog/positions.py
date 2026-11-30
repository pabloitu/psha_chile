"""Epicentres of the final catalogue coloured by depth, north and south panels side by side, Mw >= 4.5. Ported from
psha_chile8 catalog/fig_positions.py. Audit note (4 E, Pablo 24 Nov): the legends inside the right panel; a slide version
with larger fonts (positions_m45_slide.png)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from psha9.common import plots as P
from psha9.common.plots import maps as M

CMAP = "pp.pt_sea"
M0, LEG = 4.5, (4.5, 5.5, 6.5, 7.5, 8.5)


def draw(width, fs, k, name, slide=False):
    """The two panels at panel width (in), legend font fs, marker factor k; slide=True writes the PNG at slide dpi."""
    P.apply(size=fs + 1)
    c = P.events(M0)
    c["col"] = P.depth_color(np.where(c.depth_kind.isin(["measured", "low quality"]), c.depth, np.nan), CMAP)
    e = P.DEPTH_EDGES
    hz = M.color_handles(P.depth_colors(CMAP) + [P.NODATA], [f"{a}–{b}" for a, b in zip(e[:-2], e[1:-1])] + [f"> {e[-2]}", "unknown"],
                         ms=4 * k)
    w, h = M.panel_size(M.halves()[0][1], width)
    fig = plt.figure(figsize=(2 * w + 0.5, h + 0.3), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.02, h_pad=0.02, wspace=0.0, hspace=0.0)
    for i, (_, ext) in enumerate(M.halves()):
        ax = M.domain_map(fig, (1, 2, i + 1), ext, labels="left" if i == 0 else "right")
        ax.scatter(c.lon, c.lat, s=M.size(c.mw, k * k), c=c.col, alpha=M.ALPHA, edgecolors="none", transform=M.PC, zorder=3, rasterized=True)
    fig.axes[0].text(0.03, 0.985, f"Mw ≥ {M0:g}, {len(c):,} events", transform=fig.axes[0].transAxes, va="top", zorder=5)
    ax = fig.axes[1]
    lz = ax.legend(handles=hz, loc="lower right", bbox_to_anchor=(0.985, 0.30), ncol=2, title="depth (km)", columnspacing=0.8,
                   fontsize=fs, title_fontsize=fs, frameon=False)
    ax.add_artist(lz)
    ax.legend(handles=M.size_handles(LEG, k * k), loc="lower right", bbox_to_anchor=(0.985, 0.48), ncol=1, title="Mw", labelspacing=1.1,
              handletextpad=1.0, fontsize=fs, title_fontsize=fs, frameon=False)
    P.save(fig, "catalog", name, pdf=not slide, slide=slide)


draw(3.2, 6, 1.0, "positions_m45")
draw(6.4, 16, 2.0, "positions_m45_slide", slide=True)
