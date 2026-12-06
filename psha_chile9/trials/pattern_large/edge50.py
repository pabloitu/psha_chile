"""Trial, not used (IS_05): does adding the shallow and intermediate patterns ("together") raise the rate near the
50 km class boundary against one pooled pattern? Full learning set (declustered, complete, Mw >= 5.0, from 1964, to
the end), both kernel rules (present n 3, power 1.5, floor 5 km; candidate n 10, power 2.5, floor 2.5 km). Rate maps:
together N_sh p_sh + N_im p_im, pooled (N_sh + N_im) p_slab. Ratio together / pooled per cell, against the Slab2 depth
of the cell.

Writes edge50.png, edge50.csv. Usage: python trials/pattern_large/edge50.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C, smooth as S  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

SH, IM = "intraslab_shallow", "intraslab_intermediate"
RULES = {"present: n 3, power 1.5, floor 5": (3, 1.5, 5.0), "candidate: n 10, power 2.5, floor 2.5": (10, 2.5, 2.5)}
R = C.runs()
N = {c: C.fit(R, c)["rate"] for c in (SH, IM)}

d = C.catalogue(R, 4.45)
te = d.attrs["te"]
d["W_slab"] = d[f"W_{SH}"] + d[f"W_{IM}"]
k = G.kbin(d.mw)
yr, _ = G.table_years(C.full_table(R), te)
kk = np.clip(k, 0, yr.size - 1)
d["yc"] = np.maximum(yr[kk], 1964.0)
ok = (k >= 0) & (k < yr.size) & (d.t.to_numpy() >= yr[kk]) & d.event_id.isin(C.mainshocks(R, "nn")).to_numpy()
ok &= (d.t.to_numpy() >= 1964) & (d.mw.to_numpy() >= 4.95)

g = pd.read_csv(R["stats"] / "depth_cells.csv")
dom = C.domain(g, SH)
gl, ga, top = g.lon[dom].to_numpy(), g.lat[dom].to_numpy(), g.top[dom].to_numpy()


def pattern(c, n, p, fl):
    w = d[f"W_{c}"].to_numpy()
    i = np.flatnonzero(ok & (w > 0))
    lo, la, r = d.lon.to_numpy()[i], d.lat.to_numpy()[i], w[i] / (te - d.yc.to_numpy()[i])
    h = S.bandwidth(lo, la, n, fl)
    D = S.hav(lo[:, None], la[:, None], gl[None, :], ga[None, :])
    K = 1.0 / (D ** 2 + h[:, None] ** 2) ** p
    K[D > S.D_MAX] = 0.0
    K /= K.sum(1, keepdims=True)
    m = (r[:, None] * K).sum(0)
    return m / m.sum()


rows, maps = [], {}
for lab, (n, p, fl) in RULES.items():
    tog = N[SH] * pattern(SH, n, p, fl) + N[IM] * pattern(IM, n, p, fl)
    poo = (N[SH] + N[IM]) * pattern("slab", n, p, fl)
    maps[lab] = tog / poo
    rows.append(pd.DataFrame(dict(rule=lab, lon=gl, lat=ga, top=top, together=tog, pooled=poo, ratio=tog / poo)))
T = pd.concat(rows)
T.to_csv(H / "edge50.csv", index=False, float_format="%.5g")

bins = np.arange(0, 301, 10)
print(f"N_sh {N[SH]:.3f}  N_im {N[IM]:.3f}  learning shares: sh {d[f'W_{SH}'][ok].sum():.0f}  im {d[f'W_{IM}'][ok].sum():.0f}")
for lab, q in T.groupby("rule", sort=False):
    b = pd.cut(q.top, bins)
    s = q.groupby(b, observed=True).agg(together=("together", "sum"), pooled=("pooled", "sum"), cells=("ratio", "size"))
    s["ratio"] = s.together / s.pooled
    print(lab)
    print(s[s.index.map(lambda x: x.left < 120)].round(4).to_string())

fig, axs = plt.subplots(1, 3, figsize=(13, 5), gridspec_kw=dict(width_ratios=[1, 1, 1.4]))
for ax, (lab, r) in zip(axs[:2], maps.items()):
    sc = ax.scatter(gl, ga, c=r, s=3, cmap="RdBu_r", vmin=0.5, vmax=1.5, marker="s", lw=0)
    ax.tricontour(gl, ga, top, levels=[50], colors="k", linewidths=0.8)
    ax.set_title(f"together / pooled\n{lab}\n(black: Slab2 at 50 km)", fontsize=8)
    ax.set_aspect(1 / np.cos(np.radians(-30)))
    ax.tick_params(labelsize=6)
fig.colorbar(sc, ax=axs[:2], shrink=0.6, label="ratio")
ax = axs[2]
for lab, q in T.groupby("rule", sort=False):
    b = pd.cut(q.top, bins)
    s = q.groupby(b, observed=True)[["together", "pooled"]].sum()
    ax.plot([x.mid for x in s.index], s.together / s.pooled, "o-", ms=3, label=lab)
ax.axhline(1, color="0.5", lw=0.6)
ax.axvline(50, color="k", lw=0.6, ls="--")
ax.set_xlabel("Slab2 depth of the cell (km)", fontsize=8)
ax.set_ylabel("rate together / rate pooled, summed over 10 km bands", fontsize=8)
ax.legend(fontsize=7)
ax.tick_params(labelsize=7)
fig.savefig(H / "edge50.png", dpi=150, bbox_inches="tight")
print("written")
