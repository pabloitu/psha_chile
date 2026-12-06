"""Both nodal planes of every mechanism over the shallow slab in strike against the Slab2 strike and rake, coloured by
dip, inside and outside the interface ellipse (m <= 1), as in the cluster analysis of Specht et al. (2017) (topic 36 D:
psha_chile8 explore/X5/x5_planes.py, redrawn on the classified catalogue of config/fig.yaml; the misfit m is the
catalogue's mech_m). The kept figure's titles go to the caption; panel tags only."""
import matplotlib.pyplot as plt
import numpy as np

from mech_common import events

from psha9.common import plots as P

P.apply()
x = events()
ins = (x.mech_m <= 1).to_numpy()
f, ax = plt.subplots(1, 2, figsize=(6.9, 3.2), sharey=True, layout="constrained")
for a, q, t in ((ax[0], ins, "Inside the ellipse, m ≤ 1"), (ax[1], ~ins, "Outside the ellipse, m > 1")):
    P.darkgrid(a)
    for s, d, r in (("strike1", "dip1", "rake1"), ("strike2", "dip2", "rake2")):
        ds = (x[s].to_numpy(float)[q] - x.sstr.to_numpy(float)[q] + 180) % 360 - 180
        sc = a.scatter(ds, x[r].to_numpy(float)[q], c=x[d].to_numpy(float)[q], cmap="viridis", vmin=0, vmax=90, s=2, alpha=0.7, lw=0, rasterized=True)
    a.set(xlim=(-180, 180), ylim=(-180, 180), xticks=np.arange(-180, 181, 60), yticks=np.arange(-180, 181, 45),
          xlabel="Strike − Slab2 strike (°)")
    a.text(0.02, 0.98, t, transform=a.transAxes, va="top", fontsize=6.5)
ax[0].set_ylabel("Rake (°): 90 reverse, −90 normal, 0 and ±180 strike-slip")
cb = f.colorbar(sc, ax=ax, shrink=0.85, pad=0.02)
cb.set_label("Dip (°)")
cb.outline.set_visible(False)
P.save(f, "stats", "mech_planes")
print(len(x), "events,", ins.sum(), "inside the ellipse")
