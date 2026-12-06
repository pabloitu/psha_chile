"""The conversions to Mw as Mw minus the native magnitude against the native magnitude, per scale (ISC mb, NEIC mb, CSN
ML, INPRES ML) and depth band (to z_cut, z_cut to z_nest, below z_nest; config/catalog.yaml) (topic 8 H: psha_chile8
catalog/FIGURES/magnitudes/compare_relations.png, redrawn on the catalogue build of config/fig.yaml in the house style
with the helpers of 10 F and 8 Q): our relation of the band (psha9.catalog.magnitude.convert at the band's middle
depth), the published relations of Cabello et al. (2025) and Candia and Macedo (2026), the reference Mw of our events
(grey dots, and their median per 0.1), and each published catalogue's own Mw on our events without a measured Mw
(matched in psha_chile8 explore/P1, joined by event id; median per 0.1). The magnitudes below m_hi (Mw 5.4) shaded as
10 F. Pablo, 2 Dec: our style, the events more visible, the larger ones most (size and opacity of each event rise with
its native magnitude, so the fit at large magnitudes can be followed)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import CAB, CAN, COLOR, NAME, build, published, residuals  # noqa: E402

from psha9.catalog import magnitude as G  # noqa: E402
from psha9.common import plots as P  # noqa: E402

SCALES = ["ISC mb", "NEIC mb", "GUC ML", "SJA ML"]
HI = G.C["m_hi"]
ZG = [(f"down to {G.C['z_cut']:g} km", -1.0, G.C["z_cut"], 25.0), (f"{G.C['z_cut']:g}–{G.C['z_nest']:g} km", G.C["z_cut"], G.C["z_nest"], 100.0),
      (f"below {G.C['z_nest']:g} km", G.C["z_nest"], 1e4, 200.0)]
XB = np.round(np.arange(3.95, 6.86, 0.1), 2)
xx = np.linspace(4.0, 6.8, 60)

P.apply()
c, M, F, R, e = build()
r = residuals(M, F, R, e, SCALES)
oth = {}
for k, nm in (("cabello", CAB), ("candia", CAN)):
    t = pd.read_csv(P.ROOT.parent / "psha_chile8/explore/P1/tables" / f"{k}_events_2026-11-16.csv", low_memory=False)
    t = t[t.matched & t.event_id.notna()].drop_duplicates("event_id").set_index("event_id").mw
    oth[nm] = t
direct = set(c.event_id[c.mw_kind == "direct"])
nat = M[M.scale.isin(SCALES)].drop_duplicates(["event_id", "scale"]).join(e.set_index("event_id")[["z"]], on="event_id")
fig, ax = plt.subplots(len(SCALES), len(ZG), figsize=(6.9, 8.2), sharex=True, sharey=True, layout="constrained")
for i, sc in enumerate(SCALES):
    for j, (lab, z0, z1, zm) in enumerate(ZG):
        a = ax[i, j]
        a.axvspan(3.9, HI, color="#f2c14e", alpha=0.22, lw=0, zorder=0)
        a.axhline(0, color="0.2", lw=0.6, zorder=1)
        q = r[(r.scale == sc) & (r.z > z0) & (r.z <= z1)]
        d = q.ref.to_numpy() - q.x.to_numpy()
        f = np.clip((q.x.to_numpy(float) - 4.0) / 2.5, 0, 1)
        rgba = np.tile(matplotlib.colors.to_rgba("0.5"), (len(q), 1))
        rgba[:, 3] = 0.08 + 0.6 * f ** 1.5
        a.scatter(q.x, d, s=0.6 + 9 * f ** 2, c=rgba, lw=0, zorder=2, rasterized=True)
        kb = np.digitize(q.x, XB) - 1
        md = [(XB[b] + 0.05, np.median(d[kb == b])) for b in range(len(XB) - 1) if (kb == b).sum() >= 10]
        if md:
            a.plot(*zip(*md), "o", ms=2.2, color="k", zorder=5)
        y = G.convert(F[sc], xx, np.full(xx.size, zm), np.full(xx.size, 2015.0))[0]
        a.plot(xx, y - xx, color=COLOR["this study"], lw=1.4, zorder=6)
        for nm, v in published(sc, xx, np.full(xx.size, zm)).items():
            a.plot(xx, v - xx, color=COLOR[nm], lw=1.1, ls=(0, (4, 2)), zorder=6)
        n = nat[(nat.scale == sc) & (nat.z > z0) & (nat.z <= z1) & ~nat.event_id.isin(direct)]
        for nm, mk in ((CAB, "o"), (CAN, "s")):
            w = n.event_id.map(oth[nm])
            ok = w.notna().to_numpy()
            x0, dd = n.mag.to_numpy(float)[ok], (w[ok] - n.mag[ok]).to_numpy(float)
            kb = np.digitize(x0, XB) - 1
            md = [(XB[b] + 0.05, np.median(dd[kb == b])) for b in range(len(XB) - 1) if (kb == b).sum() >= 10]
            if md:
                a.plot(*zip(*md), mk, ms=3.0, mfc="none", mec=COLOR[nm], mew=0.8, zorder=4)
        a.text(0.04, 0.05, f"{NAME.get(sc, sc)}, {lab}", transform=a.transAxes, fontsize=6, zorder=7)
        a.set(xlim=(3.95, 6.8), ylim=(-1.0, 1.3))
P.darkgrid(ax, minor=False)
for a in ax[:, 0]:
    a.set_ylabel("$M_\\mathrm{w}$ − native")
for a in ax[-1]:
    a.set_xlabel("Native magnitude")
h = [plt.Line2D([], [], ls="", marker="o", ms=3, color="0.45", alpha=0.6, label="Reference $M_\\mathrm{w}$ of our events"),
     plt.Line2D([], [], ls="", marker="o", ms=3, color="k", label="Its median per 0.1"),
     plt.Line2D([], [], color=COLOR["this study"], lw=1.4, label="Our relation"),
     plt.Line2D([], [], color=COLOR[CAB], lw=1.1, ls=(0, (4, 2)), label=f"{CAB}, relation"),
     plt.Line2D([], [], color=COLOR[CAN], lw=1.1, ls=(0, (4, 2)), label=f"{CAN}, relation"),
     plt.Line2D([], [], ls="", marker="o", ms=4, mfc="none", mec=COLOR[CAB], label=f"{CAB}, their $M_\\mathrm{{w}}$ on our events"),
     plt.Line2D([], [], ls="", marker="s", ms=4, mfc="none", mec=COLOR[CAN], label=f"{CAN}, their $M_\\mathrm{{w}}$ on our events"),
     plt.Rectangle((0, 0), 1, 1, color="#f2c14e", alpha=0.35, label=f"Below $M_\\mathrm{{w}}$ {HI:g}")]
fig.legend(handles=h, loc="outside lower center", ncol=3, fontsize=5.8, frameon=False, handlelength=1.8)
P.save(fig, "catalog", "mw_relations_compare")
