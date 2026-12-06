"""b against the lowest magnitude fitted for our Mw, our native magnitudes, Cabello et al. (2025) and Candia and Macedo
(2026), 2011 to today and 1976 to today, each on the full and the Gardner-Knopoff declustered catalogue (GK from Mw
3.5, 1964 on), with 95 % bands b (1 ± 1.96 / sqrt n) and the floors of the fits shaded (topic 9 G: the 16 Nov deck
figure mag_b_floor, psha_chile8 catalog/magnitude_check.py test 1, redrawn on the catalogue build of config/fig.yaml;
the computation is that of mw_b_floor.py, the helpers of mw_common.py; each catalogue on its own events in the
collection box, its own magnitudes, not homogenised to ours). For analysis (Pablo, 1 Dec)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import COLOR, build, others  # noqa: E402

from psha9.catalog.figs import K, aki, gk  # noqa: E402
from psha9.common import plots as P  # noqa: E402

SHOW = np.round(np.arange(4.3, 6.51, 0.1), 1)
Y0, MD = K["y0"], K["decl_m"]


def curves(c, mw):
    m = np.round(np.asarray(mw, float) + 1e-9, 1)
    yr, t = c.yr.to_numpy(float), c.t.to_numpy(float) / 86400
    ok = np.isfinite(m) & np.isfinite(t) & (yr >= Y0)
    dep = np.zeros(len(m), bool)
    k = ok & (m >= MD)
    dep[k] = gk(t[k], c.lat.to_numpy(float)[k], c.lon.to_numpy(float)[k], m[k])
    out = {}
    for y0 in (2011, 1976):
        for decl in (False, True):
            x = m[ok & (yr >= y0) & ~(dep & decl)]
            out[y0, decl] = (np.array([aki(x, f) for f in SHOW]), np.array([(x >= f - 1e-9).sum() for f in SHOW]))
    return out


P.apply()
c = build()[0]
cats = {"this study": (c, c.mw), "native magnitude": (c, c.native_value.fillna(c.mw))} | {k: (v, v.mw) for k, v in others().items()}
fig, ax = plt.subplots(1, 4, figsize=(6.9, 2.3), sharey=True, layout="constrained")
for name, (d, mw) in cats.items():
    B = curves(d, mw)
    for a, key in zip(ax, [(2011, False), (2011, True), (1976, False), (1976, True)]):
        b, n = B[key]
        lab = "Converted Mw" if name == "this study" else name[0].upper() + name[1:]
        a.plot(SHOW, b, color=COLOR[name], lw=1.3 if name == "this study" else 1.0, ls=(0, (3, 1.5)) if name == "native magnitude" else "-", label=lab)
        a.fill_between(SHOW, b * (1 - 1.96 / np.sqrt(n)), b * (1 + 1.96 / np.sqrt(n)), color=COLOR[name], alpha=0.12, lw=0)
    fl = (SHOW >= 4.65) & (SHOW <= 5.85)
    print(name, {f"{y}{' decl' if d_ else ''}": round(float(np.ptp(B[y, d_][0][fl])), 2) for y, d_ in B}, "b at 5.0 from 1976:", round(float(B[1976, False][0][SHOW == 5.0][0]), 2))
for a, (y0, decl) in zip(ax, [(2011, False), (2011, True), (1976, False), (1976, True)]):
    a.axvspan(*K["floors"], color="#9dc3e0", alpha=0.35, lw=0, zorder=0)
    a.set(xlabel="Lowest magnitude fitted", ylim=(0.4, 2.0), xlim=(4.3, 6.5))
    a.text(0.04, 0.96, f"{y0} to today, {'declustered' if decl else 'full'}", transform=a.transAxes, va="top", fontsize=6)
ax[0].set_ylabel("b")
P.darkgrid(ax, minor=False)
fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=4, fontsize=6, frameon=False)
P.save(fig, "catalog", "mw_b_floor_decl")
