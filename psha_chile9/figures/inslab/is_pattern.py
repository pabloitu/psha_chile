"""In-slab rate pattern of the IS run of config/fig.yaml (topic 58 AH: psha9 inslab/figs.py maps, the run's check
figure, at page width in the house style): N(Mw >= 5) per 0.1° cell and year of the shallow and intermediate
sub-classes, of the Jujuy nest (zoom), and of all in-slab classes summed, for the run's reference pattern
(nearest-neighbour declustering, D-STA-13; the psha_chile8 figure kept in the audit showed the Gardner-Knopoff
pattern, a tornado row here). Pablo, 1 Dec: one scale for every panel, magma with the high values light, each cell's
opacity rising with its value, the summed forecast on the right."""
import matplotlib.colors as mc
import matplotlib.pyplot as plt
import numpy as np

from is_common import EXT, NEST, rates, mesh

from psha9.common import plots as P
from psha9.common.plots import maps as M

LIM = (-5.5, -1.0)
p, n5 = rates()
lon, lat = p.lon.to_numpy(), p.lat.to_numpy()
P.apply()
pw, ph = M.panel_size(EXT, 1.55)
nw, nh = M.panel_size(NEST, 1.55)
W, H = 6.9, ph + 0.95
fig = plt.figure(figsize=(W, H))
x0 = 0.38
for i, (q, t, ext) in enumerate([("intraslab_shallow", "In-slab shallow", EXT), ("intraslab_intermediate", "In-slab intermediate", EXT),
                                 ("jujuy_nest", "Jujuy nest", NEST), ("all", "All in-slab classes", EXT)]):
    w, h = (pw, ph) if ext is EXT else (nw, nh)
    y0 = 0.62 + (ph - h if ext is NEST else 0)
    ax = M.domain_map(fig, ([x0 / W, y0 / H, w / W, h / H],), ext, labels="left" if i == 0 else ("bottom" if ext is EXT else None), fs=5.5, trench=True)
    v = n5[q].to_numpy()
    k = v > 0
    qm = mesh(ax, lon[k], lat[k], np.log10(v[k]), M.PC, fade=(0.15, 0.95), cmap="magma", vmin=LIM[0], vmax=LIM[1], zorder=3, rasterized=True)
    ax.text(0.04, 0.985, t, transform=ax.transAxes, va="top", fontsize=6.5, zorder=7, bbox=dict(fc="white", ec="none", alpha=0.7, pad=1.2))
    x0 += w + 0.14
    print(q, f"{v.sum():.2f} per year, max cell {v.max():.4f}")
cax = fig.add_axes([0.38 / W + 0.25, 0.2 / H, 0.5, 0.07 / H])
cb = fig.colorbar(plt.cm.ScalarMappable(mc.Normalize(*LIM), "magma"), cax=cax, orientation="horizontal")
cb.set_label("log$_{10}$ N($M_\\mathrm{w}$ ≥ 5) per cell and year", fontsize=5.5)
cb.ax.tick_params(labelsize=5, length=0)
cb.outline.set_visible(False)
P.save(fig, "inslab", "is_pattern")
