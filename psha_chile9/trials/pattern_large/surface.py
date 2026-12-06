"""Trial, not used (IS_05): the likelihood surface of the pooled in-slab pattern over n and the kernel power.

Learning 1964-2010 (declustered complete Mw >= 5.0 as rates, D-IS-03), targets from 2010, full catalogue, Mw >= 6.0,
instrumental, complete, at in-slab weight. Kernel 1 / (r^2 + h^2)^power, h = max(distance to the n-th neighbour,
2.5 km); and the Gaussian kernel exp(-r^2 / 2 h^2) (helmstetter_2007 eq. 2) as a limit. Score: information gain per
earthquake over a spatially uniform pattern (helmstetter_2007 eq. 9). Paired 95 % interval of each candidate minus
the best from resampling targets.

Writes surface.csv, surface.png (surface_fine.* with "fine": n 3-15, power 1.5-2.8 by 0.1).
Usage: python trials/pattern_large/surface.py [fine]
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

NS = [1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 200, 300]
PW = [1.05, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 20.0, 30.0]
FINE = sys.argv[1:] == ["fine"]
if FINE:
    NS, PW = list(range(3, 16)), [round(1.5 + 0.1 * i, 1) for i in range(14)]
SX = "_fine" if FINE else ""
FL, T0, T, MT = 2.5, 1964.0, 2010.0, 5.95
SH, IM = "intraslab_shallow", "intraslab_intermediate"
R = C.runs()
rng = np.random.default_rng(6)

d = C.catalogue(R, 4.45)
te = d.attrs["te"]
d["w"] = d[f"W_{SH}"] + d[f"W_{IM}"]
d = d[d.w > 0].reset_index(drop=True)
k = G.kbin(d.mw)
yr, _ = G.table_years(C.full_table(R), te)
kk = np.clip(k, 0, yr.size - 1)
d["yc"] = np.maximum(yr[kk], T0)
ok = (k >= 0) & (k < yr.size) & (d.t.to_numpy() >= yr[kk])

g = pd.read_csv(R["stats"] / "depth_cells.csv")
dom = C.domain(g, SH)
gl, ga = g.lon[dom].to_numpy(), g.lat[dom].to_numpy()
u = np.cos(np.radians(ga))
u /= u.sum()

L = d[ok & d.event_id.isin(C.mainshocks(R, "nn")) & (d.t >= T0) & (d.t < T) & (d.mw >= 4.95)]
lo, la, w = L.lon.to_numpy(), L.lat.to_numpy(), (L.w / (T - L.yc)).to_numpy()
tg = d[ok & (d.t >= T) & (d.mw >= MT) & ~d.loc_src.isin(["cabello", "a6"])]
cell = S.cell_of(tg.lon, tg.lat, gl, ga)
wt = tg.w.to_numpy()
print(f"learning {len(L)} events 1964-2010; targets Mw >= 6 from 2010: {len(tg)} (weight {wt.sum():.1f})", flush=True)

D = S.hav(lo[:, None], la[:, None], gl[None, :], ga[None, :])
D2 = D ** 2
far = D > S.D_MAX
lu = np.log(u[cell])
IG, keys = [], []
for n in NS:
    h = S.bandwidth(lo, la, n, FL)
    h2 = (h ** 2)[:, None]
    lg = np.log(D2 + h2)
    for p in PW + ([] if FINE else ["gauss"]):
        a = -D2 / (2 * h2) if p == "gauss" else -p * lg
        a[far] = -np.inf
        K = np.exp(a - a.max(1, keepdims=True))
        K = K / K.sum(1, keepdims=True)
        m = (w[:, None] * K).sum(0)
        m /= m.sum()
        IG.append(np.log(m[cell]) - lu)
        keys.append((n, p))
    print("n", n, flush=True)
IG = np.array(IG)
mean = IG @ wt / wt.sum()
b = int(np.argmax(mean))
c = rng.multinomial(len(wt), np.full(len(wt), 1 / len(wt)), 2000) * wt
dif = (IG - IG[b]) @ c.T / c.sum(1)
hi = np.percentile(dif, 97.5, axis=1)
out = pd.DataFrame(dict(n=[x[0] for x in keys], power=[str(x[1]) for x in keys], ig=mean, d_best=mean - mean[b], hi=hi))
out.to_csv(H / f"surface{SX}.csv", index=False, float_format="%.4g")
print("best", keys[b], f"IG {mean[b]:.3f}")
print("best n per power:")
for p, q in out.groupby("power", sort=False):
    r = q.loc[q.ig.idxmax()]
    print(f"  power {p:>6}: n {r.n:>3g}  IG {r.ig:.3f}  minus best {r.d_best:+.3f}  inside {r.hi >= 0}")

pl = out[out.power != "gauss"].assign(power=lambda q: q.power.astype(float))
Z = pl.pivot(index="power", columns="n", values="ig")
Hh = pl.pivot(index="power", columns="n", values="hi")
gs = out[out.power == "gauss"].set_index("n")
fig, axs = plt.subplots(1, 2, figsize=(14, 5.5), gridspec_kw=dict(width_ratios=[1.3, 1]))
ax = axs[0]
X, Y = np.meshgrid(np.log10(Z.columns.to_numpy(float)), np.log10(Z.index.to_numpy(float)))
cf = ax.contourf(X, Y, Z.to_numpy(), levels=np.linspace(max(Z.min().min(), mean[b] - 0.6), mean[b], 25), cmap="viridis", extend="min")
ax.contour(X, Y, Hh.to_numpy(), levels=[0], colors="w", linewidths=1.2)
ax.plot(X, Y, "k.", ms=1.5)
bb = pl.loc[pl.ig.idxmax()]
ax.plot(np.log10(bb.n), np.log10(bb.power), "r*", ms=14)
rid = pl.loc[pl.groupby("power").ig.idxmax()]
ax.plot(np.log10(rid.n), np.log10(rid.power), "r-", lw=1)
ax.set_xticks(np.log10(NS), [str(x) for x in NS], fontsize=7)
ax.set_yticks(np.log10(PW), [f"{x:g}" for x in PW], fontsize=7)
ax.set_xlabel("n (neighbour)")
ax.set_ylabel("kernel power")
fig.colorbar(cf, ax=ax, label="information gain per earthquake (nats)")
ax.set_title("pooled in-slab pattern, learn 1964-2010, targets 2010-2026 Mw ≥ 6\n"
             "white: edge of the 95 % interval of the best (star); red line: best n per power", fontsize=9)
ax = axs[1]
ax.plot(rid.power, rid.ig, "o-", label="best n at each power")
for x, y, n in zip(rid.power, rid.ig, rid.n):
    ax.annotate(f"n {n:g}", (x, y), fontsize=6, xytext=(2, -8), textcoords="offset points")
if len(gs):
    ax.axhline(gs.ig.max(), color="C3", ls="--", label=f"Gaussian kernel, best n {gs.ig.idxmax():g}")
ax.set_xscale("log")
ax.set_xlabel("kernel power")
ax.set_ylabel("information gain per earthquake (nats)")
ax.legend(fontsize=8)
ax.set_title(f"maximum over n at each power ({len(tg)} targets)", fontsize=9)
fig.tight_layout()
fig.savefig(H / f"surface{SX}.png", dpi=140)
print("written")
