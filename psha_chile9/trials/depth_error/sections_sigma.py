"""Trial, not used: E-W sections of cat-10 with the Slab2 top, the interface band (slab top +- w down to a slab top of
`top`), and each event's depth with its sigma: the error the source reports (blue), the table (orange), and in grey the
part added by a 5 km minimum. Markers by class. Mw >= 4.5, within `half` degrees of each latitude."""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

H = Path(__file__).parent
ROOT = H.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from psha9.catalog import classify as C  # noqa: E402
from psha9.catalog.class_figs import CLASS, show  # noqa: E402

LATS, HALF, X, ZMAX, FLOOR = [-20.3, -30.3, -35.0], 0.225, (-74.0, -66.5), 250.0, 5.0
I = C.S["interface"]
KC = {"reported": "#2a78b5", "table": "#e0a030", "low quality": "#666666", "literature": "#7b4fa0"}
plt.rcParams.update({"font.family": "Ubuntu", "font.size": 7, "axes.facecolor": "#eaeaf2", "axes.edgecolor": "none",
                     "axes.grid": True, "grid.color": "white", "axes.axisbelow": True})
c = pd.read_csv(ROOT / "runs/catalog/cat-10/catalog.csv", low_memory=False)
c = c[(c.mw >= 4.45) & c.depth.notna() & c.depth_assigned.isna()].copy()
c["show"] = show(c)
c = c[c.show.isin(list(CLASS))].sort_values("mw")
xs = np.linspace(*X, 800)
fig, ax = plt.subplots(len(LATS), 1, figsize=(17.5 / 2.54, 21 / 2.54), sharex=True)
rows = []
for a, y in zip(ax, LATS):
    top = C.slab_at(xs, np.full(xs.size, y))[0]
    b = top <= I["top"]
    a.fill_between(xs, np.where(b, top + I["offset"] - I["w"], np.nan), np.where(b, top + I["offset"] + I["w"], np.nan),
                   color="#4682b4", alpha=0.18, lw=0, zorder=1)
    a.plot(xs, top, color="k", lw=1.2, zorder=2)
    e = c[(c.lat - y).abs() <= HALF]
    s = e.depth_sigma.to_numpy(float)
    f = np.maximum(s, FLOOR)
    a.vlines(e.lon, e.depth - f, e.depth + f, color="#bdbdbd", lw=2.4, zorder=2)
    a.vlines(e.lon, e.depth - s, e.depth + s, color=[KC.get(k, "#666666") for k in e.depth_sigma_kind], lw=1.0, zorder=3)
    a.scatter(e.lon, e.depth, s=np.clip(e.mw - 3.0, 0.3, 6) ** 2 * 1.2, c=[CLASS[k][1] for k in e.show], lw=0.2, ec="w", zorder=4)
    for _, r in e[e.mw >= 6.95].iterrows():
        a.annotate(f"M {r.mw:.1f}", (r.lon, r.depth), xytext=(5, -8), textcoords="offset points", fontsize=6, zorder=5)
    k = e.depth_sigma_kind.value_counts().to_dict()
    a.text(0.01, 0.04, f"{-y:.2f}° S ± {HALF * 111:.0f} km, Mw ≥ 4.5, {len(e)} events: "
           + ", ".join(f"{v} {q}" for q, v in k.items()) + f"; {int((s < FLOOR).sum())} below 5 km",
           transform=a.transAxes, ha="left", fontsize=6)
    a.set(xlim=X, ylim=(ZMAX, -5), ylabel="Depth (km)")
    a.tick_params(length=0)
    rows.append(dict(lat=y, n=len(e), **k, below_floor=int((s < FLOOR).sum())))
ax[-1].set_xlabel("Longitude (°)")
h = [Line2D([], [], color=v, lw=1.5, label=f"σ {q}" if q != "literature" else "σ literature") for q, v in KC.items() if q != "low quality"]
h += [Line2D([], [], color="#b0b0b0", lw=1.5, label="added by a 5 km minimum"), Line2D([], [], color="k", lw=1.2, label="Slab2 top"),
      plt.Rectangle((0, 0), 1, 1, color="#4682b4", alpha=0.18, label=f"interface band ± {I['w']:g} km")]
cls = [k for k in CLASS if k in set(c[np.any([(c.lat - y).abs() <= HALF for y in LATS], axis=0)].show)]
h += [Line2D([], [], ls="", marker="o", ms=4, mfc=CLASS[k][1], mec="w", label=CLASS[k][0]) for k in cls]
fig.legend(handles=h, loc="lower center", ncol=4, frameon=False, fontsize=6.5)
fig.subplots_adjust(left=0.08, right=0.98, top=0.99, bottom=0.14, hspace=0.06)
fig.savefig(H / "sections_sigma_cat-10.png", dpi=250)
print(pd.DataFrame(rows).to_string(index=False))
