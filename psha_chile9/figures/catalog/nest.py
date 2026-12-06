"""The Jujuy nest (topic 21 A: psha_chile8 catalog/FIGURES/classes/nest.png, redrawn on the classified catalogue of
config/fig.yaml in the house style; Pablo, 2 Dec: on the basemap, the depths with a colour scale, the map on the right):
Mw >= 4.5 events with a measured depth; left, the depths inside the nest circle and in the ring out to twice its radius,
with the nest's depth limits; middle, the density of the events in that depth range against the distance from the
centre, with the radius; right, the epicentres coloured by depth on the house basemap, with the circle. Centre, radius
and depth limits from config/catalog.yaml (classify.inslab.nest)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from psha9.catalog import classify as C
from psha9.common import plots as P
from psha9.common.plots import maps as M

sys.path.insert(0, str(Path(__file__).parents[1]))
from style import BOX, box  # noqa: E402

N = C.SS["nest"]
EXT = [-69.6, -65.0, -26.6, -21.4]
NEST = P.CLASS_COLOR["jujuy_nest"]
c = pd.read_csv(P.run("classes") / "catalog.csv", low_memory=False, usecols=["lon", "lat", "depth", "depth_kind", "mw"])
c = c[(c.mw >= 4.45) & (c.depth_kind == "measured") & c.lon.between(EXT[0] - 1, EXT[1] + 1) & c.lat.between(EXT[2] - 1, EXT[3] + 1)].copy()
c["r"] = np.hypot((c.lon - N["lon"]) * np.cos(np.radians(c.lat)), c.lat - N["lat"])
inz = c.depth.between(*N["depth"])
P.apply()
pw, ph = M.panel_size(EXT, 2.35)
W, H = 6.9, ph + 0.75
fig = plt.figure(figsize=(W, H))
a1 = fig.add_axes([0.5 / W, 0.5 / H, 1.65 / W, ph / H])
a2 = fig.add_axes([2.75 / W, 0.5 / H, 1.45 / W, ph / H])
P.darkgrid(a1)
P.darkgrid(a2)
b = np.arange(60, 405, 10)
a1.hist(c.depth[c.r <= N["radius_deg"]], b, orientation="horizontal", color=NEST, alpha=0.85, label="Inside the circle", zorder=3)
a1.hist(c.depth[(c.r > N["radius_deg"]) & (c.r <= 2 * N["radius_deg"])], b, orientation="horizontal", histtype="step", color="0.25", lw=0.9,
        label="Ring to twice the radius", zorder=4)
for z in N["depth"]:
    a1.axhline(z, color="0.3", lw=0.6, ls=(0, (3, 2)), zorder=5)
a1.set(ylim=(400, 60), ylabel="Depth (km)", xlabel="Events per 10 km")
box(a1.legend(loc="lower right", fontsize=5.5, **BOX))
rb = np.arange(0, 2.55, 0.1)
cnt = np.histogram(c.r[inz], rb)[0]
area = np.pi * (rb[1:] ** 2 - rb[:-1] ** 2) * 111.195 ** 2 / 1e3
a2.step(rb[:-1], cnt / area, where="post", color=NEST, lw=1.1, zorder=3)
a2.axvline(N["radius_deg"], color="0.3", lw=0.6, ls=(0, (3, 2)), zorder=4)
a2.set(xlim=(0, 2.5), ylim=(0, None), xlabel="Distance from the centre (°)", ylabel="Events per 1000 km²")
a2.text(0.96, 0.97, f"Depths {N['depth'][0]:g}–{N['depth'][1]:g} km", transform=a2.transAxes, ha="right", va="top", fontsize=6)
m = M.domain_map(fig, ([4.55 / W, 0.5 / H, pw / W, ph / H],), EXT, labels="right", dlat=1.0, fs=5.5, trench=False)
q = c[c.lon.between(EXT[0], EXT[1]) & c.lat.between(EXT[2], EXT[3])].sort_values("depth")
sc = m.scatter(q.lon, q.lat, s=M.size(q.mw) * 0.5, c=q.depth, cmap="viridis_r", vmin=0, vmax=300, alpha=0.75, lw=0.15, ec="white", transform=M.PC, zorder=4)
t = np.linspace(0, 2 * np.pi, 200)
m.plot(N["lon"] + N["radius_deg"] * np.cos(t) / np.cos(np.radians(N["lat"])), N["lat"] + N["radius_deg"] * np.sin(t), color="k", lw=0.9, transform=M.PC, zorder=5)
cax = fig.add_axes([(4.55 + 0.1 * pw) / W, 0.18 / H, 0.8 * pw / W, 0.06 / H])
cb = fig.colorbar(sc, cax=cax, orientation="horizontal")
cb.set_label("Depth (km)", fontsize=5.5)
cb.ax.tick_params(labelsize=5, length=0)
cb.outline.set_visible(False)
P.save(fig, "catalog", "nest")
print(N, int((c.r <= N["radius_deg"]).sum()), "inside the circle;", int((inz & (c.r <= N["radius_deg"])).sum()), "inside and in the depth range")
