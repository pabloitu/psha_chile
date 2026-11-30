"""Magnitude minus the measured Mw of the same events against depth, per native scale: the native value, our
converted Mw, and the relations of Cabello et al. (2025) and Candia and Macedo (2026) applied to the same native
values; median per 25 km (bins with 20 events or more). Ported from psha_chile8 catalog/magnitude_check.py
(residual_depth, compare_residual_depth)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import COLOR, NAME, build, published, residuals  # noqa: E402

from psha9.catalog import magnitude as G  # noqa: E402
from psha9.common import plots as P  # noqa: E402

SCALES = ["ISC mb", "NEIC mb", "GUC ML", "SJA ML"]
ZB = np.arange(0, 325, 25)

P.apply()
c, M, F, R, e = build()
r = residuals(M, F, R, e, SCALES)
fig, ax = plt.subplots(1, len(SCALES), figsize=(6.9, 2.2), sharey=True, layout="constrained")
for a, sc in zip(ax, SCALES):
    q = r[(r.scale == sc) & r.z.notna()]
    v = {"native magnitude": q.x, "this study": q.conv} | published(sc, q.x.to_numpy(), q.z.to_numpy())
    for k, m in v.items():
        g = (pd.Series(np.asarray(m), index=q.index) - q.ref).groupby(pd.cut(q.z, ZB), observed=True)
        md, n = g.median(), g.count()
        x, ok = np.array([b.mid for b in md.index]), n.to_numpy() >= 20
        a.plot(x[ok], md[ok], marker="o", color=COLOR[k], lw=1.3, ms=2.5, ls="--" if k == "native magnitude" else "-",
               label="our converted Mw" if k == "this study" else k)
    for zc in (G.C["z_cut"], G.C["z_nest"]):
        a.axvline(zc, color="0.45", lw=0.6, ls=":")
    a.axhline(0, color="0.2", lw=0.6)
    a.text(0.04, 0.96, NAME.get(sc, sc), transform=a.transAxes, va="top")
    a.set(xlabel="depth (km)", ylim=(-0.7, 0.6), xlim=(0, 300))
ax[0].set_ylabel("magnitude − measured Mw")
P.darkgrid(ax, minor=False)
h = {}
for a in ax:
    for hh, ll in zip(*a.get_legend_handles_labels()):
        h.setdefault(ll, hh)
fig.legend(h.values(), h.keys(), loc="outside lower center", ncol=4)
P.save(fig, "catalog", "mw_residual_depth")
