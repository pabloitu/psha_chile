"""Classes of the final catalogue, north and south panels side by side, Mw >= 4.5 and Mw >= 6.5 (one file each): each
event in the colour of the sub-class of its weight-1 class, events shared between classes grey. Ported from
psha_chile8 catalog/fig_classes.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from psha9.common import plots as P
from psha9.common.plots import maps as M

WIDTH = 3.2
PANELS = [(4.5, (4.5, 5.5, 6.5, 7.5, 8.5)), (6.5, (6.5, 7.5, 8.5, 9.5))]
ORDER = ["interface", "antarctic_interface", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "deep_focus", "forearc", "arc",
         "backarc", "patagonia", "outside", "outer_rise", "split"]

P.apply()
c = P.events()
for m0, leg in PANELS:
    x = c[c.mw >= m0 - 0.05]
    w, h = M.panel_size(M.halves()[0][1], WIDTH)
    fig = plt.figure(figsize=(2 * w + 0.5, h + 0.9), layout="constrained")
    fig.get_layout_engine().set(w_pad=0.02, h_pad=0.02, wspace=0.0, hspace=0.0)
    for i, (_, ext) in enumerate(M.halves()):
        ax = M.domain_map(fig, (1, 2, i + 1), ext, labels="left" if i == 0 else "right")
        ax.scatter(x.lon, x.lat, s=M.size(x.mw), c=x.show.map(P.CLASS_COLOR), alpha=M.ALPHA if m0 < 6 else 0.85,
                   edgecolors="none" if m0 < 6 else "0.2", linewidths=0.3, transform=M.PC, zorder=3, rasterized=True)
    fig.axes[0].text(0.03, 0.985, f"Mw ≥ {m0:g}, {len(x):,} events", transform=fig.axes[0].transAxes, va="top", zorder=5)
    n = x.show.value_counts()
    keys = [k for k in ORDER if n.get(k, 0)]
    hc = M.color_handles([P.CLASS_COLOR[k] for k in keys], [f"{P.CLASS_NAME[k]} ({n[k]:,})" for k in keys], ms=4)
    fig.legend(handles=hc, loc="outside lower center", ncol=4, columnspacing=0.8, fontsize=6)
    fig.axes[1].legend(handles=M.size_handles(leg), loc="lower left", title="Mw", labelspacing=1.3, handletextpad=1.2, borderpad=1.0,
                       fontsize=6, title_fontsize=6, frameon=True, facecolor="white", edgecolor="none")
    P.save(fig, "catalog", f"classes_m{int(m0 * 10)}")
