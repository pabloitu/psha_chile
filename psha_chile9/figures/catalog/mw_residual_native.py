"""Magnitude minus the measured Mw of the same events against the magnitude itself, per depth band (to z_cut, z_cut to
z_nest, below z_nest), for the native value (dashed) and our converted Mw (solid) of ISC mb, NEIC mb, CSN ML and INPRES
ML (topic 10 G: the 16 Nov deck figure mag_residual_converted, psha_chile8 catalog/magnitude_check.py, redrawn on the
catalogue build of config/fig.yaml with the helpers of mw_residual_depth.py). Median per 0.2 bin (20 events or more)
with its 95 % bootstrap interval. As 10 F (Pablo, 1 Dec): the magnitudes below m_hi (Mw 5.4, where most events take a
converted Mw) shaded, and a band of ± 0.10, the error of the reference Mw (magnitude.sigma_ref)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import NAME, build, residuals  # noqa: E402

from psha9.catalog import magnitude as G  # noqa: E402
from psha9.common import plots as P  # noqa: E402

SCALES = ["ISC mb", "NEIC mb", "GUC ML", "SJA ML"]
COL = dict(zip(SCALES, [P.SERIES[0], P.SERIES[2], P.SERIES[3], P.SERIES[6]]))
XB = np.round(np.arange(3.7, 6.81, 0.2), 2)
HI, SIG = G.C["m_hi"], G.C["sigma_ref"]["w"]
ZG = [(f"Down to {G.C['z_cut']:g} km", -1.0, G.C["z_cut"]), (f"{G.C['z_cut']:g}–{G.C['z_nest']:g} km", G.C["z_cut"], G.C["z_nest"]),
      (f"Below {G.C['z_nest']:g} km", G.C["z_nest"], 1e4)]
rng = np.random.default_rng(1)

P.apply()
c, M, F, R, e = build()
r = residuals(M, F, R, e, SCALES)
fig, ax = plt.subplots(1, 3, figsize=(6.9, 2.6), sharey=True, layout="constrained")
for a, (lab, z0, z1) in zip(ax, ZG):
    a.axvspan(XB[0], HI, color="#f2c14e", alpha=0.22, lw=0, zorder=0)
    a.axhspan(-SIG, SIG, color="0.45", alpha=0.18, lw=0, zorder=0.5)
    a.axhline(0, color="0.2", lw=0.6, zorder=1)
    for sc in SCALES:
        q = r[(r.scale == sc) & (r.z > z0) & (r.z <= z1)]
        for k, ls in (("x", (0, (3, 1.5))), ("conv", "-")):
            m = q[k].to_numpy(float)
            d = m - q.ref.to_numpy()
            kb = np.digitize(m, XB) - 1
            xs, md, lo, hi = [], [], [], []
            for b in range(len(XB) - 1):
                s = d[kb == b]
                if s.size < 20:
                    continue
                bs = np.median(rng.choice(s, (300, s.size)), axis=1)
                xs += [(XB[b] + XB[b + 1]) / 2]
                md += [np.median(s)]
                lo += [np.percentile(bs, 2.5)]
                hi += [np.percentile(bs, 97.5)]
            if xs:
                if k == "conv":
                    a.fill_between(xs, lo, hi, color=COL[sc], alpha=0.18, lw=0, zorder=2)
                a.plot(xs, md, marker="o" if k == "conv" else None, ms=1.8, lw=1.0 if k == "conv" else 0.8, ls=ls, color=COL[sc], zorder=3)
    a.text(0.04, 0.96, lab, transform=a.transAxes, va="top", fontsize=6.5, zorder=6)
    a.set(xlim=(XB[0], 6.8), ylim=(-0.8, 0.6), xlabel="Native magnitude or converted $M_\\mathrm{w}$")
P.darkgrid(ax, minor=False)
ax[0].set_ylabel("Magnitude − measured $M_\\mathrm{w}$")
h = [plt.Line2D([], [], color=COL[sc], lw=1.0, marker="o", ms=2.5, label=NAME.get(sc, sc)) for sc in SCALES]
h += [plt.Line2D([], [], color="0.3", lw=0.8, ls=(0, (3, 1.5)), label="Native magnitude"), plt.Line2D([], [], color="0.3", lw=1.0, label="Converted $M_\\mathrm{w}$"),
      plt.Rectangle((0, 0), 1, 1, color="0.45", alpha=0.25, label=f"± {SIG:.2f}, error of the reference $M_\\mathrm{{w}}$"),
      plt.Rectangle((0, 0), 1, 1, color="#f2c14e", alpha=0.35, label=f"Below $M_\\mathrm{{w}}$ {HI:g}")]
fig.legend(handles=h, loc="outside lower center", ncol=4, fontsize=6, frameon=False, handlelength=1.8)
P.save(fig, "catalog", "mw_residual_native")
