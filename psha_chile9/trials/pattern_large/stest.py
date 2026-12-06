"""Trial, not used (brief IS_05): the S-test (second line) of the present, proposed and pooled in-slab patterns on the
large targets of each prospective window: the pattern learnt before T (Mw >= 5.0, as inslab.py), the targets of
Mw >= mmin after T at their in-slab weight; the quantile of the observed log-likelihood among 1000 catalogues of
the same weighted targets drawn from the pattern (fails below 0.025).

Writes stest.csv. Usage: python trials/pattern_large/stest.py n floor n_pooled floor_pooled
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "src"))
from psha9.inslab import common as C, smooth as S  # noqa: E402
from psha9.stats import gr as G  # noqa: E402

NP, FP, NQ, FQ = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
RULES = {"present": ("two", 3, 5.0), "proposed": ("two", NP, FP), "pooled": ("slab", NQ, FQ)}
TS = [1964.0, 1980.0, 1990.0, 2000.0, 2010.0]
SH, IM = "intraslab_shallow", "intraslab_intermediate"
NSIM, RNG = 1000, np.random.default_rng(1)
R = C.runs()
d = C.catalogue(R, 4.95)
te = d.attrs["te"]
d["W_slab"] = d[f"W_{SH}"] + d[f"W_{IM}"]
d = d[d.W_slab > 0].reset_index(drop=True)
yr, _ = G.table_years(C.full_table(R), te)
k = G.kbin(d.mw)
kk = np.clip(k, 0, yr.size - 1)
d["yc"], d["ok"] = yr[kk], (k >= 0) & (k < yr.size) & (d.t.to_numpy() >= yr[kk])
d["keep"] = d.event_id.isin(C.mainshocks(R, "nn"))
g = pd.read_csv(R["stats"] / "depth_cells.csv")
dom = C.domain(g, SH)
gl, ga = g.lon[dom].to_numpy(), g.lat[dom].to_numpy()
N5 = {c: C.fit(R, c)["rate"] for c in (SH, IM)}
tg = d[(d.mw >= 5.95) & (d.t >= 1904) & ~d.loc_src.isin(["cabello", "a6"]) & d.ok].reset_index(drop=True)
cell = S.cell_of(tg.lon, tg.lat, gl, ga)


def pattern(c, n, f, T):
    s = d.ok & d.keep & (d[f"W_{c}"] > 0) & (d.t < T)
    x = d[s]
    p = S.field(x.lon, x.lat, x[f"W_{c}"] / (T - x.yc), S.bandwidth(x.lon.to_numpy(), x.lat.to_numpy(), n, f), gl, ga)
    return p / p.sum()


rows = []
for T in TS:
    for name, (kind, n, f) in RULES.items():
        if kind == "slab":
            p = pattern("slab", n, f, T)
        else:
            p = (N5[SH] * pattern(SH, n, f, T) + N5[IM] * pattern(IM, n, f, T)) / (N5[SH] + N5[IM])
        lp, cdf = np.log(p + 1e-300), np.cumsum(p)
        for mm in (6.0, 6.5, 7.0):
            q = (tg.t.to_numpy() >= T) & (tg.mw.to_numpy() >= mm - 0.05)
            w, j = tg.W_slab.to_numpy()[q], cell[q]
            obs = float((w * lp[j]).sum())
            sim = np.minimum(np.searchsorted(cdf, RNG.random((NSIM, w.size)) * cdf[-1]), p.size - 1)
            z = float(((w[None, :] * lp[sim]).sum(1) <= obs).mean())
            rows.append(dict(T=T, rule=name, n=n, floor=f, mmin=mm, targets=int(q.sum()), weight=float(w.sum()),
                             ll=obs / w.sum(), quantile=z, s_test="pass" if z >= 0.025 else "fail"))
    print(T, flush=True)
x = pd.DataFrame(rows)
x.to_csv(H / "stest.csv", index=False, float_format="%.4g")
print(x.pivot_table(index=["mmin", "T"], columns="rule", values="quantile").round(3).to_string())
