"""Trial, not used (brief IS_05): the in-slab pattern learnt from the small events and judged on the large ones.

Learning events: the nearest-neighbour declustered complete events as rates (D-IS-03), Mw >= 5.0 (`mlow`), or
Mw >= 4.5 (completeness from the margin steps without the fit floor). Targets: the full catalogue, in-slab weight,
instrumental locations only (from 1904, not Cabello or the overrides), complete in the margin table (Mw >= 7 from
1905, smaller from 1964); Mw >= 6.0, 6.5, 7.0.

Candidates: the Helmstetter kernel (power 1.5) with bandwidth max(distance to the n-th neighbour, floor), and the
mixture (1 - eps) smoothed + eps uniform over the in-slab area. Designs:
- prospective: learn before T, score the complete targets from T, T in 1964, 1980, 1990, 2000, 2010;
- leave one out: learn from every event except the target's own nearest-neighbour cluster, score at the target.

Writes scores_<design>_<mlow>.csv.gz: per target (and T), the smoothed probability of its cell for every (class,
n, floor), the uniform probability, the weights. Analysis in analyse.py.

Part C (addendum, 5 Dec): with "pooled", one pattern from the shallow and intermediate events together (weight the sum
of the two), nearest neighbour only, written to scores_<design>_<mlow>_pooled.csv.gz.

Usage: python trials/pattern_large/inslab.py [4.5] [pooled]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C, smooth as S  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

NS = [1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 200]
FS = [5.0, 10.0, 20.0, 30.0, 50.0]
TS = [1964.0, 1980.0, 1990.0, 2000.0, 2010.0]
CL = list(C.CLASSES)
PAT = ["nn", "gk", "gk_gruenthal", "gk_uhrhammer"]
MLOW = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0
POOL = len(sys.argv) > 2 and sys.argv[2] == "pooled"
SUF = "_pooled" if POOL else ""
R = C.runs()

# events
d = C.catalogue(R, 4.45)
te = d.attrs["te"]
d = d[d[[f"W_{c}" for c in CL]].sum(axis=1) > 0].reset_index(drop=True)
if POOL:
    d["W_slab"] = d.W_intraslab_shallow + d.W_intraslab_intermediate
    CL, PAT = ["slab"], ["nn"]
k = G.kbin(d.mw)
for tag, tab in (("f", C.full_table(R)), ("s", None)):
    if tab is None:
        st = pd.read_csv(R["stats"] / "completeness_steps.csv").query("series == 'margin'")
        tab = list(zip(st.mw_from.astype(float), st.complete_since.astype(float)))
    yr, _ = G.table_years(tab, te)
    kk = np.clip(k, 0, yr.size - 1)
    d[f"yc_{tag}"] = yr[kk]
    d[f"ok_{tag}"] = (k >= 0) & (k < yr.size) & (d.t.to_numpy() >= yr[kk])
for m in PAT:
    d[f"keep_{m}"] = d.event_id.isin(C.mainshocks(R, m))
cl = pd.read_csv(R["stats"] / "declustered_nn.csv", usecols=["event_id", "cluster"]).set_index("event_id").cluster
d["cluster"] = d.event_id.map(cl).fillna(d.event_id)
yc, ok = ("yc_f", "ok_f") if MLOW >= 4.95 else ("yc_s", "ok_s")

# cells
g = pd.read_csv(R["stats"] / "depth_cells.csv")
DOM = {c: C.domain(g, c) for c in CL}
GL = {c: (g.lon[DOM[c]].to_numpy(), g.lat[DOM[c]].to_numpy()) for c in CL}
U = {}
for c in CL:
    u = np.cos(np.radians(GL[c][1]))
    U[c] = u / u.sum()

# targets: instrumental, complete in the margin table, Mw >= 6.0
tg = d[(d.mw >= 5.95) & (d.t >= 1904) & ~d.loc_src.isin(["cabello", "a6"]) & d.ok_f].reset_index(drop=True)
CELL = {c: S.cell_of(tg.lon, tg.lat, *GL[c]) for c in CL}
print(f"targets Mw >= 6.0: {len(tg)}; weights", {c: round(tg[f'W_{c}'].sum(), 1) for c in CL}, flush=True)
print("learning events", {c: int((d[ok] & d.keep_nn & (d[f"W_{c}"] > 0) & (d.mw >= MLOW - 0.05)).sum()) for c in CL}, flush=True)


def wt(c):
    """Targets scored for a class: the slab classes on every slab target (for the two together), the nest on its own."""
    if c == "jujuy_nest":
        return tg.W_jujuy_nest.to_numpy()
    return tg.W_intraslab_shallow.to_numpy() + tg.W_intraslab_intermediate.to_numpy()


def learn(c, pat, t1=np.inf, until=te, drop=None):
    w = d[f"W_{c}"].to_numpy()
    s = d[ok].to_numpy() & d[f"keep_{pat}"].to_numpy() & (w > 0) & (d.t.to_numpy() < t1) & (d.mw.to_numpy() >= MLOW - 0.05)
    if drop is not None:
        s &= d.cluster.to_numpy() != drop
    i = np.flatnonzero(s)
    return i, d.lon.to_numpy()[i], d.lat.to_numpy()[i], w[i] / (until - d[yc].to_numpy()[i])


def kernel(D, h):
    K = 1.0 / (D ** 2 + (h[:, None] ** 2).astype(np.float32)) ** 1.5
    K[D > S.D_MAX] = 0.0
    return K


def prob_at(c, lon, lat, w, cells, cands):
    """Smoothed probability at the given cells for every (n, floor), the pattern normalised over the class domain."""
    D = S.hav(lon[:, None], lat[:, None], GL[c][0][None, :], GL[c][1][None, :]).astype(np.float32)
    out = {}
    for n, f in cands:
        h = S.bandwidth(lon, lat, n, f)
        K = kernel(D, h)
        T = K.sum(1)
        a = np.divide(w, T, out=np.zeros_like(w), where=T > 0)
        out[n, f] = (a[:, None] * K[:, cells]).sum(0) / w[T > 0].sum()
    return out


CANDS = [(n, f) for n in NS for f in FS]


def rows_of(design, T, j, c, pat, P):
    r = tg.iloc[j]
    base = dict(design=design, T=T, event_id=r.event_id, time=r.time, lon=r.lon, lat=r.lat, mw=r.mw, cls=c, pattern=pat,
                w=r[f"W_{c}"], u=U[c][CELL[c][j]])
    return [dict(base, n=n, floor=f, p=float(v)) for (n, f), v in P.items()]


out = []
# prospective
for T in TS:
    for c in CL:
        jj = np.flatnonzero((tg.t.to_numpy() >= T) & (wt(c) > 0))
        if not len(jj):
            continue
        for pat in PAT:
            cands = CANDS if pat == "nn" else [(3, 5.0)]
            i, lo, la, w = learn(c, pat, t1=T, until=T)
            P = prob_at(c, lo, la, w, CELL[c][jj], cands)
            for q, j in enumerate(jj):
                out += rows_of("prospective", T, j, c, pat, {key: v[q] for key, v in P.items()})
        print("prospective", T, c, len(jj), flush=True)
pd.DataFrame(out).to_csv(H / f"scores_prospective_{MLOW:g}{SUF}.csv.gz", index=False, float_format="%.6g")

# leave one out: the target's own cluster out, bandwidths recomputed
out = []
for c in CL:
    jj = np.flatnonzero(wt(c) > 0)
    for pat in PAT:
        cands = CANDS if pat == "nn" else [(3, 5.0)]
        i, lo, la, w = learn(c, pat)
        D = S.hav(lo[:, None], la[:, None], GL[c][0][None, :], GL[c][1][None, :]).astype(np.float32)
        clu = d.cluster.to_numpy()[i]
        for n, f in cands:
            h0 = S.bandwidth(lo, la, n, f)
            K0 = kernel(D, h0)
            T0 = K0.sum(1)
            for j in jj:
                cell = CELL[c][j]
                ik = np.flatnonzero(clu != tg.cluster.iloc[j])
                h = S.bandwidth(lo[ik], la[ik], n, f)
                Tc, kc = T0[ik].copy(), K0[ik, cell].copy()
                ch = np.flatnonzero(np.abs(h - h0[ik]) > 1e-6)
                if len(ch):
                    Kr = kernel(D[ik[ch]], h[ch])
                    Tc[ch], kc[ch] = Kr.sum(1), Kr[:, cell]
                wk = w[ik]
                p = float((np.divide(wk, Tc, out=np.zeros_like(wk), where=Tc > 0) * kc).sum() / wk[Tc > 0].sum())
                out += rows_of("loo", np.nan, j, c, pat, {(n, f): p})
        print("loo", c, pat, len(jj), flush=True)
pd.DataFrame(out).to_csv(H / f"scores_loo_{MLOW:g}{SUF}.csv.gz", index=False, float_format="%.6g")
print("done")
