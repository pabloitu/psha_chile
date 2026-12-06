"""Arc mechanisms by type on a map, the arc class filled (topic 36 AF: trials/stats04/c_arc.py, redrawn on the STATS
run of config/fig.yaml and its DATA run). The trial compared the arc of two runs side by side; stats-11 splits the arc
at 19.1° S (planes.parts), so the two panels are the arc south and north of it. Legend: share of each type by weight."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely

from stats_common import DAT, FG, ST

from psha9.common import plots as P
from psha9.stats import mech as M

COL = {"strike-slip": "#4d9221", "normal": "#2166ac", "reverse": "#b2182b", "oblique": "0.6"}
cut = M.P["parts"]["arc"]["arc_north"]

e = pd.read_csv(ST / "mech_events.csv", low_memory=False)
e = e[e.inside & e.cls.isin(["arc", "arc_north"])].copy()
e["kind"], _ = M.kind(e[["pP", "pT", "pB"]].to_numpy(), M.P["oblique"]["crustal"])
g = json.load(open(DAT / "crustal_classes.geojson"))
FG.rc()
fig, axs = plt.subplots(1, 2, figsize=(6.9, 4.6), sharey=True)
for ax, (c, tag) in zip(axs, (("arc", f"Arc south of {-cut:g}° S"), ("arc_north", f"Arc north of {-cut:g}° S"))):
    for f in g["features"]:
        s = shapely.geometry.shape(f["geometry"])
        for p in getattr(s, "geoms", [s]):
            ax.fill(*p.exterior.xy, color="#f2e6c9" if f["properties"]["cls"] == "arc" else "0.93", lw=0.4, ec="0.6", zorder=0)
    ax.axhline(cut, color="0.35", lw=0.5, ls=(0, (3, 2)), zorder=1)
    q = e[e.cls == c]
    for k, col in COL.items():
        z = q[q.kind == k]
        if len(z):
            ax.scatter(z.lon, z.lat, s=(z.mw - 4.2) ** 3 * 4, color=col, alpha=0.3 + 0.6 * z.w, ec="k", lw=0.2, zorder=2,
                       label=f"{k[0].upper() + k[1:]} {z.w.sum() / q.w.sum():.2f}")
    ax.set(xlim=(-76, -64), ylim=(-46.5, -15), aspect=1 / np.cos(np.radians(30)))
    ax.text(0.97, 0.985, f"{tag}\n{q.w.sum():.0f} by weight", transform=ax.transAxes, va="top", ha="right", fontsize=7)
    ax.legend(frameon=False, fontsize=6, loc="lower right")
    print(c, round(q.w.sum(), 1), {k: round(z.w.sum() / q.w.sum(), 2) for k, z in q.groupby("kind")})
fig.tight_layout(pad=0.3)
P.save(fig, "stats", "npd_arc")
