"""Conversions to Mw per native scale and depth group (D-MAG-07): reference Mw against the native magnitude with the
relation of each group (dashed: the all-depth relation of events without a depth); below, converted − reference Mw
against the reference Mw, median per 0.2 bin. Surface-wave relations only to their depth limit. Ported from the CAT
check figure (psha9 catalog/figs.py, fig_relations)."""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import NAME, build  # noqa: E402

from psha9.catalog import magnitude as G  # noqa: E402
from psha9.catalog.figs import K  # noqa: E402
from psha9.common import plots as P  # noqa: E402

C = P.palette("tol_muted")
GROUP = {"shallow": C[1], "deep": C[6], "below 150 km": C[0], "all": "0.3", "no depth": "0.3"}

P.apply()
c, M, F, R, e = build()
sc = [s for s in K["scales"] if s in F]
fig, ax = plt.subplots(2, len(sc), figsize=(6.9, 3.4), gridspec_kw=dict(height_ratios=[1.6, 1]), layout="constrained")
p0 = M[M.scale.isin(sc)].drop_duplicates(["event_id", "scale"]).join(R[R.fit][["y"]], on="event_id", how="inner").join(
    e.set_index("event_id")[["z", "yr"]], on="event_id")
yy, bb = np.linspace(3.8, 8.0, 50), np.arange(4.0, 7.6, 0.2)
for i, s in enumerate(sc):
    p, f = p0[p0.scale == s], F[s]
    sw = bool(re.match(G.C["sw"], s))
    g = G.groups(f["split"], p.z.to_numpy(float), p.yr.to_numpy(float))
    conv = G.convert(f, p.mag.to_numpy(float), p.z.to_numpy(float), p.yr.to_numpy(float))[0]
    for q, part in f["parts"].items():
        if sw and q in ("deep", "below 150 km"):
            continue
        col = GROUP.get(q, GROUP["all"])
        ax[0, i].plot(G.pl(part["p"], yy), yy, color=col, lw=1.2, ls="--" if q == "no depth" else "-", zorder=3)
        if q == "no depth":
            continue
        k = (g == q) & np.isfinite(p.z.to_numpy(float))
        y = p.y.to_numpy()[k]
        ax[0, i].scatter(p.mag[k], y, s=1.0, color=col, alpha=0.25, lw=0, rasterized=True)
        rr = conv[k] - y
        md = [np.median(rr[(y >= a) & (y < a + 0.2)]) if ((y >= a) & (y < a + 0.2)).sum() >= 10 else np.nan for a in bb]
        ax[1, i].scatter(y, rr, s=1.0, color=col, alpha=0.2, lw=0, rasterized=True)
        ax[1, i].plot(bb + 0.1, md, color=col, lw=1.2)
    ax[0, i].plot(yy, yy, color="k", lw=0.4, ls=":")
    ax[0, i].text(0.05, 0.95, NAME.get(s, s), transform=ax[0, i].transAxes, va="top")
    ax[0, i].set(xlim=(3.0, 8.0), ylim=(3.8, 8.0))
    ax[1, i].axhline(0, color="k", lw=0.5)
    ax[1, i].set(ylim=(-1, 1), xlim=(3.8, 8.0))
ax[0, 0].set(ylabel="reference Mw", xlabel="native magnitude")
ax[1, 0].set_xlabel("reference Mw")
ax[1, 0].set_ylabel("converted − reference")
P.darkgrid(ax, minor=False)
h = [plt.Line2D([], [], color=v, lw=1.2, ls="--" if k == "no depth" else "-", label=k if k != "no depth" else "no depth (all-depth relation)")
     for k, v in GROUP.items() if k != "all"]
fig.legend(handles=h, loc="outside lower center", ncol=4)
P.save(fig, "catalog", "mw_relations")
