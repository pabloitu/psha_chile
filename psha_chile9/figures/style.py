"""Shared look of the FIG scripts beyond psha9.common.plots: the house legend box (Pablo, 27 Nov, on the class map):
a light grey translucent face, a thin black edge, rounded corners."""
BOX = dict(frameon=True, facecolor=(0.85, 0.85, 0.85, 0.15), edgecolor="k", borderpad=0.6, fancybox=True)


def box(lg):
    """Give a legend the house box; returns the legend."""
    lg.get_frame().set(lw=0.4, boxstyle="round,pad=0,rounding_size=0.8")
    return lg
