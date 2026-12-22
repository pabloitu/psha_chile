"""Cartoon of the subduction margin in a trench-normal section with the zones where the classes of the catalogue
occur, in the class colours, slide 16:9 (Pablo, 28 Nov: "make the margin cartoon as a slide figure"). The limits are
the classification rules of the classified catalogue of config/fig.yaml (its run.yaml settings): the interface band
of half-width w on the slab top down to `top`, the crustal cap, the shallow in-slab top, the deep-focus limit and the depth range of the Jujuy nest. The slab
geometry is schematic (not Slab2): a slab top steepening from 6 km at the trench to 300 km about 600 km inland, a
70 km thick plate, topography exaggerated. Patagonia and the Antarctic interface are latitude classes and do not show
in a section; the dots are random points inside each zone, not events."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import shapely
import yaml
from matplotlib.patches import Polygon as MPoly

from psha9.common import plots as P

sys.path.insert(0, str(Path(__file__).parents[1]))
import style  # noqa: E402
from style import BOX, box  # noqa: E402

RUN = P.run("classes")
C = yaml.safe_load((RUN / "run.yaml").read_text())["settings"]
IF, CR, IS = C["interface"], C["crustal"], C["inslab"]
X0, X1, Z1 = -220.0, 680.0, 360.0
TH = 70.0
COL = P.CLASS_COLOR
LAB = {"interface": "Interface", "intraslab_shallow": "In-slab shallow", "intraslab_intermediate": "In-slab intermediate",
       "jujuy_nest": "Jujuy nest", "deep_focus": "Deep focus", "forearc": "Forearc", "arc": "Arc", "backarc": "Backarc",
       "outer_rise": "Outer rise"}

top = lambda x: np.where(x < 0, 6.0 + 0.02 * x, 6.0 + 0.12 * x + 0.0006 * x ** 2)
x_at = lambda z: (-0.12 + np.sqrt(0.12 ** 2 + 4 * 0.0006 * (z - 6.0))) / (2 * 0.0006)


def surf(x):
    """Topography: seafloor from the trench to the coast at 120 km, the Andes rising to the arc at 300 km."""
    s = np.where(x < 0, 6.0 + 0.02 * x, 6.0 - 6.0 * np.clip(x / 120.0, 0, 1))
    return s - 22.0 * np.exp(-((x - 300.0) / 110.0) ** 2) - 6.0 * np.clip((x - 200.0) / 200.0, 0, 1) * (x > 200)


def band(xs, lo, hi):
    return shapely.Polygon([*zip(xs, lo), *zip(xs[::-1], hi[::-1])])


xs = np.linspace(X0, X1, 400)
frame = shapely.box(X0, -40, X1, Z1)
ground = band(xs, surf(xs), np.full_like(xs, Z1))
slab = band(xs, top(xs), top(xs) + TH)
over = ground.difference(slab)
water = shapely.box(X0, 0, 120, 60).intersection(frame.difference(ground))
# the zones
xi = np.linspace(0, x_at(IF["top"]), 150)
iface = band(xi, top(xi) - IF["w"], top(xi) + IF["w"]).intersection(ground)
crust = over.intersection(shapely.box(0, -40, X1, CR["cap"]))
sh = slab.intersection(shapely.box(0, -40, x_at(IS["shallow_top"]), Z1)).difference(iface)
mid = slab.intersection(shapely.box(x_at(IS["shallow_top"]), -40, x_at(IS["deep"]), Z1)).difference(iface)
deep = slab.intersection(shapely.box(x_at(IS["deep"]), -40, X1, Z1))
xj = x_at(np.mean(IS["nest"]["depth"]))
nest = shapely.Point(xj + 25, top(xj) + 35).buffer(1).affinity if False else shapely.affinity.scale(shapely.Point(xj + 20, top(xj) + 36).buffer(1), 36, 32).intersection(slab)
orise = slab.intersection(shapely.box(X0 + 60, -40, 0, 48))
zones = {"forearc": crust.intersection(shapely.box(0, -40, 240, Z1)), "arc": crust.intersection(shapely.box(240, -40, 360, Z1)),
         "backarc": crust.intersection(shapely.box(360, -40, X1, Z1)), "outer_rise": orise, "intraslab_shallow": sh,
         "intraslab_intermediate": mid, "deep_focus": deep, "jujuy_nest": nest, "interface": iface}

style.apply(16)
fig, ax = plt.subplots(figsize=(12, 6.75))
draw = lambda g, **kw: [ax.add_patch(MPoly(np.asarray(p.exterior.coords), **kw)) for p in getattr(g, "geoms", [g])]
draw(frame.intersection(shapely.box(X0, -40, X1, 0)).difference(ground), fc="white", ec="none")
draw(over, fc="0.90", ec="none")
draw(slab, fc="0.80", ec="none")
draw(water, fc="#cfe3f0", ec="none")
for k, g in zones.items():
    draw(g, fc=COL[k], ec="none", alpha=0.75 if k != "interface" else 0.9, zorder=3)
for g in (slab, over):
    draw(g, fc="none", ec="0.2", lw=1.0, zorder=4)
rng = np.random.default_rng(3)
for k, g in zones.items():
    n = {"deep_focus": 6, "jujuy_nest": 7, "outer_rise": 8, "arc": 7}.get(k, 12)
    b = g.bounds
    pts = []
    while len(pts) < n:
        p = shapely.Point(rng.uniform(b[0], b[2]), rng.uniform(b[1], b[3]))
        if g.buffer(-4).contains(p):
            pts.append((p.x, p.y))
    ax.scatter(*zip(*pts), s=14, c="0.1", edgecolor="white", lw=0.5, zorder=5)
# rule lines and labels
ax.axhline(CR["cap"], color="0.3", lw=0.7, ls=(0, (3, 3)), zorder=2)
ax.text(X1 - 8, CR["cap"] + 4, f"{CR['cap']:g} km: crustal cap, shallow in-slab top", ha="right", va="top", fontsize=11, color="0.3")
ax.text(x_at(IF["top"]) + 12, IF["top"] + 16, f"Interface band: slab top to {IF['top']:g} km, ±{IF['w']:g} km", ha="left", va="top", fontsize=11, color="0.3")
ax.text(40, IS["deep"] - 4, f"{IS['deep']:g} km: deep focus below", ha="left", va="bottom", fontsize=11, color="0.3")
ax.axhline(IS["deep"], color="0.3", lw=0.7, ls=(0, (3, 3)), zorder=2)
ax.plot([300, 300 - 14, 300 + 14], [surf(300) - 2, surf(300) + 10, surf(300) + 10], color="0.2", lw=0, zorder=6)
ax.add_patch(MPoly([[286, surf(300) + 9], [314, surf(300) + 9], [300, surf(300) - 6]], fc="0.25", ec="none", zorder=6))
for x, s in ((0, "Trench"), (120, "Coast"), (300, "Volcanic arc")):
    ax.text(x, surf(x) - (10 if x == 300 else 3), s, ha="center", va="bottom", fontsize=13, color="0.15", zorder=6)
place = {"interface": (70, 28), "intraslab_shallow": (105, 68), "intraslab_intermediate": (330, 165), "jujuy_nest": (xj - 115, top(xj) + 45),
         "deep_focus": (X1 - 8, Z1 - 26), "forearc": (178, 14), "arc": (300, 28), "backarc": (500, 25), "outer_rise": (-110, 27)}
for k, (x, z) in place.items():
    ha = "right" if k == "deep_focus" else "center"
    ax.text(x, z, LAB[k], ha=ha, va="center", fontsize=14, color="0.1", zorder=6,
            bbox=dict(boxstyle="round,pad=0.25", fc=(1, 1, 1, 0.7), ec="none"))
ax.set_xlim(X0, X1)
ax.set_ylim(Z1, -40)
ax.set_xlabel("Distance from the trench (km)")
ax.set_ylabel("Depth (km)")
ax.set_yticks([0, 50, 100, 200, 300])
ax.spines[["top", "right"]].set_visible(False)
h = [plt.Rectangle((0, 0), 1, 1, fc=COL[k], alpha=0.8, label=LAB[k]) for k in ("interface", "intraslab_shallow", "intraslab_intermediate", "jujuy_nest", "deep_focus", "forearc", "arc", "backarc", "outer_rise")]
box(ax.legend(handles=h, loc="lower left", bbox_to_anchor=(0.01, 0.02), fontsize=12, ncol=1, labelspacing=0.35, handlelength=1.4, **BOX))
P.save(fig, "catalog", "margin_cartoon", slide=True)
print(f"{RUN.name}: interface band slab top to {IF['top']:g} km, \u00b1{IF['w']:g} km; crustal cap {CR['cap']:g} km; deep focus below {IS['deep']:g} km")
