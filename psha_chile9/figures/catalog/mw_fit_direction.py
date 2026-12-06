"""Which way the conversions are fitted (topic 8 M: trials/reference/forward.py on cat-02, redrawn on the catalogue
build of config/fig.yaml; Pablo, 2 Dec: kept so the inverse fit can be rolled back if a reader prefers another,
better shading, the inverse line visible). Per scale, on the events with a regional Mw (GUC Mwr, CSN web Mw, NEIC Mwr,
in that order), the median of converted minus regional Mw per 0.25 bin of the regional Mw (4.5 to 5.5): our inverse
fit (the one in use, psha9.catalog.magnitude.convert), the forward fits on the same pairs and depth groups (least
squares of Mw on the native value, and the orthogonal / Deming line with the error ratio of the two magnitudes, as the
trial), and the published relations of Cabello et al. (2025) and Candia and Macedo (2026) (mw_common.published). The
band of ± 0.10 is the error of the reference Mw (magnitude.sigma_ref)."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from mw_common import CAB, CAN, COLOR, NAME, build, published  # noqa: E402

from psha9.catalog import magnitude as G  # noqa: E402
from psha9.common import plots as P  # noqa: E402

SCALES = ["ISC mb", "NEIC mb", "GUC ML"]
SIG = G.C["sigma_ref"]["w"]
LO = [4.5, 4.75, 5.0, 5.25]
OURS = {"Inverse, in use": ("k", "o", 1.6, 6), "Least squares": (P.SERIES[0], "s", 1.0, 5), "Orthogonal": (P.SERIES[6], "^", 1.0, 5)}

c, M, F, R, e = build()
R = R[R.fit & (R.y >= G.C["fit_min"])]
e = e.set_index("event_id")
W = M[M.scale.isin(["GUC Mwr", "CSN web Mw", "NEIC Mwr"])].drop_duplicates(["event_id", "scale"]).pivot(index="event_id", columns="scale", values="mag")
reg = pd.Series(G.first([(k, W[k].to_numpy()) for k in ["GUC Mwr", "CSN web Mw", "NEIC Mwr"] if k in W])[0], index=W.index)


def forward(sc):
    p = M[M.scale == sc].drop_duplicates("event_id").join(R[["y", "sig"]], on="event_id", how="inner").join(e, on="event_id")
    g = G.groups(F[sc]["split"], p.z.to_numpy(float), p.yr.to_numpy(float))
    out = {}
    for q in np.unique(g):
        k = g == q
        if q not in F[sc]["parts"] or k.sum() < 20:
            continue
        x, y = p.mag.to_numpy(float)[k], p.y.to_numpy(float)[k]
        b, a = np.polyfit(x, y, 1)
        f = F[sc]["parts"][q]
        sy = float(np.sqrt(np.mean(p.sig.to_numpy(float)[k] ** 2)))
        sx = np.sqrt(max(f["s"] ** 2 - (f["p"][1] * sy) ** 2, 0.05 ** 2))
        eta = sy ** 2 / sx ** 2
        sxx, syy, sxy = np.var(x), np.var(y), np.cov(x, y, bias=True)[0, 1]
        bd = (syy - eta * sxx + np.sqrt((syy - eta * sxx) ** 2 + 4 * eta * sxy ** 2)) / (2 * sxy)
        out[q] = {"ls": (a, b), "dem": (y.mean() - bd * x.mean(), bd)}
    return out


rows = []
for sc in SCALES:
    fw = forward(sc)
    p = M[(M.scale == sc) & M.event_id.isin(reg.index)].drop_duplicates("event_id").join(e, on="event_id")
    x, z, yr = p.mag.to_numpy(float), p.z.to_numpy(float), p.yr.to_numpy(float)
    y = p.event_id.map(reg).to_numpy(float)
    g = G.groups(F[sc]["split"], z, yr)
    ls, dm = np.full(len(x), np.nan), np.full(len(x), np.nan)
    for q, f in fw.items():
        k = g == q
        ls[k], dm[k] = f["ls"][0] + f["ls"][1] * x[k], f["dem"][0] + f["dem"][1] * x[k]
    v = {"Inverse, in use": G.convert(F[sc], x, z, yr)[0], "Least squares": ls, "Orthogonal": dm} | published(sc, x, z)
    for lo in LO:
        k = (y >= lo) & (y < lo + 0.25)
        rows.append({"scale": sc, "x": lo + 0.125, "n": int(k.sum()), **{n: float(np.nanmedian((u - y)[k])) for n, u in v.items()}})
t = pd.DataFrame(rows)
pd.set_option("display.width", 200)
print(t.round(2).to_string(index=False))
P.apply()
fig, ax = plt.subplots(1, 3, figsize=(6.9, 2.5), sharey=True, layout="constrained")
for a, sc in zip(ax, SCALES):
    P.darkgrid(a)
    a.axhspan(-SIG, SIG, color="0.45", alpha=0.2, lw=0, zorder=1)
    a.axhline(0, color="0.2", lw=0.6, zorder=2)
    q = t[t.scale == sc]
    for k, col in ((CAB, COLOR[CAB]), (CAN, COLOR[CAN])):
        if k in q and q[k].notna().any():
            a.plot(q.x, q[k], color=col, lw=1.1, ls=(0, (4, 2)), marker="o", ms=3, mfc="white", zorder=3)
    for k, (col, mk, lw, zo) in list(OURS.items())[::-1]:
        a.plot(q.x, q[k], color=col, lw=lw, marker=mk, ms=3.5 if k.startswith("Inverse") else 3, zorder=zo)
    a.text(0.04, 0.96, NAME.get(sc, sc), transform=a.transAxes, va="top", fontsize=6.5, zorder=7)
    a.set(xlabel="Regional $M_\\mathrm{w}$", xlim=(4.5, 5.5), ylim=(-0.2, 0.4))
ax[0].set_ylabel("Converted − regional $M_\\mathrm{w}$")
h = [plt.Line2D([], [], color=col, lw=lw, marker=mk, ms=3.5, label=k) for k, (col, mk, lw, _) in OURS.items()]
h += [plt.Line2D([], [], color=COLOR[k], lw=1.1, ls=(0, (4, 2)), marker="o", ms=3, mfc="white", label=k) for k in (CAB, CAN)]
h += [plt.Rectangle((0, 0), 1, 1, color="0.45", alpha=0.3, label=f"± {SIG:.2f}, error of the reference $M_\\mathrm{{w}}$")]
fig.legend(handles=h, loc="outside lower center", ncol=3, fontsize=6, frameon=False, handlelength=2.0)
P.save(fig, "catalog", "mw_fit_direction")
