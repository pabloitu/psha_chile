"""Trial, not used: item c. Mechanism types per class in stats-04 (cat-07, data-07) and stats-05 (cat-08, data-08),
the representative planes of each type, and the Kagan angle of the planes picked on 20 Nov to them; a map of the arc
mechanisms by type on both arcs."""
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
RUNS = {"stats-04": "data-07", "stats-05": "data-08"}
COL = {"strike-slip": "#4c72b0", "normal": "#55a868", "reverse": "#c44e52", "oblique": "0.6"}

rows, ev = [], {}
for r in RUNS:
    e = pd.read_csv(ROOT / f"runs/stats/{r}/mech_events.csv", low_memory=False)
    e = e[e.inside.astype(bool)].copy()
    out = []
    for c, q in e.groupby("cls", sort=False):
        q["kind"], q["obl"] = M.kind(q[["pP", "pT", "pB"]].to_numpy(), M.P["oblique"][q.family.iat[0]])
        out.append(q)
        sh = M.shares(q)
        for k in M.TYPES:
            if not sh.get(k, 0) > 0:
                continue
            a, b = M.representative(q[q.kind == k]) if (q.kind == k).sum() else (None, None)
            p = M.P["pick"].get(c, {}).get(k)
            rows.append(dict(run=r, cls=c, kind=k, w=round(q.w.sum(), 1), share=round(sh[k], 3),
                             rep1="/".join(f"{v:.0f}" for v in M.rnd(a)), rep2="/".join(f"{v:.0f}" for v in M.rnd(b)),
                             pick="/".join(f"{v:g}" for v in p) if p else "",
                             kagan=round(M.kagan(tuple(p), a), 1) if p else np.nan))
    ev[r] = pd.concat(out)
t = pd.DataFrame(rows)
t.to_csv(HERE / "c_planes.csv", index=False)
pd.set_option("display.width", 200)
print(t.to_string(index=False))

FG.rc()
fig, axs = plt.subplots(1, 2, figsize=(6.9, 4.6), sharey=True)
for ax, (r, d) in zip(axs, RUNS.items()):
    g = json.load(open(ROOT / f"runs/data/{d}/crustal_classes.geojson"))
    for f in g["features"]:
        s = shapely.geometry.shape(f["geometry"])
        for p in getattr(s, "geoms", [s]):
            x, y = p.exterior.xy
            ax.fill(x, y, color="#f2e6c9" if f["properties"]["cls"] == "arc" else "0.93", lw=0.4, ec="0.6", zorder=0)
    q = ev[r][ev[r].cls == "arc"]
    for k, c in COL.items():
        z = q[q.kind == k]
        if len(z):
            ax.scatter(z.lon, z.lat, s=(z.mw - 4.2) ** 3 * 4, color=c, alpha=0.3 + 0.6 * z.w, ec="k", lw=0.2, zorder=2,
                       label=f"{k} {z.w.sum() / q.w.sum():.2f}")
    ax.set(xlim=(-76, -64), ylim=(-46.5, -15), aspect=1 / np.cos(np.radians(30)), title=f"{r}, arc, {q.w.sum():.0f} by weight")
    ax.legend(frameon=False, fontsize=6, loc="lower right")
fig.tight_layout(pad=0.3)
FG.save(fig, HERE / "c_arc.png")
