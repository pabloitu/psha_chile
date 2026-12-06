"""Trial, not used: forward fits (Mw on native: least squares, and orthogonal / Deming) on our pairs, against our
inverse fits and the published forward relations, all checked against the regional Mw on the same events."""
import json

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from psha9.catalog import figs, magnitude as G
from psha9.catalog.match import ROOT, tsec, year

r = ROOT / "runs/catalog/cat-02"
F = json.load(open(r / "relations.json"))
M = pd.read_csv(r / "magnitudes.csv", dtype=str).assign(mag=lambda d: d.mag.astype(float))
c = pd.read_csv(r / "catalog.csv", low_memory=False)
e = pd.DataFrame({"event_id": c.event_id, "z": c.depth, "yr": year(tsec(c.time))}).set_index("event_id")
R, _, _ = G.reference(M)
R = R[R.fit & (R.y >= G.C["fit_min"])]
W = M[M.scale.isin(["GUC Mwr", "CSN web Mw", "NEIC Mwr"])].pivot(index="event_id", columns="scale", values="mag")
reg = pd.Series(G.first([(k, W[k].to_numpy()) for k in W])[0], index=W.index)
PUB = {"ISC mb": {"Cabello et al. (2025)": lambda x, z: 0.87 * x + 0.75},
       "NEIC mb": {"Cabello et al. (2025)": lambda x, z: 1.04 * x - 0.02, "Candia and Macedo (2026)": lambda x, z: 0.994 * x + 0.179},
       "GUC ML": {"Cabello et al. (2025)": lambda x, z: np.where(z > 50, 0.94 * x + 0.30, 0.80 * x + 1.15)}}


def forward(sc):
    """Per depth group of our chosen split: least squares Mw = a + b x, and the orthogonal (Deming) line with the
    error ratio of the two magnitudes (native error from the inverse fit, reference error 0.1)."""
    p = M[M.scale == sc].join(R[["y", "sig"]], on="event_id", how="inner").join(e, on="event_id")
    g = G.groups(F[sc]["split"], p.z.to_numpy(float), p.yr.to_numpy(float))
    out = {}
    for q in np.unique(g):
        k = g == q
        x, y = p.mag.to_numpy(float)[k], p.y.to_numpy(float)[k]
        b, a = np.polyfit(x, y, 1)
        f = F[sc]["parts"][q]
        sy = float(np.sqrt(np.mean(p.sig.to_numpy(float)[k] ** 2)))
        sx = np.sqrt(max(f["s"] ** 2 - (f["p"][1] * sy) ** 2, 0.05 ** 2))
        eta = sy ** 2 / sx ** 2
        sxx, syy, sxy = np.var(x), np.var(y), np.cov(x, y, bias=True)[0, 1]
        bd = (syy - eta * sxx + np.sqrt((syy - eta * sxx) ** 2 + 4 * eta * sxy ** 2)) / (2 * sxy)
        out[q] = {"ls": (a, b), "dem": (y.mean() - bd * x.mean(), bd), "n": int(k.sum())}
    return out


rows, fits = [], {}
for sc, pub in PUB.items():
    fw = fits[sc] = forward(sc)
    p = M[(M.scale == sc) & M.event_id.isin(reg.index)].join(e, on="event_id")
    x, z, yr = p.mag.to_numpy(float), p.z.to_numpy(float), p.yr.to_numpy(float)
    y = p.event_id.map(reg).to_numpy(float)
    g = G.groups(F[sc]["split"], z, yr)
    ls, dm = np.full(len(x), np.nan), np.full(len(x), np.nan)
    for q, f in fw.items():
        k = g == q
        ls[k] = f["ls"][0] + f["ls"][1] * x[k]
        dm[k] = f["dem"][0] + f["dem"][1] * x[k]
    v = {"inverse (ours)": G.convert(F[sc], x, z, yr)[0], "least squares (ours)": ls, "orthogonal (ours)": dm,
         **{k: f(x, z) for k, f in pub.items()}}
    for lo in (4.5, 4.75, 5.0, 5.25):
        k = (y >= lo) & (y < lo + 0.25)
        rows.append({"scale": sc, "lo": lo, "n": int(k.sum()), **{n: round(float(np.median((u - y)[k])), 2) for n, u in v.items()}})
t = pd.DataFrame(rows)
t.to_csv(ROOT / "trials/reference/forward.csv", index=False)
print(t.to_string(index=False))
print({sc: {q: (round(f["ls"][1], 2), round(f["dem"][1], 2), f["n"]) for q, f in fw.items()} for sc, fw in fits.items()})

COL = {"inverse (ours)": "#4a4a4a", "least squares (ours)": "#2a78b5", "orthogonal (ours)": "#7fb3d5",
       "Cabello et al. (2025)": "#d95f02", "Candia and Macedo (2026)": "#1b9e77"}
fig, ax = plt.subplots(1, 3, figsize=(6.9, 2.4), sharey=True)
for i, sc in enumerate(PUB):
    g = t[t.scale == sc]
    for k, col in COL.items():
        if k in g and g[k].notna().any():
            ax[i].plot(g.lo + 0.125, g[k], marker="o", ms=3, lw=1.2, color=col, label=k)
    ax[i].axhspan(-0.1, 0.1, color="w", alpha=0.8, zorder=0)
    ax[i].axhline(0, color="k", lw=0.6)
    ax[i].text(0.04, 0.94, figs.NAME.get(sc, sc), transform=ax[i].transAxes, va="top")
    ax[i].set(xlabel="regional Mw", ylim=(-0.15, 0.35))
ax[0].set_ylabel("converted − regional Mw")
h, l = ax[1].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=5, frameon=False, fontsize=5.5, bbox_to_anchor=(0.5, -0.06))
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(ROOT / "trials/reference/forward.png", dpi=200, bbox_inches="tight")
