"""Tectonic classes of the final catalogue in three panels (UTM 19 S, the frame of the mechanism map), Mw >= 4.5:
each event in the colour of the sub-class of its weight-1 class, events shared between classes grey, larger events on
top. Audit note (1 M, Pablo 24 Nov): gentler magnitude scaling (GROW per magnitude unit instead of the
config's), short legend labels without counts, grey legend boxes with a black edge, no corner tag."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from psha9.common import plots as P
from psha9.common.plots import maps as M

ORDER = ["interface", "antarctic_interface", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "deep_focus", "forearc", "arc",
         "backarc", "patagonia", "outside", "outer_rise", "split"]
GROW = 2.5
LABEL = {"interface": "Interface", "antarctic_interface": "Antarctic interface", "intraslab_shallow": "In-slab shallow",
         "intraslab_intermediate": "In-slab intermediate", "jujuy_nest": "Jujuy nest", "deep_focus": "Deep focus", "forearc": "Forearc",
         "arc": "Arc", "backarc": "Backarc", "patagonia": "Patagonia", "outside": "Outside the area", "outer_rise": "Outer rise",
         "split": "Shared class"}
sys.path.insert(0, str(Path(__file__).parents[1]))
from style import BOX, box  # noqa: E402

P.apply()
c = P.events()
fig, axs, PB, s = M.utm_frame()
for ax in axs:
    ax.scatter(c.lon, c.lat, s=M.size(c.mw, grow=GROW), c=c.show.map(P.CLASS_COLOR), alpha=M.ALPHA, lw=0, transform=M.PC, zorder=3, rasterized=True)
n = c.show.value_counts()
keys = [k for k in ORDER if n.get(k, 0)]
hc = M.color_handles([P.CLASS_COLOR[k] for k in keys], [LABEL[k] for k in keys], ms=4)
box(axs[2].legend(handles=hc, loc="upper right", bbox_to_anchor=(0.985, 0.985), fontsize=5.5, labelspacing=0.4, handletextpad=0.3, **BOX))
hs = [plt.scatter([], [], s=M.size(m, grow=GROW), c="0.4", edgecolors="none", label=f"{m:g}") for m in (5, 6, 7, 8, 9)]
ls = matplotlib.legend.Legend(axs[2], hs, [h.get_label() for h in hs], loc="lower right", bbox_to_anchor=(0.985, 0.09), title="Mw",
                              fontsize=5.5, title_fontsize=5.5, labelspacing=0.9, **BOX)
axs[2].add_artist(box(ls))
P.save(fig, "catalog", "class_bands")
