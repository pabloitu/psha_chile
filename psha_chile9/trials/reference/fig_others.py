"""Trial, not used: our conversions against the published ones of Cabello et al. (2025) and Candia and Macedo (2026)."""
import json

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from psha9.catalog import figs, magnitude as G
from psha9.catalog.match import ROOT

r = ROOT / "runs/catalog/cat-02"
F = json.load(open(r / "relations.json"))
M = pd.read_csv(r / "magnitudes.csv", dtype=str).assign(mag=lambda d: d.mag.astype(float))
c = pd.read_csv(r / "catalog.csv", low_memory=False).set_index("event_id")
W = M[M.scale.isin(["GUC Mwr", "CSN web Mw", "NEIC Mwr"])].pivot(index="event_id", columns="scale", values="mag")
reg = pd.Series(G.first([(k, W[k].to_numpy()) for k in W])[0], index=W.index)
t = pd.read_csv(ROOT / "trials/reference/mb_others.csv")
COL = {"this study": "#4a4a4a", "Cabello": "#d95f02", "Candia–Macedo": "#1b9e77"}
LAB = {"this study": "this study", "Cabello": "Cabello et al. (2025)", "Candia–Macedo": "Candia and Macedo (2026)"}
PUB = {"ISC mb": {"Cabello": lambda x, z: 0.87 * x + 0.75},
       "NEIC mb": {"Cabello": lambda x, z: 1.04 * x - 0.02, "Candia–Macedo": lambda x, z: 0.994 * x + 0.179},
       "GUC ML": {"Cabello": lambda x, z: np.where(z > 50, 0.94 * x + 0.30, 0.80 * x + 1.15)}}
x = np.linspace(3.5, 7.0, 100)
fig, ax = plt.subplots(2, 3, figsize=(6.9, 4.4))
for i, (sc, pub) in enumerate(PUB.items()):
    a = ax[0, i]
    p = M[(M.scale == sc) & M.event_id.isin(reg.index)]
    a.scatter(p.mag, p.event_id.map(reg), s=1.5, color="#9a9a9a", alpha=0.2, lw=0, zorder=1)
    for z, ls in ((20.0, "-"), (100.0, "--")):
        a.plot(x, G.convert(F[sc], x, np.full(len(x), z), np.full(len(x), 2000.0))[0], color=COL["this study"], lw=1.4, ls=ls, zorder=3)
        for k, f in pub.items():
            if k == "Cabello" and sc == "GUC ML" or z == 20.0:
                a.plot(x, f(x, np.full(len(x), z)), color=COL[k], lw=1.4, ls=ls, zorder=3)
    a.plot(x, x, color="k", lw=0.5, ls=":")
    a.text(0.04, 0.94, figs.NAME.get(sc, sc), transform=a.transAxes, va="top")
    a.set(xlim=(3.5, 7.0), ylim=(3.5, 7.5), xlabel="native magnitude")
    b = ax[1, i]
    g = t[t.scale == sc]
    m = g["regional Mw"].str.split("–").str[0].astype(float) + 0.125
    for k, col in (("ours", "this study"), ("Cabello", "Cabello"), ("Candia–Macedo", "Candia–Macedo")):
        if k in g and g[k].notna().any():
            b.plot(m, g[k], marker="o", ms=3, lw=1.2, color=COL[col])
    b.axhspan(-0.1, 0.1, color="w", alpha=0.8, zorder=0)
    b.axhline(0, color="k", lw=0.6)
    b.set(ylim=(-0.15, 0.35), xlabel="regional Mw")
ax[0, 0].set_ylabel("Mw (dots: regional Mw)")
ax[1, 0].set_ylabel("converted − regional Mw")
h = [plt.Line2D([], [], color=v, lw=1.4, label=LAB[k]) for k, v in COL.items()]
h += [plt.Line2D([], [], color="k", lw=1.0, ls="-", label="to 50 km"), plt.Line2D([], [], color="k", lw=1.0, ls="--", label="below 50 km")]
fig.legend(handles=h, loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.5, -0.04), fontsize=6)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(ROOT / "trials/reference/relations_others.png", dpi=200, bbox_inches="tight")
