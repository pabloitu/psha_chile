"""Native magnitude to Mw: the calibration pairs (measured Mw of the same events), their median per 0.2 bin, our
inverse relations (solid: down to 50 km or all depths; dashed: deeper) and the published forward relations of
Cabello et al. (2025) and Candia and Macedo (2026) within their stated ranges. Ported from the restyled deck figure
(presentations/261116_psha8_results/figs/figs.py, fig_conv)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import CAB, CAN, COLOR, NAME, PUB, build  # noqa: E402

from psha9.catalog import magnitude as G  # noqa: E402
from psha9.common import plots as P  # noqa: E402

SCALES = ["NEIC mb", "ISC mb", "GUC ML", "ISC MS"]

P.apply()
c, M, F, R, e = build()
pr = M[M.scale.isin(SCALES)].drop_duplicates(["event_id", "scale"]).join(R[R.fit][["y"]], on="event_id", how="inner")
fig, ax = plt.subplots(1, 4, figsize=(6.9, 2.3), sharey=True, layout="constrained")
x = np.linspace(3.4, 7.4, 200)
yy = np.linspace(3.5, 8.5, 200)
for a, sc in zip(ax, SCALES):
    q = pr[pr.scale == sc]
    big = q.y >= 6
    a.scatter(q.mag[~big], q.y[~big], s=1.2, color="#6baed6", alpha=0.25, lw=0, rasterized=True)
    a.scatter(q.mag[big], q.y[big], s=4, color="#08519c", alpha=0.7, lw=0)
    md = q.groupby(np.round(q.mag / 0.2) * 0.2).y.agg(["median", "size"])
    md = md[md["size"] >= 5]
    a.plot(md.index, md["median"], "s", ms=2.5, color="0.2", mfc="white", mew=0.6, zorder=4)
    for g, part in F[sc]["parts"].items():
        if g in ("no depth", "below 150 km") or (sc.endswith("MS") and g != "shallow"):
            continue
        xs = G.pl(part["p"], yy)
        k = (xs >= part["xmin"] - 0.2) & (xs <= part["xmax"] + 0.4)
        a.plot(xs[k], yy[k], color=COLOR["this study"], lw=1.3, ls="--" if g == "deep" else "-", zorder=5)
    for cat, lab, f, (lo, hi) in PUB[sc]:
        y = f(x)
        a.plot(x, np.where((y >= lo) & (y <= hi), y, np.nan), color=COLOR[cat], lw=1.2, ls="--" if lab == "> 50 km" else "-", zorder=5)
    a.plot([3.4, 7.4], [3.4, 7.4], color="0.45", lw=0.5, ls=":")
    a.set(xlim=(3.5, 7.3), ylim=(3.5, 8.5), xlabel=NAME.get(sc, sc))
    a.text(0.04, 0.96, f"{NAME.get(sc, sc)}, {len(q):,} events", transform=a.transAxes, va="top")
ax[0].set_ylabel("measured Mw of the same events")
P.darkgrid(ax, minor=False)
h = [plt.Line2D([], [], color=COLOR["this study"], lw=1.3), plt.Line2D([], [], color=COLOR["this study"], lw=1.3, ls="--"),
     plt.Line2D([], [], color=COLOR[CAB], lw=1.2), plt.Line2D([], [], color=COLOR[CAN], lw=1.2),
     plt.Line2D([], [], ls="", marker="s", ms=2.5, color="0.2", mfc="white"), plt.Line2D([], [], ls="", marker="o", ms=2.5, color="#08519c")]
fig.legend(h, ["this study, ≤ 50 km or all depths", "this study, deeper (dashed: also Cabello > 50 km)", CAB, CAN,
               "median of the pairs per 0.2", "pairs (Mw ≥ 6 darker)"], loc="outside lower center", ncol=3)
P.save(fig, "catalog", "mw_conversions")
