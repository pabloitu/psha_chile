"""Our Mw against the two published Chilean catalogues (Cabello et al. 2025, Candia and Macedo 2026): b (Aki) against
the lowest magnitude fitted, 1976-2026 and 2011-2026, with 95 % bands, and the declustered rate of Mw >= 5.0 per
period (Gardner-Knopoff from Mw 3.5, 1964 on). Each catalogue on its own events in the collection box. Ported from
psha_chile8 catalog/magnitude_check.py (tests 1 and 2) and the restyled deck figure (fig_bstab)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import CAB, CAN, COLOR, build, others  # noqa: E402

from psha9.catalog.figs import K, aki, gk  # noqa: E402
from psha9.common import plots as P  # noqa: E402

SHOW = np.round(np.arange(4.3, 6.51, 0.1), 1)
PER = K["periods"]
Y0, MD = K["y0"], K["decl_m"]


def tests(c, t_end):
    m = np.round(c.mw.to_numpy(float) + 1e-9, 1)
    yr, t = c.yr.to_numpy(float), c.t.to_numpy(float) / 86400
    ok = np.isfinite(m) & np.isfinite(t) & (yr >= Y0)
    dep = np.zeros(len(m), bool)
    k = ok & (m >= MD)
    dep[k] = gk(t[k], c.lat.to_numpy(float)[k], c.lon.to_numpy(float)[k], m[k])
    B = {}
    for y0 in (1976, 2011):
        x = m[ok & (yr >= y0)]
        B[y0] = (np.array([aki(x, f) for f in SHOW]), np.array([(x >= f - 1e-9).sum() for f in SHOW]))
    keep = ok & ~dep
    r = np.array([(keep & (yr >= a) & (yr < b) & (m >= 5.0 - 1e-9)).sum() / (min(b, t_end) - a) for a, b in PER])
    return B, r


P.apply()
c = build()[0]
cats = {"this study": c} | others()
te = float(c.yr.max())
fig, ax = plt.subplots(1, 3, figsize=(6.9, 2.3), layout="constrained")
for name, d in cats.items():
    B, r = tests(d, te)
    for a, y0 in zip(ax[:2], (1976, 2011)):
        b, n = B[y0]
        a.plot(SHOW, b, color=COLOR[name], lw=1.4 if name == "this study" else 1.1, label=name)
        a.fill_between(SHOW, b * (1 - 1.96 / np.sqrt(n)), b * (1 + 1.96 / np.sqrt(n)), color=COLOR[name], alpha=0.15, lw=0)
    ax[2].plot(range(len(PER)), r, "o-", color=COLOR[name], lw=1.2, ms=3)
    print(name, "b range 4.7-5.8 from 1976:", round(float(np.ptp(B[1976][0][(SHOW >= 4.65) & (SHOW <= 5.85)])), 3), "| rates", r.round(1))
for a, y0 in zip(ax[:2], (1976, 2011)):
    a.axvspan(*K["floors"], color="#f2c14e", alpha=0.3, lw=0, zorder=0)
    a.set(xlabel="lowest magnitude fitted", ylim=(0.5, 1.9), xlim=(4.3, 6.5))
    a.text(0.97, 0.96, f"{y0}–2026", transform=a.transAxes, ha="right", va="top")
ax[0].set_ylabel("b")
ax[2].set_xticks(range(len(PER)), [f"{a}–{str(b - 1)[2:]}" if b < 2090 else f"{a}–" for a, b in PER])
ax[2].set(ylabel="Mw ≥ 5.0 per year, declustered", ylim=(0, None))
P.darkgrid(ax, minor=False)
fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=3)
P.save(fig, "catalog", "mw_b_floor")
