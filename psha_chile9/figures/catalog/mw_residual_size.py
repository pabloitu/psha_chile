"""Converted minus measured Mw of the same events against the converted Mw, per native scale (ISC mb, NEIC mb, CSN ML)
and depth band (to z_cut, z_cut to z_nest, below z_nest; config/catalog.yaml), for our conversion and the relations of
Cabello et al. (2025) and Candia and Macedo (2026) applied to the same native values (topic 10 F: the 16 Nov deck
figure mag_compare_residual, psha_chile8 catalog/magnitude_check.py, redrawn on the catalogue build of config/fig.yaml
with the helpers of mw_residual_depth.py). Median per 0.2 bin (20 events or more) with its 95 % bootstrap interval.
Pablo, 1 Dec: mark the magnitudes that matter (below m_hi, Mw 5.4: since 1964, 80 % of the events of Mw 4.5-5.0 and
57 % of Mw 5.0-5.4 take a converted Mw, 26 % or fewer above), a band around zero (± 0.10, the error of the reference
Mw, magnitude.sigma_ref), and which conversion fits better there: the root-mean-square residual of the events with a
converted Mw from 4.5 to 5.4, written per catalogue."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import COLOR, NAME, build, published, residuals  # noqa: E402

from psha9.catalog import magnitude as G  # noqa: E402
from psha9.common import plots as P  # noqa: E402

SCALES = ["ISC mb", "NEIC mb", "GUC ML"]
XB = np.round(np.arange(4.3, 6.81, 0.2), 2)
HI, SIG = G.C["m_hi"], G.C["sigma_ref"]["w"]
ZG = [(f"down to {G.C['z_cut']:g} km", -1.0, G.C["z_cut"]), (f"{G.C['z_cut']:g}–{G.C['z_nest']:g} km", G.C["z_cut"], G.C["z_nest"]),
      (f"below {G.C['z_nest']:g} km", G.C["z_nest"], 1e4)]
CATS = {"this study": "Our conversion", "Cabello et al. (2025)": "Cabello et al. (2025)", "Candia and Macedo (2026)": "Candia and Macedo (2026)"}
rng = np.random.default_rng(1)

P.apply()
c, M, F, R, e = build()
r = residuals(M, F, R, e, SCALES)
fig, ax = plt.subplots(len(SCALES), len(ZG), figsize=(6.9, 6.0), sharex=True, sharey=True, layout="constrained")
for i, sc in enumerate(SCALES):
    for j, (lab, z0, z1) in enumerate(ZG):
        a = ax[i, j]
        q = r[(r.scale == sc) & (r.z > z0) & (r.z <= z1)]
        a.axvspan(4.3, HI, color="#f2c14e", alpha=0.22, lw=0, zorder=0)
        a.axhspan(-SIG, SIG, color="0.45", alpha=0.18, lw=0, zorder=0.5)
        a.axhline(0, color="0.2", lw=0.6, zorder=1)
        v = {"this study": q.conv.to_numpy()} | published(sc, q.x.to_numpy(), q.z.to_numpy())
        txt = []
        for k, m in v.items():
            d = np.asarray(m, float) - q.ref.to_numpy()
            kb = np.digitize(m, XB) - 1
            xs, md, lo, hi = [], [], [], []
            for b in range(len(XB) - 1):
                s = d[kb == b]
                if s.size < 20:
                    continue
                bs = np.median(rng.choice(s, (300, s.size)), axis=1)
                xs.append((XB[b] + XB[b + 1]) / 2)
                md.append(np.median(s))
                lo.append(np.percentile(bs, 2.5))
                hi.append(np.percentile(bs, 97.5))
            if not xs:
                continue
            a.fill_between(xs, lo, hi, color=COLOR[k], alpha=0.2, lw=0, zorder=2)
            a.plot(xs, md, marker="o", ms=2.2, lw=1.1, color=COLOR[k], zorder=3, label=CATS[k])
            w = (np.asarray(m) >= 4.5 - 1e-9) & (np.asarray(m) < HI - 1e-9)
            if w.sum() >= 20:
                txt.append((COLOR[k], f"{np.sqrt(np.mean(d[w] ** 2)):.2f}"))
        for n, (col, t) in enumerate(txt):
            a.text(0.97, 0.05 + 0.085 * n, t, transform=a.transAxes, ha="right", va="bottom", fontsize=5.5, color=col, zorder=6)
        a.text(0.04, 0.96, f"{NAME.get(sc, sc)}, {lab}", transform=a.transAxes, va="top", fontsize=6, zorder=6)
        a.set(xlim=(4.3, 6.8), ylim=(-0.6, 0.6))
        print(sc, lab, len(q), [t for _, t in txt])
P.darkgrid(ax, minor=False)
for a in ax[:, 0]:
    a.set_ylabel("Converted − measured $M_\\mathrm{w}$")
for a in ax[-1]:
    a.set_xlabel("Converted $M_\\mathrm{w}$")
h = [plt.Line2D([], [], color=COLOR[k], marker="o", ms=2.5, lw=1.1, label=v) for k, v in CATS.items()]
h += [plt.Rectangle((0, 0), 1, 1, color="0.45", alpha=0.25, label=f"± {SIG:.2f}, error of the reference $M_\\mathrm{{w}}$"),
      plt.Rectangle((0, 0), 1, 1, color="#f2c14e", alpha=0.35, label=f"Below $M_\\mathrm{{w}}$ {HI:g}: most events take a converted $M_\\mathrm{{w}}$"),
      plt.Line2D([], [], ls="", label="Numbers: RMS residual, $M_\\mathrm{w}$ 4.5–5.4")]
fig.legend(handles=h, loc="outside lower center", ncol=3, fontsize=6, frameon=False, handlelength=1.6)
P.save(fig, "catalog", "mw_residual_size")
