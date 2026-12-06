"""Forearc and backarc mechanisms on a map by type, each event drawn as a short line along the strike of its plane
closer to the table plane of its type; the table planes in the legend (topic 36 AH: trials/stats04/c_fore_back.py,
redrawn on the STATS run of config/fig.yaml and its DATA run; Pablo, 1 Dec: on the house basemap, the panels close
together). The subject class filled in its class colour, the other crustal classes outlined."""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely

from stats_common import DAT, ST

from psha9.common import plots as P
from psha9.common.plots import maps as MP
from psha9.stats import mech as M

sys.path.insert(0, str(Path(__file__).parents[1]))
from style import BOX, box  # noqa: E402

COL = {"strike-slip": "#4d9221", "normal": "#2166ac", "reverse": "#b2182b"}
e = pd.read_csv(ST / "mech_events.csv", low_memory=False)
e = e[e.inside & e.cls.isin(["forearc", "backarc"])].copy()
e["kind"], _ = M.kind(e[["pP", "pT", "pB"]].to_numpy(), False)
g = json.load(open(DAT / "crustal_classes.geojson"))

EXT = [-76.5, -65.0, -46.5, -15.0]
P.apply()
pw, ph = MP.panel_size(EXT, 2.95)
W, L, G, B = 6.9, 0.42, 0.06, 0.32
H = ph + B + 0.08
fig = plt.figure(figsize=(W, H))
for i, c in enumerate(("forearc", "backarc")):
    ax = MP.domain_map(fig, ([(L + i * (pw + G)) / W, B / H, pw / W, ph / H],), EXT, labels="left" if i == 0 else "bottom", trench=True)
    for f in g["features"]:
        sh = shapely.geometry.shape(f["geometry"])
        on = f["properties"]["cls"] == c
        ax.add_geometries([sh], MP.PC, fc=P.CLASS_COLOR[c] if on else "none", alpha=0.25 if on else 1, ec="0.35", lw=0.4, zorder=2)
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
        Ls = 0.12 + 0.25 * (z.mw.to_numpy() - 5)
        dx, dy = Ls * np.sin(st) / np.cos(np.radians(z.lat)), Ls * np.cos(st)
        for x, y, u, v, w in zip(z.lon, z.lat, dx, dy, z.w):
            ax.plot([x - u, x + u], [y - v, y + v], color=col, lw=0.9, alpha=0.3 + 0.6 * w, transform=MP.PC, zorder=3)
        ax.scatter(z.lon, z.lat, s=(z.mw - 4.2) ** 3 * 2, color=col, alpha=0.3 + 0.6 * z.w, ec="k", lw=0.2, transform=MP.PC, zorder=4,
                   label=f"{k[0].upper() + k[1:]} {z.w.sum() / q.w.sum():.2f}" + (f", table {pk[0]:g}/{pk[1]:g}/{pk[2]:g}" if pk else ""))
    ax.text(0.04, 0.985, f"{c[0].upper() + c[1:]}\n{q.w.sum():.0f} by weight", transform=ax.transAxes, va="top", fontsize=6.5, zorder=6)
    box(ax.legend(loc="lower right", fontsize=5.5, handletextpad=0.3, **BOX))
P.save(fig, "stats", "npd_strikes")
