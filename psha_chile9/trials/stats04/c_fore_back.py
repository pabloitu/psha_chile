"""Trial, not used: forearc and backarc mechanisms of stats-05 on a map, by type, each event drawn as a short line
along the strike of its plane closer to the picked plane of its type; the picks and the type means in the table."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely

from psha9.stats import mech as M
from psha9.stats import figs as FG
from psha9.stats.gr import ROOT

HERE = ROOT / "trials/stats04"
COL = {"strike-slip": "#4c72b0", "normal": "#55a868", "reverse": "#c44e52"}
e = pd.read_csv(ROOT / "runs/stats/stats-05/mech_events.csv", low_memory=False)
e = e[e.inside.astype(bool) & e.cls.isin(["forearc", "backarc"])].copy()
e["kind"], _ = M.kind(e[["pP", "pT", "pB"]].to_numpy(), False)
g = json.load(open(ROOT / "runs/data/data-08/crustal_classes.geojson"))

FG.rc()
fig, axs = plt.subplots(1, 2, figsize=(6.9, 5.2), sharey=True)
for ax, c in zip(axs, ("forearc", "backarc")):
    for f in g["features"]:
        s = shapely.geometry.shape(f["geometry"])
        for p in getattr(s, "geoms", [s]):
            ax.fill(*p.exterior.xy, color="#f2e6c9" if f["properties"]["cls"] == c else "0.93", lw=0.4, ec="0.6", zorder=0)
    q = e[e.cls == c]
    for k, col in COL.items():
        z = q[q.kind == k]
        if not len(z):
            continue
        pk = M.P["pick"][c].get(k)
        st = []
        for r in z.itertuples():
            a, b = (r.strike1, r.dip1, r.rake1), (r.strike2, r.dip2, r.rake2)
            st.append(a[0] if pk is None or abs(np.cos(np.radians(a[0] - pk[0]))) >= abs(np.cos(np.radians(b[0] - pk[0]))) else b[0])
        st = np.radians(st)
        L = 0.12 + 0.25 * (z.mw.to_numpy() - 5)
        dx, dy = L * np.sin(st) / np.cos(np.radians(z.lat)), L * np.cos(st)
        for x, y, u, v, w in zip(z.lon, z.lat, dx, dy, z.w):
            ax.plot([x - u, x + u], [y - v, y + v], color=col, lw=1.0, alpha=0.3 + 0.6 * w, zorder=2)
        ax.scatter(z.lon, z.lat, s=(z.mw - 4.2) ** 3 * 3, color=col, alpha=0.3 + 0.6 * z.w, ec="k", lw=0.2, zorder=3,
                   label=f"{k} {z.w.sum() / q.w.sum():.2f}" + (f", pick {pk[0]:g}/{pk[1]:g}/{pk[2]:g}" if pk else ""))
    ax.set(xlim=(-76, -63), ylim=(-46.5, -15), aspect=1 / np.cos(np.radians(30)), title=f"{c}, {q.w.sum():.0f} by weight")
    ax.legend(frameon=False, fontsize=5.5, loc="lower right")
fig.tight_layout(pad=0.3)
FG.save(fig, HERE / "c_fore_back.png")
