"""Shared look of the FIG scripts beyond psha9.common.plots: the house legend box (Pablo, 27 Nov, on the class map):
a light grey translucent face, a thin black edge, rounded corners; and apply(), the house rcParams with the font family
of config/fig.yaml (font_family), so one line there changes the font of every figure that calls it."""
from pathlib import Path

import matplotlib
from matplotlib import font_manager

from psha9.common import plots as P

BOX = dict(frameon=True, facecolor=(0.85, 0.85, 0.85, 0.15), edgecolor="k", borderpad=0.6, fancybox=True)


def box(lg):
    """Give a legend the house box; returns the legend."""
    lg.get_frame().set(lw=0.4, boxstyle="round,pad=0,rounding_size=0.8")
    return lg


def apply(size=None):
    """House rcParams (psha9.common.plots.apply) at size pt (fig.yaml font when None), then the font family of
    fig.yaml for text and mathtext; the font files of fig.yaml font_dir registered first (bold)."""
    for f in sorted((P.ROOT / P.CFG["font_dir"]).glob("*.ttf")) if P.CFG.get("font_dir") else []:
        font_manager.fontManager.addfont(str(f))
    P.apply(size or P.CFG["font"])
    f = P.CFG["font_family"]
    matplotlib.rcParams.update({"font.family": f, "mathtext.fontset": "custom", "mathtext.rm": f[0],
                                "mathtext.it": f"{f[0]}:italic", "mathtext.bf": f"{f[0]}:bold"})
