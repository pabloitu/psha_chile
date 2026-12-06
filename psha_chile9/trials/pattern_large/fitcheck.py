"""Trial, not used (IS_05): why the fitted in-slab class rates (stats-11) are below the plain observed sum, and the
observed against the model at Mw >= 6.5.

1. Per class: the plain observed rate (complete events from 1964, class weight, w / (t_end - T_c)), the same with
   the magnitude-error count of the fit (exp(-beta^2 sigma^2 / 2), gr.magw, CEUS-SSC 2012 eq. 3.3.1-1), and the
   fitted N(>= m); the fit refitted here with and without that count.
2. Mw >= 6.5 by area (Slab2 top < 50 km north and south of 30 S, >= 50 km): observed (plain and with the count) and
   the model (each class pattern x its fitted N(>= 6.5)), both kernel rules; the events listed.

Writes fitcheck_classes.csv, fitcheck_areas.csv, fitcheck_events.csv. Usage: python trials/pattern_large/fitcheck.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C, smooth as S  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

SH, IM = "intraslab_shallow", "intraslab_intermediate"
MS = [5.0, 5.5, 6.0, 6.5, 7.0, 7.5]
RULES = {"n3 p1.5": (3, 1.5, 5.0), "n10 p2.5": (10, 2.5, 2.5)}
R = C.runs()
F = {c: C.fit(R, c) for c in (SH, IM)}
rng = np.random.default_rng(3)

d = C.catalogue(R, 4.45)
te = d.attrs["te"]
tab = C.full_table(R)
k = G.kbin(d.mw)
yr, _ = G.table_years(tab, te)
kk = np.clip(k, 0, yr.size - 1)
d["yc"] = np.maximum(yr[kk], 1964.0)
ok = (k >= 0) & (k < yr.size) & (d.t.to_numpy() >= d.yc.to_numpy()) & (d.mw.to_numpy() >= 4.95)
d["sig"] = d.mw_sigma.fillna(0)
cl = pd.read_csv(R["stats"] / "declustered_nn.csv", usecols=["event_id", "cluster"]).set_index("event_id").cluster
d["cluster"] = d.event_id.map(cl).fillna(d.event_id)

# 1 classes
rows = []
for c in (SH, IM):
    f = F[c]
    w = d[f"W_{c}"].to_numpy() * ok
    mw = w * G.magw(d.sig.to_numpy(), f["b"])
    y = te - d.yc.to_numpy()
    tb = [(m, max(t, 1964.0)) for m, t in tab]
    top = f["mmax_bin"] + G.DM
    a = (d.mw.to_numpy(), d.t.to_numpy(), d[f"W_{c}"].to_numpy(), tb, te)
    f0 = G.fit(*a, shape="trunc", top=top, floor=5.0)
    f1 = G.fit(*a, sig=d.sig.to_numpy(), shape="trunc", top=top, floor=5.0)
    for m in MS:
        s = d.mw.to_numpy() >= m - 0.05
        rows.append(dict(cls=c, m=m, events=int((w[s] > 0).sum()), weight=w[s].sum(), obs=(w[s] / y[s]).sum(),
                         obs_magw=(mw[s] / y[s]).sum(), fit_stats11=float(G.n_ge(f, m)),
                         refit_trunc_no_sig=float(G.n_ge(f0, m)), refit_trunc_sig=float(G.n_ge(f1, m))))
    print(f"{c}: refit b without the count {f0['b']:.3f}, with {f1['b']:.3f}; stats-11 taper b {f['b']:.3f}")
K = pd.DataFrame(rows)
K.to_csv(H / "fitcheck_classes.csv", index=False, float_format="%.4g")
pd.set_option("display.width", 250)
print(K.round(3).to_string(index=False))

# 2 areas at Mw >= 6.5
g = pd.read_csv(R["stats"] / "depth_cells.csv")
dom = C.domain(g, SH)
gl, ga, top_ = g.lon[dom].to_numpy(), g.lat[dom].to_numpy(), g.top[dom].to_numpy()
okl = ok & d.event_id.isin(C.mainshocks(R, "nn")).to_numpy() & (d.mw.to_numpy() >= 4.95)


def pattern(c, n, p, fl):
    w = d[f"W_{c}"].to_numpy()
    i = np.flatnonzero(okl & (w > 0))
    lo, la, r = d.lon.to_numpy()[i], d.lat.to_numpy()[i], w[i] / (te - d.yc.to_numpy()[i])
    h = S.bandwidth(lo, la, n, fl)
    D = S.hav(lo[:, None], la[:, None], gl[None, :], ga[None, :])
    Kr = 1.0 / (D ** 2 + h[:, None] ** 2) ** p
    Kr[D > S.D_MAX] = 0.0
    Kr /= Kr.sum(1, keepdims=True)
    m = (r[:, None] * Kr).sum(0)
    return m / m.sum()


AR = {"slab < 50 km, north of 30 S": (top_ < 50) & (ga > -30), "slab < 50 km, south of 30 S": (top_ < 50) & (ga <= -30),
      "slab >= 50 km": top_ >= 50, "whole slab": np.ones(gl.size, bool)}
P = {(r, c): pattern(c, *v) for r, v in RULES.items() for c in (SH, IM)}
for mm in (5.0, 6.5):
    q = d[ok & (d.mw >= mm - 0.05) & ((d[f"W_{SH}"] + d[f"W_{IM}"]) > 0)]
    cq = S.cell_of(q.lon, q.lat, gl, ga)
    wq = (q[f"W_{SH}"] * G.magw(q.sig, F[SH]["b"]) + q[f"W_{IM}"] * G.magw(q.sig, F[IM]["b"])) / (te - q.yc)
    print(mm, {a: round(float(wq[m[cq]].sum()), 3) for a, m in AR.items()}, "observed with the count")
e = d[ok & (d.mw >= 6.45) & ((d[f"W_{SH}"] + d[f"W_{IM}"]) > 0)].copy()
e["cell"] = S.cell_of(e.lon, e.lat, gl, ga)
e["w"] = e[f"W_{SH}"] + e[f"W_{IM}"]
e["w_magw"] = e[f"W_{SH}"] * G.magw(e.sig, F[SH]["b"]) + e[f"W_{IM}"] * G.magw(e.sig, F[IM]["b"])
e["years"] = te - e.yc
uc, inv = np.unique(e.cluster, return_inverse=True)
B = rng.multinomial(len(uc), np.full(len(uc), 1 / len(uc)), 2000)[:, inv]
rows = []
for a, m in AR.items():
    s = m[e.cell.to_numpy()]
    o = (e.w / e.years).to_numpy() * s
    row = dict(area=a, events=int(s.sum()), weight=e.w[s].sum(), obs=o.sum(), obs_lo=np.percentile(B @ o, 5),
               obs_hi=np.percentile(B @ o, 95), obs_magw=(e.w_magw / e.years)[s].sum())
    for r in RULES:
        row[f"model {r}"] = sum(float(G.n_ge(F[c], 6.5)) * P[r, c][m].sum() for c in (SH, IM))
        row[f"model {r} shallow class"] = float(G.n_ge(F[SH], 6.5)) * P[r, SH][m].sum()
    rows.append(row)
A = pd.DataFrame(rows)
A.to_csv(H / "fitcheck_areas.csv", index=False, float_format="%.4g")
print("\nMw >= 6.5 per year")
print(A.round(4).to_string(index=False))
e["area"] = np.where(top_[e.cell] < 50, "<50", ">=50")
e["north"] = e.lat > -30
cols = ["time", "lon", "lat", "depth", "mw", "sig", f"W_{SH}", f"W_{IM}", "area", "north", "loc_src"]
e[cols].round(3).to_csv(H / "fitcheck_events.csv", index=False)
print(e[cols].round(2).to_string(index=False))
