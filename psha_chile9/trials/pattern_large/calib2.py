"""Trial, not used (IS_05 rerun, 5 Dec): the in-slab pattern calibrated on n and the kernel power with the floor fixed
at half the epicentral error.

Learning: nearest-neighbour declustered complete events, Mw >= 5.0, from 1964, as rates (D-IS-03). Targets: the full
catalogue (not declustered), instrumental locations (not Cabello or the overrides), complete in the margin table,
from 1964, Mw >= 5.5 (scored at 5.5, 6.0, 6.5 in calib2_scores.py). Patterns: shallow, intermediate (each over the
in-slab cells, with its own weight) and slab (one pattern of the two together, weight the sum).

Kernel 1 / (r^2 + h^2)^power, h = max(distance to the n-th neighbour, floor); floor 2.5 km (epicentral error about
5 km: median semi-major axis of the ISC-EHB error ellipse 6.0 km, semi-minor 5.0 km, for the in-slab Mw >= 5 events).
Designs:
- prospective: learn 1964 to T, score the targets from T; T = 2000, 2005, 2010, 2015;
- leave one out: learn from 1964 to the end without the target's own cluster, score at the target.

Writes calib2_<design>.csv.gz (or calib2_<design>_p<powers>.csv.gz when powers are given).
Usage: python trials/pattern_large/calib2.py [power ...]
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
PW = [float(a) for a in sys.argv[1:]] or [1.5, 2.0, 2.5]
SX = "" if len(sys.argv) == 1 else "_p" + "_".join(sys.argv[1:])
FL = 2.5
T0 = 1964.0
TS = [2000.0, 2005.0, 2010.0, 2015.0]
SH, IM = "intraslab_shallow", "intraslab_intermediate"
CL = [SH, IM, "slab"]
R = C.runs()

# events
d = C.catalogue(R, 4.45)
te = d.attrs["te"]
d["W_slab"] = d[f"W_{SH}"] + d[f"W_{IM}"]
d = d[d.W_slab > 0].reset_index(drop=True)
k = G.kbin(d.mw)
yr, _ = G.table_years(C.full_table(R), te)
kk = np.clip(k, 0, yr.size - 1)
d["yc"] = np.maximum(yr[kk], T0)
d["ok"] = (k >= 0) & (k < yr.size) & (d.t.to_numpy() >= yr[kk])
d["keep"] = d.event_id.isin(C.mainshocks(R, "nn"))
cl = pd.read_csv(R["stats"] / "declustered_nn.csv", usecols=["event_id", "cluster"]).set_index("event_id").cluster
d["cluster"] = d.event_id.map(cl).fillna(d.event_id)

# cells: every class over the in-slab cells
g = pd.read_csv(R["stats"] / "depth_cells.csv")
dom = C.domain(g, SH)
GL = (g.lon[dom].to_numpy(), g.lat[dom].to_numpy())
u = np.cos(np.radians(GL[1]))
U = u / u.sum()

tg = d[(d.mw >= 5.45) & (d.t >= T0) & ~d.loc_src.isin(["cabello", "a6"]) & d.ok].reset_index(drop=True)
CELL = S.cell_of(tg.lon, tg.lat, *GL)
print(f"te {te:.2f}; targets Mw >= 5.5 from {T0:g}: {len(tg)}", flush=True)


def learn(c, t1=np.inf, until=te):
    w = d[f"W_{c}"].to_numpy()
    s = d.ok.to_numpy() & d.keep.to_numpy() & (w > 0) & (d.t.to_numpy() >= T0) & (d.t.to_numpy() < t1) & (d.mw.to_numpy() >= 4.95)
    i = np.flatnonzero(s)
    return d.lon.to_numpy()[i], d.lat.to_numpy()[i], w[i] / (until - d.yc.to_numpy()[i]), d.cluster.to_numpy()[i]


def kernel(D, h, p):
    K = 1.0 / (D ** 2 + (h[:, None] ** 2).astype(np.float32)) ** p
    K[D > S.D_MAX] = 0.0
    return K


def rows_of(design, T, j, c, P):
    r = tg.iloc[j]
    base = dict(design=design, T=T, event_id=r.event_id, mw=r.mw, cls=c, w_sh=r[f"W_{SH}"], w_im=r[f"W_{IM}"], u=U[CELL[j]])
    return [dict(base, n=n, power=p, p=float(v)) for (n, p), v in P.items()]


out = []
for T in TS:
    jj = np.flatnonzero(tg.t.to_numpy() >= T)
    for c in CL:
        lo, la, w, _ = learn(c, t1=T, until=T)
        D = S.hav(lo[:, None], la[:, None], GL[0][None, :], GL[1][None, :]).astype(np.float32)
        P = {}
        for n in NS:
            h = S.bandwidth(lo, la, n, FL)
            for p in PW:
                K = kernel(D, h, p)
                Tn = K.sum(1)
                a = np.divide(w, Tn, out=np.zeros_like(w), where=Tn > 0)
                P[n, p] = (a[:, None] * K[:, CELL[jj]]).sum(0) / w[Tn > 0].sum()
        for q, j in enumerate(jj):
            out += rows_of("prospective", T, j, c, {key: v[q] for key, v in P.items()})
        print("prospective", T, c, len(lo), "learning,", len(jj), "targets", flush=True)
pd.DataFrame(out).to_csv(H / f"calib2_prospective{SX}.csv.gz", index=False, float_format="%.6g")

out = []
for c in CL:
    lo, la, w, clu = learn(c)
    D = S.hav(lo[:, None], la[:, None], GL[0][None, :], GL[1][None, :]).astype(np.float32)
    for n in NS:
        h0 = S.bandwidth(lo, la, n, FL)
        for p in PW:
            K0 = kernel(D, h0, p)
            T0s = K0.sum(1)
            for j in range(len(tg)):
                cell = CELL[j]
                ik = np.flatnonzero(clu != tg.cluster.iloc[j])
                h = S.bandwidth(lo[ik], la[ik], n, FL)
                Tc, kc = T0s[ik].copy(), K0[ik, cell].copy()
                ch = np.flatnonzero(np.abs(h - h0[ik]) > 1e-6)
                if len(ch):
                    Kr = kernel(D[ik[ch]], h[ch], p)
                    Tc[ch], kc[ch] = Kr.sum(1), Kr[:, cell]
                wk = w[ik]
                v = float((np.divide(wk, Tc, out=np.zeros_like(wk), where=Tc > 0) * kc).sum() / wk[Tc > 0].sum())
                out += rows_of("loo", np.nan, j, c, {(n, p): v})
        print("loo", c, n, flush=True)
pd.DataFrame(out).to_csv(H / f"calib2_loo{SX}.csv.gz", index=False, float_format="%.6g")
print("done")
