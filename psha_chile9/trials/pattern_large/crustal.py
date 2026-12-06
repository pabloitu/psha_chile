"""Trial, not used (brief IS_05, part B): the crustal patterns (crustal/background.py: complete nearest-neighbour
declustered events of Mw >= 5.0 as rates, each class over the whole crustal grid) judged on the large crustal events,
as inslab.py: targets of Mw >= 6.0 at crustal weight, instrumental (from 1904, not Cabello or the overrides) and
complete in the margin table; the same candidates (n, floor, eps) and designs (prospective, leave one out).

Writes scores_crustal_<design>.csv.gz. Usage: python trials/pattern_large/crustal.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.crustal import common as C  # noqa: E402
from psha9.inslab import smooth as S  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

NS = [1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 75, 100, 150, 200]
FS = [5.0, 10.0, 20.0, 30.0, 50.0]
TS = [1964.0, 1980.0, 1990.0, 2000.0, 2010.0]
CL = list(C.CLASSES)
DMAX = C.CFG["background"]["kernel"]["dmax_km"]

d = C.crustal(C.catalogue(4.45))
te = d.attrs["te"]
yr, _ = G.table_years(C.tables()["full"], te)
k = G.kbin(d.mw)
kk = np.clip(k, 0, yr.size - 1)
d["yc"] = yr[kk]
d["ok"] = (k >= 0) & (k < yr.size) & (d.t.to_numpy() >= yr[kk])
d["keep"] = d.event_id.isin(C.mainshocks("nn"))
cl = pd.read_csv(C.RUNS["stats"] / "declustered_nn.csv", usecols=["event_id", "cluster"]).set_index("event_id").cluster
d["cluster"] = d.event_id.map(cl).fillna(d.event_id)
g = C.grid()
GL = (g.lon.to_numpy(), g.lat.to_numpy())
u = np.cos(np.radians(GL[1]))
U = u / u.sum()
tg = d[(d.mw >= 5.95) & (d.t >= 1904) & ~d.loc_src.isin(["cabello", "a6"]) & d.ok].reset_index(drop=True)
CELL = S.cell_of(tg.lon, tg.lat, *GL)
WT = tg[C.WCOLS].sum(axis=1).to_numpy()
print(f"targets Mw >= 6.0: {len(tg)}; weights", {c: round(tg[f'W_{c}'].sum(), 1) for c in CL}, flush=True)
CANDS = [(n, f) for n in NS for f in FS]


def learn(c, t1=np.inf, until=te, drop=None):
    w = d[f"W_{c}"].to_numpy()
    s = d.ok.to_numpy() & d.keep.to_numpy() & (w > 0) & (d.t.to_numpy() < t1) & (d.mw.to_numpy() >= 4.95)
    if drop is not None:
        s &= d.cluster.to_numpy() != drop
    i = np.flatnonzero(s)
    return d.lon.to_numpy()[i], d.lat.to_numpy()[i], w[i] / (until - d.yc.to_numpy()[i]), d.cluster.to_numpy()[i]


def kernel(D, h):
    K = 1.0 / (D ** 2 + (h[:, None] ** 2).astype(np.float32)) ** 1.5
    K[D > DMAX] = 0.0
    return K


def rows_of(design, T, j, c, P):
    r = tg.iloc[j]
    base = dict(design=design, T=T, event_id=r.event_id, time=r.time, lon=r.lon, lat=r.lat, mw=r.mw, cls=c, w=r[f"W_{c}"],
                u=U[CELL[j]])
    return [dict(base, n=n, floor=f, p=float(v)) for (n, f), v in P.items()]


out = []
for T in TS:
    jj = np.flatnonzero((tg.t.to_numpy() >= T) & (WT > 0))
    for c in CL:
        lo, la, w, _ = learn(c, t1=T, until=T)
        if len(lo) < 2:
            continue
        D = S.hav(lo[:, None], la[:, None], GL[0][None, :], GL[1][None, :]).astype(np.float32)
        P = {}
        for n, f in CANDS:
            K = kernel(D, S.bandwidth(lo, la, n, f))
            Tn = K.sum(1)
            a = np.divide(w, Tn, out=np.zeros_like(w), where=Tn > 0)
            P[n, f] = (a[:, None] * K[:, CELL[jj]]).sum(0) / w[Tn > 0].sum()
        for q, j in enumerate(jj):
            out += rows_of("prospective", T, j, c, {key: v[q] for key, v in P.items()})
    print("prospective", T, len(jj), flush=True)
pd.DataFrame(out).to_csv(H / "scores_crustal_prospective.csv.gz", index=False, float_format="%.6g")

out = []
jj = np.flatnonzero(WT > 0)
for c in CL:
    lo, la, w, clu = learn(c)
    D = S.hav(lo[:, None], la[:, None], GL[0][None, :], GL[1][None, :]).astype(np.float32)
    for n, f in CANDS:
        h0 = S.bandwidth(lo, la, n, f)
        K0 = kernel(D, h0)
        T0 = K0.sum(1)
        for j in jj:
            cell = CELL[j]
            ik = np.flatnonzero(clu != tg.cluster.iloc[j])
            h = S.bandwidth(lo[ik], la[ik], n, f)
            Tc, kc = T0[ik].copy(), K0[ik, cell].copy()
            ch = np.flatnonzero(np.abs(h - h0[ik]) > 1e-6)
            if len(ch):
                Kr = kernel(D[ik[ch]], h[ch])
                Tc[ch], kc[ch] = Kr.sum(1), Kr[:, cell]
            wk = w[ik]
            p = float((np.divide(wk, Tc, out=np.zeros_like(wk), where=Tc > 0) * kc).sum() / wk[Tc > 0].sum())
            out += rows_of("loo", np.nan, j, c, {(n, f): p})
    print("loo", c, len(jj), flush=True)
pd.DataFrame(out).to_csv(H / "scores_crustal_loo.csv.gz", index=False, float_format="%.6g")
print("done")
